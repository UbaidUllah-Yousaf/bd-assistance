// ── Shared job page detection & extraction (read-only, no page interaction) ─

(function () {
  'use strict';

  if (window.__BD_ASSISTANT_JOB_PAGE__) return;
  window.__BD_ASSISTANT_JOB_PAGE__ = true;

  const LINKEDIN_DESC_SELECTORS = [
    '#job-details',
    '.show-more-less-html__markup',
    '.jobs-description__content',
    '.jobs-description-content__text',
    '.jobs-box__html-content',
    '.description__text',
    '.jobs-description-content',
    '.jobs-description',
    'section.description',
    '.jobs-details__main-content',
    'article.jobs-description__container',
    '.core-section-container__content',
    '[class*="jobs-description"]',
  ];

  const LINKEDIN_DETAIL_ROOT_SELECTORS = [
    '.jobs-search__job-details--container',
    '.jobs-search__job-details',
    '.jobs-details',
    '.job-view-layout',
    '.jobs-details__main-content',
    '.scaffold-layout__detail',
    '.top-card-layout',
    'main .jobs-details',
    '#main',
  ];

  const LINKEDIN_TITLE_SELECTORS = [
    '.job-details-jobs-unified-top-card__job-title',
    '.jobs-unified-top-card__job-title',
    '.jobs-details-top-card__job-title',
    'h1.top-card-layout__title',
    '.topcard__title',
    'h1.t-24',
    'h2.t-24',
    '.t-24.t-bold',
  ];

  const UPWORK_DETAIL_ROOT_SELECTORS = [
    '[data-test="JobDetails"]',
    '[data-test="job-details"]',
    '.air3-slider-job-details',
    '.job-details-content',
    '.fe-job-details',
    'section.job-details',
  ];

  const UPWORK_TITLE_SELECTORS = [
    '[data-test="job-title"]',
    '[data-test="JobTitle"]',
    'h1[data-test="job-title"]',
    'h2[data-test="job-title"]',
    '.job-details-title h1',
    '.job-details-title h2',
  ];

  const UPWORK_DESC_SELECTORS = [
    '[data-test="Description"]',
    '[data-test="JobDescription"]',
    '[data-test="job-description-text"]',
    '[data-test="job-details-description"]',
    'section[data-test="job-description"]',
    '.job-description',
    'div[data-test="jobDescription"]',
  ];

  function detectPlatform() {
    const host = window.location.hostname;
    if (/linkedin\.com/i.test(host)) return 'linkedin';
    if (/upwork\.com/i.test(host)) return 'upwork';
    return null;
  }

  function isVisible(el) {
    if (!el) return false;
    const style = window.getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden') return false;
    const rect = el.getBoundingClientRect();
    return rect.width > 0 && rect.height > 0;
  }

  function isLikelyVisible(el) {
    if (!el) return false;
    const style = window.getComputedStyle(el);
    return style.display !== 'none' && style.visibility !== 'hidden' && style.opacity !== '0';
  }

  function queryAllDeep(root, selector) {
    const results = [];
    if (!root) return results;

    try {
      root.querySelectorAll(selector).forEach((el) => results.push(el));
    } catch (_e) {
      /* ignore invalid roots */
    }

    const children = root.querySelectorAll ? root.querySelectorAll('*') : [];
    children.forEach((el) => {
      if (el.shadowRoot) {
        results.push(...queryAllDeep(el.shadowRoot, selector));
      }
    });

    return results;
  }

  function isUpworkSearchPage() {
    return /\/nx\/search\/jobs/i.test(window.location.pathname);
  }

  function isUpworkJobUrl(url) {
    const href = url || window.location.href;
    return (
      /\/jobs\/~[0-9a-f]+/i.test(href) ||
      /\/nx\/search\/jobs\/details\/~[0-9a-f]+/i.test(href) ||
      /\/nx\/jobs\/[^/?#]*~[0-9a-f]+/i.test(href) ||
      (/\/freelance-jobs\/apply\//i.test(href) && /~[0-9a-f]+/i.test(href))
    );
  }

  function extractUpworkJobIdFromUrl(url) {
    const href = url || window.location.href;
    const m = href.match(/~([0-9a-f]{10,})/i);
    return m ? m[1] : '';
  }

  function normalizeJobId(id) {
    return String(id || '').replace(/^~/, '').trim();
  }

  function jobIdFromObject(job) {
    return normalizeJobId(job?.ciphertext || job?.uid || job?.id);
  }

  function matchesUrlJobId(job) {
    const urlId = extractUpworkJobIdFromUrl();
    if (!urlId) return true;
    const jobId = jobIdFromObject(job);
    return jobId === urlId;
  }

  function looksLikeUpworkJob(obj) {
    if (!obj || typeof obj !== 'object') return false;
    const title = obj.title || obj.job?.title;
    const desc = obj.description || obj.job?.description;
    if (typeof title !== 'string' || title.length < 3) return false;
    if (typeof desc !== 'string' || desc.length < 40) return false;
    return !!(obj.ciphertext || obj.uid || obj.type || obj.jobType || obj.contractorTier != null);
  }

  function getUpworkStoreJob() {
    try {
      const vueState = window.$nuxt?.$store?.state;
      const nuxtState = window.__NUXT__?.state || window.__NUXT__?.data?.[0];
      const urlId = extractUpworkJobIdFromUrl();

      const candidates = [
        vueState?.jobDetails?.job,
        nuxtState?.jobDetails?.job,
        vueState?.jobsSearch?.jobDetails?.job,
        nuxtState?.jobsSearch?.jobDetails?.job,
      ].filter(looksLikeUpworkJob);

      if (urlId) {
        return candidates.find(matchesUrlJobId) || null;
      }

      if (isUpworkSearchPage()) {
        return vueState?.jobsSearch?.jobDetails?.job || nuxtState?.jobsSearch?.jobDetails?.job || null;
      }

      return vueState?.jobDetails?.job || nuxtState?.jobDetails?.job || null;
    } catch (_e) {
      return null;
    }
  }

  function normalizeSkill(skill) {
    if (!skill) return '';
    if (typeof skill === 'string') return skill.trim();
    return (skill.name || skill.preferredLabel || skill.skill?.name || '').trim();
  }

  function buildUpworkDescription(job) {
    const parts = [];
    const desc = (job.description || job.job?.description || '').trim();
    if (desc) parts.push(desc);

    const skills = (job.skills || job.sands?.skills || job.job?.skills || [])
      .map(normalizeSkill)
      .filter(Boolean);
    if (skills.length) parts.push('\nRequired Skills: ' + skills.join(', '));

    const category = job.category?.name || job.categoryGroup?.name || job.job?.category?.name;
    if (category) parts.push('\nCategory: ' + category);

    const tier = job.contractorTier || job.job?.contractorTier;
    if (tier) {
      const levels = { 1: 'Entry', 2: 'Intermediate', 3: 'Expert' };
      parts.push('\nExperience Level: ' + (levels[tier] || tier));
    }

    const budget = job.budget?.amount || job.amount?.amount || job.job?.budget?.amount;
    const jobType = job.type || job.jobType || job.job?.type;
    if (jobType) parts.push('\nJob Type: ' + jobType);
    if (budget) parts.push('\nBudget: ' + budget);

    const workload = job.workload || job.engagementDuration?.label || job.job?.engagementDuration?.label;
    if (workload) parts.push('\nWorkload: ' + workload);

    return parts.join('\n').trim();
  }

  function jobFromStore(storeJob) {
    if (!storeJob || !matchesUrlJobId(storeJob)) return null;

    const title = (storeJob.title || storeJob.job?.title || '').trim();
    const description = buildUpworkDescription(storeJob);
    const jobId = jobIdFromObject(storeJob) || extractUpworkJobIdFromUrl();

    if (!title || description.length < 40) return null;

    return {
      job_title: title,
      job_description: description,
      platform: 'upwork',
      job_id: String(jobId || ''),
    };
  }

  function normalizeTitleText(s) {
    return String(s || '')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, ' ')
      .trim();
  }

  function getUpworkPageTitle() {
    return document.title
      .replace(/^\(\d+\)\s*/, '')
      .replace(/\s*\|\s*Upwork.*$/i, '')
      .trim();
  }

  function titleMatchesPageTitle(title) {
    const pageTitle = getUpworkPageTitle();
    if (!pageTitle || pageTitle.length < 3) return true;
    const a = normalizeTitleText(title);
    const b = normalizeTitleText(pageTitle);
    if (!a || !b) return true;
    if (a === b || a.includes(b) || b.includes(a)) return true;
    const aWords = a.split(' ').filter(Boolean).slice(0, 4).join(' ');
    const bWords = b.split(' ').filter(Boolean).slice(0, 4).join(' ');
    return aWords.length > 0 && aWords === bWords;
  }

  function findUpworkDescriptionElement() {
    let scope = null;

    if (isUpworkSearchPage()) {
      for (const sel of UPWORK_DETAIL_ROOT_SELECTORS) {
        document.querySelectorAll(sel).forEach((el) => {
          if (!isVisible(el)) return;
          if (!el.querySelector('[data-test="Description"], [data-test="JobDescription"], [data-test="job-description-text"]')) {
            return;
          }
          const width = el.getBoundingClientRect().width;
          if (!scope || width > scope.getBoundingClientRect().width) {
            scope = el;
          }
        });
      }
    }

    const roots = scope ? [scope] : [document];
    let best = null;
    let bestLen = 0;

    for (const root of roots) {
      for (const sel of UPWORK_DESC_SELECTORS) {
        root.querySelectorAll(sel).forEach((el) => {
          if (!isVisible(el)) return;
          if (scope && !scope.contains(el)) return;
          const text = (el.innerText || el.textContent || '').trim();
          if (text.length > bestLen) {
            bestLen = text.length;
            best = el;
          }
        });
      }
    }
    return best;
  }

  function getUpworkPanelForElement(el) {
    if (!el) return null;
    return el.closest(
      '[data-test="JobDetails"], [data-test="job-details"], .air3-slider-job-details, .job-details-content, .fe-job-details, section.job-details'
    );
  }

  function collectUpworkTitleCandidates(scope) {
    if (!scope) return [];
    const candidates = [];
    const seen = new Set();

    function push(el, text) {
      const t = (text || '').trim();
      if (!t || t.length < 3 || seen.has(t)) return;
      seen.add(t);
      candidates.push({ el, text: t });
    }

    scope.querySelectorAll('[data-test="job-title"], [data-test="JobTitle"]').forEach((el) => {
      if (!isVisible(el)) return;
      push(el, el.innerText);
    });

    for (const sel of UPWORK_TITLE_SELECTORS) {
      scope.querySelectorAll(sel).forEach((el) => {
        if (!isVisible(el)) return;
        push(el, el.innerText);
      });
    }

    scope.querySelectorAll('h1, h2').forEach((el) => {
      if (!isVisible(el)) return;
      const text = el.innerText?.trim();
      if (!text || text.length > 200) return;
      push(el, text);
    });

    return candidates;
  }

  function resolveUpworkTitle(descriptionEl) {
    const pageTitle = getUpworkPageTitle();
    const panel = getUpworkPanelForElement(descriptionEl) || getUpworkDetailRoot();
    const scope = panel || descriptionEl?.parentElement;

    if (!scope) {
      return pageTitle.length > 3 ? { el: null, text: pageTitle } : null;
    }

    const candidates = collectUpworkTitleCandidates(scope);

    if (pageTitle.length > 3) {
      const byPage = candidates.find((c) => titleMatchesPageTitle(c.text));
      if (byPage) return byPage;
      return { el: null, text: pageTitle };
    }

    return candidates[0] || null;
  }

  function findUpworkTitleNear(descriptionEl) {
    return resolveUpworkTitle(descriptionEl);
  }

  function getUpworkDetailRoot() {
    const descEl = findUpworkDescriptionElement();
    if (descEl) {
      let node = descEl;
      for (let i = 0; i < 14 && node; i++) {
        if (node.querySelector('[data-test="job-title"], [data-test="JobTitle"]')) {
          return node;
        }
        node = node.parentElement;
      }
    }

    for (const sel of UPWORK_DETAIL_ROOT_SELECTORS) {
      const candidates = document.querySelectorAll(sel);
      for (const el of candidates) {
        if (!isVisible(el)) continue;
        if (
          el.querySelector('[data-test="job-title"], [data-test="JobTitle"]') &&
          el.querySelector('[data-test="Description"], [data-test="JobDescription"]')
        ) {
          return el;
        }
      }
    }

    return null;
  }

  function extractUpworkFromDom() {
    const descriptionEl = findUpworkDescriptionElement();
    if (!descriptionEl) return null;

    let description = (descriptionEl.innerText || descriptionEl.textContent || '').trim();
    if (description.length < 40) return null;

    const root =
      getUpworkDetailRoot() ||
      descriptionEl.closest('[data-test="JobDetails"], [data-test="job-details"], section') ||
      descriptionEl.parentElement;

    const titleMatch = findUpworkTitleNear(descriptionEl);
    const pageTitle = getUpworkPageTitle();
    let finalTitle = titleMatch?.text || pageTitle || '';

    if (pageTitle.length > 3 && finalTitle && !titleMatchesPageTitle(finalTitle)) {
      finalTitle = pageTitle;
    }

    if (!finalTitle || finalTitle.length < 3) return null;

    const skillRoot = root || descriptionEl;
    const skillEls = skillRoot.querySelectorAll(
      '[data-test="Skill"] li, [data-test="skill"] li, [data-test="token"], .air3-token-wrap'
    );
    const skills = [...skillEls].map((el) => el.innerText.trim()).filter(Boolean);
    if (skills.length) {
      description += '\n\nRequired Skills: ' + skills.join(', ');
    }

    const jobId = extractUpworkJobIdFromUrl();

    return {
      job_title: finalTitle,
      job_description: description.trim(),
      platform: 'upwork',
      job_id: String(jobId || ''),
    };
  }

  function mergeUpworkDomAndStore(fromDom, fromStore) {
    if (!fromDom) return fromStore;
    if (!fromStore) return fromDom;

    const urlId = extractUpworkJobIdFromUrl();
    if (urlId && fromStore.job_id && fromStore.job_id !== urlId) return fromDom;

    return {
      job_title: fromDom.job_title,
      job_description:
        fromStore.job_description.length > fromDom.job_description.length
          ? fromStore.job_description
          : fromDom.job_description,
      platform: 'upwork',
      job_id: urlId || fromDom.job_id || fromStore.job_id,
    };
  }

  function extractUpworkJob() {
    const urlId = extractUpworkJobIdFromUrl();
    const fromDom = extractUpworkFromDom();
    const fromStore = jobFromStore(getUpworkStoreJob());

    if (fromDom) {
      return mergeUpworkDomAndStore(fromDom, fromStore);
    }

    if (fromStore && (!urlId || fromStore.job_id === urlId)) {
      return fromStore;
    }

    return null;
  }

  function isValidUpworkJob(job) {
    if (!job) return false;
    if (!job.job_title || job.job_title.length < 3) return false;
    if (!job.job_description || job.job_description.length < 40) return false;

    const titleLower = job.job_title.toLowerCase();
    const junkTitles = ['upwork', 'search', 'find work', 'best matches', 'most recent', 'saved jobs', 'browse jobs'];
    if (junkTitles.some((j) => titleLower === j || titleLower.startsWith(j + ' '))) return false;

    return true;
  }

  function isLinkedInJobsPage(url) {
    const href = url || window.location.href;
    return /linkedin\.com\/jobs/i.test(href);
  }

  function getLinkedInPageTitle() {
    return document.title
      .replace(/^\(\d+\)\s*/, '')
      .replace(/\s*\|\s*LinkedIn\s*$/i, '')
      .split('|')[0]
      .trim();
  }

  function titleMatchesLinkedInPageTitle(title) {
    const pageTitle = getLinkedInPageTitle();
    if (!pageTitle || pageTitle.length < 3) return true;
    const a = normalizeTitleText(title);
    const b = normalizeTitleText(pageTitle);
    if (!a || !b) return true;
    if (a === b || a.includes(b) || b.includes(a)) return true;
    const aWords = a.split(' ').filter(Boolean).slice(0, 4).join(' ');
    const bWords = b.split(' ').filter(Boolean).slice(0, 4).join(' ');
    return aWords.length > 0 && aWords === bWords;
  }

  function findLinkedInDescriptionElement() {
    let best = null;
    let bestLen = 0;

    for (const sel of LINKEDIN_DESC_SELECTORS) {
      queryAllDeep(document, sel).forEach((el) => {
        if (!isLikelyVisible(el)) return;
        const text = (el.innerText || el.textContent || '').trim();
        if (text.length > bestLen) {
          bestLen = text.length;
          best = el;
        }
      });
    }

    if (best) return best;

    const about = extractLinkedInAboutSection();
    return about?.element || null;
  }

  function extractLinkedInAboutSection() {
    const headingPattern = /^about (the|this) job$/i;
    const roots = [document.querySelector('main'), document.body, document].filter(Boolean);

    for (const root of roots) {
      const candidates = queryAllDeep(root, 'h2, h3, h4, span, strong, p');
      for (const el of candidates) {
        const label = (el.innerText || el.textContent || '').trim();
        if (!headingPattern.test(label)) continue;

        const section =
          el.closest('section, article, [class*="jobs-details"], [class*="job-details"]') ||
          el.parentElement?.parentElement ||
          el.parentElement;
        if (!section) continue;

        let text = (section.innerText || section.textContent || '').replace(headingPattern, '').trim();
        if (text.length >= 40) {
          return { description: text, element: section };
        }

        let sibling = el.parentElement?.nextElementSibling;
        for (let i = 0; i < 6 && sibling; i++) {
          text = (sibling.innerText || sibling.textContent || '').trim();
          if (text.length >= 40) {
            return { description: text, element: sibling };
          }
          sibling = sibling.nextElementSibling;
        }
      }
    }

    return null;
  }

  function findLinkedInTitleInMain() {
    const main = document.querySelector('main');
    const h1s = main ? queryAllDeep(main, 'h1') : queryAllDeep(document, 'h1');

    for (const h1 of h1s) {
      if (!isLikelyVisible(h1)) continue;
      const text = (h1.innerText || h1.textContent || '').trim().replace(/\s+/g, ' ');
      if (text.length > 3 && text.length < 200 && !/^about (the|this) job$/i.test(text)) {
        return text;
      }
    }

    return getLinkedInPageTitle();
  }

  function extractLinkedInFromMainText() {
    const main = document.querySelector('main');
    if (!main) return null;

    const title = findLinkedInTitleInMain();
    if (!title || title.length < 3) return null;

    const fullText = (main.innerText || main.textContent || '').trim();
    const aboutMatch = fullText.match(/About the job\s*/i);
    if (aboutMatch && aboutMatch.index != null) {
      let desc = fullText.slice(aboutMatch.index + aboutMatch[0].length).trim();
      const stopPattern =
        /\n(Set job alert|Use AI to assess|See who|About the company|Similar jobs|Referrals|More jobs|Show less|Show more)/i;
      const stopAt = desc.search(stopPattern);
      if (stopAt > 40) desc = desc.slice(0, stopAt).trim();
      if (desc.length >= 40) {
        return {
          job_title: title,
          job_description: desc,
          platform: 'linkedin',
          job_id: extractLinkedInJobIdFromUrl() || extractLinkedInJobIdFromDom(),
        };
      }
    }

    const about = extractLinkedInAboutSection();
    if (about?.description) {
      return {
        job_title: title,
        job_description: about.description,
        platform: 'linkedin',
        job_id: extractLinkedInJobIdFromUrl() || extractLinkedInJobIdFromDom(),
      };
    }

    return null;
  }

  function readLinkedInTitleFromElement(el) {
    if (!el) return '';
    const nested =
      el.querySelector('h1, h2, a, span[aria-hidden="true"]') ||
      el.querySelector('span, strong');
    const text = (nested?.innerText || el.innerText || '').trim();
    return text.replace(/\s+/g, ' ');
  }

  function findLinkedInTitleNear(descriptionEl) {
    const titleCandidates = [];

    for (const sel of LINKEDIN_TITLE_SELECTORS) {
      queryAllDeep(document, sel).forEach((el) => {
        if (!isLikelyVisible(el)) return;
        const text = readLinkedInTitleFromElement(el);
        if (!text || text.length < 3 || text.length > 200) return;
        titleCandidates.push({ el, text });
      });
    }

    if (!descriptionEl) {
      const byPage = titleCandidates.find((c) => titleMatchesLinkedInPageTitle(c.text));
      return byPage || titleCandidates[0] || null;
    }

    let node = descriptionEl;
    for (let depth = 0; depth < 16 && node; depth++) {
      for (const sel of LINKEDIN_TITLE_SELECTORS) {
        const el = node.querySelector(sel);
        const text = readLinkedInTitleFromElement(el);
        if (text && text.length > 2) {
          return { el, text };
        }
      }
      node = node.parentElement;
    }

    const byPage = titleCandidates.find((c) => titleMatchesLinkedInPageTitle(c.text));
    if (byPage) return byPage;

    const pageTitle = getLinkedInPageTitle();
    if (pageTitle.length > 3) {
      return { el: null, text: pageTitle };
    }

    return titleCandidates[0] || null;
  }

  function extractLinkedInJobIdFromDom() {
    const urlId = extractLinkedInJobIdFromUrl();
    if (urlId) return urlId;

    const descEl = findLinkedInDescriptionElement();
    if (descEl) {
      let node = descEl;
      for (let i = 0; i < 16 && node; i++) {
        const id = node.getAttribute?.('data-job-id') || node.getAttribute?.('data-occludable-job-id');
        if (id && /^\d+$/.test(id)) return id;
        node = node.parentElement;
      }
    }

    const selected = document.querySelector(
      '.jobs-search-results__list-item--active, .job-card-container--active, li.jobs-search-results__list-item--active'
    );
    if (selected) {
      const id =
        selected.getAttribute('data-occludable-job-id') ||
        selected.getAttribute('data-job-id') ||
        selected.querySelector('[data-job-id]')?.getAttribute('data-job-id');
      if (id && /^\d+$/.test(id)) return id;
    }

    const inDetails = document.querySelector(
      '.jobs-search__job-details [data-job-id], .jobs-details [data-job-id], .job-view-layout [data-job-id]'
    );
    const domId = inDetails?.getAttribute('data-job-id');
    return domId && /^\d+$/.test(domId) ? domId : '';
  }

  function isJobDetailPage(platform) {
    if (platform === 'linkedin') {
      if (!isLinkedInJobContext()) return false;
      return isValidLinkedInJob(extractLinkedInJob());
    }
    if (platform === 'upwork') {
      const hasUrl = isUpworkJobUrl();
      const hasRoot = !!getUpworkDetailRoot();
      if (isUpworkSearchPage() && !hasUrl && !hasRoot) return false;
      return isValidUpworkJob(extractUpworkJob());
    }
    return false;
  }

  function getJobKey(platform) {
    if (platform === 'linkedin') {
      const id = extractLinkedInJobIdFromUrl() || extractLinkedInJobIdFromDom();
      if (id) return `linkedin:${id}`;
      const job = extractLinkedInJob();
      if (job?.job_title) return `linkedin:${normalizeTitleText(job.job_title)}`;
      return `linkedin:${window.location.href.split('?')[0]}`;
    }
    if (platform === 'upwork') {
      const urlId = extractUpworkJobIdFromUrl();
      if (urlId) return `upwork:${urlId}`;
      const job = extractUpworkJob();
      if (job?.job_id) return `upwork:${job.job_id}`;
      return `upwork:${window.location.href.split('?')[0]}`;
    }
    return window.location.href.split('?')[0];
  }

  function extractLinkedInJobIdFromUrl(url) {
    const href = url || window.location.href;
    let m = href.match(/\/jobs\/view\/(\d+)/i);
    if (m) return m[1];
    m = href.match(/[?&]currentJobId=(\d+)/i);
    if (m) return m[1];
    m = href.match(/[?&]jobId=(\d+)/i);
    return m ? m[1] : '';
  }

  function isLinkedInJobUrl(url) {
    const href = url || window.location.href;
    return (
      /\/jobs\/view\/\d+/i.test(href) ||
      /[?&]currentJobId=\d+/i.test(href) ||
      /[?&]jobId=\d+/i.test(href) ||
      /#.*currentJobId=\d+/i.test(href)
    );
  }

  function isLinkedInJobContext(url) {
    if (!isLinkedInJobsPage(url)) return false;
    if (isLinkedInJobUrl(url)) return true;
    if (findLinkedInDescriptionElement()) return true;
    if (findLinkedInTitleInMain()?.length > 3) return true;
    return false;
  }

  function canOpenLinkedInAssistant() {
    return isLinkedInJobContext();
  }

  function getLinkedInDetailRoot() {
    const descEl = findLinkedInDescriptionElement();
    if (descEl) {
      let node = descEl;
      for (let i = 0; i < 16 && node; i++) {
        if (
          node.querySelector(
            '.job-details-jobs-unified-top-card__job-title, .jobs-unified-top-card__job-title, h1.top-card-layout__title'
          )
        ) {
          return node;
        }
        node = node.parentElement;
      }
    }

    for (const sel of LINKEDIN_DETAIL_ROOT_SELECTORS) {
      const candidates = document.querySelectorAll(sel);
      for (const el of candidates) {
        if (!isVisible(el)) continue;
        if (
          el.querySelector('#job-details, .show-more-less-html__markup, .jobs-description__content') &&
          el.querySelector(
            '.job-details-jobs-unified-top-card__job-title, .jobs-unified-top-card__job-title, h1.top-card-layout__title'
          )
        ) {
          return el;
        }
      }
    }

    if (descEl) {
      return descEl.closest('main, section, article') || descEl.parentElement;
    }

    return null;
  }

  function extractLinkedInFromJsonLd() {
    const scripts = document.querySelectorAll('script[type="application/ld+json"]');
    for (const script of scripts) {
      try {
        const raw = JSON.parse(script.textContent || '');
        const items = Array.isArray(raw) ? raw : [raw];
        for (const item of items) {
          const type = item['@type'];
          const isJob =
            type === 'JobPosting' ||
            (Array.isArray(type) && type.includes('JobPosting')) ||
            (typeof type === 'string' && type.includes('JobPosting'));
          if (!isJob) continue;

          const title = (item.title || item.name || '').trim();
          let description = '';
          if (typeof item.description === 'string') description = item.description.trim();
          else if (item.description?.text) description = String(item.description.text).trim();

          if (title && description.length > 40) {
            return { job_title: title, job_description: description };
          }
        }
      } catch (_e) {
        /* ignore invalid json */
      }
    }
    return null;
  }

  function extractLinkedInFromDom() {
    const descriptionEl = findLinkedInDescriptionElement();
    if (!descriptionEl) return null;

    let description = (descriptionEl.innerText || descriptionEl.textContent || '').trim();
    if (description.length < 20) return null;

    const titleMatch = findLinkedInTitleNear(descriptionEl);
    const finalTitle = titleMatch?.text || getLinkedInPageTitle() || '';
    if (!finalTitle || finalTitle.length < 3) return null;

    if (!titleMatchesLinkedInPageTitle(finalTitle) && getLinkedInPageTitle().length > 3) {
      const pageTitle = getLinkedInPageTitle();
      if (pageTitle.length > 3) {
        return {
          job_title: pageTitle,
          job_description: description,
          platform: 'linkedin',
          job_id: extractLinkedInJobIdFromUrl() || extractLinkedInJobIdFromDom(),
        };
      }
    }

    const jobId = extractLinkedInJobIdFromUrl() || extractLinkedInJobIdFromDom();

    return {
      job_title: finalTitle,
      job_description: description,
      platform: 'linkedin',
      job_id: jobId,
    };
  }

  function isValidLinkedInJob(job) {
    if (!job) return false;
    if (!job.job_title || job.job_title.length < 3) return false;
    if (!job.job_description || job.job_description.length < 20) return false;

    const titleLower = job.job_title.toLowerCase();
    const junk = ['linkedin', 'jobs', 'job search', 'sign in', 'join now'];
    if (junk.some((j) => titleLower === j)) return false;

    return true;
  }

  function extractLinkedInJob() {
    const jobId = extractLinkedInJobIdFromUrl() || extractLinkedInJobIdFromDom();
    const fromDom = extractLinkedInFromDom();
    const fromMain = extractLinkedInFromMainText();
    const fromJson = extractLinkedInFromJsonLd();

    const pickDescription = (...candidates) => {
      const valid = candidates.filter((c) => c && c.length >= 20);
      if (!valid.length) return '';
      return valid.reduce((a, b) => (a.length >= b.length ? a : b));
    };

    const pickTitle = (...candidates) => {
      for (const t of candidates) {
        if (t && t.length >= 3) return t;
      }
      return getLinkedInPageTitle();
    };

    const title = pickTitle(
      fromDom?.job_title,
      fromMain?.job_title,
      fromJson?.job_title,
      findLinkedInTitleInMain()
    );
    const description = pickDescription(
      fromDom?.job_description,
      fromMain?.job_description,
      fromJson?.job_description
    );

    if (title && description.length >= 20) {
      return {
        job_title: title,
        job_description: description,
        platform: 'linkedin',
        job_id: jobId || fromDom?.job_id || fromMain?.job_id || '',
      };
    }

    if (fromDom) {
      return { ...fromDom, job_id: jobId || fromDom.job_id || '' };
    }

    if (fromMain) {
      return { ...fromMain, job_id: jobId || fromMain.job_id || '' };
    }

    if (fromJson) {
      return {
        job_title: fromJson.job_title,
        job_description: fromJson.job_description,
        platform: 'linkedin',
        job_id: jobId,
      };
    }

    const pageTitle = getLinkedInPageTitle();
    const meta = document.querySelector('meta[name="description"], meta[property="og:description"]');
    const metaText = meta?.getAttribute('content')?.trim() || '';
    if (pageTitle.length > 3 && metaText.length >= 20) {
      return {
        job_title: pageTitle,
        job_description: metaText,
        platform: 'linkedin',
        job_id: jobId,
      };
    }

    if (pageTitle.length > 3 && isLinkedInJobUrl()) {
      const about = extractLinkedInAboutSection();
      if (about?.description) {
        return {
          job_title: pageTitle,
          job_description: about.description,
          platform: 'linkedin',
          job_id: jobId,
        };
      }
    }

    return null;
  }

  function extractCurrentJobPage(platform) {
    if (platform === 'linkedin') return extractLinkedInJob();
    if (platform === 'upwork') return extractUpworkJob();
    return null;
  }

  window.JobPageUtils = {
    detectPlatform,
    isJobDetailPage,
    isLinkedInJobUrl,
    isLinkedInJobContext,
    isLinkedInJobsPage,
    canOpenLinkedInAssistant,
    isUpworkJobUrl,
    isValidUpworkJob,
    isValidLinkedInJob,
    extractCurrentJobPage,
    getJobKey,
  };

  chrome.runtime.onMessage.addListener((request, _sender, sendResponse) => {
    if (request.action === 'ping') {
      sendResponse({ ok: true });
      return;
    }
    if (request.action === 'extractJobPage') {
      const platform = request.platform || detectPlatform();
      if (!platform || !isJobDetailPage(platform)) {
        sendResponse({ success: false, error: 'Not a job detail page' });
        return;
      }
      sendResponse({ success: true, data: extractCurrentJobPage(platform) });
      return;
    }
    return false;
  });
})();
