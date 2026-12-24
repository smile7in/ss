import Wizard from "@/components/Wizard";

export default function Page() {
  return (
    <div className="page">
      <header>
        <p className="brand">정책랩</p>
        <h1>단계별로 진행하기</h1>
      </header>
      <Wizard />
    </div>
  );
}
