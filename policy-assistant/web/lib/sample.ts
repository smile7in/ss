// 결과 보기 화면에 넣어 둔 예시. AI를 연결하기 전까지 화면 모양을 보여 주는 용도다.
// 내용은 docs/test-youth-participation.md(가상 테스트)에서 가져왔다. ‘내 자료’는 가상, 링크가 있는 외부 자료는 실제다.
export const SAMPLE = {
  "topic": "청년 참여 활성화",
  "conclusion": "‘참여하면 달라진다’는 경험을 먼저 줘야 해요. ① 제안 반영 리포트 → ② 참여 문턱 낮추기 → ③ 청년자율예산 순서로 제안해요.",
  "sourceColumns": [
    "내 자료",
    "지자체",
    "광역",
    "중앙정부",
    "해외사례",
    "연구·논문"
  ],
  "issues": [
    {
      "name": "1. 반영 여부를 모름",
      "counts": [
        2,
        0,
        0,
        0,
        0,
        1
      ],
      "mine": "간담회 “반영됐는지 모른다”, 설문 미참여 이유 19%",
      "outside": "서울연구원(2024): 청년 목소리 반영 실효성 낮음"
    },
    {
      "name": "2. 위원회가 형식적·공석",
      "counts": [
        1,
        0,
        0,
        1,
        0,
        0
      ],
      "mine": "현장점검: B군 청년 위원 공석, 위원회 연 2~3회",
      "outside": "국감 보도(2025.10.): 정부위원회 청년위원 5.4%"
    },
    {
      "name": "3. 참여 문턱(정보·시간)",
      "counts": [
        2,
        0,
        0,
        2,
        0,
        0
      ],
      "mine": "설문 ‘정보를 몰라서’ 42%, ‘시간이 없어서’ 31%. 간담회 “평일 낮 회의라 못 간다”",
      "outside": "정부도 청년인재DB(2026)와 온·오프라인 토론회(2026.2.)로 창구를 넓히는 중"
    },
    {
      "name": "4. 결정권 없음",
      "counts": [
        1,
        0,
        0,
        0,
        0,
        1
      ],
      "mine": "컨설팅: 예산·결정으로 이어지지 않음",
      "outside": "서울연구원(2024): 청년 제안의 결정 권한 강화 필요"
    },
    {
      "name": "5. 남는 게 없음(보상)",
      "counts": [
        1,
        0,
        0,
        0,
        0,
        1
      ],
      "mine": "간담회 “무엇이 남는지 모르겠다”",
      "outside": "청년 정책 거버넌스 연구: 금전·비금전 보상과 교류 필요"
    }
  ],
  "gapNotice": "빈 칸 알림: 지자체(시·군·구) 정책 자료가 0건이에요. 기초 지자체 사례를 더 찾아보면 좋아요.",
  "cases": [
    {
      "name": "서울 청년자율예산",
      "kind": "광역",
      "summary": "청년 네트워크가 숙의해 예산 사업을 제안 · 쟁점 4, 1",
      "reason": "10년 넘게 이어진 제도이고, 참여가 예산으로 이어짐",
      "url": "https://mediahub.seoul.go.kr/archives/2016638"
    },
    {
      "name": "헬싱키 청소년 예산",
      "kind": "해외",
      "summary": "12~17세가 직접 제안·투표하는 참여예산 · 쟁점 4, 3",
      "reason": "참여 대상이 넓고, 결과가 눈에 보임",
      "url": "https://europegoeslocal.eu/download/?id=4018"
    },
    {
      "name": "헬싱키 청년의회",
      "kind": "해외",
      "summary": "선출된 청년 30명이 시장단과 정기 협의 · 쟁점 2, 1",
      "reason": "지자체마다 참여 채널을 두는 것이 법에 정해져 있음",
      "url": "https://europegoeslocal.eu/download/?id=3039"
    },
    {
      "name": "청년 영향 평가(독일 등)",
      "kind": "해외",
      "summary": "법령이 청년에게 미칠 영향을 미리 점검 · 쟁점 4, 2",
      "reason": "참여를 자리가 아니라 절차로 만듦",
      "url": "https://www.oecd.org/en/publications/oecd-youth-policy-toolkit_41fab624-en/assessing-the-regulatory-impact-on-young-people-austria-belgium-flanders-france-and-germany_0f1dc1c0-en"
    }
  ],
  "options": [
    {
      "rank": 1,
      "name": "A. 청년 제안 반영 리포트",
      "summary": "제안마다 반영 여부와 이유를 정기 공개 · 쟁점 1, 5",
      "cost": "낮음",
      "objection": "부서의 회신 부담, 미반영 사유 공개에 대한 부담"
    },
    {
      "rank": 2,
      "name": "C. 참여 문턱 낮추기",
      "summary": "저녁·온라인 회의, 위원 충원, 활동 수당 · 쟁점 2, 3, 5",
      "cost": "중간",
      "objection": "수당 예산, 온라인 참여의 논의 질"
    },
    {
      "rank": 3,
      "name": "B. 지역 청년자율예산",
      "summary": "청년이 숙의해 예산 사업을 직접 제안·선정 · 쟁점 4, 1",
      "cost": "높음",
      "objection": "예산 확보, 참여 청년의 대표성, 의회 예산 권한과의 관계"
    }
  ],
  "checks": [
    {
      "kind": "objection",
      "title": "예상 반론",
      "text": "반영 리포트가 부서 업무만 늘리고, 미반영 사유 공개가 불신을 키울 수 있다"
    },
    {
      "kind": "weak",
      "title": "근거가 약한 곳",
      "text": "지자체 정책 자료 0건. 비용 판단은 AI 추정이라 재정 자료 확인 필요"
    },
    {
      "kind": "number",
      "title": "확인할 숫자",
      "text": "청년위원 5.4%는 언론 보도 수치. 국무조정실 원자료로 확인"
    }
  ]
};
