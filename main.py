import uvicorn
from threadpoolctl import threadpool_limits

from clip import CLIP
from database import load_gallery
from web.web_app import create_app


def main():
    model = CLIP()
    with threadpool_limits(limits=4, user_api="blas"):
        rows, image_features, text_features = load_gallery(model)
        app = create_app(model, rows, image_features, text_features)
        uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
