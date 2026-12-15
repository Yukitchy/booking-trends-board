/* 教え方チップス → 生徒向け英語1枚ペラ画像（canvas で描いて PNG 保存）
   使い方：
     TipSheet.render(data, style)  → <canvas>（data は TIPS_EN の1件）
     TipSheet.save(data, style, id) → iPhone は共有シート（「画像を保存」）、PCはダウンロード
   style：wideQuiz（横長の早見表＋確認問題・本番ボタン）/ phone（スマホ縦カード）/ print（印刷向けプリント）/ wide（横長の早見表）/ diagram（図だけ）/ worksheet（練習問題つき）
   宛名・日付・生徒名は描かない（データにも持たない）。 */
(function () {
  const FF = '"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Noto Sans CJK JP",-apple-system,"Helvetica Neue",Arial,sans-serif';
  const C = { navy: "#14265e", deep: "#0b2a7a", blue: "#2563eb", yellow: "#ffe45c", gold: "#d9a400", brown: "#8a6d00",
    bg: "#fffdf4", line: "#dbe6ff", soft: "#f4f7ff", mut: "#5b6b93", cream: "#fff8cc", creamLine: "#f0e3a8",
    okBg: "#dcfce7", ok: "#166534", ngBg: "#fee2e2", ng: "#991b1b", white: "#ffffff" };

  /* ---------- 描画の下回り（on=false のときは測るだけ） ---------- */
  function G(ctx, on) { this.c = ctx; this.on = on; }
  G.prototype.dry = function () { return new G(this.c, false); };
  G.prototype.f = function (px, wt) { this.c.font = (wt || 400) + " " + px + "px " + FF; };
  G.prototype.w = function (t, px, wt) { this.f(px, wt); return this.c.measureText(t).width; };
  const CJK = /[⺀-鿿豈-﫿＀-￯　-〿]/;
  const CLOSE = /^[。、，．）」』！？・：；）\)\]\.,!?:;]$/;
  const OPEN = /^[（「『\(\[]$/;
  function tokens(t) {
    const raw = t.match(/[⺀-鿿豈-﫿＀-￯　-〿]|[^\s⺀-鿿豈-﫿＀-￯　-〿]+\s*|\s+/g) || [];
    const out = [];
    for (let i = 0; i < raw.length; i++) {
      const k = raw[i];
      if (out.length && CLOSE.test(k.trim()) && k.trim().length === 1) { out[out.length - 1] += k; continue; }
      if (out.length && OPEN.test(out[out.length - 1])) { out[out.length - 1] += k; continue; }
      out.push(k);
    }
    return out;
  }
  G.prototype.wrap = function (t, maxW, px, wt) {
    this.f(px, wt);
    const lines = [];
    String(t).split("\n").forEach(par => {
      let line = "";
      tokens(par).forEach(tok => {
        const test = line + tok;
        if (line && this.c.measureText(test.trimEnd()).width > maxW) { lines.push(line.trimEnd()); line = tok.trimStart(); }
        else line = test;
      });
      lines.push(line.trimEnd());
    });
    return lines;
  };
  /* 段落：行の箱の中央に textBaseline=middle で置く。戻り値は高さ */
  G.prototype.text = function (t, x, y, o) {
    const px = o.px, wt = o.wt || 400, L = Math.round(px * (o.lh || 1.5));
    const lines = o.w ? this.wrap(t, o.w, px, wt) : [String(t)];
    if (this.on) {
      this.f(px, wt); const c = this.c;
      c.fillStyle = o.color || C.navy; c.textBaseline = "middle";
      c.textAlign = o.align || "left";
      lines.forEach((ln, i) => {
        const yy = y + i * L + L / 2;
        if (o.mark) { const mw = c.measureText(ln).width; const mx = o.align === "center" ? x - mw / 2 : x; c.fillStyle = o.mark; c.fillRect(mx - 4, yy + px * 0.08, mw + 8, px * 0.42); c.fillStyle = o.color || C.navy; }
        c.fillText(ln, x, yy);
      });
      c.textAlign = "left";
    }
    return lines.length * L;
  };
  /* 実際の字の外形で上下左右ぴったり中央に置く（ピル・丸の中の字用） */
  G.prototype.center = function (t, cx, cy, px, wt, color) {
    if (!this.on) return;
    const c = this.c; this.f(px, wt); c.textBaseline = "alphabetic"; c.textAlign = "left";
    const m = c.measureText(t);
    const asc = m.actualBoundingBoxAscent, desc = m.actualBoundingBoxDescent;
    const l = m.actualBoundingBoxLeft, r = m.actualBoundingBoxRight;
    c.fillStyle = color; c.fillText(t, cx + (l - r) / 2, cy + (asc - desc) / 2);
  };
  G.prototype.rr = function (x, y, w, h, r, fill, stroke, lw) {
    if (!this.on) return;
    const c = this.c; c.beginPath();
    if (c.roundRect) c.roundRect(x, y, w, h, r);
    else { c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw || 2; c.stroke(); }
  };
  G.prototype.circle = function (cx, cy, r, fill, stroke, lw) {
    if (!this.on) return;
    const c = this.c; c.beginPath(); c.arc(cx, cy, r, 0, Math.PI * 2);
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); }
  };
  G.prototype.hline = function (x1, x2, y, color, lw, dash) {
    if (!this.on) return;
    const c = this.c; c.save(); c.beginPath(); c.setLineDash(dash || []); c.strokeStyle = color; c.lineWidth = lw;
    c.moveTo(x1, y); c.lineTo(x2, y); c.stroke(); c.restore();
  };
  /* ピル：幅を返す。h 指定、文字は外形で中央 */
  G.prototype.pill = function (t, x, y, o) {
    const w = o.minW ? Math.max(o.minW, this.w(t, o.px, o.wt) + o.padX * 2) : this.w(t, o.px, o.wt) + o.padX * 2;
    const xx = o.right ? x - w : x;
    this.rr(xx, y, w, o.h, o.r == null ? o.h / 2 : o.r, o.bg, o.stroke, o.lw);
    this.center(t, xx + w / 2, y + o.h / 2, o.px, o.wt, o.color);
    return w;
  };
  G.prototype.badge = function (t, cx, cy, r, bg, color, px) { this.circle(cx, cy, r, bg); this.center(t, cx, cy, px, 900, color); };
  /* 箱：中身を先に測ってから背景を描く */
  G.prototype.box = function (x, y, w, pad, st, inner) {
    const ih = inner(this.dry(), x + pad, y + pad, w - pad * 2);
    const h = ih + pad * 2;
    if (st.shadow) this.rr(x, y + st.shadow, w, h, st.r, st.shadowColor || "#eaf0ff");
    this.rr(x, y, w, h, st.r, st.bg, st.stroke, st.lw);
    if (this.on) inner(this, x + pad, y + pad, w - pad * 2);
    return h;
  };

  /* 図：点線の上に 札／ずっと／1点／2本同時 */
  function track(g, x, y, w, h, d) {
    if (!d || !g.on) return;
    const mid = y + h / 2;
    g.hline(x, x + w, mid, "#b9cdf7", Math.max(2, h * 0.035), [h * 0.09, h * 0.08]);
    const a = x + w * 0.04, b = x + w * 0.96;
    if (d.type === "sign") {
      const px = Math.round(h * 0.34), sh = Math.round(h * 0.62);
      g.pill(d.text, a, mid - sh / 2, { px, wt: 900, padX: px * 0.75, h: sh, r: sh * 0.24, bg: C.navy, color: C.white });
    } else if (d.type === "bar") {
      const t = h * 0.3; g.rr(a, mid - t / 2, b - a, t, t / 2, C.blue);
    } else if (d.type === "dot") {
      const t = h * 0.14; g.rr(a, mid - t / 2, b - a, t, t / 2, C.blue);
      g.circle(a + (b - a) * (d.at == null ? 0.6 : d.at), mid, h * 0.25, C.yellow, C.navy, h * 0.085);
    } else if (d.type === "double") {
      const t = h * 0.2, gap = h * 0.08;
      g.rr(a, mid - gap / 2 - t, b - a, t, t / 2, C.blue);
      g.rr(a, mid + gap / 2, b - a, t, t / 2, C.gold);
    }
  }
  /* 見分け方の1行：番号・質問・答えのピルを、行の高さの中央でそろえる */
  function checkRow(g, x, y, w, i, q, a, o) {
    const aw = g.w(a, o.apx, 900) + o.apad * 2;
    const qw = w - o.indent - aw - o.gap;
    const th = g.dry().text(q, 0, 0, { px: o.qpx, wt: 700, w: qw, lh: 1.5 });
    const rh = Math.max(o.minH, th);
    g.text(q, x + o.indent, y + (rh - th) / 2, { px: o.qpx, wt: 700, color: C.navy, w: qw, lh: 1.5 });
    g.badge(String(i + 1), x + o.br, y + rh / 2, o.br, C.navy, C.yellow, o.bpx);
    g.pill(a, x + w, y + rh / 2 - o.minH / 2, { px: o.apx, wt: 900, padX: o.apad, h: o.minH, bg: C.blue, color: C.white, right: true });
    return rh;
  }
  function blank(s) { return String(s).replace(/（　）/g, "（ ＿＿＿ ）"); }
  function secTitle(g, t, x, y, px, color) {
    g.rr(x, y + px * 0.2, px * 0.2, px * 1.1, px * 0.1, C.blue);
    g.text(t, x + px * 0.45, y, { px, wt: 900, color: color || C.deep, lh: 1.5 });
    return Math.round(px * 1.5);
  }

  /* ---------- 1 スマホ縦カード ---------- */
  function phone(g, d, W) {
    const P = 64, CW = W - P * 2;
    let y = 0;
    const head = (gg, yy) => {
      let h = 72;
      gg.pill(d.level, P, yy + h, { px: 26, wt: 800, padX: 22, h: 50, bg: C.yellow, color: C.navy }); h += 50 + 26;
      h += gg.text(d.title, P, yy + h, { px: 58, wt: 900, color: C.white, w: CW, lh: 1.3 }) + 14;
      h += gg.text(d.heading, P, yy + h, { px: 38, wt: 800, color: C.yellow, w: CW, lh: 1.35 }) + 20;
      h += gg.text(d.summary, P, yy + h, { px: 29, wt: 500, color: "#dbe6ff", w: CW, lh: 1.6 });
      return h + 64;
    };
    const hh = head(g.dry(), 0);
    if (g.on) g.rr(0, 0, W, hh, 0, C.navy);
    head(g, 0); y = hh + 56;

    y += secTitle(g, "The patterns", P, y, 36) + 20;
    d.items.forEach(it => {
      y += g.box(P, y, CW, 40, { r: 30, bg: C.white, stroke: C.line, lw: 3, shadow: 8 }, (gg, x, yy, w) => {
        let h = 0;
        const jw = gg.w(it.jp, 64, 900);
        gg.text(it.jp, x, yy, { px: 64, wt: 900, color: C.deep, lh: 1.25 });
        gg.pill(it.read, x + jw + 20, yy + 16, { px: 26, wt: 800, padX: 20, h: 48, bg: "#eaf0ff", color: C.blue });
        h += 80 + 6;
        h += gg.text(it.key, x, yy + h, { px: 34, wt: 900, color: C.brown, w, lh: 1.4 }) + 18;
        if (it.diagram) { gg.rr(x, yy + h, w, 104, 18, C.soft); track(gg, x + 26, yy + h + 4, w - 52, 96, it.diagram); h += 104 + 20; }
        h += gg.text(it.gist, x, yy + h, { px: 30, wt: 500, color: C.navy, w, lh: 1.55 }) + 18;
        [["Form", it.form], ["Note", it.who]].forEach(([lab, val]) => {
          if (!val) return;
          gg.pill(lab, x, yy + h + 3, { px: 22, wt: 800, padX: 0, minW: 96, h: 40, bg: C.navy, color: C.white });
          h += Math.max(46, gg.text(val, x + 116, yy + h, { px: 28, wt: 700, color: C.deep, w: w - 116, lh: 1.6 })) + 10;
        });
        if (it.ex) {
          h += 8;
          h += gg.box(x, yy + h, w, 22, { r: 16, bg: C.cream }, (g3, x3, y3, w3) => {
            let k = g3.text(it.ex[0], x3, y3, { px: 32, wt: 700, color: C.navy, w: w3, lh: 1.5 });
            k += g3.text(it.ex[1], x3, y3 + k, { px: 26, wt: 500, color: C.mut, w: w3, lh: 1.5 });
            return k;
          });
        }
        return h;
      }) + 32;
    });

    if (d.check && d.check.length) {
      y += 24 + secTitle(g, "How to choose", P, y + 24, 36) + 20;
      y += g.box(P, y, CW, 36, { r: 30, bg: C.cream, stroke: C.creamLine, lw: 3 }, (gg, x, yy, w) => {
        let h = 0;
        d.check.forEach(([q, a], i) => {
          if (i) { gg.hline(x, x + w, yy + h + 12, C.creamLine, 2); h += 24; }
          h += checkRow(gg, x, yy + h, w, i, q, a, { qpx: 29, apx: 30, apad: 22, minH: 56, indent: 66, gap: 20, br: 22, bpx: 24 });
        });
        return h;
      }) + 32;
    }

    if (d.mistakes && d.mistakes.length) {
      y += 24 + secTitle(g, "Common mistakes", P, y + 24, 36) + 20;
      y += g.box(P, y, CW, 36, { r: 30, bg: C.white, stroke: C.line, lw: 3, shadow: 8 }, (gg, x, yy, w) => {
        let h = 0;
        d.mistakes.forEach(([ng, ok, why], i) => {
          if (i) { gg.hline(x, x + w, yy + h + 16, C.line, 2); h += 32; }
          gg.badge("×", x + 22, yy + h + 24, 22, C.ngBg, C.ng, 28);
          h += gg.text(ng, x + 64, yy + h, { px: 30, wt: 700, color: C.ng, w: w - 64, lh: 1.6 }) + 6;
          gg.badge("○", x + 22, yy + h + 24, 22, C.okBg, C.ok, 26);
          h += gg.text(ok, x + 64, yy + h, { px: 30, wt: 700, color: C.navy, w: w - 64, lh: 1.6 }) + 4;
          h += gg.text(why, x + 64, yy + h, { px: 26, wt: 500, color: C.mut, w: w - 64, lh: 1.5 });
        });
        return h;
      }) + 32;
    }

    if (d.notes && d.notes.length) {
      y += 24 + secTitle(g, "Good to know", P, y + 24, 36) + 16;
      d.notes.forEach(n => {
        g.circle(P + 9, y + 23, 7, C.gold);
        y += g.text(n, P + 32, y, { px: 27, wt: 500, color: C.navy, w: CW - 32, lh: 1.6 }) + 12;
      });
      y += 20;
    }

    if (d.quiz && d.quiz.length) {
      y += 24 + secTitle(g, "Try it", P, y + 24, 36) + 16;
      let cx = P;
      g.text("Choose:", cx, y, { px: 26, wt: 800, color: C.mut, lh: 2 }); cx += g.w("Choose:", 26, 800) + 16;
      (d.choices || []).forEach(ch => { cx += g.pill(ch, cx, y + 3, { px: 28, wt: 900, padX: 20, h: 46, bg: C.yellow, color: C.navy }) + 12; });
      y += 52 + 18;
      d.quiz.forEach((q, i) => {
        g.badge(String(i + 1), P + 22, y + 25, 22, C.blue, C.white, 24);
        let h = g.text(blank(q[0]), P + 62, y, { px: 32, wt: 700, color: C.navy, w: CW - 62, lh: 1.55 });
        h += g.text(q[1], P + 62, y + h, { px: 25, wt: 500, color: C.mut, w: CW - 62, lh: 1.5 });
        y += h + 22;
      });
      y += 10;
      g.hline(P, W - P, y, "#b9cdf7", 3, [12, 10]); y += 26;
      y += g.text("Answers", P, y, { px: 26, wt: 900, color: C.mut, lh: 1.5 }) + 6;
      d.quiz.forEach((q, i) => {
        y += g.text((i + 1) + "  " + q[2] + "  —  " + q[3], P, y, { px: 25, wt: 600, color: C.mut, w: CW, lh: 1.55 }) + 2;
      });
    }
    return y + 72;
  }

  /* ---------- 2 A4プリント ---------- */
  function print(g, d, W) {
    const P = 84, CW = W - P * 2;
    let y = 76;
    g.pill(d.level, P, y, { px: 20, wt: 800, padX: 16, h: 38, bg: C.yellow, color: C.navy }); y += 38 + 18;
    y += g.text(d.title, P, y, { px: 54, wt: 900, color: C.deep, w: CW, lh: 1.3 }) + 6;
    y += g.text(d.heading, P, y, { px: 32, wt: 800, color: C.navy, w: CW, lh: 1.45, mark: C.yellow }) + 14;
    y += g.text(d.summary, P, y, { px: 23, wt: 500, color: C.navy, w: CW, lh: 1.65 }) + 22;
    g.hline(P, W - P, y, C.navy, 4); y += 30;

    y += secTitle(g, "At a glance", P, y, 28) + 12;
    const c1 = 190, c2 = 330, gap = 28, c3 = CW - c1 - c2 - gap * 2;
    d.items.forEach((it, i) => {
      const dr = g.dry();
      const h3 = dr.text(it.key, 0, 0, { px: 23, wt: 900, w: c3, lh: 1.45 }) + 4 + dr.text(it.gist, 0, 0, { px: 20, wt: 500, w: c3, lh: 1.55 });
      const rh = Math.max(84, h3) + 28;
      if (i) g.hline(P, W - P, y, C.line, 2);
      const top = y + 14;
      g.text(it.jp, P, top, { px: 38, wt: 900, color: C.deep, lh: 1.3 });
      g.text(it.read, P, top + 50, { px: 19, wt: 700, color: C.mut, lh: 1.4 });
      g.rr(P + c1, top + (rh - 28) / 2 - 33, c2, 66, 12, C.soft);
      track(g, P + c1 + 14, top + (rh - 28) / 2 - 30, c2 - 28, 60, it.diagram);
      let k = g.text(it.key, P + c1 + c2 + gap * 2, top, { px: 23, wt: 900, color: C.brown, w: c3, lh: 1.45 }) + 4;
      g.text(it.gist, P + c1 + c2 + gap * 2, top + k, { px: 20, wt: 500, color: C.navy, w: c3, lh: 1.55 });
      y += rh;
    });
    y += 22;

    y += secTitle(g, "How to use it", P, y, 28) + 12;
    const cols = [150, 300, 230, CW - 680];
    const headH = 46;
    const xs = cols.reduce((a, w, i) => (a.push(i ? a[i - 1] + cols[i - 1] : P), a), []);
    const rowsH = d.items.map(it => {
      const dr = g.dry();
      return Math.max(dr.text(it.form, 0, 0, { px: 20, wt: 700, w: cols[1] - 24, lh: 1.5 }),
        dr.text(it.who || "—", 0, 0, { px: 20, wt: 500, w: cols[2] - 24, lh: 1.5 }),
        dr.text(it.ex[0], 0, 0, { px: 20, wt: 700, w: cols[3] - 24, lh: 1.5 }) + dr.text(it.ex[1], 0, 0, { px: 17, wt: 500, w: cols[3] - 24, lh: 1.5 })) + 24;
    });
    const tH = headH + rowsH.reduce((a, b) => a + b, 0);
    g.rr(P, y, CW, tH, 14, C.white, C.line, 2);
    if (g.on) { g.c.save(); g.c.beginPath(); g.c.roundRect ? g.c.roundRect(P, y, CW, headH, [14, 14, 0, 0]) : g.c.rect(P, y, CW, headH); g.c.fillStyle = C.blue; g.c.fill(); g.c.restore(); }
    ["Pattern", "How to attach", "Who", "Example"].forEach((t, i) => g.text(t, xs[i] + 12, y + 4, { px: 19, wt: 800, color: C.white, lh: 2 }));
    let ty = y + headH;
    d.items.forEach((it, i) => {
      if (i) g.hline(P, W - P, ty, "#e6edff", 1.5);
      g.text(it.jp, xs[0] + 12, ty + 12, { px: 22, wt: 900, color: C.deep, lh: 1.4 });
      g.text(it.form, xs[1] + 12, ty + 12, { px: 20, wt: 700, color: C.navy, w: cols[1] - 24, lh: 1.5 });
      g.text(it.who || "—", xs[2] + 12, ty + 12, { px: 20, wt: 500, color: C.navy, w: cols[2] - 24, lh: 1.5 });
      const k = g.text(it.ex[0], xs[3] + 12, ty + 12, { px: 20, wt: 700, color: C.navy, w: cols[3] - 24, lh: 1.5 });
      g.text(it.ex[1], xs[3] + 12, ty + 12 + k, { px: 17, wt: 500, color: C.mut, w: cols[3] - 24, lh: 1.5 });
      ty += rowsH[i];
    });
    y += tH + 30;

    const half = (CW - 32) / 2;
    const leftH = (gg, yy) => {
      let h = secTitle(gg, "Common mistakes", P, yy, 26) + 10;
      d.mistakes.forEach(([ng, ok, why]) => {
        gg.badge("×", P + 15, yy + h + 16, 15, C.ngBg, C.ng, 19);
        h += gg.text(ng, P + 42, yy + h, { px: 20, wt: 700, color: C.ng, w: half - 42, lh: 1.6 });
        gg.badge("○", P + 15, yy + h + 16, 15, C.okBg, C.ok, 18);
        h += gg.text(ok, P + 42, yy + h, { px: 20, wt: 700, color: C.navy, w: half - 42, lh: 1.6 });
        h += gg.text(why, P + 42, yy + h, { px: 17, wt: 500, color: C.mut, w: half - 42, lh: 1.5 }) + 14;
      });
      return h;
    };
    const rightH = (gg, yy) => {
      const x = P + half + 32;
      let h = secTitle(gg, "How to choose", x, yy, 26) + 10;
      d.check.forEach(([q, a], i) => {
        h += checkRow(gg, x, yy + h, half, i, q, a, { qpx: 19, apx: 21, apad: 14, minH: 38, indent: 42, gap: 12, br: 15, bpx: 17 }) + 12;
      });
      h += 10 + secTitle(gg, "Good to know", x, yy + h + 10, 26) + 6;
      d.notes.forEach(n => { gg.circle(x + 7, yy + h + 15, 5, C.gold); h += gg.text(n, x + 24, yy + h, { px: 18, wt: 500, color: C.navy, w: half - 24, lh: 1.6 }) + 6; });
      return h;
    };
    const lh = leftH(g, y), rh = rightH(g, y);
    y += Math.max(lh, rh) + 22;

    y += secTitle(g, "Try it", P, y, 28) + 8;
    let cx = P;
    (d.choices || []).forEach(ch => { cx += g.pill(ch, cx, y, { px: 21, wt: 900, padX: 15, h: 36, bg: C.yellow, color: C.navy }) + 10; });
    y += 36 + 14;
    d.quiz.forEach((q, i) => {
      g.badge(String(i + 1), P + 15, y + 17, 15, C.blue, C.white, 17);
      let h = g.text(blank(q[0]), P + 42, y, { px: 22, wt: 700, color: C.navy, w: CW - 42, lh: 1.55 });
      h += g.text(q[1], P + 42, y + h, { px: 17, wt: 500, color: C.mut, w: CW - 42, lh: 1.45 });
      y += h + 10;
    });
    y += 8; g.hline(P, W - P, y, "#b9cdf7", 2, [8, 7]); y += 14;
    y += g.text("Answers:  " + d.quiz.map((q, i) => (i + 1) + " " + q[2]).join("   ·   "), P, y, { px: 18, wt: 700, color: C.mut, w: CW, lh: 1.5 });
    return y + 70;
  }

  /* ---------- 3 横長の早見表 ---------- */
  function wide(g, d, W) {
    const P = 72, CW = W - P * 2;
    let y = 64;
    const lw = 1060, rw = CW - lw - 60;
    const dg = g.dry();
    let hl = 46 + 18;
    hl += dg.text(d.title, 0, 0, { px: 62, wt: 900, w: lw, lh: 1.25 }) + 10;
    hl += dg.text(d.heading, 0, 0, { px: 34, wt: 800, w: lw, lh: 1.35 });
    const hr = g.dry().text(d.summary, 0, 0, { px: 26, wt: 500, w: rw, lh: 1.6 });
    const headH = Math.max(hl, hr) + 64 + 56;
    if (g.on) {
      // 背景を先に敷き直して見出しを再描画（重ね順のため）
      g.rr(0, 0, W, headH, 0, C.navy);
      let h = 0;
      g.pill(d.level, P, y, { px: 24, wt: 800, padX: 20, h: 46, bg: C.yellow, color: C.navy }); h += 46 + 18;
      h += g.text(d.title, P, y + h, { px: 62, wt: 900, color: C.white, w: lw, lh: 1.25 }) + 10;
      g.text(d.heading, P, y + h, { px: 34, wt: 800, color: C.yellow, w: lw, lh: 1.35 });
      g.text(d.summary, P + lw + 60, y + Math.max(0, (hl - hr) / 2), { px: 26, wt: 500, color: "#dbe6ff", w: rw, lh: 1.6 });
    }
    y = headH + 48;

    const n = d.items.length, gap = 28, cw = (CW - gap * (n - 1)) / n, pad = 30;
    let keyH = 0;
    const inner = (gg, x, yy, w, it) => {
      let h = 0;
      gg.text(it.jp, x, yy, { px: 56, wt: 900, color: C.deep, lh: 1.25 });
      const jw = gg.w(it.jp, 56, 900);
      const rw2 = gg.w(it.read, 22, 800) + 32;
      if (jw + 16 + rw2 <= w) { gg.pill(it.read, x + jw + 16, yy + 15, { px: 22, wt: 800, padX: 16, h: 40, bg: "#eaf0ff", color: C.blue }); h += 70; }
      else { h += 70; gg.pill(it.read, x, yy + h, { px: 22, wt: 800, padX: 16, h: 40, bg: "#eaf0ff", color: C.blue }); h += 48; }
      h += 6 + Math.max(keyH, gg.text(it.key, x, yy + h + 6, { px: 28, wt: 900, color: C.brown, w, lh: 1.4 })) + 16;
      if (it.diagram) { gg.rr(x, yy + h, w, 84, 14, C.soft); track(gg, x + 18, yy + h + 4, w - 36, 76, it.diagram); h += 84 + 18; }
      h += gg.text(it.gist, x, yy + h, { px: 24, wt: 500, color: C.navy, w, lh: 1.55 }) + 14;
      [["FORM", it.form], ["NOTE", it.who]].forEach(([lab, val]) => {
        if (!val) return;
        h += gg.text(lab, x, yy + h, { px: 17, wt: 900, color: C.mut, lh: 1.5 });
        h += gg.text(val, x, yy + h, { px: 23, wt: 700, color: C.deep, w, lh: 1.5 }) + 10;
      });
      h += 6 + gg.box(x, yy + h + 6, w, 18, { r: 14, bg: C.cream }, (g3, x3, y3, w3) => {
        let k = g3.text(it.ex[0], x3, y3, { px: 25, wt: 700, color: C.navy, w: w3, lh: 1.5 });
        return k + g3.text(it.ex[1], x3, y3 + k, { px: 20, wt: 500, color: C.mut, w: w3, lh: 1.5 });
      });
      return h;
    };
    keyH = Math.max(...d.items.map(it => g.dry().text(it.key, 0, 0, { px: 28, wt: 900, w: cw - pad * 2, lh: 1.4 })));
    const ch = Math.max(...d.items.map(it => inner(g.dry(), 0, 0, cw - pad * 2, it)));
    d.items.forEach((it, i) => {
      const x = P + i * (cw + gap);
      g.rr(x, y + 8, cw, ch + pad * 2, 26, "#eaf0ff");
      g.rr(x, y, cw, ch + pad * 2, 26, C.white, C.line, 3);
      inner(g, x + pad, y + pad, cw - pad * 2, it);
    });
    y += ch + pad * 2 + 44;

    const lw2 = Math.round(CW * 0.56), rw3 = CW - lw2 - gap;
    const mist = (gg, x, yy, w) => {
      let h = secTitle(gg, "Common mistakes", x, yy, 30) + 12;
      d.mistakes.forEach(([ng, ok, why], i) => {
        if (i) { gg.hline(x, x + w, yy + h + 6, C.line, 2); h += 18; }
        gg.badge("×", x + 17, yy + h + 19, 17, C.ngBg, C.ng, 22);
        gg.text(ng, x + 48, yy + h, { px: 24, wt: 700, color: C.ng, lh: 1.6 });
        const nw = gg.w(ng, 24, 700);
        gg.text("→", x + 48 + nw + 14, yy + h, { px: 24, wt: 900, color: C.mut, lh: 1.6 });
        gg.badge("○", x + 48 + nw + 64, yy + h + 19, 17, C.okBg, C.ok, 21);
        gg.text(ok, x + 48 + nw + 94, yy + h, { px: 24, wt: 700, color: C.navy, w: w - (48 + nw + 94), lh: 1.6 });
        h += Math.max(38, gg.dry().text(ok, 0, 0, { px: 24, wt: 700, w: w - (48 + nw + 94), lh: 1.6 }));
        h += gg.text(why, x + 48, yy + h, { px: 20, wt: 500, color: C.mut, w: w - 48, lh: 1.5 });
      });
      return h;
    };
    const choose = (gg, x, yy, w) => {
      let h = secTitle(gg, "How to choose", x, yy, 30) + 12;
      d.check.forEach(([q, a], i) => {
        h += checkRow(gg, x, yy + h, w, i, q, a, { qpx: 23, apx: 24, apad: 16, minH: 44, indent: 48, gap: 14, br: 17, bpx: 19 }) + 14;
      });
      h += 8;
      d.notes.forEach(n => { gg.circle(x + 7, yy + h + 16, 5, C.gold); h += gg.text(n, x + 24, yy + h, { px: 19, wt: 500, color: C.navy, w: w - 24, lh: 1.6 }) + 4; });
      return h;
    };
    const bh = Math.max(mist(g.dry(), 0, 0, lw2 - 64), choose(g.dry(), 0, 0, rw3 - 64)) + 64;
    g.rr(P, y, lw2, bh, 26, C.white, C.line, 3);
    g.rr(P + lw2 + gap, y, rw3, bh, 26, C.cream, C.creamLine, 3);
    mist(g, P + 32, y + 32, lw2 - 64);
    choose(g, P + lw2 + gap + 32, y + 32, rw3 - 64);
    return y + bh + 64;
  }

  /* ---------- 4 図だけ ---------- */
  function diagram(g, d, W) {
    const P = 64, CW = W - P * 2;
    let y = 76;
    g.pill(d.level, P, y, { px: 26, wt: 800, padX: 22, h: 50, bg: C.yellow, color: C.navy }); y += 50 + 22;
    y += g.text(d.title, P, y, { px: 58, wt: 900, color: C.deep, w: CW, lh: 1.3 }) + 10;
    y += g.text(d.heading, P, y, { px: 36, wt: 800, color: C.navy, w: CW, lh: 1.45, mark: C.yellow }) + 40;

    y += g.box(P, y, CW, 40, { r: 32, bg: C.white, stroke: C.line, lw: 3, shadow: 10 }, (gg, x, yy, w) => {
      let h = 0;
      d.items.forEach((it, i) => {
        if (i) { gg.hline(x, x + w, yy + h + 22, C.line, 2); h += 44; }
        gg.text(it.jp, x, yy + h, { px: 60, wt: 900, color: C.deep, lh: 1.25 });
        gg.text(it.read, x + gg.w(it.jp, 60, 900) + 18, yy + h + 18, { px: 28, wt: 700, color: C.mut, lh: 1.4 });
        h += 84;
        if (it.diagram) { gg.rr(x, yy + h, w, 120, 22, C.soft); track(gg, x + 30, yy + h + 6, w - 60, 108, it.diagram); h += 120 + 18; }
        h += gg.text(it.key, x, yy + h, { px: 36, wt: 900, color: C.brown, w, lh: 1.4 });
        h += gg.text(it.form, x, yy + h, { px: 27, wt: 600, color: C.mut, w, lh: 1.5 });
      });
      return h;
    }) + 40;

    y += secTitle(g, "How to choose", P, y, 36) + 18;
    d.check.forEach(([q, a], i) => {
      y += checkRow(g, P, y, CW, i, q, a, { qpx: 30, apx: 32, apad: 24, minH: 60, indent: 72, gap: 24, br: 26, bpx: 26 }) + 20;
    });
    return y + 60;
  }

  /* ---------- 5 練習問題つき ---------- */
  function worksheet(g, d, W) {
    const P = 64, CW = W - P * 2;
    let y = 0;
    const head = (gg) => {
      let h = 64;
      gg.pill(d.level, P, h, { px: 24, wt: 800, padX: 20, h: 46, bg: C.yellow, color: C.navy }); h += 46 + 20;
      h += gg.text(d.title, P, h, { px: 52, wt: 900, color: C.white, w: CW, lh: 1.3 }) + 10;
      h += gg.text(d.heading, P, h, { px: 32, wt: 800, color: C.yellow, w: CW, lh: 1.4 });
      return h + 54;
    };
    const hh = head(g.dry()); if (g.on) g.rr(0, 0, W, hh, 0, C.navy); head(g); y = hh + 48;

    y += secTitle(g, "The rules", P, y, 34) + 16;
    y += g.box(P, y, CW, 30, { r: 26, bg: C.white, stroke: C.line, lw: 3 }, (gg, x, yy, w) => {
      let h = 0;
      d.items.forEach((it, i) => {
        if (i) { gg.hline(x, x + w, yy + h + 14, C.line, 2); h += 28; }
        gg.pill(it.jp, x, yy + h + 2, { px: 30, wt: 900, padX: 0, minW: 180, h: 60, r: 16, bg: C.yellow, color: C.navy });
        let k = gg.text(it.key, x + 204, yy + h, { px: 29, wt: 900, color: C.deep, w: w - 204, lh: 1.45 });
        k += gg.text(it.form, x + 204, yy + h + k, { px: 24, wt: 500, color: C.mut, w: w - 204, lh: 1.5 });
        h += Math.max(64, k);
      });
      return h;
    }) + 44;

    y += secTitle(g, "1. Fill in the blank", P, y, 34) + 14;
    let cx = P;
    (d.choices || []).forEach(ch => { cx += g.pill(ch, cx, y, { px: 30, wt: 900, padX: 22, h: 52, r: 14, bg: C.white, stroke: C.navy, lw: 3, color: C.navy }) + 14; });
    y += 52 + 26;
    d.quiz.forEach((q, i) => {
      g.badge(String(i + 1), P + 24, y + 27, 24, C.blue, C.white, 26);
      let h = g.text(blank(q[0]), P + 68, y, { px: 34, wt: 700, color: C.navy, w: CW - 68, lh: 1.55 });
      h += g.text(q[1], P + 68, y + h, { px: 25, wt: 500, color: C.mut, w: CW - 68, lh: 1.5 });
      y += h + 26;
    });
    y += 18;

    if (d.mistakes && d.mistakes.length) {
      y += secTitle(g, "2. Fix the mistake", P, y, 34) + 16;
      d.mistakes.forEach(([ng], i) => {
        g.badge(String(i + 1), P + 24, y + 27, 24, C.blue, C.white, 26);
        y += g.text(ng, P + 68, y, { px: 34, wt: 700, color: C.navy, w: CW - 68, lh: 1.55 }) + 14;
        g.hline(P + 68, W - P, y + 30, "#b9cdf7", 2.5, [3, 9]); y += 56;
      });
      y += 12;
    }

    g.hline(P, W - P, y + 20, C.mut, 2.5, [14, 10]);
    const lab = "✂  Answers";
    const lw = g.w(lab, 24, 900) + 28;
    if (g.on) g.rr(W / 2 - lw / 2, y, lw, 40, 20, C.white);
    g.center(lab, W / 2, y + 20, 24, 900, C.mut);
    y += 64;
    d.quiz.forEach((q, i) => {
      y += g.text((i + 1) + ".  " + q[2] + "  —  " + q[3], P, y, { px: 25, wt: 600, color: C.mut, w: CW, lh: 1.55 }) + 4;
    });
    if (d.mistakes && d.mistakes.length) {
      y += 14;
      d.mistakes.forEach(([, ok, why], i) => {
        y += g.text((i + 1) + ".  " + ok, P, y, { px: 25, wt: 700, color: C.navy, w: CW, lh: 1.55 });
        y += g.text(why, P + 36, y, { px: 22, wt: 500, color: C.mut, w: CW - 36, lh: 1.5 }) + 8;
      });
    }
    return y + 64;
  }

  /* ---------- 3+5 横長の早見表＋下に確認問題（本番ボタンの形） ----------
     上は wide と同じ。下に worksheet の「1. Fill in the blank」「2. Fix the mistake」を左右2列で置き、
     切り取り線の下に答えを左右2列で出す */
  function wideQuiz(g, d, W) {
    const P = 72, CW = W - P * 2, gap = 48;
    let y = wide(g, d, W) - 64 + 44;
    const hasQ = d.quiz && d.quiz.length, hasM = d.mistakes && d.mistakes.length;
    if (!hasQ && !hasM) return y + 52;
    const colW = hasQ && hasM ? (CW - gap) / 2 : CW;
    const xL = P, xR = hasQ ? P + colW + gap : P;

    // 見出しの帯
    g.hline(P, W - P, y + 24, C.line, 3);
    const lab0 = "Check yourself";
    const lw0 = g.w(lab0, 30, 900) + 48;
    if (g.on) g.rr(W / 2 - lw0 / 2, y, lw0, 48, 24, C.navy);
    g.center(lab0, W / 2, y + 24, 30, 900, C.yellow);
    y += 48 + 32;

    const fill = (gg, x, yy, w) => {
      let h = secTitle(gg, "1. Fill in the blank", x, yy, 32) + 14;
      let cx = x;
      (d.choices || []).forEach(ch => { cx += gg.pill(ch, cx, yy + h, { px: 28, wt: 900, padX: 20, h: 50, r: 14, bg: C.white, stroke: C.navy, lw: 3, color: C.navy }) + 14; });
      h += 50 + 24;
      d.quiz.forEach((q, i) => {
        gg.badge(String(i + 1), x + 22, yy + h + 25, 22, C.blue, C.white, 24);
        let k = gg.text(blank(q[0]), x + 62, yy + h, { px: 30, wt: 700, color: C.navy, w: w - 62, lh: 1.55 });
        k += gg.text(q[1], x + 62, yy + h + k, { px: 22, wt: 500, color: C.mut, w: w - 62, lh: 1.5 });
        h += k + 22;
      });
      return h;
    };
    const fix = (gg, x, yy, w) => {
      let h = secTitle(gg, "2. Fix the mistake", x, yy, 32) + 14;
      d.mistakes.forEach(([ng], i) => {
        gg.badge(String(i + 1), x + 22, yy + h + 25, 22, C.blue, C.white, 24);
        h += gg.text(ng, x + 62, yy + h, { px: 30, wt: 700, color: C.navy, w: w - 62, lh: 1.55 }) + 12;
        gg.hline(x + 62, x + w, yy + h + 28, "#b9cdf7", 2.5, [3, 9]); h += 52;
      });
      return h;
    };
    const qh = Math.max(hasQ ? fill(g.dry(), 0, 0, colW) : 0, hasM ? fix(g.dry(), 0, 0, colW) : 0);
    if (hasQ) fill(g, xL, y, colW);
    if (hasM) fix(g, xR, y, colW);
    y += qh + 24;

    g.hline(P, W - P, y + 20, C.mut, 2.5, [14, 10]);
    const lab = "✂  Answers";
    const lw = g.w(lab, 24, 900) + 28;
    if (g.on) g.rr(W / 2 - lw / 2, y, lw, 40, 20, C.bg);
    g.center(lab, W / 2, y + 20, 24, 900, C.mut);
    y += 64;

    const ansQ = (gg, x, yy, w) => {
      let h = 0;
      d.quiz.forEach((q, i) => { h += gg.text((i + 1) + ".  " + q[2] + "  —  " + q[3], x, yy + h, { px: 23, wt: 600, color: C.mut, w, lh: 1.55 }) + 4; });
      return h;
    };
    const ansM = (gg, x, yy, w) => {
      let h = 0;
      d.mistakes.forEach(([, ok, why], i) => {
        h += gg.text((i + 1) + ".  " + ok, x, yy + h, { px: 23, wt: 700, color: C.navy, w, lh: 1.55 });
        h += gg.text(why, x + 34, yy + h, { px: 20, wt: 500, color: C.mut, w: w - 34, lh: 1.5 }) + 8;
      });
      return h;
    };
    const ah = Math.max(hasQ ? ansQ(g.dry(), 0, 0, colW) : 0, hasM ? ansM(g.dry(), 0, 0, colW) : 0);
    if (hasQ) ansQ(g, xL, y, colW);
    if (hasM) ansM(g, xR, y, colW);
    return y + ah + 64;
  }

  const STYLES = {
    wideQuiz: { w: 1920, bg: C.bg, fn: wideQuiz, label: "横長の早見表＋確認問題" },
    phone: { w: 1080, bg: C.bg, fn: phone, label: "スマホ縦カード" },
    print: { w: 1240, bg: C.white, fn: print, label: "プリント（印刷向け）" },
    wide: { w: 1920, bg: C.bg, fn: wide, label: "横長の早見表" },
    diagram: { w: 1080, bg: C.bg, fn: diagram, label: "図だけ" },
    worksheet: { w: 1080, bg: C.white, fn: worksheet, label: "練習問題つき" }
  };

  function render(d, style) {
    const st = STYLES[style] || STYLES.phone;
    const scratch = document.createElement("canvas").getContext("2d");
    let H = Math.ceil(st.fn(new G(scratch, false), d, st.w));
    if (st.minH) H = Math.max(H, st.minH);
    const cv = document.createElement("canvas");
    cv.width = st.w; cv.height = H;
    const ctx = cv.getContext("2d");
    ctx.fillStyle = st.bg; ctx.fillRect(0, 0, st.w, H);
    st.fn(new G(ctx, true), d, st.w);
    return cv;
  }

  /* iPhone の共有シートはタップ直後に呼ばないと弾かれるので、画像ファイルは先に作っておく */
  function fileOf(cv, id, style) {
    const name = "japanese-" + (id || "tip") + "-" + (style || "phone") + ".png";
    return new Promise(r => cv.toBlob(b => r(new File([b], name, { type: "image/png" })), "image/png"));
  }
  async function saveFile(file) {
    if (navigator.canShare && navigator.canShare({ files: [file] }) && /iPhone|iPad|Android/i.test(navigator.userAgent)) {
      try { await navigator.share({ files: [file] }); return "shared"; } catch (e) { if (e && e.name === "AbortError") return "cancel"; }
    }
    const a = document.createElement("a");
    a.href = URL.createObjectURL(file); a.download = file.name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    return "downloaded";
  }
  async function save(d, style, id) { return saveFile(await fileOf(render(d, style), id, style)); }

  window.TipSheet = { render, save, fileOf, saveFile, STYLES, DEFAULT: "wideQuiz" };
})();
