
from flask import Flask, render_template, request, redirect, url_for, session
from flask_socketio import SocketIO
from werkzeug.security import generate_password_hash, check_password_hash
from database import (
    initialize_database,
    save_message,
    get_messages,
    register_user,
    get_user
)
from datetime import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-project-secret-key"

socketio = SocketIO(app, cors_allowed_origins=[])

@app.template_filter("datetime_format")
def datetime_format(value):
    dt = datetime.fromisoformat(value)
    return dt.astimezone().strftime("%b %d, %I:%M %p")


initialize_database()


@app.route("/", methods=["GET", "POST"])
def login():
    if session.get("username"):
        return redirect(url_for("chat"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = get_user(username)

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["username"] = username
            return redirect(url_for("chat"))

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("username"):
        return redirect(url_for("chat"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or len(username) > 30:
            return render_template(
                "register.html",
                error="Username must be between 1 and 30 characters."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                error="Password must be at least 8 characters."
            )

        if password != confirm_password:
            return render_template(
                "register.html",
                error="Passwords do not match."
            )

        password_hash = generate_password_hash(password)

        if not register_user(username, password_hash):
            return render_template(
                "register.html",
                error="Username already exists."
            )

        return redirect(url_for("login", registered="1"))

    return render_template("register.html")


@app.route("/chat")
def chat():
    username = session.get("username")

    if not username:
        return redirect(url_for("login"))

    messages = get_messages()

    return render_template(
        "chat.html",
        username=username,
        messages=messages
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@socketio.on("connect")
def handle_connect():
    if not session.get("username"):
        return False


@socketio.on("send_message")
def handle_message(data):
    username = session.get("username")

    if not username or not isinstance(data, dict):
        return

    message = data.get("message", "")

    if not isinstance(message, str):
        return

    message = message.strip()

    if not message or len(message) > 1000:
        return

    save_message(username, message)

    socketio.emit(
        "new_message",
        {
            "username": username,
            "message": message
        }
    )


if __name__ == "__main__":
    print("Starting server...")
    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True
    )