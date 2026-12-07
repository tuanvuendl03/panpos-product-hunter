# PanPos Product Hunter (Standalone Lightweight Server)

Phiên bản tách riêng chỉ chứa chức năng **Săn sản phẩm (Product Hunter V4, 1688 Laos Hunter, Laos Ads Intelligence, Product DNA)** — đã loại bỏ hoàn toàn `torch`, `open-clip-torch`, `faiss-cpu` và `panpos_search.db` (4.4 GB) để đẩy lên VPS/Server siêu nhẹ (~150–200 MB).

## Chạy nhanh bằng Docker

```bash
cp .env.example .env
# Điền GEMINI_API_KEY vào .env (hoặc nhập trực tiếp trên giao diện web)
docker compose up -d --build
```

Truy cập:
- **Giao diện Web Săn Sản Phẩm**: `http://<IP_SERVER>:8000/`
- **API Docs**: `http://<IP_SERVER>:8000/docs`
- **Health Check**: `http://<IP_SERVER>:8000/health`

## Chạy trực tiếp bằng Python

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
