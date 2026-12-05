const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

// Input HTML, print PDF, text-free PDF for the PowerPoint artwork, and font styles.
async function render([html, pdf, artwork, styles]) {
  if (!styles) throw new Error('Usage: node render.cjs poster.html poster.pdf art.pdf styles.json');
  const browser = await chromium.launch({
    executablePath: process.env.POSTER_CHROME || undefined,
    headless: true,
    args: ['--allow-file-access-from-files', '--disable-background-networking']
  });
  try {
    const page = await browser.newPage({ viewport: { width: 4494, height: 3179 } });
    await page.emulateMedia({ media: 'print' });
    await page.goto(pathToFileURL(path.resolve(html)).href);
    await page.evaluate(() => Promise.all([document.fonts.ready, ...Array.from(document.images, img => img.decode())]));
    const runs = await page.evaluate(() => {
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      const parts = [];
      while (walker.nextNode()) {
        const node = walker.currentNode;
        if (!node.textContent.trim() || !node.parentElement) continue;
        const style = getComputedStyle(node.parentElement);
        const range = document.createRange();
        range.selectNodeContents(node);
        for (const rect of range.getClientRects()) {
          if (rect.width && rect.height) parts.push([
            rect.left * .75, rect.top * .75, rect.right * .75, rect.bottom * .75,
            Number(style.fontWeight), style.fontStyle
          ]);
        }
      }
      return parts;
    });
    fs.writeFileSync(styles, JSON.stringify(runs));
    const print = { printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false };
    await page.pdf({ ...print, path: pdf });
    await page.addStyleTag({ content: 'body,body *{-webkit-text-fill-color:transparent!important;text-shadow:none!important}svg text:not(.rot){visibility:hidden!important}svg text.rot{-webkit-text-fill-color:initial!important}' });
    await page.pdf({ ...print, path: artwork });
  } finally {
    await browser.close();
  }
}
render(process.argv.slice(2)).catch(error => { console.error(error); process.exitCode = 1; });
