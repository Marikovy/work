import streamlit as st
import matplotlib.pyplot as plt

SCALE_2026 = {
    0: 0, 1: 6, 2: 11, 3: 17, 4: 22, 5: 27, 6: 34, 7: 40, 8: 46, 9: 52,
    10: 58, 11: 64, 12: 70, 13: 72, 14: 74, 15: 76, 16: 78, 17: 80,
    18: 82, 19: 84, 20: 86, 21: 88, 22: 90, 23: 92, 24: 94, 25: 95,
    26: 96, 27: 97, 28: 98, 29: 99, 30: 100, 31: 100, 32: 100
}

TASKS_CONFIG = {}
for i in range(1, 13): TASKS_CONFIG[i] = [0, 1]
for i in [13, 15, 16]: TASKS_CONFIG[i] = [0, 1, 2]
for i in [14, 17]: TASKS_CONFIG[i] = [0, 1, 2, 3]
for i in [18, 19]: TASKS_CONFIG[i] = [0, 1, 2, 3, 4]

st.set_page_config(page_title="Результаты работы", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Segoe+UI:wght@400;700&display=swap');

    .stApp {
        background-color: #f7f5fb;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .card-container {
        background-color: white;
        padding: 25px 30px;
        border-radius: 12px;
        border: 2px solid #ebe8f2;
        margin-bottom: 20px;
    }
    .card-title {
        color: #8b8898;
        font-size: 18px;
        margin-bottom: 10px;
    }
    .card-value {
        color: #352b48;
        font-size: 38px;
        font-weight: bold;
    }

    .pill {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 10px 0;
        margin: 4px;
        border-radius: 8px;
        font-weight: bold;
        font-size: 18px;
        border: 2px solid;
        width: 100%;
        text-align: center;
    }
    .pill-green { background-color: #e8f5e9; color: #1e8e3e; border-color: #a5d6a7; }
    .pill-orange { background-color: #fff3e0; color: #f57c00; border-color: #ffcc80; }
    .pill-red { background-color: #fce8e6; color: #d93025; border-color: #f5c2c0; }
    .pill-white { background-color: #ffffff; color: #5f6368; border-color: #e0e0e0; }
</style>
""", unsafe_allow_html=True)

if 'scores' not in st.session_state:
    st.session_state.scores = {i: None for i in range(1, 20)}
if 'reset_counter' not in st.session_state:
    st.session_state.reset_counter = 0

with st.sidebar:
    st.markdown("<h2 style='color: #352b48; text-align: center;'>Ввод баллов</h2>", unsafe_allow_html=True)
    st.write("Отметьте полученные баллы за каждое задание:")

    for i in range(1, 20):
        max_score = max(TASKS_CONFIG[i])
        options = ["Не решено"] + [str(s) for s in TASKS_CONFIG[i]]

        current = st.session_state.scores[i]
        index = 0 if current is None else TASKS_CONFIG[i].index(current) + 1

        selected = st.selectbox(
            f"Задание {i} (макс. {max_score}):",
            options,
            index=index,
            key=f"select_{i}_{st.session_state.reset_counter}"
        )

        if selected == "Не решено":
            st.session_state.scores[i] = None
        else:
            st.session_state.scores[i] = int(selected)

    st.markdown("---")

    if st.button("Сбросить всё", use_container_width=True):
        for i in range(1, 20):
            st.session_state.scores[i] = None
        st.session_state.reset_counter += 1
        st.rerun()

st.markdown(
    "<div style='color: #8b8898; font-size: 18px; font-weight: bold; margin-bottom: 5px;'>РЕЗУЛЬТАТ ВАРИАНТА</div>",
    unsafe_allow_html=True)
st.markdown(
    "<div style='color: #352b48; font-size: 36px; font-weight: bold; margin-bottom: 30px;'>Результаты работы</div>",
    unsafe_allow_html=True)

total_max = sum(max(TASKS_CONFIG[i]) for i in range(1, 20))
total_primary = 0
correct_count = 0
partial_count = 0
incorrect_count = 0
unanswered_count = 0

col1, col2 = st.columns(2)

for i in range(1, 20):
    score = st.session_state.scores[i]
    max_p = max(TASKS_CONFIG[i])

    if score is None:
        unanswered_count += 1
    elif score == 0:
        incorrect_count += 1
    elif score == max_p:
        correct_count += 1
        total_primary += score
    else:
        partial_count += 1
        total_primary += score

bounded_primary = min(total_primary, 32)
test_score = SCALE_2026.get(bounded_primary, 0)

with col1:
    st.markdown(f"""
    <div class="card-container">
        <div class="card-title">Первичные баллы</div>
        <div class="card-value">{total_primary} из {total_max}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="card-container">
        <div class="card-title">Тестовые баллы • шкала 2026 года</div>
        <div class="card-value">{test_score} из 100</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<hr style='border: 1px solid #ebe8f2; margin: 20px 0;'>", unsafe_allow_html=True)

st.markdown(
    "<div style='color: #352b48; font-size: 24px; font-weight: bold; margin-bottom: 20px;'>Итог по заданиям</div>",
    unsafe_allow_html=True)

chart_col1, chart_col2 = st.columns([1, 3])

with chart_col1:
    fig, ax = plt.subplots(figsize=(4, 4))
    fig.patch.set_facecolor("#f7f5fb")

    data = [correct_count, partial_count, incorrect_count, unanswered_count]
    colors = ['#2e7d32', '#f57c00', '#d93025', '#e0e0e0']

    filtered_data = []
    filtered_colors = []
    for d, c in zip(data, colors):
        if d > 0:
            filtered_data.append(d)
            filtered_colors.append(c)

    ax.pie(filtered_data, colors=filtered_colors, startangle=90, wedgeprops=dict(width=0.35, edgecolor='#f7f5fb'))
    ax.text(0, 0, f"{correct_count} из 19\nверно", ha='center', va='center', fontsize=16, fontweight='bold',
            color='#352b48')
    ax.set_aspect('equal')
    st.pyplot(fig)

with chart_col2:
    st.markdown(f"""
    <div style="margin-top: 30px;">
        <div style="color: #2e7d32; font-size: 18px; margin-bottom: 12px;">
            <span style="font-size: 22px;">●</span> Верно: {correct_count}
        </div>
        <div style="color: #f57c00; font-size: 18px; margin-bottom: 12px;">
            <span style="font-size: 22px;">●</span> Частично верно: {partial_count}
        </div>
        <div style="color: #d93025; font-size: 18px; margin-bottom: 12px;">
            <span style="font-size: 22px;">●</span> Неверно: {incorrect_count}
        </div>
        <div style="color: #8b8898; font-size: 18px;">
            <span style="font-size: 22px;">●</span> Не решено: {unanswered_count}
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<hr style='border: 1px solid #ebe8f2; margin: 20px 0;'>", unsafe_allow_html=True)

st.markdown(
    "<div style='color: #352b48; font-size: 24px; font-weight: bold; margin-bottom: 15px;'>Статус заданий</div>",
    unsafe_allow_html=True)

cols = st.columns(19)

for i in range(1, 20):
    score = st.session_state.scores[i]
    max_p = max(TASKS_CONFIG[i])

    if score is None:
        css_class = "pill-white"
        text = f"{i} —"
    elif score == 0:
        css_class = "pill-red"
        text = f"{i} ×"
    elif score == max_p:
        css_class = "pill-green"
        text = f"{i} ✓"
    else:
        css_class = "pill-orange"
        text = f"{i} ~"

    with cols[i - 1]:
        st.markdown(f'<div class="pill {css_class}">{text}</div>', unsafe_allow_html=True)

st.markdown("""
<div style="color: #8b8898; font-size: 16px; margin-top: 20px;">
    ✓ Верно &nbsp;&nbsp;•&nbsp;&nbsp; × Ошибка или 0 баллов &nbsp;&nbsp;•&nbsp;&nbsp; — Пропущено &nbsp;&nbsp;•&nbsp;&nbsp; ~ Частично верно
</div>
""", unsafe_allow_html=True)