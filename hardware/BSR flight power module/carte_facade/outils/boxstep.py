"""Ecrit un STEP AP214 minimal d'un assemblage de pavés (encombrements), unités mm."""
def write(path, name, boxes, color=(0.2, 0.2, 0.2)):
    L = []; n = [0]
    def e(s):
        n[0] += 1; L.append(f"#{n[0]}={s};"); return n[0]
    ctx_len = e("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    ctx_ang = e("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    ctx_sol = e("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    unc = e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),#{ctx_len},'distance_accuracy_value','confusion accuracy')")
    ctx = e(f"( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#{unc})) GLOBAL_UNIT_ASSIGNED_CONTEXT((#{ctx_len},#{ctx_ang},#{ctx_sol})) REPRESENTATION_CONTEXT('Context #1','3D Context with UNIT and UNCERTAINTY') )")
    def pt(p): return e(f"CARTESIAN_POINT('',({p[0]:.4f},{p[1]:.4f},{p[2]:.4f}))")
    def dr(d): return e(f"DIRECTION('',({d[0]:.4f},{d[1]:.4f},{d[2]:.4f}))")
    solids = []
    for (x0, y0, z0, x1, y1, z1) in boxes:
        P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        V = [e(f"VERTEX_POINT('',#{pt(p)})") for p in P]
        edges = {}
        def edge(a, b):
            key = (min(a, b), max(a, b))
            if key not in edges:
                pa, pb = P[key[0]], P[key[1]]
                d = [pb[i] - pa[i] for i in range(3)]; l = sum(c * c for c in d) ** 0.5; d = [c / l for c in d]
                ln = e(f"LINE('',#{pt(pa)},#{e(f'VECTOR(\'\',#{dr(d)},1.)')})")
                edges[key] = e(f"EDGE_CURVE('',#{V[key[0]]},#{V[key[1]]},#{ln},.T.)")
            return e(f"ORIENTED_EDGE('',*,*,#{edges[key]},{'.T.' if a < b else '.F.'})")
        faces = [((0, 3, 2, 1), (0, 0, -1)), ((4, 5, 6, 7), (0, 0, 1)), ((0, 1, 5, 4), (0, -1, 0)), ((1, 2, 6, 5), (1, 0, 0)), ((2, 3, 7, 6), (0, 1, 0)), ((3, 0, 4, 7), (-1, 0, 0))]
        F = []
        for idx, nrm in faces:
            oes = [edge(idx[i], idx[(i + 1) % 4]) for i in range(4)]
            loop = e(f"EDGE_LOOP('',({','.join('#%d' % o for o in oes)}))")
            bound = e(f"FACE_OUTER_BOUND('',#{loop},.T.)")
            ref = [1, 0, 0] if abs(nrm[0]) < 0.9 else [0, 1, 0]
            ax = e(f"AXIS2_PLACEMENT_3D('',#{pt(P[idx[0]])},#{dr(nrm)},#{dr(ref)})")
            pl = e(f"PLANE('',#{ax})")
            F.append(e(f"ADVANCED_FACE('',(#{bound}),#{pl},.T.)"))
        shell = e(f"CLOSED_SHELL('',({','.join('#%d' % f for f in F)}))")
        solids.append(e(f"MANIFOLD_SOLID_BREP('{name}',#{shell})"))
    origin = e(f"AXIS2_PLACEMENT_3D('',#{pt((0, 0, 0))},#{dr((0, 0, 1))},#{dr((1, 0, 0))})")
    rep = e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{name}',({','.join('#%d' % s for s in solids)},#{origin}),#{ctx})")
    app = e("APPLICATION_CONTEXT('automotive_design')")
    e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{app})")
    pc = e(f"PRODUCT_CONTEXT('',#{app},'mechanical')")
    prod = e(f"PRODUCT('{name}','{name}','',(#{pc}))")
    pdf = e(f"PRODUCT_DEFINITION_FORMATION('','',#{prod})")
    pdc = e(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{app},'design')")
    pd = e(f"PRODUCT_DEFINITION('design','',#{pdf},#{pdc})")
    pds = e(f"PRODUCT_DEFINITION_SHAPE('','',#{pd})")
    e(f"SHAPE_DEFINITION_REPRESENTATION(#{pds},#{rep})")
    e(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(#{prod}))")
    col = e(f"COLOUR_RGB('',{color[0]},{color[1]},{color[2]})")
    fa = e(f"FILL_AREA_STYLE_COLOUR('',#{col})"); fas = e(f"FILL_AREA_STYLE('',(#{fa}))"); sfa = e(f"SURFACE_STYLE_FILL_AREA(#{fas})")
    ssu = e(f"SURFACE_SIDE_STYLE('',(#{sfa}))"); su = e(f"SURFACE_STYLE_USAGE(.BOTH.,#{ssu})"); psa = e(f"PRESENTATION_STYLE_ASSIGNMENT((#{su}))")
    sis = [e(f"STYLED_ITEM('color',(#{psa}),#{s})") for s in solids]
    e(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join('#%d' % s for s in sis)}),#{ctx})")
    hdr = ("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('encombrement'),'2;1');\n"
           f"FILE_NAME('{name}.step','2026-12-03T00:00:00',(''),(''),'KHEPRI boxstep','','');\n"
           "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n")
    open(path, "w").write(hdr + "\n".join(L) + "\nENDSEC;\nEND-ISO-10303-21;\n")
