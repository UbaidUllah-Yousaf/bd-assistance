const DEFAULT_API_BASE = 'http://localhost:8000';

document.addEventListener('DOMContentLoaded', async () => {
  const { apiBase } = await chrome.storage.sync.get({ apiBase: DEFAULT_API_BASE });
  document.getElementById('apiBase').value = apiBase;

  document.getElementById('save').addEventListener('click', async () => {
    const apiBase = document.getElementById('apiBase').value.trim().replace(/\/$/, '');
    await chrome.storage.sync.set({ apiBase: apiBase || DEFAULT_API_BASE });
    const saved = document.getElementById('saved');
    saved.style.display = 'block';
    setTimeout(() => { saved.style.display = 'none'; }, 2000);
  });
});
