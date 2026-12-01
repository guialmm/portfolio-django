// ── Revelação ao rolar (o conteúdo já é visível sem JS: ver .js .reveal no base.css) ──
(function () {
  const items = document.querySelectorAll('.reveal');
  if (!items.length) return;
  if (!('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('in'); });
    return;
  }
  const obs = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('in');
        obs.unobserve(entry.target);
      }
    });
  }, { threshold: 0.08 });
  items.forEach(function (el) { obs.observe(el); });
})();

// ── Link ativo na barra ──
(function () {
  const path = window.location.pathname;
  document.querySelectorAll('.nav-links a').forEach(function (link) {
    const href = link.getAttribute('href');
    if (href && href !== '/' && !href.includes('#') && path.startsWith(href)) {
      link.classList.add('active');
      link.setAttribute('aria-current', 'page');
    }
  });
})();

// ── Copiar e-mail (o botão só aparece se a Clipboard API existir; o mailto fica sempre) ──
(function () {
  if (!navigator.clipboard || !window.isSecureContext) return;
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    const label = btn.textContent;
    const status = btn.parentElement.querySelector('[data-copy-status]');
    let timer;
    btn.hidden = false;
    btn.addEventListener('click', function () {
      navigator.clipboard.writeText(btn.dataset.copy).then(function () {
        btn.textContent = 'Copiado!';
        btn.classList.add('is-done');
        if (status) status.textContent = 'E-mail copiado.';
        clearTimeout(timer);
        timer = setTimeout(function () {
          btn.textContent = label;
          btn.classList.remove('is-done');
          if (status) status.textContent = '';
        }, 1800);
      });
    });
  });
})();
