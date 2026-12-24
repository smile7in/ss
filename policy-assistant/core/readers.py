"""파일 읽기: hwpx·pdf·docx·txt에서 글자를 꺼낸다 (PRD A-1).

xlsx와 녹음 파일(글로 변환, D-4)은 아직 지원하지 않는다.
"""
import io
import re
import zipfile

from docx import Document
from docx.table import Table
from lxml import etree
from pypdf import PdfReader

FILE_TYPES = ["hwpx", "pdf", "docx", "txt"]
MAX_HWPX_XML = 100 * 1024 * 1024  # 압축을 푼 본문이 이보다 크면 비정상 파일로 본다


class ReadError(Exception):
    """화면에 그대로 보여 줄 수 있는 쉬운 말로 된 오류."""


def read_text(filename, data):
    """파일 내용(bytes)에서 글자를 꺼낸다. 읽을 수 없으면 ReadError를 낸다."""
    ext = filename.rsplit(".", 1)[-1].lower()
    readers = {"hwpx": _read_hwpx, "pdf": _read_pdf, "docx": _read_docx, "txt": _read_txt}
    if ext not in readers:
        raise ReadError("지원하지 않는 형식이에요. hwpx, pdf, docx, txt 파일로 바꿔서 올려 주세요.")
    try:
        text = readers[ext](data)
    except ReadError:
        raise
    except Exception as error:  # 라이브러리마다 오류 종류가 달라 한곳에서 쉬운 말로 바꾼다
        raise ReadError("파일을 열 수 없어요. 파일이 깨졌거나 암호가 걸려 있는지 확인해 주세요.") from error
    text = re.sub(r"\n{3,}", "\n\n", text.replace("\x00", "")).strip()
    if not text:
        hint = " 스캔한 그림으로 된 PDF일 수 있어요." if ext == "pdf" else ""
        raise ReadError(f"글자를 찾지 못했어요.{hint}")
    return text


def _read_txt(data):
    for encoding in ("utf-8-sig", "cp949", "utf-16"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            pass
    raise ReadError("글자가 깨져서 읽을 수 없어요. 메모장에서 UTF-8로 다시 저장해 주세요.")


def _read_pdf(data):
    return "\n\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)


def _read_docx(data):
    lines = []
    for block in Document(io.BytesIO(data)).iter_inner_content():
        if isinstance(block, Table):
            lines += [" | ".join(cell.text.strip() for cell in row.cells) for row in block.rows]
        else:
            lines.append(block.text)
    return "\n".join(lines)


def _read_hwpx(data):
    """hwpx는 XML 묶음(zip)이다. 본문은 Contents/section0.xml, section1.xml … 에 있다."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        sections = [i for i in archive.infolist() if re.fullmatch(r"Contents/section\d+\.xml", i.filename)]
        if not sections:
            raise ReadError("한글 본문을 찾지 못했어요. 한글에서 hwpx로 다시 저장해 주세요.")
        if sum(i.file_size for i in sections) > MAX_HWPX_XML:
            raise ReadError("파일이 너무 커서 읽을 수 없어요.")
        sections.sort(key=lambda i: int(re.search(r"\d+", i.filename).group()))
        parser = etree.XMLParser(resolve_entities=False, no_network=True)
        return "\n".join(_hwpx_section(etree.fromstring(archive.read(i), parser)) for i in sections)


def _hwpx_section(root):
    lines = []
    for paragraph in root.iter("{*}p"):
        # 표 안의 문단은 바깥 문단 속에 들어 있으므로, 이 문단에 바로 속한 글자만 모은다
        texts = ["".join(t.itertext()) for t in paragraph.iter("{*}t")
                 if next(t.iterancestors("{*}p")) is paragraph]
        if line := "".join(texts).strip():
            lines.append(line)
    return "\n".join(lines)
