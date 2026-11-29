"""Dummy plant data. Dates are relative to today, so "today" always has rows."""
import hashlib
import os
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from .. import config

SCHEMA = Path(__file__).with_name("schema.sql")

SOPS = [
    ("SOP-PR-12", "SOP-PR-12_Die_Changeover.pdf", "Die Changeover", "Production engineering"),
    ("EHS-LOTO-01", "EHS-LOTO-01_Lockout_Tagout.pdf", "Lockout-Tagout", "EHS"),
    ("SOP-QA-04", "SOP-QA-04_Defect_Limits.pdf", "Defect Limits and Containment", "Quality"),
    ("SOP-MN-07", "SOP-MN-07_Machine_Fault_Response.pdf", "Machine Fault Response", "Maintenance"),
    ("SOP-IN-03", "SOP-IN-03_Material_Shortage.pdf", "Material Shortage", "Materials planning"),
    ("SOP-SH-02", "SOP-SH-02_Dispatch_QA_Release.pdf", "Dispatch and QA Release", "Logistics"),
]


def split(total: int, parts: int) -> list[int]:
    base, extra = divmod(total, parts)
    return [base + (i < extra) for i in range(parts)]


def version() -> str:
    """Changes whenever the schema or this file changes, which forces a rebuild."""
    return hashlib.sha256(SCHEMA.read_bytes() + Path(__file__).read_bytes()).hexdigest()[:16]


def build(conn: sqlite3.Connection) -> None:
    rng = random.Random(7)
    today = date.today()
    day = lambda ago: (today - timedelta(days=ago)).isoformat()

    def add(table: str, *rows: tuple) -> None:
        conn.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(rows[0]))})", rows)

    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    conn.execute("CREATE TABLE meta (seeded_on TEXT, version TEXT)")
    add("meta", (today.isoformat(), version()))

    # ---------- master data ----------
    add("plants", (1, "Demo Plant 1", "Pune"))
    add("shifts", ("A", "06:00", "14:00"), ("B", "14:00", "22:00"))
    add("sop_documents", *SOPS)
    add("production_lines", (1, 1, "Line 1", "Machining"), (2, 1, "Line 2", "Press shop"), (3, 1, "Line 3", "Casting"))
    machines = [(1, 1, "CNC 1", "CNC"), (2, 1, "Washer 1", "Washer"), (3, 2, "Press A", "Press"), (4, 2, "Press B", "Press"),
                (5, 2, "Feeder 2", "Coil feeder"), (6, 3, "Casting 3", "Die caster"), (7, 3, "Finishing 3", "Finishing")]
    add("machines", *machines)
    add("products", (1, "GH-100", "Gear Housing", 1), (2, "BA-200", "Bracket Assembly", 2), (3, "PB-300", "Pump Body", 3))
    add("downtime_reasons", (1, "Die changeover", "Setup", "SOP-PR-12"), (2, "Material wait", "Material", "SOP-IN-03"),
        (3, "Sensor fault", "Breakdown", "SOP-MN-07"), (4, "Pneumatic pressure drop", "Breakdown", "SOP-MN-07"))
    add("defect_types", (1, "Surface burr", "Major", "SOP-QA-04"), (2, "Dimensional drift", "Critical", "SOP-QA-04"),
        (3, "Pinholes", "Major", "SOP-QA-04"), (4, "Edge crack", "Critical", "SOP-QA-04"), (5, "Other", "Minor", "SOP-QA-04"))

    # ---------- production: 14 days, 3 lines, 2 shifts. Today is 1,068 of 1,200 ----------
    plans = {1: 420, 2: 400, 3: 380}
    today_actual = {1: 398, 2: 318, 3: 352}
    work_orders: dict[tuple[int, int, str], int] = {}  # (days ago, line, shift) -> work order id
    actuals: dict[int, int] = {}
    for ago in range(14):
        for line, plan in plans.items():
            actual = today_actual[line] if ago == 0 else plan - rng.randint(4, 30)
            for shift, planned, made in zip("AB", split(plan, 2), split(actual, 2)):
                wo = len(work_orders) + 1
                work_orders[ago, line, shift] = wo
                actuals[wo] = made
                add("work_orders", (wo, line, line, shift, day(ago), planned))
                add("production_log", (wo, made))

    # ---------- downtime. Line 2: today 38 + 24 + 14 = 76 min, last 6 days 312 min ----------
    events: list[tuple] = []

    def stop(machine: int, ago: int, shift: str, reason: int, minutes: int, note: str = "") -> int:
        line = machines[machine - 1][1]
        events.append((len(events) + 1, machine, work_orders[ago, line, shift], reason, day(ago), shift, minutes, 0, note))
        return len(events)

    stop(4, 0, "A", 1, 20, "Unplanned: rush SKU switch")
    stop(4, 0, "B", 1, 18, "Unplanned: rush SKU switch")
    wait = stop(5, 0, "A", 2, 24, "Waiting for HB-204 brackets and coil staging")
    sensor = stop(5, 0, "B", 3, 14, "Optical sensor misread")
    pressure = None
    for ago, total, reasons in zip(range(5, 0, -1), [42, 38, 65, 48, 43], [(1, 2), (2, 3), (1, 4), (1, 2), (3, 1)]):
        for reason, minutes in zip(reasons, split(total, 2)):
            event = stop({1: 4, 2: 5, 3: 5, 4: 3}[reason], ago, rng.choice("AB"), reason, minutes)
            pressure = event if reason == 4 else pressure
    for ago in range(7):
        for machine in (1, 6):
            stop(machine, ago, rng.choice("AB"), rng.choice([2, 3]), rng.randint(6, 18))
    add("downtime_events", *events)
    add("maintenance_tickets",
        ("MT-311", 5, sensor, day(0), "Optical sensor misread on coil feeder", "Open"),
        ("MT-308", 3, pressure, day(3), "Pneumatic pressure drop at clamp", "Closed"),
        ("MT-302", 1, None, day(6), "Coolant pump noise", "Closed"))

    # ---------- quality: last 7 days 286 rejects (about 3.5%), previous 7 days about 1.9% ----------
    # (defect id, count in last 7 days, machine, line)
    pareto = [(1, 128, 4, 2), (2, 78, 1, 1), (3, 41, 6, 3), (4, 24, 3, 2), (5, 15, 7, 3)]
    defect_rows: list[tuple] = []
    rejected: dict[int, int] = {}
    for start in (0, 7):
        total = 286 if start == 0 else round(0.019 * sum(actuals[work_orders[a, l, s]] for a in range(7, 14) for l in plans for s in "AB"))
        counts = [round(c * total / 286) for _, c, _, _ in pareto]
        counts[-1] += total - sum(counts)
        for (defect, _, machine, line), count in zip(pareto, counts):
            slots = [work_orders[start + a, line, s] for a in range(7) for s in "AB"]
            for wo, qty in zip(slots, split(count, len(slots))):
                if qty:
                    defect_rows.append((wo, defect, machine, qty))  # inspection id = work order id
                    rejected[wo] = rejected.get(wo, 0) + qty
    add("quality_inspections", *((wo, wo, made, rejected.get(wo, 0)) for wo, made in actuals.items()))
    add("inspection_defects", *defect_rows)

    # ---------- inventory: 4 parts below safety stock, 2 of them below one shift of cover ----------
    add("suppliers", (1, "Shakti Metals", 2), (2, "Sealtech Polymers", 4), (3, "Precision Bearings Co", 7), (4, "Fastline Hardware", 3))
    # (code, name, supplier, on hand, safety, product, qty per unit)
    parts = [
        ("HB-204", "Housing Bracket", 1, 180, 500, 2, 1.0), ("S-19", "Viton Seal", 2, 145, 350, 3, 1.0),
        ("B-88", "Spindle Bearing", 3, 160, 240, 1, 0.5), ("P-41", "Dowel Pin", 4, 420, 600, 1, 1.0),
        ("CS-10", "Coil Strip", 1, 900, 500, 2, 1.0), ("AL-22", "Aluminium Ingot", 1, 1400, 800, 3, 2.0),
        ("FS-05", "Flange Screw", 4, 5200, 2000, 1, 4.0), ("GK-31", "Gasket", 2, 760, 400, 3, 1.0),
        ("WS-12", "Washer", 4, 3600, 1500, 2, 2.0), ("CP-07", "Cover Plate", 1, 640, 300, 1, 1.0),
        ("OR-44", "O-Ring", 2, 980, 500, 3, 1.0), ("BR-19", "Bush", 3, 720, 350, 2, 1.0),
    ]
    for number, (code, name, supplier, on_hand, safety, product, per_unit) in enumerate(parts, start=1):
        add("parts", (number, code, name, supplier))
        add("bill_of_materials", (product, number, per_unit))
        add("inventory_balance", (number, f"Rack {chr(64 + (number - 1) // 4 + 1)}-{number:02d}", on_hand, safety))
    add("purchase_orders", ("PO-5501", 1, 800, day(-1), "In transit"), ("PO-5502", 2, 600, day(-3), "Open"),
        ("PO-5503", 3, 300, day(-6), "Open"), ("PO-5497", 5, 1000, day(2), "Received"))

    # ---------- shipments: 16 today, 14 dispatched or in transit, 2 Apex Motors waiting for QA ----------
    customers = ["Apex Motors", "Kestrel Auto", "Northline Pumps", "Orbit Drives", "Meridian Agro"]
    add("customers", *((i, name, "High" if i == 1 else "Normal") for i, name in enumerate(customers, start=1)))
    for n in range(16):
        held = n >= 14
        shipment, order = f"SHP-{9041 + n - 14}" if held else f"SHP-{9027 + n}", f"SO-{7001 + n}"
        product = 2 if held else n % 3 + 1
        customer = 1 if held else n % 4 + 2
        status = "Awaiting QA" if held else "Dispatched" if n < 9 else "In transit"
        add("sales_orders", (order, customer, day(10), day(0)))
        add("sales_order_lines", (order, product, 120 if held else rng.randrange(40, 200, 10)))
        add("shipments", (shipment, order, day(0), "B" if n >= 9 else "A", status))
        add("qa_releases", (shipment, product, "Pending" if held else "Released", day(0),
                            "Final QA clearance pending: surface burr check on Line 2" if held else ""))


def ensure_seeded() -> None:
    """Create the plant database, or rebuild it when the date or the schema has changed."""
    path = config.plant_db()
    if path.exists():
        conn = sqlite3.connect(path)
        try:
            if conn.execute("SELECT seeded_on, version FROM meta").fetchone() == (date.today().isoformat(), version()):
                return
        except sqlite3.OperationalError:
            pass  # database from an older version
        finally:
            conn.close()
    temp = path.with_suffix(f".{os.getpid()}-{random.randrange(10**9)}.tmp")
    conn = sqlite3.connect(temp)
    conn.execute("PRAGMA foreign_keys = ON")
    with conn:
        build(conn)
    conn.close()
    os.replace(temp, path)  # atomic, so readers never see a half-built file
