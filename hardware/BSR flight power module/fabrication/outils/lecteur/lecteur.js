import * as T from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
const $ = i => document.getElementById(i);
async function gunz(id) { const s = atob($(id).textContent), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(); }
(async () => {
  const J = JSON.parse($("scene").textContent), B = await gunz("geo");
  const R = new T.WebGLRenderer({ canvas: $("vue"), antialias: true, preserveDrawingBuffer: true }), S = new T.Scene(), C = new T.PerspectiveCamera(32, 1, 1, 5000), O = new OrbitControls(C, R.domElement);
  S.background = new T.Color("#e9ecee"); S.add(new T.HemisphereLight("#ffffff", "#8d959b", 2.1)); const L = new T.DirectionalLight("#ffffff", 2.2); C.add(L); L.position.set(80, 160, 60); S.add(C);
  O.enableDamping = false; O.addEventListener("change", () => sale = true); let sale = true;
  const G = J.formes.map(f => { const g = new T.BufferGeometry(), q = new Uint16Array(B, f.p, f.n * 3), a = new Float32Array(f.n * 3); for (let i = 0; i < a.length; i++) a[i] = f.o[i % 3] + q[i] * f.e; g.setAttribute("position", new T.BufferAttribute(a, 3)); g.setAttribute("normal", new T.BufferAttribute(new Int8Array(B, f.q, f.n * 3), 3, true)); g.setIndex(new T.BufferAttribute(f.g ? new Uint32Array(B, f.i, f.m) : new Uint16Array(B, f.i, f.m), 1)); g.computeBoundingBox(); return g; });
  const M = {}, P = J.pieces.map(p => { const m = new T.Mesh(G[p.f], M[p.c] ??= new T.MeshStandardMaterial({ color: p.c, roughness: .55, metalness: .15, side: T.DoubleSide })), g = new T.Group(); m.matrixAutoUpdate = false; m.matrix.fromArray(p.m); g.add(m); S.add(g); m.updateMatrixWorld(true); g.userData = { nom: p.n, b: G[p.f].boundingBox.clone().applyMatrix4(m.matrix) }; return g; });
  // chaque mouvement deplace la piece ajoutee et tout ce qui y est deja fixe
  const gr = P.map((_, i) => i), E = J.etapes; const amas = L => { const s = new Set(L.map(i => gr[i])); return gr.map((g, i) => s.has(g) ? i : -1).filter(i => i >= 0); };
  let dernier = [];
  for (const e of E) { e.k = e.mv.map(m => { const a = amas(m.a), o = amas(m.o); const id = gr[o[0] ?? a[0]]; for (const i of [...a, ...o]) gr[i] = id; return { ...m, bouge: a, fixe: o }; });
    const f = new Set(); e.k.forEach(k => [...k.bouge, ...k.fixe].forEach(i => f.add(i))); if (!f.size) dernier.forEach(i => f.add(i)); e.vu = [...f]; dernier = e.vu; e.t = Math.max(1.5, e.k.length * 1.3 + .7); }
  const DUR = 1.3, ease = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(1 - x, 3);
  function pose(n, t) { const e = E[n]; P.forEach(p => { p.visible = false; p.position.set(0, 0, 0); }); e.vu.forEach(i => P[i].visible = true);
    e.k.forEach((k, j) => { const x = (t - j * DUR) / (DUR - .15); k.bouge.forEach(i => { if (x <= 0) { P[i].visible = false; return; } const g = k.g ? Math.max(0, 1 - Math.max(0, x - .75) / .25) : 0, d = (1 - ease(k.g ? x / .75 : x)) * k.dist; P[i].position.set(k.d[0] * d - (k.g?.[0] || 0) * g, k.d[1] * d - (k.g?.[1] || 0) * g, k.d[2] * d - (k.g?.[2] || 0) * g); }); }); sale = true; }
  function cadre(n) { const b = new T.Box3(); E[n].vu.forEach(i => b.union(P[i].userData.b)); const s = b.getSize(new T.Vector3()), c = b.getCenter(new T.Vector3()), r = s.length() / 2; const m = new T.Vector3(); E[n].k.forEach(k => { k.dist = Math.min(140, Math.max(35, r * .8)); m.add(new T.Vector3(...k.d)); });
    const v = new T.Vector3(.75, .55, 1); if (m.z < -.5) v.z = -1; if (m.y < -.5 && Math.abs(m.y) > Math.abs(m.z)) v.y = -.75; v.normalize(); const a = Math.min(1, C.aspect); O.target.copy(c); C.position.copy(c).addScaledVector(v, r * .98 / Math.sin(C.fov * Math.PI / 360) / a); C.near = r / 20; C.far = r * 60; C.updateProjectionMatrix(); O.update(); }
  let n = 0, t = 0, joue = false, av = 0;
  $("liste").innerHTML = E.map((e, i) => `<option value="${i}">${i + 1}. ${e.titre}</option>`).join("");
  function aller(i, jouer) { n = Math.max(0, Math.min(E.length - 1, i)); t = 0; $("titre").textContent = `${n + 1}. ${E[n].titre}`; $("note").textContent = E[n].note; $("liste").value = n; $("prec").disabled = !n; $("suiv").disabled = n == E.length - 1; cadre(n); pose(n, jouer === false ? 99 : 0); lire(jouer !== false); }
  function lire(v) { joue = v; $("lire").textContent = v ? "Pause" : "Rejouer"; av = performance.now(); }
  $("prec").onclick = () => aller(n - 1); $("suiv").onclick = () => aller(n + 1); $("liste").onchange = e => aller(+e.target.value); $("lire").onclick = () => { if (joue) return lire(false); if (t >= E[n].t) t = 0; lire(true); };
  addEventListener("keydown", e => { if (e.target.tagName == "SELECT") return; if (e.key == "ArrowRight") aller(n + 1); if (e.key == "ArrowLeft") aller(n - 1); if (e.key == " " && e.target.tagName != "BUTTON") { e.preventDefault(); $("lire").click(); } });
  let bas = null; const ray = new T.Raycaster(); R.domElement.addEventListener("pointerdown", e => bas = [e.clientX, e.clientY]); R.domElement.addEventListener("pointerup", e => { if (!bas || Math.hypot(e.clientX - bas[0], e.clientY - bas[1]) > 5) return; const r = R.domElement.getBoundingClientRect(); ray.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), C); const h = ray.intersectObjects(P.filter(p => p.visible), true)[0]; $("nom").textContent = h ? h.object.parent.userData.nom : "Toucher une pièce pour lire son nom"; });
  function taille() { const r = $("vue").parentElement.getBoundingClientRect(); R.setPixelRatio(Math.min(2, devicePixelRatio)); R.setSize(r.width, r.height, false); C.aspect = r.width / r.height; C.updateProjectionMatrix(); cadre(n); sale = true; } new ResizeObserver(taille).observe($("vue").parentElement); taille();
  window.film = { E, aller: i => { aller(i, false); }, image: (i, x) => { pose(i, x); R.render(S, C); } };
  $("attente").remove(); aller(0);
  (function boucle(m) { requestAnimationFrame(boucle); if (window.arret) return; if (joue) { t += Math.min(.1, (m - av) / 1000 || 0); av = m; pose(n, t); if (t >= E[n].t) { if ($("auto").checked && n < E.length - 1) { if (t >= E[n].t + 2.5) aller(n + 1); } else lire(false); } } if (sale) { sale = false; R.render(S, C); } })(performance.now());
})().catch(e => { document.getElementById("attente").textContent = "La 3D n'a pas pu démarrer : " + e.message; });
