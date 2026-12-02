# Link Up

A Flask chat application where users register, log in, and chat in a shared room.

## Installation

**Requirements:** Python 3.9 or newer and pip.

1. Open a terminal in the project folder. Make sure `login.html`, `register.html`, and `chat.html` are inside a folder named `templates`.

2. Create and activate a virtual environment (optional but recommended):

   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Running the App

```bash
python app.py
```

Open `http://localhost:5000` in a browser. The database file `chat.db` is created automatically on the first run.

To connect from another device on the same network, use the host machine's IP address:

```
http://<HOST-IP>:5000
```

If it doesn't connect, allow incoming traffic on port 5000 in the host's firewall. Client devices also need internet access, since Bootstrap and the Socket.IO client load from CDNs.

## Usage

1. Click **Register** and create an account (username up to 30 characters, password of at least 8 characters).
2. Log in with your username and password.
3. Type a message on the chat page and press **Send**. Other logged-in users see it right away.
4. Click **Logout** when you're done.
