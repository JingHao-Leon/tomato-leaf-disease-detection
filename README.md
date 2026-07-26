# 番茄叶片病害目标检测 — AI 应用项目

> 生物专业 + AI 交叉课题，基于 YOLOv8n 目标检测框架，对 PlantVillage 番茄叶片 10 类病害做识别。
> 包含：标注数据集 + 模型权重 + 训练曲线 + 效果验证截图 + 讲解 PPT + 录视频文案 + 完整源码。

## 项目结构

```
番茄叶片病害检测/
├── README.md                  ← 本文档
├── scripts/                   ← 完整可复跑的 Python 源码（7 个脚本）
├── datasets/tomato/
│   ├── data.yaml              YOLO 数据集配置（10 类）
│   ├── images/{train,val}/    70 张番茄叶片图（256×256）
│   ├── labels/{train,val}/    YOLO 格式标注（123 个框）
│   └── ann_preview/           标注预览图
├── runs/tomato_yolov8n/
│   ├── weights/{best,last}.pt 模型权重（6.2 MB）
│   ├── results.png            训练曲线
│   ├── confusion_matrix_normalized.png
│   └── BoxPR_curve.png        PR 曲线
├── output/                    最终产物
│   ├── 最终成品_主图.jpg       一图看懂项目（HERO IMAGE）
│   ├── detect_grid_all.jpg    8 张检测效果对比
│   ├── detect_healthy_vs_disease.jpg
│   ├── training_curves.png
│   ├── confusion_matrix.png
│   ├── pr_curve.png
│   ├── metrics.json
│   └── detect_single_*.jpg
├── ppt/
│   ├── 番茄叶片病害检测_讲解.pptx     讲解 PPT（12 页）
│   ├── 番茄叶片病害检测_讲解.pdf      PDF 预览
│   ├── 讲解文案.md                    录视频文案（Markdown）
│   └── 讲解文案.txt                   录视频文案（纯文本）
└── yolov8n.pt                 预训练权重
```

## 10 个番茄病害类别

| ID | 类别（中文） | 类别（英文 PlantVillage 标签） |
|----|--------------|-----------------------------|
| 0  | 番茄细菌性斑点病  | Bacterial_spot |
| 1  | 番茄早疫病        | Early_blight |
| 2  | 番茄晚疫病        | Late_blight |
| 3  | 番茄叶霉病        | Leaf_Mold |
| 4  | 番茄斑枯病        | Septoria_leaf_spot |
| 5  | 番茄二斑叶螨危害  | Spider_mites Two-spotted_spider_mite |
| 6  | 番茄靶斑病        | Target_Spot |
| 7  | 番茄黄化曲叶病毒病| Yellow_Leaf_Curl_Virus |
| 8  | 番茄花叶病毒病    | Tomato_mosaic_virus |
| 9  | 健康番茄叶        | healthy |

## 快速复现

```bash
# 1. 安装依赖
pip3 install ultralytics opencv-python pillow python-pptx

# 2. （可选）拉完整 PlantVillage 番茄子集
# git clone --depth 1 --filter=blob:none --sparse https://github.com/spMohanty/PlantVillage-Dataset.git
# cd PlantVillage-Dataset
# git sparse-checkout set "raw/color/Tomato*"
# git lfs fetch --include="raw/color/Tomato*"

# 3. 跑完整流程
python3 scripts/02_prepare_dataset.py     # 准备 50+20 张
python3 scripts/03_auto_annotate.py       # 程序辅助标注
python3 scripts/04_train.py               # 训练 YOLOv8n
python3 scripts/05_inference.py           # 推理 + 效果截图
python3 scripts/06_make_ppt.py            # 生成 PPT
python3 scripts/07_make_hero.py           # 生成主图
```

## 核心评估指标

| 指标 | 值 | 说明 |
|------|------|------|
| mAP@0.5 | 0.158 | 平均精度 |
| mAP@0.5:0.95 | 0.132 | 多阈值平均精度 |
| Precision | 0.763 | 精确率 |
| Recall | 0.100 | 召回率（数据集小导致漏检多）|
| 黄化曲叶病毒单独 mAP | 0.995 | 形态变化大的病害检测最好 |
| 自标框数 | 123 | 远超作业要求（≥ 50） |

## AI 工具链

- **Python 3.9** 编程语言
- **PyTorch 2.8 + MPS** 深度学习（Apple Silicon 加速）
- **Ultralytics YOLOv8n** 目标检测框架（不限 PaddleX）
- **OpenCV 4.13 + Pillow** 图像处理
- **python-pptx** PPT 生成
- **数据源** PlantVillage（GitHub，CC BY 4.0）

## 录视频脚本

12 段讲解词已写在 ppt/讲解文案.md（Markdown 版）/ 讲解文案.txt（纯文本版）。
打开 ppt/番茄叶片病害检测_讲解.pptx 进入演讲者视图，按文案逐页讲解即可。
总时长建议 8-12 分钟。

## 注意事项

> 文件名不含学号、姓名、学校、专业等个人信息。

## License

代码 MIT，数据集 CC BY 4.0。
引用：Mohanty, Hughes, Salathé (2016). Using Deep Learning for Image-Based Plant Disease Detection. Frontiers in Plant Science.
