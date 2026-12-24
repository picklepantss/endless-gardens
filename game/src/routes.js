// The rule of the kingdom, and nothing else. No rendering, no input: node can run this file.
//   dormant --first contact at either end--> heard --contact at the OPPOSITE end--> joined
// Nothing here can take anything away from the player: there is no path back down.
export const DORMANT = 'dormant', HEARD = 'heard', JOINED = 'joined';
export class Routes {
  constructor(data, saved) {
    this.defs = {}; this.byMark = {}; this.s = {};
    for (const r of data.routes) { this.defs[r.id] = r; this.s[r.id] = { state: DORMANT, from: null, used: false, knocks: 0 }; for (const m of r.ends) this.byMark[m] = r.id; }
    if (saved) this.restore(saved);
  }
  route(mark) { return this.defs[this.byMark[mark]]; }
  state(id) { return this.s[id].state; }
  mate(mark) { const r = this.route(mark); return r.ends.find(m => m !== mark) || null; }
  awake(mark) { return this.s[this.byMark[mark]].state !== DORMANT; }
  // what a knock on a genuine mark does. Always answers.
  knock(mark) {
    const r = this.route(mark); if (!r) return null; const s = this.s[r.id]; s.knocks++;
    let event;
    if (s.state === DORMANT) { s.state = HEARD; s.from = mark; event = 'woke'; }
    else if (s.state === HEARD && mark !== s.from) { s.state = JOINED; event = 'joined'; }
    else event = s.state === JOINED ? 'again' : 'repeat';
    return { route: r.id, mark, mate: this.mate(mark), event, state: s.state, reply: r.reply };
  }
  use(id) { const s = this.s[id]; if (s.state !== JOINED) return false; const first = !s.used; s.used = true; return first; }
  joined(id) { return this.s[id].state === JOINED; }
  used(id) { return this.s[id].used; }
  save() { return JSON.parse(JSON.stringify(this.s)); }
  restore(o) { for (const id in o) { const d = this.defs[id], q = o[id]; if (!d || !q || ![DORMANT, HEARD, JOINED].includes(q.state)) continue; const s = this.s[id]; s.state = d.unfinished && q.state === JOINED ? HEARD : q.state; s.from = d.ends.includes(q.from) ? q.from : s.state === DORMANT ? null : d.ends[0]; s.used = !!q.used && s.state === JOINED; s.knocks = q.knocks | 0; } }
}
