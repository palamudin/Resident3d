# Mlaska 33 · Persistent foam

WebGPU review candidate. The standalone demo inherits v32 shingle aeration.
The old and new builds use the same liquid geometry and source rules. The
foam now tracks cumulative rupture exposure in moving material coordinates.
Thin films accumulate damage faster; compressing, gas-rich films protect
their intact pores. Convergence and thickness also reduce gas venting in the
solver. Joining supports does not reset their rupture history or add gas.
The pore pattern is subcell and deterministic, not a resolved model of every
bubble. The venting coefficients are demo parameters, not measured for Mlaska.

Build with Python from this directory, then open the output in a WebGPU browser:

    python3 src/build.py
    node qa/lifetime33.cjs Camp-Mlaska-33.html
    node qa/layers32.cjs Camp-Mlaska-33.html
    node qa/arrival31.cjs Camp-Mlaska-33.html
    node qa/foam-front.cjs Camp-Mlaska-33.html

Use **L** for retreat and **M → Foam layers → Drained lattice** for the threads.
**Space** pauses and **.** steps 5 ms. Mode 17 is local *contact drive*, which
can be nonzero without any gas production; mode 19 orange shows actual
recent shingle source activity, while cyan shows remaining surface stock.
See [v32 notes](README-32.md) for the initial birth and turnover study and
the [v31 notes](README-31.md) for the previous demo controls and credits.
