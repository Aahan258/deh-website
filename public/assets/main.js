/* Divyesh Eye Hospital site script. Settings live in /assets/config.js (window.DEH). */
(function () {
  var d = document, html = d.documentElement;
  html.classList.remove('no-js');
  var C = window.DEH || {};
  var isGu = (html.getAttribute('lang') || '').indexOf('gu') === 0;

  // header border on scroll
  var hdr = d.querySelector('.hdr');
  var onScroll = function () { if (hdr) hdr.classList.toggle('scrolled', window.scrollY > 8); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // reveal on scroll
  var els = d.querySelectorAll('.rv, .hero-img');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add('in'); }); }

  // dropdown (keyboard and touch)
  d.querySelectorAll('.dd > button').forEach(function (b) {
    b.addEventListener('click', function () {
      var p = b.parentNode, o = !p.classList.contains('open');
      p.classList.toggle('open', o); b.setAttribute('aria-expanded', o);
    });
  });
  d.addEventListener('click', function (e) {
    d.querySelectorAll('.dd.open').forEach(function (p) { if (!p.contains(e.target)) { p.classList.remove('open'); p.querySelector('button').setAttribute('aria-expanded', 'false'); } });
  });

  // overlay menu
  var ovl = d.getElementById('ovl');
  d.querySelectorAll('[data-menu]').forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.getAttribute('data-menu') === 'open';
      ovl.classList.toggle('open', open);
      d.body.style.overflow = open ? 'hidden' : '';
      if (open) ovl.querySelector('a').focus();
    });
  });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && ovl && ovl.classList.contains('open')) { ovl.classList.remove('open'); d.body.style.overflow = ''; } });

  // remember language choice
  d.querySelectorAll('.lang').forEach(function (a) {
    a.addEventListener('click', function () { try { localStorage.setItem('dehLang', a.getAttribute('hreflang')); } catch (e) {} });
  });

  // forms: send to Google Sheet + Gmail through Apps Script; fall back to WhatsApp
  function waLink(text) { return 'https://wa.me/' + C.whatsapp + '?text=' + encodeURIComponent(text); }
  function summary(form) {
    var lines = [];
    form.querySelectorAll('[data-label]').forEach(function (f) {
      if (f.type === 'checkbox') return;
      if (f.value) lines.push(f.getAttribute('data-label') + ': ' + f.value);
    });
    return lines.join('\n');
  }
  d.querySelectorAll('form[data-kind]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var msg = form.querySelector('.form-msg');
      var btn = form.querySelector('button[type=submit]');
      if (form.querySelector('.hp input').value) return; // spam trap
      var kind = form.getAttribute('data-kind');
      var intro = kind === 'feedback'
        ? (isGu ? 'ડૉ. દિવ્યેશ શાહ માટે પ્રતિભાવ' : 'Feedback for Dr Divyesh Shah')
        : (isGu ? 'એપોઇન્ટમેન્ટ માટે વિનંતી' : 'Appointment request');
      var text = intro + '\n' + summary(form);
      var done = function () {
        form.reset();
        msg.className = 'form-msg ok';
        msg.innerHTML = form.getAttribute('data-ok') + ' <a href="' + waLink(text) + '" target="_blank" rel="noopener">' + form.getAttribute('data-wa') + '</a>';
        btn.disabled = false;
      };
      if (!C.formEndpoint) { window.open(waLink(text), '_blank', 'noopener'); return; }
      btn.disabled = true;
      var body = new URLSearchParams(new FormData(form));
      body.append('kind', kind);
      body.append('page', location.pathname);
      body.append('lang', isGu ? 'gu' : 'en');
      fetch(C.formEndpoint, { method: 'POST', mode: 'no-cors', body: body })
        .then(done)
        .catch(function () {
          btn.disabled = false;
          msg.className = 'form-msg err';
          msg.innerHTML = form.getAttribute('data-err') + ' <a href="' + waLink(text) + '" target="_blank" rel="noopener">WhatsApp</a>';
        });
    });
  });
})();
