"""Generate assets/skills.svg: animated grid with real technology logos.

Run by .github/workflows/generate-card.yml (daily + manual).
Logo paths are downloaded and inlined into the SVG, so the local file
renders on the profile with no external references. Tiles float with a
staggered CSS animation.

Most logos come from the simple-icons CDN. AWS and VS Code are no longer
in simple-icons, so their logos come from the skill-icons repository.
Dark brand marks (Express, GitHub, Next.js, Vercel) are forced white so
they stay visible on the dark tiles.
"""

import html
import re
import urllib.request
from pathlib import Path

# (display name, simple-icons slug, brand color used on dark tile)
SKILLS = [
    ("JavaScript", "javascript", "#f7df1e"), ("TypeScript", "typescript", "#3178c6"),
    ("Node.js", "nodedotjs", "#5fa04e"), ("Next.js", "nextdotjs", "#ffffff"),
    ("React", "react", "#61dafb"), ("HTML", "html5", "#e34f26"),
    ("CSS", "css", "#a371f7"), ("Tailwind", "tailwindcss", "#06b6d4"),
    ("PHP", "php", "#8892bf"), ("MySQL", "mysql", "#5b9bd5"),
    ("Express", "express", "#ffffff"), ("Git", "git", "#f05032"),
    ("GitHub", "github", "#ffffff"), ("Linux", "linux", "#fcc624"),
    ("Cloudflare", "cloudflare", "#f38020"), ("Vercel", "vercel", "#ffffff"),
    ("AWS", "amazonwebservices", "#ff9900"), ("VS Code", "visualstudiocode", "#007acc"),
    ("npm", "npm", "#cb3837"), ("Postman", "postman", "#ff6c37"),
    ("Bash", "gnubash", "#4eaa25"),
]

# Logos missing from simple-icons: display name -> skill-icons file name.
SPECIAL = {
    "AWS": "AWS-Dark.svg",
    "VS Code": "VSCode-Dark.svg",
}

COLS = 7
TILE_W, TILE_H, GAP, PAD = 84, 72, 10, 10
OUT = Path("assets/skills.svg")


def download(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "rivan228-skills-generator"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def fetch_special(name: str, slug: str, x: int, y: int) -> str:
    url = f"https://raw.githubusercontent.com/tandpfun/skill-icons/main/icons/{SPECIAL[name]}"
    svg = download(url)
    inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    # Drop the dark tile background rect; our own tile is already drawn.
    inner = re.sub(r"<rect[^>]*/>", "", inner, count=1)
    # Namespace ids so gradients from different icons cannot collide.
    inner = re.sub(r'id="([^"]+)"', rf'id="{slug}-\1"', inner)
    inner = re.sub(r"url\(#([^\)]+)\)", rf"url(#{slug}-\1)", inner)
    scale = 0.22
    tx = x + TILE_W / 2 - 128 * scale
    ty = y + 26 - 128 * scale
    return f'<g transform="translate({tx:.1f} {ty:.1f}) scale({scale})">{inner}</g>'


def fetch_logo(name: str, slug: str, color: str, x: int, y: int) -> str:
    if name in SPECIAL:
        return fetch_special(name, slug, x, y)
    svg = download(f"https://cdn.simpleicons.org/{slug}")
    path = re.search(r'<path[^>]* d="([^"]+)"', svg)
    if not path:
        raise ValueError(f"no path for {slug}")
    # Always use the curated tile color: CDN fills for Express/GitHub are
    # near-black and invisible on the dark tile.
    return (
        f'<g transform="translate({x + TILE_W // 2 - 19} {y + 6}) scale(1.5833)">'
        f'<path fill="{color}" d="{path.group(1)}"/></g>'
    )


def build_svg() -> str:
    rows = (len(SKILLS) + COLS - 1) // COLS
    width = PAD * 2 + COLS * TILE_W + (COLS - 1) * GAP
    height = PAD * 2 + rows * TILE_H + (rows - 1) * GAP
    tiles = []
    for i, (name, slug, color) in enumerate(SKILLS):
        col, row = i % COLS, i // COLS
        x = PAD + col * (TILE_W + GAP)
        y = PAD + row * (TILE_H + GAP)
        delay = (i % COLS) * 0.18 + row * 0.12
        logo = fetch_logo(name, slug, color, x, y)
        tiles.append(
            f'<g class="tile" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{TILE_W}" height="{TILE_H}" rx="12" fill="#161b22" stroke="#30363d"/>'
            f"{logo}"
            f'<text x="{x + TILE_W // 2}" y="{y + 62}" text-anchor="middle" font-size="11" fill="#e6edf3">{html.escape(name)}</text></g>'
        )
    body = "\n".join(tiles)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Tech stack">
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.tile{{animation:float 3.2s ease-in-out infinite}}
@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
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
    print(f"skills.svg updated with {len(SKILLS)} logos")


if __name__ == "__main__":
    main()
