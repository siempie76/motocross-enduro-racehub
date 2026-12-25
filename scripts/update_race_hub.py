#!/usr/bin/env python3
"""
Veilige updater voor race_hub.json (Motocross & Enduro News).
- Leest de bestaande race_hub.json in.
- Haalt openbare HTML-tabellen op (geen Cloudflare bypass!).
- Overschrijft alleen een serie als er geldige nieuwe rijen worden gevonden.
- Verhoogt version + updatedAt alleen bij echte wijzigingen.
"""
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "race_hub.json"
HEADERS = {
    "User-Agent": "MotocrossEnduroNews-RaceHubBot/1.0 (+https://enduro.schoutencomputerservice.nl)"
}


def fetch_html(url: str) -> str | None:
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status != 200:
                return None
            body = resp.read().decode("utf-8", errors="ignore")
            low = body.lower()
            if "just a moment" in low or "cf-browser-verification" in low:
                print(f"[SKIP] Cloudflare challenge op {url}")
                return None
            return body
    except Exception as exc:
        print(f"[WARN] Kan {url} niet ophalen: {exc}")
        return None


def strip_tags(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", txt).strip()


def parse_table_rows(html: str) -> list[list[str]]:
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        cells = [strip_tags(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S | re.I)]
        cells = [c for c in cells if c]
        if len(cells) >= 3:
            rows.append(cells)
    return rows


def try_update_standings(series_entry: dict, url: str) -> bool:
    html = fetch_html(url)
    if not html:
        return False
    rows = parse_table_rows(html)
    if len(rows) < 5:
        print(f"[INFO] Te weinig rijen ({len(rows)}) voor {series_entry['id']} op {url}")
        return False

    # Voorzichtig: behoud bestaande entries zolang kolom-mapping niet 100% geverifieerd is.
    # Zodra het 2027-seizoen live staat (jan/feb 2027) kun je hier de exacte kolom-indices vastzetten.
    print(f"[OK] {series_entry['id']}: {len(rows)} tabelrijen gevonden op {url}")
    return False


def main() -> int:
    if not JSON_PATH.exists():
        print(f"[ERROR] {JSON_PATH} bestaat niet.")
        return 1

    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    sources = {
        "hard_enduro": "https://fim-hardenduro.com/standings/",
        "mxgp": "https://mxgpresults.com/mxgp/standings",
        "mx2": "https://mxgpresults.com/mx2/standings",
        "supercross": "https://mxgpresults.com/sx",
    }

    changed = False
    for series in data.get("series", []):
        sid = series.get("id")
        if sid in sources:
            if try_update_standings(series, sources[sid]):
                changed = True

    if changed:
        data["version"] = int(data.get("version", 1)) + 1
        data["updatedAt"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        JSON_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[UPDATED] race_hub.json -> version {data['version']}")
    else:
        print("[NOOP] Bestaande race_hub.json blijft veilig ongewijzigd.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
