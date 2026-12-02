// Week 6 accessibility fact check, written by Claude Code (AI-generated, reviewed by running it).
// Run in each page through the Chrome DevTools Protocol; returns facts, not judgements.
// Contrast uses the WCAG 2 formula on each visible text's colour and nearest solid background
// (background images and gradients are not considered).
(() => {
  // Facts only: labels, landmarks, empty headers, contrast, overflow, focus styles.
  const out = { url: location.pathname };
  const lum = c => { const [r, g, b] = c.map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const rgb = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map(x => parseFloat(x)); return p; };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c && (c.length < 4 || c[3] > 0.5)) return c.slice(0, 3); } return [255, 255, 255]; };
  // labels
  const fields = [...document.querySelectorAll('input:not([type=hidden]):not([type=submit]), select, textarea')];
  out.unlabelled = fields.filter(f => !(f.labels && f.labels.length) && !f.getAttribute('aria-label') && !f.getAttribute('aria-labelledby')).map(f => `${f.tagName.toLowerCase()}[name=${f.name}]`);
  out.placeholderOnly = fields.filter(f => f.placeholder && !(f.labels && f.labels.length)).map(f => f.name);
  // landmarks and headings
  out.main = document.querySelectorAll('main').length; out.nav = document.querySelectorAll('nav').length;
  out.skipLink = !!document.querySelector('a[href="#main"], a[href="#content"], a.skip-link');
  out.h1 = document.querySelectorAll('h1').length;
  const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(h => +h.tagName[1]);
  out.headingJumps = hs.filter((v, i) => i && v > hs[i - 1] + 1).length;
  out.emptyTh = [...document.querySelectorAll('th')].filter(t => !t.textContent.trim() && !t.getAttribute('aria-label')).length;
  out.tablesNoCaption = [...document.querySelectorAll('table')].filter(t => !t.querySelector('caption') && !t.getAttribute('aria-label')).length;
  out.thNoScope = [...document.querySelectorAll('th')].filter(t => !t.getAttribute('scope')).length;
  out.buttonsNoName = [...document.querySelectorAll('button, a[href]')].filter(b => !b.textContent.trim() && !b.getAttribute('aria-label') && !b.querySelector('img[alt]')).length;
  out.imgNoAlt = [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt')).length;
  out.clickableDivs = [...document.querySelectorAll('div[onclick], span[onclick]')].length;
  out.lang = document.documentElement.lang;
  // contrast of every visible text node's parent
  const fails = new Map();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode; if (!n.textContent.trim()) continue;
    const el = n.parentElement; const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none' || !el.getClientRects().length) continue;
    const fg = rgb(cs.color); if (!fg) continue; const bg = bgOf(el);
    const a = lum(fg.slice(0, 3)), b = lum(bg); const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    const size = parseFloat(cs.fontSize), bold = +cs.fontWeight >= 700; const large = size >= 24 || (bold && size >= 18.66);
    const need = large ? 3 : 4.5;
    if (ratio < need) { const k = `${cs.color} on rgb(${bg.join(',')}) = ${ratio.toFixed(2)}:1 (needs ${need}) e.g. "${n.textContent.trim().slice(0, 30)}" <${el.tagName.toLowerCase()} class="${el.className}">`; fails.set(k, (fails.get(k) || 0) + 1); }
  }
  out.contrastFails = [...fails].map(([k, v]) => `${v}× ${k}`);
  // overflow at this width
  out.pageWiderThanScreen = document.documentElement.scrollWidth > window.innerWidth + 1;
  out.scrollWidth = document.documentElement.scrollWidth; out.innerWidth = window.innerWidth;
  // focus styles in the stylesheet
  let focusRules = 0, outlineNone = 0;
  for (const sh of document.styleSheets) { try { for (const r of sh.cssRules) { const t = r.cssText; if (/:focus/.test(t)) focusRules++; if (/outline:\s*(none|0)/.test(t)) outlineNone++; } } catch (e) {} }
  out.focusRules = focusRules; out.outlineNoneRules = outlineNone;
  out.focusables = document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, [tabindex]').length;
  out.positiveTabindex = document.querySelectorAll('[tabindex]:not([tabindex="0"]):not([tabindex="-1"])').length;
  return JSON.stringify(out);
})()
