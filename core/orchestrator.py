from core.state import create_initial_state
from core.workflow import build_workflow
from database.db import SessionLocal, save_research
def run_research(topic: str):
    initial_state = create_initial_state(topic)
    workflow = build_workflow()
    result = workflow.invoke(initial_state)
    db = SessionLocal()
    
    try:
        report = result.get("report", "")
        if report:
            save_research(db, topic, report)
    finally:
        db.close()
        
    return result