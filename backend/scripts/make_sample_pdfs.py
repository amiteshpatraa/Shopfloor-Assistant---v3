"""Generate production-grade SOP and EHS documents for NexaVision Systems Pvt. Ltd.
   ADAS Tier-1 manufacturer supplying global OEMs.

   Usage:
       .venv/bin/python scripts/make_sample_pdfs.py

   Each document follows IATF 16949 / ASPICE document conventions.
   Sections start on the same page unless a section begins with \\f (force new page).
   The knowledge agent cites sections by their heading numbers, so keep numbering stable.
"""
from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).resolve().parent.parent / "documents"

HEADER_COLOR = (28, 26, 53)     # NexaVision navy
ACCENT_COLOR = (160, 74, 28)    # NexaVision amber-orange
LINE_COLOR = (220, 215, 210)

COMPANY = "NexaVision Systems Pvt. Ltd."
FOOTER_NOTE = (
    "CONTROLLED DOCUMENT  |  NexaVision Systems Pvt. Ltd.  |  "
    "Uncontrolled if printed  |  Refer to QMS portal for latest revision."
)


# ---------------------------------------------------------------------------
# Document content -- written at research-paper depth for an ADAS Tier-1
# ---------------------------------------------------------------------------
DOCS = {

    # ------------------------------------------------------------------ PR-12
    "SOP-PR-12_PCB_Reflow_Changeover.pdf": (
        "SOP-PR-12  PCB Reflow Oven Changeover Procedure",
        "Rev 5.1  |  Owner: Manufacturing Engineering  |  Approved: VP Operations",
        [
            (
                "1. Purpose and Scope",
                "1.1  Purpose\n"
                "This Standard Operating Procedure (SOP) defines the mandatory sequence, safety controls, "
                "and quality verification steps for performing a changeover of the SMT (Surface-Mount Technology) "
                "reflow oven profile between ADAS product families on Line 2 (Camera Module Assembly) and "
                "Line 3 (Radar ECU Assembly) at NexaVision Systems Pune Plant 1.\n\n"
                "1.2  Scope\n"
                "Applies to all reflow oven changeovers on the Heller 1964 MK-5 and BTU Pyramax 150N ovens. "
                "Excludes solder paste printer changeover (refer SOP-PR-18) and stencil replacement "
                "(refer SOP-QA-11). This procedure is mandatory whenever the product SKU changes within "
                "or across a shift.\n\n"
                "1.3  Regulatory and Standards Basis\n"
                "IPC-J-STD-001 (Requirements for Soldering Electrical and Electronic Assemblies), "
                "IPC-7711/7721 (Rework, Repair and Modification of Electronic Assemblies), "
                "IATF 16949:2016 Clause 8.5.1 (Control of Production Processes), "
                "ASPICE PAM 3.1 MAN.3 (Project Management), "
                "ISO 26262 Part 2 Clause 6 (Management of Safety Activities), "
                "NexaVision QPMS-001 (Quality and Process Management System), and "
                "Customer-Specific Requirements: Bosch CSR-2024, Continental CSR-7, Mobileye PLM-23."
            ),
            (
                "2. Standard Changeover Time and Targets",
                "2.1  Time Target\n"
                "The standard reflow oven changeover from last-off of the outgoing product to first-off "
                "approval of the incoming product is 28 minutes. Planned changeovers scheduled in the "
                "shift production plan are SMED-Category A. Unplanned changeovers triggered by a "
                "customer ECR (Engineering Change Request) or a production rescheduling are SMED-Category B "
                "and must be recorded in the downtime log under reason 'PCB Profile Changeover - Unplanned'.\n\n"
                "2.2  OEE Impact Tracking\n"
                "Every changeover event (planned or unplanned) is logged with start timestamp, "
                "end timestamp, operator ID, and oven asset ID. If changeover time on any single line "
                "exceeds 35 minutes in a shift, the manufacturing engineer and shift supervisor are "
                "notified via the MES alert system. Repeat exceedances over three consecutive shifts "
                "trigger a Kaizen event (refer NXV-CI-04 Continuous Improvement Process)."
            ),
            (
                "3. Pre-Changeover Safety Checks",
                "3.1  Thermal Hazard Assessment\n"
                "The reflow oven operates at peak zone temperatures between 240 degC and 260 degC "
                "(lead-free SAC305 profile). No personnel shall approach oven exit rails or open any "
                "oven access panel until the zone 7 (cooling zone) rail temperature is below 50 degC, "
                "confirmed via the oven HMI temperature readout and independently verified with a "
                "calibrated infrared thermometer (NXV asset tag: IR-THM-002 to 006).\n\n"
                "3.2  Electrical Isolation - LOTO\n"
                "Lockout-Tagout as per EHS-LOTO-01 Rev 3.2 is mandatory before any mechanical "
                "adjustment inside the oven conveyance system (chain-width adjustment, rail height "
                "setting, or mesh belt tensioning). The oven control panel main isolator is at position "
                "ISO-01 on the rear left of the cabinet. Each operator performing the changeover applies "
                "a personal LOTO padlock and a yellow danger tag bearing name, employee ID, and "
                "timestamp. Never remove another person's lock under any circumstance.\n\n"
                "3.3  ESD Controls\n"
                "ADAS camera and radar PCBs contain Class-1A ESD-sensitive devices (sensitivity "
                "< 100 V HBM per JEDEC JS-001). All operators must verify wrist-strap continuity "
                "< 10 Mohm using the ESD checker at Line 2 / Line 3 entry gates before touching "
                "any PCB or PCB carrier. ESD event logging is mandatory (refer SOP-QA-14)."
            ),
            (
                "\\f4. Changeover Execution Steps",
                "Step 1  -  Last-Off Verification (3 min)\n"
                "Confirm the last PCB panel of the outgoing product has exited the cooling zone. "
                "Record the last board serial number in the MES traveller. Set the oven to 'Standby' mode "
                "via the HMI. Do NOT power off the oven; standby mode maintains nitrogen atmosphere in "
                "the tunnel (required for void-free soldering on the incoming product).\n\n"
                "Step 2  -  Rail Width and Transport Speed Adjustment (6 min)\n"
                "Open the front access hood (magnetic safety interlock will cut conveyor drive; "
                "confirm conveyor LED goes amber before proceeding). Adjust rail width to the value "
                "specified in the Product Setup Sheet (PSS) for the incoming SKU. Rail width tolerances: "
                "+/- 0.3 mm. Set transport speed (cm/min) as per PSS. Record both values in the "
                "Changeover Log Form NXV-MFG-CO-01.\n\n"
                "Step 3  -  Thermal Profile Load (5 min)\n"
                "At the oven HMI, navigate to Profile Manager > Load Saved Profile. "
                "Select the validated profile file for the incoming product SKU. "
                "Profile file naming convention: [LINE]-[SKU]-[SOLDER_ALLOY]-[REV] "
                "(e.g., L2-CAM-FHD-SAC305-R04). Confirm all 10 zone setpoints match the "
                "Process Validation Report (PVR) for that SKU. Never manually edit a zone "
                "setpoint without a formal process change order (PCO).\n\n"
                "Step 4  -  Nitrogen Purity and Flux Residue Verification (4 min)\n"
                "Verify tunnel N2 purity >= 99.5% O2 < 100 ppm via the inline O2 sensor display. "
                "Inspect the flux extraction system; replace flux collection tray if residue "
                "volume exceeds the 50% fill mark. A saturated flux tray causes flux vapour "
                "redeposition on board surfaces (cosmetic and reliability defect).\n\n"
                "Step 5  -  Profile Stabilisation Soak (8 min)\n"
                "Allow oven to reach steady-state across all 10 zones. Steady-state is confirmed "
                "when all zone temperatures are within +/- 2 degC of their setpoints for a "
                "continuous 5-minute window. The HMI displays a 'Profile Ready' green banner.\n\n"
                "Step 6  -  First-Off Profiling and Approval (2 min)\n"
                "Run one PCB panel (or one board if single-up) through the oven. "
                "Inspect via AOI (Automated Optical Inspection) on the Line 2/3 AOI station. "
                "Quality inspector records the first-off inspection result in MES. "
                "If AOI pass and visual check passes, sign the Changeover Log and release line. "
                "If fail, repeat from Step 3 (profile adjustment requires PCO unless within "
                "engineering-defined tuning limits specified in PVR)."
            ),
            (
                "5. First-Off Approval Criteria",
                "5.1  Solder Joint Acceptance\n"
                "Solder joints are assessed per IPC-A-610 Class 3 (Automotive / Safety-Critical). "
                "No cold joints, insufficient heel fillets, component misalignment > 25% pad width, "
                "solder balls > 0.13 mm, or bridging are permitted on first-off.\n\n"
                "5.2  Camera Module Specific Criteria\n"
                "On Camera FHD (CAM-FHD) and Camera 8MP (CAM-8MP) boards: "
                "image sensor array solder joints inspected at 50x magnification. "
                "X-Ray inspection (Yxlon FF35CT) mandatory for BGA devices. "
                "Void percentage in BGA joints must be < 25% per die per IPC-7095D.\n\n"
                "5.3  Radar ECU Specific Criteria\n"
                "On Radar ECU (RDR-77) boards: RF launch pad solder joints must pass "
                "50-ohm impedance continuity (measured with NXV-RF-TF-02 test fixture) "
                "within +/- 5 ohm. Radar absorber tile bonding torque check: 0.4 Nm."
            ),
            (
                "\\f6. Recording, Escalation, and Continuous Improvement",
                "6.1  Documentation Requirements\n"
                "Changeover Log Form NXV-MFG-CO-01 (paper + MES digital entry) must be completed "
                "within 10 minutes of line restart. Retain for 15 years per customer traceability "
                "requirements (Bosch CSR-2024 Clause 7.3, Continental CSR-7 Clause 5.2.1).\n\n"
                "6.2  Escalation Thresholds\n"
                "Changeover time > 35 min (single event): manufacturing engineer notified immediately.\n"
                "Three consecutive changeovers > 35 min on same line: quality hold on that line, "
                "shift supervisor escalation, Kaizen event opened within 24 hours.\n"
                "First-off failure two consecutive changeovers: line stopped, process engineering "
                "review, customer notification per IATF 16949 Clause 8.7.1 if any non-conforming "
                "product escaped.\n\n"
                "6.3  SMED Improvement Targets\n"
                "NexaVision targets a 10% reduction in changeover time each fiscal year per the "
                "Operational Excellence roadmap (NXV-OE-2025). Current 28-minute target was "
                "achieved from 42 minutes in FY2023 through fixture standardisation and "
                "parallel tasking of Steps 2 and 3."
            ),
        ]
    ),

    # ------------------------------------------------------------------ LOTO
    "EHS-LOTO-01_Lockout_Tagout.pdf": (
        "EHS-LOTO-01  Lockout-Tagout (LOTO) and Zero-Energy Verification",
        "Rev 3.2  |  Owner: EHS Department  |  Approved: Chief EHS Officer",
        [
            (
                "1. Purpose, Scope, and Legal Basis",
                "1.1  Purpose\n"
                "This Energy Control Procedure establishes the mandatory Lockout-Tagout (LOTO) "
                "protocol to protect NexaVision Systems employees, contractors, and visitors from "
                "the unexpected energisation, start-up, or release of stored energy during "
                "servicing, cleaning, maintenance, and die or tooling changeover activities.\n\n"
                "1.2  Scope\n"
                "Applies to all production equipment at NexaVision Plant 1 Pune, Plant 2 Brno "
                "(Czech Republic), and Plant 3 Wolfsburg (Germany). Equipment categories covered: "
                "SMT reflow ovens, pick-and-place machines, wave soldering units, stencil printers, "
                "injection moulding presses (housing and lens moulding), CNC machining centres, "
                "robotic assembly cells, conveyor systems, and test equipment with electrical "
                "supplies > 50 V AC or 75 V DC.\n\n"
                "1.3  Legal and Standards Basis\n"
                "OSHA 29 CFR 1910.147 (Control of Hazardous Energy), "
                "Factory Act 1948 (India) Sections 21-22, "
                "ISO 45001:2018 Clause 8.1.2 (Hierarchy of Controls), "
                "IATF 16949:2016 Clause 7.1.4 (Work Environment), "
                "IEC 60204-1 (Safety of Machinery - Electrical Equipment), "
                "NexaVision EHS Policy EHS-POL-001."
            ),
            (
                "2. Energy Source Identification and Hazard Categories",
                "2.1  Energy Source Inventory\n"
                "Before any LOTO activity, identify all hazardous energy sources on the "
                "equipment using the Machine-Specific LOTO Diagram posted at the equipment "
                "(controlled by EHS; refer NXV-EHS-LOTO-REG for the master register).\n\n"
                "2.2  Electrical Energy (Cat E1)\n"
                "Main supply voltages: 415 V 3-phase 50 Hz (India plants), 400 V 3-phase 50 Hz "
                "(Europe plants). Reflow oven heaters operate at 415 V. Capacitor banks in "
                "servo drives retain lethal charge for up to 60 seconds after main isolation; "
                "wait full 60 seconds before opening any drive cabinet.\n\n"
                "2.3  Thermal Energy (Cat T1)\n"
                "Reflow oven zones and wave solder pots retain temperatures up to 260 degC. "
                "No approach to rail or solder pot surfaces until temperature < 50 degC "
                "confirmed by calibrated IR thermometer.\n\n"
                "2.4  Pneumatic Energy (Cat P1)\n"
                "Compressed air rail pressure: 6-8 bar. Bleed all pneumatic circuits using "
                "the bleed valve (colour-coded RED) on each machine pneumatic panel "
                "before opening any pneumatic sub-assembly.\n\n"
                "2.5  Gravitational Energy (Cat G1)\n"
                "Robotic arms and press slides may fall under gravity after isolation. "
                "Support with rated mechanical prop before work below any elevated element."
            ),
            (
                "\\f3. LOTO Procedure - Mandatory Sequence",
                "Step 1  -  Notify Affected Personnel (1 min)\n"
                "Inform all operators working on or near the equipment that it is being de-energised "
                "for maintenance. Record notification in the LOTO log.\n\n"
                "Step 2  -  Identify All Energy Sources (1 min)\n"
                "Consult the Machine-Specific LOTO Diagram. Identify main electrical isolator, "
                "pneumatic bleed valves, thermal zone status (oven HMI), and any "
                "secondary energy sources (UPS circuits, capacitor banks).\n\n"
                "Step 3  -  Shut Down Equipment Using Normal Stop Procedure (1 min)\n"
                "Use the equipment's standard HMI shutdown sequence. Do NOT use an emergency stop "
                "as the primary de-energisation method (E-stops are for emergency use only "
                "per IEC 60204-1 Clause 10.7).\n\n"
                "Step 4  -  Isolate All Energy Sources (1 min)\n"
                "Turn the main electrical isolator to OFF. Engage the hasp. "
                "Bleed all pneumatic circuits. Close all manual gas or coolant valves if present. "
                "Confirm oven HMI shows 'Main Power Off' or equivalent.\n\n"
                "Step 5  -  Apply Personal LOTO Lock and Tag (1 min)\n"
                "Each person performing work applies ONE personal padlock (NexaVision-issued, "
                "unique serial number registered to employee ID) to the hasp. "
                "Attach a yellow danger tag: name, employee ID, date, time, work description. "
                "If multiple people, use a LOTO hasp with sufficient lock holes (carry extras "
                "from EHS cabinet at each work station).\n\n"
                "Step 6  -  Verify Zero Energy State (2 min)\n"
                "Attempt to restart the machine using the normal start button. Machine must NOT start. "
                "Use a calibrated test meter to verify 0 V on the main terminal block. "
                "Check pneumatic pressure gauge reads 0 bar. Wait 60 seconds for capacitor discharge "
                "if any servo drive cabinet is open. Record verification result in LOTO log.\n\n"
                "Step 7  -  Perform Maintenance or Changeover Work\n"
                "Work may now proceed safely.\n\n"
                "Step 8  -  Restoration and Re-Energisation\n"
                "Remove all tools and components from inside the machine. Refit all safety guards. "
                "Clear all personnel from the equipment. Each person who applied a lock removes "
                "ONLY their own lock. Confirm all locks removed before attempting re-energisation. "
                "Restore energy using the reverse of Step 4. Notify all affected personnel "
                "that the equipment is being re-energised before starting.\n\n"
                "Step 9  -  Complete LOTO Log\n"
                "Record re-energisation time and confirm zero incidents in the LOTO log. "
                "Retain logs for 5 years per ISO 45001 Clause 10.1."
            ),
            (
                "4. Group LOTO for Multi-Trade Activities",
                "When multiple trades (electrical, mechanical, process) work on the same equipment "
                "simultaneously, a Group LOTO coordinator (qualified senior technician or EHS officer) "
                "is designated. The coordinator applies a primary lock and retains the group key in "
                "a lockbox. Each individual trade applies their personal lock to the lockbox. "
                "No individual lock may be removed until the lockbox key is released by the coordinator. "
                "Group LOTO events must be pre-approved by EHS and recorded as a Permit to Work."
            ),
            (
                "5. Contractor and Visitor Controls",
                "5.1  Contractors performing maintenance must demonstrate LOTO competence "
                "during site induction. NexaVision LOTO equipment is provided; contractor "
                "equipment must be inspected and approved by EHS before use.\n\n"
                "5.2  Visitors are not permitted within the LOTO exclusion zone (marked by "
                "red-and-white barrier tape) during any LOTO activity.\n\n"
                "5.3  Violation of LOTO procedures is grounds for immediate contract termination "
                "and removal from site. Serious violations are reported to the Factory Inspector "
                "as required by law."
            ),
        ]
    ),

    # ------------------------------------------------------------------ QA-04
    "SOP-QA-04_Defect_Limits.pdf": (
        "SOP-QA-04  Defect Classification, Control Limits, and Containment",
        "Rev 3.0  |  Owner: Quality Assurance  |  Approved: Chief Quality Officer",
        [
            (
                "1. Purpose and Standards Basis",
                "1.1  Purpose\n"
                "This document defines the defect classification system, statistical process control "
                "(SPC) limits, in-process and outgoing quality inspection criteria, and the "
                "mandatory containment and escalation procedure for NexaVision ADAS products "
                "supplied to global OEM customers.\n\n"
                "1.2  Standards Basis\n"
                "IPC-A-610 Rev H Class 3 (Automotive / Safety-Critical Assemblies), "
                "ISO/TS 16949 / IATF 16949:2016 Clause 9.1.1 (Monitoring, Measurement, Analysis), "
                "AIAG Core Tools: FMEA 4th Edition (Process FMEA), APQP 2nd Edition, "
                "AIAG SPC 2nd Edition (Statistical Process Control), "
                "Customer-Specific: Bosch QA-Requirements Rev 2024-07, "
                "ISO 26262 Part 8 Clause 6 (Requirements Decomposition), "
                "ASPICE PAM 3.1 SWE.5 / SUP.1 (Software Unit Test / Quality Assurance)."
            ),
            (
                "2. Defect Severity Classification",
                "2.1  Critical Defect (Class C)\n"
                "A defect that could directly cause or contribute to functional failure of an "
                "ADAS safety function (e.g., camera image loss, radar false target, "
                "LiDAR range error). Zero tolerance: any Critical defect triggers immediate "
                "line stop, lot quarantine, and OEM notification within 4 hours.\n\n"
                "2.2  Major Defect (Class M)\n"
                "A defect that reduces product reliability below OEM warranty requirements "
                "or violates form/fit/function without immediate safety impact. "
                "Acceptance Number: AQL 0.065 per ANSI/ASQ Z1.4 for automotive. "
                "Lot exceeding AQL triggers 100% sort and Process FMEA review.\n\n"
                "2.3  Minor Defect (Class m)\n"
                "Cosmetic or workmanship defect with no functional or reliability impact. "
                "Acceptance Number: AQL 0.4. Trending > 2% triggers process review.\n\n"
                "2.4  ADAS-Specific Defect Classes\n"
                "Optical Haze (Class C): lens or imaging array contamination > 0.5 delta-E "
                "versus reference measured at EOL camera test bench.\n"
                "RF Detuning (Class C): radar antenna return loss deviation > 3 dB from "
                "golden unit at 76-77 GHz sweep.\n"
                "BGA Void Excess (Class M): X-ray measured void area > 25% per JEDEC J-STD-020.\n"
                "ESD Damage (Class C): any ESD event trace at AOI or electrical test triggers "
                "full board scrapping; no rework permitted on ESD-damaged ADAS boards."
            ),
            (
                "\\f3. Statistical Process Control (SPC) Limits",
                "3.1  Rejection Rate Control Limit\n"
                "The plant upper control limit (UCL) for rejection rate is 2.0% of "
                "inspected units on a rolling 7-calendar-day window per product family. "
                "Products are grouped: Camera (CAM-FHD, CAM-8MP), Radar ECU (RDR-77), "
                "LiDAR Housing (LDR-HS), Domain Controller PCB (DC-PRO).\n\n"
                "3.2  SPC Chart Requirements\n"
                "P-charts (proportion defective) are maintained in the MES for each product "
                "family and each defect type. Control charts are reviewed daily by the "
                "shift quality lead and weekly by the QA manager. Any point outside the UCL "
                "or any run of 8 consecutive points above the centre line triggers a "
                "Western Electric Rule violation and requires immediate investigation.\n\n"
                "3.3  Process Capability Targets\n"
                "Cpk >= 1.67 for all ADAS safety-critical CTQs (Critical to Quality characteristics "
                "per Process FMEA RPN > 100). Cpk >= 1.33 for all other quality characteristics. "
                "Capability re-evaluation is mandatory after any tooling change, machine overhaul, "
                "or engineering change order."
            ),
            (
                "4. Specific Defect Inspection Criteria",
                "4.1  Solder Bridging\n"
                "Zero solder bridges on any ADAS PCB. AOI sensitivity set to detect bridges "
                "> 0.05 mm on 0201 and larger components. Confirm AOI program qualification "
                "per SOP-QA-09 (AOI Program Validation).\n\n"
                "4.2  Component Misalignment\n"
                "Misalignment exceeding 25% of pad width in X or Y direction is a Major defect. "
                "Tombstoning is a Critical defect on any power or RF component.\n\n"
                "4.3  Solder Voiding in BGAs\n"
                "X-ray mandatory for all BGA devices on Camera and Radar boards. "
                "Inspect per IPC-7095D. Void area > 25% per die: Major defect, 100% sort, "
                "process root cause analysis. Void area > 50% per die: Critical defect, lot stop.\n\n"
                "4.4  Optical Contamination\n"
                "Post-assembly camera modules are 100% inspected on the optical test bench "
                "(Cognex In-Sight 9000 with custom ADAS target chart). "
                "Any contamination visible in the sensor active area is a Critical defect. "
                "Haze delta-E > 0.5 or MTF at Nyquist < 60% of spec: Critical reject."
            ),
            (
                "5. Containment and Escalation Procedure",
                "5.1  Level 1 Containment - Line Stop\n"
                "Triggered when: any Critical defect found; or rejection rate exceeds UCL; "
                "or AOI false-call rate drops below 95% detection efficiency.\n"
                "Actions within 30 minutes: stop affected machine or line, quarantine all "
                "product since last good inspection point, notify shift quality lead and "
                "shift production supervisor.\n\n"
                "5.2  Level 2 Containment - Customer Notification\n"
                "If any non-conforming product may have shipped to an OEM customer, "
                "the QA Manager notifies the customer quality contact within 4 hours "
                "per IATF 16949 Clause 8.7.1 and customer-specific requirements. "
                "A 8D Problem-Solving Report (NXV-QA-8D-001 template) is opened within 24 hours.\n\n"
                "5.3  Level 3 Containment - CAPA and Root Cause\n"
                "Corrective Action (CA): implemented and verified within 30 days. "
                "Preventive Action (PA): updated Process FMEA and control plan within 45 days. "
                "Effectiveness verification: 90-day monitoring period with weekly SPC review. "
                "CAPA is closed only by QA Manager sign-off."
            ),
        ]
    ),

    # ------------------------------------------------------------------ MN-07
    "SOP-MN-07_Machine_Fault_Response.pdf": (
        "SOP-MN-07  Machine Fault Response and Reliability Engineering Protocol",
        "Rev 2.3  |  Owner: Maintenance Engineering  |  Approved: VP Manufacturing",
        [
            (
                "1. Purpose and Scope",
                "1.1  Purpose\n"
                "This procedure defines the response time standards, diagnostic protocol, "
                "reliability data collection requirements, and escalation criteria for "
                "unplanned machine stoppages at NexaVision Systems manufacturing plants. "
                "It supports the company's target OEE (Overall Equipment Effectiveness) "
                "of >= 85% on ADAS production lines (Camera, Radar ECU, LiDAR Housing).\n\n"
                "1.2  Scope\n"
                "All production equipment with an asset value > INR 5 lakhs and/or used in "
                "the manufacture of safety-related ADAS products. Includes SMT machines, "
                "reflow ovens, test handlers, robotic assembly cells, CNC machining centres, "
                "and injection moulding presses.\n\n"
                "1.3  Standards Basis\n"
                "ISO 55001:2014 (Asset Management), SEMI E10 (Equipment Reliability and "
                "Maintainability), IATF 16949:2016 Clause 7.1.3 (Infrastructure), "
                "NexaVision PM-001 (Preventive Maintenance Programme), "
                "NexaVision OEE-002 (OEE Measurement and Reporting Standard)."
            ),
            (
                "2. Response Time Standards",
                "2.1  Priority Classification\n"
                "P1 - Safety Critical: Equipment fault involving risk to personnel or product "
                "that may impact OEM shipment within 2 hours. Maintenance response: acknowledge "
                "within 5 minutes, technician on-site within 10 minutes.\n\n"
                "P2 - Production Critical: Equipment fault causing line stop with no immediate "
                "safety risk; affects OEM delivery within the shift. Acknowledge within 10 minutes, "
                "technician on-site within 20 minutes.\n\n"
                "P3 - Standard: Equipment fault not causing immediate line stop (e.g., "
                "secondary system degradation, sensor warning). Acknowledge within 30 minutes, "
                "planned resolution within same shift.\n\n"
                "2.2  Maintenance Ticket (MT) System\n"
                "Every unplanned stoppage generates a mandatory Maintenance Ticket in the CMMS "
                "(Computerised Maintenance Management System; NexaVision uses SAP PM module). "
                "Required fields: asset ID, fault description, downtime start timestamp, "
                "operator report, priority classification, and assigned technician. "
                "Tickets must be opened within 5 minutes of fault occurrence."
            ),
            (
                "\\f3. Diagnostic Protocols for Key Fault Types",
                "3.1  SMT Pick-and-Place Nozzle / Feeder Fault\n"
                "Symptoms: component miss, vision error, or feeder jam alarm.\n"
                "Diagnosis step 1: check nozzle ID on HMI versus component in rejected board image.\n"
                "Diagnosis step 2: clean nozzle with IPA and lint-free cloth; test place on dummy board.\n"
                "Diagnosis step 3: if fault repeats, replace nozzle from NXV consumables store "
                "(Part catalogue NXV-MNT-CSM). Re-run vision calibration per machine OEM manual.\n"
                "Diagnosis step 4: if feeder jam, clear jam per feeder OEM SOP and verify tape "
                "pitch; replace feeder if jam repeats within same shift.\n"
                "Resolution target: P2, within 20 minutes.\n\n"
                "3.2  Reflow Oven Zone Temperature Deviation\n"
                "Symptoms: zone temperature alarm on HMI; out-of-spec solder joints on AOI.\n"
                "Diagnosis step 1: compare actual zone temperature versus setpoint. "
                "Deviation > 5 degC triggers immediate standby mode.\n"
                "Diagnosis step 2: check thermocouple (TC) continuity on the zone controller. "
                "Replace TC if open circuit (Part NXV-MNT-TC-01 to TC-10 by zone).\n"
                "Diagnosis step 3: if TC OK, check nitrogen flow rate; low N2 flow causes "
                "uneven heat distribution. Verify N2 pressure >= 5 bar at oven inlet.\n"
                "Diagnosis step 4: check zone heating element resistance (should be 15-25 ohm "
                "per element). Replace if out of range (P1 task; notify OEM field service if "
                "replacement needed within customer lead time window).\n"
                "Resolution target: P1 if OEM shipment at risk, otherwise P2.\n\n"
                "3.3  Optical Sensor / Vision System Fault\n"
                "Symptoms: inspection camera alarm; vision processor timeout; "
                "consistent false-fail or false-pass on AOI.\n"
                "Diagnosis step 1: clean camera lens with approved IPA wipe. "
                "Re-run reference image calibration on AOI software.\n"
                "Diagnosis step 2: check illumination ring LED brightness (measure with "
                "calibrated lux meter; acceptable range per AOI OEM specification).\n"
                "Diagnosis step 3: check cable continuity from camera to processor. "
                "Replace Ethernet/GigE cable if frame drop rate > 0.01%.\n"
                "Diagnosis step 4: if fault persists after three attempts within one shift, "
                "replace camera unit (Part NXV-MNT-AOI-CAM); book OEM field calibration.\n\n"
                "3.4  Pneumatic Pressure Drop\n"
                "Symptoms: actuator velocity alarm; gripper failure; press hold pressure alarm.\n"
                "Diagnosis step 1: check plant air supply pressure at the junction box; "
                "must be >= 6 bar. If supply < 6 bar, notify facilities.\n"
                "Diagnosis step 2: isolate machine pneumatic circuit and pressure-test for leaks "
                "(apply soapy water solution to all fittings and hoses).\n"
                "Diagnosis step 3: drain and inspect the air filter bowl; replace filter element "
                "if blocking evident (Part NXV-MNT-PNE-FLT).\n"
                "Diagnosis step 4: check solenoid valve coil resistance (12-24 V DC coils: "
                "50-100 ohm typical). Replace faulty solenoid (Part NXV-MNT-SOL per asset list)."
            ),
            (
                "4. Reliability Data Collection and RCM",
                "4.1  Mean Time Between Failures (MTBF) Tracking\n"
                "MTBF is calculated monthly per asset in the CMMS. Target MTBF >= 480 operating "
                "hours for P1/P2 category machines. Assets falling below 240 hours MTBF for "
                "three consecutive months are escalated to the Reliability Engineering team "
                "for Reliability-Centred Maintenance (RCM) analysis.\n\n"
                "4.2  Mean Time to Repair (MTTR) Target\n"
                "MTTR target: <= 22 minutes for P2 faults. MTTR is calculated as "
                "total repair minutes / number of repair events per asset per month. "
                "MTTR is reviewed at the monthly maintenance performance meeting.\n\n"
                "4.3  Failure Mode and Spares Strategy\n"
                "RCM analysis output feeds the Recommended Spare Parts List (NXV-MNT-SPL). "
                "Critical spares with lead time > 2 weeks are held in the on-site stores "
                "(minimum stock: 1 unit). Spares consumption is reviewed quarterly and "
                "replenished via the standard purchase order process."
            ),
        ]
    ),

    # ------------------------------------------------------------------ IN-03
    "SOP-IN-03_Material_Shortage.pdf": (
        "SOP-IN-03  Material Shortage Management and Supply Chain Continuity",
        "Rev 2.4  |  Owner: Materials Planning & Procurement  |  Approved: VP Supply Chain",
        [
            (
                "1. Purpose and Context",
                "1.1  Purpose\n"
                "This procedure governs the identification, classification, escalation, and "
                "resolution of material shortages affecting ADAS production lines at NexaVision "
                "Systems. It addresses both lineside component shortages and upstream supply chain "
                "disruptions impacting the global supplier network spanning 18 countries.\n\n"
                "1.2  NexaVision Supply Chain Context\n"
                "NexaVision sources ADAS-critical components from: "
                "semiconductor foundries (image sensors, radar ICs, MCUs via ON Semi, Sony, NXP); "
                "optical glass suppliers (Schott AG, Nikon Precision); "
                "RF substrate manufacturers (Rogers Corporation, Taconic); "
                "mechanical and structural suppliers (Tier-2: 240+ suppliers across India, "
                "Germany, Czech Republic, Japan, South Korea, Taiwan).\n\n"
                "1.3  Standards Basis\n"
                "IATF 16949:2016 Clause 8.4 (External Provider Control), "
                "ISO 28000:2022 (Supply Chain Security), "
                "AIAG-VDA FMEA Handbook (Supply Chain Risk), "
                "NexaVision SCM-001 (Supply Chain Management Policy), "
                "Customer requirements: Bosch Purchasing Conditions 2024, "
                "Continental SQ Guideline 2023."
            ),
            (
                "2. Safety Stock Policy and Shortage Classification",
                "2.1  Safety Stock Rule\n"
                "Every component in the NexaVision Bill of Materials (BOM) has a "
                "defined Safety Stock Quantity (SSQ) maintained in the ERP system (SAP S/4HANA). "
                "SSQ is calculated as: SSQ = (Daily Demand x Supplier Lead Time x Coverage Factor). "
                "Coverage Factor: 1.5 for single-sourced ADAS-critical semiconductors; "
                "1.2 for dual-sourced mechanical components.\n\n"
                "2.2  Shortage Classification\n"
                "Green: On-hand >= SSQ. No action required.\n"
                "Amber - Shortage Risk: On-hand < SSQ but >= 1 shift of demand. "
                "Reviewed at every shift-start meeting. Materials planner raises expedite flag "
                "in ERP within 2 hours of detection.\n"
                "Red - Critical Shortage: On-hand < 1 shift of demand. "
                "Immediate escalation to VP Supply Chain, Production Director, and "
                "account manager for the affected OEM customer. "
                "Production re-sequencing meeting convened within 1 hour.\n"
                "Black - Line Stop Risk: On-hand = 0 or will reach 0 during current shift. "
                "Line stop authorised if no approved substitution available. "
                "OEM customer notification mandatory within 2 hours per contractual SLA."
            ),
            (
                "\\f3. Lineside Replenishment Protocol",
                "3.1  Standard Replenishment\n"
                "Lineside supermarkets are replenished using a Kanban two-bin system. "
                "Components are staged at the production line 45 minutes before the planned "
                "consumption window. Coil stock (for SMT reflow), optical glass sub-assemblies, "
                "and RF substrates are managed as full-pallet lineside buffers with min/max levels "
                "set in the MES.\n\n"
                "3.2  Emergency Replenishment\n"
                "For Red or Black shortage components, the materials planner authorises direct "
                "factory-to-line emergency replenishment bypassing the standard Kanban loop. "
                "Emergency replenishment is documented in the ERP as a 'Hot Job' movement "
                "and reviewed at the weekly supply-demand S&OP meeting to prevent recurrence.\n\n"
                "3.3  Wait Time Recording\n"
                "Any line stoppage caused by material unavailability must be recorded in the MES "
                "downtime log under reason 'Material Wait' with the specific part code and "
                "quantity in the notes field. This data feeds the monthly OEE report and the "
                "supplier performance scorecard."
            ),
            (
                "4. Semiconductor and Long-Lead-Time Component Strategy",
                "4.1  Procurement Lead Time Classification\n"
                "Standard lead time components (< 8 weeks): managed with 1.5x SSQ buffer.\n"
                "Long lead time (8-26 weeks): managed with 3x SSQ and rolling 12-month "
                "forward purchase commitment with approved supplier.\n"
                "Allocation risk (26+ weeks; typical for automotive-grade image sensors and "
                "radar ICs during semiconductor capacity constraints): managed via "
                "strategic inventory contracts (NXV-SCM-SIC programme) holding "
                "up to 6 months of supply at the bonded warehouse (Pune SEZ, 3PL partner "
                "DHL Supply Chain).\n\n"
                "4.2  Multi-Sourcing and Qualification\n"
                "NexaVision targets dual-sourcing for all components with annual consumption "
                "> INR 50 lakhs or single-source risk rating High per the Supply Risk Matrix "
                "(NXV-SCM-SRM). Second-source qualification follows PPAP Level 3 requirements "
                "per AIAG PPAP 4th Edition and customer-specific approval (Bosch, Continental "
                "or Mobileye supplier qualification process).\n\n"
                "4.3  Supplier Early Warning System\n"
                "NexaVision requires Tier-1 electronic component suppliers to provide "
                "13-week rolling supply-demand transparency via the Electronic Data Interchange "
                "(EDI) link (EDIFACT DELFOR format). Any supplier indicating allocation risk "
                "in the EDI feed triggers an Amber shortage flag in the ERP automatically."
            ),
            (
                "5. Global Supply Chain Disruption Protocol",
                "5.1  Trigger Events\n"
                "Natural disaster, geopolitical disruption, logistics failure (port closure, "
                "air freight embargo), or force majeure declared by a Tier-2 or Tier-3 supplier.\n\n"
                "5.2  Business Continuity Response\n"
                "Within 24 hours: VP Supply Chain convenes the Supply Chain Crisis Team (SCCT). "
                "SCCT assesses inventory runway per OEM customer, identifies alternative sourcing, "
                "and communicates to OEM customer procurement leads.\n"
                "Within 72 hours: NexaVision issues a formal shortage notification (8D format) "
                "to affected OEM customers per contractual requirements.\n"
                "Within 7 days: Recovery plan with weekly milestones is agreed and baselined. "
                "Executive-level communication to OEM if delivery impact > 500 units or "
                "> 7 calendar days delay.\n\n"
                "5.3  Post-Event Review\n"
                "Within 30 days of event closure, the SCCT conducts a Lessons Learned review "
                "and updates the Supply Chain Risk Register (NXV-SCM-SRM) and the "
                "Business Continuity Plan (NXV-SCM-BCP)."
            ),
        ]
    ),

    # ------------------------------------------------------------------ SH-02
    "SOP-SH-02_Dispatch_QA_Release.pdf": (
        "SOP-SH-02  Outbound Shipment Control and QA Release for ADAS Products",
        "Rev 4.0  |  Owner: Logistics & Customer Quality  |  Approved: VP Operations",
        [
            (
                "1. Purpose and Regulatory Basis",
                "1.1  Purpose\n"
                "This procedure defines the mandatory quality gate, documentation controls, "
                "packaging requirements, and dispatch sequence for outbound shipments of "
                "ADAS products (camera modules, radar ECUs, LiDAR housings, and domain "
                "controller PCBs) from NexaVision Systems to global OEM customers. "
                "It implements the 'Zero Defect Dispatch' commitment in NexaVision's "
                "Quality Policy and satisfies OEM customer-specific logistics requirements.\n\n"
                "1.2  Regulatory and Standards Basis\n"
                "IATF 16949:2016 Clause 8.5.4 (Preservation of Product), "
                "ISO 15638 (Logistics - Returnable Transport Packaging), "
                "AIAG Packaging Manual Revision D, "
                "JEDEC JESD22-A113 (ESD and Moisture Sensitivity for Semiconductor Devices), "
                "IATA Dangerous Goods Regulations (for Lithium battery-integrated modules where applicable), "
                "Customer-Specific: Bosch VDA 4902 Label Specification, "
                "Continental Part Identification and Traceability Standard 2023, "
                "Mobileye Shipment Verification Protocol 1.4."
            ),
            (
                "2. QA Release Gate - Non-Negotiable Requirements",
                "2.1  Zero-Ship-Without-Release Rule\n"
                "No shipment of NexaVision ADAS product leaves the dock without a "
                "'Released' status in the QA Release system (MES module). This applies "
                "without exception, including for partial shipments, samples, and "
                "engineering-change boundary lots. The dock supervisor is personally "
                "accountable for verifying QA release status before authorising truck loading.\n\n"
                "2.2  Release Criteria\n"
                "1. All work orders in the lot have passed in-process AOI, electrical functional test, "
                "and end-of-line (EOL) test with no open defect records.\n"
                "2. The lot's Certificate of Conformance (CoC) has been digitally signed by the "
                "shift quality lead in the MES.\n"
                "3. The outgoing SPC chart for the product family shows no open UCL violations "
                "in the past 48 hours.\n"
                "4. Customer-specific documentation is complete (e.g., Bosch Q-Gate data, "
                "Continental test data package, Mobileye lot traceability matrix).\n\n"
                "2.3  Held Shipment Protocol\n"
                "A shipment that cannot receive 'Released' status is tagged 'Awaiting QA' and "
                "moved to the QA Hold Area (marked with red tape, located at Dock Bay 4). "
                "The quality lead issues a Disposition Decision within 4 hours: "
                "Release (after sort/rework), Return to Production (for rework), or Scrap. "
                "No 'Awaiting QA' shipment may be loaded after the OEM dispatch slot without "
                "explicit customer approval documented in writing."
            ),
            (
                "\\f3. Packaging and ESD Protection Requirements",
                "3.1  ESD Packaging for ADAS Electronics\n"
                "All camera module PCBs, radar ECU boards, and domain controller PCBs are "
                "ADAS Class-1A ESD-sensitive devices. They must be individually packed in "
                "JEDEC/EIA 541 compliant moisture and static barrier bags (metallised, "
                "humidity indicator card included) and placed in ESD-safe conductive trays "
                "(Jedec JSTD-033C compliant). Foam cushioning inside transit boxes must be "
                "anti-static; standard polyurethane foam is prohibited.\n\n"
                "3.2  Moisture Sensitivity Level (MSL) Control\n"
                "Camera image sensor sub-assemblies are MSL 3 per JEDEC J-STD-020. "
                "They must be shipped in sealed dry-pack bags with desiccant and "
                "humidity indicator card. Bag must be sealed < 24 hours before shipment. "
                "If the humidity indicator card shows > 10% RH at inspection, reseal with "
                "fresh desiccant and report to quality.\n\n"
                "3.3  Mechanical Protection\n"
                "Optical sub-assemblies (camera lens module, LiDAR aperture housing) are "
                "packed with optical-grade foam separators. No optical surface may contact "
                "any packaging material. Final box drop test qualification: "
                "per ASTM D4169 Assurance Level II (automotive supply chain)."
            ),
            (
                "4. Labelling and Traceability",
                "4.1  VDA 4902 / GS1 Label Requirements\n"
                "Each shipment unit (tray, box, pallet) carries a VDA 4902-compliant barcode label "
                "printed from MES: supplier ID (NexaVision DUNS), part number, revision, "
                "quantity, lot number, and production date. Labels are laser-printed on "
                "80g/m2 paper; thermal transfer labels used for automotive temperature range "
                "(rated -40 degC to +85 degC for in-transit storage).\n\n"
                "4.2  Serialisation for Safety-Critical Products\n"
                "Every Camera FHD, Camera 8MP, and Radar ECU unit carries a unique "
                "2D Data Matrix serial number traceabile to its manufacturing lot, "
                "work order, test result, and operator ID. Serialisation data is uploaded "
                "to the OEM traceability portal (EDI 856 Advance Shipment Notice) "
                "at least 1 hour before truck departure.\n\n"
                "4.3  Documentation Pack\n"
                "Each shipment is accompanied (physically and electronically) by: "
                "Certificate of Conformance, packing list, test data summary, "
                "and (where applicable) IMDS material declaration reference."
            ),
            (
                "5. Priority Customer Dispatch and OTD Management",
                "5.1  Priority Classification\n"
                "High Priority customers (Bosch Tier-1 plant supplying OEM assembly line, "
                "Continental ADAS Programme lead plant, Mobileye EyeQ integration partner): "
                "shipments are loaded first, dock bay reserved 2 hours before truck arrival. "
                "Account manager notified 2 hours in advance if any high-priority shipment "
                "is at risk of dispatch slot miss.\n\n"
                "5.2  On-Time Delivery (OTD) Target\n"
                "NexaVision OTD target: >= 98.5% per customer per month (measured as "
                "shipments dispatched within contracted delivery window / total scheduled). "
                "Any month below 97% triggers a formal Customer CAPA report within 10 business days.\n\n"
                "5.3  Return Logistics and RMA\n"
                "Customer-initiated returns (Return Material Authorisation - RMA) are processed "
                "per NXV-LOG-RMA-001. All returned ADAS units undergo full failure analysis "
                "in the NexaVision Reliability Lab (NRLab) within 15 business days. "
                "Failure analysis report is shared with the customer and fed back into the "
                "Process FMEA within 30 days."
            ),
        ]
    ),
}


def make_pdf(title: str, subtitle: str, sections: list, outpath: Path) -> None:
    pdf = FPDF()
    pdf.set_margins(18, 20, 18)
    pdf.add_page()

    # --- Company header ---
    pdf.set_fill_color(*HEADER_COLOR)
    pdf.rect(0, 0, 210, 14, "F")
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(0, 3)
    pdf.cell(210, 8, f"  {COMPANY}  |  CONTROLLED DOCUMENT", align="L")

    # --- Document title ---
    pdf.set_text_color(*HEADER_COLOR)
    pdf.set_xy(18, 20)
    pdf.set_font("Helvetica", "B", 15)
    pdf.multi_cell(174, 8, title, new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(*ACCENT_COLOR)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_x(18)
    pdf.multi_cell(174, 5, subtitle, new_x="LMARGIN", new_y="NEXT")

    # Divider line
    pdf.set_draw_color(*LINE_COLOR)
    pdf.line(18, pdf.get_y() + 2, 192, pdf.get_y() + 2)
    pdf.ln(5)

    def write_heading(text: str) -> None:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(*HEADER_COLOR)
        pdf.set_x(18)
        pdf.multi_cell(174, 6, text, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)

    def write_body(text: str) -> None:
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(50, 48, 55)
        pdf.set_x(18)
        pdf.multi_cell(174, 5.5, text, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

    for heading, body in sections:
        if heading.startswith("\\f"):
            pdf.add_page()
            pdf.set_fill_color(*HEADER_COLOR)
            pdf.rect(0, 0, 210, 14, "F")
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(255, 255, 255)
            pdf.set_xy(0, 3)
            pdf.cell(210, 8, f"  {COMPANY}  |  {title[:50]}", align="L")
            pdf.set_text_color(50, 48, 55)
            pdf.set_xy(18, 20)
            heading = heading[2:]

        write_heading(heading)
        write_body(body)
        pdf.ln(2)

    # --- Footer ---
    pdf.set_y(-16)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(140, 135, 128)
    pdf.cell(0, 5, FOOTER_NOTE, align="C")

    pdf.output(str(outpath))
    print(f"  wrote  {outpath.name}  ({outpath.stat().st_size // 1024} KB)")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    print(f"\nGenerating NexaVision Systems SOP & EHS documents -> {OUT}\n")
    for file_name, (title, subtitle, sections) in DOCS.items():
        make_pdf(title, subtitle, sections, OUT / file_name)
    print("\nDone.")


if __name__ == "__main__":
    main()
