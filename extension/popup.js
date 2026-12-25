const BASE_URL = "http://localhost:8765";
const dotEl = document.getElementById("dot");
const statusEl = document.getElementById("status");
const sendTabBtn = document.getElementById("sendTabBtn");
const sendManualBtn = document.getElementById("sendManualBtn");
const manualUrlEl = document.getElementById("manualUrl");
const autoInterceptEl = document.getElementById("autoIntercept");

function setStatus(msg, cls = "") {
  statusEl.textContent = msg;
  statusEl.className = "status " + cls;
}

async function checkHealth() {
  try {
    const res = await fetch(BASE_URL + "/api/health");
    if (!res.ok) throw new Error();
    dotEl.classList.add("online");
    setStatus("Relay server connected", "ok");
  } catch {
    dotEl.classList.remove("online");
    setStatus("Start server.py / start.bat first", "err");
  }
}

async function sendLink(url, title = "") {
  try {
    const res = await fetch(BASE_URL + "/api/links", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, title })
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.error || "Failed to send");
    }
    setStatus("Sent to Play Games!", "ok");
  } catch (e) {
    setStatus(e.message || "Could not reach relay server", "err");
  }
}

sendTabBtn.addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab?.url) {
    setStatus("No active tab URL found", "err");
    return;
  }
  await sendLink(tab.url, tab.title || "");
});

sendManualBtn.addEventListener("click", async () => {
  const url = manualUrlEl.value.trim();
  if (!url) return;
  await sendLink(url);
  manualUrlEl.value = "";
});

chrome.storage.local.get({ autoIntercept: true }, (data) => {
  autoInterceptEl.checked = data.autoIntercept;
});

autoInterceptEl.addEventListener("change", () => {
  chrome.storage.local.set({ autoIntercept: autoInterceptEl.checked });
});

checkHealth();
