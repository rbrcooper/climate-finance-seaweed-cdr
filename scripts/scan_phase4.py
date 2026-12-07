"""Print windows around Phase 4 keywords in saved HTML."""

from __future__ import annotations

import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "source-logs" / "fulltext"

NEEDLES = {
    "SRC019": ["wood", "limestone", "Shopify", "Microsoft", "50,000", "kelp", "ship"],
    "SRC020": ["21,000", "21000", "50 million", "Shopify", "shut", "Microsoft"],
    "SRC021": ["sink", "sinking", "ocean floor", "commercial", "biomass"],
    "SRC022": ["SeaClear", "AlgaePonix", "paddock", "Vincent"],
    "SRC023": ["carbon", "certif", "Quintana", "engineering", "fee"],
    "SRC024": ["million", "convertible", "Mexico", "Puerto", "biostimulant", "loan"],
    "SRC025": ["million", "biostimulant", "emulsif", "methane", "convertible"],
    "SRC026": ["Gold Standard", "validation", "Carbonwave", "Sargassum"],
    "SRC027": ["Canaria", "biochar", "hectare", "2026", "SAF"],
    "SRC016": ["financing", "shut", "operations"],
}


def text_of(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"<script[\s\S]*?</script>", " ", raw, flags=re.I)
    raw = re.sub(r"<style[\s\S]*?</style>", " ", raw, flags=re.I)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", raw)


def main() -> None:
    for sid, keys in NEEDLES.items():
        path = BASE / f"{sid}.html"
        if not path.exists():
            print(sid, "MISSING")
            continue
        text = text_of(path)
        (BASE / f"{sid}.txt").write_text(text, encoding="utf-8")
        low = text.lower()
        print(f"\n## {sid} chars {len(text)}")
        for key in keys:
            i = low.find(key.lower())
            print(f"  {key}: {'yes' if i >= 0 else 'NO'}")
            if i >= 0:
                print("   ", text[max(0, i - 140) : i + 240])


if __name__ == "__main__":
    main()
