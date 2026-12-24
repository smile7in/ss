import { MY_DATA, PERIODS, WEB_DATA, toggle, type Plan } from "@/lib/plan";
import Chips from "./Chips";

export default function DataStep({ plan, update }: { plan: Plan; update: (changes: Partial<Plan>) => void }) {
  const count = plan.myData.length + plan.webData.length;
  return (
    <>
      <section className="card">
        <h2>어떤 자료가 필요한가요?</h2>
        <p className="sub">자주 쓰는 자료를 미리 골라 뒀어요. 눌러서 넣고 뺄 수 있어요.</p>
        <Chips
          label="내가 가진 자료 (아카이브)"
          options={MY_DATA}
          chosen={plan.myData}
          onPick={(name) => update({ myData: toggle(MY_DATA, plan.myData, name) })}
          multiple
        />
        <Chips
          label="AI가 찾아올 정책 자료"
          options={WEB_DATA}
          chosen={plan.webData}
          onPick={(name) => update({ webData: toggle(WEB_DATA, plan.webData, name) })}
          multiple
        />
        <Chips label="기간" options={PERIODS} chosen={[plan.period]} onPick={(period) => update({ period })} />
        {count > 0 ? (
          <p className="sub">선택한 자료 {count}종</p>
        ) : (
          <p className="notice warn">자료를 한 가지 이상 골라 주세요.</p>
        )}
      </section>
      <section className="card">
        <h2>내 자료 올리기</h2>
        <p className="notice">
          로그인을 붙인 다음에 열려요. 그전에는 실제 업무 자료를 이 화면에 적거나 넣지 마세요.
        </p>
      </section>
    </>
  );
}
