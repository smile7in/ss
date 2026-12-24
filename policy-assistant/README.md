# 정책랩 (policy-assistant)

청년 정책 기획 담당자를 위한 ‘나만의 정책랩’입니다.
내가 모은 자료(회의록, 인터뷰, 컨설팅 자료 등)와 AI가 주제별로 찾아 주는 자료(지자체·광역·중앙정부 정책, 해외사례, 연구·논문)를 모아
**쟁점 정리 → 우수사례 선정 → 정책대안 → 기획안 초안**까지 만들고, 이어서 회의 결과 보고·안내 문자·발표자료 같은 일상 업무 문서를 만듭니다.

## 사용 흐름 (4단계)

1. **주제 정하기** – 정책 질문을 적거나 자주 쓰는 주제를 고른다
2. **자료 고르기** – 내 자료와 찾아올 자료를 분류별로 고르고 기간을 정한다
3. **판단 기준** – 기준마다 중요도(상·중·하·제외)를 정한다
4. **결과 보기** – 결론, 쟁점 × 근거 지도, 우수사례, 정책대안, 비판적 검증이 한 화면에 나오고, 이어서 정책제언·기획안 초안·회의 결과 보고·안내 문자·발표자료를 만든다

## 폴더 구성

| 경로 | 내용 |
| --- | --- |
| `docs/PRD.md` | 제품 요구사항 문서(PRD) |
| `docs/test-youth-participation.md` | ‘청년 참여 활성화’ 주제로 돌려 본 가상 테스트 결과 |
| `docs/design/` | 화면 시안(결과 대시보드, 4단계 진행: 주제 → 자료 → 판단 기준 → 결과) |
| `docs/first-requests.md` | Claude Code에 순서대로 넣을 요청문 |
| `CLAUDE.md` | Claude Code가 이 저장소에서 지켜야 할 규칙 |
| `web/` | 인터넷 버전(React·Next.js, Vercel용) – 4단계 화면과 로그인까지 있음. 저장·AI는 아직 없음 |
| `app.py` | 내 PC 버전 실행 화면(Streamlit) – 4단계 화면과 내 자료 올리기까지 있음. AI 연결 전이라 결과는 예시로 나옴 |
| `modules/`, `core/` | 기능 코드가 들어갈 자리 |
| `templates/` | 기관 양식(hwpx)과 판단 기준을 넣는 곳 |
| `projects/` | 사업별 업무 자료와 결과물 (GitHub에 올라가지 않음) |

## 인터넷 버전 실행해 보기 (`web/`)

Node.js 24가 필요해요.

```bash
cd web
npm install
npm run dev
```

브라우저에서 http://localhost:3000 을 열어요.

로그인을 쓰려면 `web/.env.example`을 `web/.env.local`로 복사해 Supabase 주소와 공개 키를 넣어요. 값이 없으면 로그인 없이 예시 화면만 보여요.
Vercel에서는 같은 이름의 환경 변수(Environment Variables)에 넣고 다시 배포해요.

## 내 PC 버전 실행해 보기 (`app.py`)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   /   Mac: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env      # Mac: cp .env.example .env  → 파일 안에 API 키 입력
streamlit run app.py
```

브라우저가 열리면 4단계 화면을 눌러 볼 수 있어요. 아직 AI를 연결하지 않아 4단계에는 예시 결과가 나와요.

## 보안 원칙

- API 키는 `.env`에만 둡니다. `.env`와 `projects/`는 `.gitignore`에 들어 있어 GitHub에 올라가지 않습니다.
- 저장소는 **비공개(Private)** 로 만드세요.
- 교육 시연에는 실제 업무 문서 대신 가상 자료를 씁니다.

## 링크

- PRD (편집용): https://claude.ai/artifact/Sgo2yDv2mRMu4kRhJWhxa6
- 가상 테스트 결과: https://claude.ai/artifact/BviWzfHYeES1P5yKQYFv2Y
- 화면 시안: https://claude.ai/artifact/HH4VxuzenuXyjhiXvpZCvA
