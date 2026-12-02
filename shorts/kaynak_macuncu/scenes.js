function kid(X, Y, s, p = {}) { x.save(); x.translate(X, Y); x.scale(s, s); const { leg = 0, arm = 0, shirt = '#e8432f' } = p;
  for (const [sx, ph] of [[-16, 0], [16, Math.PI]]) { x.save(); x.translate(sx, -100); x.rotate(Math.sin(leg + ph) * .4); shape(rr(-11, 0, 22, 95, 10), '#e0ac82'); shape(rr(-15, 85, 34, 18, 8), '#1d1d1d'); x.restore(); }
  shape(rr(-34, -120, 68, 40, 12), '#2f4f8f'); shape(rr(-38, -210, 76, 100, 30), shirt);
  x.save(); x.translate(36, -200); x.rotate(arm); shape(rr(-10, 0, 20, 85, 10), shirt); shape(circ(0, 90, 12), '#e0ac82'); x.restore();
  shape(circ(0, -250, 42), '#e0ac82'); shape(() => { x.arc(0, -262, 44, Math.PI, 0); x.closePath(); }, '#3a2414');
  shape(circ(-14, -248, 5), '#111', null); shape(circ(14, -248, 5), '#111', null); shape(() => { x.arc(0, -232, 12, .1, Math.PI - .1); }, null, OL, 4); x.restore(); }
function bigTitle(txt, lt, t0, y = 620, fs = 200) { if (lt < t0 - .1) return; const s = back((lt - t0 + .1) / .5); x.save(); x.translate(W / 2, y); x.scale(s, s); x.rotate(-.04); x.font = `bold ${fs}px Cap`; x.textAlign = "center"; x.textBaseline = "middle"; x.lineWidth = 38; x.strokeStyle = "#3a1d05"; x.lineJoin = "round"; x.strokeText(txt, 0, 0); x.fillStyle = grad(-100, 100, [[0, "#fff3b0"], [.5, "#ffd34a"], [1, "#c47a10"]]); x.fillText(txt, 0, 0); x.restore(); }
function qcard(lt, tEnd, y = 650) { if (lt >= tEnd) return; const s = back(lt / .4); x.save(); x.translate(540, y); x.scale(s, s); shape(rr(-110, -150, 220, 300, 40), "#ffe53b"); x.font = "bold 230px Cap"; x.fillStyle = "#111"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText("?", 0, 10); x.restore(); }
function pop(lt, t0, d = .4) { return lt < t0 ? 0 : back((lt - t0) / d); }
function tray(X, Y, s, rot) { x.save(); x.translate(X, Y); x.scale(s, s); x.rotate(rot); const cs = ['#ff4f7b', '#ffd34a', '#4ad18a', '#3a86ff', '#ff9e1b', '#b05cd6']; shape(circ(0, 0, 220), '#c9ccd1'); for (let i = 0; i < 6; i++) shape(() => { x.moveTo(0, 0); x.arc(0, 0, 200, i * Math.PI / 3, (i + 1) * Math.PI / 3); x.closePath(); }, cs[i], OL, 4); shape(circ(0, 0, 40), '#e8e2d0'); x.restore(); }
function stick(X, Y, s, n, rot = 0) { x.save(); x.translate(X, Y); x.rotate(rot); x.scale(s, s); shape(rr(-8, -40, 16, 300, 6), '#e9d2a5'); const cs = ['#ff4f7b', '#ffd34a', '#4ad18a', '#3a86ff', '#ff9e1b', '#b05cd6']; for (let i = 0; i < n; i++) shape(ell(0, -40 - i * 16, 34 - i * 1.2, 12), cs[i % 6], OL, 3); x.restore(); }
const scenes = [
(lt, t) => { sky('#8fc3ee', '#ffe9c4', 420, '#ffe9a0'); cloud(100 + lt * 10, 420, 1);
  apartment(80, 1420, 920, 820, '#e3cfb0', 12, .2); x.fillStyle = '#d8333a'; x.font = 'bold 80px Cap'; x.textAlign = 'center'; x.fillText('İLKOKUL', 540, 690);
  shape(rr(-100, 1420, W + 200, 600, 0), '#9a958c', null);
  for (let i = 0; i < 4; i++) { const k = eout((lt - .3 - i * .2) / 1.5); kid(lerp(460, 120 + i * 90, k), 1700 + (i % 2) * 40, 1.0, { leg: lt * 12 * (1 - k), shirt: ['#e8432f', '#2a7de1', '#ffcf4a', '#4aa36a'][i], arm: -.4 }); }
  shape(rr(700, 1480, 260, 20, 6), '#6b4a2a'); for (const lx of [730, 930]) shape(rr(lx - 8, 1500, 16, 200, 6), '#6b4a2a'); tray(830, 1460, .62, lt * .3);
  man(860, 1760, 1.2, { armR: -.3 }); bigTitle('MACUNCU', lt, HOOK - S[0]); },
(lt, t) => { x.fillStyle = '#5a3a22'; x.fillRect(0, 0, W, H); tray(540, 1050, 2.2, lt * .2);
  const tc = capT('ÇEVİRİR') - S[1], n = Math.floor(clamp((lt - tc) / 3) * 18); stick(540, 1250, 1.6, n, Math.sin(lt * 6) * .05);
  if (lt > capT('RENK RENK') - S[1]) label(540, 480, 'RENK RENK', '#fff', '#d8333a', 70, -.05); },
(lt) => { sky('#ffe9cc', '#f5d2a5'); const tl = capT('LİMONLU') - S[2], tc = capT('ÇİLEKLİ') - S[2];
  x.save(); x.translate(300, 1100); const a = pop(lt, tl); x.scale(a, a); stick(0, 200, 1.5, 12); x.restore(); if (lt > tl) label(300, 650, 'LİMON', '#ffd34a', '#111', 60, -.08);
  x.save(); x.translate(780, 1100); const b = pop(lt, tc); x.scale(b, b); stick(0, 200, 1.5, 12, .1); x.restore(); if (lt > tc) label(780, 650, 'ÇİLEK', '#ff4f7b', '#fff', 60, .08);
  kid(540, 1880, 1.6, { arm: -2.8 + Math.sin(lt * 2) * .2 }); if (lt > capT('KARARIYDI') - S[2]) bubble(540, 1050, 'HMMM...', '#fff', 64); },
(lt) => { sky('#ffd6e0', '#ffeef3'); kid(540, 1880, 2.0, { arm: -2.2, shirt: '#2a7de1' }); stick(610, 1180, 1.1, 10, -.6);
  for (let i = 0; i < 6; i++) { const k = ((lt * .5) + i / 6) % 1; shape(ell(480 + i * 30, 1250 + k * 120, 10, 16), ['#ff4f7b', '#ffd34a', '#4ad18a'][i % 3], OL, 3); }
  if (lt > capT('YAPIŞ') - S[3]) label(540, 560, 'YAPIŞ YAPIŞ!', '#ffe53b', '#111', 70, -.06); if (lt > capT('DEĞERDİ') - S[3]) label(540, 720, 'AMA DEĞERDİ ♥', '#ff4f7b', '#fff', 66, .05); },
(lt) => { sky('#8fc3ee', '#eaf3fb'); const tp = capT('PAKETLİ') - S[4], tk = capT('KANTİNLER') - S[4]; qcard(lt, tp);
  if (lt > tp) for (let r = 0; r < 4; r++) { shape(rr(60, 560 + r * 220, 960, 18, 6), '#cfd6de'); for (let k = 0; k < 8; k++) { const s = pop(lt, tp + (r * 8 + k) * .03, .3); if (!s) continue; x.save(); x.translate(130 + k * 118, 560 + r * 220); x.scale(s, s); shape(rr(-45, -110, 90, 110, 12), ['#ff4f7b', '#3a86ff', '#ffd34a', '#4ad18a'][(r + k) % 4]); shape(rr(-45, -70, 90, 26, 4), '#fff', null); x.restore(); } }
  if (lt > tk) label(540, 470, 'KANTİN', '#e8432f', '#fff', 70); },
(lt, t) => { x.fillStyle = grad(0, H, [[0, '#1c1a3a'], [1, '#5a3a5a']]); x.fillRect(0, 0, W, H);
  for (let i = 0; i < 14; i++) { const on = (Math.floor(t * 2) + i) % 2; shape(circ(60 + i * 75, 360 + Math.sin(i) * 30, 14), on ? '#ffd34a' : '#a88a3a', null); }
  for (let i = 0; i < 6; i++) shape(() => { x.moveTo(i * 200 - 20, 420); x.lineTo(i * 200 + 80, 420); x.lineTo(i * 200 + 30, 520); x.closePath(); }, ['#e84d5b', '#ffcf4a', '#2a7de1'][i % 3], OL, 4);
  shape(rr(-100, 1420, W + 200, 600, 0), '#3a3440', null); shape(rr(380, 1450, 320, 20, 6), '#6b4a2a'); tray(540, 1430, .6, lt * .3); man(700, 1760, 1.1, { armR: -.3 });
  if (lt > capT('HATIRA') - S[5]) label(540, 760, 'BİR HATIRA', '#fff', '#5a3a5a', 66, -.04); },
