---
layout: post
lang: "en"
title: "New Preprint on All-Microwave Reset of Fixed-Frequency Transmon Qubits via Cavity-Sideband Cooling Posted to arXiv"
date: 2026-12-23
tag: "Research"
permalink_zh: "/2026/12/23/sideband-reset-preprint.html"
---
The lab's new work is now on arXiv as a preprint (arXiv:2612.33779, submitted 21 December 2026).

**All-microwave reset of fixed-frequency transmon qubits by resolved cavity-sideband cooling**

Every cycle of control and readout needs a reset before the next one, and passive relaxation over a lifetime T1 of several hundred microseconds is too slow. A fixed-frequency transmon resists flux noise but has no frequency knob to reset with. A parity selection rule adds a further constraint: under weak drives the qubit-cavity single-excitation doublet is closed to first-order coupling, so a weak transverse drive at the doublet gap does nothing.

The protocol uses only lines already on the chip. A resonant Rabi pulse on the XY line dresses the qubit; a red sideband drive on the readout port converts the dispersive coupling into an effective exchange, so one qubit excitation swaps resonantly with one cavity photon, which leaves through cavity loss. The system is pumped toward a dark dressed state. Drawing on open-system shortcuts to adiabaticity, the paper introduces an unwinding sequence that drains the cavity displacement before turning the Rabi pulse off, followed by a phase-locked pulse that maps the dark state onto the bare ground state. No extra hardware or calibrated e–f transition pulse is required.

Simulations with a full-coupling transmon model, which keeps the exact levels, charge matrix elements, and the full multilevel charge-cavity exchange, show that at a readout-cavity linewidth of κ/2π = 0.25 MHz the optimized waveform resets the computational subspace in 6.04 μs including ringdown. The worst case over the computational subspace leaves a residual excited-state population of 5.46 × 10⁻⁴ and a joint ground-state fidelity of 0.9984; with realistic device noise (T1 = 300 μs, Tφ = 1 ms, thermal occupancy 10⁻³) these become 3.27 × 10⁻³ and 0.9947. Over a range of readout-cavity linewidths in the resolved-sideband regime the reset keeps a low residual excitation.

Because both lines are already present, the protocol adds no control line, tunable element, dissipator, or auxiliary mode, offering a practical all-microwave reset for long-lived fixed-frequency transmons.

Paper: [arXiv:2612.33779](https://arxiv.org/abs/2612.33779)
