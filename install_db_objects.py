"""
Install MySQL stored procedures, views, and alert table.
Run: python install_db_objects.py
"""
import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bloodbankmanagement.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.db import connection

cursor = connection.cursor()

# 1. Create alerts table
print("Creating blood_stock_alerts table...")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS blood_stock_alerts (
        id INT AUTO_INCREMENT PRIMARY KEY,
        bloodgroup VARCHAR(10) NOT NULL,
        alert_type VARCHAR(20) NOT NULL,
        message VARCHAR(255),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        acknowledged BOOLEAN DEFAULT FALSE
    )
""")
print("  ✓ blood_stock_alerts table ready")

# 2. Create Views
print("\nCreating SQL Views...")

cursor.execute("DROP VIEW IF EXISTS vw_dashboard_summary")
cursor.execute("""
    CREATE VIEW vw_dashboard_summary AS
    SELECT
        (SELECT COUNT(*) FROM donor_donor) AS total_donors,
        (SELECT COUNT(*) FROM patient_patient) AS total_patients,
        (SELECT COALESCE(SUM(unit), 0) FROM blood_stock) AS total_blood_units,
        (SELECT COUNT(*) FROM blood_bloodrequest WHERE status = 'Pending') AS pending_requests,
        (SELECT COUNT(*) FROM blood_bloodrequest WHERE status = 'Approved') AS approved_requests,
        (SELECT COUNT(*) FROM blood_bloodrequest WHERE status = 'Rejected') AS rejected_requests
""")
print("  ✓ vw_dashboard_summary")

cursor.execute("DROP VIEW IF EXISTS vw_donor_details")
cursor.execute("""
    CREATE VIEW vw_donor_details AS
    SELECT
        d.id AS donor_id,
        CONCAT(u.first_name, ' ', u.last_name) AS full_name,
        u.username,
        d.bloodgroup,
        d.address,
        d.mobile,
        u.date_joined
    FROM donor_donor d
    JOIN auth_user u ON d.user_id = u.id
""")
print("  ✓ vw_donor_details")

cursor.execute("DROP VIEW IF EXISTS vw_blood_stock_status")
cursor.execute("""
    CREATE VIEW vw_blood_stock_status AS
    SELECT
        bloodgroup,
        unit,
        CASE
            WHEN unit = 0 THEN 'CRITICAL'
            WHEN unit < 20 THEN 'LOW'
            WHEN unit < 50 THEN 'MODERATE'
            ELSE 'HEALTHY'
        END AS stock_status,
        CASE
            WHEN unit = 0 THEN 'Immediate restocking required'
            WHEN unit < 20 THEN 'Schedule blood drive'
            ELSE 'Stock levels adequate'
        END AS recommendation
    FROM blood_stock
""")
print("  ✓ vw_blood_stock_status")

cursor.execute("DROP VIEW IF EXISTS vw_request_details")
cursor.execute("""
    CREATE VIEW vw_request_details AS
    SELECT
        br.id AS request_id,
        br.patient_name,
        br.patient_age,
        br.bloodgroup,
        br.unit,
        br.reason,
        br.status,
        br.date,
        CONCAT(du.first_name, ' ', du.last_name) AS requested_by_donor
    FROM blood_bloodrequest br
    LEFT JOIN donor_donor dd ON br.request_by_donor_id = dd.id
    LEFT JOIN auth_user du ON dd.user_id = du.id
""")
print("  ✓ vw_request_details")

# 3. Create Stored Procedures
print("\nCreating Stored Procedures...")

cursor.execute("DROP PROCEDURE IF EXISTS sp_blood_inventory_report")
cursor.execute("""
    CREATE PROCEDURE sp_blood_inventory_report()
    BEGIN
        SELECT
            bloodgroup AS blood_group,
            unit AS units_ml,
            CASE
                WHEN unit = 0 THEN 'CRITICAL'
                WHEN unit < 20 THEN 'LOW'
                WHEN unit < 50 THEN 'MODERATE'
                ELSE 'HEALTHY'
            END AS stock_status
        FROM blood_stock
        ORDER BY unit ASC;
    END
""")
print("  ✓ sp_blood_inventory_report")

cursor.execute("DROP PROCEDURE IF EXISTS sp_donor_stats")
cursor.execute("""
    CREATE PROCEDURE sp_donor_stats(IN p_donor_id INT)
    BEGIN
        SELECT
            d.id AS donor_id,
            CONCAT(u.first_name, ' ', u.last_name) AS donor_name,
            d.bloodgroup,
            COUNT(DISTINCT bd.id) AS total_donations,
            COALESCE(SUM(CASE WHEN bd.status = 'Approved' THEN bd.unit ELSE 0 END), 0) AS total_units_donated,
            COUNT(DISTINCT br.id) AS total_requests_made
        FROM donor_donor d
        JOIN auth_user u ON d.user_id = u.id
        LEFT JOIN donor_blooddonate bd ON bd.donor_id = d.id
        LEFT JOIN blood_bloodrequest br ON br.request_by_donor_id = d.id
        WHERE d.id = p_donor_id
        GROUP BY d.id, u.first_name, u.last_name, d.bloodgroup;
    END
""")
print("  ✓ sp_donor_stats")

# 4. Test the views and procedures
print("\n=== Testing Views ===")

cursor.execute("SELECT * FROM vw_dashboard_summary")
row = cursor.fetchone()
cols = [c[0] for c in cursor.description]
print("  vw_dashboard_summary:", dict(zip(cols, row)))

cursor.execute("SELECT * FROM vw_blood_stock_status")
rows = cursor.fetchall()
print("  vw_blood_stock_status:")
for r in rows:
    print(f"    {r[0]}: {r[1]}ml — {r[2]} ({r[3]})")

cursor.execute("SELECT * FROM vw_donor_details")
rows = cursor.fetchall()
print(f"  vw_donor_details: {len(rows)} donors")
for r in rows:
    print(f"    #{r[0]} {r[1]} ({r[2]}) — {r[3]}")

print("\n=== Testing Procedures ===")
cursor.execute("CALL sp_blood_inventory_report()")
rows = cursor.fetchall()
print("  sp_blood_inventory_report:")
for r in rows:
    print(f"    {r[0]}: {r[1]}ml — {r[2]}")

cursor.execute("CALL sp_donor_stats(1)")
rows = cursor.fetchall()
print("  sp_donor_stats(1):")
for r in rows:
    print(f"    #{r[0]} {r[1]} ({r[2]}) — {r[3]} donations, {r[4]}ml donated, {r[5]} requests")

print("\n✅ All database objects installed and verified successfully!")
