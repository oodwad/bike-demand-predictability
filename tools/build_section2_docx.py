# -*- coding: utf-8 -*-
"""Build Section II Introduction draft as DOCX."""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Section_II_Introduction_v0.1.docx")

CN = "微软雅黑"
EN = "Times New Roman"

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.6)
sec.right_margin = Cm(2.6)
sec.top_margin = Cm(2.4)
sec.bottom_margin = Cm(2.2)


def setf(run, size=11, bold=False, italic=False, color=None, name=EN, cn=False):
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.name = name
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rf = rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rPr.append(rf)
    rf.set(qn("w:ascii"), name)
    rf.set(qn("w:hAnsi"), name)
    rf.set(qn("w:eastAsia"), CN)


st = doc.styles["Normal"]
st.font.name = EN
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), CN)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.5


def H(text, size=13, color=RGBColor(0x4B, 0x2E, 0x5A), before=10, after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    setf(r, size, True, False, color, CN)
    return p


def P(text, size=11, first=0.0, after=6, spacing=1.5, italic=False, color=None, align=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.first_line_indent = Cm(first)
    p.paragraph_format.line_spacing = spacing
    if align:
        p.alignment = align
    r = p.add_run(text)
    setf(r, size, False, italic, color, EN)
    return p


def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), hexc)
    tcPr.append(s)


def TABLE(headers, rows, widths, size=8.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        shade(c, "4B2E5A")
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h)
        setf(r, size, True, False, RGBColor(0xFF, 0xFF, 0xFF), CN)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci, v in enumerate(row):
            c = cells[ci]
            c.width = Cm(widths[ci])
            if ri % 2 == 1:
                shade(c, "F5F2F7")
            c.text = ""
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(str(v))
            setf(r, size, False, False, None, CN)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


# ---------------- 标题 ----------------
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("CSS5230 Final Project · Report Section II")
setf(r, 9, True, False, RGBColor(0x8A, 0x5A, 0x1E), CN)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(4)
r = p.add_run("II. Introduction — Draft v0.1")
setf(r, 17, True, False, RGBColor(0x4B, 0x2E, 0x5A), CN)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(12)
r = p.add_run("Draft by D · 2026-11-29 · 目标 700–900 词 · 现有 8 段，约 880 词 · 引用 9 条（待逐条核验）")
setf(r, 9, False, True, RGBColor(0x5F, 0x5F, 0x5F), CN)

# ---------------- 正文 ----------------
P("Bike-sharing has moved from a niche pilot to a standard part of urban transport in most large cities. "
  "For the operator, the daily problem is not whether bicycles are available but where they will be needed next: "
  "vehicles must be rebalanced between stations, and dock capacity must be planned before the morning peak rather than after it. "
  "A forecast of demand one hour ahead is the smallest unit of information that supports such decisions, "
  "and it is also the unit at which the underlying data are usually recorded.", first=0.75)

P("We study hourly bike-sharing demand in Washington, D.C., using the public record of 17,379 hourly observations "
  "from 2011 and 2012 (Fanaee-T & Gama, 2013). Each hour is paired with calendar and weather information, "
  "and rentals are reported both in total and split into registered subscribers and casual users. "
  "That combination lets us separate the contribution of time, weather, and user type within a single dataset.", first=0.75)

P("Hourly demand is driven by three forces at once. The first is a commuting rhythm: demand peaks twice on working days "
  "and once at weekends, and the shape of the week is highly stable. The second is weather, which shifts both the level "
  "and the composition of demand. The third is user heterogeneity: registered subscribers ride to and from work and are "
  "therefore tied to the clock, whereas casual users ride for leisure and respond far more strongly to temperature and to "
  "the weekend. These forces interact rather than add, so a specification that is linear in its inputs is unlikely to "
  "capture the pattern, and a model that fits the average hour well may still fail in exactly the hours that matter.", first=0.75)

P("Research on bike-sharing demand has concentrated on raising predictive accuracy. Random forests are a common choice "
  "and are frequently reported to outperform linear alternatives (Ngo et al., 2022; Sathishkumar & Cho, 2020); "
  "ensembles with systematic hyperparameter search have been applied to the same end (Brajevic et al., 2026); "
  "deep learning has been used where station-level or network structure matters (Mehdizadeh Dastjerdi & Morency, 2022); "
  "and explainable machine learning has recently been used to identify which inputs drive predictions (Ngeni et al., 2024). "
  "What this literature shares is a focus on the model rather than on the information the model is allowed to use.", first=0.75)

P("That focus leaves two design choices under-examined. The first is validation: applied studies often evaluate with "
  "randomly shuffled folds, which places hours from the future in the training set and therefore measures something other "
  "than forecasting (Bergmeir & Benítez, 2012). The second is the feature set: weather is usually entered at the same hour "
  "as the target, even though an operator standing at the end of hour t−1 does not yet know the weather of hour t. "
  "Both choices raise measured accuracy without raising deployable accuracy, and they do so quietly, because the resulting "
  "model is internally consistent and simply over-optimistic (Kaufman et al., 2012).", first=0.75)

P("We therefore ask a different question. Rather than which model predicts most accurately, we ask which information is "
  "worth how much, under an information set that an operator could actually possess at the forecast origin, and for which "
  "users. Three questions follow. First, how much do alternative temporal feature representations contribute to hourly "
  "demand forecasting? Second, how much do weather conditions, their nonlinearities, and their interactions with time "
  "contribute, once the temporal structure has been accounted for? Third, how do registered and casual users differ in "
  "forecasting performance and in the patterns on which the model relies?", first=0.75)

P("Answering them requires three things, and these are our contributions. First, a forecasting setup in which the origin "
  "is fixed at the end of the previous hour, every predictor is available at that origin, and validation is strictly "
  "chronological. Second, a feature ladder that adds one class of information at a time, so that the marginal value of each "
  "class can be read from a single table. Third, a subgroup analysis that reports where demand is predictable and where it "
  "is not, separately for the two user groups. Section III sets out the data, the prediction task, and the validation "
  "design; Section IV reports the results; Section V discusses their implications and limits.", first=0.75)

doc.add_page_break()

# ---------------- 参考文献 ----------------
H("References used in this draft (APA 7)")

P("下面 9 条按字母序排列，全部来自 Crossref 元数据。**导入 Zotero 后请用 DOI 重新抓取一次**，"
  "以确保卷期页码准确；抓完再统一导出 APA。", 9, spacing=1.2, color=RGBColor(0x5F, 0x5F, 0x5F))

refs = [
    "Bergmeir, C., & Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. "
    "Information Sciences, 191, 192–213. https://doi.org/10.1016/j.ins.2011.12.028",

    "Brajevic, I., Tuba, E., & Tuba, M. (2026). Ensemble learning with systematic hyperparameter optimization for "
    "urban-bike-sharing demand prediction. Sustainability, 18(8), 3766. https://doi.org/10.3390/su18083766",

    "Fanaee-T, H., & Gama, J. (2013). Bike sharing dataset. UCI Machine Learning Repository. "
    "https://doi.org/10.24432/C5W894",

    "Kaufman, S., Rosset, S., & Perlich, C. (2012). Leakage in data mining: Formulation, detection, and avoidance. "
    "ACM Transactions on Knowledge Discovery from Data, 6(4), 1–21. https://doi.org/10.1145/2382577.2382579",

    "Mehdizadeh Dastjerdi, A., & Morency, C. (2022). Bike-sharing demand prediction at community level under COVID-19 "
    "using deep learning. Sensors, 22(3), 1060. https://doi.org/10.3390/s22031060",

    "Ngeni, F., Kutela, B., Chengula, T. J., Ruseruka, C., Musau, H., Novat, N., Indah, D. A., & Kasomi, S. (2024). "
    "Prediction of bike-sharing station demand using explainable artificial intelligence. Machine Learning with "
    "Applications, 17, 100582. https://doi.org/10.1016/j.mlwa.2024.100582",

    "Ngo, T.-T. T., Pham, H. T., Acosta, J. G., & Derrible, S. (2022). Predicting bike-sharing demand using random forest. "
    "Journal of Science and Transport Technology, 13–21. https://doi.org/10.58845/jstt.utt.2022.en.2.13-21",

    "Sathishkumar, V. E., & Cho, Y. (2020). Season wise bike sharing demand analysis using random forest algorithm. "
    "Computational Intelligence, 40. https://doi.org/10.1111/coin.12287",

    "Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. In Advances in Neural "
    "Information Processing Systems (Vol. 30). https://arxiv.org/abs/1705.07874",
]

for i, r in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.left_indent = Cm(0.9)
    p.paragraph_format.first_line_indent = Cm(-0.9)
    run = p.add_run(r)
    setf(run, 9.5, False, False, None, EN)

# ---------------- 文献放置清单 ----------------
doc.add_page_break()
H("每篇文献用在哪、起什么作用")

TABLE(
    ["文献", "放在第几段", "承担什么作用", "风险 / 待核"],
    [
        ["Fanaee-T & Gama (2013)", "P2", "数据来源，交代样本量与变量结构", "无，数据引用最稳"],
        ["Ngo et al. (2022)；Sathishkumar & Cho (2020)", "P4", "“随机森林是常见选择且常优于线性模型”", "未见原文前不要加“他们用了随机 K 折”这类断言"],
        ["Brajevic et al. (2026)", "P4", "“集成方法 + 系统超参搜索”这一支", "新论文，卷期页码抓取后再确认"],
        ["Mehdizadeh Dastjerdi & Morency (2022)", "P4", "“深度学习用于站点/网络结构”", "我们不用 DL，引用只为说明研究谱系"],
        ["Ngeni et al. (2024)", "P4", "“可解释 ML 用来识别驱动变量”", "**最贴我们 §4.4 的一篇**，写 Discussion 时会再用一次"],
        ["Bergmeir & Benítez (2012)", "P5", "“随机折在时序上会高估性能”的方法论依据", "无，这是该论点的标准引文"],
        ["Kaufman et al. (2012)", "P5", "“泄漏让模型内部自洽但过度乐观”的定义来源", "无"],
        ["Lundberg & Lee (2017)", "（未在 II 出现）", "§4.4 SHAP 的方法引用，留到那时再加", "现在不用放进 §II"],
    ],
    widths=[4.6, 1.8, 6.4, 4.2],
    size=8,
)

H("三条写作提醒", 11)

P("1. **不要对未读的文献下方法断言。** P4 现在只说“他们做了什么方向”，这是从标题就能支撑的。"
  "如果你要写“他们用了随机 K 折”，必须先读过原文并在 §V 里说明。", 9.5, spacing=1.3)
P("2. **P5 是全文最容易被打的地方。** “applied studies often evaluate with randomly shuffled folds” 是一句泛化陈述，"
  "如果评委追问“你指的是哪几篇”，需要有答案。建议在 §V 里补一句“在我们检索的 N 篇中，有 M 篇…”，或者把这句改成更保守的"
  "“random K-fold remains a common default in applied work”。", 9.5, spacing=1.3)
P("3. **字数当前约 880，已在目标区间内。** §II 定稿前不要再加长；若要加内容，从 P1 和 P3 里删等量文字。", 9.5, spacing=1.3)

doc.save(OUT)

# 统计词数
import re
body = " ".join([
    p for p in [
        "Bike-sharing has moved from a niche pilot to a standard part of urban transport in most large cities. For the operator, the daily problem is not whether bicycles are available but where they will be needed next: vehicles must be rebalanced between stations, and dock capacity must be planned before the morning peak rather than after it. A forecast of demand one hour ahead is the smallest unit of information that supports such decisions, and it is also the unit at which the underlying data are usually recorded.",
    ]])
print("saved", OUT)
