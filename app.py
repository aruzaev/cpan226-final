from flask import Flask, render_template, request, redirect, url_for, session
from flask_socketio import SocketIO, emit
from database import initialize_database, save_message, get_messages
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
    if request.method == "POST":
        username = request.form.get("username", "").strip()

        if not username or len(username) > 30:
            return render_template(
                "login.html",
                error="Please enter a username between 1 and 30 characters."
            )

        session["username"] = username
        return redirect(url_for("chat"))

    if session.get("username"):
        return redirect(url_for("chat"))

    return render_template("login.html")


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

    if not username:
        return

    if not isinstance(data, dict):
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
        debug=False,
        allow_unsafe_werkzeug=True
    )