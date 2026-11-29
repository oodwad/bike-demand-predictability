# 报告大纲（Sections I–VII）

> D1 建立。格式严格按课程 slide「3. Scientific Report Format」，**七节、罗马数字编号、顺序不可改、不可合并**。
> 本文件是全组写作的唯一骨架：谁写哪节、写多少、必须回答什么问题、用哪张图表。

---

## 0. 总参数

| 项 | 值 |
|---|---|
| 标题 | When Is Bike-Sharing Demand Predictable? A Leakage-Free Machine Learning Approach |
| 总字数 | 约 **4,900 词**（各节区间下限合计 4,650，上限 5,500） |
| 图 | **8 张**，编号 Fig. 1–Fig. 8 |
| 表 | **3 张**，编号 Table 1–Table 3 |
| 引用格式 | APA 7，正文 `(Author, Year)`，文献表按字母序 |
| 图表标题位置 | 图题在图**下方**；表题在表**上方**；均含一句结论 |
| 篇幅上限 | 课程未规定页数，按 ~5,000 词 / 12–14 页（含图表）控制 |

> **关于「预测时点可用信息」**：这一项是回应 TA 的"所有变量在预测时点可得"，但**不单独设表**——在 §3.2 用 3–4 句话写清"t−1 时点我们手里有什么、没有什么"即可，效果一样，还省一张表的工作量。

---

## 1. 图表编号总表（唯一真相，任何地方引用都查这里）

| 编号 | 内容 | 章节 | 负责人 | 状态 |
|---|---|---|---|---|
| **Table 1** | 主结果：2 基线 + 3 模型 × MAE / RMSE / R² / 相对改进 | §4.2 | B | ⬜ |
| **Table 2** | 特征阶梯 L0–L4 × {Ridge, RF}：MAE 与 ΔMAE% | §4.3 | B | ⬜ |
| **Table 3** | 子组误差：4 类子组 × MAE / RMSE / 相对改进 / n | §4.5 | C | ⬜ |
| **Fig. 1** | 需求时序 + 训练/holdout 分界 + 冷启动阴影 | §4.1 | D | ⬜ |
| **Fig. 2** | 小时 × 星期 平均需求热力图 | §4.1 | D | ⬜ |
| **Fig. 3** | 天气响应：温度分箱 + 湿度/风速分面 | §4.1 | D | ⬜ |
| **Fig. 4** | 模型对比：MAE/RMSE 柱状 + 折间误差棒 + 基线参考线 | §4.2 | B | ⬜ |
| **Fig. 5** | 特征阶梯 L0→L4（RQ1/RQ2 核心图） | §4.3 | B | ⬜ |
| **Fig. 6** | SHAP 蜂群图（RF） | §4.4 | C | ⬜ |
| **Fig. 7** | SHAP 排序对比（registered vs casual） | §4.4 | C | ⬜ |
| **Fig. 8** | 子组相对 MAE 改进率（横条） | §4.5 | C | ⬜ |

---

## 2. 七节分工与必答问题

### §I Title and Abstract — 250–300 词 — **D**

图片要求：*a concise summary of your study and key findings*

必须包含（缺一扣分）：
1. 研究对象与数据（一句话）
2. 预测任务定义（提前 1 小时，原点 t−1）
3. 方法（3 模型 + 特征阶梯 + 时序验证）
4. **一个主数字**（例："reduces MAE by 31% relative to a seasonal-naive baseline"）
5. **一句核心发现**（"predictability is high for registered commuter demand and low for casual demand in bad weather"）

写作提示：摘要**最后写**，等 Table 2 定稿后把数字填进去。

---

### §II Introduction — 700–900 词 — **D**

图片要求：*clearly state your research question(s), objectives, and significance*

必须包含（三样缺一不可）：
1. **Research questions** — RQ1 / RQ2 / RQ3，与三个 Goal 一一对应
2. **Objectives** — 三个 Goal 的原话转述（temporal representations / weather contributions / user heterogeneity）
3. **Significance** — 两层：① 运营方层面（调度、车辆再平衡）；② 社科/方法层面（时序任务里随机 K 折与同期变量的普遍误用）

结构建议（五段）：
1. 共享单车需求的现实意义与预测价值
2. 为什么"何时可预测"比"哪个模型更准"更值得问
3. 已有做法的两个通病：随机 K 折、用同期变量（此处引出泄漏）
4. 我们的三个 RQ
5. 三条贡献 + 报告路线图

写作提示：**不要**在这里报结果数字，只报"我们发现了什么方向"。

---

### §III Methodology — 1,200–1,400 词 — **A（3.1–3.3）/ B（3.4–3.5）**

图片要求：*describe how you collected and analyzed your data*

| 小节 | 内容 | 主笔 | 字数 |
|---|---|---|---|
| 3.1 Data | 数据来源、下载、时间跨度、变量清单、清洗 10 项、剔除冷启动、清洗前后样本量 | A | 400 |
| 3.2 Forecasting task and information set | 预测原点 t−1、单步直接预测、**用 3–4 句话交代 t−1 时点可得的信息集**、为什么排除当期天气 | A | 300 |
| 3.3 Features | L0–L4 五档的构造，周期性编码、滞后、天气滞后、多项式与交互 | A | 300 |
| 3.4 Validation | holdout 划分、扩窗滚动 5 折、`gap=1` 的理由、Pipeline 折内 fit、**明写"no random K-fold"** | B | 250 |
| 3.5 Models and metrics | Ridge / DT / RF 设定与调参范围、两个基线、四个指标定义、子组口径 | B | 200 |

**§3.4 必须出现这段意思**（本报告最被检视的一段）：

> We adopt rolling-origin, expanding-window validation rather than random K-fold cross-validation. Random K-fold would train the model on hours that occur after the hours used for validation, which is infeasible in deployment and inflates measured accuracy. All lagged and rolling features are built from information available at the forecast origin (t−1); same-hour weather is excluded as unavailable at that origin.

---

### §IV Results — 1,400–1,600 词 — **D（4.1）/ B（4.2）/ C（4.3–4.5）**

图片要求：*present findings with supporting data (tables, graphs, etc.)*

| 小节 | 内容 | 图表 | 主笔 | 字数 |
|---|---|---|---|---|
| 4.1 Descriptive and EDA | 需求的时间结构、周结构、天气关系；三条观察 | Fig. 1–3 | **D** | 300 |
| 4.2 Main results | 基线与三模型在 holdout 上的表现；谁赢、赢多少 | Table 1, Fig. 4 | B | 350 |
| 4.3 Feature ladder | 每加一组特征，MAE 降多少 → 回答 RQ1 与 RQ2 | Table 2, Fig. 5 | C | 350 |
| 4.4 Interpretation | SHAP：模型在依赖什么；两类用户的排序差异 | Fig. 6–7 | C | 300 |
| 4.5 Subgroup analysis | 四类子组的相对改进率 → 回答 RQ3 | Table 3, Fig. 8 | C | 300 |

写作纪律：
- 每个结论**必须**指向一张表或图（`(Table 2)`、`(Fig. 4)`），不许出现无支撑的断言。
- 只陈述"是什么"，**解释与机制留给 §V**，不要在这里讨论。
- 每个子组必须报 n；n < 100 的只报数字与区间宽度，不下结论。

---

### §V Discussion — 800–900 词 — **C**

图片要求：*interpret findings, discuss implications, and compare to existing literature*

必须包含（三样缺一不可）：
1. **Interpret** — 为什么滞后项贡献最大、为什么天气的增量小于预期、为什么 casual 更依赖天气
2. **Implications** — 运营方什么时候可以信模型、什么时候应该信 naive；两类用户是否需要不同策略
3. **Compare to existing literature** — 与 3–5 篇**具体**文献对话（"与 X 等（年份）一致/不同，原因可能是…"），不能只写"与前人一致"
4. **Limitations** — 至少 3 条：天气持久化假设、单城市单期数据、只做点预测未做区间

---

### §VI Conclusion — 300–400 词 — **D**

图片要求：*summarize key outcomes and propose future research directions*

1. 用一句话回答标题之问
2. 三条 key outcomes（对应三个 RQ）
3. 两条 future directions（例：接入真实天气预报替代持久化假设；分位数预测给调度区间）

---

### §VII References — ≥10 条 — **D**

- APA 7，字母序，DOI 齐全
- 正文每处 `(Author, Year)` 必须在文献表里存在，反之亦然
- 起步文献见 `docs/references_starter.bib`（**所有 DOI 需在 Zotero 中核对**）

---

## 3. 写作顺序（倒着写，别从头写）

```
D3 晚 结果冻结  →  §IV 各小节由 B/C/D 各自起草（有数字才写得动）
D5 上午          →  §III 收尾（A/B 补方法细节）
D5 下午          →  §V Discussion（C，基于 §IV 的结论）
D5 晚            →  §II Introduction（D，此时才知道该铺垫什么）
D5 晚            →  §I Abstract + §VI Conclusion（D，数字齐了才写）
D6 上午          →  §VII 定稿 + 全文统稿 + 交叉评审
```

**原则**：先图表 → 后文字；先结果 → 后方法；摘要永远最后。

---

## 4. 占位符清单（D 统稿时逐条搜）

统稿时全文搜索这些标记，确保一个不剩：

- `TODO`
- `XX`（待填数字）
- `[[` `]]`（待补引用）
- `Fig. ?` / `Table ?`（未定编号）

---

## 5. 全组约定

| 约定 | 说明 |
|---|---|
| 数字写法 | 一律保留 2 位小数，从 `results/tables/*.csv` 直接抄，不手算 |
| 单位 | 天气变量写 "normalized units"，**全文不出现 °C / % / m·s⁻¹** |
| 模型名 | 统一写 Ridge regression / Decision tree / Random forest（不用 DT、RF 缩写做主语） |
| 时间表述 | 统一 "one-hour-ahead"、"forecast origin"、"relative MAE improvement" |
| 图表引用 | 正文写 `(Fig. 4)`、`(Table 2)`，句首写 `Figure 4 shows...` |
