"""정책랩 실행 화면 (뼈대).

실행: streamlit run app.py
지금은 4단계 화면의 틀만 있다. 기능은 docs/first-requests.md 순서대로 붙인다.
"""
import streamlit as st

STEPS = ["주제 정하기", "자료 고르기", "판단 기준", "결과 보기"]
TOPICS = ["청년 참여 활성화", "청년 주거", "청년 일자리", "청년 마음건강"]
MY_DATA = ["회의록", "녹음파일", "인터뷰", "컨설팅 자료", "현장점검 보고서"]
WEB_DATA = ["지자체(시·군·구) 정책", "광역(시·도) 정책", "중앙정부 정책", "해외사례", "연구·논문"]
CRITERIA = {
    "청년이 결정에 참여하는 정도": "상",
    "우리 지역에 적용 가능성": "상",
    "예산 부담": "중",
    "성과가 확인됨": "중",
    "지속된 기간": "하",
}
LEVELS = ["상", "중", "하", "제외"]
OUTPUTS = ["정책제언", "기획안 초안", "회의 결과 보고", "회의 안내 문자·메일", "발표자료"]

st.set_page_config(page_title="정책랩", layout="wide")
st.title("정책랩")

if "step" not in st.session_state:
    st.session_state.step = 0

cols = st.columns(len(STEPS))
for i, (col, name) in enumerate(zip(cols, STEPS)):
    if col.button(f"{i + 1}단계 · {name}", use_container_width=True,
                  type="primary" if i == st.session_state.step else "secondary"):
        st.session_state.step = i
        st.rerun()

step = st.session_state.step
st.divider()

if step == 0:
    st.subheader("어떤 주제가 필요한가요?")
    st.text_area("정책 질문이나 주제", "청년 참여를 활성화하려면 무엇이 필요할까?", key="question")
    st.radio("자주 쓰는 주제", TOPICS, horizontal=True, key="topic")
elif step == 1:
    st.subheader("어떤 자료가 필요한가요?")
    st.multiselect("내가 가진 자료 (아카이브)", MY_DATA, default=MY_DATA[:4], key="my_data")
    st.multiselect("AI가 찾아올 정책 자료", WEB_DATA, default=WEB_DATA, key="web_data")
    st.radio("기간", ["최근 3년", "최근 5년", "제한 없음"], index=1, horizontal=True, key="period")
elif step == 2:
    st.subheader("무엇을 기준으로 판단할까요?")
    st.caption("우수사례와 대안을 고를 때 쓰는 기준이에요.")
    for name, default in CRITERIA.items():
        st.radio(name, LEVELS, index=LEVELS.index(default), horizontal=True, key=f"crit_{name}")
else:
    st.subheader("결과 보기")
    st.info("여기에 결론, 쟁점 × 근거 지도, 우수사례, 정책대안 비교, 비판적 검증이 차례로 표시될 예정이에요. "
            "목표 화면은 docs/design/Wizard.dc.html의 4단계예요.")
    st.write("이 결과로 이어서 만들기")
    out_cols = st.columns(len(OUTPUTS))
    for col, name in zip(out_cols, OUTPUTS):
        col.button(name, use_container_width=True, key=f"out_{name}")

left, right = st.columns(2)
if step > 0 and left.button("이전"):
    st.session_state.step -= 1
    st.rerun()
if step < len(STEPS) - 1 and right.button("다음", type="primary"):
    st.session_state.step += 1
    st.rerun()
