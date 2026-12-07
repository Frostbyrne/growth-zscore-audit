// Builds the CHT "zscore-charts" configuration doc exactly as cht-core scripts/zscore-table-to-json.js does
// (charts weight-for-age [key=day], height-for-age [key=day], weight-for-height [key=45+i/10 cm, from the WHO
// *weight-for-length* table], points = SD4neg..SD4), but reading WHO's current expanded-table .xlsx files
// (the .txt "z_exp" files the script expects are the same WHO expanded tables in text form).
const X = require('xlsx');
const fs = require('fs');
const path = require('path');
const read = f => { const wb = X.readFile(path.join(__dirname, 'data', f)); return X.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { header: 1 }).slice(1).filter(r => r.length >= 13); };
const conv = (f, keyFn) => read(f).map((r, i) => ({ key: keyFn(i), points: r.slice(4, 13).map(Number) }));
const day = i => i, cm = i => (i / 10) + 45; // keyFns copied from zscore-table-to-json.js
const doc = { _id: 'zscore-charts', charts: [
  { id: 'weight-for-age', data: { male: conv('wfa-boys-zscore-expanded-tables.xlsx', day), female: conv('wfa-girls-zscore-expanded-tables.xlsx', day) } },
  { id: 'height-for-age', data: { male: conv('lhfa-boys-zscore-expanded-tables.xlsx', day), female: conv('lhfa-girls-zscore-expanded-tables.xlsx', day) } },
  { id: 'weight-for-height', data: { male: conv('wfl-boys-zscore-expanded-table.xlsx', cm), female: conv('wfl-girls-zscore-expanded-table.xlsx', cm) } },
] };
fs.writeFileSync(path.join(__dirname, 'data', 'zscore-charts.json'), JSON.stringify(doc));
