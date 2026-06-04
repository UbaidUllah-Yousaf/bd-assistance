// ── BD Assistant Popup ────────────────────────────────────────────────────

(function () {
  'use strict';

  const statusDot = document.getElementById('status-dot');
  const statusText = document.getElementById('status-text');
  const bdStatus = document.getElementById('bd-status');
  const versionLabel = document.getElementById('version-label');
  const openAssistantBtn = document.getElementById('open-assistant-btn');
  const adminBtn = document.getElementById('admin-btn');
  const streamlitBtn = document.getElementById('streamlit-btn');
  const downloadExtBtn = document.getElementById('download-ext-btn');

  function isUpworkJobUrl(url) {
    if (!url) return false;
    return (
      /\/jobs\/~[0-9a-f]+/i.test(url) ||
      /\/nx\/search\/jobs\/details\/~[0-9a-f]+/i.test(url) ||
      (/\/freelance-jobs\/apply\//i.test(url) && /~[0-9a-f]+/i.test(url))
    );
  }

  function isLinkedInJobUrl(url) {
    if (!url) return false;
    return (
      /linkedin\.com\/jobs\/view\/\d+/i.test(url) ||
      /[?&]currentJobId=\d+/i.test(url) ||
      /[?&]jobId=\d+/i.test(url)
    );
  }

  function isLinkedInJobsPage(url) {
    return url && /linkedin\.com\/jobs/i.test(url);
  }

  function detectPlatform(url) {
    if (!url) return null;
    if (/linkedin\.com/i.test(url)) return 'linkedin';
    if (/upwork\.com/i.test(url)) return 'upwork';
    return null;
  }

  function setStatus(msg, type) {
    statusText.textContent = msg;
    statusDot.className = 'dot';
    if (type) statusDot.classList.add(type);
  }

  openAssistantBtn.addEventListener('click', async () => {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab?.id) return;

    openAssistantBtn.disabled = true;
    openAssistantBtn.textContent = 'Opening…';

    try {
      try {
        const ping = await chrome.tabs.sendMessage(tab.id, { action: 'ping' });
        if (!ping?.ok) throw new Error('no ping');
      } catch (_e) {
        await chrome.scripting.executeScript({
          target: { tabId: tab.id },
          files: ['content/job-page.js', 'content/sidebar.js'],
        });
      }
      const res = await chrome.tabs.sendMessage(tab.id, { action: 'showBDAssistant' });
      if (res?.success) {
        setStatus('Assistant opened', 'active');
        window.close();
        return;
      }
      setStatus('Could not open', 'error');
      bdStatus.textContent = res?.error || 'Open a job detail page first, then try again.';
    } catch (_e) {
      setStatus('Reload page first', 'error');
      bdStatus.textContent = 'Refresh the Upwork/LinkedIn tab, then click Open Assistant again.';
    } finally {
      openAssistantBtn.disabled = false;
      openAssistantBtn.textContent = '✦ Open Assistant on This Page';
    }
  });

  function panelBase() {
    return String(typeof BD_STREAMLIT_URL !== 'undefined' ? BD_STREAMLIT_URL : '')
      .replace(/\/$/, '');
  }

  function apiBase() {
    return String(typeof BD_API_BASE !== 'undefined' ? BD_API_BASE : '')
      .replace(/\/$/, '');
  }

  if (adminBtn) {
    adminBtn.addEventListener('click', (e) => {
      e.preventDefault();
      const base = panelBase();
      if (base) chrome.tabs.create({ url: `${base}/` });
    });
  }

  streamlitBtn.addEventListener('click', () => {
    const base = panelBase();
    if (base) chrome.tabs.create({ url: base });
  });

  downloadExtBtn.addEventListener('click', () => {
    const base = apiBase();
    if (base) chrome.tabs.create({ url: `${base}/extension/download` });
  });

  function isJobDetailReady(url) {
    return isLinkedInJobUrl(url) || isUpworkJobUrl(url);
  }

  async function init() {
    const manifest = chrome.runtime.getManifest();
    if (versionLabel && manifest?.version) {
      versionLabel.textContent = `v${manifest.version}`;
    }

    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const url = tab?.url || '';
    const platform = detectPlatform(url);
    const jobReady = isJobDetailReady(url);

    openAssistantBtn.disabled = !jobReady;
    if (!jobReady) {
      openAssistantBtn.title = 'Open a job detail page first';
    } else {
      openAssistantBtn.title = '';
    }

    if (jobReady) {
      setStatus('Job detail ready', platform || 'active');
      bdStatus.innerHTML =
        '1) Click <strong>Open Assistant</strong> below · 2) Generate a <strong>proposal</strong>, <strong>cover letter</strong>, or other content as needed.';
    } else if (platform === 'linkedin' && isLinkedInJobsPage(url)) {
      setStatus('LinkedIn — open a job posting', 'linkedin');
      bdStatus.innerHTML =
        'You are on LinkedIn Jobs. <strong>Click a job</strong> in the list until the detail view loads, then use <strong>Open Assistant</strong>.';
    } else if (platform === 'upwork') {
      setStatus('Upwork — open a job posting', 'upwork');
      bdStatus.innerHTML =
        'On Upwork, <strong>open a job detail page</strong> (or click a job in search), then use <strong>Open Assistant</strong>.';
    } else if (platform === 'linkedin') {
      setStatus('LinkedIn — go to Jobs', 'linkedin');
      bdStatus.innerHTML =
        'Open <strong>linkedin.com/jobs</strong>, select a posting, then return here and click <strong>Open Assistant</strong>.';
    } else {
      setStatus('Not on a supported job page', null);
      bdStatus.innerHTML =
        'Open a <strong>LinkedIn</strong> or <strong>Upwork</strong> job detail URL, then click <strong>Open Assistant</strong>.';
    }
  }

  init();
})();
