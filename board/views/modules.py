"""Module results: the figure and headline numbers of each technical module, with links to the reports."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from board.data import ROOT, t

MODULES = [
    ("Solid-state electrolytes", "固态电池电解质", "results/battery_20261121T080824Z/discovery_curves.png", ["modules/battery/REPORT.md"],
     ["Within known families, prior data: about 30 → 5 experiments to find 5 hits (random vs screening)",
      "Series held out: screening 7.6–12.9; only 3–4 better than the chemical-family rule",
      "Transfer: works for sulfides, fails for oxides; RL has no stable advantage (one policy)"],
     ["已知家族内，先验数据：找到 5 个过线材料从约 30 次降到 5 次（随机对筛选）",
      "按系列留出：筛选 7.6–12.9 次，只比化学家族规则多省 3–4 次",
      "迁移：硫化物有效，氧化物失效；强化学习没有稳定优势（只训练一个策略）"]),
    ("Chip cooling", "芯片散热", "results/thermal_20261121T174521Z/thermal_summary.png", ["modules/thermal/REPORT.md"],
     ["62 models re-scored; exact leaderboard match", "Better half: 28 of 31 give the same top 10 (easy test set)",
      "DFT 10–27% below measurement for 6 of 7 materials; gate: buyers point to cooling architecture"],
     ["62 个模型重新计分，和排行榜完全一致", "较好的一半：31 个里 28 个前 10 名相同（测试集太容易）",
      "7 个材料里 6 个 DFT 比实测低 10–27%；关卡结论：买家指向冷却架构"]),
    ("Stability screening & CSP", "稳定性筛选与 CSP", "results/csp_screening_20261121T192919Z/screening_summary.png",
     ["modules/csp/REPORT.md", "modules/csp/RANDOM_REMOVAL_CONTROL.md", "modules/csp/FAR_FROM_TRAINING_TEST.md",
      "modules/csp/FAR_FROM_TRAINING_STAGE2.md", "modules/csp/INITIAL_STRUCTURE_PILOT.md"],
     ["73 models re-scored; 146/146 leaderboard metric sets match", "1% budget: 48 models ≥ 95% stable (random 15.5%); wasted share 1.5% / 3.0% / 13.4%",
      "Predicted just below the hull: top models ~90% right, CHGNet 39%",
      "Random-removal control (pre-registered, 3 training seeds per arm, EquiCSP): of 11 targets, 8, 8, 8 recovered "
      "with 1,268 random structures removed, against 3, 4, 4 with the 1,268 perovskite-framework structures removed",
      "Far from training data (pre-registered): on frameworks absent from MP, MP-only models keep their ability; "
      "ratio to interpolation 0.91 (0.81–1.03) on WBM after a post-hoc fix, 0.97 (0.80–1.19) on Alexandria with familiar chemistry; threshold 0.8",
      "Pilot from initial structures (pre-registered, one model): Somers' D 0.62, against 0.76 from DFT-relaxed "
      "structures and 0.08 for the template-like baseline; cost of the starting point 0.81 (0.70–0.90), lower bound "
      "below the 0.8 bar, so partial; larger-scale screening stays a candidate investment"],
     ["73 个模型重新计分，146 组指标全部一致", "1% 预算：48 个模型 ≥ 95% 稳定（随机 15.5%）；浪费比例 1.5% / 3.0% / 13.4%",
      "预测刚好在凸包下方：前列模型约 90% 对，CHGNet 39%",
      "随机移除对照（预登记，每组 3 个训练种子，EquiCSP）：11 个目标里，随机去掉 1,268 个结构恢复 8、8、8 个，"
      "去掉 1,268 个钙钛矿框架结构恢复 3、4、4 个",
      "远离训练数据的检验（预登记）：框架不在 MP 里时，只用 MP 数据训练的模型基本保住能力；与插值之比在 WBM 上是 "
      "0.91（0.81–1.03，事后修正后），在 Alexandria 上（化学体系熟悉）是 0.97（0.80–1.19）；门槛 0.8",
      "初始结构试点（预登记，一个模型）：Somers' D 0.62；从 DFT 弛豫后的结构出发是 0.76，模板式基线是 0.08；"
      "起点的代价 0.81（0.70–0.90），区间下限低于 0.8 的门槛，所以是部分成立；更大规模的筛选仍是候选投入"]),
]


def render(lang: str) -> None:
    st.header(t(lang, "Module results", "模块结果"))
    for en, zh, fig, reports, pts_en, pts_zh in MODULES:
        st.subheader(zh if lang == "zh" else en)
        for p in (pts_zh if lang == "zh" else pts_en):
            st.markdown(f"- {p}")
        path = ROOT / fig
        if path.exists():
            st.image(str(path), width="stretch")
        else:
            st.warning(t(lang, f"Figure not found: {fig}", f"找不到图：{fig}"))
        joined = " · ".join(reports)
        if len(reports) == 1:
            st.caption(t(lang, f"Full report: {joined}", f"完整报告：{joined}"))
        else:
            st.caption(t(lang, f"Reports: {joined}", f"报告：{joined}"))
        st.divider()
