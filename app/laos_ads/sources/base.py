# -*- coding: utf-8 -*-
"""Base Source Adapter interface with graceful error handling and status checks."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class SourceAdapter(ABC):
    name: str = "base"
    description: str = "Base source adapter"

    def __init__(self):
        self.is_available: bool = True
        self.status_reason: str = "Ready"

    @abstractmethod
    def check_status(self) -> Dict[str, Any]:
        """Check whether the underlying backend is available."""
        pass

    @abstractmethod
    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search query on the platform."""
        pass

    @abstractmethod
    def fetch(self, url: str) -> Optional[str]:
        """Fetch raw content from a specific URL."""
        pass

    def extract_products(self, data: Any) -> List[Dict[str, Any]]:
        """Normalize platform data into standardized product candidates."""
        return []
