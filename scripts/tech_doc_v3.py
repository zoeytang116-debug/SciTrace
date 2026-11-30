# -*- coding: utf-8 -*-
"""SciTrace 技术文档 v3.0（国赛版）构建脚本。正文统一用三引号，内部引号用「」。"""
from __future__ import annotations

import math
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph,
                                Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

BASE = r"D:\学习\传智杯"
OUT = os.path.join(BASE, "02-国赛交付", "01-技术文档", "技术文档-SciTrace-国赛版.pdf")

pdfmetrics.registerFont(TTFont("MSYH", r"C:\Windows\Fonts\msyh.ttc", subfontIndex=0))
pdfmetrics.registerFont(TTFont("MSYHBD", r"C:\Windows\Fonts\msyhbd.ttc", subfontIndex=0))
pdfmetrics.registerFontFamily("MSYH", normal="MSYH", bold="MSYHBD",
                              italic="MSYH", boldItalic="MSYHBD")

INK = colors.HexColor("#16202B")
PRIMARY = colors.HexColor("#123F58")
ACCENT = colors.HexColor("#1B7C8C")
ACCENT_L = colors.HexColor("#7FB3BD")
GOLD = colors.HexColor("#A97B34")
LIGHT = colors.HexColor("#F3F6F8")
LIGHT2 = colors.HexColor("#E8F0F3")
BORDER = colors.HexColor("#D5DEE4")
MUTED = colors.HexColor("#5B6B77")
WARN = colors.HexColor("#9E4227")
WARNBG = colors.HexColor("#FBF1ED")
OK = colors.HexColor("#2C6B4F")
OKBG = colors.HexColor("#EFF6F2")

PW, PH = A4
LM = RM = 19 * mm
TM = 24 * mm
BM = 18 * mm
CW = PW - LM - RM

S = {}
S["body"] = ParagraphStyle("body", fontName="MSYH", fontSize=9.6, leading=16.2,
                           textColor=INK, alignment=TA_JUSTIFY, spaceAfter=6, wordWrap="CJK")
S["li"] = ParagraphStyle("li", parent=S["body"], leftIndent=13, bulletIndent=2, spaceAfter=3.5)
S["h2"] = ParagraphStyle("h2", fontName="MSYHBD", fontSize=12.2, leading=18,
                         textColor=PRIMARY, spaceBefore=13, spaceAfter=6, wordWrap="CJK")
S["cap"] = ParagraphStyle("cap", fontName="MSYH", fontSize=8.2, leading=12,
                          textColor=MUTED, alignment=TA_CENTER, spaceBefore=3,
                          spaceAfter=9, wordWrap="CJK")
S["cell"] = ParagraphStyle("cell", fontName="MSYH", fontSize=8.4, leading=12.2,
                           textColor=INK, wordWrap="CJK")
S["cellc"] = ParagraphStyle("cellc", parent=S["cell"], alignment=TA_CENTER)
S["head"] = ParagraphStyle("head", fontName="MSYHBD", fontSize=8.4, leading=12.2,
                           textColor=colors.white, wordWrap="CJK")
S["headc"] = ParagraphStyle("headc", parent=S["head"], alignment=TA_CENTER)
S["code"] = ParagraphStyle("code", fontName="Courier", fontSize=7.6, leading=11.2,
                           textColor=colors.HexColor("#1E2A33"))


def P(t, st="body"):
    return Paragraph(t, S[st])


def li(t):
    return Paragraph(t, S["li"], bulletText="·")


_TOC_N = [0]


def H2(t, toc=True):
    p = Paragraph(t, S["h2"])
    if toc:
        _TOC_N[0] += 1
        p._toc_level, p._toc_text, p._toc_key = 1, t, "h%03d" % _TOC_N[0]
    return p


def caption(t):
    return Paragraph(t, S["cap"])


class Chapter(Flowable):
    def __init__(self, no, title, en=""):
        Flowable.__init__(self)
        self.no, self.title, self.en = no, title, en
        self.width, self.height = CW, 52
        label = "第 %d 章  %s" % (no, title) if isinstance(no, int) else "%s　%s" % (no, title)
        self._toc_level, self._toc_text, self._toc_key = 0, label, "ch%s" % no

    def draw(self):
        c = self.canv
        w, h = self.width, self.height
        c.setFillColor(PRIMARY)
        c.roundRect(0, 0, w, h, 2, stroke=0, fill=1)
        c.setFillColor(ACCENT)
        c.rect(0, 0, 4, h, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#2E5D75"))
        c.setFont("MSYHBD", 34)
        c.drawRightString(w - 14, 8, "%02d" % self.no if isinstance(self.no, int) else str(self.no))
        c.setFillColor(colors.white)
        c.setFont("MSYHBD", 17)
        c.drawString(16, 21, self.title)
        if self.en:
            c.setFillColor(ACCENT_L)
            c.setFont("MSYH", 7.6)
            c.drawString(17, 11, self.en)


def table(rows, widths, header=True, zebra=True, align=None, first_col_bold=False, pad=4.2):
    data = []
    for ri, row in enumerate(rows):
        line = []
        for ci, cell in enumerate(row):
            txt = str(cell)
            a = align[ci] if align else "l"
            if ri == 0 and header:
                line.append(Paragraph(txt, S["headc"] if a == "c" else S["head"]))
            else:
                if first_col_bold and ci == 0 and "<b>" not in txt:
                    txt = "<b>%s</b>" % txt
                line.append(Paragraph(txt, S["cellc"] if a == "c" else S["cell"]))
        data.append(line)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), pad),
            ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("LINEBELOW", (0, 0), (-1, -1), 0.4, BORDER)]
    if header:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), PRIMARY)]
    if zebra:
        for i in range(1 if header else 0, len(rows)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(cmds))
    return t


def kpi(items):
    widths = [CW / len(items)] * len(items)
    vals = [Paragraph(v, ParagraphStyle("kv%d" % i, fontName="MSYHBD", fontSize=15, leading=19,
                                        textColor=ACCENT, alignment=TA_CENTER))
            for i, (v, _) in enumerate(items)]
    labs = [Paragraph(l, ParagraphStyle("kl%d" % i, fontName="MSYH", fontSize=7.4, leading=10.5,
                                        textColor=MUTED, alignment=TA_CENTER, wordWrap="CJK"))
            for i, (_, l) in enumerate(items)]
    t = Table([vals, labs], colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                           ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                           ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.white),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("TOPPADDING", (0, 0), (-1, 0), 8),
                           ("BOTTOMPADDING", (0, 0), (-1, 0), 1),
                           ("TOPPADDING", (0, 1), (-1, 1), 0),
                           ("BOTTOMPADDING", (0, 1), (-1, 1), 8)]))
    return t


class Callout(Flowable):
    def __init__(self, label, text, bg=LIGHT2, bar=ACCENT):
        Flowable.__init__(self)
        self.bg, self.bar = bg, bar
        self.width = CW
        self.para = Paragraph(text, ParagraphStyle("co", fontName="MSYH", fontSize=9.2,
                                                   leading=15.4, textColor=INK, wordWrap="CJK"))
        self.lab = Paragraph(label, ParagraphStyle("col", fontName="MSYHBD", fontSize=7.6,
                                                   leading=10, textColor=bar))
        self.ph = self.para.wrap(self.width - 26, 4000)[1]
        self.lab.wrap(self.width - 26, 20)
        self.height = self.ph + 22

    def draw(self):
        c = self.canv
        c.setFillColor(self.bg)
        c.setStrokeColor(self.bg)
        c.roundRect(0, 0, self.width, self.height, 2, stroke=0, fill=1)
        c.setFillColor(self.bar)
        c.rect(0, 0, 3.2, self.height, stroke=0, fill=1)
        self.lab.drawOn(c, 12, self.height - 13)
        self.para.drawOn(c, 12, 11)


class ArchDiagram(Flowable):
    def __init__(self):
        Flowable.__init__(self)
        self.width = CW
        self.height = 318

    def _box(self, c, x, y, w, h, title, sub="", fill=None, text=colors.white,
             dashed=False, fs=8.6):
        c.saveState()
        if fill:
            c.setFillColor(fill)
        if dashed:
            c.setDash(2.2, 2.2)
            c.setStrokeColor(ACCENT)
            c.setLineWidth(0.9)
            c.roundRect(x, y, w, h, 2.5, stroke=1, fill=1 if fill else 0)
        else:
            c.setStrokeColor(fill or BORDER)
            c.roundRect(x, y, w, h, 2.5, stroke=1, fill=1)
        c.restoreState()
        c.setFillColor(text)
        c.setFont("MSYHBD", fs)
        c.drawCentredString(x + w / 2, y + h / 2 + (3 if sub else -3), title)
        if sub:
            c.setFont("MSYH", 6.8)
            c.setFillColor(ACCENT_L if text == colors.white else MUTED)
            c.drawCentredString(x + w / 2, y + h / 2 - 8, sub)

    def _arrow(self, c, x1, y1, x2, y2):
        c.saveState()
        c.setStrokeColor(ACCENT_L)
        c.setLineWidth(0.9)
        c.line(x1, y1, x2, y2)
        ang = math.atan2(y2 - y1, x2 - x1)
        for s in (0.42, -0.42):
            c.line(x2, y2, x2 - 4.2 * math.cos(ang + s), y2 - 4.2 * math.sin(ang + s))
        c.restoreState()

    def draw(self):
        c = self.canv
        w = self.width
        self._box(c, 0, 286, w, 30, "浏览器端 · 单页前端",
                  "零构建 · 单文件 91.5 KB · CDN 依赖", PRIMARY)
        self._arrow(c, w / 2, 286, w / 2, 268)
        self._box(c, 0, 238, w, 30, "FastAPI 网关 · main.py（777 行）",
                  "HTTP 端点 · Pydantic 校验 · SSE 流式", colors.HexColor("#1B5771"))
        self._arrow(c, w / 2, 238, w / 2, 224)
        cy, ch = 40, 184
        c.saveState()
        c.setFillColor(LIGHT)
        c.setStrokeColor(BORDER)
        c.setLineWidth(0.6)
        c.roundRect(0, cy, w, ch, 3, stroke=1, fill=1)
        c.setFillColor(MUTED)
        c.setFont("MSYHBD", 7.2)
        c.drawString(9, cy + ch - 12, "能力层 · 全部本地执行，模型无权改写")
        c.restoreState()
        bw = (w - 26) / 4
        for y, boxes in [
            (150, [("parsing.py", "版面解析 · 939 行"), ("store.py", "SQLite 存储 · 196 行"),
                   ("retrieval.py", "BM25+TFIDF+RRF · 159 行"), ("agent.py", "任务规划 · 865 行")]),
            (100, [("dedup.py", "三信号去重 · 342 行"), ("graph.py", "引用图谱 · 261 行"),
                   ("local_qa.py", "拒答判定 · 295 行"), ("config.py", "参数集中 · 69 行")]),
        ]:
            for i, (t1, t2) in enumerate(boxes):
                self._box(c, 9 + i * (bw + 2.6), y, bw, 32, t1, t2,
                          fill=colors.white, text=PRIMARY, fs=7.8)
        c.setFillColor(MUTED)
        c.setFont("MSYH", 6.6)
        c.drawCentredString(w / 2, 78, "↑ 由 agent.py 按执行计划编排调用")
        self._box(c, 60, 6, w - 120, 26, "DeepSeek · deepseek-chat（OpenAI 兼容端点）",
                  "仅负责措辞，不参与事实判定", fill=None, text=PRIMARY, dashed=True, fs=8.2)
        self._arrow(c, 30, cy, 30, 34)


class Pipeline(Flowable):
    STEPS = [("上传", "PDF 校验"), ("解析", "字号加编号"), ("切块", "820 / 160"),
             ("索引", "page+bbox"), ("检索", "BM25 ∥ TFIDF"), ("融合", "RRF 60 → Top8"),
             ("措辞", "强制 [Pn]"), ("渲染", "跳页加高亮")]

    def __init__(self):
        Flowable.__init__(self)
        self.width = CW
        self.height = 118

    def draw(self):
        c = self.canv
        w = self.width
        seg = w / 4
        for row in range(2):
            y = 74 - row * 52
            for i in range(4):
                k = row * 4 + i
                title, sub = self.STEPS[k]
                x = i * seg + 4
                bw = seg - 7
                c.setFillColor(PRIMARY if row == 0 else ACCENT)
                c.setStrokeColor(colors.white)
                c.setLineWidth(1.6)
                c.roundRect(x, y, bw, 38, 3, stroke=1, fill=1)
                c.setFillColor(colors.white)
                c.setFont("MSYHBD", 8.6)
                c.drawCentredString(x + bw / 2, y + 22, "%d  %s" % (k + 1, title))
                c.setFont("MSYH", 6.2)
                c.setFillColor(colors.HexColor("#D7E6EC"))
                c.drawCentredString(x + bw / 2, y + 10, sub)
        c.setStrokeColor(ACCENT_L)
        c.setLineWidth(0.9)
        c.line(w - 6, 74, w - 6, 96)
        c.line(w - 6, 96, 10, 96)
        c.line(10, 96, 10, 74)
        c.line(w - 6, 74, w - 8, 77)
        c.line(10, 74, 8, 77)


def codeblock(txt):
    pre = Preformatted(txt, S["code"], maxLineLength=112)
    t = Table([[pre]], colWidths=[CW], hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F7F9FA")),
                           ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                           ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t


def cover_bg(c, doc):
    c.saveState()
    c.setFillColor(colors.white)
    c.rect(0, 0, PW, PH, stroke=0, fill=1)
    top = 258
    c.setFillColor(PRIMARY)
    c.rect(0, PH - top, PW, top, stroke=0, fill=1)
    c.setStrokeColor(colors.HexColor("#2A5871"))
    c.setLineWidth(0.5)
    for i in range(1, 12):
        x = PW - 14 - i * 26
        c.line(x, PH - top, x, PH)
    c.setStrokeColor(colors.HexColor("#3C6C86"))
    for j in range(1, 6):
        y = PH - top + j * 26
        c.line(PW - 14 - 11 * 26, y, PW - 14, y)
    c.setFillColor(GOLD)
    c.rect(0, PH - top - 3.2, PW, 3.2, stroke=0, fill=1)
    c.restoreState()


def body_bg(c, doc):
    c.saveState()
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.5)
    c.line(LM, PH - 16 * mm, PW - RM, PH - 16 * mm)
    c.setFont("MSYH", 7)
    c.setFillColor(MUTED)
    c.drawString(LM, PH - 14 * mm, "SciTrace · 文溯｜技术文档 v3.0（国赛版）")
    c.drawRightString(PW - RM, PH - 14 * mm, "第九届传智杯 · AI 大模型创新应用挑战赛")
    c.line(LM, 13 * mm, PW - RM, 13 * mm)
    c.setFont("MSYHBD", 8.4)
    c.setFillColor(ACCENT)
    c.drawCentredString(PW / 2, 9.4 * mm, "%02d" % doc.page)
    c.restoreState()


class TechDoc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        BaseDocTemplate.__init__(self, fn, pagesize=A4, leftMargin=LM, rightMargin=RM,
                                 topMargin=TM, bottomMargin=BM,
                                 title="SciTrace 文溯 技术文档 v3.0（国赛版）",
                                 author="唐丽晴 · 山西科技学院",
                                 subject="第九届传智杯 AI 大模型创新应用挑战赛 · B 组")
        fr = Frame(LM, BM, CW, PH - TM - BM, id="f", leftPadding=0, rightPadding=0,
                   topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[fr], onPage=cover_bg),
            PageTemplate(id="body", frames=[fr], onPage=body_bg)])

    def afterFlowable(self, f):
        if hasattr(f, "_toc_level"):
            key = f._toc_key
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (f._toc_level, f._toc_text, self.page, key))


# ================================================================ 封面
def cover(story):
    story.append(Spacer(1, 26))
    story.append(Paragraph("TECHNICAL DOCUMENT · V3.0 / NATIONAL FINAL",
                           ParagraphStyle("ck", fontName="MSYH", fontSize=8, leading=11,
                                          textColor=ACCENT_L)))
    story.append(Spacer(1, 12))
    story.append(Paragraph("SciTrace", ParagraphStyle("ct", fontName="MSYHBD", fontSize=44,
                                                     leading=50, textColor=colors.white)))
    story.append(Spacer(1, 2))
    g = Table([[""]], colWidths=[38], rowHeights=[2])
    g.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GOLD)]))
    story.append(g)
    story.append(Spacer(1, 8))
    story.append(Paragraph("文溯 · 可溯源的科研阅读助手",
                           ParagraphStyle("cs", fontName="MSYH", fontSize=15, leading=22,
                                          textColor=colors.HexColor("#C9DCE4"), wordWrap="CJK")))
    story.append(Spacer(1, 7))
    story.append(Paragraph("每一句回答，都能点回原文那一页那一行",
                           ParagraphStyle("cs2", fontName="MSYH", fontSize=15, leading=22,
                                          textColor=colors.HexColor("#C9DCE4"), wordWrap="CJK")))
    story.append(Spacer(1, 40))
    story.append(Paragraph("技术文档", ParagraphStyle("ct2", fontName="MSYHBD", fontSize=20,
                                                   leading=26, textColor=PRIMARY)))
    story.append(Spacer(1, 4))
    story.append(Paragraph("架构设计 · 意图控制策略 · 可复现性论证",
                           ParagraphStyle("ct3", fontName="MSYH", fontSize=10, leading=14,
                                          textColor=MUTED, wordWrap="CJK")))
    story.append(Spacer(1, 26))
    meta = [("参赛者", "唐丽晴"), ("院校", "山西科技学院 · 计算机科学与技术"),
            ("组别 / 形式", "B 组（本科）· 个人赛"), ("赛道", "AI 大模型创新应用挑战赛"),
            ("省赛成绩", "一等奖 · 91 分 · B 组山西省第 1 名"), ("文档版本", "v3.0 · 2026 年 11 月")]
    cells = [[Paragraph(k, ParagraphStyle("mk", fontName="MSYH", fontSize=7.4, leading=10,
                                          textColor=MUTED)),
              Paragraph(v, ParagraphStyle("mv", fontName="MSYHBD", fontSize=11, leading=15,
                                          textColor=PRIMARY, wordWrap="CJK"))] for k, v in meta]
    mt = Table(cells, colWidths=[74, CW - 74], hAlign="LEFT")
    mt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
                            ("LEFTPADDING", (0, 0), (-1, -1), 0),
                            ("LINEBELOW", (0, 0), (-1, -2), 0.4, BORDER)]))
    story.append(mt)
    story.append(Spacer(1, 132))
    rule = Table([[""]], colWidths=[CW], rowHeights=[0.6])
    rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), BORDER)]))
    story.append(rule)
    story.append(Spacer(1, 7))
    foot = Table([[Paragraph("全国总决赛 · 作品材料：技术文档 / 演示视频 / 代码仓库 / 在线演示",
                             ParagraphStyle("f1", fontName="MSYH", fontSize=8, leading=12,
                                            textColor=MUTED, wordWrap="CJK")),
                   Paragraph("2026 年 11 月",
                             ParagraphStyle("f2", fontName="MSYH", fontSize=8, leading=12,
                                            textColor=MUTED, alignment=2))]],
                 colWidths=[CW * 0.72, CW * 0.28], hAlign="LEFT")
    foot.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                              ("TOPPADDING", (0, 0), (-1, -1), 0),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    story.append(foot)
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())


# ================================================================ 摘要
def abstract(story):
    story.append(Paragraph("摘要", ParagraphStyle("ab", fontName="MSYHBD", fontSize=15,
                                                leading=20, textColor=PRIMARY, spaceAfter=8)))
    story.append(P("""大模型读论文最严重的问题不是答得不准，而是<b>答错了使用者无法察觉</b>。科研场景里一条编造的引文就足以毁掉整段综述的可信度，而现有工具把是否可信的判断成本全部推给了人。SciTrace（文溯）把这个判断成本转成机器必须承担的硬约束：每条结论绑定原文页码与矩形坐标，每一条参考文献只能来自库内真实条目，证据不足则明确拒答并公开已尝试的检索路径。"""))
    story.append(P("""本文档是国赛版本，重点回答三个评审最关心的问题：<b>架构为什么能保证不幻觉</b>（第 2、3 章）、<b>意图如何被控制而不是被请求</b>（第 3 章）、<b>结论如何被第三方复现</b>（第 6 章）。所有数字均来自真实接口调用与真实文件解析，反例与失败记录一并公开（6.5 节）。"""))
    story.append(Spacer(1, 6))
    story.append(kpi([("21 篇", "真实文献入库（官方 39 份测试集内）"), ("2673", "带 page + bbox 的语义块"),
                      ("9 / 9", "官方九题均有证据产出"), ("8 / 9", "完整答对且可点回原文")]))
    story.append(Spacer(1, 7))
    story.append(kpi([("0.63", "去重阈值 · 由数据双向夹定"), ("0.4399", "正负样本文本空隙"),
                      ("5.94 s", "单份 PDF 平均解析耗时"), ("0", "崩溃 / 500")]))
    story.append(Spacer(1, 9))
    story.append(Callout("一句话结论", """本作品没有让模型更聪明，而是让它<b>没有机会说谎</b>：事实判定、页码定位、引用白名单全部由本地代码裁决，大模型只被允许把给定证据改写成通顺中文。"""))
    story.append(H2("本文档结构与评分维度的对应", toc=False))
    story.append(P("""命题书与官网赛事页的评分口径存在差异（前者功能与工程质量合计 30%，后者拆为全栈质量 10% + 学术价值 10%）。本文档两套口径都照顾，不择一隐去。"""))
    story.append(table([["评分维度（命题书口径）", "权重", "本文档对应章节", "可核验证据"],
                        ["AI 技术深度", "35%", "第 2、3、4 章", "检索代码级参数、6 条意图路由、8 个 Prompt 调用点审计"],
                        ["产品功能与工程质量", "30%", "第 5、7 章", "六模块全部跑通；后端 4058 行分 11 模块；四类故障均返回中文原因"],
                        ["创新性", "15%", "第 8 章", "阈值夹定法、bbox 级溯源、裁决与表达分离架构"],
                        ["用户体验", "10%", "5.2、7.2 节", "答案与拒答同等显眼；证据链端点回显候选与已试查询"],
                        ["实用性", "10%", "第 1、6 章", "39 份真实数据；评审期真实公网部署与保活"]],
                       [112, 40, 120, CW - 272], align=["l", "c", "l", "l"], first_col_bold=True))
    story.append(caption("表 0-1　评分维度与本文档章节的对应关系"))


# ================================================================ 第 1 章
def ch1(story):
    story.append(Chapter(1, "项目概述与问题定义", "OVERVIEW & PROBLEM DEFINITION"))
    story.append(Spacer(1, 9))
    story.append(H2("1.1　一句话定位"))
    story.append(P("""<b>每一句回答都能点回原文那一页那一行。</b>上传 PDF 后，系统自动建立版面感知的结构化索引（标题树、作者机构、参考文献、页码、文本块坐标）；此后任何提问都返回答案加可点击的证据锚点，证据不足时明确拒答。"""))
    story.append(H2("1.2　真实痛点：可验证地带的缺失"))
    story.append(P("""使用者面对大模型读论文时只有两个选项：全信，或全不信。中间缺少一块可以<b>花三十秒自行核实</b>的地带。这块地带缺失带来三个具体后果：综述写作时无法确认某句判断出自哪一篇；投稿前无法逐条核验参考文献是否真实存在；预印本多次改版后无法确认某段结论是否已被作者撤回。"""))
    story.append(P("""本作品把可验证做成硬约束，而不是提示词里的礼貌请求："""))
    story.append(li("""答案中每个结论句必须挂 <b>[Pn]</b> 锚点，点击即跳到原 PDF 对应页并画出矩形高亮（bbox，而非估算页码）；"""))
    story.append(li("""参考文献不允许模型自由生成，只能从库内真实条目中挑选，未命中即剔除并显示「已拒绝 N 条」；"""))
    story.append(li("""检索不到证据时输出「文献中未提及」，同时列出候选片段与已尝试的查询词，让使用者判断是文献确实没说，还是检索没找到。"""))
    story.append(Spacer(1, 4))
    story.append(H2("1.3　三条可证伪的断言"))
    story.append(P("""为避免「效果显著提升」这类无法验收的说法，项目在开发初期就把主张压缩成三条可被数据否证的断言，每条都先定标准再改代码："""))
    story.append(table([["#", "断言", "验收判据（改前须记录，改后须重测）", "实测"],
                        ["A1", "不看文件名也能认出同源版本", "负样本最高分 &lt; 阈值 &lt; 正样本分，且空隙 ≥ 0.10", "0.4091 &lt; 0.63 &lt; 0.8490，空隙 0.4399"],
                        ["A2", "每个结论可定位到 page + bbox", "锚点可点击、可跳页、矩形框落在原文对应文本上", "3.2.2 节定位 p4，bbox [108.0, 630.8, 230.6, 640.7]"],
                        ["A3", "零虚构参考文献", "模型输出的每条引用必须能在库内命中，否则剔除并计数", "白名单过滤已实现；计数逻辑存在缺陷，见 3.7 节 D1"]],
                       [24, 92, CW - 24 - 92 - 116, 116], align=["c", "l", "l", "l"]))
    story.append(caption("表 1-1　三条断言的验收判据。第三条的计数缺陷主动披露并通过任务卡修复"))
    story.append(Callout("""为什么要先写判据""", """阈值类参数最容易拍一个看起来合理的数字。本项目第一版把去重阈值定为 0.82，而实测负样本最高分为 0.8281——这个阈值会把 DeepSeek-V3 与 DeepSeek-R1 判成同一篇论文。先写判据、再测上下界，是这类错误唯一可靠的发现方式。""", bg=WARNBG, bar=WARN))
    story.append(H2("1.4　与官方六模块的对应关系"))
    story.append(P("""命题书把产品功能与工程质量计为 30 分，因此六个模块必须全部跑通；但深度分层，避免六个都做成半成品："""))
    story.append(table([["命题书模块", "本作品实现", "深度", "关键实测"],
                        ["一 · PDF 管理与细粒度解析", "标题树 / 作者机构 / 参考文献 / 扫描件识别", "深", "v7 一级 7、三级 15、参考文献 40；八作者三机构全对"],
                        ["二 · 抗幻觉问答与多文推理", "本地证据检索 + 措辞层 + bbox 溯源 + 拒答", "深", "九题 9/9 有据、8/9 答对、0 崩溃"],
                        ["三 · 版式阅读与中英双向翻译", "三栏阅读器、章节树跳转、学术体翻译", "演示级", "翻译 1.4 s，回显 5 条术语对照"],
                        ["四 · 论文自动检索与推荐", "arXiv 编号一键导入 + 库内相关推荐", "入口级", "导入 1512.03385 用时 11.2 s，12 页 58 块"],
                        ["五 · 引用图谱与综述", "引用抽取 + PageRank + 基石/边缘 + 自动综述", "深", "21 节点 67 边，时间倒错边 0"],
                        ["六 · 学术写作与可视化 Copilot", "idea 到框架；CSV 到图表加英文 Caption", "演示级", "写作 2.7 s，References 仅取库内条目"]],
                       [106, CW - 106 - 40 - 148, 40, 148], align=["l", "l", "c", "l"], first_col_bold=True))
    story.append(caption("表 1-2　官方六模块的覆盖度与深度分层"))
    story.append(H2("1.5　边界声明：本作品明确不做什么"))
    story.append(P("""评审最容易扣分的一类表述，是把「没做」写成「做了」。本节声明的是<b>产品范围边界</b>，与第 10 章的技术债清单不同：前者是主动否决的方向，后者是本期未完成的欠账。"""))
    story.append(table([["不做的事", "为什么不划算", "本作品的替代做法"],
                        ["通用学术搜索引擎", "覆盖量与索引成本远超单个作品的资源边界，且与「可验证」这一核心主张无关", "以库内 21 篇为封闭世界，库外问题明确拒答"],
                        ["多人协作与云端同步", "评审看的是单人可用性；登录、权限、租户隔离会引入三块与主张无关的复杂度", "单文件 SQLite 加 seed 快照，拉下仓库即得同样内容"],
                        ["整篇论文自动生成", "整篇生成无法逐句锚定证据，与「每句可核验」直接冲突", "只生成框架与段落骨架，References 从库内白名单取"],
                        ["移动端 App 与小程序", "浏览器已可用；打包会稀释工程分并增加现场演示风险", "响应式单页，91.5 KB，手机浏览器可直接打开"]],
                       [96, CW - 96 - 194, 194], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 1-3　范围边界。四条均在开发过程中被主动否决，不是事后补写的免责声明"))


# ================================================================ 第 2 章
def ch2(story):
    story.append(Chapter(2, "系统架构设计", "SYSTEM ARCHITECTURE"))
    story.append(Spacer(1, 9))
    story.append(H2("2.1　分层架构"))
    story.append(P("""系统分四层：表现层（零构建单页前端）、网关层（FastAPI 路由与校验）、能力层（全部本地代码）、模型层（仅措辞）。能力层不依赖任何外部服务即可完整运行，模型层是可选增强项——这是模型不可用仍可演示的结构性原因，而非临时兜底。"""))
    story.append(ArchDiagram())
    story.append(caption("图 2-1　四层架构。虚线框为唯一的模型依赖，且只接收已编排好的证据"))
    story.append(H2("2.2　关键架构决策：裁决与表达分离"))
    story.append(P("""项目最重要的一条设计决定，是把「事实是什么」与「话怎么说」拆给两个不同的执行者："""))
    story.append(table([["职责", "执行者", "可否被模型影响", "失败后果"],
                        ["解析出哪些段落、页码、坐标", "parsing.py（PyMuPDF）", "否", "解析失败显式标扫描件标志"],
                        ["召回哪些证据、排序如何", "retrieval.py（BM25 与 TF-IDF → RRF）", "否", "召回为空则拒答"],
                        ["答案里能引用哪些文献", "write_framework 白名单过滤", "生成是，过滤否", "库外条目被剔除并计数"],
                        ["这段话怎么组织成中文", "llm.py（DeepSeek）", "是", "降级为模板或原文抽取"]],
                       [142, 170, 80, CW - 392], align=["l", "l", "c", "l"], first_col_bold=True))
    story.append(caption("表 2-1　裁决权归属。模型只在最后一行拥有自由度"))
    story.append(P("""这条分离带来一个可论证的性质：<b>模型在结构上没有能力编造页码</b>。它收到的输入只包含 8 条带页码的证据片段，编号为 [P1] 到 [P8]；输出 [P9] 不会被前端解析成有效锚点，输出 [P3] 则必然指向真实存在的第 3 段证据。换言之，页码不是模型记得对，而是模型没有别的可选项。"""))
    story.append(Callout("""这不是提示词工程，是数据通路设计""", """很多同类作品把「不要编造」写在 system prompt 里，效果取决于模型是否听话。本项目把模型能看到的候选集收缩到 8 条真实证据，把编造从违规行为变成语法上无处落脚。两种做法的差别在评审现场可以直接验证：断开模型密钥，系统仍返回带页码的真实原文。"""))
    story.append(H2("2.3　端到端数据流"))
    story.append(P("""从上传到渲染共八段，每段都有明确的输入输出契约，任一段失败都不会静默跳过："""))
    story.append(Pipeline())
    story.append(caption("图 2-2　端到端数据流。CHUNK_SIZE=820 / OVERLAP=160，RRF_K=60，TOP_K=8"))
    story.append(H2("2.4　模块划分与代码规模"))
    story.append(P("""后端共 11 个 Python 模块、4058 行代码，按职责单一原则拆分。下表是评审快速定位代码的索引："""))
    story.append(table([["文件", "行数", "职责", "关键实现"],
                        ["parsing.py", "939", "PDF 版面解析", "字号加编号双判据建标题树；上标切分作者；编号切段抽参考文献"],
                        ["main.py", "777", "HTTP 接口层", "上传、问答、证据链、图谱、综述、翻译、写作、导入"],
                        ["agent.py", "865", "任务规划与编排", "plan_task 四步计划；证据编号与 bbox 绑定；数值题证据重排"],
                        ["dedup.py", "342", "语义去重与版本对比", "SimHash 加 MinHash 加标题相似三信号投票"],
                        ["local_qa.py", "295", "单篇精读与拒答判定", "行级证据、扩词检索、英文实词闸门、拒答回显候选"],
                        ["graph.py", "261", "引用图谱", "标题与 ID 匹配、年份方向校验、PageRank"],
                        ["store.py", "196", "存储层", "SQLite（papers/chunks/edges）加 seed 快照恢复"],
                        ["retrieval.py", "159", "混合检索", "BM25(k1=1.5,b=0.75) 与 TF-IDF 余弦双路加 RRF 融合"],
                        ["llm.py", "131", "模型适配层", "OpenAI 兼容；三级 JSON 解析兜底；无密钥降级"],
                        ["config.py", "69", "参数集中", "全部阈值走环境变量，默认值即实测值"],
                        ["selftest.py", "113", "自检", "启动时校验库完整性与 seed 一致性"],
                        ["messages.py", "24", "文案", "拒答与错误提示统一出口，避免措辞漂移"]],
                       [78, 32, 96, CW - 206], align=["l", "c", "l", "l"], first_col_bold=True))
    story.append(caption("表 2-2　后端模块索引（行数为 2026-11-30 实测）"))
    story.append(H2("2.5　技术选型与放弃理由"))
    story.append(P("""选型表同时记录为什么没选备选，因为评审更容易在这里判断作者是否真的做过比较："""))
    story.append(table([["组件", "选择", "选它的理由", "备选为何放弃"],
                        ["后端框架", "FastAPI", "原生 async 支持 SSE；Pydantic 自动校验；自带 OpenAPI", "Flask 无原生异步；Django 对单进程 Demo 过重"],
                        ["PDF 解析", "PyMuPDF", "能取到每个 span 的 bbox 与字号，是 bbox 级溯源的前提", "pdfplumber 慢且 bbox 不稳；纯文本抽取没有坐标"],
                        ["中文分词", "jieba", "不分词时中文查询 Top1 命中仅 2/8", "字符级索引已实测失败"],
                        ["检索融合", "RRF (k=60)", "无需分数归一化即可融合稀疏与稠密两路", "加权求和需调权重，跨查询不稳定"],
                        ["向量与指纹", "numpy 加 scikit-learn", "MinHash 与 SimHash 足够，镜像轻", "FAISS 与 Chroma 显著增加体积与冷启动"],
                        ["图算法", "networkx", "PageRank 现成，避免自实现引入偏差", "自写无收益"],
                        ["前端", "单文件 HTML 加 CDN", "零构建，评委打开即用，91.5 KB", "React 与 Vue 需构建链，部署面扩大"],
                        ["数据库", "SQLite", "单文件可快照，配合 seed 启动自愈", "外置数据库在免费平台无法常驻"],
                        ["大模型", "deepseek-chat", "中文技术文本稳定、按量计费、可换 base_url", "本地部署见 4.1；更大在线模型无质量收益"]],
                       [60, 94, CW - 60 - 94 - 136, 136], align=["l", "l", "l", "l"], first_col_bold=True))
    story.append(caption("表 2-3　技术选型矩阵"))
    story.append(H2("2.6　被否决的三种部署形态"))
    story.append(P("""作品最终形态是单容器单体，前后端同源。这不是「简单省事」，而是对评审现场条件的判断——评委不会为一篇作品装环境、配数据库、开两个端口："""))
    story.append(table([["形态", "优点", "在评审场景下为何不选"],
                        ["前后端分离（React 加后端）", "工程规范，易扩展", "需 Node 构建链与两个服务；现场多一个失败点，收益与评分维度无关"],
                        ["微服务拆分（检索/解析/图谱各一服务）", "边界清晰，可独立扩展", "单机 Demo 下网络调用只会增加延迟与不确定性；21 篇数据量用不到横向扩展"],
                        ["本地模型加向量库（FAISS/Chroma）", "离线、隐私", "镜像从约 300 MB 增至 1.5 GB 以上，免费 CPU 冷启动不可接受（见 10.1 第 3 条）"]],
                       [130, 116, CW - 246], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 2-4　部署形态取舍。三条否决都指向同一判据：演示可靠性优先于架构时髦度"))


# ================================================================ 第 3 章
def ch3(story):
    story.append(Chapter(3, "意图控制策略", "INTENT CONTROL STRATEGY"))
    story.append(Spacer(1, 9))
    story.append(P("""本章是国赛版本新增的核心章节。答辩环节会直接追问「你怎么控制模型不要乱答」，而「我在提示词里写了不许编造」是不成立的回答——提示词是请求，不是控制。真正可控的只有三处：<b>给它看什么</b>（输入面）、<b>允许它输出成什么形状</b>（输出面）、<b>事后查不查</b>（校验面）。"""))
    story.append(H2("3.1　三层控制模型"))
    story.append(table([["控制面", "手段", "代码位置", "失效时的后果"],
                        ["输入面", "只投喂 8 条带页码证据，不投全文、不投文件列表", "agent.py 的 _evidence_block", "模型可能引用不存在的页码"],
                        ["输出面", "强制每条结论带 [Pn]；结构化任务强制 JSON 模式", "system prompt 与 response_format", "答案不可锚定，前端无法跳转"],
                        ["校验面", "正则抽取 [Pn] 判 grounded；引用白名单过滤；检索为空直接拒答", "agent.py 与 local_qa.py", "虚构内容进入最终答案"]],
                       [52, 172, 126, CW - 350], align=["c", "l", "l", "l"], first_col_bold=True))
    story.append(caption("表 3-1　三层控制模型。任一层单独使用都不足够"))
    story.append(P("""三层必须同时存在才有意义：只有输入面控制，模型仍可能写「根据常识」；只有输出面约束，模型会生成格式正确但内容虚构的 [Pn]；只有校验面，前端要等生成完才知道内容不可用。三层的组合效果是——输入里没有的页码指向不了真实文本，输出里缺锚点的句子会被判为不可信，校验不过的内容不会进入引用表。"""))
    story.append(H2("3.2　意图识别：6 条正则路由与单一兜底"))
    story.append(P("""系统不做开放式意图理解（那需要另一层模型判断，反而不可预测），而是用 6 条正则把问题映射到有限工具链，命中不到就落到默认的单篇问答。规则之内是可复现的，规则之外是保守的。"""))
    story.append(table([["意图", "触发词（正则）", "工具链", "典型问题"],
                        ["compare", "对比 / 比较 / 差异 / 区别 / vs / versus", "hybrid_retriever 到 multi_paper_reasoner", "GPT-1 与 GPT-2 的归一化位置有何不同"],
                        ["translate", "翻译 / translate / 译成", "layout_parser 到 academic_translator", "把这段摘要译成 IEEE 风格英文"],
                        ["graph", "引用 / 图谱 / 脉络 / 基石 / cite / graph", "hybrid_retriever 到 citation_graph", "这批论文里哪篇是基石"],
                        ["survey", "综述 / survey / future work / 研究空白 / 趋势", "hybrid_retriever 到 multi_paper_reasoner", "帮我梳理这个方向的技术演进"],
                        ["write", "写 / 框架 / outline / idea / 投稿 / abstract", "hybrid_retriever 到 reference_grounder", "围绕某个想法给个论文框架"],
                        ["viz", "图表 / csv / 可视化 / 画个 / 画一", "csv_interpreter 到 chart_renderer", "把这份 CSV 画成学术风格图"],
                        ["qa（默认）", "未命中以上任何一条", "hybrid_retriever", "第 6 作者属于哪个机构"]],
                       [64, 172, CW - 64 - 172 - 96, 96], align=["l", "l", "l", "l"], first_col_bold=True))
    story.append(caption("表 3-2　INTENT_RULES 全表（backend/agent.py:18–25）。外部也可通过 intent_override 指定，便于测试与人工纠偏"))
    story.append(P("""这里有一个刻意的取舍：<b>正则优先于语义分类</b>。语义分类器能覆盖更多说法，但它的错误不可预测——同一句话在不同时间可能被判成不同意图，答辩现场无法解释。正则的漏判是可知的（落回默认 qa，仍能作答），误判可以用一条规则修正。对一个需要现场演示的系统，可解释性优先于覆盖率。"""))
    story.append(Callout("""答辩可讲的一句话""", """我们的意图识别不是让模型猜用户想干什么，而是先声明系统支持哪几类任务，再用规则把问题送进对应轨道。落在轨道外的问题不会被硬塞进某个工具，而是走通用问答——这保证了任何输入都有合理出口。"""))
    story.append(H2("3.3　四步可观测执行计划"))
    story.append(P("""每次提问先由 plan_task 产出一份人类可读的计划，并在前端实时显示。计划本身是产品的一部分：用户能看到系统准备怎么答，而不是等一个黑箱结果。"""))
    story.append(table([["步骤", "输出内容（真实字段）", "设计意图"],
                        ["1 意图识别", "判定任务类型为 X，命中文献 N 篇", "把不可见的分类结果变成可检查的声明"],
                        ["2 检索范围", "单篇精读检索 / 跨文献联合检索", "多篇时明确声明范围，避免假装读了全部"],
                        ["3 工具编排", "hybrid_retriever 到 multi_paper_reasoner", "公开调用链，便于定位是哪一步出错"],
                        ["4 证据锚定", "为每个结论绑定原文页码与坐标，未命中则拒答", "提前声明失败处理方式，而非事后解释"]],
                       [66, 214, CW - 280], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 3-3　plan_task 的四步计划（agent.py:74–79）。前端直接渲染这四条，答辩时可逐条对齐"))
    story.append(P("""系统刻意不做自主循环（ReAct 式反复思考与行动），也不做动态工具发现。代价是无法处理需要多跳推理的复杂问题；收益是<b>同一问题每次都走同一条路径，任何一次回答都可被复现和解释</b>。对科研辅助场景，可复现比覆盖面更重要。"""))
    story.append(H2("3.4　输入面控制：证据编排"))
    story.append(P("""投喂给模型的证据块有严格格式，每条包含编号、文献名、页码、章节名与原文，缺一不可："""))
    story.append(codeblock("""[P3] 文献《Attention Is All You Need》第 4 页（章节：3.2.2 Multi-Head Attention）
     Multi-head attention allows the model to jointly attend to information
     from different representation subspaces at different positions."""))
    story.append(Spacer(1, 4))
    story.append(P("""多篇文献时追加「必须逐篇覆盖」约束：每篇单独说明，某篇无相关信息必须写「该篇未报告」，不得省略。参数类问题再追加一条——必须给出可核验的总参数量，否则写「该篇未报告」。这两条约束不是装饰：官方第九题（GPT-1/2/3 参数量）正是靠它们才没有变成编造。"""))
    story.append(H2("3.5　输出面控制：可校验的格式契约"))
    story.append(P("""自然语言任务要求在每句结论尾部标注 [Pn]；结构化任务（对比、综述、写作、翻译、图表）走 JSON 模式：请求带 response_format 的 json_object 类型，system 里追加「只输出一个合法 JSON 对象，不要 Markdown 代码块」。"""))
    story.append(P("""即便如此，模型仍可能返回带围栏的文本，因此解析分三级：直接 json.loads、提取围栏内的 JSON 块、提取第一个花括号块；三级都失败才抛异常。这条防线的意义很具体：<b>即使模型不听话，也不会把代码围栏符号吐到前端界面</b>。"""))
    story.append(H2("3.6　校验面：拒答的四种触发"))
    story.append(P("""拒答不是异常，是产品功能。系统在四个位置主动放弃作答，且每次放弃都告诉用户我试过什么："""))
    story.append(table([["触发条件", "判定位置", "用户可见内容"],
                        ["检索完全无命中", "agent.py:338", "当前文献库中未检索到相关段落，不调用模型"],
                        ["单篇路径证据为空且扩词后无英文实词", "local_qa.py:252–266", "拒答文案、候选片段、已试查询"],
                        ["模型判定证据不含答案", "prompt 层要求", "输出「文献中未提及」，并保留 [Pn] 指向已有证据"],
                        ["模型不可用或调用异常", "llm.available 与 except", "降级为原文抽取，仍返回真实页码，degraded=true"]],
                       [148, 118, CW - 266], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 3-4　四种拒答路径。前两种在生成之前就放弃，不消耗模型额度"))
    story.append(P("""其中第二条值得展开：单篇精读时，系统先做行级匹配；失败则把中文关键词扩成中英混合查询（如「训练」扩为 training）再检索；如果扩词后仍不含任何长度 ≥3 的英文实词，说明这根本不是技术问题，系统直接清空证据并拒答——<b>避免拿一段无关原文硬凑答案</b>。这条闸门是在实测中发现必要时补的：早期版本对「这篇论文讲了什么人生道理」这类问题会返回一段公式原文。"""))
    story.append(H2("3.7　Prompt 审计结果（自查自曝）"))
    story.append(P("""国赛准备期新增一项动作：把代码里全部 8 个模型调用点做静态审计，登记 system、输出契约、token 上限与降级路径，并主动列出查出的缺陷。完整记录见仓库 docs/prompt-audit.md，此处只列结论。"""))
    story.append(table([["编号", "调用点", "输出契约", "第二道防线"],
                        ["P1", "query 单篇/多篇问答", "[Pn] 锚点，≤400 字", "正则抽取 [Pn] 判 grounded"],
                        ["P2", "stream_answer 流式问答", "[Pn] 锚点", "同上；缺字数与覆盖约束"],
                        ["P3", "compare 跨文对比", "JSON：dimensions/rows/summary", "无（缺陷 D4）"],
                        ["P4", "survey 综述", "JSON：survey/milestones/future_work", "无（缺陷 D4）"],
                        ["P5", "write_framework 写作", "JSON：framework/references/mermaid", "引用白名单过滤（唯一双防线）"],
                        ["P6", "translate 翻译", "JSON：translated/glossary", "无（缺陷 D4）"],
                        ["P7", "render_figure 图表", "JSON Caption", "无（缺陷 D4）"],
                        ["P8", "describe_image 扫描件 OCR", "纯文本，温度 0", "默认关闭，需配视觉模型"]],
                       [34, 150, 188, CW - 372], align=["c", "l", "l", "l"], first_col_bold=True))
    story.append(caption("表 3-5　八个模型调用点。P5 是唯一做到提示词约束加代码过滤双防线的位置"))
    story.append(P("""审计共查出 5 个缺陷，两个必须在国赛提交前修复："""))
    story.append(table([["编号", "位置", "现象", "影响", "修法"],
                        ["D1", "agent.py:451", "rejected_hallucinated_refs 被写成两侧长度相减，<b>恒为 0</b>", "断言 A3 的对外数字永远是 0，无法自证", "先存原始条数再相减"],
                        ["D2", "agent.py:352", "流式版缺 400 字与多篇覆盖约束", "同一问题两条路径答案长度不一致", "抽出公共 prompt 构造函数"],
                        ["D3", "agent.py:312", "grounded 只看是否出现至少一个 [Pn]", "无法证明每句都有锚点", "统计无锚点句子数并回传"],
                        ["D4", "agent.py:384/412/441/473", "四个结构化调用无 try 与 except", "模型返回坏 JSON 直接 500，现场风险", "统一包异常并返回降级对象"],
                        ["D5", "llm.py:101", "视觉模型默认未配置", "扫描件走不到 OCR", "文档如实声明默认关闭"]],
                       [28, 88, CW - 28 - 88 - 122 - 104, 122, 104], align=["c", "l", "l", "l", "l"]))
    story.append(caption("表 3-6　审计缺陷清单。D1、D4 为高优先，其余按任务卡排队"))
    story.append(Callout("""为什么要在文档里写自己的缺陷""", """评审见过太多「全部达标」的文档。主动列出 5 个缺陷、标注优先级、给出修法，比声称零缺陷更能证明团队真的读过自己的代码——这也是答辩时最容易被追问的地方：评委问「你们系统哪里可能出错」，答得出来的人才是做过工程的人。""", bg=OKBG, bar=OK))
    story.append(H2("3.8　控制策略的代价"))
    story.append(li("""<b>拒答率偏高</b>：证据不足即拒答，导致部分「其实可以勉强回答」的问题被放弃。这是刻意的——科研场景里一个错答的代价远高于一次拒答。"""))
    story.append(li("""<b>单次回答信息量受限</b>：400 字上限牺牲了展开论述的空间，换来的是每句话都可核验。"""))
    story.append(li("""<b>不支持多跳推理</b>：不自主循环导致「A 引用 B，B 的方法与 C 对比」这类链路问题需要用户拆成两步问。"""))
    story.append(H2("3.9　与四种常见抗幻觉方案的对比"))
    story.append(P("""答辩时几乎必被问到的一个问题是：为什么不做「小模型裁判」或「生成后再校验」。下表把四条技术路线的能力边界列清，本项目的选择理由与放弃理由同时成立："""))
    story.append(table([["方案", "做法", "能挡住什么", "挡不住什么"],
                        ["仅提示词约束", "system prompt 里写「不许编造」", "模型配合时的显式编造", "模型不配合时无任何约束力"],
                        ["生成后置校验", "回答生成完再抽取引用做比对", "能发现库外引用", "已输出的错误陈述无法回收，且需二次模型调用"],
                        ["裁判模型复核", "另一模型判断答案是否有据", "部分语义级不实陈述", "裁判自身同样会幻觉；每次问答成本翻倍；结论不可测"],
                        ["本项目三层控制", "输入面收缩候选集 + 输出面格式契约 + 校验面四类拒答", "结构性消灭编造页码的可能：模型输入里只有一个页码可选", "语义级偷换（引用真实但结论外推）仍需人工判断"]],
                       [84, 132, CW - 84 - 132 - 148, 148], align=["l", "l", "l", "l"], first_col_bold=True))
    story.append(caption("表 3-7　四条路线的能力边界。本项目的取巧点在于把「约束模型」换成「约束模型能看到的输入」"))
    story.append(Callout("""为什么不加一个裁判模型""", """裁判模型把「是否正确」从可测的结构问题变成了不可测的判断问题。本项目要的是可自证：页码来自解析器、引用来自白名单，两者都能用一条命令复现。加裁判会让系统看起来更聪明，但会让答辩时「你怎么证明它没说谎」这个问题变得无法回答。""", bg=colors.HexColor("#EDF5F7"), bar=ACCENT))


# ================================================================ 第 4 章
def ch4(story):
    story.append(Chapter(4, "AI 技术方案", "AI TECHNICAL SOLUTION"))
    story.append(Spacer(1, 9))
    story.append(H2("4.1　大模型选型"))
    story.append(P("""最终方案为 DeepSeek 的 deepseek-chat，通过 OpenAI 兼容端点调用。选型不比谁强，而比「在这个任务的边界内谁合适」："""))
    story.append(table([["维度", "决定", "理由"],
                        ["用途边界", "只做措辞", "事实、页码、引用由本地代码决定，模型无权改写"],
                        ["本地部署", "放弃", "开发机 32 GB 内存、无独立 GPU，7B 以上不可用；免费平台 2 核 8G 同样跑不动"],
                        ["更大的在线模型", "放弃", "单次问答只喂 8 条短证据，deepseek-chat 已足够；更大模型单价更高而无质量收益"],
                        ["成本", "实测可控", "九道官方题共 9 次调用，单次 1.1–2.6 s；整个开发周期消耗在几毛钱量级"],
                        ["可替换性", "高", "只依赖 OpenAI 兼容协议，改 LLM_BASE_URL 与 LLM_MODEL 即可换供应商，代码零改动"],
                        ["不可用时", "已实现降级", "llm_enabled=false 时退回原文抽取，仍带页码，degraded=true"]],
                       [80, 62, CW - 142], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 4-1　模型选型。本地模型部署是命题书的加分项，本项目明确放弃并说明理由"))
    story.append(P("""关于加分项：命题书对本地模型部署有加分，本作品主动放弃。理由不是实现不了，而是<b>在 2 核 8G 的免费容器里跑本地 7B 模型会让单次问答从 2 秒劣化到 40 秒以上</b>，现场演示的稳定性损失大于加分收益。这是一个明示的取舍，不隐藏。"""))
    story.append(H2("4.2　文档解析：四条判据"))
    story.append(li("""<b>标题树</b>：字号显著大于正文主字号（主字号由前 8 页按字符数加权统计）加编号正则双判据，避免大字号图注被误判为标题。"""))
    story.append(li("""<b>作者与机构</b>：作者区按上标切分，同时支持符号上标与数字上标；机构由脚注按标记号回填。"""))
    story.append(li("""<b>参考文献</b>：按编号切段而非按作者行切，续行合并；标题取「作者、标题、期刊或 arXiv、年份」三段法的中间段。"""))
    story.append(li("""<b>扫描件</b>：无文本层时标 is_scanned 与 requires_ocr，占位文本不入库，不污染检索。"""))
    story.append(Spacer(1, 4))
    story.append(table([["指标", "实测值"],
                        ["文件数", "39 份（含扫描件 1 份、541 页长文档 1 份）"],
                        ["总耗时 / 平均", "231.6 s / 5.94 s 每份"],
                        ["541 页长文档", "11.65 / 11.75 / 14.06 s（三次记录）"],
                        ["扫描件识别", "1706.03762v1_img.pdf，16.17 s，is_scanned=true 正确"],
                        ["单篇结构", "Transformer v7：一级 7 / 三级 15 / 参考文献 40；v1：参考文献 36；BERT(N19-1423)：56"],
                        ["作者结构", "v7 八位作者、三个机构全对，第 6 位 Aidan N. Gomez 归属 University of Toronto"],
                        ["标题定位", "3.2.2 Multi-Head Attention 定位到 p4，bbox [108.0, 630.8, 230.6, 640.7]"]],
                       [96, CW - 96], align=["l", "l"], first_col_bold=True))
    story.append(caption("表 4-2　39 份官方数据解析实测（完整逐份数据见 docs/parse_metrics.tsv）"))
    story.append(H2("4.3　混合检索：BM25 与 TF-IDF 双路加 RRF 融合"))
    story.append(P("""检索层是能不能找到证据的决定性环节。单一检索的问题很具体：BM25 擅长专有名词与数字，对同义改写无能为力；TF-IDF 余弦擅长语义相近表述，但对罕见术语区分度低。两路各自排序后，用 RRF 融合名次而非分数——这样就绕开了两路分数量纲不同的归一化难题。"""))
    story.append(codeblock("""sparse = BM25(k1=1.5, b=0.75).scores(q_tokens)     # 稀疏：词频与长度归一
dense  = tfidf_cosine(query_vec, chunk_matrix)     # 稠密：TF-IDF 余弦
for rank, i in enumerate(order(sparse)): rrf[i] += 1 / (RRF_K + rank + 1)
for rank, i in enumerate(order(dense)):  rrf[i] += 1 / (RRF_K + rank + 1)
# RRF_K = 60, TOP_K = 8  (backend/config.py:59-65)"""))
    story.append(Spacer(1, 4))
    story.append(table([["参数", "取值", "依据"],
                        ["CHUNK_SIZE / OVERLAP", "820 / 160", "按章节切分后的二次切块；重叠 160 保证跨块句子不切断"],
                        ["TOP_K", "8", "证据条数与 prompt 长度的平衡点；超过 8 条模型开始忽略末端证据"],
                        ["RRF_K", "60", "信息检索领域常用平滑常数，抑制头部名次的过度优势"],
                        ["BM25 k1 / b", "1.5 / 0.75", "短文本块场景的标准取值，未做额外调参"]],
                       [110, 66, CW - 176], align=["l", "c", "l"], first_col_bold=True))
    story.append(caption("表 4-3　检索参数。全部走环境变量，默认值即实测值，可复现"))
    story.append(P("""<b>跨语言补召回。</b>切块是英文原文，提问是中文，这是本项目最隐蔽的一个坑：BM25 与词级 TF-IDF 在中文词上打分全为零，检索只能被动依赖问句里恰好出现的英文标题或数字，于是「训练用了什么优化器」会被「Attention」这类标题词带向架构段，答出「文献中未提及」，而原文 5.3 节明明写着 Adam。修法是加一层 35 条中英术语表（优化器→optimizer adam、正则化→regularization dropout、训练集→training set），原查询与术语扩展查询各召回一次，再按名次做二次 RRF 融合——两路同时命中的片段自然排前，只在扩展路命中的关键词片段也能挤进 Top8。"""))
    story.append(P("""同一处还修了一个隐藏缺陷：某一路全零时，排序第一的片段仍会拿到 RRF 分，导致系统把「库中第一条」（首页作者块）当作相关证据返回，再基于它答「未提及」。改为零分即不再计入后，无信号的查询会诚实落到拒答路径。实测：该题由「文献中未提及」变为答出 Adam 优化器与 β1=0.9 / β2=0.98 / ϵ=10⁻⁹（第 7 页），纯中文问句同样命中，九题与多文对比题均无回归。"""))
    story.append(P("""一个容易被质疑的点必须主动说明：<b>本作品的稠密一路是 TF-IDF 余弦，不是神经网络 embedding</b>。这是有意的取舍——引入 sentence-transformers 会把镜像从约 300 MB 推到 1.5 GB 以上，在免费 CPU 平台冷启动时间不可接受。代价是语义泛化弱于 embedding；收益是零外部模型依赖、可完全离线、启动 3 秒内。这条取舍写进 10.1 节局限。"""))
    story.append(H2("4.4　溯源：从页码到矩形坐标"))
    story.append(P("""证据只给页码是不够的——一页两栏的论文，用户仍要自己找。本项目保留 PyMuPDF 的 span 级 bbox，前端拿到后调页图接口渲染该页，再叠加半透明矩形。整条链路上坐标没有被重新估算过：解析时取到的就是绘制时用的。"""))
    story.append(P("""证据不足时除输出「文献中未提及」，还同时返回 candidates（候选片段）与 tried_queries（已尝试查询）。这个设计针对一个真实的挫败场景：用户无法区分「这篇论文没写」和「系统没搜到」，两者的应对方式完全不同。"""))
    story.append(H2("4.5　语义去重：三信号投票与阈值夹定"))
    story.append(P("""去重是「同一篇论文的 v1 与 v7 该不该合并」的问题。第一版用单一相似度加 0.82 阈值，实测失败：30 对负样本里最高相似度 0.8281，而同源正样本也是 0.8281——<b>零余量</b>，且阈值低于负样本最高分，会把 DeepSeek-V3 与 DeepSeek-R1 判成同一篇。"""))
    story.append(P("""修法不是调阈值，而是换判据：改为 SimHash 加 MinHash 加标题相似三信号投票，至少 2 个信号命中才判同源；指纹计算前剔除参考文献段与页眉页脚——参考文献高度雷同正是负样本虚高的主因。然后<b>用数据把阈值夹出来</b>：正样本必须过、负样本必须不过，取上下界中点。"""))
    story.append(table([["指标", "旧基线", "修后"],
                        ["正样本（v1 vs v7）", "0.8281", "0.8490（SimHash 0.9062 / MinHash 0.6406 / 标题 1.0000，3 项全中）"],
                        ["负样本最高分", "0.8281（V3 vs R1）", "0.4091（LLaMA vs Llama 2）"],
                        ["正负空隙", "0.0000", "0.4399"],
                        ["阈值", "0.82（落在负样本之上）", "0.63（负最高 &lt; 0.63 &lt; 正样本）"],
                        ["判定规则", "单一分数", "votes ≥ 2 且 score ≥ 0.63"],
                        ["负样本误判", "存在", "0 / 30"]],
                       [92, 140, CW - 232], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 4-4　去重指标前后对比。阈值不是拍的，是被正负样本夹出来的"))
    story.append(H2("4.6　引用图谱：先修数据，再谈算法"))
    story.append(P("""第一版图谱被判不通过：96 条边里 34 条时间倒错（引用了比自己更晚发表的论文），20 篇里 8 篇标题被抽成 arXiv 水印文本，还出现幽灵节点。原因是只做标题匹配，没有校验年份与标题来源。"""))
    story.append(P("""修法的关键决定是<b>不动 PageRank 与排序逻辑，只修输入数据与匹配规则</b>——如果先改算法再修数据，就无法判断改善来自哪一边。11 篇的标题与年份按 arXiv ID 重新入库校准，匹配时加「被引论文发表年份不得晚于引用论文」的单向约束。"""))
    story.append(table([["指标", "第一版", "修后"],
                        ["节点 / 边", "20 / 96", "21 / 67（补入 GPT-2 后）"],
                        ["时间倒错边", "34", "0"],
                        ["标题异常（水印）", "8 / 20", "0"],
                        ["幽灵节点", "存在", "无"],
                        ["基石论文第 1", "无", "On Layer Norm（被引 4，PageRank 0.179677）"],
                        ["第 2", "无", "Transformer（被引 9，PageRank 0.160122）"]],
                       [96, 110, CW - 206], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 4-5　图谱指标前后对比"))
    story.append(H2("4.7　优化策略：四轮迭代与每轮判据"))
    story.append(P("""本项目的优化不靠调参试运气，而是每轮先定可证伪的标准，再用数据判断是否收敛："""))
    story.append(table([["轮次", "暴露的问题（有数字）", "采取的动作", "优化后实测"],
                        ["① 准确率", "中文不分词时 Top1 命中仅 2/8；参考文献段被一并召回", "jieba 分词加 RRF 融合；改按章节切块；剔除页眉页脚", "九题 9/9 有证据，单题 1.1–2.6 s"],
                        ["② 可信度", "阈值 0.82 低于负样本 0.8281；图谱 34/96 条边倒错；8/20 标题是水印", "阈值双向夹定；图谱加年份方向约束；标题按 arXiv ID 校准", "正 0.8490 / 负 0.4091 / 空隙 0.4399；错边 0"],
                        ["③ 表达", "v2 提示词下模型会补全证据里没有的数值", "三条硬约束加不可用时模板降级", "库内缺 GPT-2 时未编造，逐条说明所给证据未提及"],
                        ["④ 性能", "541 页解析 11.65–14.06 s；免费平台重启丢数据", "逐页解析加页图缓存；seed 快照加启动自愈", "39 份平均 5.94 s；删库重启后仍 21 篇"]],
                       [54, CW - 54 - 150 - 124, 150, 124], align=["l", "l", "l", "l"], first_col_bold=True))
    story.append(caption("表 4-6　四轮迭代。每轮都先记录修前值，再改，再重测"))
    story.append(KeepTogether([
        H2("4.8　参数敏感性与失效边界"),
        P("""阈值类参数在文档里只写一个数是不负责任的。下表说明每个参数两个方向的调整分别会破坏什么，这也是答辩时被追问「为什么是 820」时的完整回答："""),
        table([["参数", "取值", "调大后的失效方式", "调小后的失效方式"],
               ["chunk_size / overlap", "820 / 160", "单块跨多个小节，Evidence 定位到错误标题；塞满 8 条即超上下文", "结论句被切断，[Pn] 指向半句，检索命中率下降"],
               ["top_k", "8", "噪声证据挤占位置，模型在无关段落间跳跃", "多篇对比类问题证据不足，触发不必要的拒答"],
               ["dedup_threshold", "0.63", "同源版本漏判，库内出现重复文献", "不同论文误判同源，正负样本空隙被吃掉"]],
              [116, 60, CW - 176 - 148, 148], align=["l", "c", "l", "l"], first_col_bold=True),
        caption("表 4-7　参数失效边界。0.63 是唯一被双向夹定过的参数，其余三项为工程默认值并标注了调整方向")]))
    story.append(Callout("""只有 0.63 是「测出来的」""", """四个参数里，只有去重阈值有正负样本上下界支撑（0.4091 &lt; 0.63 &lt; 0.8490）。切块、Top-K、RRF 常数属于工程默认值，本文只说明调整方向而不宣称最优——把默认值写成最优值是评审一眼能看穿的事，也是答辩最容易被问倒的地方。""", bg=WARNBG, bar=WARN))


# ================================================================ 第 5 章
def ch5(story):
    story.append(Chapter(5, "核心功能实现", "CORE IMPLEMENTATION"))
    story.append(Spacer(1, 9))
    story.append(H2("5.1　解析与三栏阅读器（模块一与三）"))
    story.append(P("""上传后进入三栏界面：左栏章节树（按 level 分级，点击跳页）、中栏原文页图、右栏问答与元信息；作者与机构在顶部结构化展示。难的是双栏论文的标题与正文混排——只靠字号会把大字号图注误判成标题，必须叠加编号正则。"""))
    story.append(H2("5.2　抗幻觉问答与溯源（模块二）"))
    story.append(P("""提问后返回带 [Pn] 的答案，点击锚点跳页并高亮矩形。关键实现是检索与措辞分离；证据不足走 3.6 节的四条拒答路径。官方九题全部 grounded、无崩溃。"""))
    story.append(table([["题", "用时", "有据", "命中页码", "结论"],
                        ["Q1 第 6 作者及机构", "1.1 s", "是", "1/3/4/5/7/9/14", "答对：Aidan N. Gomez 属 University of Toronto"],
                        ["Q2 Adam β1 与 β2", "1.3 s", "是", "2/4/5/6/7/11", "答对：β1=0.9、β2=0.98、ε=1e-9"],
                        ["Q3 Base 用多少 GPU", "1.6 s", "是", "2/7/8/9/10", "答对：8 块 NVIDIA P100"],
                        ["Q4 big 的 BLEU 与 SOTA", "1.3 s", "是", "1/7/8/9/10", "答对：28.4 BLEU"],
                        ["Q5 Layer Norm 参考文献", "1.5 s", "是", "3/5/6/7/10", "答对：Ba, Kiros, Hinton, 2016"],
                        ["M1 BERT 与 Transformer Encoder", "2.1 s", "是", "1/3/4/9/12", "答对：基于原始实现，丢弃 decoder"],
                        ["M2 GPT 三代参数量", "2.6 s", "是", "8/14/21/46", "部分答：GPT-2 1.5B、GPT-3 125M 到 175B；GPT-1 该篇未报告"],
                        ["M3 GPT-2 的 LN 调整", "1.8 s", "是", "3/4/6/7/8", "答对：LN 移到每个 sub-block 输入处"],
                        ["M4 上下文长度递增", "1.8 s", "是", "8/18/23/25/46", "答对：512 / 1024 / 2048"]],
                       [118, 38, 30, 86, CW - 272], align=["l", "c", "c", "l", "l"], first_col_bold=True))
    story.append(caption("表 5-1　官方九题实测（真服务、真模型，POST /api/qa）"))
    story.append(P("""M2 到 M4 最初被拒答，原因是库内缺 GPT-2。命题书允许参赛者加入更多 PDF 以便演示，据此补入 GPT-2（24 页 92 块）后 M3 与 M4 转为答对，M2 只剩 GPT-1 参数量一项无从依据。同期用无关问题（量子计算）复测，仍返回 grounded=false、refusal=true、evidence=0，说明补数据没有削弱拒答判定。"""))
    story.append(H2("5.3　去重弹窗与版本对比"))
    story.append(P("""重传同一篇时弹窗提示疑似重复，给三个按钮（保留库内、覆盖、并存）；跨版本时给章节级差异与参考文献条目级集合差。实测：重传 v7 返回 duplicate=true、similarity=1.0000、votes=3；传 v1 返回 0.8490、votes=3 并建议保留库内；版本对比报「新增 0 节、删除 0 节」与「参考文献 40 到 36」，并列出被删 4 条标题。"""))
    story.append(P("""这里有个刻意的设计：<b>把相似度拆开显示</b>（三个信号各自的分数），而不是只给一个总分。用户看到标题相同但内容只 0.64 时，会自己判断这是同一篇的精简版，而不是复制粘贴。"""))
    story.append(H2("5.4　引用图谱与自动综述（模块五）"))
    story.append(P("""21 篇建成引用网络后计算 PageRank，识别基石与边缘论文，再生成自动综述并提炼 Future Work。只选 3 篇做子集综述时曾出现崩溃：被引但未选中的论文以无属性节点进图，渲染时 KeyError。修法是建图前用全库信息补齐节点属性（label、year、kind），而不是给渲染层加默认值糊过去——后者会让前端把论文 ID 当标题显示。修后 survey 返回 200（4.0 s），单篇图谱 2 节点且无缺 label 节点。"""))
    story.append(H2("5.5　翻译、写作与可视化（模块三与六）"))
    story.append(P("""翻译支持中英双向、学术体，返回译文加术语对照表（实测 1.4 s，如「自注意力机制」对 self-attention mechanism）。写作产出论文框架，References 只从库内取（实测 2.7 s）。可视化吃 CSV 出图并配英文 Caption。"""))
    story.append(P("""写作模块的护栏偏保守：正文会较多出现「文献中未提及」，因为库内文献确实不包含用户想法所需的全部依据。这是设计取舍而非缺陷——宁可留下空白让用户自己填，也不生成一段看起来完整但无出处的段落。"""))
    story.append(H2("5.6　论文自动导入（模块四）"))
    story.append(P("""接口收 arXiv 编号，支持裸编号、带版本号、arXiv 前缀、abs 链接四种写法，带 User-Agent 下载 PDF 后复用既有解析与去重链路入库。实测导入 1512.03385 用时 11.2 s、12 页 58 块；重复导入返回 duplicate=true 且库位数不变；非法编号返回 400 中文原因，不写库。下载超时、非 PDF、损坏 PDF、上游 5xx 四类故障均返回中文原因并清理临时文件。"""))
    story.append(Callout("""一条平台侧的真实限制""", """魔搭免费容器的出网带宽下不完 2 MB 级 PDF，公网现场导入会撞网关 120 s 上限（本机实测 11.2 s 正常）。因此公网演示不现场导入，改用离线上传路径。这条限制写在文档里，而不是等评委踩到。""", bg=WARNBG, bar=WARN))


# ================================================================ 第 6 章
def ch6(story):
    story.append(Chapter(6, "可复现性论证", "REPRODUCIBILITY"))
    story.append(Spacer(1, 9))
    story.append(P("""国赛的技术文档要求写清可复现性论证。本章不写「我们做了充分测试」，而是给出<b>评委可以在五分钟内自己执行的验证路径</b>，以及每条数字的证据等级。"""))
    story.append(H2("6.1　证据等级：三级分层"))
    story.append(table([["等级", "含义", "本项目中的例子", "可否被第三方独立复算"],
                        ["L1 仓库内可复算", "数据文件与生成脚本都在仓库，一条命令重跑", "docs/parse_metrics.tsv 的 39 份逐份指标", "可以"],
                        ["L2 接口可复现", "同一请求打同一部署，返回结构一致", "九题问答、证据链、图谱节点边数", "可以（需公网可访问）"],
                        ["L3 一次性观测", "现场执行但未落盘为脚本", "部署平台过期时间、冷启动耗时", "不能，仅作记录"]],
                       [98, 130, CW - 98 - 130 - 92, 92], align=["l", "l", "l", "c"], first_col_bold=True))
    story.append(caption("表 6-1　证据分级。L3 类数字在正文中单独标注，不与 L1 与 L2 混列"))
    story.append(H2("6.2　环境锁定"))
    story.append(P("""复现失败最常见的原因不是代码，而是环境漂移。因此镜像与依赖全部锁定："""))
    story.append(table([["项", "锁定值", "说明"],
                        ["基础镜像", "python:3.13-slim", "与开发机 Python 版本一致（3.13.18）"],
                        ["运行用户", "非 root", "容器内降权"],
                        ["监听地址", "0.0.0.0:7860", "平台硬要求，禁 8080"],
                        ["模型挂载", "Dockerfile 无 COPY 全量目录", "镜像内不含 .env，密钥不可能泄漏"],
                        ["密钥注入", "平台 Secrets 到环境变量", "DEEPSEEK_API_KEY、LLM_BASE_URL、LLM_MODEL"],
                        ["参数", "全部走环境变量，默认即实测值", "820、8、60、0.63"]],
                       [82, 148, CW - 230], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 6-2　环境锁定清单"))
    story.append(codeblock("""# 三条命令本地复现（Linux / macOS）
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env       # 填入 DEEPSEEK_API_KEY
.venv/bin/python -m uvicorn main:app --app-dir backend --host 0.0.0.0 --port 7860

# 或构建同一镜像（平台与本地完全一致）
docker build -t scitrace . && docker run -p 7860:7860 --env-file .env scitrace"""))
    story.append(caption("代码块 6-1　复现命令。镜像与平台部署一致，不存在线上能跑本地不能跑的分叉"))
    story.append(H2("6.3　数据自愈：让免费平台也能长期存活"))
    story.append(P("""免费创空间重启会丢数据，这是评审期最现实的风险——评委隔几天点开发现库空了，前面所有指标都失效。解决方案是 data/seed 快照（24 文件 68.83 MB，含 library.db 与 21 篇 PDF）加启动校验恢复。实测删除 data/library.db 后重启，返回 db_restored=true 且仍为 21 篇、2673 块。"""))
    story.append(H2("6.4　评审五分钟验证路径"))
    story.append(table([["#", "动作", "应看到", "证明了什么"],
                        ["1", "打开公网地址", "首页 200，KB 级页面，3 秒内可交互", "在线演示真实可用"],
                        ["2", "GET /api/health", "papers=21、chunks=2673、llm_enabled=true", "库与模型状态可被外部读取，不靠自述"],
                        ["3", "问一题（如 Q3）", "答案带 [P1] 到 [P8]，点击跳页并画矩形", "bbox 级溯源真的存在"],
                        ["4", "问一个库里没有的问题", "返回「文献中未提及」加候选与已试查询", "拒答不是营销词"],
                        ["5", "看图谱", "21 节点 67 边，无时间倒错边", "图谱是真建出来的，不是示意图"],
                        ["6", "看 docs/parse_metrics.tsv", "39 行逐份指标，含耗时与参考文献数", "所有解析数字可复算"]],
                       [20, 114, CW - 20 - 114 - 124, 124], align=["c", "l", "l", "l"]))
    story.append(caption("表 6-3　五分钟验证路径。第 2 步是外部可读的状态端点，避免「我们实测过」这类不可验证表述"))
    story.append(H2("6.5　反例档案：四次失败的完整记录"))
    story.append(P("""这一节是本文档最不希望被删掉的部分。评审看的不是你有没有失败，而是失败之后你的判断是否可信。以下四次失败都保留了修前数字："""))
    story.append(table([["失败", "当时的做法", "暴露的真相", "修正与验证"],
                        ["① 阈值拍数", "单一相似度加 0.82 阈值", "负样本最高 0.8281 等于正样本，零余量；V3 与 R1 会被判同源", "改三信号投票加前处理剔除参考文献；阈值夹定到 0.63，误判 0/30"],
                        ["② 图谱倒错", "仅按标题匹配建边", "34/96 条边时间倒错；8/20 标题是水印；出现幽灵节点", "加年份方向约束；标题按 arXiv ID 校准；错边 0"],
                        ["③ 事实误判", "把某篇 PDF 当成 BERT 早期预印本", "读首页实测为 GPT-1（Radford 等四人，2018-06-08），与 BERT 相似度仅 0.4058", "项目规则改为「事实冲突以 PDF 原文为准」"],
                        ["④ 子集崩溃", "综述只选 3 篇建图", "被引但未选中的论文以无属性节点进图，渲染 KeyError", "建图前用全库信息补节点属性；survey 200"]],
                       [58, CW - 58 - 164 - 146, 164, 146], align=["l", "l", "l", "l"], first_col_bold=True))
    story.append(caption("表 6-4　反例档案。每条都保留修前错误数字，可核验修正不是事后编的"))
    story.append(Callout("""从反例得到的四条工程规则""", """① 任何阈值先用正负样本夹出上下界，再取中点；② 先修数据再改算法，否则无法归因；③ 事实判断以原始文件为准，不以任何 Agent（含 AI 助手）的断言为准；④ 崩溃时补属性而不是加默认值——默认值会把错误藏到界面里。<br/>这四条已写入仓库 AGENTS.md，作为后续所有改动的硬规则。""", bg=OKBG, bar=OK))
    story.append(H2("6.6　已修复与待修复的边界"))
    story.append(P("""为避免「文档写完就算修好」，这里区分两类：<b>已修复并重测</b>的（阈值、图谱、子集崩溃、扫描件污染、中文分词）与<b>已识别未修复</b>的（3.7 节的 D1 到 D5）。后者不影响现有功能可用性，但影响可自证性，已排入任务卡队列。"""))


# ================================================================ 第 7 章
def ch7(story):
    story.append(Chapter(7, "工程质量与部署", "ENGINEERING & DEPLOYMENT"))
    story.append(Spacer(1, 9))
    story.append(H2("7.1　代码组织"))
    story.append(P("""后端 4058 行分 11 个模块，最大单文件 939 行（解析）。拆分依据是「是否会因为同一个原因被修改」，而不是按技术分层硬切。前端为单文件 HTML（91.5 KB），零构建、零 npm 依赖，评委下载即可打开。"""))
    story.append(table([["指标", "数值"],
                        ["后端代码", "11 个模块 / 4058 行"],
                        ["HTTP 能力", "覆盖上传、问答、证据链、图谱、综述、翻译、写作、图表、导入"],
                        ["前端", "单文件 91.5 KB，无构建步骤"],
                        ["第三方依赖", "requirements.txt 全量固定版本，无隐式依赖"],
                        ["数据库", "SQLite 单文件（约 4.2 MB）加 seed 快照"]],
                       [92, CW - 92], align=["l", "l"], first_col_bold=True))
    story.append(caption("表 7-1　工程规模"))
    story.append(H2("7.2　错误处理与降级"))
    story.append(P("""系统的错误处理原则是：<b>任何失败都要说清是哪一步、为什么、下一步怎么办</b>，不允许静默返回空结果。"""))
    story.append(table([["故障", "行为", "用户看到"],
                        ["PDF 无文本层", "标 is_scanned 与 requires_ocr，占位文本不入库", "提示该文件需 OCR，检索库不受污染"],
                        ["arXiv 下载失败（超时 / 非 PDF / 损坏 / 5xx）", "捕获并分类，清理临时文件", "中文原因加失败类型"],
                        ["模型不可用或返回坏 JSON", "降级为原文抽取；结构化调用返回 degraded 对象", "答案仍带页码，标注已降级"],
                        ["库为空或检索无命中", "直接拒答，不调模型", "拒答文案加候选加已试查询"]],
                       [136, CW - 136 - 186, 186], align=["l", "l", "l"], first_col_bold=True))
    story.append(caption("表 7-2　四类故障的处理方式。第三行的结构化调用兜底属待修项 D4，见 3.7 节"))
    story.append(H2("7.3　安全与隐私"))
    story.append(li("""<b>密钥</b>：只走环境变量与平台 Secrets；.env 在 .gitignore 中；Dockerfile 不含全量目录复制，镜像内不可能有密钥；仓库历史已核查无泄漏。"""))
    story.append(li("""<b>数据</b>：论文 PDF 与解析结果只存在本地 SQLite 与 seed 快照，不上传第三方；模型请求只包含必要的证据片段，不含完整文档。"""))
    story.append(li("""<b>输入</b>：上传接口校验文件类型与大小；arXiv 导入对编号做正则白名单，拒绝任意 URL 抓取，避免服务端请求伪造。"""))
    story.append(Spacer(1, 4))
    story.append(H2("7.4　部署与踩坑记录"))
    story.append(P("""部署平台为魔搭 ModelScope 创空间（Docker 类型，免费 CPU 2 vCPU / 8 GB）。以下四条是真实踩到的坑："""))
    story.append(table([["#", "坑", "真相", "应对"],
                        ["1", "端口", "平台强制 0.0.0.0:7860，禁 8080", "Dockerfile 写死 7860，CMD 用默认值兼容"],
                        ["2", "账号", "Docker 类型需绑定阿里云账号并实名认证", "提前完成，否则构建被拒"],
                        ["3", "文件大小", "单文件上限 10 MiB（不是 100 MiB）", "超限 PDF 走 Git LFS，否则推送被容量策略拒绝"],
                        ["4", "分支", "默认 master、禁 force push", "推送前核对分支，不做历史改写"]],
                       [20, 60, 148, CW - 228], align=["c", "l", "l", "l"]))
    story.append(caption("表 7-3　部署踩坑记录（均为真实发生）"))
    story.append(P("""另有一条评审期特有的运维事实：免费实例会在约 6 天后被平台回收，表现为域名解析失败。项目为此建立了每日一次的只读健康检查（健康端点与首页），异常时记录连续次数，不做自动重部署——重部署属于写操作，交由作者确认后执行。这条原则同样适用于告知评委：在线演示可能偶尔不可用，但代码与文档可离线验证。"""))
    story.append(H2("7.5　评审期运行记录"))
    story.append(P("""把运维过程也当作可复现证据的一部分。以下为真实发生的时间线，判据与健康检查脚本使用同一份："""))
    story.append(table([["日期", "事件", "外部可观测现象", "处理"],
                        ["2026-11-17", "首次部署成功", "健康端点返回 status=ok、papers=21、chunks=2673", "记录基线"],
                        ["2026-11-23 起", "免费实例被平台回收", "域名返回 DomainNameNotFound，首页无法打开", "确认为平台回收而非代码故障，未做无效重试"],
                        ["2026-11-26", "作者手动重新部署", "域名重新可用，库内 21 篇由 seed 快照自愈恢复", "不改配置、不触发自动重部署"],
                        ["2026-11-27 至 11-29", "每日只读健康检查", "健康端点 200、首页 200、93,647 字节", "连续三日正常，异常时记录连续次数"]],
                       [78, 104, CW - 78 - 104 - 116, 116], align=["l", "l", "l", "l"]))
    story.append(caption("表 7-4　评审期运行记录。回收与恢复全过程保留，未隐去失败阶段"))


# ================================================================ 第 8 章
def ch8(story):
    story.append(Chapter(8, "创新点", "INNOVATION"))
    story.append(Spacer(1, 9))
    story.append(H2("8.1　技术创新点"))
    story.append(P("""<b>1. 阈值由数据夹定，而不是由经验设定。</b>先用「正样本必须过、负样本必须不过」的双向约束测出上下界，再取中点。实测正样本 0.8490、负样本最高 0.4091、空隙 0.4399、阈值 0.63、负样本误判 0/30。旧基线在 V3 与 R1 上给出 0.8281，会把两篇不同论文判成同源——这是本项目最有力的反例，也是最容易在答辩上讲清楚的一点。"""))
    story.append(P("""<b>2. bbox 级溯源，而非页码级。</b>不止给页码，而给矩形坐标并高亮；坐标从解析到绘制全程未被重新估算。<b>3. 章节级版本差异。</b>先按章节对齐再比对，避免首页加了授权段导致整篇位移的假变更；参考文献做条目级集合差（v7 与 v1 为 40 到 36，列出被删 4 条标题）。"""))
    story.append(P("""<b>4. 解析失败显式化。</b>扫描件不假装成功，标 is_scanned 与 requires_ocr，占位文本不入库，不让待 OCR 的占位文字污染检索。<b>5. 裁决与表达分离的架构。</b>事实由本地代码裁决、语言由模型表达，模型拿到的输入里没有第二个页码可选——这是结构上而非提示词层面的抗幻觉。"""))
    story.append(P("""<b>6. 三层意图控制模型（国赛新增）。</b>输入面（只给 8 条带页码证据）、输出面（强制 [Pn] 与 JSON 契约）、校验面（正则加白名单加四类拒答），三层缺一不可。同时公开 8 个调用点的审计结果与 5 个自身缺陷。"""))
    story.append(H2("8.2　产品与工程创新"))
    story.append(P("""<b>1.「不许你猜」是产品主张而非营销词。</b>证据不足就拒答，且拒答与正常回答在界面上同等显眼；官方九题里有一题只有部分依据，界面照实标注该篇未报告，不做模糊处理。"""))
    story.append(P("""<b>2. 引用自动核验。</b>编造的 References 当场剔除并计数，界面显示已拒绝条数，用户看得见系统做了什么——而不是相信系统做了什么。"""))
    story.append(P("""<b>3. 评审可复现。</b>仓库内附 39 份数据的逐份指标与测试记录，评委可用同一命令跑出同一组数字；6.4 节给出五分钟验证路径。"""))
    story.append(P("""<b>4. 免费平台可长期存活。</b>seed 快照加启动自愈，解决免费创空间重启丢数据；评审期无需维护服务器，也不需要付费实例。"""))


# ================================================================ 第 9 章
def ch9(story):
    story.append(Chapter(9, "AI 协同贡献说明", "AI COLLABORATION"))
    story.append(Spacer(1, 9))
    story.append(P("""本章回答评审最关心的一个合规问题：<b>这个作品里，人做了什么，AI 做了什么</b>。国赛明确要求演示视频包含 AI 协同过程复现，因此分工与协作协议都必须可展示。"""))
    story.append(H2("9.1　角色分工"))
    story.append(table([["角色", "承担者", "具体职责", "不做什么"],
                        ["决策与验收", "参赛者（本人）", "定判据、定取舍、验收每个数字、决定哪些功能做深", "不写代码"],
                        ["规格与验收设计", "豆包", "赛题转写、断言与判据设计、指标验收、文档与脚本、任务卡编写", "不直接改仓库代码"],
                        ["代码实现", "Codex（接 DeepSeek）", "后端与前端代码、缺陷修复、提交", "不决定做什么、不改验收标准"],
                        ["环境验证", "Trae", "环境能力确认、缺陷复现", "不参与功能设计"]],
                       [76, 92, CW - 76 - 92 - 84, 84], align=["l", "l", "l", "l"], first_col_bold=True))
    story.append(caption("表 9-1　角色分工。核心原则是决策与执行分离、验收与实现分离"))
    story.append(H2("9.2　协作协议：任务卡三要素"))
    story.append(P("""多 Agent 协作最容易失控的地方是「每张卡都从零开始读整个仓库」。为此项目采用固定任务卡格式，每张卡只包含三件事：<b>该动什么</b>（文件与函数级定位）、<b>不该动什么</b>（明确列出已验收、禁止重做的部分）、<b>先解析哪份文档</b>（只读哪一节，不通读）。"""))
    story.append(P("""效果是双向的：一方面把每次会话的上下文成本压到最低；另一方面让「改错了什么」可以被归因——如果某张卡之后指标退化，一定是这张卡越界了。这套协议同样约束我自己：入口文件里显式列出「已实现、禁止重做」的清单，避免下游 Agent 把已验收功能重造一遍。"""))
    story.append(Callout("""一个真实的翻车案例""", """准备期我写的第一版入口文件里，把「加混合检索 BM25 与 RRF」和「加显式 Agent 编排」列为待做项。复核源码后发现这两项早已实现（检索层是双路召回加 RRF，编排层已是四步计划）。若按原文件开工，会把已验收的检索层重写一遍，并可能改坏九题成绩。教训被写进入口文件：<b>任何待做项必须先对照源码确认它真的没做</b>。""", bg=WARNBG, bar=WARN))
    story.append(H2("9.3　人做出的关键判断"))
    story.append(li("""<b>否决「自造 PDF 跑通即算完成」</b>：验收证据只允许来自官方 39 份真实文件。"""))
    story.append(li("""<b>发现阈值落位错误</b>：0.82 低于负样本最高 0.8281，改为由数据夹定到 0.63。"""))
    story.append(li("""<b>拒绝「主攻单模块、其余留按钮」</b>：命题书把功能与工程质量记 30 分，六模块必须都能跑通，但深度分层。"""))
    story.append(li("""<b>纠正一次事实错误</b>：把某篇 PDF 从 BERT 早期预印本更正为 GPT-1，并据此调整两份文档。"""))
    story.append(li("""<b>放弃加密钥换功能</b>：密钥只走环境变量与平台 Secrets，不进代码、不进仓库、不进截图。"""))


# ================================================================ 第 10 章
def ch10(story):
    story.append(Chapter(10, "局限与展望", "LIMITATIONS & OUTLOOK"))
    story.append(Spacer(1, 9))
    story.append(H2("10.1　已知局限"))
    story.append(P("""以下七条是明确未完成或不打算在本次周期内完成的部分，逐条给出原因："""))
    story.append(table([["#", "局限", "原因与影响"],
                        ["1", "未做 arXiv 定时追踪与个性化推荐", "已实现按编号一键导入；未做定时增量抓取与协同过滤式推荐。另有平台侧限制：免费容器出网带宽下不完 2 MB 级 PDF"],
                        ["2", "PDF 双栏逐像素还原、中英同步滚动未做", "降级为跳页加 bbox 高亮，信息完整但需手动翻页"],
                        ["3", "稠密检索为 TF-IDF 余弦，非神经网络 embedding", "引入 sentence-transformers 会使镜像从约 300 MB 增至 1.5 GB 以上，免费 CPU 冷启动不可接受"],
                        ["4", "无学习型 rerank 精排", "RRF 融合后未做交叉编码重排；有数值题的规则化证据加权，但不是学习型 rerank"],
                        ["5", "无多用户、权限与租户隔离", "单人 Demo 定位，无登录体系"],
                        ["6", "翻译为整段调用，非流式对照", "交互体验受限，功能可用"],
                        ["7", "写作模块护栏偏保守", "正文较多出现「文献中未提及」，属设计取舍"]],
                       [20, 150, CW - 170], align=["c", "l", "l"]))
    story.append(caption("表 10-1　已知局限。第 3、4 条是国赛期最可能被追问的技术取舍"))
    story.append(H2("10.2　国赛周期的改进优先级"))
    story.append(table([["优先", "事项", "对应评分维度", "是否改代码"],
                        ["1", "修复 D1（引用拒绝计数恒为 0）与 D4（四处结构化调用无异常兜底）", "技术深度与工程质量", "是（改动极小）"],
                        ["2", "技术文档补全意图控制策略与可复现性论证（本文档）", "技术深度与学术价值", "否"],
                        ["3", "演示视频补 AI 协同过程复现段", "创新性与合规要求", "否"],
                        ["4", "Prompt 审计记录成文并可现场展示", "技术深度与答辩", "否"],
                        ["5", "rerank 精排（若时间允许）", "技术深度", "是（中等风险）"],
                        ["6", "版本 diff 结构化深化", "创新性", "是"],
                        ["—", "多租户、定时抓取、embedding 检索", "—", "本期不做"]],
                       [38, CW - 38 - 114 - 86, 114, 86], align=["c", "l", "l", "c"]))
    story.append(caption("表 10-2　改进优先级。前四项均不触碰已验收的核心链路"))
    story.append(H2("10.3　展望"))
    story.append(P("""近期（评审期内）：完成上表前四项，把可自证补齐——D1 修好后「已拒绝 N 条」才有真实数字，D4 修好后现场演示不再有 500 风险。"""))
    story.append(P("""中期：增量索引（只解析新增页）、跨库引用网络、把拒答率做成可观测指标——目前拒答是行为，还不是可统计的量。"""))
    story.append(P("""长期：多租户与团队协作、embedding 混合检索、面向期刊投稿的引文格式自动校验。这些都需要付费算力，本期不承诺。"""))


# ================================================================ 附录
def appendix(story):
    story.append(Chapter("A", "附录", "APPENDIX"))
    story.append(Spacer(1, 9))
    story.append(H2("附录 A　术语表"))
    story.append(P("""本文档出现的专业术语，按在系统中的实际作用解释，不复述教科书定义："""))
    story.append(table([["术语", "在本系统中的具体含义"],
                        ["token", "模型计费与上下文长度的最小单位。单次问答约 2 到 3 千 token，成本在分钱量级"],
                        ["上下文窗口", "模型单次能接收的最大 token 数。本项目不依赖长上下文，靠检索把输入压到 8 条证据"],
                        ["chunk（切块）", "论文被切成的可检索单元。按章节切、长段再按 820 与 160 二次切，每块携带 page 与 bbox"],
                        ["embedding", "把文本映射为稠密向量以计算语义相似度。本项目<b>未使用</b>，以 TF-IDF 余弦替代"],
                        ["BM25", "基于词频与文档长度的稀疏检索打分（k1=1.5，b=0.75），擅长专有名词与数字"],
                        ["RRF", "按名次而非分数融合多路召回，常数 k=60，绕开分数量纲归一化难题"],
                        ["rerank（精排）", "对初排结果二次打分。本项目<b>未做</b>学习型精排，仅有数值题的规则化加权"],
                        ["RAG", "检索增强生成。本项目的特点是检索结果带坐标、生成结果必须锚定坐标"],
                        ["幻觉", "模型生成看似合理但无依据的内容。本项目的对抗方式是收缩模型可见候选集"],
                        ["bbox", "文本块在页面上的矩形坐标，用于精确高亮。本项目溯源做到这一级而非页码级"],
                        ["拒答", "主动放弃作答并说明原因。在本系统中是产品功能，有四条触发路径（3.6 节）"],
                        ["Agent 编排", "把任务拆成计划再调用工具。本项目为固定四步计划加正则路由，不做自主循环"],
                        ["温度（temperature）", "生成随机性参数。全局默认 0.2，OCR 固定 0.0 要求确定性"]],
                       [86, CW - 86], align=["l", "l"], first_col_bold=True))
    story.append(caption("表 A-1　术语表。凡标注未使用或未做的，与 10.1 节局限一一对应"))
    story.append(H2("附录 B　关键指标汇总"))
    story.append(P("""一页纸的数字索引，每条都可在正文或仓库文件中找到出处："""))
    story.append(table([["类别", "指标", "数值", "出处"],
                        ["规模", "入库文献 / 语义块", "21 篇 / 2673 块", "健康端点"],
                        ["规模", "后端代码", "11 模块 / 4058 行", "表 2-2"],
                        ["解析", "39 份总耗时 / 平均", "231.6 s / 5.94 s", "parse_metrics.tsv"],
                        ["解析", "541 页长文档", "11.65–14.06 s", "表 4-2"],
                        ["解析", "v7 结构", "一级 7 / 三级 15 / 参考文献 40", "表 4-2"],
                        ["问答", "官方九题", "9/9 有据、8/9 答对、1/9 说明未报告、0 崩溃", "表 5-1"],
                        ["问答", "单题延迟", "1.1–2.6 s", "表 5-1"],
                        ["检索", "切块 / 召回 / 融合", "820-160 / Top8 / RRF 60", "config.py:59–65"],
                        ["去重", "正 / 负 / 空隙 / 阈值", "0.8490 / 0.4091 / 0.4399 / 0.63", "表 4-4"],
                        ["去重", "负样本误判", "0 / 30", "表 4-4"],
                        ["图谱", "节点 / 边 / 倒错边", "21 / 67 / 0", "表 4-5"],
                        ["溯源", "标题定位", "3.2.2 到 p4，bbox [108.0, 630.8, 230.6, 640.7]", "表 4-2"],
                        ["性能", "综述 / 证据链 / 翻译 / 写作", "4.0 / 3.0 / 1.4 / 2.7 s", "5.4、5.5 节"],
                        ["工程", "部署 / 端口 / 自愈", "Docker / 7860 / db_restored=true", "表 6-2、6.3 节"]],
                       [38, 150, CW - 38 - 150 - 60, 60], align=["l", "l", "l", "c"], first_col_bold=True))
    story.append(caption("表 B-1　关键指标汇总。表中每个数值均可在正文对应位置或仓库文件中复核"))
    story.append(H2("附录 C　文档修订记录"))
    story.append(table([["版本", "页数", "主要变化"],
                        ["v1", "11 页", "省赛提交版：八章结构，覆盖六模块与实测指标"],
                        ["v2", "11 页", "补入 GPT-2 后的双口径九题、图谱 21/67、四轮迭代表"],
                        ["v3", "本文档", "国赛版：新增意图控制策略（第 3 章）与可复现性论证（第 6 章）、反例档案（6.5 节）、术语表与指标索引；按命题书评分维度重排章节"]],
                       [44, 60, CW - 104], align=["c", "c", "l"]))
    story.append(caption("表 C-1　修订记录。v3 的新增章节均基于源码复核与接口实测，未引入未经验证的数字"))


# ================================================================ 构建
def build():
    story = []
    cover(story)
    abstract(story)
    story.append(PageBreak())
    story.append(Paragraph("目　录", ParagraphStyle("toct", fontName="MSYHBD", fontSize=16,
                                                leading=22, textColor=PRIMARY, spaceAfter=12)))
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle("t0", fontName="MSYHBD", fontSize=9.8, leading=16, textColor=PRIMARY,
                       spaceBefore=2.5, wordWrap="CJK"),
        ParagraphStyle("t1", fontName="MSYH", fontSize=8.2, leading=11.9, leftIndent=14,
                       textColor=MUTED, wordWrap="CJK")]
    toc.dotsMinLevel = 0
    story.append(toc)
    story.append(PageBreak())
    first = True
    for fn in (ch1, ch2, ch3, ch4, ch5, ch6, ch7, ch8, ch9, ch10, appendix):
        if not first:
            story.append(PageBreak())
        fn(story)
        first = False
    doc = TechDoc(OUT)
    doc.multiBuild(story)
    try:
        from pypdf import PdfReader
        n = len(PdfReader(OUT).pages)
    except Exception:
        n = -1
    print("OK  %s  pages=%s  size=%.2f MB" % (OUT, n, os.path.getsize(OUT) / 1024 / 1024))


if __name__ == "__main__":
    build()
