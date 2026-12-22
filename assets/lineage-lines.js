/* lineage-lines.js
 * 谱系表格的垂珠式连线层。
 *
 * 为什么不用现成连线库：
 * - LeaderLine / jsPlumb 一类是"两点一线"，不理解"一父分多子"的横杠结构，
 *   多条线叠在竖排中文上会互相穿过、压住小字。
 * - d3 要把现有 CSS 表格布局整块重写才能接管坐标，代价过大。
 * 这里只做一件事：给"一世一行"的表格盖一层 SVG，读每个人实际渲染位置，
 * 按 父下引 → 横杠 → 逐子垂落 三段走线，线只走行间空白带。
 *
 * 用法：LineageLines.draw(container, [{parent:'p1', children:['p2','p3']}])
 * 容器内每个人需带 data-id，名字锚点默认取 .ou-name。
 * 只连父子两端都在容器内的对，跨图（如第一图的五世 → 第二图的六世）不连。
 */
(function (global) {
  'use strict';

  var NS = 'http://www.w3.org/2000/svg';

  function f(n) { return Math.round(n * 10) / 10; }

  function ensureSvg(container, cls) {
    var svg = container.querySelector('svg.' + cls);
    if (!svg) {
      svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('class', cls);
      svg.setAttribute('aria-hidden', 'true');
      container.appendChild(svg);
    }
    return svg;
  }

  function anchors(container, nameSel) {
    var cr = container.getBoundingClientRect();
    var map = {};
    var nodes = container.querySelectorAll('[data-id]');
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      var name = el.querySelector(nameSel) || el;
      var r = name.getBoundingClientRect();
      var id = el.getAttribute('data-id');
      map[id] = {
        x: r.left + r.width / 2 - cr.left,
        top: r.top - cr.top,
        bottom: r.bottom - cr.top
      };
    }
    return map;
  }

  function draw(container, groups, opts) {
    if (!container) return;
    opts = opts || {};
    var cls = opts.svgClass || 'lineage-lines';
    var nameSel = opts.anchor || '.ou-name';
    var svg = ensureSvg(container, cls);
    var pts = anchors(container, nameSel);
    var w = container.clientWidth;
    var h = container.clientHeight;
    svg.setAttribute('width', w);
    svg.setAttribute('height', h);
    svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h);

    var out = [];
    (groups || []).forEach(function (g) {
      var p = pts[g.parent];
      if (!p) return;
      var kids = (g.children || []).map(function (id) { return pts[id]; }).filter(Boolean);
      if (!kids.length) return;

      var minTop = Math.min.apply(null, kids.map(function (k) { return k.top; }));
      var busY = p.bottom + (minTop - p.bottom) * 0.5;
      var xs = kids.map(function (k) { return k.x; }).concat([p.x]);
      var lo = Math.min.apply(null, xs);
      var hi = Math.max.apply(null, xs);

      out.push('<path class="ll-stem" d="M' + f(p.x) + ' ' + f(p.bottom) + ' V' + f(busY) + '"/>');
      out.push('<path class="ll-bus" d="M' + f(lo) + ' ' + f(busY) + ' H' + f(hi) + '"/>');
      kids.forEach(function (k) {
        var endY = k.top - 3;
        out.push('<path class="ll-drop" d="M' + f(k.x) + ' ' + f(busY) + ' V' + f(endY) + '"/>');
        out.push('<circle class="ll-dot" cx="' + f(k.x) + '" cy="' + f(endY) + '" r="1.8"/>');
      });
    });

    svg.innerHTML = out.join('');
  }

  global.LineageLines = { draw: draw };
}(window));
