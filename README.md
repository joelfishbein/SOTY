# Songs of the Year

A searchable list of every SOTY pick since 2017.

- `index.html` is the site.
- `songs.csv` is the data: one row per song (`year, track, artist, picked_by, notes`). Edit this file to add a new year or fix a pick. For a double pick, list both names separated by a comma, e.g. `"Sam, Ethan"`.

## Putting it on GitHub Pages

1. Create a new **public** repository on GitHub (e.g. `soty`).
2. Upload `index.html`, `songs.csv` and this README (Add file → Upload files → Commit).
3. Go to Settings → Pages. Under "Build and deployment", set Source to "Deploy from a branch", branch `main`, folder `/ (root)`, and save.
4. After a minute or two the site is live at `https://<your-username>.github.io/soty/`.

To update later, edit `songs.csv` right in GitHub (pencil icon) and commit; the site refreshes within a minute or two.

Note: opening `index.html` by double-clicking it on your computer won't load the songs, because browsers block reading a local CSV. It works once it's hosted.
