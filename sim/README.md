# Reproduction Guide (`sim/`)

## 1. TypeScript Drivers (`nitoyon/pokesleep-tool`)
Baseline model: [`nitoyon/pokesleep-tool`](https://github.com/nitoyon/pokesleep-tool) commit `660dcbd` (2026-11-26).
Because these drivers import from `../src/util/...`, clone `nitoyon/pokesleep-tool` at commit `660dcbd` and copy `*.ts` into its `drivers/` directory:

```bash
git clone https://github.com/nitoyon/pokesleep-tool.git nt && cd nt && git checkout 660dcbd
npm install
mkdir -p drivers && cp /path/to/pokesleep-mew-sim/sim/*.ts drivers/
npx esbuild drivers/<name>.ts --bundle --platform=node --format=cjs --outfile=/tmp/<name>.cjs && node /tmp/<name>.cjs [args]
```

| Script | Purpose |
| :--- | :--- |
| `mew_candy.ts` | Exhaustive single- and multi-subskill search (`base` / `top <Lv> <baseSLv>`) |
| `mew_compare.ts` | Main-skill comparison across all 12 Versatile candidates + EXP conversion |
| `mew_vs_top.ts` | Cross-species comparison against top final evolutions across all 12 skill families |
| `mew_candy_table.ts` | Enumerates all 1,668 configurations (Lv60, up to 3 unlocked slots) into `candy_table.json` |
| `mew_vs_berry_ace.ts` | Neutral Meganium (SLv.3) vs Mew (SLv.8) comparison under FB 80% / Recipe Lv.70 / Ribbon 4 |
| `mew_bfs.ts` | Candy loss and total-strength trade-off when adopting Berry Finding S (BFS) |
| `mew_hb_ing.ts` | 3rd-slot Helping Speed S vs Inventory Up L tie-breaker by teammate HB count, plus ingredient layouts |

Shared Baseline Parameters: Lv.60, neutral nature (Quirky), 120-min awake tap interval, always energy >= 81, 2 teammate Helping Bonus holders, pity proc enabled. Baseline A uses FB 0% / Ribbon 0; Baseline B uses FB 80% / Recipe Lv.70 (+78%) / Ribbon 4.

## 2. Python Simulations (Standard Library + `numpy` for `biscuit_mdp.py`)
```bash
python3 seed_mc.py 20000        # Subskill Eureka Seed counts (seed=42)
python3 wide_goal_mc.py 20000   # Practical goal lines A/B/C and 10-config candy spread
python3 order_mc.py 3000        # Roll-order comparison A/B/C using candy_table.json
python3 biscuit_mdp.py capped   # Exact average-reward MDP & heuristic comparison
python3 ingredient_mc.py 20000  # Exact ingredient layout, Candy Mew (5-slot), & Ben's "Perfect Mew"
```

- For `biscuit_mdp.py`, `SAFE` denotes the number of safe biscuits (including the daily Bonus Biscuit) before fullness checks trigger (`SAFE=3` is the main thesis assumption based on the "rarely gets full" official GSD note; `SAFE=1` represents normal fullness). Override as: `python3 -c 'import biscuit_mdp as m; m.SAFE=3; m.frontier(...)'`.
- PRNG seeds are fixed per script so every reported figure and confidence interval reproduces deterministically.
