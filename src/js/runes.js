
// ---- RUNES (runes.html): the list of patches shows that patch's map, clock and changes (builders/runes.py) ----
(function () {
  const list = document.getElementById('runes-patch');
  if (!list) return;
  const panes = [...document.querySelectorAll('.rn-pane')];
  const show = () => panes.forEach((pane) => { pane.hidden = pane.dataset.runes !== list.value; });
  list.addEventListener('change', show);
  show();
})();
