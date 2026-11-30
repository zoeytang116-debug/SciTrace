# -*- coding: utf-8 -*-
"""SciTrace 国赛答辩材料（讲稿 + 现场走位 + 十问）构建脚本。正文三引号，内部引号用「」。"""
from __future__ import annotations

import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

BASE = r"D:\学习\传智杯"
OUT = os.path.join(BASE, "02-国赛交付", "03-答辩材料", "答辩材料-SciTrace-国赛版.pdf")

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
LM = RM = 19 * mm
TM = 20 * mm
BM = 17 * mm
CW = PW - LM - RM

S = {}
S["title"] = ParagraphStyle("title", fontName="MSYHBD", fontSize=20, leading=28,
                            textColor=PRIMARY, spaceAfter=6, wordWrap="CJK")
S["sub"] = ParagraphStyle("sub", fontName="MSYH", fontSize=10, leading=16,
                          textColor=MUTED, spaceAfter=16, wordWrap="CJK")
S["h2"] = ParagraphStyle("h2", fontName="MSYHBD", fontSize=13, leading=19,
                         textColor=PRIMARY, spaceBefore=14, spaceAfter=7, wordWrap="CJK")
S["h3"] = ParagraphStyle("h3", fontName="MSYHBD", fontSize=10.4, leading=15,
                         textColor=ACCENT, spaceBefore=9, spaceAfter=4, wordWrap="CJK")
S["body"] = ParagraphStyle("body", fontName="MSYH", fontSize=9.8, leading=16.4,
                           textColor=INK, alignment=TA_JUSTIFY, spaceAfter=5, wordWrap="CJK")
S["li"] = ParagraphStyle("li", parent=S["body"], leftIndent=13, bulletIndent=2, spaceAfter=3)
S["cap"] = ParagraphStyle("cap", fontName="MSYH", fontSize=8.1, leading=12,
                          textColor=MUTED, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8,
                          wordWrap="CJK")
S["cell"] = ParagraphStyle("cell", fontName="MSYH", fontSize=8.3, leading=12.4,
                           textColor=INK, wordWrap="CJK")
S["cellc"] = ParagraphStyle("cellc", parent=S["cell"], alignment=TA_CENTER)
S["head"] = ParagraphStyle("head", fontName="MSYHBD", fontSize=8.3, leading=12.4,
                           textColor=colors.white, wordWrap="CJK")
S["headc"] = ParagraphStyle("headc", parent=S["head"], alignment=TA_CENTER)


def P(t):
    return Paragraph(t, S["body"])


def li(t):
    return Paragraph(t, S["li"], bulletText="·")


def H2(t):
    return Paragraph(t, S["h2"])


def H3(t):
    return Paragraph(t, S["h3"])


def caption(t):
    return Paragraph(t, S["cap"])


def table(rows, widths, align=None, head_bg=PRIMARY, zebra=True):
    data = []
    for r_i, row in enumerate(rows):
        line = []
        for c_i, cell in enumerate(row):
            if r_i == 0:
                st = "headc" if (align and align[c_i] == "c") else "head"
            else:
                st = "cellc" if (align and align[c_i] == "c") else "cell"
            line.append(Paragraph(cell, S[st]))
        data.append(line)
    tb = Table(data, colWidths=widths, repeatRows=1)
    cmds = [("BACKGROUND", (0, 0), (-1, 0), head_bg),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
            ("TOPPADDING", (0, 0), (-1, -1), 3.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if zebra:
        for i in range(1, len(rows)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    tb.setStyle(TableStyle(cmds))
    return tb


def box(title, body, bg=OKBG, bar=OKC):
    inner = [Paragraph(f"<b>{title}</b>", ParagraphStyle(
        "bt", fontName="MSYHBD", fontSize=9.4, leading=14, textColor=bar, wordWrap="CJK")),
        Spacer(1, 3), Paragraph(body, ParagraphStyle(
            "bb", fontName="MSYH", fontSize=9.2, leading=15.4, textColor=INK,
            alignment=TA_JUSTIFY, wordWrap="CJK"))]
    tb = Table([[inner]], colWidths=[CW])
    tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg),
                            ("LINEBEFORE", (0, 0), (0, -1), 2.6, bar),
                            ("LEFTPADDING", (0, 0), (-1, -1), 9),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                            ("TOPPADDING", (0, 0), (-1, -1), 7),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return tb


def on_page(canv, doc):
    canv.saveState()
    canv.setFont("MSYH", 8)
    canv.setFillColor(MUTED)
    canv.drawString(LM, PH - 13 * mm, "SciTrace·文溯　国赛答辩材料")
    canv.drawRightString(PW - RM, PH - 13 * mm, "2026-11-30")
    canv.setStrokeColor(BORDER)
    canv.setLineWidth(0.4)
    canv.line(LM, PH - 15 * mm, PW - RM, PH - 15 * mm)
    canv.line(LM, BM - 4 * mm, PW - RM, BM - 4 * mm)
    canv.drawCentredString(PW / 2, BM - 9 * mm, f"{doc.page}")
    canv.restoreState()


story = []

# ---------------- 封面区 ----------------
story.append(Paragraph("SciTrace·文溯　国赛答辩材料", S["title"]))
story.append(Paragraph(
    "五段陈述讲稿（约 5 分钟）· 现场 Demo 八步走位 · 十个高频问题与应答 · 三条红线 · 数字速记卡",
    S["sub"]))
story.append(table([
    ["项目", "内容"],
    ["参赛信息", "第十八届传智杯 · B 组个人赛 · 山西科技学院 · 唐丽晴（计算机 2404）"],
    ["省赛成绩", "一等奖 · 91 分 · B 组山西省第 1 · 晋级国赛"],
    ["线上作品", "https://zoey11677-scitrace.ms.show（魔搭创空间，免费 CPU）"],
    ["代码仓库", "https://github.com/zoeytang116-debug/SciTrace（41 条细粒度 commit）"],
    ["材料现状", "技术文档 28 页 · 演示视频 4 分钟（分镜已定稿）· 答辩本册 4 页"],
], [26 * mm, CW - 26 * mm], align=["c", "l"]))
story.append(Spacer(1, 8))

# ---------------- 一、陈述讲稿 ----------------
story.append(H2("一、陈述讲稿（约 5 分钟，可直接照读）"))
story.append(P("""下面每一段前面标了时间码和动作提示。括号里的字是给自己看的，不念出来。语速按每分钟 220 字控制，念完约 4 分 50 秒，留 10 秒缓冲。"""))

story.append(H3("① 0:00–0:30　开场：把问题说清楚"))
story.append(P("""各位评委老师好，我的作品叫 SciTrace，中文名文溯。一句话说它是干什么的：<b>一个不许你猜的科研助手</b>。
大模型读论文，最要命的不是答得不准，而是<b>答错了使用者看不出来</b>。科研场景里，一条编造的参考文献就足以毁掉一整段综述的可信度，而现在所有工具都把「这条到底可不可信」的判断成本，原封不动地推给了人。
我做的是把这个判断成本，从人转成机器必须承担的硬约束。"""))

story.append(H3("② 0:30–1:30　三条断言：把「可信」变成可检验的"))
story.append(P("""我把「可信」拆成三条能当场检验的断言，答辩过程中各位可以随时打断我验证。"""))
story.append(li("""<b>第一条，不看文件名也能认出同源版本。</b>同一篇论文的 v1 和 v7 上传进来，系统给出 0.8490 的相似度并建议保留库内版本；不同论文的负样本最高只有 0.4091。阈值 0.63 不是拍的，是被这两个数夹出来的。"""))
story.append(li("""<b>第二条，每个结论能定位到那一页那一行。</b>不是只给页码，是给到原文矩形坐标，点一下就跳页并高亮。"""))
story.append(li("""<b>第三条，零虚构参考文献。</b>库外条目一律不进答案；模型编出来的会被白名单过滤掉，并在界面上显示「已拒绝 N 条」。"""))

story.append(H3("③ 1:30–3:10　三个机制：这些断言为什么成立"))
story.append(P("""很多同类作品靠提示词写「不要编造」。我不靠这个。"""))
story.append(P("""<b>机制一，坐标锚定在结构层，不在措辞层。</b>检索回来的 8 条证据在进入模型之前就编好了号，每条绑定页码和坐标；模型能引用的只有这 8 个编号，它的输入里根本不存在第二个页码可选。所以它想编也没有素材——这是结构上做不到，不是提示上别这么做。"""))
story.append(P("""<b>机制二，裁决与表达分离。</b>事实由本地代码裁决，语言由模型表达。参考文献列表来自解析出的原始条目，模型只负责组织句子。"""))
story.append(P("""<b>机制三，拒答是四条明确路径，不是一个模糊态度。</b>检索无命中、证据与问题不匹配、扩词后仍无英文实词、模型输出校验失败，四条都会落到同一句「文献中未提及」，并且同时把候选片段和已尝试的查询词列给用户——让用户自己判断是文献确实没说，还是我们没找到。"""))

story.append(H3("④ 3:10–4:20　一组真实数字，包括一个没答对的"))
story.append(P("""目前库里 21 篇真实文献、2673 块证据，全部来自官方 39 份测试数据。"""))
story.append(P("""官方九题（五道命题书问句加四道自建对比题），实测<b>9 题有证据、8 题答对、0 次崩溃</b>，单题响应 1 到 4 秒。唯一没答对的是「GPT-1 的总参数量是多少」——GPT-1 原文确实没有报告这个数，我们照实回答「文献中未报告」。这一条我是故意留下的，因为它恰好证明第三条断言：它宁愿说不知道。"""))
story.append(P("""工程侧的数字也一并报：541 页 PDF 解析 11.65 到 14.06 秒；39 份逐份指标在开源的 parse_metrics.tsv 里，任何一位老师可以复算。"""))

story.append(H3("⑤ 4:20–4:50　边界与收尾"))
story.append(P("""边界我自己先说清，免得后面被问住：稠密检索用的是 TF-IDF 余弦，不是神经网络 embedding；融合后没有学习型精排；库规模是 21 篇，不是全领域。
不做这三件事的理由很实在——免费 CPU 只有 2 核 8G，把镜像从 300 兆做到 1.5 个 G，冷启动会直接超时。
我的判断是：与其做一个什么都能聊、但你不确定哪句是真的工具，不如做一个范围很小、但每句话都能点回原文的工具。谢谢各位老师。"""))

# ---------------- 二、Demo 走位 ----------------
story.append(H2("二、现场 Demo 八步走位（线上答辩按此顺序点）"))
story.append(P("""原则：先说一句要证明什么，再做动作，再报数字。每一步都不要超过 30 秒，任何一步卡住就跳过，不要在现场排查。"""))
story.append(table([
    ["步", "动作", "一句话台词", "预期结果", "时长"],
    ["0", "提前打开首页，确认右上角 21 篇 / 2673 块", "（不念，预检）", "页面正常、无报错", "—"],
    ["1", "停在首页，指库规模数字", "21 篇真实文献、2673 块证据，全部来自官方数据", "数字与文档一致", "20s"],
    ["2", "选 Attention 那篇，问「base 模型用了多少块什么 GPU」", "问一个数字型问题，看它能不能给出处", "8 块 P100，第 7 页，约 100k 步", "30s"],
    ["3", "点答案里的页码锚点", "点页码，它会跳到原文并框出这一句", "PDF 跳页 + 矩形高亮", "15s"],
    ["4", "改问「第 6 位作者是谁，属于哪个机构」", "作者机构这种结构化信息也能定位", "Aidan N. Gomez / University of Toronto，第 1 页", "25s"],
    ["5", "问「Transformer 的总参数量是多少」", "现在问一个它答不出来的", "答「文献中未提及」，并列出只有层数与维度", "25s"],
    ["6", "一次选 GPT-1、GPT-2、GPT-3，问上下文长度", "三篇一起问，看它分篇给证据", "512 / 1024 / 2048，各自带页码", "30s"],
    ["7", "上传 v1 版本 PDF，触发去重", "同一篇的旧版本传进来会怎样", "相似度 0.8490，建议保留库内，版本对比 40→36 条参考文献", "40s"],
    ["8", "打开引用图谱", "库里 21 篇谁引了谁，时间方向零倒错", "21 个节点，Transformer 被引最多", "20s"],
], [10 * mm, 52 * mm, 52 * mm, 52 * mm, 12 * mm], align=["c", "l", "l", "l", "c"]))
story.append(caption("表 2-1　现场走位。第 5 步是全场最重要的一步：主动演示一次拒答"))
story.append(box("走位三条纪律",
                 """① <b>不要现场导入新 PDF</b>。公网带宽下不完 2 MB 级文件，会撞网关 120 秒超时（实测过），只演示库内已有文献与本地已有的 v1 文件。
② 第 2 步与第 5 步不要连着做，中间插第 4 步，避免连续两次心智负担重的阅读。
③ 每一步说完台词再动手，让评委的注意力跟着你的手走。""", bg=WARNBG, bar=WARN))

# ---------------- 三、十问 ----------------
story.append(H2("三、十个高频问题与应答"))
story.append(P("""每题给 30 秒版本（正面回答）和一句追问兜底。原则：不辩解、不吹大、把边界当成设计选择说。"""))

QA = [
    ("Q1　你和普通的 RAG 有什么不一样？",
     """普通 RAG 把检索到的段落丢给模型自由发挥，出处在生成完之后再补，补不上也没人知道。我做的是把证据先编号、绑定坐标，模型只能引用这 8 个编号；生成完再用正则校验它引的编号是否真实存在、是否在候选里，不在就降级或拒答。<b>差别在于出处是前置约束，不是后置补充。</b>""",
     "追问「那不还是 RAG」——是，架构上就是 RAG，我的贡献在约束层：编号闭环、白名单过滤、四条拒答路径。"),
    ("Q2　为什么不用向量数据库或 embedding？是不是做不了？",
     """做得了，但不划算。免费 CPU 2 核 8G，引入 sentence-transformers 会把镜像从约 300 兆推到 1.5 个 G 以上，冷启动和免费额度都吃不住。我选了 TF-IDF 余弦加 BM25 双路加 RRF，代价是同义改写召回弱，我在文档 6.2 节把这条写成了明确短板，没有藏。""",
     "追问「评审环境联网就能用 API」——能，代码里留了 EMBEDDING_MODEL 开关，配上就走向量接口，这一层是可替换的。"),
    ("Q3　你怎么保证它不幻觉？",
     """三件事：一，模型输入里只有 8 条已编号证据，没有全文，它编不出页码；二，输出必须带 [Pn]，正则抽出来逐个和候选比对，对不上就判不 grounded；三，参考文献来自解析出的原始条目白名单，编的会被剔除并显示拒绝条数。""",
     "追问「模型硬编一个不存在的 P9 呢」——校验会失败，走拒答路径，不会把答案放出去。"),
    ("Q4　拒答这么多，用户会不会觉得没用？",
     """九题里只有 1 题答不出，就是 GPT-1 参数量，而原文确实没写。拒答不是终点：它会把候选片段和已尝试的查询词一起列出来，用户能判断是文献没说还是我没找到，然后换问法。""",
     "追问「那不就是失败」——是设计内的失败，比编一个 117M 出来好。"),
    ("Q5　只有 21 篇文献，能说明什么？",
     """说明的是<b>可定位能力</b>，不是覆盖能力。21 篇是从官方 39 份数据里按技术主线挑的，覆盖 Transformer、BERT、GPT 三代、LayerNorm、LoRA、QLoRA、LLaMA 三代、Qwen、DeepSeek、Mistral、Scaling Laws、CoT、InstructGPT、DPO、GPT-4。39 份的逐份解析指标我也全部跑完开源了，231.6 秒总计。""",
     "追问「库变大能撑住吗」——检索是内存索引，21 篇 2673 块毫秒级；上千篇要换向量库，这是后续工作，我在文档里写了。"),
    ("Q6　这九题是不是你自己挑的容易的？",
     """五道来自命题书官方问句，四道是我按「比较、数值、结构化」三类自己加的，加的时候专门挑容易翻车的：第 6 作者机构、GPT-2 的 LayerNorm 位置、三家上下文长度、GPT-1 参数量。最后一道我到现在也没答对，就写在文档里。""",
     "追问「能现场出一题吗」——可以，但只限库内 21 篇，并且我会先说明它可能拒答。"),
    ("Q7　中文问英文论文，检索怎么做？",
     """这是我最真实的一次翻车。中文「优化器」在英文原文里是 optimizer，BM25 和词级 TF-IDF 在中文词上打分全零，检索只能被问句里偶然出现的英文标题带偏，于是答「文献中未提及」，而原文 5.3 节明明写着 Adam。修法是加 35 条中英术语表，原查询和扩展查询各召回一次，按名次二次融合；顺手还修了一个零分片段被当成命中的 bug。""",
     "追问「术语表覆盖得完吗」——覆盖不完，所以它是兜底不是方案；正解是 embedding 混合检索，卡在算力。"),
    ("Q8　免费算力扛得住评审访问吗？",
     """实测单题 1 到 4 秒，容器 2 核 8G。风险我认：免费实例实测约 6 天会被回收，所以我做了两件事——每天一次保活访问，和 seed 快照自愈（库文件随镜像走，容器重建后自动恢复 21 篇 2673 块，我亲自删库重启验证过）。""",
     "追问「评审那几天正好被回收呢」——保活脚本按天跑；真挂了 seed 自愈会在下次部署后一分钟内恢复。"),
    ("Q9　代码是 AI 写的吧？怎么证明是你做的？",
     """编码大量借助 AI，这点我不瞒。但需求、验收标准、缺陷判定是我定的：每一轮 AI 交回来的东西，我都读 diff、查库内数据、真起服务跑接口，对不上就打回。举一个例子：AI 报「九题 8/9、M3 已答对」，我自己复跑发现是它截断了输出误判，实际也答对但结论来源不对，这一类我都记在文档的踩坑表里。仓库 41 条细粒度 commit，每条写清改了什么、怎么验证的。""",
     "追问「那你到底做了什么」——判断哪条路能走通、哪条是假象，以及所有验收数字的复核。"),
    ("Q10　后面打算怎么做？会不会做成产品？",
     """近期只做三件：把 embedding 混合检索补上（要付费算力）、把引文格式校验做到期刊投稿级、把库从 21 篇扩到可插拔的多库。多租户、定时抓取这些本期明确不做，文档里写在「不做清单」里。""",
     "追问「 commercialization 」——先证明它在小范围里真的可信，再谈规模。"),
]

for q, a, follow in QA:
    story.append(KeepTogether([
        H3(q),
        P(a),
        Paragraph(f"<b>追问兜底：</b>{follow}", ParagraphStyle(
            "fu", fontName="MSYH", fontSize=8.9, leading=14.6, textColor=MUTED,
            leftIndent=8, wordWrap="CJK")),
    ]))

# ---------------- 四、三条红线 ----------------
story.append(H2("四、三条不能说的话"))
story.append(table([
    ["不要说", "为什么", "改说"],
    ["「我们零幻觉」", "任何基于 LLM 的表达都可能出错，评委一追就破", "「虚构参考文献为零，措辞层可能出错但出处可核」"],
    ["「支持全部 39 份数据」", "线上库是 21 篇，说 39 就是当场可证伪", "「39 份全部跑过解析指标，线上库选 21 篇」"],
    ["「参数量 117M，和 GPT-1 一致」", "GPT-1 原文没写，这是外部推断，违反自己的第一条断言", "「原文未报告，系统照实回答未提及」"],
], [40 * mm, 62 * mm, CW - 102 * mm], align=["l", "l", "l"]))
story.append(caption("表 4-1　三句话都会在追问环节被拆穿，宁可不说"))

# ---------------- 五、数字卡 ----------------
story.append(H2("五、数字速记卡（上台前扫一眼）"))
story.append(table([
    ["项", "值", "项", "值"],
    ["文献 / 证据块", "21 篇 / 2673 块", "切块参数", "820 / 重叠 160"],
    ["九题结果", "9 有据 / 8 答对 / 0 崩溃", "单题耗时", "1–4 秒"],
    ["检索", "BM25 + TF-IDF → RRF(60) → Top8", "去重阈值", "0.63（0.4091 / 0.8490 夹定）"],
    ["解析性能", "541 页 11.65–14.06 s", "39 份总耗时", "231.6 s，平均 5.94 s"],
    ["图谱", "21 节点，时间倒错 0", "后端规模", "11 模块 / 4058 行"],
    ["部署", "Docker · 7860 · 2vCPU/8G", "代码提交", "41 条"],
    ["术语表", "35 条中英映射", "技术文档", "28 页"],
], [30 * mm, 55 * mm, 30 * mm, CW - 115 * mm], align=["l", "l", "l", "l"]))

story.append(Spacer(1, 6))
story.append(box("最后一句",
                 """被问到不会的，就说「这个我没做，理由是这样」。这个项目全部的说服力都建立在「它不肯编」上——答辩时也一样。""",
                 bg=LIGHT, bar=GOLD))

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=LM, rightMargin=RM,
                      topMargin=TM, bottomMargin=BM,
                      title="SciTrace 国赛答辩材料", author="唐丽晴")
frame = Frame(LM, BM, CW, PH - TM - BM, id="f", leftPadding=0, rightPadding=0,
              topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])
doc.build(story)
print("OK", OUT, "size_kb", round(os.path.getsize(OUT) / 1024, 1))
