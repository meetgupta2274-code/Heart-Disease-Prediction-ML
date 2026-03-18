/**
 * history.js — Prediction History via localStorage.
 *
 * Storage key: 'cardioscan_history'
 * Format: JSON array of PredictionRecord (newest first)
 *
 * @typedef {{
 *   id: string,
 *   timestamp: string,
 *   prediction: number,
 *   label: string,
 *   inputs: Object.<string, string>,
 *   summary: Array.<{label: string, value: string}>
 * }} PredictionRecord
 */

(function () {
  'use strict';

  /** @const {string} */
  const STORAGE_KEY = 'cardioscan_history';

  /** @const {number} Maximum records to keep in localStorage. */
  const MAX_RECORDS = 50;

  // ---------------------------------------------------------------------------
  // Storage helpers
  // ---------------------------------------------------------------------------

  /**
   * Loads all prediction records from localStorage.
   * @return {Array.<PredictionRecord>}
   */
  function loadHistory() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch (e) {
      console.error('[CardioScan] Failed to parse history from localStorage:', e);
      return [];
    }
  }

  /**
   * Persists the records array to localStorage.
   * @param {Array.<PredictionRecord>} records
   */
  function saveHistory(records) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(records));
    } catch (e) {
      console.error('[CardioScan] Failed to save history to localStorage:', e);
    }
  }

  /**
   * Prepends a new record to the history, capping at MAX_RECORDS.
   * @param {PredictionRecord} record
   */
  function addRecord(record) {
    const records = loadHistory();
    records.unshift(record); // newest first
    if (records.length > MAX_RECORDS) {
      records.splice(MAX_RECORDS);
    }
    saveHistory(records);
  }

  /**
   * Removes a single record by id.
   * @param {string} id
   */
  function deleteRecord(id) {
    const records = loadHistory().filter(function (r) { return r.id !== id; });
    saveHistory(records);
    renderPanel();
  }

  /**
   * Clears all history records.
   */
  function clearHistory() {
    localStorage.removeItem(STORAGE_KEY);
    renderPanel();
  }

  // ---------------------------------------------------------------------------
  // Unique ID helper
  // ---------------------------------------------------------------------------

  /**
   * Generates a simple unique ID using timestamp + random suffix.
   * @return {string}
   */
  function generateId() {
    return Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 8);
  }

  // ---------------------------------------------------------------------------
  // Save prediction on result page
  // ---------------------------------------------------------------------------

  /**
   * Reads the embedded prediction data from the result page (if present) and
   * saves it to localStorage. The data is embedded by Flask as:
   *   <script id="prediction-data" type="application/json">...</script>
   */
  function maybeSavePrediction() {
    const dataEl = document.getElementById('prediction-data');
    if (!dataEl) return; // Not on the result page.

    let data;
    try {
      data = JSON.parse(dataEl.textContent);
    } catch (e) {
      console.error('[CardioScan] Could not parse embedded prediction data:', e);
      return;
    }

    // Guard: avoid duplicate saves on page refresh.
    const existing = loadHistory();
    if (existing.length > 0 && existing[0].timestamp === data.timestamp) {
      return;
    }

    /** @type {PredictionRecord} */
    const record = {
      id: generateId(),
      timestamp: data.timestamp,
      prediction: data.prediction,
      label: data.label,
      inputs: data.inputs,
      summary: data.summary,
    };

    addRecord(record);
  }

  // ---------------------------------------------------------------------------
  // Panel rendering
  // ---------------------------------------------------------------------------

  /**
   * Formats an ISO timestamp into a human-readable string.
   * @param {string} isoString
   * @return {string}
   */
  function formatTimestamp(isoString) {
    try {
      const d = new Date(isoString);
      return d.toLocaleString(undefined, {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch (e) {
      return isoString;
    }
  }

  /**
   * Builds the HTML string for a single history record card.
   * @param {PredictionRecord} record
   * @return {string}
   */
  function buildRecordHTML(record) {
    const isRisk = record.prediction === 1;
    const badgeClass = isRisk ? 'history-badge--danger' : 'history-badge--success';
    const iconClass = isRisk ? 'ph-warning-octagon' : 'ph-check-circle';
    const badgeText = isRisk ? 'High Risk' : 'Low Risk';

    // Show a subset of key inputs for the card preview.
    const age    = record.inputs['age'] || '—';
    const sex    = record.inputs['sex'] === '1' ? 'Male' : 'Female';
    const chol   = record.inputs['chol'] || '—';
    const thalach = record.inputs['thalach'] || '—';

    return [
      '<div class="history-item" data-id="' + escapeAttr(record.id) + '">',
      '  <div class="history-item-header">',
      '    <span class="history-badge ' + badgeClass + '">',
      '      <i class="ph ' + iconClass + '" aria-hidden="true"></i>',
      '      ' + escapeHTML(badgeText),
      '    </span>',
      '    <button',
      '      class="history-delete-btn"',
      '      data-id="' + escapeAttr(record.id) + '"',
      '      title="Remove this record"',
      '      aria-label="Remove prediction record from ' + escapeAttr(formatTimestamp(record.timestamp)) + '"',
      '    >',
      '      <i class="ph ph-x" aria-hidden="true"></i>',
      '    </button>',
      '  </div>',
      '  <p class="history-item-time">',
      '    <i class="ph ph-clock" aria-hidden="true"></i>',
      '    ' + escapeHTML(formatTimestamp(record.timestamp)),
      '  </p>',
      '  <div class="history-item-stats">',
      '    <span class="history-stat"><span class="history-stat-label">Age</span> ' + escapeHTML(age) + '</span>',
      '    <span class="history-stat"><span class="history-stat-label">Sex</span> ' + escapeHTML(sex) + '</span>',
      '    <span class="history-stat"><span class="history-stat-label">Chol</span> ' + escapeHTML(chol) + '</span>',
      '    <span class="history-stat"><span class="history-stat-label">MaxHR</span> ' + escapeHTML(thalach) + '</span>',
      '  </div>',
      '</div>',
    ].join('\n');
  }

  /**
   * Renders the full history panel content.
   * Called on panel open and after any mutation (delete/clear).
   */
  function renderPanel() {
    const listEl = document.getElementById('history-list');
    const countEl = document.getElementById('history-count');
    if (!listEl) return;

    const records = loadHistory();

    if (countEl) {
      countEl.textContent = records.length > 0 ? String(records.length) : '';
    }

    // Update badge on hamburger button.
    const badge = document.getElementById('history-badge');
    if (badge) {
      if (records.length > 0) {
        badge.textContent = String(records.length);
        badge.hidden = false;
      } else {
        badge.hidden = true;
      }
    }

    if (records.length === 0) {
      listEl.innerHTML = [
        '<div class="history-empty">',
        '  <i class="ph ph-clock-clockwise history-empty-icon" aria-hidden="true"></i>',
        '  <p class="history-empty-text">No predictions yet.</p>',
        '  <p class="history-empty-hint">Run a prediction and it will appear here.</p>',
        '</div>',
      ].join('\n');
      return;
    }

    listEl.innerHTML = records.map(buildRecordHTML).join('\n');

    // Attach delete button listeners.
    listEl.querySelectorAll('.history-delete-btn').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        const id = btn.dataset.id;
        if (id) deleteRecord(id);
      });
    });
  }

  // ---------------------------------------------------------------------------
  // Escape helpers (no XSS from stored data)
  // ---------------------------------------------------------------------------

  /**
   * @param {string} str
   * @return {string}
   */
  function escapeHTML(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /**
   * @param {string} str
   * @return {string}
   */
  function escapeAttr(str) {
    return String(str).replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  // ---------------------------------------------------------------------------
  // Panel toggle
  // ---------------------------------------------------------------------------

  /**
   * Opens the history sidebar.
   */
  function openPanel() {
    const panel   = document.getElementById('history-panel');
    const overlay = document.getElementById('history-overlay');
    const toggle  = document.getElementById('history-toggle');

    if (!panel) return;

    renderPanel();
    panel.classList.add('history-panel--open');
    panel.setAttribute('aria-hidden', 'false');
    if (overlay) overlay.classList.add('history-overlay--visible');
    if (toggle) toggle.setAttribute('aria-expanded', 'true');

    // Move focus into panel for accessibility.
    const closeBtn = document.getElementById('history-panel-close');
    if (closeBtn) closeBtn.focus();

    document.body.classList.add('panel-open');
  }

  /**
   * Closes the history sidebar.
   */
  function closePanel() {
    const panel   = document.getElementById('history-panel');
    const overlay = document.getElementById('history-overlay');
    const toggle  = document.getElementById('history-toggle');

    if (!panel) return;

    panel.classList.remove('history-panel--open');
    panel.setAttribute('aria-hidden', 'true');
    if (overlay) overlay.classList.remove('history-overlay--visible');
    if (toggle) {
      toggle.setAttribute('aria-expanded', 'false');
      toggle.focus();
    }

    document.body.classList.remove('panel-open');
  }

  // ---------------------------------------------------------------------------
  // Initialise
  // ---------------------------------------------------------------------------

  function init() {
    // 1. Save prediction data if we are on the result page.
    maybeSavePrediction();

    // 2. Initial badge render (reflects existing records).
    renderPanel();

    // 3. Wire up toggle button.
    const toggle = document.getElementById('history-toggle');
    if (toggle) {
      toggle.addEventListener('click', function () {
        const panel = document.getElementById('history-panel');
        if (panel && panel.classList.contains('history-panel--open')) {
          closePanel();
        } else {
          openPanel();
        }
      });
    }

    // 4. Wire up close button inside panel.
    const closeBtn = document.getElementById('history-panel-close');
    if (closeBtn) {
      closeBtn.addEventListener('click', closePanel);
    }

    // 5. Close on overlay click.
    const overlay = document.getElementById('history-overlay');
    if (overlay) {
      overlay.addEventListener('click', closePanel);
    }

    // 6. Close on Escape key.
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        const panel = document.getElementById('history-panel');
        if (panel && panel.classList.contains('history-panel--open')) {
          closePanel();
        }
      }
    });

    // 7. Wire up clear-all button.
    const clearBtn = document.getElementById('history-clear-btn');
    if (clearBtn) {
      clearBtn.addEventListener('click', function () {
        if (window.confirm('Clear all prediction history from this browser? This cannot be undone.')) {
          clearHistory();
        }
      });
    }
  }

  // Run after DOM is ready.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
