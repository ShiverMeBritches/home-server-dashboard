async function refresh() {
  const response = await fetch("/api/system");
  const data = await response.json();

  document.getElementById("boot_time").textContent = new Date(
    data.boot_time * 1000,
  ).toLocaleString();
  document.getElementById("uptime").textContent = data.uptime;
  document.getElementById("cpu_cores").textContent = data.cpu.count;
  document.getElementById("cpu").textContent = data.cpu.percent + "%";
  document.getElementById("mem_total").textContent = data.memory.total;
  document.getElementById("mem_used").textContent = data.memory.percent + "%";
  document.getElementById("cpu_temp").textContent = data.cpu_temp;
}

refresh();
setInterval(refresh, 5000);
