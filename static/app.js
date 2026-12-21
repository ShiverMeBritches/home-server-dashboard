// Small helper: make an element with a class and some text in one line.
// make("span", "muted", "hi") is the same as createElement + className + textContent
function make(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

// Weather code (WMO number from Open-Meteo) -> an emoji icon
function weatherIcon(code) {
  if (code === 0) return "☀️";
  if (code <= 2) return "🌤️";
  if (code === 3) return "☁️";
  if (code <= 48) return "🌫️"; // 45, 48 fog
  if (code <= 67) return "🌧️"; // drizzle and rain
  if (code <= 77) return "❄️"; // snow
  if (code <= 82) return "🌦️"; // rain showers
  if (code <= 86) return "🌨️"; // snow showers
  return "⛈️"; // 95+ thunderstorms
}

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
    // Each disk: name ... bold percent, then "used / total", then a usage bar
    const item = make("li", "disk");

    const top = make("div", "disk-top");
    top.appendChild(make("span", "disk-name", disk.mount));
    top.appendChild(make("strong", "", disk.percent + "%"));
    item.appendChild(top);

    item.appendChild(make("div", "muted small", disk.used + " / " + disk.total));

    const bar = make("div", "bar");
    const fill = make("div", disk.percent >= 90 ? "bar-fill full" : "bar-fill");
    fill.style.width = disk.percent + "%"; // the bar is as wide as the percent
    bar.appendChild(fill);
    item.appendChild(bar);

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
    document.getElementById("weather_icon").textContent = weatherIcon(now.weather_code);
    document.getElementById("weather_temp").textContent = Math.round(now.temp) + "°";
    document.getElementById("weather_label").textContent = now.label;
    document.getElementById("weather_wind").textContent = "Wind " + Math.round(now.wind) + " mph";

    const forecast_list = document.getElementById("forecast");
    forecast_list.textContent = ""; // clear the old ones first

    // The coldest low and warmest high of the week, so every day's bar
    // is drawn on the same scale. Math.min(...list) is like Python's min(list)
    const week_low = Math.min(...weather_data.forecast.map((d) => d.low));
    const week_high = Math.max(...weather_data.forecast.map((d) => d.high));
    const week_span = week_high - week_low || 1; // || 1 avoids dividing by zero

    for (const day of weather_data.forecast) {
      // "2026-12-20" -> "Sun"  (the "T00:00" stops it shifting a day by time zone)
      const day_name = new Date(day.date + "T00:00").toLocaleDateString(undefined, {
        weekday: "short",
      });

      // One row: day | icon | low | range bar | high
      const item = make("li", "day");
      item.appendChild(make("span", "day-name", day_name));
      const icon = make("span", "day-icon", weatherIcon(day.weather_code));
      icon.title = day.label; // hover the icon to see "Overcast" etc.
      item.appendChild(icon);
      item.appendChild(make("span", "muted", Math.round(day.low) + "°"));

      // The bar shows where this day's low..high sits within the whole week
      const bar = make("div", "range");
      const fill = make("div", "range-fill");
      fill.style.left = ((day.low - week_low) / week_span) * 100 + "%";
      fill.style.width = ((day.high - day.low) / week_span) * 100 + "%";
      bar.appendChild(fill);
      item.appendChild(bar);

      item.appendChild(make("strong", "", Math.round(day.high) + "°"));
      forecast_list.appendChild(item);
    }
  }

}

refresh();
setInterval(refresh, 5000);

// TODO Phase 7: Media card
//   fetch /api/media in refresh(), like weather
//   show library counts (movies, shows, episodes)
//   list the last few downloads and anything downloading now (with a progress bar, like disks)
//   show what's playing in Plex right now, and the last thing watched
