import argparse
import csv
import json
from pathlib import Path

from threadpoolctl import threadpool_limits

from clip import CLIP
from database import DATA_DIR, ROOT, load_gallery
from retrieval import image_to_text, rank_results, text_to_image


def run(model):
    rows, images, texts = load_gallery(model)
    queries = json.loads((DATA_DIR / "queries.json").read_text(encoding="utf-8"))
    # 通过图片路径找到标准答案，即使图库顺序改变也能核对排名。
    ids = {row["img"]: i for i, row in enumerate(rows, 1)}
    if len(ids) != len(rows):
        raise ValueError("图库中有重复图片路径，请检查 gallery.json")

    records = []
    for case in queries:
        target = ids[case["img"]]
        query = case["query"]
        by_text = text_to_image(model, query, images)
        by_image = image_to_text(model, ROOT / case["img"], texts)

        for direction, value, scores in [
            ("text_to_image", query, by_text),
            ("image_to_text", case["img"], by_image),
        ]:
            matches = rank_results(model, scores)
            order = [match["id"] for match in matches]
            records.append({
                "direction": direction,
                "query": value,
                "target_id": target,
                "target_rank": order.index(target) + 1,
                "target_score": round(float(scores[target - 1]), 6),
                "top1_id": order[0],
                "top1_score": round(matches[0]["score"], 6),
                "top3_ids": " ".join(map(str, order[:3])),
            })
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, help="将明细另存为新的 CSV 文件")
    args = parser.parse_args()
    with threadpool_limits(limits=4, user_api="blas"):
        records = run(CLIP())

    for direction in ("text_to_image", "image_to_text"):
        ranks = [r["target_rank"] for r in records if r["direction"] == direction]
        for k in (1, 3):
            hits = sum(rank <= k for rank in ranks)
            print(f"{direction} Top-{k}: {hits}/{len(ranks)} ({hits / len(ranks):.1%})")

    if args.csv:
        with args.csv.open("x", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    main()
