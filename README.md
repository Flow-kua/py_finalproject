# 图寻 · 图文双向检索

一个在本地运行的图文搜索网页。输入英文描述可以找图片，上传图片可以找图库里最接近的文字说明。

比如搜 `a bright blue hippo`，排在第一的是[这只蓝色河马](database/images/met_544227.jpg)，得分 0.694。把同一张图传回去，排在第一的说明是 “A turquoise hippopotamus figurine has dark plant patterns on its back.”，得分 0.765。

两个方向的分数不同，因为第一次比较的是搜索短语和图片，第二次比较的是图片和图库里更完整的描述。

## 运行

本地使用 Python 3.11，CPU 即可运行。仓库不包含 `openclip.npz` 和 `demo_data/`，需要将这两项放在 `main.py` 同级。权重文件应包含 OpenCLIP ViT-B/32 的图像参数、文本参数和分词规则。

```bash
python -m pip install -r web/requirements.txt
python prepare_characters.py
python main.py
```

网页地址为 [127.0.0.1:8000](http://127.0.0.1:8000)。首次下载角色图片需要联网并使用 curl。文件齐全后，直接运行 `python main.py` 即可。

## 代码结构

```text
py_finalproject/
├── main.py                 # 加载模型和图库，启动服务
├── database.py             # 读取图文记录，计算和缓存特征
├── retrieval.py            # 以文搜图、以图搜文、排序
├── visualization.py        # 绘制匹配得分柱状图
├── clip.py                 # 编码接口、余弦相似度和对比损失
├── image_encoder.py        # 图像编码器和共用的 Transformer 层
├── text_encoder.py         # 文本编码器
├── preprocess_image.py     # 缩放、裁剪和归一化
├── preprocess_text.py      # 分词和编号
├── database/
│   ├── gallery.json        # 图片路径和对应文字
│   ├── gallery.npz         # 首次运行时生成的特征矩阵
│   ├── images/             # 馆藏图和角色图
│   ├── queries.json        # 文搜图测试短语
│   └── holdout/            # 不参与建库的测试图片
├── web/
│   ├── web_app.py          # FastAPI 路由和文件上传
│   ├── static/             # HTML、CSS 和 JavaScript
│   └── requirements.txt    # 运行依赖
├── prepare_characters.py   # 下载并校验角色图片
├── test.py                 # 编码结果和检索样例检查
├── evaluate.py             # 双向检索评测
└── evaluate_characters.py  # 拼音和库外图片测试
```

## 一次搜索是怎么完成的

想看检索逻辑，可以直接从 [retrieval.py](retrieval.py) 的 `text_to_image()` 开始读。

1. 启动时，[database.py](database.py) 按图库顺序保存图片和文字的特征。当前有 36 条记录，两组矩阵的形状都是 `(36, 512)`。
2. 搜索时，[clip.py](clip.py) 将输入的短语编码为一个 512 维单位向量。它和 36 个图片向量分别做点积，就得到 36 个余弦相似度。以图搜文时，换成查询图片与图库中的文字向量比较。
3. [网页接口](web/README.md) 返回排名和[得分图](visualization.py)。结果卡片按得分从高到低排列，柱状图保留图库编号，方便对照同一张图在不同查询下的得分。

修改图片或说明后重启服务，程序会更新缓存。网页上传的图片只用于当次查询。

## 测试结果

```bash
python test.py --check
python evaluate.py
python evaluate_characters.py
```

图像和文本编码结果与 FP32 参考值一致，10 个检索样例全部通过。

在 36 条记录中测试了 20 对馆藏图文。搜图时用[另写的英文短语](database/queries.json)，搜文字时用对应的原图。Top-1 表示正确结果排在第一，Top-3 表示正确结果进入前三。

| 方向 | Top-1 | Top-3 |
| --- | ---: | ---: |
| 文搜图 | 19/20（95%） | 20/20（100%） |
| 图搜文 | 19/20（95%） | 19/20（95%） |

[40 次检索记录](retrieval_results_36.csv)里有两次没排到第一。搜 `a lion statue with a human head` 时，狒狒雕像排在了狮身人面像前面。上传向日葵的画作时，对应的文字排在第 4。

另外用 `nailong` 和 `naiwa` 试了纯拼音检索。每个角色有 3 张入库图，第一张匹配图片分别排在第 7 和第 2。再用 4 张没入库的图片搜索，去重后的 32 条候选文字中，没有一次把正确拼音排在第一。这个小实验只覆盖了两个角色和 4 张查询图。
