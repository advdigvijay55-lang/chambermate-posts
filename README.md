# chambermate-posts

Images and captions for ChamberMate ("Your Virtual Junior") posts on Instagram (@chambermate.in) and the ChamberMate Facebook page.

- `posts/YYYY-MM-DD/` — one folder per post: `post.json` (slides, caption, sources), `caption.txt`, slides `01.jpg`, `02.jpg`, … and `contact.jpg` (preview sheet).
- `tools/render.py` — renders `post.json` into 1080×1350 JPEG slides: `python3 tools/render.py posts/DATE/post.json posts/DATE`.
- `tools/DAILY_TASK.md` — instructions for preparing, approving and publishing a post.

The repository is public because Instagram can only fetch post images from a public link.
