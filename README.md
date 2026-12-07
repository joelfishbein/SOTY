# Songs of the Year

A searchable list of every SOTY pick since 2017.

- `index.html` is the site.
- `songs.csv` is the song list (also holds each song's `youtube_id` for the Brandy Media Player and `mb_recording`, its MusicBrainz ID, which the Credits drawer looks up live): one row per song (`year, track, artist, picked_by, notes`). Edit this file to add a new year or fix a pick. For a double pick, list both names separated by a comma, e.g. `"Sam, Ethan"`.
- `votes.csv` and `awards.csv` hold vote **totals only** (average rating, label counts, winners; ties are co-winners).

## The picks-due banner

`banner.json` drives the flashing banner at the top: the deadline, and who has submitted. When someone submits, change their `false` to `true` and commit. When everyone is `true` the banner turns green and stops flashing. The `shame` list holds the rotating messages for whoever hasn't submitted (`{name}` is replaced with their name); add or delete lines freely. `shame_for` holds lines aimed at one specific person, used only while that person is missing. `nicknames` lists what the messages call someone; with several, each message picks one at random (Tim is Mac, TL, Tim or Timo). To remove the banner entirely, delete `banner.json`.

## Adding a year's vote results

Export the Qualtrics survey as CSV (keep it out of this repo: it contains IP addresses and locations), then run:

    python scripts/build_votes.py 2026 /path/to/SOTY_2026_export.csv

That rewrites the 2026 rows of `votes.csv` and `awards.csv`. Commit those two files.

## Putting it on GitHub Pages

1. Create a new **public** repository on GitHub (e.g. `soty`).
2. Upload `index.html`, `songs.csv` and this README (Add file → Upload files → Commit).
3. Go to Settings → Pages. Under "Build and deployment", set Source to "Deploy from a branch", branch `main`, folder `/ (root)`, and save.
4. After a minute or two the site is live at `https://<your-username>.github.io/soty/`.

To update later, edit `songs.csv` right in GitHub (pencil icon) and commit; the site refreshes within a minute or two.

Note: opening `index.html` by double-clicking it on your computer won't load the songs, because browsers block reading a local CSV. It works once it's hosted.
