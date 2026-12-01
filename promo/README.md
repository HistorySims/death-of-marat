# Promo materials

Marketing images and a trailer for listing *The Friend of the People* (for example on Teachers Pay Teachers).

## Files

| File | What it is |
|---|---|
| `friend_of_the_people_trailer.mp4` | An 86-second trailer, 1920 × 1080, H.264, silent. |
| `friend_of_the_people_poster.jpg` | The trailer's title card, 1920 × 1080, for use as a video poster or banner. |
| `thumbnails/1_cover.jpg` | Square cover thumbnail, 2000 × 2000. Use this one first: it is the image shown in search results. |
| `thumbnails/2_explore_paris.jpg` | The map of Paris, with the six places to investigate. |
| `thumbnails/3_investigate.jpg` | Close-ups of Charlotte Corday's conversation and the report written in advance. |
| `thumbnails/4_whats_included.jpg` | The game, the teacher guide and the student packet. |
| `shots/*.jpg` | Gameplay screenshots at 3840 × 2160, captured from the real game. |
| `assets/*.jpg` | Pages of the teacher guide and student packet, rendered from the Google Doc. |

The trailer and thumbnails contain no web addresses or contact details.

## Uploading to Teachers Pay Teachers

TpT's help center could not be read automatically, so these specs come from sellers' guides rather than TpT itself. Check them against the upload page:

- Thumbnails are square, and the first one is the cover shown in search. Sellers report that TpT allows up to four (older guides say three).
- The video preview is optional. One seller reports that previews run under two minutes; this one is 86 seconds.

## Regenerating

Everything is drawn from the game itself, so after the game changes:

```
node promo/capture.js                       # replays the game and saves promo/shots/*.jpg
node promo/trailer/render.js preview        # still frames in promo/trailer/ for checking
node promo/trailer/render.js                # promo/friend_of_the_people_trailer.mp4 (about 5 minutes)
node promo/trailer/render.js poster         # promo/friend_of_the_people_poster.jpg
node promo/thumbnails/render_thumbs.js      # promo/thumbnails/*.jpg
```

These need Node, Playwright with Chromium, and ffmpeg. The trailer and thumbnails load the Cinzel and Libre Baskerville fonts from Google Fonts, so rendering needs an internet connection.

The pages in `assets/` are rendered from the Google Doc *The Friend of the People: Teacher Guide and Student Packet*. If the doc changes, export it as a PDF and re-render the pages with `pdftoppm -r 200`.

The trailer's timeline is in `promo/trailer/trailer.html`: each scene is a layer with a start and end time, a pan across a painting, or a card from a screenshot with its crop rectangle. The thumbnails are laid out in `promo/thumbnails/thumbs.html`.
