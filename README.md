<div align="center">

# 🍅 番茄叶片病害目标检测

**基于 YOLOv8n 的 PlantVillage 番茄叶片 10 类病害检测 —— 数据集、训练管线、演示材料一站式开源**

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8n-8A2BE2)](https://github.com/ultralytics/ultralytics)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Last Commit](https://img.shields.io/github/last-commit/JingHao-Leon/tomato-leaf-disease-detection)](https://github.com/JingHao-Leon/tomato-leaf-disease-detection/commits/main)
[![Repo Size](https://img.shields.io/github/repo-size/JingHao-Leon/tomato-leaf-disease-detection)](https://github.com/JingHao-Leon/tomato-leaf-disease-detection)

</div>

---

生物专业 + AI 交叉课题：基于 **Ultralytics YOLOv8n** 目标检测框架，对 PlantVillage 番茄叶片 **10 类病害** 做识别。仓库包含标注数据集、7 个可复跑的 Python 脚本、讲解 PPT 与录视频文案。

## 🖼️ 标注效果预览

<div align="center">
<img src="datasets/tomato/ann_preview/train/Tomato___Early_blight_afc527c5-c9b2-478b-8df0-ff66767191df___RS_Erly.B%207473.JPG" alt="早疫病叶片程序辅助标注预览" width="360">
<br><em>程序辅助标注预览：HSV 颜色分割自动框选病害斑块（更多见 <code>datasets/tomato/ann_preview/</code>）</em>
</div>

## ✨ 项目亮点

<table>
<tr>
<td width="50%">

### 🎯 10 类病害全覆盖
覆盖 PlantVillage 番茄子集全部 9 种病害 + 1 个健康类：细菌性斑点病、早疫病、晚疫病、叶霉病、斑枯病、二斑叶螨、靶斑病、黄化曲叶病毒、花叶病毒。

</td>
<td width="50%">

### 🏷️ 程序辅助标注
HSV 颜色空间分割"非叶绿色"斑块 + 形态学去噪 + 连通域分析，自动生成 YOLO 格式候选框并输出预览图供人工核对，共标注 **123 个框**。

</td>
</tr>
<tr>
<td width="50%">

### 📊 完整可复跑管线
从数据下载、划分、标注到训练、推理可视化，7 个脚本一条流水线跑完；训练配置透明（30 epochs / imgsz 256 / batch 8 / 早停 patience 10）。

</td>
<td width="50%">

### 🎓 演示材料齐全
附带 12 页讲解 PPT（.pptx + .pdf 双格式）与逐页讲解文案（Markdown + 纯文本），拿来即可做 8-12 分钟的课程汇报。

</td>
</tr>
</table>

## 🔁 处理流水线

```mermaid
flowchart TD
    A["🌐 PlantVillage 数据集<br/>HuggingFace 流式加载"] --> B["01 下载番茄子集"]
    B --> C["02 数据集准备<br/>每类选图 · 8:2 划分 train/val"]
    C --> D["03 程序辅助标注<br/>HSV 分割 + 连通域分析"]
    D --> E["04 训练 YOLOv8n<br/>30 epochs · 早停 patience=10"]
    E --> F["05 推理与可视化<br/>单图检测 + 2×4 对比网格"]
    F --> G["06 生成讲解 PPT"]
    F --> H["07 生成主图 HERO"]
```

## 🚀 快速复现

```bash
# 1. 安装依赖
pip3 install ultralytics opencv-python pillow python-pptx

# 2. 跑完整流程（数据集已随仓库附带，可直接从 03 开始）
python3 scripts/02_prepare_dataset.py     # 准备 50+20 张
python3 scripts/03_auto_annotate.py       # 程序辅助标注
python3 scripts/04_train.py               # 训练 YOLOv8n
python3 scripts/05_inference.py           # 推理 + 效果截图
python3 scripts/06_make_ppt.py            # 生成 PPT
python3 scripts/07_make_hero.py           # 生成主图
```

> **可选**：如需拉取完整 PlantVillage 番茄子集（而不是使用仓库附带的 70 张图）：
>
> ```bash
> git clone --depth 1 --filter=blob:none --sparse https://github.com/spMohanty/PlantVillage-Dataset.git
> cd PlantVillage-Dataset
> git sparse-checkout set "raw/color/Tomato*"
> git lfs fetch --include="raw/color/Tomato*"
> ```
>
> 或使用 `scripts/01_download_tomato_data.py` 从 HuggingFace 流式加载番茄类样本。

## 🦠 10 个番茄病害类别

| ID | 类别（中文） | 类别（PlantVillage 标签） |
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

## 📈 核心评估指标

| 指标 | 值 | 说明 |
|------|------|------|
| mAP@0.5 | 0.158 | 平均精度 |
| mAP@0.5:0.95 | 0.132 | 多阈值平均精度 |
| Precision | 0.763 | 精确率 |
| Recall | 0.100 | 召回率（数据集小导致漏检多） |
| 黄化曲叶病毒单独 mAP | 0.995 | 形态变化大的病害检测最好 |
| 自标框数 | 123 | 远超课程作业要求（≥ 50） |

## 📁 仓库结构

```
├── scripts/                    ← 完整可复跑的 Python 源码（7 个脚本）
│   ├── 01_download_tomato_data.py   从 HuggingFace 流式下载番茄子集
│   ├── 02_prepare_dataset.py        每类选图 + 8:2 划分 train/val
│   ├── 03_auto_annotate.py          HSV 分割程序辅助标注 + 预览图
│   ├── 04_train.py                  YOLOv8n 训练（30 epochs, imgsz 256）
│   ├── 05_inference.py              推理 + 单图/网格效果截图
│   ├── 06_make_ppt.py               生成讲解 PPT
│   └── 07_make_hero.py              生成项目主图
├── datasets/tomato/
│   ├── data.yaml              YOLO 数据集配置（10 类）
│   ├── images/{train,val}/    70 张番茄叶片图（256×256）
│   ├── labels/{train,val}/    YOLO 格式标注（123 个框）
│   └── ann_preview/           标注预览图（供人工核对）
├── ppt/
│   ├── 番茄叶片病害检测_讲解.pptx     讲解 PPT（12 页）
│   ├── 番茄叶片病害检测_讲解.pdf      PDF 预览
│   ├── 讲解文案.md                    录视频文案（Markdown）
│   └── 讲解文案.txt                   录视频文案（纯文本）
├── LICENSE                    ← MIT
└── README.md
```

> ⚠️ 模型权重（`runs/`、`*.pt`）与推理产物（`output/`）按 `.gitignore` 约定不入库，运行脚本 04 / 05 即可在本地重新生成。

## 🛠️ 技术栈

- **Python 3.9** 编程语言
- **PyTorch 2.8 + MPS** 深度学习（Apple Silicon 加速，CUDA 自适应）
- **Ultralytics YOLOv8n** 目标检测框架
- **OpenCV 4.13 + Pillow** 图像处理
- **python-pptx** PPT 生成
- **数据源** PlantVillage（CC BY 4.0）

## 🎬 录视频脚本

12 段讲解词已写在 `ppt/讲解文案.md`（Markdown 版）/ `讲解文案.txt`（纯文本版）。
打开 `ppt/番茄叶片病害检测_讲解.pptx` 进入演讲者视图，按文案逐页讲解即可。总时长建议 8-12 分钟。

## ⚠️ 局限与注意事项

- **数据集规模小**：仅 70 张图（train 50 / val 20），Recall 仅 0.100，漏检偏多——这是课程项目定位，指标应视为流程验证而非生产可用。
- **绝对路径**：`datasets/tomato/data.yaml` 中的 `path` 为作者本机绝对路径，换机器训练时需改为自己的数据集路径。
- **标注为程序辅助 + 人工核对**：HSV 分割对颜色与背景假设较强，个别斑块边界可能不精确。
- 文件名不含学号、姓名、学校、专业等个人信息。

---

<div align="center">
<sub>
代码基于 <a href="LICENSE">MIT License</a> 开源 ｜ 数据集 PlantVillage（CC BY 4.0）<br>
引用：Mohanty, Hughes, Salathé (2016). <em>Using Deep Learning for Image-Based Plant Disease Detection.</em> Frontiers in Plant Science.
</sub>
</div>
