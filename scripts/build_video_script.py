# -*- coding: utf-8 -*-
"""生成《演示视频分镜与台词》PDF（国赛版 v1）。"""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle, KeepTogether, PageBreak)

pdfmetrics.registerFont(TTFont("MSYH", r"C:\Windows\Fonts\msyh.ttc", subfontIndex=0))
pdfmetrics.registerFont(TTFont("MSYHBD", r"C:\Windows\Fonts\msyhbd.ttc", subfontIndex=0))
pdfmetrics.registerFontFamily("MSYH", normal="MSYH", bold="MSYHBD",
                              italic="MSYH", boldItalic="MSYHBD")

NAVY = colors.HexColor("#123F58")
TEAL = colors.HexColor("#1B7C8C")
GOLD = colors.HexColor("#A97B34")
GREY = colors.HexColor("#5B6770")
LIGHT = colors.HexColor("#EEF3F6")
WARNBG = colors.HexColor("#FBF3E2")

OUT_DIR = r"D:\学习\传智杯\02-国赛交付\02-演示视频"
OUT = os.path.join(OUT_DIR, "演示视频分镜与台词-国赛版.pdf")

S = {}
S["h1"] = ParagraphStyle("h1", fontName="MSYHBD", fontSize=15, leading=22, textColor=NAVY,
                         spaceBefore=2, spaceAfter=5, keepWithNext=1)
S["h2"] = ParagraphStyle("h2", fontName="MSYHBD", fontSize=11.4, leading=17, textColor=NAVY,
                         spaceBefore=8, spaceAfter=3, keepWithNext=1)
S["body"] = ParagraphStyle("body", fontName="MSYH", fontSize=9.4, leading=14.6,
                           textColor=colors.HexColor("#1F2A30"), spaceAfter=4)
S["cell"] = ParagraphStyle("cell", fontName="MSYH", fontSize=8.6, leading=13.2)
S["cellb"] = ParagraphStyle("cellb", fontName="MSYHBD", fontSize=8.6, leading=13.2, textColor=NAVY)
S["cellh"] = ParagraphStyle("cellh", fontName="MSYHBD", fontSize=8.6, leading=13.2,
                            textColor=colors.white)
S["line"] = ParagraphStyle("line", fontName="MSYH", fontSize=9.5, leading=15.2,
                           leftIndent=8, textColor=colors.HexColor("#12232B"), spaceAfter=3)
S["note"] = ParagraphStyle("note", fontName="MSYH", fontSize=8.6, leading=14, textColor=GREY)
S["cap"] = ParagraphStyle("cap", fontName="MSYH", fontSize=8, leading=12, textColor=GREY,
                          spaceBefore=3)
S["say"] = ParagraphStyle("say", fontName="MSYH", fontSize=10.2, leading=16.8,
                          textColor=colors.HexColor("#0F2E3A"), spaceAfter=2, wordWrap="CJK")
S["sayh"] = ParagraphStyle("sayh", fontName="MSYHBD", fontSize=8.8, leading=13, textColor=TEAL,
                           wordWrap="CJK")
S["mute"] = ParagraphStyle("mute", fontName="MSYHBD", fontSize=8.4, leading=13, textColor=GREY,
                           spaceBefore=3, spaceAfter=1, wordWrap="CJK")
S["shot"] = ParagraphStyle("shot", fontName="MSYH", fontSize=8.4, leading=12.8, textColor=GREY,
                           leftIndent=10, spaceAfter=1, wordWrap="CJK")


def saybox(lines):
    """浅青底框：唯一要读出口的口播台词。lines 里可以是纯字符串，或 (镜号, 文本)。"""
    data = [[Paragraph("【口播台词 · 照着念】只有这里面的字要读出口", S["sayh"])]]
    for ln in lines:
        if isinstance(ln, tuple):
            tag, txt = ln
            body = '<font color="#1B7C8C"><b>%s</b></font>　「%s」' % (tag, txt)
        else:
            body = "「%s」" % ln
        data.append([Paragraph(body, S["say"])])
    t = Table(data, colWidths=[168 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EAF4F6")),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, 0), 5),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
    ]))
    return KeepTogether([t])


def P(t, st="body"):
    return Paragraph(t, S[st])


def table(rows, widths, head=True, zebra=True):
    data = []
    for i, r in enumerate(rows):
        if head and i == 0:
            data.append([Paragraph(c, S["cellh"]) for c in r])
        else:
            data.append([Paragraph(c, S["cell"]) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    cmds = [
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C9D6DE")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 2.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.8),
    ]
    if head:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), NAVY),
                 ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
    if zebra:
        for i in range(1 if head else 0, len(rows)):
            if (i % 2) == (0 if head else 1):
                cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(cmds))
    return t


def callout(title, text, bg=WARNBG, bar=GOLD):
    inner = [[Paragraph("<b>%s</b>" % title, S["cellb"])], [Paragraph(text, S["cell"])]]
    t = Table(inner, colWidths=[168 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 2.4, bar),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def build():
    os.makedirs(OUT_DIR, exist_ok=True)
    doc = BaseDocTemplate(OUT, pagesize=A4,
                          leftMargin=21 * mm, rightMargin=21 * mm,
                          topMargin=18 * mm, bottomMargin=16 * mm,
                          title="演示视频分镜与台词 · SciTrace · 国赛版")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")

    def deco(canv, d):
        canv.saveState()
        canv.setFillColor(NAVY)
        canv.rect(0, A4[1] - 11 * mm, A4[0], 11 * mm, stroke=0, fill=1)
        canv.setFillColor(colors.white)
        canv.setFont("MSYHBD", 8)
        canv.drawString(21 * mm, A4[1] - 7.6 * mm, "SciTrace · 文溯　｜　演示视频分镜与台词（国赛版 v4）")
        canv.setFillColor(GREY)
        canv.setFont("MSYH", 8)
        canv.drawRightString(A4[0] - 21 * mm, 9 * mm, "%d" % canv.getPageNumber())
        canv.setStrokeColor(colors.HexColor("#D8E2E8"))
        canv.line(21 * mm, 12.5 * mm, A4[0] - 21 * mm, 12.5 * mm)
        canv.restoreState()

    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=deco)])

    st = []
    st.append(P("演示视频分镜与台词", "h1"))
    st.append(table([
        ["项目", "设定", "说明"],
        ["目标时长", "4 分 00 秒（3:50–4:10 可接受）", "超过 5 分钟评委不会看完"],
        ["画幅 / 帧率", "1920×1080，30 fps，H.264", "比赛在电脑端评审，不要竖屏"],
        ["口播", "本人配音，语速约 4.5 字/秒", "不用 AI 配音，答辩要和人声对得上"],
        ["字幕", "硬字幕，与口播逐句对齐", "关键数字另做角标"],
        ["必含段落", "AI 协同过程复现（≥50 秒）", "赛事硬要求，缺这段直接减分"],
    ], [24 * mm, 62 * mm, 82 * mm]))
    st.append(Spacer(1, 6))
    st.append(callout("这一版的核心判断",
                      "视频不是功能罗列，是回答评委心里的三个疑问：它真能用吗、它会不会编、它到底是不是你做的。"
                      "所以三段主线固定为「现场跑通一次真问答 → 展示不编造的证据链 → 展示人与 AI 的分工记录」。",
                      bg=LIGHT, bar=TEAL))

    st.append(P("一　段落总表", "h1"))
    st.append(table([
        ["段落", "时间", "画面主体", "要传递的判断"],
        ["S1 开场", "0:00–0:25", "片名 + AI 原生定位 + 一句话问题", "这是个真问题，不是套壳"],
        ["S2 主链路", "0:25–1:45", "单篇问答 → 跳页高亮 → 拒答", "每句话都能点回原文"],
        ["S3 多文", "1:45–2:20", "三篇对比 + 综述引用列表", "跨文献不乱、按篇作答"],
        ["S4 协同", "2:20–3:20", "豆包下卡 → Codex 改 → 我核验", "人定标准，AI 执行，人验证据"],
        ["S5 收尾", "3:20–4:00", "健康端点 + 自愈 + 成绩", "重启也不丢数据"],
    ], [26 * mm, 26 * mm, 62 * mm, 54 * mm]))

    st.append(P("二　逐段台词（只有浅青框里的字要念）", "h1"))
    st.append(callout("这一节怎么看（五段格式完全一样）",
                      "① 每一段都是同一个顺序：灰色<b>〔不念 · 画面〕</b> → 浅青框<b>【口播台词 · 照着念】</b> → 灰色<b>〔不念 · 屏幕字幕〕</b>。"
                      "② <b>只有浅青框里的字要读出口</b>；上下灰色的是给录屏和剪辑看的——屏幕会打出来，但嘴里不要念。"
                      "③ 带编号的（S2-1、S4-1…）按编号一一对应：口播框里同一编号的那句，配的就是同编号的画面。"
                      "④ 念法：「／」是换气点，停半拍；<b>加粗</b>读重音，数字放慢半拍；句尾降调收住。",
                      bg=LIGHT, bar=TEAL))
    st.append(Spacer(1, 3))
    st.append(P("<b>S1　0:00–0:25　开场</b>", "h2"))
    st.append(P("〔不念 · 画面〕", "mute"))
    st.append(P("S1　深色底，居中片名「SciTrace · 文溯」，右下角小字「第九届传智杯 B 组 · 个人赛」。", "shot"))
    st.append(saybox([
        "评委老师好，我是山西科技学院计算机 2404 班的唐丽晴，作品叫 SciTrace，文溯。",
        "大模型读论文，最怕的不是读不懂，／是它<b>一本正经地编</b>。",
        "我做的就一件事：让它说的每句话，／都能点回原文的<b>那一页、那一个框</b>。",
        "这不是给科研软件加个 AI 按钮——／拿掉模型，它就不成立。这，就叫 <b>AI 原生</b>。",
    ]))
    st.append(P("〔不念 · 屏幕字幕〕", "mute"))
    st.append(P("S1　AI 原生 · 让每句话都能点回原文　｜　念法：第 2–4 句，每句后停半拍，别连成一口气", "shot"))

    st.append(PageBreak())
    st.append(P("<b>S2　0:25–1:45　主链路（现场真跑，不要剪断）</b>", "h2"))
    st.append(P("〔不念 · 画面〕", "mute"))
    for t in [
        "<b>S2-1</b>　打开首页，展示 21 篇文献库，点开 Attention 那篇",
        "<b>S2-2</b>　等答案出现，点引用锚点跳到第 1 页，红框高亮作者块",
        "<b>S2-3</b>　继续问：Base 模型训练用了多少张什么型号的 GPU？",
        "<b>S2-4</b>　问一个原文里没有的问题：这篇论文的作者本科在哪读的？",
    ]:
        st.append(P(t, "shot"))
    st.append(saybox([
        ("S2-1", "库里有 21 篇论文，两千六百七十三个文本块，／每一块都带着页码和坐标。／先问官方题里的第 6 作者：这篇论文第六作者是谁，在哪个机构？"),
        ("S2-2", "它答 Aidan N. Gomez，多伦多大学，第 1 页。／点一下——<b>红框就是署名那一行</b>。／这一块不是模型凭记忆给的，是解析器从版面上切出来的原文证据。"),
        ("S2-3", "再问一个数字题：训练用了多少张、什么型号的 GPU？／<b>八张 NVIDIA P100</b>，落在第 7 页的 3.2.2 节。／数字题我单独加了权：带数字和单位的原句，往前排。"),
        ("S2-4", "最后问一个原文里没有的问题：这位作者本科在哪读的？／它不猜，直接说：<b>文献中未提及</b>。／还告诉你为什么——证据里只有姓名、机构和邮箱，没有教育背景。／查不到就说查不到，这是产品主张，不是缺陷。"),
    ]))
    st.append(P("〔不念 · 屏幕字幕〕", "mute"))
    for t in [
        "<b>S2-1</b>　21 篇 / 2673 块",
        "<b>S2-2</b>　第 6 作者 → p1 署名行",
        "<b>S2-3</b>　8 × P100 → p7",
        "<b>S2-4</b>　查不到就说查不到",
    ]:
        st.append(P(t, "shot"))

    st.append(P("<b>S3　1:45–2:20　多文对比与综述</b>", "h2"))
    st.append(P("〔不念 · 画面〕", "mute"))
    st.append(P("S3　选 GPT-1、GPT-2、GPT-3 三篇，先问上下文长度，再点一次「综述」。", "shot"))
    st.append(saybox([
        "勾选 GPT-1、GPT-2、GPT-3，一起问上下文长度。／它分篇作答：<b>512、1024、2048</b>，页码分开给。",
        "三篇一起问，最怕长的那篇把短的证据挤掉。／所以每篇保底两条证据，谁也挤不掉谁。",
        "再点综述：三篇一起生成，／<b>每一条结论后面都挂着引用</b>。",
    ]))
    st.append(P("〔不念 · 屏幕字幕〕", "mute"))
    st.append(P("S3　分篇保底 · 每条结论带引用", "shot"))

    st.append(PageBreak())
    st.append(P("<b>S4　2:20–3:20　AI 协同过程复现（必含段，别加速跳过）</b>", "h2"))
    st.append(callout("这段要证明的不是「我用了 AI」，而是「我知道怎么指挥 AI、也知道怎么验它」",
                      "评委看过太多「AI 帮我写完了」。这段的落点必须是：问题由我定位，任务卡由我写，验收由我做，AI 只负责执行。"
                      "镜头里必须出现真实 diff、真实接口返回、真实复跑。", bg=WARNBG, bar=GOLD))
    st.append(Spacer(1, 4))
    st.append(P("〔不念 · 画面〕", "mute"))
    for t in [
        "<b>S4-1</b>　左右分屏：左豆包会话，右 Codex。光标停在提示词第一行「读 00-Codex入口.md 全文」（路径打码）",
        "<b>S4-2</b>　展示 00-Codex入口.md 的硬规则与任务清单两节，滚动两屏",
        "<b>S4-3</b>　Codex 侧滚动 diff，停在新增的比较题保底函数上",
        "<b>S4-4</b>　切回终端：git diff --stat、GET /api/health、九题复跑表格依次出现",
        "<b>S4-5</b>　画面停在「9/9 有据 · 8/9 答对 · 0 崩溃」，配一行小字「未答对的那题：原文未报告总参数量」",
    ]:
        st.append(P(t, "shot"))
    st.append(saybox([
        ("S4-1", "这个项目不是我一个人写的，也不是让 AI 全自动做完的——／中间有一条能复现的链子。／第一步，问题我自己定位：九题里 M3、M4 一开始答不出来，可 GPT-2 原文里明明写着。／一查，<b>问题在排序，不在模型</b>。"),
        ("S4-2", "第二步，把结论写成一张任务卡：／项目是什么、什么不能动、基线多少、怎么算通过。／每次只发一句：读文件，做第几项。它就不会跑偏。"),
        ("S4-3", "第三步，它动手改。／交上来的是 diff，不是一句「我做好了」。"),
        ("S4-4", "第四步最花时间：它说做完了，<b>我不信</b>。／真环境把九题重跑：库里的数据、接口的返回、引用页码，一条条对。／有一次它报 8/9，我一复跑，Q1 答不出机构，M3、M4 直接拒答——那一版，打回重改，复测通过才敢写进文档。"),
        ("S4-5", "这段协同真正的产出不是代码，／是一份别人能复核的记录：有 diff、有真实输出、有回归结论。／<b>人定标准，人验收，AI 执行。</b>"),
    ]))
    st.append(P("〔不念 · 屏幕字幕〕", "mute"))
    for t in [
        "<b>S4-1</b>　问题我定位",
        "<b>S4-2</b>　任务卡我写",
        "<b>S4-3</b>　AI 执行 · 交 diff",
        "<b>S4-4</b>　人验收 · 真环境复跑",
        "<b>S4-5</b>　9/9 有据 · 8/9 答对 · 0 崩溃　｜　未答对的那题：原文未报告总参数量",
    ]:
        st.append(P(t, "shot"))

    st.append(P("<b>S5　3:20–4:00　稳定性与收尾</b>", "h2"))
    st.append(P("〔不念 · 画面〕", "mute"))
    st.append(P("S5　终端依次出现：/api/health 的返回（21 篇 / 2673 块）→ 删库重启后的自动恢复日志 → 九题成绩表。", "shot"))
    st.append(saybox([
        "在线服务随时可能重启。／重启之后，库不能丢。",
        "所以我把 21 篇、2673 个文本块做成启动快照：／删掉库文件再重启，<b>0.3 秒</b>自动恢复。",
        "九题全部有据、八题答对、零崩溃。／唯一没答对的那题，是 GPT-1 原文根本没写参数量——／它就照实说「未报告」，不猜。",
        "如果给它归个类：<b>Grounded AI，有据生成</b>——／不比谁更聪明，比谁每句话都有据可查。",
        "SciTrace，让大模型的每一句结论，都留下出处。谢谢。",
    ]))
    st.append(P("〔不念 · 屏幕字幕〕", "mute"))
    st.append(P("S5　9/9 有据 · 8/9 答对 · 0 崩溃　｜　21 篇 / 2673 块　｜　念法：最后一句放慢，「谢谢」之后停 1 秒再黑屏。", "shot"))

    st.append(P("三　术语口径（讲之前先统一，别堆词）", "h1"))
    st.append(table([
        ["术语", "用不用", "在片子里怎么说"],
        ["AI Native / AI 原生", "S1 用一次", "当定语用，同句必须跟证据：拿掉模型，产品就不成立"],
        ["Grounded AI / 有据生成", "主打，S5 点名", "不比谁更聪明，比谁每句话都有据可查"],
        ["Vertical AI / 垂直", "答辩备用", "只在科研论文这一个场景做深，不做通用助手"],
        ["RAG", "可用但要具体化", "不说「用了 RAG」，说「BM25 与 TF-IDF 双路召回 + RRF 融合」"],
        ["Agentic / 多智能体", "禁用", "实现是 6 条意图规则 + 确定性编排，被追问自主规划会露馅"],
    ], [34 * mm, 30 * mm, 104 * mm]))
    st.append(P("只说一个主打词。主打 Grounded AI；AI Native 全片只出现一次，堆多了反显心虚。", "note"))

    st.append(P("四　AI 协同段的录制方法", "h1"))
    st.append(table([
        ["要素", "做法", "原因"],
        ["录什么", "三个屏幕：豆包会话、Codex 终端、本机 PowerShell 核验", "三段动作缺一段就变成口说无凭"],
        ["怎么录", "OBS 全屏 1080p，窗口只留必要区域，终端字号调到 16pt 以上", "字太小在手机上完全看不见"],
        ["哪些不录", "账号、余额、token、个人路径、魔搭后台", "泄露隐私且与能力无关"],
        ["口播时机", "先录屏，再单独录口播，最后对齐", "一边操作一边念必然结巴"],
        ["时长配比", "协同段 60 秒：下卡 15 秒、改代码 15 秒、核验 30 秒", "核验才是差异化，别把时间给敲键盘"],
    ], [22 * mm, 82 * mm, 64 * mm]))
    st.append(Spacer(1, 4))
    st.append(P("建议的备用镜头（万一现场网络抽风）：提前录好一段完整的九题复跑终端过程，作为 B-roll 备用，不放主叙事里，只在需要填空时插 3–5 秒。", "note"))

    st.append(P("五　录制顺序（照这个顺序不返工）", "h1"))
    for i, t in enumerate([
        "先在本地起干净服务：backend 目录下 uvicorn main:app --port 8019，确认 health 是 21 篇 / 2673 块。",
        "把要问的 5 个问题写进记事本放旁边，避免现场想问题（Q1 第 6 作者、Q3 GPU、拒答题、三篇上下文长度、综述）。",
        "按 S2→S3→S5 顺序录屏幕素材，每个段落单独存一个文件，录错就重录这一段，不要剪。",
        "录 S4 的三个屏幕动作，注意让 diff 与 health 的数字变化出现在同一镜头里。",
        "按最终台词录音，一段一段录，每段留 1 秒静音方便切。",
        "剪辑：先对口播，再加字幕，最后加关键数字角标，导出 1080p。",
    ], 1):
        st.append(P("%d. %s" % (i, t)))

    st.append(P("六　包装规范", "h1"))
    st.append(table([
        ["项目", "规范"],
        ["角标", "左上角常驻一行小字：21 篇 · 2673 块 · 9 题 8 对，只在 S2、S5 出现"],
        ["高亮", "证据跳转镜头整体放大到 150%，命中框描红 2px，停留 ≥1.5 秒"],
        ["配色", "与文档一致：深海军蓝 #123F58、青 #1B7C8C、金 #A97B34"],
        ["音乐", "不放 BGM；如需要，垫 −28 dB 纯钢琴"],
        ["转场", "只用硬切与 6 帧淡入，不用花哨转场"],
    ], [24 * mm, 144 * mm]))

    st.append(P("七　导出前自查十一条", "h1"))
    checks = [
        "总时长 3:50–4:10，超出就砍 S3 的综述。",
        "前 10 秒说清「是什么 + 解决什么」。",
        "至少有 1 次拒答，且拒答画面停留 ≥2 秒。",
        "至少有 1 次页码跳转 + 高亮框。",
        "有跨文对比，且三篇分别给页码。",
        "AI 协同段 ≥50 秒，且出现真实 diff。",
        "出现的成绩口径是 9/9 有据、8/9 答对、0 崩溃，与文档一致。",
        "没有账号、余额、token、个人路径露出。",
        "字幕零错字，尤其「的 / 地 / 得」与专业术语大小写。",
        "导出 1080p、H.264、文件 ≤500 MB，文件名「SciTrace-演示视频-唐丽晴.mp4」。",
        "术语只有一个主打（Grounded AI）；AI Native 只出现一次；全片没有「多智能体 / 自主规划」说法。",
    ]
    rows = []
    for i in range(0, len(checks), 2):
        left = "%d. %s" % (i + 1, checks[i])
        right = "%d. %s" % (i + 2, checks[i + 1]) if i + 1 < len(checks) else ""
        rows.append([left, right])
    st.append(table(rows, [84 * mm, 84 * mm], head=False))

    st.append(Spacer(1, 6))
    st.append(KeepTogether([callout("配套素材位置",
                                    "本文件在 02-国赛交付\\02-演示视频\\；原始片放同目录 raw\\，分段放 cut\\，成片放本目录。",
                                    bg=LIGHT, bar=TEAL)]))

    doc.build(st)
    print("OK", OUT, "pages=%d size=%.2f MB" % (
        __import__("pymupdf").open(OUT).page_count, os.path.getsize(OUT) / 1048576.0))


if __name__ == "__main__":
    build()
