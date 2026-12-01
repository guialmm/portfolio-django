// Diagramas de arquitetura: passar o mouse (ou o foco do teclado) num bloco
// acende o caminho da requisição até ele e mostra o detalhe no <output>.
(function () {
  document.querySelectorAll('svg[data-arch]').forEach(function (svg) {
    const tip = document.getElementById(svg.dataset.tip);
    const nodes = Array.from(svg.querySelectorAll('.arch-node'));
    const flows = Array.from(svg.querySelectorAll('.arch-flow'));
    if (!nodes.length) return;

    function activate(node) {
      const reach = Number(node.dataset.reach);
      svg.classList.add('is-live');
      nodes.forEach(function (n) { n.classList.toggle('is-on', Number(n.dataset.reach) <= reach); });
      // a seta i liga o bloco i ao i+1: acende as que chegam até o bloco ativo
      flows.forEach(function (f) { f.classList.toggle('is-on', Number(f.dataset.path) < reach); });
      if (tip) tip.textContent = node.dataset.detail;
    }

    nodes.forEach(function (n) {
      n.addEventListener('mouseenter', function () { activate(n); });
      n.addEventListener('focus', function () { activate(n); });
      n.addEventListener('click', function () { activate(n); });
    });
    activate(nodes[nodes.length - 1]);
  });
})();
