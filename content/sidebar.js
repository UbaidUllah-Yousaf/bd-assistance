// ── BD Assistant Sidebar (manual activation only — no auto-polling) ────────

(function () {
  'use strict';

  if (window.__BD_ASSISTANT_SIDEBAR__) return;
  window.__BD_ASSISTANT_SIDEBAR__ = true;

  const CSS_URL = chrome.runtime.getURL('sidebar/sidebar.css');
  let shadowRoot = null;
  let panelOpen = false;
  let cachedResult = null;
  let generatingArtifact = null;

  const ARTIFACT_LABELS = {
    proposal: 'proposal',
    cover_letter: 'cover letter',
    questions: 'questions',
    resume_points: 'resume highlights',
  };
  let currentJobKey = '';
  let refreshAttempts = 0;
  let panelMode = 'generate';
  let chatHistory = [];
  let chatJobSnapshot = null;
  let chatLoading = false;

  function renderMarkdown(text) {
    if (window.BdMarkdown?.render) {
      return window.BdMarkdown.render(text);
    }
    return escapeHtml(text);
  }

  function getJobKey() {
    const utils = window.JobPageUtils;
    const platform = utils?.detectPlatform?.();
    if (utils?.getJobKey && platform) return utils.getJobKey(platform);
    return window.location.href.split('?')[0];
  }

  function injectSidebar() {
    if (document.getElementById('bd-assistant-host')) return;

    const host = document.createElement('div');
    host.id = 'bd-assistant-host';
    host.style.cssText = 'position:fixed;bottom:0;right:0;z-index:2147483647;';
    (document.body || document.documentElement).appendChild(host);
    shadowRoot = host.attachShadow({ mode: 'closed' });

    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = CSS_URL;
    shadowRoot.appendChild(link);

    const root = document.createElement('div');
    root.id = 'bd-assistant-root';
    root.innerHTML = `
      <button class="bd-toggle" id="bd-toggle" title="BD Assistant">✦</button>
      <div class="bd-panel" id="bd-panel">
        <div class="bd-header">
          <h2>BD Assistant</h2>
          <button class="bd-close" id="bd-close">✕</button>
        </div>
        <div class="bd-body">
          <div class="bd-job-info" id="bd-job-info">
            <h3 id="bd-job-title">Detecting job...</h3>
            <p id="bd-job-platform"></p>
          </div>
          <div class="bd-mode-tabs">
            <button class="bd-mode-tab active" data-mode="generate" type="button">Generate</button>
            <button class="bd-mode-tab" data-mode="chat" type="button">Chat</button>
          </div>
          <div id="bd-error" class="bd-error" style="display:none;"></div>
          <div id="bd-mode-generate">
          <div class="bd-actions">
            <button class="bd-btn bd-btn-outline" id="bd-gen-proposal" data-artifact="proposal">Generate Proposal</button>
            <button class="bd-btn bd-btn-outline" id="bd-gen-cover" data-artifact="cover_letter">Generate Cover Letter</button>
            <button class="bd-btn bd-btn-outline" id="bd-gen-questions" data-artifact="questions">Generate Questions</button>
            <button class="bd-btn bd-btn-outline" id="bd-gen-resume" data-artifact="resume_points">Generate Resume Highlights</button>
          </div>
          <div id="bd-loading" class="bd-loading" style="display:none;">
            <div class="bd-spinner"></div>
            <p id="bd-loading-text">AI is generating…</p>
          </div>
          <div id="bd-results" style="display:none;">
            <div class="bd-tabs">
              <button class="bd-tab active" data-tab="proposal">Proposal</button>
              <button class="bd-tab" data-tab="cover_letter">Cover Letter</button>
              <button class="bd-tab" data-tab="questions">Questions</button>
              <button class="bd-tab" data-tab="resume_points">Resume</button>
            </div>
            <div class="bd-result active" data-panel="proposal">
              <div class="bd-result-header">
                <span>Proposal</span>
                <button class="bd-copy" data-copy="proposal">Copy</button>
              </div>
              <div class="bd-content" id="bd-proposal"></div>
            </div>
            <div class="bd-result" data-panel="cover_letter">
              <div class="bd-result-header">
                <span>Cover Letter</span>
                <button class="bd-copy" data-copy="cover_letter">Copy</button>
              </div>
              <div class="bd-content" id="bd-cover"></div>
            </div>
            <div class="bd-result" data-panel="questions">
              <div class="bd-result-header">
                <span>Questions</span>
                <button class="bd-copy" data-copy="questions">Copy</button>
              </div>
              <div class="bd-content" id="bd-questions"></div>
            </div>
            <div class="bd-result" data-panel="resume_points">
              <div class="bd-result-header">
                <span>Resume Highlights</span>
                <button class="bd-copy" data-copy="resume_points">Copy</button>
              </div>
              <div class="bd-content" id="bd-resume"></div>
            </div>
            <div class="bd-matched" id="bd-matched" style="display:none;">
              <h4>Matched Projects</h4>
              <div id="bd-matched-list"></div>
            </div>
          </div>
          <div id="bd-empty" class="bd-empty">
            Click a generate button to create AI-powered content based on your company case studies.
          </div>
          </div>
          <div id="bd-mode-chat" class="bd-chat-panel" style="display:none;">
            <div class="bd-chat-messages" id="bd-chat-messages">
              <div class="bd-chat-welcome">Ask about this job, proposal strategy, or which case studies fit best.</div>
            </div>
            <div class="bd-chat-input-row">
              <textarea class="bd-chat-input" id="bd-chat-input" rows="2" placeholder="Message the assistant…"></textarea>
              <button class="bd-btn bd-btn-primary bd-chat-send" id="bd-chat-send" type="button">Send</button>
            </div>
          </div>
        </div>
      </div>
    `;
    shadowRoot.appendChild(root);

    bindEvents();
    refreshJobInfo();
    setPanelOpen(true);
  }

  function $(id) {
    return shadowRoot.getElementById(id);
  }

  function bindEvents() {
    $('bd-toggle').addEventListener('click', togglePanel);
    $('bd-close').addEventListener('click', () => setPanelOpen(false));

    shadowRoot.querySelectorAll('[data-artifact]').forEach((btn) => {
      btn.addEventListener('click', () => generateAndShow(btn.dataset.artifact));
    });

    shadowRoot.querySelectorAll('.bd-tab').forEach((tab) => {
      tab.addEventListener('click', () => switchTab(tab.dataset.tab));
    });

    shadowRoot.querySelectorAll('.bd-copy').forEach((btn) => {
      btn.addEventListener('click', () => copySection(btn.dataset.copy));
    });

    shadowRoot.querySelectorAll('.bd-mode-tab').forEach((tab) => {
      tab.addEventListener('click', () => setPanelMode(tab.dataset.mode));
    });

    $('bd-chat-send').addEventListener('click', sendChatMessage);
    $('bd-chat-input').addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendChatMessage();
      }
    });
  }

  function setPanelMode(mode) {
    panelMode = mode;
    shadowRoot.querySelectorAll('.bd-mode-tab').forEach((t) => {
      t.classList.toggle('active', t.dataset.mode === mode);
    });
    $('bd-mode-generate').style.display = mode === 'generate' ? 'block' : 'none';
    $('bd-mode-chat').style.display = mode === 'chat' ? 'flex' : 'none';
    showError('');
  }

  function renderChatMessages() {
    const container = $('bd-chat-messages');
    if (!container) return;

    if (!chatHistory.length) {
      container.innerHTML =
        '<div class="bd-chat-welcome">Ask about this job, proposal strategy, or which case studies fit best.</div>';
      return;
    }

    const msgs = chatHistory
      .map((m) => {
        const body =
          m.role === 'assistant'
            ? `<div class="bd-markdown">${renderMarkdown(m.content)}</div>`
            : escapeHtml(m.content);
        return `<div class="bd-chat-msg bd-chat-msg-${m.role}">${body}</div>`;
      })
      .join('');

    const loader = chatLoading
      ? `<div class="bd-chat-loading"><div class="bd-spinner"></div><span>AI is thinking…</span></div>`
      : '';

    container.innerHTML = msgs + loader;
    container.scrollTop = container.scrollHeight;
  }

  async function sendChatMessage() {
    showError('');
    const input = $('bd-chat-input');
    const text = (input?.value || '').trim();
    if (!text) return;

    const utils = window.JobPageUtils;
    if (!utils) {
      showError('Job page utilities not loaded.');
      return;
    }

    let platform = utils.detectPlatform() || '';
    let jobTitle = '';
    let jobDescription = '';

    const data = await extractJobData(platform);
    if (data?.job_title) {
      jobTitle = data.job_title;
      jobDescription = data.job_description || '';
      platform = data.platform || platform;
      chatJobSnapshot = {
        job_title: jobTitle,
        job_description: jobDescription,
        platform,
      };
    } else if (chatJobSnapshot) {
      jobTitle = chatJobSnapshot.job_title;
      jobDescription = chatJobSnapshot.job_description;
      platform = chatJobSnapshot.platform || platform;
    }

    chatHistory.push({ role: 'user', content: text });
    input.value = '';
    renderChatMessages();

    chatLoading = true;
    const sendBtn = $('bd-chat-send');
    const chatInput = $('bd-chat-input');
    if (sendBtn) sendBtn.disabled = true;
    if (chatInput) chatInput.disabled = true;
    renderChatMessages();

    try {
      const messages = chatHistory.map((m) => ({ role: m.role, content: m.content }));
      const response = await chrome.runtime.sendMessage({
        action: 'assistantChat',
        payload: {
          messages,
          job_title: jobTitle,
          job_description: jobDescription,
          platform: platform || '',
          use_rag: true,
        },
      });

      if (!response?.success) {
        showError(response?.error || 'Chat failed. Is the backend running?');
        chatHistory.pop();
        renderChatMessages();
        return;
      }

      chatHistory.push({ role: 'assistant', content: response.data.reply || '' });
      renderChatMessages();
    } catch (err) {
      showError(String(err.message || err));
      chatHistory.pop();
      renderChatMessages();
    } finally {
      chatLoading = false;
      if (sendBtn) sendBtn.disabled = false;
      if (chatInput) chatInput.disabled = false;
      renderChatMessages();
      input?.focus();
    }
  }

  function togglePanel() {
    setPanelOpen(!panelOpen);
  }

  function setPanelOpen(open) {
    panelOpen = open;
    const panel = $('bd-panel');
    if (panel) panel.classList.toggle('open', open);
    if (open) refreshJobInfo();
  }

  function switchTab(tabName) {
    shadowRoot.querySelectorAll('.bd-tab').forEach((t) => {
      if (t.style.display === 'none') return;
      t.classList.toggle('active', t.dataset.tab === tabName);
    });
    shadowRoot.querySelectorAll('.bd-result').forEach((p) => {
      if (p.style.display === 'none') return;
      p.classList.toggle('active', p.dataset.panel === tabName);
    });
  }

  function showError(msg) {
    const el = $('bd-error');
    if (!el) return;
    el.textContent = msg;
    el.style.display = msg ? 'block' : 'none';
  }

  function setLoading(loading) {
    const loadingEl = $('bd-loading');
    const emptyEl = $('bd-empty');
    const resultsEl = $('bd-results');
    if (loadingEl) loadingEl.style.display = loading ? 'block' : 'none';
    if (loading) {
      if (emptyEl) emptyEl.style.display = 'none';
      if (resultsEl) resultsEl.style.display = 'none';
    } else if (!hasAnyGeneratedContent(cachedResult)) {
      if (emptyEl) emptyEl.style.display = 'block';
    }
    const loadingText = $('bd-loading-text');
    if (loadingText) {
      loadingText.textContent = generatingArtifact
        ? `Generating ${ARTIFACT_LABELS[generatingArtifact] || 'content'}…`
        : 'AI is generating…';
    }

    shadowRoot.querySelectorAll('[data-artifact], #bd-chat-send').forEach((btn) => {
      const isChat = btn.id === 'bd-chat-send';
      btn.disabled = loading || (isChat && chatLoading);
    });
    const chatInput = $('bd-chat-input');
    if (chatInput) chatInput.disabled = loading || chatLoading;
  }

  async function refreshJobInfo() {
    const utils = window.JobPageUtils;
    if (!utils) return;

    const platform = utils.detectPlatform();
    const data = await extractJobData(platform);

    if (!data?.job_title) {
      $('bd-job-title').textContent = 'Loading job…';
      $('bd-job-platform').textContent =
        platform === 'linkedin'
          ? 'Reading job from LinkedIn…'
          : 'Waiting for job page to load…';
      if ((platform === 'linkedin' || platform === 'upwork') && refreshAttempts < 15) {
        refreshAttempts += 1;
        setTimeout(() => refreshJobInfo(), 800);
      }
      return;
    }

    refreshAttempts = 0;

    $('bd-job-title').textContent = data.job_title;
    const preview = data.job_description ? data.job_description.slice(0, 120).replace(/\s+/g, ' ') : '';
    $('bd-job-platform').textContent =
      platform.charAt(0).toUpperCase() + platform.slice(1) +
      (data.job_description
        ? ` · ${data.job_description.length} chars · ${preview}${data.job_description.length > 120 ? '…' : ''}`
        : ' · No description found');

    const key = getJobKey();
    if (key !== currentJobKey) {
      currentJobKey = key;
      cachedResult = null;
      chatHistory = [];
      chatJobSnapshot = null;
      renderChatMessages();
      $('bd-results').style.display = 'none';
      $('bd-empty').style.display = 'block';
    }
  }

  function emptyCachedResult() {
    return {
      proposal: '',
      cover_letter: '',
      questions: [],
      resume_points: [],
      matched_projects: [],
    };
  }

  function hasAnyGeneratedContent(result) {
    if (!result) return false;
    return (
      Boolean(result.proposal) ||
      Boolean(result.cover_letter) ||
      (result.questions && result.questions.length > 0) ||
      (result.resume_points && result.resume_points.length > 0)
    );
  }

  function mergeAnalyzeResult(existing, incoming) {
    const base = existing || emptyCachedResult();
    const merged = { ...base };
    if (incoming.proposal) merged.proposal = incoming.proposal;
    if (incoming.cover_letter) merged.cover_letter = incoming.cover_letter;
    if (incoming.questions?.length) merged.questions = incoming.questions;
    if (incoming.resume_points?.length) merged.resume_points = incoming.resume_points;
    if (incoming.matched_projects?.length) {
      merged.matched_projects = incoming.matched_projects;
    }
    return merged;
  }

  function updateResultTabs(result) {
    const panels = {
      proposal: Boolean(result.proposal),
      cover_letter: Boolean(result.cover_letter),
      questions: result.questions?.length > 0,
      resume_points: result.resume_points?.length > 0,
    };

    shadowRoot.querySelectorAll('.bd-tab').forEach((tab) => {
      const name = tab.dataset.tab;
      const visible = panels[name];
      tab.style.display = visible ? '' : 'none';
      tab.classList.toggle('active', false);
    });

    shadowRoot.querySelectorAll('.bd-result').forEach((panel) => {
      const name = panel.dataset.panel;
      const visible = panels[name];
      panel.style.display = visible ? '' : 'none';
      panel.classList.toggle('active', false);
    });

    const firstVisible = ['proposal', 'cover_letter', 'questions', 'resume_points'].find(
      (name) => panels[name]
    );
    if (firstVisible) switchTab(firstVisible);
  }

  function renderResults(result, focusTab) {
    $('bd-proposal').innerHTML = result.proposal
      ? renderMarkdown(result.proposal)
      : '<p class="bd-md-p">Not generated yet.</p>';
    $('bd-cover').innerHTML = result.cover_letter
      ? renderMarkdown(result.cover_letter)
      : '<p class="bd-md-p">Not generated yet.</p>';
    $('bd-questions').innerHTML = result.questions?.length
      ? formatList(result.questions)
      : '<p class="bd-md-p">Not generated yet.</p>';
    $('bd-resume').innerHTML = result.resume_points?.length
      ? formatList(result.resume_points)
      : '<p class="bd-md-p">Not generated yet.</p>';

    const matched = result.matched_projects || [];
    const matchedEl = $('bd-matched');
    const matchedList = $('bd-matched-list');
    if (matched.length) {
      matchedEl.style.display = 'block';
      matchedList.innerHTML = matched
        .map(
          (p) =>
            `<div class="bd-matched-item">${escapeHtml(p.project_name)} (${Math.round(p.relevance_score * 100)}% match)</div>`
        )
        .join('');
    } else {
      matchedEl.style.display = 'none';
    }

    updateResultTabs(result);
    if (focusTab) switchTab(focusTab);

    if (hasAnyGeneratedContent(result)) {
      $('bd-results').style.display = 'block';
      $('bd-empty').style.display = 'none';
    } else {
      $('bd-results').style.display = 'none';
      $('bd-empty').style.display = 'block';
    }
  }

  function formatList(items) {
    if (!items || !items.length) return '<p class="bd-md-p">No content generated.</p>';
    return (
      '<ul class="bd-md-ul">' +
      items.map((i) => `<li class="bd-md-li">${renderMarkdown(i)}</li>`).join('') +
      '</ul>'
    );
  }

  function escapeHtml(s) {
    const d = document.createElement('div');
    d.textContent = s || '';
    return d.innerHTML;
  }

  function sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }

  async function extractJobData(platform) {
    const utils = window.JobPageUtils;
    const minDesc = platform === 'linkedin' ? 20 : 20;
    const attempts = platform === 'linkedin' ? 14 : 6;

    let data = utils.extractCurrentJobPage(platform);
    if (data?.job_title && data?.job_description?.length >= minDesc) return data;

    for (let i = 0; i < attempts; i++) {
      await sleep(500);
      data = utils.extractCurrentJobPage(platform);
      if (data?.job_title && data?.job_description?.length >= minDesc) return data;
    }
    return data;
  }

  async function generateAndShow(artifact) {
    if (!artifact) return;

    showError('');
    const utils = window.JobPageUtils;
    if (!utils) {
      showError('Job page utilities not loaded.');
      return;
    }

    const platform = utils.detectPlatform();
    generatingArtifact = artifact;
    setLoading(true);

    let data;
    try {
      data = await extractJobData(platform);
    } finally {
      setLoading(false);
      generatingArtifact = null;
    }

    if (!data?.job_title || !data?.job_description) {
      showError(
        'Could not read this job yet. Wait for LinkedIn to finish loading the posting, then try again.'
      );
      return;
    }

    if (data.job_description.length < 40) {
      showError(
        'Description looks too short. Open the full job page (/jobs/view/…) or expand the description, then retry.'
      );
      return;
    }

    const key = getJobKey();
    if (key !== currentJobKey) {
      currentJobKey = key;
      cachedResult = null;
    }

    generatingArtifact = artifact;
    setLoading(true);

    try {
      const response = await chrome.runtime.sendMessage({
        action: 'analyzeJob',
        payload: {
          job_title: data.job_title,
          job_description: data.job_description,
          platform: data.platform,
          artifacts: [artifact],
        },
      });

      if (!response?.success) {
        showError(response?.error || 'Analysis failed. Is the backend running?');
        return;
      }

      cachedResult = mergeAnalyzeResult(cachedResult, response.data);
      renderResults(cachedResult, artifact);
    } catch (err) {
      showError(String(err.message || err));
    } finally {
      generatingArtifact = null;
      setLoading(false);
    }
  }

  function copySection(section) {
    if (!cachedResult) return;
    let text = '';
    if (section === 'proposal') text = cachedResult.proposal || '';
    else if (section === 'cover_letter') text = cachedResult.cover_letter || '';
    else if (section === 'questions') text = (cachedResult.questions || []).join('\n');
    else if (section === 'resume_points') text = (cachedResult.resume_points || []).join('\n');

    navigator.clipboard.writeText(text).catch(() => {});
  }

  function removeSidebar() {
    const host = document.getElementById('bd-assistant-host');
    if (host) host.remove();
    shadowRoot = null;
    panelOpen = false;
    cachedResult = null;
    chatHistory = [];
    chatJobSnapshot = null;
  }

  async function activateAssistant() {
    const utils = window.JobPageUtils;
    if (!utils) return { success: false, error: 'Extension not ready' };

    const platform = utils.detectPlatform();
    if (!platform) return { success: false, error: 'Open LinkedIn or Upwork first' };

    if (platform === 'linkedin') {
      if (!utils.canOpenLinkedInAssistant?.()) {
        return {
          success: false,
          error:
            'Open a LinkedIn job first — click a job in the list or go to a /jobs/view/ page, then try again.',
        };
      }

      const attempts = 12;
      for (let i = 0; i < attempts; i++) {
        if (utils.isJobDetailPage(platform)) {
          injectSidebar();
          return { success: true };
        }
        if (utils.isLinkedInJobUrl?.() && i >= 1) {
          injectSidebar();
          return { success: true };
        }
        await sleep(500);
      }

      if (utils.canOpenLinkedInAssistant?.()) {
        injectSidebar();
        return { success: true };
      }

      return {
        success: false,
        error: 'Could not read this LinkedIn job. Wait for the description to load, then try again.',
      };
    }

    for (let i = 0; i < 8; i++) {
      if (utils.isJobDetailPage(platform)) {
        injectSidebar();
        return { success: true };
      }
      await sleep(500);
    }

    return {
      success: false,
      error: 'Job still loading. Wait for the description to appear, then click Open Assistant again.',
    };
  }

  chrome.runtime.onMessage.addListener((request, _sender, sendResponse) => {
    if (request.action === 'showBDAssistant') {
      activateAssistant().then(sendResponse);
      return true;
    }
    if (request.action === 'hideBDAssistant') {
      removeSidebar();
      sendResponse({ success: true });
      return;
    }
    return false;
  });
})();
