# 대본.txt → FrugalGPT_발표자료.html 의 <template class="script"> 반영
# 사용: python 대본반영.py          (txt → html)
#       python 대본반영.py --뽑기   (html → txt)
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HTML = ROOT / "FrugalGPT_발표자료.html"
TXT = ROOT / "대본.txt"

HEAD = """\
# FrugalGPT 발표 대본
# 슬라이드마다 --- 구분선. 저장 후 대본반영.bat 실행 → HTML에 반영 (Live Server 불필요)
# #01 제목 줄은 메모용(반영 시 대본에 안 들어감). 본문 줄바꿈은 편집용—반영 시 한 문단으로 합쳐짐.

"""


def normalize_script(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def wrap_script_for_display(text: str) -> str:
    text = normalize_script(text)
    if not text:
        return text
    text = re.sub(r"\s+([B-E]는 )", r"\n\1", text)
    for sep in ("첫째,", "둘째,", "셋째,"):
        text = re.sub(rf"\s+({re.escape(sep)})", r"\n\1", text)
    parts = re.split(r"(?<=[.?!?])\s+", text)
    lines = [p.strip() for p in parts if p.strip()]
    return "\n".join(lines)


def slide_order(html: str) -> list[str]:
    return re.findall(r'<section id="(slide-\d+)"', html)


def slide_title(html: str, sid: str) -> str:
    m = re.search(
        rf'id="{re.escape(sid)}"[^>]*>.*?<h1[^>]*>(.*?)</h1>',
        html,
        re.DOTALL,
    )
    if not m:
        return sid
    t = re.sub(r"<[^>]+>", " ", m.group(1)).strip()
    return re.sub(r"\s+", " ", t)


def extract_scripts(html: str) -> list[str]:
    slides = slide_order(html)
    out = []
    for sid in slides:
        m = re.search(
            rf'id="{re.escape(sid)}"[^>]*>.*?<template class="script">(.*?)</template>',
            html,
            re.DOTALL,
        )
        out.append(m.group(1).strip() if m else "")
    return out


def export_txt():
    html = HTML.read_text(encoding="utf-8")
    slides = slide_order(html)
    scripts = extract_scripts(html)
    parts = [HEAD]
    for i, (sid, script) in enumerate(zip(slides, scripts), 1):
        title = slide_title(html, sid)
        parts.append("---\n")
        parts.append(f"# {i:02d} {title}\n")
        parts.append(wrap_script_for_display(script) + "\n\n")
    TXT.write_text("".join(parts), encoding="utf-8")
    print(f"대본.txt 저장 ({len(slides)}장)")


def parse_txt(raw: str) -> list[str]:
    raw = raw.lstrip("\ufeff")
    blocks = re.split(r"\r?\n---\r?\n", raw)
    scripts: list[str] = []
    for block in blocks:
        lines = []
        for line in block.splitlines():
            if line.strip().startswith("#"):
                continue
            lines.append(line)
        text = normalize_script("\n".join(lines))
        if text:
            scripts.append(text)
    return scripts


def format_txt():
    raw = TXT.read_text(encoding="utf-8").lstrip("\ufeff")
    blocks = re.split(r"\r?\n---\r?\n", raw)
    parts = [HEAD]
    slides = 0
    for block in blocks:
        if not block.strip():
            continue
        title_line = None
        body_lines: list[str] = []
        for line in block.splitlines():
            s = line.strip()
            if re.match(r"#\s*\d{2}\s+", s) and title_line is None:
                title_line = s if s.startswith("#") else "# " + s
                continue
            if s.startswith("#") and title_line is None:
                continue
            body_lines.append(line)
        text = normalize_script("\n".join(body_lines))
        if not text:
            continue
        parts.append("---\n")
        if title_line:
            parts.append(title_line + "\n")
        parts.append(wrap_script_for_display(text) + "\n\n")
        slides += 1
    TXT.write_text("".join(parts), encoding="utf-8")
    print(f"대본.txt 줄바꿈 정리 ({slides}장)")


def apply_txt():
    html = HTML.read_text(encoding="utf-8")
    scripts = parse_txt(TXT.read_text(encoding="utf-8"))
    slides = slide_order(html)
    if len(scripts) != len(slides):
        print(
            f"오류: 대본 블록 {len(scripts)}개, 슬라이드 {len(slides)}개 — 개수를 맞춰 주세요."
        )
        sys.exit(1)
    for sid, script in zip(slides, scripts):
        pattern = (
            rf'(<section id="{re.escape(sid)}"[^>]*>.*?<template class="script">)'
            rf".*?"
            rf"(</template>)"
        )
        repl = rf"\1{script}\2"
        new_html, n = re.subn(pattern, repl, html, count=1, flags=re.DOTALL)
        if n != 1:
            print(f"오류: {sid} 반영 실패")
            sys.exit(1)
        html = new_html
    HTML.write_text(html, encoding="utf-8")
    print(f"HTML 반영 완료 ({len(slides)}장)")


if __name__ == "__main__":
    if "--포맷" in sys.argv or "-f" in sys.argv:
        format_txt()
    elif "--뽑기" in sys.argv or "-e" in sys.argv:
        export_txt()
    else:
        if not TXT.is_file():
            export_txt()
            print("대본.txt가 없어 HTML에서 먼저 뽑았습니다.")
        else:
            apply_txt()