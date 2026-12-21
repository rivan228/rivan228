"""Generate assets/avatar.svg as animated ASCII art from the GitHub avatar.

Run by .github/workflows/generate-avatar.yml (daily + manual).
If the profile picture changes, the generated SVG changes and the
workflow commits it automatically.
"""
import hashlib
import html
import io
import urllib.request
from pathlib import Path

from PIL import Image, ImageOps

USERNAME = "rivan228"
AVATAR_URL = f"https://github.com/{USERNAME}.png?size=420"
OUT = Path("assets/avatar.svg")
COLS = 56
ROWS = 28
RAMP = " .:-=+*#%@"


def fetch_avatar() -> bytes:
    req = urllib.request.Request(AVATAR_URL, headers={"User-Agent": "rivan228-avatar-generator"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def to_ascii_lines(raw: bytes) -> list[str]:
    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    img = Image.alpha_composite(bg, img).convert("L")
    img = ImageOps.autocontrast(img)
    img = img.resize((COLS, ROWS))
    pixels = list(img.getdata())
    lines = []
    for y in range(ROWS):
        row = pixels[y * COLS:(y + 1) * COLS]
        lines.append("".join(RAMP[min(len(RAMP) - 1, (255 - p) * len(RAMP) // 256)] for p in row))
    return lines


def build_svg(lines: list[str], digest: str) -> str:
    texts = []
    for i, line in enumerate(lines):
        y = 56 + i * 6.4
        safe = html.escape(line).replace(" ", "\u00a0")
        texts.append(
            f'<text class="row" style="animation-delay:{i * 0.05:.2f}s" '
            f'x="180" y="{y:.1f}" text-anchor="middle">{safe}</text>'
        )
    body = "\n".join(texts)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="300" viewBox="0 0 360 300" role="img" aria-label="rivan228 ASCII avatar">
<!-- avatar-sha256: {digest} -->
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.row{{font-size:8px;fill:#2dd4bf;animation:in .6s ease both}}
@keyframes in{{from{{opacity:0}}to{{opacity:1}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.scan{{animation:scan 4s linear infinite}}
@keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY(280px)}}}}
</style>
<rect x="1" y="1" width="358" height="298" rx="12" fill="#0b1220" stroke="#14b8a6" stroke-width="2"/>
<rect x="1" y="1" width="358" height="34" rx="12" fill="#111827"/>
<circle cx="22" cy="18" r="6" fill="#ff5f57"/><circle cx="42" cy="18" r="6" fill="#febc2e"/><circle cx="62" cy="18" r="6" fill="#28c840"/>
<text x="82" y="23" font-size="12" fill="#94a3b8">rivan228@github: ~/profile</text>
<rect class="scan" x="8" y="40" width="344" height="22" fill="#14b8a6" opacity="0.07"/>
{body}
<text x="180" y="252" font-size="15" font-weight="700" fill="#f8fafc" text-anchor="middle">RIVAN228</text>
<text x="180" y="268" font-size="10" fill="#22c55e" text-anchor="middle">status : pelajar smk jurusan tkj</text>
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
