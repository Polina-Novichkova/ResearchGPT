import streamlit as st

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from database.db import SessionLocal, get_research_history

def show_history():
    st.title("История исследований")
    db = SessionLocal()
    try:
        history = get_research_history(db)
        if not history:
            st.info("История исследований пока пуста")
        else:
            for research in history:
                with st.expander(f"{research.topic} - {research.created_at.strftime('%d.%m.%Y %H:%M')}"):
                    st.markdown(research.report or "Отчёт отсутствует")
    except Exception as error:
        st.error(f"Ошибка при загрузке истории: {error}")
    
    finally:
        db.close()