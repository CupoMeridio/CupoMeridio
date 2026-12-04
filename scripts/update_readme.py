"""
Aggiorna i file SVG dinamici per il README.md (live_telemetry.svg e dynamic_modules.svg)
usando le API pubbliche di GitHub (nessuna dipendenza esterna).
Esclude rigorosamente i fork per riflettere solo i progetti personali.
"""

import html
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
USERNAME = os.environ.get("PROFILE_USERNAME", "CupoMeridio")
TOKEN = os.environ.get("GITHUB_TOKEN")
SVG_MODULES_PATH = BASE_DIR / "assets" / "dynamic_modules.svg"
SVG_TELEMETRY_PATH = BASE_DIR / "assets" / "live_telemetry.svg"

# Linguaggi di markup/documentazione/notebook esclusi dal grafico delle competenze core
# (altrimenti JSON dei .ipynb, Javadoc HTML o relazioni LaTeX falsano le percentuali basate sui byte)
EXCLUDED_LANGUAGES = {"Jupyter Notebook", "HTML", "CSS", "SCSS", "TeX"}

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": USERNAME,
    "X-GitHub-Api-Version": "2022-11-28",
}

if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"


def fetch_json(url: str):
    """Esegue una GET JSON verso le API GitHub gestendo errori HTTP/rete."""
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print(f"[!] HTTP Error {e.code} for URL: {url}", file=sys.stderr)
        if e.code == 403:
            print("[!] Rate limit exceeded or access forbidden. Check GITHUB_TOKEN.", file=sys.stderr)
        raise
    except urllib.error.URLError as e:
        print(f"[!] URL Error: {e.reason} for URL: {url}", file=sys.stderr)
        raise


def fetch_all_repos() -> list[dict]:
    """Scarica tutti i repository pubblici paginati, ordinati per pushed_at decrescente."""
    repos: list[dict] = []
    page = 1
    while True:
        batch = fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed&page={page}")
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def truncate_text(text: str, max_len: int) -> str:
    """Estrae la prima riga del commit message e la tronca a max_len caratteri."""
    clean = " ".join(text.splitlines()[0].split())
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 3].rstrip() + "..."


def parse_iso_utc(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def get_uptime_days() -> int:
    data = fetch_json(f"https://api.github.com/users/{USERNAME}")
    created = parse_iso_utc(data["created_at"])
    return (datetime.now(timezone.utc) - created).days


def format_recent_focus(personal_repos: list[dict], max_chars: int = 52) -> str:
    """Compone l'elenco dei repo recenti (es. repo1 (MM-DD) · repo2 (MM-DD)) restando dentro max_chars."""
    items = []
    for repo in personal_repos[:4]:
        name = repo["name"]
        pushed = repo.get("pushed_at")
        date_tag = f" ({pushed[5:10]})" if pushed and len(pushed) >= 10 else ""
        candidate = f"{name}{date_tag}"
        joined = " · ".join(items + [candidate])
        if items and len(joined) > max_chars:
            break
        items.append(candidate)
        if len(items) == 3:
            break
    return " · ".join(items) if items else "n/a"


def get_telemetry_data(personal_repos: list[dict]) -> dict:
    """Raccoglie ultimo push, ultimo messaggio, focus recente, commit 30d ed eta' account."""
    now = datetime.now(timezone.utc)
    since_dt = now - timedelta(days=30)
    since_iso = since_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    try:
        uptime_days = f"{get_uptime_days()} days"
    except Exception:
        uptime_days = "[UNAVAILABLE]"

    if not personal_repos:
        return {
            "uptime": uptime_days,
            "personal_count": "0",
            "latest_repo": "n/a",
            "latest_msg": "no personal repositories found",
            "recent_focus": "n/a",
            "pulse_30d": "n/a",
        }

    ordered = sorted(
        personal_repos,
        key=lambda r: r.get("pushed_at") or "",
        reverse=True,
    )

    latest_repo = ordered[0]["name"]
    latest_msg = "(no commit message)"
    try:
        commits = fetch_json(f"https://api.github.com/repos/{USERNAME}/{latest_repo}/commits?per_page=1")
        if commits and isinstance(commits, list):
            raw_msg = commits[0].get("commit", {}).get("message", "")
            if raw_msg:
                latest_msg = truncate_text(raw_msg, 48)
    except Exception as e:
        print(f"[!] Impossibile recuperare ultimo commit per {latest_repo}: {e}", file=sys.stderr)

    recent_focus = format_recent_focus(ordered)

    commits_30d = 0
    active_repos_30d = 0
    for repo in ordered[:10]:
        pushed_at = repo.get("pushed_at")
        if not pushed_at:
            continue
        if parse_iso_utc(pushed_at) < since_dt:
            break
        repo_name = repo["name"]
        try:
            recent_commits = fetch_json(
                f"https://api.github.com/repos/{USERNAME}/{repo_name}/commits?since={since_iso}&per_page=100"
            )
            count = len(recent_commits) if isinstance(recent_commits, list) else 0
            if count > 0:
                commits_30d += count
                active_repos_30d += 1
        except Exception as e:
            print(f"[!] Impossibile contare commit 30d per {repo_name}: {e}", file=sys.stderr)

    if commits_30d > 0:
        repo_word = "repo" if active_repos_30d == 1 else "repos"
        pulse_30d = f"{commits_30d} commits across {active_repos_30d} personal {repo_word}"
    else:
        latest_date = (ordered[0].get("pushed_at") or "")[:10] or "n/a"
        pulse_30d = f"0 commits in last 30d · latest push {latest_date}"

    return {
        "uptime": uptime_days,
        "personal_count": str(len(personal_repos)),
        "latest_repo": latest_repo,
        "latest_msg": latest_msg,
        "recent_focus": recent_focus,
        "pulse_30d": pulse_30d,
    }


def generate_telemetry_svg(personal_repos: list[dict] | None) -> None:
    """Genera assets/live_telemetry.svg (parte inferiore della finestra Hero unificata)."""
    if personal_repos is None:
        data = {
            "uptime": "[UNAVAILABLE]",
            "personal_count": "ERR",
            "latest_repo": "[UNAVAILABLE]",
            "latest_msg": "[UNAVAILABLE]",
            "recent_focus": "[UNAVAILABLE]",
            "pulse_30d": "[UNAVAILABLE]",
        }
    else:
        data = get_telemetry_data(personal_repos)

    synced_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    svg_width = 650
    svg_height = 172

    safe_repo = html.escape(data["latest_repo"], quote=True)
    safe_msg = html.escape(data["latest_msg"], quote=True)
    safe_focus = html.escape(data["recent_focus"], quote=True)
    safe_pulse = html.escape(data["pulse_30d"], quote=True)
    safe_uptime = html.escape(data["uptime"], quote=True)
    safe_count = html.escape(data["personal_count"], quote=True)
    safe_synced = html.escape(synced_at, quote=True)

    svg_content = f'''<!--
  live_telemetry.svg - Generato automaticamente da scripts/update_readme.py.
  Chiude in basso la finestra Hero (angoli arrotondati solo sotto, sopra si salda a profile.svg).
-->
<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="{svg_height}" viewBox="0 0 {svg_width} {svg_height}">
  <style>
    .bg {{ fill: #050505; }}
    .text {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 13.5px;
      fill: #ffffff;
    }}
    .accent {{ fill: #0AFFB0; }}
    .gold {{ fill: #ffbd2e; }}
    /* font-family esplicito obbligatorio sui nodi text.muted autonomi per mantenere il monospace */
    .muted {{
      font-family: 'Consolas', 'Courier New', monospace;
      fill: #8b949e;
      font-size: 11.5px;
    }}
    /* Badge LIVE rosso lampeggiante */
    .live {{ fill: #ff5f56; font-weight: bold; animation: blink 1.2s infinite; }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.2; }}
    }}
  </style>

  <defs>
    <!-- Griglia di sfondo 40x40px identica a profile.svg per continuita' visiva -->
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#0AFFB0" stroke-width="0.5" stroke-opacity="0.12" />
    </pattern>
  </defs>

  <!-- Path di sfondo con soli angoli inferiori arrotondati (raggio 8 in basso a dx e sx) -->
  <path class="bg" d="M0 0 H{svg_width} V{svg_height - 8} A8 8 0 0 1 {svg_width - 8} {svg_height} H8 A8 8 0 0 1 0 {svg_height - 8} Z" />

  <!-- clip-path="inset(0 round 0 0 8px 8px)" arrotonda la griglia solo sugli angoli bassi -->
  <rect width="100%" height="100%" fill="url(#grid)" clip-path="inset(0 round 0 0 8px 8px)">
    <animateTransform attributeName="transform" type="translate" values="0,0; -40,-40" dur="8s" repeatCount="indefinite" />
  </rect>

  <text class="text" x="20" y="28">[SYSTEM] <tspan class="live">LIVE</tspan> activity</text>
  <text class="muted" x="630" y="28" text-anchor="end">synced :: {safe_synced}</text>

  <text class="text" x="20" y="58" xml:space="preserve">  latest_push   :: <tspan class="accent">{safe_repo}</tspan></text>
  <text class="text" x="20" y="80" xml:space="preserve">  commit_msg    :: <tspan class="gold">"{safe_msg}"</tspan></text>
  <text class="text" x="20" y="104" xml:space="preserve">  recent_focus  :: <tspan class="accent">{safe_focus}</tspan></text>
  <text class="text" x="20" y="128" xml:space="preserve">  30d_pulse     :: <tspan class="accent">{safe_pulse}</tspan></text>
  <text class="text" x="20" y="152" xml:space="preserve">  account_age   :: <tspan class="accent">{safe_uptime}</tspan>  ·  personal_repos :: <tspan class="accent">{safe_count}</tspan></text>
</svg>'''

    SVG_TELEMETRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SVG_TELEMETRY_PATH.write_text(svg_content, encoding="utf-8")
    print(f"[✓] {SVG_TELEMETRY_PATH} generato con successo.")


def get_language_stats(repos: list[dict]) -> dict[str, float]:
    """Somma i byte dei linguaggi su tutti i repo non-fork escludendo EXCLUDED_LANGUAGES."""
    lang_stats: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        repo_name = repo["name"]
        try:
            langs = fetch_json(f"https://api.github.com/repos/{USERNAME}/{repo_name}/languages")
            for lang, bytes_count in langs.items():
                if lang in EXCLUDED_LANGUAGES:
                    continue
                lang_stats[lang] = lang_stats.get(lang, 0) + bytes_count
        except Exception:
            continue

    total_bytes = sum(lang_stats.values())
    if total_bytes == 0:
        return {}

    percentages = {lang: (bytes_count / total_bytes) * 100 for lang, bytes_count in lang_stats.items()}
    return dict(sorted(percentages.items(), key=lambda item: item[1], reverse=True))


def generate_modules_svg(repos: list[dict] | None) -> None:
    """Genera assets/dynamic_modules.svg con barre animate proporzionali alle % linguaggi."""
    if not repos:
        return
    stats = get_language_stats(repos)
    if not stats:
        return

    top_langs = list(stats.items())[:7]
    svg_width = 650
    row_height = 30
    # Altezza = righe * 30px + 42px (padding alto e nota a pie' di grafico)
    svg_height = len(top_langs) * row_height + 42

    color_map = {
        "Java": "#ffb86c",
        "Python": "#8be9fd",
        "C": "#bd93f9",
        "C++": "#ff79c6",
        "JavaScript": "#f1fa8c",
        "TypeScript": "#38bdf8",
        "PHP": "#3b82f6",
        "Dart": "#1de9b6",
        "Shell": "#f97316",
    }
    fallback_colors = ["#ff79c6", "#8be9fd", "#50fa7b", "#f1fa8c", "#bd93f9", "#ffb86c", "#a78bfa"]

    # Larghezza massima (100%) del contenitore barra: da x=140 a x=540
    bar_max_width = 400
    style_blocks = []
    for i, (lang, pct) in enumerate(top_langs):
        # Converte % in pixel su 400px max; min 4px per rendere visibili anche valori ~1%
        target_width = max(4, int(round((pct / 100) * bar_max_width)))
        # Oscilla di pochi px (-4/+3) dopo il caricamento iniziale per simulare carico live
        w1 = target_width
        w2 = max(2, target_width - 4)
        w3 = min(bar_max_width, target_width + 3)
        dur = 3.5 + (i * 0.6)
        color = color_map.get(lang, fallback_colors[i % len(fallback_colors)])
        # Due animazioni concatenate:
        # 1) load-i (1.4s, forwards): carica la barra da 0 fino a target_width e mantiene il valore
        # 2) fluctuate-i (inizia a 1.4s, infinite): oscillazione continua asincrona per ogni riga
        style_blocks.append(f'''    .lang-{i} {{ fill: {color}; }}
    .bar-{i} {{
      fill: {color};
      rx: 2px;
      animation: load-{i} 1.4s cubic-bezier(0.4, 0, 0.2, 1) forwards, fluctuate-{i} {dur:.1f}s ease-in-out 1.4s infinite;
    }}
    @keyframes load-{i} {{
      0% {{ width: 0; }}
      100% {{ width: {target_width}px; }}
    }}
    @keyframes fluctuate-{i} {{
      0%, 100% {{ width: {w1}px; }}
      33% {{ width: {w2}px; }}
      66% {{ width: {w3}px; }}
    }}''')

    rows_svg = []
    for i, (lang, pct) in enumerate(top_langs):
        y = 14 + i * row_height
        safe_lang = html.escape(lang, quote=True)
        pct_str = f"{pct:.1f}%" if pct < 10 else f"{int(round(pct))}%"
        # Per ogni linguaggio: etichetta (x=20), "[" (x=130), sfondo scuro barra (x=140..540),
        # barra animata (parte da width=0), "]" (x=545), percentuale (x=568)
        rows_svg.append(f'''  <text class="text lang-{i}" x="20" y="{y + 14}">{safe_lang}</text>
  <text class="text" x="130" y="{y + 14}">[</text>
  <rect class="bar-bg" x="140" y="{y + 4}" width="{bar_max_width}" height="10" />
  <rect class="bar-{i}" x="140" y="{y + 4}" width="0" height="10" />
  <text class="text" x="545" y="{y + 14}">]</text>
  <text class="text pct lang-{i}" x="568" y="{y + 14}">{pct_str}</text>''')

    footer_y = svg_height - 12
    svg_content = f'''<!--
  dynamic_modules.svg - Generato automaticamente da scripts/update_readme.py.
  Si aggancia sotto header-modules.svg (angoli arrotondati solo in basso).
-->
<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="{svg_height}" viewBox="0 0 {svg_width} {svg_height}">
  <style>
    .bg {{ fill: #050505; }}
    .text {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 13.5px;
      fill: #ffffff;
    }}
    .pct {{ font-weight: bold; }}
    .muted {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 11px;
      fill: #8b949e;
    }}
    .bar-bg {{
      fill: #161b22;
      rx: 2px;
    }}
{chr(10).join(style_blocks)}
  </style>

  <defs>
    <!-- Pattern strisce diagonali 40x40px composte da due poligoni triangolari semi-trasparenti -->
    <pattern id="stripes" width="40" height="40" patternUnits="userSpaceOnUse">
      <polygon points="0,20 20,0 40,0 0,40" fill="#0AFFB0" fill-opacity="0.035"/>
      <polygon points="40,20 40,40 20,40" fill="#0AFFB0" fill-opacity="0.035"/>
    </pattern>
  </defs>

  <!-- Sfondo con soli angoli inferiori arrotondati -->
  <path class="bg" d="M0 0 H{svg_width} V{svg_height - 8} A8 8 0 0 1 {svg_width - 8} {svg_height} H8 A8 8 0 0 1 0 {svg_height - 8} Z" />

  <!-- Strisce diagonali animate orizzontalmente di -40px in 3s -->
  <rect x="-50" y="-50" width="150%" height="150%" fill="url(#stripes)">
    <animateTransform attributeName="transform" type="translate" values="0,0; -40,0" dur="3s" repeatCount="indefinite" />
  </rect>

{chr(10).join(rows_svg)}

  <text class="muted" x="20" y="{footer_y}">* non-fork repos · code languages only (excludes HTML/CSS/TeX/notebooks)</text>
</svg>'''

    SVG_MODULES_PATH.parent.mkdir(parents=True, exist_ok=True)
    SVG_MODULES_PATH.write_text(svg_content, encoding="utf-8")
    print(f"[✓] {SVG_MODULES_PATH} generato con successo.")


def main() -> int:
    try:
        all_repos = fetch_all_repos()
        personal_repos = [
            r for r in all_repos
            if not r.get("fork") and r.get("name", "").lower() != USERNAME.lower()
        ]
    except Exception as e:
        print(f"[!] Errore nel recupero dei repository: {e}", file=sys.stderr)
        all_repos = None
        personal_repos = None

    generate_telemetry_svg(personal_repos)
    generate_modules_svg(all_repos)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
