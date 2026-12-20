def text_to_image(model, text, image_features):
    query = model.encode_text(text)
    # N 张图片和一句话比较，得到 N 行 1 列的相似度矩阵。
    scores = model.similarity(image_features, query)
    return scores[:, 0]


def image_to_text(model, image, text_features):
    query = model.encode_image(image)
    # 一张图片和 N 段文字比较，取第 0 行就能得到全部分数。
    scores = model.similarity(query, text_features)
    return scores[0]


def rank_results(model, scores):
    # 保留 scores 的原始顺序，画图时仍按图库编号排列。
    order = model.rank(scores)
    matches = []
    for index in order:
        number = int(index) + 1
        matches.append({"id": number, "score": float(scores[index])})
    return matches
