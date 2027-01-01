from flask import Flask, request, session, redirect, render_template_string
from datetime import timedelta
from collections import defaultdict
import logging

app = Flask(__name__)

app.secret_key = "change-this-demo-secret-key"

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SECURE"] = False
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

logging.basicConfig(
    filename="access.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

USERNAME = "demo"
PASSWORD = "Demo@12345"

failed_attempts = defaultdict(int)

HTML = """
<html>
<head>
<title>Web Log Analysis</title>
<style>
body {
    font-family: Arial;
    background: #eaf0f8;
    text-align: center;
    padding: 60px;
}
.box {
    background: white;
    padding: 30px;
    width: 350px;
    margin: auto;
    border-radius: 12px;
}
input, button {
    padding: 12px;
    margin: 10px;
    width: 85%;
}
button {
    background: blue;
    color: white;
    border: none;
}
</style>
</head>
<body>
<div class="box">
<h2>Web Log Analysis System</h2>
<h3>Login Portal</h3>

<form method="POST">
<input name="username" placeholder="Username" required>
<input name="password" type="password" placeholder="Password" required>
<button type="submit">Login</button>
</form>

<p style="color:red">{{message}}</p>
</div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def login():

    message = ""

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")
        ip = request.remote_addr

        if username == USERNAME and password == PASSWORD:

            session.clear()
            session.permanent = True
            session["user"] = username

            failed_attempts[ip] = 0

            logging.info(
                f"SUCCESSFUL LOGIN | IP={ip} | USER={username}"
            )

            return redirect("/dashboard")

        else:

            failed_attempts[ip] += 1

            logging.warning(
                f"FAILED LOGIN | IP={ip} | "
                f"USER={username} | COUNT={failed_attempts[ip]}"
            )

            if failed_attempts[ip] >= 5:

                logging.warning(
                    f"SECURITY ALERT | Repeated failed logins | IP={ip}"
                )

            message = "Invalid username or password"

    return render_template_string(HTML, message=message)


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    return """
    <h1>Login Successful!</h1>
    <h2>Welcome to Web Log Analysis Project</h2>
    <a href="/logs">View Server Logs</a><br><br>
    <a href="/logout">Logout</a>
    """


@app.route("/logs")
def logs():

    if "user" not in session:
        return redirect("/")

    try:
        with open("access.log", "r") as file:
            content = file.read()
    except FileNotFoundError:
        content = "No logs available."

    return "<h2>Server Access Logs</h2><pre>" + content + "</pre>"


@app.route("/logout")
def logout():

    session.clear()

    logging.info(
        f"LOGOUT | IP={request.remote_addr}"
    )

    return redirect("/")


@app.after_request
def access_log(response):

    logging.info(
        f"ACCESS | IP={request.remote_addr} | "
        f"METHOD={request.method} | "
        f"PATH={request.path} | "
        f"STATUS={response.status_code}"
    )

    return response


if __name__ == "__main__":

    print("Web Log Analysis Started")
    print("Website: http://127.0.0.1:5000")
    print("Username: demo")

    app.run(host="127.0.0.1", port=5000, debug=False)