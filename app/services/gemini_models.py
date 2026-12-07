"""Gemini model discovery and explicit image/JSON connectivity checks."""
import base64
import io
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from PIL import Image

BASE = "https://generativelanguage.googleapis.com/v1beta"
VERTEX_EXPRESS_BASE = "https://aiplatform.googleapis.com/v1/publishers/google"
VERTEX_EXPRESS_MODELS = [
    ("gemini-3.5-flash-lite", "Gemini 3.5 Flash-Lite (Vertex Express)"),
    ("gemini-2.5-flash-lite", "Gemini 2.5 Flash-Lite (Vertex Express)"),
    ("gemini-2.5-flash", "Gemini 2.5 Flash (Vertex Express)"),
    ("gemini-2.5-pro", "Gemini 2.5 Pro (Vertex Express)"),
    ("gemini-2.0-flash", "Gemini 2.0 Flash (Vertex Express)"),
    ("gemini-2.0-flash-lite", "Gemini 2.0 Flash-Lite (Vertex Express)"),
]
CHECKS = {}


def is_vertex_express_key(key):
    return str(key or "").strip().startswith("AQ.")


class GeminiAPIError(ValueError):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)


def normalize_model(model):
    model = str(model or "").removeprefix("models/").strip()
    if not re.fullmatch(r"gemini-[A-Za-z0-9._-]+", model):
        raise ValueError("Tên model Gemini không hợp lệ")
    return model


def request_json(path, key, payload=None):
    key = str(key or "").strip()
    if not key:
        raise GeminiAPIError(401, "Chưa lưu Gemini API Key")
    if is_vertex_express_key(key):
        sep = "&" if "?" in path else "?"
        url = f"{VERTEX_EXPRESS_BASE}{path}{sep}key={urllib.parse.quote(key)}"
        headers = {"Content-Type": "application/json"}
    else:
        url = BASE + path
        headers = {"Content-Type": "application/json", "x-goog-api-key": key}
    req = urllib.request.Request(url,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        messages = {400: "Key hoặc yêu cầu không hợp lệ", 401: "API Key không hợp lệ",
                    403: "Key không có quyền dùng model này", 404: "Model không còn khả dụng với key này",
                    429: "Đã chạm hạn mức hoặc giới hạn tốc độ của Google",
                    503: "Model đang quá tải phía Google; thử lại hoặc chọn model khác"}
        raise GeminiAPIError(exc.code, messages.get(exc.code, f"Google trả lỗi HTTP {exc.code}")) from None
    except (urllib.error.URLError, TimeoutError):
        raise GeminiAPIError(504, "Không kết nối được Gemini hoặc hết thời gian chờ") from None


def list_models(key):
    key = str(key or "").strip()
    if is_vertex_express_key(key):
        return [
            {"id": model_id, "label": label, "status": CHECKS.get((key, model_id), {}).get("status", "unchecked")}
            for model_id, label in VERTEX_EXPRESS_MODELS
        ]
    result, token = [], None
    while True:
        query = {"pageSize": 1000}
        if token:
            query["pageToken"] = token
        data = request_json("/models?" + urllib.parse.urlencode(query), key)
        for model in data.get("models", []):
            name = model.get("name", "").removeprefix("models/")
            if not name.startswith("gemini-") or "generateContent" not in model.get("supportedGenerationMethods", []):
                continue
            if any(word in name.lower() for word in ("tts", "embedding", "image", "audio", "live", "robotics")):
                continue
            result.append({"id": name, "label": model.get("displayName") or name,
                           "status": CHECKS.get((key, name), {}).get("status", "unchecked")})
        token = data.get("nextPageToken")
        if not token:
            return sorted(result, key=lambda row: row["id"], reverse=True)


def test_model(key, model):
    model = normalize_model(model)
    image = io.BytesIO()
    Image.new("RGB", (32, 32), "red").save(image, format="JPEG")
    payload = {"contents": [{"role": "user", "parts": [
        {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(image.getvalue()).decode()}},
        {"text": 'Return only JSON: {"color":"red"} if the image is red.'}]}],
        "generationConfig": {"response_mime_type": "application/json"}}
    try:
        data = request_json(f"/models/{model}:generateContent", key, payload)
        parts = (data.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
        raw = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        parsed = json.loads(raw)
        if parsed.get("color", "").lower() != "red":
            raise ValueError("Không xác nhận được kết quả kiểm tra ảnh/JSON")
        result = {"model": model, "status": "working", "message": "Đã kiểm tra thành công ảnh và JSON; có thể dùng cho Hunter"}
    except GeminiAPIError as exc:
        result = {"model": model, "status": "busy" if exc.code == 503 else "error",
                  "http_code": exc.code, "message": str(exc)}
    except (ValueError, TypeError, AttributeError):
        result = {"model": model, "status": "error", "message": "Model chưa trả về ảnh/JSON theo yêu cầu của Hunter"}
    CHECKS[(key, model)] = result
    return result
