"""Generate assets/skills.svg: animated grid with real technology logos.

Run by .github/workflows/generate-card.yml (daily + manual).
Each logo path is downloaded from the simple-icons CDN and inlined
into the SVG, so the local file renders on the profile with no
 external references. Tiles float with a staggered CSS animation.
"""
import html
import re
import urllib.request
from pathlib import Path

# (display name, simple-icons slug, fallback brand color)
SKILLS = [
    ("JavaScript", "javascript", "#f7df1e"), ("TypeScript", "typescript", "#3178c6"),
    ("Node.js", "nodedotjs", "#5fa04e"), ("Next.js", "nextdotjs", "#ffffff"),
    ("React", "react", "#61dafb"), ("HTML", "html5", "#e34f26"),
    ("CSS", "css", "#663399"), ("Tailwind", "tailwindcss", "#06b6d4"),
    ("PHP", "php", "#777bb4"), ("MySQL", "mysql", "#4479a1"),
    ("Express", "express", "#ffffff"), ("Git", "git", "#f05032"),
    ("GitHub", "github", "#ffffff"), ("Linux", "linux", "#fcc624"),
    ("Cloudflare", "cloudflare", "#f38020"), ("Vercel", "vercel", "#ffffff"),
    ("AWS", "amazonwebservices", "#ff9900"), ("VS Code", "visualstudiocode", "#007acc"),
    ("npm", "npm", "#cb3837"), ("Postman", "postman", "#ff6c37"),
    ("Bash", "gnubash", "#4eaa25"),
]
COLS = 7
TILE_W, TILE_H, GAP, PAD = 84, 72, 10, 10
OUT = Path("assets/skills.svg")


def fetch_logo(slug: str, color: str, x: int, y: int) -> str:
    url = f"https://cdn.simpleicons.org/{slug}"
    req = urllib.request.Request(url, headers={"User-Agent": "rivan228-skills-generator"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        svg = resp.read().decode("utf-8")
    path = re.search(r'<path[^>]* d="([^"]+)"', svg)
    if not path:
        raise ValueError(f"no path in {url}")
    fill = re.search(r'fill="(#[0-9a-fA-F]{3,8})"', svg)
    brand = fill.group(1) if fill else color
    if brand.lower() in ("#000", "#000000"):
        brand = "#ffffff"
    return (
        f'<g transform="translate({x + TILE_W // 2 - 19} {y + 6}) scale(1.5833)">'
        f'<path fill="{brand}" d="{path.group(1)}"/></g>'
    )


def build_svg() -> str:
    rows = (len(SKILLS) + COLS - 1) // COLS
    width = PAD * 2 + COLS * TILE_W + (COLS - 1) * GAP
    height = PAD * 2 + rows * TILE_H + (rows - 1) * GAP
    tiles = []
    for i, (name, slug, color) in enumerate(SKILLS):
        x = PAD + (i % COLS) * (TILE_W + GAP)
        y = PAD + (i // COLS) * (TILE_H + GAP)
        delay = (i % COLS) * 0.18 + (i // COLS) * 0.35
        try:
            logo = fetch_logo(slug, color, x, y)
        except Exception as exc:
            print(f"logo {slug} failed: {exc}")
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
