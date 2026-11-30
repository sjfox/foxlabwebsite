"""Generate the news include from data/news.json before Quarto renders."""
import html
import argparse
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]


def escaped(value):
    return html.escape(str(value), quote=True)


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower().replace("'", "").replace("’", "")).strip("-")


def build(include_drafts=False):
    items = json.loads((ROOT / "data/news.json").read_text())
    if not isinstance(items, list) or not items:
        raise ValueError("News must be a nonempty list of entries.")
    if any(item.get("draft") for item in items):
        raise ValueError("Keep unfinished news in _drafts/news.json, outside published resources.")
    draft_count = 0
    draft_file = ROOT / "_drafts/news.json"
    if include_drafts and draft_file.is_file():
        drafts = json.loads(draft_file.read_text())
        if not isinstance(drafts, list):
            raise ValueError("News drafts must be a list of entries.")
        draft_count = len(drafts)
        items = [dict(item, draft=True) for item in drafts] + items
    ids = set()
    for item in items:
        for key in ("title", "summary", "details"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"Missing news field: {key}")
        news_date = item.get("date")
        if not (item.get("draft") and news_date == ""):
            if not isinstance(news_date, str) or not re.fullmatch(r"\d{4}-\d{2}(?:-\d{2})?", news_date):
                raise ValueError(f"Invalid news date: {news_date}")
            date.fromisoformat(news_date + ("-01" if len(news_date) == 7 else ""))
        identifier = slug(item["title"])
        if identifier in ids:
            raise ValueError(f"Duplicate news title: {item['title']}")
        ids.add(identifier)
        if not isinstance(item.get("tags", []), list) or any(not isinstance(t, str) for t in item.get("tags", [])):
            raise ValueError("News tags must be a list of strings.")
        for image in item.get("images", []):
            path = image if isinstance(image, str) else image["src"]
            if not (ROOT / "news" / path).resolve().is_file():
                raise ValueError(f"Missing news image: {path}")
        for link in item.get("links", []):
            url = urlparse(link["href"])
            if url.scheme in ("https", "http"):
                continue
            target = (ROOT / "news" / unquote(url.path)).resolve()
            if target.is_dir():
                target = target / "index.qmd"
            if (url.scheme or url.netloc or not url.path or not target.is_relative_to(ROOT.resolve())
                    or not target.is_file() or url.path.endswith(".qmd")):
                raise ValueError(f"News links need HTTP(S) or a valid rendered local path: {link['href']}")
            if not item.get("draft") and target.suffix == ".qmd":
                front_matter = re.match(r"\A---\s*\n(.*?)\n---", target.read_text(), re.S)
                if front_matter and re.search(r"^draft:\s*true\s*$", front_matter[1], re.M):
                    raise ValueError("Finish the linked blog draft or remove its link before publishing news.")
    # Retain the checklist order for drafts; keep finished news chronological.
    items = ([item for item in items if item.get("draft")] +
             sorted((item for item in items if not item.get("draft")), key=lambda item: item["date"], reverse=True))
    tags = sorted({tag for item in items for tag in [*item.get("tags", []), *(["draft"] if item.get("draft") else [])]})
    output = ['```{=html}']
    if draft_count:
        output.append(f'<p class="news-draft-notice"><strong>Editorial review: {draft_count} unfinished update{"s" if draft_count != 1 else ""}.</strong> '
                      'These drafts are excluded from publication builds. Dates marked “Date to add” still need to be filled in.</p>')
    output.extend(['<div class="timeline-tools" hidden>',
              '<input id="news-search" type="search" placeholder="Search news…" aria-label="Search lab news">',
              '<select id="news-tag" aria-label="Filter lab news by topic"><option value="">All topics</option>'])
    output.extend(f'<option value="{escaped(tag)}">{escaped(tag.replace("-", " ").capitalize())}</option>' for tag in tags)
    output.extend(['</select></div>', '<p id="news-status" class="muted" role="status" aria-live="polite"></p>',
                   '<noscript><p>All updates are shown below. Enable JavaScript to search and filter them.</p></noscript>',
                   '<div id="news-timeline" class="timeline">'])
    for index, item in enumerate(items):
        identifier = slug(item["title"])
        panel = "detail-" + identifier
        item_tags = [*item.get("tags", []), *(["draft"] if item.get("draft") else [])]
        search = " ".join([item["date"], item["title"], item["summary"], item["details"], *item_tags]).lower()
        classes = 'timeline-item' + (' news-draft' if item.get('draft') else '') + (' is-open' if index == 0 else '')
        output.append(f'<article id="{identifier}" class="{classes}" data-search="{escaped(search)}" data-tags="{escaped("|".join(item_tags))}">')
        output.append(f'<button class="timeline-summary" type="button" aria-expanded="true" aria-controls="{panel}">')
        date_html = (f'<time datetime="{escaped(item["date"])}">{escaped(item["date"])}</time>' if item["date"]
                     else '<span class="news-date-pending">Date to add</span>')
        output.append(f'{date_html}<h3>{escaped(item["title"])}</h3><p>{escaped(item["summary"])}</p>')
        output.append('<div class="tag-list">' + ''.join(f'<span>{escaped(tag.replace("-", " "))}</span>' for tag in item_tags) + '</div></button>')
        output.append(f'<div id="{panel}" class="timeline-detail"><p>{escaped(item["details"])}</p>')
        for link in item.get("links", []):
            output.append(f'<p><a href="{escaped(link["href"])}">{escaped(link["label"])}</a></p>')
        if item.get("images"):
            output.append('<div class="timeline-gallery">')
            for number, image in enumerate(item["images"], 1):
                source = image if isinstance(image, str) else image["src"]
                fallback = f'{item["title"]} — photo {number} of {len(item["images"])}'
                alt = fallback if isinstance(image, str) else image.get("alt", fallback)
                output.append(f'<img src="{escaped(source)}" alt="{escaped(alt)}" loading="lazy" decoding="async">')
            output.append('</div>')
        output.append('</div></article>')
    output.extend(['</div>', '<script src="../assets/news-timeline.js" defer></script>', '```', ''])
    (ROOT / "news/_timeline.qmd").write_text("\n".join(output))
    print(f"Generated {len(items)} news entries ({draft_count} drafts) and {len(tags)} topic filters.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-drafts", action="store_true", help="Include unfinished news for local editorial review.")
    build(include_drafts=parser.parse_args().include_drafts)
