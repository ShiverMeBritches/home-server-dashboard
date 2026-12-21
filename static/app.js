async function refresh() {
  // system
  const system_response = await fetch("/api/system");
  const system_data = await system_response.json();

  document.getElementById("boot_time").textContent = new Date(
    system_data.boot_time * 1000,
  ).toLocaleString();
  document.getElementById("uptime").textContent = system_data.uptime;
  document.getElementById("cpu_cores").textContent = system_data.cpu.count;
  document.getElementById("cpu").textContent = system_data.cpu.percent + "%";
  document.getElementById("mem_total").textContent = system_data.memory.total;
  document.getElementById("mem_used").textContent = system_data.memory.percent + "%";
  document.getElementById("cpu_temp").textContent =
    system_data.cpu_temp === null ? "n/a" : system_data.cpu_temp + "°C";

  document.getElementById("net_down").textContent = system_data.network.recv_per_sec;
  document.getElementById("net_up").textContent = system_data.network.sent_per_sec;

  // add this reading to the graphs (see charts.js)
  addChartPoint(system_data);

  const list = document.getElementById("disks");
  list.textContent = ""; // clear the old ones first!

  for (const disk of system_data.disks) {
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

  // services
  const services_response = await fetch("/api/services");
  const services_data = await services_response.json();

  const services_list = document.getElementById("services");
  services_list.textContent = ""; // clear the old ones first

  // services_data is already the list, so loop over it directly
  for (const service of services_data) {
    const item = document.createElement("li");
    item.textContent = service.name + " (" + service.response_ms + " ms)";
    // "up" or "down" class -> green or red from style.css
    item.className = service.status ? "up" : "down";
    services_list.appendChild(item);
  }

  // weather
  const weather_response = await fetch("/api/weather");
  const weather_data = await weather_response.json();

  // weather_data is null if Open-Meteo failed and there's no cached copy yet
  if (weather_data !== null) {
    const now = weather_data.current;
    document.getElementById("weather_now").textContent =
      now.temp + "°F, " + now.label + ", wind " + now.wind + " mph";

    const forecast_list = document.getElementById("forecast");
    forecast_list.textContent = ""; // clear the old ones first

    for (const day of weather_data.forecast) {
      const item = document.createElement("li");
      // "2026-12-20" -> "Sun"  (the "T00:00" stops it shifting a day by time zone)
      const day_name = new Date(day.date + "T00:00").toLocaleDateString(undefined, {
        weekday: "short",
      });
      item.textContent = day_name + ": " + day.high + "° / " + day.low + "°, " + day.label;
      forecast_list.appendChild(item);
    }
  }

}

refresh();
setInterval(refresh, 5000);
