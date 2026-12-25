const RELAY_URL = "http://localhost:8765/api/links";

const GAME_LINK_HOSTS = [
  "link.clashofclans.com",
  "link.clashroyale.com",
  "link.brawlstars.com",
  "link.haydaygame.com",
  "link.squadbusters.com"
];

function isGameLink(url) {
  try {
    const u = new URL(url);
    return GAME_LINK_HOSTS.includes(u.hostname.toLowerCase());
  } catch {
    return false;
  }
}

async function sendToRelay(url, title = "") {
  const res = await fetch(RELAY_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, title })
  });
  if (!res.ok) throw new Error("Relay returned " + res.status);
  return res.json();
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "send-to-play-games",
    title: "Send link to Play Games",
    contexts: ["link", "page"]
  });
  chrome.storage.local.get({ autoIntercept: true }, (data) => {
    chrome.storage.local.set({ autoIntercept: data.autoIntercept });
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId !== "send-to-play-games") return;
  const targetUrl = info.linkUrl || info.pageUrl || tab?.url;
  if (!targetUrl) return;
  try {
    await sendToRelay(targetUrl, tab?.title || "");
  } catch (err) {
    console.error("Failed to send link to relay:", err);
  }
});

// Automatically forward supported game deep-link pages when opened in Brave
const recentlySent = new Map();
chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (changeInfo.status !== "loading" && !changeInfo.url) return;
  const url = changeInfo.url || tab.url;
  if (!url || !isGameLink(url)) return;

  const { autoIntercept } = await chrome.storage.local.get({ autoIntercept: true });
  if (!autoIntercept) return;

  const now = Date.now();
  const prev = recentlySent.get(url) || 0;
  if (now - prev < 4000) return;
  recentlySent.set(url, now);

  try {
    await sendToRelay(url, tab.title || "");
  } catch (err) {
    console.error("Auto-intercept failed:", err);
  }
});
