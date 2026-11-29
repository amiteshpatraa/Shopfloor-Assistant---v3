"""Create the dummy SOP PDFs in backend/documents.

    uv pip install -p .venv fpdf2
    .venv/bin/python scripts/make_sample_pdfs.py

Headings must look like "1. Title" on their own line; the assistant cites sections by them.
Keep the text plain ASCII (the built-in PDF fonts cannot print other characters).
A section starting with "\f" begins on a new page.
"""
from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).resolve().parent.parent / "documents"

DOCS = {
    "SOP-PR-12_Die_Changeover.pdf": ("SOP-PR-12 Die Changeover (Rev 4.2)", [
        ("Scope and target time", "Applies to die changeover on press lines. The standard die changeover takes 22 minutes across 5 steps. "
         "A planned changeover is scheduled in the shift plan. An unplanned changeover, such as rush SKU switching, must be recorded in the downtime log with a reason."),
        ("Mandatory safety checks", "Lockout-Tagout (LOTO) as per EHS-LOTO-01 is mandatory before any hand enters the die area. "
         "Dual-hand clamp verification is mandatory before dry cycling. Light-curtain and emergency stop interlocks must be confirmed before production restarts."),
        ("Die changeover steps", "Step 1, Isolate (3 min): engage the press main isolator, apply a personal LOTO padlock and verify zero energy.\n"
         "Step 2, Unclamp (5 min): clean the bolster rails, release the hydraulic die clamps and inspect the T-slot bolts.\n"
         "Step 3, Swap die (6 min): use the rated 2 tonne hoist with safety latch and align the guide pins onto the zero-point stops.\n"
         "Step 4, Torque and test (5 min): torque the clamps to 140 Nm and confirm the light-curtain and emergency stop interlocks.\n"
         "Step 5, First-off (3 min): run 2 slow-inch dry cycles, stamp the first article and sign off the QA gauge check."),
        ("\fFirst-off approval", "The quality inspector measures the first article against the drawing before the line restarts at full speed. "
         "If the first article fails, stop the press and correct the die setting."),
        ("Recording and escalation", "Record start time, end time and reason in the downtime log. "
         "If unplanned changeover time on one line is more than 30 minutes in a day, inform the production supervisor and review the schedule sequence."),
    ]),
    "EHS-LOTO-01_Lockout_Tagout.pdf": ("EHS-LOTO-01 Lockout-Tagout (Rev 3.0)", [
        ("Zero-energy isolation", "Press, CNC and conveyor maintenance requires zero-energy isolation. Isolate electrical, hydraulic and pneumatic energy before work starts."),
        ("Applying locks and tags", "Each person working on the machine applies a personal padlock and a tag showing name, date and reason. Never remove another person's lock."),
        ("Verification and restart", "Try to start the machine to verify zero energy. Before restart, remove tools, refit guards, clear all people and then remove locks."),
    ]),
    "SOP-QA-04_Defect_Limits.pdf": ("SOP-QA-04 Defect Limits and Containment (Rev 2.5)", [
        ("Rejection control limit", "The plant upper control limit for rejection rate is 2.0% of inspected units over a rolling 7 days."),
        ("Surface burr", "Surface burr height above 0.10 mm is a reject. When burr count rises, check die sharpness and punch clearance on the press. "
         "Regrind the die if clearance is out of tolerance."),
        ("Dimensional drift", "Dimensional drift outside drawing tolerance is a reject. Check CNC tool wear and offsets, and verify the gauge calibration."),
        ("Pinholes", "Pinholes in castings are a reject. Check melt degassing time, die temperature and the aluminium ingot lot."),
        ("\fContainment and escalation", "When rejection exceeds the limit: quarantine the affected lot, run 100% inspection on that line, "
         "and inform the shift quality lead within 1 hour. Shipments from the affected line need a fresh QA release."),
    ]),
    "SOP-MN-07_Machine_Fault_Response.pdf": ("SOP-MN-07 Machine Fault Response (Rev 1.8)", [
        ("Response times", "Maintenance acknowledges a stopped machine within 10 minutes. Raise a maintenance ticket for every breakdown stop."),
        ("Optical sensor fault", "Clean the sensor lens, check alignment and cable, then run 5 test feeds. Replace the sensor if the fault repeats in the same shift."),
        ("Pneumatic pressure drop", "Check supply pressure is at least 6 bar, inspect hoses and fittings for leaks and drain the air filter."),
    ]),
    "SOP-IN-03_Material_Shortage.pdf": ("SOP-IN-03 Material Shortage (Rev 2.1)", [
        ("Safety stock rule", "A part below safety stock is a shortage risk and is reviewed at every shift start."),
        ("Critical shortage", "A part with shift cover below 1 shift is critical. Inform the materials planner immediately, "
         "expedite the open purchase order and agree a production sequence change with the supervisor."),
        ("Line-side replenishment", "Coils and bought-out parts are staged at the line 30 minutes before the planned need. "
         "Record any wait as Material wait in the downtime log."),
    ]),
    "SOP-SH-02_Dispatch_QA_Release.pdf": ("SOP-SH-02 Dispatch and QA Release (Rev 3.3)", [
        ("Release rule", "No shipment leaves the dock without a QA release marked Released."),
        ("Priority customers", "Orders for High priority customers are loaded first. Tell the customer service lead at least 2 hours before the dispatch slot if an order is at risk."),
        ("Held shipments", "A shipment awaiting QA stays in the hold area. The quality lead decides to release, sort or rework it."),
    ]),
}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for file_name, (title, sections) in DOCS.items():
        pdf = FPDF()
        pdf.add_page()
        write = lambda size, text, style="": (pdf.set_font("Helvetica", style, size),
                                             pdf.multi_cell(0, size * 0.55, text, new_x="LMARGIN", new_y="NEXT"))
        write(16, title, "B")
        write(10, "Dummy document for demonstration only.")
        for number, (heading, body) in enumerate(sections, start=1):
            if heading.startswith("\f"):
                pdf.add_page()
                heading = heading[1:]
            pdf.ln(5)
            write(13, f"{number}. {heading}", "B")
            write(11, body)
        pdf.output(str(OUT / file_name))
        print("wrote", file_name)


if __name__ == "__main__":
    main()
