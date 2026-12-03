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


## Virtual Environment Setup

LinkUp is deployed across two Windows 11 virtual machines in Oracle VirtualBox. VM2 hosts the Flask server and VM1 connects to it as a client over a private host-only network.

| | VM1 (Client) | VM2 (Server) |
|---|---|---|
| Role | Opens LinkUp in a browser | Runs the Flask app |
| Adapter 1 | NAT (internet access) | NAT (internet access) |
| Adapter 2 | Host-only, `192.168.56.10/24` | Host-only, `192.168.56.11/24` |
| Inbound firewall rules | ICMPv4 echo (ping) | ICMPv4 echo (ping), TCP 5000 |

### Requirements

- Windows host with at least 16 GB RAM and 60 GB free disk space
- [Oracle VirtualBox](https://www.virtualbox.org/wiki/Downloads) 7.x
- Windows 11 ISO from [Microsoft](https://www.microsoft.com/software-download/windows11)

### 1. Create VM1

1. In VirtualBox, click **New**, name the VM `VM1`, and select the Windows 11 ISO.
2. Leave **unattended installation** enabled and set a username and password. VirtualBox installs Windows and creates the account automatically.
3. Assign 4096 MB RAM, 2 CPUs and a 50 GB disk. Leave TPM 2.0, EFI and Secure Boot enabled.
4. Before the first boot, open **Settings → Network**:
   - **Adapter 1:** NAT
   - **Adapter 2:** Enable, attached to **Host-only Adapter**
5. Start the VM and let the install finish.
6. After Windows is installed, remove the Windows ISO from **Settings → Storage** so the VM does not boot back into setup.

### 2. Create VM2 by cloning VM1

1. Shut down VM1.
2. Right-click VM1 → **Clone**, name it `VM2`.
3. Set **MAC Address Policy** to **Generate new MAC addresses for all network adapters**.
4. Choose **Linked clone**. It shares VM1's base disk, so it is created almost instantly and uses less space.
5. Start VM2 and give it a unique hostname (PowerShell as Administrator):
   ```powershell
   Rename-Computer -NewName VM2 -Restart
   ```

### 3. Configure the network (both VMs)

Open PowerShell as Administrator on each VM. First confirm the name of the host-only adapter (usually `Ethernet 2`):

```powershell
Get-NetAdapter
```

Then set a static IP. Use `192.168.56.10` on VM1 and `192.168.56.11` on VM2:

```powershell
Set-NetIPInterface -InterfaceAlias "Ethernet 2" -Dhcp Disabled
New-NetIPAddress -InterfaceAlias "Ethernet 2" -IPAddress 192.168.56.10 -PrefixLength 24
Set-NetConnectionProfile -InterfaceAlias "Ethernet 2" -NetworkCategory Private
New-NetFirewallRule -DisplayName "Allow Ping" -Protocol ICMPv4 -IcmpType 8 -Direction Inbound -Action Allow
```

On **VM2 only**, open the port the app listens on:

```powershell
New-NetFirewallRule -DisplayName "Chat App" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow
```

### 4. Verify connectivity

From VM1:
```powershell
ping 192.168.56.11
```

From VM2:
```powershell
ping 192.168.56.10
```

Both should return 4 replies with 0% packet loss.

### 5. Run the server on VM2

1. Install [Python](https://www.python.org/downloads/) and make sure it is added to PATH.
2. Download this repository as a ZIP (or `git clone` it) and open PowerShell in the project folder.
3. Install the dependencies and start the server:
   ```powershell
   py -m pip install -r requirements.txt
   py app.py
   ```

The app binds to `0.0.0.0:5000`, so it accepts connections from other machines on the network, not only from VM2 itself.

### 6. Connect from both VMs

- **VM2:** open `http://localhost:5000`
- **VM1:** open `http://192.168.56.11:5000`

Register an account on each VM, log in, and send messages. They should appear on both screens instantly without refreshing.

### 7. Check stored messages (optional)

In a second PowerShell window on VM2, from the project folder:

```powershell
py -c "import sqlite3; [print(r) for r in sqlite3.connect('chat.db').execute('SELECT * FROM messages')]"
```


