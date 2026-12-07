"""Download Phase 4 commercial pages. Record what actually came back."""

from __future__ import annotations

from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

OUT = Path(__file__).resolve().parents[1] / "source-logs" / "fulltext"
OUT.mkdir(parents=True, exist_ok=True)

TARGETS = [
    ("SRC017", "https://www.axios.com/pro/climate-deals/2024/06/17/running-tide-shuts-down"),
    ("SRC018", "https://www.latitudemedia.com/news/running-tides-final-year/"),
    ("SRC019", "https://www.canarymedia.com/articles/carbon-removal/under-the-sea-running-tides-ill-fated-adventure-in-ocean-carbon-removal"),
    ("SRC020", "https://www.mainepublic.org/climate/2024-06-20/once-promising-maine-carbon-capture-company-shutters"),
    ("SRC021", "https://www.seafields.eco/blog/responsiblesargassummanagement"),
    ("SRC022", "https://www.seafields.eco/roadmap-seafields"),
    ("SRC023", "https://www.subnational.finance/projet/mexico-seafields/"),
    ("SRC024", "https://disclosures.ifc.org/project-detail/SII/609486/carbonwave-cnc"),
    ("SRC025", "https://www.ifc.org/en/pressroom/2026/ifc-and-carbonwave-turn-a-growing-climate-threat-into-sustainable-economic-opportu"),
    ("SRC026", "https://www.carbonomics.earth/project-highlights"),
    ("SRC027", "https://www.macrocarbon.world/en/"),
    ("SRC016", "https://www.linkedin.com/posts/runningtide_running-tide-was-built-for-our-kids-activity-7207486961052192768-ekPW"),
]

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"


def main() -> None:
    for sid, url in TARGETS:
        req = Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
        try:
            with urlopen(req, timeout=45) as resp:
                data = resp.read()
                code = getattr(resp, "status", 200)
                final = resp.geturl()
        except HTTPError as exc:
            print(sid, "HTTP", exc.code)
            continue
        except URLError as exc:
            print(sid, "ERR", exc)
            continue
        path = OUT / f"{sid}.html"
        path.write_bytes(data)
        text = data.decode("utf-8", "replace").lower()
        print(sid, code, len(data), "final", final[:80], "login" if "sign in" in text or "log in" in text else "")


if __name__ == "__main__":
    main()
