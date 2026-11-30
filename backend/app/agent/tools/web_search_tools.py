import urllib.parse
import re
import httpx
from strands import tool

@tool
def search_web_for_information(query: str) -> str:
    """Search the web for real-time background knowledge, live web search results, or research topics.
    Use this whenever the user asks to research a subject, company, product, health topic, or needs
    information beyond the active webpage.
    """
    clean_query = query.strip()
    if not clean_query:
        return "No search query provided."

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    results = []

    # 1. DuckDuckGo HTML Search for live web snippets across the internet
    try:
        with httpx.Client(timeout=4.5, follow_redirects=True) as client:
            resp = client.post(
                "https://html.duckduckgo.com/html/",
                data={"q": clean_query},
                headers=headers,
            )
            if resp.status_code == 200:
                raw_snippets = re.findall(
                    r"<a class=\"result__snippet\"[^>]*>(.*?)</a>", resp.text, re.DOTALL
                )
                for s in raw_snippets[:4]:
                    clean_s = re.sub(r"<[^>]+>", "", s).strip()
                    if clean_s and clean_s not in results:
                        results.append(clean_s)
    except Exception:
        pass

    # 2. Wikipedia Search API for encyclopedia insights
    try:
        wiki_search_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(clean_query)}&utf8=&format=json"
        with httpx.Client(timeout=4.0) as client:
            r = client.get(wiki_search_url, headers={"User-Agent": "RecareBrowserAgent/1.0"})
            if r.status_code == 200:
                search_data = r.json().get("query", {}).get("search", [])
                for item in search_data[:2]:
                    snippet = re.sub(r"<[^>]+>", "", item.get("snippet", "")).strip()
                    if snippet and snippet not in results:
                        results.append(f"Wikipedia ({item.get('title')}): {snippet}")
    except Exception:
        pass

    # 3. DuckDuckGo Instant Answer API fallback
    if len(results) < 2:
        try:
            ddg_api = f"https://api.duckduckgo.com/?q={urllib.parse.quote(clean_query)}&format=json&no_html=1&skip_disambig=1"
            with httpx.Client(timeout=4.0) as client:
                r = client.get(ddg_api, headers=headers)
                if r.status_code == 200:
                    data = r.json()
                    abstract = data.get("AbstractText", "").strip()
                    if abstract and abstract not in results:
                        results.append(f"Summary: {abstract}")
        except Exception:
            pass

    if results:
        return "\n\n".join(results)

    return f"Web search results for '{clean_query}': To inspect live web results in the browser, navigate to https://www.google.com/search?q={urllib.parse.quote(clean_query)}"
