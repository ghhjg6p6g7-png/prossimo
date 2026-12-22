/* Warteliste: kein Tracking, keine Fremdskripte. Sendet nur an die Adresse aus waitlist-config.js (leer = nichts senden). */
(function () {
  'use strict';
  var form = document.getElementById('wl-form'); if (!form) return;
  var I = JSON.parse(document.getElementById('wl-i18n').textContent);
  var cfg = window.PROSSIMO_WAITLIST || {}, endpoint = (cfg.endpoint || '').trim();
  var btn = document.getElementById('wl-send'), msg = document.getElementById('wl-msg'), soon = document.getElementById('wl-soon');
  var el = function (id) { return document.getElementById(id); }, busy = false;
  if (!endpoint) { soon.hidden = false; btn.setAttribute('aria-disabled', 'true'); btn.disabled = true; }
  function show(kind, text) { msg.className = 'fmsg ' + kind; msg.textContent = text; }
  function bad(id, errId, on, text) {
    var box = el(id).closest(id === 'wl-ok' ? '.consent' : '.cf-g'); box.classList.toggle('bad', on);
    el(errId).textContent = on ? text : ''; if (on) el(id).setAttribute('aria-invalid', 'true'); else el(id).removeAttribute('aria-invalid');
    return on;
  }
  function validate() {
    var m = el('wl-email').value.trim();
    var e1 = bad('wl-email', 'e-email', !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(m) || m.length > 254, I.e_email);
    var e2 = bad('wl-ok', 'e-ok', !el('wl-ok').checked, I.e_ok);
    return e1 || e2;
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault(); if (busy || !endpoint) return;
    if (validate()) { show('err', I.req); (form.querySelector('.bad input') || el('wl-email')).focus(); return; }
    var body = {
      email: el('wl-email').value.trim(), firma: el('wl-firma').value.trim(), land: el('wl-land').value,
      interessen: Array.prototype.map.call(form.querySelectorAll('input[name=interessen]:checked'), function (c) { return c.value; }),
      einwilligung: el('wl-ok').checked, lang: I.lang, website: el('wl-web').value
    };
    busy = true; btn.setAttribute('aria-busy', 'true'); btn.textContent = I.sending; msg.className = 'fmsg';
    /* text/plain = „einfache“ Browser-Anfrage ohne Vorabprüfung; der Empfang liest den Text als JSON */
    fetch(endpoint, { method: 'POST', mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer', headers: { 'Content-Type': 'text/plain;charset=UTF-8' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { s: r.status, j: j }; }); })
      .then(function (x) {
        if (x.s === 200 && x.j.ok) { form.reset(); show('ok', I.ok); }
        else if (x.s === 429) show('err', I.rate);
        else if (x.j && x.j.error === 'email') bad('wl-email', 'e-email', true, I.e_email);
        else if (x.j && x.j.error === 'firma') show('err', I.e_firma);
        else show('err', I.err);
      })
      .catch(function () { show('err', I.err); })
      .then(function () { busy = false; btn.removeAttribute('aria-busy'); btn.textContent = I.send; });
  });
})();
