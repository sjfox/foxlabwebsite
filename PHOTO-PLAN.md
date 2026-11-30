# Photo placement guide

The homepage group photo, People page group photo, both Research page photos, and the Publications photo series are in place. Two temporary photo slots remain on active pages; two more are preserved with the Lab Culture draft for later. Replace each placeholder with your chosen photo and update its caption and alternative text.

| Page | Suggested subject | Placeholder file |
| --- | --- | --- |
| `index.qmd` | Current photo: the lab at UGA’s 2024 influenza conference. | `images/web/home/uga-lab-photo.jpeg` |
| `people.qmd` | Current photo: a group outdoors beneath palm trees. | `images/web/people/lab-group-outdoors.jpg` |
| `research.qmd` | Current photo: a group together at a food hall. | `images/web/research/people-behind-the-models.jpg` |
| `research.qmd` | Current photo: autumn mountain landscape. | `images/web/research/autumn-mountain-landscape.jpg` |
| `_drafts/culture.qmd` (held for later) | A candid lab meeting, mentoring conversation, or whiteboard discussion. | `lab-conversation.svg` |
| `_drafts/culture.qmd` (held for later) | A lab outing, shared meal, conference break, or hike around Flagstaff. | `lab-life.svg` |
| `opportunities.qmd` | Students collaborating in an NAU workspace or a welcoming campus scene. | `joining-the-lab.svg` |
| `publications.qmd` | Current series: four poster presentations at Epidemics 10 in San Diego. | `images/web/publications/epidemics-10-*.jpg` |
| `contact.qmd` | Your building, a recognizable NAU campus landmark, or the view near the lab. | `flagstaff-campus.svg` |

Placeholder assets are in `images/web/placeholders/`. The homepage, People, and Research photos preserve their full proportions. Wide placeholder slots use a 2:1 crop; compact slots use a 3:1 crop on desktop and 2:1 on phones. Keep important faces near the center, or adjust `object-position` for the final image.

When replacing a slot, keep the `.photo-slot` wrapper for its spacing, replace the image path and `fig-alt`, and remove the “Suggested photo” text or replace it with a real caption. Slots can also be removed entirely if a page feels better without them.
