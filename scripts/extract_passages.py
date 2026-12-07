"""Pull short windows around headline figures from downloaded PDFs."""

from __future__ import annotations

import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1] / "source-logs" / "fulltext"

QUERIES = {
    "SRC001": ["27.3", "27%", "iron", "74", "plankton", "11.0"],
    "SRC003": ["1000", "50 year", "Martin", "70%"],
    "SRC004": ["17048", "17,048", "1257", "1,257", "244", "628"],
    "SRC007": ["accepted", "methodology", "1257", "framework"],
    "SRC009": ["Annex 4", "ocean fertilization", "legitimate scientific"],
    "SRC011": ["30 t", "2-3", "2–3", "sinking", "biochar", "net"],
    "SRC015": ["territorial", "landfill", "open ocean", "methane"],
    "SRC031": ["0.1", "macroalgae", "1000", "$100"],
    "SRC034": ["2.2", "0.002", "5.2", "0.3"],
    "SRC037": ["75%", "52%", "overshoot", "gigatonne"],
}


def pages_text(path: Path, limit_pages: int = 40) -> list[str]:
    reader = PdfReader(str(path))
    out = []
    n = min(len(reader.pages), limit_pages)
    for i in range(n):
        try:
            out.append(reader.pages[i].extract_text() or "")
        except Exception as exc:  # noqa: BLE001
            out.append(f"[extract error {exc}]")
    return out


def windows(text: str, needle: str, radius: int = 280) -> list[str]:
    hits = []
    low = text.lower()
    nlow = needle.lower()
    start = 0
    while len(hits) < 3:
        i = low.find(nlow, start)
        if i < 0:
            break
        a = max(0, i - radius)
        b = min(len(text), i + len(needle) + radius)
        snippet = re.sub(r"\s+", " ", text[a:b]).strip()
        hits.append(snippet)
        start = i + len(needle)
    return hits


def main() -> None:
    for sid, needles in QUERIES.items():
        path = ROOT / f"{sid}.pdf"
        if not path.exists():
            print(f"\n## {sid} MISSING PDF")
            continue
        pages = pages_text(path, 50 if sid != "SRC011" else 80)
        blob = "\n".join(f"\n--- p{i+1} ---\n{t}" for i, t in enumerate(pages))
        (ROOT / f"{sid}.extract.txt").write_text(blob, encoding="utf-8")
        print(f"\n## {sid} pages_extracted={len(pages)} chars={len(blob)}")
        for needle in needles:
            hits = windows(blob, needle)
            print(f"  [{needle}] {len(hits)} hits")
            if hits:
                print("   ", hits[0][:420].replace("\n", " "))


if __name__ == "__main__":
    main()
