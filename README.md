# Kalidroid

Real Kali NetHunter Rootless launcher in Termux.

## 1. Termux Install & Run
1. Install Termux from F-Droid/NetHunter Store.
2. Run: `termux-setup-storage`
3. Clone & Install:
```bash
git clone https://github.com && cd kalidroid && bash install-termux.sh
```
4. Open a new Termux session and run: `kalidroid setup`

## 2. Kalidroid & Linux Commands
- `kalidroid`: Open main menu
- `kalidroid shell` / `nh`: Open Kali user terminal
- `kalidroid root`: Open Kali root terminal
- `kalidroid packages`: Search/install APT tools
- `kalidroid update`: Update Kali packages
- `kalidroid kex`: Start GUI desktop
- Linux Basics: `sudo apt update`, `ls -la`, `cd`, `exit`

## 3. Run Localhost Server
- Python: `python3 -m http.server 8080`
- PHP: `php -S 127.0.0.1:8080`
- Open in browser: `http://127.0.0.1:8080`
