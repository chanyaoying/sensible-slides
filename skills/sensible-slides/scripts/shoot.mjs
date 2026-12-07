// Screenshot and check an HTML deck built from templates/deck-skeleton.html.
//
//   node shoot.mjs path/to/index.html renders/
//
// Needs Playwright with Chromium. It is resolved from the current folder's node_modules
// (npm i -D playwright && npx playwright install chromium), or from PLAYWRIGHT_DIR.
// Writes renders/slide-NN.png (1920x1080) and renders/report.json; exit 1 on errors.
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync, existsSync, readdirSync, unlinkSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , file, outDir = 'renders'] = process.argv;
if (!file) { console.error('usage: node shoot.mjs index.html [renders/]'); process.exit(2); }

const base = process.env.PLAYWRIGHT_DIR ? resolve(process.env.PLAYWRIGHT_DIR, 'package.json') : resolve('package.json');
let chromium;
try { ({ chromium } = createRequire(base)('playwright')); }
catch (e) { console.error(`Playwright not found from ${base}: ${e.message}\nInstall it (npm i -D playwright && npx playwright install chromium) or set PLAYWRIGHT_DIR to a folder whose node_modules has it.`); process.exit(2); }

mkdirSync(outDir, { recursive: true });
for (const f of readdirSync(outDir)) if (/^slide-\d+\.png$/.test(f)) unlinkSync(join(outDir, f));

const url = pathToFileURL(resolve(file)).href;
const browser = await chromium.launch();
const findings = [];
const add = (level, slide, message) => findings.push({ level, slide, message });

const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
page.on('console', m => { if (m.type() === 'error') add('error', 0, `console: ${m.text()}`); });
page.on('pageerror', e => add('error', 0, `page error: ${e.message}`));
await page.goto(url + '#1');
await page.evaluate(() => document.fonts && document.fonts.ready);

const count = await page.evaluate(() => document.querySelectorAll('.slide').length);
if (!count) { add('error', 0, 'no .slide sections found'); }

// Fonts that were requested but did not load
const badFonts = await page.evaluate(() => document.fonts ? [...document.fonts].filter(f => f.status === 'error').map(f => f.family) : []);
for (const f of badFonts) add('error', 0, `font failed to load: ${f}`);

// Keyboard navigation really moves
if (count > 1) {
  await page.keyboard.press('ArrowRight');
  await page.waitForTimeout(100);
  const idx = await page.evaluate(() => [...document.querySelectorAll('.slide')].findIndex(s => s.classList.contains('active')));
  if (idx !== 1) add('error', 0, 'ArrowRight did not advance to slide 2 (keyboard navigation broken)');
}

for (let n = 1; n <= count; n++) {
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto(url + '#' + n);
  await p.evaluate(() => document.fonts && document.fonts.ready);
  await p.waitForTimeout(900); // let reveal transitions finish
  const issues = await p.evaluate((n) => {
    const out = [];
    const slide = document.querySelectorAll('.slide')[n - 1];
    if (!slide.classList.contains('active')) out.push(['error', `#${n} did not open slide ${n}`]);
    const sb = slide.getBoundingClientRect();
    const scale = sb.width / 1920;
    const head = slide.querySelector('h1, h2');
    if (!head) out.push(['warn', 'no h1/h2 headline']);
    else {
      const lh = parseFloat(getComputedStyle(head).lineHeight) || parseFloat(getComputedStyle(head).fontSize) * 1.1;
      const lines = Math.round(head.getBoundingClientRect().height / scale / lh);
      if (lines > 2) out.push(['warn', `headline wraps to ${lines} lines`]);
    }
    const rootCs = getComputedStyle(document.documentElement);
    const px = v => parseFloat(rootCs.getPropertyValue(v)) || 0;
    const padX = px('--pad-x'), padY = px('--pad-y');
    for (const v of ['--display', '--body']) {
      if (/DISPLAY FACE|BODY FACE/.test(rootCs.getPropertyValue(v))) out.push(['warn', `${v} still uses the skeleton placeholder font`]);
    }
    for (const el of slide.querySelectorAll('*')) {
      if (el.closest('.notes')) continue;
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height) continue;
      const hasText = [...el.childNodes].some(c => c.nodeType === 3 && c.textContent.trim());
      const tag = el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '');
      const out_ = r.left < sb.left - 1 || r.top < sb.top - 1 || r.right > sb.right + 1 || r.bottom > sb.bottom + 1;
      if (out_ && (hasText || el.tagName === 'IMG' || el.tagName === 'svg')) out.push(['error', `${tag} extends past the slide`]);
      if (hasText) {
        if (el.scrollWidth > el.clientWidth + 2 && cs.overflow !== 'visible') out.push(['error', `${tag} text clipped horizontally`]);
        if (el.scrollHeight > el.clientHeight + 2 && cs.overflow !== 'visible') out.push(['error', `${tag} text clipped vertically`]);
        if (parseFloat(cs.fontSize) < 20 && !el.closest('.notes')) out.push(['warn', `${tag} text ${cs.fontSize} (< 20px)`]);
        const L = (r.left - sb.left) / scale, T = (r.top - sb.top) / scale, R = (sb.right - r.right) / scale, B = (sb.bottom - r.bottom) / scale;
        if (!out_ && !el.closest('[data-bleed], .source, footer') && (L < padX - 2 || R < padX - 2 || T < padY - 2 || B < padY - 2))
          out.push(['warn', `${tag} text sits inside the safe margin (deliberate? mark it data-bleed; source lines use .source)`]);
      }
      if (el.tagName === 'IMG' && !el.hasAttribute('alt')) out.push(['warn', `img without alt: ${el.getAttribute('src')}`]);
    }
    return out;
  }, n);
  for (const [level, msg] of issues) add(level, n, msg);
  await p.screenshot({ path: join(outDir, `slide-${String(n).padStart(2, '0')}.png`) });
  await p.close();
}
await browser.close();

writeFileSync(join(outDir, 'report.json'), JSON.stringify({ file, slides: count, findings }, null, 1));
console.log(`${file}: ${count} slides`);
for (const f of findings) console.log(`  ${f.level.toUpperCase().padEnd(5)} ${f.slide ? 'slide ' + f.slide : 'deck'}: ${f.message}`);
const errors = findings.filter(f => f.level === 'error').length;
console.log(`${errors} error(s), ${findings.length - errors} warning(s)`);
process.exit(errors ? 1 : 0);
