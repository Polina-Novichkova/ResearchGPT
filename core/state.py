from typing import TypedDict

from agents.planner_agent import ResearchPlan
from agents.analysis_agent import CombineAnalysis
from agents.verification_agent import VerificationSummary
from agents.self_correction_agent import ResearchEvaluation
class ResearchState(TypedDict):
    topic: str
    plan: ResearchPlan | None
    search_results: list[dict]
    documents: list[dict]
    analyses: list[CombineAnalysis]
    verification: VerificationSummary | None
    report: str
    evaluation: ResearchEvaluation | None
    iteration_count: int
    analyzed_documents: list[str]
    
def create_initial_state(topic: str) -> ResearchState:
    return {
        'topic': topic,
        'plan': None,
        'search_results': [],
        'documents': [],
        'analyses': [],
        'verification': None,
        'report': "",
        'evaluation': None,
        'iteration_count': 0,
        'analyzed_documents': []
    }