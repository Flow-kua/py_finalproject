import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def restore(row):
    path = ROOT / row["img"]
    if path.is_file():
        data = path.read_bytes()
    else:
        print("下载", row["img"])
        data = subprocess.check_output([
            "curl", "--fail", "--silent", "--show-error", "--location",
            "--proto", "=https", "--max-time", "30", "--retry", "2", row["url"]
        ])

    # 来源页面可能更换图片，只保存与实验记录一致的版本。
    if hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"图片校验失败：{path.name}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)


if __name__ == "__main__":
    source = ROOT / "database/character_sources.json"
    rows = json.loads(source.read_text(encoding="utf-8"))
    for row in rows:
        restore(row)
    print(f"{len(rows)} 张角色图片校验通过")
