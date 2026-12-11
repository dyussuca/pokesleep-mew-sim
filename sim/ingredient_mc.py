"""Appendix: seeds needed for an exact ingredient layout, and for Ben-style 'perfect' Mew.
Ingredient rules: slots 1/2 have 7 candidates (no tail), slot 3 has 8 (tail allowed);
the current value of the slot is excluded on reroll (pokemongo-raku post156063); other slots
do not restrict (wiki comment: slot 2 can equal slot 1). Slot 3 starts locked (first roll = unlock, 1/8).
Initial: slot1 egg, slot2 herb.
Subskills: seed_mc rules generalised to K slots (K=3 Lv60, K=5 Lv80/Ben).
"""
import random, statistics as st, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import seed_mc as sm

ING12 = ["leek", "egg", "herb", "sausage", "oil", "soy", "avocado"]
ING3 = ING12 + ["tail"]


def ing_seeds(target):
    cur = ["egg", "herb", None]; n = 0
    for i, pool in ((0, ING12), (1, ING12), (2, ING3)):
        while cur[i] != target[i]:
            cand = [x for x in pool if x != cur[i]]
            cur[i] = random.choice(cand); n += 1
    return n


def sub_seeds(groups, k, silver):
    slots = ["SLM"] + [None] * (k - 1); seeds = 0; need = len(groups)
    while True:
        if silver: slots, _ = sm.apply_silver(slots, groups, 0)
        if sm.score(slots, groups) >= need: return seeds
        if None in slots: i = slots.index(None)
        else:
            cur = sm.score(slots, groups)
            junk = [i for i in range(k) if sm.score(slots[:i] + [None] + slots[i + 1:], groups) == cur]
            i = random.choice(junk)
        others = set(v for j, v in enumerate(slots) if j != i and v)
        cand = [s for s in sm.SUBS if s not in others and s != slots[i]]
        new = list(slots); new[i] = random.choice(cand); seeds += 1
        if slots[i] is None or sm.eff(new, groups, silver) > sm.eff(slots, groups, silver): slots = new


def q(xs, p): xs = sorted(xs); return xs[int(p * (len(xs) - 1))]


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    random.seed(9)
    # example exact layouts
    for name, tgt in {"egg/herb/tail (keep A,B; tail)": ["egg", "herb", "tail"],
                      "soy/soy/sausage": ["soy", "soy", "sausage"],
                      "any specific, both A,B changed": ["sausage", "soy", "tail"]}.items():
        xs = [ing_seeds(tgt) for _ in range(N)]
        print(f"ING {name:32s} mean {st.mean(xs):5.2f} median {q(xs,.5)} p90 {q(xs,.9)} p99 {q(xs,.99)}")
    L80 = [{"HSM"}, {"INL"}, {"STM"}, {"HSS"}, {"STS"}]
    L60 = [{"HSM"}, {"STM"}, {"STS"}]
    for label, groups, k in (("Lv60 3-slot ideal", L60, 3), ("Lv80 5-slot ideal", L80, 5)):
        for silver in (False, True):
            tot = []
            for _ in range(N // 4):
                tot.append(random.randint(1, 11) + sub_seeds(groups, k, silver) + ing_seeds(["sausage", "soy", "tail"]))
            print(f"PERFECT main+{label}+3 exact ingredients silver={'Y' if silver else 'N'}: mean {st.mean(tot):5.1f} median {q(tot,.5)} p90 {q(tot,.9)} p99 {q(tot,.99)} max {max(tot)}")
