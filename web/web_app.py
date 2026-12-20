import base64
from io import BytesIO
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image

from database import ROOT
from retrieval import image_to_text, rank_results, text_to_image
from visualization import score_chart

STATIC = Path(__file__).resolve().parent / "static"
MAX_BYTES = 10 * 1024 * 1024


def results(model, scores):
    matches = rank_results(model, scores)
    # 将图表和排名放在同一个响应里，浏览器可以直接显示图片。
    figure = score_chart(scores)
    buffer = BytesIO()
    figure.savefig(buffer, format="png")
    chart = base64.b64encode(buffer.getvalue()).decode("ascii")
    return {"matches": matches, "chart": chart}


def read_upload(file):
    raw = file.file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "请上传不超过 10 MB 的图片")

    with Image.open(BytesIO(raw), formats=["JPEG", "PNG", "WEBP"]) as img:
        w, h = img.size
        if w * h > 25_000_000 or max(w, h) > 50 * min(w, h):
            raise HTTPException(400, "图片尺寸过大或过长，请裁剪后重试")
        img.verify()
    return BytesIO(raw)


def create_app(model, rows, image_features, text_features):
    app = FastAPI(title="图寻")
    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    # 多个请求共用一个模型，避免同时推理和绘图。
    search_lock = Lock()

    @app.get("/")
    def home():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/gallery")
    def gallery():
        return [
            {"id": i, "caption": row.get("caption") or row["text"]}
            for i, row in enumerate(rows, 1)
        ]

    @app.get("/photos/{number}")
    def photo(number: int):
        if not 1 <= number <= len(rows):
            raise HTTPException(404, "没有该编号的图片")
        return FileResponse(ROOT / rows[number - 1]["img"])

    @app.get("/api/text")
    def search_text(q: str):
        q = q.strip()
        if not 1 <= len(q) <= 500:
            raise HTTPException(400, "请输入 1 至 500 个字符")
        with search_lock:
            scores = text_to_image(model, q, image_features)
            return results(model, scores)

    @app.post("/api/image")
    def search_image(file: UploadFile):
        with search_lock:
            try:
                image = read_upload(file)
                scores = image_to_text(model, image, text_features)
            except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as exc:
                raise HTTPException(400, "请上传有效的 JPG、PNG 或 WebP 图片") from exc
            return results(model, scores)

    return app
