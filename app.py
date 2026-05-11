from flask import Flask, render_template, request, jsonify
import sqlite3
import os
import re
import html

app = Flask(__name__)
app.secret_key = "cybershield-demo-only"

_is_vercel = bool(os.environ.get("VERCEL"))
DB_PATH = "/tmp/demo.db" if _is_vercel else os.path.join(os.path.dirname(__file__), "database", "demo.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS demo_users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            notes TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS xss_comments (
            id INTEGER PRIMARY KEY,
            author TEXT,
            comment TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("SELECT COUNT(*) FROM demo_users")
    if c.fetchone()[0] == 0:
        demo_users = [
            ("admin",   "admin123", "admin", "Administrator account"),
            ("alice",   "password1", "user", "Regular user"),
            ("bob",     "qwerty",    "user", "Regular user"),
            ("charlie", "letmein",   "user", "Regular user"),
        ]
        c.executemany(
            "INSERT INTO demo_users (username, password, role, notes) VALUES (?,?,?,?)",
            demo_users,
        )
    conn.commit()
    conn.close()


# ── Pages ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/sql-injection", methods=["GET", "POST"])
def sql_injection():
    result = None
    query_used = None
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        query_used = f"SELECT * FROM demo_users WHERE username='{username}' AND password='{password}'"
        try:
            conn = get_db()
            rows = conn.execute(query_used).fetchall()
            conn.close()
            result = [dict(r) for r in rows]
        except Exception as e:
            error = str(e)
    return render_template("sql_vulnerable.html",
                           result=result, query_used=query_used, error=error)


@app.route("/sql-secure", methods=["GET", "POST"])
def sql_secure():
    result = None
    query_used = None
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        query_used = "SELECT * FROM demo_users WHERE username=? AND password=?"
        try:
            conn = get_db()
            rows = conn.execute(query_used, (username, password)).fetchall()
            conn.close()
            result = [dict(r) for r in rows]
        except Exception as e:
            error = str(e)
    return render_template("sql_secure.html",
                           result=result, query_used=query_used, error=error)


@app.route("/xss-demo", methods=["GET", "POST"])
def xss_demo():
    if request.method == "POST":
        author  = request.form.get("author", "Anonymous")
        comment = request.form.get("comment", "")
        conn = get_db()
        conn.execute("INSERT INTO xss_comments (author, comment) VALUES (?,?)",
                     (author, comment))
        conn.commit()
        conn.close()
    conn = get_db()
    comments = [dict(r) for r in conn.execute(
        "SELECT * FROM xss_comments ORDER BY created_at DESC LIMIT 20").fetchall()]
    conn.close()
    return render_template("xss_vulnerable.html", comments=comments, safe_mode=False)


@app.route("/xss-secure", methods=["GET", "POST"])
def xss_secure():
    if request.method == "POST":
        author  = html.escape(request.form.get("author", "Anonymous"))
        comment = html.escape(request.form.get("comment", ""))
        conn = get_db()
        conn.execute("INSERT INTO xss_comments (author, comment) VALUES (?,?)",
                     (author, comment))
        conn.commit()
        conn.close()
    conn = get_db()
    comments = [dict(r) for r in conn.execute(
        "SELECT * FROM xss_comments ORDER BY created_at DESC LIMIT 20").fetchall()]
    conn.close()
    return render_template("xss_vulnerable.html", comments=comments, safe_mode=True)


@app.route("/xss-clear", methods=["POST"])
def xss_clear():
    conn = get_db()
    conn.execute("DELETE FROM xss_comments")
    conn.commit()
    conn.close()
    return jsonify({"status": "cleared"})


@app.route("/password-analyzer")
def password_analyzer():
    return render_template("password_analyzer.html")


@app.route("/api/password-strength", methods=["POST"])
def password_strength():
    data     = request.get_json()
    password = data.get("password", "")

    checks = {
        "length_8":  len(password) >= 8,
        "length_12": len(password) >= 12,
        "uppercase": bool(re.search(r"[A-Z]", password)),
        "lowercase": bool(re.search(r"[a-z]", password)),
        "digit":     bool(re.search(r"\d", password)),
        "special":   bool(re.search(r'[!@#$%^&*()\-_=+\[\]{};:\'",.<>/?\\|`~]', password)),
        "no_common": password.lower() not in [
            "password","123456","qwerty","letmein","admin",
            "welcome","monkey","dragon","master","sunshine",
        ],
    }

    score = sum([
        checks["length_8"],
        checks["length_12"],
        checks["uppercase"],
        checks["lowercase"],
        checks["digit"],
        checks["special"],
        checks["no_common"],
    ])
    if not checks["no_common"]:
        score = max(0, score - 2)

    tips = []
    if not checks["length_8"]:   tips.append("Use at least 8 characters")
    if not checks["length_12"]:  tips.append("Use 12+ characters for stronger protection")
    if not checks["uppercase"]:  tips.append("Add uppercase letters (A–Z)")
    if not checks["lowercase"]:  tips.append("Add lowercase letters (a–z)")
    if not checks["digit"]:      tips.append("Include numbers (0–9)")
    if not checks["special"]:    tips.append("Add special characters (!@#$%)")
    if not checks["no_common"]:  tips.append("Avoid common passwords like 'password' or 'qwerty'")

    if score <= 2:
        label, crack_time, color = "Very Weak",  "Instantly",       "#ff3860"
    elif score <= 3:
        label, crack_time, color = "Weak",        "Minutes to hours","#ff9f43"
    elif score <= 4:
        label, crack_time, color = "Moderate",    "Days to weeks",   "#ffd32a"
    elif score <= 5:
        label, crack_time, color = "Strong",       "Months to years", "#0be881"
    else:
        label, crack_time, color = "Very Strong",  "Decades or more", "#00d2d3"

    return jsonify(score=score, max_score=7, label=label,
                   crack_time=crack_time, color=color, tips=tips, checks=checks)


@app.route("/dashboard")
def dashboard():
    vulnerabilities = [
        {
            "id": "VULN-001", "name": "SQL Injection",
            "risk": "Critical", "cvss": 9.8,
            "location": "/login endpoint",
            "impact": "Full database compromise, authentication bypass, data exfiltration",
            "fix": "Use parameterized queries / prepared statements",
            "demo": "/sql-injection",
        },
        {
            "id": "VULN-002", "name": "Cross-Site Scripting (XSS)",
            "risk": "High", "cvss": 7.4,
            "location": "/comments endpoint",
            "impact": "Session hijacking, credential theft, malicious redirects",
            "fix": "Escape all user-supplied output; add Content-Security-Policy headers",
            "demo": "/xss-demo",
        },
        {
            "id": "VULN-003", "name": "Weak Password Policy",
            "risk": "Medium", "cvss": 5.3,
            "location": "User registration / admin panel",
            "impact": "Account takeover via brute-force or dictionary attacks",
            "fix": "Enforce 12-char min with complexity rules; add rate-limiting",
            "demo": "/password-analyzer",
        },
        {
            "id": "VULN-004", "name": "Plaintext Password Storage",
            "risk": "Critical", "cvss": 9.1,
            "location": "demo_users database table",
            "impact": "All credentials exposed on any database read",
            "fix": "Hash passwords with bcrypt/argon2; never store plaintext",
            "demo": None,
        },
        {
            "id": "VULN-005", "name": "Missing Security Headers",
            "risk": "Low", "cvss": 3.1,
            "location": "All HTTP responses",
            "impact": "Clickjacking, MIME sniffing, information leakage",
            "fix": "Add X-Frame-Options, X-Content-Type-Options, CSP, HSTS headers",
            "demo": None,
        },
    ]
    return render_template("dashboard.html", vulnerabilities=vulnerabilities)


@app.route("/expo-guide")
def expo_guide():
    return render_template("expo_guide.html")


# ── Startup ──────────────────────────────────────────────────────────────────
# Runs at import time so Vercel serverless picks it up on cold start.

if not _is_vercel:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
init_db()

if __name__ == "__main__":
    print("=" * 50)
    print("CyberShield Lab — starting on http://127.0.0.1:5001")
    print("=" * 50)
    app.run(debug=True, host="127.0.0.1", port=5001)
