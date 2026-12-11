import { createStrengthParameter } from "../src/util/StrengthParameter";
import PokemonIv from "../src/util/PokemonIv";
import PokemonStrength from "../src/util/PokemonStrength";
import SubSkillList from "../src/util/SubSkillList";
import SubSkill from "../src/util/SubSkill";
import Nature from "../src/util/Nature";
import Energy, { NoTap } from "../src/util/Energy";
import { calculateHelpCount } from "../src/util/HelpCount";
import { getSkillSubValue, versatileSuccessRate } from "../src/util/MainSkill";

const SUBS = ["Berry Finding S","Dream Shard Bonus","Energy Recovery Bonus","Helping Bonus","Research EXP Bonus","Skill Level Up M","Sleep EXP Bonus","Helping Speed M","Ingredient Finder M","Inventory Up L","Inventory Up M","Skill Level Up S","Skill Trigger M","Helping Speed S","Ingredient Finder S","Inventory Up S","Skill Trigger S"];
const SKILLS: [string, string][] = [["Charge Strength S (Random)","6.40"],["Energizing Cheer S","4.39"],["Ingredient Magnet S","4.00"],["Energy for Everyone S","3.37"],["Berry Burst","2.84"]];
const param = createStrengthParameter({ helpBonusCount: 2, tapFrequencyAwake: 120, tapFrequencyAsleep: NoTap, isEnergyAlwaysFull: true, pityProc: true });

function evalMew(skill: string, level: number, baseSL: number, subs: string[]) {
  const keys = ["lv10","lv25","lv50","lv70","lv80"] as const;
  const props: any = {};
  subs.forEach((s, i) => props[keys[i]] = new SubSkill(s as any));
  const unlocked = subs.slice(0, level >= 80 ? 5 : level >= 70 ? 4 : level >= 50 ? 3 : level >= 25 ? 2 : 1);
  const slFinal = Math.min(8, baseSL + (unlocked.includes("Skill Level Up M") ? 2 : 0) + (unlocked.includes("Skill Level Up S") ? 1 : 0));
  const iv = new PokemonIv({ pokemonName: "Mew", level, skillLevel: slFinal, ingredient: "AAA", subSkills: new SubSkillList(props), nature: new Nature("Quirky" as any), versatileSkill: skill as any } as any);
  const st = new PokemonStrength(iv, param);
  const bonus = st.bonusEffects;
  const energy = new Energy(st.pokemonIv).calculate(param, bonus);
  const hc = calculateHelpCount(st.pokemonIv, param, energy, bonus, false);
  const sl = st.getSkillLevel();
  const candyPer = 1 + getSkillSubValue("Versatile" as any, sl) * versatileSuccessRate;
  return { skillCount: hc.skillCount, sl, candy: hc.skillCount * candyPer, rate: st.pokemonIv.skillRate };
}
function combos(arr: string[], k: number): string[][] {
  if (k === 0) return [[]]; const out: string[][] = [];
  arr.forEach((a, i) => combos(arr.slice(i + 1), k - 1).forEach(c => out.push([a, ...c]))); return out;
}
const mode = process.argv[2] ?? "top";
if (mode === "base") {
  for (const [sk, r] of SKILLS) for (const lv of [60, 80]) for (const b of [1, 3, 6]) {
    const x = evalMew(sk, lv, b, []); console.log(`${sk}(${r}) Lv${lv} baseSL${b}: skill/day=${x.skillCount.toFixed(3)} SL=${x.sl} candy/day=${x.candy.toFixed(3)}`);
  }
  // single-sub marginal, Lv60, CSR, baseSL1
  for (const [sk] of [SKILLS[0], SKILLS[2]]) { const b0 = evalMew(sk, 60, 1, []);
    for (const s of SUBS) { const x = evalMew(sk, 60, 1, [s]); console.log(`  single ${sk} +${s}: candy/day ${x.candy.toFixed(3)} (+${(100*(x.candy/b0.candy-1)).toFixed(1)}%) SL=${x.sl}`); } }
}
if (mode === "top") {
  const lv = Number(process.argv[3] ?? 60), k = lv >= 80 ? 5 : lv >= 70 ? 4 : 3, b = Number(process.argv[4] ?? 1);
  for (const [sk, r] of SKILLS) {
    const rows = combos(SUBS, k).map(c => ({ c, ...evalMew(sk, lv, b, c) })).sort((a, z) => z.candy - a.candy);
    console.log(`\n== ${sk} (${r}%) Lv${lv} slots=${k} baseSL=${b} ==`);
    rows.slice(0, 8).forEach((x, i) => console.log(`${i + 1}. ${x.candy.toFixed(3)} candy/day  skill/day=${x.skillCount.toFixed(3)} SL=${x.sl}  [${x.c.join(", ")}]`));
  }
}
