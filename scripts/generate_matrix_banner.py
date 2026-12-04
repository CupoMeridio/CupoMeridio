"""
Generatore deterministico per assets/matrix-banner.svg.
Produce un banner Matrix classico (griglia fissa di soli 0 e 1 con onda di illuminazione
a pioggia, senza bordo sul pannello centrale e con dissolvenza morbida nello sfondo).
"""

import random
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = BASE_DIR / "assets" / "matrix-banner.svg"

WIDTH = 650
HEIGHT = 155
COL_STEP = 16
ROW_STEP = 16


def build_grid(rng: random.Random) -> str:
    cells = []
    # Griglia fissa di 0 e 1 su tutto il banner
    xs = list(range(14, WIDTH - 8, COL_STEP))
    ys = list(range(16, HEIGHT - 4, ROW_STEP))
    num_rows = len(ys)

    for x in xs:
        dur = round(rng.uniform(2.6, 4.8), 2)
        # Offset negativo casuale per far partire ogni colonna in un punto diverso del ciclo
        phase = rng.uniform(0.0, dur)
        # Tempo tra una riga e la successiva (copre ~65% del ciclo per lasciare pausa scura)
        step = (dur * 0.62) / max(1, num_rows)

        for r_idx, y in enumerate(ys):
            bit = rng.choice(("0", "1"))
            # Delay negativo: a t=0 l'onda e' gia' in corso
            delay = round(-((phase - r_idx * step) % dur), 2)
            cells.append(
                f'    <text class="bit" x="{x}" y="{y}" '
                f'style="animation: rain {dur}s linear {delay}s infinite;">{bit}</text>'
            )

    return "\n".join(cells)


def render_banner() -> str:
    rng = random.Random(42)
    grid_svg = build_grid(rng)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="CupoMeridio Matrix binary banner">
  <style>
    .bg {{ fill: #050505; }}
    .bit {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 13px;
      text-anchor: middle;
      fill: #0AFFB0;
      opacity: 0.06;
      will-change: opacity, fill;
    }}
    @keyframes rain {{
      0%   {{ opacity: 0.06; fill: #0AFFB0; }}
      4%   {{ opacity: 0.95; fill: #E8FFF6; }}
      11%  {{ opacity: 0.70; fill: #0AFFB0; }}
      24%  {{ opacity: 0.34; fill: #0AFFB0; }}
      40%  {{ opacity: 0.12; fill: #0AFFB0; }}
      55%, 100% {{ opacity: 0.06; fill: #0AFFB0; }}
    }}
    .title {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 22px;
      font-weight: bold;
      fill: #0AFFB0;
      letter-spacing: 2px;
    }}
    .subtitle {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 13px;
      fill: #ffffff;
    }}
    .tags {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 12px;
      fill: #ffbd2e;
    }}
    .muted {{
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 11px;
      fill: #8b949e;
    }}
    .cursor {{
      fill: #0AFFB0;
      animation: blink 1s step-end infinite;
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
  </style>

  <defs>
    <clipPath id="banner-clip">
      <path d="M8 0 H{WIDTH - 8} A8 8 0 0 1 {WIDTH} 8 V{HEIGHT} H0 V8 A8 8 0 0 1 8 0 Z" />
    </clipPath>
    <radialGradient id="center-dissolve" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#050505" stop-opacity="0.96" />
      <stop offset="52%" stop-color="#050505" stop-opacity="0.86" />
      <stop offset="80%" stop-color="#050505" stop-opacity="0.40" />
      <stop offset="100%" stop-color="#050505" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="top-dissolve" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#050505" stop-opacity="0.92" />
      <stop offset="65%" stop-color="#050505" stop-opacity="0.65" />
      <stop offset="100%" stop-color="#050505" stop-opacity="0" />
    </linearGradient>
  </defs>

  <path class="bg" d="M8 0 H{WIDTH - 8} A8 8 0 0 1 {WIDTH} 8 V{HEIGHT} H0 V8 A8 8 0 0 1 8 0 Z" />

  <g clip-path="url(#banner-clip)">
{grid_svg}
  </g>

  <!-- Dissolvenza superiore con header terminale Windows/Linux -->
  <rect x="0" y="0" width="{WIDTH}" height="34" fill="url(#top-dissolve)" clip-path="url(#banner-clip)" />
  <text class="muted" x="18" y="19" xml:space="preserve"><tspan fill="#0AFFB0" font-weight="bold">&gt;_</tspan>  session :: github.com/CupoMeridio</text>
  <line x1="576" y1="16" x2="585" y2="16" stroke="#8b949e" stroke-width="1.4" stroke-linecap="round" />
  <rect x="598" y="10.5" width="9" height="9" rx="1" fill="none" stroke="#8b949e" stroke-width="1.3" />
  <line x1="620" y1="10.5" x2="629" y2="19.5" stroke="#ff5f56" stroke-opacity="0.85" stroke-width="1.4" stroke-linecap="round" />
  <line x1="629" y1="10.5" x2="620" y2="19.5" stroke="#ff5f56" stroke-opacity="0.85" stroke-width="1.4" stroke-linecap="round" />

  <!-- Alone scuro morbido senza bordo che si dissolve nella pioggia binaria -->
  <ellipse cx="325" cy="88" rx="285" ry="60" fill="url(#center-dissolve)" />
  <text class="title" x="325" y="72" text-anchor="middle">&gt; CupoMeridio<tspan class="cursor">_</tspan></text>
  <text class="subtitle" x="325" y="96" text-anchor="middle">Vittorio  ·  Computer Engineering @ UNISA</text>
  <text class="tags" x="325" y="118" text-anchor="middle">Architecture  ×  Machine Learning  ×  Security  ×  Systems</text>

  <line x1="0" y1="{HEIGHT - 0.5}" x2="{WIDTH}" y2="{HEIGHT - 0.5}" stroke="#0AFFB0" stroke-opacity="0.18" />
</svg>
'''


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(render_banner(), encoding="utf-8")
    print(f"[✓] {OUTPUT_PATH.name} generato ({OUTPUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
