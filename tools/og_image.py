"""Per-prompt social preview images (1200x630 PNG) for link unfurls.

Uses Pillow's bundled font so output is identical on every machine and CI run,
which keeps the generated files stable in git.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1200, 630
PAD = 72
BG = (11, 13, 18)
TEXT = (238, 241, 247)
MUTED = (152, 162, 179)
ACCENT = (124, 92, 255)
ACCENT_SOFT = (212, 202, 255)
PLATFORMS = "Dograh · Vapi · Retell AI · LiveKit · Pipecat"


# Pillow's bundled font covers Latin text, "·" and "…" but not dashes, curly
# quotes or non-Latin scripts, so map or drop those instead of drawing boxes.
_REPLACE = {"—": "-", "–": "-", "‘": "'", "’": "'", "“": '"', "”": '"', "→": "->"}


def _clean(text: str) -> str:
    out = "".join(_REPLACE.get(ch, ch) for ch in text)
    out = "".join(ch for ch in out if ord(ch) < 0x250 or ch in "·…")
    return " ".join(out.split())


def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.load_default(size=size)


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, width: int, max_lines: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
            continue
        if current:
            lines.append(current)
        current = word
        if len(lines) == max_lines:
            break
    if current and len(lines) < max_lines:
        lines.append(current)
    if len(lines) == max_lines and " ".join(lines) != " ".join(words):
        last = lines[-1]
        while last and draw.textlength(last + "…", font=font) > width:
            last = last[:-1]
        lines[-1] = last.rstrip() + "…"
    return lines


def render_og_image(
    *,
    title: str,
    summary: str,
    category: str,
    direction: str,
    languages: str,
    out_path: Path,
) -> None:
    title = _clean(title) or _clean(category.replace("-", " ").title())
    summary = _clean(summary)
    languages = _clean(languages)
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    # Soft accent glow at the top and a solid accent bar on the left.
    for i in range(160):
        shade = tuple(int(BG[c] + (ACCENT[c] - BG[c]) * 0.22 * (1 - i / 160)) for c in range(3))
        draw.line([(0, i), (WIDTH, i)], fill=shade)
    draw.rectangle([0, 0, 10, HEIGHT], fill=ACCENT)

    small = _font(26)
    draw.text((PAD, 58), "VOICE AGENT PROMPTS", font=small, fill=ACCENT_SOFT)

    chip_text = f"{category.replace('-', ' ')}  ·  {direction}  ·  {languages}"
    chip_font = _font(24)
    chip_w = draw.textlength(chip_text, font=chip_font)
    draw.rounded_rectangle([PAD, 108, PAD + chip_w + 36, 152], radius=22, fill=(30, 26, 56), outline=ACCENT)
    draw.text((PAD + 18, 116), chip_text, font=chip_font, fill=ACCENT_SOFT)

    title_font = _font(64)
    y = 190
    for line in _wrap(draw, title, title_font, WIDTH - 2 * PAD, 3):
        draw.text((PAD, y), line, font=title_font, fill=TEXT)
        y += 76

    summary_font = _font(30)
    y += 14
    for line in _wrap(draw, summary, summary_font, WIDTH - 2 * PAD, 2):
        draw.text((PAD, y), line, font=summary_font, fill=MUTED)
        y += 40

    foot_font = _font(26)
    draw.line([(PAD, HEIGHT - 96), (WIDTH - PAD, HEIGHT - 96)], fill=(40, 44, 56), width=2)
    draw.text((PAD, HEIGHT - 72), PLATFORMS, font=foot_font, fill=MUTED)
    host = "voiceaiprompts.pages.dev"
    draw.text((WIDTH - PAD - draw.textlength(host, font=foot_font), HEIGHT - 72), host, font=foot_font, fill=ACCENT_SOFT)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    # A 64-colour palette keeps each image small with no visible loss for flat UI art.
    img.quantize(colors=64, method=Image.Quantize.MEDIANCUT).save(out_path, format="PNG", optimize=True)
