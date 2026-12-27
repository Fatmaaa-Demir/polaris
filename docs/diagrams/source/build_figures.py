"""Hand-placed figures for the checkpoint report and slides, in the TU Berlin deck style.

Every box, line and label sits on a fixed grid, so nothing overlaps. Each figure is its own
one-slide .pptx sized to the figure; PowerPoint exports them to PDF (real Avenir Next and
DIN Alternate) and pdftoppm turns the PDFs into the PNGs in docs/diagrams and docs/process.

Run from the repo root:  uv run --no-project --with python-pptx python docs/diagrams/source/build_figures.py OUTDIR [NAME ...]

Before saving, check() looks at the geometry it logged and prints any line that crosses another line,
cuts through a box or runs under a label, and any label that overlaps another label or a box edge.
"""

import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
ONLY = set(sys.argv[2:])  # build only these figures; all of them when empty

NAVY = RGBColor(0x10, 0x1E, 0x31)
BODY = RGBColor(0x2A, 0x36, 0x4A)
MUTED = RGBColor(0x85, 0x93, 0xA8)
PANEL = RGBColor(0xEE, 0xF1, 0xF5)
RULE = RGBColor(0xAE, 0xBA, 0xCA)
LINE = RGBColor(0x5B, 0x6B, 0x82)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SANS, LABEL = "Avenir Next", "DIN Alternate"


def canvas(w, h):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(w), Inches(h)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    return prs, s


def text(
    s,
    t,
    x,
    y,
    w,
    h,
    size=9,
    color=BODY,
    font=SANS,
    bold=False,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    caps=False,
    track=None,
    line_spacing=None,
    backing=None,
):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if backing is not None:
        tb.fill.solid()
        tb.fill.fore_color.rgb = backing
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(str(t).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing:
            p.line_spacing = line_spacing
        r = p.add_run()
        r.text = para
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, font
        r.font.color.rgb = color
        rpr = r._r.get_or_add_rPr()
        if caps:
            rpr.set("cap", "all")
        if track is not None:
            rpr.set("spc", str(int(track * 100)))
    width = 0.58 if caps else 0.53 if bold else 0.5 if font == LABEL else 0.48  # em per character, measured on renders
    log_label(t, x, y, w, h, size, width, align, anchor, track or 0, line_spacing or 1.0)
    return tb


def rect(s, x, y, w, h, fill=PANEL, stroke=None, dash=False, radius=None, weight=0.75, solid=False):
    if solid:  # a box that lines and labels must stay out of (frames and bars are not solid)
        LOG["box"].append((x, y, w, h))
    shape = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if radius:
        sh.adjustments[0] = radius
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if stroke is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = stroke
        sh.line.width = Pt(weight)
        if dash:
            ln = sh.line._get_or_add_ln()
            d = etree.SubElement(ln, qn("a:prstDash"))
            d.set("val", "dash")
    return sh


def seg(s, x1, y1, x2, y2, color=LINE, weight=1.0, dash=False, head=None, tail=None, pid=None, check=True):
    if check:
        LOG["seg"].append(((x1, y1, x2, y2), pid if pid is not None else new_pid()))
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(weight)
    etree.SubElement(c._element.spPr, qn("a:effectLst"))
    ln = c.line._get_or_add_ln()
    if dash:
        etree.SubElement(ln, qn("a:prstDash")).set("val", "dash")
    for tag, kind in (("a:headEnd", head), ("a:tailEnd", tail)):
        if kind:
            e = etree.SubElement(ln, qn(tag))
            e.set("type", kind)
            e.set("w", "lg" if kind == "diamond" else "med")
            e.set("len", "lg" if kind == "diamond" else "med")
    return c


def path(s, pts, color=LINE, weight=1.0, dash=False, start=None, end="triangle", pid=None):
    """Polyline through pts; start marker on the first point, end marker on the last."""
    n = len(pts) - 1
    pid = new_pid() if pid is None else pid
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        seg(s, x1, y1, x2, y2, color, weight, dash, head=start if i == 0 else None, tail=end if i == n - 1 else None, pid=pid)
    return pid


def save(prs, name, boxes=True):
    check(name, boxes)
    prs.save(OUT / f"{name}.pptx")
    print("wrote", OUT / f"{name}.pptx")


# ------------------------------------------------------------------ geometry self-check
LOG = {"seg": [], "box": [], "label": [], "wrap": [], "pid": 0}


def new_pid():
    LOG["pid"] += 1
    return LOG["pid"]


def log_label(t, x, y, w, h, size, width, align, anchor, track, spacing):
    """Estimate where the glyphs of a text box actually sit (the box itself is often wider)."""
    lines = str(t).split("\n")
    em = size / 72
    longest = max(lines, key=len)
    gw = len(longest) * (em * width + track / 72)
    gh = len(lines) * em * 1.22 * spacing
    if gw > w + 0.01 and w > 0.3:
        LOG["wrap"].append(f"text may wrap: '{longest[:30]}' needs ~{gw:.2f} in, box is {w:.2f}")
    gw, gh = min(gw, w), min(gh, max(h, em * 1.22))
    gx = x if align == PP_ALIGN.LEFT else x + (w - gw) / 2 if align == PP_ALIGN.CENTER else x + w - gw
    gy = y if anchor == MSO_ANCHOR.TOP else y + (h - gh) / 2
    if str(t).strip():
        LOG["label"].append((gx, gy, gw, gh, str(t).split("\n")[0][:24]))


def _cross(a, b):
    (x1, y1, x2, y2), (x3, y3, x4, y4) = a, b

    def o(px, py, qx, qy, rx, ry):
        v = (qy - py) * (rx - qx) - (qx - px) * (ry - qy)
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)

    o1, o2 = o(x1, y1, x2, y2, x3, y3), o(x1, y1, x2, y2, x4, y4)
    o3, o4 = o(x3, y3, x4, y4, x1, y1), o(x3, y3, x4, y4, x2, y2)
    if o1 * o2 < 0 and o3 * o4 < 0:
        return True
    if o1 == o2 == o3 == o4 == 0:  # collinear: overlapping by more than a touch
        if abs(x1 - x2) > abs(y1 - y2):
            lo, hi = max(min(x1, x2), min(x3, x4)), min(max(x1, x2), max(x3, x4))
        else:
            lo, hi = max(min(y1, y2), min(y3, y4)), min(max(y1, y2), max(y3, y4))
        return hi - lo > 0.01
    return False


def _seg_in_rect(sg, r, pad=0.0):
    (x1, y1, x2, y2), (rx, ry, rw, rh) = sg, r
    for i in range(1, 60):
        t = i / 60
        px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        if rx - pad < px < rx + rw + pad and ry - pad < py < ry + rh + pad:
            return True
    return False


def _overlap(a, b, e=0.0):
    return a[0] + e < b[0] + b[2] and b[0] + e < a[0] + a[2] and a[1] + e < b[1] + b[3] and b[1] + e < a[1] + a[3]


def check(name, boxes=True):
    segs, rects, labels = LOG["seg"], LOG["box"], LOG["label"]
    bad = []
    for i, (a, pa) in enumerate(segs):
        for b, pb in segs[i + 1 :]:
            if pa != pb and _cross(a, b):
                bad.append(f"lines cross: {tuple(round(v, 2) for v in a)} x {tuple(round(v, 2) for v in b)}")
    if boxes:
        for sg, _ in segs:
            for r in rects:
                inner = (r[0] + 0.015, r[1] + 0.015, r[2] - 0.03, r[3] - 0.03)
                if _seg_in_rect(sg, inner):
                    bad.append(f"line {tuple(round(v, 2) for v in sg)} cuts box {tuple(round(v, 2) for v in r)}")
    for lb in labels:
        for sg, _ in segs:
            if _seg_in_rect(sg, lb[:4], pad=0.01):
                bad.append(f"label '{lb[4]}' sits on line {tuple(round(v, 2) for v in sg)}")
        if boxes:
            for r in rects:
                inside = (
                    r[0] - 0.01 <= lb[0]
                    and lb[0] + lb[2] <= r[0] + r[2] + 0.01
                    and r[1] - 0.01 <= lb[1]
                    and lb[1] + lb[3] <= r[1] + r[3] + 0.01
                )
                if _overlap(lb, r) and not inside:
                    bad.append(f"label '{lb[4]}' straddles box {tuple(round(v, 2) for v in r)}")
    for i, a in enumerate(labels):
        for b in labels[i + 1 :]:
            if _overlap(a, b, 0.005):
                bad.append(f"labels overlap: '{a[4]}' at {a[0]:.2f},{a[1]:.2f} / '{b[4]}' at {b[0]:.2f},{b[1]:.2f}")
    bad += LOG["wrap"]
    for msg in bad:
        print(f"  {name}: {msg}")
    print(f"checked {name}: {len(bad)} problem(s), {len(segs)} line segments, {len(rects)} boxes, {len(labels)} labels")
    LOG.update(seg=[], box=[], label=[], wrap=[])


# ------------------------------------------------------------------ the scoring chain
def chain():
    prs, s = canvas(6.7, 2.32)
    cols = [0.05, 2.6, 5.15]
    nw, nh = 1.5, 0.62
    rows = [0.42, 1.55]
    heads = ["Grades", "Learning outcomes", "Program outcomes"]
    for x, hd in zip(cols, heads, strict=True):
        text(s, hd, x, 0.05, 2.0, 0.22, size=8.5, color=MUTED, font=LABEL, caps=True, track=1.4)
    nodes = {
        "mid": (0, 0, "Midterm", "90"),
        "prj": (0, 1, "Project", "80"),
        "lo1": (1, 0, "LO 1", "86.0"),
        "lo2": (1, 1, "LO 2", "82.9"),
        "po1": (2, 0, "PO 1", "85.0"),
        "po2": (2, 1, "PO 2", "82.9"),
    }
    for c, r, name, val in nodes.values():
        x, y = cols[c], rows[r]
        rect(s, x, y, nw, nh, PANEL)
        text(s, name, x + 0.18, y + 0.08, nw - 0.3, 0.2, size=8.5, color=MUTED)
        text(s, val, x + 0.18, y + 0.24, nw - 0.3, 0.34, size=20, color=NAVY, font=LABEL)

    def pill(x, y, t):
        w = 0.42 if len(t) <= 3 else 0.5
        rect(s, x - w / 2, y - 0.1, w, 0.2, WHITE, RULE, radius=0.5)
        text(s, t, x - w / 2, y - 0.1, w, 0.2, size=8.5, color=BODY, font=LABEL, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    r0, r1 = rows[0], rows[1]
    out_a, out_b = 0.24, 0.44  # where lines leave and enter a node, from its top
    gap0, gap1 = cols[0] + nw, cols[1]
    gap2, gap3 = cols[1] + nw, cols[2]

    def edge(x1, y1, x2, y2, label):
        seg(s, x1, y1, x2, y2, tail="triangle")
        f = 0.3
        pill(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f, label)

    edge(gap0, r0 + out_a, gap1, r0 + out_a, "60%")
    edge(gap0, r0 + out_b, gap1, r1 + out_a, "40%")
    edge(gap0, r1 + out_a, gap1, r0 + out_b, "40%")
    edge(gap0, r1 + out_b, gap1, r1 + out_b, "100%")
    edge(gap2, r0 + 0.31, gap3, r0 + 0.31, "4")
    edge(gap2, r1 + out_a, gap3, r0 + out_b, "2")
    edge(gap2, r1 + out_b, gap3, r1 + out_b, "5")
    LOG.update(seg=[], box=[], label=[], wrap=[])  # the weight pills sit on their arrows by design; not checked
    prs.save(OUT / "chain.pptx")
    print("wrote", OUT / "chain.pptx")


# ------------------------------------------------------------------ velocity
SPRINTS = [  # sprint, start date, planned (None = no plan recorded), completed; docs/process/velocity.md
    (0, "16 Oct", 12, 0),
    (1, "19 Oct", 28, 6),
    (2, "26 Oct", 31, 65),
    (3, "2 Nov", 28, 18),
    (4, "9 Nov", 15, 9),
    (5, "16 Nov", 15, 0),
    (6, "23 Nov", 24, 0),
    (7, "30 Nov", 23, 0),
    (8, "7 Dec", 38, 31),
    (9, "14 Dec", None, 30),
    (10, "21 Dec", None, 36),
]


def velocity():
    # The numbers sit in two rows under the axis, not on the bars, so no value label can land on
    # the dashed average line.
    prs, s = canvas(6.7, 2.92)
    n = len(SPRINTS)
    pale = RGBColor(0xD5, 0xDC, 0xE5)
    left, right, top, base = 0.66, 6.64, 0.42, 1.8
    scale = (base - top) / 70
    for v in (0, 30, 60):
        y = base - v * scale
        seg(s, left, y, right, y, color=RGBColor(0xE3, 0xE8, 0xEE), weight=0.6)
        text(s, str(v), 0.2, y - 0.08, 0.36, 0.16, size=8, color=MUTED, font=LABEL, align=PP_ALIGN.RIGHT)
    gw = (right - left) / n
    bw, gap = 0.2, 0.03
    done = [d for *_, d in SPRINTS]
    avg = sum(done) / n
    ya = base - avg * scale
    seg(s, left, ya, right, ya, color=NAVY, weight=1.75, dash=True)
    # over Sprints 4 and 5, where every bar stays below the line and the 30 grid line is clear
    text(
        s,
        f"average {avg:.1f}",
        left + gw * 4 + 0.05,
        ya - 0.2,
        1.05,
        0.18,
        size=8.5,
        color=NAVY,
        font=LABEL,
        caps=True,
        track=1.0,
    )
    rows = (base + 0.44, base + 0.63)
    text(s, "Planned", 0.05, rows[0], 0.6, 0.16, size=8, color=MUTED)
    text(s, "Completed", 0.05, rows[1], 0.6, 0.16, size=8, color=NAVY)
    for i, (num, start, planned, completed) in enumerate(SPRINTS):
        cx = left + gw * i + gw / 2
        for val, fill, x in ((planned, pale, cx - bw - gap / 2), (completed, NAVY, cx + gap / 2)):
            if val:
                rect(s, x, base - val * scale, bw, val * scale, fill)
        text(s, f"Sprint {num}", cx - gw / 2, base + 0.06, gw, 0.16, size=7.5, color=BODY, align=PP_ALIGN.CENTER)
        text(s, start, cx - gw / 2, base + 0.21, gw, 0.15, size=7, color=MUTED, align=PP_ALIGN.CENTER)
        text(
            s,
            "–" if planned is None else str(planned),
            cx - gw / 2,
            rows[0],
            gw,
            0.16,
            size=8.5,
            color=MUTED,
            font=LABEL,
            align=PP_ALIGN.CENTER,
        )
        text(
            s, str(completed), cx - gw / 2, rows[1], gw, 0.16, size=8.5, color=NAVY, font=LABEL, bold=True, align=PP_ALIGN.CENTER
        )
    text(
        s,
        "Dates: the Monday each sprint started (Sprint 0 ran 16–18 Oct).   –  no plan was recorded after the 9 Dec re-plan.",
        0.05,
        base + 0.88,
        6.5,
        0.16,
        size=7,
        color=MUTED,
    )
    # legend, one line each
    rect(s, 3.55, 0.07, 0.16, 0.12, pale)
    text(s, "Planned", 3.76, 0.04, 0.7, 0.18, size=8.5, color=BODY)
    rect(s, 4.55, 0.07, 0.16, 0.12, NAVY)
    text(s, "Completed, merged with tests", 4.76, 0.04, 1.9, 0.18, size=8.5, color=BODY)
    text(s, "Story points", 0.05, 0.04, 1.5, 0.18, size=8.5, color=MUTED)
    save(prs, "velocity", boxes=False)


# ------------------------------------------------------------------ architecture
def node(s, x, y, w, h, title, sub, planned=False):
    if planned:
        rect(s, x, y, w, h, WHITE, MUTED, dash=True, solid=True)
    else:
        rect(s, x, y, w, h, PANEL, solid=True)
    text(s, title, x + 0.14, y + 0.08, w - 0.2, 0.2, size=9, bold=True, color=MUTED if planned else NAVY)
    text(s, sub, x + 0.14, y + 0.28, w - 0.2, h - 0.3, size=8, color=MUTED if planned else BODY, line_spacing=1.05)


def tag(s, t, x, y, w=0.9, align=PP_ALIGN.LEFT):
    text(s, t, x, y, w, 0.16, size=7.5, color=MUTED, font=LABEL, caps=True, track=0.6, align=align)


def architecture():
    # Production at v0.12.0. One Railway "web" container runs both processes (scripts/start.sh);
    # PostgreSQL and Redis are separate Railway services. No labels on arrows: each box's
    # subtitle says what it does, and the notes on the right say what is not drawn.
    prs, s = canvas(6.7, 3.86)
    ca, cw_ = 0.05, 1.3  # left column: Browser, GitHub
    cd, dw = 5.37, 1.3  # right column: OBS and notes
    dj, wk, pw = 1.74, 3.44, 1.52  # Django and worker boxes
    ry, ph = 1.3, 0.74  # process row top, height
    # OpenAI above Railway, so both processes reach it with one straight line each
    node(s, 2.3, 0.05, 2.4, 0.5, "OpenAI API", "gpt-5.4-mini, Responses API")
    rect(s, 1.5, 0.74, 3.7, 3.06, None, RULE, radius=0.03)
    tag(s, "Railway", 1.62, 0.8, 1.2)
    rect(s, 1.62, 1.02, 3.46, 1.32, None, RULE, radius=0.04)
    tag(s, "web container", 1.74, 1.08, 1.2)
    node(s, dj, ry, pw, ph, "Django on gunicorn", "pages and Ask POlaris,\nstatic files through\nWhiteNoise")
    node(s, wk, ry, pw, ph, "Celery worker + beat", "syllabi, OBS import,\nscores, exports,\nreminders at 08:00")
    node(s, 2.3, 2.56, 2.2, 0.5, "Railway Redis", "Celery broker and cache")
    node(s, dj, 3.2, 3.22, 0.5, "Railway PostgreSQL", "data, score snapshots, 2 materialized views")
    node(s, ca, ry, cw_, 0.5, "Browser", "pages over HTTPS")
    node(
        s, ca, 1.98, cw_, 0.86, "GitHub Actions", "CI on every PR\nCD on push to main:\nrailway up, /healthz\nuptime every 15 min"
    )
    node(s, cd, ry, dw, 0.62, "OBS", "obs.acibadem.edu.tr:\npublic course pages")
    notes = [
        ("One container", "scripts/start.sh runs\nmigrate, then gunicorn\nand the worker"),
        ("Email", "console backend: sent\nto the server log"),
        ("Sentry", "wired, but off (no DSN)"),
    ]
    y = 2.12
    for head, body in notes:
        tag(s, head, cd, y, dw)
        n = body.count("\n") + 1
        text(s, body, cd, y + 0.17, dw, 0.14 * n, size=7.5, color=BODY, line_spacing=1.05)
        y += 0.17 + 0.135 * n + 0.1
    # flows: every one a straight line
    seg(s, ca + cw_, ry + 0.25, dj, ry + 0.25, tail="triangle")  # browser to Django
    seg(s, ca + cw_, 2.2, 1.62, 2.2, tail="triangle")  # GitHub deploys and pings the web container
    seg(s, dj + pw - 0.25, ry, dj + pw - 0.25, 0.55, tail="triangle")  # assistant to OpenAI
    seg(s, wk + 0.3, ry, wk + 0.3, 0.55, tail="triangle")  # syllabus reading to OpenAI
    seg(s, wk + pw, ry + 0.31, cd, ry + 0.31, tail="triangle")  # OBS import
    seg(s, dj + pw - 0.3, ry + ph, dj + pw - 0.3, 2.56, tail="triangle")  # Django queues jobs, uses the cache
    seg(s, wk + 0.35, 2.56, wk + 0.35, ry + ph, tail="triangle")  # the worker takes jobs from Redis
    seg(s, dj + 0.3, ry + ph, dj + 0.3, 3.2, tail="triangle")
    seg(s, wk + pw - 0.3, ry + ph, wk + pw - 0.3, 3.2, tail="triangle")
    save(prs, "architecture")


# ------------------------------------------------------------------ branching model
def dot(s, x, y, d=0.085, fill=NAVY):
    sh = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - d / 2), Inches(y - d / 2), Inches(d), Inches(d))
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = WHITE
    sh.line.width = Pt(0.75)


def branching():
    # Simplified Git Flow, left to right in time (spacing not to scale). Lanes, top to bottom:
    # feature, develop, release, main. Every branch line joins two neighbouring lanes, so none cross.
    prs, s = canvas(6.7, 2.5)
    hx, hw, hh = 0.05, 1.62, 0.5
    tops = [0.05, 0.61, 1.17, 1.73]
    fy, dy, ly, my = (t + 0.25 for t in tops)
    heads = [
        ("feature/*", "one branch per story,\nmerged by pull request"),
        ("develop", "integration; a PR needs\nlint, test and deploy-check"),
        ("release/vX.Y.Z", "cut from develop, merged\ninto main by a release PR"),
        ("main", "release merges, tagged;\na push to main runs CD"),
    ]
    for t, (title, sub) in zip(tops, heads, strict=True):
        rect(s, hx, t, hw, hh, PANEL, solid=True)
        text(s, title, hx + 0.12, t + 0.05, hw - 0.2, 0.18, size=9, bold=True, color=NAVY)
        text(s, sub, hx + 0.12, t + 0.22, hw - 0.18, 0.28, size=7.5, color=BODY, line_spacing=1.0)
    x0, x1 = hx + hw, 5.36
    rx, rw = 5.5, 1.15
    node(s, rx, tops[3], rw, hh, "Railway", "production site")
    seg(s, x0, dy, x1, dy, color=LINE, weight=1.75)  # develop
    seg(s, x0, my, rx, my, color=LINE, weight=1.75, tail="triangle")  # main, into Railway
    rel = [
        ("v0.9.0", "#43", "20 Dec"),
        ("v0.10.0", "#47", "21 Dec"),
        ("v0.10.1", "#50", "23 Dec"),
        ("v0.10.2", "#52", "23 Dec"),
        ("v0.11.0", "#62", "24 Dec"),
        ("v0.12.0", "#74", "27 Dec"),
    ]
    xm = [2.85 + 0.47 * i for i in range(len(rel))]  # merges into main
    cuts = [x - 0.3 for x in xm]  # where each release branch leaves develop
    dots = []
    # feature branches: up from develop, along the feature lane, back down by pull request
    for a in (1.84, 2.18, cuts[0] + 0.1, cuts[1] + 0.1, cuts[3] + 0.1, cuts[4] + 0.1):
        path(s, [(a, dy), (a + 0.07, fy), (a + 0.19, fy), (a + 0.26, dy)], color=LINE, end=None)
        dots.append((a + 0.26, dy))
    # releases: cut from develop, release PR into main, tag on the merge
    for x, c, (v, pr, day) in zip(xm, cuts, rel, strict=True):
        path(s, [(c, dy), (c + 0.07, ly), (x - 0.07, ly), (x, my)], color=LINE, end=None)
        dots.append((x, my))
        text(s, v, x - 0.235, my + 0.08, 0.47, 0.14, size=7.5, color=NAVY, font=LABEL, align=PP_ALIGN.CENTER)
        text(s, f"{pr}\n{day}", x - 0.235, my + 0.22, 0.47, 0.26, size=7, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.0)
    text(s, "from 16 Oct", x0 + 0.06, my + 0.08, 0.7, 0.14, size=7, color=MUTED)
    for x, y in dots:
        dot(s, x, y)
    tag(s, "Deviations", rx, 0.08, rw)
    text(
        s,
        "Early work was pushed\nstraight to develop.\n#39 and #40 went from a\nfeature branch to main.\n"
        "No hotfix was needed.\n\nDots mark merges; the\nspacing is not to scale.",
        rx,
        0.25,
        rw,
        1.0,
        size=7,
        color=BODY,
        line_spacing=1.05,
    )
    save(prs, "branching")


# ------------------------------------------------------------------ class diagram
def class_box(s, x, y, w, h, name, rows, ref=False, keys=None):
    """A class (or table) box: grey header with the name, then one row per attribute or column.
    ref=True draws a class repeated from elsewhere in the figure: grey name, no attributes."""
    rect(s, x, y, w, h, WHITE, RULE, solid=True)
    rect(s, x, y, w, 0.27, PANEL, RULE)
    size = 8.5 if len(name) <= 15 else 8
    text(
        s,
        name,
        x + 0.04,
        y,
        w - 0.08,
        0.27,
        size=size,
        bold=True,
        color=MUTED if ref else NAVY,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    if ref:
        text(s, "repeated from above", x + 0.12, y + 0.33, w - 0.18, 0.18, size=7.5, color=MUTED)
        return
    if keys is None:
        text(s, "\n".join(rows), x + 0.12, y + 0.33, w - 0.18, h - 0.36, size=7.5, color=BODY, line_spacing=1.12)
        return
    for i, (row, key) in enumerate(zip(rows, keys, strict=True)):  # ER: one line per column, key on the right
        ry_ = y + 0.33 + i * 0.135
        text(s, row, x + 0.1, ry_, w - 0.36, 0.14, size=7.5, color=BODY)
        if key:
            text(s, key, x + w - 0.26, ry_ + 0.01, 0.18, 0.13, size=6.5, color=MUTED, font=LABEL, align=PP_ALIGN.RIGHT)


class Grid:
    """Box positions by name: l, r, t, b, xc, yc."""

    def __init__(self, cx, cw, ry, rh):
        self.cx, self.cw, self.ry, self.rh, self.pos = cx, cw, ry, rh, {}

    def put(self, name, c, r):
        self.pos[name] = (c, r)
        x, y, h = self.cx[c], self.ry[r], self.rh[r]
        return x, y, self.cw, h

    def __getitem__(self, name):
        c, r = self.pos[name]
        x, y, h = self.cx[c], self.ry[r], self.rh[r]
        return {"l": x, "r": x + self.cw, "t": y, "b": y + h, "xc": x + self.cw / 2, "yc": y + h / 2}


def classes():
    # Upper part: the scoring domain, laid out as in November (19 relations, no crossings).
    # Lower part: the six classes added since, around User, CourseOffering and Term, which are
    # drawn again there in grey so that no line has to cross the upper part.
    prs, s = canvas(6.72, 9.3)
    cx = [0.04, 1.78, 3.52, 5.26]
    cw = 1.42
    g = Grid(cx, cw, [0.05, 1.28, 2.51, 3.74, 4.97], [0.81, 0.81, 0.81, 0.81, 0.96])
    spec = {
        "User": (0, 0, ["email", "student_number"]),
        "ProgramMembership": (1, 0, ["role", "cohort_year"]),
        "Program": (2, 0, ["code", "name", "attainment_threshold"]),
        "ProgramOutcomeSet": (3, 0, ["label", "effective_from_year", "is_active"]),
        "Course": (2, 1, ["code", "title", "credits"]),
        "ProgramOutcome": (3, 1, ["number: 1 to 30", "short_name", "short_name_tr"]),
        "Term": (1, 2, ["code", "starts_on", "status"]),
        "CourseOffering": (2, 2, ["section", "syllabus"]),
        "LOPOWeight": (3, 2, ["weight: 1 to 5", "source"]),
        "Enrollment": (1, 3, ["status"]),
        "LearningOutcome": (3, 3, ["number", "description"]),
        "AuditEvent": (0, 4, ["action", "before", "after"]),
        "Grade": (1, 4, ["score", "published_score", "is_excused"]),
        "Assessment": (2, 4, ["name", "kind", "max_score", "published_at"]),
        "AssessmentLOWeight": (3, 4, ["weight: over 0,", "up to 100%"]),
    }
    for name, (c, r, attrs) in spec.items():
        class_box(s, *g.put(name, c, r), name, attrs)

    def m(t, x, y, w=0.3, align=PP_ALIGN.LEFT):
        text(s, t, x, y, w, 0.15, size=7.5, color=MUTED, font=LABEL, align=align)

    def ml(t, x, y):  # multiplicity just left of x, right-aligned against it
        m(t, x - 0.33, y, 0.3, PP_ALIGN.RIGHT)

    U, PM, P, PS = g["User"], g["ProgramMembership"], g["Program"], g["ProgramOutcomeSet"]
    C, PO, T, CO = g["Course"], g["ProgramOutcome"], g["Term"], g["CourseOffering"]
    LP, E, LO = g["LOPOWeight"], g["Enrollment"], g["LearningOutcome"]
    A, G, AS, AW = g["AuditEvent"], g["Grade"], g["Assessment"], g["AssessmentLOWeight"]
    none = None
    # row 0, left to right
    path(s, [(U["r"], U["yc"]), (PM["l"], PM["yc"])], end=none)
    m("1", U["r"] + 0.03, U["yc"] - 0.17)
    ml("*", PM["l"] - 0.03, PM["yc"] - 0.17)
    path(s, [(P["l"], P["yc"]), (PM["r"], PM["yc"])], end=none)
    ml("1", P["l"] - 0.03, P["yc"] - 0.17)
    m("*", PM["r"] + 0.03, PM["yc"] - 0.17)
    path(s, [(P["r"], P["yc"]), (PS["l"], PS["yc"])], start="diamond", end=none)
    ml("*", PS["l"] - 0.03, PS["yc"] - 0.17)
    # column 3, top to bottom
    path(s, [(PS["xc"], PS["b"]), (PO["xc"], PO["t"])], start="diamond", end=none)
    m("*", PO["xc"] + 0.05, PO["t"] - 0.17)
    path(s, [(PO["xc"], PO["b"]), (LP["xc"], LP["t"])], end=none)
    m("1", PO["xc"] + 0.05, PO["b"] + 0.02)
    m("*", LP["xc"] + 0.05, LP["t"] - 0.17)
    path(s, [(LO["xc"], LO["t"]), (LP["xc"], LP["b"])], end=none)
    m("1", LO["xc"] + 0.05, LO["t"] - 0.17)
    m("*", LP["xc"] + 0.05, LP["b"] + 0.02)
    path(s, [(LO["xc"], LO["b"]), (AW["xc"], AW["t"])], end=none)
    m("1", LO["xc"] + 0.05, LO["b"] + 0.02)
    m("*", AW["xc"] + 0.05, AW["t"] - 0.17)
    # column 2: program, course, offering (a program's courses are PROTECTed, so no diamond)
    path(s, [(P["xc"], P["b"]), (C["xc"], C["t"])], end=none)
    m("1", P["xc"] + 0.05, P["b"] + 0.02)
    m("*", C["xc"] + 0.05, C["t"] - 0.17)
    path(s, [(C["xc"], C["b"]), (CO["xc"], CO["t"])], end=none)
    m("1", C["xc"] + 0.05, C["b"] + 0.02)
    m("*", CO["xc"] + 0.05, CO["t"] - 0.17)
    path(s, [(T["r"], T["yc"]), (CO["l"], CO["yc"])], end=none)
    m("1", T["r"] + 0.03, T["yc"] - 0.17)
    ml("*", CO["l"] - 0.03, CO["yc"] - 0.17)
    # offering owns enrollments, learning outcomes and assessments
    xe = CO["l"] + 0.3
    path(s, [(xe, CO["b"]), (xe, E["yc"]), (E["r"], E["yc"])], start="diamond", end=none)
    m("*", E["r"] + 0.03, E["yc"] - 0.17)
    xs = (CO["r"] + LO["l"]) / 2
    yo = CO["t"] + 0.6
    path(s, [(CO["r"], yo), (xs, yo), (xs, LO["yc"]), (LO["l"], LO["yc"])], start="diamond", end=none)
    ml("*", LO["l"] - 0.03, LO["yc"] - 0.17)
    xa = CO["l"] + 1.1
    path(s, [(xa, CO["b"]), (xa, AS["t"])], start="diamond", end=none)
    m("*", xa + 0.05, AS["t"] - 0.17)
    # bottom row
    path(s, [(AS["r"], AS["yc"]), (AW["l"], AW["yc"])], end=none)
    m("1", AS["r"] + 0.03, AS["yc"] - 0.17)
    ml("*", AW["l"] - 0.03, AW["yc"] - 0.17)
    path(s, [(AS["l"], AS["yc"]), (G["r"], G["yc"])], end=none)
    ml("1", AS["l"] - 0.03, AS["yc"] - 0.17)
    m("*", G["r"] + 0.03, G["yc"] - 0.17)
    path(s, [(E["xc"], E["b"]), (G["xc"], G["t"])], end=none)
    m("1", E["xc"] + 0.05, E["b"] + 0.02)
    m("*", G["xc"] + 0.05, G["t"] - 0.17)
    # the User's three links, leaving its bottom edge at three different points
    xa_ = U["l"] + 0.14
    path(s, [(xa_, U["b"]), (xa_, A["t"])], end=none)
    m("0..1", xa_ + 0.05, U["b"] + 0.02)
    m("*", xa_ + 0.05, A["t"] - 0.17)
    tag(s, "actor", xa_ + 0.06, A["t"] - 0.55, 0.5)
    xs_ = U["l"] + 0.52
    path(s, [(xs_, U["b"]), (xs_, E["yc"]), (E["l"], E["yc"])], end=none)
    ml("*", E["l"] - 0.03, E["yc"] - 0.17)
    tag(s, "student", xs_ + 0.06, 3.0, 0.6)
    xi = U["l"] + 1.12
    yav = (C["b"] + T["t"]) / 2
    path(s, [(xi, U["b"]), (xi, yav), (CO["l"] + 0.15, yav), (CO["l"] + 0.15, CO["t"])], end=none)
    m("*", xi + 0.05, U["b"] + 0.02)
    m("*", CO["l"] + 0.2, CO["t"] - 0.17)
    tag(s, "instructors", 1.95, yav - 0.18, 0.9)

    # ---- lower part
    seg(s, 0.04, 6.1, 6.68, 6.1, color=RULE, weight=0.75, check=False)
    tag(s, "Added since November", 0.04, 6.17, 2.5)
    k = Grid(cx, cw, [6.45, 7.51, 8.57], [0.7, 0.7, 0.7])
    lower = {
        "AssistantMessage": (1, 0, ["question, answer", "model, tokens, cost_usd"]),
        "ReminderPreference": (2, 0, ["enabled"]),
        "CompletionDeadline": (3, 0, ["due_on, set_by", "require_all_published"]),
        "OfferingAssistant": (0, 1, ["added_by", "created_at"]),
        "ReminderLog": (2, 1, ["sent_on", "items"]),
        "TranscriptIssue": (1, 2, ["code, payload", "issued_at"]),
    }
    for name, (c, r, attrs) in lower.items():
        class_box(s, *k.put(name, c, r), name, attrs)
    for name, c, r in (("CourseOffering", 0, 0), ("User", 1, 1), ("Term", 3, 1)):
        x, y, w, h = k.put(name + "*", c, r)
        class_box(s, x, y, w, h, name, [], ref=True)
    u, t_, co = k["User*"], k["Term*"], k["CourseOffering*"]
    ti, rp, cd = k["TranscriptIssue"], k["ReminderPreference"], k["CompletionDeadline"]
    oa, rl, am = k["OfferingAssistant"], k["ReminderLog"], k["AssistantMessage"]
    # offering side: assistants (owned by the offering) and assistant messages
    path(s, [(co["xc"], co["b"]), (oa["xc"], oa["t"])], start="diamond", end=none)
    m("*", oa["xc"] + 0.05, oa["t"] - 0.17)
    path(s, [(co["r"], co["yc"]), (am["l"], am["yc"])], end=none)
    m("0..1", co["r"] + 0.03, co["yc"] - 0.17)
    ml("*", am["l"] - 0.03, am["yc"] + 0.02)
    path(s, [(oa["r"], oa["yc"]), (u["l"], u["yc"])], end=none)
    m("*", oa["r"] + 0.03, oa["yc"] - 0.17)
    ml("1", u["l"] - 0.03, u["yc"] - 0.17)
    path(s, [(u["xc"], u["t"]), (am["xc"], am["b"])], end=none)
    m("1", u["xc"] + 0.05, u["t"] - 0.17)
    m("*", am["xc"] + 0.05, am["b"] + 0.02)
    # user side: transcripts, reminder preference, reminder log
    path(s, [(u["xc"], u["b"]), (ti["xc"], ti["t"])], end=none)
    m("1", u["xc"] + 0.05, u["b"] + 0.02)
    m("*", ti["xc"] + 0.05, ti["t"] - 0.17)
    tag(s, "student", u["xc"] - 0.62, u["b"] + 0.1, 0.55, align=PP_ALIGN.RIGHT)
    xg = (u["r"] + rp["l"]) / 2
    yu = u["t"] + 0.14
    path(s, [(u["r"], yu), (xg, yu), (xg, rp["yc"]), (rp["l"], rp["yc"])], end=none)
    m("1", u["r"] + 0.03, yu + 0.02)
    ml("0..1", rp["l"] - 0.03, rp["yc"] - 0.17)
    path(s, [(u["r"], u["yc"] + 0.1), (rl["l"], rl["yc"] + 0.1)], end=none)
    m("1", u["r"] + 0.03, u["yc"] + 0.12)
    ml("*", rl["l"] - 0.03, rl["yc"] + 0.12)
    path(s, [(rl["r"], rl["yc"] + 0.1), (t_["l"], t_["yc"] + 0.1)], end=none)
    m("*", rl["r"] + 0.03, rl["yc"] + 0.12)
    ml("1", t_["l"] - 0.03, t_["yc"] + 0.12)
    path(s, [(t_["xc"], t_["t"]), (cd["xc"], cd["b"])], end=none)
    m("1", t_["xc"] + 0.05, t_["t"] - 0.17)
    m("0..1", cd["xc"] + 0.05, cd["b"] + 0.02)
    text(
        s,
        "Not drawn: Assessment.published_by and Grade.updated_by\n(who made a change), AuditEvent.offering,\n"
        "CourseOffering.cloned_from, the job tables ExportJob and\nIngestionJob, and the score snapshots (see the data model).",
        cx[2],
        8.6,
        6.68 - cx[2],
        0.62,
        size=7,
        color=MUTED,
        line_spacing=1.1,
    )
    save(prs, "classes")


# ------------------------------------------------------------------ data model (ER)
def crow(s, x, y, dx, dy, pid):
    """Crow's foot ('many') where a line meets a box at (x, y); (dx, dy) points into the box."""
    px, py = -dy, dx  # perpendicular
    bx, by = x - dx * 0.13, y - dy * 0.13
    for k in (-1, 1):
        seg(s, bx, by, x + px * 0.07 * k, y + py * 0.07 * k, color=LINE, weight=1.0, pid=pid)


def bar(s, x, y, dx, dy, pid):
    """Single bar ('one') a little way out from where a line leaves a box; (dx, dy) points out of it."""
    px, py = -dy, dx
    cx_, cy_ = x + dx * 0.09, y + dy * 0.09
    seg(s, cx_ - px * 0.065, cy_ - py * 0.065, cx_ + px * 0.065, cy_ + py * 0.065, color=LINE, weight=1.0, pid=pid)


def rel(s, pts):
    """A one-to-many relation from the parent (first point) to the child (last point)."""
    pid = path(s, pts, end=None)
    (x0, y0), (x1, y1) = pts[0], pts[1]
    d = ((x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0))
    bar(s, x0, y0, *d, pid)
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    d = ((xb > xa) - (xb < xa), (yb > ya) - (yb < ya))
    crow(s, xb, yb, *d, pid)


def er():
    # Tables of the scoring chain with keys and the columns the engine reads. Same grid as the
    # class diagram; the snapshot tables sit apart in the bottom-left corner.
    cx = [0.1, 1.84, 3.58, 5.32]
    cw = 1.42
    rh = [0.92, 0.78, 0.92, 1.06, 1.06]
    ry = [0.05]
    for i in range(4):
        ry.append(ry[-1] + rh[i] + (0.62 if i == 2 else 0.42))
    prs, s = canvas(6.84, ry[-1] + rh[-1] + 0.1)
    g = Grid(cx, cw, ry, rh)
    tables = {
        "User": (0, 0, [("id", "PK"), ("email", "UQ"), ("student_number", "UQ")]),
        "ProgramMembership": (1, 0, [("id", "PK"), ("user_id", "FK"), ("program_id", "FK"), ("role", "")]),
        "Program": (2, 0, [("id", "PK"), ("code", "UQ"), ("attainment_threshold", "")]),
        "ProgramOutcomeSet": (3, 0, [("id", "PK"), ("program_id", "FK"), ("is_active", "")]),
        "Instructors (join)": (1, 1, [("id", "PK"), ("courseoffering_id", "FK"), ("user_id", "FK")]),
        "Course": (2, 1, [("id", "PK"), ("program_id", "FK"), ("code", "")]),
        "ProgramOutcome": (3, 1, [("id", "PK"), ("po_set_id", "FK"), ("number", "")]),
        "Term": (1, 2, [("id", "PK"), ("code", "UQ"), ("status", "")]),
        "CourseOffering": (2, 2, [("id", "PK"), ("course_id", "FK"), ("term_id", "FK"), ("section", "")]),
        "LOPOWeight": (3, 2, [("id", "PK"), ("learning_outcome_id", "FK"), ("program_outcome_id", "FK"), ("weight", "")]),
        "Enrollment": (1, 3, [("id", "PK"), ("offering_id", "FK"), ("student_id", "FK"), ("status", "")]),
        "LearningOutcome": (3, 3, [("id", "PK"), ("offering_id", "FK"), ("number", "")]),
        "Grade": (1, 4, [("id", "PK"), ("assessment_id", "FK"), ("enrollment_id", "FK"), ("score", ""), ("published_score", "")]),
        "Assessment": (2, 4, [("id", "PK"), ("offering_id", "FK"), ("max_score", ""), ("published_at", "")]),
        "AssessmentLOWeight": (3, 4, [("id", "PK"), ("assessment_id", "FK"), ("learning_outcome_id", "FK"), ("weight", "")]),
        "StudentLOScore": (
            0,
            3,
            [("id", "PK"), ("enrollment_id", "FK"), ("learning_outcome_id", "FK"), ("score", ""), ("coverage", "")],
        ),
        "StudentPOScore": (
            0,
            4,
            [("id", "PK"), ("student_id", "FK"), ("program_outcome_id", "FK"), ("term_id", "FK"), ("scope, score", "")],
        ),
    }
    for name, (c, r, cols) in tables.items():
        class_box(s, *g.put(name, c, r), name, [n for n, _ in cols], keys=[k for _, k in cols])
    U, PM, P, PS = g["User"], g["ProgramMembership"], g["Program"], g["ProgramOutcomeSet"]
    J, C, PO, T, CO = g["Instructors (join)"], g["Course"], g["ProgramOutcome"], g["Term"], g["CourseOffering"]
    LP, E, LO = g["LOPOWeight"], g["Enrollment"], g["LearningOutcome"]
    G, AS, AW = g["Grade"], g["Assessment"], g["AssessmentLOWeight"]
    SL = g["StudentLOScore"]
    rel(s, [(U["r"], U["yc"]), (PM["l"], PM["yc"])])
    rel(s, [(P["l"], P["yc"]), (PM["r"], PM["yc"])])
    rel(s, [(P["r"], P["yc"]), (PS["l"], PS["yc"])])
    rel(s, [(PS["xc"], PS["b"]), (PO["xc"], PO["t"])])
    rel(s, [(PO["xc"], PO["b"]), (LP["xc"], LP["t"])])
    rel(s, [(LO["xc"], LO["t"]), (LP["xc"], LP["b"])])
    rel(s, [(LO["xc"], LO["b"]), (AW["xc"], AW["t"])])
    rel(s, [(P["xc"], P["b"]), (C["xc"], C["t"])])
    rel(s, [(C["xc"], C["b"]), (CO["xc"], CO["t"])])
    rel(s, [(T["r"], T["yc"]), (CO["l"], CO["yc"])])
    xe = CO["l"] + 0.3
    rel(s, [(xe, CO["b"]), (xe, E["yc"]), (E["r"], E["yc"])])
    xs = (CO["r"] + LO["l"]) / 2
    yo = CO["t"] + 0.62
    rel(s, [(CO["r"], yo), (xs, yo), (xs, LO["yc"]), (LO["l"], LO["yc"])])
    xa = CO["l"] + 1.1
    rel(s, [(xa, CO["b"]), (xa, AS["t"])])
    rel(s, [(AS["r"], AS["yc"]), (AW["l"], AW["yc"])])
    rel(s, [(AS["l"], AS["yc"]), (G["r"], G["yc"])])
    rel(s, [(E["xc"], E["b"]), (G["xc"], G["t"])])
    # User to Enrollment runs down the free left column and enters Enrollment from above
    xs_ = U["l"] + 0.3
    ys = T["b"] + 0.14
    rel(s, [(xs_, U["b"]), (xs_, ys), (E["l"] + 0.3, ys), (E["l"] + 0.3, E["t"])])
    # instructors: CourseOffering x User through the join table
    xj = U["l"] + 1.1
    rel(s, [(xj, U["b"]), (xj, J["yc"]), (J["l"], J["yc"])])
    yj = (J["b"] + CO["t"]) / 2
    rel(s, [(CO["l"] + 0.3, CO["t"]), (CO["l"] + 0.3, yj), (J["r"] - 0.3, yj), (J["r"] - 0.3, J["b"])])
    # the snapshot tables, apart
    fy = SL["t"] - 0.3
    rect(s, 0.03, fy, cw + 0.14, ry[4] + rh[4] + 0.06 - fy, None, RULE, radius=0.03)
    tag(s, "Score snapshots", 0.15, fy + 0.07, 1.3)
    # legend and notes in the free cell above the snapshots
    lx, ly = 0.6, ry[2] - 0.1
    for i, (label, kind) in enumerate((("one", bar), ("many", crow))):
        y = ly + i * 0.22
        pid = new_pid()
        seg(s, lx, y, lx + 0.32, y, color=LINE, weight=1.0, pid=pid)
        if kind is bar:
            bar(s, lx + 0.32, y, -1, 0, pid)
        else:
            crow(s, lx + 0.32, y, 1, 0, pid)
        text(s, label, lx + 0.42, y - 0.08, 0.5, 0.16, size=7.5, color=BODY)
    text(
        s,
        "Snapshot keys point to\nEnrollment, User, Term,\nLearningOutcome and\nProgramOutcome\n(lines not drawn).",
        lx,
        ly + 0.5,
        1.15,
        0.6,
        size=6.5,
        color=MUTED,
        line_spacing=1.05,
    )
    save(prs, "er")


for fig in (chain, velocity, architecture, classes, er, branching):
    if not ONLY or fig.__name__ in ONLY:
        fig()
