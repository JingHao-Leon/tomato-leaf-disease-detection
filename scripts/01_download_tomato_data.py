#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 HuggingFace PlantVillage 流式加载番茄类病害叶片图。

只取番茄（label 以 Tomato___ 开头）的样本，取 N 张保存到本地。
流式模式不下载全量，速度可控。
"""
import os
import sys
from pathlib import Path

OUT_ROOT = Path(__file__).parent.parent / "datasets" / "tomato_raw"
OUT_ROOT.mkdir(parents=True, exist_ok=True)

# 番茄病害的标准英文名（PlantVillage 标签前缀）
TOMATO_LABELS = [
    "Tomato___Bacterial_spot",              # 番茄细菌性斑点病
    "Tomato___Early_blight",                # 番茄早疫病
    "Tomato___Late_blight",                 # 番茄晚疫病
    "Tomato___Leaf_Mold",                   # 番茄叶霉病
    "Tomato___Septoria_leaf_spot",          # 番茄斑枯病
    "Tomato___Spider_mites",                # 番茄蜘蛛螨（二斑叶螨）危害
    "Tomato___Target_Spot",                 # 番茄靶斑病
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",  # 番茄黄化曲叶病毒
    "Tomato___Tomato_mosaic_virus",         # 番茄花叶病毒
    "Tomato___healthy",                     # 健康番茄叶
]
LABEL_CN = {
    "Tomato___Bacterial_spot": "番茄细菌性斑点病",
    "Tomato___Early_blight": "番茄早疫病",
    "Tomato___Late_blight": "番茄晚疫病",
    "Tomato___Leaf_Mold": "番茄叶霉病",
    "Tomato___Septoria_leaf_spot": "番茄斑枯病",
    "Tomato___Spider_mites": "番茄二斑叶螨危害",
    "Tomato___Target_Spot": "番茄靶斑病",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "番茄黄化曲叶病毒病",
    "Tomato___Tomato_mosaic_virus": "番茄花叶病毒病",
    "Tomato___healthy": "健康番茄叶",
}

PER_CLASS = int(sys.argv[1]) if len(sys.argv) > 1 else 6  # 每类取 6 张


def main():
    from datasets import load_dataset

    # 流式加载，不下载全量
    print(">> 流式加载 PlantVillage default 配置…", flush=True)
    ds = load_dataset("mohanty/PlantVillage", "default", split="train", streaming=True)

    counts = {l: 0 for l in TOMATO_LABELS}
    saved = 0
    target = PER_CLASS * len(TOMATO_LABELS)

    for i, ex in enumerate(ds):
        label_idx = ex["label"]
        # label 是 Feature('class_label').int2str 的索引；映射成名字
        # 用 int2str 函数
        from datasets import ClassLabel
        # 直接从 features 取
        label_name = ds.features["label"].int2str(label_idx)

        if label_name not in counts:
            continue
        if counts[label_name] >= PER_CLASS:
            continue

        # 保存图像
        img = ex["image"]
        if img.mode != "RGB":
            img = img.convert("RGB")
        # 文件名：类名_idx.jpg
        safe_label = label_name.replace(" ", "_").replace("/", "-")
        out_path = OUT_ROOT / f"{safe_label}_{counts[label_name]:03d}.jpg"
        img.save(out_path, "JPEG", quality=92)
        counts[label_name] += 1
        saved += 1
        print(f"  [{saved}/{target}] {out_path.name}  ({LABEL_CN[label_name]})", flush=True)

        if saved >= target:
            break

    print(f"\n>> 完成，共保存 {saved} 张番茄叶片图像到 {OUT_ROOT}", flush=True)
    print(">> 各病害数量：")
    for k, v in counts.items():
        print(f"   - {LABEL_CN[k]}: {v} 张")


if __name__ == "__main__":
    main()