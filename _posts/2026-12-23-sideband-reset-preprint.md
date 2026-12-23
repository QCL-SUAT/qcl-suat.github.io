---
layout: post
title: "实验室关于固定频率 transmon 比特全微波腔边带复位的预印本上线 arXiv"
title_en: "New Preprint on All-Microwave Reset of Fixed-Frequency Transmon Qubits via Cavity-Sideband Cooling Posted to arXiv"
date: 2026-12-23
tag: "科研进展"
tag_en: "Research"
permalink_en: "/en/news/sideband-reset-preprint.html"
excerpt_en: "The lab's new work is now on arXiv as a preprint (arXiv:2612.33779, submitted 21 December 2026): a resonant Rabi pulse on the XY line and a red sideband on the readout port turn the readout cavity into a reset pump for a fixed-frequency transmon, needing no extra hardware and no calibrated e–f pulse."
body_en: |
  The lab's new work is now on arXiv as a preprint (arXiv:2612.33779, submitted 21 December 2026).

  **All-microwave reset of fixed-frequency transmon qubits by resolved cavity-sideband cooling**

  Every cycle of control and readout needs a reset before the next one, and passive relaxation over a lifetime T1 of several hundred microseconds is too slow. A fixed-frequency transmon resists flux noise but has no frequency knob to reset with. A parity selection rule adds a further constraint: under weak drives the qubit-cavity single-excitation doublet is closed to first-order coupling, so a weak transverse drive at the doublet gap does nothing.

  The protocol uses only lines already on the chip. A resonant Rabi pulse on the XY line dresses the qubit; a red sideband drive on the readout port converts the dispersive coupling into an effective exchange, so one qubit excitation swaps resonantly with one cavity photon, which leaves through cavity loss. The system is pumped toward a dark dressed state. Drawing on open-system shortcuts to adiabaticity, the paper introduces an unwinding sequence that drains the cavity displacement before turning the Rabi pulse off, followed by a phase-locked pulse that maps the dark state onto the bare ground state. No extra hardware or calibrated e–f transition pulse is required.

  Simulations with a full-coupling transmon model, which keeps the exact levels, charge matrix elements, and the full multilevel charge-cavity exchange, show that at a readout-cavity linewidth of κ/2π = 0.25 MHz the optimized waveform resets the computational subspace in 6.04 μs including ringdown. The worst case over the computational subspace leaves a residual excited-state population of 5.46 × 10⁻⁴ and a joint ground-state fidelity of 0.9984; with realistic device noise (T1 = 300 μs, Tφ = 1 ms, thermal occupancy 10⁻³) these become 3.27 × 10⁻³ and 0.9947. Over a range of readout-cavity linewidths in the resolved-sideband regime the reset keeps a low residual excitation.

  Because both lines are already present, the protocol adds no control line, tunable element, dissipator, or auxiliary mode, offering a practical all-microwave reset for long-lived fixed-frequency transmons.

  Paper: [arXiv:2612.33779](https://arxiv.org/abs/2612.33779)
---

实验室的新工作已在 arXiv 上线，目前为预印本（arXiv:2612.33779，2026 年 12 月 21 日提交）。

**All-microwave reset of fixed-frequency transmon qubits by resolved cavity-sideband cooling**

每一次控制与读出的循环，都要在下一轮开始前先做复位；靠被动弛豫等上几百微秒的 T1 太慢。固定频率 transmon 不怕磁通噪声，却没有可以用来复位的频率旋钮，宇称选择定则还加了一道约束：在弱驱动下，比特与腔的单激发双重态内部不能直接耦合，所以在双重态间隙处的弱横向驱动不起作用。

这套协议只用芯片上本来就有的两条线。XY 线上的共振 Rabi 脉冲给比特穿衣；读出端口上的红边带驱动把色散耦合变成有效交换，于是比特的一个激发与腔里的一个光子共振互换，光子随腔损耗离开。系统被泵向暗穿衣态。借助开放系统绝热捷径技术，文中引入一段解穿衣序列：先把腔位移排空，再关闭 Rabi 脉冲，随后用一个锁相脉冲把暗态映到裸基态。整个过程不需要额外硬件，也不需要 e–f 跃迁上的定标脉冲。

在保留精确能级、电荷矩阵元与完整多能级电荷—腔交换的全耦合 transmon 模型中，数值模拟表明：读出腔线宽 κ/2π = 0.25 MHz 时，优化后的波形在 6.04 μs 内（含环落）完成计算子空间的复位；计算子空间的最坏情形下，残余激发态布居为 5.46 × 10⁻⁴，联合基态保真度为 0.9984；计入 T1 = 300 μs、Tφ = 1 ms、热光子占据 10⁻³ 的现实器件噪声后，两者分别变为 3.27 × 10⁻³ 与 0.9947。在分辨边带区域内一定范围的读出腔线宽上，这种复位都保持低残余激发。

因为两条线本来就有，这个方案不增加控制线、可调元件、耗散通道或辅助模式，为长相干时间的固定频率 transmon 提供了一种实用的全微波复位。

论文：[arXiv:2612.33779](https://arxiv.org/abs/2612.33779)
