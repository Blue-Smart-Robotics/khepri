# Micrologiciel de la Drive KHEPRI r28

Base : dépôt `mod-drive`, branche `main` (micrologiciel de la BSR Drive v3.8.1 ; le correctif s'applique sur le commit 782cbc5). La r28 a le même diviseur de mesure du bus que la BSR Drive v3.8 (rapport 19). Avec un micrologiciel de v3.7, la tension du bus serait lue 1,7 fois trop basse.

```
git checkout main
git apply chemin/vers/drive_khepri_r28.patch
```

Compiler avec l'option `-DBSR_DRIVE_KHEPRI`. Elle abaisse le seuil de surintensité des DRV8301 au code 13 (0,282 V), adapté aux transistors de 1,9 mΩ. Sans elle, le seuil autoriserait 260 à 470 A.

Puis, dans `odrivetool` : `%run -i configuration_khepri.py`, relire les valeurs, enregistrer. Le chien de garde y est activé sur les deux moteurs.

À savoir :

- L'étage de frein n'existe plus : laisser `enable_brake_resistor` à `False`. Les broches PB10, PB11 et PA5 du processeur sont libres.
- Les limites de température de la carte (réduction à 90 °C, arrêt à 105 °C) restent celles du micrologiciel de la BSR Drive v3.8.1. À 61 A efficaces, le calcul donne 87 °C à la thermistance de M0 pour une ambiante de 25 °C : la réduction commencera avant 61 A dès qu'il fait plus chaud.
- La sonde de M1 lit environ 13 °C de moins que celle de M0 pour la même charge : M0 est plus près de l'arrivée du bus.
