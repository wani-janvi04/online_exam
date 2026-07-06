from flask import Flask, request, redirect, session, render_template_string
import random

app = Flask(__name__)
app.secret_key = "secret123"

questions = [
    ["What is Python?", "Language", "Snake", "Car", "Food", "Language"],
    ["2 + 2 = ?", "3", "4", "5", "6", "4"],
    ["Capital of India?", "Mumbai", "Delhi", "Pune", "Goa", "Delhi"],
    ["HTML stands for?", "Hyper Text Markup Language", "High Tool", "Home Tool", "None", "Hyper Text Markup Language"],
    ["5 * 3 = ?", "10", "15", "20", "25", "15"]
]

attempt_count = 0
students_data = []

# ---------- STYLE (FIXED UI) ----------
style = """
<style>
body {
    font-family: Arial;
    background: linear-gradient(to right, #4facfe, #00f2fe);
    margin: 0;
}

/* FIXED CARD */
.card {
    background: white;
    padding: 25px;
    margin: 40px auto;
    max-width: 900px;   /* 👈 FIX */
    width: 90%;
    border-radius: 10px;
    box-shadow: 0px 0px 15px gray;
}

/* INPUT */
input {
    width: 100%;
    padding: 10px;
    margin: 8px 0;
    border-radius: 5px;
    border: 1px solid #ccc;
}

/* BUTTON */
button {
    width: 100%;
    padding: 10px;
    background: #4facfe;
    border: none;
    color: white;
    font-size: 16px;
    border-radius: 5px;
    cursor: pointer;
}
button:hover {
    background: #007bff;
}

/* TABLE FIX */
.table-box {
    overflow-x: auto;   /* 👈 IMPORTANT FIX */
}

table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
    min-width: 600px;   /* 👈 prevent squeeze */
}

th, td {
    padding: 10px;
    border: 1px solid #ccc;
    text-align: center;
}

th {
    background: #4facfe;
    color: white;
}

/* TIMER */
.timer {
    color: red;
    font-weight: bold;
    text-align: center;
}
</style>
"""

# ---------- LOGIN ----------
login_page = style + """
<div class="card">
<h2>Student Login</h2>
<form method="post">
<input type="text" name="username" placeholder="Enter Name" required>
<input type="text" name="student_id" placeholder="Enter ID" required>
<button type="submit">Login</button>
</form>
</div>
"""

# ---------- DASHBOARD ----------
dashboard_page = style + """
<div class="card">
<h2>Student Form</h2>
<form method="post">
<input type="text" name="fullname" placeholder="Full Name" required>
<input type="email" name="email" placeholder="Email" required>
<input type="text" name="mobile" placeholder="Mobile" required>
<input type="text" name="course" placeholder="Course" required>
<button type="submit">Start Exam</button>
</form>
</div>
"""

# ---------- EXAM ----------
exam_page = style + """
<div class="card">
<h2>Online Exam</h2>

<p class="timer">Time Left: <span id="timer">60</span> sec</p>

<form method="post" id="examForm">
{% for q in questions %}
<p><b>{{loop.index}}. {{q[0]}}</b></p>

<label><input type="radio" name="q{{loop.index0}}" value="{{q[1]}}"> {{q[1]}}</label><br>
<label><input type="radio" name="q{{loop.index0}}" value="{{q[2]}}"> {{q[2]}}</label><br>
<label><input type="radio" name="q{{loop.index0}}" value="{{q[3]}}"> {{q[3]}}</label><br>
<label><input type="radio" name="q{{loop.index0}}" value="{{q[4]}}"> {{q[4]}}</label><br><br>
{% endfor %}

<button type="submit">Submit Exam</button>
</form>
</div>

<script>
let timeLeft = 60;
let timer = setInterval(function(){
    document.getElementById("timer").innerText = timeLeft;
    timeLeft--;

    if(timeLeft < 0){
        clearInterval(timer);
        document.getElementById("examForm").submit();
    }
}, 1000);
</script>
"""

# ---------- RESULT (FIXED TABLE) ----------
result_page = style + """
<div class="card">
<h2>Your Score: {{score}} / {{total}}</h2>
<h3>Total Students: {{attempts}}</h3>

<div class="table-box">
<table>
<tr>
<th>Name</th>
<th>ID</th>
<th>Email</th>
<th>Mobile</th>
<th>Course</th>
<th>Score</th>
</tr>

{% for s in students %}
<tr>
<td>{{s.name}}</td>
<td>{{s.id}}</td>
<td>{{s.email}}</td>
<td>{{s.mobile}}</td>
<td>{{s.course}}</td>
<td>{{s.score}}</td>
</tr>
{% endfor %}
</table>
</div>

<br>
<a href="/logout"><button>Logout</button></a>
</div>
"""

# ---------- ROUTES ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["user"] = request.form["username"]
        session["id"] = request.form["student_id"]
        return redirect("/dashboard")
    return render_template_string(login_page)

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if request.method == "POST":
        session["fullname"] = request.form["fullname"]
        session["email"] = request.form["email"]
        session["mobile"] = request.form["mobile"]
        session["course"] = request.form["course"]
        return redirect("/exam")
    return render_template_string(dashboard_page)

@app.route("/exam", methods=["GET", "POST"])
def exam():
    global attempt_count

    if request.method == "POST":
        score = 0
        for i, q in enumerate(session["questions"]):
            if request.form.get(f"q{i}") == q[5]:
                score += 1

        attempt_count += 1

        students_data.append({
            "name": session["fullname"],
            "id": session["id"],
            "email": session["email"],
            "mobile": session["mobile"],
            "course": session["course"],
            "score": score
        })

        return render_template_string(result_page,
                                      score=score,
                                      total=len(session["questions"]),
                                      attempts=attempt_count,
                                      students=students_data)

    session["questions"] = random.sample(questions, len(questions))
    return render_template_string(exam_page, questions=session["questions"])

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
        