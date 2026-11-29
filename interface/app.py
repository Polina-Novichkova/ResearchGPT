import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
import streamlit as st
from core.orchestrator import run_research
from history import show_history
from services.export import export_to_docx, export_to_pdf
st.set_page_config(
    page_title = "ResearchGPT",
    page_icon = "🔎",
    layout = "wide"
)

st.sidebar.title("Навигация")

page = st.sidebar.radio(
    "Раздел",
    ["Новое исследование", "История исследований"]
)

if page == "Новое исследование":
    st.title("🔎 ResearchGPT")

    st.write(
        "Мультиагентная система для автоматического сбора и аналитики информации в Интернете"
    )

    st.divider()

    st.subheader("Новое исследование")

    topic = st.text_input("Введите тему исследования")

    if st.button("Начать исследование", type = "primary"):
        if not topic.strip():
            st.warning("Введите тему исследования")
        else:
            with st.spinner("Выполняется исследование. Пожалуйста, подождите..."):
                try:
                    result = run_research(topic)
                    report = result.get("report", "")
                    if report:
                        st.success("Исследование успешно завершено!")
                        st.markdown(report)
                        
                        st.divider()
                        st.subheader("Скачать отчёт")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            docx_file = export_to_docx(report)
                            
                            st.download_button(
                                label = "Скачать DOCX",
                                data = docx_file,
                                file_name = "researcg_report.docx",
                                mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                            )
                        with col2:
                            pdf_file = export_to_pdf(report)
                            
                            st.download_button(
                                label = "Скачать PDF",
                                data = pdf_file,
                                file_name = "researcg_report.pdf",
                                mime = "application/pdf"
                            )
                            
                    else:
                        st.warning("Исследование завершилось без итогового отчёта")
                except Exception as error:
                    st.error(f"Ошибка при выполнении исследования: {error}")
elif page == "История исследований":
    show_history()