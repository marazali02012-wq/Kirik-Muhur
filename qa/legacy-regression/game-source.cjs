const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function loadSource(testDirectory) {
  const filename = process.env.KM_QA_HTML || path.resolve(testDirectory, '../index.html');
  return fs.readFileSync(filename, 'utf8');
}

function createGameContext(source, sandbox) {
  const context = vm.createContext(sandbox);
  // Archived tests extract feature blocks, so newer shared helpers may sit outside their slices.
  const ownProperty = source.match(/^function kmHasOwn\([^\n]*?\)\s*{[^}]*}/m);
  if (ownProperty) vm.runInContext(ownProperty[0], context);
  return context;
}

module.exports = { loadSource, createGameContext };
