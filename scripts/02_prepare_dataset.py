#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
02_prepare_dataset.py
======================
从 PlantVillage 番茄子集中每个类别挑出若干张图，并按 8:2 划分 train/val，
复制到 datasets/tomato/images/{train,val} 和 datasets/tomato/labels/{train,val}。

类别编号（与 YOLO classes.txt 对齐）：
  0 Bacterial_spot       番茄细菌性斑点病
  1 Early_blight         番茄早疫病
  2 Late_blight          番茄晚疫病
  3 Leaf_Mold            番茄叶霉病
  4 Septoria_leaf_spot   番茄斑枯病
  5 Spider_mites         番茄二斑叶螨危害
  6 Target_Spot          番茄靶斑病
  7 Yellow_Leaf_Curl     番茄黄化曲叶病毒病
  8 Mosaic_virus         番茄花叶病毒病
  9 healthy              健康番茄叶（背景类，负样本）
"""
import os
import shutil
import random
from pathlib import Path

random.seed(42)

SRC_ROOT = Path("/tmp/PlantVillage-Dataset/raw/color")
DST_ROOT = Path(__file__).parent.parent / "datasets" / "tomato"
IMG_TR = DST_ROOT / "images" / "train"
IMG_VL = DST_ROOT / "images" / "val"
LBL_TR = DST_ROOT / "labels" / "train"
LBL_VL = DST_ROOT / "labels" / "val"
for p in [IMG_TR, IMG_VL, LBL_TR, LBL_VL]:
    p.mkdir(parents=True, exist_ok=True)

CLASSES = [
    ("Tomato___Bacterial_spot",                        0, "番茄细菌性斑点病"),
    ("Tomato___Early_blight",                          1, "番茄早疫病"),
    ("Tomato___Late_blight",                           2, "番茄晚疫病"),
    ("Tomato___Leaf_Mold",                             3, "番茄叶霉病"),
    ("Tomato___Septoria_leaf_spot",                    4, "番茄斑枯病"),
    ("Tomato___Spider_mites Two-spotted_spider_mite",  5, "番茄二斑叶螨危害"),
    ("Tomato___Target_Spot",                           6, "番茄靶斑病"),
    ("Tomato___Tomato_Yellow_Leaf_Curl_Virus",         7, "番茄黄化曲叶病毒病"),
    ("Tomato___Tomato_mosaic_virus",                   8, "番茄花叶病毒病"),
    ("Tomato___healthy",                               9, "健康番茄叶"),
]

PER_CLASS_TRAIN = 5
PER_CLASS_VAL = 2


def pick_imgs(src_dir: Path, n: int):
    files = sorted([p for p in src_dir.iterdir() if p.suffix.lower() == ".jpg"])
    if len(files) <= n:
        return files
    return random.sample(files, n)


def main():
    train_count = 0
    val_count = 0
    for cls_dir_name, cls_id, cls_cn in CLASSES:
        src = SRC_ROOT / cls_dir_name
        if not src.exists():
            print(f"!! 缺失 {cls_dir_name}")
            continue
        train_imgs = pick_imgs(src, PER_CLASS_TRAIN)
        val_imgs = pick_imgs(src, PER_CLASS_VAL)
        # train — 文件名加类名前缀，方便后续脚本识别
        for p in train_imgs:
            new_name = f"{cls_dir_name}_{p.name}"
            shutil.copy2(p, IMG_TR / new_name)
            train_count += 1
        for p in val_imgs:
            new_name = f"{cls_dir_name}_{p.name}"
            shutil.copy2(p, IMG_VL / new_name)
            val_count += 1
        print(f"  {cls_cn:<20s} (id={cls_id}) train={len(train_imgs)} val={len(val_imgs)}")

    # 生成 data.yaml
    data_yaml = DST_ROOT / "data.yaml"
    yaml_text = f"""# Tomato Leaf Disease Detection Dataset
# 训练配置（YOLOv8）

path: {DST_ROOT}
train: images/train
val: images/val

nc: {len(CLASSES)}
names:
"""
    for _, cid, ccn in CLASSES:
        yaml_text += f"  {cid}: {ccn}\n"
    data_yaml.write_text(yaml_text, encoding="utf-8")
    print(f"\n>> 共准备 {train_count} train + {val_count} val 张图")
    print(f">> 已生成 data.yaml：{data_yaml}")
    print(f">> 图片目录：{DST_ROOT}/images/")


if __name__ == "__main__":
    main()