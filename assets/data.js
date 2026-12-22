/* 华夏总谱 demo：统一数据查询层。依赖 data/bundle.js，无外部库。 */
(function () {
  'use strict';

  var D = window.DEMO_DATA || {};
  var MAIN_G = 'he-2024';

  function all(name) { return D[name] || []; }

  function person(id) {
    if (!id) return null;
    // 支持 person.html?id=p0009 与 person.html?id=he-2024-p0009 两种写法
    var full = /^p\d+$/.test(id) ? MAIN_G + '-' + id : id;
    return all('persons').filter(function (p) { return p.id === full; })[0] || null;
  }

  function genealogy(id) {
    if (!id) return null;
    return all('genealogies').filter(function (g) { return g.id === id; })[0] || null;
  }

  function surname(id) {
    if (!id) return null;
    return all('surnames').filter(function (s) { return s.id === id || s.slug === id; })[0] || null;
  }

  function byGenealogy(gid) {
    return all('persons').filter(function (p) { return p.genealogy_id === gid; });
  }

  function bySurname(sid) {
    return all('genealogies').filter(function (g) { return g.surname_id === sid; });
  }

  // 关系：返回 [{type, person, label}]，type 是展示名
  // relations.json 里每条父子关系正反各存一遍（father + son），这里按人物去重
  function relations(pid) {
    var p = typeof pid === 'string' ? person(pid) : pid;
    if (!p) return [];
    var gid = p.genealogy_id;
    var seen = {};
    var out = [];
    all('relations').forEach(function (r) {
      if (r.genealogy_id !== gid) return;
      var other = null;
      var label = '';
      if (r.from === p.id && r.to) {
        other = r.to; label = r.type === 'father' ? '子' : r.type === 'son' ? '父' : r.type;
      } else if (r.to === p.id && r.from) {
        other = r.from; label = r.type === 'father' ? '父' : r.type === 'son' ? '子' : r.type;
      } else if (r.from === p.id && r.type === 'spouse' && r.target_name) {
        out.push({ type: '配', name: r.target_name });
        return;
      }
      if (!other || seen[other]) return;
      var target = person(other);
      if (!target) return;
      seen[other] = true;
      out.push({ type: label, person: target });
    });
    // 父亲方再补出兄弟姐妹，便于从任一人物页横向跳转
    var father = out.filter(function (x) { return x.type === '父'; })[0];
    if (father) {
      all('relations').forEach(function (r) {
        if (r.type === 'father' && r.from === father.person.id && r.to && r.to !== p.id) {
          var sib = person(r.to);
          if (sib && !seen[sib.id]) {
            seen[sib.id] = true;
            out.push({ type: '兄弟', person: sib });
          }
        }
      });
    }
    return out;
  }

  function media(pid) {
    return all('media').filter(function (m) { return m.person_id === pid; });
  }

  function memoir(pid) {
    return all('memoirs').filter(function (m) { return m.person_id === pid; })[0] || null;
  }

  function evaluations(pid) {
    return all('evaluations').filter(function (e) { return e.person_id === pid; });
  }

  function source(pid) {
    return all('sources').filter(function (s) { return s.person_id === pid; })[0] || null;
  }

  function lineage() { return D.lineage || []; }

  function lineageNode(id) {
    var short = /^he-2024-(p\d+)$/.exec(id || '');
    var key = short ? short[1] : id;
    var found = null;
    function walk(list) {
      list.forEach(function (n) {
        if (n.id === key) found = n;
        if (n.children) walk(n.children);
      });
    }
    walk(lineage());
    return found;
  }

  function search(q, sid, gid) {
    var kw = (q || '').trim();
    return all('persons').filter(function (p) {
      if (sid) {
        var g = genealogy(p.genealogy_id);
        if (!g || g.surname_id !== sid) return false;
      }
      if (gid && p.genealogy_id !== gid) return false;
      if (!kw) return true;
      var hay = [p.name].concat(p.alias || []).concat([p.native_place, p.rank]).join(' ');
      return hay.indexOf(kw) !== -1;
    });
  }

  function years(p) {
    return (p.birth_year || '?') + '—' + (p.death_year || '?');
  }

  // 书封面用：姓 + 支派简称（避免「何 / 何家渡股」这种重复）
  function bookLabel(g) {
    if (!g) return { name: '', sub: '' };
    var s = surname(g.surname_id);
    var sName = s ? s.name : '';
    var sub = (g.branch || String(g.name || '').replace(sName, '')).replace(/[·\s]/g, '').slice(0, 5);
    if (sName && sub.indexOf(sName) === 0 && sub.length - sName.length >= 2) sub = sub.slice(sName.length);
    return { name: sName ? sName + '氏' : '', sub: sub };
  }

  function genLabel(pid) {
    var node = lineageNode(pid);
    return node ? node.gen + '世' : '';
  }

  window.DemoDB = {
    all: all, person: person, genealogy: genealogy, surname: surname,
    byGenealogy: byGenealogy, bySurname: bySurname, relations: relations,
    media: media, memoir: memoir, evaluations: evaluations, source: source,
    lineage: lineage, lineageNode: lineageNode, search: search,
    years: years, genLabel: genLabel, bookLabel: bookLabel, mainGenealogy: MAIN_G
  };
})();
