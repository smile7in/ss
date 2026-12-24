import { TOPICS, withTopic, type Plan } from "@/lib/plan";
import Chips from "./Chips";

export default function TopicStep({ plan, setPlan }: { plan: Plan; setPlan: (plan: Plan) => void }) {
  return (
    <section className="card">
      <h2>어떤 주제가 필요한가요?</h2>
      <label htmlFor="question">정책 질문이나 주제를 적어 주세요</label>
      <textarea
        id="question"
        rows={3}
        maxLength={500}
        value={plan.question}
        onChange={(event) => setPlan({ ...plan, question: event.target.value })}
      />
      <Chips
        label="자주 쓰는 주제"
        options={TOPICS}
        chosen={[plan.topic]}
        onPick={(topic) => setPlan(withTopic(plan, topic))}
      />
      {!plan.question.trim() && (
        <p className="notice warn">정책 질문이 비어 있어요. 한 문장으로 적어 주세요.</p>
      )}
    </section>
  );
}
