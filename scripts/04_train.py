#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
04_train.py
===========
训练 YOLOv8n 番茄叶片病害检测模型。

配置：
  - 模型：yolov8n（最小模型，CPU 友好）
  - epochs=30（数据集小，避免过拟合）
  - imgsz=256（原图尺寸）
  - batch=8
  - 早停 patience=10
"""
from pathlib import Path
from ultralytics import YOLO
import torch

ROOT = Path(__file__).parent.parent
DATA_YAML = ROOT / "datasets" / "tomato" / "data.yaml"
RUNS_DIR = ROOT / "runs" / "tomato_yolov8n"
RUNS_DIR.parent.mkdir(parents=True, exist_ok=True)


def main():
    print("=" * 60)
    print("番茄叶片病害检测模型训练")
    print("=" * 60)
    print(f"数据集配置：{DATA_YAML}")
    print(f"运行输出：{RUNS_DIR}")
    print(f"设备：{'CUDA' if torch.cuda.is_available() else 'MPS' if torch.backends.mps.is_available() else 'CPU'}")
    print()

    # 加载预训练模型
    model = YOLO("yolov8n.pt")

    # 训练
    results = model.train(
        data=str(DATA_YAML),
        imgsz=256,
        epochs=30,
        batch=8,
        device="mps" if torch.backends.mps.is_available() else "cpu",
        project=str(RUNS_DIR.parent),
        name=RUNS_DIR.name,
        patience=10,
        optimizer="Adam",
        lr0=1e-3,
        cos_lr=True,
        close_mosaic=10,    # 最后 10 个 epoch 关闭 mosaic 增强
        augment=True,        # 默认增强
        verbose=True,
        seed=42,
        save=True,
        plots=True,
    )

    print("\n" + "=" * 60)
    print("训练完成！")
    print(f"最佳模型权重：{RUNS_DIR}/weights/best.pt")
    print(f"最后权重：{RUNS_DIR}/weights/last.pt")
    print("=" * 60)


if __name__ == "__main__":
    main()