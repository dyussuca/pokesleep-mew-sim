"""Which to roll first: main skill (target Charge Strength S (Random)) or subskills?
Seeds arrive at a constant rate RATE/year (seed k at time k/RATE). Mew Lv60 (3 slots), SLv8.
Candy/day for every (skill, subskill set) comes from nitoyon (candy_table.json, mew_candy_table.ts).
Subskill rolling = seed_mc rules (target T2 practical, silver seeds allowed).
Policies:
  A  main first, then subskills
  B  subskills first (until T2 done), then main
  C  subskills until Skill Trigger M is secured, then main, then the rest
"""
import json, random, statistics as st, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import seed_mc as sm

TABLE = json.load(open(os.path.join(os.path.dirname(__file__), "candy_table.json")))
G = sm.TARGETS["T2_practical"]


def candy(main_ok, slots):
    sk = "Charge Strength S (Random)" if main_ok else "Metronome"
    return TABLE[f"{sk}|{','.join(sorted(v for v in slots if v))}"]


def sub_step(slots, silver=True):
    """one seed on subskills (seed_mc greedy). returns new slots"""
    if silver:
        slots, _ = sm.apply_silver(slots, G, 0)
    if None in slots:
        i = slots.index(None)
    else:
        cur = sm.score(slots, G)
        junk = [i for i in range(3) if sm.score(slots[:i] + [None] + slots[i + 1:], G) == cur]
        i = random.choice(junk)
    others = set(v for j, v in enumerate(slots) if j != i and v)
    cand = [s for s in sm.SUBS if s not in others and s != slots[i]]
    new = list(slots); new[i] = random.choice(cand)
    if slots[i] is None or sm.eff(new, G, silver) > sm.eff(slots, G, silver):
        slots = new
    if silver:
        slots, _ = sm.apply_silver(slots, G, 0)
    return slots


def run(policy, rate, horizon):
    slots = ["SLM", None, None]
    locked = 11; main_ok = False
    t, total, seeds = 0.0, 0.0, 0
    dt = 1.0 / rate
    done_t = None
    has_stm = lambda s: "STM" in s
    while t < horizon:
        # accrue candy until the next seed
        total += candy(main_ok, slots) * 365 * min(dt, horizon - t)
        t += dt
        if t >= horizon:
            break
        subs_done = sm.score(slots, G) >= len(G)
        if main_ok and subs_done:
            if done_t is None: done_t = t
            continue
        if policy == "A": roll_main = not main_ok
        elif policy == "B": roll_main = subs_done
        else: roll_main = (not main_ok) and (has_stm(slots) or subs_done)
        if roll_main and not main_ok:
            if random.random() < 1.0 / locked: main_ok = True
            else: locked -= 1
        else:
            slots = sub_step(slots)
            if sm.score(slots, G) >= len(G) and main_ok and done_t is None: done_t = t
    return total, done_t if done_t is not None else float("inf")


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    for rate in (4.0, 6.0):
        for H in (3, 5, 10):
            random.seed(1)
            res = {p: [run(p, rate, H) for _ in range(N)] for p in "ABC"}
            line = " | ".join(f"{p}: candy {st.mean(x[0] for x in r):7.0f}" for p, r in res.items())
            print(f"rate {rate}/yr  horizon {H}y  {line}")
        random.seed(2)
        for p in "ABC":
            d = sorted(run(p, rate, 40)[1] for _ in range(N))
            print(f"   rate {rate} policy {p}: completion median {d[N//2]:.2f}y p90 {d[int(.9*N)]:.2f}y")
