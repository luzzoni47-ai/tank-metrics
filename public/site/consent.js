/* Tank Metrics consent banner + Google consent mode v2.
 *
 * Ads stay off (ad_storage / ad_user_data / ad_personalization = denied) until
 * the visitor presses "Accept ads". The choice is remembered and replayed on
 * every later visit. For EEA/UK visitors Google still shows its own certified
 * consent message (AdSense → Privacy & messaging), which this complements.
 */
(function () {
  'use strict';

  var KEY = 'tm:consent';

  function gtag() { (window.dataLayer = window.dataLayer || []).push(arguments); }

  function update(granted) {
    var v = granted ? 'granted' : 'denied';
    gtag('consent', 'update', {
      ad_storage: v,
      ad_user_data: v,
      ad_personalization: v
    });
  }

  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  if (saved === 'granted' || saved === 'denied') {
    update(saved === 'granted');
    return;
  }

  function save(value) {
    saved = value;
    try { localStorage.setItem(KEY, value); } catch (e) {}
  }

  function build() {
    var css = document.createElement('style');
    css.textContent =
      '.tm-consent{position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;' +
      'max-width:720px;margin:0 auto;background:#fff;color:#1a1a1a;border:1px solid #e6d5b8;' +
      'border-radius:14px;box-shadow:0 10px 40px rgba(0,0,0,.18);padding:16px 16px 14px;' +
      'font:15px/1.5 Inter,system-ui,sans-serif;display:flex;flex-wrap:wrap;gap:10px;align-items:center}' +
      '.tm-consent p{margin:0;flex:1 1 260px;font-size:14px;color:#333}' +
      '.tm-consent a{color:#b36a00;font-weight:600;text-decoration:underline}' +
      '.tm-consent button{cursor:pointer;border-radius:10px;padding:9px 16px;font:600 14px Inter,system-ui,sans-serif;border:1px solid transparent}' +
      '.tm-consent-ok{background:#FF9933;color:#1a1a1a}' +
      '.tm-consent-no{background:transparent;color:#555;border-color:#ccc}' +
      '[data-theme="dark"] .tm-consent{background:#1c1c1f;color:#eee;border-color:#333}' +
      '[data-theme="dark"] .tm-consent p{color:#cfcfcf}' +
      '[data-theme="dark"] .tm-consent-no{color:#bbb;border-color:#555}' +
      '@media (prefers-reduced-motion:no-preference){.tm-consent{animation:tmIn .3s ease}}' +
      '@keyframes tmIn{from{transform:translateY(16px);opacity:0}to{transform:none;opacity:1}}';
    document.head.appendChild(css);

    var bar = document.createElement('div');
    bar.className = 'tm-consent';
    bar.setAttribute('role', 'dialog');
    bar.setAttribute('aria-live', 'polite');
    bar.setAttribute('aria-label', 'Cookie and ads consent');
    bar.innerHTML =
      '<p>We use cookies for analytics and to show Google ads. Your calculator numbers ' +
      'never leave your browser. See our <a href="/privacy-policy">Privacy Policy</a>.</p>' +
      '<button type="button" class="tm-consent-ok">Accept ads</button>' +
      '<button type="button" class="tm-consent-no">Reject</button>';

    bar.querySelector('.tm-consent-ok').addEventListener('click', function () {
      save('granted'); update(true); bar.remove();
    });
    bar.querySelector('.tm-consent-no').addEventListener('click', function () {
      save('denied'); update(false); bar.remove();
    });
    document.body.appendChild(bar);
  }

  if (document.body) build();
  else document.addEventListener('DOMContentLoaded', build);
})();
