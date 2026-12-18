
import httpx


DEFAULT_HEADERS = {
    "User-Agent": "ProductResearchAgent/1.0",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-IN,en;q=0.9"
}


async def fetch_html(url: str) -> str:
    """
    Fetch HTML content from a permitted webpage.

    Returns:
        str: HTML source code.
    """

    timeout = httpx.Timeout(20.0)

    async with httpx.AsyncClient(
        headers=DEFAULT_HEADERS,
        timeout=timeout,
        follow_redirects=True
    ) as client:

        response = await client.get(url)

        response.raise_for_status()

        content_type = response.headers.get("content-type", "")

        if "text/html" not in content_type.lower():
            raise ValueError(
                f"Expected HTML response, received: {content_type}"
            )

        return response.text
