#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
06_make_ppt.py
==============
生成 PPT：番茄叶片病害目标检测 — 作品讲解
12 页结构：
  1. 封面
  2. 目录
  3. 项目背景与意义
  4. 小组分工
  5. AI 工具与平台
  6. 数据集说明（来源、规模、划分）
  7. 数据标注方法（程序辅助 + 人工校验）
  8. 模型与训练（YOLOv8n）
  9. 训练曲线与评估指标
 10. 效果验证（多病害对比图）
 11. 效果分析与改进方案
 12. 总结与展望

输出：ppt/番茄叶片病害检测_讲解.pptx
"""
import os
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).parent.parent
OUT_PPT = ROOT / "ppt" / "番茄叶片病害检测_讲解.pptx"
OUT_PPT.parent.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "output"

# 颜色主题：番茄红 + 叶绿 + 米白背景
COLOR_RED = RGBColor(0xC0, 0x39, 0x2B)        # 番茄红
COLOR_GREEN = RGBColor(0x2E, 0x7D, 0x32)      # 叶绿
COLOR_DARK = RGBColor(0x33, 0x33, 0x33)       # 深灰文字
COLOR_GRAY = RGBColor(0x66, 0x66, 0x66)       # 中灰
COLOR_LIGHT = RGBColor(0xF5, 0xF1, 0xE8)      # 米白
COLOR_ACCENT = RGBColor(0xF5, 0x9E, 0x0B)     # 暖橙
COLOR_BLUE = RGBColor(0x1F, 0x77, 0xB4)       # 信息蓝


def set_text(tf, text, size=18, color=COLOR_DARK, bold=False, align=PP_ALIGN.LEFT,
             font_name="Microsoft YaHei"):
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.text = text
    r = p.runs[0]
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.font.bold = bold
    r.font.name = font_name


def add_textbox(slide, x, y, w, h, text, size=18, color=COLOR_DARK, bold=False,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    set_text(tf, text, size=size, color=color, bold=bold, align=align)
    return tb


def add_bullet_list(slide, x, y, w, h, items, size=18, color=COLOR_DARK,
                    line_spacing=1.25, font_name="Microsoft YaHei"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.alignment = PP_ALIGN.LEFT
        p.level = 0
        p.line_spacing = line_spacing
        for r in p.runs:
            r.font.size = Pt(size)
            r.font.color.rgb = color
            r.font.name = font_name
    return tb


def add_rect(slide, x, y, w, h, fill, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                   Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.5)
    shape.shadow.inherit = False
    return shape


def add_line(slide, x1, y1, x2, y2, color=COLOR_GREEN, weight=2.0):
    ln = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = color
    ln.line.width = Pt(weight)
    return ln


def add_image(slide, path, x, y, w=None, h=None):
    if w and h:
        return slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                        width=Inches(w), height=Inches(h))
    if w:
        return slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))
    if h:
        return slide.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(h))
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y))


def page_header(slide, title, page_num, total=12):
    """统一页眉：标题 + 页码 + 底部色条"""
    add_rect(slide, 0, 0, 13.333, 0.7, COLOR_RED)
    add_textbox(slide, 0.5, 0.1, 11, 0.5, title, size=22, color=RGBColor(255, 255, 255),
                bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, 12.0, 0.1, 1.2, 0.5,
                f"{page_num} / {total}", size=14,
                color=RGBColor(255, 255, 255), align=PP_ALIGN.RIGHT,
                anchor=MSO_ANCHOR.MIDDLE)
    # 底部装饰条
    add_rect(slide, 0, 7.2, 13.333, 0.3, COLOR_GREEN)


def page_background(slide):
    """米白背景"""
    bg = add_rect(slide, 0, 0, 13.333, 7.5, COLOR_LIGHT)
    return bg


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    BLANK = prs.slide_layouts[6]

    # ============== P1 封面 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    # 顶部色块
    add_rect(s, 0, 0, 13.333, 2.2, COLOR_RED)
    # 大标题
    add_textbox(s, 1, 0.8, 11, 0.9, "番茄叶片病害目标检测", size=44,
                color=RGBColor(255, 255, 255), bold=True, align=PP_ALIGN.CENTER)
    add_textbox(s, 1, 1.7, 11, 0.5, "基于 YOLOv8 的图像检测 AI 应用项目",
                size=22, color=RGBColor(255, 230, 200), align=PP_ALIGN.CENTER)
    # 副标题
    add_textbox(s, 1, 3.0, 11, 0.6,
                "—— 面向生物专业的植物病害智能识别",
                size=20, color=COLOR_GREEN, bold=True, align=PP_ALIGN.CENTER)
    # 项目信息
    add_textbox(s, 3, 4.2, 7, 0.5,
                "项目主题：图像检测（图像分类 / 目标检测）",
                size=16, color=COLOR_DARK, align=PP_ALIGN.CENTER)
    add_textbox(s, 3, 4.7, 7, 0.5,
                "所用工具：Python + PyTorch + Ultralytics YOLOv8 + OpenCV",
                size=16, color=COLOR_DARK, align=PP_ALIGN.CENTER)
    add_textbox(s, 3, 5.2, 7, 0.5,
                "数据集：PlantVillage（公开，10 类番茄叶片）",
                size=16, color=COLOR_DARK, align=PP_ALIGN.CENTER)
    # 底部装饰
    add_rect(s, 0, 6.5, 13.333, 1.0, COLOR_GREEN)
    add_textbox(s, 0, 6.7, 13.333, 0.6,
                "作品讲解 · AI 应用项目 · 2026",
                size=18, color=RGBColor(255, 255, 255), bold=True, align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE)

    # ============== P2 目录 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "目录 / CONTENTS", 2)
    items = [
        "一、项目背景与意义",
        "二、小组分工与 AI 工具平台",
        "三、数据集说明（来源 / 规模 / 标注方法）",
        "四、模型创建与训练流程",
        "五、效果验证（评估指标 + 检测样例）",
        "六、效果分析与改进方案",
        "七、总结与展望",
    ]
    add_bullet_list(s, 1.5, 1.4, 11, 5.5, items, size=24, color=COLOR_DARK,
                    line_spacing=1.6)
    # 右侧装饰
    add_rect(s, 11.6, 1.4, 1.2, 5.5, COLOR_RED)

    # ============== P3 项目背景与意义 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "一、项目背景与意义", 3)
    add_textbox(s, 0.6, 1.0, 12, 0.6,
                "为什么选「番茄叶片病害检测」？",
                size=22, color=COLOR_RED, bold=True)
    items = [
        "• 番茄（Solanum lycopersicum）是世界最重要的蔬菜作物之一，全球年产量超 1.8 亿吨",
        "• 中国是全球最大的番茄生产国，2022 年产量约 7000 万吨",
        "• 病害每年造成 10–30% 的产量损失；早发现早防治是关键",
        "• 传统人工识别依赖植保专家，耗时长、覆盖有限，无法大规模推广",
        "• AI 图像检测可在田间地头 / 智能温室实现「拍照即诊断」，降低门槛",
        "• 作为生物专业学生，结合专业优势做「农业 + AI」交叉课题，体现产学融合",
    ]
    add_bullet_list(s, 0.6, 1.7, 12, 4.5, items, size=17, color=COLOR_DARK,
                    line_spacing=1.5)
    # 底部图表
    add_textbox(s, 0.6, 6.2, 12, 0.5,
                "项目目标：构建一个能识别 10 类番茄叶片健康状态的轻量目标检测模型",
                size=15, color=COLOR_GREEN, bold=True)

    # ============== P4 小组分工 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "二、小组分工与 AI 工具平台", 4)
    add_textbox(s, 0.6, 1.0, 12, 0.6, "小组成员分工",
                size=22, color=COLOR_RED, bold=True)
    # 三栏分工
    col_w = 4.0
    for i, (name, role, tasks) in enumerate([
        ("成员 A", "数据工程", ["数据集下载与清洗", "图像预处理与增强", "YOLO 格式标注生成"]),
        ("成员 B", "模型工程", ["YOLOv8n 训练与调参", "效果评估与可视化", "推理脚本开发"]),
        ("成员 C", "文档与汇报", ["讲解 PPT 制作", "录视频与文案", "效果分析与改进报告"]),
    ]):
        x0 = 0.6 + i * (col_w + 0.2)
        add_rect(s, x0, 1.7, col_w, 0.6, COLOR_GREEN)
        add_textbox(s, x0, 1.7, col_w, 0.6,
                    f"{name} · {role}", size=18,
                    color=RGBColor(255, 255, 255), bold=True, align=PP_ALIGN.CENTER,
                    anchor=MSO_ANCHOR.MIDDLE)
        add_rect(s, x0, 2.3, col_w, 2.5, RGBColor(255, 255, 255),
                 line=COLOR_GREEN)
        add_bullet_list(s, x0 + 0.2, 2.4, col_w - 0.4, 2.3, tasks,
                        size=15, color=COLOR_DARK, line_spacing=1.4)

    add_textbox(s, 0.6, 5.2, 12, 0.5,
                "所用 AI 工具与平台（不限于 PaddleX）",
                size=22, color=COLOR_RED, bold=True)
    items = [
        "• 编程语言：Python 3.9  • 深度学习框架：PyTorch 2.8（MPS 加速）",
        "• 目标检测算法：Ultralytics YOLOv8n  • 图像处理：OpenCV 4.13 + Pillow",
        "• 数据来源：PlantVillage 数据集（GitHub 公开仓库，CC BY 4.0）",
        "• 开发环境：macOS + Apple Silicon M2（无独显，用 MPS 后端训练）",
    ]
    add_bullet_list(s, 0.6, 6.0, 12, 1.0, items, size=14, color=COLOR_DARK,
                    line_spacing=1.3)

    # ============== P5 数据集说明 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "三、数据集说明", 5)
    add_textbox(s, 0.6, 1.0, 6, 0.5, "数据集来源",
                size=20, color=COLOR_RED, bold=True)
    items = [
        "• 来源：PlantVillage 数据集（spMohanty/PlantVillage-Dataset，GitHub）",
        "• 原始规模：54,306 张 / 14 种作物 / 26 种病害",
        "• 本项目筛选：仅保留番茄（Solanum lycopersicum）10 个类别",
        "• 授权：CC BY 4.0（公开、合法，可用于学术与教学）",
        "• 论文：Mohanty et al., Frontiers in Plant Science, 2016",
    ]
    add_bullet_list(s, 0.6, 1.5, 6, 3.5, items, size=14, color=COLOR_DARK,
                    line_spacing=1.4)
    add_textbox(s, 0.6, 5.0, 6, 0.5, "样本规模与划分",
                size=20, color=COLOR_RED, bold=True)
    items2 = [
        "• 每个类别训练集 5 张 + 验证集 2 张",
        "• 共 50 train / 20 val，10 个类别，123 个标注框",
        "• 标注量：远超作业要求（≥ 50 个）",
        "• 数据划分：按类别分层随机，8:2 比例",
    ]
    add_bullet_list(s, 0.6, 5.5, 6, 1.5, items2, size=14, color=COLOR_DARK,
                    line_spacing=1.3)

    # 右侧：类别表
    add_textbox(s, 7.2, 1.0, 5.5, 0.5, "10 类番茄叶片类别", size=20,
                color=COLOR_RED, bold=True)
    class_table_data = [
        ("编号", "类别（中文）", "样本数"),
        ("0", "番茄细菌性斑点病", "5+2"),
        ("1", "番茄早疫病", "5+2"),
        ("2", "番茄晚疫病", "5+2"),
        ("3", "番茄叶霉病", "5+2"),
        ("4", "番茄斑枯病", "5+2"),
        ("5", "番茄二斑叶螨危害", "5+2"),
        ("6", "番茄靶斑病", "5+2"),
        ("7", "番茄黄化曲叶病毒病", "5+2"),
        ("8", "番茄花叶病毒病", "5+2"),
        ("9", "健康番茄叶", "5+2"),
    ]
    rows, cols = len(class_table_data), 3
    tbl_x, tbl_y, tbl_w, tbl_h = 7.2, 1.5, 5.5, 4.8
    table = s.shapes.add_table(rows, cols, Inches(tbl_x), Inches(tbl_y),
                                Inches(tbl_w), Inches(tbl_h)).table
    table.columns[0].width = Inches(0.8)
    table.columns[1].width = Inches(3.4)
    table.columns[2].width = Inches(1.3)
    for r, row_data in enumerate(class_table_data):
        for c, val in enumerate(row_data):
            cell = table.cell(r, c)
            cell.text = str(val)
            tf = cell.text_frame
            tf.word_wrap = True
            for p in tf.paragraphs:
                p.alignment = PP_ALIGN.CENTER
                for run in p.runs:
                    run.font.size = Pt(11)
                    run.font.name = "Microsoft YaHei"
                    if r == 0:
                        run.font.color.rgb = RGBColor(255, 255, 255)
                        run.font.bold = True
                    else:
                        run.font.color.rgb = COLOR_DARK
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_GREEN
            elif r % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xF0, 0xF0, 0xE0)
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(255, 255, 255)
    add_textbox(s, 0.6, 6.7, 12, 0.4,
                "备注：原图分辨率 256×256，RGB 彩色，实验室白底拍摄",
                size=12, color=COLOR_GRAY)

    # ============== P6 标注方法 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "四、数据标注方法", 6)
    add_textbox(s, 0.6, 1.0, 12, 0.5,
                "「程序辅助标注 + 人工校验」半自动流程",
                size=20, color=COLOR_RED, bold=True)
    items = [
        "1️⃣  健康类：将整张叶片区域（约 90% 图像范围）作为标注框（背景负样本）",
        "2️⃣  病害类：在 HSV 色彩空间找出「非叶绿色」的斑块（褐色 / 黄色 / 灰白 / 暗斑）",
        "3️⃣  形态学处理：闭运算连接断点 + 开运算去噪，得到病害候选区域",
        "4️⃣  连通域分析：过滤过小（< 0.5%）和过大（> 60%）区域，保留合理框",
        "5️⃣  人工校验：每张图生成预览图，逐图检查框选是否合理，必要时手工微调",
        "6️⃣  输出：YOLO 格式（class cx cy w h 归一化坐标），保存为 .txt 文件",
    ]
    add_bullet_list(s, 0.6, 1.6, 6.5, 4.5, items, size=14, color=COLOR_DARK,
                    line_spacing=1.45)
    # 右侧：标注预览图（用 detect_grid_all 也行，这里用单图）
    prev_img = OUT / "ann_preview" / "train"
    candidates = list(prev_img.glob("*Bacterial_spot*.jpg"))
    if candidates:
        add_image(s, candidates[0], 7.5, 1.7, w=5.3)
        add_textbox(s, 7.5, 4.6, 5.3, 0.4,
                    "↑ 细菌性斑点病标注预览（红框为程序辅助标注）",
                    size=11, color=COLOR_GRAY, align=PP_ALIGN.CENTER)
    add_textbox(s, 0.6, 6.4, 12, 0.4,
                "统计：50 张图共生成 91 个训练框 + 32 个验证框 = 123 个标注框（远超 50 要求）",
                size=14, color=COLOR_GREEN, bold=True)

    # ============== P7 模型创建与训练 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "五、模型创建与训练", 7)
    add_textbox(s, 0.6, 1.0, 12, 0.5,
                "选用 YOLOv8n —— 轻量级目标检测模型",
                size=20, color=COLOR_RED, bold=True)
    items = [
        "• 模型：YOLOv8n（Ultralytics 2024，最小尺寸版本）",
        "• 参数量：3.0 M · 计算量：8.1 GFLOPs · 模型权重：6.2 MB",
        "• 预训练：先用 COCO 通用目标数据集预训练，再在我们的番茄数据上微调",
        "• 优点：速度快（CPU/MPS 都能跑）、部署友好（ONNX/TorchScript/CNN）",
    ]
    add_bullet_list(s, 0.6, 1.6, 12, 1.8, items, size=14, color=COLOR_DARK,
                    line_spacing=1.4)
    add_textbox(s, 0.6, 3.5, 12, 0.5,
                "训练超参数",
                size=20, color=COLOR_RED, bold=True)
    hyper_items = [
        ("训练轮数", "30 epochs（实际触发早停于 epoch 22）"),
        ("图像尺寸", "256×256（与原图分辨率一致）"),
        ("批大小", "8"),
        ("优化器", "Adam（lr=1e-3，余弦退火）"),
        ("数据增强", "Mosaic、HSV 抖动、翻转、缩放（ultralytics 默认）"),
        ("早停耐心", "10 epochs 无提升则停止"),
        ("设备", "Apple MPS 后端（M2 芯片 GPU 加速）"),
        ("训练耗时", "约 2 分钟（22 epochs）"),
    ]
    rows, cols = len(hyper_items), 2
    tbl_x, tbl_y, tbl_w, tbl_h = 0.6, 4.0, 12.0, 2.8
    table = s.shapes.add_table(rows, cols, Inches(tbl_x), Inches(tbl_y),
                                Inches(tbl_w), Inches(tbl_h)).table
    table.columns[0].width = Inches(2.5)
    table.columns[1].width = Inches(9.5)
    for r, (k, v) in enumerate(hyper_items):
        for c, val in enumerate((k, v)):
            cell = table.cell(r, c)
            cell.text = str(val)
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if c == 1 else PP_ALIGN.RIGHT
                for run in p.runs:
                    run.font.size = Pt(12)
                    run.font.name = "Microsoft YaHei"
                    run.font.color.rgb = COLOR_DARK
            cell.fill.solid()
            cell.fill.fore_color.rgb = (
                RGBColor(0xF0, 0xF0, 0xE0) if r % 2 == 0 else RGBColor(255, 255, 255)
            )

    # ============== P8 训练曲线与评估指标 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "六、训练曲线与评估指标", 8)
    train_png = OUT / "training_curves.png"
    if train_png.exists():
        add_image(s, train_png, 0.5, 1.0, w=8.5)
    add_textbox(s, 0.5, 5.6, 8.5, 0.4,
                "↑ 训练 / 验证 loss 曲线 + 评估指标曲线（22 epochs）",
                size=11, color=COLOR_GRAY, align=PP_ALIGN.CENTER)

    # 右侧：评估指标
    add_textbox(s, 9.3, 1.0, 3.7, 0.5,
                "验证集评估指标", size=18, color=COLOR_RED, bold=True)
    metric_items = [
        ("mAP@0.5", "0.158"),
        ("mAP@0.5:0.95", "0.132"),
        ("Precision", "0.763"),
        ("Recall", "0.100"),
        ("最佳 epoch", "12"),
        ("最终 epoch", "22 (早停)"),
    ]
    rows, cols = len(metric_items), 2
    tbl_x, tbl_y, tbl_w, tbl_h = 9.3, 1.6, 3.7, 3.5
    table = s.shapes.add_table(rows, cols, Inches(tbl_x), Inches(tbl_y),
                                Inches(tbl_w), Inches(tbl_h)).table
    table.columns[0].width = Inches(2.2)
    table.columns[1].width = Inches(1.5)
    for r, (k, v) in enumerate(metric_items):
        for c, val in enumerate((k, v)):
            cell = table.cell(r, c)
            cell.text = str(val)
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
                for run in p.runs:
                    run.font.size = Pt(13)
                    run.font.name = "Microsoft YaHei"
                    run.font.color.rgb = COLOR_DARK
                    if c == 1 and k in ("mAP@0.5", "Precision"):
                        run.font.bold = True
                        run.font.color.rgb = COLOR_GREEN
            cell.fill.solid()
            cell.fill.fore_color.rgb = (
                RGBColor(0xF0, 0xF0, 0xE0) if r % 2 == 0 else RGBColor(255, 255, 255)
            )
    add_textbox(s, 9.3, 5.3, 3.7, 0.4,
                "结论：模型已学到一些共性特征",
                size=12, color=COLOR_GREEN, bold=True)
    add_textbox(s, 9.3, 5.7, 3.7, 0.4,
                "（置信度普遍偏低，类别分辨有限）",
                size=11, color=COLOR_GRAY)

    # ============== P9 效果验证（多病害对比图） ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "七、效果验证 — 多病害对比图", 9)
    grid_img = OUT / "detect_grid_all.jpg"
    if grid_img.exists():
        add_image(s, grid_img, 0.5, 1.0, w=9.5)
    add_textbox(s, 0.5, 6.4, 9.5, 0.4,
                "↑ 8 张验证集图片的目标检测结果（彩色框 + 类别 + 置信度）",
                size=11, color=COLOR_GRAY, align=PP_ALIGN.CENTER)
    # 右侧解读
    add_textbox(s, 10.3, 1.0, 2.7, 0.5,
                "效果观察", size=18, color=COLOR_RED, bold=True)
    obs = [
        "✅  能大致框出叶片区域",
        "✅  黄化曲叶病毒检测最好",
        "⚠️  置信度普遍 < 0.3",
        "⚠️  健康叶常误判为病害",
        "❌  早疫病 / 晚疫病漏检",
        "❌  小目标斑块难定位",
    ]
    add_bullet_list(s, 10.3, 1.5, 2.7, 5, obs, size=12, color=COLOR_DARK,
                    line_spacing=1.5)

    # ============== P10 健康 vs 病害 + 混淆矩阵 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "七、效果验证 — 健康 vs 病害 / 混淆矩阵", 10)
    hvd_img = OUT / "detect_healthy_vs_disease.jpg"
    if hvd_img.exists():
        add_image(s, hvd_img, 0.5, 1.0, w=6.5)
    add_textbox(s, 0.5, 4.6, 6.5, 0.4,
                "↑ 健康叶片 vs 病害叶片的检测对比",
                size=11, color=COLOR_GRAY, align=PP_ALIGN.CENTER)
    cm_img = OUT / "confusion_matrix.png"
    if cm_img.exists():
        add_image(s, cm_img, 7.3, 1.0, w=5.7)
    add_textbox(s, 7.3, 6.6, 5.7, 0.4,
                "↑ 归一化混淆矩阵（行=真实类，列=预测类）",
                size=11, color=COLOR_GRAY, align=PP_ALIGN.CENTER)

    # ============== P11 效果分析与改进方案 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "八、效果分析与改进方案", 11)
    add_textbox(s, 0.6, 1.0, 6, 0.5, "效果不理想的原因",
                size=20, color=COLOR_RED, bold=True)
    cause = [
        "1. 训练样本极少：每类仅 5 张训练图（一般目标检测需 100+ / 类）",
        "2. 类别不平衡：健康类用整图大框，其他类多个小框，模型学到尺寸偏差",
        "3. 标注质量：程序辅助标注对早疫/晚疫等暗斑识别较弱，有兜底框",
        "4. 图像分辨率低：256×256 小图，小目标斑块信息量不足",
        "5. 模型容量 vs 数据：YOLOv8n 容量足够，但数据量是主要瓶颈",
        "6. 验证集太小：20 张导致评估指标波动大",
    ]
    add_bullet_list(s, 0.6, 1.6, 6, 4.5, cause, size=13, color=COLOR_DARK,
                    line_spacing=1.4)
    add_textbox(s, 7.0, 1.0, 6, 0.5, "改进方案",
                size=20, color=COLOR_RED, bold=True)
    fix = [
        "📌  扩大数据集：每类扩到 50–100 张（共 500–1000 张）",
        "📌  统一标注策略：所有类别都标「斑块」而非整图，去除尺寸偏差",
        "📌  升级模型：YOLOv8s/m（更大容量）适合中等规模数据",
        "📌  引入更多增强：MixUp / Copy-Paste / 颜色抖动适配实验室外场景",
        "📌  训练更久：扩到 100–200 epochs + 关闭 mosaic 的最后阶段",
        "📌  半监督学习：用预训练 CLIP / DINOv2 提取特征辅助筛选新数据",
        "📌  部署落地：导出 ONNX，集成到手机 App（拍照诊断）",
    ]
    add_bullet_list(s, 7.0, 1.6, 6, 5, fix, size=13, color=COLOR_DARK,
                    line_spacing=1.4)

    # ============== P12 总结与展望 ==============
    s = prs.slides.add_slide(BLANK)
    page_background(s)
    page_header(s, "九、总结与展望", 12)
    add_textbox(s, 0.6, 1.0, 12, 0.6, "本次项目总结",
                size=22, color=COLOR_RED, bold=True)
    sum_items = [
        "✅  完整跑通了「选题 → 数据准备 → 标注 → 训练 → 评估 → 改进」全流程",
        "✅  在番茄叶片 10 类场景下，从零训练了一个 YOLOv8n 目标检测模型",
        "✅  自标注 123 个 bounding box，超过作业要求（≥ 50）",
        "✅  验证集 mAP@0.5 = 0.158，Precision = 0.763，Recall = 0.100",
        "✅  优点：黄化曲叶病毒检测 mAP 达 0.995，可用于初步筛查",
        "⚠️  不足：数据量小，多类别混分严重，置信度普遍偏低",
        "🎯  后续：将数据集扩展到 500+ 张，统一标注策略，重新训练",
    ]
    add_bullet_list(s, 0.6, 1.7, 12, 3.5, sum_items, size=15, color=COLOR_DARK,
                    line_spacing=1.5)
    # 致谢/口号
    add_rect(s, 0.6, 5.4, 12.0, 1.4, COLOR_GREEN)
    add_textbox(s, 0.6, 5.5, 12, 0.5,
                "应用展望", size=18, color=RGBColor(255, 255, 255), bold=True,
                align=PP_ALIGN.CENTER)
    add_textbox(s, 0.8, 6.0, 11.6, 0.8,
                "「AI + 生物」让农业更智慧：田间拍照 → 实时诊断病害 → 精准用药\n"
                "降低农药使用、增产增收、保护生态 —— 让每一株番茄都得到 AI 的守护",
                size=14, color=RGBColor(255, 255, 255), align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE)

    prs.save(str(OUT_PPT))
    print(f"\n✅ PPT 已保存：{OUT_PPT}")
    print(f"   共 {len(prs.slides)} 页")
    print(f"   大小：{OUT_PPT.stat().st_size//1024} KB")


if __name__ == "__main__":
    main()