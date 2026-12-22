/* 华夏总谱 demo：世系树渲染与交互，数据来自 data/bundle.js，无外部依赖。 */
(function () {
  'use strict';

  var DB = window.DemoDB;
  var treeData = DB ? DB.lineage() : [];

  function renderNode(person, maxDepth, currentDepth) {
    maxDepth = maxDepth || 99;
    currentDepth = currentDepth || 1;
    var li = document.createElement('li');
    li.dataset.gen = person.gen;
    li.dataset.id = person.id;

    var node = document.createElement('div');
    node.className = 'node';

    var actualChildren = person.children && person.children.length > 0;
    var hasChildren = actualChildren && currentDepth < maxDepth;
    var toggle = document.createElement('button');
    toggle.className = 'node-toggle' + (hasChildren ? '' : ' leaf');
    toggle.textContent = hasChildren ? '\u2212' : '\u00b7';
    toggle.setAttribute('aria-label', hasChildren ? '折叠或展开分支' : '无下级');
    if (hasChildren) {
      toggle.addEventListener('click', function () {
        var collapsed = li.classList.toggle('collapsed');
        toggle.textContent = collapsed ? '+' : '\u2212';
        toggle.setAttribute('aria-expanded', String(!collapsed));
      });
    } else {
      toggle.disabled = true;
    }

    var body = document.createElement('div');
    body.className = 'node-body';
    var line1 = document.createElement('div');
    line1.className = 'node-line1';
    var fullId = 'he-2024-' + person.id;
    line1.innerHTML =
      '<span class="node-gen">' + person.gen + '世</span>' +
      '<a class="node-name" href="person.html?id=' + encodeURIComponent(fullId) + '">' + person.name + '</a>' +
      '<span class="node-zi">' + (person.zi || '') + '</span>' +
      '<span class="node-years">' + (person.years || '') + '</span>';
    var line2 = document.createElement('div');
    line2.className = 'node-line2';
    var bits = [person.rank, person.spouse, person.childInfo].filter(Boolean);
    line2.innerHTML = bits.map(function (b) { return '<span>' + b + '</span>'; }).join('');
    if (actualChildren && !hasChildren) {
      var more = document.createElement('a');
      more.className = 'tree-more';
      more.href = 'tree.html?root=' + person.id + '&depth=3';
      more.textContent = '展开此支 \u203a';
      line2.appendChild(more);
    }
    body.appendChild(line1);
    body.appendChild(line2);
    node.appendChild(toggle);
    node.appendChild(body);
    li.appendChild(node);

    if (hasChildren) {
      var ul = document.createElement('ul');
      person.children.forEach(function (child) { ul.appendChild(renderNode(child, maxDepth, currentDepth + 1)); });
      li.appendChild(ul);
    }
    return li;
  }

  function findPerson(id) {
    var found = null;
    function walk(p) {
      if (p.id === id) found = p;
      (p.children || []).forEach(walk);
    }
    treeData.forEach(walk);
    return found;
  }

  function allNodes() {
    var out = [];
    function walk(p) { out.push(p); (p.children || []).forEach(walk); }
    treeData.forEach(walk);
    return out;
  }

  function fillBranchOptions() {
    var select = document.getElementById('rootFilter');
    if (!select) return;
    var nodes = allNodes();
    if (select.options.length) select.options[0].textContent = '全谱（' + nodes.length + ' 人）';
    nodes.filter(function (n) { return n.children && n.children.length; }).forEach(function (n) {
      var opt = document.createElement('option');
      opt.value = n.id;
      opt.textContent = n.name + '支 · 3 代';
      select.appendChild(opt);
    });
  }

  function mountTree() {
    var root = document.getElementById('treeRoot');
    if (!root) return;
    var params = new URLSearchParams(location.search);
    var rootId = params.get('root');
    var depth = Math.max(1, Math.min(6, Number(params.get('depth')) || 3));
    var branch = rootId ? findPerson(rootId) : null;
    var list = branch ? [branch] : treeData;
    var limit = branch ? depth : 99;
    var ul = document.createElement('ul');
    list.forEach(function (p) { ul.appendChild(renderNode(p, limit, 1)); });
    root.appendChild(ul);

    var hint = document.getElementById('branchHint');
    if (hint) {
      hint.textContent = branch
        ? '当前视图：以 ' + branch.name + ' 为根，显示 ' + depth + ' 代 · 点「展开此支」继续下钻'
        : '全谱视图：共 ' + allNodes().length + ' 人、六世 · 点节点上的「展开此支」可切到分支视图';
    }
    var filter = document.getElementById('rootFilter');
    if (filter && branch) {
      filter.value = branch.id;
      var rootLi = root.querySelector('li[data-id="' + branch.id + '"]');
      if (rootLi) rootLi.classList.add('branch-root');
    }
  }

  function expandAll(collapsed) {
    document.querySelectorAll('#treeRoot li').forEach(function (li) {
      li.classList.toggle('collapsed', collapsed);
      var btn = li.querySelector(':scope > .node > .node-toggle');
      if (btn && !btn.classList.contains('leaf')) {
        btn.textContent = collapsed ? '+' : '\u2212';
        btn.setAttribute('aria-expanded', String(!collapsed));
      }
    });
  }

  function bindTreeToolbar() {
    var rootFilter = document.getElementById('rootFilter');
    if (rootFilter) {
      rootFilter.addEventListener('change', function () {
        location.href = this.value === 'all' ? 'tree.html' : 'tree.html?root=' + this.value + '&depth=3';
      });
    }
    var genFilter = document.getElementById('genFilter');
    if (genFilter) {
      genFilter.addEventListener('change', function () {
        var max = genFilter.value === 'all' ? 99 : Number(genFilter.value);
        document.querySelectorAll('#treeRoot li').forEach(function (li) {
          li.classList.toggle('dim', Number(li.dataset.gen) > max);
        });
      });
    }
    var search = document.getElementById('treeSearch');
    if (search) {
      search.addEventListener('input', function () {
        var kw = search.value.trim();
        document.querySelectorAll('#treeRoot .node').forEach(function (n) { n.classList.remove('hit'); });
        if (!kw) return;
        document.querySelectorAll('#treeRoot .node-name').forEach(function (a) {
          if (a.textContent.indexOf(kw) !== -1) {
            var node = a.closest('.node');
            node.classList.add('hit');
            var parent = node.parentElement;
            while (parent && parent !== document.getElementById('treeRoot')) {
              if (parent.tagName === 'LI' && parent.classList.contains('collapsed')) {
                parent.classList.remove('collapsed');
                var btn = parent.querySelector(':scope > .node > .node-toggle');
                if (btn) { btn.textContent = '\u2212'; btn.setAttribute('aria-expanded', 'true'); }
              }
              parent = parent.parentElement;
            }
          }
        });
      });
    }
    var expandBtn = document.getElementById('expandAll');
    var collapseBtn = document.getElementById('collapseAll');
    if (expandBtn) expandBtn.addEventListener('click', function () { expandAll(false); });
    if (collapseBtn) collapseBtn.addEventListener('click', function () { expandAll(true); });
  }

  document.addEventListener('DOMContentLoaded', function () {
    fillBranchOptions();
    mountTree();
    bindTreeToolbar();
  });
})();
