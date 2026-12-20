# Web 接口

入口为项目根目录的 `main.py`。环境、数据和实验结果见[项目说明](../README.md)。

| 请求 | 参数 | 返回内容 |
| --- | --- | --- |
| `GET /api/gallery` | 无 | 图库编号、说明文字 |
| `GET /photos/{number}` | 从 1 开始的编号 | 原图 |
| `GET /api/text` | 查询参数 `q`，1 至 500 个字符 | 图片排名与得分图 |
| `POST /api/image` | 表单字段 `file`，JPG、PNG 或 WebP，最大 10 MB | 文本排名与得分图 |

两个检索接口都返回 `matches` 和 `chart`。前者按得分降序排列，每项包含 `id` 和 `score`。后者是按图库编号绘制的 PNG，以 Base64 编码。上传图片仅用于本次查询。
