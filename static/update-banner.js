const UPDATE_DISMISS_KEY = "update-banner-dismissed";

async function loadUpdateBanner() {
  const banner = document.querySelector("#update-banner");
  if (!banner) return;
  let data;
  try {
    const response = await fetch("/api/update", { headers: { Accept: "application/json" } });
    if (!response.ok) return;
    data = await response.json();
  } catch {
    return;
  }
  if (!data || !data.update || !data.version || !data.url) return;
  if (!data.url.startsWith("https://github.com/")) return;
  if (localStorage.getItem(UPDATE_DISMISS_KEY) === data.version) return;
  const version = banner.querySelector("[data-update-version]");
  const link = banner.querySelector("[data-update-link]");
  if (version) version.textContent = data.version;
  if (link) link.href = data.url;
  banner.hidden = false;
  banner.querySelector("[data-update-close]")?.addEventListener("click", () => {
    localStorage.setItem(UPDATE_DISMISS_KEY, data.version);
    banner.hidden = true;
  });
}

loadUpdateBanner();
