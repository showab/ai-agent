"""
Web Search Tool — Tavily API integration for real-time web search.
"""
import os
from typing import Optional


async def web_search(query: str, max_results: int = 5) -> str:
    """Search the web using Tavily API and return formatted results."""
    api_key = os.getenv("TAVILY_API_KEY", "")

    if not api_key:
        # Fallback: use DuckDuckGo-like free search via httpx
        return await _fallback_search(query, max_results)

    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=api_key)
        response = client.search(query=query, max_results=max_results, search_depth="advanced")

        if not response.get("results"):
            return f"No search results found for: {query}"

        results = []
        for i, result in enumerate(response["results"][:max_results], 1):
            title = result.get("title", "No title")
            url = result.get("url", "")
            content = result.get("content", "No content")
            # Truncate content
            if len(content) > 300:
                content = content[:300] + "..."
            results.append(f"{i}. **{title}**\n   {content}\n   URL: {url}")

        return "\n\n".join(results)

    except ImportError:
        return await _fallback_search(query, max_results)
    except Exception as e:
        return f"Search error: {str(e)}"


async def _fallback_search(query: str, max_results: int = 5) -> str:
    """Fallback search using DuckDuckGo HTML scraping."""
    import httpx
    from bs4 import BeautifulSoup

    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            response = await client.get(
                f"https://html.duckduckgo.com/html/?q={query}",
                headers=headers
            )
            soup = BeautifulSoup(response.text, "html.parser")
            results = soup.select(".result")

            if not results:
                return f"No search results found for: {query}"

            output = []
            for i, result in enumerate(results[:max_results], 1):
                title_el = result.select_one(".result__title")
                snippet_el = result.select_one(".result__snippet")
                link_el = result.select_one(".result__url")

                title = title_el.get_text(strip=True) if title_el else "No title"
                snippet = snippet_el.get_text(strip=True) if snippet_el else "No description"
                link = link_el.get_text(strip=True) if link_el else ""

                output.append(f"{i}. **{title}**\n   {snippet}\n   URL: {link}")

            return "\n\n".join(output) if output else f"No results for: {query}"

    except Exception as e:
        return f"Search unavailable: {str(e)}"
