# python3 scripts/banner.py -> assets/banner.svg
import random

random.seed(16)
W, H = 1280, 320
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"

# little nn on the right
layers_x = [880, 980, 1080, 1180]
counts = [3, 5, 5, 2]
cy, gap = 188, 44
layers = [[(x, cy + (i - (n - 1) / 2) * gap) for i in range(n)] for x, n in zip(layers_x, counts)]

edges = []
for a, b in zip(layers, layers[1:]):
    for p in a:
        for q in b:
            edges.append(f'<line x1="{p[0]}" y1="{p[1]:.0f}" x2="{q[0]}" y2="{q[1]:.0f}"/>')

# dots running through it
signals = []
for k in range(6):
    route = [random.choice(layer) for layer in layers]
    d = "M" + " L".join(f"{x} {y:.0f}" for x, y in route)
    begin = k * 0.55
    signals.append(f'''<path d="{d}" class="route"/>
    <g opacity="0">
      <circle r="7" fill="#3fb950" opacity="0.25" filter="url(#blur)"/>
      <circle r="2.8" fill="#7ee787"/>
      <animateMotion dur="3.3s" begin="{begin:.2f}s" repeatCount="indefinite" path="{d}"/>
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.08;0.9;1" dur="3.3s" begin="{begin:.2f}s" repeatCount="indefinite"/>
    </g>''')

nodes = []
for li, layer in enumerate(layers):
    for ni, (x, y) in enumerate(layer):
        if li == len(layers) - 1 and ni == 0:  # red output node
            nodes.append(f'''<circle cx="{x}" cy="{y:.0f}" r="8" fill="#0d1117" stroke="#f85149" stroke-width="1.6"/>
    <circle cx="{x}" cy="{y:.0f}" r="3.2" fill="#f85149"><animate attributeName="opacity" values="1;0.3;1" dur="1.65s" repeatCount="indefinite"/></circle>''')
        else:
            nodes.append(f'<circle cx="{x}" cy="{y:.0f}" r="7.5" fill="#0d1117" stroke="#484f58" stroke-width="1.5"/>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Lakshay Khanna. SDE and AI Automation Intern at Credifin. B.Tech CSE (AI and ML), first year, DAVIET.">
  <defs>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="#161b22" stroke-width="1"/>
    </pattern>
    <radialGradient id="glowAccent" cx="80%" cy="58%" r="38%">
      <stop offset="0" stop-color="#238636" stop-opacity="0.13"/>
      <stop offset="1" stop-color="#238636" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowRed" cx="4%" cy="100%" r="40%">
      <stop offset="0" stop-color="#f85149" stop-opacity="0.10"/>
      <stop offset="1" stop-color="#f85149" stop-opacity="0"/>
    </radialGradient>
    <filter id="blur" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="3"/></filter>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
    <style>
      .edges line {{ stroke: #21262d; stroke-width: 1; }}
      .route {{ fill: none; stroke: #30363d; stroke-width: 1.2; }}
    </style>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="#0d1117"/>
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <rect width="{W}" height="{H}" fill="url(#glowAccent)"/>
    <rect width="{W}" height="{H}" fill="url(#glowRed)"/>
    <rect width="{W}" height="52" fill="#010409" fill-opacity="0.75"/>
    <line x1="0" y1="52" x2="{W}" y2="52" stroke="#21262d"/>
  </g>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="#30363d"/>
  <circle cx="30" cy="26" r="7" fill="#f85149"/>
  <circle cx="54" cy="26" r="7" fill="#30363d"/>
  <circle cx="78" cy="26" r="7" fill="#30363d"/>
  <text x="{W//2}" y="31" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#6e7681">lakshay@jalandhar: ~</text>

  <g font-family="{MONO}">
    <text x="64" y="106" font-size="22"><tspan fill="#f85149">$</tspan><tspan fill="#8b949e"> whoami</tspan></text>
    <text x="64" y="180" font-size="66" font-weight="700" fill="#e6edf3" textLength="560" lengthAdjust="spacingAndGlyphs">Lakshay Khanna</text>
    <rect x="638" y="174" width="30" height="6" rx="1" fill="#e6edf3">
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/>
    </rect>
    <text x="64" y="232" font-size="23" fill="#3fb950" textLength="560" lengthAdjust="spacingAndGlyphs">SDE &amp; AI Automation Intern @ Credifin</text>
    <text x="64" y="270" font-size="19" fill="#8b949e" textLength="560" lengthAdjust="spacingAndGlyphs">B.Tech CSE (AI &amp; ML) · 1st year · DAVIET</text>
  </g>

  <g class="edges">
    {chr(10).join("    " + e for e in edges)}
  </g>
  {chr(10).join("  " + s for s in signals)}
  {chr(10).join("  " + n for n in nodes)}
</svg>
'''
open("assets/banner.svg", "w").write(svg)
print("wrote assets/banner.svg", len(svg), "bytes")
