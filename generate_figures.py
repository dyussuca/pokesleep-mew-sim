"""Generate monochrome vector figures (PDF + SVG) for the Pokémon Sleep Mew thesis."""

from pathlib import Path
import json
import sys
import itertools

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
import matplotlib.pyplot as plt
import numpy as np

# Register non-variable Japanese TrueType fonts for clean PDF font embedding
for _fp in [
    "/usr/share/fonts/mrsw-biz-udpmincho-fonts/BIZUDPMincho-Regular.ttf",
    "/usr/share/fonts/mrsw-biz-udpmincho-fonts/BIZUDPMincho-Bold.ttf",
    "/usr/share/fonts/ipa-exmincho-fonts/ipaexm.ttf",
]:
    if Path(_fp).exists():
        font_manager.fontManager.addfont(_fp)

plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["font.family"] = ["BIZ UDPMincho", "IPAexMincho", "DejaVu Serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 8.6
plt.rcParams["axes.labelsize"] = 9.0
plt.rcParams["xtick.labelsize"] = 8.0
plt.rcParams["ytick.labelsize"] = 8.0
plt.rcParams["legend.fontsize"] = 7.6

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "figures"
SIM_DIR = BASE_DIR / "sim"


def _save_both(fig, out_dir: Path, stem: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight", dpi=300)
    fig.savefig(out_dir / f"{stem}.svg", bbox_inches="tight")
    plt.close(fig)


def make_fig1_skills(out_dir: Path):
    """Fig 1: 12 main skills — Candy/day vs Total Strength/day (Lv60, SLv8, HSM+STM+STS, FB0, Ribbon 0)."""
    skills = [
        ("エナジーチャージS（ランダム）", 13.34, 57152, True),
        ("げんきチャージS", 13.34, 28966, False),
        ("げんきエールS", 9.68, 28966, False),
        ("エナジーチャージM", 8.97, 61334, False),
        ("料理パワーアップS", 8.97, 49911, False),
        ("食材ゲットS", 8.97, 45181, False),
        ("おてつだいサポートS", 8.97, 43811, False),
        ("ゆめのかけらゲットS（ランダム）", 8.97, 28966, False),
        ("料理チャンスS", 8.97, 28966, False),
        ("ゆびをふる（初期）", 8.97, 28966, False),
        ("げんきオールS", 7.83, 28966, False),
        ("きのみバースト", 6.91, 50025, False),
    ]
    labels = [s[0] for s in skills][::-1]
    candies = [s[1] for s in skills][::-1]
    totals = [s[2] / 1000.0 for s in skills][::-1]
    is_best = [s[3] for s in skills][::-1]

    y = np.arange(len(labels))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 4.15), sharey=True,
                                   gridspec_kw={"width_ratios": [1.0, 1.05], "wspace": 0.08})

    for yi, c, t, best in zip(y, candies, totals, is_best):
        fc1 = "#1f2937" if best else ("white" if "チャージS" in labels[yi] else "#d4d4d8")
        ht1 = "///" if (not best and "チャージS" in labels[yi]) else None
        ax1.barh(yi, c, height=0.62, facecolor=fc1, edgecolor="black", hatch=ht1, linewidth=0.85)
        ax1.text(c + 0.25, yi, f"{c:.2f}", va="center", ha="left",
                 fontsize=7.8, fontweight=("bold" if best else "normal"))

        fc2 = "#1f2937" if best else ("#888888" if t > 58 else "#d4d4d8")
        ax2.barh(yi, t, height=0.62, facecolor=fc2, edgecolor="black", linewidth=0.85)
        ax2.text(t + 1.0, yi, f"{t*1000:,.0f}", va="center", ha="left",
                 fontsize=7.6, fontweight=("bold" if best else "normal"))

    ax2.axvline(28.966, color="#555555", linestyle=":", linewidth=1.0)
    ax2.annotate(
        "きのみ＋食材基礎\n(28,966；スキル非換算)",
        xy=(28.966, 2.5), xytext=(44.5, 2.35),
        va="center", ha="left", fontsize=7.0, color="#333333",
        arrowprops=dict(arrowstyle="-", color="#555555", lw=0.75),
        bbox=dict(facecolor="white", edgecolor="#bbbbbb", linewidth=0.5, pad=1.8),
        zorder=5,
    )

    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=8.0)
    ax1.set_xlim(0, 16.5)
    ax1.set_xlabel("アメ獲得量（個/日）")
    ax1.set_title("(a) チームへのアメ供給量", fontsize=9.0, pad=6)

    ax2.set_xlim(0, 74)
    ax2.set_xlabel("総強さ（エナジー/日，千単位）")
    ax2.set_title("(b) 単体総強さ（FB0%・スキル換算分）", fontsize=9.0, pad=6)

    for ax in (ax1, ax2):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="x", linestyle=":", linewidth=0.5, color="#cccccc")
        ax.set_axisbelow(True)

    _save_both(fig, out_dir, "fig1_skills_bw")


def make_fig2_comparison(out_dir: Path):
    """Fig 2: Comparison vs standard Meganium (SLv3, fav berry) & BFS penalty (FB80, Recipe Lv70, Ribbon 4)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.8, 3.85),
                                   gridspec_kw={"width_ratios": [1.32, 1.0], "wspace": 0.34})

    items = [
        ("メガニウム\n(好物・おてボ)", 132458, 47123, 5760, 26751, 212093, "アメ 0"),
        ("メガニウム\n(好物・おてスピS)", 136408, 48278, 5871, 0, 190557, "アメ 0"),
        ("ミュウ おてボ型\n(好物なし)", 35941, 59724, 49591, 18531, 163788, "HB比77% / アメ13.0"),
        ("ミュウ スキS型\n(好物なし)", 33494, 56511, 52342, 0, 142348, "HSS比75% / HB比67%"),
        ("ミュウ おてボ型\n(参考: 好物一致)", 71883, 59724, 49591, 26751, 207950, "HB比98% / アメ13.0"),
    ][::-1]

    y = np.arange(len(items))
    berry = np.array([x[1] for x in items]) / 1000.0
    ing = np.array([x[2] for x in items]) / 1000.0
    skill = np.array([x[3] for x in items]) / 1000.0
    hb = np.array([x[4] for x in items]) / 1000.0
    exact_tots = [x[5] for x in items]

    ax1.barh(y, berry, height=0.56, facecolor="#e5e7eb", edgecolor="black", linewidth=0.8, label="きのみ")
    ax1.barh(y, ing, left=berry, height=0.56, facecolor="#9ca3af", edgecolor="black", linewidth=0.8, label="食材")
    ax1.barh(y, skill, left=berry + ing, height=0.56, facecolor="#374151", edgecolor="black", linewidth=0.8, label="スキル")
    ax1.barh(y, hb, left=berry + ing + skill, height=0.56, facecolor="white", edgecolor="black", hatch="///", linewidth=0.8, label="おてボ")

    totals = berry + ing + skill + hb
    for yi, tot, etot, it in zip(y, totals, exact_tots, items):
        ax1.text(tot + 3.5, yi, f"{etot:,}\n({it[6]})", va="center", ha="left", fontsize=6.9)

    ax1.set_yticks(y)
    ax1.set_yticklabels([x[0] for x in items], fontsize=7.4)
    ax1.set_xlim(0, 325)
    ax1.set_ylim(-0.6, 5.15)
    ax1.set_xlabel("総強さ（千E/日，FB80%・レシピLv70・リボン4）")
    ax1.set_title("(a) 基準きのみエース（SLv3）との比較", fontsize=8.8, pad=6)
    ax1.legend(loc="upper center", frameon=True, framealpha=0.95, ncol=4, fontsize=6.9, columnspacing=0.9, handletextpad=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="x", linestyle=":", linewidth=0.5, color="#cccccc")
    ax1.set_axisbelow(True)

    # Right: BFS trade-off (Candy/day vs Strength change)
    cats = ["アメ最大型\n(スキS→きのみS)", "強さ+アメ型\n(おてボ→きのみS)"]
    x = np.arange(len(cats))
    w = 0.34
    before_candy = [13.76, 13.04]
    after_candy = [11.96, 9.74]
    pct_diff = ["-13.1%", "-25.3%"]
    str_diff = ["総強さ +5.3%", "総強さ +1.9%"]

    ax2.bar(x - w / 2, before_candy, width=w, facecolor="#d4d4d8", edgecolor="black", linewidth=0.85, label="きのみSなし")
    ax2.bar(x + w / 2, after_candy, width=w, facecolor="white", edgecolor="black", hatch="///", linewidth=0.85, label="きのみSあり")

    for xi, (v1, v2, pd, sd) in enumerate(zip(before_candy, after_candy, pct_diff, str_diff)):
        ax2.text(xi - w / 2, v1 + 0.25, f"{v1:.2f}", ha="center", va="bottom", fontsize=7.7)
        ax2.text(xi + w / 2, v2 + 0.25, f"{v2:.2f}\n({pd})", ha="center", va="bottom", fontsize=7.4, fontweight="bold")
        ax2.text(xi, 1.0, sd + "\n(好物なし)", ha="center", va="bottom", fontsize=6.9,
                 bbox=dict(facecolor="white", edgecolor="#999999", linewidth=0.5, pad=1.8))

    ax2.set_xticks(x)
    ax2.set_xticklabels(cats, fontsize=7.6)
    ax2.set_ylim(0, 17.8)
    ax2.set_ylabel("アメ獲得量（個/日，リボン4）")
    ax2.set_title("(b) きのみの数S採用時のアメ損失", fontsize=8.8, pad=6)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=7.1)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", linestyle=":", linewidth=0.5, color="#cccccc")
    ax2.set_axisbelow(True)

    _save_both(fig, out_dir, "fig2_comparison_bw")


def make_fig3_subskills(out_dir: Path):
    """Fig 3: Single subskill marginal impact & Goal-A (10 practical builds) spread (FB0, Ribbon 0)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.2, 3.8),
                                   gridspec_kw={"width_ratios": [1.0, 1.08], "wspace": 0.78})

    subs = [
        ("スキル確率アップM", 30.1),
        ("スキル確率アップS", 15.0),
        ("おてつだいスピードM", 14.4),
        ("最大所持数アップL", 9.2),
        ("おてつだいスピードS", 6.6),
        ("最大所持数アップM", 6.5),
        ("おてつだいボーナス", 4.6),
        ("最大所持数アップS", 3.4),
        ("きのみの数S", -3.9),
    ][::-1]
    y1 = np.arange(len(subs))
    vals1 = [s[1] for s in subs]
    cols1 = ["#1f2937" if v >= 14 else ("#d4d4d8" if v > 0 else "white") for v in vals1]
    hats1 = [None if v >= 0 else "///" for v in vals1]

    for yi, v, c, h in zip(y1, vals1, cols1, hats1):
        ax1.barh(yi, v, height=0.60, facecolor=c, edgecolor="black", hatch=h, linewidth=0.8)
        off = 0.9 if v >= 0 else -0.9
        ha = "left" if v >= 0 else "right"
        ax1.text(v + off, yi, f"{v:+.1f}%", va="center", ha=ha, fontsize=7.2)

    ax1.axvline(0, color="black", linewidth=0.8)
    ax1.set_yticks(y1)
    ax1.set_yticklabels([s[0] for s in subs], fontsize=7.4)
    ax1.set_xlim(-14.5, 42.5)
    ax1.set_xlabel("アメ獲得量の単体変化率（%）")
    ax1.set_title("(a) 単体サブスキル効果（SLv1基準）", fontsize=8.8, pad=6)

    T = json.load(open(SIM_DIR / "candy_table.json"))
    NAME_JP = {"HSM": "おてスピM", "HB": "おてボ", "STS": "スキS", "HSS": "おてスピS", "INL": "所持L"}
    GOOD = ["HSM", "HB", "STS", "HSS", "INL"]
    best = T["Charge Strength S (Random)|" + ",".join(sorted(["HSM", "STM", "STS"]))]
    rows = []
    for a, b in itertools.combinations(sorted(GOOD), 2):
        k = "Charge Strength S (Random)|" + ",".join(sorted(["STM", a, b]))
        rows.append((T[k], 100.0 * T[k] / best, f"スキM＋{NAME_JP[a]}＋{NAME_JP[b]}"))
    rows.sort()

    y2 = np.arange(len(rows))
    for yi, (c, pct, lbl) in enumerate(rows):
        is_top = abs(pct - 100.0) < 0.05
        is_hb = "おてボ" in lbl
        fc = "#1f2937" if is_top else ("white" if is_hb else "#d4d4d8")
        ht = "///" if (not is_top and is_hb) else None
        ax2.barh(yi, c, height=0.60, facecolor=fc, edgecolor="black", hatch=ht, linewidth=0.8)
        ax2.text(c + 0.20, yi, f"{c:.2f} ({pct:.1f}%)", va="center", ha="left", fontsize=7.0)

    ax2.axvline(best * 0.88, color="#555555", linestyle=":", linewidth=0.9)
    ax2.set_yticks(y2)
    ax2.set_yticklabels([r[2] for r in rows], fontsize=7.1)
    ax2.set_xlim(0, 18.2)
    ax2.set_xlabel("アメ獲得量（個/日，SLv8・FB0%・リボン0）")
    ax2.set_title("(b) 実用ライン全10構成（理想比88〜100%）", fontsize=8.8, pad=6)

    for ax in (ax1, ax2):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="x", linestyle=":", linewidth=0.5, color="#cccccc")
        ax.set_axisbelow(True)

    _save_both(fig, out_dir, "fig3_subskills_bw")


def make_fig4_candy_growth(out_dir: Path):
    """Fig 4: Apples-to-apples per-member candy supply multiplier & member growth speed boost."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.65),
                                   gridspec_kw={"width_ratios": [1.10, 1.0], "wspace": 0.28})

    # Left: Per-member daily candy (consistent 1-member denominator: pickup 2.00/day + Mew 1/5)
    modes = ["アメ拾い\nのみ", "エナチャS\n習得直後\n(8.00/日)", "実用下限\n(88%)\n(11.75/日)", "Lv60理想\n完成\n(13.34/日)"]
    pick_per = np.array([2.00, 2.00, 2.00, 2.00])
    mew_per = np.array([0.0, 1.60, 2.35, 2.67])

    x1 = np.arange(len(modes))
    ax1.bar(x1, pick_per, width=0.54, facecolor="#d4d4d8", edgecolor="black", linewidth=0.85,
            label="おてつだいアメ拾い（2.00個/日/匹）")
    ax1.bar(x1, mew_per, bottom=pick_per, width=0.54, facecolor="#1f2937", edgecolor="black", linewidth=0.85,
            label="ミュウ配分（全体の1/5/日/匹）")

    for xi, (pk, mw) in enumerate(zip(pick_per, mew_per)):
        tot = pk + mw
        ratio = tot / pk
        if mw > 0:
            ax1.text(xi, tot + 0.14, f"{tot:.2f}個/日\n({ratio:.2f}倍)", ha="center", va="bottom",
                     fontsize=7.2, fontweight="bold")
        else:
            ax1.text(xi, tot + 0.14, "2.00個/日\n(1.00倍)", ha="center", va="bottom", fontsize=7.2)

    ax1.set_xticks(x1)
    ax1.set_xticklabels(modes, fontsize=7.1)
    ax1.set_ylim(0, 6.4)
    ax1.set_ylabel("メンバー1匹あたり受取アメ（個/日）")
    ax1.set_title("(a) 1匹あたりアメ供給倍率（5枠均等）", fontsize=8.8, pad=6)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.95, fontsize=6.9)

    # Right: Growth speed boost per member (Sleep EXP 113.3 + pickup 2.00/day baseline)
    bands = ["Lv1〜24\n(40 EXP/個)", "Lv25〜29\n(35 EXP/個)", "Lv30以上\n(25 EXP/個)"]
    x2 = np.arange(len(bands))
    w = 0.34
    set_only = [33.1, 30.6, 24.5]
    completed = [55.2, 50.9, 40.8]

    ax2.bar(x2 - w / 2, set_only, width=w, facecolor="#d4d4d8", edgecolor="black", linewidth=0.85, label="エナチャS習得時点（8.00個/日）")
    ax2.bar(x2 + w / 2, completed, width=w, facecolor="#1f2937", edgecolor="black", linewidth=0.85, label="Lv60理想完成時点（13.34個/日）")

    for xi, (v1, v2) in enumerate(zip(set_only, completed)):
        ax2.text(xi - w / 2, v1 + 1.1, f"+{v1:.1f}%", ha="center", va="bottom", fontsize=7.3)
        ax2.text(xi + w / 2, v2 + 1.1, f"+{v2:.1f}%", ha="center", va="bottom", fontsize=7.3, fontweight="bold")

    ax2.set_xticks(x2)
    ax2.set_xticklabels(bands, fontsize=7.6)
    ax2.set_ylim(0, 68)
    ax2.set_ylabel("1匹あたり育成速度向上率（%）")
    ax2.set_title("(b) 睡眠EXP＋アメ拾い基準の育成加速", fontsize=8.8, pad=6)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=6.9)

    for ax in (ax1, ax2):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", linestyle=":", linewidth=0.5, color="#cccccc")
        ax.set_axisbelow(True)

    _save_both(fig, out_dir, "fig4_candy_growth_bw")


def make_fig5_timelines(out_dir: Path):
    """Fig 5: Years to seed-count milestones (median & p90, assuming slot Lv & SLv.8 met)."""
    rows = [
        ("① 実運用開始\n（エナチャSのみ）", 6/6, 10/6, 6/4, 10/4),
        ("② 実用B・銀あり\n（Lv70・スキM+良2）", 2.3, 3.8, 3.5, 5.8),
        ("③ 実用A・銀あり\n（Lv60・スキM+良2）", 2.5, 4.0, 3.8, 6.0),
        ("④ 旧実用・銀あり\n（おてスピM+スキM+良1）", 2.7, 4.5, 4.0, 6.8),
        ("⑤ 理想・銀あり\n（Lv60・おてスピM+スキM+スキS）", 4.2, 7.8, 6.2, 11.8),
        ("⑥ 5枠Candy Mew\n（Lv80・サブ5枠一致）", 31/6, 52/6, 31/4, 52/4),
        ("⑦ 完璧なミュウ\n（Lv80・5枠+食材3枠一致）", 50/6, 75/6, 50/4, 75/4),
    ][::-1]

    y = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(7.0, 4.0))

    for yi, (lbl, m6, p6, m4, p4) in enumerate(rows):
        ax.plot([m6, p6], [yi + 0.15, yi + 0.15], color="black", linewidth=2.0, zorder=3)
        ax.scatter([m6], [yi + 0.15], color="black", s=38, zorder=4,
                   label=("年6個ペース（中央値—p90）" if yi == len(rows) - 1 else None))
        ax.scatter([p6], [yi + 0.15], color="black", marker="|", s=70, zorder=4)
        ax.text(p6 + 0.25, yi + 0.15, f"{m6:.1f}年 (p90: {p6:.1f})", va="center", ha="left", fontsize=7.1, fontweight="bold")

        ax.plot([m4, p4], [yi - 0.15, yi - 0.15], color="#777777", linestyle="--", linewidth=1.6, zorder=2)
        ax.scatter([m4], [yi - 0.15], facecolor="white", edgecolor="#555555", linewidth=1.1, s=36, zorder=4,
                   label=("年4個・最安「ポケ最大2枚」(中央値—p90)" if yi == len(rows) - 1 else None))
        ax.scatter([p4], [yi - 0.15], color="#777777", marker="|", s=65, zorder=4)
        ax.text(p4 + 0.25, yi - 0.15, f"{m4:.1f}年 (p90: {p4:.1f})", va="center", ha="left", fontsize=6.9, color="#444444")

    ax.axvline(22.7, color="#999999", linestyle=":", linewidth=1.0)
    ax.text(22.4, 0.55, "Ben無サブレ基準\n(約22.2〜23年)", ha="right", va="bottom", fontsize=6.9, color="#555555",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))

    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows], fontsize=7.4)
    ax.set_xlim(0, 24.5)
    ax.set_xlabel("到達までの年数（年12回遭遇基準；SLv.8・育成前提）")
    ax.legend(loc="upper right", frameon=True, framealpha=0.95, fontsize=7.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", linewidth=0.5, color="#cccccc")
    ax.set_axisbelow(True)

    _save_both(fig, out_dir, "fig5_timelines_bw")


def make_fig6_biscuit_frontier(out_dir: Path):
    """Fig 6: Exact MDP efficiency frontier (SP/yr vs seeds/yr) showing MDP dominance over heuristics."""
    sys.path.insert(0, str(SIM_DIR))
    import biscuit_mdp as m

    lams = [100, 200, 300, 500, 800, 1200, 1600, 2000, 2500, 3000, 4000, 5000, 6500, 8000, 12000, 20000]
    m.ENC_PER_YEAR = 12
    m.FULL = 0.25

    m.SAFE = 3
    rows_s3, _ = m.frontier("Prem_SP", lams)
    m.SAFE = 1
    rows_s1, _ = m.frontier("Prem_SP", lams)

    fig, ax = plt.subplots(figsize=(7.0, 4.0))

    x_s3 = [r[2] for r in rows_s3]
    y_s3 = [r[1] for r in rows_s3]
    x_s1 = [r[2] for r in rows_s1]
    y_s1 = [r[1] for r in rows_s1]

    ax.plot(x_s3, y_s3, "-o", color="black", markersize=4.0, linewidth=1.6,
            label="MDP最適フロンティア（著者前提 SAFE=3）", zorder=3)
    ax.plot(x_s1, y_s1, "--s", color="#666666", markersize=3.4, linewidth=1.2,
            label="MDP最適フロンティア（通常満腹25% SAFE=1）", zorder=2)

    pts = [
        (0, 3.00, "ボーナス+のみ\n(0 SP / 3.00個)", (1050, 2.82), "left", "o", "white"),
        (160, 4.00, "最安簡易：未達時ポケ最大2枚\n(160 SP / 4.00個)", (1250, 3.72), "left", "^", "black"),
        (5124, 6.23, "MDP最適 (λ=5,000, SAFE=3)\n(5,124 SP / 6.23個)", (3100, 6.72), "center", "*", "black"),
        (7320, 6.00, "簡易規則：残りに合わせる\n(7,320 SP / 6.00個)", (6500, 5.18), "center", "D", "white"),
        (9600, 6.00, "プレパス+S2枚固定(13FP)\n(9,600 SP / 6.00個)", (8600, 4.72), "center", "X", "#666666"),
        (9600, 4.00, "Ben原案：S2枚+自動3(9FP)\n(9,600 SP / 4.00個)", (8400, 3.55), "center", "v", "#666666"),
    ]
    for px, py, txt, xy_t, ha, mk, mfc in pts:
        sz = 95 if mk == "*" else 52
        ax.scatter([px], [py], marker=mk, s=sz, facecolor=mfc, edgecolor="black", linewidth=1.05, zorder=5)
        ax.annotate(txt, xy=(px, py), xytext=xy_t, textcoords="data",
                    ha=ha, va="center", fontsize=7.0,
                    arrowprops=dict(arrowstyle="-", color="#444444", lw=0.75),
                    bbox=dict(facecolor="white", edgecolor="#bbbbbb", linewidth=0.5, pad=1.6), zorder=6)

    ax.set_xlim(-400, 10700)
    ax.set_ylim(2.40, 7.25)
    ax.set_xlabel("年間スリープポイント消費量（SP/年，年12回遭遇基準；サブレ費のみ）")
    ax.set_ylabel("年間たね獲得数（個/年）")
    ax.legend(loc="lower right", frameon=True, framealpha=0.95, fontsize=7.1)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle=":", linewidth=0.5, color="#cccccc")
    ax.set_axisbelow(True)

    _save_both(fig, out_dir, "fig6_biscuit_frontier_bw")


def generate_all_figures(out_dir: Path = FIG_DIR):
    make_fig1_skills(out_dir)
    make_fig2_comparison(out_dir)
    make_fig3_subskills(out_dir)
    make_fig4_candy_growth(out_dir)
    make_fig5_timelines(out_dir)
    make_fig6_biscuit_frontier(out_dir)


if __name__ == "__main__":
    generate_all_figures(FIG_DIR)
    print(f"Generated 6 monochrome figures (PDF+SVG) in {FIG_DIR}")
