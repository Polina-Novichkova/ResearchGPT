import time
from tavily import TavilyClient
from core.config import TAVILY_API_KEY
from concurrent.futures import ThreadPoolExecutor
from services.url_utils import normalize_url

def get_search_client():
    return TavilyClient(api_key = TAVILY_API_KEY)

def search_web(query: str, max_res: int = 3) -> dict | None:
    for attempt in range(2):
        try:
            client = get_search_client()
            response = client.search(
                query = query,
                max_results = max_res,
                timeout = 15
            )
            return response
        except Exception as error: 
            print(f'Попытка {attempt + 1} не удалась: {error}')
            if attempt < 1:
                time.sleep(1)
    return None
    
def remove_duplicates(results):
    unique_res = []
    seen_urls = set()
    
    for res in results:
        if not isinstance(res, dict):
            continue

        url = res.get('url', '').strip()
            
        if not url:
            continue
        
        normalized_url = normalize_url(url)
        
        if not normalized_url or normalized_url in seen_urls:
            continue
        
        unique_res.append(res)
        seen_urls.add(normalized_url)
            
    return unique_res


def search_multiple_queries(
    subquestions: list[str],
    max_queries: int | None = None
) -> list[dict]:
    results_by_query = []

    queries = (
        subquestions
        if max_queries is None
        else subquestions[:max_queries]
    )

    with ThreadPoolExecutor(max_workers=3) as executor:
        responses = executor.map(search_web, queries)

        for response in responses:
            if not isinstance(response, dict):
                results_by_query.append([])
                continue

            results = response.get('results')

            if not isinstance(results, list):
                results_by_query.append([])
                continue

            results_by_query.append([
                result for result in results
                if isinstance(result, dict)
            ])

    all_res = []

    max_results = max(
        (len(results) for results in results_by_query),
        default=0
    )

    for i in range(max_results):
        for results in results_by_query:
            if i < len(results):
                all_res.append(results[i])

    return remove_duplicates(all_res)
