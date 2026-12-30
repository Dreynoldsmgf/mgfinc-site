#!/usr/bin/env python3
"""Regenerate the blog index, post pages, and sitemap.

Add a Markdown file under blog/posts/, then run:

    python3 scripts/build-blog.py
"""

from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTS_DIR = ROOT / "blog" / "posts"
BLOG_DIR = ROOT / "blog"
SITE = "https://mgfinc.com"
DEFAULT_AUTHOR = "Brandie Reynolds"
DEFAULT_AUTHOR_TITLE = "CIO, MGF Inc. Consulting"
ADDRESS = {
    "streetAddress": "5630 Limaburg Road",
    "addressLocality": "Burlington",
    "addressRegion": "KY",
    "postalCode": "41005",
    "addressCountry": "US",
}

NAV = """  <nav class="ribbon" id="site-ribbon" aria-label="Main">
    <div class="wrap ribbon-inner">
      <div class="nav-drop">
        <div class="nav-drop-label">
          <a href="/#divisions">Divisions</a>
          <button type="button" class="nav-drop-btn" aria-expanded="false" aria-controls="nav-divisions" aria-label="Show divisions menu">▾</button>
        </div>
        <ul class="nav-drop-menu" id="nav-divisions">
          <li>
            <a href="/voice-productions/">Voice Productions and Media Marketing</a>
            <ul>
              <li><a href="/small-town-wild-history/">Small Town, Wild History</a></li>
            </ul>
          </li>
        </ul>
      </div>
      <div class="nav-drop">
        <div class="nav-drop-label">
          <a href="/#services">Services</a>
          <button type="button" class="nav-drop-btn" aria-expanded="false" aria-controls="nav-services" aria-label="Show services menu">▾</button>
        </div>
        <ul class="nav-drop-menu" id="nav-services">
          <li><a href="/#it-contract-consulting">IT Contract Consulting</a></li>
          <li><a href="/#executive-search">Executive Search</a></li>
          <li><a href="/#executive-fulfillment">Executive Fulfillment</a></li>
        </ul>
      </div>
      <div class="nav-drop">
        <div class="nav-drop-label">
          <a href="/#about">About</a>
          <button type="button" class="nav-drop-btn" aria-expanded="false" aria-controls="nav-about" aria-label="Show about menu">▾</button>
        </div>
        <ul class="nav-drop-menu" id="nav-about">
          <li><a href="/#about">About MGF Inc.</a></li>
          <li><a href="/#company-info">Company info</a></li>
          <li><a href="/blog/"{blog_current}>Blog</a></li>
        </ul>
      </div>
      <div class="nav-drop">
        <div class="nav-drop-label">
          <a href="/#contact">Contact</a>
          <button type="button" class="nav-drop-btn" aria-expanded="false" aria-controls="nav-contact" aria-label="Show contact menu">▾</button>
        </div>
        <ul class="nav-drop-menu" id="nav-contact">
          <li><a href="tel:+15133064002">(513) 306-4002</a></li>
          <li><a href="mailto:voices@mgfinc.com">voices@mgfinc.com</a></li>
          <li><a href="mailto:support@mgfinc.com">support@mgfinc.com</a></li>
          <li><a href="/#inquiry">Inquiry form</a></li>
          <li><a href="/#contact">5630 Limaburg Road, Burlington, KY 41005</a></li>
        </ul>
      </div>
    </div>
  </nav>"""

FOOTER = """<footer class="site">
  <div class="wrap">
    <div class="cols">
      <div>
        <h4>MGF Inc.</h4>
        <p>Burlington, KY · Greater Cincinnati</p>
        <p><a href="/voice-productions/">Voice Productions and Media Marketing — A Division of MGF Inc.</a></p>
        <p><a href="/small-town-wild-history/">Small Town, Wild History</a></p>
        <p><a href="/blog/">Blog</a></p>
      </div>
      <div>
        <h4>Contact</h4>
        <p><a href="tel:+15133064002">(513) 306-4002</a></p>
        <p><a href="mailto:voices@mgfinc.com">voices@mgfinc.com</a></p>
        <p><a href="mailto:support@mgfinc.com">support@mgfinc.com</a></p>
        <p>5630 Limaburg Road, Burlington, KY 41005</p>
      </div>
      <div>
        <h4>Legal</h4>
        <a class="pp-link" href="/privacy-policy">Privacy Policy &amp; SMS Terms</a>
      </div>
    </div>
    <div class="copy">© 2026 MGF Inc. All rights reserved.</div>
  </div>
</footer>"""

HEADER = """<header class="site">
  <div class="brand-row">
    <div class="wrap">
      <a class="brand" href="/">MGF Inc.</a>
      <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-ribbon">Menu</button>
    </div>
  </div>
{nav}
</header>"""

STATIC_PAGES = [
    "/",
    "/voice-productions/",
    "/privacy-policy/",
    "/small-town-wild-history/",
    "/small-town-wild-history/olympia-springs-ky/",
    "/small-town-wild-history/vulcan-wv/",
    "/blog/",
]


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def parse_post(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise SystemExit(f"{path} must start with YAML front matter")
    try:
        _, raw_meta, body = text.split("---\n", 2)
    except ValueError as exc:
        raise SystemExit(f"{path} is missing a closing front-matter fence") from exc
    meta = {}
    for line in raw_meta.splitlines():
        if not line.strip():
            continue
        if ":" not in line:
            raise SystemExit(f"{path} has an invalid front-matter line: {line}")
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    required = ("title", "slug", "date", "category", "description", "keywords")
    missing = [key for key in required if not meta.get(key)]
    if missing:
        raise SystemExit(f"{path} is missing front matter: {', '.join(missing)}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta["slug"]):
        raise SystemExit(f"{path} slug must be lowercase words separated by hyphens")
    date.fromisoformat(meta["date"])
    if re.search(r"^# ", body, re.M):
        raise SystemExit(f"{path} body must not contain an H1; the title is the H1")
    meta["excerpt"] = meta.get("excerpt") or meta["description"]
    meta["author"] = meta.get("author") or DEFAULT_AUTHOR
    meta["author_title"] = meta.get("author_title") or DEFAULT_AUTHOR_TITLE
    meta["body"] = body.strip() + "\n"
    meta["source"] = path.name
    return meta


def inline(text: str) -> str:
    text = esc(text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return text


def render_markdown(body: str) -> str:
    blocks = []
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("### "):
            blocks.append(f"<h3>{inline(line[4:])}</h3>")
            i += 1
            continue
        if line.startswith("## "):
            blocks.append(f"<h2>{inline(line[3:])}</h2>")
            i += 1
            continue
        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:])}</li>")
                i += 1
            blocks.append("<ul>" + "".join(items) + "</ul>")
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "- ")):
            para.append(lines[i])
            i += 1
        blocks.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(blocks)


def format_date(value: str) -> str:
    parsed = date.fromisoformat(value)
    return parsed.strftime("%B %-d, %Y")


def page_shell(title: str, description: str, canonical: str, extra_head: str, main: str, blog_current: bool) -> str:
    nav = NAV.format(blog_current=' aria-current="page"' if blog_current else "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<link rel="stylesheet" href="/styles.css">
{extra_head}
</head>
<body>
{HEADER.format(nav=nav)}
<main>
{main}
</main>
{FOOTER}
<script src="/nav.js"></script>
</body>
</html>
"""


def render_index(posts: list[dict]) -> str:
    cards = []
    for post in posts:
        href = f"/blog/{post['slug']}/"
        cards.append(
            f"""      <article class="blog-card">
        <p class="blog-meta">{esc(format_date(post['date']))} · {esc(post['category'])} · By {esc(post['author'])}, {esc(post['author_title'])}</p>
        <h2><a href="{href}">{esc(post['title'])}</a></h2>
        <p>{esc(post['excerpt'])}</p>
      </article>"""
        )
    listing = "\n".join(cards) if cards else "      <p>No posts yet.</p>"
    main = f"""<section class="blog-hero">
  <div class="wrap">
    <p class="eyebrow">MGF Inc.</p>
    <h1>Blog</h1>
    <p>Practical notes on IT contract consulting, hiring, and related work for businesses in Northern Kentucky and Cincinnati.</p>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="blog-list">
{listing}
    </div>
  </div>
</section>"""
    extra = """<meta property="og:title" content="Blog · MGF Inc.">
<meta property="og:description" content="Practical notes from MGF Inc. on IT contract consulting, hiring, and related work.">
<meta property="og:url" content="https://mgfinc.com/blog/">
<meta property="og:type" content="website">"""
    return page_shell(
        "Blog · MGF Inc.",
        "Practical notes from MGF Inc. on IT contract consulting, hiring, and related work.",
        f"{SITE}/blog/",
        extra,
        main,
        True,
    )


def render_post(post: dict) -> str:
    canonical = f"{SITE}/blog/{post['slug']}/"
    article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": post["title"],
        "description": post["description"],
        "datePublished": post["date"],
        "keywords": post["keywords"],
        "mainEntityOfPage": canonical,
        "author": {
            "@type": "Person",
            "name": post["author"],
            "jobTitle": post["author_title"].split(",")[0].strip(),
            "worksFor": {"@type": "Organization", "name": "MGF Inc."},
        },
        "publisher": {
            "@type": "Organization",
            "name": "MGF Inc.",
            "url": SITE + "/",
            "address": {"@type": "PostalAddress", **ADDRESS},
        },
    }
    extra = f"""<meta name="author" content="{esc(post['author'])}">
<meta name="keywords" content="{esc(post['keywords'])}">
<meta property="og:title" content="{esc(post['title'])}">
<meta property="og:description" content="{esc(post['description'])}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:type" content="article">
<meta property="article:published_time" content="{esc(post['date'])}">
<script type="application/ld+json">
{json.dumps(article, indent=2)}
</script>"""
    body = render_markdown(post["body"])
    main = f"""<section>
  <div class="wrap">
    <article class="blog-post">
      <p class="blog-meta"><a href="/blog/">Blog</a> · {esc(format_date(post['date']))} · {esc(post['category'])}</p>
      <h1>{esc(post['title'])}</h1>
      <p class="blog-byline">By {esc(post['author'])}, {esc(post['author_title'])}</p>
      {body}
      <div class="blog-cta">
        <p>Questions about a project or a hire? Tell us what you need and we will follow up.</p>
        <a class="btn" href="/#contact">Contact MGF Inc.</a>
      </div>
    </article>
  </div>
</section>"""
    return page_shell(
        f"{post['title']} · MGF Inc.",
        post["description"],
        canonical,
        extra,
        main,
        False,
    )


def write_sitemap(posts: list[dict]) -> None:
    urls = list(STATIC_PAGES)
    urls.extend(f"/blog/{post['slug']}/" for post in posts)
    items = "\n".join(
        f"  <url><loc>{SITE}{path}</loc></url>" for path in urls
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{items}\n"
        "</urlset>\n",
        encoding="utf-8",
    )


def main() -> None:
    posts = [parse_post(path) for path in sorted(POSTS_DIR.glob("*.md"))]
    slugs = [post["slug"] for post in posts]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("Post slugs must be unique")
    posts.sort(key=lambda post: post["date"], reverse=True)

    BLOG_DIR.mkdir(parents=True, exist_ok=True)
    (BLOG_DIR / "index.html").write_text(render_index(posts), encoding="utf-8")

    keep = set()
    for post in posts:
        dest = BLOG_DIR / post["slug"]
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(render_post(post), encoding="utf-8")
        keep.add(post["slug"])

    for child in BLOG_DIR.iterdir():
        if child.is_dir() and child.name != "posts" and child.name not in keep:
            for nested in child.rglob("*"):
                if nested.is_file():
                    nested.unlink()
            child.rmdir()

    write_sitemap(posts)
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: https://mgfinc.com/sitemap.xml\n",
        encoding="utf-8",
    )
    print(f"Wrote blog index, {len(posts)} post(s), sitemap.xml, and robots.txt.")


if __name__ == "__main__":
    main()
