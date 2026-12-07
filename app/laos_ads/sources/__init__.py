# -*- coding: utf-8 -*-
"""Source adapters for Laos Ads Intelligence."""

from laos_ads.sources.base import SourceAdapter
from laos_ads.sources.web import WebAdapter
from laos_ads.sources.china import ChinaSupplierAdapter
from laos_ads.sources.tiktok import TikTokAdapter
from laos_ads.sources.facebook import FacebookAdapter
from laos_ads.sources.youtube import YouTubeAdapter

__all__ = [
    "SourceAdapter",
    "WebAdapter",
    "ChinaSupplierAdapter",
    "TikTokAdapter",
    "FacebookAdapter",
    "YouTubeAdapter",
]
