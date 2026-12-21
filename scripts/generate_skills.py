"""Generate assets/skills.svg: animated grid with real technology logos.

Run by .github/workflows/generate-card.yml (daily + manual).
Each logo is downloaded from skillicons.dev one by one and embedded
as a base64 data URI, so the local SVG renders on the profile.
Tiles float with a staggered CSS animation.
"""
import base64
import html
import urllib.request
from pathlib import Path

# (display name, skillicons id)
SKILLS = [
    ("JavaScript", "js"), ("TypeScript", "ts"), ("Node.js", "nodejs"),
    ("Next.js", "nextjs"), ("React", "react"), ("HTML", "html"),
    ("CSS", "css"), ("Tailwind", "tailwind"), ("PHP", "php"),
    ("MySQL", "mysql"), ("Express", "express"), ("Git", "git"),
    ("GitHub", "github"), ("Linux", "linux"), ("Cloudflare", "cloudflare"),
    ("Vercel", "vercel"), ("AWS", "aws"), ("VS Code", "vscode"),
    ("npm", "npm"), ("Postman", "postman"), ("Bash", "bash"),
]
COLS = 7
TILE_W, TILE_H, GAP, PAD = 84, 72, 10, 10
OUT = Path("assets/skills.svg")


def fetch_icon(icon_id: str) -> str:
    url = f"https://skillicons.dev/icons?i={icon_id}&theme=dark"
    req = urllib.request.Request(url, headers={"User-Agent": "rivan228-skills-generator"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    return "data:image/svg+xml;base64," + base64.b64encode(raw).decode()


def build_svg() -> str:
    rows = (len(SKILLS) + COLS - 1) // COLS
    width = PAD * 2 + COLS * TILE_W + (COLS - 1) * GAP
    height = PAD * 2 + rows * TILE_H + (rows - 1) * GAP
    tiles = []
    for i, (name, icon_id) in enumerate(SKILLS):
        x = PAD + (i % COLS) * (TILE_W + GAP)
        y = PAD + (i // COLS) * (TILE_H + GAP)
        delay = (i % COLS) * 0.18 + (i // COLS) * 0.35
        try:
            logo = (
                f'<image href="{fetch_icon(icon_id)}" x="{x + TILE_W // 2 - 19}" '
                f'y="{y + 6}" width="38" height="38"/>'
            )
        except Exception as exc:
            print(f"icon {icon_id} failed: {exc}")
            logo = f'<text x="{x + TILE_W // 2}" y="{y + 32}" class="name">{html.escape(name[:2])}</text>'
        tiles.append(
            f'<g class="tile" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{TILE_W}" height="{TILE_H}" rx="14" fill="#161b22" stroke="#30363d"/>'
            f'{logo}'
            f'<text x="{x + TILE_W // 2}" y="{y + 60}" class="name">{html.escape(name)}</text></g>'
        )
    body = "\n".join(tiles)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="My Skills">
<style>
text{{font-family:ui-sans-serif,system-ui,Segoe UI,Arial,sans-serif;text-anchor:middle}}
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
    print(f"skills.svg updated with {len(SKILLS)} real logos")


if __name__ == "__main__":
    main()
