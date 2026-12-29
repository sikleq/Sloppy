
// ---- FORMULAS (formulas.html): a group's formulas one under another, each with its fields, line and table (builders/formulas.py) ----
// No template string inside another one: the build's minifier does not read them.
(function () {
  const store = document.getElementById('formulas-data');
  if (!store) return;
  const data = JSON.parse(store.textContent);

  // calc: begin (tests/test_formulas_page.py runs this part alone against builders/formulas.py)
  const compiled = {};
  function compute(expr, env) {
    const names = Object.keys(env), key = expr + '|' + names.join();
    if (!compiled[key]) {
      const js = expr.replace(/\b(floor|max|abs)\(/g, 'Math.$1(');
      compiled[key] = new Function(...names, 'return ' + js + ';');       // our own data, checked by the builder
    }
    return compiled[key](...names.map((n) => env[n]));
  }
  // exact: for the line, which goes between the levels and is not rounded down
  function value(formula, version, given, exact) {
    const expr = formula.versions[version][1], env = {};
    for (const name of Object.keys(given)) {
      const v = data.variables[name];
      env[name] = Math.max(v.min, Math.min(v.max, given[name]));
      if (v.zero_below !== undefined && env[name] < v.zero_below) return 0;
    }
    if (expr[0] === '@') {
      // null: the patch had no such level
      const steps = data.tables[expr.slice(1)], low = Math.floor(env.Level), a = steps[low - 1], b = steps[Math.min(low, steps.length - 1)];
      return exact && a !== null && b !== null ? a + (b - a) * (env.Level - low) : a;
    }
    const found = compute(expr, env);
    return exact || formula.decimals !== undefined ? found : Math.floor(found + 1e-9);
  }
  function columnsOf(formula) {
    const [first, last, step] = formula.columns;
    return Array.from({ length: Math.round((last - first) / step) + 1 }, (_, i) => first + step * i);
  }
  // calc: end

  const list = document.querySelector('.fm-list'), select = document.querySelector('.fm-select'), cards = document.querySelector('.fm-cards');
  const scroller = document.querySelector('.creeps-scroll');
  const LINE_PAD = 14, DOT = 4, SMOOTH = 90, STAIRS = 600;
  const number = (x, decimals) => x.toLocaleString('en-US', { maximumFractionDigits: decimals === undefined ? 1 : decimals }).replace('-', '−');
  const label = (name) => '<span class="fm-var">' + data.variables[name].label + '</span>';

  function heading(formula, x) {
    if (Math.abs(x) >= 1000) return number(x / 1000) + 'k';
    return formula.x === 'Minute' && x % 1 ? Math.floor(x) + ':30' : number(x);
  }
  function field(name, x) {
    return '<label class="fm-field">' + label(name) + ' <input type="text" inputmode="decimal" class="formula-input" data-var="' + name
      + '" value="' + x + '" autocomplete="off"></label>';
  }
  // the expression in words; `fields` = the variables to draw as fields, each once
  function written(expr, fields) {
    if (expr[0] === '@') return fields ? field('Level', fields.Level) : '<span class="fm-var">set for each level</span>';
    const seen = {};
    return expr.replace(/floor\(([^()]*)\)/g, '⌊$1⌋').replace(/abs\(([^()]*)\)/g, '|$1|').replace(/\*/g, '×').replace(/ - /g, ' − ')
      .replace(/([A-Za-z]\w*)|\d+(?:\.\d+)?/g, (all, name) => {
        if (!name) return '<b>' + all + '</b>';
        if (!data.variables[name]) return name;
        if (!fields || !(name in fields) || seen[name]) return label(name);
        seen[name] = 1;
        return field(name, fields[name]);
      });
  }
  function patchName(formula, i) {
    const patch = formula.versions[i][0];
    if (data.pages.includes(patch)) return '<a class="fm-ver" href="patches/' + patch + '.html">' + patch + '</a>';
    return '<span class="fm-ver">' + (patch || 'before ' + formula.versions[i - 1][0]) + '</span>';
  }

  function makeCard(formula) {
    const el = document.createElement('article'), $ = (css) => el.querySelector(css);
    const cols = columnsOf(formula), env = { ...formula.start }, versions = formula.versions, x0 = formula.x;
    let compared = versions[1] && !versions[1][2] ? 1 : 0;
    const at = (i, x, exact) => value(formula, i, { ...env, [x0]: x }, exact);

    el.className = 'ipot-rule fm-card' + (versions.length < 2 ? ' fm-one' : '');
    el.dataset.id = formula.id;
    el.style.setProperty('--fm-n', cols.length);
    el.innerHTML = '<div class="fm-top"><div class="fm-head"><h3>' + formula.title + '</h3><p>' + written(versions[0][1], env)
      + ' <span class="fm-result"></span></p></div><div class="fm-line"></div></div><table class="fm-table"><thead><tr><th>Patch</th><th>'
      + data.variables[x0].label + '</th>' + cols.map((x) => '<th data-x="' + x + '">' + heading(formula, x) + '</th>').join('')
      + '</tr></thead><tbody></tbody></table>';

    function drawLine() {
      const box = $('.fm-line'), W = box.clientWidth, H = box.clientHeight;
      if (!W || !H) return;
      const step = cols[1] - cols[0], left = cols[0] - step / 2, right = cols[cols.length - 1] + step / 2;
      const stairs = versions[0][1].includes('floor('), from = cols[0], to = stairs ? right - step * 0.1 : cols[cols.length - 1];
      const n = stairs ? STAIRS : SMOOTH, xs = Array.from({ length: n + 1 }, (_, i) => from + (to - from) * i / n);
      const now = xs.map((x) => at(0, x, true)), was = compared ? xs.map((x) => at(compared, x, true)) : [];
      const known = [...now, ...was].filter((y) => y !== null), low = Math.min(...known), high = Math.max(...known);
      const px = (x) => (x - left) / (right - left) * W;
      const py = (y) => (high - low < 1e-9 ? H / 2 : LINE_PAD + (high - y) / (high - low) * (H - 2 * LINE_PAD));
      const path = (cls, ys) => '<path class="' + cls + '" d="M' + ys.map((y, i) => (y === null ? '' : px(xs[i]).toFixed(1) + ',' + py(y).toFixed(1))).filter(Boolean).join('L') + '"/>';
      const rules = cols.slice(1).map((_, i) => {
        const x = Math.round(W / cols.length * (i + 1)) + 0.5;
        return '<line class="fm-rule" x1="' + x + '" x2="' + x + '" y1="0" y2="' + H + '"/>';
      }).join('');
      const x = env[x0], dot = x >= from && x <= to ? '<circle class="fm-dot" cx="' + px(x) + '" cy="' + py(at(0, x, true)) + '" r="' + DOT + '"/>' : '';
      box.innerHTML = '<svg width="' + W + '" height="' + H + '" aria-hidden="true">' + rules + (compared ? path('fm-was', was) : '') + path('fm-now', now) + dot + '</svg>';
    }
    function cell(i, x) {
      const y = at(i, x), older = versions[i + 1] && !versions[i + 1][2] ? at(i + 1, x) : null;
      const d = y === null || older === null || formula.neutral ? 0 : y - older;
      const cls = Math.abs(d) < 0.005 ? '' : (d > 0) !== Boolean(formula.lower_is_better) ? 'fm-up' : 'fm-down';
      return '<td data-x="' + x + '" class="' + cls + '">' + (y === null ? '' : number(y, formula.decimals)) + '</td>';
    }
    function draw() {
      const percent = formula.unit[0] === '%';
      $('.fm-result').innerHTML = '= <b>' + number(value(formula, 0, env), formula.decimals) + (percent ? '%' : '') + '</b> ' + formula.unit.replace('% ', '');
      $('tbody').innerHTML = versions.map((v, i) => '<tr data-i="' + i + '" class="' + (i === 0 ? 'fm-newest' : i === compared ? 'fm-compared' : '') + '"><td>'
        + patchName(formula, i) + '</td><td class="fm-expr"' + (v[2] ? ' colspan="' + (cols.length + 1) + '">' : '>') + written(v[1]) + '</td>'
        + (v[2] ? '' : cols.map((x) => cell(i, x)).join('')) + '</tr>').join('');       // other variables: the formula alone, across the row
      el.querySelectorAll('th[data-x]').forEach((th) => th.classList.toggle('on', Number(th.dataset.x) === env[x0]));
      drawLine();
    }
    function limited(name, x) {
      const v = data.variables[name];
      return Math.max(v.min, Math.min(v.max, x));
    }
    el.addEventListener('input', (e) => {
      const name = e.target.dataset.var;
      if (!name) return;
      const x = parseFloat(e.target.value.replace(',', '.'));
      env[name] = limited(name, isFinite(x) ? x : formula.start[name]);
      draw();
    });
    el.addEventListener('focusout', (e) => { if (e.target.dataset.var) e.target.value = env[e.target.dataset.var]; });
    el.addEventListener('click', (e) => {
      const picked = e.target.closest('[data-x]');
      if (!picked) return;
      env[x0] = Number(picked.dataset.x);
      $('[data-var="' + x0 + '"]').value = picked.dataset.x;
      draw();
    });
    el.addEventListener('mouseover', (e) => {
      const row = e.target.closest('tbody tr'), i = row ? Number(row.dataset.i) : 0;
      if (!i || versions[i][2] || i === compared) return;
      compared = i;
      el.querySelectorAll('tbody tr').forEach((tr) => tr.classList.toggle('fm-compared', Number(tr.dataset.i) === i));
      drawLine();
    });
    new ResizeObserver(drawLine).observe($('.fm-line'));
    return { el, draw };
  }

  let group = '', still = 0;
  function mark(id) {
    list.querySelectorAll('[data-id]').forEach((b) => b.classList.toggle('on', b.dataset.id === id));
    select.value = id;
  }
  function open(id, jump) {
    const formula = data.formulas.find((f) => f.id === id) || data.formulas[0];
    if (group !== formula.group) {
      group = formula.group;
      const made = data.formulas.filter((f) => f.group === group).map(makeCard);
      cards.replaceChildren(...made.map((c) => c.el));
      made.forEach((c) => c.draw());
      list.querySelectorAll('.fm-group').forEach((g) => g.classList.toggle('open', g.dataset.group === group));
    }
    mark(formula.id);
    if (!jump) return;
    still = Date.now() + 400;                       // the jump's own scrolling does not move the mark
    history.replaceState(null, '', '#' + formula.id);
    if (cards.firstChild.dataset.id === formula.id) scroller.scrollTo(0, 0);
    else cards.querySelector('[data-id="' + formula.id + '"]').scrollIntoView({ block: 'start' });
  }
  list.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (b) open(b.dataset.id || data.formulas.find((f) => f.group === b.parentNode.dataset.group).id, true);
  });
  select.addEventListener('change', () => open(select.value, true));
  scroller.addEventListener('scroll', () => {
    if (Date.now() < still) return;
    const line = scroller.getBoundingClientRect().top + 84;
    const seen = [...cards.children].find((c) => c.getBoundingClientRect().bottom > line);
    if (seen) mark(seen.dataset.id);
  }, { passive: true });
  function openAsked() {
    const asked = location.hash.slice(1);
    open(asked, data.formulas.some((f) => f.id === asked));
  }
  window.addEventListener('hashchange', openAsked);
  openAsked();
})();
