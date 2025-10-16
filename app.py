import streamlit as st
import pandas as pd
import pydeck as pdk
import altair as alt

# ページ設定
st.set_page_config(page_title="月別観光者数マップ", layout="wide")

# データの読み込み
@st.cache_data
def load_data():
    # 観光者数データの読み込み（Shift_JIS）
    city_data = pd.read_csv('city2024.csv', encoding='shift_jis')
    
    # 座標データの読み込み（Shift_JIS）
    latlon_data = pd.read_csv('city_latlon.csv', encoding='shift_jis')
    
    return city_data, latlon_data

# データの読み込み
city_data, latlon_data = load_data()

# タイトル
st.title("🗾 2024年 月別地区別観光者数マップ")

# 月選択ボタン
st.subheader("月を選択してください")

# 月選択用のボタンを横一列に配置
cols = st.columns(12)
selected_month = None

for i in range(12):
    with cols[i]:
        if st.button(f"{i+1}月", key=f"month_{i+1}", use_container_width=True):
            selected_month = i + 1

# セッションステートで選択された月を保持
if 'selected_month' not in st.session_state:
    st.session_state.selected_month = 1

if selected_month is not None:
    st.session_state.selected_month = selected_month

selected_month = st.session_state.selected_month

st.markdown(f"### 📅 {selected_month}月のデータを表示中")

# 選択された月のデータをフィルタリング
monthly_data = city_data[city_data['月'] == selected_month].copy()

# 地域コードでマージ
merged_data = monthly_data.merge(
    latlon_data,
    on='地域コード',
    how='left'
)

# 緯度・経度が存在するデータのみ
map_data = merged_data.dropna(subset=['緯度', '経度']).copy()

# 人数の正規化（円のサイズ用）
if len(map_data) > 0:
    max_visitors = map_data['人数'].max()
    min_visitors = map_data['人数'].min()
    map_data['normalized_size'] = ((map_data['人数'] - min_visitors) / (max_visitors - min_visitors) * 1000 + 100)
    
    # 統計情報の表示
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("総観光者数", f"{map_data['人数'].sum():,.0f}人")
    with col2:
        st.metric("最大値", f"{max_visitors:,.0f}人")
    with col3:
        st.metric("最小値", f"{min_visitors:,.0f}人")
    
    # PyDeckマップの作成
    st.subheader("🗺️ 地図表示")
    
    # ビューステート（日本全体を表示）
    view_state = pdk.ViewState(
        latitude=36.5,
        longitude=137.5,
        zoom=4.5,
        pitch=0
    )
    
    # ScatterplotLayer
    scatter_layer = pdk.Layer(
        'ScatterplotLayer',
        data=map_data,
        get_position='[経度, 緯度]',
        get_radius='normalized_size',
        get_fill_color='[255, 100, 100, 160]',
        pickable=True,
        auto_highlight=True
    )
    
    # ツールチップ
    tooltip = {
        "html": "<b>{地域名称}</b><br/>観光者数: {人数:,}人<br/>都道府県: {都道府県名}",
        "style": {
            "backgroundColor": "steelblue",
            "color": "white",
            "fontSize": "12px",
            "padding": "10px"
        }
    }
    
    # PyDeckチャート（Cartoマップを使用）
    deck = pdk.Deck(
        layers=[scatter_layer],
        initial_view_state=view_state,
        tooltip=tooltip,
        map_provider="carto",  # 地図プロバイダー（cartoは無料で使用可能）
        map_style="road"       # 地図スタイル（road=道路地図）
    )
    
    st.pydeck_chart(deck)
    
    # 上位10地区のグラフ表示
    st.subheader("📊 観光者数トップ10")
    
    top10 = map_data.nlargest(10, '人数')[['地域名称', '都道府県名', '人数']].copy()
    
    # Altairチャート
    chart = alt.Chart(top10).mark_bar().encode(
        x=alt.X('人数:Q', title='観光者数（人）'),
        y=alt.Y('地域名称:N', sort='-x', title='地域名'),
        color=alt.Color('人数:Q', scale=alt.Scale(scheme='reds'), legend=None),
        tooltip=['地域名称', '都道府県名', alt.Tooltip('人数:Q', format=',.0f')]
    ).properties(
        height=400
    )
    
    st.altair_chart(chart, use_container_width=True)
    
    # データテーブルの表示
    with st.expander("📋 詳細データを表示"):
        display_data = map_data[['都道府県名', '地域名称', '人数']].sort_values('人数', ascending=False)
        st.dataframe(display_data, use_container_width=True, hide_index=True)

else:
    st.warning("データが見つかりません。")

# フッター
st.markdown("---")
st.markdown("データソース: city2024.csv, city_latlon.csv")
