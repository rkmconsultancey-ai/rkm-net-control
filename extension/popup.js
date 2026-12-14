const API_BASE = 'http://localhost:8090';

async function loadTelemetry() {
  const statusEl = document.getElementById('connStatus');
  const listEl = document.getElementById('serviceList');
  try {
    const res = await fetch(API_BASE + '/api/network/summary');
    const data = await res.json();
    statusEl.textContent = 'ONLINE (' + data.hostname + ')';
    statusEl.className = 'badge ok';

    listEl.innerHTML = '';
    data.service_checks.forEach((s) => {
      const row = document.createElement('div');
      row.className = 'row';
      const badgeCls = s.online ? 'ok' : 'err';
      const badgeTxt = s.online ? ('HTTP ' + s.status_code) : 'OFFLINE';
      row.innerHTML =
        '<div class="name">' + s.name + '<span class="sub">' + s.scope + ' &bull; ' + s.latency_ms + ' ms</span></div>' +
        '<span class="badge ' + badgeCls + '">' + badgeTxt + '</span>';
      listEl.appendChild(row);
    });
  } catch (e) {
    statusEl.textContent = 'BACKEND OFFLINE';
    statusEl.className = 'badge err';
    listEl.innerHTML = '<div class="empty">Start rkm-net-control on port 8090 to view container telemetry.</div>';
  }
}

function loadLogs() {
  chrome.runtime.sendMessage({ type: 'GET_LOGS' }, (resp) => {
    const logEl = document.getElementById('logList');
    const logs = (resp && resp.logs) || [];
    logEl.innerHTML = '';
    if (!logs.length) {
      logEl.innerHTML = '<div class="empty">No browser requests captured yet. Browse or refresh a tab.</div>';
      return;
    }
    logs.forEach((item) => {
      const row = document.createElement('div');
      row.className = 'log-row';
      const scCls = item.statusCode >= 400 ? 'err' : 'ok';
      row.innerHTML =
        '<div class="log-top">' +
        '<span class="tag">' + item.scope + '</span> ' +
        '<strong>' + item.method + '</strong> ' +
        '<span class="' + scCls + '">' + item.statusCode + '</span> ' +
        '<span class="time">' + item.time + '</span>' +
        '</div>' +
        '<div class="log-url" title="' + item.url + '">' + item.url + '</div>';
      logEl.appendChild(row);
    });
  });
}

document.getElementById('btnRefresh').addEventListener('click', () => {
  loadTelemetry();
  loadLogs();
});

document.getElementById('btnOpenDash').addEventListener('click', () => {
  chrome.tabs.create({ url: API_BASE + '/' });
});

document.getElementById('btnClearLogs').addEventListener('click', () => {
  chrome.runtime.sendMessage({ type: 'CLEAR_LOGS' }, loadLogs);
});

loadTelemetry();
loadLogs();
