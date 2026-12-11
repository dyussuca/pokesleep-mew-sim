import { createStrengthParameter } from "../src/util/StrengthParameter";
import PokemonIv from "../src/util/PokemonIv";
import PokemonStrength from "../src/util/PokemonStrength";
import SubSkillList from "../src/util/SubSkillList";
import SubSkill from "../src/util/SubSkill";
import Nature from "../src/util/Nature";
import { NoTap } from "../src/util/Energy";
import { VersatileCandidates, getMaxSkillLevel } from "../src/util/MainSkill";
import pokemons from "../src/data/pokemon.json";

const param = createStrengthParameter({ helpBonusCount: 2, tapFrequencyAwake: 120, tapFrequencyAsleep: NoTap, isEnergyAlwaysFull: true, pityProc: true, fieldBonus: 0 });
const subs = () => new SubSkillList({ lv10: new SubSkill("Helping Speed M" as any), lv25: new SubSkill("Skill Trigger M" as any), lv50: new SubSkill("Skill Trigger S" as any) });
function run(name: string, skillLevel: number, vs?: string) {
  const iv = new PokemonIv({ pokemonName: name, level: 60, skillLevel, subSkills: subs(), nature: new Nature("Quirky" as any), ...(vs ? { versatileSkill: vs } : {}) } as any);
  const st = new PokemonStrength(iv, param); const r = st.calculate();
  return { count: r.skillCount, value: r.skillValue, sstr: r.skillStrength + r.skillStrength2, total: r.totalStrength };
}
const mewSL = 8;
for (const sk of VersatileCandidates) {
  const mew = run("Mew", mewSL, sk);
  const base = sk.replace(" (Random)", "");
  const rows = (pokemons as any[]).filter(p => (p.skill === base || p.skill.startsWith(base + " (")) && p.isFullyEvolved && p.name !== "Mew").map(p => ({ n: `${p.name}[${p.skill.replace(base, "").trim() || "-"}]`, spec: p.specialty, ...run(p.name, getMaxSkillLevel(p.skill)) }));
  rows.sort((a, b) => b.value - a.value);
  const rank = rows.filter(r => r.value > mew.value).length + 1;
  const top = rows.slice(0, 3).map(r => `${r.n}(${r.spec}) v=${r.value.toFixed(0)} n=${r.count.toFixed(2)} tot=${r.total.toFixed(0)}`).join(" / ");
  const t = rows[0];
  console.log(`## ${sk}: species=${rows.length} | Mew v=${mew.value.toFixed(0)} n=${mew.count.toFixed(2)} tot=${mew.total.toFixed(0)} rank=${rank}/${rows.length + 1}` + (t ? ` | Mew/top value=${(100 * mew.value / t.value).toFixed(0)}% total=${(100 * mew.total / t.total).toFixed(0)}%` : ""));
  console.log(`   top: ${top}`);
}
