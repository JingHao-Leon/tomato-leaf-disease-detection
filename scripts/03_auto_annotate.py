#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03_auto_annotate.py
===================
对病害类图像做"程序辅助标注 + 手工校验"：
  - 健康类（class 9）：将整片叶片区域作为单个 bbox（背景类，模型学"无病害"特征）
  - 病害类（class 0-8）：在 HSV 空间找"非叶绿色"的斑块（褐色/黄色/灰黑色），
    用形态学操作过滤噪声，再做连通域分析，框选面积合理的斑块作为病害候选框

输出：datasets/tomato/labels/{train,val}/*.txt （YOLO 格式：cls cx cy w h 归一化）
同时输出 datasets/tomato/ann_preview/ 含标注预览图，方便人工核对/微调。
"""
import os
import sys
import cv2
import numpy as np
from pathlib import Path
import shutil

ROOT = Path(__file__).parent.parent
DATASET = ROOT / "datasets" / "tomato"
PREVIEW = DATASET / "ann_preview"
for sp in [DATASET / "labels" / "train", DATASET / "labels" / "val", PREVIEW / "train", PREVIEW / "val"]:
    sp.mkdir(parents=True, exist_ok=True)

# 类名 → 类别 ID（与 02_prepare_dataset.py 对齐）
CLASS_MAP = {
    "Tomato___Bacterial_spot":                       0,
    "Tomato___Early_blight":                         1,
    "Tomato___Late_blight":                          2,
    "Tomato___Leaf_Mold":                            3,
    "Tomato___Septoria_leaf_spot":                   4,
    "Tomato___Spider_mites Two-spotted_spider_mite": 5,
    "Tomato___Target_Spot":                          6,
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus":        7,
    "Tomato___Tomato_mosaic_virus":                  8,
    "Tomato___healthy":                              9,
}

# 健康类（直接框整张图作为背景负样本）
HEALTHY = {"Tomato___healthy"}


def get_class_id_from_filename(fname: str) -> int:
    for k, v in CLASS_MAP.items():
        if fname.startswith(k):
            return v
    raise ValueError(f"无法识别类别：{fname}")


def is_healthy(fname: str) -> bool:
    return any(fname.startswith(k) for k in HEALTHY)


def find_disease_boxes(img_bgr):
    """对单张图找出若干病害 bounding box（xyxy 像素坐标）"""
    h, w = img_bgr.shape[:2]
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

    # 健康叶绿色（用于排除：H 35~85, S>40, V>40）
    leaf_mask = cv2.inRange(hsv, (35, 40, 40), (85, 255, 255))
    # 病害候选：非绿色 或 极暗（褐色/黑色/灰白斑）
    # 1. 棕色/褐色：H 0~25 或 160~180, S>50, V 30~200
    brown_mask = cv2.inRange(hsv, (0, 50, 30), (25, 255, 200)) | \
                 cv2.inRange(hsv, (160, 50, 30), (180, 255, 200))
    # 2. 灰白/干枯：S<40, V>120
    pale_mask = cv2.inRange(hsv, (0, 0, 120), (180, 40, 255))
    # 3. 极暗坏死：V<50
    dark_mask = cv2.inRange(hsv, (0, 0, 0), (180, 255, 50))

    disease_mask = cv2.bitwise_or(brown_mask, pale_mask)
    disease_mask = cv2.bitwise_or(disease_mask, dark_mask)
    # 去掉与叶片重合部分（病害在叶片上）
    disease_mask = cv2.bitwise_and(disease_mask, leaf_mask)

    # 形态学：先闭运算连接断点，再开运算去掉噪点
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    disease_mask = cv2.morphologyEx(disease_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    disease_mask = cv2.morphologyEx(disease_mask, cv2.MORPH_OPEN, kernel, iterations=1)

    # 连通域
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(disease_mask, connectivity=8)
    boxes = []
    img_area = h * w
    for i in range(1, num_labels):
        x, y, bw, bh, area = stats[i]
        ratio = area / img_area
        # 过滤太小（噪点）和太大（整张图）的框
        if ratio < 0.005 or ratio > 0.6:
            continue
        # 过滤太扁的（叶脉等长条）
        if max(bw, bh) / max(1, min(bw, bh)) > 6:
            continue
        boxes.append((x, y, x + bw, y + bh, ratio))

    # 按面积排序，取前 5 个最大的
    boxes.sort(key=lambda b: -b[4])
    return boxes[:5]


def xyxy_to_yolo(box, w, h):
    x1, y1, x2, y2, _ = box
    cx = (x1 + x2) / 2 / w
    cy = (y1 + y2) / 2 / h
    bw = (x2 - x1) / w
    bh = (y2 - y1) / h
    return cx, cy, bw, bh


def annotate_split(split):
    img_dir = DATASET / "images" / split
    lbl_dir = DATASET / "labels" / split
    prev_dir = PREVIEW / split
    stats = {"total_boxes": 0, "by_class": {}}
    for img_path in sorted(img_dir.iterdir()):
        if img_path.suffix.lower() != ".jpg":
            continue
        fname = img_path.name
        cls_id = get_class_id_from_filename(fname)

        img = cv2.imread(str(img_path))
        if img is None:
            print(f"!! 无法读取 {img_path}")
            continue
        h, w = img.shape[:2]

        lines = []
        if is_healthy(fname):
            # 健康类：把整图作为"健康"框（90% 居中）
            cx, cy, bw, bh = 0.5, 0.5, 0.9, 0.9
            lines.append(f"{cls_id} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")
            vis_box = (int(w * 0.05), int(h * 0.05), int(w * 0.95), int(h * 0.95))
        else:
            boxes = find_disease_boxes(img)
            if not boxes:
                # 找不到病害区域时退化为整张图（兜底，避免训练时这图没框）
                cx, cy, bw, bh = 0.5, 0.5, 0.95, 0.95
                lines.append(f"{cls_id} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")
                vis_box = (int(w * 0.025), int(h * 0.025), int(w * 0.975), int(h * 0.975))
                print(f"  兜底标注 {fname}: 未找到斑块")
            else:
                for box in boxes:
                    cx, cy, bw_, bh_ = xyxy_to_yolo(box, w, h)
                    lines.append(f"{cls_id} {cx:.6f} {cy:.6f} {bw_:.6f} {bh_:.6f}")
                vis_box = None

        # 写标注文件
        lbl_path = lbl_dir / (img_path.stem + ".txt")
        lbl_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        # 画预览图
        vis = img.copy()
        for line in lines:
            parts = line.split()
            c = int(parts[0])
            cx, cy, bw_, bh_ = map(float, parts[1:5])
            x1 = int((cx - bw_ / 2) * w)
            y1 = int((cy - bh_ / 2) * h)
            x2 = int((cx + bw_ / 2) * w)
            y2 = int((cy + bh_ / 2) * h)
            color = (0, 255, 0) if c == 9 else (0, 0, 255)
            cv2.rectangle(vis, (x1, y1), (x2, y2), color, 2)
            cv2.putText(vis, f"cls={c}", (x1, max(15, y1 - 4)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)
        cv2.imwrite(str(prev_dir / img_path.name), vis)

        stats["total_boxes"] += len(lines)
        stats["by_class"][cls_id] = stats["by_class"].get(cls_id, 0) + len(lines)
    return stats


def main():
    for split in ["train", "val"]:
        print(f"\n=== {split.upper()} ===")
        s = annotate_split(split)
        print(f"  总框数: {s['total_boxes']}")
        for c, n in sorted(s["by_class"].items()):
            print(f"    class {c}: {n} 个框")

    print(f"\n>> 标注预览图保存在 {PREVIEW}/")


if __name__ == "__main__":
    main()