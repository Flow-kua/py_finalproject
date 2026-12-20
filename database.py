import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "database"


def build_gallery(model, rows):
    # 两个矩阵的第 i 行分别是同一条记录的图片特征和文字特征。
    images = [model.encode_image(ROOT / row["img"]) for row in rows]
    texts = [row["text"] for row in rows]
    return np.concatenate(images, axis=0), model.encode_text(texts)


def gallery_version(source, rows):
    # 即使文件名不变，换过图片也需要重新编码。
    digest = hashlib.sha256(source)
    for row in rows:
        digest.update((ROOT / row["img"]).read_bytes())

    weights = (ROOT / "openclip.npz").stat()
    digest.update(f"{weights.st_size}:{weights.st_mtime_ns}".encode())
    return digest.hexdigest()


def load_gallery(model):
    source = (DATA_DIR / "gallery.json").read_bytes()
    rows = json.loads(source)
    if not rows:
        raise ValueError("图文库至少需要一条记录")

    version = gallery_version(source, rows)
    cache = DATA_DIR / "gallery.npz"
    if cache.exists():
        with np.load(cache, allow_pickle=False) as data:
            if str(data["version"]) == version:
                return rows, data["img_feature"], data["text_feature"]

    print(f"正在编码 {len(rows)} 条图文记录……", flush=True)
    images, texts = build_gallery(model, rows)
    np.savez(cache, version=version, img_feature=images, text_feature=texts)
    return rows, images, texts
