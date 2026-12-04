"""
Generatore di card SVG individuali per ciascun progetto in assets/projects/.
Mantiene lo stile terminale/cyberpunk uniforme per tutti i progetti,
con tag coerenti [origine · disciplina/ambito tecnico] e stato [RUNNING] vs [IDLE].
"""

import html
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "assets" / "projects"

# Ogni dizionario definisce una card cliccabile:
# - pid / name / status : compongono la riga di intestazione (PID XXXX ── nome ──── [STATO])
# - tag                 : mostrato in giallo prima della prima riga ([origine · disciplina])
# - lines               : righe descrittive (max ~68-74 caratteri totali per restare nei 650px)
# - filename            : nome del file SVG generato in assets/projects/
PROJECTS = [
    {
        "pid": "PID 0001",
        "name": "java-music-playlist-manager",
        "status": "[RUNNING]",
        "tag": "[exam · software architecture]",
        "lines": [
            "JavaFX music player focused on",
            "architecture & Agile process: Ports & Adapters, Command/Undo,",
            "125 tests, CRT/Light/Dark themes & .exe/.msi/.jar releases.",
        ],
        "repo_display": "github.com/CupoMeridio/Java_Music_Playlist_Manager",
        "repo_url": "https://github.com/CupoMeridio/Java_Music_Playlist_Manager",
        "filename": "pid-0001-java-music-playlist-manager.svg",
    },
    {
        "pid": "PID 0002",
        "name": "launchpad-online",
        "status": "[RUNNING]",
        "tag": "[self-driven · web audio & pwa]",
        "lines": [
            "Launchpad performance app",
            "using Web MIDI, Web Audio API, 30+ animations, studio",
            "creator, multisampling & full offline PWA support.",
        ],
        "repo_display": "github.com/CupoMeridio/Launchpad-Online",
        "repo_url": "https://github.com/CupoMeridio/Launchpad-Online",
        "filename": "pid-0002-launchpad-online.svg",
    },
    {
        "pid": "PID 0003",
        "name": "spotx-termux",
        "status": "[RUNNING]",
        "tag": "[self-driven · systems & emulation]",
        "lines": [
            "x86_64 Spotify + SpotX on",
            "Android ARM64 via Termux, PRoot Ubuntu, Box64,",
            "Termux-X11 bridge, PulseAudio & home screen widgets.",
        ],
        "repo_display": "github.com/CupoMeridio/spotx-termux",
        "repo_url": "https://github.com/CupoMeridio/spotx-termux",
        "filename": "pid-0003-spotx-termux.svg",
    },
    {
        "pid": "PID 0004",
        "name": "unisafe-vote",
        "status": "[RUNNING]",
        "tag": "[exam · security protocols]",
        "lines": [
            "E2E e-voting PoC analyzing",
            "RSA-OAEP/PSS, Merkle tree bulletin board, Shamir",
            "key escrow, TLS & simulated MITM/replay/DoS attacks.",
        ],
        "repo_display": "github.com/CupoMeridio/UniSafe-Vote",
        "repo_url": "https://github.com/CupoMeridio/UniSafe-Vote",
        "filename": "pid-0004-unisafe-vote.svg",
    },
    {
        "pid": "PID 0005",
        "name": "wordageddon-g17",
        "status": "[RUNNING]",
        "tag": "[exam · advanced java & oop]",
        "lines": [
            "Multilingual word-frequency",
            "quiz in JavaFX built with advanced OOP, MVC/DAO,",
            "PostgreSQL (Docker/Aiven), dark/light UI & CI builds.",
        ],
        "repo_display": "github.com/CupoMeridio/Wordageddon-G17",
        "repo_url": "https://github.com/CupoMeridio/Wordageddon-G17",
        "filename": "pid-0005-wordageddon-g17.svg",
    },
    {
        "pid": "PID 0006",
        "name": "beyond-reality-journeys",
        "status": "[RUNNING]",
        "tag": "[exam · web technologies]",
        "lines": [
            "Full-stack booking platform in",
            "PHP 8, JS & MySQL covering async AJAX flows,",
            "Stripe test payments, FPDF receipts & live hosting.",
        ],
        "repo_display": "github.com/CupoMeridio/beyond-reality-journeys",
        "repo_url": "https://github.com/CupoMeridio/beyond-reality-journeys",
        "filename": "pid-0006-beyond-reality-journeys.svg",
    },
    {
        "pid": "PID 0007",
        "name": "image-based-waste-classification",
        "status": "[IDLE]",
        "tag": "[exam · machine learning]",
        "lines": [
            "PyTorch experiment suite for",
            "8-class waste vision: EfficientNet transfer learning,",
            "open-set rejection (temp scaling) & Grad-CAM plots.",
        ],
        "repo_display": "github.com/CupoMeridio/Image-Based-Waste-Classification",
        "repo_url": "https://github.com/CupoMeridio/Image-Based-Waste-Classification",
        "filename": "pid-0007-image-based-waste-classification.svg",
    },
    {
        "pid": "PID 0008",
        "name": "stm32-modular-drivers",
        "status": "[IDLE]",
        "tag": "[exam-prep · embedded systems]",
        "lines": [
            "OOP-style C drivers for",
            "STM32 HAL (LED, button, FIFO, servo, RTC):",
            "non-blocking, zero HAL_Delay & null-pointer safe.",
        ],
        "repo_display": "github.com/CupoMeridio/stm32-modular-drivers",
        "repo_url": "https://github.com/CupoMeridio/stm32-modular-drivers",
        "filename": "pid-0008-stm32-modular-drivers.svg",
    },
    {
        "pid": "PID 0009",
        "name": "advanced_tc",
        "status": "[IDLE]",
        "tag": "[internship/thesis · erp systems]",
        "lines": [
            "ERPNext/Frappe extension",
            "replacing tabular timesheets with FullCalendar.js,",
            "Python backend, CSV reports & role-based access.",
        ],
        "repo_display": "github.com/CupoMeridio/advanced_tc",
        "repo_url": "https://github.com/CupoMeridio/advanced_tc",
        "filename": "pid-0009-advanced-tc.svg",
    },
    {
        "pid": "PID 0010",
        "name": "granpremio-mivia-2025",
        "status": "[IDLE]",
        "tag": "[exam · artificial intelligence]",
        "lines": [
            "First dive into AI on TORCS:",
            "autonomous Java client with KNN (KD-Tree) & MLP over",
            "UDP, benchmarked vs rule-based driver & telemetry.",
        ],
        "repo_display": "github.com/CupoMeridio/Granpremio-MIVIA-2025",
        "repo_url": "https://github.com/CupoMeridio/Granpremio-MIVIA-2025",
        "filename": "pid-0010-granpremio-mivia-2025.svg",
    },
    {
        "pid": "PID 0011",
        "name": "rubrica-java-mvc",
        "status": "[IDLE]",
        "tag": "[exam · software engineering]",
        "lines": [
            "First structured engineering",
            "project: Git workflow, UML diagrams, MVC/DAO, Maven,",
            "JavaFX contact manager + PostgreSQL & BCrypt auth.",
        ],
        "repo_display": "github.com/CupoMeridio/rubrica-java-mvc",
        "repo_url": "https://github.com/CupoMeridio/rubrica-java-mvc",
        "filename": "pid-0011-rubrica-java-mvc.svg",
    },
    {
        "pid": "PID 0012",
        "name": "vinyl-collection-app",
        "status": "[IDLE]",
        "tag": "[exam · mobile programming]",
        "lines": [
            "Cross-platform Flutter app",
            "introducing mobile architecture: Provider state,",
            "Singleton/Repository patterns, SQLite & fl_chart.",
        ],
        "repo_display": "github.com/CupoMeridio/vinyl_collection_app_gruppo_16",
        "repo_url": "https://github.com/CupoMeridio/vinyl_collection_app_gruppo_16",
        "filename": "pid-0012-vinyl-collection-app.svg",
    },
]


def render_card(proj: dict) -> str:
    line_count = len(proj["lines"])
    # Altezza dinamica in base al numero di righe:
    # 54px (margine alto + header) + 20px per riga descrittiva + 28px (riga link + margine basso)
    svg_height = 54 + (line_count * 20) + 28
    svg_width = 650

    # html.escape evita che caratteri come &, <, > nei testi rompano la sintassi XML dell'SVG
    safe_pid = html.escape(proj["pid"], quote=True)
    safe_name = html.escape(proj["name"], quote=True)
    safe_status = html.escape(proj["status"], quote=True)
    safe_tag = html.escape(proj["tag"], quote=True)
    safe_link = html.escape(proj["repo_display"], quote=True)

    # I progetti [RUNNING] pulsano con bordo verde; quelli [IDLE] restano statici in ciano tenue
    is_running = proj["status"] == "[RUNNING]"
    status_class = "accent status" if is_running else "idle"
    border_color = "#0AFFB0" if is_running else "#8be9fd"
    border_opacity = "0.24" if is_running else "0.15"

    # Calcola quanti trattini "─" servono tra il nome e lo stato per arrivare alla colonna ~66
    used_len = len(proj["pid"]) + 4 + len(proj["name"]) + 2 + len(proj["status"])
    dash_count = max(3, 66 - used_len)
    dashes = "─" * dash_count

    body_texts = []
    for i, line in enumerate(proj["lines"]):
        y_pos = 54 + (i * 20)
        safe_line = html.escape(line, quote=True)
        if i == 0:
            body_texts.append(
                f'  <text class="text" x="20" y="{y_pos}" xml:space="preserve"><tspan class="tree">   │</tspan>  <tspan class="tags">{safe_tag}</tspan>  {safe_line}</text>'
            )
        else:
            body_texts.append(
                f'  <text class="text" x="20" y="{y_pos}" xml:space="preserve"><tspan class="tree">   │</tspan>  {safe_line}</text>'
            )

    link_y = 54 + (line_count * 20) + 2
    body_texts.append(
        f'  <text class="text" x="20" y="{link_y}" xml:space="preserve"><tspan class="tree">   └─→</tspan> <tspan class="link">{safe_link}</tspan> <tspan class="accent">↗</tspan></text>'
    )

    body_svg = "\n".join(body_texts)

    return f'''<!-- Card processo generata da scripts/generate_project_cards.py ({safe_pid}: {safe_name}) -->
<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="{svg_height}" viewBox="0 0 {svg_width} {svg_height}">
  <style>
    .card-bg {{
      fill: #050505;
      stroke: #161b22;
      stroke-width: 1px;
    }}
    /* Secondo rettangolo sovrapposto con fill="none" per dare un alone colorato al bordo */
    .border-glow {{
      stroke: {border_color};
      stroke-opacity: {border_opacity};
      stroke-width: 1px;
      fill: none;
    }}
    .text {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 13.5px;
      fill: #ffffff;
    }}
    .accent {{ fill: #0AFFB0; }}
    .idle {{ fill: #8be9fd; }}
    .tree {{ fill: #444444; }}
    .tags {{ fill: #ffbd2e; }}
    .link {{ fill: #58a6ff; font-weight: 500; }}
    /* alternate fa rimbalzare l'animazione avanti e indietro (0.65 -> 1 -> 0.65) */
    .status {{
      animation: pulse 2s infinite alternate;
    }}
    @keyframes pulse {{
      0% {{ opacity: 0.65; }}
      100% {{ opacity: 1; }}
    }}
  </style>

  <defs>
    <!-- Pattern CRT scanlines: rettangolo alto 2px ogni 4px di altezza, ripetuto e traslato verso l'alto -->
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#0AFFB0" fill-opacity="0.025" />
    </pattern>
  </defs>

  <!-- x="0.5" y="0.5" e width/height - 1 evitano che il bordo da 1px venga tagliato ai margini del viewBox -->
  <rect class="card-bg" x="0.5" y="0.5" width="{svg_width - 1}" height="{svg_height - 1}" rx="8" />
  <rect class="border-glow" x="0.5" y="0.5" width="{svg_width - 1}" height="{svg_height - 1}" rx="8" />

  <!-- Livello scanlines animate in loop continuo -->
  <rect width="100%" height="100%" fill="url(#scanlines)" rx="8">
    <animateTransform attributeName="transform" type="translate" values="0,0; 0,-4" dur="2s" repeatCount="indefinite" />
  </rect>

  <!-- Intestazione processo e albero descrittivo (xml:space="preserve" mantiene gli spazi di allineamento) -->
  <text class="text" x="20" y="30" xml:space="preserve">{safe_pid} ── <tspan class="accent">{safe_name}</tspan> {dashes} <tspan class="{status_class}">{safe_status}</tspan></text>

{body_svg}
</svg>'''


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # Rimuove eventuali vecchie card rimaste dopo riordini o rinomine di PID
    expected = {proj["filename"] for proj in PROJECTS}
    for old_file in OUTPUT_DIR.glob("*.svg"):
        if old_file.name not in expected:
            old_file.unlink()
            print(f"[-] rimosso obsoleto: {old_file.name}")

    for proj in PROJECTS:
        content = render_card(proj)
        out_path = OUTPUT_DIR / proj["filename"]
        out_path.write_text(content, encoding="utf-8")
        print(f"[✓] {proj['pid']} -> {out_path.name}")
    print(f"\n[✓] Generate con successo {len(PROJECTS)} card in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
