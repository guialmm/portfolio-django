// Abre um print ampliado num <dialog> nativo. Fecha com Esc (nativo), com o botão ou clicando fora.
(function () {
  const dialog = document.querySelector('dialog.lightbox');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const img = dialog.querySelector('img');
  const caption = dialog.querySelector('p');

  document.querySelectorAll('.shot-open').forEach(function (btn) {
    btn.addEventListener('click', function () {
      img.src = btn.dataset.full;
      img.alt = btn.dataset.caption || 'Print do projeto';
      caption.textContent = btn.dataset.caption || '';
      dialog.showModal();
    });
  });

  dialog.addEventListener('click', function (e) {
    if (e.target === dialog) dialog.close();
  });
})();
