-- ============================================================
-- SANGUIS BLOOD BANK — MySQL Stored Procedures, Triggers & Views
-- Run this file in MySQL to create PL/SQL-equivalent objects
-- ============================================================

USE sanguisbloodbank;

-- ============================================================
-- 1. STORED PROCEDURES
-- ============================================================

-- Procedure: Approve a blood request (transaction-safe)
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS sp_approve_blood_request(
    IN p_request_id INT,
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_bloodgroup VARCHAR(10);
    DECLARE v_requested_unit INT;
    DECLARE v_available_unit INT;
    
    -- Start transaction
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Transaction failed and was rolled back';
    END;
    
    START TRANSACTION;
    
    -- Get request details
    SELECT bloodgroup, unit INTO v_bloodgroup, v_requested_unit
    FROM blood_bloodrequest
    WHERE id = p_request_id AND status = 'Pending';
    
    -- Get available stock (with row lock)
    SELECT unit INTO v_available_unit
    FROM blood_stock
    WHERE bloodgroup = v_bloodgroup
    FOR UPDATE;
    
    -- Check if enough stock
    IF v_available_unit >= v_requested_unit THEN
        -- Deduct from stock
        UPDATE blood_stock 
        SET unit = unit - v_requested_unit 
        WHERE bloodgroup = v_bloodgroup;
        
        -- Mark request as approved
        UPDATE blood_bloodrequest 
        SET status = 'Approved' 
        WHERE id = p_request_id;
        
        SET p_result = CONCAT('SUCCESS: ', v_requested_unit, 'ml of ', v_bloodgroup, ' approved');
        COMMIT;
    ELSE
        SET p_result = CONCAT('FAILED: Only ', v_available_unit, 'ml available, ', v_requested_unit, 'ml requested');
        ROLLBACK;
    END IF;
END //
DELIMITER ;


-- Procedure: Approve a donation (adds units to stock)
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS sp_approve_donation(
    IN p_donation_id INT,
    OUT p_result VARCHAR(100)
)
BEGIN
    DECLARE v_bloodgroup VARCHAR(10);
    DECLARE v_donated_unit INT;
    
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result = 'ERROR: Transaction failed and was rolled back';
    END;
    
    START TRANSACTION;
    
    -- Get donation details
    SELECT bloodgroup, unit INTO v_bloodgroup, v_donated_unit
    FROM donor_blooddonate
    WHERE id = p_donation_id AND status = 'Pending';
    
    -- Add to stock
    UPDATE blood_stock 
    SET unit = unit + v_donated_unit 
    WHERE bloodgroup = v_bloodgroup;
    
    -- Mark donation as approved
    UPDATE donor_blooddonate 
    SET status = 'Approved' 
    WHERE id = p_donation_id;
    
    SET p_result = CONCAT('SUCCESS: ', v_donated_unit, 'ml of ', v_bloodgroup, ' added to stock');
    COMMIT;
END //
DELIMITER ;


-- Procedure: Get full blood inventory report
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS sp_blood_inventory_report()
BEGIN
    SELECT 
        bloodgroup AS 'Blood Group',
        unit AS 'Units (ml)',
        CASE 
            WHEN unit = 0 THEN 'CRITICAL'
            WHEN unit < 20 THEN 'LOW'
            WHEN unit < 50 THEN 'MODERATE'
            ELSE 'HEALTHY'
        END AS 'Status'
    FROM blood_stock
    ORDER BY unit ASC;
END //
DELIMITER ;


-- Procedure: Get donor statistics
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS sp_donor_stats(
    IN p_donor_id INT
)
BEGIN
    SELECT 
        d.id AS donor_id,
        CONCAT(u.first_name, ' ', u.last_name) AS donor_name,
        d.bloodgroup,
        COUNT(bd.id) AS total_donations,
        COALESCE(SUM(CASE WHEN bd.status = 'Approved' THEN bd.unit ELSE 0 END), 0) AS total_units_donated,
        COUNT(br.id) AS total_requests_made
    FROM donor_donor d
    JOIN auth_user u ON d.user_id = u.id
    LEFT JOIN donor_blooddonate bd ON bd.donor_id = d.id
    LEFT JOIN blood_bloodrequest br ON br.request_by_donor_id = d.id
    WHERE d.id = p_donor_id
    GROUP BY d.id, u.first_name, u.last_name, d.bloodgroup;
END //
DELIMITER ;


-- ============================================================
-- 2. TRIGGERS
-- ============================================================

-- Trigger: Log when blood stock goes to critical level (0)
DELIMITER //
CREATE TRIGGER IF NOT EXISTS trg_stock_critical_alert
AFTER UPDATE ON blood_stock
FOR EACH ROW
BEGIN
    IF NEW.unit = 0 AND OLD.unit > 0 THEN
        INSERT INTO blood_stock_alerts (bloodgroup, alert_type, message, created_at)
        VALUES (NEW.bloodgroup, 'CRITICAL', 
                CONCAT(NEW.bloodgroup, ' stock depleted to 0'), NOW());
    ELSEIF NEW.unit < 20 AND OLD.unit >= 20 THEN
        INSERT INTO blood_stock_alerts (bloodgroup, alert_type, message, created_at)
        VALUES (NEW.bloodgroup, 'LOW', 
                CONCAT(NEW.bloodgroup, ' stock low: ', NEW.unit, 'ml remaining'), NOW());
    END IF;
END //
DELIMITER ;

-- Alert table for the trigger
CREATE TABLE IF NOT EXISTS blood_stock_alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bloodgroup VARCHAR(10) NOT NULL,
    alert_type ENUM('CRITICAL', 'LOW', 'WARNING') NOT NULL,
    message VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    acknowledged BOOLEAN DEFAULT FALSE
);


-- Trigger: Prevent negative stock
DELIMITER //
CREATE TRIGGER IF NOT EXISTS trg_prevent_negative_stock
BEFORE UPDATE ON blood_stock
FOR EACH ROW
BEGIN
    IF NEW.unit < 0 THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Blood stock cannot be negative';
    END IF;
END //
DELIMITER ;


-- ============================================================
-- 3. VIEWS
-- ============================================================

-- View: Dashboard summary
CREATE OR REPLACE VIEW vw_dashboard_summary AS
SELECT 
    (SELECT COUNT(*) FROM donor_donor) AS total_donors,
    (SELECT COUNT(*) FROM patient_patient) AS total_patients,
    (SELECT COALESCE(SUM(unit), 0) FROM blood_stock) AS total_blood_units,
    (SELECT COUNT(*) FROM blood_bloodrequest WHERE status = 'Pending') AS pending_requests,
    (SELECT COUNT(*) FROM blood_bloodrequest WHERE status = 'Approved') AS approved_requests,
    (SELECT COUNT(*) FROM blood_bloodrequest WHERE status = 'Rejected') AS rejected_requests,
    (SELECT COUNT(*) FROM donor_blooddonate WHERE status = 'Pending') AS pending_donations;


-- View: Donor details with user info
CREATE OR REPLACE VIEW vw_donor_details AS
SELECT 
    d.id AS donor_id,
    CONCAT(u.first_name, ' ', u.last_name) AS full_name,
    u.username,
    d.bloodgroup,
    d.address,
    d.mobile,
    u.date_joined
FROM donor_donor d
JOIN auth_user u ON d.user_id = u.id;


-- View: Blood request details with patient/donor info
CREATE OR REPLACE VIEW vw_request_details AS
SELECT 
    br.id AS request_id,
    br.patient_name,
    br.patient_age,
    br.bloodgroup,
    br.unit,
    br.reason,
    br.status,
    br.date,
    CONCAT(pu.first_name, ' ', pu.last_name) AS requested_by_patient,
    CONCAT(du.first_name, ' ', du.last_name) AS requested_by_donor
FROM blood_bloodrequest br
LEFT JOIN patient_patient pp ON br.request_by_patient_id = pp.id
LEFT JOIN auth_user pu ON pp.user_id = pu.id
LEFT JOIN donor_donor dd ON br.request_by_donor_id = dd.id
LEFT JOIN auth_user du ON dd.user_id = du.id;


-- View: Blood stock with status classification
CREATE OR REPLACE VIEW vw_blood_stock_status AS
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
FROM blood_stock;
