Business: NexaVision Systems Pvt. Ltd. is a Tier-1 ADAS (Advanced Driver-Assistance Systems) manufacturer supplying global OEMs including Bosch, Continental, Aptiv, Magna, and Valeo. Plant 1 is in Pune, India.

Lines and products:
- Line 1 — Camera Module Assembly: CAM-FHD-01 (2MP FHD camera module), CAM-8MP-02 (8MP surround camera). Process: SMT pick-and-place → reflow oven → optical bonding → AOI.
- Line 2 — Radar ECU Assembly: RDR-77-03 (77 GHz radar ECU). Process: SMT → reflow oven → RF calibration bench → functional test.
- Line 3 — LiDAR Housing & Domain Controller: LDR-HS-04 (LiDAR housing assembly), DC-PRO-05 (ADAS domain controller PCB). Process: CNC machining → PCB integration → system-level test.

Shifts: Shift A (06:00–14:00), Shift B (14:00–22:00), Shift C/Night (22:00–06:00).

Key suppliers: Sony Semiconductor (image sensors), NXP Semiconductors (radar SoC, MCU), Rogers Corporation (RF substrate), Schott AG (optical glass), Murata (passive components), TE Connectivity (connectors), Shakti Metals (CNC blanks), Precision Bearings India (bearings).

KPIs and targets:
- Attainment = actual / planned output. ADAS target ≥ 96% (tighter than conventional auto).
- Rejection rate = rejected / inspected over 7 days. ADAS limit: solder defects < 1.5%, optical misalignment < 0.5%, RF calibration fail < 0.8%.
- PCB reflow changeover standard = 35 minutes per changeover per SOP-PR-12. Compare each changeover against this, not a daily total.
- Shift cover = on-hand stock / demand per shift. Below 1.5 shifts is critical for ADAS parts due to long supplier lead times.
- Shipments need a QA release per SOP-SH-02. OEM-specific PPM targets: Bosch < 5 PPM, Continental < 10 PPM, Aptiv < 8 PPM.

ADAS-specific defect classes (per SOP-QA-04 / IPC-A-610 Class 3 / ISO 26262):
- Class A (Critical / Safety): open circuit on safety-critical net, optical axis deviation > 0.1°, radar range error > 2%.
- Class B (Major / Functional): solder bridge on RF trace, sensor pixel cluster defect > 4 px, missing LPDDR4 component.
- Class C (Minor / Cosmetic): flux residue on non-critical pad, label misalignment, cosmetic scratch on housing.

How things connect: PCB reflow changeover downtime on Line 2 lowers Radar ECU attainment; image sensor shortage from Sony delays Camera Module output on Line 1; ADAS Class A/B defects trigger containment and delay QA release; held QA release delays OEM shipments; Bosch and Continental have zero-tolerance escalation if 2 consecutive shipments miss PPM target.

SOPs available:
- SOP-PR-12_PCB_Reflow_Changeover.pdf — reflow oven changeover steps, safety checks, process parameters.
- EHS-LOTO-01_Lockout_Tagout.pdf — lockout/tagout and zero-energy verification procedure.
- SOP-QA-04_Defect_Limits.pdf — ADAS defect classification, control limits, containment.
- SOP-MN-07_Machine_Fault_Response.pdf — machine fault response and reliability engineering.
- SOP-IN-03_Material_Shortage.pdf — material shortage management and supply chain continuity.
- SOP-SH-02_Dispatch_QA_Release.pdf — OEM dispatch and QA release procedure.
