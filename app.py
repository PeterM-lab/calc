import streamlit as st
import numpy as np
import plotly.graph_objects as go

# Устанавливаем настройки страницы и убираем стандартные отступы сверху
st.set_page_config(layout="wide", page_title="Калькулятор Сплита")
st.markdown("""
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 0rem;}
    .main-title {font-size: 1.8rem; font-weight: bold; color: #1E1E1E; margin-bottom: 0.8rem;}
    </style>
    <div class="main-title"> </div>
    """, unsafe_allow_html=True)

# Компактный заголовок
st.markdown("### 🎯 Оптимизация сплита Онлайн/Офлайн")

# --- БОКОВАЯ ПАНЕЛЬ ---
with st.sidebar:
    st.write("**Параметры сегмента**")
    base_val = st.number_input("Клиенты", value=471240, step=1000)
    
    col1, col2 = st.columns(2)
    with col1:
        ch_on = st.number_input("Чек ON", value=5819)
        cost_on = st.slider("Кост ON", 0.01, 0.8, 0.19)
    with col2:
        ch_off = st.number_input("Чек OFF", value=10701)
        cost_off = st.slider("Кост OFF", 0.01, 0.8, 0.31)
    
    st.divider()
    weight_rev = st.slider("Важность выручки", 0.01, 0.99, 0.5, 0.05)

# --- ЛОГИКА РАСЧЕТА ---
shares = np.linspace(0, 1, 101)
revs = (base_val * shares * ch_on) + (base_val * (1-shares) * ch_off)
profits = (base_val * shares * ch_on * (1-cost_on)) + (base_val * (1-shares) * ch_off * (1-cost_off))
rois = (profits / revs) * 100

rev_n = (revs - revs.min()) / (revs.max() - revs.min())
roi_n = (rois - rois.min()) / (rois.max() - rois.min())

eps = 1e-6
score = (rev_n + eps)**weight_rev * (roi_n + eps)**(1 - weight_rev)

best_idx = np.argmax(score)
opt_on = shares[best_idx] * 100

hover_data = np.stack((revs/1e6, rois, rev_n, roi_n, score), axis=-1)
fig = go.Figure()

# Делаем линии весов ярче (opacity 0.5 вместо 0.2)
fig.add_trace(go.Scatter(x=shares*100, y=rev_n, name="Вес Выручки", 
                         line=dict(color='rgba(31, 119, 180, 0.5)', width=2), hoverinfo="skip"))
fig.add_trace(go.Scatter(x=shares*100, y=roi_n, name="Вес ROI", 
                         line=dict(color='rgba(214, 39, 40, 0.5)', width=2, dash='dot'), hoverinfo="skip"))

# Усиливаем основную линию Score
fig.add_trace(go.Scatter(
    x=shares*100, y=score, name="Итоговый Score", 
    customdata=hover_data,
    hovertemplate="<b>%{x}% ON</b><br>Rev: %{customdata[0]:.2f}M<br>ROI: %{customdata[1]:.1f}%<br>Score: %{customdata[4]:.3f}<extra></extra>",
    line=dict(color='black', width=4) 
))

# Скрытые трейсы для осей
fig.add_trace(go.Scatter(x=shares*100, y=revs/1e6, yaxis="y2", visible=False, hoverinfo="skip"))
fig.add_trace(go.Scatter(x=shares*100, y=rois, yaxis="y3", visible=False, hoverinfo="skip"))

fig.add_vline(x=opt_on, line_width=3, line_dash="dash", line_color="green")

fig.update_layout(
    xaxis=dict(title="Доля Online (%)", domain=[0, 0.8], showgrid=True, gridcolor='lightgray'),
    yaxis=dict(title="Вес / Score", range=[-0.02, 1.05], showgrid=True, gridcolor='lightgray'),
    
    # Отключаем сетку для доп. осей (showgrid=False), чтобы они не накладывались
    yaxis2=dict(title="Выручка, млн", overlaying="y", side="right", 
                range=[revs.min()/1e6, revs.max()/1e6], showgrid=False),
    yaxis3=dict(title="ROI, %", overlaying="y", side="right", anchor="free", position=0.92, 
                range=[rois.min(), rois.max()], showgrid=False),
    
    template="plotly_white",
    height=550,
    margin=dict(r=150, t=20, b=20),
    hovermode="x unified",
    legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center")
)

st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

# Компактные метрики
c1, c2, c3 = st.columns(3)
c1.metric("Сплит", f"{opt_on:.0f}% ON")
c2.metric("Выручка", f"{revs[best_idx]/1e6:.2f} млн")
c3.metric("ROI", f"{rois[best_idx]:.1f}%")
