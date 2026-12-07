"""Download primary texts the conclusions depend on. Record HTTP outcome. Do not invent content."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "source-logs" / "fulltext"
OUT.mkdir(parents=True, exist_ok=True)

# Direct PDF or HTML targets. Paywalled hosts may return abstract HTML only.
TARGETS = [
    ("SRC001", "https://bg.copernicus.org/articles/23/3735/2026/bg-23-3735-2026.pdf"),
    ("SRC002", "https://www.nature.com/articles/s41467-021-22837-2.pdf"),
    ("SRC003", "https://iopscience.iop.org/article/10.1088/1748-9326/ac0be0/pdf"),
    ("SRC004", "https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2022.966304/pdf"),
    ("SRC005", "https://www.nature.com/articles/s41477-022-01305-9.pdf"),
    ("SRC007", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2026.1761760/pdf"),
    ("SRC009", "https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/LC-LP/2013/LP.4(8).pdf"),
    ("SRC011", "https://www.sintef.no/globalassets/sintef-ocean/rapporter/jip-seaweed-carbon-solutions-final-report_june2026.pdf"),
    ("SRC015", "https://globalgoals.goldstandard.org/standards/436_V1.0_WM_Methodology-for-collection-of-macroalgae-to-avoid-emissions-from-decomposition.pdf"),
    ("SRC029", "https://blogs.law.columbia.edu/climatechange/files/2026/10/LC-48-5-2-Draft-revised-Biomass-Sinking-Assessment-Framework-Secretariat.pdf"),
    ("SRC031", "https://www.stateofcdr.org/asset/SoCDR-Ed3_Chapter-10_Final.pdf"),
    ("SRC032", "https://www.nature.com/articles/s41467-026-73168-z.pdf"),
    ("SRC033", "https://www.nature.com/articles/s43247-026-03342-0.pdf"),
    ("SRC034", "https://www.stateofcdr.org/asset/The-State-of-CDR-Executive-summary_June-2026.pdf"),
    ("SRC037", "https://www.stateofcdr.org/asset/SoCDR-Ed3_Chapter-8_Final.pdf"),
]

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-archive/1.0"


def fetch(sid: str, url: str) -> dict:
    req = Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,text/html,*/*"})
    try:
        with urlopen(req, timeout=60) as resp:
            data = resp.read()
            ctype = resp.headers.get("Content-Type", "")
            final = resp.geturl()
            code = getattr(resp, "status", 200)
    except HTTPError as exc:
        return {"source_id": sid, "url": url, "status": exc.code, "error": str(exc), "bytes": 0}
    except URLError as exc:
        return {"source_id": sid, "url": url, "status": None, "error": str(exc), "bytes": 0}

    head = data[:8]
    is_pdf = head.startswith(b"%PDF")
    ext = "pdf" if is_pdf else "html"
    path = OUT / f"{sid}.{ext}"
    path.write_bytes(data)
    return {
        "source_id": sid,
        "url": url,
        "final_url": final,
        "status": code,
        "content_type": ctype,
        "bytes": len(data),
        "saved": str(path.name),
        "is_pdf": is_pdf,
    }


def main() -> None:
    results = [fetch(sid, url) for sid, url in TARGETS]
    (OUT / "_fetch_log.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    for r in results:
        print(
            r["source_id"],
            r.get("status"),
            r.get("bytes"),
            r.get("saved") or r.get("error"),
            "PDF" if r.get("is_pdf") else "",
        )


if __name__ == "__main__":
    main()
