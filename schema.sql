-- ============================================================================
-- 台灣高鐵智慧訂位系統 (THSR Smart Ticket Booking System)
-- 完整關聯式資料庫 DDL & DML 腳本 (第五組)
-- ============================================================================

-- ============================================================================
-- 第一部分：建立 11 張正規化資料表 (含 Primary Key 與 12 組 Foreign Key)
-- ============================================================================

CREATE TABLE Station (
    station_id INT PRIMARY KEY,
    station_name NVARCHAR(50) NOT NULL,
    city NVARCHAR(50) NOT NULL
);

CREATE TABLE Train (
    train_id INT PRIMARY KEY,
    train_number VARCHAR(10) NOT NULL UNIQUE,
    train_type NVARCHAR(20) NOT NULL,
    capacity INT NOT NULL
);

CREATE TABLE Seat (
    seat_id INT PRIMARY KEY,
    train_id INT NOT NULL,
    car_number INT NOT NULL,
    seat_number VARCHAR(5) NOT NULL,
    seat_type NVARCHAR(20) NOT NULL,
    FOREIGN KEY (train_id) REFERENCES Train(train_id)
);

CREATE TABLE TrainSchedule (
    schedule_id INT PRIMARY KEY,
    train_id INT NOT NULL,
    travel_date DATE NOT NULL,
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL,
    FOREIGN KEY (train_id) REFERENCES Train(train_id)
);

CREATE TABLE ScheduleStop (
    stop_id INT PRIMARY KEY,
    schedule_id INT NOT NULL,
    station_id INT NOT NULL,
    stop_sequence INT NOT NULL,
    arrival_time TIME NOT NULL,
    departure_time TIME NOT NULL,
    FOREIGN KEY (schedule_id) REFERENCES TrainSchedule(schedule_id),
    FOREIGN KEY (station_id) REFERENCES Station(station_id)
);

CREATE TABLE Member (
    member_id INT PRIMARY KEY,
    name NVARCHAR(50) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    register_date DATETIME NOT NULL
);

CREATE TABLE Booking (
    booking_id VARCHAR(20) PRIMARY KEY,
    member_id INT NOT NULL,
    booking_time DATETIME NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    booking_status VARCHAR(20) NOT NULL,
    FOREIGN KEY (member_id) REFERENCES Member(member_id)
);

CREATE TABLE Payment (
    payment_id VARCHAR(30) PRIMARY KEY,
    booking_id VARCHAR(20) NOT NULL,
    payment_time DATETIME NOT NULL,
    payment_method VARCHAR(30) NOT NULL,
    payment_amount DECIMAL(10, 2) NOT NULL,
    payment_status VARCHAR(20) NOT NULL,
    FOREIGN KEY (booking_id) REFERENCES Booking(booking_id) ON DELETE CASCADE
);

CREATE TABLE Ticket (
    ticket_id INT PRIMARY KEY,
    booking_id VARCHAR(20) NOT NULL,
    schedule_id INT NOT NULL,
    passenger_name NVARCHAR(50) NOT NULL,
    seat_number VARCHAR(5) NOT NULL,
    ticket_type NVARCHAR(20) NOT NULL,
    ticket_price DECIMAL(10, 2) NOT NULL,
    ticket_status VARCHAR(20) NOT NULL,
    boarding_stop_id INT NOT NULL,
    alighting_stop_id INT NOT NULL,
    FOREIGN KEY (booking_id) REFERENCES Booking(booking_id) ON DELETE CASCADE,
    FOREIGN KEY (schedule_id) REFERENCES TrainSchedule(schedule_id),
    FOREIGN KEY (boarding_stop_id) REFERENCES ScheduleStop(stop_id),
    FOREIGN KEY (alighting_stop_id) REFERENCES ScheduleStop(stop_id)
);

CREATE TABLE FAQ_Knowledge (
    faq_id INT PRIMARY KEY,
    category NVARCHAR(50) NOT NULL,
    question NVARCHAR(200) NOT NULL,
    answer NVARCHAR(MAX) NOT NULL,
    updated_at DATE NOT NULL
);

CREATE TABLE CustomerServiceLog (
    log_id INT PRIMARY KEY,
    member_id INT NOT NULL,
    matched_faq_id INT NULL,
    user_query NVARCHAR(MAX) NOT NULL,
    bot_response NVARCHAR(MAX) NOT NULL,
    feedback_rating INT,
    created_at DATETIME NOT NULL,
    FOREIGN KEY (member_id) REFERENCES Member(member_id),
    FOREIGN KEY (matched_faq_id) REFERENCES FAQ_Knowledge(faq_id) ON DELETE SET NULL
);

-- ============================================================================
-- 第二部分：基礎測試資料匯入 (Mock Data)
-- ============================================================================

INSERT INTO Station VALUES 
(1, N'南港', N'台北市'), (2, N'台北', N'台北市'), (3, N'板橋', N'新北市'),
(4, N'桃園', N'桃園市'), (5, N'新竹', N'新竹縣'), (6, N'台中', N'台中市'), (7, N'左營', N'高雄市');

INSERT INTO Train VALUES 
(1, '0669', N'直達班次', 20),
(2, '0849', N'全線班次', 20),
(3, '0675', N'推薦離峰', 20);

INSERT INTO TrainSchedule VALUES 
(101, 1, '2026-10-24', '18:11:00', '20:05:00'),
(102, 2, '2026-10-24', '18:31:00', '20:45:00'),
(103, 3, '2026-10-24', '19:11:00', '21:05:00');

INSERT INTO ScheduleStop VALUES 
(1, 101, 2, 1, '18:11:00', '18:11:00'),
(2, 101, 6, 2, '18:58:00', '19:00:00'),
(3, 101, 7, 3, '20:05:00', '20:05:00'),
(4, 102, 2, 1, '18:31:00', '18:31:00'),
(5, 102, 3, 2, '18:39:00', '18:40:00'),
(6, 102, 4, 3, '18:52:00', '18:53:00'),
(7, 102, 5, 4, '19:04:00', '19:05:00'),
(8, 102, 6, 5, '19:28:00', '19:30:00'),
(9, 102, 7, 6, '20:45:00', '20:45:00');

INSERT INTO Member VALUES 
(1001, N'王大明', '0912-345-678', 'daming.wang@example.com', '123456', '2025-01-15 14:22:10');

INSERT INTO FAQ_Knowledge VALUES 
(1, N'退換票規定', N'退票手續費與相關規定', N'乘車前 30 分鐘以前辦理退票，每張酌收手續費 20 元；逾時恕不受理退票。', '2026-10-01'),
(2, N'行李限制', N'行李攜帶尺寸與重量限制', N'每件隨身行李長、寬、高總和不得超過 220 公分，單件重量不得超過 40 公斤。', '2026-10-01'),
(3, N'早鳥優惠', N'早鳥優惠折扣時程', N'乘車日前 29 天至前 5 天購票，有機會享 65 折、8 折或 9 折限量早鳥優惠！', '2026-10-01');

-- ============================================================================
-- 第三部分：CRUD 操作 (INSERT / SELECT / UPDATE / DELETE)
-- ============================================================================

-- 1. INSERT：新增訂票主檔、車票明細與金流紀錄
INSERT INTO Booking VALUES ('T49999', 1001, '2026-10-20 18:30:15', 1490.00, 'PAID');
INSERT INTO Ticket VALUES (1, 'T49999', 101, N'王大明', '1C', N'全票', 1490.00, 'CONFIRMED', 1, 3);
INSERT INTO Payment VALUES ('PAY882104', 'T49999', '2026-10-20 18:30:15', 'CreditCard', 1490.00, 'SUCCESS');

-- 2. SELECT：查詢特定日期可用班次與區間座位衝突檢查
SELECT * FROM TrainSchedule WHERE travel_date = '2026-10-24';

SELECT COUNT(*) AS conflict_count
FROM Ticket t
JOIN ScheduleStop ss_start ON t.boarding_stop_id = ss_start.stop_id
JOIN ScheduleStop ss_end ON t.alighting_stop_id = ss_end.stop_id
WHERE t.schedule_id = 101
  AND t.seat_number = '1C'
  AND t.ticket_status = 'CONFIRMED'
  AND NOT (ss_end.stop_sequence <= 1 OR ss_start.stop_sequence >= 3);

-- 3. UPDATE：辦理退票時級聯更新訂單、車票與金流狀態
UPDATE Booking SET booking_status = 'CANCELLED' WHERE booking_id = 'T49999';
UPDATE Ticket SET ticket_status = 'CANCELLED' WHERE booking_id = 'T49999';
UPDATE Payment SET payment_status = 'REFUNDED' WHERE booking_id = 'T49999';

-- 4. DELETE：刪除已取消訂單紀錄與無效客服日誌
DELETE FROM Booking WHERE booking_id = 'T49999' AND booking_status = 'CANCELLED';
DELETE FROM CustomerServiceLog WHERE matched_faq_id IS NULL;

-- ============================================================================
-- 第四部分：3 組多表 JOIN 查詢
-- ============================================================================

-- [JOIN 1] 4 表關聯查詢動態發車時刻表
SELECT t.train_number AS [車次],
       ss.stop_sequence AS [站序],
       s.station_name AS [停靠站],
       ss.departure_time AS [發車時間]
FROM TrainSchedule ts
JOIN Train t ON ts.train_id = t.train_id
JOIN ScheduleStop ss ON ts.schedule_id = ss.schedule_id
JOIN Station s ON ss.station_id = s.station_id
WHERE ts.travel_date = '2026-10-24'
ORDER BY t.train_number, ss.stop_sequence;

-- [JOIN 2] 5 表關聯查詢特定會員之完整訂票與座位明細
SELECT m.name AS [會員姓名],
       b.booking_id AS [訂單編號],
       t.train_number AS [車次],
       tk.seat_number AS [座位],
       tk.ticket_price AS [票價]
FROM Member m
JOIN Booking b ON m.member_id = b.member_id
JOIN Ticket tk ON b.booking_id = tk.booking_id
JOIN TrainSchedule ts ON tk.schedule_id = ts.schedule_id
JOIN Train t ON ts.train_id = t.train_id
WHERE m.member_id = 1001;

-- [JOIN 3] 3 表關聯查詢智能客服提問與對應知識庫分類
SELECT m.name AS [提問會員],
       f.category AS [問題分類],
       c.user_query AS [提問內容],
       c.feedback_rating AS [滿意度]
FROM CustomerServiceLog c
JOIN Member m ON c.member_id = m.member_id
JOIN FAQ_Knowledge f ON c.matched_faq_id = f.faq_id;

-- ============================================================================
-- 第五部分：4 種聚合函式 (COUNT, SUM, AVG, MAX) 與 2 組 GROUP BY + HAVING
-- ============================================================================

-- [GROUP BY 1] 依班次排程代碼統計營收，並透過 HAVING 篩選熱門班次
SELECT ts.schedule_id AS [排程編號],
       COUNT(tk.ticket_id) AS [售票張數],
       SUM(tk.ticket_price) AS [總營收],
       AVG(tk.ticket_price) AS [平均票價]
FROM TrainSchedule ts
JOIN Ticket tk ON ts.schedule_id = tk.schedule_id
WHERE tk.ticket_status = 'CONFIRMED'
GROUP BY ts.schedule_id
HAVING COUNT(tk.ticket_id) >= 2;

-- [GROUP BY 2] 依會員統計累計消費金額，透過 HAVING 篩選高消費 VIP 會員
SELECT m.member_id AS [會員編號],
       m.name AS [會員姓名],
       COUNT(tk.ticket_id) AS [購票總張數],
       SUM(tk.ticket_price) AS [累計消費金額],
       MAX(tk.ticket_price) AS [最高單張票價]
FROM Member m
JOIN Booking b ON m.member_id = b.member_id
JOIN Ticket tk ON b.booking_id = tk.booking_id
WHERE tk.ticket_status = 'CONFIRMED'
GROUP BY m.member_id, m.name
HAVING SUM(tk.ticket_price) >= 1000;