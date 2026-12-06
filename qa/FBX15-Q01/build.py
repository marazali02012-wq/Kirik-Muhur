"""Apply the first-quest fix to the verified FBX15-P0-Kayit source."""
import hashlib
import sys
from pathlib import Path

source, target = map(Path, sys.argv[1:])
html = source.read_bytes()
if hashlib.sha256(html).hexdigest() != '651985187bea417b883c8c64926e6167a335e4809bb7d01506b2eefffc196768':
    raise ValueError('Unexpected input version')
marker = b'function km222Settle('
assert html.count(marker) == 1 and html.count(b'=structuredClone(') == 2
helper = b"""// Local settlement state contains primitives, arrays and plain records.
function kmCloneRewardData(value) {
  if (typeof structuredClone === 'function') return structuredClone(value);
  if (Array.isArray(value)) return value.map(kmCloneRewardData);
  if (value === null || typeof value !== 'object') return value;
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, kmCloneRewardData(item)]));
}
"""
target.write_bytes(html.replace(marker, helper + marker).replace(b'=structuredClone(', b'=kmCloneRewardData('))
