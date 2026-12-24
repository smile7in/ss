"""모듈 6 정책 지식 아카이브 (PRD K-1, K-2의 일부).

내 자료를 projects/archive 폴더에 파일 하나당 폴더 하나로 쌓는다.
    원본 파일, text.txt(꺼낸 글), meta.json(분류 등)
projects 폴더는 GitHub에 올라가지 않는다.
뜻이 비슷한 내용까지 찾는 검색(K-4)과 AI 자동 분류는 아직 없다.
"""
import hashlib
import json
import re
from datetime import date, datetime
from pathlib import Path

from core.readers import read_text

ROOT = Path(__file__).resolve().parent.parent / "projects" / "archive"
TRASH = ROOT.parent / "휴지통"

CATEGORIES = ["회의록", "녹음파일", "인터뷰", "컨설팅 자료", "현장점검 보고서"]
FIELDS = ["참여", "일자리", "주거", "교육", "복지·문화", "마음건강"]
EDITABLE = ["분류", "분야", "지역", "자료 날짜", "출처"]
_KEYWORDS = {
    "회의록": ["회의", "간담회"],
    "녹음파일": ["녹음", "녹취"],
    "인터뷰": ["인터뷰", "면담", "fgi"],
    "컨설팅 자료": ["컨설팅", "자문"],
    "현장점검 보고서": ["현장", "점검"],
}


class DuplicateError(Exception):
    """같은 내용의 파일이 이미 있다."""


def guess_category(filename):
    """파일 이름으로 분류를 짐작한다. 모르면 None."""
    # '간담회 녹취'처럼 겹치면 더 구체적인 녹음·인터뷰를 먼저 고른다
    for category in ["녹음파일", "인터뷰", "컨설팅 자료", "현장점검 보고서", "회의록"]:
        if any(word in filename.lower() for word in _KEYWORDS[category]):
            return category
    return None


def guess_date(filename):
    """파일 이름의 20250312, 2025-03-12, 2025.3.12 같은 날짜를 찾는다. 없으면 None."""
    for pattern in (r"(?<!\d)(20\d\d)[-._년 ]+(\d{1,2})[-._월 ]+(\d{1,2})(?!\d)",
                    r"(?<!\d)(20\d\d)(\d\d)(\d\d)(?!\d)"):
        if match := re.search(pattern, filename):
            try:
                return date(*map(int, match.groups())).isoformat()
            except ValueError:
                pass
    return None


def add(filename, data, category):
    """파일을 읽어 아카이브에 넣는다. 읽지 못하면 ReadError, 이미 있으면 DuplicateError."""
    item_id = hashlib.sha256(data).hexdigest()[:16]
    folder = ROOT / item_id
    if (folder / "meta.json").exists():
        raise DuplicateError(_load(folder)["이름"])
    text = read_text(filename, data)
    stem, ext = filename.rsplit(".", 1)
    safe_name = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", stem)[:80].strip(" .") or "자료"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"원본_{safe_name}.{ext.lower()}").write_bytes(data)
    (folder / "text.txt").write_text(text, encoding="utf-8")
    _save(folder, {
        "이름": filename, "분류": category, "분야": None, "지역": "",
        "자료 날짜": guess_date(filename), "출처": "",
        "글자 수": len(text), "넣은 때": datetime.now().isoformat(timespec="seconds"),
    })
    return item_id


def items():
    """아카이브의 자료 목록. 최근에 넣은 것이 먼저다."""
    found = [{"id": path.parent.name, **_load(path.parent)} for path in ROOT.glob("*/meta.json")]
    return sorted(found, key=lambda item: (item["넣은 때"], item["id"]), reverse=True)


def update(item_id, changes):
    folder = _folder(item_id)
    meta = _load(folder)
    meta.update({name: value for name, value in changes.items() if name in EDITABLE})
    _save(folder, meta)


def text_of(item_id):
    return (_folder(item_id) / "text.txt").read_text(encoding="utf-8")


def move_to_trash(item_id):
    """지우지 않고 projects/휴지통으로 옮긴다. 되돌리려면 폴더를 archive로 다시 옮기면 된다."""
    TRASH.mkdir(parents=True, exist_ok=True)
    _folder(item_id).rename(TRASH / f"{datetime.now():%Y%m%d-%H%M%S}_{item_id}")


def _folder(item_id):
    if not re.fullmatch(r"[0-9a-f]{16}", item_id):
        raise ValueError(item_id)
    return ROOT / item_id


def _load(folder):
    return json.loads((folder / "meta.json").read_text(encoding="utf-8"))


def _save(folder, meta):
    (folder / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
