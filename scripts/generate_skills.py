"""Generate assets/skills.svg: an animated skill-icon grid.

Run by .github/workflows/generate-card.yml (daily + manual).
Each tile floats with a staggered CSS animation inside the SVG,
so the grid moves on the profile like a generated profile card.
"""
import html
from pathlib import Path

SKILLS = [
    ("JavaScript", "JS", "#f7df1e"), ("TypeScript", "TS", "#3178c6"),
    ("Node.js", "Node", "#339933"), ("Next.js", "Next", "#ffffff"),
    ("React", "Re", "#61dafb"), ("HTML", "HTML", "#e34f26"),
    ("CSS", "CSS", "#1572b6"), ("Tailwind", "TW", "#38bdf8"),
    ("PHP", "PHP", "#777bb4"), ("MySQL", "SQL", "#4479a1"),
    ("Express", "Ex", "#aaaaaa"), ("Git", "Git", "#f05032"),
    ("GitHub", "GH", "#ffffff"), ("Linux", "Linux", "#fcc624"),
    ("Cloudflare", "CF", "#f38020"), ("Vercel", "Vc", "#ffffff"),
    ("AWS", "AWS", "#ff9900"), ("VS Code", "VS", "#007acc"),
    ("npm", "npm", "#cb3837"), ("Postman", "PM", "#ff6c37"),
    ("Bash", "Bash", "#4eaa25"),
]
COLS = 7
TILE_W, TILE_H, GAP, PAD = 84, 72, 10, 10
OUT = Path("assets/skills.svg")


def build_svg() -> str:
    rows = (len(SKILLS) + COLS - 1) // COLS
    width = PAD * 2 + COLS * TILE_W + (COLS - 1) * GAP
    height = PAD * 2 + rows * TILE_H + (rows - 1) * GAP
    tiles = []
    for i, (name, short, color) in enumerate(SKILLS):
        x = PAD + (i % COLS) * (TILE_W + GAP)
        y = PAD + (i // COLS) * (TILE_H + GAP)
        delay = (i % COLS) * 0.18 + (i // COLS) * 0.35
        tiles.append(
            f'<g class="tile" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{TILE_W}" height="{TILE_H}" rx="14" fill="#161b22" stroke="#30363d"/>'
            f'<circle cx="{x + TILE_W // 2}" cy="{y + 26}" r="17" fill="{color}" opacity="0.18"/>'
            f'<text x="{x + TILE_W // 2}" y="{y + 31}" class="short" fill="{color}">{html.escape(short)}</text>'
            f'<text x="{x + TILE_W // 2}" y="{y + 60}" class="name">{html.escape(name)}</text></g>'
        )
    body = "\n".join(tiles)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="My Skills">
<style>
text{{font-family:ui-sans-serif,system-ui,Segoe UI,Arial,sans-serif;text-anchor:middle}}
.short{{font-size:13px;font-weight:700}}
.name{{font-size:10px;fill:#c9d1d9}}
.tile{{animation:float 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-6px)}}}}
</style>
{body}
</svg>
'''


def main() -> None:
    svg = build_svg()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists() and OUT.read_text(encoding="utf-8") == svg:
        print("skills.svg unchanged")
        return
    OUT.write_text(svg, encoding="utf-8")
    print(f"skills.svg updated with {len(SKILLS)} animated tiles")


if __name__ == "__main__":
    main()
