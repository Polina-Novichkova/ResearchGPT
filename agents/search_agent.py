from services.search_service import search_multiple_queries

def run_search_agent(
    topic: str,
    subquestions: list[str],
    include_topic: bool = True
):
    queries = ([topic] if include_topic else []) + subquestions
    return search_multiple_queries(queries)
