import os

from tavily import TavilyClient

from backend.config.settings import TAVILY_API_KEY


# Initialize Tavily client
if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing from the .env file")

tavily_client = TavilyClient(
    api_key=TAVILY_API_KEY
)


def search_web(query: str, max_results: int = 5) -> dict:
    """
    Search the internet using Tavily.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    try:
        response = tavily_client.search(
            query=query.strip(),
            max_results=max_results,
            search_depth="basic"
        )

        results = []

        for item in response.get("results", []):
            results.append({
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("content"),
                "score": item.get("score")
            })

        return {
            "query": query,
            "results": results
        }

    except Exception as e:
        raise RuntimeError(
            "Argus could not complete the web search."
        ) from e