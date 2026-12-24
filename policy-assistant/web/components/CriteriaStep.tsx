import { CRITERIA, nextLevel, type Level, type Plan } from "@/lib/plan";

const LEVEL_CLASS: Record<Level, string> = { 상: "high", 중: "mid", 하: "low", 제외: "off" };

export default function CriteriaStep({ plan, update }: { plan: Plan; update: (changes: Partial<Plan>) => void }) {
  const allOff = CRITERIA.every(({ name }) => plan.levels[name] === "제외");
  return (
    <section className="card">
      <h2>무엇을 기준으로 판단할까요?</h2>
      <p className="sub">
        우수사례와 대안을 고를 때 쓰는 기준이에요. 중요도를 누르면 상 → 중 → 하 → 제외로 바뀌어요.
      </p>
      {CRITERIA.map(({ name, hint }) => {
        const level = plan.levels[name];
        return (
          <div key={name} className="criterion">
            <span className="name">{name}</span>
            <span className="sub">{hint}</span>
            <button
              className={`level ${LEVEL_CLASS[level]}`}
              aria-label={`${name} 중요도 ${level}`}
              onClick={() => update({ levels: { ...plan.levels, [name]: nextLevel(level) } })}
            >
              {level}
            </button>
          </div>
        );
      })}
      {allOff && <p className="notice warn">모든 기준이 제외되어 있어요. 한 가지 이상 남겨 주세요.</p>}
    </section>
  );
}
