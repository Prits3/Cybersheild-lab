# CyberShield Lab

An interactive cybersecurity education platform built for live demonstrations. Shows real attack techniques and their fixes side by side — making complex security concepts accessible to both technical and non-technical audiences.

Built by [Pritika Timsina](https://github.com/Prits3) & [Martin Matysek](https://github.com/Martysunshine)

---

## What It Does

CyberShield Lab runs entirely offline against a local SQLite database with fake data. Each module demonstrates a real-world vulnerability, lets you fire a live payload, then switches to a secure version showing exactly what stops it.

| Module | Vulnerability | CVSS |
|---|---|---|
| SQL Injection Lab | Authentication bypass via string concatenation | 9.8 Critical |
| XSS Demo | Stored cross-site scripting via unsanitized comment field | 7.4 High |
| Password Analyzer | Weak/plaintext password storage | 5.3 Medium |
| Security Report | Penetration-test style findings report | — |
| Expo Guide | Timed 3-minute presenter script | — |

---

## Features

- **Live attack demos** — real payloads that execute against a controlled environment
- **Secure version side by side** — one click away from the fix
- **Before vs After code comparison** — vulnerable vs patched with business benefit explained
- **Penetration-test style report** — CVSS scores, business impact, remediation guidance
- **Business View modal** — plain-language explanations for non-technical stakeholders
- **Expo Mode** — enlarged text for screen/projector presentations
- **Export Report simulation** — mimics a real client deliverable
- **3-minute demo script** — timed presenter guide for live expos

---

## Tech Stack

- **Backend** — Python 3, Flask, SQLite
- **Templating** — Jinja2
- **Frontend** — HTML5, CSS3, JavaScript ES6
- **Security concepts** — OWASP Top 10, CVSS v3.1, bcrypt, parameterized queries, CSP headers

---

## Getting Started

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
git clone https://github.com/Prits3/cybershield-lab.git
cd cybershield-lab
pip install flask
python app.py
```

Then open [http://127.0.0.1:5001](http://127.0.0.1:5001) in your browser.

No internet connection required. No external API calls. No real data.

---

## Project Structure

```
cybershield-lab/
├── app.py                  # Flask routes and database logic
├── templates/
│   ├── base.html           # Shared layout, sidebar, modals
│   ├── index.html          # Homepage with storytelling sections
│   ├── sql_vulnerable.html # SQL injection — unsafe version
│   ├── sql_secure.html     # SQL injection — parameterized fix
│   ├── xss_vulnerable.html # XSS — raw HTML output
│   ├── xss_secure.html     # XSS — HTML escaped
│   ├── password_analyzer.html
│   ├── dashboard.html      # Security report
│   └── expo_guide.html     # Presenter script
└── static/
    ├── css/style.css
    └── js/script.js
```

---

## Ethical Use

All attack demonstrations target a local SQLite database with fake data. No real systems, credentials, or personally identifiable information are involved at any point.

> Do not reproduce these techniques against any real system without explicit written authorisation from the system owner. Unauthorised testing is illegal in most jurisdictions.

---

## Concepts Covered

OWASP Top 10 · SQL Injection · Cross-Site Scripting (XSS) · CVSS v3.1 Scoring · Parameterized Queries · HTML Escaping · bcrypt Password Hashing · HTTP Security Headers · Penetration Test Reporting · Risk Communication
