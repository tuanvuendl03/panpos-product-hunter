from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.gemini_models import list_models, test_model, GeminiAPIError
from app.services.gemini_vision_service import get_stored_gemini_key, get_stored_gemini_model, save_stored_gemini_model

router = APIRouter(prefix="/api/hunter/gemini", tags=["Gemini models"])


class ModelRequest(BaseModel):
    model: str = ""
    api_key: str = ""


@router.post("/models")
def available_models(body: ModelRequest):
    try:
        return {"models": list_models(body.api_key.strip() or get_stored_gemini_key()),
                "selected": get_stored_gemini_model()}
    except GeminiAPIError as exc:
        raise HTTPException(status_code=exc.code, detail=str(exc))


@router.post("/test")
def check_model(body: ModelRequest):
    try:
        return test_model(body.api_key.strip() or get_stored_gemini_key(), body.model)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/select")
def select_model(body: ModelRequest):
    try:
        model = save_stored_gemini_model(body.model)
        return {"success": True, "model": model}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
