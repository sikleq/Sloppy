
// ---- Big Dynamics matrices: skip rendering off-screen rows ----
// The Hero / Item Dynamics tables are enormous (16k-44k nodes). content-visibility
// lets the browser lay out and paint only the rows near the viewport. Column
// widths are pinned first (on the always-rendered header cells) so auto
// table-layout cannot reflow them as off-screen rows are skipped.
(function() {
  const table = document.querySelector('.heroes-dyn-table');
  if (!table) return;
  try { if (!CSS || !CSS.supports || !CSS.supports('content-visibility', 'auto')) return; } catch (e) { return; }
  function pin() {
    // Freeze the current column widths onto the header cells so they hold once rows
    // start recycling. Every leaf column has a header cell in the col-row; the
    // identity column's header cell carries data-col="name". The old pins go first:
    // a width frozen before "Hide old" hid the old patches kept the table at all
    // 120 columns' width (5034px) and stretched the 30 shown ones (2026-12-18).
    const heads = table.querySelectorAll('thead tr.col-row > *, thead [data-col="name"]');
    heads.forEach(function(h) { h.style.minWidth = ''; h.style.maxWidth = ''; });
    table.style.width = '';
    // Exact widths, not rounded: "Hide old" fills the box with fractional columns (40.77px on
    // Hero Dynamics at 1440px), and 30 of them rounded up stuck out 7px past the box.
    heads.forEach(function(h) {
      const w = h.getBoundingClientRect().width;
      if (w > 0) { h.style.minWidth = w + 'px'; h.style.maxWidth = w + 'px'; }
    });
    table.style.width = table.getBoundingClientRect().width + 'px';
    table.classList.add('cv-rows');
  }
  // patch-dynamics.js lays the matrix out (which patches show, how wide) after its data
  // arrives, again on "Hide old" and on resize, and says so with 'dyn:laid-out'.
  table.addEventListener('dyn:laid-out', pin);
})();
