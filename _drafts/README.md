# Unfinished news updates

The 25 requested stubs are in `news.json` in this folder. This folder is excluded from normal website output; unfinished copy is not included even as a downloadable data file.

## Fill in a stub

- Set `date` to `YYYY-MM` or `YYYY-MM-DD`. Leave it empty until the date is known. Only the verified INFLAenza publication date is prefilled.
- Edit `summary` for the short sentence visible on the news page.
- Replace the `To add:` prompt in `details` with the finished update.
- Add photos to `images/web/news/`, then list them in `images` with paths relative to the news page. For example:

```json
"images": [
  {
    "src": "../images/web/news/your-photo.jpg",
    "alt": "A description of who or what is pictured"
  }
]
```

- Add `links` as objects with `label` and `href`. Use an HTTPS address, or a rendered local directory such as `../blog/2026-10-15-forecast-baselines/`. The baseline and INFLAenza stubs already link to their companion blog posts.

View all stubs with `quarto preview --profile review`. They appear first in the original checklist order, with a `draft` tag; the topic filter can show only drafts. Restart the preview after editing news JSON to regenerate it.

## When an update is ready

Move its entire object from `_drafts/news.json` to the list in `data/news.json` and remove `draft: true`. A publication entry must have a real date and finished copy. If it links to a blog draft, finish that blog post or remove the link first. Normal news remains sorted by date.

The Lab Culture source is also held in this folder for later restoration.
