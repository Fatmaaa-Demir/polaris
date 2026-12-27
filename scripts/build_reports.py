"""Build print-ready PDFs of the POlaris course reports.

    uv run python scripts/build_reports.py [cse311|cse321|all]

Pipeline: report.md -> expand `<!-- include: path -->` lines into fenced code blocks
-> pandoc (GitHub-flavoured Markdown) -> HTML fragment -> post-processing (captions,
image checks and sizing, code line wrapping) -> WeasyPrint with docs/reports/print.css.

Writes build/reports/POlaris-CSE311-report.pdf and build/reports/POlaris-CSE321-report.pdf,
prints the page count of each, and exits non-zero on a missing include, a missing image,
a pandoc failure or any WeasyPrint error.
"""

from __future__ import annotations

import argparse
import html
import logging
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

REPO = Path(__file__).resolve().parent.parent
CSS_PATH = REPO / "docs" / "reports" / "print.css"
OUT_DIR = REPO / "build" / "reports"

REPORTS = {
    "cse311": (REPO / "docs/reports/cse311/report.md", "POlaris-CSE311-report.pdf", "CSE 311"),
    "cse321": (REPO / "docs/reports/cse321/report.md", "POlaris-CSE321-report.pdf", "CSE 321"),
}
# The same header block and section kicker as the mid-semester report (docs/checkpoint/build_report.py).
HEADS = {
    "cse311": ("Final report, CSE 311 Software, December 2026", "01", "CSE 311 Software"),
    "cse321": ("Final report, CSE 321 Data Systems, December 2026", "02", "CSE 321 Data Systems"),
}
TEAM = "Onur Mohamed Haniffa, Fatmanur Demir, Zeynep Uygun"
REPO_URL = "https://github.com/OnurHaniffa/polaris"
LIVE_URL = "web-production-153e9.up.railway.app"


def header_html(name: str) -> str:
    subtitle, number, label = HEADS[name]
    return (
        '<header class="doc-head">\n'
        '<p class="doc-title">POlaris</p>\n'
        f'<p class="doc-sub">{html.escape(subtitle)}</p>\n'
        '<div class="doc-rule"></div>\n'
        f'<p class="doc-meta"><b>Team POlaris:</b>&#8194;{html.escape(TEAM)}</p>\n'
        f'<p class="doc-meta last"><b>GitHub:</b>&#8194;{REPO_URL}&#8195;&#8195;<b>Live demo:</b>&#8194;{LIVE_URL}</p>\n'
        "</header>\n"
        f'<p class="kicker"><span class="num">{number}</span>{html.escape(label)}</p>\n'
    )


def midterm_structure(markdown: str) -> str:
    """Drop the report's own title lines (the header block replaces them) and number the
    sections the way the mid-semester report did: "Section 1. ..."."""
    start = re.search(r"^## ", markdown, flags=re.M)
    if start:
        markdown = markdown[start.start() :]
    return re.sub(r"^## (\d+)\. ", r"## Section \1. ", markdown, flags=re.M)


# GitHub-flavoured Markdown (pipe tables, autolinks) plus pandoc's figure detection for
# an image alone in its paragraph. YAML front matter is off so a stray `---` can't break it.
PANDOC_FROM = "gfm+implicit_figures-yaml_metadata_block"

# Page geometry. Keep in sync with the @page margins in print.css.
TEXT_WIDTH_MM = 210 - 2 * 20  # must match the left/right @page margins in print.css
MAX_FIGURE_HEIGHT_MM = 205  # tall diagrams (class, ER) may take most of a page so their text stays legible
SMALL_IMAGE_PX = 600  # narrower than this: print at natural size (96 px/in), don't blow up
PX_TO_MM = 25.4 / 96
DENSE_PX_PER_MM = 20  # ~500 dpi on paper: fine text in the image is likely unreadable
KEEP_TOGETHER_LINES = 20  # code blocks up to this many lines are not split across pages
WRAP_INDENT_CH = 4  # continuation lines of a wrapped code line sit 4 columns further in
CODE_COLUMNS = 80  # a little under the ~86 Menlo 9 pt columns of a full-width code box

INCLUDE_LANGS = {
    ".yml": "yaml",
    ".yaml": "yaml",
    ".sql": "sql",
    ".py": "python",
    ".sh": "bash",
    ".toml": "toml",
    ".json": "json",
    ".html": "html",
    ".css": "css",
    ".js": "javascript",
    ".ini": "ini",
    ".cfg": "ini",
    ".md": "markdown",
}

INCLUDE_RE = re.compile(r"^(?P<indent>[ \t]*)<!--\s*include:\s*(?P<path>\S.*?)\s*-->[ \t]*$")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
IMG_RE = re.compile(r"<img\b[^>]*>")
SRC_RE = re.compile(r"""\bsrc=(["'])(.*?)\1""")
LINE_ANCHOR_RE = re.compile(r'<a href="#cb\d+-\d+" aria-hidden="true" tabindex="-1"></a>')
SAME_PARA_CAPTION_RE = re.compile(r"<p>(<img\b[^>]*>)\s*(?:<br\s*/?>)?\s*(<em>(?:(?!</em>).)*</em>)\s*</p>", re.S)
FIGURE_THEN_PARA_RE = re.compile(
    r"<figure>\s*(<img\b[^>]*>)\s*(?:<figcaption[^>]*>.*?</figcaption>)?\s*</figure>"
    r"\s*<p>((?:(?!</p>).)*)</p>",
    re.S,
)
# A paragraph right after a figure is its caption when it is a single italic run
# ("*Velocity per sprint*") or starts like a caption ("**Figure 2.1.** ...").
CAPTION_PARA_RE = re.compile(r"<em>(?:(?!</em>).)*</em>|(?:<(?:strong|em)>\s*)?(?:Figure|Fig\.)\s*\d.*", re.S)
FIGURE_RE = re.compile(r"<figure>(.*?)</figure>", re.S)
PRE_RE = re.compile(r"<pre([^>]*)><code([^>]*)>(.*?)</code></pre>", re.S)
TAG_RE = re.compile(r"<[^>]+>")
TAG_SPLIT_RE = re.compile(r"(<[^>]+>)")
# Runs like `--cov-report=xml` or `./.github/workflows/ci.yml`: the line breaker may
# split them after a hyphen or slash, which reads as two tokens on paper.
BREAKABLE_TOKEN_RE = re.compile(r"[^\s<>]*[-/][^\s<>]*")
URL_LINK_RE = re.compile(r'<a (href="[^"]*")>(?=https?://|www\.)')


class BuildError(Exception):
    pass


def warn(message: str) -> None:
    print(f"  warning: {message}", file=sys.stderr)


def shown(path: Path) -> str:
    """Path relative to the repository when it is inside it, else absolute."""
    return str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path)


# --- Markdown stage -------------------------------------------------------------------


def expand_includes(markdown: str, report_path: Path) -> str:
    """Replace each `<!-- include: path -->` line with a fenced block of that file."""
    out: list[str] = []
    errors: list[str] = []
    fence: str | None = None
    for lineno, line in enumerate(markdown.splitlines(), start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            out.append(line)
            continue
        match = None if fence else INCLUDE_RE.match(line)
        if not match:
            out.append(line)
            continue
        rel = match.group("path")
        target = REPO / rel
        if not target.is_file():
            errors.append(f"{shown(report_path)}:{lineno}: include not found: {rel}")
            continue
        text = target.read_text(encoding="utf-8").rstrip("\n")
        lang = INCLUDE_LANGS.get(target.suffix.lower(), "")
        longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
        ticks = "`" * max(3, longest + 1)
        indent = match.group("indent")
        block = ["", f"{ticks}{lang}", *text.split("\n"), ticks, ""]
        out.extend(f"{indent}{b}" if b else "" for b in block)
    if errors:
        raise BuildError("\n".join(errors))
    return "\n".join(out) + "\n"


def run_pandoc(markdown: str) -> str:
    pandoc = shutil.which("pandoc") or "/opt/homebrew/bin/pandoc"
    try:
        result = subprocess.run(  # noqa: S603 - fixed argv, no shell
            [pandoc, "--from", PANDOC_FROM, "--to", "html5", "--wrap=none"],
            input=markdown,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError as exc:
        raise BuildError("pandoc not found; install it (brew install pandoc)") from exc
    if result.stderr.strip():
        for line in result.stderr.strip().splitlines():
            warn(f"pandoc: {line}")
    if result.returncode != 0:
        raise BuildError(f"pandoc failed with exit code {result.returncode}")
    return result.stdout


# --- HTML stage -----------------------------------------------------------------------


def image_size(path: Path) -> tuple[float, float] | None:
    """Pixel size of a raster image, or the viewBox/width/height of an SVG."""
    if path.suffix.lower() == ".svg":
        try:
            root = ET.parse(path).getroot()  # noqa: S314 - the team's own figures
        except ET.ParseError:
            return None
        view_box = root.get("viewBox", "").replace(",", " ").split()
        if len(view_box) == 4:
            return float(view_box[2]), float(view_box[3])
        sizes = [re.match(r"[\d.]+", root.get(key, "")) for key in ("width", "height")]
        return (float(sizes[0][0]), float(sizes[1][0])) if all(sizes) else None
    from PIL import Image  # Pillow ships with WeasyPrint

    try:
        with Image.open(path) as image:
            return image.size
    except (OSError, ValueError):  # not an image Pillow can read
        return None


def figure_width_mm(width_px: float, height_px: float, vector: bool) -> float:
    """Full text width, unless the image is tiny or would be taller than the cap."""
    full_width = vector or width_px >= SMALL_IMAGE_PX
    width_mm = TEXT_WIDTH_MM if full_width else min(TEXT_WIDTH_MM, width_px * PX_TO_MM)
    if width_mm * height_px / width_px > MAX_FIGURE_HEIGHT_MM:
        width_mm = MAX_FIGURE_HEIGHT_MM * width_px / height_px
    return width_mm


def merge_captions(body: str) -> str:
    """Use a following italic line (or "Figure N." paragraph) as the figure caption."""
    body = SAME_PARA_CAPTION_RE.sub(r"<figure>\n\1\n<figcaption>\2</figcaption>\n</figure>", body)

    def take_paragraph(match: re.Match[str]) -> str:
        img, para = match.group(1), match.group(2).strip()
        if not CAPTION_PARA_RE.fullmatch(para):
            return match.group(0)
        return f"<figure>\n{img}\n<figcaption>{para}</figcaption>\n</figure>"

    body = FIGURE_THEN_PARA_RE.sub(take_paragraph, body)
    return re.sub(r"<figcaption[^>]*>\s*</figcaption>\s*", "", body)


def check_images(body: str, report_dir: Path) -> tuple[str, dict[str, tuple[Path, tuple]]]:
    """Resolve every <img> src from the report folder; fail if any file is missing."""
    errors: list[str] = []
    found: dict[str, tuple[Path, tuple]] = {}

    def resolve(match: re.Match[str]) -> str:
        tag = match.group(0)
        src_match = SRC_RE.search(tag)
        if not src_match:
            errors.append(f"<img> without src: {tag}")
            return tag
        src = html.unescape(src_match.group(2))
        parts = urlsplit(src)
        if parts.scheme == "data":
            return tag
        if parts.scheme or parts.netloc:
            errors.append(f"remote image not allowed (print builds are offline): {src}")
            return tag
        path = (report_dir / unquote(parts.path)).resolve()
        if not path.is_file():
            errors.append(f"image not found: {src} (looked for {path})")
            return tag
        size = image_size(path)
        if not size or not all(size):
            errors.append(f"cannot read image size: {src}")
            return tag
        uri = path.as_uri()
        found[uri] = (path, size)
        return tag.replace(src_match.group(0), f'src="{html.escape(uri)}"')

    body = IMG_RE.sub(resolve, body)
    if errors:
        raise BuildError("\n".join(errors))
    return body, found


def size_figures(body: str, images: dict[str, tuple[Path, tuple]]) -> str:
    def size_one(match: re.Match[str]) -> str:
        inner = match.group(1)
        img = IMG_RE.search(inner)
        src = SRC_RE.search(img.group(0)) if img else None
        entry = images.get(html.unescape(src.group(2))) if src else None
        if not entry:
            return match.group(0)
        path, (w, h) = entry
        vector = path.suffix.lower() == ".svg"
        width_mm = figure_width_mm(w, h, vector)
        if not vector and w / width_mm > DENSE_PX_PER_MM:
            warn(
                f"{shown(path)}: {int(w)} px printed {width_mm:.0f} mm wide "
                f"(~{w / width_mm * 25.4:.0f} dpi); small text in it may be unreadable on paper"
            )
        pct = 100 * width_mm / TEXT_WIDTH_MM
        sized = img.group(0).replace("<img ", f'<img style="width: {pct:.1f}%" ', 1)
        return f"<figure>{inner.replace(img.group(0), sized, 1)}</figure>"

    return FIGURE_RE.sub(size_one, body)


def keep_tokens_whole(line: str, indent: int) -> str:
    """Wrap hyphen/slash tokens in no-wrap spans so code lines break at spaces."""

    def wrap(match: re.Match[str]) -> str:
        token = match.group(0)
        if indent + len(html.unescape(token)) > CODE_COLUMNS:
            return token  # too long to keep whole; let it break where it must
        return f'<span class="nw">{token}</span>'

    parts = TAG_SPLIT_RE.split(line)
    parts[::2] = [BREAKABLE_TOKEN_RE.sub(wrap, text) for text in parts[::2]]
    return "".join(parts)


def format_code_blocks(body: str) -> str:
    """Give each code line a hanging indent, and keep short blocks on one page."""

    def one_block(match: re.Match[str]) -> str:
        pre_attrs, code_attrs, content = match.groups()
        lines = content.split("\n")
        wrapped = []
        for line in lines:
            text = html.unescape(TAG_RE.sub("", line)).expandtabs(4)
            indent = len(text) - len(text.lstrip(" ")) + WRAP_INDENT_CH
            inner = keep_tokens_whole(line, indent) if text.strip() else line + "&#8203;"
            wrapped.append(f'<span class="ln" style="padding-left: {indent}ch; text-indent: -{indent}ch">{inner}</span>')
        if len(lines) <= KEEP_TOGETHER_LINES:
            if 'class="' in pre_attrs:
                pre_attrs = pre_attrs.replace('class="', 'class="keep ', 1)
            else:
                pre_attrs += ' class="keep"'
        return f"<pre{pre_attrs}><code{code_attrs}>" + "\n".join(wrapped) + "</code></pre>"

    return PRE_RE.sub(one_block, body)


def to_html(markdown_html: str, report_dir: Path, title: str, head: str = "") -> str:
    body = LINE_ANCHOR_RE.sub("", markdown_html)
    body = re.sub(r"<colgroup>.*?</colgroup>\s*", "", body, flags=re.S)
    body = URL_LINK_RE.sub(r'<a class="url" \1>', body)
    body = merge_captions(body)
    body, images = check_images(body, report_dir)
    body = size_figures(body, images)
    body = format_code_blocks(body)
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"<title>{html.escape(title)}</title>\n</head>\n<body>\n{head}{body}</body>\n</html>\n"
    )


# --- PDF stage ------------------------------------------------------------------------


class _Collector(logging.Handler):
    def __init__(self) -> None:
        super().__init__(level=logging.WARNING)
        self.errors: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        message = record.getMessage()
        if record.levelno >= logging.ERROR:
            self.errors.append(message)
        else:
            warn(f"weasyprint: {message}")


def render_pdf(document: str, report_dir: Path, out_path: Path) -> int:
    from weasyprint import CSS, HTML

    logger = logging.getLogger("weasyprint")
    collector = _Collector()
    logger.addHandler(collector)
    logger.setLevel(logging.WARNING)
    previous_propagate, logger.propagate = logger.propagate, False
    try:
        rendered = HTML(string=document, base_url=f"{report_dir}/").render(stylesheets=[CSS(filename=str(CSS_PATH))])
        if collector.errors:
            raise BuildError("WeasyPrint: " + "\n".join(collector.errors))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        rendered.write_pdf(out_path)
        if collector.errors:
            raise BuildError("WeasyPrint: " + "\n".join(collector.errors))
        return len(rendered.pages)
    finally:
        logger.removeHandler(collector)
        logger.propagate = previous_propagate


def check_fonts() -> None:
    fc_list = shutil.which("fc-list")
    if not fc_list:
        return
    found = subprocess.run([fc_list, "Avenir Next", "family"], capture_output=True, text=True)  # noqa: S603
    if not found.stdout.strip():
        warn("Avenir Next is not installed; text falls back to Helvetica/Arial")


def build(name: str) -> None:
    report_path, pdf_name, course = REPORTS[name]
    out_path = OUT_DIR / pdf_name
    out_path.unlink(missing_ok=True)  # never leave a stale PDF behind a failed build
    if not report_path.is_file():
        raise BuildError(f"report not found: {shown(report_path)}")
    markdown = midterm_structure(expand_includes(report_path.read_text(encoding="utf-8"), report_path))
    document = to_html(run_pandoc(markdown), report_path.parent, f"POlaris {course} report", header_html(name))
    pages = render_pdf(document, report_path.parent, out_path)
    print(f"{name}: {pages} pages -> {shown(out_path)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("report", nargs="?", default="all", choices=[*REPORTS, "all"])
    args = parser.parse_args(argv)
    check_fonts()
    failed = False
    for name in REPORTS if args.report == "all" else [args.report]:
        try:
            build(name)
        except BuildError as exc:
            failed = True
            print(f"{name}: FAILED\n{exc}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
