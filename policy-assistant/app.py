"""정책랩 실행 화면.

실행: streamlit run app.py
4단계 화면과 내 자료 아카이브까지 있다. 나머지 기능은 docs/first-requests.md 순서대로 붙인다.
화면 기준은 docs/design/Wizard.dc.html이다.
"""
from datetime import date
from html import escape

import streamlit as st

from core.readers import FILE_TYPES, ReadError
from modules import archive
from modules import sample_result as sample

STEPS = ["주제 정하기", "자료 고르기", "판단 기준", "결과 보기"]
NEXT_LABELS = ["자료 고르기", "판단 기준 정하기", "결과 보기", "처음부터"]
# 주제를 고르면 채워 줄 질문. 사용자가 직접 고친 질문은 바꾸지 않는다.
TOPICS = {
    "청년 참여 활성화": "청년 참여를 활성화하려면 무엇이 필요할까?",
    "청년 주거": "청년의 주거 부담을 줄이려면 무엇이 필요할까?",
    "청년 일자리": "청년이 원하는 일자리를 찾게 하려면 무엇이 필요할까?",
    "청년 마음건강": "청년의 마음건강을 돌보려면 무엇이 필요할까?",
}
MY_DATA = archive.CATEGORIES
WEB_DATA = ["지자체(시·군·구) 정책", "광역(시·도) 정책", "중앙정부 정책", "해외사례", "연구·논문"]
PERIODS = ["최근 3년", "최근 5년", "제한 없음"]
CRITERIA = {
    "청년이 결정에 참여하는 정도": ("상", "의견 듣기를 넘어 결정까지"),
    "우리 지역에 적용 가능성": ("상", "규모·예산·조직이 비슷한가"),
    "예산 부담": ("중", "적게 들수록 좋음"),
    "성과가 확인됨": ("중", "평가·통계가 있는가"),
    "지속된 기간": ("하", "몇 년째 이어졌나"),
}
LEVELS = {"상": "high", "중": "mid", "하": "low", "제외": "off"}  # 값은 색을 정하는 CSS 이름
AUTO = "파일 이름을 보고 자동으로"
OUTPUTS = ["정책제언", "기획안 초안", "회의 결과 보고", "회의 안내 문자·메일", "발표자료"]

CSS = """
<style>
.block-container {max-width: 1120px; padding-top: 2.5rem;}
.st-key-card {background: #fff; border-radius: 14px; padding: 24px;}

/* 단계 버튼 */
[class*="st-key-step_"] button {justify-content: flex-start; text-align: left; padding: 10px 14px; border-radius: 10px;}
[class*="st-key-step_"] button p {font-size: 15px; line-height: 1.5; text-align: left;}
[class*="st-key-step_"] button > div {justify-content: flex-start; width: 100%;}
[class*="st-key-step_"][class*="_done"] button {background: #eef2ff; border-color: #c7d2fe; color: #1e3a8a;}

/* 판단 기준 중요도 버튼 */
[class*="st-key-crit_"] button {min-width: 64px;}
[class*="st-key-crit_"] button p {font-weight: 700;}
[class*="st-key-crit_"][class*="_high"] button {background: #1e3a8a; color: #fff; border-color: #1e3a8a;}
[class*="st-key-crit_"][class*="_mid"] button {background: #e0e7ff; color: #1e3a8a; border-color: #e0e7ff;}
[class*="st-key-crit_"][class*="_low"] button {background: #fff; color: #374151;}
[class*="st-key-crit_"][class*="_off"] button {background: #f3f4f6; color: #4b5563; border: 1px dashed #9ca3af;}

/* 결과 화면 */
.lab {word-break: keep-all; color: #111827; font-size: 14px; line-height: 1.6;}
.lab .panel {background: #fff; border: 1px solid #e5e7eb; border-radius: 14px; padding: 20px; box-sizing: border-box; height: 100%;}
.lab .title {font-size: 18px; font-weight: 700; margin-bottom: 4px;}
.lab .sub {font-size: 13px; color: #4b5563;}
.lab .head {background: #1e3a8a; color: #fff; border-radius: 14px; padding: 20px 24px;}
.lab .head .sub {color: #c7d2fe;}
.lab .head .main {font-size: 18px; font-weight: 700; margin: 4px 0 12px;}
.lab .tag {display: inline-block; font-size: 12px; padding: 3px 10px; border-radius: 999px; background: #2b4aa3; color: #fff; margin: 0 6px 6px 0;}
.lab .badge {font-size: 12px; padding: 2px 8px; border-radius: 6px; background: #e0e7ff; color: #1e3a8a; white-space: nowrap;}
.lab .badge.local {background: #dcfce7; color: #166534;}
.lab .badge.first {background: #1e3a8a; color: #fff;}
.lab .two {display: flex; flex-wrap: wrap; gap: 16px;}
.lab .two > :first-child {flex: 999 1 560px; min-width: 0; height: auto;}
.lab .two > :last-child {flex: 1 1 300px; min-width: 0; height: auto;}
.lab .map {display: grid; grid-template-columns: 170px repeat(6, minmax(56px, 1fr)); gap: 6px; min-width: 580px; margin-top: 12px;}
.lab .map .col {text-align: center; font-size: 12px; color: #374151;}
.lab .map .name {align-self: center; font-weight: 500;}
.lab .map .cell {border-radius: 8px; padding: 9px 0; text-align: center; font-weight: 700;}
.lab .n0 {background: #f3f4f6; color: #6b7280;}
.lab .n1 {background: #dbeafe;}
.lab .n2 {background: #93c5fd;}
.lab .gap {margin-top: 12px; font-size: 13px; color: #9a3412; background: #fff7ed; border-radius: 8px; padding: 8px 12px;}
.lab .item {border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px 14px; margin-top: 10px;}
.lab .item .row {display: flex; justify-content: space-between; gap: 8px; font-size: 15px; font-weight: 700;}
.lab .cards {display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-top: 12px;}
.lab .cards .item {margin-top: 0;}
.lab .cards .best {border: 2px solid #1e3a8a;}
.lab .objection {border-color: #fecaca; background: #fef2f2;}
.lab .objection b {color: #991b1b;}
.lab .weak {border-color: #fed7aa; background: #fff7ed;}
.lab .weak b {color: #9a3412;}
.lab .number {background: #f9fafb;}
</style>
"""


# ---------- 선택한 내용 기억하기 ----------
# Streamlit은 화면에서 사라진 입력칸의 값을 지운다.
# 단계를 오가도 선택이 남도록 answers에 따로 저장한다.

def init_state():
    if "answers" in st.session_state:
        return
    st.session_state.step = 0
    st.session_state.answers = {
        "topic": next(iter(TOPICS)),
        "question": next(iter(TOPICS.values())),
        "my_data": MY_DATA[:4],
        "web_data": list(WEB_DATA),
        "period": PERIODS[1],
        "levels": {name: level for name, (level, _) in CRITERIA.items()},
    }


def bind(name):
    """입력칸을 answers[name]과 연결하는 key와 on_change를 돌려준다."""
    key = f"input_{name}"
    if key not in st.session_state:
        st.session_state[key] = st.session_state.answers[name]
    return {"key": key, "on_change": save, "args": (name,)}


def save(name):
    answers = st.session_state.answers
    answers[name] = st.session_state[f"input_{name}"]
    if name == "topic" and answers["question"] in TOPICS.values():
        answers["question"] = st.session_state.input_question = TOPICS[answers["topic"]]


def go(step):
    st.session_state.step = step


def next_level(name):
    order = list(LEVELS)
    levels = st.session_state.answers["levels"]
    levels[name] = order[(order.index(levels[name]) + 1) % len(order)]


# ---------- 화면 ----------

def step_bar(current):
    for i, (col, name) in enumerate(zip(st.columns(len(STEPS)), STEPS)):
        status = "now" if i == current else "done" if i < current else "todo"
        prefix = "완료 · " if status == "done" else ""
        col.button(f"{prefix}{i + 1}단계  \n**{name}**", key=f"step_{i}_{status}", width="stretch",
                   type="primary" if status == "now" else "secondary", on_click=go, args=(i,))


def topic_step(answers):
    st.subheader("어떤 주제가 필요한가요?")
    st.text_area("정책 질문이나 주제를 적어 주세요", height=100, **bind("question"))
    st.pills("자주 쓰는 주제", list(TOPICS), required=True, **bind("topic"))
    if not answers["question"].strip():
        st.warning("정책 질문이 비어 있어요. 한 문장으로 적어 주세요.")


def data_step(answers):
    st.subheader("어떤 자료가 필요한가요?")
    st.caption("자주 쓰는 자료를 미리 골라 뒀어요. 눌러서 넣고 뺄 수 있어요.")
    st.pills("**내가 가진 자료 (아카이브)**", MY_DATA, selection_mode="multi", **bind("my_data"))
    st.pills("**AI가 찾아올 정책 자료**", WEB_DATA, selection_mode="multi", **bind("web_data"))
    st.pills("**기간**", PERIODS, required=True, **bind("period"))
    count = len(answers["my_data"]) + len(answers["web_data"])
    if count:
        st.caption(f"선택한 자료 {count}종")
    else:
        st.warning("자료를 한 가지 이상 골라 주세요.")
    st.divider()
    archive_section(answers)


def archive_section(answers):
    st.markdown("#### 내 자료 올리기")
    st.caption("올린 파일은 이 컴퓨터의 projects 폴더에만 저장되고, GitHub에는 올라가지 않아요.")
    with st.form("upload", clear_on_submit=True, border=False):
        st.file_uploader("파일 고르기 (hwpx, pdf, docx, txt · 여러 개 가능)", type=FILE_TYPES,
                         accept_multiple_files=True, key="upload_files",
                         help="예전 한글 파일(hwp)은 한글에서 hwpx로 다시 저장해서 올려 주세요.")
        st.selectbox("분류", [AUTO] + MY_DATA, key="upload_category")
        st.form_submit_button("아카이브에 넣기", type="primary", on_click=add_files)
    for kind, message in st.session_state.pop("upload_messages", []):
        getattr(st, kind)(message)

    items = archive.items()
    st.markdown(f"#### 내 아카이브 ({len(items)}개)")
    if not items:
        st.caption("아직 넣은 자료가 없어요.")
        return
    ready = sum(item["분류"] in answers["my_data"] for item in items)
    st.caption(f"위에서 고른 분류에 들어 있는 파일은 {ready}개예요. 표의 칸을 두 번 누르면 고칠 수 있어요.")
    archive_table(items)
    with st.expander("파일 내용 보기 · 아카이브에서 빼기"):
        names = {item["id"]: item["이름"] for item in items}
        chosen = st.selectbox("파일", list(names), format_func=names.get, key="archive_chosen")
        text = archive.text_of(chosen)
        st.text_area("프로그램이 읽은 내용 (앞부분)", text[:3000], height=220, disabled=True, key=f"text_{chosen}")
        st.button("휴지통으로 옮기기", on_click=trash_file, args=(chosen, names[chosen]))


def archive_table(items):
    rows = [{"이름": item["이름"], **{name: item[name] for name in archive.EDITABLE}, "글자 수": item["글자 수"]}
            for item in items]
    for row in rows:
        row["자료 날짜"] = date.fromisoformat(row["자료 날짜"]) if row["자료 날짜"] else None
    # 고치거나 넣고 뺄 때마다 key를 바꿔, 이전 수정 내용이 다른 줄에 적용되지 않게 한다
    key = f"archive_table_{st.session_state.get('table_version', 0)}"
    st.data_editor(
        rows, key=key, hide_index=True, placeholder="", width="stretch", disabled=["이름", "글자 수"],
        on_change=save_table, args=(key, [item["id"] for item in items]),
        column_config={
            "분류": st.column_config.SelectboxColumn(options=MY_DATA, required=True),
            "분야": st.column_config.SelectboxColumn(options=archive.FIELDS),
            "자료 날짜": st.column_config.DateColumn(format="YYYY-MM-DD"),
        })


def add_files():
    messages, added = [], []
    for file in st.session_state.upload_files:
        choice = st.session_state.upload_category
        guessed = archive.guess_category(file.name) if choice == AUTO else choice
        category = guessed or MY_DATA[0]
        try:
            archive.add(file.name, file.getvalue(), category)
        except ReadError as error:
            messages.append(("error", f"{file.name}: {error}"))
        except archive.DuplicateError as error:
            messages.append(("info", f"{file.name}: 같은 내용의 파일이 이미 있어요. ({error})"))
        else:
            added.append(category)
            if guessed:
                messages.append(("success", f"{file.name}: ‘{category}’에 넣었어요."))
            else:
                messages.append(("warning", f"{file.name}: 분류를 알 수 없어 ‘{category}’에 넣었어요. "
                                            "아래 표에서 맞게 고쳐 주세요."))
    st.session_state.upload_messages = messages or [("warning", "먼저 파일을 골라 주세요.")]
    select_categories(added)
    refresh_table()


def save_table(key, ids):
    for row, changes in st.session_state[key]["edited_rows"].items():
        for name in ("지역", "출처"):
            if name in changes:
                changes[name] = changes[name] or ""
        archive.update(ids[int(row)], changes)
        select_categories([changes["분류"]] if "분류" in changes else [])
    refresh_table()


def trash_file(item_id, name):
    archive.move_to_trash(item_id)
    st.session_state.upload_messages = [("info", f"{name}: projects 폴더 안의 휴지통으로 옮겼어요.")]
    st.session_state.pop("archive_chosen", None)
    refresh_table()


def refresh_table():
    st.session_state.table_version = st.session_state.get("table_version", 0) + 1


def select_categories(categories):
    """새로 넣은 자료의 분류를 ‘내가 가진 자료’에서도 고른 상태로 만든다."""
    answers = st.session_state.answers
    answers["my_data"] = [c for c in MY_DATA if c in answers["my_data"] or c in categories]
    st.session_state.input_my_data = answers["my_data"]


def criteria_step(answers):
    st.subheader("무엇을 기준으로 판단할까요?")
    st.caption("우수사례와 대안을 고를 때 쓰는 기준이에요. 중요도를 누르면 상 → 중 → 하 → 제외로 바뀌어요.")
    for i, (name, (_, hint)) in enumerate(CRITERIA.items()):
        level = answers["levels"][name]
        with st.container(border=True, horizontal=True, vertical_alignment="center"):
            st.markdown(name, width="stretch")
            st.caption(hint, width="content")
            st.button(level, key=f"crit_{i}_{LEVELS[level]}", help="누르면 중요도가 바뀌어요",
                      on_click=next_level, args=(name,))
    if set(answers["levels"].values()) == {"제외"}:
        st.warning("모든 기준이 제외되어 있어요. 한 가지 이상 남겨 주세요.")


def html(body):
    st.html(f'<div class="lab">{body}</div>')


def result_step(answers):
    st.markdown("**내가 정한 내용**")
    levels = [f"{name} {level}" for name, level in answers["levels"].items() if level != "제외"]
    chosen = [
        ("질문", answers["question"].strip() or "없음"),
        ("자료", ", ".join(answers["my_data"] + answers["web_data"]) or "없음"),
        ("기간", answers["period"]),
        ("판단 기준", ", ".join(levels) or "없음"),
    ]
    html('<div class="panel">' + "".join(f"<div><b>{k}</b> · {escape(v)}</div>" for k, v in chosen) + "</div>")

    # 예시와 다른 질문이면 예시를 바로 보여 주지 않는다. 내 결과로 오해할 수 있다.
    if answers["question"].strip() != TOPICS[sample.TOPIC]:
        st.info("**이 질문의 결과는 아직 없어요.** AI가 연결되지 않아 자료를 찾거나 정리하지 못해요.")
        if not st.toggle(f"‘{sample.TOPIC}’ 예시로 화면 모양 보기", key="show_example"):
            return
    st.warning(
        "**여기부터는 내 질문의 결과가 아니라 예시예요.** 아직 AI가 연결되지 않아 자료를 찾지 않았어요. "
        f"미리 넣어 둔 ‘{sample.TOPIC}’ 예시로 화면 모양만 보여 드려요. 예시 속 ‘내 자료’는 가상이에요."
    )

    html(f'<div class="head"><div class="sub">결론(예시) · {sample.TOPIC}</div>'
         f'<div class="main">{sample.CONCLUSION}</div></div>')
    issue_map_and_cases()
    with st.expander("쟁점별 근거와 우수사례를 고른 이유 자세히 보기"):
        evidence()
    options_and_checks()

    st.button("보완하기 (자료 다시 고르기)", key="improve", on_click=go, args=(1,))
    st.markdown("**이 결과로 이어서 만들기**")
    with st.container(horizontal=True):
        for name in OUTPUTS:
            st.button(name, key=f"out_{name}", disabled=True)
    st.caption("아직 준비 중이에요. 정책제언과 기획안 초안을 먼저 만들고, 나머지는 2단계에서 열려요.")


def issue_map_and_cases():
    cells = "<span></span>" + "".join(f'<span class="col">{c}</span>' for c in sample.SOURCE_COLUMNS)
    for issue in sample.ISSUES:
        cells += f'<span class="name">{issue["name"]}</span>'
        cells += "".join(f'<span class="cell n{min(n, 2)}">{n or "–"}</span>' for n in issue["counts"])
    cases = "".join(
        f'<div class="item"><div class="row"><span>{c["name"]}</span>'
        f'<span class="badge {"local" if c["kind"] == "광역" else ""}">{c["kind"]}</span></div>'
        f'<div class="sub">{c["summary"]}</div></div>' for c in sample.CASES)
    html('<div class="two"><div class="panel"><div class="title">쟁점 × 근거 지도</div>'
         '<div class="sub">칸 = 그 쟁점을 뒷받침하는 자료 수. 색이 진할수록 근거가 많아요.</div>'
         f'<div style="overflow-x:auto"><div class="map">{cells}</div></div>'
         f'<div class="gap">{sample.GAP_NOTICE}</div></div>'
         f'<div class="panel"><div class="title">우수사례</div>{cases}</div></div>')


def evidence():
    st.table([{"쟁점": i["name"], "내 자료 (가상)": i["mine"], "외부 자료 (실제)": i["outside"]}
              for i in sample.ISSUES])
    st.markdown("**우수사례를 고른 이유** (AI가 자료를 보고 판단한 것)")
    st.markdown("\n".join(f"- [{c['name']}]({c['url']}): {c['reason']}" for c in sample.CASES))


def options_and_checks():
    options = "".join(
        f'<div class="item {"best" if o["rank"] == 1 else ""}">'
        f'<span class="badge {"first" if o["rank"] == 1 else ""}">추천 {o["rank"]}순위</span>'
        f'<div style="font-size:16px;font-weight:700;margin:6px 0">{o["name"]}</div>'
        f'<div class="sub">{o["summary"]}<br>비용 <b>{o["cost"]}</b> (AI 추정)<br>'
        f'예상 반론: {o["objection"]}</div></div>' for o in sample.OPTIONS)
    checks = "".join(f'<div class="item {c["kind"]}"><b>{c["title"]}</b><br>{c["text"]}</div>'
                     for c in sample.CHECKS)
    html(f'<div class="panel"><div class="title">정책대안 비교</div><div class="cards">{options}</div></div>')
    html(f'<div class="panel"><div class="title">비판적으로 검증하기</div><div class="cards">{checks}</div></div>')


def move_buttons(current):
    with st.container(horizontal=True, horizontal_alignment="distribute"):
        if current > 0:
            st.button("이전", key="prev", on_click=go, args=(current - 1,))
        else:
            st.space("small")
        st.button(NEXT_LABELS[current], key="next", type="primary", on_click=go,
                  args=((current + 1) % len(STEPS),))


st.set_page_config(page_title="정책랩", layout="wide")
st.html(CSS)
init_state()

step = st.session_state.step
st.caption("정책랩")
st.title("단계별로 진행하기", anchor=False)
step_bar(step)
if step == 3:
    result_step(st.session_state.answers)
else:
    with st.container(border=True, key="card"):
        [topic_step, data_step, criteria_step][step](st.session_state.answers)
move_buttons(step)
