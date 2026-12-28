"""Build the blog pages from blog/posts.json and blog/<slug>/content.html.

Usage: python tools/build_blog.py
"""
import datetime
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "blog"
SITE = "https://amr-hegazy1.github.io"


def esc(text):
    return html.escape(text, quote=True)


def show_date(date):
    fmt = "%d %b %Y" if len(date) == 10 else "%b %Y"
    parsed = datetime.date.fromisoformat(date if len(date) == 10 else date + "-01")
    return parsed.strftime(fmt).lstrip("0")


def shared_head_and_nav():
    """Reuse the fonts, icon and theme button from index.html so they stay in sync."""
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    icon = re.search(r'<link rel="icon".*?>\n', home).group(0)
    fonts = re.search(r'<link rel="preconnect".*?rel="stylesheet">\n', home, re.S).group(0)
    button = re.search(r'<button id="theme-toggle".*?</button>', home, re.S).group(0)
    return icon + "  " + fonts, button


def page(title, description, path, up, body, article_data=""):
    head, button = shared_head_and_nav()
    tweets = 'class="twitter-tweet"' in body
    scripts = f'<script src="{up}blog/blog.js"></script>'
    if tweets:
        scripts += '\n  <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>'
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} · Amr Hegazy</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{SITE}/{path}">
  <meta property="og:type" content="{'article' if article_data else 'website'}">
  <meta property="og:url" content="{SITE}/{path}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{SITE}/photo.jpg">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:site" content="@amrhazemhegazy">
  {head}  <link rel="stylesheet" href="{up}style.css">
  <link rel="stylesheet" href="{up}blog/blog.css">
  <script>
    try {{ const t = localStorage.getItem('theme'); if (t) document.documentElement.dataset.theme = t; }} catch (e) {{}}
  </script>
{article_data}</head>
<body>
  <nav class="topnav">
    <div class="wrap nav-inner">
      <a class="brand" href="{up}index.html">Amr Hegazy</a>
      <div class="nav-links">
        <a href="{up}index.html#publications">Publications</a>
        <a href="{up}index.html#experience">Experience</a>
        <a href="{up}index.html#projects">Projects</a>
        <a class="nav-keep" href="{up}blog/index.html">Blog</a>
        <a class="nav-keep" href="{up}cv.pdf" target="_blank" rel="noopener">CV</a>
        {button}
      </div>
    </div>
  </nav>

  <main class="wrap">
{body}
  </main>

  <footer class="wrap footer">
    <p>Reach me at <a href="mailto:amr.hegazy128@gmail.com">amr.hegazy128@gmail.com</a> or <a href="https://x.com/amrhazemhegazy" target="_blank" rel="noopener">@amrhazemhegazy</a>.</p>
    <p class="muted">© {datetime.date.today().year} Amr Hegazy</p>
  </footer>

  {scripts}
</body>
</html>
"""


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", path.relative_to(ROOT).as_posix())


def dates(post):
    text = f'<time datetime="{post["date"]}">{show_date(post["date"])}</time>'
    if post.get("updated"):
        text += f' · Last updated <time datetime="{post["updated"]}">{show_date(post["updated"])}</time>'
    return text


def structured_data(post):
    """Article details for search engines."""
    data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": post["excerpt"],
        "url": f'{SITE}/blog/{post["slug"]}/',
        "author": {"@type": "Person", "name": "Amr Hegazy", "url": SITE + "/"},
    }
    if len(post["date"]) == 10:
        data["datePublished"] = post["date"]
    if post.get("updated"):
        data["dateModified"] = post["updated"]
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{text}\n  </script>\n'


def group_posts(posts):
    """Return [(series name or None, [posts])], in file order."""
    groups, by_series = [], {}
    for post in posts:
        name = post.get("series")
        if name and name in by_series:
            by_series[name].append(post)
            continue
        group = [post]
        groups.append((name, group))
        if name:
            by_series[name] = group
    return groups


def list_entry(post, label, tag):
    return (f'<p class="post-meta">{label}{dates(post)}</p>\n'
            f'        <{tag}><a href="{post["slug"]}/index.html">{esc(post["title"])}</a></{tag}>\n'
            f'        <p>{esc(post["excerpt"])}</p>')


def build_post(post, series, group):
    slug = post["slug"]
    content = (BLOG / slug / "content.html").read_text(encoding="utf-8")
    i = group.index(post)
    label, links = "", ""
    if series:
        label = f"{esc(series)} · Part {i + 1} of {len(group)}<br>"
        for key, j in (("prev", i - 1), ("next", i + 1)):
            if 0 <= j < len(group):
                links += (f'\n      <a class="{key}" href="../{group[j]["slug"]}/index.html">'
                          f'<span>Part {j + 1} of {len(group)}</span>{esc(group[j]["title"])}</a>')
    if links:
        links = f'\n    <nav class="post-links" aria-label="More in this series">{links}\n    </nav>'
    body = (f'    <article class="post">\n'
            f'      <header class="post-head">\n'
            f'        <p class="post-meta">{label}{dates(post)}</p>\n'
            f'        <h1>{esc(post["title"])}</h1>\n'
            f'      </header>\n{content.rstrip()}\n    </article>{links}')
    write(BLOG / slug / "index.html",
          page(post["title"], post["excerpt"], f"blog/{slug}/", "../../", body, structured_data(post)))


def build_list(groups):
    items = []
    for series, group in groups:
        if series:
            parts = "\n".join(f'          <li>{list_entry(p, f"Part {n} · ", "h3")}</li>'
                              for n, p in enumerate(group, 1))
            items.append(f'      <li>\n        <p class="post-meta">Series · {len(group)} parts</p>\n'
                         f'        <h2>{esc(series)}</h2>\n        <ol class="series">\n{parts}\n        </ol>\n      </li>')
        else:
            items.append(f'      <li>{list_entry(group[0], "", "h2")}</li>')
    listing = ('    <header class="post-head">\n      <h1>Blog</h1>\n    </header>\n'
               '    <ul class="post-list">\n' + "\n".join(items) + "\n    </ul>")
    write(BLOG / "index.html", page("Blog", "Blog posts by Amr Hegazy.", "blog/", "../", listing))


def build_sitemap(posts):
    urls = [(f"{SITE}/", None), (f"{SITE}/blog/", None)]
    urls += [(f'{SITE}/blog/{p["slug"]}/', p.get("updated")) for p in posts]
    rows = "\n".join(f"  <url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>" for u, d in urls)
    write(ROOT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}\n</urlset>\n')


def main():
    posts = json.loads((BLOG / "posts.json").read_text(encoding="utf-8"))
    groups = group_posts(posts)
    for series, group in groups:
        for post in group:
            build_post(post, series, group)
    build_list(groups)
    build_sitemap(posts)


if __name__ == "__main__":
    main()
