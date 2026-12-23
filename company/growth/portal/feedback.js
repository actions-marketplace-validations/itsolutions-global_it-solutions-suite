/**
 * Privacy-First Feedback & Diagnostic Sentinel
 * IT Solutions Global Corporation
 *
 * Strict Privacy Guarantee:
 * Never transmits document, .env, SQL schema, contract, or invoice text.
 * Only transmits metadata: tool name, character count, findings count,
 * optional user comment, and diagnostic error stack traces.
 */

(function () {
  'use strict';

  let currentSentiment = null;
  const activeToolName = (document.title.split('|')[0] || 'IT Solutions Studio').trim();
  const pathname = (window.location && window.location.pathname) ? window.location.pathname.toLowerCase() : '/';
  const IS_DEV_SECURITY_TOOL = /\/(env-diff-sanitizer|csp-security-headers-auditor|sql-pii-guard|secret-scanner|sbom-generator|oss-license-checker|ci-security-gate-generator)/.test(pathname);

  function getModalOptionsHtml() {
    if (IS_DEV_SECURITY_TOOL) {
      return `
        <option value="useful">👍 It worked great / saved me time</option>
        <option value="missed_pattern">🔍 Missed a secret pattern, header, or PII column</option>
        <option value="export_format">📦 Request export format (Zod, K8s, Terraform, CI, etc.)</option>
        <option value="bug">🐛 Bug or browser parsing issue</option>
        <option value="feature_request">💡 Feature suggestion</option>
        <option value="other">💬 Other thought</option>
      `;
    }
    return `
      <option value="useful">👍 It worked great / found it useful</option>
      <option value="missed_clause">⚖️ Missed a contract clause or risk</option>
      <option value="invoice_parser_error">🧾 Invoice table / total not parsed</option>
      <option value="bug">🐛 Bug or browser error</option>
      <option value="feature_request">💡 Feature suggestion</option>
      <option value="other">💬 Other thought</option>
    `;
  }

  function getModalPlaceholder() {
    if (IS_DEV_SECURITY_TOOL) {
      return 'e.g. Support Docker Compose multiline values, add K8s Secret YAML export, or flag a missing PII column name... (never paste real secrets)';
    }
    return "e.g. My NDA had a 3-year non-compete that wasn't flagged, or the CSV export missed invoice tax lines...";
  }

  // 1. Send Feedback to Backend API (persisted in private Vercel Blob) or local fallback
  async function dispatchFeedback(payload) {
    payload.url = (window.location.href || '').split('#')[0];
    payload.timestamp = new Date().toISOString();
    payload.userAgent = navigator.userAgent;

    try {
      const resp = await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (resp.ok) {
        return { success: true };
      }
    } catch (err) {
      console.warn('Feedback API offline, using fallback logging.', err);
    }

    try {
      const stored = JSON.parse(localStorage.getItem('itsolutions_feedback_queue') || '[]');
      stored.push(payload);
      localStorage.setItem('itsolutions_feedback_queue', JSON.stringify(stored.slice(-30)));
    } catch (_) {}

    return { success: true, fallback: true };
  }

  // 2. In-Result Sentiment Handlers (👍 / 👎)
  window.submitSentiment = function (sentiment, findingsCount, textLength) {
    currentSentiment = sentiment;

    document.querySelectorAll('.feedback-thumbs-up').forEach(btn => btn.classList.toggle('active-positive', sentiment === 'positive'));
    document.querySelectorAll('.feedback-thumbs-down').forEach(btn => btn.classList.toggle('active-negative', sentiment === 'negative'));

    const drawer = document.getElementById('feedbackCommentDrawer');
    const thankYou = document.getElementById('feedbackThankYou');
    if (drawer) drawer.style.display = 'block';
    if (thankYou) thankYou.style.display = 'none';

    dispatchFeedback({
      type: 'sentiment',
      tool: activeToolName,
      sentiment: sentiment,
      findings_count: findingsCount !== undefined ? findingsCount : null,
      text_length: textLength !== undefined ? textLength : null
    });
  };

  window.submitDetailedFeedback = function () {
    const input = document.getElementById('feedbackCommentText');
    const comment = input ? input.value.trim() : '';
    const drawer = document.getElementById('feedbackCommentDrawer');
    const thankYou = document.getElementById('feedbackThankYou');

    if (comment) {
      dispatchFeedback({
        type: 'user_comment',
        tool: activeToolName,
        sentiment: currentSentiment || 'neutral',
        comment: comment
      });
      if (input) input.value = '';
    }

    if (drawer) drawer.style.display = 'none';
    if (thankYou) thankYou.style.display = 'block';
  };

  window.skipFeedbackComment = function () {
    const drawer = document.getElementById('feedbackCommentDrawer');
    const thankYou = document.getElementById('feedbackThankYou');
    if (drawer) drawer.style.display = 'none';
    if (thankYou) thankYou.style.display = 'block';
  };

  // 3. Zero-Match Auto Detection (Heuristic Failure)
  window.checkZeroMatch = function (containerId, textLength, findingsCount) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const existing = container.querySelector('.zero-match-banner');
    if (existing) existing.remove();

    if (textLength > 150 && findingsCount === 0) {
      const banner = document.createElement('div');
      banner.className = 'zero-match-banner';
      banner.innerHTML = `
        <strong>🔍 No clauses or items detected</strong>
        <p>If this document is an active contract or structured invoice, our rules may not recognize this specific format yet.</p>
        <button class="feedback-btn" style="background: rgba(245, 158, 11, 0.2); border-color: #f59e0b; color: #fef3c7;" onclick="window.openFeedbackModal('Unrecognized document format (0 findings on ${textLength} chars)')">
          Tell us the document format so we can add coverage
        </button>
      `;
      container.prepend(banner);

      dispatchFeedback({
        type: 'zero_match_auto_alert',
        tool: activeToolName,
        text_length: textLength,
        findings_count: 0
      });
    }
  };

  // 4. Global Uncaught Exception Sentinel
  window.addEventListener('error', function (event) {
    dispatchFeedback({
      type: 'javascript_error',
      tool: activeToolName,
      message: event.message,
      filename: event.filename,
      lineno: event.lineno,
      colno: event.colno,
      stack: event.error ? event.error.stack : null
    });

    showErrorToast('A browser parsing error occurred. The team has been notified.');
  });

  window.addEventListener('unhandledrejection', function (event) {
    dispatchFeedback({
      type: 'unhandled_promise_rejection',
      tool: activeToolName,
      reason: String(event.reason)
    });
  });

  // 4b. Modern Non-Blocking Toast System
  window.showToast = function (message, type = 'info') {
    let container = document.getElementById('appToastContainer');
    if (!container) {
      container = document.createElement('div');
      container.id = 'appToastContainer';
      container.className = 'app-toast-container';
      document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    const isSuccess = type === 'success' || message.includes('✔') || message.includes('copied');
    const isWarn = type === 'warning' || message.includes('⚠️') || message.includes('Please');
    toast.className = `app-toast-item ${isSuccess ? 'success' : isWarn ? 'warning' : ''}`;

    const icon = isSuccess ? '✔' : isWarn ? '⚠️' : '📋';
    const cleanMsg = message.replace(/^✔\s*/, '').replace(/^⚠️\s*/, '');
    toast.innerHTML = `<span style="font-size: 15px;">${icon}</span> <span>${cleanMsg}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
      toast.classList.add('fade-out');
      setTimeout(() => {
        if (toast.parentElement) toast.remove();
        if (container.children.length === 0) container.remove();
      }, 300);
    }, 3400);
  };

  window.alert = function (msg) {
    window.showToast(msg);
  };

  function showErrorToast(msg) {
    let toast = document.getElementById('globalErrorToast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'globalErrorToast';
      toast.className = 'error-toast-banner';
      document.body.appendChild(toast);
    }
    toast.innerHTML = `<span>⚠️ ${msg}</span> <button class="feedback-btn-secondary" style="color:#fff; border-color:rgba(255,255,255,0.4);" onclick="this.parentElement.remove()">Dismiss</button>`;
    setTimeout(() => { if (toast && toast.parentElement) toast.remove(); }, 6000);
  }

  // 5. Floating Feedback Pill, Reusable Modal (NO page reload!), and Inline Micro-Feedback Bar
  function buildModalFormHtml() {
    return `
      <div class="feedback-modal-content">
        <button class="feedback-close-btn" onclick="window.closeFeedbackModal()" aria-label="Close Feedback Form">&times;</button>
        <div class="feedback-modal-title">Help Shape IT Solutions Studio</div>
        <div class="feedback-modal-subtitle">Tell us what worked, what pattern was missed, or what format to add next.</div>

        <div id="feedbackModalFormView">
          <div style="margin-bottom: 12px;">
            <label for="modalFeedbackCategory" style="display:block; font-size:11px; color:#94a3b8; margin-bottom:4px;">Category</label>
            <select id="modalFeedbackCategory" style="width:100%; background:#1e293b; border:1px solid #334155; color:#fff; border-radius:6px; padding:6px 8px; font-size:12px;">
              ${getModalOptionsHtml()}
            </select>
          </div>

          <div style="margin-bottom: 14px;">
            <label for="modalFeedbackBody" style="display:block; font-size:11px; color:#94a3b8; margin-bottom:4px;">Your Feedback</label>
            <textarea id="modalFeedbackBody" class="feedback-input" placeholder="${getModalPlaceholder()}" style="min-height:92px;"></textarea>
          </div>

          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
            <span style="font-size:10px; color:#64748b;">🔒 100% Private &bull; Zero document uploads</span>
            <div style="display:flex; gap:8px;">
              <button type="button" class="feedback-btn-secondary" onclick="window.closeFeedbackModal()">Cancel</button>
              <button type="button" class="feedback-btn-primary" onclick="window.submitModalFeedback()">Send Feedback</button>
            </div>
          </div>
        </div>

        <div id="feedbackModalThankYouView" style="display:none; text-align:center; padding:24px 12px;">
          <div style="font-size:34px; margin-bottom:10px;">🙌</div>
          <div class="feedback-modal-title">Feedback Saved!</div>
          <p style="font-size:12px; color:#94a3b8; margin:8px 0 18px 0;">Thank you — your report is stored safely and reviewed to improve rule coverage. Your current work stays untouched.</p>
          <button type="button" class="feedback-btn-primary" onclick="window.closeFeedbackModal()">Back to Tool</button>
        </div>
      </div>
    `;
  }

  function injectInlineMicroFeedbackBar() {
    if (document.getElementById('inlineMicroFeedbackBar')) return;
    const stack = document.querySelector('.tab-panels-stack');
    if (!stack || !stack.parentElement) return;

    const bar = document.createElement('div');
    bar.id = 'inlineMicroFeedbackBar';
    bar.style.cssText = 'margin-top:16px;padding:12px 14px;border-radius:12px;background:rgba(15,23,42,0.72);border:1px solid rgba(148,163,184,0.22);display:flex;flex-direction:column;gap:8px;';
    bar.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;font-size:0.83rem;color:#cbd5e1;">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <span style="font-weight:700;color:#e2e8f0;">Was this useful?</span>
          <button type="button" class="feedback-btn feedback-thumbs-up" style="padding:4px 10px;font-size:0.78rem;" onclick="window.submitSentiment('positive')">👍 Yes</button>
          <button type="button" class="feedback-btn feedback-thumbs-down" style="padding:4px 10px;font-size:0.78rem;" onclick="window.submitSentiment('negative')">👎 Needs work</button>
        </div>
        <button type="button" class="feedback-btn-secondary" style="font-size:0.78rem;padding:4px 10px;" onclick="window.openFeedbackModal('')">Request a rule or format &rarr;</button>
      </div>
      <div id="feedbackCommentDrawer" style="display:none;gap:8px;align-items:center;flex-wrap:wrap;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;width:100%;">
          <input id="feedbackCommentText" type="text" placeholder="Optional: what should we improve? (no secrets please)" style="flex:1;min-width:200px;background:#050811;color:#f8fafc;border:1px solid rgba(148,163,184,0.35);border-radius:8px;padding:6px 10px;font-size:0.8rem;">
          <button type="button" class="feedback-btn-primary" style="padding:6px 12px;font-size:0.78rem;" onclick="window.submitDetailedFeedback()">Send</button>
          <button type="button" class="feedback-btn-secondary" style="padding:6px 10px;font-size:0.78rem;" onclick="window.skipFeedbackComment()">Skip</button>
        </div>
      </div>
      <div id="feedbackThankYou" style="display:none;font-size:0.8rem;color:#34d399;font-weight:600;">Saved — thank you for helping improve this tool!</div>
    `;
    stack.insertAdjacentElement('afterend', bar);
  }

  function injectFloatingWidget() {
    const pill = document.createElement('button');
    pill.id = 'floatingFeedbackBtn';
    pill.className = 'floating-feedback-pill';
    pill.innerHTML = `<span>💬</span> <span>Feedback</span>`;
    pill.setAttribute('aria-label', 'Open Feedback Form');
    pill.onclick = () => window.openFeedbackModal();
    document.body.appendChild(pill);

    const modal = document.createElement('div');
    modal.className = 'feedback-modal-backdrop';
    modal.id = 'globalFeedbackModal';
    modal.innerHTML = buildModalFormHtml();
    document.body.appendChild(modal);

    injectInlineMicroFeedbackBar();
  }

  window.openFeedbackModal = function (prefillNote) {
    const modal = document.getElementById('globalFeedbackModal');
    if (!modal) return;
    const formView = document.getElementById('feedbackModalFormView');
    const thankView = document.getElementById('feedbackModalThankYouView');
    if (formView) formView.style.display = 'block';
    if (thankView) thankView.style.display = 'none';
    const body = document.getElementById('modalFeedbackBody');
    if (body) {
      body.value = typeof prefillNote === 'string' ? prefillNote : '';
    }
    modal.style.display = 'flex';
  };

  window.closeFeedbackModal = function () {
    const modal = document.getElementById('globalFeedbackModal');
    if (modal) modal.style.display = 'none';
  };

  window.submitModalFeedback = function () {
    const cat = document.getElementById('modalFeedbackCategory')?.value || 'general';
    const bodyEl = document.getElementById('modalFeedbackBody');
    const body = bodyEl ? bodyEl.value.trim() : '';
    if (!body) {
      window.showToast('Please enter a brief note so our team knows what to improve.', 'warning');
      return;
    }

    dispatchFeedback({
      type: 'user_raised_modal_feedback',
      tool: activeToolName,
      category: cat,
      comment: body
    });

    if (bodyEl) bodyEl.value = '';
    const formView = document.getElementById('feedbackModalFormView');
    const thankView = document.getElementById('feedbackModalThankYouView');
    if (formView) formView.style.display = 'none';
    if (thankView) thankView.style.display = 'block';
  };

  // Lightweight, privacy-safe tool-run & export counter (never reads inputs or documents)
  const _lastEventAt = Object.create(null);
  function trackToolEvent(action) {
    try {
      const tool = (window.location && window.location.pathname) ? window.location.pathname : '/';
      const key = tool + '|' + action;
      const now = Date.now();
      if (_lastEventAt[key] && (now - _lastEventAt[key]) < 2000) return;
      _lastEventAt[key] = now;
      const payload = JSON.stringify({ tool, action });
      if (navigator.sendBeacon) {
        navigator.sendBeacon('/api/event', new Blob([payload], { type: 'application/json' }));
      } else {
        fetch('/api/event', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: payload,
          keepalive: true
        }).catch(() => {});
      }
    } catch (_) {}
  }

  document.addEventListener('click', (e) => {
    const btn = e.target && e.target.closest ? e.target.closest('button, [role="button"]') : null;
    if (!btn) return;
    if (btn.closest('#globalFeedbackModal, #floatingFeedbackBtn, #inlineMicroFeedbackBar') || /feedback-/i.test(btn.className || '')) {
      return;
    }
    const label = ((btn.id || '') + ' ' + (btn.textContent || '')).trim();
    if (!/scan|generate|analyz|calculat|download|export|copy|print|audit|extract|check|diff|sanitize|redline|draft|compare/i.test(label)) {
      return;
    }
    let action = 'run_tool';
    if (/sample/i.test(label)) {
      action = 'sample';
    } else if (/download|export/i.test(label)) {
      action = 'export_download';
    } else if (/copy/i.test(label)) {
      action = 'copy_output';
    } else if (/print/i.test(label)) {
      action = 'print_pdf';
    }
    trackToolEvent(action);
  }, { passive: true });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', injectFloatingWidget);
  } else {
    injectFloatingWidget();
  }
})();
