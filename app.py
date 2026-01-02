from flask import Flask, request, redirect, session, render_template_string
import sqlite3
import os

# ======================
# CONFIG (CHANGE THESE IF YOU WANT)
# ======================
DB_PATH = "data.db"        # must be in same folder
APP_USER = "viewer"
APP_PASS = "changeme"
SECRET_KEY = "change-this"

# ======================
# APP SETUP
# ======================
app = Flask(__name__)
app.secret_key = SECRET_KEY

# ======================
# HTML TEMPLATES
# ======================

LOGIN_HTML = """
<h2>Login</h2>
<form method="post">
  <input name="username" placeholder="Username" required><br><br>
  <input name="password" type="password" placeholder="Password" required><br><br>
  <button type="submit">Login</button>
</form>
"""

MATRIX_HTML = """
<h2>Skills Matrix</h2>

<form method="get">
  Person:
  <select name="person" onchange="this.form.submit()">
    <option value="">All</option>
    {% for p in people %}
      <option value="{{ p }}" {% if p == selected_person %}selected{% endif %}>{{ p }}</option>
    {% endfor %}
  </select>

  &nbsp;&nbsp;

  Department:
  <select name="department" onchange="this.form.submit()">
    <option value="">All</option>
    {% for d in departments %}
      <option value="{{ d }}" {% if d == selected_department %}selected{% endif %}>{{ d }}</option>
    {% endfor %}
  </select>
</form>

<br>

<table border="1" cellpadding="6" cellspacing="0">
<tr>
  <th>Person</th>
  <th>Department</th>
  <th>Skill</th>
  <th>Confidence</th>
</tr>
{% for r in rows %}
<tr>
  <td>{{ r["person_id"] }}</td>
  <td>{{ r["department"] }}</td>
  <td>
    {% if r["color_code"] == "GREEN" %}🟢{% elif r["color_code"] == "YELLOW" %}🟡{% else %}❌{% endif %}
    {{ r["skill_level"] }}
  </td>
  <td>{{ r["confidence_score"] }}</td>
</tr>
{% endfor %}
</table>

<br>
<a href="/logout">Logout</a>
"""

# ======================
# DATABASE HELPER
# ======================

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ======================
# ROUTES
# ======================

@app.route("/", methods=["GET", "POST"])
def login():
    if session.get("logged_in"):
        return redirect("/matrix")

    if request.method == "POST":
        if request.form["username"] == APP_USER and request.form["password"] == APP_PASS:
            session["logged_in"] = True
            return redirect("/matrix")

    return render_template_string(LOGIN_HTML)

@app.route("/matrix")
def matrix():
    if not session.get("logged_in"):
        return redirect("/")

    selected_person = request.args.get("person", "")
    selected_department = request.args.get("department", "")

    db = get_db()

    people = [r["person_id"] for r in db.execute(
        "SELECT DISTINCT person_id FROM skills_matrix ORDER BY person_id"
    )]

    departments = [r["department"] for r in db.execute(
        "SELECT DISTINCT department FROM skills_matrix ORDER BY department"
    )]

    query = """
        SELECT person_id, department, skill_level, confidence_score, color_code
        FROM skills_matrix
        WHERE 1=1
    """
    params = []

    if selected_person:
        query += " AND person_id = ?"
        params.append(selected_person)

    if selected_department:
        query += " AND department = ?"
        params.append(selected_department)

    query += " ORDER BY person_id, department"

    rows = db.execute(query, params).fetchall()

    return render_template_string(
        MATRIX_HTML,
        rows=rows,
        people=people,
        departments=departments,
        selected_person=selected_person,
        selected_department=selected_department
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ======================
# RUN
# ======================

if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        raise SystemExit("ERROR: data.db not found in this folder")
    app.run(host="0.0.0.0", port=8080)
