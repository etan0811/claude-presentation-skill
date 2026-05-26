/* ============================================================
   Edit Mode — Inline Editing for reveal.js Presentations
   ============================================================
   Press E to toggle edit mode. Text elements become editable.
   Changes persist in localStorage and can be exported as
   edited HTML or markdown.

   Depends on: Reveal.js (initialized), edit-mode.css
   ============================================================ */

let editModeActive = false;
let dirty = false;

const EDITABLE_SELECTOR = '.reveal .slides section h1, .reveal .slides section h2, .reveal .slides section h3, .reveal .slides section h4, .reveal .slides section p, .reveal .slides section li, .reveal .slides section span';

function getStoragePrefix() {
  return `pres-edit:${document.title}`;
}

function getSlideIndex(el) {
  const section = el.closest('.reveal .slides > section');
  if (!section) return -1;
  return Array.from(document.querySelectorAll('.reveal .slides > section')).indexOf(section);
}

function getElementKey(el) {
  const section = el.closest('.reveal .slides > section');
  if (!section) return null;
  const slideIndex = getSlideIndex(el);
  const tag = el.tagName.toLowerCase();
  const siblings = Array.from(section.querySelectorAll(tag));
  const elIndex = siblings.indexOf(el);
  return `${getStoragePrefix()}:${slideIndex}:${tag}-${elIndex}`;
}

function isEditableTarget(el) {
  if (!el || !el.closest) return false;
  if (el.closest('.edit-toolbar')) return false;
  if (el.closest('aside.notes')) return false;
  return true;
}

function saveElement(el) {
  const key = getElementKey(el);
  if (key) {
    localStorage.setItem(key, el.innerHTML);
    setDirty(false);
  }
}

function loadSavedEdits() {
  const prefix = getStoragePrefix();
  const sections = document.querySelectorAll('.reveal .slides > section');

  sections.forEach((section, slideIndex) => {
    ['h1','h2','h3','h4','p','li','span'].forEach(tag => {
      const elements = section.querySelectorAll(tag);
      elements.forEach((el, elIndex) => {
        if (!isEditableTarget(el)) return;
        const key = `${prefix}:${slideIndex}:${tag}-${elIndex}`;
        const saved = localStorage.getItem(key);
        if (saved !== null) {
          el.innerHTML = saved;
        }
      });
    });
  });
}

function setDirty(isDirty) {
  dirty = isDirty;
  const toolbar = document.querySelector('.edit-toolbar');
  if (toolbar) {
    toolbar.setAttribute('data-dirty', isDirty ? 'true' : 'false');
  }
}

function createToolbar() {
  if (document.querySelector('.edit-toolbar')) return;

  const toolbar = document.createElement('div');
  toolbar.className = 'edit-toolbar';
  toolbar.innerHTML = `
    <span class="edit-toolbar-label">Edit Mode</span>
    <button data-action="save">Save</button>
    <button data-action="export-html">Download HTML</button>
    <button data-action="export-md">Download MD</button>
    <button data-action="reset">Reset</button>
    <button data-action="exit">Exit (E)</button>
  `;

  toolbar.addEventListener('click', (e) => {
    const action = e.target.dataset.action;
    if (action === 'save') saveAllEdits();
    if (action === 'export-html') exportEditedHTML();
    if (action === 'export-md') exportMarkdown();
    if (action === 'reset') resetEdits();
    if (action === 'exit') toggleEditMode();
  });

  document.body.appendChild(toolbar);
}

function saveAllEdits() {
  document.querySelectorAll('.reveal .slides [contenteditable="true"]').forEach(el => {
    if (isEditableTarget(el)) saveElement(el);
  });
  setDirty(false);
}

function toggleEditMode() {
  editModeActive = !editModeActive;
  const html = document.documentElement;

  if (editModeActive) {
    html.setAttribute('data-edit-mode', 'true');
    createToolbar();

    document.querySelectorAll(EDITABLE_SELECTOR).forEach(el => {
      if (isEditableTarget(el)) {
        el.contentEditable = 'true';
      }
    });

    // Disable reveal.js keyboard navigation while editing
    Reveal.configure({ keyboard: false });

  } else {
    // Save before exiting
    saveAllEdits();

    html.removeAttribute('data-edit-mode');

    document.querySelectorAll('[contenteditable="true"]').forEach(el => {
      el.removeAttribute('contenteditable');
    });

    // Re-enable reveal.js keyboard navigation
    Reveal.configure({ keyboard: true });
  }
}

function downloadFile(filename, content, mimeType) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

function exportEditedHTML() {
  // Clone the entire document
  const clone = document.documentElement.cloneNode(true);

  // Remove edit-mode artifacts
  clone.removeAttribute('data-edit-mode');

  // Remove toolbar
  const toolbar = clone.querySelector('.edit-toolbar');
  if (toolbar) toolbar.remove();

  // Remove contenteditable attributes
  clone.querySelectorAll('[contenteditable]').forEach(el => {
    el.removeAttribute('contenteditable');
  });

  // Remove edit-mode.css link
  clone.querySelectorAll('link[href*="edit-mode"]').forEach(el => el.remove());

  // Remove edit-mode.js and reveal-config.js script tags
  clone.querySelectorAll('script[src*="edit-mode"], script[src*="reveal-config"]').forEach(el => el.remove());

  // Find the inline script that calls initReveal and replace with direct Reveal.initialize
  clone.querySelectorAll('script').forEach(script => {
    if (script.textContent.includes('initReveal')) {
      script.textContent = `
  Reveal.initialize({
    width: 1200, height: 700, margin: 0.04, hash: true,
    transition: 'slide', transitionSpeed: 'default',
    backgroundTransition: 'fade', slideNumber: 'c/t',
    controls: true, progress: true, center: true,
    plugins: [RevealNotes]
  });`;
    }
  });

  const html = `<!DOCTYPE html>\n<html${clone.getAttribute('lang') ? ` lang="${clone.getAttribute('lang')}"` : ''}${clone.getAttribute('data-theme') ? ` data-theme="${clone.getAttribute('data-theme')}"` : ''}${clone.getAttribute('data-variant') ? ` data-variant="${clone.getAttribute('data-variant')}"` : ''}>\n${clone.innerHTML}\n</html>`;

  const title = document.title.replace(/[^a-zA-Z0-9-_ ]/g, '').replace(/\s+/g, '-').toLowerCase();
  downloadFile(`${title}-edited.html`, html, 'text/html');
}

function exportMarkdown() {
  const theme = document.documentElement.getAttribute('data-theme') || 'dark-tech';
  const variant = document.documentElement.getAttribute('data-variant') || '';
  const sections = document.querySelectorAll('.reveal .slides > section');

  let md = `---\ntitle: "${document.title}"\ntheme: ${theme}${variant ? `\nvariant: ${variant}` : ''}\nslides: ${sections.length}\ngenerated: ${new Date().toISOString().split('T')[0]}\n---\n`;

  sections.forEach((section, i) => {
    md += `\n---\n\n`;

    // Slide heading
    const h1 = section.querySelector('h1');
    const h2 = section.querySelector('h2');
    const heading = h1 || h2;
    if (heading) {
      md += `# Slide ${i + 1}: ${heading.textContent.trim()}\n\n`;
    } else {
      md += `# Slide ${i + 1}\n\n`;
    }

    // Section subtitle
    const subtitle = section.querySelector('.subtitle, .section-subtitle');
    if (subtitle) {
      md += `*${subtitle.textContent.trim()}*\n\n`;
    }

    // H3/H4 headings and content
    const contentEls = section.querySelectorAll('h3, h4, p, li');
    let inList = false;

    contentEls.forEach(el => {
      // Skip elements inside notes, toolbar, or subtitle already captured
      if (el.closest('aside.notes') || el.closest('.edit-toolbar')) return;
      if (el === subtitle) return;

      const tag = el.tagName.toLowerCase();
      const text = el.textContent.trim();
      if (!text) return;

      if (tag === 'h3') {
        if (inList) { md += '\n'; inList = false; }
        md += `### ${text}\n\n`;
      } else if (tag === 'h4') {
        if (inList) { md += '\n'; inList = false; }
        md += `#### ${text}\n\n`;
      } else if (tag === 'li') {
        md += `- ${text}\n`;
        inList = true;
      } else if (tag === 'p') {
        if (inList) { md += '\n'; inList = false; }
        // Skip if it's a duplicate of heading subtitle
        if (el.classList.contains('subtitle') || el.classList.contains('section-subtitle')) return;
        md += `${text}\n\n`;
      }
    });

    if (inList) md += '\n';

    // Speaker notes
    const notes = section.querySelector('aside.notes');
    if (notes) {
      md += `> **Speaker notes:** ${notes.textContent.trim()}\n`;
    }
  });

  const title = document.title.replace(/[^a-zA-Z0-9-_ ]/g, '').replace(/\s+/g, '-').toLowerCase();
  downloadFile(`${title}.md`, md.trim() + '\n', 'text/markdown');
}

function resetEdits() {
  if (!confirm('Reset all edits? This cannot be undone.')) return;

  const prefix = getStoragePrefix();
  const keysToRemove = [];

  for (let i = 0; i < localStorage.length; i++) {
    const key = localStorage.key(i);
    if (key && key.startsWith(prefix)) {
      keysToRemove.push(key);
    }
  }

  keysToRemove.forEach(key => localStorage.removeItem(key));
  location.reload();
}

function initEditMode() {
  // Load any previously saved edits
  loadSavedEdits();

  // Register keyboard listener
  document.addEventListener('keydown', (e) => {
    // Don't toggle if user is editing text
    if (document.activeElement && document.activeElement.isContentEditable) {
      // But still handle save shortcuts while editing
      if ((e.metaKey || e.ctrlKey) && e.key === 's') {
        e.preventDefault();
        saveAllEdits();
        return;
      }
      return;
    }

    // E key: toggle edit mode
    if (e.key === 'e' || e.key === 'E') {
      if (!e.metaKey && !e.ctrlKey && !e.altKey) {
        e.preventDefault();
        toggleEditMode();
        return;
      }
    }

    // Cmd/Ctrl+S: save
    if ((e.metaKey || e.ctrlKey) && e.key === 's') {
      e.preventDefault();
      saveAllEdits();
    }

    // Cmd/Ctrl+Shift+E: export HTML
    if ((e.metaKey || e.ctrlKey) && e.shiftKey && (e.key === 'e' || e.key === 'E')) {
      e.preventDefault();
      exportEditedHTML();
    }

    // Cmd/Ctrl+Shift+M: export markdown
    if ((e.metaKey || e.ctrlKey) && e.shiftKey && (e.key === 'm' || e.key === 'M')) {
      e.preventDefault();
      exportMarkdown();
    }
  });

  // Listen for input events on editable elements to mark dirty
  document.addEventListener('input', (e) => {
    if (e.target.isContentEditable && isEditableTarget(e.target)) {
      setDirty(true);
    }
  });

  // Auto-save on blur of editable elements
  document.addEventListener('blur', (e) => {
    if (e.target.isContentEditable && isEditableTarget(e.target)) {
      saveElement(e.target);
    }
  }, true);
}

// Expose globals
window.initEditMode = initEditMode;
window.toggleEditMode = toggleEditMode;
window.exportEditedHTML = exportEditedHTML;
window.exportMarkdown = exportMarkdown;
window.resetEdits = resetEdits;
