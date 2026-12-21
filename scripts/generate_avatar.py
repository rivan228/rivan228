"""Generate assets/avatar.svg as animated ASCII art from the GitHub avatar.

Run by .github/workflows/generate-avatar.yml (daily + manual).
Dense character grid, contrast tuned for black-and-white artwork,
circular crop like the profile picture, teal terminal theme.
If the profile picture changes, the workflow commits the new SVG.
"""
import hashlib
import html
import io
import math
import urllib.request
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

USERNAME = "rivan228"
AVATAR_URL = f"https://github.com/{USERNAME}.png?size=840"
OUT = Path("assets/avatar.svg")
# Monospace cells are taller than wide; 96x58 keeps the square
# avatar from looking squashed inside the 360x300 card.
COLS = 96
ROWS = 58
RAMP = " .·:;+*x%#@"


def fetch_avatar() -> bytes:
    req = urllib.request.Request(AVATAR_URL, headers={"User-Agent": "rivan228-avatar-generator"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def to_ascii_lines(raw: bytes) -> list[str]:
    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    img = Image.alpha_composite(bg, img).convert("L")
    # Center square crop, then sharpen line art before shrinking.
    side = min(img.size)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side))
    img = ImageOps.autocontrast(img, cutoff=1)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=180, threshold=2))
    img = img.resize((COLS, ROWS), Image.LANCZOS)
    pixels = list(img.getdata())
    lines = []
    for y in range(ROWS):
        chars = []
        for x in range(COLS):
            # Circular crop following the round profile picture.
            dx = (x + 0.5) / COLS - 0.5
            dy = (y + 0.5) / ROWS - 0.5
            if math.hypot(dx, dy) > 0.5:
                chars.append(" ")
                continue
            p = pixels[y * COLS + x]
            # Gamma + soft threshold: whites stay empty, black line
            # art becomes dense, mid-tones keep fine detail.
            level = ((255 - p) / 255) ** 1.35
            if level < 0.06:
                chars.append(" ")
            else:
                idx = min(len(RAMP) - 1, int(level * len(RAMP)))
                chars.append(RAMP[idx])
        lines.append("".join(chars))
    return lines


def build_svg(lines: list[str], digest: str) -> str:
    texts = []
    for i, line in enumerate(lines):
        y = 48 + i * 3.45
        safe = html.escape(line).replace(" ", "\u00a0")
        texts.append(
            f'<text class="row" style="animation-delay:{i * 0.025:.3f}s" '
            f'x="180" y="{y:.1f}" text-anchor="middle">{safe}</text>'
        )
    body = "\n".join(texts)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="300" viewBox="0 0 360 300" role="img" aria-label="rivan228 ASCII avatar">
<!-- avatar-sha256: {digest} -->
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.row{{font-size:5.2px;letter-spacing:0;fill:#2dd4bf;animation:in .6s ease both}}
@keyframes in{{from{{opacity:0}}to{{opacity:1}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.scan{{animation:scan 4s linear infinite}}
@keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY(280px)}}}}
</style>
<defs><clipPath id="round"><circle cx="180" cy="146" r="101"/></clipPath></defs>
<rect x="1" y="1" width="358" height="298" rx="12" fill="#0b1220" stroke="#14b8a6" stroke-width="2"/>
<rect x="1" y="1" width="358" height="34" rx="12" fill="#111827"/>
<circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>
<text x="82" y="23" font-size="12" fill="#94a3b8">rivan228@github: ~/profile</text>
<circle cx="180" cy="146" r="102" fill="none" stroke="#14b8a6" stroke-opacity="0.35"/>
<g clip-path="url(#round)">
<rect class="scan" x="8" y="40" width="344" height="22" fill="#14b8a6" opacity="0.07"/>
{body}
</g>
<text x="180" y="262" font-size="15" font-weight="700" fill="#f8fafc" text-anchor="middle">RIVAN228</text>
<text x="28" y="290" font-size="12" fill="#22c55e">rivan228@github:~$</text>
<text x="172" y="290" font-size="12" fill="#e2e8f0">whoami</text>
<rect class="blink" x="222" y="279" width="8" height="14" fill="#2dd4bf"/>
</svg>
'''


def main() -> None:
    raw = fetch_avatar()
    digest = hashlib.sha256(raw).hexdigest()
    svg = build_svg(to_ascii_lines(raw), digest)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists() and OUT.read_text(encoding="utf-8") == svg:
        print("avatar.svg unchanged")
        return
    OUT.write_text(svg, encoding="utf-8")
    print(f"avatar.svg updated from {AVATAR_URL} sha256={digest}")


if __name__ == "__main__":
    main()
