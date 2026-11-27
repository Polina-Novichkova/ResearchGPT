from core.state import ResearchState
from agents.planner_agent import create_research_plan
from agents.search_agent import run_search_agent
from agents.extraction_agent import run_extraction_agent
from agents.analysis_agent import run_analysis_agent
from agents.self_correction_agent import evaluate_research
from agents.report_agent import run_report_agent
from agents.verification_agent import (run_verification_agent, VerificationSummary)
from langgraph.graph import StateGraph, START, END

def planner_node(state: ResearchState):
    plan = create_research_plan(state['topic'])
    return {'plan': plan}

def search_node(state: ResearchState):
    results = run_search_agent(
        state['topic'],
        state['plan'].subquestions
    )
    return {'search_results': results}

def extraction_node(state: ResearchState):
    existing_urls = {
        document.get('url')
        for document in state['documents']
        if document.get('url')
    }

    new_results = [
        result for result in state['search_results']
        if result.get('url') not in existing_urls
    ]

    if not new_results:
        return {}

    new_documents = run_extraction_agent(new_results)

    return {
        'documents': state['documents'] + new_documents
    }

def analysis_node(state: ResearchState):
    previous_analyses = state['analyses']
    analyzed_urls = set(state['analyzed_documents'])

    new_documents = [
        document for document in state['documents']
        if document.get('url') not in analyzed_urls
    ]

    if not new_documents:
        return {}

    new_analyses = []

    for subquestion in state['plan'].subquestions:
        analysis = run_analysis_agent(
            new_documents,
            subquestion
        )
        new_analyses.append(analysis)

    analyzed_urls.update(
        document.get('url')
        for document in new_documents
        if document.get('url')
    )

    return {
        'analyses': previous_analyses + new_analyses,
        'analyzed_documents': list(analyzed_urls)
    }

def verification_node(state: ResearchState):
    facts = []
    for analysis in state['analyses']:
        facts.extend(analysis.facts)
        
    previous_res = (
        state['verification'].results if state['verification'] is not None
        else []
    )
    
    verified_statements = {
        ' '.join(result.original_statement.lower().split())
        for result in previous_res
    }
    
    new_facts = [
        fact for fact in facts
        if ' '.join(fact.statement.lower().split())
        not in verified_statements
    ]
    
    if not new_facts:
        return {}
    
    new_verification = run_verification_agent(new_facts)
    all_results = previous_res + new_verification.results
    
    verification = VerificationSummary(
        results=all_results,
        total_facts=len(all_results),
        verified_count=sum(r.status == 'verified' for r in all_results),
        partially_verified_count=sum(r.status == 'partially_verified' for r in all_results),
        unverified_count=sum(r.status == 'unverified' for r in all_results),
        contradicted_count=sum(r.status == 'contradicted' for r in all_results),
        insufficient_sources_count=sum(r.status == 'insufficient_sources' for r in all_results)
    )

    return {'verification': verification}

def self_correction_node(state: ResearchState):
    evaluation = evaluate_research(
        state['plan'].subquestions,
        state['analyses'],
        state['verification']
    )
    return {'evaluation': evaluation}

MAX_ITERATIONS = 3
def should_continue(state: ResearchState):
    if state['evaluation'].is_complete:
        return 'report'
    if state['iteration_count'] >= MAX_ITERATIONS:
            return 'report'
    return 'additional_search'

def additional_search_node(state: ResearchState):
    queries = []
    for evaluation in state['evaluation'].evaluations:
        if evaluation.status == 'insufficient':
            queries.extend(evaluation.additional_queries)
    new_results = run_search_agent(state['topic'], queries)
    all_results = state['search_results'] + new_results
    return {
        'search_results': all_results,
        'iteration_count': state['iteration_count'] + 1
    }

def report_node(state: ResearchState):
    report = run_report_agent(state['topic'], state['analyses'], state['verification'])
    return {'report': report}

def build_workflow():
    workflow = StateGraph(ResearchState)
    
    workflow.add_node('planner', planner_node)
    workflow.add_node('search', search_node)
    workflow.add_node('extraction', extraction_node)
    workflow.add_node('analysis', analysis_node)
    workflow.add_node('verification', verification_node)
    workflow.add_node('self_correction', self_correction_node)
    workflow.add_node('additional_search', additional_search_node)
    workflow.add_node('report', report_node)
    
    workflow.add_edge(START, 'planner')
    workflow.add_edge('planner', 'search')
    workflow.add_edge('search', 'extraction')
    workflow.add_edge('extraction', 'analysis')
    workflow.add_edge('analysis', 'verification')
    workflow.add_edge('verification', 'self_correction')
    workflow.add_conditional_edges(
        'self_correction',
        should_continue,
        {
            'report': 'report',
            'additional_search': 'additional_search'
        }
    )
    workflow.add_edge('additional_search', 'extraction')
    workflow.add_edge('report', END)
    return workflow.compile()
