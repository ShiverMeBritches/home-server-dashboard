// static/charts.js: live line charts for the dashboard
//
// Uses Chart.js (loaded from a CDN in index.html). History is kept in the
// browser only: the last MAX_POINTS readings. Reloading the page starts over.

const MAX_POINTS = 60; // 60 readings x 5 s = the last 5 minutes

// Colors: blue and orange, checked for colorblind-safe contrast on the dark cards
const BLUE = "#338ced";
const ORANGE = "#e76624";
const GRID = "#2a2e37";
const TICK = "#9c9c9c";

// Turn bytes per second into "1.2 MB/s" for the axis and tooltips
function formatRate(bytesPerSec) {
  const units = ["B/s", "KB/s", "MB/s", "GB/s"];
  let value = bytesPerSec;
  let i = 0;
  while (value >= 1024 && i < units.length - 1) {
    value = value / 1024;
    i++;
  }
  return value.toFixed(i === 0 ? 0 : 1) + " " + units[i];
}

// Settings shared by both charts
function baseOptions(formatValue, yMax) {
  return {
    animation: false, // no wobble every 5 seconds
    maintainAspectRatio: false, // fill the box CSS gives it
    interaction: { mode: "index", intersect: false }, // hover anywhere = all series at that time
    elements: {
      line: { borderWidth: 2, tension: 0.25 },
      point: { radius: 0, hoverRadius: 4 },
    },
    scales: {
      x: {
        ticks: { color: TICK, maxTicksLimit: 6, maxRotation: 0 },
        grid: { display: false },
      },
      y: {
        beginAtZero: true,
        max: yMax,
        ticks: { color: TICK, maxTicksLimit: 5, callback: formatValue },
        grid: { color: GRID },
        border: { display: false },
      },
    },
    plugins: {
      legend: {
        labels: { color: TICK, boxWidth: 12, boxHeight: 2 },
      },
      tooltip: {
        callbacks: {
          label: (ctx) => ctx.dataset.label + ": " + formatValue(ctx.parsed.y),
        },
      },
    },
  };
}

function makeLine(label, color) {
  return { label: label, data: [], borderColor: color, backgroundColor: color };
}

// CPU and memory: both percents, so they can share one 0-100 axis
const usageChart = new Chart(document.getElementById("usage_chart"), {
  type: "line",
  data: { labels: [], datasets: [makeLine("CPU", BLUE), makeLine("Memory", ORANGE)] },
  options: baseOptions((v) => v + "%", 100),
});

// Network: download and upload, both in bytes per second
const networkChart = new Chart(document.getElementById("network_chart"), {
  type: "line",
  data: { labels: [], datasets: [makeLine("Down", BLUE), makeLine("Up", ORANGE)] },
  options: baseOptions(formatRate, undefined),
});

// Add one reading to a chart, dropping the oldest once it's full
function pushPoint(chart, label, values) {
  chart.data.labels.push(label);
  values.forEach((v, i) => chart.data.datasets[i].data.push(v));

  if (chart.data.labels.length > MAX_POINTS) {
    chart.data.labels.shift(); // shift() removes the first (oldest) item
    chart.data.datasets.forEach((ds) => ds.data.shift());
  }
  chart.update();
}

// Called from refresh() in app.js with the /api/system data
function addChartPoint(system_data) {
  const time = new Date().toLocaleTimeString([], { hour: "numeric", minute: "2-digit", second: "2-digit" });

  pushPoint(usageChart, time, [system_data.cpu.percent, system_data.memory.percent]);
  // null on the very first reading; Chart.js just leaves a gap
  pushPoint(networkChart, time, [system_data.network.recv_bps, system_data.network.sent_bps]);
}
