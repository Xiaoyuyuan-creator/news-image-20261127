#!/usr/bin/env python3
"""Draw the front page of 27 November 2026 in one image.

A deterministic, offline program: it renders a newspaper-style page with
Pillow and writes it to $MAKEFUN_OUTPUT_DIR/entry.png (default ./out).
Every headline and figure on the page comes from the verified news digest
for Friday 27 November 2026 that the entry was built from; nothing is
fetched, nothing is random, and two runs write identical bytes.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 768

# Palette
NAVY = (15, 35, 64)
NAVY_DARK = (10, 26, 48)
PAPER = (246, 241, 231)
CARD = (255, 253, 248)
INK = (24, 24, 22)
MUTED = (90, 88, 80)
LINE = (196, 188, 172)
RED = (176, 30, 36)
GOLD = (166, 124, 0)
TEAL = (15, 118, 110)
BLUE = (29, 78, 216)
PURPLE = (107, 33, 168)
RUST = (180, 83, 9)
WHITE = (255, 255, 255)
CREAM = (232, 222, 196)
FLAME = (224, 122, 26)
FLAME_Y = (240, 196, 25)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIF_FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B_FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, fallback, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(fallback, size)


def serif(size):
    return font(SERIF, SERIF_FALLBACK, size)


def sans(size):
    return font(SANS, SANS_FALLBACK, size)


def sans_bold(size):
    return font(SANS_B, SANS_B_FALLBACK, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, text, fnt, x, y, max_w, fill, spacing=4, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def fit_headline(draw, text, fnt_size, max_w, x, y, fill, max_lines=2):
    """Shrink a headline until it wraps into max_lines lines; return lines."""
    size = fnt_size
    while size > 16:
        fnt = serif(size)
        if len(wrap(draw, text, fnt, max_w)) <= max_lines:
            break
        size -= 1
    lines = wrap(draw, text, serif(size), max_w)[:max_lines]
    yy = y
    for line in lines:
        draw.text((x, yy), line, font=serif(size), fill=fill)
        yy += size + 2
    return len(lines), size


# ---------- motifs, each drawn with plain PIL primitives ----------

def motif_ship(draw, x, y, s):
    """A bulk carrier under a jet, with a red strike mark on the stern."""
    # jet in side profile: pointed fuselage, swept wing, tail fin, contrail
    jx, jy = x + 118 * s, y + 2 * s
    draw.polygon([(jx, jy + 12 * s), (jx + 76 * s, jy + 8 * s),
                  (jx + 86 * s, jy + 14 * s), (jx + 76 * s, jy + 18 * s),
                  (jx, jy + 18 * s)], fill=NAVY)
    draw.polygon([(jx + 34 * s, jy + 16 * s), (jx + 52 * s, jy + 34 * s),
                  (jx + 62 * s, jy + 34 * s), (jx + 50 * s, jy + 16 * s)],
                 fill=NAVY)
    draw.polygon([(jx + 6 * s, jy + 12 * s), (jx + 14 * s, jy - 2 * s),
                  (jx + 22 * s, jy + 12 * s)], fill=NAVY)
    draw.line([(jx - 62 * s, jy + 13 * s), (jx - 8 * s, jy + 13 * s)],
              fill=NAVY, width=max(2, int(3 * s)))
    # sea
    draw.line([(x, y + 118 * s), (x + 210 * s, y + 118 * s)],
              fill=TEAL, width=max(2, int(4 * s)))
    # hull
    draw.polygon([(x + 8 * s, y + 78 * s), (x + 202 * s, y + 78 * s),
                  (x + 182 * s, y + 112 * s), (x + 28 * s, y + 112 * s)],
                 fill=NAVY)
    # containers
    for i, c in enumerate((TEAL, RUST, TEAL, GOLD)):
        cx = x + (22 + i * 42) * s
        draw.rectangle([cx, y + 52 * s, cx + 36 * s, y + 76 * s], fill=c)
    # bridge tower
    draw.rectangle([x + 168 * s, y + 44 * s, x + 196 * s, y + 76 * s],
                   fill=NAVY_DARK)
    # red strike burst on the stern
    sx, sy = x + 16 * s, y + 84 * s
    for dx, dy in ((-14, -8), (0, -16), (14, -8), (-14, 8), (14, 8)):
        draw.line([(sx, sy), (sx + dx * s, sy + dy * s)],
                  fill=RED, width=max(2, int(4 * s)))
    draw.ellipse([sx - 6 * s, sy - 6 * s, sx + 6 * s, sy + 6 * s], fill=RED)


def motif_drone(draw, x, y, s):
    """A quadcopter drone over two refinery tanks and a flare stack."""
    # storage tanks
    for tx in (x + 118 * s, x + 158 * s):
        draw.ellipse([tx, y + 66 * s, tx + 36 * s, y + 80 * s], fill=NAVY)
        draw.rectangle([tx, y + 72 * s, tx + 36 * s, y + 116 * s], fill=NAVY)
    # flare stack with flame
    draw.rectangle([x + 196 * s, y + 46 * s, x + 204 * s, y + 116 * s],
                   fill=NAVY_DARK)
    draw.polygon([(x + 194 * s, y + 46 * s), (x + 200 * s, y + 18 * s),
                  (x + 206 * s, y + 46 * s)], fill=FLAME)
    draw.polygon([(x + 197 * s, y + 46 * s), (x + 200 * s, y + 32 * s),
                  (x + 203 * s, y + 46 * s)], fill=FLAME_Y)
    # drone body
    cx, cy = x + 56 * s, y + 44 * s
    draw.ellipse([cx - 26 * s, cy - 12 * s, cx + 26 * s, cy + 12 * s],
                 fill=NAVY)
    draw.ellipse([cx - 8 * s, cy - 5 * s, cx + 8 * s, cy + 5 * s],
                 fill=GOLD)
    # arms and rotors
    for dx in (-1, 1):
        for dy in (-1, 1):
            ax, ay = cx + dx * 34 * s, cy + dy * 22 * s
            draw.line([(cx, cy), (ax, ay)], fill=NAVY,
                      width=max(2, int(4 * s)))
            draw.ellipse([ax - 18 * s, ay - 4 * s, ax + 18 * s, ay + 4 * s],
                         fill=NAVY)
    # ground line
    draw.line([(x, y + 116 * s), (x + 210 * s, y + 116 * s)],
              fill=LINE, width=max(2, int(3 * s)))


def motif_quote(draw, x, y, s):
    """Two speech bubbles carrying quotation marks."""
    draw.rounded_rectangle([x, y + 8 * s, x + 150 * s, y + 74 * s],
                           radius=12 * s, fill=BLUE)
    draw.polygon([(x + 24 * s, y + 70 * s), (x + 40 * s, y + 96 * s),
                  (x + 52 * s, y + 70 * s)], fill=BLUE)
    draw.rounded_rectangle([x + 62 * s, y + 34 * s, x + 212 * s, y + 100 * s],
                           radius=12 * s, fill=NAVY)
    draw.polygon([(x + 160 * s, y + 96 * s), (x + 176 * s, y + 118 * s),
                  (x + 188 * s, y + 96 * s)], fill=NAVY)
    draw.text((x + 22 * s, y + 2 * s), "\u201c", font=serif(int(64 * s)),
              fill=WHITE)
    draw.text((x + 84 * s, y + 28 * s), "\u201d", font=serif(int(64 * s)),
              fill=CREAM)


def motif_storm(draw, x, y, s):
    """A storm cloud, lightning bolt and rain."""
    cx, cy = x + 100 * s, y + 46 * s
    for dx, dy, r in ((-52, 6, 26), (-20, -12, 34), (16, -8, 30),
                      (48, 8, 24)):
        draw.ellipse([cx + dx * s - r * s, cy + dy * s - r * s,
                      cx + dx * s + r * s, cy + dy * s + r * s],
                     fill=NAVY)
    draw.rectangle([x + 30 * s, y + 52 * s, x + 172 * s, y + 66 * s],
                   fill=NAVY)
    # lightning bolt
    draw.polygon([(x + 108 * s, y + 62 * s), (x + 84 * s, y + 104 * s),
                  (x + 100 * s, y + 104 * s), (x + 82 * s, y + 138 * s),
                  (x + 122 * s, y + 88 * s), (x + 104 * s, y + 88 * s)],
                 fill=FLAME_Y)
    # rain
    for rx in (x + 34 * s, x + 58 * s, x + 152 * s, x + 176 * s):
        draw.line([(rx, y + 84 * s), (rx - 8 * s, y + 104 * s)],
                  fill=TEAL, width=max(2, int(4 * s)))


def motif_chart(draw, x, y, s):
    """Rising bars with an arrow: a record deficit, imports up."""
    base = y + 116 * s
    heights = (34, 58, 86)
    for i, h in enumerate(heights):
        bx = x + (14 + i * 52) * s
        draw.rectangle([bx, base - h * s, bx + 36 * s, base],
                       fill=(NAVY if i < 2 else RED))
    draw.line([(x, base), (x + 196 * s, base)], fill=INK,
              width=max(2, int(3 * s)))
    # arrow
    draw.line([(x + 14 * s, base - 96 * s), (x + 188 * s, base - 128 * s)],
              fill=GOLD, width=max(3, int(5 * s)))
    draw.polygon([(x + 188 * s, base - 128 * s),
                  (x + 164 * s, base - 126 * s),
                  (x + 182 * s, base - 106 * s)], fill=GOLD)


def motif_plane(draw, x, y, s):
    """A grounded airliner: plane silhouette over a runway, red X."""
    # runway
    draw.line([(x, y + 116 * s), (x + 210 * s, y + 116 * s)],
              fill=LINE, width=max(2, int(4 * s)))
    for i in range(5):
        dx = x + (18 + i * 40) * s
        draw.line([(dx, y + 116 * s), (dx + 18 * s, y + 116 * s)],
                  fill=WHITE, width=max(2, int(3 * s)))
    # fuselage
    draw.polygon([(x + 12 * s, y + 62 * s), (x + 168 * s, y + 62 * s),
                  (x + 196 * s, y + 74 * s), (x + 168 * s, y + 86 * s),
                  (x + 12 * s, y + 86 * s)], fill=NAVY)
    # tail fin
    draw.polygon([(x + 22 * s, y + 62 * s), (x + 34 * s, y + 30 * s),
                  (x + 50 * s, y + 30 * s), (x + 52 * s, y + 62 * s)],
                 fill=NAVY)
    # wing
    draw.polygon([(x + 84 * s, y + 84 * s), (x + 112 * s, y + 108 * s),
                  (x + 128 * s, y + 108 * s), (x + 118 * s, y + 84 * s)],
                 fill=NAVY_DARK)
    # windows
    for i in range(6):
        wx = x + (44 + i * 18) * s
        draw.rectangle([wx, y + 68 * s, wx + 8 * s, y + 76 * s], fill=CREAM)
    # red X badge
    cx, cy, r = x + 184 * s, y + 28 * s, 20 * s
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    draw.line([(cx - 9 * s, cy - 9 * s), (cx + 9 * s, cy + 9 * s)],
              fill=WHITE, width=max(2, int(4 * s)))
    draw.line([(cx + 9 * s, cy - 9 * s), (cx - 9 * s, cy + 9 * s)],
              fill=WHITE, width=max(2, int(4 * s)))


# ---------- page ----------

def card(draw, x, y, w, h, accent, kicker, headline, body, motif,
         motif_w, motif_s, head_size, body_size, body_lines):
    """One story card: motif top-right beside the headline, body full width."""
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    draw.rectangle([x, y, x + w, y + 5], fill=accent)
    tx = x + 16
    ty = y + 16
    draw.text((tx, ty), kicker, font=sans_bold(12), fill=accent)
    ty += 20
    if motif is not None:
        motif(draw, x + w - 16 - motif_w, ty - 6, motif_s)
    n_lines, _ = fit_headline(draw, headline, head_size,
                              w - 32 - motif_w - 10, tx, ty, INK,
                              max_lines=2 if head_size >= 24 else 3)
    ty += n_lines * (head_size + 2) + 8
    if motif is not None:
        # Never let the body run under the motif.
        ty = max(ty, y + 16 + 20 - 6 + int(140 * motif_s) + 6)
    draw_wrapped(draw, body, sans(body_size), tx, ty, w - 32, INK,
                 spacing=3, max_lines=body_lines)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead
    draw.rectangle([0, 0, W, 96], fill=NAVY)
    draw.text((28, 14), "THE WORLD IN ONE PAGE",
              font=serif(46), fill=WHITE)
    date = "27 NOVEMBER 2026"
    dw = draw.textlength(date, font=serif(36))
    draw.text((W - 28 - dw, 20), date, font=serif(36), fill=WHITE)
    sub = "Six stories that defined the day  \u00b7  Friday"
    draw.text((28, 66), sub, font=sans(15), fill=CREAM)
    tag = "FRIDAY  \u00b7  WORLD NEWS"
    tw = draw.textlength(tag, font=sans_bold(13))
    draw.text((W - 28 - tw, 70), tag, font=sans_bold(13), fill=FLAME_Y)
    draw.rectangle([0, 96, W, 100], fill=RED)
    draw.rectangle([0, 100, W, 103], fill=GOLD)

    m = 28
    g = 14
    # Lead story, full width
    lx, ly, lw, lh = m, 118, W - 2 * m, 188
    draw.rectangle([lx, ly, lx + lw, ly + lh], fill=CARD,
                   outline=LINE, width=1)
    draw.rectangle([lx, ly, lx + 8, ly + lh], fill=RED)
    draw.text((lx + 24, ly + 14), "LEAD  \u00b7  GULF OF OMAN",
              font=sans_bold(13), fill=RED)
    fit_headline(draw, "U.S. JET DISABLES BLOCKADE-RUNNER", 38,
                 640, lx + 24, ly + 38, INK, max_lines=1)
    lead_body = (
        "A U.S. aircraft fired precision munitions into the stern of the "
        "Palau-flagged bulk carrier Pacific Archer in the Gulf of Oman "
        "after it left Bandar Abbas and tried to run the U.S. naval "
        "blockade. Its propulsion was disabled; the civilian crew was "
        "unharmed. CENTCOM says it has redirected 158 commercial vessels "
        "and disabled 6 that refused to comply.")
    draw_wrapped(draw, lead_body, sans(15), lx + 24, ly + 92, 660, INK,
                 spacing=3, max_lines=4)
    motif_ship(draw, lx + 724, ly + 26, 0.8)
    draw.text((lx + 700, ly + 146), "158 VESSELS REDIRECTED  \u00b7  6 DISABLED",
              font=sans_bold(12), fill=RED)
    draw.text((lx + 24, ly + 170),
              "IRAN CLAIMS IT RECOVERED TWO SEIZED TANKERS \u2014 UNCONFIRMED",
              font=sans_bold(12), fill=RED)

    # Row 2: two medium cards
    ry = 318
    rh = 200
    cw = (W - 2 * m - g) // 2
    card(draw, m, ry, cw, rh, RUST,
         "KUWAIT  \u00b7  SAUDI ARABIA",
         "DRONE STRIKE KILLS TWO IN KUWAIT",
         "A drone attack in Kuwait on Thursday killed two Italian "
         "technicians from Rheinmetall Italia maintaining Skyguard "
         "air-defence antennas; Kuwait and Italy blame Iran, which denies "
         "it and offers a joint probe. A projectile struck Saudi Arabia's "
         "Jazan refinery, killing a Nepali worker; the Saudi-led coalition "
         "blames Yemen's Houthis. Brent crude near $97 a barrel.",
         motif_drone, 95, 0.45, 24, 14, 6)
    card(draw, m + cw + g, ry, cw, rh, BLUE,
         "KYIV  \u00b7  PEACE TALKS",
         "ZELENSKY: CALLING PUTIN A \u2018FRIEND\u2019 IS \u2018STRANGE\u2019",
         "In a BBC interview in Kyiv, Zelensky said of Putin: \u201cHe's an "
         "aggressor, and a killer\u2026 He can't be a friend. Just cannot "
         "be.\u201d Asked again Thursday, Trump said \u201cWe want to stop "
         "killing\u2026 I want to make a deal.\u201d Peace talks in Abu "
         "Dhabi made no obvious progress; expected to resume in December.",
         motif_quote, 95, 0.45, 24, 14, 6)

    # Row 3: three small cards
    ry = 530
    rh = 190
    cw3 = (W - 2 * m - 2 * g) // 3
    card(draw, m, ry, cw3, rh, TEAL,
         "UNITED STATES  \u00b7  WEATHER",
         "THANKSGIVING STORM CUTS POWER TO 800,000+",
         "High winds and flooding from a Thanksgiving storm cut power to "
         "more than 800,000 customers along the U.S. East Coast; reports "
         "say nearly one million homes lost power.",
         motif_storm, 100, 0.48, 19, 13, 5)
    card(draw, m + cw3 + g, ry, cw3, rh, GOLD,
         "UNITED STATES  \u00b7  ECONOMY",
         "U.S. TRADE DEFICIT HITS RECORD $149.5BN",
         "The U.S. goods trade deficit grew $14.4 billion to $149.5 "
         "billion in October, the Census Bureau says; imports rose $21.1 "
         "billion to a record $365.3 billion, exports rose $6.7 billion "
         "to $215.8 billion.",
         motif_chart, 100, 0.48, 19, 13, 5)
    card(draw, m + 2 * cw3 + 2 * g, ry, cw3, rh, PURPLE,
         "EUROPE  \u00b7  AVIATION",
         "NORSE ATLANTIC GROUNDS ALL FLIGHTS",
         "Norse Atlantic Airways suspended all flights Thursday and said "
         "it would file for bankruptcy unless it secured emergency "
         "financing, as the war in Iran drives up jet fuel prices.",
         motif_plane, 100, 0.48, 19, 13, 5)

    # Footer
    fy = 734
    draw.line([(m, fy), (W - m, fy)], fill=LINE, width=1)
    draw.text((m, fy + 10),
              "Sources: CENTCOM via DVIDS, AP, Washington Post, BBC, Reuters, "
              "U.S. Census Bureau  \u00b7  All facts as reported on 27 November 2026.",
              font=sans(12), fill=MUTED)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    img.save(os.path.join(out_dir, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
