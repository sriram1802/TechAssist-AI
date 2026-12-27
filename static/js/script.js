(() => {
  const payloadNode = document.getElementById("dashboard-chart-data");
  if (!payloadNode) return;

  const emptyMessage = document.getElementById("charts-empty");
  const chartGrid = document.getElementById("severity-charts");
  const trendCanvas = document.getElementById("incident-trend-chart");
  const trendEmpty = document.getElementById("trend-empty");
  const trendCard = document.getElementById("trend-card");

  let payload;
  try {
    payload = JSON.parse(payloadNode.textContent);
  } catch {
    emptyMessage.textContent = "Chart data could not be read. Upload a log file to try again.";
    emptyMessage.hidden = false;
    chartGrid.hidden = true;
    trendCard.hidden = true;
    return;
  }

  const entries = Array.isArray(payload.entries) ? payload.entries : [];
  const labels = ["Information", "Warning", "Error", "Critical"];
  const values = labels.map((label) => Number(payload.stats?.[label] || 0));
  const palette = ["#38bdf8", "#f59e0b", "#ef4444", "#a855f7"];
  const chartText = "#cbd5e1";
  const gridColor = "rgba(148, 163, 184, 0.15)";

  if (!window.Chart) {
    emptyMessage.textContent = "Charts could not load. Check your connection and refresh the page.";
    emptyMessage.hidden = false;
    chartGrid.hidden = true;
    trendCard.hidden = true;
    return;
  }

  if (!entries.length) {
    emptyMessage.textContent = "Upload a log file with readable entries to see severity charts.";
    emptyMessage.hidden = false;
    chartGrid.hidden = true;
    trendCard.hidden = true;
    return;
  }

  Chart.defaults.color = chartText;
  Chart.defaults.font.family = '"Segoe UI", Arial, sans-serif';

  new Chart(document.getElementById("severity-bar-chart"), {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: "Log entries",
        data: values,
        backgroundColor: palette.map((color) => `${color}cc`),
        borderColor: palette,
        borderWidth: 1,
        borderRadius: 7,
        maxBarThickness: 64
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: chartText } },
        y: { beginAtZero: true, ticks: { precision: 0, color: chartText }, grid: { color: gridColor } }
      }
    }
  });

  new Chart(document.getElementById("severity-doughnut-chart"), {
    type: "doughnut",
    data: {
      labels,
      datasets: [{ data: values, backgroundColor: palette, borderColor: "#151f32", borderWidth: 3, hoverOffset: 7 }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "64%",
      plugins: {
        legend: { position: "bottom", labels: { color: chartText, padding: 16, usePointStyle: true } }
      }
    }
  });

  const timestampPattern = /\b\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(?::\d{2}(?:[.,]\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?\b/;
  const timestamped = entries.flatMap((entry) => {
    const match = String(entry.log || "").match(timestampPattern);
    if (!match) return [];
    const normalized = match[0].replace(" ", "T").replace(",", ".");
    const date = new Date(normalized);
    return Number.isNaN(date.getTime()) ? [] : [{ entry, date }];
  });
  const distinctTimes = new Set(timestamped.map(({ date }) => date.getTime()));

  if (distinctTimes.size < 2) {
    trendCanvas.hidden = true;
    trendEmpty.textContent = "Incident trend needs at least two distinct, readable timestamps in the uploaded logs.";
    trendEmpty.hidden = false;
    return;
  }

  let earliest = Infinity;
  let latest = -Infinity;
  for (const { date } of timestamped) {
    earliest = Math.min(earliest, date.getTime());
    latest = Math.max(latest, date.getTime());
  }
  const range = latest - earliest;
  const bucketSize = range < 2 * 60 * 60 * 1000
    ? 60 * 1000
    : range < 48 * 60 * 60 * 1000
      ? 60 * 60 * 1000
      : range < 60 * 24 * 60 * 60 * 1000
        ? 24 * 60 * 60 * 1000
        : 7 * 24 * 60 * 60 * 1000;
  const buckets = new Map();
  for (const { entry, date } of timestamped) {
    const bucket = Math.floor(date.getTime() / bucketSize) * bucketSize;
    if (!buckets.has(bucket)) buckets.set(bucket, { error: 0, critical: 0 });
    if (entry.level === "Error") buckets.get(bucket).error += 1;
    if (entry.level === "Critical") buckets.get(bucket).critical += 1;
  }
  const bucketKeys = [...buckets.keys()].sort((a, b) => a - b);
  const format = new Intl.DateTimeFormat(undefined, bucketSize < 24 * 60 * 60 * 1000
    ? { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }
    : { year: "numeric", month: "short", day: "numeric" });

  new Chart(trendCanvas, {
    type: "line",
    data: {
      labels: bucketKeys.map((key) => format.format(new Date(key))),
      datasets: [
        { label: "Error", data: bucketKeys.map((key) => buckets.get(key).error), borderColor: "#ef4444", backgroundColor: "rgba(239, 68, 68, 0.14)", pointBackgroundColor: "#ef4444", tension: 0.3, fill: false },
        { label: "Critical", data: bucketKeys.map((key) => buckets.get(key).critical), borderColor: "#a855f7", backgroundColor: "rgba(168, 85, 247, 0.14)", pointBackgroundColor: "#a855f7", tension: 0.3, fill: false }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: { legend: { position: "bottom", labels: { color: chartText, usePointStyle: true, padding: 16 } } },
      scales: {
        x: { grid: { color: gridColor }, ticks: { color: chartText, maxRotation: 0, autoSkip: true } },
        y: { beginAtZero: true, ticks: { precision: 0, color: chartText }, grid: { color: gridColor } }
      }
    }
  });
})();
