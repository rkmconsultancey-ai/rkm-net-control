const MAX_LOGS = 40;
let requestLogs = [];

chrome.webRequest.onCompleted.addListener(
  (details) => {
    if (details.url.startsWith('chrome-extension://')) return;
    let scope = 'PUBLIC';
    try {
      const u = new URL(details.url);
      if (u.hostname === 'localhost' || u.hostname === '127.0.0.1') {
        scope = 'LOCAL';
      } else if (u.hostname.startsWith('100.115.') || u.hostname.startsWith('192.168.') || u.hostname.startsWith('10.')) {
        scope = 'PRIVATE';
      }
    } catch (_) {}

    requestLogs.unshift({
      id: details.requestId,
      method: details.method,
      url: details.url,
      statusCode: details.statusCode,
      type: details.type,
      scope: scope,
      time: new Date(details.timeStamp).toLocaleTimeString()
    });
    if (requestLogs.length > MAX_LOGS) {
      requestLogs = requestLogs.slice(0, MAX_LOGS);
    }
  },
  { urls: ['<all_urls>'] }
);

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.type === 'GET_LOGS') {
    sendResponse({ logs: requestLogs });
  } else if (msg.type === 'CLEAR_LOGS') {
    requestLogs = [];
    sendResponse({ ok: true });
  }
  return true;
});
