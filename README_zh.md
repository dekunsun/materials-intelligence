# Materials Intelligence: From Research to Market

**A market-led strategy for AI materials discovery, scientific validation, and commercialization**

[English](README.md) · **中文**

> 状态：v0.4.1，2026-12-10。分析部分（市场层、技术层、决策层）自 v0.3（2026-11-30）以来没有变化；v0.4 新增四个 agent Skill，以及用真实数据对它们做的试用。由外向内的分析，只用公开资料，不代表 Google DeepMind 或任何公司的实际计划。所有建议都是推断，并在文中标出；没有核实的数字标为未核实。

## 这个项目做什么

核心问题：

> 根据公开证据，如果要把 AI 材料发现能力转化为产业影响，应该优先进入哪些市场、解决哪些技术瓶颈、选择什么商业模式，以及如何配置研究和实验资源？

做法是三层：市场层给出买家的门槛；技术层复现公开的评测，找到结论不再成立的地方；决策层把两者合成投资建议。项目不提出新算法或新基准，而是检验已有的研究和评测，再把证据变成资源决策。

## 结果一览

| 模块 | 做了什么 | 主要发现 | 报告 |
|---|---|---|---|
| 固态电池电解质 | 把 OBELiX 的 499 个实测组成当离线实验室，比较六种选材策略需要的实验次数 | 已知化学家族里，先验实测数据省下的实验远多于算法之间的差别；把同一掺杂系列整个留出后，机器学习只比"先测硫化物"的经验规则多省 3–4 次实验；迁移到新家族对硫化物有效、对氧化物无效 | [modules/battery/REPORT.md](modules/battery/REPORT.md) |
| 芯片散热 | 重新计分 Matbench Discovery 上 62 个模型的 κ_SRME，加经验规则基线和 7 个材料的实测对照 | 在 103 个简单二元化合物上，较好的模型对高导热候选的排序几乎一致，但测试集太容易，不能说明发现问题已解决；DFT 参考值对 7 个材料里的 6 个比实测低 10–27% | [modules/thermal/REPORT.md](modules/thermal/REPORT.md) |
| 稳定性筛选与 CSP | 重新计分 73 个模型的稳定性预测，按"给定验证预算挑哪些结构"来读；审计一篇 CSP 基准论文 | 1% 预算下 48 个模型挑到至少 95% DFT 稳定的结构（随机 15.5%）；超出模型有把握的候选后，模型之间差别很大；CSP 基准上生成模型没有超过模板方法；我们补做的同等规模随机移除对照（预登记，每组 3 个训练种子）支持原型依赖：随机去掉时 consensus 是 8、8、8，去掉钙钛矿框架时是 3、4、4 | [modules/csp/REPORT.md](modules/csp/REPORT.md) |

两个重新计分的模块都和官方排行榜逐个对上（κ_SRME：62 个模型；稳定性：146 组指标），并有逐材料、逐结构对照官方逻辑的测试。

**商业证据关卡。** 两个方向各做了一次事先定好退出条件的需求检验：只问四个问题、只认一手来源、最多 30 次检索。
- [芯片散热](modules/thermal/COMMERCIAL_EVIDENCE_GATE.md)：问题和规模有一手依据，验收指标已知；但买家一侧都指向冷却架构，没有一手证据表明需要新材料，方向降为观察。
- [固态电池](modules/battery/COMMERCIAL_EVIDENCE_GATE.md)：规则在检索前提交到 git（commit `80f062e`）。买家侧的电芯级验收指标找到了；买家点名的材料限制是界面耐久性，不是电导率；没有买家侧的电导率门槛。

**决策。** 11 项投入的决定在 [data/board/decisions.csv](data/board/decisions.csv)，看板里可以按方向查看。每项都有继续条件，其中 6 项还有停止条件。简短地说：近期只批准便宜、能快速检验的投入；更大规模的晶体筛选是候选投入（列入候选，还没有批准），芯片散热观察，和电池厂的合作只谈联合探索。

![稳定性筛选结果](results/csp_screening_20261121T192919Z/screening_summary.png)

**CSP 随机移除对照。** 去掉钙钛矿框架的那一组，三个训练种子各恢复 3、4、4 个目标；随机去掉同样数量的那一组，每个种子都是 8 个。按预登记的规则，结论是“模板特有”。设计和范围见 [modules/csp/RANDOM_REMOVAL_CONTROL.md](modules/csp/RANDOM_REMOVAL_CONTROL.md)，结果见 [results/csp_r_eval_20261124T0335Z/report.md](results/csp_r_eval_20261124T0335Z/report.md)。

![CSP 随机移除对照：逐目标结果](results/csp_r_eval_20261124T0335Z/per_target_consensus.png)

**远离训练数据的稳定性检验（预登记，两个阶段）。** 只用 MP 数据训练的模型，在框架不在 MP 里、化学体系熟悉的候选上，挑出稳定结构的能力和熟悉的候选上相近：第一阶段（WBM）比值 0.91（事后修正后），第二阶段（Alexandria，四个模型）0.97，95% 区间下限都刚过 0.8 的门槛。化学和框架都陌生时开始下降（部分成立）。按预登记规则，D10 从“暂缓”改为“候选投入”。设计见 [modules/csp/FAR_FROM_TRAINING_TEST.md](modules/csp/FAR_FROM_TRAINING_TEST.md) 和 [modules/csp/FAR_FROM_TRAINING_STAGE2.md](modules/csp/FAR_FROM_TRAINING_STAGE2.md)，结果见 [第一阶段](results/csp_far_stage1_20261124T0908Z/report.md) 和 [第二阶段](results/csp_far_stage2_20261125T1725Z/report.md)。

**从初始结构出发的试点（预登记，部分成立）。** 第二阶段从 DFT 弛豫好的结构出发；这次改为从原型库重建的初始结构出发，在化学和框架都陌生的 557 个条目上用 MatRIS-10M-MP 弛豫。区分稳定结构的 Somers' D 为 0.62（95% 区间 0.51–0.72），从 DFT 结构出发是 0.76，模板式基线 Wrenformer 是 0.08。起点的代价 p = 0.81，但区间下限 0.70 低于预登记的 0.8，所以是部分成立，D10 仍为候选投入。只有一个模型；计分时修了两个不改变判定数字的脚本错误。设计和结果见 [modules/csp/INITIAL_STRUCTURE_PILOT.md](modules/csp/INITIAL_STRUCTURE_PILOT.md) 第 14 节。

## 证据规则

每个模块都按同一套规则做：
- **运行前登记。** 设计写进运行目录的 `config.json`，再读任何预测或结果；事后加的分析单独标明。
- **基线不只是随机。** 包括领域经验规则或老一代模型。
- **独立审查。** 每个模块跑完都请独立代理审查代码和结论，修正记录在各报告末尾；作废的运行以 `superseded_` 开头保留。
- **来历记录。** 每次运行记录输入文件哈希、代码哈希、包版本、种子，以及 git commit。
- **复现层级写清楚。** 区分"重新计分""重新推理""重新训练"。三个模块都只到重新计分，没有重算声子；只有 CSP 随机移除对照重新训练了 EquiCSP（7 次完整训练在 RunPod A5000 上，另有 2 次 1,000 步的测试，分别在 A40 和 A5000 上），并在本机用 ORB-v3 生成和弛豫候选结构。

## 投资组合看板

只读的 Streamlit 应用，中英文切换：总览（每个方向的三个独立证据维度，不合成总分）、方向详情（六道关卡和每条证据的出处与核实状态）、决策、模块结果。

![投资组合看板：总览页](board/overview.png)

总览页（英文界面）。看板运行时，用 `board/screenshot.py` 可以重新生成这张图。

```bash
.venv/bin/streamlit run board/app.py
```

## Agent Skill（v0.4）

仓库里还带了四个可以被 AI 编程 agent 调用的 Skill。每个 Skill 是一份 `SKILL.md` 加一个脚本，脚本自己声明依赖，结果写成 JSON。目录结构（[`plugin.json`](plugin.json)、[`skills/`](skills/)）沿用 [`google-deepmind/science-skills`](https://github.com/google-deepmind/science-skills)。

| Skill | 做什么 |
|---|---|
| [`cif-structure-validator`](skills/cif-structure-validator/SKILL.md) | 检查晶体结构里有没有原子靠得太近、晶胞体积是否离谱、电荷是否平衡 |
| [`phase-stability-hull`](skills/phase-stability-hull/SKILL.md) | 对照一张竞争相能量表，计算高出凸包的能量 |
| [`xrd-pattern-check`](skills/xrd-pattern-check/SKILL.md) | 模拟粉末 XRD 谱，与参考结构或峰表比对 |
| [`rd-campaign-decision-gate`](skills/rd-campaign-decision-gate/SKILL.md) | 把上面三个结果（或某次已提交的模块运行）汇总成推进、暂缓或停止 |

```bash
uv run skills/cif-structure-validator/scripts/validate_structure.py --input structure.cif --output result.json
```

**检验过什么。** 40 项契约测试；另外用本仓库里 880 个真实的晶体结构预测候选做了试用，标签来自 CSP 模块原有的打分规则。第一次试用在 Skill 里发现六个缺陷，v0.4.1 针对它们做了修改；在同一批结构上，XRD 检查现在在 137 个弛豫后的匹配候选里有 135 个与标签一致（之前是 113 个）。第二次运行用的是做修复时看着的那批结构。之后在 2,200 个留出结构上（另外五个训练好的模型，同样的 11 个化合物），Skill 事先固定不动，修掉的缺陷没有再出现；XRD 检查在 365 个弛豫后的匹配候选里有 350 个、在 735 个不匹配候选里有 723 个与标签一致。报告：[第一次试用](results/skills_csp_trial_20261210T0111Z/report_zh.md)、[修复之后](results/skills_csp_trial_20261210T0217Z/report_zh.md)、[留出检验](results/skills_csp_trial_20261210T0712Z/report_zh.md)。

**已知局限。** 校验器的 PASS 只说明结构在物理上说得通，不说明结构是对的。XRD 检查只能用在弛豫之后。hull 这个 Skill 自带的表覆盖 12 个化学体系，能量没有写明来源；它不覆盖试用里的 11 个化合物中的任何一个，所以 hull 数值没有被检验，完整的四步链在那次运行里没有批出任何候选。

这些 Skill 是在一次 Google Antigravity 会话里写的。[`docs/ANTIGRAVITY_FIELD_REPORT.md`](docs/ANTIGRAVITY_FIELD_REPORT.md)（英文）记录了从 Claude Code 迁移的过程和途中遇到的摩擦。

## 复现

需要 Python 3.12。原始数据不在仓库里，由脚本按固定的版本和 md5 下载（约 0.9 GB）。

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 固态电池
.venv/bin/python -I src/battery/fetch_obelix.py
.venv/bin/python src/battery/run_experiment.py
.venv/bin/python src/battery/analyze.py results/<run_id>

# 芯片散热
.venv/bin/python -I src/thermal/fetch_kappa.py
.venv/bin/python src/thermal/run_rescore.py
.venv/bin/python src/thermal/analyze_thermal.py results/<run_id>

# 稳定性筛选
.venv/bin/python -I src/csp/fetch_discovery.py
.venv/bin/python src/csp/run_screening.py
.venv/bin/python src/csp/analyze_boundaries.py results/<run_id>

# CSP 随机移除对照：下载、生成划分（训练是付费 GPU 计算，步骤见 modules/csp/RANDOM_REMOVAL_CONTROL.md 和 src/csp/pod/）
.venv/bin/python -I src/csp/fetch_csp_ablation.py
.venv/bin/python -I src/csp/random_removal_control.py
# 训练后：生成、弛豫、打分，再按预登记规则判定
REFS=data/raw/csp_ablation/T180_refs bash src/csp/g0/run_eval.sh results/<run_id> R1_s42 R2_s43 R3_s44
.venv/bin/python -I src/csp/r_decision.py results/<run_id> results/<run_id>
.venv/bin/python -I src/csp/plot_r_control.py results/<run_id>

# 对照官方实现
.venv/bin/python tests/check_thermal_official_port.py data/raw/kappa/<commit> results/<thermal_run_id>
.venv/bin/python tests/check_csp_official_port.py

# Agent Skill：契约测试（最后一项需要 uv），然后是真实 CSP 输出上的试用（需要 data/raw/csp_ablation）
.venv/bin/python tests/check_antigravity_skills.py
.venv/bin/python evals/run_skills_csp_trial.py   # 换一次 CSP 运行：加 --run-dir results/<csp_run>
```

每个模块报告末尾有完整的命令，包括画图。

## 仓库结构

```
board/          投资组合看板（Streamlit，只读）
data/board/     看板的数据：方向、证据（带出处和核实状态）、决策、关卡
data/battery/   电池关卡的一手来源
data/thermal/   散热的实测值和文献来源
modules/        三个模块的报告和两个商业证据关卡（中文在上、英文在下）
src/            每个模块的下载、运行、分析和画图脚本
results/        每次运行的配置、来历记录、原始输出和图
tests/          逐材料、逐结构对照官方计分逻辑的检查；Skill 的契约测试
skills/         四个 agent Skill（各有一份 SKILL.md 和一个脚本）；根目录的 plugin.json 描述它们
evals/          Skill 在真实 CSP 输出上的试用
docs/           从 Claude Code 迁移到 Antigravity 的现场报告
GEMINI.md       Antigravity 的工作区规则（Claude Code 的规则在 CLAUDE.md）
memo/           决策备忘录（从 Claude Docs 导出的 Markdown 快照）和索引
PRODUCT_PLAN.md 最初的落地方案（2026-11-20），保留作为记录
```

## 数据来源和许可

| 来源 | 用途 | 许可 |
|---|---|---|
| [OBELiX](https://github.com/NRC-Mila/OBELiX)（commit `4eaac88`） | 实测离子电导率 | CC BY 4.0 |
| [Matbench Discovery](https://github.com/janosh/matbench-discovery)（commit `6d587c1`） | WBM 测试集、各模型的公开预测、κ_SRME 参考值 | 代码 MIT；数据见上游仓库 |
| Materials Project（经 Matbench Discovery 下载） | 结构类型标签、2023 年快照的编号 | 见上游说明 |
| [CSP 基准论文的公开发布](https://github.com/usccolumbia/benchmark_deep_csp)（commit `631c765`） | 消融的删除名单、逐目标结果、11 个目标的参考结构 | MIT |
| [DiffCSP](https://github.com/jiaor17/DiffCSP)（commit `7121d15`）的 MP-20 划分 | 训练、验证、测试划分 | 仓库 MIT；MP-20 来自 Materials Project |
| [EquiCSP](https://github.com/EmperorJia/EquiCSP) | 训练和生成的代码（在 pod 上和本机运行，不在本仓库） | MIT |
| [ORB-v3](https://github.com/orbital-materials/orb-models)（orb-models 0.5.5） | 候选结构的弛豫和能量排序 | Apache-2.0 |
| 文献和公司公开材料 | 实测值、需求侧证据 | 只记录事实和出处链接，见 `data/*/literature_sources.csv`；关卡文件里的原文引用都不超过 25 词 |

本仓库不重新分发任何原始数据。

代码（`src/`、`board/`、`tests/`）采用 MIT 许可，见 [LICENSE](LICENSE)。报告、备忘录、关卡文件和本项目整理的证据表不在 MIT 许可范围内；第三方数据沿用上游许可。

## 局限

- 两个重新计分的模块，真值都是 DFT，不是合成或实测。
- 电池回测的"实验次数"是读出已发表的数，不是实验成本；没有任何一项投入的真实成本数据。
- 市场层的很多数字来自一个未公开的系列文章，还没有核实，看板里用灰色标出。
- 三种视角（科学验证、商业策略、S&O）只用来组织问题，不代表任何人的意见。
- Agent Skill 只在同一类生成模型对 11 个化合物的 CSP 输出上试过；留出的结构也是这 11 个化合物，所以对其他化学体系没有任何结论。hull 这个 Skill 的参考能量没有写明来源。
