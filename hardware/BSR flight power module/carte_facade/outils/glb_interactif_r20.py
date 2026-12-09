"""Rend l'export GLB de l'instrument KHEPRI (r20) pilotable depuis un site : 16 LED et 16 secteurs de bande séparés,
leviers des interrupteurs et capot rouge sur des pivots.

Usage : python glb_interactif_r20.py entree.glb sortie.glb [metadonnees.json]

Retouche chirurgicale : le JSON du glTF est réécrit et des données sont ajoutées à la fin du binaire ; le reste du fichier
(géométrie, textures) est conservé octet pour octet.

Ce qui est ajouté (repère de l'assemblage SolidWorks, en mètres, Z vers le pilote, x à droite et y en haut vus de face) :
  LED_00 .. LED_15      un nœud et un matériau par LED (enfants de Carte_LED_anneau-1) : emissiveFactor / baseColorFactor
  BANDE_00 .. BANDE_15  la bande transparente découpée en 16 secteurs de 22,5° centrés sur les LED (enfants de Bande_LED-1)
  SW101_levier          pivot du levier du 7211 (ARRÊT / MAINT / VOL), tourner autour de X
  SW103_levier          pivot du levier du 7101 sous capot rouge (MARCHE / COUPURE), tourner autour de X
  SW103_capot           pivot du capot rouge (charnière côté bouton, y = 25,75 mm), tourner autour de X, de 0 à 38° (la bague bloque à 40°)
L'état de départ est celui du modèle : levier du 7211 en bas (ARRÊT), levier du 7101 en haut (MARCHE), capot fermé.
Numérotation des LED : celle du logiciel (KH_RING_LED0_DEG) : LED 0 à 11,25° du bas de l'écran, sens horaire vu de face.
"""
import json, struct, sys, copy
import numpy as np

N_LED = 16
STEP = 360.0 / N_LED
LED0_MATH = 270.0 - 11.25          # angle (degrés, sens trigonométrique vu de face, depuis +x) de la LED 0
TILT = 18.0                        # débattement des leviers (degrés de part et d'autre de la verticale), relevé sur le modèle
Z_FACE = 0.012
PIV_Z = 0.016                      # sommet du canon : les leviers pivotent à z = 16 mm
OPEN_DEG = 38.0                    # le capot ne s'ouvre que vers la bague : au-delà de 40° il la traverse


class GLB:
    def __init__(s, path):
        s.b = open(path, 'rb').read()
        jl = struct.unpack('<I', s.b[12:16])[0]
        s.j = json.loads(s.b[20:20 + jl])
        bl = struct.unpack('<I', s.b[20 + jl:24 + jl])[0]
        s.bin = bytearray(s.b[28 + jl:28 + jl + bl])
        s.nodes = s.j['nodes']
        s.par = {c: i for i, n in enumerate(s.nodes) for c in n.get('children', [])}

    def acc(s, ai):
        a = s.j['accessors'][ai]
        bv = s.j['bufferViews'][a['bufferView']]
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        nc = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        dt = {5126: '<f4', 5125: '<u4'}[a['componentType']]
        arr = np.frombuffer(bytes(s.bin), dtype=dt, count=a['count'] * nc, offset=off)
        return arr.reshape(-1, nc) if nc > 1 else arr

    def add(s, arr, target, ctype, typ):
        while len(s.bin) % 4: s.bin += b'\0'
        arr = np.ascontiguousarray(arr)
        s.j['bufferViews'].append({'buffer': 0, 'byteOffset': len(s.bin), 'byteLength': arr.nbytes, 'target': target})
        s.bin += arr.tobytes()
        a = {'bufferView': len(s.j['bufferViews']) - 1, 'componentType': ctype, 'count': int(arr.shape[0]), 'type': typ}
        if typ == 'VEC3':
            a['min'] = [float(x) for x in arr.min(0)]; a['max'] = [float(x) for x in arr.max(0)]
        s.j['accessors'].append(a)
        return len(s.j['accessors']) - 1

    def vec3(s, arr): return s.add(arr.astype('<f4'), 34962, 5126, 'VEC3')
    def idx(s, arr): return s.add(arr.astype('<u4'), 34963, 5125, 'SCALAR')

    def material(s, base, name, **kw):
        m = copy.deepcopy(s.j['materials'][base]); m['name'] = name; m.update(kw)
        s.j['materials'].append(m); return len(s.j['materials']) - 1

    def mesh_node(s, parent, name, prims, extras=None, **tr):
        s.j['meshes'].append({'name': name, 'primitives': prims})
        return s.node(parent, name, mesh=len(s.j['meshes']) - 1, extras=extras, **tr)

    def node(s, parent, name, extras=None, **kw):
        n = {'name': name}; n.update({k: v for k, v in kw.items() if v is not None})
        if extras: n['extras'] = extras
        s.nodes.append(n); i = len(s.nodes) - 1
        if parent is not None: s.nodes[parent].setdefault('children', []).append(i)
        s.par[i] = parent
        return i

    def find(s, suffix):
        r = [i for i, n in enumerate(s.nodes) if (n.get('name') or '').endswith(suffix)]
        assert len(r) == 1, (suffix, r); return r[0]

    @staticmethod
    def local(n):
        if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
        t = np.array(n.get('translation', [0, 0, 0])); x, y, z, w = n.get('rotation', [0, 0, 0, 1])
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M = np.eye(4); M[:3, :3] = R * np.array(n.get('scale', [1, 1, 1])); M[:3, 3] = t; return M

    def world(s, i):
        M = s.local(s.nodes[i])
        while s.par.get(i) is not None:
            i = s.par[i]; M = s.local(s.nodes[i]) @ M
        return M

    def write(s, path):
        while len(s.bin) % 4: s.bin += b'\0'
        s.j['buffers'][0]['byteLength'] = len(s.bin)
        js = json.dumps(s.j, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
        while len(js) % 4: js += b' '
        total = 12 + 8 + len(js) + 8 + len(s.bin)
        with open(path, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, total))
            f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
            f.write(struct.pack('<II', len(s.bin), 0x004E4942)); f.write(bytes(s.bin))


def rx(deg):
    c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])


def quat_x(deg):
    a = np.radians(deg) / 2; return [float(np.sin(a)), 0.0, 0.0, float(np.cos(a))]


def clip(poly, n):
    """Sutherland-Hodgman : garde les points avec n . p >= 0 (p = x, y). poly : liste de (pos, nor)."""
    out = []
    for k in range(len(poly)):
        (p, a), (q, b) = poly[k], poly[(k + 1) % len(poly)]
        dp, dq = n[0] * p[0] + n[1] * p[1], n[0] * q[0] + n[1] * q[1]
        if dp >= 0: out.append((p, a))
        if (dp >= 0) != (dq >= 0):
            t = dp / (dp - dq); out.append((p + t * (q - p), a + t * (b - a)))
    return out


def sector_mesh(P, N, I, lo, hi):
    pos, nor = [], []
    n1 = (-np.sin(np.radians(lo)), np.cos(np.radians(lo)))
    n2 = (np.sin(np.radians(hi)), -np.cos(np.radians(hi)))
    for tri in I.reshape(-1, 3):
        poly = [(P[i].astype(float), N[i].astype(float)) for i in tri]
        for n in (n1, n2):
            poly = clip(poly, n)
            if len(poly) < 3: break
        if len(poly) < 3: continue
        for k in range(1, len(poly) - 1):
            for q in (poly[0], poly[k], poly[k + 1]): pos.append(q[0]); nor.append(q[1])
    pos, nor = np.array(pos), np.array(nor)
    if len(nor): nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-12)
    return pos, nor


def main(src, dst, meta_out=None):
    g = GLB(src); j = g.j
    root = g.find('SmartKnob_KHEPRI_175_TDB')
    meta = {'version': 'r20, 9 décembre 2026',
            'repere': "assemblage SolidWorks, mètres, Z vers le pilote ; x à droite et y en haut vus de face ; l'axe du bouton est à l'origine",
            'noeud_racine': 'SmartKnob_KHEPRI_175_TDB'}

    # ---- LED et bande --------------------------------------------------------------------------------------
    nled = g.find('Carte_LED_anneau-1'); mled = j['meshes'][g.nodes[nled]['mesh']]
    pi = next(k for k, p in enumerate(mled['primitives']) if g.acc(p['attributes']['POSITION'])[:, 2].max() > 0.0135)
    prim = mled['primitives'][pi]
    P, I = g.acc(prim['attributes']['POSITION']).astype(float), g.acc(prim['indices']).reshape(-1, 3)
    c = P[I].mean(1); ang = np.degrees(np.arctan2(c[:, 1], c[:, 0]))
    k_of = np.round((LED0_MATH - ang) / STEP).astype(int) % N_LED
    assert all((k_of == k).sum() == 12 for k in range(N_LED)), np.bincount(k_of)
    base_led = prim['material']; leds = []
    mled['primitives'].pop(pi)
    for k in range(N_LED):
        t = I[k_of == k].ravel()
        mat = g.material(base_led, f'LED_{k:02d}', emissiveFactor=[0, 0, 0])
        a = LED0_MATH - STEP * k
        pos = P[I[k_of == k]].reshape(-1, 3).mean(0)
        g.mesh_node(nled, f'LED_{k:02d}', [{'attributes': prim['attributes'], 'indices': g.idx(t), 'material': mat, 'mode': 4}])
        leds.append({'index': k, 'noeud': f'LED_{k:02d}', 'bande': f'BANDE_{k:02d}', 'angle_deg': a % 360,
                     'centre_m': [round(float(x), 5) for x in pos]})

    nb = g.find('Bande_LED-1'); mb = j['meshes'][g.nodes[nb]['mesh']]; pb = mb['primitives'][0]
    P, N, I = g.acc(pb['attributes']['POSITION']), g.acc(pb['attributes']['NORMAL']), g.acc(pb['indices'])
    area0 = lambda V, T: 0.5 * np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum()
    A0 = area0(P.astype(float), I.reshape(-1, 3)); A1 = 0
    for k in range(N_LED):
        a = LED0_MATH - STEP * k
        pos, nor = sector_mesh(P, N, I, a - STEP / 2, a + STEP / 2)
        assert len(pos) % 3 == 0 and len(pos) > 0
        A1 += area0(pos, np.arange(len(pos)).reshape(-1, 3))
        mat = g.material(pb['material'], f'BANDE_{k:02d}', emissiveFactor=[0, 0, 0])
        g.mesh_node(nb, f'BANDE_{k:02d}', [{'attributes': {'POSITION': g.vec3(pos), 'NORMAL': g.vec3(nor)},
                                             'indices': g.idx(np.arange(len(pos))), 'material': mat, 'mode': 4}])
    assert abs(A1 / A0 - 1) < 1e-3, (A0, A1)
    g.nodes[nb].pop('mesh')
    meta['anneau'] = {
        'nombre': N_LED, 'leds': leds,
        'numerotation': "celle du logiciel (KH_RING_LED0_DEG = 11,25) : LED 0 à 11,25° du bas de l'écran, sens horaire vu de face, pas de 22,5° ; à vérifier sur la carte",
        'angle_deg': "angle trigonométrique vu de face, depuis +x, centré sur l'axe du bouton",
        'materiaux': "un matériau par LED (LED_xx : emissiveFactor) et par secteur de bande (BANDE_xx : baseColorFactor, emissiveFactor ; alphaMode BLEND, alpha de départ 0,27)",
        'bande': {'rayon_interieur_m': 0.0216, 'rayon_exterieur_m': 0.0275, 'z_m': [0.0122, 0.0142]}}

    # ---- interrupteurs -------------------------------------------------------------------------------------
    sw = {}
    for key, suffix, x0, y0, a0, fonction, etats in (
            ('SW101', 'CK_7211_K12_encombrement_1.step-1', 0.03028, -0.0304, -TILT, 'INSTRUMENT',
             {'VOL': +TILT, 'MAINT': 0.0, 'ARRET': -TILT}),
            ('SW103', 'CK_7101_K12_encombrement_1.step-1', 0.02963, 0.032, +TILT, 'COUPURE (capot rouge)',
             {'MARCHE': +TILT, 'COUPURE': -TILT})):
        ni = g.find(suffix); W = g.world(ni); node = g.nodes[ni]
        mi = node['mesh']; assert sum(1 for n in g.nodes if n.get('mesh') == mi) == 1
        prim = j['meshes'][mi]['primitives'][0]
        Pl, Nl, Il = g.acc(prim['attributes']['POSITION']).astype(float), g.acc(prim['attributes']['NORMAL']).astype(float), g.acc(prim['indices']).reshape(-1, 3)
        Pw = Pl @ W[:3, :3].T + W[:3, 3]; Nw = Nl @ W[:3, :3].T
        lev = Pw[Il][:, :, 2].mean(1) > PIV_Z + 1e-7
        assert 300 < lev.sum() < 400, lev.sum()
        # le levier : sommets repris dans le repère de l'assemblage, relatifs au pivot, redressés (axe vertical)
        piv = np.array([x0, y0, PIV_Z]); R0 = rx(a0)             # a0 : inclinaison du modèle vers +y ; rx(a0) la redresse
        used = np.unique(Il[lev]); remap = -np.ones(len(Pl), int); remap[used] = np.arange(len(used))
        pos = (Pw[used] - piv) @ R0.T; nor = Nw[used] @ R0.T
        tip = pos[:, 2].max()
        assert abs(pos[pos[:, 2] > 0.017, 0].mean() * 1000) < 0.5 and abs(pos[pos[:, 2] > 0.017, 1].mean() * 1000) < 6, 'levier non droit'
        # le reste (canon) : même mesh, sans les triangles du levier
        prim['indices'] = g.idx(Il[~lev].ravel())
        pv = g.node(root, f'{key}_levier', translation=[x0, y0, PIV_Z], rotation=quat_x(-a0))
        g.mesh_node(pv, f'{key}_levier_geometrie', [{'attributes': {'POSITION': g.vec3(pos), 'NORMAL': g.vec3(nor)},
                                                    'indices': g.idx(remap[Il[lev]].ravel()), 'material': prim['material'], 'mode': 4}])
        sw[key] = {'fonction': fonction, 'noeud': f'{key}_levier', 'axe_de_rotation': [1, 0, 0], 'pivot_m': [x0, y0, PIV_Z],
                   'etat_initial': next(k for k, v in etats.items() if abs(v - a0) < 1e-9),
                   'positions': {k: {'inclinaison_deg': v, 'rotation_x_deg': -v, 'quaternion': quat_x(-v)} for k, v in etats.items()},
                   'convention': "inclinaison > 0 : le bout du levier va vers +y (en haut vu de face) ; rotation_x_deg est l'angle à donner au nœud (rotation autour de X)"}
    sw['SW101']['contacts'] = {'VOL': 'KP_SW_VOL', 'MAINT': 'KP_SW_SOL', 'ARRET': 'aucun (instrument coupé)'}
    sw['SW103']['contacts'] = {'MARCHE': 'KP_SW_PROP_ON', 'COUPURE': 'KP_SW_PROP_CUT'}

    # capot rouge : nœud existant, accroché à un pivot sur sa charnière (axe le long de x, en bas du capot)
    nc = g.find('Capot_Rouge_SW103-1'); Wc = g.world(nc)
    pc = j['meshes'][g.nodes[nc]['mesh']]['primitives'][0]
    Pc = g.acc(pc['attributes']['POSITION']).astype(float) @ Wc[:3, :3].T + Wc[:3, 3]
    # charnière : le tourillon est un cylindre d'axe x (rayon ~0,8 mm) au pied du capot, vers y = 25,7 mm, z = 15,5 mm
    pin = Pc[np.hypot(Pc[:, 1] - 0.02575, Pc[:, 2] - 0.0155) < 0.0012]
    assert len(pin) > 20, len(pin)
    hy, hz = (pin[:, 1].min() + pin[:, 1].max()) / 2, (pin[:, 2].min() + pin[:, 2].max()) / 2
    assert 0.0255 < hy < 0.0260 and 0.0153 < hz < 0.0157, (hy, hz)
    old = g.par[nc]; g.nodes[old]['children'].remove(nc)
    pv = g.node(old, 'SW103_capot', translation=[0.0, float(hy), float(hz)])
    g.nodes[pv].setdefault('children', []).append(nc); g.par[nc] = pv
    nd = g.nodes[nc]; t = nd.get('translation', [0, 0, 0]); nd['translation'] = [t[0], t[1] - hy, t[2] - hz]
    sw['SW103']['capot'] = {'noeud': 'SW103_capot', 'axe_de_rotation': [1, 0, 0], 'pivot_m': [0.0, float(hy), float(hz)],
                            'rotation_x_deg': {'ferme': 0.0, 'ouvert': OPEN_DEG}, 'ouvert_max_sans_collision_deg': 40.0,
                            'convention': "rotation positive autour de X : le haut du capot bascule vers -y, vers la bague du bouton (la charnière est du côté du bouton) ; la bague limite l'ouverture à 40° environ. Angle indicatif, la fonction du capot est de tenir le levier en MARCHE (haut)."}
    meta['interrupteurs'] = sw
    g.nodes[root]['extras'] = {'khepri_interactif': meta}
    g.write(dst)
    if meta_out: json.dump(meta, open(meta_out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('ecrit', dst, len(g.bin))


if __name__ == '__main__':
    main(*sys.argv[1:4])
