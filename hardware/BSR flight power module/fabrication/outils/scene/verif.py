# verif.py [seuil penetration] : interferences et jeux de la scene r21 -> v.txt, vj.txt
import scene2, scene, pickle, sys, subprocess
P = [p for p in scene2.parts() if len(p["T"])]
scene.ecrit(P, "v.bin"); pickle.dump([(p["nom"], p.get("ref"), p["g"]) for p in P], open("v.pkl", "wb")); print(len(P), sum(len(p["T"]) for p in P))
subprocess.run(["./interf", "v.bin", "0.05", "v.txt", "2"]); subprocess.run(["./jeu", "v.bin", "1.5", "vj.txt"])
