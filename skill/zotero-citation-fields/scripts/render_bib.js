// Preview the reference list as Zotero will render it at Refresh, using citeproc-js.
// Usage (copy this file to a work folder first):
//   npm install citeproc && node render_bib.js items.json style.csl locales-en-US.xml [text|rtf]
// items.json: an array of CSL-JSON items in citation order; pass Zotero's Extra field as "note".
// Part of https://github.com/ahmfarisi/zotero-citation-fields (MIT License).
const CSL = require('citeproc'); const fs = require('fs');
const [itemsPath, stylePath, localePath, fmt = 'text'] = process.argv.slice(2);
const items = JSON.parse(fs.readFileSync(itemsPath, 'utf8'));
const byId = {}; items.forEach(i => byId[i.id] = i);
const sys = { retrieveLocale: () => fs.readFileSync(localePath, 'utf8'), retrieveItem: id => byId[id] };
const eng = new CSL.Engine(sys, fs.readFileSync(stylePath, 'utf8'), 'en-US');
eng.setOutputFormat(fmt); eng.updateItems(items.map(i => i.id));
const bib = eng.makeBibliography();
bib[1].forEach(e => process.stdout.write(e.trim() + '\n'));
