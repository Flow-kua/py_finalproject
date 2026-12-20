import json
from pathlib import Path

from threadpoolctl import threadpool_limits

from clip import CLIP
from database import DATA_DIR, ROOT, load_gallery
from retrieval import image_to_text, text_to_image


def evaluate(model):
    rows, images, texts = load_gallery(model)
    sources = json.loads((DATA_DIR / "character_sources.json").read_text())
    labels = [row["text"] for row in rows]
    gallery_files = {row["img"] for row in rows}

    # 搜索角色时，任意一张同名图片都算命中。
    for label in ("nailong", "naiwa"):
        scores = text_to_image(model, label, images)
        order = model.rank(scores)
        ranks = [rank for rank, i in enumerate(order, 1) if labels[i] == label]
        print(f"{label} 文搜图：同名图片排名 {ranks}，第一名为图 {order[0] + 1}")

    # 相同的拼音会产生完全相同的文本向量，每个候选词只保留一份。
    unique = list(dict.fromkeys(labels))
    candidates = texts[[labels.index(label) for label in unique]]
    print(f"图搜文共 {len(unique)} 个不同的候选文本")
    hits = 0
    tests = [s for s in sources if s["split"] == "holdout"]
    for case in tests:
        path = Path(case["img"])
        if str(path) in gallery_files:
            raise ValueError(f"测试图已加入图库：{path}")
        scores = image_to_text(model, ROOT / path, candidates)
        order = model.rank(scores)
        rank = list(order).index(unique.index(case["text"])) + 1
        hits += int(rank == 1)
        print(f"{path.name}：正确标签第 {rank} 名，第一名为 {unique[order[0]]}")
    print(f"库外图片 Top-1：{hits}/{len(tests)}")


if __name__ == "__main__":
    with threadpool_limits(limits=4, user_api="blas"):
        evaluate(CLIP())
