"use client";

import { useEffect, useRef, useState } from "react";
import { DEFAULT_PLAN, NEXT_LABELS, STEPS, type Plan } from "@/lib/plan";
import CriteriaStep from "./CriteriaStep";
import DataStep from "./DataStep";
import ResultStep from "./ResultStep";
import TopicStep from "./TopicStep";

// 고른 내용은 이 브라우저 탭 안에만 남는다. 로그인과 Supabase를 붙이면 저장 위치를 바꾼다.
const STORE = "policy-lab-v1";

export default function Wizard() {
  const [step, setStep] = useState(0);
  const [plan, setPlan] = useState<Plan>(DEFAULT_PLAN);
  const [restored, setRestored] = useState(false);
  const main = useRef<HTMLElement>(null);

  useEffect(() => {
    try {
      const saved = JSON.parse(sessionStorage.getItem(STORE) ?? "null");
      if (saved) {
        setStep(saved.step);
        setPlan({ ...DEFAULT_PLAN, ...saved.plan });
      }
    } catch {
      // 저장된 내용을 읽을 수 없으면 기본값으로 시작한다
    }
    setRestored(true);
  }, []);

  useEffect(() => {
    if (!restored) return;
    try {
      sessionStorage.setItem(STORE, JSON.stringify({ step, plan }));
    } catch {
      // 저장이 막힌 브라우저에서도 화면은 그대로 쓸 수 있다
    }
  }, [restored, step, plan]);

  const update = (changes: Partial<Plan>) => setPlan((current) => ({ ...current, ...changes }));

  function go(next: number) {
    setStep(next);
    scrollTo(0, 0);
    main.current?.focus({ preventScroll: true });
  }

  return (
    <>
      <nav className="steps" aria-label="진행 단계">
        {STEPS.map((name, i) => {
          const status = i === step ? "now" : i < step ? "done" : "";
          return (
            <button key={name} className={status} aria-current={i === step ? "step" : undefined} onClick={() => go(i)}>
              <span>
                {status === "done" && "완료 · "}
                {i + 1}단계
              </span>
              <b>{name}</b>
            </button>
          );
        })}
      </nav>
      <main ref={main} tabIndex={-1} aria-label={STEPS[step]}>
        {step === 0 && <TopicStep plan={plan} setPlan={setPlan} />}
        {step === 1 && <DataStep plan={plan} update={update} />}
        {step === 2 && <CriteriaStep plan={plan} update={update} />}
        {step === 3 && <ResultStep plan={plan} onImprove={() => go(1)} />}
      </main>
      <footer className="move">
        {step > 0 && (
          <button className="button" onClick={() => go(step - 1)}>
            이전
          </button>
        )}
        <button className="button primary" onClick={() => go((step + 1) % STEPS.length)}>
          {NEXT_LABELS[step]}
        </button>
      </footer>
    </>
  );
}
