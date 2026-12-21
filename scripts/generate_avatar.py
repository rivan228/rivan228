"""Generate animated ASCII avatar card from the GitHub profile picture."""

import hashlib
import html
import io
import urllib.request
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

USERNAME = "rivan228"
AVATAR_URL = f"https://github.com/{USERNAME}.png?size=840"
OUT = Path("assets/avatar.svg")
COLS = 104
ROWS = 62
RAMP = ".·:;+*x%#@"


def fetch_avatar() -> bytes:
    request = urllib.request.Request(
        AVATAR_URL, headers={"User-Agent": "rivan228-profile-avatar"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def to_ascii_lines(raw: bytes) -> list[str]:
    img = Image.open(io.BytesIO(raw)).convert("L")
    side = min(img.size)
    left = (img.width - side) // 2
    top = (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side))
    img = ImageOps.autocontrast(img, cutoff=1)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=180, threshold=2))
    # Garis tepi membuat gambar anime hitam-putih terbaca sebagai kontur,
    # bukan blob padat. Area gelap hanya diberi isi titik sangat tipis.
    edges = img.filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES)
    edges = ImageOps.autocontrast(edges, cutoff=0)
    tone = img.resize((COLS, ROWS), Image.LANCZOS)
    edge_small = edges.resize((COLS, ROWS), Image.LANCZOS)
    pixels = list(tone.getdata())
    edge_pixels = list(edge_small.getdata())
    lines = []
    for y in range(ROWS):
        chars = []
        for x in range(COLS):
            nx = (x + 0.5) / COLS - 0.5
            ny = (y + 0.5) / ROWS - 0.5
            if nx * nx + ny * ny > 0.25:
                chars.append(" ")
                continue
            p = pixels[y * COLS + x]
            e = edge_pixels[y * COLS + x]
            level = (e / 255) ** 0.6
            if level >= 0.09:
                index = min(len(RAMP) - 1, int(level * len(RAMP)))
                chars.append(RAMP[index])
            elif p < 90:
                chars.append("·")
            else:
                chars.append(" ")
        lines.append("".join(chars).rstrip())
    return lines


def build_svg(lines: list[str], digest: str) -> str:
    texts = []
    for i, line in enumerate(lines):
        y = 44 + i * 3.3
        safe = html.escape(line).replace(" ", "\u00a0")
        texts.append(
            f'<text class="row" style="animation-delay:{i * 0.02:.3f}s" '
            f'x="180" y="{y:.1f}" text-anchor="middle">{safe}</text>'
        )
    body = "\n".join(texts)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="300" viewBox="0 0 360 300" role="img" aria-label="ASCII avatar {USERNAME}">
<!-- avatar-sha256:{digest} -->
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.row{{font-size:4.9px;letter-spacing:0;fill:#2dd4bf;animation:in .6s ease both}}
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
<text x="82" y="23" font-size="12" fill="#94a3b8">{USERNAME}@github: ~/profile</text>
<circle cx="180" cy="146" r="102" fill="none" stroke="#14b8a6" stroke-opacity="0.35"/>
<g clip-path="url(#round)">
<rect class="scan" x="8" y="40" width="344" height="22" fill="#14b8a6" opacity="0.07"/>
{body}
</g>
<text x="180" y="262" font-size="15" font-weight="700" fill="#f8fafc" text-anchor="middle">{USERNAME.upper()}</text>
<text x="28" y="290" font-size="12" fill="#22c55e">{USERNAME}@github:~$</text>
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
