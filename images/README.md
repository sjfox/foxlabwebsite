# Website images

The published and versioned images live in `images/web/`, organized into `home`, `people`, `blog`, `news`, `publications`, `general`, and `branding`.

Original photographs and the WordPress media archive remain in the other folders under `images/`. They are preserved locally, excluded from Git, and not deployed. Keep a separate backup of those originals; a repository clone contains only the web copies.

To update an existing headshot, replace its original in `images/people/` using the same filename, then restart the preview or render the site. Both build profiles refresh the smaller web copy when the original is newer. For a terminal preview, run `quarto preview --render all` (add `--profile review` for drafts). Commit the updated file in `images/web/people/` to include it in the published site. Local photo syncing uses Pillow.

## Adding or replacing images

Add an appropriately sized image directly to `images/web/<folder>/` and reference that path from the page. Aim for 1000 pixels on the longest side for headshots, 1600 for photographs, and 2000 for the homepage background. Use JPEG for photographs, ideally below 500 KB. Keep scientific diagrams as PNG at sufficient resolution for readable labels.

If the original curated folders are present, `python3 scripts/optimize_images.py` regenerates the web copies with Pillow. This is optional and is not needed to build or publish the site. It preserves originals and GIF animation, removes photograph metadata, and preserves full-resolution scientific figures.

For a root page, use:

```markdown
![Photo caption](images/web/people/spencer-fox.jpeg){fig-alt="Portrait of Spencer J. Fox" loading="lazy" decoding="async"}
```

For blog and profile pages, prefix image paths with `../../`. For news, use `../images/web/news/...`.

Keep `fig-alt` meaningful: the caption alone does not become an image alternative in Quarto. For scientific figures, describe the variables and the main pattern rather than just saying “results.” Add `image-alt` to blog front matter so listing thumbnails also have alternatives.

Branding assets are in `images/web/branding/`. The 64-pixel `fox-favicon.png` uses the fox head extracted from the supplied Fox Lab logo, with a transparent background, and is used for both the favicon and the navigation logo. Its distinct filename avoids reusing older cached favicons. `fox-head.png` preserves the larger cutout for future exports. `fox-mark.svg` is the older navigation artwork, retained for reference.

`fox-lab-logo.png` is a 640-pixel copy of the supplied full logo, used beside the homepage and contact introductions and in the site footer. CSS blends its white background into the page surface.

The fox cutout was made with the built-in image generation tool using this prompt:

> Use case: background-extraction. Asset type: website favicon. Extract ONLY the central fox head from the supplied Fox Lab logo, preserving its exact symmetrical orange, white, and near-black shapes, pointed ears, black eye markings and black nose. Remove the entire virus silhouette and all FOX LAB lettering. Preserve black areas that belong to the fox (inner ears, eyes, nose), white cheeks and white ear accents. Genuine transparent background around the fox, including between and outside ears. Center the complete fox head in a square canvas, filling about 92% of the width, with small even padding and no cropping. Crisp flat vector-like edges, no shadows, no new text or decorative elements. Keep the original fox identity and proportions unchanged.

## Photo review placeholders

See `PHOTO-PLAN.md` at the project root for the nine proposed photo locations and replacement instructions. The temporary illustrations are in `images/web/placeholders/`.
