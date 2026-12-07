# -*- coding: utf-8 -*-
"""TikTok Thailand & Laos creative and viral media discovery adapter."""

import urllib.parse
from typing import Dict, Any, List, Optional
from laos_ads.sources.base import SourceAdapter


class TikTokAdapter(SourceAdapter):
    name = "tiktok"
    description = "TikTok Thailand & Laos Viral Video Discovery"

    def __init__(self):
        super().__init__()
        self.is_available = True
        self.status_reason = "TikTok Search Generator & Public Video Discovery Ready"

    def check_status(self) -> Dict[str, Any]:
        return {
            "status": "ok",
            "name": "TikTok Thailand & Laos",
            "message": self.status_reason,
            "backend": "TikTok Search Router"
        }

    def get_search_url(self, keyword_th: str) -> str:
        """Generate direct TikTok Thailand search URL."""
        encoded = urllib.parse.quote(keyword_th)
        return f"https://www.tiktok.com/search?q={encoded}"

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        url = self.get_search_url(query)
        return [{
            "platform": "TikTok Thailand",
            "keyword_th": query,
            "search_url": url,
            "recommended_hashtags": ["#ของใช้ในบ้าน", "#ของดีบอกต่อ", "#รีวิวของใช้", "#tiktokป้ายยา"]
        }]

    def fetch(self, url: str) -> Optional[str]:
        return f"TikTok Media URL: {url}"
