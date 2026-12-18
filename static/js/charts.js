/* Interactive figures (vanilla JS and SVG). Data: static/js/data.js, written by code/export_site.py. */
(function () {
  'use strict';
  var P = window.PD, NS = 'http://www.w3.org/2000/svg';
  var C = { own: '#2e7d4f', cal: '#c0392b', swap: '#d99a2b', yc: '#8a97a3', plus: '#3b7fb5', s: '#3b7fb5', h: '#2e7d4f', g: '#8a6bb1', grid: '#dfe6e2', ink: '#222' };
  function $(i) { return document.getElementById(i); }
  function h(t, a, x) { var e = document.createElement(t), k; for (k in a || {}) e.setAttribute(k, a[k]); if (x != null) e.innerHTML = x; return e; }
  function s(t, a, x) { var e = document.createElementNS(NS, t), k; for (k in a || {}) e.setAttribute(k, a[k]); if (x != null) e.textContent = x; return e; }
  function num(v, d) { return (v < 0 && +v.toFixed(d) !== 0 ? '\u2212' : '') + Math.abs(v).toFixed(d); }
  function sg(v, d) { return (+v.toFixed(d) === 0 ? '' : v < 0 ? '\u2212' : '+') + Math.abs(v).toFixed(d); }
  function mean(a) { return a.reduce(function (x, y) { return x + y; }, 0) / a.length; }
  var tip = h('div', { class: 'mc-tip', role: 'status' }); document.body.appendChild(tip);
  function bind(el, f) {
    function on(ev) { tip.innerHTML = f(); tip.classList.add('on'); var x = ev.clientX, y = ev.clientY, w = tip.offsetWidth, t = tip.offsetHeight; tip.style.left = Math.max(8, Math.min(innerWidth - w - 8, x + 14)) + 'px'; tip.style.top = (y - t - 12 < 8 ? y + 18 : y - t - 12) + 'px'; }
    el.addEventListener('pointermove', on); el.addEventListener('pointerleave', function () { tip.classList.remove('on'); });
  }
  function seg(host, opts, cur, pick, label) {
    var b = h('div', { class: 'seg', role: 'group', 'aria-label': label });
    opts.forEach(function (o) { var x = h('button', { type: 'button', class: o[0] === cur ? 'on' : '', 'aria-pressed': o[0] === cur }, o[1]); x.onclick = function () { [].forEach.call(b.children, function (c) { c.classList.remove('on'); c.setAttribute('aria-pressed', false); }); x.classList.add('on'); x.setAttribute('aria-pressed', true); pick(o[0]); }; b.appendChild(x); });
    host.appendChild(b);
  }
  function svg(host, w, t, label) { host.innerHTML = ''; var v = s('svg', { viewBox: '0 0 ' + w + ' ' + t, class: 'mc-svg', role: 'img', 'aria-label': label }); host.appendChild(v); return v; }

  /* 1. the checks applied to one input */
  (function () {
    var host = $('c-checks'); if (!host) return; var bar = h('div', { class: 'ctl-row' }), box = h('div'), why = h('div', { class: 'why' }); host.append(bar, box, why);
    function draw(k) {
      var d = P.checks[k], R = [['Year alone, no satellite data', d.cal, C.cal], [d.label + ', own district', d.own, C.own], [d.label + ', another district', d.swap, C.swap], [d.label + ', yearly average removed', d.yc, C.yc], ['Year + ' + d.label, d.plus, C.plus]];
      var W = 720, L = 265, v = svg(box, W, 228, 'Yield variation explained by ' + d.label), x = function (a) { return L + (W - L - 60) * Math.max(0, a) / .2; };
      [0, .05, .1, .15, .2].forEach(function (t) { v.append(s('line', { x1: x(t), x2: x(t), y1: 6, y2: 200, stroke: C.grid }), s('text', { x: x(t), y: 216, 'text-anchor': 'middle', class: 'ax' }, (t * 100).toFixed(0) + '%')); });
      R.forEach(function (r, i) { var y = 12 + i * 38, b = s('rect', { x: L, y: y, width: Math.max(2, x(r[1]) - L), height: 25, rx: 4, fill: r[2], class: 'bar' }); v.append(s('text', { x: L - 10, y: y + 17, 'text-anchor': 'end', class: 'xl' }, r[0]), b, s('text', { x: x(r[1]) + 7, y: y + 17, class: 'val' }, num(r[1] * 100, 1) + '%')); bind(b, function () { return '<b>' + r[0] + '</b><br>' + num(r[1] * 100, 1) + '% of the yield variation in held-out districts'; }); });
      v.append(s('line', { x1: x(d.cal), x2: x(d.cal), y1: 6, y2: 200, stroke: C.cal, 'stroke-dasharray': '4 3', 'stroke-width': 1.4 }));
      why.innerHTML = '<b>Year identification:</b> a classifier names the year of an unseen district from ' + d.label + ' with <b>' + (d.acc * 100).toFixed(1) + '%</b> accuracy (chance 12.5%). Adding ' + d.label + ' to the year changes the explained variation from ' + (d.cal * 100).toFixed(1) + '% to ' + (d.plus * 100).toFixed(1) + '%.';
    }
    seg(bar, [['aef', 'AlphaEarth'], ['tessera', 'TESSERA'], ['ndvi12', 'NDVI']], 'aef', draw, 'Satellite input'); draw('aef');
  })();

  /* 2. district explorer */
  (function () {
    var host = $('c-map'); if (!host) return; var D = P.districts, st = { v: 'y', yr: 2024, c: false, sel: 'Rangpur' };
    var bar = h('div', { class: 'ctl-row' }), wrap = h('div', { class: 'map-wrap' }), left = h('div'), right = h('div'); host.append(bar, wrap); wrap.append(left, right);
    seg(bar, [['y', 'Boro yield'], ['v', 'Mean NDVI']], 'y', function (k) { st.v = k; if (k === 'y' && st.yr > 2024) { st.yr = 2024; rg.value = 2024; } rg.max = k === 'y' ? 2024 : 2025; draw(); }, 'Map variable');
    seg(bar, [[0, 'As observed'], [1, 'Yearly average removed']], 0, function (k) { st.c = !!k; draw(); }, 'Adjustment');
    var lb = h('label', {}, 'Year <b id="m-yr">2024</b> '), rg = h('input', { type: 'range', min: 2016, max: 2024, value: 2024, 'aria-label': 'Year' }); lb.append(rg); bar.append(lb); rg.oninput = function () { st.yr = +rg.value; draw(); };
    var sel = h('select', { 'aria-label': 'District' }); D.map(function (d) { return d.n; }).sort().forEach(function (n) { sel.append(h('option', { value: n }, n)); }); sel.onchange = function () { st.sel = sel.value; draw(); }; bar.append(sel);
    var m = s('svg', { viewBox: '-5 -5 445 615', class: 'map-svg', role: 'img', 'aria-label': 'Map of 64 districts' }); left.append(m); var sc = h('div', { class: 'scale' }), sl = h('div', { class: 'scale-l' }); left.append(sc, sl);
    var el = {}; D.forEach(function (d) { var p = s('path', { d: d.p, tabindex: 0, 'aria-label': d.n }); p.onclick = function () { st.sel = d.n; draw(); }; p.onkeydown = function (e) { if (e.key === 'Enter') p.onclick(); }; bind(p, function () { return '<b>' + d.n + '</b>, ' + st.yr + '<br>' + lab(val(d, st.yr)); }); m.append(p); el[d.n] = p; });
    function ser(d, k) { var a = d[k], o = mean(a); if (!st.c) return a; return a.map(function (q, i) { return q - o - mean(D.map(function (e) { return e[k][i] - mean(e[k]); })); }); }
    function val(d, y) { return ser(d, st.v)[y - 2016]; }
    function lab(q) { return (st.c ? sg(q, st.v === 'y' ? 2 : 3) : q.toFixed(st.v === 'y' ? 2 : 3)) + (st.v === 'y' ? ' t/ha' : ' NDVI'); }
    function mix(a, b, t) { return 'rgb(' + a.map(function (x, i) { return Math.round(x + (b[i] - x) * t); }).join(',') + ')'; }
    var LO = [245, 240, 214], HI = st.v === 'y' ? [24, 99, 56] : [24, 99, 56], NEG = [196, 106, 38], MID = [247, 247, 244];
    function draw() {
      $('m-yr').textContent = st.yr; sel.value = st.sel; var all = []; D.forEach(function (d) { all = all.concat(ser(d, st.v)); }); all.sort(function (a, b) { return a - b; });
      var lo = all[Math.floor(all.length * .02)], hi = all[Math.floor(all.length * .98)], mx = Math.max(-lo, hi);
      D.forEach(function (d) { var q = val(d, st.yr), f = st.c ? (q < 0 ? mix(MID, NEG, Math.min(1, -q / mx)) : mix(MID, HI, Math.min(1, q / mx))) : mix(LO, HI, Math.max(0, Math.min(1, (q - lo) / (hi - lo)))); el[d.n].setAttribute('fill', f); el[d.n].setAttribute('class', d.n === st.sel ? 'sel' : ''); if (d.n === st.sel) m.append(el[d.n]); });
      sc.style.background = st.c ? 'linear-gradient(90deg,' + mix(NEG, NEG, 0) + ',' + mix(MID, MID, 0) + ',' + mix(HI, HI, 0) + ')' : 'linear-gradient(90deg,' + mix(LO, LO, 0) + ',' + mix(HI, HI, 0) + ')'; sl.innerHTML = '<span>' + lab(st.c ? -mx : lo) + '</span><span>' + lab(st.c ? mx : hi) + '</span>';
      line();
    }
    function line() {
      var d = D.filter(function (e) { return e.n === st.sel; })[0], W = 560, v = svg(right, W, 400, 'Yield and NDVI in ' + d.n), x = function (y) { return 56 + (y - 2016) * (W - 76) / 9; };
      v.append(s('text', { x: 56, y: 18, class: 'gl' }, d.n + (st.c ? ': difference from the other districts' : '')));
      [['y', 'Boro yield (t/ha)', C.own, 34, 2], ['v', 'Mean NDVI (cropland)', C.plus, 218, 3]].forEach(function (g) {
        var a = ser(d, g[0]), z = a.concat(st.c ? [0] : []), lo = Math.min.apply(0, z), hi = Math.max.apply(0, z), pd = (hi - lo) * .12 || .01, y = function (q) { return g[3] + 22 + 118 * (1 - (q - lo + pd) / (hi - lo + 2 * pd)); };
        v.append(s('text', { x: 56, y: g[3] + 10, class: 'ax', fill: g[2] }, g[1]));
        [lo, (lo + hi) / 2, hi].forEach(function (t) { v.append(s('line', { x1: 56, x2: W - 14, y1: y(t), y2: y(t), stroke: C.grid, 'stroke-dasharray': '3 3' }), s('text', { x: 50, y: y(t) + 4, 'text-anchor': 'end', class: 'ax' }, num(t, g[4]))); });
        if (st.c) v.append(s('line', { x1: 56, x2: W - 14, y1: y(0), y2: y(0), stroke: '#666' }));
        v.append(s('polyline', { points: a.map(function (q, i) { return x(2016 + i) + ',' + y(q); }).join(' '), fill: 'none', stroke: g[2], 'stroke-width': 2.2 }));
        a.forEach(function (q, i) { var c = s('circle', { cx: x(2016 + i), cy: y(q), r: 2016 + i === st.yr ? 6 : 4, fill: g[2], stroke: '#fff', class: 'dot' }); v.append(c); bind(c, function () { return '<b>' + d.n + ' ' + (2016 + i) + '</b><br>' + g[1] + ': ' + num(q, g[4]); }); });
      });
      P.years.forEach(function (y) { v.append(s('text', { x: x(y), y: 390, 'text-anchor': 'middle', class: 'ax' }, y)); });
    }
    draw();
  })();

  /* 3. slopes under four masks */
  (function () {
    var host = $('c-slopes'); if (!host) return; var M = [['none', 'No mask'], ['cropland', 'Cropland'], ['boro2017', 'Boro 2017'], ['hybrid', 'Yearly hybrid']], G = [['fe', 'District effects', '#3b7fb5'], ['fe_trend', '+ linear trend', '#8a6bb1'], ['twfe', '+ year effects', '#c8643a']];
    var leg = h('div', { class: 'ctl-row' }, G.map(function (g) { return '<span><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:' + g[2] + '"></span> ' + g[1] + '</span>'; }).join('')), box = h('div'); host.append(leg, box);
    var W = 760, v = svg(box, W, 300, 'NDVI slopes under four masks'), y = function (q) { return 135 - q * 450; };
    [-.2, -.1, 0, .1, .2].forEach(function (t) { v.append(s('line', { x1: 60, x2: W - 10, y1: y(t), y2: y(t), stroke: t ? C.grid : '#555' }), s('text', { x: 52, y: y(t) + 4, 'text-anchor': 'end', class: 'ax' }, num(t, 1))); });
    M.forEach(function (m, i) { var x0 = 92 + i * 168; G.forEach(function (g, j) { var q = P.slopes[m[0]][g[0]], x = x0 + j * 42, b = s('rect', { x: x, y: Math.min(y(0), y(q[0])), width: 34, height: Math.abs(y(q[0]) - y(0)), fill: g[2], rx: 2, class: 'bar' }); v.append(b, s('line', { x1: x + 17, x2: x + 17, y1: y(q[0] - 2 * q[1]), y2: y(q[0] + 2 * q[1]), stroke: '#333', 'stroke-width': 1.4 })); bind(b, function () { return '<b>' + m[1] + ', ' + g[1] + '</b><br>' + sg(q[0], 3) + ' t/ha per SD of NDVI<br>standard error ' + q[1].toFixed(3); }); }); v.append(s('text', { x: x0 + 59, y: 290, 'text-anchor': 'middle', class: 'xl b' }, m[1])); });
  })();

  /* 4. change of the error from the baseline */
  (function () {
    var host = $('c-errors'); if (!host) return; var bar = h('div', { class: 'ctl-row' }), box = h('div'), why = h('div', { class: 'why' }); host.append(bar, box, why);
    var N = { district: 'The baseline is the calendar year. No input improves on it reliably.', year: 'The baseline is a district average plus a linear trend. Yield history reduces the error; satellite features do not.', forward: 'Only earlier seasons are used for training. The embeddings fit 64 or 128 features to as few as three seasons, and their error grows.' };
    function draw(k) {
      var R = P.errors[k], W = 760, L = 265, all = [0]; R.forEach(function (r) { all.push(r[4], r[5]); }); var lo = Math.min.apply(0, all), hi = Math.max.apply(0, all), p = (hi - lo) * .06, x = function (q) { return L + (W - L - 78) * (q - lo + p) / (hi - lo + 2 * p); }, H = R.length * 34 + 36, v = svg(box, W, H, 'Change of the error');
      var st = hi - lo > .15 ? .05 : hi - lo > .05 ? .02 : .005; for (var t = Math.ceil((lo - p) / st) * st; t <= hi + p; t += st) v.append(s('line', { x1: x(t), x2: x(t), y1: 4, y2: H - 28, stroke: C.grid }), s('text', { x: x(t), y: H - 12, 'text-anchor': 'middle', class: 'ax' }, sg(t, st < .01 ? 3 : 2)));
      v.append(s('line', { x1: x(0), x2: x(0), y1: 4, y2: H - 28, stroke: C.cal, 'stroke-dasharray': '4 3', 'stroke-width': 1.5 }));
      R.forEach(function (r, i) { var y = 20 + i * 34, c = s('circle', { cx: x(r[3]), cy: y, r: 6, fill: C[r[1]], stroke: '#fff', class: 'dot' }); v.append(s('text', { x: L - 10, y: y + 4, 'text-anchor': 'end', class: 'xl' }, r[0]), s('line', { x1: x(r[4]), x2: x(r[5]), y1: y, y2: y, stroke: C[r[1]], 'stroke-width': 3, 'stroke-linecap': 'round' }), c, s('text', { x: W - 4, y: y + 4, 'text-anchor': 'end', class: 'val' }, sg(r[3], 3))); bind(c, function () { return '<b>' + r[0] + '</b><br>RMSE ' + r[2].toFixed(3) + ' t/ha<br>change ' + sg(r[3], 3) + ' [' + num(r[4], 3) + ', ' + num(r[5], 3) + ']'; }); });
      why.innerHTML = '<b>Baseline RMSE ' + P.base[k].toFixed(3) + ' t/ha (dashed line).</b> ' + N[k];
    }
    seg(bar, [['district', 'Held-out districts'], ['year', 'Held-out years'], ['forward', 'Later years']], 'year', draw, 'Split'); draw('year');
  })();

  /* 5. year directions */
  (function () {
    var t = $('t-sub'); if (!t) return; t.innerHTML = ['ndvi12', 'tessera', 'aef'].map(function (k) { var d = P.checks[k]; return '<tr><td class="model">' + d.label + '</td>' + d.sub.map(function (q) { return '<td>' + num(q * 100, 1) + '%</td>'; }).join('') + '</tr>'; }).join('');
  })();
  var b = $('copyBib'); if (b) b.onclick = function () { navigator.clipboard.writeText($('bibtex').innerText).then(function () { b.textContent = 'Copied'; setTimeout(function () { b.innerHTML = '<i class="far fa-copy"></i> Copy'; }, 1500); }); };
})();
