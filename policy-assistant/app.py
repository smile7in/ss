"""정책랩 실행 화면 (뼈대).

실행: streamlit run app.py
지금은 4단계 화면의 틀만 있다. 기능은 docs/first-requests.md 순서대로 붙인다.
"""
import streamlit as st

STEPS = ["질문하기", "자료 고르기", "결과 만들기", "검증하기"]
MY_DATA = ["회의록", "녹음파일", "인터뷰", "컨설팅 자료", "현장점검 보고서"]
WEB_DATA = ["지자체(시·군·구) 정책", "광역(시·도) 정책", "중앙정부 정책", "해외사례", "연구·논문"]
OUTPUTS = ["정책제언", "기획안 초안", "회의 결과 보고", "회의 안내 문자·메일", "발표자료"]

st.set_page_config(page_title="정책랩", layout="wide")
st.title("정책랩")

if "step" not in st.session_state:
    st.session_state.step = 0

cols = st.columns(len(STEPS))
for i, (col, name) in enumerate(zip(cols, STEPS)):
    label = f"{i + 1}단계 · {name}"
    if col.button(label, use_container_width=True, type="primary" if i == st.session_state.step else "secondary"):
        st.session_state.step = i
        st.rerun()

step = st.session_state.step
st.divider()

if step == 0:
    st.subheader("무엇이 궁금한가요?")
    st.text_area("정책 질문이나 주제", "청년 참여를 활성화하려면 무엇이 필요할까?", key="question")
elif step == 1:
    st.subheader("어떤 자료를 모을까요?")
    st.multiselect("내가 가진 자료", MY_DATA, default=MY_DATA[:4], key="my_data")
    st.multiselect("AI가 찾아올 정책 자료", WEB_DATA, default=WEB_DATA, key="web_data")
    st.select_slider("기간", ["최근 3년", "최근 5년", "제한 없음"], value="최근 5년", key="period")
elif step == 2:
    st.subheader("무엇을 만들까요?")
    st.multiselect("결과물 (여러 개 선택 가능)", OUTPUTS, default=["정책제언"], key="outputs")
    st.info("1단계 MVP에서는 정책제언과 기획안 초안부터 만들어요.")
else:
    st.subheader("비판적으로 검증하기")
    st.info("여기에 예상 반론, 근거가 약한 곳, 확인할 숫자가 표시될 예정이에요.")

left, right = st.columns(2)
if step > 0 and left.button("이전"):
    st.session_state.step -= 1
    st.rerun()
if step < len(STEPS) - 1 and right.button("다음", type="primary"):
    st.session_state.step += 1
    st.rerun()
