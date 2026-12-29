# mgfinc-site

MGF Inc. website for [mgfinc.com](https://mgfinc.com/). Static HTML served by GitHub Pages from the `main` branch root. Merging to `main` publishes the site.

## Small Town, Wild History

Hub: `/small-town-wild-history/`

Episode data lives in one file: [`small-town-wild-history/episodes.json`](small-town-wild-history/episodes.json). The hub cards, coming-soon strip, and per-episode pages are generated from that file.

### Add or publish an episode

1. Put the producer thumbnails in `small-town-wild-history/assets/thumbs/` and `thumbs_wide/`, named after the episode folder (for example `ep02_cardiff_giant.jpg`).
2. Edit `small-town-wild-history/episodes.json`:
   - To publish an existing entry, set `"published": true` and fill any of `links.youtube`, `links.tiktok`, and `links.facebook`. Leave a platform out (or `""`) to hide that button.
   - To add a new episode, append an object with `id`, `slug`, `order`, `town`, `state`, `stateName`, `title`, `description`, `thumb`, `published`, `scheduled`, and `links`.
3. Rebuild the generated pages:

```bash
python3 scripts/build-stwh.py
```

4. Commit the JSON, any new thumbnails, and the generated HTML. After merge to `main`, GitHub Pages deploys the update.

The build writes `/small-town-wild-history/<slug>/` only for published episodes. Unpublished entries appear in the Coming soon strip with no platform links.

Show favicon and avatar are used only on Small Town, Wild History pages. The rest of the site keeps the MGF Inc. default icon.
