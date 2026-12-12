import os
from pathlib import Path
from typing import Any
import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)

GOOGLE_BOOKS_URL = "https://www.googleapis.com/books/v1/volumes"
DEFAULT_USER_AGENT = "BookJournalApp/1.0 (personal reading tracker)"


def _build_cover_url(volume_info: dict[str, Any]) -> str:
    image_links = volume_info.get("imageLinks") or {}
    cover_url = image_links.get("thumbnail") or image_links.get("smallThumbnail") or ""
    if cover_url.startswith("http://"):
        cover_url = "https://" + cover_url[len("http://"):]
    return cover_url


def _extract_page_count(volume_info: dict[str, Any]) -> int | None:
    raw_pages = volume_info.get("pageCount")
    if isinstance(raw_pages, int) and raw_pages > 0:
        return raw_pages
    return None


def _extract_year(volume_info: dict[str, Any]) -> int | None:
    pub_date = str(volume_info.get("publishedDate") or "").strip()
    if len(pub_date) >= 4 and pub_date[:4].isdigit():
        return int(pub_date[:4])
    return None


def _extract_isbn(volume_info: dict[str, Any]) -> str:
    identifiers = volume_info.get("industryIdentifiers") or []
    for preferred in ("ISBN_13", "ISBN_10"):
        for ident in identifiers:
            if ident.get("type") == preferred and ident.get("identifier"):
                return str(ident["identifier"]).strip()
    for ident in identifiers:
        if ident.get("identifier"):
            return str(ident["identifier"]).strip()
    return ""


def search_books(query: str, limit: int = 10, timeout: float = 10.0) -> list[dict[str, Any]]:
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        return []

    load_dotenv(BASE_DIR / ".env", override=True)
    params: dict[str, Any] = {
        "q": cleaned_query,
        "maxResults": max(1, min(limit, 25)),
    }
    api_key = os.getenv("GOOGLE_BOOKS_API_KEY", "").strip()
    if api_key:
        params["key"] = api_key

    headers = {"User-Agent": DEFAULT_USER_AGENT}

    try:
        response = requests.get(
            GOOGLE_BOOKS_URL,
            params=params,
            headers=headers,
            timeout=timeout,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        print("Google Books API error:", exc)
        return []

    items = payload.get("items") or []
    results: list[dict[str, Any]] = []

    for item in items:
        volume_id = item.get("id")
        volume_info = item.get("volumeInfo") or {}
        title = (volume_info.get("title") or "").strip()
        if not volume_id or not title:
            continue

        authors_list = volume_info.get("authors") or []
        authors_str = ", ".join(str(name).strip() for name in authors_list if str(name).strip())

        results.append(
            {
                "external_id": f"gb:{volume_id}",
                "title": title,
                "authors": authors_str,
                "cover_url": _build_cover_url(volume_info),
                "page_count": _extract_page_count(volume_info),
                "first_publish_year": _extract_year(volume_info),
                "isbn": _extract_isbn(volume_info),
            }
        )

    return results
