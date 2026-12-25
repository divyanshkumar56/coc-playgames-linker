# Play Games Link Relay

Send Clash of Clans (and other Supercell game) links from **Brave** directly to the Chrome browser inside **Google Play Games on PC** — no ADB, no emulator, no external dependencies.

## 1. Start the relay server
Double-click `start.bat` (or run `python server.py` in this folder).

It will print three addresses:
- `http://localhost:8765` (for Brave on Windows)
- `http://10.0.2.2:8765` (try this first inside Play Games' Chrome)
- `http://<your-lan-ip>:8765` (fallback if `10.0.2.2` doesn't connect)

## 2. Open the Link Inbox inside Google Play Games
1. In Clash of Clans, go to **Friends → Add friends → Share link** to open Google Play Games' built-in Chrome.
2. Open a new tab and go to `http://10.0.2.2:8765` (or your LAN IP if that doesn't load — you may need to allow Python through Windows Firewall on your private network).
3. Bookmark or leave that tab open!

> **Tip:** Turn on **Auto-open new links** in the Link Inbox page if you want new links sent from Brave to open straight into CoC automatically.

## 3. Install the Brave extension
1. Open `brave://extensions` in Brave.
2. Turn on **Developer mode** (top right).
3. Click **Load unpacked** and select the `extension` folder inside this project.

## How to use
- **Automatic:** Just click any `link.clashofclans.com` (or Clash Royale / Brawl Stars / Hay Day / Squad Busters) link in Brave — it automatically appears in your Play Games Link Inbox!
- **Right-click:** Right-click any link or page → **Send link to Play Games**.
- **Popup:** Click the extension icon to send the current tab or paste a link manually.
