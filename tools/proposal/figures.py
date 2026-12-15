"""Draw original diagrams as plain SVG and rasterise with resvg. No remote assets."""
from html import escape
from pathlib import Path

from resvg_py import svg_to_bytes

ASSETS = Path(__file__).resolve().parents[2] / "docs" / "assets"
INK, TEAL, GOLD = "#102D3A", "#06685D", "#F2AA4C"
PALE, MINT, SAND = "#EEF4F2", "#B2E4D5", "#F8E5C6"
WHITE, GRAY, RUST = "#FFFFFF", "#415B65", "#99412F"
FONT = "Arial, Liberation Sans, sans-serif"


def box(x, y, w, h, c, r=0, more=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {more}/>'


def path(d, c="none", stroke="none", n=1, more=""):
    return (f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{n}" '
            f'stroke-linecap="round" stroke-linejoin="round" {more}/>')


def disk(x, y, r, c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def label(x, y, s, size=23, color=INK, bold=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-family="{FONT}" font-weight="{700 if bold else 400}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def mid(x, y, text, size=23, color=INK, bold=False):
    return label(x, y, text, size, color, bold, "middle")


def arrow(x, y, turn=0, c=TEAL, length=37):
    body = path(f'M0 0H{length}m-9 -9l9 9 -9 9', 'none', c, 4)
    return f'<g transform="translate({x} {y}) rotate({turn})">{body}</g>'


def save(name, title, h, body, width=1000):
    source = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" '
              f'viewBox="0 0 {width} {h}" role="img" aria-labelledby="title">\n'
              f'<title id="title">{escape(title)}</title>\n{body}\n</svg>\n')
    (ASSETS / (name + ".svg")).write_text(source, encoding="utf-8")
    (ASSETS / (name + ".png")).write_bytes(svg_to_bytes(svg_string=source, zoom=2))


def chair():
    s = path("M154 317L231 280L346 292L281 331Z", INK, more='opacity=".2"')
    s += path("M191 240L180 321M255 246L269 325M266 228L285 292M203 232L202 290",
              "none", INK, 8)
    s += path("M204 240L185 139L259 145L271 231", "none", INK, 6)
    s += path("M180 145Q177 135 188 134L251 139Q264 140 266 150L274 198L192 194Z",
              "#CB573A", INK, 4)
    s += path("M190 150L255 154M196 168L257 172M199 182L258 185", "none", "#EF9360", 5)
    s += path("M179 246L211 222L282 227L257 254L178 251Z", "#F6A15A", INK, 4)
    s += path("M181 246L255 250L282 227L282 238L256 260L182 257Z", "#B74432", INK, 4)
    return s


def porch(state):
    s = box(0, 0, 480, 400, "#ECCBA5")
    s += path("M0 0H480V270H0Z", "#D7AF81")
    for y in range(12, 266, 18):
        s += path(f"M0 {y}H480", stroke="#E8C197", n=2)
        for x in range(-10 + (y // 18 % 2) * 27, 480, 54):
            s += path(f"M{x} {y}v18", stroke="#E8C197", n=2)
    s += box(50, 18, 380, 251, "#FFE7C9")
    s += box(73, 57, 334, 214, INK)
    s += box(82, 66, 316, 195, "#426D73")
    for x in (95, 163, 245, 328):
        s += box(x, 73, 57 if x in (95, 328) else 70, 174, "#66999A")
    s += path("M95 207L200 73H222L95 236Z M213 250L365 73H384L232 250Z", "#89B5B3")
    s += path("M158 65V261M239 65V261M321 65V261M80 100H400", stroke=INK, n=8)
    s += path("M220 150V188M257 150V188", stroke=SAND, n=6)
    s += box(0, 0, 480, 12, "#F6C781")
    s += box(143, 18, 194, 33, TEAL, 3)
    s += mid(240, 42, "SOUTH  /  01", 21, WHITE, True)
    s += path("M0 0H480V25H424L393 63H0Z", INK, more='opacity=".15"')
    s += path("M0 256H480V408H0Z", "#E4DCD0")
    s += path("M0 260H480L395 293H0Z", "#C0C8BD")
    s += path("M0 356L143 256H337L480 356V400H0Z", "#EEECE5")
    s += path("M0 372H480M0 319H480M0 278H480M240 256V400M179 256L31 400M301 256L449 400",
              stroke="#B4BDB2", n=2)
    for mirror in (False, True):
        posts = path("M16 364V230L138 199V258M16 271L138 229M89 310V211",
                     stroke=INK, n=7)
        posts += path("M16 229L138 198", stroke="#ECDAB2", n=2)
        shrub = box(0, 236, 58, 36, "#B6643C")
        shrub += box(0, 222, 62, 17, "#82472E")
        shrub += path("M10 222Q-4 148 29 120Q44 169 23 221Q34 150 87 148Q83 188 49 206Q60 187 99 191Q85 212 49 222Z",
                      TEAL if not mirror else "#194B42")
        shrub += path("M0 222V130Q32 188 16 221Q31 184 48 179Q47 208 31 222", "#44A287")
        s += '<g transform="translate(480 0) scale(-1 1)">' + shrub + posts + '</g>' if mirror else shrub + posts
    s += path("M53 372L164 252H316L427 372Z", "#0D9C87", TEAL, 4,
              'fill-opacity=".22" stroke-dasharray="10 7"')
    for x, y in ((53, 372), (164, 252), (316, 252), (427, 372)):
        s += disk(x, y, 8, TEAL) + disk(x, y, 4, WHITE)
    if state == "chair":
        s += chair()
        s += box(152, 111, 156, 231, "none", 3, f'stroke="{INK}" stroke-width="9"')
        s += box(152, 111, 156, 231, "none", 3, f'stroke="{GOLD}" stroke-width="5"')
        s += box(152, 77, 108, 37, GOLD, 3)
        s += mid(206, 103, "CHAIR", 22, INK, True)
    if state == "retake":
        s += box(0, 0, 480, 400, "#0E2431", more='opacity=".73"')
        s += disk(232, 180, 29, GOLD)
        s += path("M232 130V119M182 180H171M232 230V241M282 180H293M196 144L189 137M268 144L275 137M196 216L189 223M268 216L275 223",
                  stroke=GOLD, n=6)
    s += path("M20 67V20H67M413 20H460V67M20 333V380H67M413 380H460V333",
              stroke=WHITE, n=5)
    return f'<svg width="480" height="400" viewBox="0 0 480 400">{s}</svg>'


def cover():
    s = box(0, 0, 1000, 496, INK, 16)
    for i, (state, stamp, heading) in enumerate((
        ("reference", "08:10", "REFERENCE"),
        ("chair", "14:40", "REVISIT"),
    )):
        x = 14 + 492 * i
        s += f'<g transform="translate({x} 14)">{porch(state)}</g>'
        s += label(x + 10, 467, stamp, 29, MINT if not i else GOLD, True)
        s += label(x + 125, 466, heading, 23, WHITE, True)
    s += arrow(444, 457, 0, WHITE, 32)
    save("cover", "Illustrative repeat visit to a campus entrance with a new chair in view.", 496, s)


def phone(index, state):
    s = box(0, 0, 316, 586, INK, 34)
    s += box(9, 9, 298, 568, WHITE, 27)
    s += box(129, 19, 58, 7, INK, 3)
    s += label(28, 65, "South entrance", 24, INK, True)
    s += f'<g transform="translate(9 83) scale(.6208)">{porch(state)}</g>'
    a, b, c = (
        ("No supported", "object detected", "Review image"),
        ("Potential obstruction", "candidate", "Check chair"),
        ("Insufficient evidence", "Too dark", "Capture again"),
    )[index]
    fg = (TEAL, INK, RUST)[index]
    s += label(27, 374, a, 24, fg, True)
    s += label(27, 403, b, 24, fg, True)
    s += label(27, 449, "Review required" if index < 2 else "Find better light", 22, GRAY)
    s += box(27, 484, 262, 62, fg, 12)
    s += mid(158, 524, c, 23, WHITE, True)
    return s


def screens():
    s = ""
    for i, state in enumerate(("reference", "chair", "retake")):
        frame = phone(i, state)
        s += f'<g transform="translate({i*342} 0)">{frame}</g>'
        s += mid(158 + i * 342, 625, ("A   /   NO MATCH", "B   /   CHAIR", "C   /   RETAKE")[i], 22, TEAL, True)
        save(state, "Synthetic concept screen for " + state + ".", 640,
             frame + mid(158, 625, "CONCEPT", 22, TEAL, True), 316)
    save("screens", "Three synthetic concept screens for no supported detection, chair candidate and retake.",
         694, s + mid(500, 678, "Illustrative interface   /   Synthetic views", 23, GRAY))


def node(x, y, w, h, lines, bg=PALE, fg=INK, size=23):
    s = box(x, y, w, h, bg, 12)
    for i, text in enumerate(lines):
        baseline = y + h / 2 + 8 + (i - (len(lines) - 1) / 2) * 33
        s += mid(x + w / 2, baseline, text, size + (2 if not i else 0), fg, not i)
    return s


def workflow():
    steps = (
        ("Register", "Name the entrance", "and save a reference."),
        ("Mark", "Trace the approach", "on the image."),
        ("Revisit", "Align the view and", "confirm the polygon."),
        ("Observe", "Check quality and", "group candidates."),
        ("Review", "Correct a match or", "add a manual note."),
        ("Compare", "Save locally and", "reopen both visits."),
    )
    s = ""
    for i, (title, line1, line2) in enumerate(steps):
        x = (i if i < 3 else 5 - i) * 354
        y = 0 if i < 3 else 236
        s += box(x, y, 292, 176, TEAL if i == 5 else PALE, 15)
        s += disk(x + 43, y + 46, 24, GOLD if i == 5 else INK)
        s += mid(x + 43, y + 54, str(i+1), 23, INK if i == 5 else WHITE, True)
        s += label(x + 82, y + 55, title, 28, WHITE if i == 5 else TEAL, True)
        for line, dy in [(line1, 107), (line2, 137)]:
            s += label(x + 20, y + dy, line, 23, WHITE if i == 5 else INK)
        if i < 2:
            s += arrow(x + 304, y + 87)
        if 3 <= i <= 4:
            s += arrow(x - 12, y + 87, 180)
    s += arrow(854, 186, 90)
    save("workflow", "Six steps from reference capture to review and comparison, read in number order.", 412, s)


def architecture():
    s = box(0, 0, 1000, 212, INK, 18)
    s += label(26, 44, "ANDROID   /   OFFLINE", 24, MINT, True)
    s += node(23, 68, 271, 118, ("CameraX", "Preview + sensors"), WHITE)
    s += arrow(307, 127, c=MINT)
    s += node(356, 68, 284, 118, ("LiteRT on CPU", "Group and review"), WHITE)
    s += arrow(654, 127, c=MINT)
    s += node(704, 68, 271, 118, ("Local history", "Room + images"), MINT)
    s += arrow(839, 221, 90, TEAL, 74)
    s += label(23, 266, "Operator selects a reviewed record and workspace", 24, TEAL, True)
    s += box(0, 307, 1000, 217, PALE, 18)
    s += label(26, 351, "OPTIONAL   /   AUTHENTICATED TEAM REVIEW", 24, TEAL, True)
    s += node(23, 375, 271, 122, ("Next.js", "Reviewer on web"), WHITE)
    s += arrow(343, 434, 180)
    s += node(356, 375, 284, 122, ("Supabase", "Private files + rows"), MINT)
    s += arrow(691, 434, 180)
    s += node(704, 375, 271, 122, ("Phone outbox", "Retry by record ID"), WHITE)
    save("architecture", "The Android workflow ends in local history. Selected records may sync to private team storage.", 524, s)


def pipeline():
    s = node(0, 0, 268, 120, ("Latest frame", "Rotate upright"))
    s += arrow(282, 60)
    s += node(333, 0, 327, 120, ("Usable view?", "Light, blur, motion"), INK, WHITE)
    s += arrow(674, 60)
    s += node(726, 0, 274, 120, ("No → retake", "Explain the issue"), SAND)
    s += arrow(496, 130, 90)
    s += label(516, 156, "If adequate", 22, TEAL, True)
    s += node(333, 180, 327, 120, ("Detect on device", "Chair + bicycle"), MINT)
    s += arrow(320, 238, 180)
    s += node(0, 180, 268, 120, ("Check overlap", "Region vs box"))
    s += arrow(134, 310, 90)
    s += node(0, 360, 268, 120, ("Group in time", "Class + overlap"))
    s += arrow(282, 420)
    s += node(333, 360, 327, 120, ("Attach evidence", "Image + timestamp"))
    s += arrow(674, 420)
    s += node(726, 360, 274, 120, ("Human review", "Match or no match"), TEAL, WHITE)
    s += node(726, 180, 274, 120, ("Model failed?", "Manual note only"), SAND)
    s += arrow(689, 240, 0, RUST, 24)
    s += arrow(863, 310, 90, RUST)
    save("pipeline", "Image suitability, local detection, overlap filtering, grouping, evidence and review. Failure permits manual review.", 480, s)


def pilot():
    s = ""
    for i, (stage, n, c) in enumerate((("Development", 4, INK), ("Tuning", 2, TEAL), ("Held out", 2, GOLD))):
        x = (0, 500, 750)[i]
        fg = WHITE if i < 2 else INK
        s += box(x, 0, n * 125 - 4, 113, c, 10)
        s += label(x + 14, 43, stage, 25, fg, True)
        s += label(x + 14, 85, f"{10*n} clips", 24, fg)
        for j in range(n):
            x0 = x + j * 125
            s += mid(x0 + 61, 159, f"CP {chr(65 + x0//125)}", 23, INK, True)
            for k in range(10):
                s += disk(x0 + 20 + k % 5 * 20, 193 + (k//5)*23, 8, c)
    s += mid(500, 272, "Proposed allocation   /   One dot represents one planned clip.", 23, GRAY)
    save("pilot", "Proposed 80 clips across eight checkpoints with 40 for development, 20 for tuning and 20 held out.", 290, s)


def scheduling():
    fixed = 10 * 900
    adaptive = round((.8 * 3 + .2 * 10) * 900)
    s = label(2, 26, "HYPOTHETICAL MODEL CALLS   /   900 SECONDS", 23, TEAL, True)
    for i, (name, n, c) in enumerate((("Fixed", fixed, INK), ("Adaptive", adaptive, TEAL))):
        y = 51 + i * 76
        w = n / fixed * 622
        s += label(2, y + 37, name, 25, INK, True)
        s += box(163, y, w, 54, c, 4)
        s += label(180 + w, y + 37, f"{n:,} calls", 25, c, True)
    s += label(2, 230, "Illustrative scheduling arithmetic; not measured battery, latency,", 23, GRAY)
    s += label(2, 259, "accuracy or energy savings.", 23, GRAY)
    save("scheduling", "Assumed 9,000 fixed calls and 3,960 adaptive calls. Arithmetic only.", 271, s)


def scoring():
    stages = [
        ("Idea", [("Innovation",25), ("Mobile relevance",25), ("Feasibility",25), ("Real-world impact",25)]),
        ("Prototype", [("Technical merit¹",35), ("Innovation",20), ("Business viability",20),
                       ("Phone readiness",15), ("Presentation",10)]),
        ("Final", [("Working on device",30), ("AI and phone",20), ("HackTracker²",10),
                   ("Innovation and fit",15), ("Business viability",15), ("Pitch",10)]),
    ]
    s = ""
    for i, (stage, values) in enumerate(stages):
        x = 341 * i
        c = (TEAL, INK, RUST)[i]
        s += label(x, 38, stage, 31, c, True)
        s += label(x + 300, 38, "/ 100", 22, GRAY, False, "end")
        assert sum(v for _, v in values) == 100
        for j, (key, v) in enumerate(values):
            y = 91 + j * 67
            s += label(x, y, key, 23)
            s += label(x + 300, y, str(v), 23, INK, True, "end")
            s += box(x, y + 14, 300, 10, PALE)
            s += box(x, y + 14, v * 8, 10, c)
    s += label(0, 511, "¹ Includes feasibility.    ² Includes performance and integrity.", 23, GRAY)
    save("scoring", "Published points for each challenge stage. Each stage totals 100.", 529, s)


def roadmap():
    s = label(0, 29, "DECEMBER 2026", 22, TEAL, True)
    s += label(265, 29, "PLANNED WORK", 22, TEAL, True)
    s += label(603, 29, "EVIDENCE TO SHOW", 22, TEAL, True)
    for i, (date, work, output) in enumerate((
        ("15 Dec", "Propose the pilot", "Public proposal and sources"),
        ("16–17 Dec", "Verify offline capture", "Reopen after restart"),
        ("18–19 Dec", "Try controlled scenes", "Errors, retakes and timings"),
        ("20 Dec", "Demonstrate workflow", "Short team video"),
        ("22 Dec", "Check finalist status", "Prepare if selected"),
        ("26–27 Dec", "Build on the iQOO 16", "Live comparison and pitch"),
    )):
        y = 87 + i * 69
        s += path(f"M205 {y-7}v{69 if i < 5 else 0}", stroke=MINT, n=5)
        s += disk(205, y - 7, 13, GOLD if i in (0, 5) else TEAL)
        s += label(0, y, date, 23, INK, True)
        s += label(265, y, work, 23, INK)
        s += label(603, y, output, 23, GRAY)
    save("roadmap", "Planned prototype work and conditional final milestones for December 2026.", 460, s)


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    for draw in (cover, workflow, screens, architecture, pipeline, pilot, scheduling, scoring, roadmap):
        draw()
