from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()


# ============================================================
# TAVILY SETUP
# ============================================================

tavily = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)


# ============================================================
# WEB SEARCH TOOL
# ============================================================

@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information
    about a given research topic.

    Returns titles, URLs and snippets.
    """

    results = tavily.search(
        query=query,
        max_results=5
    )

    output = []

    for result in results["results"]:

        title = result.get("title", "No title")
        url = result.get("url", "")
        snippet = result.get("snippet", "")

        output.append(
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Snippet: {snippet}\n"
        )

    return "\n----\n".join(output)


# ============================================================
# WEB SCRAPING TOOL
# ============================================================

@tool
def scrape_url(url: str) -> str:
    """
    Fetch a webpage and extract its useful textual content.

    Removes unnecessary HTML elements such as scripts,
    styles, navigation and footer sections.
    """

    try:

        response = requests.get(
            url,
            timeout=10,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 "
                    "(KHTML, like Gecko) "
                    "Chrome/151.0 Safari/537.36"
                )
            }
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Remove unnecessary elements
        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form"
        ]):
            tag.decompose()

        # Extract visible text
        text = soup.get_text(
            separator=" ",
            strip=True
        )

        # Remove excessive whitespace
        text = " ".join(text.split())

        # Limit content to protect LLM context
        return text[:6000]

    except requests.exceptions.RequestException as e:

        return f"Could not fetch URL: {str(e)}"

    except Exception as e:

        return f"Could not scrape URL: {str(e)}"