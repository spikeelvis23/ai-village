const SERVER = "http://localhost:4700";
async function reportActiveTab() {
  try {
    const win = await chrome.windows.getLastFocused({ populate: true }).catch(() => null);
    if (!win || !win.focused) {
      await fetch(`${SERVER}/focus/sensor`, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ app_id: "chromeos-other-app", host: "", is_browser: false, is_home: false, app_readable: true, tab_read_status: "non-browser", display_name: "another app", is_normal_window: false })
      }).catch(() => {});
      return;
    }
    let targetWin = win;
    if (win.type !== "normal") {
      const normals = await chrome.windows.getAll({ populate: true, windowTypes: ["normal"] });
      targetWin = normals.find((w) => w.focused) || normals[0];
    }
    const tab = targetWin && targetWin.tabs ? targetWin.tabs.find((t) => t.active) : null;
    if (!tab || !tab.url) return;
    const u = new URL(tab.url), host = u.hostname || "";
    const isHome = (host === "127.0.0.1" || host === "localhost" || host === "penguin.linux.test") && u.port === "4700";
    await fetch(`${SERVER}/focus/sensor`, { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ app_id: "google-chrome", host, is_browser: true, is_home: isHome, app_readable: true, tab_read_status: host ? "ok" : "no-host", is_normal_window: win.type === "normal" })
    }).catch(() => {});
  } catch (e) {}
}
chrome.tabs.onActivated.addListener(reportActiveTab);
chrome.tabs.onUpdated.addListener((_, info) => { if (info.url || info.status === "complete") reportActiveTab(); });
chrome.windows.onFocusChanged.addListener(reportActiveTab);
chrome.alarms.create("focus-heartbeat", { periodInMinutes: 0.5 });
chrome.alarms.onAlarm.addListener(reportActiveTab);
setInterval(reportActiveTab, 1000);
