# -*- coding: utf-8 -*-
"""Facebook Ads Library & Page Discovery Adapter."""

import urllib.parse
from typing import Dict, Any, List, Optional
from laos_ads.sources.base import SourceAdapter


class FacebookAdapter(SourceAdapter):
    name = "facebook"
    description = "Facebook Ads Library & Page Discovery for Laos"

    def __init__(self):
        super().__init__()
        self.is_available = True
        self.status_reason = "Facebook Ads Library Public Search Interface"

    def check_status(self) -> Dict[str, Any]:
        return {
            "status": "ok",
            "name": "Facebook Ads Library (Laos)",
            "message": self.status_reason,
            "backend": "Meta Ads Library Router"
        }

    def get_ads_library_url(self, query: str, country: str = "LA") -> str:
        """Generate direct Facebook Ads Library URL for Laos market."""
        encoded = urllib.parse.quote(query)
        return f"https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country={country}&q={encoded}&search_type=keyword_unordered&media_type=all"

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        url = self.get_ads_library_url(query)
        return [{
            "platform": "Facebook Ads Library (Laos)",
            "query": query,
            "search_url": url,
            "country": "LA"
        }]

    def fetch(self, url: str) -> Optional[str]:
        return f"Facebook Source URL: {url}"
