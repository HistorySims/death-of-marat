// Renders the four square TpT thumbnails from thumbs.html.
//   node promo/thumbnails/render_thumbs.js   -> promo/thumbnails/1_cover.jpg ... 4_whats_included.jpg (2000x2000)
const { chromium } = require('playwright');
const path = require('path');
const NAMES = ['1_cover', '2_explore_paris', '3_investigate', '4_whats_included'];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2000, height: 2000 } });
  for (let i = 0; i < NAMES.length; i++) {
    await p.goto('file://' + path.join(__dirname, 'thumbs.html') + '?n=' + (i + 1));
    await p.evaluate(() => window.ready); await p.waitForTimeout(500);
    await p.screenshot({ path: path.join(__dirname, NAMES[i] + '.jpg'), type: 'jpeg', quality: 92 });
    console.log(NAMES[i]);
  }
  await b.close();
})();
