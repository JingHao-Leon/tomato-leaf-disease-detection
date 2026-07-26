#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
07_make_hero.py
===============
做一张「最终成品」主图——把项目所有关键信息融合到一张大图里：
  - 顶部：项目标题 + 副标题
  - 左上：所用 AI 工具链
  - 右上：核心评估指标
  - 中央：效果展示图（detect_grid_all.jpg）
  - 左下：数据集 10 类
  - 右下：训练 loss 曲线
  - 底部：项目交付物清单
"""
import os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent.parent
OUT = ROOT / "output" / "最终成品_主图.jpg"
OUT.parent.mkdir(parents=True, exist_ok=True)

FONT_PATH = None
for cand in [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
]:
    if os.path.exists(cand):
        FONT_PATH = cand
        break

# 颜色
RED = (192, 57, 43)
GREEN = (46, 125, 50)
DARK = (33, 33, 33)
GRAY = (102, 102, 102)
LIGHT = (245, 241, 232)
WHITE = (255, 255, 255)


def font(size):
    return ImageFont.truetype(FONT_PATH, size)


def text_size(text, fnt):
    img = Image.new("RGB", (1, 1))
    d = ImageDraw.Draw(img)
    bbox = d.textbbox((0, 0), text, font=fnt)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def put_text(canvas, text, xy, fnt, color=WHITE, anchor="lt", bg=None, padding=4):
    """anchor: lt/ct/rt/lc/cc/rc/lb/cb/rb"""
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pil)
    tw, th = text_size(text, fnt)
    x, y = xy
    if anchor[1] == "c":
        y = y - th // 2
    elif anchor[1] == "b":
        y = y - th
    if anchor[0] == "c":
        x = x - tw // 2
    elif anchor[0] == "r":
        x = x - tw
    if bg is not None:
        d.rectangle([(x - padding, y - padding), (x + tw + padding, y + th + padding)], fill=bg)
    d.text((x, y), text, font=fnt, fill=color)
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def put_rect(canvas, xy, wh, fill, line=None):
    pil = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pil)
    x, y = xy
    w, h = wh
    d.rectangle([(x, y), (x + w, y + h)], fill=fill, outline=line)
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def main():
    W, H = 1800, 1200  # 大图尺寸
    canvas = np.full((H, W, 3), 245, dtype=np.uint8)  # 浅米白底

    # 1. 顶部标题条（番茄红）
    canvas = put_rect(canvas, (0, 0), (W, 130), RED)
    canvas = put_text(canvas, "番茄叶片病害目标检测",
                      (W // 2, 40), font(48), color=WHITE, anchor="ct")
    canvas = put_text(canvas, "基于 YOLOv8n 的图像检测 AI 应用项目 · 最终成品",
                      (W // 2, 100), font(22), color=(255, 230, 200), anchor="ct")

    # 2. 中央效果展示图
    grid_path = ROOT / "output" / "detect_grid_all.jpg"
    if grid_path.exists():
        grid = cv2.imread(str(grid_path))
        gw, gh = 1100, int(grid.shape[0] * 1100 / grid.shape[1])
        grid = cv2.resize(grid, (gw, gh))
        x0, y0 = (W - gw) // 2, 160
        canvas[y0:y0 + gh, x0:x0 + gw] = grid
        canvas = put_text(canvas, "8 张验证集检测效果展示（彩色框 = 预测类别 + 置信度）",
                          (W // 2, y0 + gh + 30), font(20), color=GRAY, anchor="ct")
        eff_y = y0 + gh + 70

    # 3. 底部三栏：工具链 | 评估指标 | 训练曲线
    bottom_y = 880
    bottom_h = 290
    col_w = (W - 80) // 3
    pad = 20

    # 栏 1：所用 AI 工具
    x1 = pad
    canvas = put_rect(canvas, (x1, bottom_y), (col_w - pad, bottom_h), WHITE, line=GREEN)
    canvas = put_text(canvas, "AI 工具链", (x1 + col_w // 2 - pad // 2, bottom_y + 15),
                      font(24), color=RED, anchor="ct")
    tools = [
        "• 编程语言：Python 3.9",
        "• 深度学习：PyTorch 2.8 (MPS)",
        "• 检测框架：Ultralytics YOLOv8n",
        "• 图像处理：OpenCV 4.13 + Pillow",
        "• 数据源：PlantVillage（CC BY 4.0）",
        "• 设备：Apple M2 + MPS 加速",
    ]
    for i, t in enumerate(tools):
        canvas = put_text(canvas, t, (x1 + 20, bottom_y + 60 + i * 36),
                          font(18), color=DARK)

    # 栏 2：评估指标
    x2 = x1 + col_w
    canvas = put_rect(canvas, (x2, bottom_y), (col_w - pad, bottom_h), WHITE, line=GREEN)
    canvas = put_text(canvas, "验证集评估指标", (x2 + col_w // 2 - pad // 2, bottom_y + 15),
                      font(24), color=RED, anchor="ct")
    metrics = [
        ("mAP@0.5", "0.158"),
        ("mAP@0.5:0.95", "0.132"),
        ("Precision", "0.763"),
        ("Recall", "0.100"),
        ("最佳 epoch", "12"),
        ("自标框数", "123 个"),
    ]
    for i, (k, v) in enumerate(metrics):
        col = i % 2
        row = i // 2
        mx = x2 + 25 + col * ((col_w - pad - 50) // 2)
        my = bottom_y + 70 + row * 60
        canvas = put_text(canvas, k, (mx, my), font(16), color=GRAY)
        canvas = put_text(canvas, v, (mx, my + 22), font(22), color=DARK)

    # 栏 3：数据集 + 模型信息
    x3 = x2 + col_w
    canvas = put_rect(canvas, (x3, bottom_y), (col_w - pad, bottom_h), WHITE, line=GREEN)
    canvas = put_text(canvas, "数据集 + 模型", (x3 + col_w // 2 - pad // 2, bottom_y + 15),
                      font(24), color=RED, anchor="ct")
    ds_info = [
        "• 番茄叶片 10 类：",
        "  细菌性斑点病 / 早疫病 / 晚疫病",
        "  叶霉病 / 斑枯病 / 蜘蛛螨",
        "  靶斑病 / 黄化曲叶病毒 / 花叶病毒",
        "  + 健康叶片",
        "• 50 训练 + 20 验证（256×256）",
        "• YOLOv8n · 30 epochs · MPS 训练",
        "• 训练耗时：约 2 分钟",
    ]
    for i, t in enumerate(ds_info):
        canvas = put_text(canvas, t, (x3 + 20, bottom_y + 60 + i * 28),
                          font(16), color=DARK)

    # 底部脚注
    canvas = put_rect(canvas, (0, H - 30), (W, 30), GREEN)
    canvas = put_text(canvas, "项目交付物：标注数据集 / 模型权重 / 训练曲线 / 检测效果截图 / 讲解 PPT / 录视频文案",
                      (W // 2, H - 18), font(18), color=WHITE, anchor="ct")

    cv2.imwrite(str(OUT), canvas)
    print(f"✅ 最终成品主图：{OUT}  ({OUT.stat().st_size//1024} KB)")


if __name__ == "__main__":
    main()