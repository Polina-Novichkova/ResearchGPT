from core.state import create_initial_state
from core.workflow import build_workflow

def run_research(topic: str):
    initial_state = create_initial_state(topic)
    workflow = build_workflow()
    result = workflow.invoke(initial_state)
    return result