-- ============================================================
-- 1-НҰСҚА: МИКРОҚАРЖЫЛЫҚ API (FinTech)
-- ============================================================

DROP TABLE IF EXISTS TransactionLogs;
DROP TABLE IF EXISTS Applications;
DROP TABLE IF EXISTS CreditProducts;
DROP TABLE IF EXISTS Users;

-- ============================================================
-- 1. Users (пайдаланушылар)
-- ============================================================
CREATE TABLE Users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(200) NOT NULL,
    birth_date DATE NOT NULL,
    registration_date DATE DEFAULT (CURRENT_DATE),
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    region VARCHAR(50),
    INDEX idx_email (email)
);

-- ============================================================
-- 2. CreditProducts (кредиттік өнімдер)
-- ============================================================
CREATE TABLE CreditProducts (
    id INT PRIMARY KEY AUTO_INCREMENT,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    min_amount DECIMAL(15,2) NOT NULL,
    max_amount DECIMAL(15,2) NOT NULL,
    interest_rate DECIMAL(5,2) NOT NULL,
    term_months INT NOT NULL
);

-- ============================================================
-- 3. Applications (өтінімдер)
-- ============================================================
CREATE TABLE Applications (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    product_id INT,
    application_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    requested_amount DECIMAL(15,2) NOT NULL,
    approved_amount DECIMAL(15,2),
    status VARCHAR(50) DEFAULT 'pending',
    credit_limit DECIMAL(15,2),
    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES CreditProducts(id),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status)
);

-- ============================================================
-- 4. TransactionLogs (транзакция журналы)
-- ============================================================
CREATE TABLE TransactionLogs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    application_id INT,
    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(15,2) NOT NULL,
    transaction_type VARCHAR(50) NOT NULL,
    description TEXT,
    FOREIGN KEY (application_id) REFERENCES Applications(id) ON DELETE CASCADE,
    INDEX idx_application_id (application_id)
);

-- ============================================================
-- ТЕСТ ДЕРЕКТЕРІ
-- ============================================================

-- Пайдаланушылар
INSERT INTO Users (full_name, birth_date, email, phone, region, registration_date) VALUES
('Айдар Нұрланұлы', '1996-01-15', 'aidar@email.com', '+77011234567', 'Алматы', '2024-01-15'),
('Бауыржан Серікұлы', '1989-02-20', 'bauyrzhan@email.com', '+77019876543', 'Астана', '2024-02-20'),
('Гүлнар Маратқызы', '1982-03-10', 'gulnar@email.com', '+77015678901', 'Шымкент', '2024-03-10'),
('Дамир Ерланұлы', '2000-04-05', 'damir@email.com', '+77013456789', 'Қарағанды', '2024-04-05'),
('Жанар Әлімқызы', '1993-05-12', 'zhanar@email.com', '+77017890123', 'Алматы', '2024-05-12');

-- Кредиттік өнімдер
INSERT INTO CreditProducts (product_name, category, min_amount, max_amount, interest_rate, term_months) VALUES
('Жылдам несие', 'Микроқаржы', 50000, 500000, 12.5, 6),
('Автокредит', 'Тұтынушылық', 1000000, 5000000, 8.5, 36),
('Ипотека', 'Тұрғын үй', 5000000, 30000000, 6.5, 120),
('Білім алу несиесі', 'Білім', 100000, 2000000, 5.0, 24),
('Кәсіпкерлік несие', 'Бизнес', 500000, 10000000, 9.0, 60);

-- Өтінімдер
INSERT INTO Applications (user_id, product_id, application_date, requested_amount, status) VALUES
(1, 1, '2024-01-20 10:30:00', 200000, 'Approved'),
(2, 2, '2024-02-25 14:15:00', 3000000, 'Pending'),
(3, 3, '2024-03-15 09:00:00', 15000000, 'Approved'),
(4, 4, '2024-04-10 16:45:00', 500000, 'Rejected'),
(5, 5, '2024-05-20 11:20:00', 2000000, 'Processing'),
(1, 2, '2024-06-01 08:30:00', 2500000, 'Pending'),
(2, 1, '2024-06-15 13:40:00', 450000, 'Approved');

-- Транзакция журналы
INSERT INTO TransactionLogs (application_id, amount, transaction_type, description)
SELECT id, requested_amount * 0.02, 'Commission', 'Өңдеу комиссиясы'
FROM Applications WHERE status = 'Approved';

-- ============================================================
-- САҚТАЛҒАН ПРОЦЕДУРА
-- ============================================================
DELIMITER //

CREATE PROCEDURE sp_ApproveApplication(
    IN p_application_id INT,
    IN p_user_age INT,
    OUT p_result_message VARCHAR(255)
)
BEGIN
    DECLARE v_credit_limit DECIMAL(12,2);
    DECLARE v_requested_amount DECIMAL(12,2);
    DECLARE v_current_status VARCHAR(20);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_result_message = 'Қате орын алды';
    END;

    START TRANSACTION;

    SELECT requested_amount, status INTO v_requested_amount, v_current_status
    FROM Applications
    WHERE id = p_application_id;

    IF v_current_status != 'Pending' THEN
        ROLLBACK;
        SET p_result_message = CONCAT('Статус: ', v_current_status);
    ELSE
        IF p_user_age BETWEEN 18 AND 25 THEN
            SET v_credit_limit = 500000;
        ELSEIF p_user_age BETWEEN 26 AND 40 THEN
            SET v_credit_limit = 1500000;
        ELSEIF p_user_age BETWEEN 41 AND 60 THEN
            SET v_credit_limit = 1000000;
        ELSE
            SET v_credit_limit = 300000;
        END IF;

        IF v_requested_amount <= v_credit_limit THEN
            UPDATE Applications
            SET status = 'Approved',
                approved_amount = v_requested_amount,
                credit_limit = v_credit_limit
            WHERE id = p_application_id;

            INSERT INTO TransactionLogs (application_id, amount, transaction_type, description)
            VALUES (p_application_id, v_requested_amount * 0.02, 'Commission', 'Approval fee');

            COMMIT;
            SET p_result_message = 'Approved';
        ELSE
            UPDATE Applications SET status = 'Rejected' WHERE id = p_application_id;
            COMMIT;
            SET p_result_message = 'Rejected';
        END IF;
    END IF;
END //

DELIMITER ;

-- ============================================================
-- ТЕКСЕРУ
-- ============================================================
SELECT 'Users' AS table_name, COUNT(*) AS count FROM Users
UNION ALL
SELECT 'CreditProducts', COUNT(*) FROM CreditProducts
UNION ALL
SELECT 'Applications', COUNT(*) FROM Applications
UNION ALL
SELECT 'TransactionLogs', COUNT(*) FROM TransactionLogs;