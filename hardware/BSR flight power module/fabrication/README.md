# Dossier de fabrication — instrument de vol KHEPRI (r27)

> **BSR Drive en r28 (28 décembre 2026).** La r27 de cette carte ne doit pas être fabriquée ; la r28 la remplace : [`circuits/bsr_drive_instrument/`](circuits/bsr_drive_instrument/LISEZMOI.md). Le reste du dossier est en r27. La maquette 3D, l'animation et l'assemblage STEP montrent encore l'ancienne carte. J29 est déplacé de 18 mm : le faisceau W05 garde sa longueur, son tracé 3D n'est pas refait.

25 décembre 2026. Tout ce qu'il faut pour commander, imprimer, plier, câbler et monter un exemplaire. **Ce dossier fait foi** : si un README de carte dit autre chose plus bas dans son historique, c'est ici qu'est l'état à fabriquer.

> **Prototype, jamais monté.** Les pièces ont été vérifiées ensemble en 3D et les cartes par le contrôle de règles de KiCad. Rien n'a encore été fabriqué ni mis sous tension. Faire relire par une personne qualifiée avant de commander, puis avant toute mise sous 48 V et tout usage en vol.

## Quoi envoyer à qui

| Dossier | À qui | Quoi demander |
|---|---|---|
| [`circuits/`](circuits/LISEZMOI.md) | fabricant de circuits (JLCPCB, PCBWay, Eurocircuits…) | 6 cartes : un `.zip` de gerbers, une nomenclature et un fichier de placement par carte. BSR Drive : PCBWay, pas JLCPCB. Épaisseurs et cuivres dans le LISEZMOI |
| [`tolerie_et_cuivre/`](tolerie_et_cuivre) | tôlier (découpe laser et pliage) | 2 tôles alu 5754 de 1 mm ; 2 barrettes DC en cuivre de 3 mm, 6 barrettes de phase en cuivre de 2 mm (3 formes), 6 entretoises cuivre et 6 écrous à collet (tournés). Développés DXF, STEP et plan coté |
| [`usinage/`](usinage) | usineur | 1 dissipateur aluminium, 3 traversées pneumatiques en laiton |
| [`impression_3d/`](impression_3d/LISEZMOI.md) | service d'impression, ou votre imprimante | 19 pièces, STL et STEP |
| [`cables/`](cables/LISEZMOI.md) | câbleur, ou vous | 21 faisceaux : longueurs, contacts, table fil à fil, tracé 3D |
| [`montage/`](montage/NOTICE_DE_MONTAGE.pdf) | la personne qui monte | notice illustrée, dans l'ordre vérifié en 3D. Le détail du contrôle est dans [`CONTROLE_DU_MONTAGE.md`](montage/CONTROLE_DU_MONTAGE.md) |
| [`maquette/`](maquette/LISEZMOI.md) | vous, la personne qui monte, la CAO | **animation d'assemblage** (vidéo et page 3D interactive), assemblage complet en STEP zippé, sources de la maquette |
| [`NOMENCLATURE.csv`](NOMENCLATURE.csv) | achats | toutes les pièces hors composants soudés |

## À régler avant de commander

1. **Prises SurLok** : commander d'abord une prise de phase et une prise de bus, puis mesurer l'embase et la longueur du goujon. Ces cotes viennent du catalogue. Les barrettes et les trous des tôles en dépendent.
   - **Ventilateur** : 24 V à 4 fils, fiche XH. L'ordre des fils (noir, rouge, jaune, bleu) vient de la photo du vendeur : le comparer aux lettres N R J B de la carte avant de brancher, une inversion détruirait le ventilateur.
2. **Inverseurs C&K 7211 K12 et 7101T** : choisir le suffixe de contact et d'étanchéité. **Garde MS25224-1** : redessinée d'après les cotes publiées. L'acheter d'abord, mesurer la distance du trou au bout libre (13,5 mm supposés, 14,5 au plus) et sa forme avant d'imprimer le socle. Contacts dorés conseillés, le courant est très faible.
3. **Fusibles Schurter UMT-H** (F2 du contrôle, F1 de la PMP) : confirmer les codes, et comparer leur pouvoir de coupure de 1 kA au courant de court-circuit de la batterie.
4. **Codes LCSC** : laissés vides quand ils n'ont pas pu être vérifiés. Le fabricant les retrouve avec la référence. Trois quartz restent à choisir selon leur spécification.
5. **Écrans et moteur** : vérifier sur les pièces reçues la nappe des deux dalles et l'entraxe des 3 trous du moteur.
6. **Tableau de bord** : découpe [`Gabarit_tableau_de_bord.dxf`](tolerie_et_cuivre/Gabarit_tableau_de_bord.dxf). Un simple trou rond de Ø 80 et 4 trous Ø 4,3. L'instrument entre par l'arrière ; la bande lumineuse, la bague et l'écran rond se clipsent ensuite par l'avant. Prévoir un appui à l'arrière : l'instrument pèse environ 1,7 kg et dépasse de 235 mm derrière le tableau.
7. **Côté planeur** : l'instrument n'a ni fusible principal, ni précharge, ni coupure physique. Lire l'[étape 14 de la notice](montage/NOTICE_DE_MONTAGE.md) avant de concevoir le câblage de la batterie. Le levier sous garde rouge n'envoie qu'un signal.
8. **Plastique ignifugé** (UL 94 V-0) pour `Fond_Arriere_Octo`, qui porte les bornes de la batterie, et `Berceau_Cellules`. Le demander aussi pour les autres pièces noires si le fournisseur l'a.
9. **Deux séries de prises de phase**, clé 1 à gauche et clé 2 à droite : ne pas commander six prises identiques.

## Ce qui a été vérifié

- 6 cartes : 0 erreur de règles, 0 liaison manquante ; schéma et circuit identiques sur les 5 cartes qui ont un schéma KiCad.
- Gerbers relus par un second logiciel : contours, couches et perçages cohérents.
- Taille et tension de chaque composant comparées à son empreinte et à son rail.
- Distance entre toutes les pièces nues de potentiels différents (barrettes, écrous, vis, châssis) : 1,9 mm au moins.
- 1 548 volumes 3D testés deux à deux : aucune collision, hors filetages et pièces serrées voulues.
- Tous les fils et tubes tracés un par un, sans traverser de pièce, avec leur rayon de courbure.
- Montage rejoué pièce par pièce dans l'ordre de la notice : trajet de chaque pièce, enfichage des 20 fiches, accès des tournevis et des clés, passage de l'instrument dans le tableau de bord. Aucun blocage.

## Ce qui n'a pas été vérifié

- **Puissance de 6 kW, échauffement, courant ondulé des condensateurs** : à mesurer au banc, en montant par paliers. Les prises SurLok sont données pour 70 A, les bornes M5 soudées sur la BSR Drive aussi (r23). À 3 kW par moteur il passe environ 61 A : la marge est faible, mesurer l'échauffement avant de tenir cette puissance. Pour la BSR Drive r28, le calcul donne 55 A en continu à 25 °C d'air ; à 61 A, une borne de bus et les condensateurs dépassent leur limite.
- Compatibilité électromagnétique, vibrations, tenue mécanique, étanchéité.
- Hauteurs réelles des connecteurs accouplés, à mesurer sur les premières pièces.
- La PMP n'a pas de schéma KiCad : son contrôle porte sur la liste de connexions reprise d'Altium.
- `NTMFS6H836NL` (carte de contrôle) : caractéristiques à relire sur la fiche du fabricant.

## Refaire les fichiers

Les scripts sont dans [`outils/`](outils/LISEZMOI.md). Après toute retouche d'une carte dans KiCad, refaire au minimum les gerbers, la nomenclature et le placement de cette carte.
