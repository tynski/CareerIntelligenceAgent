"""Just Join IT collector using public candidate API."""

import logging
from collections.abc import Iterator
from typing import Any

import requests

from agent.collectors.base import BaseCollector
from agent.models import Listing

logger = logging.getLogger(__name__)


class JustJoinITCollector(BaseCollector):
    source_name = "justjoin_it"
    BASE_URL = "https://justjoin.it/api/candidate-api/offers"

    CATEGORY_LIMIT = 50
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko)",
        "Accept": "application/json",
    }

    def __init__(self, categories: list[str] | None = None, timeout: int = 15):
        self.categories = categories or ["data", "python", "devops"]
        self.timeout = timeout

    @staticmethod
    def _format_salary(employment_types: list[dict[str, Any]]) -> str | None:
        if not employment_types:
            return None
        parts = []
        for emp in employment_types:
            emp_type = emp.get("type", "")
            currency = emp.get("currency", "PLN")
            from_val = emp.get("from")
            to_val = emp.get("to")
            if from_val and to_val:
                parts.append(f"{int(from_val):,} - {int(to_val):,} {currency} ({emp_type})")
            elif from_val:
                parts.append(f"from {int(from_val):,} {currency} ({emp_type})")
            elif to_val:
                parts.append(f"up to {int(to_val):,} {currency} ({emp_type})")
        return ", ".join(parts) if parts else None

    @staticmethod
    def normalize(item: dict[str, Any]) -> Listing:
        slug = item.get("slug") or item.get("guid") or ""
        title = item.get("title", "").strip()
        company = item.get("companyName", "").strip()
        city = item.get("city", "").strip()
        workplace_type = (item.get("workplaceType") or "").lower()
        is_remote = workplace_type in ["remote", "partly_remote"]

        emp_types = item.get("employmentTypes", [])
        work_type_list = [e.get("type") for e in emp_types if e.get("type")]
        work_type = ", ".join(sorted(set(work_type_list))) if work_type_list else None
        salary = JustJoinITCollector._format_salary(emp_types)

        req_skills = [s.get("name") for s in item.get("requiredSkills", []) if s.get("name")]
        nice_skills = [s.get("name") for s in item.get("niceToHaveSkills", []) if s.get("name")]
        desc_parts = []
        if req_skills:
            desc_parts.append("Required: " + ", ".join(req_skills))
        if nice_skills:
            desc_parts.append("Nice to have: " + ", ".join(nice_skills))
        description = "\n".join(desc_parts)

        url = f"https://justjoin.it/offers/{slug}" if slug else ""
        posted_at = item.get("publishedAt") or item.get("lastPublishedAt") or ""

        return Listing(
            id=slug,
            source=JustJoinITCollector.source_name,
            title=title,
            company=company,
            location=city,
            remote=is_remote,
            work_type=work_type,
            salary=salary,
            description=description,
            url=url,
            posted_at=posted_at,
        )

    def _fetch_page(self, category: str, offset: int, count: int) -> tuple[list, int | None]:
        response = requests.get(
            self.BASE_URL,
            headers=self.HEADERS,
            params={"categories": category, "from": offset, "itemsCount": count},
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if isinstance(payload, list):
            return payload, None
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
            raise ValueError("Invalid offers payload")
        meta = payload.get("meta") or {}
        if meta.get("from", offset) != offset:
            raise ValueError("Unexpected page offset")
        return payload["data"], (meta.get("next") or {}).get("cursor")

    def _category_items(self, category: str) -> Iterator[dict[str, Any]]:
        offset = 0
        remaining = self.CATEGORY_LIMIT
        while remaining:
            try:
                items, cursor = self._fetch_page(category, offset, remaining)
            except (requests.RequestException, ValueError, AttributeError) as exc:
                logger.warning("JustJoinIT %s at offset %d failed: %s", category, offset, exc)
                return
            yield from items[:remaining]
            remaining -= min(remaining, len(items))
            if not items or not remaining or cursor is None:
                return
            if type(cursor) is not int or cursor <= offset:
                logger.warning("JustJoinIT %s returned an invalid cursor", category)
                return
            offset = cursor

    def collect(self) -> list[Listing]:
        listings: dict[str, Listing] = {}
        for category in self.categories:
            for item in self._category_items(category):
                try:
                    listing = self.normalize(item)
                    if listing.id:
                        listings.setdefault(listing.id, listing)
                except (AttributeError, TypeError, ValueError, OverflowError) as exc:
                    logger.warning(
                        "Skipping malformed JustJoinIT %s offer: %s", category, type(exc).__name__
                    )
        return list(listings.values())
