import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- 1. 페이지 설정 (맨유 테마 - 다크 모드) ---
st.set_page_config(layout="wide", page_title="Man Utd DNA Analysis (Dark Mode)")

# 맨유 엠블럼 URL
logo_url = "https://upload.wikimedia.org/wikipedia/en/thumb/7/7a/Manchester_United_FC_crest.svg/1200px-Manchester_United_FC_crest.svg.png"

# --- 2. 커스텀 CSS (강렬한 레드 & 블랙 + 배경 엠블럼) ---
st.markdown(f"""
    <style>
    /* 전체 앱 배경 설정 (검은색 베이스) */
    .stApp {{
        background-color: #000000;
        color: #E0E0E0;
    }}

    /* 배경에 은은한 엠블럼 깔기 */
    .stApp::before {{
        content: "";
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 80%;
        height: 80%;
        background-image: url("{logo_url}");
        background-size: contain;
        background-repeat: no-repeat;
        background-position: center;
        opacity: 0.15;
        z-index: 0;
        pointer-events: none;
    }}
    
    /* 콘텐츠 영역 스타일 */
    .main .block-container {{
        z-index: 1;
        background: rgba(0, 0, 0, 0.6);
        border-radius: 15px;
        padding: 30px;
    }}

    /* 텍스트 스타일 */
    h1 {{ color: #DA291C !important; font-family: 'Arial Black', sans-serif; text-transform: uppercase; letter-spacing: -1px; text-shadow: 2px 2px 4px #000000; }}
    h2, h3 {{ color: #FFFFFF !important; font-weight: 700; }}
    p, div, span {{ color: #E0E0E0; }}
    
    /* 메트릭 카드 스타일 */
    div[data-testid="stMetric"] {{
        background-color: #1A1A1A;
        border: 2px solid #DA291C;
        border-left: 10px solid #DA291C;
        padding: 15px;
        box-shadow: 0 4px 15px rgba(218, 41, 28, 0.3);
        border-radius: 10px;
    }}
    div[data-testid="stMetricLabel"] {{ font-weight: bold; color: #B0B0B0; }}
    div[data-testid="stMetricValue"] {{ color: #DA291C !important; font-size: 2rem !important; font-weight: 800; }}

    /* 탭 스타일 */
    .stTabs [data-baseweb="tab-list"] {{ gap: 10px; }}
    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        background-color: #1A1A1A;
        border-radius: 4px 4px 0 0;
        color: #B0B0B0;
        font-weight: bold;
        border: 1px solid #333;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: #DA291C !important;
        color: #FFFFFF !important;
    }}
    
    [data-testid="stDataFrame"] {{ background-color: #1A1A1A; }}
    </style>
    """, unsafe_allow_html=True)

# --- 3. 데이터 로드 ---
# 파일명이 맞는지 꼭 확인해주세요! (manutd_detailed.csv)
file_path = 'manutd_detailed.csv'

try:
    df = pd.read_csv(file_path)
    df_arrival = df[df['Type'] == 'Arrival'].sort_values(by='Fee_M_Eur', ascending=False)
    
    # --- 4. 헤더 ---
    col_h1, col_h2 = st.columns([1, 5])
    with col_h1:
        st.markdown(f'<img src="{logo_url}" width="130" style="filter: drop-shadow(0 0 10px #DA291C);">', unsafe_allow_html=True)
    with col_h2:
        st.title("GLORY GLORY MAN UNITED")
        st.markdown("<strong style='color: white;'>Post-Ferguson Transfer Market Analysis</strong>", unsafe_allow_html=True)

    # --- 5. KPI 메트릭 ---
    total_spent = df[df['Type'] == 'Arrival']['Fee_M_Eur'].sum()
    total_sold = df[df['Type'] == 'Departure']['Fee_M_Eur'].sum()
    net_spend = total_spent - total_sold
    max_fee_player = df_arrival.iloc[0]['Player']

    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    with m1: st.metric("Total Spent", f"€{total_spent:,.0f} M", "투자 총액")
    with m2: st.metric("Net Spend", f"€{net_spend:,.0f} M", "순지출", delta_color="inverse")
    with m3: st.metric("Top Signing", f"{max_fee_player}", f"€{df_arrival.iloc[0]['Fee_M_Eur']} M")
    with m4: st.metric("Players Signed", f"{len(df_arrival)} 명", "영입 수")

    # --- 6. 탭 구성 ---
    tab1, tab2, tab3 = st.tabs(["📊 Trends", "⚽ Performance", "📝 Records"])

    with tab1:
        st.subheader("📉 시즌별 지출/수입")
        season_summary = df.groupby(['Season', 'Type'])['Fee_M_Eur'].sum().reset_index()
        fig_trend = px.bar(season_summary, x='Season', y='Fee_M_Eur', color='Type', barmode='group',
                           color_discrete_map={'Arrival': '#DA291C', 'Departure': '#555555'},
                           text='Fee_M_Eur')
        fig_trend.update_traces(texttemplate='€%{text:.0f}M', textposition='outside')
        fig_trend.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color="white", height=400)
        st.plotly_chart(fig_trend, use_container_width=True)

    with tab2:
        st.subheader("💰 가성비 분석 (이적료 vs 출전)")
        fig_scatter = px.scatter(df_arrival, x='Fee_M_Eur', y='Apps', color='Status', size='Fee_M_Eur',
                                 hover_name='Player', hover_data=['Goals', 'Assists'],
                                 color_discrete_map={'Club Legend': '#FBE122', 'Current Squad': '#DA291C', 'Sold': '#888', 'Flop': '#000'})
        fig_scatter.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color="white", height=500)
        st.plotly_chart(fig_scatter, use_container_width=True)

    with tab3:
        st.subheader("📋 상세 데이터")
        st.dataframe(df, use_container_width=True)

except Exception as e:
    st.error("데이터 로드 실패! 'manutd_detailed.csv' 파일이 있는지 확인해주세요.")
    st.write(e)