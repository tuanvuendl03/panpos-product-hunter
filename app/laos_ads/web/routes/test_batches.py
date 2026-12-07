# -*- coding: utf-8 -*-
"""Test Batches and Ads Metrics tracking API routes."""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from laos_ads.web.db import WebDatabase
from laos_ads.web.schemas import BatchCreateRequest, AdsMetricsUpdateRequest, ProductStatusUpdateRequest

router = APIRouter(prefix="/api/test-batches", tags=["Test Batches"])


@router.get("")
def list_test_batches():
    db = WebDatabase()
    batches = db.list_batches()
    return {"batches": batches, "total": len(batches)}


@router.post("")
def create_test_batch(req: BatchCreateRequest):
    db = WebDatabase()
    queue = db.get_queue()
    if not queue:
        raise HTTPException(status_code=400, detail="Cannot create test batch with an empty Test Queue. Add products first.")

    batch_id = db.create_batch(req.model_dump(), queue)
    if req.clear_queue:
        db.clear_queue()

    return {
        "status": "success",
        "batch_id": batch_id,
        "product_count": len(queue),
        "message": f"Successfully created Test Batch #{batch_id} with {len(queue)} products."
    }


@router.get("/{batch_id}")
def get_batch_detail(batch_id: int):
    db = WebDatabase()
    batch = db.get_batch_detail(batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail=f"Test batch #{batch_id} not found")
    return batch


@router.post("/{batch_id}/metrics/{product_id}")
def update_product_ads_metrics(batch_id: int, product_id: int, metrics: AdsMetricsUpdateRequest):
    db = WebDatabase()
    batch = db.get_batch_detail(batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail=f"Test batch #{batch_id} not found")

    success = db.update_product_metrics(product_id, metrics.model_dump())
    if not success:
        raise HTTPException(status_code=400, detail="Failed to update metrics")

    return {
        "status": "success",
        "message": f"Updated Ads metrics for test product #{product_id}",
        "metrics": metrics.model_dump()
    }


@router.post("/{batch_id}/winner/{product_id}")
def mark_product_winner_status(batch_id: int, product_id: int, status_req: ProductStatusUpdateRequest):
    valid_statuses = ["WINNER", "CONTINUE", "KILL", "IN_TEST"]
    if status_req.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status '{status_req.status}'. Must be one of {valid_statuses}")

    db = WebDatabase()
    success = db.mark_product_status(product_id, status_req.status)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to update status")

    return {
        "status": "success",
        "product_id": product_id,
        "new_status": status_req.status,
        "message": f"Product #{product_id} marked as {status_req.status}"
    }
