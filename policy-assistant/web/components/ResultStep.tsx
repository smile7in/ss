import { useState } from "react";
import { OUTPUTS, TOPIC_QUESTIONS, type Plan } from "@/lib/plan";
import { SAMPLE } from "@/lib/sample";

/** 아직 AI가 없다. 예시와 같은 질문일 때만 예시를 바로 보여 주고, 다른 질문이면 결과가 없다고 먼저 알린다. */
export default function ResultStep({ plan, onImprove }: { plan: Plan; onImprove: () => void }) {
  const [open, setOpen] = useState(plan.question.trim() === TOPIC_QUESTIONS[SAMPLE.topic]);
  return (
    <>
      <Chosen plan={plan} />
      {open ? (
        <div className="example">
          <p className="notice warn">
            <b>여기부터는 내 질문의 결과가 아니라 예시예요.</b> 아직 AI가 연결되지 않아 자료를 찾지 않았어요.
            미리 넣어 둔 ‘{SAMPLE.topic}’ 예시로 화면 모양만 보여 드려요. 예시 속 ‘내 자료’는 가상이에요.
          </p>
          <Example onImprove={onImprove} />
        </div>
      ) : (
        <section className="card">
          <h2>이 질문의 결과는 아직 없어요</h2>
          <p>
            AI가 아직 연결되지 않아 자료를 찾거나 정리하지 못해요. AI를 연결하면 위에서 정한 내용으로 결과가
            여기에 나와요.
          </p>
          <div>
            <button className="button" onClick={() => setOpen(true)}>
              ‘{SAMPLE.topic}’ 예시로 화면 모양 보기
            </button>
          </div>
        </section>
      )}
    </>
  );
}

function Example({ onImprove }: { onImprove: () => void }) {
  return (
    <>
      <section className="head">
        <p className="sub">결론(예시) · {SAMPLE.topic}</p>
        <strong>{SAMPLE.conclusion}</strong>
      </section>
      <div className="two">
        <IssueMap />
        <section className="card tight">
          <h2>우수사례</h2>
          {SAMPLE.cases.map((item) => (
            <div key={item.name} className="item">
              <div className="row">
                <span>{item.name}</span>
                <span className={item.kind === "광역" ? "badge local" : "badge"}>{item.kind}</span>
              </div>
              <p className="sub">{item.summary}</p>
            </div>
          ))}
        </section>
      </div>
      <Evidence />
      <section className="card tight">
        <h2>정책대안 비교</h2>
        <div className="cards">
          {SAMPLE.options.map((option) => (
            <div key={option.name} className={option.rank === 1 ? "item best" : "item"}>
              <span className="badge">추천 {option.rank}순위</span>
              <h3>{option.name}</h3>
              <p className="sub">{option.summary}</p>
              <p className="sub">
                비용 <b>{option.cost}</b> (AI 추정)
              </p>
              <p className="sub">예상 반론: {option.objection}</p>
            </div>
          ))}
        </div>
      </section>
      <section className="card tight">
        <h2>비판적으로 검증하기</h2>
        <div className="cards">
          {SAMPLE.checks.map((check) => (
            <div key={check.kind} className={`item ${check.kind}`}>
              <b>{check.title}</b>
              <p className="sub">{check.text}</p>
            </div>
          ))}
        </div>
        <div>
          <button className="button" onClick={onImprove}>
            보완하기 (자료 다시 고르기)
          </button>
        </div>
      </section>
      <section className="card tight">
        <h2>이 결과로 이어서 만들기</h2>
        <div className="chips">
          {OUTPUTS.map((name) => (
            <button key={name} className="button" disabled>
              {name}
            </button>
          ))}
        </div>
        <p className="sub">
          아직 준비 중이에요. 정책제언과 기획안 초안을 먼저 만들고, 나머지는 2단계에서 열려요.
        </p>
      </section>
    </>
  );
}

function Chosen({ plan }: { plan: Plan }) {
  const levels = Object.entries(plan.levels).filter(([, level]) => level !== "제외");
  const rows = [
    ["질문", plan.question.trim()],
    ["자료", [...plan.myData, ...plan.webData].join(", ")],
    ["기간", plan.period],
    ["판단 기준", levels.map((pair) => pair.join(" ")).join(", ")],
  ];
  return (
    <section className="card tight">
      <h2>내가 정한 내용</h2>
      <dl>
        {rows.map(([name, value]) => (
          <div key={name}>
            <dt>{name}</dt>
            <dd>{value || "없음"}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function IssueMap() {
  return (
    <section className="card tight">
      <h2>쟁점 × 근거 지도</h2>
      <p className="sub">칸 = 그 쟁점을 뒷받침하는 자료 수. 색이 진할수록 근거가 많아요.</p>
      <div className="scroll" tabIndex={0} role="region" aria-label="쟁점 × 근거 지도">
        <table className="map">
          <thead>
            <tr>
              <th scope="col">쟁점</th>
              {SAMPLE.sourceColumns.map((name) => (
                <th key={name} scope="col">
                  {name}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {SAMPLE.issues.map((issue) => (
              <tr key={issue.name}>
                <th scope="row">{issue.name}</th>
                {issue.counts.map((count, i) => (
                  <td key={SAMPLE.sourceColumns[i]} className={`n${Math.min(count, 2)}`}>
                    {count || "–"}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="notice gap">{SAMPLE.gapNotice}</p>
    </section>
  );
}

function Evidence() {
  return (
    <details>
      <summary>쟁점별 근거와 우수사례를 고른 이유 자세히 보기</summary>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th scope="col">쟁점</th>
              <th scope="col">내 자료 (가상)</th>
              <th scope="col">외부 자료 (실제)</th>
            </tr>
          </thead>
          <tbody>
            {SAMPLE.issues.map((issue) => (
              <tr key={issue.name}>
                <td>{issue.name}</td>
                <td>{issue.mine}</td>
                <td>{issue.outside}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>
        <b>우수사례를 고른 이유</b> (AI가 자료를 보고 판단한 것)
      </p>
      <ul>
        {SAMPLE.cases.map((item) => (
          <li key={item.name}>
            <a href={item.url} target="_blank" rel="noopener noreferrer">
              {item.name}
            </a>
            : {item.reason}
          </li>
        ))}
      </ul>
    </details>
  );
}
