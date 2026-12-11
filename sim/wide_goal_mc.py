"""Practical Mew goal targets: Skill Trigger M + any good subskills (HSM, HB, STS, HSS, INL).
Uses ingredient_mc.sub_seeds (seed_mc rules generalised to K slots, silver seeds allowed)."""
import random, json, os, itertools, statistics as st, sys
sys.path.insert(0, os.path.dirname(__file__))
import ingredient_mc as im, seed_mc as sm

GOOD = {"HSM", "HB", "STS", "HSS", "INL"}
GOALS = {
    "A Lv60(3-slot): STM + 2 good": ([{"STM"}, GOOD, GOOD], 3),
    "B Lv70(4-slot): STM + 2 good (any 4th)": ([{"STM"}, GOOD, GOOD], 4),
    "C Lv70(4-slot): STM + 3 good": ([{"STM"}, GOOD, GOOD, GOOD], 4),
    "Legacy T2 Lv60: HSM + STM + 1 candidate": ([{"HSM"}, {"STM"}, {"STS", "HSS", "INL", "HB", "INM"}], 3),
}

def q(x, p):
    x = sorted(x)
    return x[int(p * (len(x) - 1))]

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    random.seed(33)
    for name, (g, k) in GOALS.items():
        for silver in (False, True):
            subs = [im.sub_seeds(g, k, silver) for _ in range(N)]
            tot = [s + random.randint(1, 11) for s in subs]
            m, p9 = q(tot, .5), q(tot, .9)
            tag = "silver" if silver else "no-silver"
            print(f"{name:40s} [{tag:9s}]: sub med {q(subs,.5)} p90 {q(subs,.9)} | total med {m} p90 {p9} | 4/yr {m/4:.1f}yr(p90 {p9/4:.1f}) 6/yr {m/6:.1f}yr(p90 {p9/6:.1f})")

    # Performance spread of goal-A configs (Lv60, SLv8, CSR), from candy_table.json
    T = json.load(open(os.path.join(os.path.dirname(__file__), "candy_table.json")))
    rows = []
    for a, b in itertools.combinations(sorted(GOOD), 2):
        key = "Charge Strength S (Random)|" + ",".join(sorted(["STM", a, b]))
        rows.append((T[key], a, b))
    rows.sort(reverse=True)
    best = T["Charge Strength S (Random)|" + ",".join(sorted(["HSM", "STM", "STS"]))]
    print("\nCandy/day across Goal-A combinations (Lv60, SLv8, Charge Strength S Random):")
    for v, a, b in rows:
        print(f"  STM + {a} + {b}: {v:.2f} ({100*v/best:.1f}% of ideal)")
