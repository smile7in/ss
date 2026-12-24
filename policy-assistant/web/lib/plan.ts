// 4단계에서 고르는 항목과 기본값. 이름은 CLAUDE.md의 자료 분류와 같게 쓴다.

export const STEPS = ["주제 정하기", "자료 고르기", "판단 기준", "결과 보기"];
export const NEXT_LABELS = ["자료 고르기", "판단 기준 정하기", "결과 보기", "처음부터"];

// 주제를 고르면 채워 줄 질문
export const TOPIC_QUESTIONS: Record<string, string> = {
  "청년 참여 활성화": "청년 참여를 활성화하려면 무엇이 필요할까?",
  "청년 주거": "청년의 주거 부담을 줄이려면 무엇이 필요할까?",
  "청년 일자리": "청년이 원하는 일자리를 찾게 하려면 무엇이 필요할까?",
  "청년 마음건강": "청년의 마음건강을 돌보려면 무엇이 필요할까?",
};
export const TOPICS = Object.keys(TOPIC_QUESTIONS);

export const MY_DATA = ["회의록", "녹음파일", "인터뷰", "컨설팅 자료", "현장점검 보고서"];
export const WEB_DATA = ["지자체(시·군·구) 정책", "광역(시·도) 정책", "중앙정부 정책", "해외사례", "연구·논문"];
export const PERIODS = ["최근 3년", "최근 5년", "제한 없음"];

export const LEVELS = ["상", "중", "하", "제외"] as const;
export type Level = (typeof LEVELS)[number];

export const CRITERIA: { name: string; level: Level; hint: string }[] = [
  { name: "청년이 결정에 참여하는 정도", level: "상", hint: "의견 듣기를 넘어 결정까지" },
  { name: "우리 지역에 적용 가능성", level: "상", hint: "규모·예산·조직이 비슷한가" },
  { name: "예산 부담", level: "중", hint: "적게 들수록 좋음" },
  { name: "성과가 확인됨", level: "중", hint: "평가·통계가 있는가" },
  { name: "지속된 기간", level: "하", hint: "몇 년째 이어졌나" },
];

export const OUTPUTS = ["정책제언", "기획안 초안", "회의 결과 보고", "회의 안내 문자·메일", "발표자료"];

export type Plan = {
  topic: string;
  question: string;
  myData: string[];
  webData: string[];
  period: string;
  levels: Record<string, Level>;
};

export const DEFAULT_PLAN: Plan = {
  topic: TOPICS[0],
  question: TOPIC_QUESTIONS[TOPICS[0]],
  myData: MY_DATA.slice(0, 4),
  webData: WEB_DATA,
  period: PERIODS[1],
  levels: Object.fromEntries(CRITERIA.map((c) => [c.name, c.level])),
};

/** 주제를 바꾼다. 사용자가 직접 고친 질문은 그대로 둔다. */
export function withTopic(plan: Plan, topic: string): Plan {
  const untouched = Object.values(TOPIC_QUESTIONS).includes(plan.question);
  return { ...plan, topic, question: untouched ? TOPIC_QUESTIONS[topic] : plan.question };
}

/** 고른 항목이면 빼고, 아니면 넣는다. 순서는 원래 목록을 따른다. */
export function toggle(all: string[], chosen: string[], name: string): string[] {
  return all.filter((item) => chosen.includes(item) !== (item === name));
}

export function nextLevel(level: Level): Level {
  return LEVELS[(LEVELS.indexOf(level) + 1) % LEVELS.length];
}
