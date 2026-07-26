#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
05_inference_and_visualize.py
==============================
用训练好的 best.pt 模型在 val 集和"未参与训练的额外图"上推理，
生成效果验证截图：单图标注版 + 2x4 多病害对比网格图。

输出：
  output/detect_single_*.jpg    单图效果（多张，覆盖各病害）
  output/detect_grid_all.jpg    2×4 多种病害对比图（PPT 用主图）
  output/detect_healthy_vs_disease.jpg  健康 vs 病害对比图
  output/detect_metrics_table.json  评估指标（用于 PPT）
"""
import os
import json
import shutil
import random
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ultralytics import YOLO

# 找一个支持中文的字体
FONT_PATH = None
for cand in [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]:
    if os.path.exists(cand):
        FONT_PATH = cand
        break

print(f">> 使用字体：{FONT_PATH}")

ROOT = Path(__file__).parent.parent
MODEL = ROOT / "runs" / "tomato_yolov8n" / "weights" / "best.pt"
OUT = ROOT / "output"
OUT.mkdir(parents=True, exist_ok=True)

CLASSES_CN = [
    "番茄细菌性斑点病", "番茄早疫病", "番茄晚疫病", "番茄叶霉病",
    "番茄斑枯病", "番茄二斑叶螨危害", "番茄靶斑病", "番茄黄化曲叶病毒病",
    "番茄花叶病毒病", "健康番茄叶",
]
COLORS = [
    (255, 56, 56), (255, 157, 51), (255, 222, 51), (51, 255, 51),
    (51, 255, 255), (51, 56, 255), (157, 51, 255), (222, 51, 255),
    (255, 51, 222), (0, 200, 0),
]


def draw_box(img, box, label, conf, color):
    """在 BGR 图上用 PIL 绘制带中文标签的框"""
    x1, y1, x2, y2 = map(int, box)
    cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
    text = f"{label} {conf:.2f}"
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)
    font = ImageFont.truetype(FONT_PATH, 14)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    # 文字背景
    bg_y0 = max(0, y1 - th - 6)
    draw.rectangle([(x1, bg_y0), (x1 + tw + 4, y1)], fill=color)
    draw.text((x1 + 2, bg_y0 + 1), text, font=font, fill=(255, 255, 255))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def predict(model, img_path, conf_thres=0.05):
    res = model.predict(source=str(img_path), imgsz=256, conf=conf_thres,
                        device="mps", verbose=False)
    r = res[0]
    boxes = []
    if r.boxes is not None:
        for b in r.boxes:
            x1, y1, x2, y2 = b.xyxy[0].tolist()
            cls = int(b.cls.item())
            conf = float(b.conf.item())
            boxes.append((x1, y1, x2, y2, cls, conf))
    return boxes


def save_single(img_path, boxes, out_path):
    img = cv2.imread(str(img_path))
    for x1, y1, x2, y2, cls, conf in boxes:
        img = draw_box(img, (x1, y1, x2, y2), CLASSES_CN[cls], conf, COLORS[cls])
    cv2.imwrite(str(out_path), img)


def put_text(img_bgr, text, pos, color=(255, 255, 255), font_size=18, bg=None):
    pil = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)
    font = ImageFont.truetype(FONT_PATH, font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x, y = pos
    if bg is not None:
        draw.rectangle([(x, y), (x + tw + 6, y + th + 4)], fill=bg)
    draw.text((x + 3, y + 2), text, font=font, fill=color)
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def make_grid(img_paths_with_pred, out_path, cols=4, target_cell=300, padding=10, title_h=40):
    """用 PIL 拼接 grid 图，支持中文标题"""
    n = len(img_paths_with_pred)
    rows = max(1, (n + cols - 1) // cols)
    cell_w = target_cell
    cell_h = target_cell + title_h
    canvas_w = cols * cell_w + (cols + 1) * padding
    canvas_h = rows * cell_h + (rows + 1) * padding
    canvas = np.full((canvas_h, canvas_w, 3), 245, dtype=np.uint8)  # 浅灰背景
    for i, (p, boxes, title) in enumerate(img_paths_with_pred):
        r, c = i // cols, i % cols
        x0 = padding + c * (cell_w + padding)
        y0 = padding + r * (cell_h + padding)
        # 标题区
        title_bg = np.full((title_h, cell_w, 3), 30, dtype=np.uint8)
        canvas[y0:y0 + title_h, x0:x0 + cell_w] = title_bg
        canvas[y0:y0 + title_h, x0:x0 + cell_w] = put_text(
            canvas[y0:y0 + title_h, x0:x0 + cell_w], title,
            (8, 8), color=(255, 255, 255), font_size=18,
        )
        # 图像区
        img = cv2.imread(str(p))
        img = cv2.resize(img, (cell_w, cell_w))
        for x1, y1, x2, y2, cls, conf in boxes:
            x1_, y1_, x2_, y2_ = int(x1 * cell_w / 256), int(y1 * cell_w / 256), \
                                 int(x2 * cell_w / 256), int(y2 * cell_w / 256)
            color = COLORS[cls]
            cv2.rectangle(img, (x1_, y1_), (x2_, y2_), color, 2)
            img = draw_box(img, (x1_, y1_, x2_, y2_), CLASSES_CN[cls], conf, color)
        canvas[y0 + title_h:y0 + title_h + cell_w, x0:x0 + cell_w] = img
    cv2.imwrite(str(out_path), canvas)


def main():
    model = YOLO(str(MODEL))
    print(f">> 加载模型：{MODEL}")

    # 1. val 集全跑一遍用于评估
    val_dir = ROOT / "datasets" / "tomato" / "images" / "val"
    val_imgs = sorted(val_dir.iterdir())
    metrics = model.val(data=str(ROOT / "datasets" / "tomato" / "data.yaml"),
                        imgsz=256, batch=8, device="mps",
                        project=str(ROOT / "runs"), name="tomato_yolov8n_val",
                        plots=True, save_json=False, verbose=False)
    print(f">> 验证集 mAP50 = {metrics.box.map50:.3f}, mAP50-95 = {metrics.box.map:.3f}")
    print(f">> 验证集 Precision = {metrics.box.mp:.3f}, Recall = {metrics.box.mr:.3f}")

    # 保存指标
    metrics_dict = {
        "mAP50": float(metrics.box.map50),
        "mAP50-95": float(metrics.box.map),
        "precision": float(metrics.box.mp),
        "recall": float(metrics.box.mr),
        "per_class": {},
    }
    for i, name in enumerate(metrics.names.values() if hasattr(metrics.names, "values") else metrics.names):
        # metrics.box.p 之类按类存放
        try:
            metrics_dict["per_class"][CLASSES_CN[i]] = {
                "AP50": float(metrics.box.ap50[i]),
                "AP50-95": float(metrics.box.ap[i]),
                "precision": float(metrics.box.p[i]),
                "recall": float(metrics.box.r[i]),
            }
        except Exception as e:
            print(f"  warn: class {i} metrics error: {e}")
    (OUT / "metrics.json").write_text(json.dumps(metrics_dict, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2. 选 8 张 val 图，每类至少 1 张，做 2×4 网格
    random.seed(7)
    # 按类别挑，确保覆盖（用文件夹名前缀匹配）
    by_cls = {cls_name: [] for cls_name in CLASSES_CN}
    CLS_PREFIX = {
        "番茄细菌性斑点病": "Bacterial_spot",
        "番茄早疫病": "Early_blight",
        "番茄晚疫病": "Late_blight",
        "番茄叶霉病": "Leaf_Mold",
        "番茄斑枯病": "Septoria",
        "番茄二斑叶螨危害": "Spider_mites",
        "番茄靶斑病": "Target_Spot",
        "番茄黄化曲叶病毒病": "Yellow_Leaf_Curl",
        "番茄花叶病毒病": "mosaic_virus",
        "健康番茄叶": "healthy",
    }
    for p in val_imgs:
        for cls_name, prefix in CLS_PREFIX.items():
            if prefix in p.name:
                by_cls[cls_name].append(p)
                break
    picks = []
    for cls_name in CLASSES_CN:
        if by_cls[cls_name]:
            picks.append(random.choice(by_cls[cls_name]))
    picks = picks[:8]
    if len(picks) < 8:
        # 不足 8 张则随机补
        extra = [p for p in val_imgs if p not in picks]
        random.shuffle(extra)
        picks += extra[:8 - len(picks)]

    pred_list = []
    for p in picks:
        boxes = predict(model, p)
        # 取预测类别作标题
        if boxes:
            top = max(boxes, key=lambda b: b[5])
            title = f"{CLASSES_CN[top[4]]} ({top[5]:.2f})"
        else:
            title = "未检出"
        pred_list.append((p, boxes, title))
        save_single(p, boxes, OUT / f"detect_single_{p.stem[:40]}.jpg")

    make_grid(pred_list, OUT / "detect_grid_all.jpg", cols=4)
    print(f">> 生成 2×4 多病害对比图：{OUT}/detect_grid_all.jpg")

    # 3. 健康 vs 病害对比
    healthy_pick = by_cls["健康番茄叶"][0] if by_cls["健康番茄叶"] else picks[-1]
    disease_pick = by_cls["番茄晚疫病"][0] if by_cls["番茄晚疫病"] else (
        by_cls["番茄早疫病"][0] if by_cls["番茄早疫病"] else picks[0])
    h_boxes = predict(model, healthy_pick)
    d_boxes = predict(model, disease_pick)
    make_grid(
        [(healthy_pick, h_boxes, "健康叶片（应无病害检出）"),
         (disease_pick, d_boxes, f"病害叶片（检出 {len(d_boxes)} 处）")],
        OUT / "detect_healthy_vs_disease.jpg",
        cols=2,
    )
    print(f">> 生成 健康 vs 病害 对比图")

    # 4. 训练曲线（从训练日志读取 / 或直接复制 ultralytics 生成的图）
    train_plot = ROOT / "runs" / "tomato_yolov8n" / "results.png"
    if train_plot.exists():
        shutil.copy2(train_plot, OUT / "training_curves.png")
        print(f">> 复制训练曲线：{OUT}/training_curves.png")
    cm_png = ROOT / "runs" / "tomato_yolov8n" / "confusion_matrix_normalized.png"
    if cm_png.exists():
        shutil.copy2(cm_png, OUT / "confusion_matrix.png")
        print(f">> 复制归一化混淆矩阵")
    pr_png = ROOT / "runs" / "tomato_yolov8n" / "BoxPR_curve.png"
    if pr_png.exists():
        shutil.copy2(pr_png, OUT / "pr_curve.png")
        print(f">> 复制 PR 曲线")

    print(f"\n✅ 全部产物已生成在 {OUT}/")
    for f in sorted(OUT.iterdir()):
        print(f"   - {f.name} ({f.stat().st_size//1024} KB)")


if __name__ == "__main__":
    main()