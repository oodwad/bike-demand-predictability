# 提交前检查清单

> D6 晚逐条打勾，D7 提交前再核一遍。任何一条不绿就不提交。

## A. 报告格式（对照课程 slide「3. Scientific Report Format」逐条核）

- [ ] 七节齐全，用罗马数字编号：I / II / III / IV / V / VI / VII
- [ ] 顺序未改：Title and Abstract → Introduction → Methodology → Results → Discussion → Conclusion → References
- [ ] 未合并、未拆分成八节以上
- [ ] §I 同时写了 study 和 **key findings**
- [ ] §II 同时写了 **research question(s) + objectives + significance**
- [ ] §III 同时写了 **how collected + how analyzed**
- [ ] §IV 有表/图支撑每个结论
- [ ] §V 同时写了 **interpret + implications + compare to existing literature**
- [ ] §VI 同时写了 **key outcomes + future research directions**
- [ ] §VII 覆盖全部引用，格式统一（APA 7），正文引用与文献表一一对应

## B. 内容一致性

- [ ] 每节字数在 `report/outline.md` 的区间内，总字数 4,400–5,200
- [ ] Abstract 含 1 个主数字
- [ ] 8 张图有编号（Fig. 1–8）、图注、正文引用；图注含一句结论
- [ ] 3 张表为三线表（无竖线），表题在表上方
- [ ] 所有数字与 `results/tables/*.csv` 逐格一致（B 已二次核对）
- [ ] 图轴标签写 "normalized units"，全文无 °C / % / m·s⁻¹
- [ ] 全文搜索 `TODO`、`XX`、`[[`、`Fig. ?`、`Table ?` —— 一个不剩
- [ ] 术语一致：one-hour-ahead / forecast origin / relative MAE improvement

## C. 代码与仓库

- [ ] `python run_all.py` 在干净环境跑通
- [ ] `01` notebook 里的可用性检查全部通过
- [ ] 每个 notebook `Restart & Run All` 无报错
- [ ] `data/raw/` 未入库；无绝对路径；无凭据
- [ ] `requirements.txt` 能 `pip install -r` 成功
- [ ] 仓库 public，tag `v1.0`，README 链接可点

## D. 演示

- [ ] slides 16 页，字体嵌入，无文字溢出 / 图片裁切
- [ ] 视频 **20:00 ± 1:00**，16:9 1080p
- [ ] 四人各有连续 5 分钟，且都出声
- [ ] 上传后换一个账号点开确认能播

## E. 提交

- [ ] 平台提交成功
- [ ] 回执截图存档
- [ ] U 盘 + 云盘各备份一份
- [ ] 另三名成员各持一份完整备份
