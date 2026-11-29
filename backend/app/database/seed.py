"""NexaVision Systems Pvt. Ltd. — ADAS Tier-1 Manufacturer
Plant database seed for the Shopfloor Assistant POC.

Company profile
---------------
NexaVision Systems manufactures ADAS camera modules, radar ECUs, LiDAR housings,
and domain controller PCBs for global OEM customers including Bosch, Continental,
Mobileye-partner Tier-1s, Aptiv, and Magna.

Plant 1 (Pune, India) produces:
  Line 1 — Camera Module Assembly (CAM-FHD, CAM-8MP)  — SMT + optical bonding
  Line 2 — Radar ECU Assembly    (RDR-77)              — SMT + RF calibration
  Line 3 — LiDAR Housing & DC    (LDR-HS, DC-PRO)     — Machining + PCB integration

Dates are relative to today so "today" always has rows.
"""
import hashlib
import os
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from .. import config

SCHEMA = Path(__file__).with_name("schema.sql")


SOPS = [
    ("SOP-PR-12", "SOP-PR-12_PCB_Reflow_Changeover.pdf",
     "PCB Reflow Oven Changeover Procedure", "Manufacturing Engineering"),
    ("EHS-LOTO-01", "EHS-LOTO-01_Lockout_Tagout.pdf",
     "Lockout-Tagout and Zero-Energy Verification", "EHS"),
    ("SOP-QA-04", "SOP-QA-04_Defect_Limits.pdf",
     "Defect Classification, Control Limits, and Containment", "Quality Assurance"),
    ("SOP-MN-07", "SOP-MN-07_Machine_Fault_Response.pdf",
     "Machine Fault Response and Reliability Engineering Protocol", "Maintenance Engineering"),
    ("SOP-IN-03", "SOP-IN-03_Material_Shortage.pdf",
     "Material Shortage Management and Supply Chain Continuity", "Materials Planning"),
    ("SOP-SH-02", "SOP-SH-02_Dispatch_QA_Release.pdf",
     "Outbound Shipment Control and QA Release for ADAS Products", "Logistics & Customer Quality"),
]


def split(total: int, parts: int) -> list[int]:
    base, extra = divmod(total, parts)
    return [base + (i < extra) for i in range(parts)]


def version() -> str:
    return hashlib.sha256(SCHEMA.read_bytes() + Path(__file__).read_bytes()).hexdigest()[:16]


def build(conn: sqlite3.Connection) -> None:
    rng = random.Random(42)
    today = date.today()
    day = lambda ago: (today - timedelta(days=ago)).isoformat()

    def add(table: str, *rows: tuple) -> None:
        conn.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(rows[0]))})", rows)

    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    conn.execute("CREATE TABLE meta (seeded_on TEXT, version TEXT)")
    add("meta", (today.isoformat(), version()))

    # ------------------------------------------------------------------ master data
    add("plants", (1, "NexaVision Pune Plant 1", "Pune"))
    add("shifts", ("A", "06:00", "14:00"), ("B", "14:00", "22:00"))
    add("sop_documents", *SOPS)

    # 3 lines
    add(
        "production_lines",
        (1, 1, "Line 1 - Camera Module Assembly",    "SMT & Optical Bonding"),
        (2, 1, "Line 2 - Radar ECU Assembly",         "SMT & RF Calibration"),
        (3, 1, "Line 3 - LiDAR Housing & DC Board",   "Machining & PCB Integration"),
    )

    # 7 machines (mix of SMT, test, machining)
    machines = [
        (1, 1, "SMT-PnP-1A",    "Pick and Place"),        # Line 1 Camera
        (2, 1, "Reflow-1A",     "Reflow Oven"),            # Line 1 Camera
        (3, 2, "SMT-PnP-2A",    "Pick and Place"),         # Line 2 Radar
        (4, 2, "Reflow-2A",     "Reflow Oven"),            # Line 2 Radar
        (5, 2, "RF-Cal-2A",     "RF Calibration Bench"),   # Line 2 Radar
        (6, 3, "CNC-3A",        "CNC Machining Centre"),   # Line 3 LiDAR housing
        (7, 3, "PCB-Integ-3A",  "PCB Integration Cell"),   # Line 3 DC board
    ]
    add("machines", *machines)

    # 5 ADAS product SKUs
    add(
        "products",
        (1, "CAM-FHD-01", "Camera Module FHD 2MP ADAS",      1),
        (2, "CAM-8MP-02",  "Camera Module 8MP Surround ADAS", 1),
        (3, "RDR-77-03",   "Radar ECU 77 GHz ADAS",           2),
        (4, "LDR-HS-04",   "LiDAR Housing Assembly",          3),
        (5, "DC-PRO-05",   "ADAS Domain Controller PCB",      3),
    )

    # Downtime reasons mapped to SOPs
    add(
        "downtime_reasons",
        (1, "PCB Profile Changeover",         "Setup",      "SOP-PR-12"),
        (2, "SMT Feeder Jam",                 "Breakdown",  "SOP-MN-07"),
        (3, "Reflow Zone Temperature Alarm",  "Breakdown",  "SOP-MN-07"),
        (4, "RF Calibration Timeout",         "Breakdown",  "SOP-MN-07"),
        (5, "Optical Sensor Fault",           "Breakdown",  "SOP-MN-07"),
        (6, "Material Wait - Image Sensor",   "Material",   "SOP-IN-03"),
        (7, "Material Wait - RF Substrate",   "Material",   "SOP-IN-03"),
        (8, "Pneumatic Pressure Drop",        "Breakdown",  "SOP-MN-07"),
        (9, "ESD Event Investigation",        "Quality",    "SOP-QA-04"),
    )

    # Defect types mapped to SOP-QA-04
    add(
        "defect_types",
        (1, "Solder Bridging",        "Critical", "SOP-QA-04"),
        (2, "BGA Void Excess",        "Major",    "SOP-QA-04"),
        (3, "Optical Contamination",  "Critical", "SOP-QA-04"),
        (4, "Component Misalignment", "Major",    "SOP-QA-04"),
        (5, "RF Detuning",            "Critical", "SOP-QA-04"),
        (6, "Cold Solder Joint",      "Critical", "SOP-QA-04"),
        (7, "Tombstoning",            "Critical", "SOP-QA-04"),
        (8, "Other / Minor",          "Minor",    "SOP-QA-04"),
    )

    # ------------------------------------------------------------------ production: 14 days
    # Line targets reflect ADAS product complexity
    plans = {
        1: 480,   # Camera FHD  — moderate volume
        2: 420,   # Camera 8MP  — also Line 1; share via work orders using product 2
        3: 360,   # Radar ECU   — complex; slightly lower plan
        4: 220,   # LiDAR Housing — low volume, high mix
        5: 240,   # DC Board    — moderate
    }
    # Map product_id -> line_id
    product_line = {1: 1, 2: 1, 3: 2, 4: 3, 5: 3}

    # We only use 3 "lines" (not 5 products) for the Line-plan pivot.
    # For simplicity, aggregate per line: Line 1 = CAM-FHD plan, Line 2 = RDR plan, Line 3 = DC plan.
    line_plans = {1: 480, 2: 360, 3: 240}
    # Today's actuals match design spec: Line 1 = 398, Line 2 = 318, Line 3 = 352 (but we'll adjust for ADAS)
    today_actual = {1: 412, 2: 318, 3: 196}   # Line 2 radar behind due to RF calibration issues

    work_orders: dict[tuple[int, int, str], int] = {}  # (days_ago, line_id, shift) -> wo_id
    actuals: dict[int, int] = {}

    # Assign products to lines deterministically
    line_product = {1: 1, 2: 3, 3: 5}  # CAM-FHD on L1, RDR-77 on L2, DC-PRO on L3

    for ago in range(14):
        for line_id, plan in line_plans.items():
            product_id = line_product[line_id]
            actual = today_actual[line_id] if ago == 0 else plan - rng.randint(5, 35)
            for shift, planned, made in zip("AB", split(plan, 2), split(actual, 2)):
                wo = len(work_orders) + 1
                work_orders[(ago, line_id, shift)] = wo
                actuals[wo] = made
                add("work_orders", (wo, product_id, line_id, shift, day(ago), planned))
                add("production_log", (wo, made))

    # ------------------------------------------------------------------ downtime
    events: list[tuple] = []

    def stop(machine: int, ago: int, shift: str, reason: int, minutes: int, note: str = "") -> int:
        line_id = machines[machine - 1][1]
        events.append((
            len(events) + 1, machine,
            work_orders[(ago, line_id, shift)],
            reason, day(ago), shift, minutes, 0, note,
        ))
        return len(events)

    # Today Line 2 (Radar ECU): 38 min profile changeover + 24 min RF cal timeout + 14 min feeder jam = 76 min
    stop(4, 0, "A", 1, 20, "Unplanned PCB profile changeover: RDR-77 Rev-B to Rev-C rush ECR")
    stop(4, 0, "B", 1, 18, "Unplanned PCB profile changeover: RDR-77 Rev-C, repeat from Shift A")
    rf_stop = stop(5, 0, "A", 4, 24, "RF calibration timeout: 77 GHz antenna return loss drift on 3 units")
    feeder_stop = stop(3, 0, "B", 2, 14, "SMT feeder jam on 0402 capacitor tape at Reel 7")

    # Last 6 days Line 2 downtime: 312 minutes total (matches frontend design)
    for ago, total, reasons in zip(range(5, 0, -1), [42, 38, 65, 48, 43], [(1, 2), (6, 3), (1, 8), (1, 2), (3, 1)]):
        for reason, minutes in zip(reasons, split(total, 2)):
            machine_map = {1: 4, 2: 3, 3: 5, 4: 3, 6: 5, 7: 5, 8: 4}
            m = machine_map.get(reason, 4)
            stop(m, ago, rng.choice("AB"), reason, minutes)

    # Line 1 and Line 3 background downtime
    for ago in range(7):
        stop(1, ago, rng.choice("AB"), rng.choice([2, 5]), rng.randint(5, 20))
        stop(6, ago, rng.choice("AB"), rng.choice([7, 8]), rng.randint(6, 18))

    add("downtime_events", *events)

    add(
        "maintenance_tickets",
        ("MT-451", 5, rf_stop,     day(0),  "RF calibration bench timeout: 77 GHz antenna return loss drift", "Open"),
        ("MT-449", 3, feeder_stop, day(0),  "SMT feeder jam on Reflow-2A incoming board transport", "Open"),
        ("MT-443", 4, None,        day(3),  "Reflow zone 6 thermocouple replacement", "Closed"),
        ("MT-438", 1, None,        day(6),  "Pick-and-place vision camera lens cleaning and recalibration", "Closed"),
        ("MT-431", 6, None,        day(9),  "CNC spindle bearing noise - condition monitored", "Open"),
    )

    # ------------------------------------------------------------------ quality
    # 7-day: 304 rejects (~3.8%) — ADAS higher scrutiny; previous 7 days: ~1.8%
    # Pareto: (defect_id, count_last7, machine, line_id)
    pareto = [
        (3, 112, 2, 1),   # Optical contamination — Camera FHD reflow oven exit
        (2,  86, 4, 2),   # BGA void excess — Radar ECU reflow
        (5,  52, 5, 2),   # RF detuning — Radar calibration bench
        (4,  28, 1, 1),   # Misalignment — Camera PnP
        (8,  26, 7, 3),   # Other / minor — DC board
    ]
    total_7day = sum(c for _, c, _, _ in pareto)   # 304
    defect_rows: list[tuple] = []
    rejected: dict[int, int] = {}

    for start in (0, 7):
        total = total_7day if start == 0 else round(
            0.018 * sum(actuals[work_orders[(a, l, s)]] for a in range(7, 14) for l in line_plans for s in "AB")
        )
        counts = [round(c * total / total_7day) for _, c, _, _ in pareto]
        counts[-1] += total - sum(counts)
        for (defect, _, machine, line_id), count in zip(pareto, counts):
            slots = [work_orders[(start + a, line_id, s)] for a in range(7) for s in "AB"]
            for wo, qty in zip(slots, split(count, len(slots))):
                if qty:
                    defect_rows.append((wo, defect, machine, qty))
                    rejected[wo] = rejected.get(wo, 0) + qty

    add("quality_inspections", *((wo, wo, made, rejected.get(wo, 0)) for wo, made in actuals.items()))
    add("inspection_defects", *defect_rows)

    # ------------------------------------------------------------------ inventory
    # Global supply chain: semiconductor foundries, optical glass, RF substrates
    add(
        "suppliers",
        (1, "Sony Semiconductor Solutions (image sensors)",       14),  # long lead
        (2, "NXP Semiconductors (radar ICs)",                     21),  # very long lead
        (3, "Rogers Corporation (RF substrate laminates)",         18),
        (4, "Schott AG (optical glass elements)",                  10),
        (5, "Murata Manufacturing (passive components)",            4),
        (6, "TE Connectivity (connectors & housings)",              5),
        (7, "Shakti Metals India (structural brackets)",            2),
        (8, "Precision Bearings Co. (CNC consumables)",             7),
    )

    # (code, name, supplier, on_hand, safety, product_id_for_bom, qty_per_unit)
    parts_data = [
        # --- Camera line (product 1 = CAM-FHD) ---
        ("IS-477",  "Sony IMX477 Image Sensor",         1,   48,  180, 1,  1.0),
        ("OGL-FHD", "Schott Optical Glass Lens FHD",   4,   95,  220, 1,  1.0),
        ("FPC-CAM", "Camera FPC Ribbon Cable",          6,  310,  400, 1,  1.0),
        ("MLCC-01", "MLCC 100nF 0402 (passive)",        5, 9800, 5000, 1,  8.0),
        # --- Radar ECU (product 3 = RDR-77) ---
        ("RFIC-77",  "NXP MR3003 77 GHz Radar IC",     2,   62,  200, 3,  2.0),
        ("RFSUB-RO", "Rogers RO4350B RF Substrate",    3,   74,  180, 3,  1.0),
        ("CONN-SMA", "SMA RF Connector 50 Ohm",        6,  280,  360, 3,  4.0),
        ("MLCC-RF",  "MLCC 1pF 0201 RF Grade",         5, 7200, 4000, 3,  6.0),
        # --- LiDAR Housing / DC board (product 5 = DC-PRO) ---
        ("ALU-HS",  "Aluminium Die-Cast LiDAR Housing", 7, 185,  300, 4,  1.0),
        ("MCU-S32",  "NXP S32G Domain Controller MCU", 2,   38,  120, 5,  1.0),
        ("LPDDR4",   "LPDDR4X 8GB DRAM Module",        5,   22,   80, 5,  2.0),
        ("BRKT-DC",  "Steel Mounting Bracket DC Board", 7,  620,  400, 5,  1.0),
    ]

    for number, (code, name, supplier, on_hand, safety, product, per_unit) in enumerate(parts_data, start=1):
        add("parts", (number, code, name, supplier))
        add("bill_of_materials", (product, number, per_unit))
        add(
            "inventory_balance",
            (number, f"Rack {chr(64 + (number - 1) // 4 + 1)}-{number:02d}", on_hand, safety),
        )

    # Purchase orders — 4 parts critically short, 3 POs in transit
    add(
        "purchase_orders",
        ("PO-8801", 5,  200, day(-2), "In transit"),   # RFIC-77 — urgent expedite
        ("PO-8802", 6,  200, day(-5), "Open"),          # RFSUB-RO — standard
        ("PO-8803", 10,  80, day(-7), "In transit"),    # MCU-S32 — critical
        ("PO-8804", 11,  80, day(-3), "Open"),          # LPDDR4 — critical
        ("PO-8798",  1, 300, day(1),  "Received"),      # IS-477 image sensors — arrived
    )

    # ------------------------------------------------------------------ shipments
    # OEM customers — global Tier-0.5 to Tier-1.5 supply chain
    customers = [
        "Bosch Automotive Reutlingen",     # 1 High
        "Continental ADAS Bangalore",      # 2 High
        "Mobileye Integration Partner",    # 3 High
        "Aptiv Advanced Safety",           # 4 Normal
        "Magna Electronics",               # 5 Normal
        "Valeo Vision Systems",            # 6 Normal
    ]
    add("customers", *((i, name, "High" if i <= 3 else "Normal") for i, name in enumerate(customers, start=1)))

    for n in range(16):
        held = n >= 14
        shipment = f"SHP-{9041 + n - 14}" if held else f"SHP-{9027 + n}"
        order = f"SO-{7001 + n}"
        product = 3 if held else (n % 5) + 1   # held = Radar ECU awaiting QA
        customer = 1 if held else (n % 6) + 1
        status = "Awaiting QA" if held else "Dispatched" if n < 9 else "In transit"
        note = (
            "Awaiting QA: BGA void check and RF return loss verification outstanding on RDR-77 lot"
            if held else ""
        )
        add("sales_orders",      (order, customer, day(10), day(0)))
        add("sales_order_lines", (order, product, 80 if held else rng.randrange(30, 160, 10)))
        add("shipments",         (shipment, order, day(0), "B" if n >= 9 else "A", status))
        add(
            "qa_releases",
            (shipment, product if product <= 3 else 1,
             "Pending" if held else "Released",
             day(0), note),
        )


def ensure_seeded() -> None:
    path = config.plant_db()
    if path.exists():
        conn = sqlite3.connect(path)
        try:
            if conn.execute("SELECT seeded_on, version FROM meta").fetchone() == (
                date.today().isoformat(), version()
            ):
                return
        except sqlite3.OperationalError:
            pass
        finally:
            conn.close()
    temp = path.with_suffix(f".{os.getpid()}-{random.randrange(10**9)}.tmp")
    conn = sqlite3.connect(temp)
    conn.execute("PRAGMA foreign_keys = ON")
    with conn:
        build(conn)
    conn.close()
    os.replace(temp, path)
