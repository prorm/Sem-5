
const fs = require('node:fs');
const katex = require('./katex.js');
const formulas = JSON.parse(fs.readFileSync(0, 'utf8'));
const result = formulas.map(tex => katex.renderToString(tex, {
  displayMode: true,
  throwOnError: true,
  strict: 'error'
}));
process.stdout.write(JSON.stringify(result));

