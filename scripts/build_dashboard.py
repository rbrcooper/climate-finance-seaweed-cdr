"""Build seaweed CDR report exhibit, rankings and poster-update figures from CSVs."""

from __future__ import annotations

import csv
import json
import math
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEBUG_LOG = ROOT.parent / ".cursor" / "debug-21bd02.log"


def _agent_log(location: str, message: str, data: dict, hypothesis_id: str = "layout") -> None:
    # #region agent log
    try:
        payload = {
            "sessionId": "21bd02",
            "timestamp": int(time.time() * 1000),
            "location": location,
            "message": message,
            "data": data,
            "hypothesisId": hypothesis_id,
            "runId": data.get("runId", "build"),
        }
        DEBUG_LOG.parent.mkdir(parents=True, exist_ok=True)
        with DEBUG_LOG.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(payload) + "\n")
    except OSError:
        pass
    # #endregion
DATA = ROOT / "data"
DASH = ROOT / "dashboard"
RANK = ROOT / "rankings"
POSTER = ROOT / "poster-update"


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def esc(s: str | None) -> str:
    return (
        (s or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fmt_num(row: dict[str, str]) -> str:
    low = (row.get("value_low") or "").strip()
    high = (row.get("value_high") or "").strip()
    point = (row.get("value_point") or "").strip()
    unit = (row.get("unit") or "").strip()
    if low and high and low != high:
        core = f"{low}–{high}"
    elif point:
        core = point
    elif low:
        core = low
    elif high:
        core = high
    else:
        core = "—"
    if unit in {"", "class"}:
        return core
    return f"{core} {unit}".strip()


def claim_map(claims: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    return {c["claim_id"]: c for c in claims}


def calc_map(calcs: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    return {c["calc_id"]: c for c in calcs}


def log_x(value: float, vmin: float, vmax: float, x0: float, x1: float) -> float:
    return x0 + (math.log10(value) - math.log10(vmin)) / (math.log10(vmax) - math.log10(vmin)) * (x1 - x0)


def svg_cost() -> str:
    # Published points from dataset
    points = [
        (480, "DeAngelo optimistic", "CLM012"),
        (1257, "Coleman optimised", "CALC008"),
        (17048, "Coleman baseline", "CALC007"),
    ]
    brief_lo, brief_hi = 710, 1300
    vmin, vmax = 300, 25000
    x0, x1 = 160, 980
    y = 110

    ticks = [500, 1000, 2000, 5000, 10000, 20000]
    tick_marks = []
    for t in ticks:
        x = log_x(t, vmin, vmax, x0, x1)
        label = f"${t // 1000}k" if t >= 1000 else f"${t}"
        if t == 1000:
            label = "$1k"
        tick_marks.append(
            f'<line x1="{x:.1f}" y1="{y - 8}" x2="{x:.1f}" y2="{y + 8}" stroke="#9aa39c"/>'
            f'<text x="{x:.1f}" y="{y + 28}" text-anchor="middle" class="axis">{label}</text>'
        )

    dots = []
    for val, label, src in points:
        x = log_x(val, vmin, vmax, x0, x1)
        money = f"${val:,}"
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y}" r="7" fill="#1b4332"/>'
            f'<text x="{x:.1f}" y="{y - 18}" text-anchor="middle" class="label">{esc(label)}</text>'
            f'<text x="{x:.1f}" y="{y - 36}" text-anchor="middle" class="value">{money}</text>'
            f'<text x="{x:.1f}" y="{y + 48}" text-anchor="middle" class="src">{src}</text>'
        )

    bx0 = log_x(brief_lo, vmin, vmax, x0, x1)
    bx1 = log_x(brief_hi, vmin, vmax, x0, x1)
    bracket = (
        f'<rect x="{bx0:.1f}" y="{y - 52}" width="{bx1 - bx0:.1f}" height="104" fill="#d8e2dc" opacity="0.45"/>'
        f'<line x1="{bx0:.1f}" y1="{y - 52}" x2="{bx0:.1f}" y2="{y + 52}" stroke="#5c6b61" stroke-dasharray="3 3"/>'
        f'<line x1="{bx1:.1f}" y1="{y - 52}" x2="{bx1:.1f}" y2="{y + 52}" stroke="#5c6b61" stroke-dasharray="3 3"/>'
        f'<text x="{(bx0 + bx1) / 2:.1f}" y="42" text-anchor="middle" class="note">Disputed external band $710–1,300 (CALC012)</text>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 220" role="img" aria-label="Open-ocean kelp sinking unit costs on a log scale">
  <style>
    .title {{ font: 600 15px 'Segoe UI', sans-serif; fill: #14221c; }}
    .label {{ font: 12px 'Segoe UI', sans-serif; fill: #14221c; }}
    .value {{ font: 700 13px 'Segoe UI', sans-serif; fill: #1b4332; }}
    .axis {{ font: 11px 'Segoe UI', sans-serif; fill: #5d6b63; }}
    .src {{ font: 10px 'Segoe UI', sans-serif; fill: #7a8680; }}
    .note {{ font: 11px 'Segoe UI', sans-serif; fill: #5d6b63; }}
    .foot {{ font: 11px 'Segoe UI', sans-serif; fill: #5d6b63; }}
  </style>
  <text x="24" y="24" class="title">Published open-ocean kelp-sinking costs, log scale ($ / tCO₂eq)</text>
  <line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#14221c" stroke-width="1.5"/>
  {bracket}
  {''.join(tick_marks)}
  {''.join(dots)}
  <text x="24" y="200" class="foot">Coastal Sargassum/biochar $120–$280 band not drawn: no opened peer-reviewed source (CALC013).</text>
</svg>"""


def svg_haircut() -> str:
    # Left panel cascade
    left = """
  <text x="24" y="24" class="title">From one wet tonne of kelp</text>
  <rect x="40" y="48" width="200" height="46" rx="8" fill="#e8eee9" stroke="#c5d0c8"/>
  <text x="140" y="68" text-anchor="middle" class="value">1.0 t wet</text>
  <text x="140" y="84" text-anchor="middle" class="src">CALC001</text>
  <path d="M140 94 L140 112" stroke="#14221c" marker-end="url(#arrow)"/>
  <rect x="40" y="116" width="200" height="46" rx="8" fill="#d7e5db" stroke="#a9c3b2"/>
  <text x="140" y="136" text-anchor="middle" class="value">0.110 tCO₂ gross</text>
  <text x="140" y="152" text-anchor="middle" class="src">CALC003</text>
  <path d="M140 162 L140 180" stroke="#14221c" marker-end="url(#arrow)"/>
  <rect x="40" y="184" width="200" height="52" rx="8" fill="#1b4332"/>
  <text x="140" y="206" text-anchor="middle" class="valuew">0.030 tCO₂</text>
  <text x="140" y="224" text-anchor="middle" class="srcw">after 27% air–sea factor · CALC004</text>
"""
    right = """
  <text x="320" y="24" class="title">Separate biochar accounting</text>
  <rect x="320" y="48" width="340" height="88" rx="10" fill="#f7f4ee" stroke="#d7d0c4"/>
  <text x="340" y="78" class="value">~30 t wet / tCO₂ in biochar</text>
  <text x="340" y="98" class="label">Carbon stored in solid product, not yet a lifecycle credit.</text>
  <text x="340" y="118" class="src">CALC009 · CLM025</text>
  <rect x="320" y="152" width="340" height="88" rx="10" fill="#f8ece4" stroke="#e2c7b0"/>
  <text x="340" y="182" class="value">Emissions 2–3× removals</text>
  <text x="340" y="202" class="label">Current SINTEF/DNV design is not net-negative.</text>
  <text x="340" y="222" class="src">CALC010 · CLM024</text>
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 270" role="img" aria-label="Haircut chain from wet biomass to net atmospheric and biochar">
  <defs>
    <marker id="arrow" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto">
      <path d="M0,0 L8,4 L0,8 Z" fill="#14221c"/>
    </marker>
  </defs>
  <style>
    .title {{ font: 600 15px 'Segoe UI', sans-serif; fill: #14221c; }}
    .label {{ font: 12px 'Segoe UI', sans-serif; fill: #3d4a43; }}
    .value {{ font: 700 14px 'Segoe UI', sans-serif; fill: #14221c; }}
    .valuew {{ font: 700 14px 'Segoe UI', sans-serif; fill: #f4faf7; }}
    .src {{ font: 10px 'Segoe UI', sans-serif; fill: #7a8680; }}
    .srcw {{ font: 10px 'Segoe UI', sans-serif; fill: #b7d0c4; }}
  </style>
  {left}
  {right}
  <line x1="290" y1="40" x2="290" y2="250" stroke="#d7d0c4"/>
</svg>"""


def svg_delivery() -> str:
    # Left disputed claim; right market delivery ratio
    left = """
  <text x="24" y="24" class="title">Running Tide claimed delivery</text>
  <rect x="40" y="50" width="280" height="120" rx="10" fill="#f8ece4" stroke="#e2c7b0"/>
  <text x="180" y="100" text-anchor="middle" class="big">21–22 ktCO₂</text>
  <text x="180" y="128" text-anchor="middle" class="label">Company claim · status disputed</text>
  <text x="180" y="150" text-anchor="middle" class="src">CLM031 · SRC018–SRC020</text>
"""
    # Right: 100% sold vs <4% delivered
    sold_h = 140
    del_h = sold_h * 0.04
    right = f"""
  <text x="380" y="24" class="title">Durable removal market (all methods)</text>
  <rect x="420" y="50" width="54" height="{sold_h}" fill="#d7e0da"/>
  <rect x="520" y="{50 + sold_h - del_h:.1f}" width="54" height="{del_h:.1f}" fill="#1b4332"/>
  <text x="447" y="210" text-anchor="middle" class="src">Sold</text>
  <text x="547" y="210" text-anchor="middle" class="src">Delivered</text>
  <text x="447" y="42" text-anchor="middle" class="label">100%</text>
  <text x="547" y="{50 + sold_h - del_h - 8:.1f}" text-anchor="middle" class="value">&lt;4%</text>
  <text x="500" y="236" text-anchor="middle" class="src">CALC014 · OCP citing cdr.fyi · not seaweed-only</text>
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 260" role="img" aria-label="Delivery claims versus market delivery ratio">
  <style>
    .title {{ font: 600 15px 'Segoe UI', sans-serif; fill: #14221c; }}
    .label {{ font: 12px 'Segoe UI', sans-serif; fill: #3d4a43; }}
    .value {{ font: 700 13px 'Segoe UI', sans-serif; fill: #1b4332; }}
    .big {{ font: 700 28px Georgia, serif; fill: #8a4b12; }}
    .src {{ font: 10px 'Segoe UI', sans-serif; fill: #7a8680; }}
  </style>
  {left}
  <line x1="350" y1="40" x2="350" y2="240" stroke="#d7d0c4"/>
  {right}
</svg>"""


def write_svgs() -> dict[str, str]:
    figs = {
        "cost_ranges.svg": svg_cost(),
        "haircut_chain.svg": svg_haircut(),
        "delivery_gap.svg": svg_delivery(),
    }
    DASH.mkdir(parents=True, exist_ok=True)
    POSTER.mkdir(parents=True, exist_ok=True)
    for name, content in figs.items():
        (DASH / name).write_text(content, encoding="utf-8")
        (POSTER / name).write_text(content, encoding="utf-8")
    return figs


def build_rankings(cases: list[dict[str, str]]) -> None:
    order = {
        "potentially_financeable_with_conditions": 1,
        "research_pilot_case": 2,
        "unbankable_today": 3,
    }
    ranked = sorted(cases, key=lambda c: order.get(c.get("financeability", ""), 99))
    rows = []
    for i, c in enumerate(ranked, 1):
        rows.append(
            {
                "rank": str(i),
                "case_id": c["case_id"],
                "name": c["name"],
                "pathway": c["pathway"],
                "financeability": c["financeability"],
                "net_removal_evidence": c["net_removal_evidence"],
                "permanence": c["permanence"],
                "mrv_readiness": c["mrv_readiness"],
                "ecological_regulatory_risk": c["ecological_regulatory_risk"],
                "unit_economics": c["unit_economics"],
                "revenue_diversification": c["revenue_diversification"],
                "delivery_record": c["delivery_record"],
                "evidence_confidence": c["evidence_confidence"],
                "claim_ids": c["claim_ids"],
            }
        )
    fields = list(rows[0].keys()) if rows else []
    write_csv(RANK / "pathway-case-ranking.csv", rows, fields)
    lines = [
        "# Pathway / case ranking",
        "",
        "| Rank | Case | Pathway | Financeability | Net-removal evidence | MRV | Confidence |",
        "|---:|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['rank']} | {r['name']} | {r['pathway']} | {r['financeability']} | "
            f"{r['net_removal_evidence']} | {r['mrv_readiness']} | {r['evidence_confidence']} |"
        )
    (RANK / "pathway-case-ranking.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_poster(
    metrics: list[dict[str, str]],
    claims: list[dict[str, str]],
    cases: list[dict[str, str]],
) -> None:
    poster_metrics = [m for m in metrics if (m.get("poster_use") or "").lower() == "yes"]
    fields = [
        "metric_id",
        "object_id",
        "metric_name",
        "value_display",
        "status",
        "confidence",
        "claim_ids",
        "notes",
    ]
    rows = []
    for m in poster_metrics:
        rows.append(
            {
                "metric_id": m["metric_id"],
                "object_id": m["object_id"],
                "metric_name": m["metric_name"],
                "value_display": fmt_num(m),
                "status": m["status"],
                "confidence": m["confidence"],
                "claim_ids": m["claim_ids"],
                "notes": m.get("notes", ""),
            }
        )
    write_csv(POSTER / "poster_metrics.csv", rows, fields)

    cmap = claim_map(claims)
    key_lines = ["# Poster source key", ""]
    used: set[str] = set()
    for m in poster_metrics:
        for cid in (m.get("claim_ids") or "").split(";"):
            cid = cid.strip()
            if cid and cid not in used and cid in cmap:
                used.add(cid)
                cl = cmap[cid]
                key_lines.append(
                    f"- `{cid}` ({cl['status']}): {cl['claim_text']} — source `{cl['source_id']}` @ {cl['source_location']}"
                )
    (POSTER / "poster_source_key.md").write_text("\n".join(key_lines) + "\n", encoding="utf-8")

    copy = f"""# Poster-ready copy (seaweed CDR update pack)

Use these lines and the SVGs in this folder. Do not overwrite the critical-minerals poster until reviewed.

## Figures

- `cost_ranges.svg` — published open-ocean kelp-sinking costs on a log scale
- `haircut_chain.svg` — wet tonne to gross CO₂ to air–sea net; separate biochar panel
- `delivery_gap.svg` — disputed Running Tide claim beside broad mCDR delivery ratio

## Headline

Public sources are enough to sanity-check seaweed climate claims. Deep-ocean kelp sinking has no trusted tonne delivered and no cost story lenders would accept. Coastal Sargassum can pay its way through beach cleanup and product sales; any carbon side is methane avoided or a cleaner product, not long-term seabed storage.

## Numbers on the figures

- DeAngelo optimistic $480 / t (`CLM012`)
- Coleman optimised $1,257 / t (`CALC008`)
- Coleman baseline $17,048 / t (`CALC007`)
- Brief $710–$1,300 marked only as an overlap (`CALC012`)
- Coastal $120–$280 not drawn (`CALC013`)
- 1 wet t → 0.110 tCO₂ gross → 0.030 tCO₂ after 27% (`CALC003`, `CALC004`)
- ~30 wet t / tCO₂ in biochar; emissions 2–3× removals (`CALC009`, `CALC010`)
- Running Tide claimed about 21,000 t (Maine Public) and nearly 22,000 t (company, via Latitude); 25,000 t was not in the opened sources (`CLM031`)
- Broad mCDR delivered share under 4% (`CALC014`)
- Open-ocean illustrative scale: 33.3 / 33,300 / 33.3 million wet tonnes for 1 / 1,000 / 1 million net tonnes (`CALC015`–`CALC017`)
- Biochar carbon scale: 30 / 30,000 / 30 million wet tonnes (`CALC018`–`CALC020`); not a net credit
- Coastal durable tonnes: no source (`CALC021`)
- Bear / base / bull sinking costs: $17,048 / above $1,000 / $480 (`CALC022`–`CALC024`)
- Payback and return: no sourced pair (`CALC025`)

## Case one-liners

"""
    for c in cases:
        copy += f"- {c['name']}: {c['financeability'].replace('_', ' ')} — {c['notes']}\n"
    (POSTER / "poster_copy.md").write_text(copy, encoding="utf-8")


PATHWAY_LABELS = {
    "pathway_open_ocean_sinking": "Open-ocean cultivated macroalgae sinking",
    "pathway_sargassum_valorisation": "Coastal / nearshore Sargassum interception and valorisation",
    "pathway_biochar": "Seaweed-derived biochar and durable biomass products",
}

PATHWAY_HOW = {
    "pathway_open_ocean_sinking": (
        "Two different open-ocean ideas get filed here. Ocean afforestation grows the seaweed and leaves it, "
        "counting on fragments and dissolved carbon to export themselves (Bach; Berger and Bopp; the 27% air–sea "
        "factor in Anugerahanti). Harvest-and-sink cuts the biomass and places it at depth (Siegel; Coleman; Running Tide). "
        "Afforestation is not a milder version of sinking. It drops the only step that chooses a depth below about 1,000 m, "
        "and it still has to beat nutrient competition before any extra CO₂ leaves the air."
    ),
    "pathway_sargassum_valorisation": (
        "Intercept wild pelagic Sargassum near shore before it degrades on beaches or in landfill, "
        "then process it into biostimulants, emulsifiers, biochar feedstock or coastal services. "
        "Carbon claims attach to methane avoided and cleaner products, not deep-ocean drawdown."
    ),
    "pathway_biochar": (
        "Grow seaweed deliberately, harvest, pyrolyse to biochar (BiCRS), and credit carbon stored "
        "in a solid product under registry rules that require net-negative lifecycle emissions."
    ),
}

DRAWDOWN_LABEL = {
    "no_today": "No — not today",
    "no_avoidance_displacement_only": "No — avoidance / displacement only",
    "partial_if_lifecycle_net_negative": "Partial — if lifecycle net-negative",
}


def metric_for(metrics: list[dict[str, str]], object_id: str, metric_name: str) -> dict[str, str]:
    for m in metrics:
        if m.get("object_id") == object_id and m.get("metric_name") == metric_name:
            return m
    return {}


def financeability_label(code: str) -> str:
    mapping = {
        "unbankable_today": "Unbankable today",
        "potentially_financeable_with_conditions": "Potentially financeable with conditions",
        "research_pilot_case": "Research / pilot case",
    }
    return mapping.get(code, (code or "—").replace("_", " "))


def financeability_tag(code: str) -> str:
    if code == "unbankable_today":
        return "fail"
    if code == "potentially_financeable_with_conditions":
        return "conditional"
    if code == "research_pilot_case":
        return "pilot"
    return "none"


def pathway_finance_class(code: str) -> str:
    if code == "unbankable_today":
        return "bad"
    if code == "potentially_financeable_with_conditions":
        return "ok"
    return "mid"


def short_pathway(pid: str) -> str:
    return {
        "pathway_open_ocean_sinking": "Open-ocean sinking",
        "pathway_sargassum_valorisation": "Coastal Sargassum",
        "pathway_biochar": "Seaweed biochar",
    }.get(pid, pid)


def build_pathway_cards(metrics: list[dict[str, str]]) -> str:
    blocks = []
    pathways = [
        (
            "pathway_open_ocean_sinking",
            "Scientific effectiveness",
            "About 27% of macroalgal NPP becomes additional air–sea uptake in one global model (MET001); "
            "no accepted macroalgae CDR crediting framework (CLM016). Sunk biomass is not verified atmospheric drawdown.",
            "Commercial viability",
            "Peer-reviewed modelled costs run from about $480 to $17,048 per net tCO₂eq (MET006); "
            "pure credit plays depend on voluntary buyers.",
            "Financial bankability",
            financeability_label(metric_for(metrics, "pathway_open_ocean_sinking", "financeability_class").get("value_point", "")),
        ),
        (
            "pathway_sargassum_valorisation",
            "Scientific effectiveness",
            "Gold Standard methodology 436 credits nearshore collection and useful products; "
            "object is methane avoidance and displacement, not flux-verified ocean CDR (MET010).",
            "Commercial viability",
            "Product revenue and coastal services can carry the model (Carbonwave, Seafields). "
            "DeAngelo’s optimistic product-displacement case can show about $50/tCO₂-eq profit (CLM047 / MET038); "
            "durable CDR unit cost remains not located (MET012).",
            "Financial bankability",
            financeability_label(metric_for(metrics, "pathway_sargassum_valorisation", "financeability_class").get("value_point", "")),
        ),
        (
            "pathway_biochar",
            "Scientific effectiveness",
            "Carbon in biochar can meet durability tests if lifecycle is net-negative; "
            "public SINTEF/DNV design needs ~30 wet t kelp per tCO₂ in char (MET013) but emissions are 2–3× removals (MET014).",
            "Commercial viability",
            "Puro.earth and Isometric biochar routes exist on paper; no issued seaweed biochar credits located.",
            "Financial bankability",
            financeability_label(metric_for(metrics, "pathway_biochar", "financeability_class").get("value_point", "")),
        ),
    ]
    for pid, dt1, dd1, dt2, dd2, dt3, dd3 in pathways:
        fin_code = metric_for(metrics, pid, "financeability_class").get("value_point", "")
        blocks.append(
            f"""<article class="card {pathway_finance_class(fin_code)}">
        <h3>{esc(PATHWAY_LABELS[pid])}</h3>
        <dl>
          <dt>{esc(dt1)}</dt><dd>{esc(dd1)}</dd>
          <dt>{esc(dt2)}</dt><dd>{esc(dd2)}</dd>
          <dt>{esc(dt3)}</dt><dd><span class="tag {financeability_tag(fin_code)}">{esc(dd3)}</span></dd>
        </dl>
      </article>"""
        )
    return "\n".join(blocks)


def build_cases_table(cases: list[dict[str, str]]) -> str:
    rows = []
    for c in cases:
        fin = c.get("financeability", "")
        summary = c.get("dashboard_summary") or c.get("notes") or ""
        rows.append(
            "<tr>"
            f"<td><strong>{esc(c['name'])}</strong><div class='muted'>{esc(short_pathway(c.get('pathway', '')))}</div>"
            f"<p class='case-blurb'>{esc(summary)}</p>"
            f"<span class='ids'>{esc(c.get('claim_ids', ''))}</span></td>"
            f"<td>{esc(c.get('operating_status', ''))}</td>"
            f"<td>{esc(c.get('revenue_mix', ''))}</td>"
            f"<td>{esc(c.get('buyers_offtakes', ''))}</td>"
            f"<td>{esc(c.get('financing_note', ''))}</td>"
            f"<td>{esc(c.get('insurance_note', ''))}</td>"
            f"<td>{esc(c.get('failure_or_counterparty_risk', ''))}</td>"
            f"<td><span class='tag {financeability_tag(fin)}'>{esc(financeability_label(fin))}</span></td>"
            "</tr>"
        )
    return "\n".join(rows)


def build_studies_table(studies: list[dict[str, str]]) -> str:
    rows = []
    for s in studies:
        rows.append(
            "<tr>"
            f"<td>{esc(s.get('study_id', ''))}</td>"
            f"<td>{esc(s.get('citation', ''))}</td>"
            f"<td>{esc(s.get('year', ''))}</td>"
            f"<td>{esc(s.get('study_type', ''))}</td>"
            f"<td>{esc(s.get('geography', ''))}</td>"
            f"<td>{esc(s.get('model_or_method', ''))}</td>"
            f"<td>{esc(s.get('key_finding', ''))}</td>"
            f"<td>{esc(s.get('claim_ids', ''))}</td>"
            f"<td><span class='status {esc(s.get('status', ''))}'>{esc(s.get('status', ''))}</span></td>"
            "</tr>"
        )
    return "\n".join(rows)


def build_governance_table(metrics: list[dict[str, str]]) -> str:
    rows_spec = [
        (
            "Open-ocean sinking",
            metric_for(metrics, "pathway_open_ocean_sinking", "london_protocol_status"),
            metric_for(metrics, "pathway_open_ocean_sinking", "bbnj_high_seas_status"),
        ),
        (
            "Coastal Sargassum",
            metric_for(metrics, "pathway_sargassum_valorisation", "london_protocol_exposure"),
            {},
        ),
        (
            "Seaweed biochar",
            metric_for(metrics, "pathway_biochar", "london_protocol_exposure"),
            {},
        ),
    ]
    html_rows = []
    for label, lp, bb in rows_spec:
        html_rows.append(
            "<tr>"
            f"<td>{esc(label)}</td>"
            f"<td>{esc(fmt_num(lp) if lp else '—')}<span class='ids'>{esc((lp or {}).get('claim_ids', ''))}</span></td>"
            f"<td>{esc(fmt_num(bb) if bb else 'National / EEZ stack primarily')}<span class='ids'>{esc((bb or {}).get('claim_ids', ''))}</span></td>"
            "</tr>"
        )
    return "\n".join(html_rows)


def build_drawdown_matrix(metrics: list[dict[str, str]]) -> str:
    rows = []
    for pid in (
        "pathway_open_ocean_sinking",
        "pathway_sargassum_valorisation",
        "pathway_biochar",
    ):
        m = metric_for(metrics, pid, "counts_toward_durable_drawdown_portfolio")
        code = (m.get("value_point") or "").strip()
        rows.append(
            "<tr>"
            f"<td>{esc(PATHWAY_LABELS[pid])}</td>"
            f"<td>{esc(DRAWDOWN_LABEL.get(code, code or '—'))}</td>"
            f"<td>{esc(m.get('notes', ''))}</td>"
            f"<td class='ids'>{esc(m.get('claim_ids', ''))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def svg_scale_compare() -> str:
    """Macroalgae potential band vs current land CDR and 2050 pledge gap."""
    # Bars on a 0–6 Gt scale
    xmax = 6.0
    x0, x1 = 180, 980
    row_h = 48
    items = [
        (2.2, 2.2, "Current conventional CDR (land)", "MET027 · CLM053", "#1b4332"),
        (0.002, 0.002, "Current novel CDR (all methods)", "MET028 · CLM053", "#5c6b61"),
        (0.1, 1.0, "Farmed macroalgae potential (low TRL)", "MET024 · CLM049", "#8a4b12"),
        (5.2, 5.2, "2050 CDR gap (pledges vs highest ambition)", "MET029 · CLM054", "#7a1f1f"),
    ]

    def x_of(v: float) -> float:
        return x0 + (v / xmax) * (x1 - x0)

    bars = []
    for i, (lo, hi, label, src, color) in enumerate(items):
        y = 56 + i * row_h
        if hi - lo < 0.05:
            w = max(x_of(hi) - x0, 4)
            bars.append(
                f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="18" fill="{color}"/>'
                f'<text x="{x0}" y="{y - 8}" class="label">{esc(label)}</text>'
                f'<text x="{x_of(hi) + 8:.1f}" y="{y + 14}" class="value">{hi:g} Gt</text>'
                f'<text x="{x0}" y="{y + 34}" class="src">{src}</text>'
            )
        else:
            bars.append(
                f'<rect x="{x_of(lo):.1f}" y="{y}" width="{x_of(hi) - x_of(lo):.1f}" height="18" fill="{color}" opacity="0.85"/>'
                f'<text x="{x0}" y="{y - 8}" class="label">{esc(label)}</text>'
                f'<text x="{x_of(hi) + 8:.1f}" y="{y + 14}" class="value">{lo:g}–{hi:g} Gt</text>'
                f'<text x="{x0}" y="{y + 34}" class="src">{src}</text>'
            )

    ticks = []
    for t in (0, 1, 2, 3, 4, 5, 6):
        x = x_of(float(t))
        ticks.append(
            f'<line x1="{x:.1f}" y1="40" x2="{x:.1f}" y2="250" stroke="#ebe4d8"/>'
            f'<text x="{x:.1f}" y="268" text-anchor="middle" class="axis">{t}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 290" role="img" aria-label="CDR scale comparison in GtCO2 per year">
  <style>
    .title {{ font: 600 15px 'Segoe UI', sans-serif; fill: #14221c; }}
    .label {{ font: 12px 'Segoe UI', sans-serif; fill: #14221c; }}
    .value {{ font: 700 12px 'Segoe UI', sans-serif; fill: #14221c; }}
    .axis {{ font: 11px 'Segoe UI', sans-serif; fill: #5d6b63; }}
    .src {{ font: 10px 'Segoe UI', sans-serif; fill: #7a8680; }}
    .foot {{ font: 11px 'Segoe UI', sans-serif; fill: #5d6b63; }}
  </style>
  <text x="24" y="24" class="title">Scale check (GtCO₂ / year) — land-based stocktake vs macroalgae literature band</text>
  {''.join(ticks)}
  {''.join(bars)}
  <text x="24" y="286" class="foot">Macroalgae band is State of CDR Ch.10 potential at low TRL, not verified delivery. Gap is pledge shortfall, not a seaweed allotment.</text>
</svg>"""


def css_block() -> str:
    return """
  :root {
    --ink:#14221c; --muted:#5d6b63; --line:#d7d0c4; --paper:#f7f4ee;
    --card:#fffdf8; --good:#1f6b3a; --warn:#8a4b12; --bad:#7a1f1f; --accent:#0f5c4c;
  }
  * { box-sizing:border-box; }
  body {
    margin:0; background:var(--paper); color:var(--ink);
    font-family:"Segoe UI","Helvetica Neue",Arial,sans-serif;
  }
  .page { max-width:1100px; margin:0 auto; padding:2rem 1.25rem 3rem; }
  .kicker {
    font-size:.72rem; font-weight:650; letter-spacing:.08em; text-transform:uppercase;
    color:var(--muted); margin:0 0 .45rem;
  }
  h1 {
    font-family:Georgia,"Times New Roman",serif; font-weight:400;
    font-size:2.05rem; line-height:1.15; letter-spacing:-0.02em;
    margin:0 0 .85rem; max-width:34ch;
  }
  .sub { color:var(--muted); max-width:72ch; line-height:1.45; margin:0 0 1rem; }
  .conclusion {
    background:#1b4332; color:#f4faf7; border-radius:6px;
    padding:1.15rem 1.2rem; margin:0 0 1.1rem; max-width:78ch;
  }
  .conclusion p { margin:0; font-size:1.02rem; line-height:1.45; }
  .tabs { display:flex; flex-wrap:wrap; gap:.4rem; margin:0 0 .9rem; }
  .tab {
    border:1px solid var(--line); background:#efe9df; color:var(--ink);
    border-radius:999px; padding:.45rem .85rem; cursor:pointer; font-size:.88rem;
  }
  .tab.active { background:var(--accent); border-color:var(--accent); color:#fff; }
  .panel { display:none; }
  .panel.active { display:block; }
  .cards {
    display:grid; grid-template-columns:repeat(3, 1fr); gap:.75rem;
    margin:0 0 1.15rem;
  }
  @media (max-width: 820px) { .cards { grid-template-columns:1fr; } }
  .card {
    background:var(--card); border:1px solid var(--line); border-radius:6px;
    padding:.85rem .9rem; border-top:3px solid var(--line);
  }
  .card.bad { border-top-color:var(--bad); }
  .card.ok { border-top-color:var(--good); }
  .card.mid { border-top-color:var(--warn); }
  .card h3 { margin:0 0 .5rem; font-size:.95rem; font-weight:650; line-height:1.25; }
  .card dl { margin:0; font-size:.84rem; line-height:1.4; }
  .card dt { color:var(--muted); font-weight:600; font-size:.68rem; text-transform:uppercase; letter-spacing:.04em; margin-top:.35rem; }
  .card dt:first-child { margin-top:0; }
  .card dd { margin:.1rem 0 0; }
  .figure {
    background:var(--card); border:1px solid var(--line); border-radius:4px;
    padding:1rem 1rem .85rem; margin:0 0 1.15rem;
  }
  .figure.primary { border-color:#a9c3b2; border-width:1.5px; }
  .figure h2 {
    font-family:Georgia,"Times New Roman",serif; font-weight:400;
    font-size:1.15rem; margin:0 0 .55rem; line-height:1.35;
  }
  .figure p, .lead { margin:0 0 .7rem; line-height:1.5; max-width:72ch; }
  .figure svg { width:100%; height:auto; display:block; }
  .stats {
    display:grid; grid-template-columns:repeat(4, 1fr); gap:.65rem;
    margin:0 0 1.15rem;
  }
  @media (max-width: 720px) { .stats { grid-template-columns:repeat(2, 1fr); } }
  .stat {
    background:var(--card); border:1px solid var(--line); border-radius:6px;
    padding:.7rem .75rem;
  }
  .stat .num { font-size:1.25rem; font-weight:700; line-height:1.1; }
  .stat .lbl { font-size:.74rem; color:var(--muted); margin-top:.25rem; line-height:1.3; }
  .charts { display:grid; grid-template-columns:1fr 1fr; gap:.75rem; }
  @media (max-width: 860px) { .charts { grid-template-columns:1fr; } }
  .charts .figure { margin:0; }
  table.underwrite, table.claims, table.cases, table.studies {
    width:100%; border-collapse:collapse; font-size:.86rem; background:var(--card);
    border:1px solid var(--line);
  }
  table.underwrite th, table.underwrite td,
  table.claims th, table.claims td,
  table.cases th, table.cases td,
  table.studies th, table.studies td {
    text-align:left; vertical-align:top; padding:.55rem .45rem; border-bottom:1px solid var(--line);
  }
  table.underwrite th, table.claims th, table.cases th, table.studies th {
    font-size:.72rem; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); font-weight:600;
  }
  table.compact td, table.compact th { font-size:.82rem; padding:.45rem .4rem; }
  .table-wrap { overflow-x:auto; -webkit-overflow-scrolling:touch; }
  .tag {
    display:inline-block; font-size:.75rem; font-weight:700; border-radius:999px;
    padding:.12rem .5rem; margin-right:.25rem;
  }
  .tag.fail { background:#f2d6d6; color:var(--bad); }
  .tag.conditional { background:#e5f0e7; color:var(--good); }
  .tag.pilot { background:#f7e3d4; color:var(--warn); }
  .tag.none { background:#ebe4d8; color:var(--muted); }
  .ids { display:block; margin-top:.25rem; color:var(--muted); font-size:.75rem; }
  .muted { color:var(--muted); font-size:.8rem; }
  .case-blurb { margin:.35rem 0 0; font-size:.84rem; line-height:1.4; max-width:42ch; }
  .pathway-stack { margin:0 0 1rem; }
  .pathway-stack h3 { font-size:.95rem; margin:0 0 .35rem; font-weight:650; }
  .pathway-stack p { margin:0; font-size:.88rem; line-height:1.45; max-width:72ch; }
  .cell-no { color:var(--bad); font-weight:600; }
  .cell-maybe { color:var(--good); font-weight:600; }
  .cell-wait { color:var(--warn); font-weight:600; }
  .status { border-radius:999px; padding:.08rem .4rem; font-size:.72rem; background:#ebe4d8; }
  .status.confirmed { background:#e5f0e7; color:var(--good); }
  .status.modelled, .status.disputed { background:#f7e3d4; color:var(--warn); }
  .status.not_located, .status.rejected { background:#f2d6d6; color:var(--bad); }
  .scroll { max-height:420px; overflow:auto; }
  footer { margin-top:1.4rem; color:var(--muted); font-size:.78rem; }
  .controls { margin:0 0 .55rem; }
  .controls input {
    width:100%; max-width:420px; padding:.5rem .7rem; border:1px solid var(--line);
    border-radius:8px; font-size:.92rem; background:#fff;
  }
"""


def build_html(
    sources: list[dict[str, str]],
    claims: list[dict[str, str]],
    cases: list[dict[str, str]],
    metrics: list[dict[str, str]],
    calculations: list[dict[str, str]],
    studies: list[dict[str, str]],
    figs: dict[str, str],
) -> None:
    DASH.mkdir(parents=True, exist_ok=True)
    scale_svg = svg_scale_compare()
    (DASH / "scale_compare.svg").write_text(scale_svg, encoding="utf-8")
    (POSTER / "scale_compare.svg").write_text(scale_svg, encoding="utf-8")

    (DASH / "data.json").write_text(
        json.dumps(
            {
                "sources": sources,
                "claims": claims,
                "cases": cases,
                "metrics": metrics,
                "calculations": calculations,
                "studies": studies,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    claim_rows = []
    for cl in claims:
        claim_rows.append(
            "<tr>"
            f"<td>{esc(cl['claim_id'])}</td>"
            f"<td>{esc(cl['claim_text'])}</td>"
            f"<td>{esc(fmt_num(cl))}</td>"
            f"<td><span class='status {esc(cl['status'])}'>{esc(cl['status'])}</span></td>"
            f"<td>{esc(cl['source_id'])}</td>"
            "</tr>"
        )

    fin_oo = financeability_label(metric_for(metrics, "pathway_open_ocean_sinking", "financeability_class").get("value_point", ""))
    fin_sg = financeability_label(metric_for(metrics, "pathway_sargassum_valorisation", "financeability_class").get("value_point", ""))
    fin_bc = financeability_label(metric_for(metrics, "pathway_biochar", "financeability_class").get("value_point", ""))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Seaweed and the ocean as carbon reduction</title>
<style>
{css_block()}
</style>
</head>
<body>
  <div class="page">
    <p class="kicker">Research question · seaweed in the ocean as carbon reduction</p>
    <h1>Can seaweed in the ocean reduce carbon in a way that counts?</h1>
    <p class="sub">The object is macroalgae as a means of cutting carbon: grow and leave it (ocean afforestation), harvest and sink it, stop a coastal emission, displace a dirtier product, or lock carbon in biochar. Bankability is the second cut. A credit is only as good as the mechanism it actually measures.</p>

    <nav class="tabs" role="tablist">
      <button class="tab active" data-tab="brief" type="button">Brief</button>
      <button class="tab" data-tab="pathways" type="button">Pathways</button>
      <button class="tab" data-tab="cases" type="button">Cases</button>
      <button class="tab" data-tab="scale" type="button">Scale &amp; targets</button>
      <button class="tab" data-tab="science" type="button">Science &amp; MRV</button>
      <button class="tab" data-tab="evidence" type="button">Evidence</button>
    </nav>

    <section class="panel active" id="brief">
      <div class="conclusion">
        <p><strong>Finding.</strong> Seaweed can reduce carbon only in narrow, mostly non-removal ways: coastal methane avoided, a dirtier product displaced, or (on paper) carbon held in biochar if the lifecycle ever goes negative. Using the open ocean to draw CO₂ down — whether you sink the harvest or leave an afforested raft — does not currently produce a tonne that is additional, durable and measurable. Afforestation is the grow-and-leave case (Bach; Berger and Bopp; ~27% of growth as extra air uptake in Anugerahanti). Sinking is the grow-and-dump case (depth, cost, Running Tide, no accepted method). Neither is a climate solution at the scale the pitch implies. Current CDR is about <strong>2.2 GtCO₂/yr and almost all of it is on land</strong> (CLM053). The farmed-macroalgae band of <strong>0.1–1 GtCO₂/yr</strong> is a low-readiness literature range (MET024), not a booked contribution to the <strong>5.2 Gt</strong> mid-century gap (MET029).</p>
      </div>

      <div class="stats">
        <div class="stat"><div class="num">2.2 Gt</div><div class="lbl">Current conventional CDR / yr (land) · MET027</div></div>
        <div class="stat"><div class="num">0.1–1 Gt</div><div class="lbl">Macroalgae literature potential / yr, low TRL · MET024</div></div>
        <div class="stat"><div class="num">5.2 Gt</div><div class="lbl">2050 CDR gap, pledges vs highest ambition · MET029</div></div>
        <div class="stat"><div class="num">2.8%</div><div class="lbl">Durable CDR delivered of sold (all methods) · MET035</div></div>
      </div>

      <section class="figure primary">
        <h2>Marine CDR in a land-based drawdown world</h2>
        <p class="lead">Coursework and most NDC / CDR roadmaps treat afforestation, reforestation, BECCS, DAC and soil carbon as the scalable removal stack. State of CDR Ed.3 finds that conventional land-based methods still supply the median <strong>75%</strong> of total CDR in 2050 Targets &amp; Pledges scenarios (CLM055), whilst every Paris-consistent pathway assessed grows both conventional and novel CDR by a gigatonne or more by mid-century to limit the amount and duration of 1.5°C overshoot (CLM060). Novel CDR today is about <strong>0.002 GtCO₂/yr</strong> (CLM053). Against that backdrop, seaweed pathways must be scored on whether they deliver <em>verified durable atmospheric removal</em> that can be booked toward drawdown, or only co-benefits and avoidance claims.</p>
        <p class="lead"><strong>Booking rule used here.</strong> Count toward an overshoot / net-negative portfolio only if atmospheric drawdown is measurable, additional and durable under an accepted method. Coastal GS436 credits fail that test by design (methane avoidance and product displacement, MET010). Open-ocean sinking fails it today on MRV and method absence (CLM016). Biochar can pass only if lifecycle emissions are net-negative and registry rules are met; the opened kelp design does not (MET014).</p>
      </section>
    </section>

    <section class="panel" id="pathways">
      <section class="figure">
        <h2>How each pathway works</h2>
        <div class="pathway-stack"><h3>{esc(PATHWAY_LABELS["pathway_open_ocean_sinking"])}</h3><p>{esc(PATHWAY_HOW["pathway_open_ocean_sinking"])}</p></div>
        <div class="pathway-stack"><h3>{esc(PATHWAY_LABELS["pathway_sargassum_valorisation"])}</h3><p>{esc(PATHWAY_HOW["pathway_sargassum_valorisation"])}</p></div>
        <div class="pathway-stack"><h3>{esc(PATHWAY_LABELS["pathway_biochar"])}</h3><p>{esc(PATHWAY_HOW["pathway_biochar"])}</p></div>
      </section>

      <div class="cards">
        {build_pathway_cards(metrics)}
      </div>

      <section class="figure primary">
        <h2>Pathway evidence matrix</h2>
        <p>Gross biomass carbon, potential model output and verified net removal are different measurement objects.</p>
        <div class="table-wrap">
        <table class="underwrite compact">
          <thead>
            <tr>
              <th>Dimension</th>
              <th>Open-ocean sinking</th>
              <th>Coastal Sargassum</th>
              <th>Seaweed biochar</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>Net atmospheric removal demonstrated</td><td class="cell-no">Not at project scale</td><td class="cell-wait">Avoidance / displacement</td><td class="cell-wait">Char carbon only; lifecycle net+</td></tr>
            <tr><td>Permanence / storage</td><td>Depth-dependent; &gt;~1,000 m for 50-yr retention in OCIM (MET004)</td><td>Product or landfill diversion horizon</td><td>Biochar durability if protocol met</td></tr>
            <tr><td>MRV / crediting</td><td class="cell-no">No accepted macroalgae CDR framework</td><td>Gold Standard 436 (nearshore)</td><td>Puro / Isometric biochar paths</td></tr>
            <tr><td>Unit economics ($/net tCO₂e)</td><td>$480–17,048 modelled; likely &gt;$1,000 (MET023)</td><td>Durable CDR cost not located; product case CLM047</td><td>2–3× emissions vs removals (MET014)</td></tr>
            <tr><td>Revenue diversification</td><td class="cell-no">Credits only</td><td class="cell-maybe">Products + services + credits</td><td class="cell-wait">Future credits + products</td></tr>
            <tr><td><strong>Financial bankability</strong></td><td class="cell-no"><strong>{esc(fin_oo)}</strong></td><td class="cell-maybe"><strong>{esc(fin_sg)}</strong></td><td class="cell-wait"><strong>{esc(fin_bc)}</strong></td></tr>
          </tbody>
        </table>
        </div>
      </section>

      <section class="figure primary">
        <h2>Investment view: which pathway, on what condition</h2>
        <p class="lead"><strong>Open-ocean sinking:</strong> do not underwrite as a pure durable removal credit until flux-based MRV and an accepted methodology exist and unit costs fall toward voluntary price tolerance. <strong>Coastal Sargassum:</strong> finance product and coastal-service cash flows; treat carbon as secondary and label claims as avoidance or displacement. <strong>Biochar:</strong> treat as R&amp;D until a public design shows net-negative lifecycle emissions and issues registry-grade credits.</p>
      </section>
    </section>

    <section class="panel" id="cases">
      <section class="figure">
        <h2>Commercial cases (minimum set)</h2>
        <p class="lead">Announced capacity and modelled economics are not delivered removal. Contracted, claimed and verified tonnes are kept separate. Insurance is <code>not_located</code> where no public marine liability cover was opened.</p>
        <div class="table-wrap">
          <table class="cases">
            <thead>
              <tr>
                <th>Case</th><th>Status</th><th>Revenue mix</th><th>Buyers / offtakes</th>
                <th>Financing</th><th>Insurance</th><th>Failure / counterparty risk</th><th>Financeability</th>
              </tr>
            </thead>
            <tbody>
              {build_cases_table(cases)}
            </tbody>
          </table>
        </div>
      </section>

      <section class="figure">
        <h2>Open-ocean sinking: bear / base / bull cost scenarios</h2>
        <p>Published modelled costs, not market prices. No opened source pairs seaweed project cost with a traded credit price, so payback and IRR are not calculated (CALC025). Coastal durable $/t and biochar credit returns: not located where no sourced pair exists.</p>
        <table class="underwrite compact">
          <thead><tr><th>Scenario</th><th>$/tCO₂</th><th>Basis</th><th>ID</th></tr></thead>
          <tbody>
            <tr><td>Bear</td><td>$17,048</td><td>Coleman Gulf of Maine baseline LCOC</td><td>CALC022</td></tr>
            <tr><td>Base</td><td>&gt;$1,000</td><td>State of CDR 3rd ed. judgement on likely CDR cost</td><td>CALC023</td></tr>
            <tr><td>Bull</td><td>$480</td><td>DeAngelo optimistic 1 Gt/yr global sinking average</td><td>CALC024</td></tr>
          </tbody>
        </table>
      </section>

      <div class="charts">
        <section class="figure">
          <h2>Unit economics — open-ocean sinking</h2>
          {figs["cost_ranges.svg"]}
        </section>
        <section class="figure">
          <h2>Delivery record vs sold credits</h2>
          {figs["delivery_gap.svg"]}
          <p class="muted" style="margin-top:.55rem;">Marine OCP/cdr.fyi cite remains &lt;4% delivered of sold mCDR credits (CLM018). Separate all-methods durable CDR delivery is ~2.8% through Q1 2026 (CLM058 / MET035). Seaweed-specific verified durable tonnes: not located (CLM059).</p>
        </section>
      </div>
    </section>

    <section class="panel" id="scale">
      <section class="figure primary">
        <h2>What may be booked toward drawdown / overshoot portfolios</h2>
        <div class="table-wrap">
          <table class="underwrite compact">
            <thead><tr><th>Pathway</th><th>Counts toward durable drawdown?</th><th>Why</th><th>Claims</th></tr></thead>
            <tbody>
              {build_drawdown_matrix(metrics)}
            </tbody>
          </table>
        </div>
      </section>

      <section class="figure">
        <h2>Land-based stocktake versus macroalgae band</h2>
        {scale_svg}
      </section>

      <section class="figure">
        <h2>Biomass required per net tonne (illustrative; not verified credits)</h2>
        {figs["haircut_chain.svg"]}
        <div class="table-wrap" style="margin-top:.75rem;">
          <table class="underwrite compact">
            <thead><tr><th>Target tCO₂</th><th>Offshore wet / dry kelp</th><th>Biochar wet / dry kelp</th><th>Coastal durable removal</th></tr></thead>
            <tbody>
              <tr><td>1</td><td>33.3 / 3.3 t · CALC015</td><td>30 / 3 t · CALC018</td><td>Not located · CALC021</td></tr>
              <tr><td>1,000</td><td>33,300 / 3,330 t · CALC016</td><td>30,000 / 3,000 t · CALC019</td><td>Not located</td></tr>
              <tr><td>1,000,000</td><td>33.3M / 3.33M t · CALC017</td><td>30M / 3M t · CALC020</td><td>Not located</td></tr>
            </tbody>
          </table>
        </div>
        <p class="lead" style="margin-top:.85rem;">At illustrative open-ocean factors, one million net tonnes would require on the order of <strong>33 million wet tonnes</strong> of kelp. That is a logistics and ecology problem before it is a finance problem, and the net figure still applies a modelled air–sea haircut rather than a verified credit.</p>
      </section>
    </section>

    <section class="panel" id="science">
      <section class="figure">
        <h2>Study register ({len(studies)})</h2>
        <p class="lead">Evidence ladder from peer-reviewed models, TEAs, field experiments and institutional syntheses. Fate tracking of sunk biomass is not air–sea flux verification (CLM014).</p>
        <div class="table-wrap scroll">
          <table class="studies">
            <thead>
              <tr><th>ID</th><th>Citation</th><th>Year</th><th>Type</th><th>Geography</th><th>Method</th><th>Key finding</th><th>Claims</th><th>Status</th></tr>
            </thead>
            <tbody>
              {build_studies_table(studies)}
            </tbody>
          </table>
        </div>
      </section>

      <section class="figure">
        <h2>Governance and permitting by pathway</h2>
        <div class="table-wrap">
          <table class="underwrite compact">
            <thead><tr><th>Pathway</th><th>London Protocol / coastal stack</th><th>BBNJ / high seas</th></tr></thead>
            <tbody>
              {build_governance_table(metrics)}
            </tbody>
          </table>
        </div>
        <p class="muted">BBNJ status cited as of 18 June 2025 via WRI (CLM056). Draft LC/LP biomass-sinking assessment framework remains SRC029.</p>
      </section>

      <section class="figure">
        <h2>Registry / protocol boundaries</h2>
        <ul class="lead">
          <li>Gold Standard 436: nearshore/onshore Sargassum collection that would otherwise be landfilled; open-ocean collection outside territorial waters ineligible (CLM028).</li>
          <li>Isometric biochar: durable storage &gt;200 years and net-negative lifecycle; seaweed flagged for N₂O risk (CLM027).</li>
          <li>Puro.earth: purpose-grown aquatic biomass eligible as biochar feedstock (CLM026); microalgae sinking methodology is not cultivated kelp sinking (SRC014).</li>
          <li>No accepted carbon-crediting framework for macroalgae CDR sinking (CLM016).</li>
        </ul>
      </section>
    </section>

    <section class="panel" id="evidence">
      <section class="figure">
        <h2>Methodology</h2>
        <p class="lead">Wet-to-net figures follow one stored chain: 10% dry matter, 30% carbon, gross CO₂ = C×44/12, then Anugerahanti 27.3% air–sea factor (CALC001–CALC005). Biochar scaling uses SINTEF/DNV ~30 wet t per tCO₂ in char (CALC009, CALC018–CALC020), a different accounting object. Coastal Sargassum has no opened wet-to-net factor. Classifications pull from metrics.csv and cases.csv. Land-based comparator figures are State of CDR Ed.3 executive summary and Chapter 8 (SRC034, SRC037). Durable-market delivery 2.8% is CDR.fyi via Ecostrat (SRC036); marine &lt;4% remains OCP citing cdr.fyi (CLM018). Full prose is in report.md.</p>
      </section>

      <section class="figure">
        <h2>Verification limits</h2>
        <ul class="lead">
          <li>Gross biomass is not net atmospheric removal; air–sea efficiency and depth retention are modelled or site-specific.</li>
          <li>Feasibility-brief cost bands that lack a primary TEA stay disputed or not located (CALC012, CALC013).</li>
          <li>Seaweed-specific verified durable delivery tonnes were not located in an opened primary registry export (CLM059).</li>
          <li>BBNJ entry-into-force status moves; the dashboard cites the opened WRI retrieval date.</li>
          <li>Payback / IRR not calculated without a sourced price–cost pair (CALC025).</li>
        </ul>
      </section>

      <section class="figure">
        <h2>Claim register ({len(claims)}) · {len(sources)} sources</h2>
        <div class="controls"><input id="claim-filter" type="search" placeholder="Filter claims…"/></div>
        <div class="scroll">
          <table class="claims" id="claim-table">
            <thead><tr><th>ID</th><th>Claim</th><th>Value</th><th>Status</th><th>Source</th></tr></thead>
            <tbody>
              {''.join(claim_rows)}
            </tbody>
          </table>
        </div>
      </section>
    </section>

    <footer>Generated from final/data by scripts/build_dashboard.py. Critical-minerals poster untouched. Dataset: {len(sources)} sources, {len(claims)} claims, {len(studies)} studies, {len(cases)} cases.</footer>
  </div>
  <script>
    document.querySelectorAll('.tab').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
        btn.classList.add('active');
        document.getElementById(btn.dataset.tab).classList.add('active');
      }});
    }});
    const filter = document.getElementById('claim-filter');
    if (filter) {{
      filter.addEventListener('input', () => {{
        const q = filter.value.toLowerCase();
        document.querySelectorAll('#claim-table tbody tr').forEach(tr => {{
          tr.style.display = tr.innerText.toLowerCase().includes(q) ? '' : 'none';
        }});
      }});
    }}
  </script>
</body>
</html>
"""
    (DASH / "index.html").write_text(html, encoding="utf-8")
    _agent_log(
        "build_dashboard.py:build_html",
        "dashboard_written",
        {
            "tabs": 6,
            "studies": len(studies),
            "claims": len(claims),
            "has_scale_svg": True,
            "has_drawdown_matrix": "counts_toward_durable_drawdown" in html or "durable drawdown" in html,
        },
        hypothesis_id="H_tabs",
    )


def main() -> None:
    sources = read_csv("sources.csv")
    claims = read_csv("claims.csv")
    cases = read_csv("cases.csv")
    metrics = read_csv("metrics.csv")
    calculations = read_csv("calculations.csv")
    studies = read_csv("studies.csv")
    figs = write_svgs()
    build_rankings(cases)
    build_poster(metrics, claims, cases)
    build_html(sources, claims, cases, metrics, calculations, studies, figs)
    print(
        f"Built tabbed exhibit: {len(figs)} cost/delivery/haircut figs + scale_compare, "
        f"{len(cases)} cases, {len(studies)} studies, {len(claims)} claims"
    )


if __name__ == "__main__":
    main()
