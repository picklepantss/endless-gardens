// Dialogue. Nobody holds the player still to be spoken at: lines are said, and can be walked away from.
export class Talk {
  constructor(words, S) { this.w = words; this.S = S; this.q = []; this.cur = null; this.t = 0; this.n = {}; this.onLine = null; this.onEnd = null; this.note = null; this.noteT = 0; this.seen = []; }
  // pick the next unheard variation of something, then settle on the last ones
  next(key, list) { const i = this.n[key] ?? 0; this.n[key] = i + 1; return list[i < list.length ? i : list.length - 1 - (i % Math.min(2, list.length))]; }
  roll(key, list) { const i = this.n[key] ?? 0; this.n[key] = i + 1; return list[i % list.length]; }
  say(lines, o = {}) { if (o.soft && this.busy) return false; if (!o.queue) { this.q.length = 0; this.cur = null; } for (const [who, text] of lines) this.q.push({ who, text, at: o.at, key: o.key }); if (o.done) this.q.push({ fn: o.done }); return true; }
  get busy() { return !!this.cur || this.q.length > 0; }
  // is it anything to do with them, whatever's being said?
  with(g) { return [this.cur, ...this.q].some(l => l && (l.fn || !l.at || l.at === g || l.who === g.id)); }
  skip() { if (!this.cur) return false; if (this.t < .25) return true; this.cur = null; this.t = 0; return true; }
  stop() { const fns = this.q.filter(l => l.fn); this.q.length = 0; this.cur = null; fns.forEach(l => l.fn()); }
  dur(s) { return (1.5 + s.length * .056) * (this.S.slow ? 1.6 : 1); }
  // sound captions sit apart from speech
  hear(text, glyph, o = {}) { this.note = { text, glyph, must: !!o.must }; this.noteT = o.t ?? 3.4; this.seen.push(text); if (this.seen.length > 60) this.seen.shift(); }
  update(dt) {
    if (this.noteT > 0 && (this.noteT -= dt) <= 0) this.note = null;
    if (this.cur) { this.t += dt; if (this.t > this.dur(this.cur.text)) { this.cur = null; this.t = -.18; } return; }
    if (this.t < 0) { this.t += dt; return; }
    const l = this.q.shift(); if (!l) return; if (l.fn) { l.fn(); return; } this.cur = l; this.t = 0; this.seen.push(l.text); if (this.seen.length > 60) this.seen.shift(); this.onLine?.(l);
  }
}
