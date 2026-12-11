import { createStrengthParameter } from "../src/util/StrengthParameter";
import PokemonIv from "../src/util/PokemonIv";
import PokemonStrength from "../src/util/PokemonStrength";
import SubSkillList from "../src/util/SubSkillList";
import SubSkill from "../src/util/SubSkill";
import Nature from "../src/util/Nature";
import { NoTap } from "../src/util/Energy";
import { VersatileCandidates, getSkillSubValue, versatileSuccessRate } from "../src/util/MainSkill";
import { calcLevelByCandy } from "../src/util/Exp";
import calcExpAndCandy from "../src/util/Exp";

const param = createStrengthParameter({ helpBonusCount: 2, tapFrequencyAwake: 120, tapFrequencyAsleep: NoTap, isEnergyAlwaysFull: true, pityProc: true, fieldBonus: 0 });
const subs = new SubSkillList({ lv10: new SubSkill("Helping Speed M" as any), lv25: new SubSkill("Skill Trigger M" as any), lv50: new SubSkill("Skill Trigger S" as any) });
console.log("skill | rate | skill/day | candy/day | berry | ing | skill(str) | total");
const rows: any[] = [];
for (const sk of VersatileCandidates) {
  const iv = new PokemonIv({ pokemonName: "Mew", level: 60, skillLevel: 8, subSkills: subs, nature: new Nature("Quirky" as any), versatileSkill: sk } as any);
  const st = new PokemonStrength(iv, param); const r = st.calculate();
  const candy = r.skillCount * (1 + getSkillSubValue("Versatile" as any, 8) * versatileSuccessRate);
  rows.push([sk, st.pokemonIv.skillRate.toFixed(2), r.skillCount.toFixed(2), candy.toFixed(2), Math.round(r.berryTotalStrength), Math.round(r.ingStrength), Math.round(r.skillStrength + r.skillStrength2), Math.round(r.totalStrength)]);
}
rows.sort((a, b) => b[7] - a[7]).forEach(x => console.log(x.join(" | ")));
// reference: default team member (Raichu Lv60) strength
const ref = new PokemonStrength(param.teamMember, param).calculate();
console.log(`ref teamMember ${param.teamMember.pokemon.name} Lv60 total=${Math.round(ref.totalStrength)}`);
// candy -> levels for a member
const perMemberMonth = Number(process.argv[2] ?? 80);
for (const name of ["Raichu", "Lucario", "Tyranitar"]) for (const [from, to] of [[30, 50], [40, 60], [50, 60], [60, 65]]) {
  const iv = new PokemonIv({ pokemonName: name, level: from, nature: new Nature("Quirky" as any) } as any);
  const need = calcExpAndCandy(iv, 0, to, "none");
  const got = calcLevelByCandy(iv, 0, to, perMemberMonth, "none");
  console.log(`${name}(exp${iv.pokemon.exp}) Lv${from}->${to}: need candy=${need.candy} shards=${need.shards} | ${perMemberMonth} candy/month -> Lv${got.level} (+${got.level - from}) shards=${got.shards}`);
}
