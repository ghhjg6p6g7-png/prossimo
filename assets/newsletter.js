/* Anmeldefenster für The Prossimo Brief. Keine Cookies, kein Tracking, keine Fremdskripte.
   Sendet nur, wenn newsletter-config.js enabled, endpoint UND doubleOptIn gesetzt hat. */
(function () {
  'use strict';
  var dlg = document.getElementById('brief'); if (!dlg || !dlg.showModal) return;
  var cfg = window.PROSSIMO_BRIEF || {};
  var on = cfg.enabled === true && cfg.doubleOptIn === true && !!(cfg.endpoint || '').trim() && !!(cfg.provider || '').trim();
  var form = dlg.querySelector('form'), mail = form.querySelector('[type=email]'), ok = form.querySelector('[type=checkbox]'),
      btn = form.querySelector('[type=submit]'), msg = form.querySelector('.br-msg'), busy = false;

  [].forEach.call(document.querySelectorAll('[data-brief]'), function (b) {
    b.hidden = false;
    b.addEventListener('click', function () { if (b.getAttribute('aria-disabled') !== 'true') dlg.showModal(); });
  });
  dlg.querySelector('.br-x').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });

  if (!on) return;
  mail.disabled = ok.disabled = btn.disabled = false;
  btn.textContent = btn.getAttribute('data-on');
  [].forEach.call(document.querySelectorAll('[data-brief], .br [type=submit]'), function (b) { b.removeAttribute('aria-disabled'); });
  [].forEach.call(document.querySelectorAll('.br-open'), function (b) { b.textContent = b.getAttribute('data-on'); });
  dlg.querySelector('.br-provider').textContent = cfg.provider;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (busy) return;
    if (!mail.value || !mail.checkValidity() || !ok.checked) { msg.textContent = form.getAttribute('data-req'); return; }
    busy = true; btn.disabled = true; msg.textContent = '';
    fetch(cfg.endpoint.trim(), { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: mail.value.trim(), lang: document.documentElement.lang, consent: true }) })
      .then(function (r) { if (!r.ok) throw 0; msg.textContent = form.getAttribute('data-ok'); form.reset(); })
      .catch(function () { msg.textContent = form.getAttribute('data-err'); })
      .then(function () { busy = false; btn.disabled = false; });
  });
})();
