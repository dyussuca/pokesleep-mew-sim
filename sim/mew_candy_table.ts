import { createStrengthParameter } from "../src/util/StrengthParameter";
import PokemonIv from "../src/util/PokemonIv";
import PokemonStrength from "../src/util/PokemonStrength";
import SubSkillList from "../src/util/SubSkillList";
import SubSkill from "../src/util/SubSkill";
import Nature from "../src/util/Nature";
import { NoTap } from "../src/util/Energy";
import { getSkillSubValue, versatileSuccessRate } from "../src/util/MainSkill";
const AB: Record<string,string> = {BFS:"Berry Finding S",DSB:"Dream Shard Bonus",ERB:"Energy Recovery Bonus",HB:"Helping Bonus",REB:"Research EXP Bonus",SLM:"Skill Level Up M",SEB:"Sleep EXP Bonus",HSM:"Helping Speed M",IFM:"Ingredient Finder M",INL:"Inventory Up L",INM:"Inventory Up M",SLS:"Skill Level Up S",STM:"Skill Trigger M",HSS:"Helping Speed S",IFS:"Ingredient Finder S",INS:"Inventory Up S",STS:"Skill Trigger S"};
const keys = Object.keys(AB);
const param = createStrengthParameter({ helpBonusCount: 2, tapFrequencyAwake: 120, tapFrequencyAsleep: NoTap, isEnergyAlwaysFull: true, pityProc: true, fieldBonus: 0 });
const out: Record<string, number> = {};
const opts = [null, ...keys];
for (const sk of ["Metronome", "Charge Strength S (Random)"]) {
  for (let a = 0; a < opts.length; a++) for (let b = a; b < opts.length; b++) for (let c = b; c < opts.length; c++) {
    const set = [opts[a], opts[b], opts[c]].filter(x => x) as string[];
    if (new Set(set).size !== set.length) continue;
    const props: any = {}; ["lv10","lv25","lv50"].forEach((k, i) => props[k] = set[i] ? new SubSkill(AB[set[i]] as any) : null);
    const iv = new PokemonIv({ pokemonName: "Mew", level: 60, skillLevel: 8, subSkills: new SubSkillList(props), nature: new Nature("Quirky" as any), versatileSkill: sk } as any);
    const r = new PokemonStrength(iv, param).calculate();
    out[`${sk}|${[...set].sort().join(",")}`] = r.skillCount * (1 + getSkillSubValue("Versatile" as any, 8) * versatileSuccessRate);
  }
}
console.log(JSON.stringify(out));
