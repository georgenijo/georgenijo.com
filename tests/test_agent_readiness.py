"""Agent-readiness contract tests for georgenijo.com.

Static checks only: no network, no credentials. Verifies the raw-HTML
content, crawler allowlist, agent 404 recovery body, llms.txt/sitemap
consistency, and the acceptmarkdown.com negotiation artifacts.
"""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
METRICS = json.loads((ROOT / "data/site-metrics.json").read_text())

AGENT_UAS = [
    "GPTBot",
    "ChatGPT-User",
    "OAI-SearchBot",
    "ClaudeBot",
    "Claude-User",
    "Claude-SearchBot",
    "Google-Extended",
    "GoogleOther",
    "PerplexityBot",
    "Perplexity-User",
    "DeepSeekBot",
    "ora-agent",
    "Applebot",
    "Amazonbot",
    "CCBot",
    "meta-externalagent",
]


def visible_text(html):
    """Strip script/style blocks and tags, collapse whitespace."""
    body = re.sub(r"<(script|style)\b.*?</\1>", "", html, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", text).strip()


def test_homepage_has_static_nojs_content():
    html = (ROOT / "index.html").read_text()
    assert "<h1" in html, "homepage must have an H1 in raw HTML"
    main = re.search(r'<main\b[^>]*>(.*?)</main>', html, re.S)
    assert main, "homepage must have a main landmark"
    assert len(visible_text(main.group(1))) >= 3000
    # Core pitch copy, flagship projects, verified figures, and archive links survive without JS.
    for fragment in [f"{METRICS['github']['contributions']:,}",
                     f"{METRICS['github']['pullRequestsOpened']:,}",
                     "Murmur", "Home Vision", "Whoop Health Hub", "Volta",
                     "St. Basil's Boston", "Family Host", "Software Factory"]:
        assert fragment in visible_text(html), f"missing fragment {fragment!r}"
    table = re.search(r'<table class="metrics-table" id="velocity-table">(.*?)</table>', html, re.S)
    assert table, "missing static velocity-table"
    assert table.group(1).count("<tr>") == len(METRICS["github"]["monthlyContributions"]) + 1
    assert '<main id="main">' in html
    assert 'content="noindex"' not in html
    assert (ROOT / "factory.html").is_file(), "archived factory.html backup must exist"
    assert (ROOT / "dossier.html").is_file()


def test_metric_snapshots_match_static_and_interactive_content():
    html = (ROOT / "index.html").read_text()
    markdown = (ROOT / "index.md").read_text()
    burn = json.loads((ROOT / "burn.json").read_text())
    github = METRICS["github"]
    months = github["monthlyContributions"]
    assert sum(n for month, n in months if month.startswith("2026-")) == github["contributions"]
    assert github["rawContributions"] - github["automatedContributionsExcluded"] == github["contributions"]
    chart = json.loads(re.search(r"var MONTHS = (\[.*?\]);", html, re.S).group(1))
    assert chart == months, "interactive chart must use the published source counts"
    table = re.search(r'<table class="metrics-table" id="velocity-table">(.*?)</table>', html, re.S).group(1)
    for month, n in months:
        assert f"<td>{month}" in table and f"<td>{n:,}</td>" in table
        assert f"| {month} | {n:,}" in markdown
    fallback = json.loads(re.search(r"const INLINE_FALLBACK = (.*?);\n", (ROOT / "burn.html").read_text()).group(1))
    assert fallback == burn, "offline fallback must carry the same refreshed snapshot"
    assert json.loads((ROOT / "ssh-tui/burn.json").read_text()) == burn
    from datetime import date, timedelta
    dates = [date.fromisoformat(day["date"]) for day in burn["last30"]]
    assert len(dates) == 30
    assert all(b - a == timedelta(days=1) for a, b in zip(dates, dates[1:]))
    assert "Clean GitHub contributions" in html and "ClickHouse" in html
    # Archived factory.html preserves the previous landing page with canonical URL.
    factory_html = (ROOT / "factory.html").read_text()
    assert '<link rel="canonical" href="https://georgenijo.com/factory.html">' in factory_html
    assert 'href="/"' in factory_html


def test_robots_txt_allowlists_agent_user_agents():
    robots = (ROOT / "robots.txt").read_text()
    for ua in AGENT_UAS:
        block = re.search(
            rf"(?is)user-agent:\s*{re.escape(ua)}\s*\n((?:allow|disallow):.*\n?)+",
            robots,
        )
        assert block, f"robots.txt missing explicit block for {ua}"
        assert re.search(rf"(?i)^allow:\s*/\s*$", block.group(0), re.M), (
            f"{ua} must be allowed site-wide"
        )
    assert "Sitemap:" in robots


def test_llms_txt_format_and_links_resolve():
    llms = (ROOT / "llms.txt").read_text()
    lines = llms.splitlines()
    assert lines[0].startswith("# "), "llms.txt must start with an H1"
    assert any(line.startswith("> ") for line in lines), (
        "llms.txt must include a blockquote summary"
    )
    links = re.findall(r"\]\((https://georgenijo\.com/[^)]+)\)", llms)
    assert links, "llms.txt must link to site resources"
    for url in links:
        path = url.replace("https://georgenijo.com/", "")
        if path.endswith(".md"):
            assert (ROOT / path).is_file(), f"llms.txt links to missing {path}"


def test_markdown_variants_exist_and_are_substantive():
    for name in ["index.md", "about.md", "projects.md", "now.md", "burn.md", "contact.md"]:
        md = ROOT / name
        assert md.is_file(), f"missing markdown variant {name}"
        content = md.read_text()
        assert content.startswith("# "), f"{name} must start with an H1"
        assert len(content) >= 300, f"{name} too short to be useful"


def test_sitemap_xml_is_valid_and_urls_exist():
    root = ET.parse(ROOT / "sitemap.xml").getroot()
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text for el in root.findall(".//s:url/s:loc", ns)]
    assert locs, "sitemap.xml has no URLs"
    for loc in locs:
        assert loc.startswith("https://georgenijo.com/")
        path = loc.replace("https://georgenijo.com/", "")
        if not path or path.endswith("/"):
            assert (ROOT / f"{path}index.html").is_file(), (
                f"sitemap lists missing page {loc}"
            )
        else:
            assert (ROOT / path).is_file(), f"sitemap lists missing file {path}"


def test_sitemap_includes_canonical_public_resume():
    canonical = "https://georgenijo.com/dossier.html"
    html = (ROOT / "dossier.html").read_text()
    # The preserved resume is already public and indexable.
    assert f'<link rel="canonical" href="{canonical}">' in html
    assert '<meta name="robots" content="index,follow">' in html
    root = ET.parse(ROOT / "sitemap.xml").getroot()
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text for el in root.findall("s:url/s:loc", ns)]
    assert locs.count(canonical) == 1, (
        "sitemap must list the canonical public resume exactly once"
    )


def test_homepage_metadata_is_complete():
    html = (ROOT / "index.html").read_text()
    assert '<link rel="canonical" href="https://georgenijo.com/">' in html
    assert '<html lang="en">' in html
    assert 'property="og:image"' in html
    assert 'property="og:type"' in html


def test_jsonld_person_has_identity_fields():
    html = (ROOT / "index.html").read_text()
    match = re.search(
        r'<script type="application/ld\+json">(.*?)</script>', html, re.S
    )
    assert match, "homepage must carry JSON-LD"
    data = json.loads(match.group(1))
    for field in ["name", "description", "url", "jobTitle", "sameAs"]:
        assert data.get(field), f"JSON-LD Person missing {field}"


def test_llms_txt_has_when_to_use_guidance():
    llms = (ROOT / "llms.txt").read_text()
    assert "## When to use this site" in llms
    guidance = llms.split("## When to use this site")[1]
    assert len(guidance.strip()) >= 200, "when-to-use guidance too thin"


def test_trust_anchor_pages_exist_with_substance():
    for slug in ["about", "contact", "privacy"]:
        page = ROOT / slug / "index.html"
        assert page.is_file(), f"missing trust anchor page /{slug}/"
        html = page.read_text()
        assert "<h1" in html
        assert len(visible_text(html)) >= 500, f"/{slug}/ has less than 500 chars"
        assert 'rel="canonical"' in html


def test_404_has_agent_recovery_body():
    html = (ROOT / "404.html").read_text()
    for fragment in [
        "/llms.txt",
        "/sitemap.xml",
        "/index.md",
        "/projects.md",
        "/contact.md",
    ]:
        assert f'href="{fragment}"' in html, f"404.html missing recovery link {fragment}"
    assert len(visible_text(html)) >= 200


def test_pages_workflow_deploys_agent_files():
    workflow = (ROOT / ".github/workflows/pages.yml").read_text()
    # Explicit allowlists avoid publishing private drafts or source files.
    copies = [line.strip().split() for line in workflow.splitlines()
              if line.strip().startswith("cp ")]
    published = {item for line in copies for item in line[1:-1] if item != "-R"}
    expected = {"index.html", "factory.html", "dossier.html", "terminal.html", "robots.txt",
                "llms.txt", "sitemap.xml", "lab-health.js", "data", "docs",
                "about", "contact", "privacy", "index.md", "about.md",
                "projects.md", "now.md", "contact.md", "burn.md"}
    assert expected <= published, f"Pages omits: {expected - published}"
    assert not any("*" in item for item in published), "keep explicit allowlist"


def test_nginx_negotiation_config_follows_protocol():
    conf = (ROOT / "deploy/nginx-markdown-negotiation.conf").read_text()
    assert re.search(r"map\s+\$http_accept\s+\$preferred_ext", conf)
    assert '"~*text/markdown"' in conf
    assert "add_header Vary Accept always;" in conf
    assert "try_files $uri$preferred_ext $uri/index$preferred_ext $uri.html $uri/index.html =404;" in conf
    assert "default_type text/markdown;" in conf
    assert "charset utf-8;" in conf


def test_cloudflare_worker_follows_protocol():
    worker = (ROOT / "deploy/cloudflare-worker-markdown.js").read_text()
    assert '"text/markdown; charset=utf-8"' in worker
    assert '"Vary", "Accept, Accept-Encoding"' in worker or \
           '"Vary": "Accept, Accept-Encoding"' in worker
    assert "406" in worker


if __name__ == "__main__":
    import sys

    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as exc:
                failures += 1
                print(f"FAIL {name}: {exc}", file=sys.stderr)
    if failures:
        sys.exit(f"{failures} agent-readiness test(s) failed")
    print("agent-readiness contract tests passed")
