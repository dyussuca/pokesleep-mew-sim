import { createStrengthParameter, noFavoriteFieldIndex, allFavoriteFieldIndex } from "../src/util/StrengthParameter";
import PokemonIv from "../src/util/PokemonIv";
import PokemonStrength from "../src/util/PokemonStrength";
import SubSkillList from "../src/util/SubSkillList";
import SubSkill from "../src/util/SubSkill";
import Nature from "../src/util/Nature";
import { NoTap } from "../src/util/Energy";
import { getSkillSubValue, versatileSuccessRate } from "../src/util/MainSkill";

const sl = (a: string[]) => {
  const k = ["lv10", "lv25", "lv50", "lv70", "lv80"];
  const p: any = {};
  a.forEach((s, i) => (p[k[i]] = new SubSkill(s as any)));
  return new SubSkillList(p);
};

const builds: [string, any][] = [
  ["Meganium Neutral HSM/BFS/HB SLv3", { pokemonName: "Meganium", level: 60, skillLevel: 3, nature: new Nature("Quirky" as any), subSkills: sl(["Helping Speed M", "Berry Finding S", "Helping Bonus"]), ribbon: 4 }],
  ["Meganium Neutral HSM/BFS/HSS SLv3", { pokemonName: "Meganium", level: 60, skillLevel: 3, nature: new Nature("Quirky" as any), subSkills: sl(["Helping Speed M", "Berry Finding S", "Helping Speed S"]), ribbon: 4 }],
  ["Mew CSR SLv8 HSM/STM/STS", { pokemonName: "Mew", level: 60, skillLevel: 8, nature: new Nature("Quirky" as any), versatileSkill: "Charge Strength S (Random)", subSkills: sl(["Helping Speed M", "Skill Trigger M", "Skill Trigger S"]), ribbon: 4 }],
  ["Mew CSR SLv8 HB/HSM/STM", { pokemonName: "Mew", level: 60, skillLevel: 8, nature: new Nature("Quirky" as any), versatileSkill: "Charge Strength S (Random)", subSkills: sl(["Helping Bonus", "Helping Speed M", "Skill Trigger M"]), ribbon: 4 }],
];

for (const [fname, fi] of [["Non-favored", noFavoriteFieldIndex], ["All favored", allFavoriteFieldIndex]] as [string, number][]) {
  const param = createStrengthParameter({
    helpBonusCount: 2,
    tapFrequencyAwake: 120,
    tapFrequencyAsleep: NoTap,
    isEnergyAlwaysFull: true,
    pityProc: true,
    fieldBonus: 80,
    fieldIndex: fi,
    recipeLevel: 70 as any,
    recipeBonus: 78,
  });
  console.log(`\n=== ${fname} (FB80, Recipe Lv70 +78%) ===`);
  for (const [n, p] of builds) {
    const st = new PokemonStrength(new PokemonIv(p), param);
    const r = st.calculate();
    const candy = p.pokemonName === "Mew" ? r.skillCount * (1 + getSkillSubValue("Versatile" as any, 8) * versatileSuccessRate) : 0;
    console.log(
      `${n}: total ${Math.round(r.totalStrength)} | berry ${Math.round(r.berryTotalStrength)} ing ${Math.round(r.ingStrength)} skill ${Math.round(r.skillStrength + r.skillStrength2)} hb ${Math.round(r.helpingBonusStrength ?? 0)} | procs ${r.skillCount.toFixed(2)}/day candy ${candy.toFixed(1)}/day`
    );
  }
}
