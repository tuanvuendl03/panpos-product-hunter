# -*- coding: utf-8 -*-
"""Winners API route displaying verified test winners and Prediction Alignment."""

from fastapi import APIRouter
from typing import List, Dict, Any
from laos_ads.web.db import WebDatabase

router = APIRouter(prefix="/api/winners", tags=["Winners"])


@router.get("")
def list_verified_winners():
    db = WebDatabase()
    winners = db.list_winners()
    return {
        "winners": winners,
        "total_winners": len(winners),
        "target_c_status": "DATA COLLECTION IN PROGRESS" if winners else "NO CONTROLLED WINNERS RECORDED YET"
    }
