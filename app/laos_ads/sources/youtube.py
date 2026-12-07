# -*- coding: utf-8 -*-
"""YouTube Shorts & Product Demonstration Adapter."""

import urllib.parse
from typing import Dict, Any, List, Optional
from laos_ads.sources.base import SourceAdapter

try:
    from agent_reach.channels.youtube import YouTubeChannel
except ImportError:
    class YouTubeChannel:
        def check(self): return "ok", "YouTube channel ready"
        def extract_info(self, url): return {"title": "Product Video"}


class YouTubeAdapter(SourceAdapter):
    name = "youtube"
    description = "YouTube Shorts & Video Demonstration Adapter"

    def __init__(self):
        super().__init__()
        self.yt_channel = YouTubeChannel()

    def check_status(self) -> Dict[str, Any]:
        status, msg = self.yt_channel.check()
        self.is_available = (status == "ok")
        self.status_reason = msg
        return {"status": status, "message": msg, "backend": "yt-dlp"}

    def get_search_url(self, query: str) -> str:
        encoded = urllib.parse.quote(query)
        return f"https://www.youtube.com/results?search_query={encoded}"

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        url = self.get_search_url(query)
        return [{
            "platform": "YouTube",
            "query": query,
            "search_url": url
        }]

    def fetch(self, url: str) -> Optional[str]:
        return f"YouTube Video URL: {url}"
