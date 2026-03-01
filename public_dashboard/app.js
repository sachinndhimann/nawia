const apiBaseUrlInput = document.getElementById("apiBaseUrl");
const cityInput = document.getElementById("city");
const fromDateInput = document.getElementById("fromDate");
const toDateInput = document.getElementById("toDate");
const loadBtn = document.getElementById("loadBtn");
const cards = document.getElementById("overviewCards");

let zoneChart;
let dailyChart;

function formatDate(date) {
  return date.toISOString().slice(0, 10);
}

function defaultDates() {
  const now = new Date();
  const past = new Date();
  past.setDate(now.getDate() - 30);
  fromDateInput.value = formatDate(past);
  toDateInput.value = formatDate(now);
}

function buildUrl(base, path, params) {
  const url = new URL(path, base);
  Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v));
  return url.toString();
}

function renderOverview(data) {
  const metricMap = [
    ["rescue_count", "Rescues"],
    ["critical_cases_count", "Critical"],
    ["sterilizations_total", "Sterilizations"],
    ["rabies_vaccinations_total", "Vaccinations"],
    ["adoptions_total", "Adoptions"],
    ["deceased_total", "Deceased"],
  ];

  cards.innerHTML = "";
  metricMap.forEach(([key, label]) => {
    const div = document.createElement("div");
    div.className = "card";
    div.innerHTML = `<div class="label">${label}</div><div class="value">${data[key] ?? 0}</div>`;
    cards.appendChild(div);
  });
}

function renderZoneChart(zones) {
  const labels = zones.map((z) => z.zone_name);

  if (zoneChart) zoneChart.destroy();
  zoneChart = new Chart(document.getElementById("zoneChart"), {
    type: "bar",
    data: {
      labels,
      datasets: [
        { label: "Rescues", data: zones.map((z) => z.rescue_count), backgroundColor: "#0d7a5f" },
        {
          label: "Sterilizations",
          data: zones.map((z) => z.sterilizations_total),
          backgroundColor: "#f4a261",
        },
        {
          label: "Vaccinations",
          data: zones.map((z) => z.rabies_vaccinations_total),
          backgroundColor: "#457b9d",
        },
      ],
    },
    options: { responsive: true, plugins: { legend: { position: "bottom" } } },
  });
}

function renderDailyChart(rows) {
  if (dailyChart) dailyChart.destroy();
  dailyChart = new Chart(document.getElementById("dailyChart"), {
    type: "line",
    data: {
      labels: rows.map((r) => r.date),
      datasets: [
        {
          label: "Rescues",
          data: rows.map((r) => r.rescues),
          borderColor: "#0d7a5f",
          backgroundColor: "rgba(13,122,95,0.2)",
          tension: 0.3,
        },
        {
          label: "Sterilizations",
          data: rows.map((r) => r.sterilizations),
          borderColor: "#f4a261",
          backgroundColor: "rgba(244,162,97,0.2)",
          tension: 0.3,
        },
        {
          label: "Vaccinations",
          data: rows.map((r) => r.vaccinations),
          borderColor: "#457b9d",
          backgroundColor: "rgba(69,123,157,0.2)",
          tension: 0.3,
        },
      ],
    },
    options: { responsive: true, plugins: { legend: { position: "bottom" } } },
  });
}

async function loadData() {
  const base = apiBaseUrlInput.value.trim().replace(/\/$/, "");
  const city = cityInput.value.trim();
  const params = {
    from: fromDateInput.value,
    to: toDateInput.value,
  };

  const overviewUrl = buildUrl(base, `/v1/public/cities/${encodeURIComponent(city)}/overview`, params);
  const zonesUrl = buildUrl(base, `/v1/public/cities/${encodeURIComponent(city)}/zones`, params);

  const [overviewRes, zonesRes] = await Promise.all([fetch(overviewUrl), fetch(zonesUrl)]);
  if (!overviewRes.ok || !zonesRes.ok) {
    throw new Error(`Failed API calls: overview=${overviewRes.status}, zones=${zonesRes.status}`);
  }

  const overview = await overviewRes.json();
  const zones = await zonesRes.json();

  renderOverview(overview);
  renderZoneChart(zones);

  if (zones.length > 0) {
    const zoneId = zones[0].zone_id;
    const dailyUrl = buildUrl(base, `/v1/public/zones/${zoneId}/daily`, params);
    const dailyRes = await fetch(dailyUrl);
    if (dailyRes.ok) {
      const daily = await dailyRes.json();
      renderDailyChart(daily);
    }
  }
}

loadBtn.addEventListener("click", async () => {
  try {
    await loadData();
  } catch (err) {
    alert(`Error loading dashboard: ${err.message}`);
  }
});

defaultDates();
loadData().catch((err) => alert(`Error loading initial data: ${err.message}`));
