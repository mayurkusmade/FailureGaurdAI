import os
import time
import secrets
from flask import Flask, jsonify, request, send_file, render_template_string, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "super_secret_academic_key"

# System State
STATE = {
    "active_users": 0,
    "status": "HEALTHY", # HEALTHY, WARNING, CRASHED
    "crash_limit": 8
}

# Dummy Database
DB_FILE = "secure_db.txt"
if not os.path.exists(DB_FILE):
    with open(DB_FILE, "w") as f:
        f.write("CONFIDENTIAL ACADEMIC RECORDS - NOVUS INSTITUTE - DO NOT LEAK")

# --- HTML TEMPLATES ---

CSS = """
<style>
    :root { --primary: #003366; --accent: #D4AF37; --light: #f4f4f4; --text: #333; }
    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; background-color: var(--light); color: var(--text); }
    .header { background-color: var(--primary); color: white; padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 5px rgba(0,0,0,0.2); }
    .header h1 { margin: 0; font-size: 1.5rem; display: flex; align-items: center; gap: 10px; }
    .logo { font-size: 2rem; }
    .container { max-width: 800px; margin: 2rem auto; padding: 2rem; background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
    .btn { background-color: var(--primary); color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; font-size: 1rem; transition: background 0.2s; }
    .btn:hover { background-color: #002244; }
    .btn-accent { background-color: var(--accent); color: #000; font-weight: bold; }
    .form-group { margin-bottom: 1rem; }
    .form-group label { display: block; margin-bottom: 0.5rem; font-weight: bold; }
    .form-group input { width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
    .academic-record { border-left: 4px solid var(--accent); padding-left: 1rem; margin-top: 1rem; }
    .status-bar { text-align: center; margin-top: 2rem; font-size: 0.9rem; color: #666; }
    .error { color: #dc3545; background: #ffe6e6; padding: 10px; border-radius: 4px; margin-bottom: 1rem; }
    table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
    th, td { text-align: left; padding: 12px; border-bottom: 1px solid #ddd; }
    th { background-color: var(--primary); color: white; }
</style>
"""

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head><title>Login - Novus Institute</title>""" + CSS + """</head>
<body>
    <div class="header">
        <h1><span class="logo">🏛️</span> Novus Institute of Technology</h1>
        <span>Student Portal</span>
    </div>
    <div class="container" style="max-width: 400px; margin-top: 5rem;">
        <h2 style="text-align: center; color: var(--primary);">Student Login</h2>
        <p style="text-align: center; color: #666; margin-bottom: 2rem;">Access your Academic Records</p>
        
        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}
        
        <form method="POST">
            <div class="form-group">
                <label>Student ID</label>
                <input type="text" name="username" placeholder="e.g. resident" required value="student">
            </div>
            <div class="form-group">
                <label>Password</label>
                <input type="password" name="password" placeholder="••••••••" required value="password">
            </div>
            <button type="submit" class="btn" style="width: 100%;">Secure Login 🔒</button>
        </form>
        <div class="status-bar">
            System Status: <span style="color: green;">Online</span> | v2.4.1
        </div>
    </div>
</body>
</html>
"""

DASHBOARD_PAGE = """
<!DOCTYPE html>
<html>
<head><title>Dashboard - Novus Institute</title>""" + CSS + """</head>
<body>
    <div class="header">
        <h1><span class="logo">🏛️</span> Novus Institute of Technology</h1>
        <div>
            <span style="margin-right: 15px;">Welcome, <b>Student</b></span>
            <a href="/logout" class="btn btn-accent" style="font-size: 0.8rem;">Logout</a>
        </div>
    </div>
    <div class="container">
        <h2>🎓 Academic Record: Spring 2025</h2>
        <div class="academic-record">
            <p><b>Student:</b> John Doe (ID: 2025-8842)</p>
            <p><b>Major:</b> Computer Science & Artificial Intelligence</p>
            <p><b>GPA:</b> 3.92 / 4.00</p>
        </div>
        
        <h3>Current Course Schedule</h3>
        <table>
            <tr>
                <th>Course Code</th>
                <th>Course Name</th>
                <th>Instructor</th>
                <th>Grade</th>
            </tr>
            <tr>
                <td>CS-401</td>
                <td>Advanced Machine Learning</td>
                <td>Prof. Alan Turing</td>
                <td>A</td>
            </tr>
            <tr>
                <td>CS-405</td>
                <td>Distributed Systems</td>
                <td>Prof. Grace Hopper</td>
                <td>A-</td>
            </tr>
            <tr>
                <td>SEC-302</td>
                <td>Cybersecurity Fundamentals</td>
                <td>Dr. Ada Lovelace</td>
                <td>A</td>
            </tr>
        </table>
        
        <div style="margin-top: 2rem; padding: 1rem; background: #eef; border-radius: 4px;">
            <h4>📢 Campus Announcements</h4>
            <ul>
                <li>Library maintenance scheduled for this weekend.</li>
                <li>Hackathon registration closes on Friday.</li>
            </ul>
        </div>
    </div>
    <div class="status-bar">
        Confidential - For Educational Use Only
    </div>
</body>
</html>
"""

CRASH_PAGE = """
<!DOCTYPE html>
<html>
<head><title>503 Service Unavailable</title></head>
<body style="background: #f0f0f0; font-family: sans-serif; text-align: center; padding-top: 100px;">
    <h1 style="font-size: 4rem; margin-bottom: 10px;">503</h1>
    <h2>Service Unavailable</h2>
    <p>The server is currently unable to handle the request due to a temporary overload.</p>
    <hr style="width: 50%; margin: 2rem auto;">
    <p style="color: #666;">Novus Institute IT Support</p>
</body>
</html>
"""

# --- ROUTES ---

@app.route('/', methods=['GET', 'POST'])
def login():
    if STATE["status"] == "CRASHED":
        return render_template_string(CRASH_PAGE), 503
        
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # CRASH CHECK BEFORE LOGIN PROCESS
        if STATE["active_users"] >= STATE["crash_limit"]:
            STATE["status"] = "CRASHED"
            return render_template_string(CRASH_PAGE), 503
            
        if username == 'student' and password == 'password':
            session['user'] = username
            STATE["active_users"] += 1
            print(f"[{time.strftime('%X')}] Login Successful. Active Users: {STATE['active_users']}")
            return redirect(url_for('dashboard'))
        else:
            error = "Invalid credentials. Please try again."
            
    return render_template_string(LOGIN_PAGE, error=error)

@app.route('/dashboard')
def dashboard():
    if STATE["status"] == "CRASHED":
        return render_template_string(CRASH_PAGE), 503
    if 'user' not in session:
        return redirect(url_for('login'))
        
    return render_template_string(DASHBOARD_PAGE)

@app.route('/logout')
def logout():
    if 'user' in session:
        session.pop('user', None)
        if STATE["active_users"] > 0:
            STATE["active_users"] -= 1
        print(f"[{time.strftime('%X')}] Logout. Active Users: {STATE['active_users']}")
        
    return redirect(url_for('login'))

# --- API FOR AI MONITOR ---

@app.route('/status')
def status():
    return jsonify(STATE)

@app.route('/reset', methods=['POST'])
def reset():
    STATE["active_users"] = 0
    STATE["status"] = "HEALTHY"
    session.clear()
    return jsonify({"msg": "System Reset"})

# Simulated Load Generators (for the Dashboard Buttons)
@app.route('/login', methods=['POST']) # API Login (Simulated)
def api_login():
    if STATE["status"] == "CRASHED": return jsonify({"error": "Crashed"}), 503
    
    # Check Limit
    if STATE["active_users"] >= STATE["crash_limit"]:
        STATE["status"] = "CRASHED"
        return jsonify({"msg": "CRASHED"}), 500
        
    STATE["active_users"] += 1
    return jsonify({"users": STATE["active_users"]})

@app.route('/logout', methods=['POST']) # API Logout (Simulated)
def api_logout():
    if STATE["active_users"] > 0:
        STATE["active_users"] -= 1
        # Auto-recover logic? Let's keep it manual reset for drama, or auto if < 8
        if STATE["active_users"] < 8 and STATE["status"] == "CRASHED":
             STATE["status"] = "HEALTHY"
    return jsonify({"users": STATE["active_users"]})

@app.route('/backup')
def backup():
    return send_file(DB_FILE, as_attachment=True)

if __name__ == '__main__':
    print(f"🏛️  Novus Institute Portal running on port 5000...")
    print(f"⚠️  CRASH LIMIT: {STATE['crash_limit']} Users")
    app.run(port=5000)
