"""chaque fiche peut-elle etre enfoncee dans son embase, au moment ou la notice le dit ?"""


from etat import etat
D = etat("pose(\"13 Fermeture\", \"tôle du haut\""); g, essai, boite, droit, np = (D[k] for k in ("g", "essai", "boite", "droit", "np")); E9 = [p for p in D["B"] if "fiche" not in p["court"]]; FA = [p for p in D["F"]]
D5 = etat("A = g(\"Fond_Arriere_Octo\""); E5 = [p for p in E9 if p["court"] in {q["court"] for q in D5["B"]}]
nu = [p for p in FA if not p["court"].startswith("Plaque_Fond")]
CTL, DRV, PM, RO, FC = (g(src=s) for s in ("carte_controle", "bsr_drive", "carte_pmp", "ecran_rond", "carte_facade"))
D6 = {"+y": (0, 1, 0), "-y": (0, -1, 0), "+x": (1, 0, 0), "-x": (-1, 0, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
L = [("F_W01.*J101", "-z", FA), ("F_W01.*J20", "+y", E5), ("F_W02.*J107", "-z", FA), ("F_W02.*J29$", "+y", E5), ("F_W03.*J102", "+z", FC), ("F_W03.*J2$", "-y", RO), ("F_W05.*J30", None, CTL), ("F_W05.*J29", None, DRV), ("F_W06.*J31", None, CTL), ("F_W06.*J3$", None, DRV),
     ("F_W07.*J24", None, E9), ("F_W07.*J8$", None, PM), ("F_W08.*fiche", None, E5), ("F_W09.*fiche", None, E5), ("F_W10.*fiche", None, DRV), ("F_W11.*fiche", None, DRV), ("F_W12.*fiche", "-z", nu), ("F_W15.*fiche", None, E9), ("F_W16.*fiche", None, E9), ("F_W18.*fiche", None, CTL)]
for nm, d, env in L:
    f = g(nm+"$" if not nm.endswith(("$", "fiche")) else nm+(".*" if nm.endswith("fiche") else "")); R0 = essai(f, env, [(0, 0, 0)], tait=True, seuil=.2)
    propres = {k[1] for k, v in R0.items()}; b = boite(f[0]["s"])
    # l'embase : tout ce qui touche la fiche en place, plus les corps de la meme embase (boites voisines, meme nom de famille)
    fam = [e for e in env if e["nom"] in propres or any(k in e["court"] for k in ("broches", "corps", "SOLID", "ergot", "pattes")) and (np.abs((boite(e["s"])[:3]+boite(e["s"])[3:])/2-(b[:3]+b[3:])/2) < 9).all() and False]
    reste = [e for e in env if e["nom"] not in propres]; out = []
    for n, v in D6.items():
        R = essai(f, reste, droit(v, 8, .5), tait=True, seuil=.1)
        if not R: out.append(n)
        elif n == d: gene = {k[1].split("/")[-1]: (round(v2[0], 1), round(float(np.abs(np.array(v2[1][:3], float)).max()), 1), v2[2].round(1).tolist() if v2[2] is not None else None) for k, v2 in R.items()}
    e = [k[1].split("/")[-1][:34] for k in R0]
    print(f"{f[0]['court'][2:]:42s} {b.round(1).tolist()} embase {e} libre {out}"+(f"  <<< {d} gene par {gene}" if d and d not in out else ""))
