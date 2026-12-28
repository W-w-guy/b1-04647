(function () {
  "use strict";
  var SCENE = "bounce";
  var DATA = null;
  var state = { steps: 0, hits: 0, playing: false, raf: 0, x1: 120, x2: 780, y: 0, vy: 0, v1: 0, v2: 0, last: 0 };

  function el(id) { return document.getElementById(id); }
  function num(v) { return Number(v); }
  function fmt(v) { return (Math.abs(v) < 1e-9 ? 0 : v).toFixed(3); }

  function computeCollision(a, b, c, d, e) {
    var tot = a + b;
    var nv1 = ((a - e * b) * c + (1 + e) * b * d) / tot;
    var nv2 = ((b - e * a) * d + (1 + e) * a * c) / tot;
    var p0 = a * c + b * d;
    var p1 = a * nv1 + b * nv2;
    var k0 = 0.5 * a * c * c + 0.5 * b * d * d;
    var k1 = 0.5 * a * nv1 * nv1 + 0.5 * b * nv2 * nv2;
    return { v1: nv1, v2: nv2, p0: p0, p1: p1, k0: k0, k1: k1, loss: k0 - k1 };
  }

  function computeBounce(a, h0, g, kmax, e) {
    var hs = [];
    for (var k = 1; k <= 6; k++) {
      hs.push(k <= kmax ? h0 * Math.pow(e, 2 * k) : null);
    }
    return { hs: hs, impact: Math.sqrt(2 * g * h0) };
  }

  function modeText(e) {
    if (SCENE === "collision") {
      if (e >= 1) { return "完全弹性碰撞"; }
      if (e <= 0) { return "完全非弹性碰撞"; }
      return "非弹性碰撞";
    }
    if (e >= 1) { return "完全弹性弹跳"; }
    if (e <= 0) { return "完全不弹"; }
    return "非弹性弹跳";
  }

  function outLabels() {
    return SCENE === "collision"
      ? ["甲车末速（m/s）", "乙车末速（m/s）", "碰前动量（kg·m/s）", "碰后动量（kg·m/s）", "碰前动能（J）", "碰后动能（J）", "动能损失（J）"]
      : ["第 1 次反弹高度（m）", "第 2 次反弹高度（m）", "第 3 次反弹高度（m）", "第 4 次反弹高度（m）", "第 5 次反弹高度（m）", "第 6 次反弹高度（m）", "首次落地速度（m/s）"];
  }

  function buildInputs() {
    var box = el("inputs");
    box.innerHTML = "";
    DATA.inputs.forEach(function (it) {
      var lab = document.createElement("label");
      lab.className = "fld";
      lab.appendChild(document.createTextNode(it.label + "（" + it.unit + "）"));
      var inp = document.createElement("input");
      inp.type = "number";
      inp.id = "in_" + it.key;
      inp.setAttribute("data-key", it.key);
      inp.min = it.min; inp.max = it.max; inp.step = it.step;
      inp.value = it.value;
      inp.addEventListener("change", recalc);
      inp.addEventListener("input", recalc);
      lab.appendChild(inp);
      box.appendChild(lab);
    });
    var oc = el("outs");
    oc.innerHTML = "";
    outLabels().forEach(function (t, i) {
      var d = document.createElement("div");
      d.className = "out";
      d.innerHTML = "<b id='o" + (i + 1) + "'>—</b><span>" + t + "</span>";
      oc.appendChild(d);
    });
  }

  function readInputs() {
    var v = {};
    DATA.inputs.forEach(function (it) { v[it.key] = num(el("in_" + it.key).value); });
    return v;
  }

  function setOuts(vals) {
    for (var i = 0; i < 7; i++) {
      var e = el("o" + (i + 1));
      if (!e) { continue; }
      e.textContent = (vals[i] === null || vals[i] === undefined) ? "—" : fmt(vals[i]);
    }
  }

  function recalc() {
    var v = readInputs();
    var keys = DATA.inputs.map(function (x) { return x.key; });
    var a = v[keys[0]], b = v[keys[1]], c = v[keys[2]], d = v[keys[3]], e = v[keys[4]];
    var err = "";
    if (!isFinite(a) || a <= 0) { err = "质量必须大于 0"; }
    if (!err && SCENE === "collision" && (!isFinite(b) || b <= 0)) { err = "质量必须大于 0"; }
    if (!err && SCENE === "bounce") {
      if (!isFinite(b) || b <= 0) { err = "初始高度必须大于 0"; }
      if (!isFinite(c) || c <= 0) { err = "重力加速度必须大于 0"; }
    }
    if (e > 1) { e = 1; el("in_e").value = 1; }
    if (e < 0) { e = 0; el("in_e").value = 0; }
    el("err").textContent = err;
    if (err) {
      el("modeBadge").textContent = "输入无效";
      setOuts([null, null, null, null, null, null, null]);
      return;
    }
    el("modeBadge").textContent = modeText(e);
    if (SCENE === "collision") {
      var r = computeCollision(a, b, c, d, e);
      setOuts([r.v1, r.v2, r.p0, r.p1, r.k0, r.k1, r.loss]);
      state.v1 = c * 40; state.v2 = d * 40;
    } else {
      var r2 = computeBounce(a, b, c, d, e);
      setOuts([r2.hs[0], r2.hs[1], r2.hs[2], r2.hs[3], r2.hs[4], r2.hs[5], r2.impact]);
      state.y = 0; state.vy = 0;
    }
  }

  function renderTable() {
    var tb = el("tbody");
    tb.innerHTML = "";
    el("c1").textContent = SCENE === "collision" ? "甲车末速" : "第 1 次高度";
    el("c2").textContent = SCENE === "collision" ? "乙车末速" : "第 2 次高度";
    el("c3").textContent = SCENE === "collision" ? "动量(碰前→碰后)" : "第 3 次高度";
    el("c4").textContent = SCENE === "collision" ? "动能损失" : "第 4 次高度";
    DATA.presets.forEach(function (p) {
      var tr = document.createElement("tr");
      tr.setAttribute("data-rid", p.id);
      var c = [];
      if (SCENE === "collision") {
        var r = computeCollision(p.a, p.b, p.c, p.d, p.e);
        c = [r.v1, r.v2, r.p0 + " → " + r.p1, r.loss];
      } else {
        var r2 = computeBounce(p.a, p.b, p.c, p.d, p.e);
        c = [r2.hs[0], r2.hs[1], r2.hs[2], r2.hs[3]];
      }
      var html = "<td>" + p.id + "</td><td>" + p.name + "</td>";
      c.forEach(function (x, i) {
        html += "<td data-col='" + (i + 1) + "'>" + (typeof x === "number" ? fmt(x) : x) + "</td>";
      });
      tr.innerHTML = html;
      tr.addEventListener("click", function () { applyPreset(p.id); });
      tb.appendChild(tr);
    });
  }

  function applyPreset(rid) {
    var p = null;
    DATA.presets.forEach(function (x) { if (x.id === rid) { p = x; } });
    if (!p) { return; }
    var keys = DATA.inputs.map(function (x) { return x.key; });
    el("in_" + keys[0]).value = p.a;
    el("in_" + keys[1]).value = p.b;
    el("in_" + keys[2]).value = p.c;
    el("in_" + keys[3]).value = p.d;
    el("in_e").value = p.e;
    el("presetSel").value = rid;
    var rows = document.querySelectorAll("#tbody tr");
    for (var i = 0; i < rows.length; i++) { rows[i].classList.toggle("sel", rows[i].getAttribute("data-rid") === rid); }
    recalc();
  }

  function draw() {
    var cv = el("cv");
    var ctx = cv.getContext("2d");
    ctx.clearRect(0, 0, cv.width, cv.height);
    ctx.fillStyle = "#dfe7ef";
    ctx.fillRect(0, 200, cv.width, 40);
    if (SCENE === "collision") {
      ctx.fillStyle = "#1c5f9e";
      ctx.fillRect(state.x1 - 30, 120, 60, 80);
      ctx.fillStyle = "#c92a2a";
      ctx.fillRect(state.x2 - 30, 120, 60, 80);
      ctx.fillStyle = "#16181d";
      ctx.font = "14px system-ui";
      ctx.fillText("小球 x=" + (state.x1 - 30).toFixed(0), state.x1 - 40, 112);
      ctx.fillText("地面 x=" + (state.x2 - 30).toFixed(0), state.x2 - 40, 112);
    } else {
      ctx.beginPath();
      ctx.arc(450, 200 - state.y, 18, 0, Math.PI * 2);
      ctx.fillStyle = "#1c5f9e";
      ctx.fill();
      ctx.fillStyle = "#16181d";
      ctx.font = "14px system-ui";
      ctx.fillText("高度 y=" + state.y.toFixed(2) + " m", 470, 120);
    }
  }

  function step(dt) {
    var v = readInputs();
    var keys = DATA.inputs.map(function (x) { return x.key; });
    var e = Math.min(1, Math.max(0, v[keys[4]]));
    if (SCENE === "collision") {
      state.x1 += state.v1 * dt;
      state.x2 += state.v2 * dt;
      if (state.x1 + 30 >= state.x2 - 30) {
        var r = computeCollision(v[keys[0]], v[keys[1]], v[keys[2]], v[keys[3]], e);
        state.v1 = r.v1 * 40; state.v2 = r.v2 * 40;
        state.x1 = state.x2 - 60;
        state.hits += 1;
      }
      state.x1 = Math.max(30, Math.min(870, state.x1));
      state.x2 = Math.max(30, Math.min(870, state.x2));
    } else {
      var g = v[keys[2]];
      state.vy -= g * dt;
      state.y += state.vy * dt;
      if (state.y <= 0) {
        state.y = 0;
        if (state.vy < -0.05) {
          state.vy = -state.vy * e;
          state.hits += 1;
        } else { state.vy = 0; }
      }
    }
    state.steps += 1;
    el("stepCount").textContent = state.steps;
    el("hitCount").textContent = state.hits;
  }

  function frame(ts) {
    if (!state.playing) { return; }
    if (!state.last) { state.last = ts; }
    var dt = Math.min(0.05, (ts - state.last) / 1000);
    state.last = ts;
    step(dt);
    draw();
    state.raf = requestAnimationFrame(frame);
  }

  function play() {
    if (state.playing) { return; }
    state.playing = true;
    state.last = 0;
    state.raf = requestAnimationFrame(frame);
  }

  function pause() {
    state.playing = false;
    if (state.raf) { cancelAnimationFrame(state.raf); }
  }

  function reset() {
    pause();
    state.steps = 0; state.hits = 0; state.last = 0;
    el("stepCount").textContent = "0";
    el("hitCount").textContent = "0";
    var v = readInputs();
    var keys = DATA.inputs.map(function (x) { return x.key; });
    if (SCENE === "collision") { state.v1 = v[keys[2]] * 40; state.v2 = v[keys[3]] * 40; }
    state.x1 = 120; state.x2 = 780; state.y = 0; state.vy = 0;
    draw();
  }

  function init() {
    buildInputs();
    var sel = el("presetSel");
    sel.innerHTML = "";
    DATA.presets.forEach(function (p) {
      var o = document.createElement("option");
      o.value = p.id; o.textContent = p.id + " · " + p.name;
      sel.appendChild(o);
    });
    el("applyBtn").addEventListener("click", function () { applyPreset(el("presetSel").value); });
    el("playBtn").addEventListener("click", play);
    el("pauseBtn").addEventListener("click", pause);
    el("resetBtn").addEventListener("click", reset);
    renderTable();
    recalc();
    reset();
  }

  fetch("../data.json").then(function (r) { return r.json(); }).then(function (d) {
    DATA = d;
    init();
  });
})();
