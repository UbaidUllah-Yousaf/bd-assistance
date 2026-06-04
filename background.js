// ── Background Service Worker (BD Assistant only) ─────────────────────────

const DEFAULT_API_BASE = 'http://localhost:8000';

chrome.runtime.onInstalled.addListener(() => {
  console.log('[BD Assistant] Extension installed.');
});

async function getApiBase() {
  const { apiBase } = await chrome.storage.sync.get({ apiBase: DEFAULT_API_BASE });
  return (apiBase || DEFAULT_API_BASE).replace(/\/$/, '');
}

async function assistantChat(payload) {
  const apiBase = await getApiBase();
  const response = await fetch(`${apiBase}/assistant/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || `API error ${response.status}`);
  }

  return response.json();
}

async function analyzeJob(payload) {
  const apiBase = await getApiBase();
  const response = await fetch(`${apiBase}/analyze-job`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || `API error ${response.status}`);
  }

  return response.json();
}

chrome.runtime.onMessage.addListener((request, _sender, sendResponse) => {
  if (request.action === 'analyzeJob') {
    analyzeJob(request.payload)
      .then((data) => sendResponse({ success: true, data }))
      .catch((err) => sendResponse({ success: false, error: String(err.message || err) }));
    return true;
  }
  if (request.action === 'assistantChat') {
    assistantChat(request.payload)
      .then((data) => sendResponse({ success: true, data }))
      .catch((err) => sendResponse({ success: false, error: String(err.message || err) }));
    return true;
  }
  return false;
});
