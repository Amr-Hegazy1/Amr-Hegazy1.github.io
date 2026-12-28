# amr-hegazy1.github.io

Personal website. Plain HTML/CSS, served by GitHub Pages. Edit `index.html`; replace `cv.pdf` to update the CV.

## Adding a blog post

1. Create `blog/<slug>/content.html` with the post body only (no title, `<head>` or nav), and put its images in the same folder. Keep the author's wording exactly as written.
2. Add an entry to `blog/posts.json`. Posts are listed in file order, so new ones go at the top. `date` is `YYYY-MM` or `YYYY-MM-DD` (use the full date once published). `updated` is the last modified date; change it whenever the post changes. For a multi-part post, give every part the same `series` name, in reading order; standalone posts leave it out.
3. Run `python tools/build_blog.py`. It writes `sitemap.xml`, `blog/index.html` and `blog/<slug>/index.html`, so don't edit those by hand.
4. Update the latest blog post link in the about section of `index.html`.
