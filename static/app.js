// static/app.js: Phase 5
//
// TODO
//   function refresh():
//       fetch /api/system, /api/services, /api/weather (all at once)
//       for each response: update its card using textContent (never innerHTML with data)
//       if a fetch fails: mark that card as stale, keep the old values
//       update the "last updated" time
//
//   call refresh() once on load, then every refresh_seconds with setInterval
