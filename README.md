# Divyesh Eye Hospital website (DEH 3.0)

Static site. English at `/`, Gujarati at `/gu/`. No framework, no database.

- `src/clinic.json`: name, address, phones, hours, Google links, form address. **Facts live here only.**
- `src/content.py`: text of the treatment pages and patient information, English and Gujarati side by side.
- `src/reviews.json`: real Google reviews, copied unedited.
- `src/build.py`: builds everything into `public/`. Run `python3 src/build.py` after any edit (needs Python 3 and Pillow: `pip install pillow`).
- `public/`: the website Vercel serves. `public/assets/style.css` and `main.js` hold design and behaviour.
- `vercel.json`: clean URLs, redirects from every old `.aspx` page, and `/review` → Google review link.
- `LaunchKit/`: launch checklist, Google Sheet form script, review card to print, WhatsApp templates.

Preview on your computer: `cd public && python3 -m http.server`, then open http://localhost:8000/index.html (clean links like /cataract work only on Vercel).
