import sqlite3
import random
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_NAME = "hsr.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

# ============================================================================
# 1. 初始化關聯式資料庫 (11 張表、PK/FK 約束與測試假資料)
# ============================================================================
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS Station (
        station_id INTEGER PRIMARY KEY,
        station_name TEXT NOT NULL,
        city TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Train (
        train_id INTEGER PRIMARY KEY,
        train_number TEXT NOT NULL UNIQUE,
        train_type TEXT NOT NULL,
        capacity INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Seat (
        seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
        train_id INTEGER NOT NULL,
        car_number INTEGER NOT NULL,
        seat_number TEXT NOT NULL,
        seat_type TEXT NOT NULL,
        FOREIGN KEY (train_id) REFERENCES Train(train_id)
    );

    CREATE TABLE IF NOT EXISTS TrainSchedule (
        schedule_id INTEGER PRIMARY KEY,
        train_id INTEGER NOT NULL,
        travel_date TEXT NOT NULL,
        departure_time TEXT NOT NULL,
        arrival_time TEXT NOT NULL,
        FOREIGN KEY (train_id) REFERENCES Train(train_id)
    );

    CREATE TABLE IF NOT EXISTS ScheduleStop (
        stop_id INTEGER PRIMARY KEY,
        schedule_id INTEGER NOT NULL,
        station_id INTEGER NOT NULL,
        stop_sequence INTEGER NOT NULL,
        arrival_time TEXT NOT NULL,
        departure_time TEXT NOT NULL,
        FOREIGN KEY (schedule_id) REFERENCES TrainSchedule(schedule_id),
        FOREIGN KEY (station_id) REFERENCES Station(station_id)
    );

    CREATE TABLE IF NOT EXISTS Member (
        member_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        register_date TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Booking (
        booking_id TEXT PRIMARY KEY,
        member_id INTEGER NOT NULL,
        booking_time TEXT NOT NULL,
        total_amount REAL NOT NULL,
        booking_status TEXT NOT NULL,
        FOREIGN KEY (member_id) REFERENCES Member(member_id)
    );

    CREATE TABLE IF NOT EXISTS Payment (
        payment_id TEXT PRIMARY KEY,
        booking_id TEXT NOT NULL,
        payment_time TEXT NOT NULL,
        payment_method TEXT NOT NULL,
        payment_amount REAL NOT NULL,
        payment_status TEXT NOT NULL,
        FOREIGN KEY (booking_id) REFERENCES Booking(booking_id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS Ticket (
        ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id TEXT NOT NULL,
        schedule_id INTEGER NOT NULL,
        passenger_name TEXT NOT NULL,
        seat_number TEXT NOT NULL,
        ticket_type TEXT NOT NULL,
        ticket_price REAL NOT NULL,
        ticket_status TEXT NOT NULL,
        boarding_stop_id INTEGER NOT NULL,
        alighting_stop_id INTEGER NOT NULL,
        FOREIGN KEY (booking_id) REFERENCES Booking(booking_id) ON DELETE CASCADE,
        FOREIGN KEY (schedule_id) REFERENCES TrainSchedule(schedule_id),
        FOREIGN KEY (boarding_stop_id) REFERENCES ScheduleStop(stop_id),
        FOREIGN KEY (alighting_stop_id) REFERENCES ScheduleStop(stop_id)
    );

    CREATE TABLE IF NOT EXISTS FAQ_Knowledge (
        faq_id INTEGER PRIMARY KEY,
        category TEXT NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS CustomerServiceLog (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        member_id INTEGER NOT NULL,
        matched_faq_id INTEGER NULL,
        user_query TEXT NOT NULL,
        bot_response TEXT NOT NULL,
        feedback_rating INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY (member_id) REFERENCES Member(member_id),
        FOREIGN KEY (matched_faq_id) REFERENCES FAQ_Knowledge(faq_id) ON DELETE SET NULL
    );
    """)

    cursor.execute("SELECT COUNT(*) FROM Station")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("INSERT INTO Station VALUES (?, ?, ?)", [
            (1, '南港', '台北市'), (2, '台北', '台北市'), (3, '板橋', '新北市'),
            (4, '桃園', '桃園市'), (5, '新竹', '新竹縣'), (6, '台中', '台中市'), (7, '左營', '高雄市')
        ])
        cursor.executemany("INSERT INTO Train VALUES (?, ?, ?, ?)", [
            (1, '0669', '直達班次', 25),
            (2, '0849', '全線班次', 25),
            (3, '0675', '推薦離峰', 25)
        ])
        for train_id in [1, 2, 3]:
            for r in range(1, 6):
                for c in ['A', 'B', 'C', 'D', 'E']:
                    cursor.execute("INSERT INTO Seat (train_id, car_number, seat_number, seat_type) VALUES (?, 6, ?, '標準座')",
                                   (train_id, f"{r}{c}"))

        cursor.executemany("INSERT INTO TrainSchedule VALUES (?, ?, ?, ?, ?)", [
            (101, 1, '2026-10-24', '18:11', '20:05'),
            (102, 2, '2026-10-24', '18:31', '20:45'),
            (103, 3, '2026-10-24', '19:11', '21:05')
        ])
        cursor.executemany("INSERT INTO ScheduleStop VALUES (?, ?, ?, ?, ?, ?)", [
            (1, 101, 2, 1, '18:11', '18:11'), (2, 101, 6, 2, '18:58', '19:00'), (3, 101, 7, 3, '20:05', '20:05'),
            (4, 102, 2, 1, '18:31', '18:31'), (5, 102, 3, 2, '18:39', '18:40'), (6, 102, 4, 3, '18:52', '18:53'),
            (7, 102, 5, 4, '19:04', '19:05'), (8, 102, 6, 5, '19:28', '19:30'), (9, 102, 7, 6, '20:45', '20:45'),
            (10, 103, 2, 1, '19:11', '19:11'), (11, 103, 5, 2, '19:42', '19:43'), (12, 103, 6, 3, '20:06', '20:08'), (13, 103, 7, 4, '21:05', '21:05')
        ])
        cursor.execute("INSERT INTO Member VALUES (?, ?, ?, ?, ?, ?)",
                       (1001, '王大明', '0912-345-678', 'daming.wang@example.com', '123456', '2025-01-15 14:22:10'))
        cursor.executemany("INSERT INTO FAQ_Knowledge VALUES (?, ?, ?, ?, ?)", [
            (1, '退換票規定', '退票手續費與相關規定', '乘車前 30 分鐘以前辦理退票，每張酌收手續費 20 元；逾時恕不受理退票。', '2026-10-01'),
            (2, '行李限制', '行李攜帶尺寸與重量限制', '每件隨身行李長、寬、高總和不得超過 220 公分，單件重量不得超過 40 公斤。', '2026-10-01'),
            (3, '早鳥優惠', '早鳥優惠折扣時程', '乘車日前 29 天至前 5 天購票，有機會享 65 折、8 折或 9 折限量早鳥優惠！', '2026-10-01')
        ])
        conn.commit()
    conn.close()

@app.route("/")
def index():
    return render_template("index.html")

# ============================================================================
# [SQL 操作：INSERT INTO Member & SELECT 登入驗證] 會員註冊與登入
# ============================================================================
@app.route("/api/register", methods=["POST"])
def register_member():
    data = request.json
    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    if not name or not phone or not email or not password:
        return jsonify({"success": False, "message": "請完整填寫所有註冊欄位！"})

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            INSERT INTO Member (name, phone, email, password, register_date)
            VALUES (?, ?, ?, ?, ?)
        """, (name, phone, email, password, now))
        new_id = cursor.lastrowid
        conn.commit()
        return jsonify({
            "success": True,
            "member": {"member_id": new_id, "name": name, "phone": phone, "email": email}
        })
    except sqlite3.IntegrityError:
        return jsonify({"success": False, "message": "此 Email 已被註冊（違反 UNIQUE 約束），請更換信箱或直接登入！"})
    finally:
        conn.close()

@app.route("/api/login", methods=["POST"])
def login_member():
    data = request.json
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT member_id, name, phone, email FROM Member WHERE email = ? AND password = ?", (email, password))
    row = cursor.fetchone()
    conn.close()

    if row:
        return jsonify({"success": True, "member": dict(row)})
    return jsonify({"success": False, "message": "帳號或密碼錯誤！"})

# ============================================================================
# [SQL 操作：SELECT + 4表 JOIN 1] 查詢符合起訖站與日期的可用班次
# ============================================================================
@app.route("/api/trains", methods=["GET"])
def search_trains():
    start_id = request.args.get("start")
    end_id = request.args.get("end")
    travel_date = request.args.get("date")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT ts.schedule_id, t.train_id, t.train_number, t.train_type,
               ss1.departure_time, ss2.arrival_time,
               ss1.stop_id AS boarding_stop_id, ss2.stop_id AS alighting_stop_id,
               ss1.stop_sequence AS req_start_seq, ss2.stop_sequence AS req_end_seq,
               CASE t.train_number WHEN '0669' THEN 1490 WHEN '0849' THEN 1340 ELSE 1190 END AS price
        FROM TrainSchedule ts
        JOIN Train t ON ts.train_id = t.train_id
        JOIN ScheduleStop ss1 ON ts.schedule_id = ss1.schedule_id
        JOIN ScheduleStop ss2 ON ts.schedule_id = ss2.schedule_id
        WHERE ts.travel_date = ?
          AND ss1.station_id = ?
          AND ss2.station_id = ?
          AND ss1.stop_sequence < ss2.stop_sequence
        ORDER BY ss1.departure_time
    """, (travel_date, start_id, end_id))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(rows)

# ============================================================================
# [SQL 操作：SELECT + JOIN + 子查詢區間碰撞檢查] 查詢座位即時可用狀態
# ============================================================================
@app.route("/api/seats", methods=["GET"])
def get_seats():
    schedule_id = request.args.get("schedule_id")
    train_id = request.args.get("train_id")
    req_start_seq = int(request.args.get("req_start_seq"))
    req_end_seq = int(request.args.get("req_end_seq"))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.seat_number,
               (SELECT COUNT(*)
                FROM Ticket tk
                JOIN ScheduleStop ss_start ON tk.boarding_stop_id = ss_start.stop_id
                JOIN ScheduleStop ss_end ON tk.alighting_stop_id = ss_end.stop_id
                WHERE tk.schedule_id = ?
                  AND tk.seat_number = s.seat_number
                  AND tk.ticket_status = 'CONFIRMED'
                  AND NOT (ss_end.stop_sequence <= ? OR ss_start.stop_sequence >= ?)
               ) AS conflict_count
        FROM Seat s
        WHERE s.train_id = ?
        ORDER BY s.seat_id
    """, (schedule_id, req_start_seq, req_end_seq, train_id))
    seats = [{"seat_number": r["seat_number"], "is_sold": r["conflict_count"] > 0} for r in cursor.fetchall()]
    conn.close()
    return jsonify(seats)

# ============================================================================
# [SQL 操作：INSERT + Transaction 交易控制] 確認劃位並寫入三張關聯表
# ============================================================================
@app.route("/api/book", methods=["POST"])
def create_booking():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN IMMEDIATE TRANSACTION;")

        for seat_num in data["selected_seats"]:
            cursor.execute("""
                SELECT COUNT(*) AS cnt
                FROM Ticket tk
                JOIN ScheduleStop ss_start ON tk.boarding_stop_id = ss_start.stop_id
                JOIN ScheduleStop ss_end ON tk.alighting_stop_id = ss_end.stop_id
                WHERE tk.schedule_id = ? AND tk.seat_number = ? AND tk.ticket_status = 'CONFIRMED'
                  AND NOT (ss_end.stop_sequence <= ? OR ss_start.stop_sequence >= ?)
            """, (data["schedule_id"], seat_num, data["req_start_seq"], data["req_end_seq"]))
            if cursor.fetchone()["cnt"] > 0:
                raise Exception(f"座位 {seat_num} 已被搶先訂走，交易已自動 ROLLBACK！")

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        booking_id = f"T{random.randint(10000, 99999)}"
        total_amount = data["price"] * len(data["selected_seats"])

        cursor.execute("INSERT INTO Booking VALUES (?, ?, ?, ?, 'PAID')",
                       (booking_id, data["member_id"], now, total_amount))

        for seat_num in data["selected_seats"]:
            cursor.execute("""
                INSERT INTO Ticket (booking_id, schedule_id, passenger_name, seat_number, ticket_type, ticket_price, ticket_status, boarding_stop_id, alighting_stop_id)
                VALUES (?, ?, ?, ?, '全票', ?, 'CONFIRMED', ?, ?)
            """, (booking_id, data["schedule_id"], data["passenger_name"], seat_num, data["price"], data["boarding_stop_id"], data["alighting_stop_id"]))

        cursor.execute("INSERT INTO Payment VALUES (?, ?, ?, 'CreditCard', ?, 'SUCCESS')",
                       (f"PAY{random.randint(100000, 999999)}", booking_id, now, total_amount))

        conn.commit()
        return jsonify({"success": True, "booking_id": booking_id, "total_amount": total_amount})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)})
    finally:
        conn.close()

# ============================================================================
# [SQL 操作：5表 JOIN 2] 查詢會員個人資料與歷史訂單明細
# ============================================================================
@app.route("/api/member/<int:member_id>", methods=["GET"])
def get_member(member_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Member WHERE member_id = ?", (member_id,))
    member = dict(cursor.fetchone())

    cursor.execute("""
        SELECT b.booking_id, b.booking_time, b.total_amount, b.booking_status AS status,
               t.train_number,
               st1.station_name || ' → ' || st2.station_name AS route,
               GROUP_CONCAT('6車' || tk.seat_number, ', ') AS seats
        FROM Booking b
        JOIN Ticket tk ON b.booking_id = tk.booking_id
        JOIN TrainSchedule ts ON tk.schedule_id = ts.schedule_id
        JOIN Train t ON ts.train_id = t.train_id
        JOIN ScheduleStop ss1 ON tk.boarding_stop_id = ss1.stop_id
        JOIN Station st1 ON ss1.station_id = st1.station_id
        JOIN ScheduleStop ss2 ON tk.alighting_stop_id = ss2.stop_id
        JOIN Station st2 ON ss2.station_id = st2.station_id
        WHERE b.member_id = ?
        GROUP BY b.booking_id
        ORDER BY b.booking_time DESC
    """, (member_id,))
    history = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return jsonify({"member": member, "history": history})

# ============================================================================
# [SQL 操作：UPDATE] 級聯退票狀態更新
# ============================================================================
@app.route("/api/refund/<booking_id>", methods=["POST"])
def refund_booking(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE Booking SET booking_status = 'CANCELLED' WHERE booking_id = ?", (booking_id,))
    cursor.execute("UPDATE Ticket SET ticket_status = 'CANCELLED' WHERE booking_id = ?", (booking_id,))
    cursor.execute("UPDATE Payment SET payment_status = 'REFUNDED' WHERE booking_id = ?", (booking_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# ============================================================================
# [SQL 操作：DELETE] 級聯刪除已取消訂單紀錄
# ============================================================================
@app.route("/api/booking/<booking_id>", methods=["DELETE"])
def delete_booking(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Booking WHERE booking_id = ? AND booking_status = 'CANCELLED'", (booking_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# ============================================================================
# [SQL 操作：3表 JOIN 3 + INSERT + DELETE] 智能客服問答與日誌管理
# ============================================================================
@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    query = data["query"]
    member_id = data["member_id"]

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM FAQ_Knowledge")
    faqs = cursor.fetchall()

    matched_faq = None
    for faq in faqs:
        if ('退' in query or '手續費' in query) and '退' in faq["category"]:
            matched_faq = faq; break
        if ('行李' in query or '尺寸' in query or '重' in query) and '行李' in faq["category"]:
            matched_faq = faq; break
        if ('早鳥' in query or '優惠' in query or '折' in query) and '早鳥' in faq["category"]:
            matched_faq = faq; break

    reply = f"【{matched_faq['category']}】{matched_faq['answer']}" if matched_faq else "感謝您的提問！知識庫尚無完全符合條文，請撥打高鐵客服專線 4066-3000。"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO CustomerServiceLog (member_id, matched_faq_id, user_query, bot_response, feedback_rating, created_at)
        VALUES (?, ?, ?, ?, 5, ?)
    """, (member_id, matched_faq["faq_id"] if matched_faq else None, query, reply, now))
    conn.commit()
    conn.close()
    return jsonify({"reply": reply})

@app.route("/api/chat/logs", methods=["DELETE"])
def clear_logs():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM CustomerServiceLog WHERE matched_faq_id IS NULL")
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return jsonify({"deletedCount": deleted})

# ============================================================================
# [SQL 操作：4種聚合函式 (COUNT, SUM, AVG, MAX) + 2組 GROUP BY + HAVING]
# ============================================================================
@app.route("/api/stats", methods=["GET"])
def get_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ts.schedule_id, t.train_number,
               COUNT(tk.ticket_id) AS ticket_count,
               SUM(tk.ticket_price) AS total_revenue,
               ROUND(AVG(tk.ticket_price), 0) AS avg_price
        FROM TrainSchedule ts
        JOIN Train t ON ts.train_id = t.train_id
        JOIN Ticket tk ON ts.schedule_id = tk.schedule_id
        WHERE tk.ticket_status = 'CONFIRMED'
        GROUP BY ts.schedule_id, t.train_number
        HAVING COUNT(tk.ticket_id) >= 1
    """)
    schedule_stats = [dict(r) for r in cursor.fetchall()]

    cursor.execute("""
        SELECT m.member_id, m.name,
               COUNT(tk.ticket_id) AS total_tickets,
               SUM(tk.ticket_price) AS total_spent,
               MAX(tk.ticket_price) AS max_ticket_price
        FROM Member m
        JOIN Booking b ON m.member_id = b.member_id
        JOIN Ticket tk ON b.booking_id = tk.booking_id
        WHERE tk.ticket_status = 'CONFIRMED'
        GROUP BY m.member_id, m.name
        HAVING SUM(tk.ticket_price) >= 1000
    """)
    member_stats = [dict(r) for r in cursor.fetchall()]

    conn.close()
    return jsonify({"scheduleStats": schedule_stats, "memberStats": member_stats})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", debug=True, port=5000)