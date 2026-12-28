/** What an owner does with a saved element on "My models and experiments". A button names its `data-action`, submit, withdraw, share, unshare or delete, and its card the element's sharing entry (`data-share-id`); each calls `/my/models/<id>/<action>` (controllers/portal.py). */
(function () {
  'use strict';

  async function rpc(url, params) {
    const resp = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ jsonrpc: '2.0', method: 'call', params: params || {} }),
    });
    const body = await resp.json();
    return body.result || { success: false, error: 'no response' };
  }

  function setBusy(btn, busy) {
    btn.disabled = busy;
    btn.classList.toggle('disabled', busy);
  }

  // Render a validation report (list of failed/skipped checks) as readable text.
  function formatReport(report) {
    if (!report || !Array.isArray(report.checks)) return '';
    const lines = report.checks
      .filter(function (c) { return !c.ok || c.skipped; })
      .map(function (c) {
        const mark = c.skipped ? '•' : '✗';
        return mark + ' ' + (c.label || c.id) + ': ' + (c.detail || '');
      });
    return lines.join('\n');
  }

  async function onSubmit(btn) {
    const id = btn.closest('[data-share-id]').dataset.shareId;
    setBusy(btn, true);
    const res = await rpc('/my/models/' + id + '/submit', {});
    if (res.success) {
      window.alert(res.message || 'Submitted for peer review.');
      window.location.reload();
    } else {
      setBusy(btn, false);
      const detail = formatReport(res.report);
      window.alert(
        (res.message || 'Could not submit.') + (detail ? '\n\n' + detail : ''));
    }
  }

  async function onWithdraw(btn) {
    const { shareId: id, name } = btn.closest('[data-share-id]').dataset;
    if (!window.confirm('Take ' + name + ' back? It becomes a private draft again.')) return;
    setBusy(btn, true);
    const res = await rpc('/my/models/' + id + '/withdraw', {});
    if (res.success) window.location.reload();
    else { setBusy(btn, false); window.alert('Could not withdraw: ' + (res.error || 'unknown error')); }
  }

  async function onShare(btn) {
    const id = btn.closest('[data-share-id]').dataset.shareId;
    const login = window.prompt('Share with which colleague?\nEnter their account login or email:');
    if (!login) return;
    setBusy(btn, true);
    const res = await rpc('/my/models/' + id + '/share', { login: login });
    if (res.success) window.location.reload();
    else { setBusy(btn, false); window.alert('Could not share: ' + (res.error || 'unknown error')); }
  }

  async function onUnshare(btn) {
    const id = btn.closest('[data-share-id]').dataset.shareId;
    const userId = btn.dataset.userId;
    setBusy(btn, true);
    const res = await rpc('/my/models/' + id + '/unshare', { user_id: userId });
    if (res.success) window.location.reload();
    else { setBusy(btn, false); window.alert('Could not remove: ' + (res.error || 'unknown error')); }
  }

  async function onDelete(btn) {
    const { shareId: id, name } = btn.closest('[data-share-id]').dataset;
    if (!window.confirm('Delete ' + name + '? This cannot be undone.')) return;
    setBusy(btn, true);
    const res = await rpc('/my/models/' + id + '/delete', {});
    if (res.success) window.location.reload();
    else { setBusy(btn, false); window.alert('Could not delete: ' + (res.error || 'unknown error')); }
  }

  const HANDLERS = {
    submit: onSubmit,
    withdraw: onWithdraw,
    share: onShare,
    unshare: onUnshare,
    delete: onDelete,
  };

  document.addEventListener('click', function (ev) {
    const btn = ev.target.closest('[data-action]');
    if (!btn) return;
    const handler = HANDLERS[btn.dataset.action];
    if (!handler) return;
    ev.preventDefault();
    handler(btn);
  });
})();
