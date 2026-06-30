import sqlite3
import datetime

DB_NAME = "users.db"


def connect():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        first_name TEXT,
        verified INTEGER DEFAULT 0,
        total_messages INTEGER DEFAULT 0,
        join_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS banned (
        user_id INTEGER PRIMARY KEY,
        reason TEXT,
        banned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        content TEXT,
        saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        role TEXT,
        message TEXT,
        sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def add_user(user):
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
    INSERT OR IGNORE INTO users (user_id, username, first_name)
    VALUES (?, ?, ?)
    """, (user.id, user.username, user.first_name))
    is_new = cur.rowcount > 0
    conn.commit()
    conn.close()
    return is_new


def verify_user(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("UPDATE users SET verified = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def add_message(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("UPDATE users SET total_messages = total_messages + 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def get_user(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    data = cur.fetchone()
    conn.close()
    return data


def total_users():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    total = cur.fetchone()[0]
    conn.close()
    return total


def verified_users():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users WHERE verified = 1")
    total = cur.fetchone()[0]
    conn.close()
    return total


def delete_user(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def all_users():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users ORDER BY join_date DESC")
    users = cur.fetchall()
    conn.close()
    return users


# ===========================
# BAN SYSTEM
# ===========================

def ban_user(user_id, reason="No reason"):
    conn = connect()
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO banned (user_id, reason) VALUES (?, ?)", (user_id, reason))
    conn.commit()
    conn.close()


def unban_user(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("DELETE FROM banned WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def is_banned(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM banned WHERE user_id = ?", (user_id,))
    result = cur.fetchone()
    conn.close()
    return result is not None


def all_banned():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM banned")
    rows = cur.fetchall()
    conn.close()
    return rows


# ===========================
# NOTES
# ===========================

def save_note(user_id, content):
    conn = connect()
    cur = conn.cursor()
    cur.execute("INSERT INTO notes (user_id, content) VALUES (?, ?)", (user_id, content))
    conn.commit()
    conn.close()


def get_notes(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT content, saved_at FROM notes WHERE user_id = ? ORDER BY saved_at DESC LIMIT 5", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def clear_notes(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


# ===========================
# CHAT HISTORY
# ===========================

def add_history(user_id, role, message):
    conn = connect()
    cur = conn.cursor()
    cur.execute("INSERT INTO chat_history (user_id, role, message) VALUES (?, ?, ?)", (user_id, role, message))
    conn.commit()
    conn.close()


def get_history(user_id, limit=10):
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
    SELECT role, message, sent_at FROM chat_history
    WHERE user_id = ?
    ORDER BY sent_at DESC LIMIT ?
    """, (user_id, limit))
    rows = cur.fetchall()
    conn.close()
    return list(reversed(rows))


def clear_history(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("DELETE FROM chat_history WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


# ===========================
# IMAGE USAGE / LIMIT
# ===========================

def get_period_key():
    """প্রতি ১২ ঘন্টায় একবার রিসেট — রাত ১২টা ও দুপুর ১২টায়।"""
    now = datetime.datetime.now()
    period = now.hour // 12  # 0 = রাত ১২টা-১১টা, 1 = দুপুর ১২টা-রাত ১১টা
    return f"{now.date().isoformat()}-{period}"


def get_image_count(user_id):
    conn = connect()
    cur = conn.cursor()
    period = get_period_key()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS image_usage (
        user_id INTEGER,
        date TEXT,
        count INTEGER DEFAULT 0,
        unlimited INTEGER DEFAULT 0,
        PRIMARY KEY (user_id, date)
    )
    """)
    conn.commit()
    cur.execute("SELECT count, unlimited FROM image_usage WHERE user_id = ? AND date = ?", (user_id, period))
    row = cur.fetchone()
    conn.close()
    if row:
        return row[0], bool(row[1])
    return 0, False


def increment_image_count(user_id):
    conn = connect()
    cur = conn.cursor()
    period = get_period_key()
    cur.execute("""
    INSERT INTO image_usage (user_id, date, count, unlimited)
    VALUES (?, ?, 1, 0)
    ON CONFLICT(user_id, date) DO UPDATE SET count = count + 1
    """, (user_id, period))
    conn.commit()
    conn.close()


def grant_unlimited(user_id):
    conn = connect()
    cur = conn.cursor()
    period = get_period_key()
    cur.execute("""
    INSERT INTO image_usage (user_id, date, count, unlimited)
    VALUES (?, ?, 0, 1)
    ON CONFLICT(user_id, date) DO UPDATE SET unlimited = 1
    """, (user_id, period))
    conn.commit()
    conn.close()


def revoke_unlimited(user_id):
    conn = connect()
    cur = conn.cursor()
    period = get_period_key()
    cur.execute("""
    UPDATE image_usage SET unlimited = 0 WHERE user_id = ? AND date = ?
    """, (user_id, period))
    conn.commit()
    conn.close()


# ===========================
# REFERRAL SYSTEM
# ===========================

def add_referral(referrer_id, new_user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS referrals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        referrer_id INTEGER,
        referred_id INTEGER UNIQUE,
        referred_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    try:
        cur.execute(
            "INSERT OR IGNORE INTO referrals (referrer_id, referred_id) VALUES (?, ?)",
            (referrer_id, new_user_id)
        )
        conn.commit()
    except Exception:
        pass
    conn.close()


def get_referral_count(user_id):
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS referrals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        referrer_id INTEGER,
        referred_id INTEGER UNIQUE,
        referred_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM referrals WHERE referrer_id = ?", (user_id,))
    count = cur.fetchone()[0]
    conn.close()
    return count


def get_daily_referral_count(user_id):
    """আজকে কতজন রেফার করেছে সেটা গণনা করে।"""
    conn = connect()
    cur = conn.cursor()
    today = datetime.date.today().isoformat()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS referrals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        referrer_id INTEGER,
        referred_id INTEGER UNIQUE,
        referred_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    cur.execute(
        "SELECT COUNT(*) FROM referrals WHERE referrer_id = ? AND DATE(referred_at) = ?",
        (user_id, today)
    )
    count = cur.fetchone()[0]
    conn.close()
    return count


if __name__ == "__main__":
    create_tables()
    print("✅ Database Ready!")
