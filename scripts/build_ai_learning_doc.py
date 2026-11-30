# -*- coding: utf-8 -*-
"""生成《AI 学习手册·SciTrace》PDF：基于传智杯作品讲 AI 名词与落地。"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Table, TableStyle, Flowable, PageBreak,
                                NextPageTemplate)

BASE = r'D:\学习\传智杯'
OUT = os.path.join(BASE, '02-国赛交付', '03-答辩材料', 'AI学习手册-SciTrace.pdf')

pdfmetrics.registerFont(TTFont('MYH', r'C:\Windows\Fonts\msyh.ttc', subfontIndex=0))
pdfmetrics.registerFont(TTFont('MYHB', r'C:\Windows\Fonts\msyhbd.ttc', subfontIndex=0))

INK = HexColor('#0B1220')
PANEL = HexColor('#F2F5F9')
LINE = HexColor('#DFE6EF')
MUTED = HexColor('#6B7A90')
CYAN = HexColor('#06B6D4')
AMBER = HexColor('#F59E0B')
BLUE = HexColor('#3B82F6')
PURPLE = HexColor('#8B5CF6')
ROSE = HexColor('#F43F5E')
GREEN = HexColor('#10B981')

PW, PH = A4
LM = RM = 17 * mm
TM = 19 * mm
BM = 17 * mm
CW = PW - LM - RM

S = {}
S['h1'] = ParagraphStyle('h1', fontName='MYHB', fontSize=21, leading=28, textColor=INK, wordWrap='CJK')
S['h2'] = ParagraphStyle('h2', fontName='MYHB', fontSize=12.5, leading=18, textColor=INK, spaceBefore=6, spaceAfter=4, wordWrap='CJK')
S['body'] = ParagraphStyle('body', fontName='MYH', fontSize=9.6, leading=15.2, textColor=HexColor('#1F2937'), wordWrap='CJK', spaceAfter=4)
S['small'] = ParagraphStyle('small', fontName='MYH', fontSize=8.2, leading=12.6, textColor=MUTED, wordWrap='CJK')
S['cardt'] = ParagraphStyle('cardt', fontName='MYHB', fontSize=10.2, leading=14, textColor=INK, wordWrap='CJK')
S['cardb'] = ParagraphStyle('cardb', fontName='MYH', fontSize=8.6, leading=13.2, textColor=HexColor('#334155'), wordWrap='CJK')
S['cell'] = ParagraphStyle('cell', fontName='MYH', fontSize=8.4, leading=12.4, textColor=HexColor('#1F2937'), wordWrap='CJK')
S['cellh'] = ParagraphStyle('cellh', fontName='MYHB', fontSize=8.4, leading=12.4, textColor=colors.white, wordWrap='CJK')


def P(t, s='body'):
    return Paragraph(t, S[s])


class Section(Flowable):
    def __init__(self, num, title, sub, accent=CYAN):
        Flowable.__init__(self)
        self.num, self.title, self.sub, self.accent = num, title, sub, accent

    def wrap(self, aw, ah):
        self.width, self.h = aw, 27 * mm
        return aw, self.h

    def draw(self):
        c = self.canv
        c.setFillColor(self.accent)
        c.roundRect(0, self.h - 12 * mm, 3.2 * mm, 12 * mm, 1.6 * mm, stroke=0, fill=1)
        c.setFont('MYHB', 20)
        c.setFillColor(HexColor('#C7D2DE'))
        c.drawString(6 * mm, self.h - 10.4 * mm, self.num)
        c.setFont('MYHB', 18)
        c.setFillColor(INK)
        c.drawString(26 * mm, self.h - 10.6 * mm, self.title)
        c.setFont('MYH', 8.6)
        c.setFillColor(MUTED)
        c.drawString(26.2 * mm, self.h - 15.4 * mm, self.sub)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.8)
        c.line(0, self.h - 20.5 * mm, self.width, self.h - 20.5 * mm)


class Card(Flowable):
    def __init__(self, title, body, accent=CYAN, tag='', bg=PANEL):
        Flowable.__init__(self)
        self.title, self.body, self.accent, self.tag, self.bg = title, body, accent, tag, bg

    def wrap(self, aw, ah):
        self.width = aw
        inner = aw - 20 * mm
        t = '<font color="%s">%s</font>　%s' % (self.accent.hexval().replace('0x', '#'), self.tag, self.title) if self.tag else self.title
        self.tp = Paragraph(t, S['cardt'])
        self.bp = Paragraph(self.body, S['cardb'])
        _, th = self.tp.wrap(inner, ah)
        _, bh = self.bp.wrap(inner, ah)
        self.h = th + bh + 11 * mm
        return aw, self.h

    def draw(self):
        c = self.canv
        c.setFillColor(self.bg)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        c.roundRect(0, 0, self.width, self.h, 2.2 * mm, stroke=1, fill=1)
        c.setFillColor(self.accent)
        c.roundRect(0, 0, 2.4 * mm, self.h, 1.2 * mm, stroke=0, fill=1)
        self.tp.drawOn(c, 8 * mm, self.h - 5.4 * mm - self.tp.height)
        self.bp.drawOn(c, 8 * mm, 4.6 * mm)


class Flow(Flowable):
    """链路图：两行方块 + 箭头。"""
    def __init__(self, rows, boxh=17 * mm, gap=6 * mm):
        Flowable.__init__(self)
        self.rows, self.boxh, self.gap = rows, boxh, gap

    def wrap(self, aw, ah):
        self.width = aw
        self.h = len(self.rows) * self.boxh + (len(self.rows) - 1) * self.gap + 3 * mm
        return aw, self.h

    def draw(self):
        c = self.canv
        for r, row in enumerate(self.rows):
            n = len(row)
            bw = (self.width - (n - 1) * 5 * mm) / n
            y = self.h - (r + 1) * self.boxh - r * self.gap
            for i, (label, sub, col) in enumerate(row):
                x = i * (bw + 5 * mm)
                c.setFillColor(HexColor('#FFFFFF'))
                c.setStrokeColor(col)
                c.setLineWidth(1.1)
                c.roundRect(x, y, bw, self.boxh, 2 * mm, stroke=1, fill=1)
                c.setFillColor(col)
                c.roundRect(x, y, bw, 1.6 * mm, 0, stroke=0, fill=1)
                c.setFont('MYHB', 7.6)
                c.setFillColor(INK)
                c.drawCentredString(x + bw / 2, y + self.boxh - 8.4 * mm, label)
                c.setFont('MYH', 6.4)
                c.setFillColor(MUTED)
                c.drawCentredString(x + bw / 2, y + self.boxh - 12.2 * mm, sub)
                if i < n - 1:
                    c.setFont('MYHB', 9)
                    c.setFillColor(HexColor('#CBD5E1'))
                    c.drawCentredString(x + bw + 2.5 * mm, y + self.boxh / 2 - 1.6 * mm, '›')


def shade_table(data, widths, head=True):
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [
        ('FONTNAME', (0, 0), (-1, -1), 'MYH'),
        ('FONTSIZE', (0, 0), (-1, -1), 8.4),
        ('TEXTCOLOR', (0, 0), (-1, -1), HexColor('#1F2937')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('LINEBELOW', (0, 0), (-1, -1), 0.5, LINE),
        ('GRID', (0, 0), (-1, -1), 0.4, HexColor('#E2E8F0')),
    ]
    if head:
        st += [('BACKGROUND', (0, 0), (-1, 0), INK), ('FONTNAME', (0, 0), (-1, 0), 'MYHB'),
               ('TEXTCOLOR', (0, 0), (-1, 0), colors.white)]
    t.setStyle(TableStyle(st))
    return t


# ---------------- 版式 ----------------

def cover(c, doc):
    c.saveState()
    c.setFillColor(INK)
    c.rect(0, 0, PW, PH, fill=1, stroke=0)
    c.setFillColor(HexColor('#132033'))
    c.circle(PW - 30 * mm, PH - 40 * mm, 62 * mm, stroke=0, fill=1)
    c.setFillColor(HexColor('#0E1A2B'))
    c.circle(18 * mm, 40 * mm, 48 * mm, stroke=0, fill=1)
    c.setFillColor(CYAN)
    c.roundRect(LM, PH - 62 * mm, 26 * mm, 2.4 * mm, 1.2 * mm, stroke=0, fill=1)
    c.setFont('MYH', 9)
    c.setFillColor(HexColor('#7DD3E0'))
    c.drawString(LM, PH - 52 * mm, 'SCI TRACE  ·  AI LEARNING NOTE')
    c.setFont('MYHB', 34)
    c.setFillColor(colors.white)
    c.drawString(LM, PH - 84 * mm, 'AI 学习手册')
    c.setFont('MYHB', 13)
    c.setFillColor(HexColor('#93C5FD'))
    c.drawString(LM, PH - 96 * mm, '用我自己的作品，把 AI 的词一个个拆开')

    c.setFont('MYH', 9.4)
    c.setFillColor(HexColor('#94A3B8'))
    lines = [
        '第一部分  词从哪来：一台机器的四层，和一条“省钱 / 买准确”的主线',
        '第二部分  词在我项目里：从 PDF 进来到答案带坐标出去，逐段对号',
        '第三部分  从词到落地：大模型、Agent、多 Agent 到底是什么关系',
        '附　录  自测 12 题 · 答辩可能被问的 10 个问题',
    ]
    y = PH - 128 * mm
    for s in lines:
        c.setFillColor(AMBER)
        c.circle(LM + 1.2 * mm, y + 1.2 * mm, 0.9 * mm, stroke=0, fill=1)
        c.setFillColor(HexColor('#94A3B8'))
        c.setFont('MYH', 9.6)
        c.drawString(LM + 5 * mm, y, s)
        y -= 8.6 * mm

    c.setFont('MYH', 8.4)
    c.setFillColor(HexColor('#64748B'))
    c.drawString(LM, 42 * mm, '底稿取自 · 第九届传智杯 AI 大模型创新应用挑战赛省赛作品 SciTrace·文溯（B 组 一等奖）')
    c.drawString(LM, 36 * mm, '所有数字均为实测值，可直接在答辩中引用。 2026-11')
    c.setFillColor(HexColor('#1E293B'))
    c.roundRect(LM, 26 * mm, 64 * mm, 1.2 * mm, 0, stroke=0, fill=1)
    c.restoreState()


def body_page(c, doc):
    c.saveState()
    c.setFont('MYH', 7.4)
    c.setFillColor(HexColor('#9AA7B8'))
    c.drawString(LM, PH - 12 * mm, 'AI 学习手册 · SciTrace')
    c.drawRightString(PW - RM, PH - 12 * mm, '第九届传智杯 · 国赛准备')
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(LM, PH - 14 * mm, PW - RM, PH - 14 * mm)
    c.line(LM, 13 * mm, PW - RM, 13 * mm)
    c.setFont('MYH', 8)
    c.setFillColor(MUTED)
    c.drawRightString(PW - RM, 8.6 * mm, '第 %d 页' % doc.page)
    c.setFillColor(HexColor('#B6C2D1'))
    c.drawString(LM, 8.6 * mm, '数字来自 backend/ 代码与 docs/03-测试记录.md，不是估计')
    c.restoreState()


doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=LM, rightMargin=RM,
                      topMargin=TM, bottomMargin=BM,
                      title='AI 学习手册 · SciTrace', author='唐丽晴')
frame_cover = Frame(LM, BM, CW, PH - TM - BM, id='c', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
frame_body = Frame(LM, BM, CW, PH - TM - BM, id='b', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([
    PageTemplate(id='cover', frames=[frame_cover], onPage=cover),
    PageTemplate(id='body', frames=[frame_body], onPage=body_page),
])

story = [Spacer(1, 1), NextPageTemplate('body'), PageBreak()]

# ---------------- 导读 ----------------
story.append(Section('00', '先说清楚：为什么你记不住，以及这本怎么读', '不是记性差，是没有可挂载的钩子', AMBER))
story.append(P('你现在的学法，是按“词典顺序”在学：今天 RAG，明天 Agentic RAG，后天 Context Engineering。'
              '这个顺序永远追不上，因为每年都有人给同一台机器的同一个零件换一个新名字——'
              'few-shot 现在叫 in-context learning，知识库现在叫 RAG，检索加多轮现在叫 Agentic RAG，'
              '提示词工程现在叫 Context Engineering。'))
story.append(P('<b>记住 token 那次的关键，不是定义，是钱。</b>你听懂了 token，是因为那个视频讲的是电和账单，'
              '不是“token 是最小语义单元”。<b>钱会疼，定义不会疼。</b>这本手册全程用这一条：'
              '每一个 AI 设计选择，都是在“准确度”和“花多少钱”之间挪一格。'))
story.append(Spacer(1, 2 * mm))
story.append(Card('怎么读这本（三遍法）',
                  '第一遍只读第一部分的四层图，知道“机器有哪几段”，20 分钟。<br/>'
                  '第二遍读第二部分，把每段对到你的一个文件、一个数字——这时名词就有了落点，不会掉。<br/>'
                  '第三遍做附录 12 道自测，答不出的回头只查那一条。不要通读第二遍、第三遍连做。',
                  CYAN, '读法'))
story.append(Spacer(1, 4 * mm))
story.append(Card('一句话总纲',
                  '<font color="#B45309">省钱 / 买准确</font>　任何方案、任何新词，你先问它站哪一边：'
                  '是把钱省下来（更快更便宜，但可能漏、可能编），还是花钱买准确（更慢更贵，但更可靠）。<br/>'
                  '答不出这一句的词，先不用记——它还没落地。', AMBER, '总纲', HexColor('#FEF6E7')))

# ---------------- 第一部分 ----------------
story.append(PageBreak())
story.append(Section('01', '一台机器的四层', '所有大模型应用，都是这四层加参数', BLUE))
story.append(P('不管外面包装成聊天助手、知识库、科研 Agent、Copilot，拆开都只有这四段。'
              '看新词的时候，先问：“它改的是第几层？”'))
story.append(Spacer(1, 1.5 * mm))
story.append(Flow([
    [('① 底座', 'token · 窗口 · 温度 · 参数量', BLUE),
     ('② 输入', '切块 · 表格公式 · OCR', PURPLE),
     ('③ 取料', 'BM25 · 向量 · RRF · rerank', CYAN),
     ('④ 生成与约束', 'prompt · 溯源 · 拒答', AMBER)],
    [('⑤ 编排', '规划 · 工具调用 · 记忆', ROSE),
     ('⑥ 存储', '库 · 快照 · 索引', GREEN),
     ('⑦ 界面', '流式 · 点击跳原文', MUTED),
     ('⑧ 部署', 'Docker · 端口 · 密钥', INK)],
]))
story.append(Spacer(1, 2 * mm))
story.append(P('<b>四层是骨架，后四格是把它变成一个能交付的产品。</b>热词几乎全部落在前五格里；'
              '后三格没有新名词，但有真功夫——你的答辩分有一部分就在这三格。'))
story.append(Spacer(1, 3 * mm))
data = [[P('层', 'cellh'), P('这一层在干什么', 'cellh'), P('这一层贵在哪', 'cellh')],
        [P('① 底座', 'cell'), P('把文字变成可以计算的数字，并决定一次能看多少', 'cell'),
         P('模型越大、卡越贵、电价越高，同样一句话越贵', 'cell')],
        [P('② 输入', 'cell'), P('把 PDF 拆成机器能读的小块，公式表格不能拆坏', 'cell'),
         P('解析慢、切太碎丢上下文、切太大浪费窗口', 'cell')],
        [P('③ 取料', 'cell'), P('从几千块里挑出最相关的 8 块（top_k=8）', 'cell'),
         P('算相似度的算力；rerank 还要再花一次模型钱', 'cell')],
        [P('④ 生成', 'cell'), P('把 8 块塞进窗口，让模型照着说，并绑上出处', 'cell'),
         P('按 token 计费；上下文越长越贵越慢', 'cell')],
        [P('⑤ 编排', 'cell'), P('先判断要干什么，再决定用哪个工具、跑几步', 'cell'),
         P('每多一步就多一次调用；规划就是为了少跑几步', 'cell')]]
story.append(shade_table(data, [24 * mm, 74 * mm, 73 * mm]))

story.append(PageBreak())
story.append(Section('02', '16 个词，一张卡片一个', '每张只写四行：一句话 / 治什么病 / 贵在哪 / 我项目里在哪', PURPLE))
CARDS = [
    ('TOKEN', '计费单位，像电的度数', CYAN,
     '一句话：模型读写的不是“字”，是被切好的 token。<br/>'
     '治什么病：让“这次要花多少钱”可以算。<br/>'
     '贵在哪：模型越大、卡越贵、电价越高，同一句话越贵。<br/>'
     '我项目里：检索只取 top_k=8 块进上下文，就是为了少花 token。'),
    ('上下文窗口', '一次能装多少', CYAN,
     '一句话：模型一次能看见的总长度，超了就要砍或切。<br/>'
     '治什么病：长文塞不进去。<br/>'
     '贵在哪：窗口越大越贵、越慢，注意力还会变散。<br/>'
     '我项目里：541 页那本书一定装不进，所以必须切块——这就是切块存在的唯一理由。'),
    ('切块 CHUNKING', '820 字一块，重叠 160', PURPLE,
     '一句话：把长文切成带页码坐标的小块。<br/>'
     '治什么病：窗口装不下、按量计费。<br/>'
     '贵在哪：切太碎丢上下文，切太大浪费窗口。<br/>'
     '我项目里：chunk_size=820、overlap=160，21 篇 → 2673 块，每块都带 page + bbox。'),
    ('EMBEDDING', '文字变坐标', PURPLE,
     '一句话：把一段话压成一串数字，意思近的数字也近。<br/>'
     '治什么病：让“换个说法也能搜到”成为可能。<br/>'
     '贵在哪：一次性向量化 + 存索引（长期是省的）。<br/>'
     '我项目里：默认用本地 TF-IDF 稀疏向量，零依赖、不联网；配置 EMBEDDING_MODEL 后自动切外部接口。'),
    ('向量检索', '稠密语义那一路', CYAN,
     '一句话：按余弦相似度找“意思最像”的块。<br/>'
     '治什么病：用户的问法和原文用词不一样。<br/>'
     '贵在哪：算相似度的算力（块越多越贵）。<br/>'
     '我项目里：retrieval.py 的 dense 分支，整库矩阵一次建好反复查。'),
    ('BM25', '稀疏字面那一路', CYAN,
     '一句话：按词频和稀有度打分的经典算法，纯算数。<br/>'
     '治什么病：专有名词、编号、参数名这种“必须原样命中”的问法。<br/>'
     '贵在哪：几乎免费。<br/>'
     '我项目里：BM25(k1=1.5, b=0.75) 用 numpy 手写，不引第三方库。'),
    ('RRF 融合', '两路排名相加', CYAN,
     '一句话：两路分数不可比，就只看名次，把名次换算成分数相加。<br/>'
     '治什么病：一路说 0.85、一路说 12.3，没法直接比。<br/>'
     '贵在哪：零成本。<br/>'
     '我项目里：rrf_k=60，两路各取排名做 1/(60+rank) 累加。'),
    ('RERANK', '请贵模型复排几十条', AMBER,
     '一句话：初筛出来 16 条，再让模型一条条看相关性，只留 8 条。<br/>'
     '治什么病：初筛粗、会混进不相干的块。<br/>'
     '贵在哪：每条一次模型调用，所以只敢用在几十条上。<br/>'
     '我项目里：<b>暂未做</b>——这是国赛可以加、且能说清“为什么值得花这笔钱”的一项。'),
    ('RAG', '查了再说', AMBER,
     '一句话：先检索、把证据塞进上下文，再让模型回答。<br/>'
     '治什么病：模型不知道你的私有文献。<br/>'
     '贵在哪：检索算力 + 更长的上下文。<br/>'
     '我项目里：整条链路就是 RAG，只是每一段都换成了更便宜的本地实现。'),
    ('幻觉', '模型在偷偷省钱', AMBER,
     '一句话：不查资料直接编，比检索便宜，所以它默认会编。<br/>'
     '治什么病：可信度。<br/>'
     '贵在哪：编错的代价远大于检索的钱。<br/>'
     '我项目里：九题实测里，有 1 题它如实说“该篇未报告”，而不是凑一个数字。'),
    ('溯源 BBOX', '页 + 坐标，不只页码', GREEN,
     '一句话：每个结论都绑到原文那一页的那个框。<br/>'
     '治什么病：“你说的在哪，我怎么信”。<br/>'
     '贵在哪：解析时就要存坐标，存储和解析都变重。<br/>'
     '我项目里：每块带 page + bbox，前端点一下跳到原文那一行。'),
    ('拒答 GUARDRAIL', '没证据就说没有', GREEN,
     '一句话：检索不到证据时，明确回“文献中未提及”，不硬答。<br/>'
     '治什么病：硬编。<br/>'
     '贵在哪：会少答一部分问题，但错答比少答贵得多。<br/>'
     '我项目里：这条是设计选择，九题里按设计拒答的那几题就是它的证据。'),
    ('FUNCTION CALLING', '给模型装手', ROSE,
     '一句话：让模型能“叫”外部工具：检索、建图、翻译、画图。<br/>'
     '治什么病：只会说话、不会做事。<br/>'
     '贵在哪：每调一次工具都算你的钱和时间。<br/>'
     '我项目里：plan_task 里的 tools 列表（hybrid_retriever / citation_graph / academic_translator…）。'
     '<b>注意：这里是规则路由，不是模型自主调用</b>——答辩要主动说清，别被问穿。'),
    ('规划 PLANNING', '先想再动', ROSE,
     '一句话：先判断意图、再定检索范围、再选工具、最后定证据标准。<br/>'
     '治什么病：乱试，多跑几轮、多花钱。<br/>'
     '贵在哪：规划本身也要一次判断（我这里是规则，几乎免费）。<br/>'
     '我项目里：plan_task 四步——意图识别 → 检索范围 → 工具编排 → 证据锚定。'),
    ('记忆 MEMORY', '本子', ROSE,
     '一句话：把上次的结果存下来，下次不用重算。<br/>'
     '治什么病：每轮从零开始。<br/>'
     '贵在哪：存和读都要成本；免费实例重启还会丢。<br/>'
     '我项目里：data/library.db + data/seed/ 快照自愈——重启后自动恢复，这是“记忆”的工程版。'),
    ('温度 TEMPERATURE', '花钱买随机', BLUE,
     '一句话：调高，同样的问题每次答得不一样；调低，稳定可复现。<br/>'
     '治什么病：写作要发散，问答要稳定，两种需求冲突。<br/>'
     '贵在哪：高温度 = 不可复现 = 答辩现场可能翻车。<br/>'
     '我项目里：问答走低温求稳，写作/翻译可以放开——同一个模型两套参数。'),
]
for i, (tag, title, col, body) in enumerate(CARDS):
    story.append(Card(title, body, col, tag))
    story.append(Spacer(1, 2.4 * mm))

story.append(Card('MoE 与推理模型：前沿词也是钱',
                  'MoE（混合专家）：模型里有很多“专家”，每次只点亮一小部分，所以同样的参数量更省电——本质是省钱。<br/>'
                  '推理模型：先写一大段思考再回答，多烧几倍 token 换更准——本质是买准确。<br/>'
                  '两个词放一起看，你会发现连“最前沿”的新闻，也还是那条主线。', AMBER, '补充', HexColor('#FEF6E7')))

# ---------------- 第二部分 ----------------
story.append(PageBreak())
story.append(Section('03', '词在我项目里：一条链，八段', '从 PDF 进来，到答案带坐标出去', GREEN))
story.append(Flow([
    [('PDF 进来', '21 篇 / 39 份', PURPLE), ('解析', '标题树 · 参考文献 · bbox', PURPLE),
     ('切块', '820/160 → 2673 块', PURPLE), ('去重', '三信号 → 0.63', CYAN)],
    [('检索', 'BM25 + 向量 + RRF', CYAN), ('规划', 'plan_task 四步', ROSE),
     ('生成', 'DeepSeek + [P1]…[Pn]', AMBER), ('锚定/拒答', 'bbox 或“未提及”', GREEN)],
]))
story.append(Spacer(1, 4 * mm))
SEG = [
    ('① 解析', 'parsing.py', PURPLE,
     '进：PDF 字节。出：标题树（几级）、作者与机构、年份、参考文献条目、每段的 page + bbox。<br/>'
     '实测：v7 一级 7 个标题、三级 15 个、参考文献 40 条；v1 36 条；N19 56 条；八位作者三个机构全对。<br/>'
     '慢在哪：541 页那本 11.65–14.06 秒，39 份平均 5.94 秒、总计 231.6 秒。<br/>'
     '<b>对应第一部分的②输入层</b>：这一段没有大模型，全是规则和几何，但它决定了后面能不能溯源。'),
    ('② 切块', 'store.py / config.py', PURPLE,
     '进：解析后的段落。出：带 page、bbox、ord 的块。<br/>'
     '实测：21 篇 → 2673 块；chunk_size 820、overlap 160（重叠是为了不把一句话切断）。<br/>'
     '<b>对应②输入层</b>：为什么是 820 而不是 2000？窗口装得下更大，但检索会变糊、还更贵——这就是在挪那一格。'),
    ('③ 去重', 'dedup.py', CYAN,
     '进：两个 PDF 的正文特征。出：相似度 + 建议保留哪一版 + 差异清单。<br/>'
     '实测：v7 与 v1 综合 0.8490（SimHash 0.9062 + MinHash 0.6406 + 标题 1.0000 三信号），'
     '负样本最高 0.4091，阈值取 0.63，空隙 0.4399。<br/>'
     '为什么是 0.63：不是拍的，是拿正负样本夹出来的——负的最高也不能进，正的最低也不能漏。<br/>'
     '<b>对应③取料层的“判定”</b>：这里的花费几乎为零，纯计算，但换来“不看文件名也能认亲”。'),
    ('④ 检索', 'retrieval.py', CYAN,
     '进：问题字符串。出：8 块带分数的证据（含 sparse / dense 两路原始分）。<br/>'
     '实测参数：BM25 k1=1.5、b=0.75；TF-IDF 余弦；RRF rrf_k=60；top_k=8。<br/>'
     '<b>对应③取料层</b>：为什么两路？因为“BERT 和 Transformer 什么关系”要靠语义（向量），'
     '而“β₁ 设成多少”必须靠字面（BM25）。一路必漏，两路才互补，融合几乎不花钱。'),
    ('⑤ 规划', 'agent.py plan_task', ROSE,
     '进：问题 + 选中文献。出：意图、工具链、四步计划（前端可显示）。<br/>'
     '实测规则：compare/survey → multi_paper_reasoner；graph → citation_graph；'
     'translate → layout_parser + academic_translator；write → reference_grounder；viz → csv_interpreter + chart_renderer。<br/>'
     '<b>对应⑤编排层</b>：这一步省钱——先判断再动手，避免“拿翻译工具去答图谱问题”这种白花的钱。'),
    ('⑥ 生成', 'llm.py + agent.py', AMBER,
     '进：编号好的证据块 [P1]…[Pn]。出：一段带 [P1] 标记的回答。<br/>'
     '实测：默认 deepseek-chat；公网问答约 2–3 秒；证据块里写明“第 N 页（章节：…”让模型只能照着说。<br/>'
     '<b>对应④生成层</b>：把所有不确定都堵在提示词里——它没见过的，就没有资格说。'),
    ('⑦ 锚定与拒答', 'agent.py + main.py', GREEN,
     '进：模型的回答 + 引用列表。出：可点击的 page + bbox，或一句“文献中未提及”。<br/>'
     '实测：官方九题 9/9 有证据、8/9 完整答对并带页码、1/9（GPT-1 参数量）说明“该篇未报告”、0 崩溃。<br/>'
     '<b>对应④生成层的边界</b>：那 1 题不是失败，是设计成功——它证明系统宁可说“不知道”也不编。'),
    ('⑧ 图谱与综述', 'graph.py', GREEN,
     '进：全库或选中的文献。出：引用图 + PageRank 排名 + 自动综述 + Future Work 候选。<br/>'
     '实测：21 节点 67 边、时间倒错边 0、Transformer 被引最多；综述子集建图崩溃已修（空节点缺 kind 属性）。<br/>'
     '<b>对应③+④</b>：图谱是“便宜的全局视野”——不用把 21 篇全塞进窗口，也能看出谁是这个领域的基石。'),
]
for t, f, col, body in SEG:
    story.append(Card('%s　<font color="#94A3B8" size=8>%s</font>' % (t, f), body, col))
    story.append(Spacer(1, 2.4 * mm))

# ---------------- 第三部分 ----------------
story.append(PageBreak())
story.append(Section('04', '从词到落地：大模型、Agent、多 Agent', '一句话分清：会不会说话、有没有手、是不是一群人', ROSE))
story.append(Spacer(1, 1 * mm))
THREE = [[P('类型', 'cellh'), P('它是什么', 'cellh'), P('它的代价', 'cellh'), P('什么时候用', 'cellh')],
         [P('大模型<br/>LLM', 'cell'), P('会说话的函数：输入 token，输出 token。无状态、无手、无记忆。', 'cell'),
          P('按 token 付费；不知道你的文献；会编。', 'cell'),
          P('纯问答、纯写作、纯翻译——一次输入一次输出就够的事。', 'cell')],
         [P('Agent<br/>智能体', 'cell'), P('大模型 + 手（工具调用）+ 脑子（规划）+ 本子（记忆）+ 边界（约束）。', 'cell'),
          P('多轮 = 多次计费；规划错就全错；工具不稳定会连环失败。', 'cell'),
          P('任务要查资料、要动手、要分好几步——像“答一句要先去翻 21 篇论文”。', 'cell')],
         [P('多 Agent', 'cell'), P('把一件活拆给几个 Agent，各自有角色，互相传话。', 'cell'),
          P('通信成本、一致性成本、调试成本全部乘以人数。', 'cell'),
          P('任务能真并行、彼此不依赖；或需要不同视角互相审查。', 'cell')]]
story.append(shade_table(THREE, [22 * mm, 62 * mm, 44 * mm, 43 * mm]))
story.append(Spacer(1, 4 * mm))
story.append(P('<b>你的项目是单 Agent，而且是刻意选的单 Agent。</b>答辩如果被问“为什么不做多 Agent”，'
              '不要答“还没做”，要答：“我评估过：我的任务是一条线性的链——解析、检索、生成、锚定，'
              '没有可以真并行的分支；上多 Agent 只会把延迟和 token 成本乘以 N，收益不抵成本。'
              '我把省下来的钱花在了 bbox 溯源和拒答上。”这句话是加分项，不是减分项。'))
story.append(Spacer(1, 3 * mm))
MAP = [[P('Agent 的零件', 'cellh'), P('学术叫法', 'cellh'), P('在你项目里的具体实现', 'cellh')],
       [P('脑子', 'cell'), P('Planning / 任务规划', 'cell'), P('agent.py · plan_task()：意图识别 → 检索范围 → 工具编排 → 证据锚定', 'cell')],
       [P('手', 'cell'), P('Function Calling / 工具调用', 'cell'), P('tools 列表：hybrid_retriever、citation_graph、academic_translator、chart_renderer…（规则路由）', 'cell')],
       [P('本子', 'cell'), P('Memory / 记忆', 'cell'), P('data/library.db + data/seed/ 快照，重启自愈 21 篇', 'cell')],
       [P('边界', 'cell'), P('Guardrails / 安全约束', 'cell'), P('检索无证据即拒答；每条结论强制绑 page + bbox', 'cell')],
       [P('眼睛', 'cell'), P('多模态解析', 'cell'), P('parsing.py：双栏、扫描件、公式、表格、541 页长文', 'cell')]]
story.append(shade_table(MAP, [26 * mm, 50 * mm, 95 * mm]))
story.append(Spacer(1, 3 * mm))
story.append(P('<b>所以“落地”不是装个框架。</b>AutoGen、LangGraph 这些框架帮你把“脑子/手/本子/边界”拼起来，'
              '但你项目里这四件已经各自有实现，只是长得朴素。评委看的是这四件在不在、说明得清不清楚，'
              '而不是你用了哪个框架的名字。'))

# ---------------- 附录 ----------------
story.append(PageBreak())
story.append(Section('05', '附录 A · 自测 12 题', '答不出的，回去只查那一条，不要通读', MUTED))
QUIZ = [
    ('为什么必须切块，而不是把整本书塞进上下文？', '窗口装不下 + 按 token 计费；541 页那本一定超，所以切 820 字一块。'),
    ('为什么切块要留 160 字重叠？', '不留就会把一句话、一个公式从中间切断，检索到的块读不懂。'),
    ('为什么检索要两路（BM25 + 向量）？', '语义问题靠向量，编号和参数名必须靠字面；一路必漏。'),
    ('RRF 为什么不用分数直接加权？', '两路分数不在一个量纲上，比大小没意义，只能比名次。'),
    ('0.63 这个阈值是怎么来的？', '不是拍的：正样本 0.8490、负样本最高 0.4091，取中间，空隙 0.4399。'),
    ('为什么溯源要存 bbox，只存页码不行吗？', '页码只能说“在这页”，bbox 能指到“这一行”，评委才信。'),
    ('拒答算失败吗？', '不算，是设计成功：宁可说“未报告”，也不编一个数字。'),
    ('rerank 既然更准，为什么你没做？', '每条一次模型调用，钱要花在刀刃上；这是可加的项，不是缺陷。'),
    ('plan_task 是模型自己想出来的吗？', '不是，是规则路由（INTENT_RULES）；答辩必须主动说清。'),
    ('大模型和 Agent 最本质的差别是什么？', 'Agent 多了手（工具）、脑子（规划）、本子（记忆）、边界（约束）。'),
    ('你为什么不改成多 Agent？', '任务是线性链、没有可并行的分支，多 Agent 只会把成本和延迟乘以 N。'),
    ('如果只给你 10 块钱的 API 预算，你砍哪一块？', '砍 rerank 和写作辅助，保住解析、检索、溯源——它们是“不许你猜”的地基。'),
]
for i, (q, a) in enumerate(QUIZ, 1):
    story.append(Card(q, '<font color="#0E7490">答：</font>' + a, CYAN, '%02d' % i))
    story.append(Spacer(1, 2 * mm))

story.append(PageBreak())
story.append(Section('06', '附录 B · 答辩可能被问的 10 个问题', '答辩占决赛总分 30%，每题给一句骨架', ROSE))
QA = [
    ('一句话说清你的作品解决什么？', '21 篇真实文献、2673 块，每个回答都能点回原文那一页那一行；没有证据就拒答。'),
    ('凭什么是“不许你猜”？拿证据。', '九题实测：9/9 有证据、8/9 完整答对带页码、1/9 如实说“该篇未报告”、0 崩溃。'),
    ('你的技术栈和架构？', 'FastAPI + 本地混合检索（BM25 + TF-IDF + RRF）+ DeepSeek 生成 + 前端 bbox 跳转；Docker 部署，端口 7860。'),
    ('和市面上的文献工具差在哪？', '它们给摘要，我给坐标；它们会编，我宁可不答。'),
    ('阈值 0.63 怎么定的？', '正 0.8490 / 负 0.4091 夹出来的，中间取值，空隙 0.4399——不是调参调出来的感觉。'),
    ('为什么不用现成的向量库 / 框架？', '评审环境不一定联网；本地 TF-IDF 零依赖，冷启动即用，也更好讲清每一分钱花在哪。'),
    ('AI 辅助编程占多少？你怎么证明不是抄的？', 'GitHub 32 条细粒度 commit；每个模块都对应 docs 里的实测表（修前值 → 修后值）；Prompt 链另附。'),
    ('你的系统会编吗？怎么防？', '防不住的一定会编，所以设计成“先绑证据再说话”，检索不到就拒答。'),
    ('性能瓶颈在哪？', '解析最慢：541 页 11.65–14.06 秒，39 份平均 5.94 秒；检索是毫秒级，因为索引一次建好。'),
    ('国赛这版你打算改什么？', '补 rerank（说明为什么值得花这笔钱）、扩技术文档到 20–30 页、Prompt 审计记录、答辩现场本机 Demo。'),
]
for i, (q, a) in enumerate(QA, 1):
    story.append(Card(q, '<font color="#9F1239">骨架：</font>' + a, ROSE, 'Q%02d' % i))
    story.append(Spacer(1, 2 * mm))

story.append(Spacer(1, 3 * mm))
story.append(Card('最后一句',
                  '名词会一直出新，机器不会换骨。你现在缺的不是更多词，是把已有的词挂到自己的项目上——'
                  '挂上去的那些，才是你真会的；没挂上的，看过也只是见过。',
                  INK, '·', HexColor('#EEF2F7')))

doc.build(story)
print('OK', OUT)
import os as _os
print('size_kb', round(_os.path.getsize(OUT) / 1024, 1))
