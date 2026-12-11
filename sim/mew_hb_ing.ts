import { createStrengthParameter, noFavoriteFieldIndex } from "../src/util/StrengthParameter";
import PokemonIv from "../src/util/PokemonIv";
import PokemonStrength from "../src/util/PokemonStrength";
import SubSkillList from "../src/util/SubSkillList";
import SubSkill from "../src/util/SubSkill";
import Nature from "../src/util/Nature";
import { NoTap } from "../src/util/Energy";
import { getSkillSubValue, versatileSuccessRate } from "../src/util/MainSkill";

const sl = (a: string[]) => {
  const k = ["lv10", "lv25", "lv50"];
  const p: any = {};
  a.forEach((s, i) => (p[k[i]] = new SubSkill(s as any)));
  return new SubSkillList(p);
};

const P = (hb: number) =>
  createStrengthParameter({
    helpBonusCount: hb,
    tapFrequencyAwake: 120,
    tapFrequencyAsleep: NoTap,
    isEnergyAlwaysFull: true,
    pityProc: true,
    fieldBonus: 80,
    fieldIndex: noFavoriteFieldIndex,
    recipeLevel: 70 as any,
    recipeBonus: 78,
  });

function run(subs: string[], ing: [string, string, string], hb: number) {
  const iv = new PokemonIv({
    pokemonName: "Mew",
    level: 60,
    skillLevel: 8,
    nature: new Nature("Quirky" as any),
    versatileSkill: "Charge Strength S (Random)",
    subSkills: sl(subs),
    ribbon: 4,
    mythIng1: ing[0],
    mythIng2: ing[1],
    mythIng3: ing[2],
  } as any);
  const r = new PokemonStrength(iv, P(hb)).calculate();
  return {
    tot: r.totalStrength,
    ing: r.ingStrength,
    berry: r.berryTotalStrength,
    sk: r.skillStrength + r.skillStrength2,
    n: r.skillCount,
    candy: r.skillCount * (1 + getSkillSubValue("Versatile" as any, 8) * versatileSuccessRate),
  };
}

const base: [string, string, string] = ["egg", "herb", "unknown"];
console.log("## 3rd-slot comparison vs teammate Helping Bonus count (hb; initial Egg/Herb ingredients)");
for (const hb of [2, 3, 4]) {
  for (const x of ["Helping Speed S", "Inventory Up L", "Skill Trigger S"]) {
    for (const core of [["Helping Bonus", "Skill Trigger M"], ["Helping Speed M", "Skill Trigger M"]]) {
      const r = run([...core, x], base, hb);
      console.log(`hb(teammates)=${hb} [${core.join("+")}+${x}] total ${Math.round(r.tot)} candy ${r.candy.toFixed(2)} procs ${r.n.toFixed(2)}`);
    }
  }
}

console.log("\n## Ingredient layouts (subskills: HB + HSM + STM, teammate hb=2)");
for (const ing of [
  ["egg", "herb", "unknown"],
  ["leek", "leek", "unknown"],
  ["egg", "herb", "tail"],
  ["leek", "leek", "tail"],
  ["sausage", "soy", "unknown"],
  ["sausage", "soy", "sausage"],
] as [string, string, string][]) {
  const r = run(["Helping Bonus", "Helping Speed M", "Skill Trigger M"], ing, 2);
  console.log(`${ing.join("/")}: total ${Math.round(r.tot)} ing ${Math.round(r.ing)} berry ${Math.round(r.berry)} skill ${Math.round(r.sk)} candy ${r.candy.toFixed(2)} procs ${r.n.toFixed(2)}`);
}
