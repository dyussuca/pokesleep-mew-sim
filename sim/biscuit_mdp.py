"""Exact biscuit policy analysis for Mew (average-reward MDP, no crits / no hunger).

Encounter (one per GSD, ENC_PER_YEAR per year):
  1. auto +3 FP. If FP reaches 25 -> 1 seed, FP=0, encounter ends (Mew befriended, leaves).
  2. bonus biscuit (F2P 3 / Premium 4), never a fullness check (1st biscuit). 25 -> seed, ends.
  3. optional extra biscuits one at a time; each is a 2nd+ biscuit: FP added, then fullness
     check with prob FULL (full -> encounter ends). 25 -> seed, ends. Excess FP is lost.
FP carries over between encounters.
Objective for a price lam (currency per seed): maximise seeds - cost/lam per encounter.
"""
import itertools, sys

FULL = 0.25
ENC_PER_YEAR = 12

SCENARIOS = {
    # name: (bonus FP, {item: (FP, cost)}, currency)
    "F2P_SP": (3, {"poke150": (1, 150)}, "SP"),
    "Prem_SP": (4, {"poke10": (1, 10), "poke150": (1, 150), "super400": (3, 400)}, "SP"),
    "F2P_dia": (3, {"poke60": (1, 60), "super200": (3, 200), "hyper400": (5, 400)}, "dia"),
    "Prem_dia": (4, {"poke60": (1, 60), "super200": (3, 200), "hyper400": (5, 400)}, "dia"),
}
PREM_POKE10_CAP = 10
SAFE = 1  # biscuits (incl. bonus) that never trigger fullness; GSD assumption = 3  # premium exchange Poke biscuits per month (1 encounter/month)


def solve(bonus, items, lam, iters=4000):
    """relative value iteration. returns gain g (net reward / encounter), policy W-actions, V"""
    V = [0.0] * 25
    for _ in range(iters):
        # within-encounter values W(x): x = FP after bonus (<25), Mew not full
        W = [0.0] * 25
        act = [None] * 25
        for x in range(24, -1, -1):
            best, ba = V[x], None  # stop: carry x to next encounter
            for name, (pts, cost) in items.items():
                y = x + pts
                val = -cost / lam + (1 + V[0] if y >= 25 else FULL * V[y] + (1 - FULL) * W[y])
                if val > best + 1e-12:
                    best, ba = val, name
            W[x], act[x] = best, ba
        newV = [0.0] * 25
        for s in range(25):
            a = s + 3
            if a >= 25:
                newV[s] = 1 + V[0]
                continue
            b = a + bonus
            newV[s] = 1 + V[0] if b >= 25 else W[b]
        g = newV[0] - V[0]
        V = [v - newV[0] for v in newV]
    return g, act, V


def evaluate(bonus, items, act):
    """exact stationary evaluation of a policy act[x] (None=stop): seeds/enc, cost/enc, item use"""
    # transition over start-of-encounter states, tracking expected seeds/cost
    import numpy as np
    n = 25
    P = np.zeros((n, n)); seed = np.zeros(n); cost = np.zeros(n); use = {k: np.zeros(n) for k in items}
    for s in range(n):
        a = s + 3
        if a >= 25:
            P[s, 0] = 1; seed[s] = 1; continue
        b = a + bonus
        if b >= 25:
            P[s, 0] = 1; seed[s] = 1; continue
        # follow policy from b with fullness branching
        stack = [(b, 1.0)]
        while stack:
            x, pr = stack.pop()
            it = act[x]
            if it is None:
                P[s, x] += pr; continue
            pts, c = items[it]
            cost[s] += pr * c; use[it][s] += pr
            y = x + pts
            if y >= 25:
                P[s, 0] += pr; seed[s] += pr; continue
            P[s, y] += pr * FULL
            stack.append((y, pr * (1 - FULL)))
    # stationary distribution
    w, v = np.linalg.eig(P.T)
    pi = np.real(v[:, np.argmin(abs(w - 1))]); pi = pi / pi.sum()
    return float(pi @ seed), float(pi @ cost), {k: float(pi @ u) for k, u in use.items()}


def describe(act, bonus):
    """compact policy string: from each reachable post-bonus FP, the planned (non-full) sequence"""
    out = []
    for s in range(25):
        x = s + 3 + bonus
        if s + 3 >= 25 or x >= 25:
            continue
        seq = []
        while x < 25 and act[x]:
            seq.append(act[x]); x += {"poke10": 1, "poke150": 1, "poke60": 1, "super400": 3, "super200": 3, "hyper400": 5}[act[x]]
        out.append(f"{s}:{'+'.join(seq) if seq else '-'}")
    return " ".join(out)


def named_policy(kind, bonus, items):
    """fixed comparison policies -> act table"""
    act = [None] * 25
    for x in range(25):
        need = 25 - x
        if kind == "bonus_only":
            continue
        if kind == "ben_super2":  # Ben: two Great (Super) biscuits every encounter, whatever the FP
            act[x] = None  # handled via sequence below
    return act


def eval_sequence(bonus, items, seq_fn):
    """evaluate 'fixed sequence chosen at encounter start' policies exactly (seq depends on post-bonus FP)"""
    import numpy as np
    n = 25
    P = np.zeros((n, n)); seed = np.zeros(n); cost = np.zeros(n)
    for s in range(n):
        a = s + 3
        if a >= 25: P[s, 0] = 1; seed[s] = 1; continue
        b = a + bonus
        if b >= 25: P[s, 0] = 1; seed[s] = 1; continue
        seq = seq_fn(b)
        x, pr = b, 1.0
        ended = False
        for k, it in enumerate(seq):
            pts, c = items[it]
            cost[s] += pr * c
            x += pts
            if x >= 25:
                P[s, 0] += pr; seed[s] += pr; ended = True; break
            f = FULL if k + 2 > SAFE else 0.0
            P[s, x] += pr * f; pr *= (1 - f)
        if not ended:
            P[s, x] += pr
    w, v = np.linalg.eig(P.T)
    pi = np.real(v[:, np.argmin(abs(w - 1))]); pi = pi / pi.sum()
    return float(pi @ seed), float(pi @ cost)


CAPS = {"poke10": 10, "super400": 5, "hyper400": 5}  # per month = per encounter


def solve_capped(bonus, items, lam, iters=1500):
    """VI with per-encounter purchase caps; inner state = (x, counts of capped items)"""
    from functools import lru_cache
    capped = [k for k in items if k in CAPS]
    V = [0.0] * 25
    for _ in range(iters):
        @lru_cache(maxsize=None)
        def W(x, cnt, n=1):
            best, ba = V[x], None
            for name, (pts, cost) in items.items():
                c2 = cnt
                if name in capped:
                    i = capped.index(name)
                    if cnt[i] >= CAPS[name]:
                        continue
                    c2 = cnt[:i] + (cnt[i] + 1,) + cnt[i + 1:]
                y = x + pts
                f = FULL if n + 1 > SAFE else 0.0
                val = -cost / lam + (1 + V[0] if y >= 25 else f * V[y] + (1 - f) * W(y, c2, n + 1)[0])
                if val > best + 1e-12:
                    best, ba = val, name
            return best, ba
        z = tuple(0 for _ in capped)
        newV = []
        for s_ in range(25):
            a = s_ + 3
            if a >= 25 or a + bonus >= 25:
                newV.append(1 + V[0]); continue
            newV.append(W(a + bonus, z)[0])
        # damped (aperiodicity transform) relative value iteration
        V = [0.5 * v + 0.5 * (nv - newV[0]) for v, nv in zip(V, newV)]
    return W, capped, V


def eval_capped(bonus, items, W, capped):
    import numpy as np
    n = 25; P = np.zeros((n, n)); seed = np.zeros(n); cost = np.zeros(n); use = {k: np.zeros(n) for k in items}
    plans = {}
    for s_ in range(n):
        a = s_ + 3
        if a >= 25 or a + bonus >= 25:
            P[s_, 0] = 1; seed[s_] = 1; continue
        stack = [(a + bonus, tuple(0 for _ in capped), 1.0, [], 1)]
        while stack:
            x, cnt, pr, path, n = stack.pop()
            it = W(x, cnt, n)[1]
            if it is None:
                P[s_, x] += pr
                if s_ not in plans: plans[s_] = path
                continue
            pts, c = items[it]; cost[s_] += pr * c; use[it][s_] += pr
            if it in capped:
                i = capped.index(it); cnt = cnt[:i] + (cnt[i] + 1,) + cnt[i + 1:]
            y = x + pts
            if y >= 25:
                P[s_, 0] += pr; seed[s_] += pr
                if s_ not in plans: plans[s_] = path + [it]
                continue
            f = FULL if n + 1 > SAFE else 0.0
            if f: P[s_, y] += pr * f
            stack.append((y, cnt, pr * (1 - f), path + [it], n + 1))
    w, v = np.linalg.eig(P.T); pi = np.real(v[:, np.argmin(abs(w - 1))]); pi = pi / pi.sum()
    return float(pi @ seed), float(pi @ cost), {k: float(pi @ u) for k, u in use.items()}, plans, pi


ABBR = {"poke10": "P", "poke150": "p", "poke60": "P", "super400": "S", "super200": "S", "hyper400": "H"}


def frontier(scen, lams):
    bonus, items, cur = SCENARIOS[scen]
    rows, seen = [], set()
    for lam in lams:
        W, capped, V = solve_capped(bonus, items, lam)
        se, co, use, plans, pi = eval_capped(bonus, items, W, capped)
        key = (round(se, 4), round(co, 1))
        if key in seen: continue
        seen.add(key)
        top = sorted(((pi[s_], s_) for s_ in plans), reverse=True)[:4]
        pl = " ".join(f"{s_}:{''.join(ABBR[i] for i in plans[s_]) or '-'}" for _, s_ in sorted(top, key=lambda t: t[1]))
        rows.append((lam, se * ENC_PER_YEAR, co * ENC_PER_YEAR, {k: v * ENC_PER_YEAR for k, v in use.items() if v > 1e-9}, pl))
    return rows, cur


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "capped":
    lams = [100, 200, 300, 500, 800, 1200, 1600, 2000, 2500, 3000, 4000, 5000, 6500, 8000, 12000, 20000]
    for scen in SCENARIOS:
        rows, cur = frontier(scen, lams)
        print(f"=== {scen} ===")
        for lam, se, co, use, pl in rows:
            print(f"lam {lam:6d}: seeds/yr {se:5.2f}  cost/yr {co:7.0f} {cur}  use {' '.join(f'{k}={v:.1f}' for k,v in use.items())}  plan[{pl}]")
    sys.exit()

if __name__ == "__main__":
    print(f"FULL={FULL}  encounters/yr={ENC_PER_YEAR}  (no crit, no hunger)\n")
    for scen, (bonus, items, cur) in SCENARIOS.items():
        print(f"=== {scen} (bonus {bonus}, currency {cur}) ===")
        seen = set()
        for lam in [1, 50, 100, 150, 200, 300, 400, 600, 800, 1000, 1500, 2000, 3000, 5000, 8000, 12000, 20000, 50000]:
            g, act, V = solve(bonus, items, lam)
            key = tuple(act)
            if key in seen:
                continue
            seen.add(key)
            se, co, use = evaluate(bonus, items, act)
            uses = " ".join(f"{k}={v*ENC_PER_YEAR:.1f}" for k, v in use.items() if v > 1e-9)
            print(f"lam>={lam:6d} {cur}/seed: seeds/yr={se*ENC_PER_YEAR:5.2f} cost/yr={co*ENC_PER_YEAR:7.0f} {cur}  [{uses}]")
            print(f"           policy(startFP:extras) {describe(act, bonus)}")
        print()
    # named comparisons (exact)
    print("=== named policies (exact Markov) ===")
    for scen in ("F2P_SP", "Prem_SP", "F2P_dia", "Prem_dia"):
        bonus, items, cur = SCENARIOS[scen]
        cands = {"bonus_only": lambda b: []}
        if "super400" in items:
            cands["ben_super2"] = lambda b: ["super400", "super400"]
            cands["super1"] = lambda b: ["super400"]
        if "super200" in items:
            cands["ben_super2"] = lambda b: ["super200", "super200"]
            cands["hyper1"] = lambda b: ["hyper400"]
            cands["hyper2"] = lambda b: ["hyper400", "hyper400"]
        p = "poke10" if "poke10" in items else ("poke60" if "poke60" in items else "poke150")
        cands["poke_topup<=4"] = lambda b, p=p: [p] * (25 - b) if 25 - b <= 4 else []
        for nm, fn in cands.items():
            se, co = eval_sequence(bonus, items, fn)
            print(f"{scen:8s} {nm:14s}: seeds/yr={se*ENC_PER_YEAR:5.2f} cost/yr={co*ENC_PER_YEAR:7.0f} {cur}")
