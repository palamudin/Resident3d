set -eu
(cd Source && python -B mp/assemble.py)
cp Source/mp/Pikes-Peak-Residen3d{,-R28}.html .
sha256sum Pikes-Peak-Residen3d{,-R28}.html >SHA256.txt
wc -c Pikes-Peak-Residen3d{,-R28}.html
node --check Source/mp/debug.js
