"""Generate animated ASCII card from assets/ascii-source.png (bukan PP GitHub)."""

import hashlib
import html
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

USERNAME = "rivan228"
SOURCE = Path("assets/ascii-source.png")
OUT = Path("assets/ascii-card.svg")
COLS = 118
ROWS = 76
RAMP = ".·:;+*x%#@"


def to_ascii_lines(raw: bytes) -> list[str]:
    img = Image.open(SOURCE).convert("RGBA")
    background = Image.new("RGBA", img.size, (255, 255, 255, 255))
    img = Image.alpha_composite(background, img).convert("L")
    # Crop kepala + bahu sketsa supaya wajah besar dan tidak gepeng.
    w, h = img.size
    img = img.crop((int(w * 0.14), int(h * 0.02), int(w * 0.86), int(h * 0.56)))
    img = ImageOps.autocontrast(img, cutoff=0)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=220, threshold=1))
    edges = img.filter(ImageFilter.GaussianBlur(0.6)).filter(ImageFilter.FIND_EDGES)
    edges = ImageOps.autocontrast(edges, cutoff=0)
    tone = img.resize((COLS, ROWS), Image.LANCZOS)
    edge_small = edges.resize((COLS, ROWS), Image.LANCZOS)
    pixels = list(tone.getdata())
    edge_pixels = list(edge_small.getdata())
    lines = []
    for y in range(ROWS):
        chars = []
        for x in range(COLS):
            p = pixels[y * COLS + x]
            e = edge_pixels[y * COLS + x]
            edge_level = (e / 255) ** 0.45
            tone_level = ((255 - p) / 255) ** 1.1
            level = max(edge_level, tone_level * 0.95)
            if level < 0.055:
                chars.append(" ")
            else:
                index = min(len(RAMP) - 1, int(level * len(RAMP)))
                chars.append(RAMP[index])
        lines.append("".join(chars).rstrip())
    return lines


def build_svg(lines: list[str], digest: str) -> str:
    texts = []
    for i, line in enumerate(lines):
        y = 52 + i * 3.5
        safe = html.escape(line).replace(" ", "\u00a0")
        texts.append(
            f'<text class="row" style="animation-delay:{i * 0.015:.3f}s" '
            f'x="200" y="{y:.1f}" text-anchor="middle">{safe}</text>'
        )
    body = "\n".join(texts)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="360" viewBox="0 0 400 360" role="img" aria-label="ASCII art {USERNAME}">
<!-- ascii-source-sha256:{digest} -->
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.row{{font-size:5px;letter-spacing:0;fill:#2dd4bf;animation:in .6s ease both}}
@keyframes in{{from{{opacity:0}}to{{opacity:1}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.scan{{animation:scan 4s linear infinite}}
@keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY(320px)}}}}
</style>
<defs><clipPath id="box"><rect x="20" y="42" width="360" height="276" rx="10"/></clipPath></defs>
<rect x="1" y="1" width="398" height="358" rx="12" fill="#0b1220" stroke="#14b8a6" stroke-width="2"/>
<rect x="1" y="1" width="398" height="34" rx="12" fill="#111827"/>
<circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>
<text x="82" y="23" font-size="12" fill="#94a3b8">{USERNAME}@github: ~/profile</text>
<rect x="20" y="42" width="360" height="276" rx="10" fill="none" stroke="#14b8a6" stroke-opacity="0.35"/>
<g clip-path="url(#box)">
<rect class="scan" x="20" y="42" width="360" height="22" fill="#14b8a6" opacity="0.07"/>
{body}
</g>
<text x="200" y="340" font-size="15" font-weight="700" fill="#f8fafc" text-anchor="middle">{USERNAME.upper()}</text>
<rect class="blink" x="272" y="328" width="8" height="14" fill="#2dd4bf"/>
</svg>
'''


def main() -> None:
    raw = SOURCE.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    svg = build_svg(to_ascii_lines(raw), digest)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists() and OUT.read_text(encoding="utf-8") == svg:
        print("ascii-card.svg unchanged")
        return
    OUT.write_text(svg, encoding="utf-8")
    print(f"ascii-card.svg updated from {SOURCE} sha256={digest}")


if __name__ == "__main__":
    main()
