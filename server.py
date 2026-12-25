import json
import os
import socket
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

PORT = int(os.environ.get("PORT", "8765"))
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "links.json")
MAX_LINKS = 50
LOCK = threading.Lock()


def load_links():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_links(links):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(links[:MAX_LINKS], f, indent=2)


def get_lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def guess_label(url):
    host = (urlparse(url).hostname or "").lower()
    if "clashofclans" in host:
        if "OpenLayout" in url or "CopyLayout" in url:
            return "Clash of Clans Base Layout"
        if "OpenArmy" in url or "CopyArmy" in url:
            return "Clash of Clans Army"
        if "AddFriend" in url:
            return "Clash of Clans Friend"
        return "Clash of Clans Link"
    if "clashroyale" in host:
        return "Clash Royale Link"
    if "brawlstars" in host:
        return "Brawl Stars Link"
    return host or "Game Link"


INBOX_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Play Games Link Relay</title>
<style>
  :root {
    --bg: #0f1117;
    --card: #1a1d27;
    --card-hover: #222634;
    --text: #f3f4f6;
    --muted: #9ca3af;
    --accent: #22c55e;
    --accent-hover: #16a34a;
    --border: #2c3142;
    --danger: #ef4444;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    padding: 16px;
    max-width: 720px;
    margin-inline: auto;
  }
  header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--border);
  }
  h1 {
    font-size: 1.2rem;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--accent);
    display: inline-block;
  }
  .dot.offline { background: var(--danger); }
  .controls {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }
  label.toggle {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.85rem;
    color: var(--muted);
    cursor: pointer;
    user-select: none;
  }
  button {
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    border-radius: 8px;
    padding: 7px 12px;
    font-size: 0.85rem;
    cursor: pointer;
  }
  button:hover { background: var(--card-hover); }
  button.primary {
    background: var(--accent);
    border-color: var(--accent);
    color: #07210f;
    font-weight: 600;
  }
  button.primary:hover { background: var(--accent-hover); }
  button.danger:hover { border-color: var(--danger); color: #fca5a5; }
  .add-form {
    display: flex;
    gap: 8px;
    margin-bottom: 16px;
  }
  .add-form input {
    flex: 1;
    padding: 10px 12px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    font-size: 0.9rem;
  }
  .list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .meta {
    min-width: 0;
    flex: 1;
  }
  .title {
    font-weight: 600;
    font-size: 0.95rem;
    margin-bottom: 3px;
  }
  .url {
    font-size: 0.78rem;
    color: var(--muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .time {
    font-size: 0.72rem;
    color: #6b7280;
    margin-top: 3px;
  }
  .actions {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }
  a.open-btn {
    text-decoration: none;
    background: var(--accent);
    color: #07210f;
    font-weight: 700;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 0.85rem;
    white-space: nowrap;
  }
  a.open-btn:hover { background: var(--accent-hover); }
  .empty {
    text-align: center;
    color: var(--muted);
    padding: 40px 16px;
    border: 1px dashed var(--border);
    border-radius: 12px;
    font-size: 0.92rem;
  }
</style>
</head>
<body>
  <header>
    <h1><span class="dot" id="dot"></span> Play Games Link Relay</h1>
    <div class="controls">
      <label class="toggle" title="Automatically open newly arriving links in this tab">
        <input type="checkbox" id="autoOpen"> Auto-open new links
      </label>
      <button class="danger" id="clearBtn">Clear all</button>
    </div>
  </header>

  <form class="add-form" id="addForm">
    <input type="url" id="urlInput" placeholder="Paste a link manually (https://link.clashofclans.com/...)" required>
    <button type="submit" class="primary">Add</button>
  </form>

  <div class="list" id="list"></div>

<script>
  const listEl = document.getElementById('list');
  const dotEl = document.getElementById('dot');
  const autoOpenEl = document.getElementById('autoOpen');
  const clearBtn = document.getElementById('clearBtn');
  const addForm = document.getElementById('addForm');
  const urlInput = document.getElementById('urlInput');

  autoOpenEl.checked = localStorage.getItem('pg_auto_open') === '1';
  autoOpenEl.addEventListener('change', () => {
    localStorage.setItem('pg_auto_open', autoOpenEl.checked ? '1' : '0');
  });

  let seenTopId = localStorage.getItem('pg_last_opened_id') || null;
  let initialized = false;

  function formatTime(ts) {
    const d = new Date(ts * 1000);
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, c => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[c]));
  }

  async function refresh() {
    try {
      const res = await fetch('/api/links', { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const links = await res.json();
      dotEl.classList.remove('offline');

      if (!initialized) {
        initialized = true;
        if (links.length > 0 && !seenTopId) {
          seenTopId = links[0].id;
          localStorage.setItem('pg_last_opened_id', seenTopId);
        }
      } else if (links.length > 0 && links[0].id !== seenTopId) {
        seenTopId = links[0].id;
        localStorage.setItem('pg_last_opened_id', seenTopId);
        if (autoOpenEl.checked) {
          window.location.href = links[0].url;
          return;
        }
      }

      if (links.length === 0) {
        listEl.innerHTML = '<div class="empty">No links yet. Send a link from Brave and it will pop up here instantly!</div>';
        return;
      }

      listEl.innerHTML = links.map(item => `
        <div class="card">
          <div class="meta">
            <div class="title">${escapeHtml(item.title || 'Game Link')}</div>
            <div class="url" title="${escapeHtml(item.url)}">${escapeHtml(item.url)}</div>
            <div class="time">${formatTime(item.created_at)}</div>
          </div>
          <div class="actions">
            <a class="open-btn" href="${escapeHtml(item.url)}">Open</a>
            <button data-del="${escapeHtml(item.id)}" title="Remove">✕</button>
          </div>
        </div>
      `).join('');
    } catch (e) {
      dotEl.classList.add('offline');
    }
  }

  listEl.addEventListener('click', async (e) => {
    const id = e.target.getAttribute('data-del');
    if (!id) return;
    await fetch('/api/links/' + encodeURIComponent(id), { method: 'DELETE' });
    refresh();
  });

  clearBtn.addEventListener('click', async () => {
    await fetch('/api/clear', { method: 'POST' });
    refresh();
  });

  addForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const url = urlInput.value.trim();
    if (!url) return;
    await fetch('/api/links', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url })
    });
    urlInput.value = '';
    refresh();
  });

  refresh();
  setInterval(refresh, 1500);
</script>
</body>
</html>
"""


class RelayHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[relay] {fmt % args}")

    def _send_cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, code, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._send_cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors()
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/" or path == "/index.html":
            body = INBOX_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/health":
            self._send_json(200, {"ok": True})
            return

        if path == "/api/links":
            with LOCK:
                links = load_links()
            self._send_json(200, links)
            return

        self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/clear":
            with LOCK:
                save_links([])
            self._send_json(200, {"ok": True})
            return

        if path == "/api/links":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except Exception:
                self._send_json(400, {"error": "Invalid JSON"})
                return

            url = (payload.get("url") or "").strip()
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                self._send_json(400, {"error": "Only http/https URLs are allowed"})
                return

            title = (payload.get("title") or "").strip() or guess_label(url)
            item = {
                "id": uuid.uuid4().hex[:10],
                "url": url,
                "title": title,
                "created_at": int(time.time()),
            }
            with LOCK:
                links = load_links()
                if links and links[0].get("url") == url:
                    item = links[0]
                    item["created_at"] = int(time.time())
                else:
                    links = [item] + [x for x in links if x.get("url") != url]
                save_links(links)

            print(f"[relay] + {title}: {url}")
            self._send_json(201, item)
            return

        self._send_json(404, {"error": "Not found"})

    def do_DELETE(self):
        path = urlparse(self.path).path
        prefix = "/api/links/"
        if path.startswith(prefix):
            link_id = path[len(prefix):].strip()
            with LOCK:
                links = load_links()
                new_links = [x for x in links if x.get("id") != link_id]
                save_links(new_links)
            self._send_json(200, {"ok": True})
            return
        self._send_json(404, {"error": "Not found"})


def main():
    lan_ip = get_lan_ip()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), RelayHandler)
    print("=" * 52)
    print("  Play Games Link Relay is running!")
    print("=" * 52)
    print(f"  On Windows (Brave):             http://localhost:{PORT}")
    print(f"  Inside Play Games Chrome (try): http://10.0.2.2:{PORT}")
    print(f"  Or via your PC's LAN IP:        http://{lan_ip}:{PORT}")
    print("=" * 52)
    print("  Press Ctrl+C to stop.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
