# -*- coding: utf-8 -*-
"""
Module xử lý và chuẩn hóa ảnh thống nhất cho PanPOS AI Lens.
Hỗ trợ giải mã: AVIF, HEIF/HEIC, WebP, PNG, JPEG, BMP, TIFF.
Đảm bảo:
- Chuẩn hóa ảnh đầu ra sang RGB (xử lý kênh Alpha composite nền trắng)
- Kiểm tra tính toàn vẹn của dữ liệu ảnh (image.load())
- Kiểm tra kích thước tối đa (chống DoS / Decompression Bomb)
- Tải ảnh HTTP an toàn với timeout, stream chunks, và lọc Content-Type
- Không ghi log thông tin xác thực, token, cookie
"""

import io
import os
import logging
from typing import Union, Optional
import requests
from PIL import Image, ImageOps, UnidentifiedImageError

logger = logging.getLogger(__name__)

# Đăng ký plugin giải mã HEIF/AVIF cho Pillow
_HEIF_REGISTERED = False
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    _HEIF_REGISTERED = True
    logger.info("pillow_heif registered successfully (AVIF/HEIF support enabled).")
except ImportError:
    logger.warning("pillow_heif not installed. AVIF and HEIF decoding will not be supported.")
except Exception as e:
    logger.warning(f"Failed to register pillow_heif opener: {e}")


# ==================== EXCEPTIONS ====================

class ImageProcessingError(Exception):
    """Lớp cơ sở cho lỗi xử lý hình ảnh."""
    pass

class ImageFetchError(ImageProcessingError):
    """Lỗi khi tải ảnh từ đường dẫn mạng HTTP/HTTPS."""
    pass

class ImageDecodeError(ImageProcessingError):
    """Lỗi khi giải mã định dạng ảnh hoặc ảnh bị hỏng."""
    pass

class ImageSizeLimitError(ImageProcessingError):
    """Dữ liệu ảnh vượt quá giới hạn kích thước cho phép."""
    pass


# ==================== CONSTANTS ====================

DEFAULT_MAX_IMAGE_BYTES = 25 * 1024 * 1024  # 25 MB
DEFAULT_TIMEOUT_SECONDS = 15
DEFAULT_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

BLOCKED_CONTENT_TYPES = {
    "text/html",
    "text/plain",
    "application/json",
    "application/xml",
    "text/xml",
}


# ==================== CORE FUNCTIONS ====================

def fetch_image_bytes(
    image_url: str,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    max_bytes: int = DEFAULT_MAX_IMAGE_BYTES
) -> bytes:
    """
    Tải an toàn dữ liệu nhị phân của ảnh từ HTTP/HTTPS.
    - Kiểm tra URL hợp lệ
    - Giới hạn Content-Length và kích thước tải về
    - Chặn các phản hồi dạng HTML/JSON (lỗi 404 trang web, token hết hạn...)
    - Xử lý timeout và mạng chập chờn
    - Không để lộ token/cookie trong thông điệp lỗi
    """
    if not image_url or not isinstance(image_url, str):
        raise ImageFetchError("URL ảnh không hợp lệ hoặc rỗng.")

    clean_url = image_url.strip()
    if not clean_url.startswith(("http://", "https://")):
        raise ImageFetchError(f"Giao thức URL không được hỗ trợ (chỉ chấp nhận http/https): {clean_url[:30]}...")

    headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8"
    }

    try:
        with requests.get(clean_url, headers=headers, timeout=timeout, stream=True) as resp:
            if resp.status_code != 200:
                raise ImageFetchError(f"HTTP Status {resp.status_code}")

            # Kiểm tra Content-Type
            content_type = (resp.headers.get("content-type") or "").split(";")[0].strip().lower()
            if content_type in BLOCKED_CONTENT_TYPES:
                raise ImageFetchError(f"Phản hồi không phải là ảnh hợp lệ (Content-Type: {content_type})")

            # Kiểm tra Content-Length nếu có thông báo từ header
            content_length_header = resp.headers.get("content-length")
            if content_length_header and content_length_header.isdigit():
                content_len = int(content_length_header)
                if content_len > max_bytes:
                    raise ImageSizeLimitError(f"Kích thước ảnh ({content_len} bytes) vượt quá giới hạn cho phép ({max_bytes} bytes).")

            # Đọc dữ liệu theo chunks để kiểm soát bộ nhớ
            chunks = []
            downloaded = 0
            for chunk in resp.iter_content(chunk_size=65536):
                if chunk:
                    downloaded += len(chunk)
                    if downloaded > max_bytes:
                        raise ImageSizeLimitError(f"Dữ liệu tải về vượt quá giới hạn tối đa ({max_bytes} bytes).")
                    chunks.append(chunk)

            data = b"".join(chunks)
            if len(data) == 0:
                raise ImageFetchError("Dữ liệu ảnh nhận về bị rỗng (0 bytes).")

            return data

    except requests.exceptions.Timeout:
        raise ImageFetchError(f"Hết thời gian chờ kết nối (Timeout {timeout}s)")
    except requests.exceptions.RequestException as re:
        raise ImageFetchError(f"Lỗi kết nối HTTP: {re.__class__.__name__}")
    except (ImageFetchError, ImageSizeLimitError):
        raise
    except Exception as e:
        raise ImageFetchError(f"Lỗi không xác định khi tải ảnh: {str(e)}")


def load_image_to_rgb(
    image_input: Union[bytes, str, io.BytesIO],
    max_size_bytes: int = DEFAULT_MAX_IMAGE_BYTES
) -> Image.Image:
    """
    Đọc và chuẩn hóa ảnh từ bytes, đường dẫn file hoặc BytesIO sang PIL.Image chế độ 'RGB'.
    - Tự động nhận diện AVIF, WebP, PNG, JPEG, HEIF...
    - Gọi image.load() để xác thực toàn vẹn pixel data (chống file bị cắt cụt)
    - Xử lý ảnh trong suốt (RGBA/LA): composite lên nền trắng để tránh bị đen
    - Xử lý xoay theo EXIF orientation nếu có
    """
    if image_input is None:
        raise ImageDecodeError("Dữ liệu ảnh đầu vào là None.")

    stream = None
    should_close_stream = False

    try:
        if isinstance(image_input, bytes):
            if len(image_input) == 0:
                raise ImageDecodeError("Dữ liệu bytes rỗng (0 bytes).")
            if len(image_input) > max_size_bytes:
                raise ImageSizeLimitError(f"Dữ liệu ảnh ({len(image_input)} bytes) vượt quá giới hạn ({max_size_bytes} bytes).")
            stream = io.BytesIO(image_input)
            should_close_stream = True

        elif isinstance(image_input, io.BytesIO):
            stream = image_input
            stream.seek(0)
            data_len = len(stream.getvalue())
            if data_len == 0:
                raise ImageDecodeError("BytesIO stream rỗng (0 bytes).")
            if data_len > max_size_bytes:
                raise ImageSizeLimitError(f"Dữ liệu ảnh trong stream vượt quá giới hạn ({max_size_bytes} bytes).")

        elif isinstance(image_input, str):
            if not os.path.exists(image_input):
                raise ImageDecodeError(f"Không tìm thấy file ảnh tại đường dẫn: {image_input}")
            file_size = os.path.getsize(image_input)
            if file_size == 0:
                raise ImageDecodeError(f"File ảnh rỗng (0 bytes): {image_input}")
            if file_size > max_size_bytes:
                raise ImageSizeLimitError(f"File ảnh vượt quá giới hạn ({file_size} > {max_size_bytes} bytes).")
            stream = open(image_input, "rb")
            should_close_stream = True

        else:
            raise ImageDecodeError(f"Kiểu dữ liệu đầu vào không được hỗ trợ: {type(image_input)}")

        try:
            image = Image.open(stream)
            # Nạp toàn bộ pixel data vào RAM để kiểm tra dữ liệu có bị corrupt / truncated không
            image.load()
        except UnidentifiedImageError as uie:
            raise ImageDecodeError(f"Không nhận diện được định dạng ảnh: {uie}")
        except (OSError, ValueError) as oe:
            raise ImageDecodeError(f"Dữ liệu ảnh bị hỏng hoặc không hoàn chỉnh: {oe}")

        # Chuẩn hóa hướng xoay EXIF nếu có
        try:
            image = ImageOps.exif_transpose(image)
        except Exception:
            pass

        # Chuẩn hóa sang không gian màu RGB
        if image.mode == "RGB":
            return image

        # Xử lý ảnh có kênh trong suốt (Alpha): RGBA hoặc LA hoặc Palette có transparency
        if image.mode in ("RGBA", "LA") or ("transparency" in image.info):
            rgba_image = image.convert("RGBA")
            # Tạo nền trắng với cùng kích thước
            background = Image.new("RGB", rgba_image.size, (255, 255, 255))
            background.paste(rgba_image, mask=rgba_image.split()[3])  # Kênh Alpha làm mask
            return background

        # Các hệ màu khác (Grayscale 'L', Palette 'P', CMYK, etc.)
        return image.convert("RGB")

    finally:
        if should_close_stream and stream is not None:
            try:
                stream.close()
            except Exception:
                pass


def fetch_and_load_rgb(
    image_url: str,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    max_bytes: int = DEFAULT_MAX_IMAGE_BYTES
) -> Image.Image:
    """Hàm tiện ích kết hợp tải ảnh HTTP và giải mã chuẩn hóa sang RGB."""
    img_bytes = fetch_image_bytes(image_url, timeout=timeout, max_bytes=max_bytes)
    return load_image_to_rgb(img_bytes, max_size_bytes=max_bytes)
