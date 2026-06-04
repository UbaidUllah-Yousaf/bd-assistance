// Lightweight markdown → HTML for BD Assistant (escape-first, safe subset)

(function () {
  'use strict';

  function escapeHtml(text) {
    const d = document.createElement('div');
    d.textContent = text == null ? '' : String(text);
    return d.innerHTML;
  }

  function renderMarkdown(text) {
    if (!text) return '';

    const codeBlocks = [];
    let src = String(text).replace(/\r\n/g, '\n');
    src = src.replace(/```(\w*)\n?([\s\S]*?)```/g, (_, lang, code) => {
      const idx = codeBlocks.length;
      codeBlocks.push({ lang: lang || '', code });
      return `@@CODEBLOCK${idx}@@`;
    });

    src = escapeHtml(src);

    codeBlocks.forEach((block, idx) => {
      const langAttr = block.lang
        ? ` class="bd-md-code-lang language-${escapeHtml(block.lang)}"`
        : '';
      const inner = escapeHtml(block.code);
      src = src.replace(
        `@@CODEBLOCK${idx}@@`,
        `<pre class="bd-md-pre"><code${langAttr}>${inner}</code></pre>`
      );
    });

    src = src.replace(/`([^`\n]+)`/g, '<code class="bd-md-inline-code">$1</code>');
    src = src.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    src = src.replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
    src = src.replace(
      /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
      '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>'
    );

    const lines = src.split('\n');
    const parts = [];
    let inUl = false;
    let inOl = false;

    function closeLists() {
      if (inUl) {
        parts.push('</ul>');
        inUl = false;
      }
      if (inOl) {
        parts.push('</ol>');
        inOl = false;
      }
    }

    for (const line of lines) {
      const trimmed = line.trim();
      const heading = trimmed.match(/^(#{1,6})\s+(.+)$/);
      if (heading) {
        closeLists();
        const level = heading[1].length;
        parts.push(`<h${level} class="bd-md-h${level}">${heading[2]}</h${level}>`);
        continue;
      }

      const ul = trimmed.match(/^[-*+]\s+(.+)$/);
      if (ul) {
        if (!inUl) {
          closeLists();
          parts.push('<ul class="bd-md-ul">');
          inUl = true;
        }
        parts.push(`<li>${ul[1]}</li>`);
        continue;
      }

      const ol = trimmed.match(/^\d+\.\s+(.+)$/);
      if (ol) {
        if (!inOl) {
          closeLists();
          parts.push('<ol class="bd-md-ol">');
          inOl = true;
        }
        parts.push(`<li>${ol[1]}</li>`);
        continue;
      }

      closeLists();
      if (!trimmed) {
        parts.push('<br />');
      } else {
        parts.push(`<p class="bd-md-p">${line}</p>`);
      }
    }

    closeLists();
    return parts.join('');
  }

  window.BdMarkdown = { render: renderMarkdown, escapeHtml };
})();
