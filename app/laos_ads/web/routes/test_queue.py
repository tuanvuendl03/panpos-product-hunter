# -*- coding: utf-8 -*-
"""Test Queue API routes for queuing products for ad testing."""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from laos_ads.web.db import WebDatabase
from laos_ads.web.schemas import QueueItemCreate

router = APIRouter(prefix="/api/test-queue", tags=["Test Queue"])


@router.get("")
def get_test_queue():
    db = WebDatabase()
    queue = db.get_queue()
    return {
        "items": queue,
        "count": len(queue),
        "capacity_limit": 20
    }


@router.post("")
def add_product_to_queue(item: QueueItemCreate):
    db = WebDatabase()
    queue_id = db.add_to_queue(item.model_dump())
    return {
        "status": "success",
        "queue_id": queue_id,
        "message": f"Added '{item.product_name}' to Test Queue"
    }


@router.delete("/{queue_id}")
def remove_product_from_queue(queue_id: int):
    db = WebDatabase()
    success = db.remove_from_queue(queue_id)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found in test queue")
    return {"status": "success", "message": "Item removed from test queue"}


@router.delete("")
def clear_test_queue():
    db = WebDatabase()
    db.clear_queue()
    return {"status": "success", "message": "Test queue cleared"}
