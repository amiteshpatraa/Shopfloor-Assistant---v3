-- Dummy manufacturing database (SQLite). Dates are ISO text 'YYYY-MM-DD'.
-- This file creates the database AND is shown to the Data analyst agent, so keep comments short and true.

-- @domain All plant
CREATE TABLE plants (plant_id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT NOT NULL);
CREATE TABLE shifts (shift_id TEXT PRIMARY KEY, start_time TEXT NOT NULL, end_time TEXT NOT NULL);
-- SOP documents. downtime_reasons and defect_types point to the SOP that handles them.
CREATE TABLE sop_documents (sop_code TEXT PRIMARY KEY, file_name TEXT NOT NULL, title TEXT NOT NULL, owner TEXT NOT NULL);

-- @domain Production
CREATE TABLE production_lines (line_id INTEGER PRIMARY KEY, plant_id INTEGER NOT NULL REFERENCES plants, line_name TEXT NOT NULL UNIQUE, area TEXT NOT NULL);
CREATE TABLE machines (machine_id INTEGER PRIMARY KEY, line_id INTEGER NOT NULL REFERENCES production_lines, machine_name TEXT NOT NULL UNIQUE, machine_type TEXT NOT NULL);
CREATE TABLE products (product_id INTEGER PRIMARY KEY, sku TEXT NOT NULL UNIQUE, product_name TEXT NOT NULL, line_id INTEGER NOT NULL REFERENCES production_lines);
-- One work order = one product on one line for one shift and date. planned_qty is the plan.
CREATE TABLE work_orders (work_order_id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products, line_id INTEGER NOT NULL REFERENCES production_lines,
  shift_id TEXT NOT NULL REFERENCES shifts, order_date TEXT NOT NULL, planned_qty INTEGER NOT NULL);
-- Actual output of a work order.
CREATE TABLE production_log (work_order_id INTEGER PRIMARY KEY REFERENCES work_orders, actual_qty INTEGER NOT NULL);
CREATE TABLE downtime_reasons (reason_id INTEGER PRIMARY KEY, reason_name TEXT NOT NULL UNIQUE, category TEXT NOT NULL, sop_code TEXT REFERENCES sop_documents);
CREATE TABLE downtime_events (event_id INTEGER PRIMARY KEY, machine_id INTEGER NOT NULL REFERENCES machines, work_order_id INTEGER NOT NULL REFERENCES work_orders,
  reason_id INTEGER NOT NULL REFERENCES downtime_reasons, event_date TEXT NOT NULL, shift_id TEXT NOT NULL REFERENCES shifts,
  minutes INTEGER NOT NULL, is_planned INTEGER NOT NULL DEFAULT 0, notes TEXT);
CREATE TABLE maintenance_tickets (ticket_id TEXT PRIMARY KEY, machine_id INTEGER NOT NULL REFERENCES machines, event_id INTEGER REFERENCES downtime_events,
  opened_date TEXT NOT NULL, issue TEXT NOT NULL, status TEXT NOT NULL);  -- status: Open | Closed

-- @domain Quality
CREATE TABLE defect_types (defect_type_id INTEGER PRIMARY KEY, defect_name TEXT NOT NULL UNIQUE, severity TEXT NOT NULL, sop_code TEXT REFERENCES sop_documents);
-- One inspection per work order. Rejection rate = rejected_qty / inspected_qty.
CREATE TABLE quality_inspections (inspection_id INTEGER PRIMARY KEY, work_order_id INTEGER NOT NULL UNIQUE REFERENCES work_orders,
  inspected_qty INTEGER NOT NULL, rejected_qty INTEGER NOT NULL CHECK (rejected_qty <= inspected_qty));
CREATE TABLE inspection_defects (inspection_id INTEGER NOT NULL REFERENCES quality_inspections, defect_type_id INTEGER NOT NULL REFERENCES defect_types,
  machine_id INTEGER NOT NULL REFERENCES machines, qty INTEGER NOT NULL, PRIMARY KEY (inspection_id, defect_type_id));

-- @domain Inventory
CREATE TABLE suppliers (supplier_id INTEGER PRIMARY KEY, supplier_name TEXT NOT NULL, lead_time_days INTEGER NOT NULL);
CREATE TABLE parts (part_id INTEGER PRIMARY KEY, part_code TEXT NOT NULL UNIQUE, part_name TEXT NOT NULL, supplier_id INTEGER NOT NULL REFERENCES suppliers);
-- Bill of materials: parts needed to build one unit of a product.
CREATE TABLE bill_of_materials (product_id INTEGER NOT NULL REFERENCES products, part_id INTEGER NOT NULL REFERENCES parts, qty_per_unit REAL NOT NULL, PRIMARY KEY (product_id, part_id));
CREATE TABLE inventory_balance (part_id INTEGER PRIMARY KEY REFERENCES parts, location TEXT NOT NULL, on_hand_qty INTEGER NOT NULL, safety_stock_qty INTEGER NOT NULL);
CREATE TABLE purchase_orders (po_id TEXT PRIMARY KEY, part_id INTEGER NOT NULL REFERENCES parts, qty INTEGER NOT NULL, due_date TEXT NOT NULL, status TEXT NOT NULL);  -- status: Open | In transit | Received

-- @domain Shipment
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL UNIQUE, priority TEXT NOT NULL);  -- priority: High | Normal
CREATE TABLE sales_orders (sales_order_id TEXT PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers, order_date TEXT NOT NULL, due_date TEXT NOT NULL);
CREATE TABLE sales_order_lines (sales_order_id TEXT NOT NULL REFERENCES sales_orders, product_id INTEGER NOT NULL REFERENCES products, qty INTEGER NOT NULL, PRIMARY KEY (sales_order_id, product_id));
CREATE TABLE shipments (shipment_id TEXT PRIMARY KEY, sales_order_id TEXT NOT NULL REFERENCES sales_orders, ship_date TEXT NOT NULL,
  shift_id TEXT NOT NULL REFERENCES shifts, status TEXT NOT NULL);  -- status: Dispatched | In transit | Awaiting QA
CREATE TABLE qa_releases (shipment_id TEXT PRIMARY KEY REFERENCES shipments, line_id INTEGER NOT NULL REFERENCES production_lines,
  release_status TEXT NOT NULL, checked_date TEXT NOT NULL, note TEXT);  -- release_status: Released | Pending

-- @views Ready-made joins. Prefer these when they answer the question.
-- Plan and actual per work order.
CREATE VIEW v_production AS
  SELECT w.order_date, w.shift_id, l.line_name, p.product_name, w.planned_qty, g.actual_qty, g.actual_qty - w.planned_qty AS gap_qty
  FROM work_orders w JOIN production_log g USING (work_order_id) JOIN production_lines l USING (line_id) JOIN products p ON p.product_id = w.product_id;
CREATE VIEW v_downtime AS
  SELECT e.event_date, e.shift_id, l.line_name, m.machine_name, r.reason_name, r.sop_code, e.minutes, e.is_planned, e.notes
  FROM downtime_events e JOIN machines m USING (machine_id) JOIN production_lines l USING (line_id) JOIN downtime_reasons r USING (reason_id);
CREATE VIEW v_quality AS
  SELECT w.order_date AS inspected_date, w.shift_id, l.line_name, i.inspected_qty, i.rejected_qty
  FROM quality_inspections i JOIN work_orders w USING (work_order_id) JOIN production_lines l USING (line_id);
CREATE VIEW v_defects AS
  SELECT w.order_date AS inspected_date, l.line_name, m.machine_name, t.defect_name, t.sop_code, d.qty
  FROM inspection_defects d JOIN quality_inspections i USING (inspection_id) JOIN work_orders w USING (work_order_id)
  JOIN production_lines l USING (line_id) JOIN machines m ON m.machine_id = d.machine_id JOIN defect_types t USING (defect_type_id);
-- Stock cover. demand_per_shift comes from today's work orders x bill of materials. shift_cover is NULL when nothing uses the part today.
CREATE VIEW v_part_coverage AS
  SELECT p.part_code, p.part_name, b.on_hand_qty, b.safety_stock_qty, d.demand_per_shift,
         ROUND(b.on_hand_qty * 1.0 / d.demand_per_shift, 1) AS shift_cover, s.supplier_name
  FROM parts p JOIN inventory_balance b USING (part_id) JOIN suppliers s USING (supplier_id)
  LEFT JOIN (SELECT m.part_id, ROUND(SUM(w.planned_qty * m.qty_per_unit) / COUNT(DISTINCT w.shift_id)) AS demand_per_shift
             FROM work_orders w JOIN bill_of_materials m USING (product_id)
             WHERE w.order_date = date('now','localtime') GROUP BY m.part_id) d USING (part_id);
CREATE VIEW v_shipments AS
  SELECT h.shipment_id, h.ship_date, h.shift_id, c.customer_name, c.priority, p.product_name, o.qty, h.status,
         q.release_status, q.checked_date, q.note, l.line_name AS qa_line
  FROM shipments h JOIN sales_orders s USING (sales_order_id) JOIN customers c USING (customer_id)
  JOIN sales_order_lines o USING (sales_order_id) JOIN products p USING (product_id)
  LEFT JOIN qa_releases q USING (shipment_id) LEFT JOIN production_lines l ON l.line_id = q.line_id;
