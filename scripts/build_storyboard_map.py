# -*- coding: utf-8 -*-
"""分镜与现场走位对照表（单页）。"""
from __future__ import annotations

import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)

OUT = r"D:\学习\传智杯\02-国赛交付\02-演示视频\分镜与走位对照表-SciTrace.pdf"

pdfmetrics.registerFont(TTFont("MSYH", r"C:\Windows\Fonts\msyh.ttc", subfontIndex=0))
pdfmetrics.registerFont(TTFont("MSYHBD", r"C:\Windows\Fonts\msyhbd.ttc", subfontIndex=0))
pdfmetrics.registerFontFamily("MSYH", normal="MSYH", bold="MSYHBD",
                              italic="MSYH", boldItalic="MSYHBD")

INK = colors.HexColor("#16202B")
PRIMARY = colors.HexColor("#123F58")
ACCENT = colors.HexColor("#1B7C8C")
GOLD = colors.HexColor("#A97B34")
LIGHT = colors.HexColor("#F3F6F8")
BORDER = colors.HexColor("#D5DEE4")
MUTED = colors.HexColor("#5B6B77")
WARN = colors.HexColor("#9E4227")
WARNBG = colors.HexColor("#FBF1ED")
OKBG = colors.HexColor("#EFF6F2")
OKC = colors.HexColor("#2C6B4F")

PW, PH = A4
LM = RM = 14 * mm
TM = 15 * mm
BM = 12 * mm
CW = PW - LM - RM

st = {}
st["title"] = ParagraphStyle("t", fontName="MSYHBD", fontSize=17.5, leading=24,
                             textColor=PRIMARY, spaceAfter=3, wordWrap="CJK")
st["sub"] = ParagraphStyle("s", fontName="MSYH", fontSize=9.2, leading=14,
                           textColor=MUTED, spaceAfter=8, wordWrap="CJK")
st["body"] = ParagraphStyle("b", fontName="MSYH", fontSize=9.1, leading=14.6,
                            textColor=INK, alignment=TA_JUSTIFY, spaceAfter=4, wordWrap="CJK")
st["cell"] = ParagraphStyle("c", fontName="MSYH", fontSize=8.5, leading=12,
                            textColor=INK, wordWrap="CJK")
st["cellc"] = ParagraphStyle("cc", parent=st["cell"], alignment=TA_CENTER)
st["head"] = ParagraphStyle("h", fontName="MSYHBD", fontSize=8.5, leading=12,
                            textColor=colors.white, wordWrap="CJK")
st["headc"] = ParagraphStyle("hc", parent=st["head"], alignment=TA_CENTER)


def table(rows, widths, align):
    data = []
    for r, row in enumerate(rows):
        line = []
        for c, cell in enumerate(row):
            if r == 0:
                line.append(Paragraph(cell, st["headc"] if align[c] == "c" else st["head"]))
            else:
                line.append(Paragraph(cell, st["cellc"] if align[c] == "c" else st["cell"]))
        data.append(line)
    tb = Table(data, colWidths=widths, repeatRows=1)
    cmds = [("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
            ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    for i in range(1, len(rows)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    tb.setStyle(TableStyle(cmds))
    return tb


def note(title, body, bg=WARNBG, bar=WARN):
    inner = [Paragraph(f"<b>{title}</b>", ParagraphStyle(
        "nt", fontName="MSYHBD", fontSize=9.0, leading=13, textColor=bar, wordWrap="CJK")),
        Spacer(1, 2), Paragraph(body, ParagraphStyle(
            "nb", fontName="MSYH", fontSize=8.7, leading=13.8, textColor=INK,
            alignment=TA_JUSTIFY, wordWrap="CJK"))]
    tb = Table([[inner]], colWidths=[CW])
    tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg),
                            ("LINEBEFORE", (0, 0), (0, -1), 2.4, bar),
                            ("LEFTPADDING", (0, 0), (-1, -1), 8),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                            ("TOPPADDING", (0, 0), (-1, -1), 6),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return tb


def on_page(canv, doc):
    canv.saveState()
    canv.setFont("MSYH", 7.5)
    canv.setFillColor(MUTED)
    canv.drawString(LM, PH - 9 * mm, "SciTrace·文溯　演示视频分镜 与 现场走位 对照表")
    canv.drawRightString(PW - RM, PH - 9 * mm, "2026-11-30")
    canv.drawCentredString(PW / 2, BM - 6 * mm, str(doc.page))
    canv.restoreState()


story = []
story.append(Paragraph("分镜 与 现场走位 对照表", st["title"]))
story.append(Paragraph(
    "左边是 4 分钟演示视频的五个段落，右边是答辩现场 Demo 的八步走位。两边共用同一批数字，但<b>不是同一套话</b>：视频是录播、语速 4.5 字/秒；现场要放慢、允许被打断。", st["sub"]))

rows = [
    ["视频镜号", "时间", "现场步", "共用内容（台词 / 动作）", "差异与提醒"],
    ["S1 片名", "0:00–0:10", "—", "片名「SciTrace · 文溯」+ 一行小字「第九届传智杯 B 组 · 个人赛」", "现场不放片头，直接口头开场；片名只在 PPT 或封面出现"],
    ["S1 定位句", "0:10–0:20", "开场第一句", "「这不是给科研软件加个 AI 按钮——拿掉模型，它就不成立。这，就叫 AI 原生」", "只口头讲、不配画面；全片 AI 原生只说这一次，答辩勿重复"],
    ["S1 库规模", "0:20–0:25", "步 1", "「21 篇论文，2673 个文本块，每一块都带着页码和坐标」", "视频配角标；现场用手指屏幕右上角数字"],
    ["S2-1 第 6 作者", "0:25–0:55", "步 4", "同一句话术：第 6 作者是谁、属于哪个机构", "视频先展示库再进单篇；现场直接进单篇，省 20 秒"],
    ["S2-2 点页码跳页", "0:55–1:10", "步 3", "「点一下——红框就是署名那一行」", "视频放大 150% + 描红 2px；现场不能放大，用鼠标画圈代替"],
    ["S2-3 GPU 数字题", "1:10–1:35", "步 2", "「八张 NVIDIA P100，落在<b>第 7 页</b>的 3.2.2 节」", "页码两边已统一为第 7 页（原分镜误写第 8 页，已改）"],
    ["S2-4 拒答", "1:35–1:45", "步 5", "「查不到就说查不到，这是产品主张」", "视频问「作者本科在哪读的」，现场问「总参数量」——两题都能拒答，别混用同一题"],
    ["S3 多文对比", "1:45–2:10", "步 6", "512 / 1024 / 2048，三篇分别给页码", "现场只做上下文长度，别现场演示综述（生成慢、易卡）"],
    ["S3 综述", "2:10–2:20", "—", "每条结论挂引用", "只在视频里出现；现场口头说一句「综述每条也挂引用」即可"],
    ["S4 AI 协同", "2:20–3:20", "—", "三屏：豆包下卡 → Codex 改 → 我核验（diff / health / 九题复跑）", "<b>现场不演示</b>，只在 Q9「代码是不是 AI 写的」里口头讲；视频里必须占满 60 秒"],
    ["S5 稳定性", "3:20–3:50", "—", "「删掉库文件再重启，0.3 秒自动恢复到 21 篇 2673 块」", "现场不删库，只口头说；视频可放 health 端点画面"],
    ["S5 收尾句", "3:50–4:00", "步 8 + 收尾", "「让大模型的每一句结论，都留下出处」+ 一句「归个类叫 Grounded AI，有据生成」", "现场这句放在图谱之后，作为整场最后一句；术语只念一次"],
    ["（现场独有）", "—", "步 7", "上传 v1 → 相似度 0.8490 → 版本对比 40→36", "<b>视频里没有</b>；现场补这一步，用来回答「你怎么判断同源版本」"],
    ["（现场独有）", "—", "步 8", "引用图谱 21 节点、时间倒错 0", "<b>视频里没有</b>；现场展示「库里谁引了谁」"],
]
story.append(table(rows, [21 * mm, 17 * mm, 15 * mm, 66 * mm, CW - 119 * mm],
                   align=["l", "c", "c", "l", "l"]))
story.append(Spacer(1, 3))
story.append(note("两边唯一的硬冲突已经修掉",
                  "分镜里原写「落在第八页的 3.2.2 节」，实测 GPU 那句在 PDF <b>第 7 页</b>（第 8 页是结果表）。已改分镜并重出 PDF；答辩材料里本来就是第 7 页。现在视频、走位、技术文档三处页码一致。"))

story.append(Spacer(1, 4))
story.append(note("三条使用纪律",
                  "① <b>不要照着视频台词念现场</b>。视频台词是 4.5 字/秒的录播节奏，现场念会显得很赶；现场把每句压到 15 字以内，留被打断的余地。"
                  "② <b>数字只报三个</b>：21 篇 / 2673 块、9 有据 8 答对 0 崩溃、0.63 阈值。其余数字被问到再说，报多了必错。"
                  "③ <b>拒答只演一次</b>。视频里一次、现场一次，都是同一步：问一个原文没写的东西，然后停两秒不说话，让评委看清「未提及」。",
                  bg=OKBG, bar=OKC))

story.append(Spacer(1, 4))
story.append(note("如果现场时间被砍到 3 分钟",
                  "砍顺序：先砍步 7（去重）→ 再砍步 8（图谱）→ 再砍步 4（作者机构）。<b>永远保留</b>步 2（数字题 + 跳页）、步 5（拒答）、步 6（多文）。这三步是三条断言的最小证明集。",
                  bg=LIGHT, bar=GOLD))

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=LM, rightMargin=RM,
                      topMargin=TM, bottomMargin=BM, title="分镜与走位对照表",
                      author="唐丽晴")
frame = Frame(LM, BM, CW, PH - TM - BM, id="f", leftPadding=0, rightPadding=0,
              topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])
doc.build(story)
print("OK", OUT, "size_kb", round(os.path.getsize(OUT) / 1024, 1))
