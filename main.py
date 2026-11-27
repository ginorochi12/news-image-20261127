#!/usr/bin/env python3
"""Draw a one-page newspaper front page summing up Friday 27 November 2026.

The program renders a 1024x1024 PNG with PIL and writes it to
/output/entry.png (falling back to ./entry.png when /output is not
available). If PIL itself cannot be imported, it copies the entry.png
shipped in this repository instead. The drawing uses no randomness,
no clocks and no network, so repeated runs produce identical bytes.
"""

import os
import shutil
import sys

# --------------------------------------------------------------------------
# Palette and geometry
# --------------------------------------------------------------------------

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 44
CONTENT_W = PAGE_W - 2 * MARGIN

PAPER = (247, 243, 232)
INK = (26, 24, 20)
FADED = (92, 86, 74)
RULE = (40, 36, 30)
ACCENT = (176, 42, 30)

# Party colours for the New Zealand seat chart.
C_NATIONAL = (31, 78, 121)
C_ACT = (214, 164, 32)
C_NZFIRST = (96, 96, 96)
C_LABOUR = (176, 42, 30)
C_GREENS = (46, 125, 50)
C_TPM = (70, 30, 30)
C_OPPORTUNITY = (106, 27, 154)

FONT_CANDIDATES = {
    ("serif", True): [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
    ],
    ("serif", False): [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
    ],
    ("sans", True): [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ],
    ("sans", False): [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ],
}


def load_font(ImageFont, kind, bold, size):
    """Return a TrueType font of the requested flavour, or PIL's default."""
    for path in FONT_CANDIDATES[(kind, bold)]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def wrap_text(draw, text, font, width):
    """Split text into lines that fit within width pixels."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, font, width, fill, leading):
    """Draw wrapped text starting at (x, y); return the y below the last line."""
    for line in wrap_text(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def centred(draw, y, text, font, fill):
    """Draw one line of text centred on the page; return its line height."""
    w = draw.textlength(text, font=font)
    draw.text(((PAGE_W - w) / 2, y), text, font=font, fill=fill)
    ascent, descent = font.getmetrics()
    return ascent + descent


def rule(draw, y, weight=2, x0=None, x1=None):
    draw.line(
        [(MARGIN if x0 is None else x0, y), (PAGE_W - MARGIN if x1 is None else x1, y)],
        fill=RULE,
        width=weight,
    )


# --------------------------------------------------------------------------
# Story blocks
# --------------------------------------------------------------------------


def seat_chart(draw, ImageFont, x, y, width):
    """Horizontal stacked bars for the 130-seat New Zealand Parliament."""
    label_font = load_font(ImageFont, "sans", True, 15)
    small_font = load_font(ImageFont, "sans", False, 13)
    scale = width / 130.0
    bar_h = 26
    gap = 10

    rows = [
        (
            "COALITION 65",
            [("National 40", 40, C_NATIONAL), ("ACT 13", 13, C_ACT), ("NZ First 12", 12, C_NZFIRST)],
        ),
        (
            "OPPOSITION 58",
            [("Labour 36", 36, C_LABOUR), ("Greens 17", 17, C_GREENS), ("Te Pati Maori 5", 5, C_TPM)],
        ),
        ("OPPORTUNITY 7", [("Opportunity 7", 7, C_OPPORTUNITY)]),
    ]

    for label, segments in rows:
        draw.text((x, y), label, font=label_font, fill=INK)
        y += 20
        cursor = x
        for name, seats, colour in segments:
            seg_w = seats * scale
            draw.rectangle([cursor, y, cursor + seg_w, y + bar_h], fill=colour)
            if seg_w > 58:
                tw = draw.textlength(name, font=small_font)
                draw.text(
                    (cursor + (seg_w - tw) / 2, y + 6),
                    name,
                    font=small_font,
                    fill=(255, 255, 255),
                )
            cursor += seg_w
        y += bar_h + gap

    # Majority marker at 66 seats, spanning all three bars.
    mx = x + 66 * scale
    chart_bottom = y - gap
    chart_top = chart_bottom - 3 * bar_h - 2 * gap - 2 * 20 - 20
    draw.line([(mx, chart_top), (mx, chart_bottom + 2)], fill=ACCENT, width=3)
    draw.text((mx + 6, chart_bottom + 6), "66 seats to govern", font=small_font, fill=ACCENT)
    return y + 12


def story_block(draw, ImageFont, x, y, width, kicker, headline, body):
    """A secondary story: kicker, serif headline, wrapped body text."""
    kicker_font = load_font(ImageFont, "sans", True, 14)
    head_font = load_font(ImageFont, "serif", True, 24)
    body_font = load_font(ImageFont, "sans", False, 16)
    draw.text((x, y), kicker, font=kicker_font, fill=ACCENT)
    y += 22
    y = draw_wrapped(draw, x, y, headline, head_font, width, INK, 28)
    y += 3
    y = draw_wrapped(draw, x, y, body, body_font, width, INK, 21)
    return y


def render(Image, ImageDraw, ImageFont):
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- Masthead ---------------------------------------------------------
    y = 22
    y += centred(draw, y, "THE WORLD TODAY", load_font(ImageFont, "serif", True, 54), INK) + 6
    y += centred(
        draw, y, "FRIDAY, 27 NOVEMBER 2026", load_font(ImageFont, "sans", True, 19), FADED
    ) + 8
    rule(draw, y, weight=4)
    rule(draw, y + 7, weight=1)
    y += 18

    # --- Lead story -------------------------------------------------------
    lead_kicker = load_font(ImageFont, "sans", True, 16)
    draw.text((MARGIN, y), "NEW ZEALAND  |  ELECTION FINAL COUNT", font=lead_kicker, fill=ACCENT)
    y += 26
    lead_head = load_font(ImageFont, "serif", True, 38)
    y = draw_wrapped(
        draw,
        MARGIN,
        y,
        "DEADLOCK: FINAL COUNT LEAVES PARLIAMENT TIED 65-65",
        lead_head,
        CONTENT_W,
        INK,
        44,
    )
    y += 5
    deck_font = load_font(ImageFont, "sans", False, 18)
    y = draw_wrapped(
        draw,
        MARGIN,
        y,
        "Official results released Friday strip Christopher Luxon's coalition of its "
        "majority. Neither bloc can govern alone, so the Opportunity Party's seven "
        "MPs hold the balance in a 130-seat Parliament. National lost Wairarapa and "
        "Hamilton East; turnout was 77.2%.",
        deck_font,
        CONTENT_W,
        INK,
        24,
    )
    y += 8
    y = seat_chart(draw, ImageFont, MARGIN, y, CONTENT_W)
    rule(draw, y, weight=2)
    y += 16

    # --- Secondary stories, two columns ------------------------------------
    col_w = (CONTENT_W - 28) // 2
    left_x = MARGIN
    right_x = MARGIN + col_w + 28

    left_y = story_block(
        draw,
        ImageFont,
        left_x,
        y,
        col_w,
        "JAPAN  |  ECONOMY",
        "TOKYO INFLATION HITS 16-MONTH HIGH",
        "Core consumer prices in Tokyo rose 2.9% in November from a year earlier, "
        "the fastest since July 2025 and above the Bank of Japan's 2% target for a "
        "third straight month. The data, released Friday, keeps a December rate "
        "hike in play.",
    )
    right_y = story_block(
        draw,
        ImageFont,
        right_x,
        y,
        col_w,
        "UNITED STATES  |  RETAIL",
        "BLACK FRIDAY CARTS FILL WITH ESSENTIALS",
        "Shoppers are stocking up on shampoo, T-shirts and pet supplies alongside "
        "gifts as high costs bite, with AI tools steering the hunt for deals. "
        "Online spending reached $82.5 billion from November 1 to 22, up 9.1% on "
        "last year.",
    )
    y = max(left_y, right_y) + 12
    rule(draw, y, weight=1)
    y += 14

    left_y = story_block(
        draw,
        ImageFont,
        left_x,
        y,
        col_w,
        "UNITED STATES  |  WEATHER",
        "STORM LEAVES FLOODING, OUTAGES INTO FRIDAY",
        "A powerful Thanksgiving nor'easter flooded coastal towns from Virginia to "
        "New Jersey and cut power to more than 900,000 customers. Conditions ease "
        "Friday, but floodwater and debris linger as the storm tracks toward "
        "New England.",
    )
    right_y = story_block(
        draw,
        ImageFont,
        right_x,
        y,
        col_w,
        "CRICKET  |  CHRISTCHURCH",
        "NZ 77/1 AT LUNCH IN SECOND TEST",
        "India chose to bowl on day one at Hagley Oval. Captain Tom Latham reached "
        "42 not out, while debutant Gurnoor Brar removed Devon Conway for 31. The "
        "two-match series is level at 0-0 after a drawn first Test.",
    )
    y = max(left_y, right_y) + 14

    # --- Footer -------------------------------------------------------------
    rule(draw, y, weight=3)
    y += 12
    foot_font = load_font(ImageFont, "sans", False, 17)
    centred(
        draw,
        y,
        "Macy's Thanksgiving Day Parade, postponed by the storm for the first time",
        foot_font,
        FADED,
    )
    y += 24
    centred(draw, y, "in 100 years, will march on Saturday instead.", foot_font, FADED)

    return img


def output_path():
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.png"
    return os.path.join(os.getcwd(), "entry.png")


def main():
    dest = output_path()
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        shipped = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
        if os.path.abspath(shipped) != os.path.abspath(dest):
            shutil.copyfile(shipped, dest)
        return 0
    image = render(Image, ImageDraw, ImageFont)
    image.save(dest, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
