// atelier.js : plateau plat et machines. Chaque scene = { groupe, duree, boite, anime(t) }
import * as T from "three";
const lin = (a, b, x) => Math.min(1, Math.max(0, (x - a) / (b - a))), dx = x => x * x * (3 - 2 * x);
export function ateliers(L, G, S) {
  const gris = new T.MeshStandardMaterial({ color: "#59636b", roughness: .5, metalness: .3 }), clair = new T.MeshStandardMaterial({ color: "#d9dee1", roughness: .8 }), rouge = new T.MeshStandardMaterial({ color: "#b3271b", roughness: .5 }), acier = new T.MeshStandardMaterial({ color: "#9aa3aa", roughness: .3, metalness: .6 });
  const M = (g, m, p, x = 0, y = 0, z = 0) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); p.add(o); return o; }, B = (a, b, c) => new T.BoxGeometry(a, b, c);
  const mat = (c, o = {}) => new T.MeshStandardMaterial({ color: c, roughness: .5, metalness: .2, side: T.DoubleSide, ...o });
  const tete = (p, h, bout) => { const g = new T.Group(); M(B(26, 34, 26), rouge, g, 0, h + 26, 0); M(new T.CylinderGeometry(7, 7, h - 2, 24), acier, g, 0, h / 2 + 8, 0); M(new T.ConeGeometry(bout, 8, 20).rotateX(Math.PI), acier, g, 0, 4, 0); p.add(g); return g; };
  return L.map(s => {
    const g = new T.Group(); g.visible = false; S.add(g); const fin = []; let W = 0, D = 0, H = 20;
    for (const i of s.items) { const w = i.k == "laser" ? Math.max(-i.b[0], i.b[2]) : i.d[0], d = i.k == "laser" ? Math.max(-i.b[1], i.b[3]) : i.d[2]; W = Math.max(W, Math.abs(i.x) + w, Math.abs(i.x + (i.k == "imp" ? i.d[0] : 0))); D = Math.max(D, Math.abs(i.z) + d, Math.abs(i.z + (i.k == "imp" ? i.d[2] : 0))); if (i.d) H = Math.max(H, i.d[1]); }
    if (s.lit) { W = s.lit[0] / 2; D = s.lit[1] / 2; } else { W += 14; D += 14; }
    M(B(2 * W, 6, 2 * D), clair, g, 0, -3.6, 0); M(B(2 * W + 16, 14, 2 * D + 16), gris, g, 0, -14, 0);
    const anim = []; let duree = 8;
    if (s.machine == "laser") {
      const h = tete(g, 26, 5); H = 60; const rail = M(B(2 * W + 16, 10, 12), gris, g, 0, 62, 0), n = s.items.length, C = 6; duree = C + 4.2; let tot = 0; const seg = [];
      s.items.forEach(i => {
        const f = new T.Group(); f.position.set(i.x, 0, i.z); g.add(f); const m = mat(i.c), b = i.b, brut = M(B(b[2] - b[0] + 10, i.ep * .98, b[3] - b[1] + 10), mat(i.c, { transparent: true }), f, 0, i.ep / 2, 0);
        const P = []; let l = 0; const D0 = []; for (const t of i.traits) for (let k = 0; k + 3 < t.length; k += 2) { const a = new T.Vector3(t[k], i.ep + .15, -t[k + 1]), c = new T.Vector3(t[k + 2], i.ep + .15, -t[k + 3]); P.push(a, c); l += a.distanceTo(c); D0.push(l); }
        const lg = new T.LineSegments(new T.BufferGeometry().setFromPoints(P), new T.LineBasicMaterial({ color: "#ff5a1f" })); f.add(lg); seg.push({ f, P, D0, l, lg, t0: tot }); tot += l;
        // bandes entre les plis : chaine de charnieres autour de la bande du milieu
        const bs = i.bandes.map(q => { const o = new T.Group(); M(G[q], m, o); f.add(o); return o; }), c = bs.length >> 1; let fo = null; if (i.final != null) { fo = M(G[i.final], m, f); }
        anim.push((t, fini) => { brut.visible = t < C; brut.material.opacity = 1 - .75 * lin(C - .6, C, t); const p = dx(lin(C + .5, C + 2.9, t)), swap = fo && t > C + 3; if (fo) fo.visible = swap;
          bs.forEach((o, k) => { o.visible = t >= C * .02 && !swap; o.matrixAutoUpdate = false; const X = new T.Matrix4(); const plis = i.plis, dir = k > c ? 1 : -1; for (let q = c; q != k; q += dir) { const z = plis[dir > 0 ? q : q - 1], a = dir * p * i.angle * Math.PI / 180; X.multiply(new T.Matrix4().makeTranslation(0, i.ep, z)).multiply(new T.Matrix4().makeRotationX(a)).multiply(new T.Matrix4().makeTranslation(0, -i.ep, -z)); } o.matrix.copy(X); }); lg.visible = t < C + .4; });
      });
      anim.push(t => { const d = lin(.3, C - .4, t) * tot; for (const q of seg) { const r = d - q.t0; let k = 0; while (k < q.D0.length && q.D0[k] <= r) k++; q.lg.geometry.setDrawRange(0, 2 * k); if (r >= 0 && r <= q.l && k < q.D0.length) { const a = q.P[2 * k], b = q.P[2 * k + 1], u = (r - (k ? q.D0[k - 1] : 0)) / Math.max(1e-6, a.distanceTo(b)); h.position.lerpVectors(a, b, u).add(q.f.position); } } const v = lin(C - .3, C + .5, t); h.position.y = 2 + 120 * dx(v); h.visible = rail.visible = v < 1; rail.position.set(0, 62 + 120 * dx(v), h.position.z); });
    } else if (s.machine == "fraise") {
      const i = s.items[0], y = new T.Plane(new T.Vector3(0, 1, 0), 0), z = new T.Plane(new T.Vector3(0, -1, 0), 0); M(G[i.f], mat(i.c, { clippingPlanes: [y] }), g); M(B(i.d[0] + 4, i.d[1] + 3, i.d[2] + 4), mat("#8f979e", { clippingPlanes: [z] }), g, 0, (i.d[1] + 3) / 2, 0); const pl = M(B(i.d[0] + 4, .1, i.d[2] + 4), mat("#8f979e"), g), h = tete(g, 40, 4); duree = 9; H = i.d[1] + 60;
      anim.push(t => { const u = lin(.3, 8, t), e = 14, c = Math.min(e - 1, Math.floor(u * e)), f = u * e - c, q = (i.d[1] + 3) * (1 - u); y.constant = -q; z.constant = q; pl.visible = u < .995; pl.position.y = q; const pas = 5, r = f * pas, k = Math.min(pas - 1, Math.floor(r)), w = r - k; h.position.set((k % 2 ? 1 - 2 * w : 2 * w - 1) * i.d[0] / 2, q + 60 * dx(lin(8, 8.8, t)), ((k + .5) / pas - .5) * i.d[2]); h.rotation.y = t * 25; });
    } else if (s.machine == "tour") {
      duree = 8; H = 34; s.items.forEach((i, n) => { const o = new T.Group(); o.position.set(i.x, 17, i.z); g.add(o); const r = Math.max(i.d[1], i.d[2]) / 2 + 1.5, L = i.d[0], A = new T.Plane(new T.Vector3(1, 0, 0), 0), Z = new T.Plane(new T.Vector3(-1, 0, 0), 0); M(G[i.f], mat(i.c, { clippingPlanes: [A] }), o); M(new T.CylinderGeometry(r, r, L + 2, 40).rotateZ(Math.PI / 2), mat(i.c, { clippingPlanes: [Z] }), o); M(new T.CylinderGeometry(11, 11, 9, 6).rotateZ(Math.PI / 2), gris, o, -L / 2 - 5.5, 0, 0); const b = new T.Group(); M(B(3, 4, 16), acier, b, 0, 0, 9); M(B(9, 9, 10), rouge, b, 0, 0, 20); g.add(b);
        anim.push(t => { const u = lin(.4, 7, t), q = L / 2 + 1 - u * (L + 2); A.constant = -(i.x + q); Z.constant = i.x + q; o.rotation.x = t < 7.4 ? t * 22 : 0; b.position.set(i.x + q, 17, i.z + r * .8 + 14 * dx(lin(7, 7.6, t))); }); });
    } else {
      duree = 11; const T0 = 10, h = Math.max(...s.items.map(i => i.d[1])), A = new T.Plane(new T.Vector3(0, -1, 0), 0); s.items.forEach(i => { M(G[i.f], mat(i.c, { clippingPlanes: [A] }), g, i.x, 0, i.z); }); const b = new T.Group(); g.add(b); M(B(2 * W + 20, 8, 8), gris, b, 0, 24, 0); const n = tete(b, 12, 3); n.scale.setScalar(.7); for (const x of [-1, 1]) for (const z of [-1, 1]) M(B(8, h + 70, 8), gris, g, x * (W + 4), (h + 70) / 2 - 10, z * (D + 4)); H = h + 60;
      anim.push(t => { const q = h * lin(.2, T0 - .4, t); A.constant = q + .01; const V = s.items.filter(i => i.d[1] > q), i = V.length ? V[Math.floor(t * 4) % V.length] : s.items[0], a = t * 4 % 1; n.position.x = i.x + i.d[0] * (.5 + .45 * Math.sin(a * 12)); n.position.y = 0; b.position.set(0, q + 45 * dx(lin(T0 - .3, T0 + .6, t)), i.z + i.d[2] * (.1 + .8 * a)); });
    }
    return { groupe: g, duree, boite: new T.Box3(new T.Vector3(-W - 8, -20, -D - 8), new T.Vector3(W + 8, H, D + 8)), anime: t => { const x = Math.min(t, duree); anim.forEach(a => a(x)); } };
  });
}
