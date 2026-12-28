/* Anmeldefenster für den Prossimo Tech Blog Newsletter. Keine Cookies, kein Tracking, keine Fremdskripte.
   Sendet nur, wenn newsletter-config.js enabled, doubleOptIn UND eine Adresse für die Seitensprache gesetzt hat. */
(function () {
  'use strict';
  var dlg = document.getElementById('brief'); if (!dlg || !dlg.showModal) return;
  var cfg = window.PROSSIMO_BRIEF || {};
  var lang = document.documentElement.lang, endpoint = ((cfg.endpoints || {})[lang] || '').trim();
  var on = cfg.enabled === true && cfg.doubleOptIn === true && !!endpoint;
  var form = dlg.querySelector('form'), mail = form.querySelector('[type=email]'), vn = form.querySelector('#brief-name'), ok = form.querySelector('[type=checkbox]'),
      btn = form.querySelector('[type=submit]'), msg = form.querySelector('.br-msg'), busy = false;

  [].forEach.call(document.querySelectorAll('[data-brief]'), function (b) {
    b.hidden = false;
    b.addEventListener('click', function () { if (b.getAttribute('aria-disabled') !== 'true') dlg.showModal(); });
  });
  dlg.querySelector('.br-x').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });

  if (!on) return;
  mail.disabled = ok.disabled = btn.disabled = false; if (vn) vn.disabled = false;
  btn.textContent = btn.getAttribute('data-on');
  [].forEach.call(document.querySelectorAll('[data-brief], .br [type=submit]'), function (b) { b.removeAttribute('aria-disabled'); });
  [].forEach.call(document.querySelectorAll('.br-open'), function (b) { b.textContent = b.getAttribute('data-on'); });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (busy) return;
    if (!mail.value || !mail.checkValidity() || !ok.checked) { msg.textContent = form.getAttribute('data-req'); return; }
    busy = true; btn.disabled = true; msg.textContent = '';
    var data = new FormData();
    data.append('EMAIL', mail.value.trim());
    if (vn && vn.value.trim()) data.append('FIRSTNAME', vn.value.trim().slice(0, 60));   // freiwillig, nur für die Anrede
    data.append('email_address_check', '');   // Spam-Falle von Brevo, muss leer bleiben
    data.append('locale', lang);
    data.append('html_type', 'simple');
    fetch(endpoint + '?isAjax=1', { method: 'POST', body: data, credentials: 'omit' })
      .then(function (r) { return r.json(); })
      .then(function (r) { if (!r || r.success !== true) throw 0; msg.textContent = form.getAttribute('data-ok'); form.reset(); })
      .catch(function () { msg.textContent = form.getAttribute('data-err'); })
      .then(function () { busy = false; btn.disabled = false; });
  });
})();
