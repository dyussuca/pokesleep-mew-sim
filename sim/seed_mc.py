"""Eureka-seed Monte Carlo for Mew subskills (Lv60 = 3 slots). Rules: 17 subs, equal prob,
no duplicates across slots, current value excluded (EXCL_CURRENT), slots unlock in order.
Silver seed: upgrades one random eligible S (target not already present); applied only if every
possible outcome is non-worse and at least one improves."""
import random, sys, statistics as st
SUBS = ["BFS","DSB","ERB","HB","REB","SLM","SEB","HSM","IFM","INL","INM","SLS","STM","HSS","IFS","INS","STS"]
UP = {"HSS":"HSM","STS":"STM","IFS":"IFM","INS":"INM","INM":"INL","SLS":"SLM"}
TARGETS = {
 "T1_ideal": [{"HSM"},{"STM"},{"STS"}],
 "T2_practical": [{"HSM"},{"STM"},{"STS","HSS","INL","HB","INM"}],
 "T3_core2": [{"HSM"},{"STM"}],
 "T4_STM": [{"STM"}],
}
def score(slots, groups):
    # max matching of distinct slot values to groups (tiny brute force)
    vals = [v for v in slots if v]
    best = 0
    def rec(i, used, s):
        nonlocal best
        if i == len(groups): best = max(best, s); return
        rec(i+1, used, s)
        for j,v in enumerate(vals):
            if j not in used and v in groups[i]: rec(i+1, used|{j}, s+1)
    rec(0, frozenset(), 0); return best
def silver_variants(slots):
    present = set(v for v in slots if v)
    elig = [i for i,v in enumerate(slots) if v in UP and UP[v] not in present]
    out = []
    for i in elig:
        s2 = list(slots); s2[i] = UP[slots[i]]; out.append(s2)
    return out
def apply_silver(slots, groups, cnt):
    while True:
        base = score(slots, groups); vs = silver_variants(slots)
        if not vs: return slots, cnt
        sc = [score(v, groups) for v in vs]
        if min(sc) >= base and max(sc) > base:
            slots = random.choice(vs); cnt += 1
        else: return slots, cnt
def eff(slots, groups, silver):
    if not silver: return score(slots, groups)
    vs = silver_variants(slots); base = score(slots, groups)
    sc = [score(v, groups) for v in vs]
    return max([base] + sc) if (sc and min(sc) >= base) else base
def run(groups, silver, excl=True, cap=2000):
    slots = ["SLM", None, None]; seeds = 0; sil = 0; need = len(groups)
    while seeds < cap:
        if silver: slots, sil = apply_silver(slots, groups, sil)
        if score(slots, groups) >= need: return seeds, sil
        if None in slots: i = slots.index(None)
        else:
            cur = score(slots, groups)
            junk = [i for i in range(3) if score(slots[:i]+[None]+slots[i+1:], groups) == cur]
            i = random.choice(junk)
        others = set(v for j,v in enumerate(slots) if j != i and v)
        cand = [s for s in SUBS if s not in others and not (excl and s == slots[i])]
        r = random.choice(cand); seeds += 1
        new = list(slots); new[i] = r
        if slots[i] is None or eff(new, groups, silver) > eff(slots, groups, silver): slots = new
    return seeds, sil
if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    random.seed(42)
    for name, g in TARGETS.items():
        for silver in (False, True):
            res = [run(g, silver) for _ in range(N)]
            s = sorted(x[0] for x in res); q = lambda p: s[int(p*(N-1))]
            print(f"{name:13s} silver={'Y' if silver else 'N'}  mean={st.mean(s):6.2f} median={q(.5)} p25={q(.25)} p75={q(.75)} p90={q(.9)} p99={q(.99)}  silver_used={st.mean(x[1] for x in res):.2f}")
