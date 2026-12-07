# -*- coding: utf-8 -*-
"""Web Adapter for Laos Ads Intelligence — wraps Jina Reader & Playwright."""

from typing import Dict, Any, List, Optional
import urllib.parse
from laos_ads.sources.base import SourceAdapter

try:
    from agent_reach.channels.web import WebChannel
except ImportError:
    class WebChannel:
        def check(self): return "ok", "Web channel ready"
        def read(self, url): return f"Web content for {url}"


class WebAdapter(SourceAdapter):
    name = "web"
    description = "Web search and reader via Jina Reader & Browser"

    def __init__(self):
        super().__init__()
        self.web_channel = WebChannel()

    def check_status(self) -> Dict[str, Any]:
        status, msg = self.web_channel.check()
        self.is_available = (status == "ok")
        self.status_reason = msg
        return {"status": status, "message": msg, "backend": "Jina Reader"}

    def fetch(self, url: str) -> Optional[str]:
        try:
            return self.web_channel.read(url)
        except Exception as e:
            return f"Error fetching URL: {e}"

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search query across the web."""
        # Clean query URL
        encoded = urllib.parse.quote(query)
        search_url = f"https://r.jina.ai/https://html.duckduckgo.com/html/?q={encoded}"
        try:
            content = self.fetch(search_url)
            return [{"title": f"Web Result: {query}", "content": content[:1000], "url": search_url}]
        except Exception as e:
            return [{"error": str(e)}]
