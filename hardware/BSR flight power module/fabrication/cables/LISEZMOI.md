# Faisceaux et tubes (r21)

- [`table_des_faisceaux.csv`](table_des_faisceaux.csv) : 21 faisceaux électriques, la nappe de l'écran rond et 5 tubes. Longueur de coupe, connecteur et contact de chaque bout.
- [`table_des_fils.csv`](table_des_fils.csv) : chaque fil, de quelle broche à quelle broche, signal, section et couleur.
- [`KHEPRI_cablage_3D.step`](KHEPRI_cablage_3D.step) : le tracé réel de chaque fil dans l'instrument, à ouvrir dans SolidWorks avec le reste.

## À savoir

- Les longueurs comprennent le mou et le dénudage. Les couper d'abord à cette cote, les raccourcir seulement après essai à blanc.
- **Numérotation** : broche 1 vers broche 1 partout, sauf **W06** (EH 5 broches 2 à 5 → PH 4 broches 1 à 4) et les bouchons ou fils soudés signalés dans la table des fils.
- **Contrôler chaque faisceau à l'ohmmètre, sur les 2 bouts et entre fils voisins, avant de le brancher.**
- **W15 et W16** (cellules lithium) : vérifier la polarité au multimètre. Une inversion détruit la carte.
- **W03** traverse l'arbre creux du bouton (Ø3) : sertir les 2 bouts, passer les fils un par un, puis clipser le second boîtier. Fils à isolant fin, PTFE ou FEP.
- **W05** : torsader D+ et D−. **W06** : torsader CANH et CANL.
- **W10 et W11** : contacts Deutsch de taille 20, poussés dans leur boîtier une fois l'arrière presque en place (notice, étape 9).
- **W18** est un bouchon : il ferme la boucle d'arrêt d'urgence. Sans lui, la sortie 24 V des chaussettes reste coupée. Le remplacer par le vrai bouton si on en monte un.
- **Ne jamais brancher en même temps** la prise USB `J1` de la BSR Drive et W05.
- Embases laissées libres : `J7` (GPS de l'écran rond), `J14` et `J23` (carte de contrôle).
- La carte de contrôle a aussi une prise d'antenne, sans antenne prévue : laisser son Wi-Fi coupé.
