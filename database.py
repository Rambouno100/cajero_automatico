import psycopg2
from psycopg2.extras import RealDictCursor

DB = dict(dbname="cajero-app", user="postgres", password="Razerstriker7", host="localhost", port="5432")


def get_conn():
    return psycopg2.connect(**DB, cursor_factory=RealDictCursor)


def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id              SERIAL PRIMARY KEY,
                    card_number     VARCHAR(16) UNIQUE NOT NULL,
                    name            VARCHAR(100) NOT NULL,
                    password        TEXT NOT NULL,
                    failed_attempts INTEGER DEFAULT 0,
                    blocked         BOOLEAN DEFAULT FALSE
                );
                CREATE TABLE IF NOT EXISTS accounts (
                    id      SERIAL PRIMARY KEY,
                    user_id INTEGER UNIQUE REFERENCES users(id),
                    balance NUMERIC(12,2) DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS transactions (
                    id         SERIAL PRIMARY KEY,
                    account_id INTEGER REFERENCES accounts(id),
                    type       VARCHAR(10) NOT NULL,
                    amount     NUMERIC(12,2) NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                );
            """)
        conn.commit()


 #usuarios

def get_user(card_number):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE card_number = %s", (card_number,))
            return cur.fetchone()


def create_user(card_number, name, hashed_pw):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (card_number, name, password) VALUES (%s, %s, %s) RETURNING id",
                (card_number, name, hashed_pw)
            )
            user_id = cur.fetchone()["id"]
            cur.execute("INSERT INTO accounts (user_id) VALUES (%s)", (user_id,))
        conn.commit()


def update_failed_attempts(user_id, reset=False):
    with get_conn() as conn:
        with conn.cursor() as cur:
            if reset:
                cur.execute("UPDATE users SET failed_attempts = 0 WHERE id = %s", (user_id,))
            else:
                cur.execute("""
                    UPDATE users
                    SET failed_attempts = failed_attempts + 1,
                        blocked = (failed_attempts + 1 >= 3)
                    WHERE id = %s
                    RETURNING blocked
                """, (user_id,))
                blocked = cur.fetchone()["blocked"]
                conn.commit()
                return blocked
        conn.commit()


#movimientos

def get_account(user_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM accounts WHERE user_id = %s", (user_id,))
            return cur.fetchone()


def update_balance(account_id, amount):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (amount, account_id))
            cur.execute("INSERT INTO transactions (account_id, type, amount) VALUES (%s, %s, %s)",
                        (account_id, "DEPOSITO" if amount > 0 else "RETIRO", abs(amount)))
        conn.commit()


def get_history(account_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT type, amount, created_at FROM transactions
                WHERE account_id = %s ORDER BY created_at DESC LIMIT 10
            """, (account_id,))
            return cur.fetchall()


def get_daily_withdrawn(account_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT COALESCE(SUM(amount), 0) AS total FROM transactions
                WHERE account_id = %s AND type = 'RETIRO' AND created_at::date = CURRENT_DATE
            """, (account_id,))
            return float(cur.fetchone()["total"])


def get_recent_withdrawals(account_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT COUNT(*) AS cnt FROM transactions
                WHERE account_id = %s AND type = 'RETIRO'
                AND created_at >= NOW() - INTERVAL '10 minutes'
            """, (account_id,))
            return cur.fetchone()["cnt"]