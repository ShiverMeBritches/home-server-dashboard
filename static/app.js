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
  document.getElementById("cpu_temp").textContent =
    data.cpu_temp === null ? "n/a" : data.cpu_temp + "°C";

  document.getElementById("net_down").textContent = data.network.recv_per_sec;
  document.getElementById("net_up").textContent = data.network.sent_per_sec;
  const list = document.getElementById("disks");
  list.textContent = ""; // clear the old ones first!

  for (const disk of data.disks) {
    const item = document.createElement("li");
    item.textContent =
      disk.mount +
      " (" +
      disk.used +
      "/" +
      disk.total +
      ") " +
      disk.percent +
      "%"; // e.g. "/mnt/plexmedia: 1.2 TB / 1.8 TB (63.4%)"
    list.appendChild(item);
  }
}

refresh();
setInterval(refresh, 5000);
