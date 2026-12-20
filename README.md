# 图寻 · 图文双向检索

输入英文描述查找图片，或上传图片查找说明。网页按余弦相似度展示匹配结果，并按图库编号绘制每条记录的得分。模型使用课程提供的 OpenCLIP ViT-B/32 权重，两个编码器均用 NumPy 实现，可在 CPU 上运行。

| 查询 | 第一名 | 相似度 |
| --- | --- | ---: |
| `a panda` | 图 08，成都大熊猫 | 0.713 |
| `a bright blue hippo` | [图 23，蓝色河马](database/images/met_544227.jpg) | 0.694 |
| 上传图 23 | A turquoise hippopotamus figurine has dark plant patterns on its back. | 0.765 |

## 运行

使用 Python 3.11，在项目根目录执行。已有完整课程文件和图库的本地项目可直接运行 `python main.py`。

从 GitHub 克隆后，先将课程 Project 4 学生包中的 **`openclip.npz` 和完整的 `demo_data/`** 放到 `main.py` 同级。权重文件大小为 613,030,292 字节，包含图像、文本两套参数和分词规则。仓库已提供 20 张开放馆藏图片。其余角色图通过来源清单恢复，首次下载需要联网和 curl。

```bash
python -m pip install -r web/requirements.txt
python prepare_characters.py
python main.py
```

访问 [http://127.0.0.1:8000](http://127.0.0.1:8000)。首次启动会按 [gallery.json](database/gallery.json) 计算图像和文本特征，保存在 `database/gallery.npz`。两组矩阵均为 36 × 512，第 i 行对应同一条图文记录。更换图片或说明后重启服务即可更新。推理和评测均可离线运行。

## 实现

- [图像编码器](image_encoder.py) 将 224 × 224 的图片分成 49 块，用 CLS 向量汇总图像信息。[文本编码器](text_encoder.py) 使用因果注意力，取第一个 EOT 位置表示整句话。
- [CLIP](clip.py) 把两种输入编码为 512 维单位向量。[检索模块](retrieval.py) 将查询向量与另一种模态的候选向量逐一做点积，再按得分降序排列。
- [图库](database.py) 保存路径、文本和特征。[绘图模块](visualization.py) 保留原始编号，便于对照排名和柱状图。页面和接口见 [web](web/README.md)。

## 实验与复现

```bash
python test.py --check
python evaluate.py
python evaluate_characters.py
```

**课程检查**　图像、文本向量通过教师 FP32 参考检查，10 个演示案例全部通过。

**馆藏检索**　在 36 条候选中测试 20 对馆藏图文。文搜图使用[另写的英文短语](database/queries.json)，图搜文使用配对原图。Top-1 和 Top-3 分别统计目标排第一和进入前三的比例。

| 方向 | Top-1 | Top-3 |
| --- | ---: | ---: |
| 文搜图 | 19/20（95%） | 20/20（100%） |
| 图搜文 | 19/20（95%） | 19/20（95%） |

[40 次检索明细](retrieval_results_36.csv) 中，狮身人面像在文搜图时排第 2，向日葵对应的说明在图搜文时排第 4。可用 `python evaluate.py --csv run2.csv` 另存结果，文件名需未被占用。

**库外图片测试**　每个角色有 3 张入库图，分别使用 `nailong` 和 `naiwa` 两个标签。按拼音搜图时，首张正确图片分别排第 7 和第 2。另取每个角色 2 张未入库图片，在去重后的 32 条文本中检索，Top-1 为 0/4。这组结果只反映这 4 张图片与拼音标签的匹配情况。

## 数据来源

| 编号 | 数据 | 来源 |
| --- | --- | --- |
| 01–10 | 课程演示图文 | Project 4 学生包的 `demo_data/` |
| 11–30 | 绘画、雕塑、器物及建筑 | [大都会艺术博物馆开放馆藏](https://www.metmuseum.org/hubs/open-access) · [作品清单](database/sources.json) |
| 31–36 及 4 张库外图 | 奶龙和奶娃（奶蛙） | [原始页面、下载地址和校验值](database/character_sources.json) |

馆藏图片的 CC0 标记仅适用于对应作品。角色图片与课程数据未打包到公开仓库。若外部图片链接失效，可按清单中的路径放入已有原图，再运行下载脚本核对文件。
