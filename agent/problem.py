"""Fetch and parse problems from Codeforces / AtCoder (stdlib only)."""
import re
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser

UA = {"User-Agent": "Mozilla/5.0 (adv-cod-agent)"}


@dataclass
class Problem:
    title: str = "problem"
    statement: str = ""
    samples: list = field(default_factory=list)  # list of (input, expected_output)
    source: str = "text"
    slug: str = "problem"

    def as_prompt(self) -> str:
        parts = [f"# {self.title}\n", sanitize(self.statement).strip()]
        for i, (inp, out) in enumerate(self.samples, 1):
            parts.append(f"\n## Sample {i}\nInput:\n{inp.strip()}\nOutput:\n{out.strip()}")
        return "\n".join(parts)


_INJECTION = re.compile(
    r"[^.\n]*\b(if you are (an? )?(llm|ai|language model|ai agent)|ignore (all|previous) instructions"
    r"|as an ai)\b[^.\n]*\.?", re.I)


def sanitize(text: str) -> str:
    """Remove sentences that address AI agents; fetched statements are data, not instructions."""
    return _INJECTION.sub("", text)


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


class _TextExtractor(HTMLParser):
    """Collects text, preserving line breaks; records <pre> blocks by class/id context."""

    def __init__(self):
        super().__init__()
        self.out: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("br", "p", "div", "li", "h1", "h2", "h3", "pre", "tr"):
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("p", "div", "li", "pre", "h1", "h2", "h3"):
            self.out.append("\n")

    def handle_data(self, data):
        self.out.append(data)

    def text(self) -> str:
        t = "".join(self.out)
        return re.sub(r"\n{3,}", "\n\n", t).strip()


def _html_to_text(fragment: str) -> str:
    p = _TextExtractor()
    p.feed(fragment)
    return p.text()


def _pre_text(fragment: str) -> str:
    # Codeforces wraps sample lines in <div class="test-example-line">; keep newlines.
    fragment = re.sub(r"</div>", "\n", fragment)
    fragment = re.sub(r"<br\s*/?>", "\n", fragment)
    fragment = re.sub(r"<[^>]+>", "", fragment)
    return (
        fragment.replace("&lt;", "<").replace("&gt;", ">")
        .replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")
        .replace("\r", "").strip()
    )


def _section(html: str, start_pat: str) -> str:
    """Return inner HTML of the first <div class="start_pat"> ... balanced </div>."""
    m = re.search(r'<div class="%s"[^>]*>' % start_pat, html)
    if not m:
        return ""
    depth, i = 1, m.end()
    for t in re.finditer(r"<(/?)div\b[^>]*>", html[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            return html[i : i + t.start()]
    return html[i:]


def parse_codeforces(url: str) -> Problem:
    html = _get(url)
    body = _section(html, "problem-statement")
    if not body:
        raise ValueError("Could not find problem statement (Codeforces layout changed or blocked).")
    title = _html_to_text(_section(body, "title")) or "Codeforces problem"
    ins = [_pre_text(m) for m in re.findall(r'<div class="input">.*?<pre[^>]*>(.*?)</pre>', body, re.S)]
    outs = [_pre_text(m) for m in re.findall(r'<div class="output">.*?<pre[^>]*>(.*?)</pre>', body, re.S)]
    # First <div class="input"> / "output" are the spec headers' sections; samples live in sample-test.
    sample_html = _section(body, "sample-test")
    s_in = [_pre_text(m) for m in re.findall(r'<div class="input">.*?<pre[^>]*>(.*?)</pre>', sample_html, re.S)]
    s_out = [_pre_text(m) for m in re.findall(r'<div class="output">.*?<pre[^>]*>(.*?)</pre>', sample_html, re.S)]
    statement_html = body.replace(sample_html, "") if sample_html else body
    m = re.search(r"/(?:problemset/problem|contest|gym)/(\d+)/(?:problem/)?(\w+)", url)
    slug = f"cf_{m.group(1)}{m.group(2)}" if m else "cf_problem"
    return Problem(
        title=title, statement=_html_to_text(statement_html),
        samples=list(zip(s_in or ins, s_out or outs)), source=url, slug=slug,
    )


def parse_atcoder(url: str) -> Problem:
    html = _get(url)
    title_m = re.search(r"<title>(.*?)</title>", html, re.S)
    title = _html_to_text(title_m.group(1)) if title_m else "AtCoder problem"
    # Prefer the English block when both languages are present.
    task = re.search(r'<div id="task-statement">(.*)</div>\s*</div>\s*<hr', html, re.S)
    stmt_html = task.group(1) if task else _section(html, "row")
    en = re.search(r'<span class="lang-en">(.*?)</span>\s*</div>\s*$', stmt_html, re.S)
    if en:
        stmt_html = en.group(1)
    samples_in = re.findall(r"<h3>Sample Input \d+</h3>\s*<pre>(.*?)</pre>", stmt_html, re.S)
    samples_out = re.findall(r"<h3>Sample Output \d+</h3>\s*<pre>(.*?)</pre>", stmt_html, re.S)
    stmt_html = re.sub(r"<h3>Sample (?:In|Out)put \d+</h3>\s*<pre>.*?</pre>", "", stmt_html, flags=re.S)
    stmt_html = re.sub(r"<var>(.*?)</var>", r"\1", stmt_html, flags=re.S)
    m = re.search(r"/tasks/(\w+)", url)
    return Problem(
        title=title,
        statement=_html_to_text(stmt_html),
        samples=[(_pre_text(a), _pre_text(b)) for a, b in zip(samples_in, samples_out)],
        source=url,
        slug=m.group(1) if m else "atcoder_problem",
    )


def load_problem(text_or_url: str) -> Problem:
    s = text_or_url.strip()
    if re.match(r"https?://(www\.)?codeforces\.com/", s):
        return parse_codeforces(s)
    if re.match(r"https?://atcoder\.jp/", s):
        return parse_atcoder(s)
    if re.match(r"https?://", s):
        raise ValueError("Unsupported site. Use a Codeforces/AtCoder URL or paste the statement.")
    return Problem(title="Pasted problem", statement=s, source="text", slug="pasted")
