# MGF Inc. blog

Posts are Markdown files in `blog/posts/`. The index, post pages, sitemap, and robots file are generated. Do not edit `blog/index.html` or a post folder by hand.

## Add a post

1. Create `blog/posts/your-slug.md` with this front matter, then the article body:

```md
---
title: Post title
slug: your-slug
date: 2026-12-29
category: IT Contract Consulting
description: One-sentence meta description.
keywords: keyword one, keyword two
excerpt: Short summary for the blog index.
author: Brandie Reynolds
author_title: CIO, MGF Inc. Consulting
---

## First section

Write the article in Markdown. Use `##` headings. Do not add an H1; the title becomes the page H1.

Link to a relevant page, such as [IT contract consulting](/#it-contract-consulting).
```

2. From the repository root, rebuild:

```bash
python3 scripts/build-blog.py
```

3. Commit the Markdown file and the generated HTML, `sitemap.xml`, and `robots.txt`. Pushing to `main` publishes the site.

The slug becomes the URL: `/blog/your-slug/`. The index lists posts newest first.

Every post is signed with an author byline. Include `author` and `author_title` in the front matter. If either field is omitted, the build uses `Brandie Reynolds` and `CIO, MGF Inc. Consulting`.
