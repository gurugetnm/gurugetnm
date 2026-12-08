# Profile visuals

Every SVG in this folder is generated. Do not edit them by hand.

```sh
python3 -I scripts/fetch_profile_data.py   # GitHub numbers -> assets/profile-data.json
python3 -I scripts/build_profile.py        # JSON -> assets/*.svg and assets/dark/*.svg
```

`fetch_profile_data.py` needs an authenticated `gh` CLI. It records contributions,
commits, pull requests, reviews, repository counts, streaks and language bytes,
with the timestamp they were read at. Nothing is estimated.

`build_profile.py` holds the copy (bio, project descriptions, stack) and the layout.
Change the text there, not in the SVGs.

Light variants live in `assets/`, dark in `assets/dark/`, and the README picks between
them with `<picture>`. Each SVG paints its own background, so it does not depend on
the page behind it.

`.github/workflows/profile.yml` runs both scripts every six hours and commits any
change. Add a `PROFILE_TOKEN` secret (classic PAT, `read:user`) to keep private
contributions in the totals; without it the workflow sees public activity only.
