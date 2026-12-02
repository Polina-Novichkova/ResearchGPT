import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st

from core.orchestrator import run_research
from history import show_history
from services.export import export_to_docx, export_to_pdf


st.set_page_config(
    page_title="ResearchGPT",
    page_icon="🔎",
    layout="wide"
)



st.markdown("""
<style>

/* Общий фон и расположение */
.stApp {
    background: #f7f9fc;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

/* Боковая панель */
section[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e8edf4;
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding: 2rem 1.2rem;
}

section[data-testid="stSidebar"] h1 {
    color: #172b4d;
    font-size: 25px;
}

section[data-testid="stSidebar"] hr {
    border-color: #e8edf4;
}

/* Верхняя компактная панель */
.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 5px 0 22px 0;
    margin-bottom: 25px;
    border-bottom: 1px solid #e5eaf2;
}

.brand {
    font-size: 25px;
    font-weight: 750;
    color: #172b4d;
    letter-spacing: -0.7px;
}

.brand span {
    color: #269eaa;
}

.brand-caption {
    color: #8491a5;
    font-size: 13px;
}

/* Главный приветственный блок */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(125deg, #172b4d 0%, #294b70 100%);
    border-radius: 20px;
    padding: 34px 38px;
    margin-bottom: 30px;
    box-shadow: 0 12px 30px rgba(23, 43, 77, 0.12);
}

.hero-label {
    color: #77d7d4;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 12px;
}

.hero h1 {
    color: #ffffff !important;
    font-size: 36px;
    font-weight: 750;
    letter-spacing: -1px;
    margin: 0 0 10px 0;
}

.hero p {
    color: #dce7f5;
    font-size: 15px;
    line-height: 1.6;
    margin: 0;
    max-width: 700px;
}

/* Заголовки */
h2, h3 {
    color: #172b4d !important;
}

/* Карточка исследования */
.research-card {
    background: #ffffff;
    border: 1px solid #e7edf5;
    border-radius: 17px;
    padding: 27px 30px;
    margin: 12px 0 22px 0;
    box-shadow: 0 5px 18px rgba(31, 55, 85, 0.045);
}

.card-icon {
    font-size: 27px;
    margin-bottom: 12px;
}

.research-card h3 {
    font-size: 20px;
    margin: 0 0 9px 0;
}

.research-card p {
    color: #728096;
    font-size: 14px;
    line-height: 1.65;
    margin: 0;
}

/* Поле темы */
div[data-testid="stTextInput"] input {
    background: #ffffff;
    border: 1px solid #dce4ef;
    border-radius: 10px;
    min-height: 48px;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #269eaa;
    box-shadow: 0 0 0 2px rgba(38, 158, 170, 0.12);
}

/* Кнопки */
div.stButton > button {
    border-radius: 10px;
    min-height: 46px;
    font-weight: 600;
    transition: all 0.2s ease;
}

div.stButton > button[kind="primary"] {
    background: #218e9b;
    border: 1px solid #218e9b;
}

div.stButton > button[kind="primary"]:hover {
    background: #197985;
    border-color: #197985;
}

/* Кнопки скачивания */
div[data-testid="stDownloadButton"] button {
    border-radius: 10px;
    min-height: 45px;
    font-weight: 600;
}

/* Разделители */
hr {
    border-color: #e7edf5;
}

/* Подвал */
.footer {
    color: #9aa5b5;
    font-size: 12px;
    text-align: center;
    padding-top: 30px;
}

</style>
""", unsafe_allow_html=True)


st.sidebar.markdown(
    '<div class="brand">🔎 Research<span>GPT</span></div>',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<div class="brand-caption">Интеллектуальная система исследований</div>',
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "РАЗДЕЛЫ",
    ["Новое исследование", "История исследований"]
)


st.markdown("""
<div class="topbar">
    <div class="brand">Research<span>GPT</span></div>
    <div class="brand-caption">AI-powered research assistant</div>
</div>
""", unsafe_allow_html=True)


if page == "Новое исследование":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">Интеллектуальный анализ информации</div>
        <h1>Исследуйте сложные темы проще</h1>
        <p>
            ResearchGPT автоматически планирует исследование,
            собирает информацию из Интернета, анализирует источники,
            проверяет факты и формирует итоговый отчёт.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Новое исследование")

    st.markdown("""
    <div class="research-card">
        <div class="card-icon">✦</div>
        <h3>С чего начнём?</h3>
        <p>
            Укажите интересующую вас тему. Система самостоятельно
            подготовит план и выполнит основные этапы исследования.
        </p>
    </div>
    """, unsafe_allow_html=True)

    topic = st.text_input(
        "Тема исследования",
        placeholder="Например: Влияние искусственного интеллекта на образование"
    )

    if st.button(
        "✦  Начать исследование",
        type="primary"
    ):

        if not topic.strip():
            st.warning("Введите тему исследования.")

        else:
            with st.spinner(
                "Выполняется исследование. Пожалуйста, подождите..."
            ):
                try:
                    result = run_research(topic)
                    report = result.get("report", "")

                    if report:
                        st.success("Исследование успешно завершено!")

                        st.divider()
                        st.subheader("Результаты исследования")

                        st.markdown(report)

                        st.divider()
                        st.subheader("Экспорт отчёта")

                        col1, col2 = st.columns(2)

                        with col1:
                            docx_file = export_to_docx(report)

                            st.download_button(
                                label="📄 Скачать DOCX",
                                data=docx_file,
                                file_name="research_report.docx",
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                use_container_width=True
                            )

                        with col2:
                            pdf_file = export_to_pdf(report)

                            st.download_button(
                                label="📕 Скачать PDF",
                                data=pdf_file,
                                file_name="research_report.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )

                    else:
                        st.warning(
                            "Исследование завершилось без итогового отчёта."
                        )

                except Exception as error:
                    st.error(
                        f"Ошибка при выполнении исследования: {error}"
                    )


elif page == "История исследований":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">Ваши материалы</div>
        <h1>История исследований</h1>
        <p>
            Все ранее выполненные исследования и сформированные отчёты
            находятся здесь.
        </p>
    </div>
    """, unsafe_allow_html=True)

    show_history()


st.markdown("""
<div class="footer">
    ResearchGPT · Мультиагентная система исследования информации
</div>
""", unsafe_allow_html=True)
