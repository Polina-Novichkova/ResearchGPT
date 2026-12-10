
from core.state import ResearchState
from agents.planner_agent import create_research_plan
from agents.search_agent import run_search_agent
from agents.extraction_agent import run_extraction_agent
from agents.analysis_agent import run_analysis_agent
from agents.report_agent import run_report_agent
from agents.verification_agent import run_verification_agent, VerificationSummary
from langgraph.graph import StateGraph, START, END
import time


def log_duration(stage: str, start_time: float):
    duration = time.perf_counter() - start_time
    print(f"⏱️ {stage}: {duration:.2f} сек.")


def planner_node(state: ResearchState):
    start_time = time.perf_counter()
    plan = create_research_plan(state['topic'])
    log_duration('Planner', start_time)
    return {'plan': plan}


def search_node(state: ResearchState):
    start_time = time.perf_counter()
    results = run_search_agent(
        state['topic'],
        state['plan'].subquestions
    )
    log_duration('Search', start_time)
    print(f"Найдено ссылок: {len(results)}")
    return {'search_results': results}


def extraction_node(state: ResearchState):
    start_time = time.perf_counter()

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
        log_duration('Extraction', start_time)
        print('Новых ссылок для обработки нет')
        return {}

    new_documents = run_extraction_agent(new_results)
    log_duration('Extraction', start_time)
    print(f'Извлечено документов: {len(new_documents)}')

    return {'documents': state['documents'] + new_documents}


def analysis_node(state: ResearchState):
    start_time = time.perf_counter()

    new_documents = [
        document for document in state['documents']
        if document.get('url') not in set(state['analyzed_documents'])
    ]

    if not new_documents:
        log_duration('Analysis', start_time)
        print('Новых документов для анализа нет')
        return {}

    analysis = run_analysis_agent(
        new_documents,
        state['plan'].subquestions
    )

    analyzed_urls = set(state['analyzed_documents'])
    analyzed_urls.update(
        document.get('url')
        for document in new_documents
        if document.get('url')
    )

    log_duration('Analysis', start_time)
    print('Анализ завершён')

    return {
        'analyses': state['analyses'] + [analysis],
        'analyzed_documents': list(analyzed_urls)
    }


def verification_node(state: ResearchState):
    start_time = time.perf_counter()
    facts = []

    for analysis in state['analyses']:
        facts.extend(analysis.facts)

    previous_results = (
        state['verification'].results
        if state['verification'] is not None
        else []
    )

    verified_statements = {
        ' '.join(result.original_statement.lower().split())
        for result in previous_results
    }

    new_facts = [
        fact for fact in facts
        if ' '.join(fact.statement.lower().split())
        not in verified_statements
    ]

    if new_facts:
        new_verification = run_verification_agent(new_facts)
        all_results = previous_results + new_verification.results
    else:
        all_results = previous_results

    verification = VerificationSummary(
        results=all_results,
        total_facts=len(all_results),
        verified_count=sum(r.status == 'verified' for r in all_results),
        partially_verified_count=sum(r.status == 'partially_verified' for r in all_results),
        unverified_count=sum(r.status == 'unverified' for r in all_results),
        contradicted_count=sum(r.status == 'contradicted' for r in all_results),
        insufficient_sources_count=sum(r.status == 'insufficient_sources' for r in all_results)
    )

    log_duration('Verification', start_time)
    print(f'Проверено фактов: {len(all_results)}')

    return {'verification': verification}


def report_node(state: ResearchState):
    start_time = time.perf_counter()

    report = run_report_agent(
        state['topic'],
        state['analyses'],
        state['verification']
    )

    log_duration('Report', start_time)
    print(f'Размер отчёта: {len(report)} символов')

    return {'report': report}


def build_workflow():
    workflow = StateGraph(ResearchState)

    workflow.add_node('planner', planner_node)
    workflow.add_node('search', search_node)
    workflow.add_node('extraction', extraction_node)
    workflow.add_node('analysis', analysis_node)
    workflow.add_node('verification', verification_node)
    workflow.add_node('report', report_node)

    workflow.add_edge(START, 'planner')
    workflow.add_edge('planner', 'search')
    workflow.add_edge('search', 'extraction')
    workflow.add_edge('extraction', 'analysis')
    workflow.add_edge('analysis', 'verification')
    workflow.add_edge('verification', 'report')
    workflow.add_edge('report', END)

    return workflow.compile()
