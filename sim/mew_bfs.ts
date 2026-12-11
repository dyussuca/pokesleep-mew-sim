import { createStrengthParameter, noFavoriteFieldIndex, allFavoriteFieldIndex } from "../src/util/StrengthParameter";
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

const sets: [string, string[]][] = [
  ["HSM / STM / STS (max candy)", ["Helping Speed M", "Skill Trigger M", "Skill Trigger S"]],
  ["HSM / STM / BFS", ["Helping Speed M", "Skill Trigger M", "Berry Finding S"]],
  ["HB / HSM / STM (strength + candy)", ["Helping Bonus", "Helping Speed M", "Skill Trigger M"]],
  ["HB / HSM / BFS", ["Helping Bonus", "Helping Speed M", "Berry Finding S"]],
  ["HSM / STM / INL", ["Helping Speed M", "Skill Trigger M", "Inventory Up L"]],
  ["BFS / HSM / INL", ["Berry Finding S", "Helping Speed M", "Inventory Up L"]],
];

for (const [fname, fi] of [["Non-favored berry", noFavoriteFieldIndex], ["Favored Mew berry", allFavoriteFieldIndex]] as [string, number][]) {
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
  console.log(`\n=== ${fname} ===`);
  for (const [n, subs] of sets) {
    const st = new PokemonStrength(
      new PokemonIv({
        pokemonName: "Mew",
        level: 60,
        skillLevel: 8,
        nature: new Nature("Quirky" as any),
        versatileSkill: "Charge Strength S (Random)",
        subSkills: sl(subs),
        ribbon: 4,
      } as any),
      param
    );
    const r = st.calculate();
    const candy = r.skillCount * (1 + getSkillSubValue("Versatile" as any, 8) * versatileSuccessRate);
    console.log(
      `${n}: total ${Math.round(r.totalStrength)} | berry ${Math.round(r.berryTotalStrength)} ing ${Math.round(r.ingStrength)} skill ${Math.round(r.skillStrength + r.skillStrength2)} | procs ${r.skillCount.toFixed(2)} candy ${candy.toFixed(2)}`
    );
  }
}
