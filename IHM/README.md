# IHM — écrans pilote KHÉPRI

Deux écrans AMOLED côte à côte : le **rond 1,75"** (régime moteur, consigne, alertes) et le
**rectangulaire 1,64"** (énergie : batterie, solaire, bilan).

| Dossier | Contenu |
|---|---|
| [`documentation/`](documentation/) | Documentation des deux cartes Waveshare |
| [`code/`](code/) | Firmwares des deux écrans (ESP-IDF 5.5, LVGL 8.3), passerelle de simulation, binaires et mises à jour OTA |
| [`code/docs/INTERFACE_facade_materiel_logiciel.md`](code/docs/INTERFACE_facade_materiel_logiciel.md) | Façade r19 / r20 : interrupteurs ARRÊT/SOL/VOL et coupure générale, incendie, anneau de LED, LED moteur, bouton moteur — ce que les cartes doivent lire et envoyer |
