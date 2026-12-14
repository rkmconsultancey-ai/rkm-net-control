const API_BASE = 'http://localhost:8090';
let currentFilter = 'ALL';
let cachedLogs = [];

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
      const badgeTxt = s.online ? String(s.status_code) : 'OFFLINE';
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

function updateFilterBadges() {
  const counts = { ALL: cachedLogs.length, LOCAL: 0, PRIVATE: 0, PUBLIC: 0 };
  cachedLogs.forEach((item) => {
    if (counts[item.scope] !== undefined) counts[item.scope]++;
  });
  document.querySelectorAll('.pill').forEach((btn) => {
    const sc = btn.dataset.scope;
    btn.textContent = sc + ' (' + (counts[sc] || 0) + ')';
    btn.classList.toggle('active', sc === currentFilter);
  });
}

function renderLogs() {
  const logEl = document.getElementById('logList');
  updateFilterBadges();

  const filtered = currentFilter === 'ALL'
    ? cachedLogs
    : cachedLogs.filter((item) => item.scope === currentFilter);

  logEl.innerHTML = '';
  if (!filtered.length) {
    logEl.innerHTML = '<div class="empty">No ' + (currentFilter === 'ALL' ? '' : currentFilter + ' ') + 'requests captured yet.</div>';
    return;
  }

  filtered.forEach((item) => {
    const row = document.createElement('div');
    row.className = 'log-row';
    const scCls = item.statusCode >= 400 ? 'err' : 'ok';
    row.innerHTML =
      '<div class="log-top">' +
      '<span class="tag tag-' + item.scope.toLowerCase() + '">' + item.scope + '</span> ' +
      '<strong>' + item.method + '</strong> ' +
      '<span class="' + scCls + '">' + item.statusCode + '</span> ' +
      '<span class="time">' + item.time + '</span>' +
      '</div>' +
      '<div class="log-url" title="' + item.url + '">' + item.url + '</div>';
    logEl.appendChild(row);
  });
}

function loadLogs() {
  chrome.runtime.sendMessage({ type: 'GET_LOGS' }, (resp) => {
    cachedLogs = (resp && resp.logs) || [];
    renderLogs();
  });
}

document.querySelectorAll('.pill').forEach((btn) => {
  btn.addEventListener('click', () => {
    currentFilter = btn.dataset.scope;
    renderLogs();
  });
});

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
