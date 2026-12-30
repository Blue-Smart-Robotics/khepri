# Adapter le programme de l'ESP32 à la carte r29

Au 30 décembre 2026, le dépôt `khepri` ne contient aucun programme pour l'ESP32 de cette carte (`IHM/code` concerne la façade et l'écran rond). Ce document dit ce que ce programme devra faire. Les broches et les adresses sont dans `broches_controle_r29.h`, relu ligne à ligne contre le schéma.

## Avant le premier programme

**Figer la tension de la mémoire du module.** IO12 commande la carte de charge et règle aussi, au démarrage, la tension de la mémoire de l'ESP32. S'il est à 1 à cet instant, l'ESP32 ne démarre pas. R84 le tient à 0, mais un câble W07 abîmé peut le lever. Une fois par carte, de façon définitive :

```
espefuse.py --port PORT set_flash_voltage 3.3V
```

## Au démarrage, dans cet ordre

1. IO12 et IO13 à 0, IO2 à 0, IO15 à 0 (ventilateur à fond).
2. Impulsion de 1 ms à 1 sur IO2 : le multiplexeur I2C repart de zéro.
3. Extenseur U42 : écrire 0 dans les sorties **avant** de les configurer en sortie, puis `SORTIES`. Les broches inutilisées passent aussi en sortie.
4. Vérifier que tout répond : jauge, chargeur, deux baromètres, Pitot, courant, température, centrale inertielle (WHO_AM_I = 0x47).
5. Régler le chargeur U35 par I2C, puis seulement autoriser la charge.

## Règles que le matériel n'impose pas

| Règle | Pourquoi |
|---|---|
| Charge des cellules : 0,55 A au plus tant que leur fiche n'est pas connue, arrêt si TH1 ou TH2 sort de 0 à 45 °C | R88 limite à 0,68 A environ. Une LiPo 404050 fait environ 1000 mAh |
| Pas de charge quand le ventilateur ne tourne pas | U35 et les cellules chauffent ensemble |
| Tachymètre muet : moins de 5 A aux chaussettes en moyenne sur 1 minute. Demander moins d'effort aux servos par CAN, ou couper leur 24 V : la carte ne mesure pas ce courant | Q18 approche 150 °C à 10 A sans air (calcul) |
| Sur cellules : prévenir sous 6,8 V, éteindre la façade (IO13 à 1) sous 6,4 V | La carte n'a pas de coupure basse tension. Au-delà, seul le circuit de protection de chaque cellule arrête la décharge |
| Ne pas relancer la charge sans surveiller la température si une cellule est passée sous 2,5 V | Une LiPo trop vidée peut gonfler à la recharge |
| Ne demander le 24 V des chaussettes que si `BOUCLE_J27` est à 1, et couper si `CHAUSSETTES_OK` tombe. Remettre d'abord `CHAUSSETTES_ARRET` à 0 : tant qu'elle est à 1, `BOUCLE_J27` lit 0 | Évite des redémarrages en boucle sur un court-circuit. Le matériel refuse de toute façon ce 24 V pendant les 6 s qui suivent l'arrivée de la batterie |
| `ALIM_24V_OK` arrive environ 6 s après le bus, 11 s au plus : ne pas signaler de panne avant 15 s | Retard voulu, le temps de la précharge du planeur. Ce témoin et `CHAUSSETTES_OK` sont tirés par le 24 V qu'ils surveillent : ils valent 0 sans batterie |
| `ALIM_24V_OK` à 0 ensuite : passer la façade en économie et prévenir le pilote | La carte vit sur ses cellules, environ 1 heure avec la façade à 1 A |
| Les deux lignes d'un même inverseur à 1 (SOL et VOL, ou propulsion MARCHE et COUPURE) : le signaler au pilote | Fil coupé ou inverseur en panne |
| Aucun transfert I2C pendant plus de 50 ms : impulsion sur IO2, puis nouvelle tentative | Un capteur bloqué ne doit pas emporter les autres |
| Chien de garde de l'ESP32 actif | Aucun circuit ne surveille le programme |

## Mesures à étalonner

- **Tension du bus** : `tension = lecture x 22,70`. Étalonner en deux points, 36 et 50 V. Le rapport a changé par rapport à la carte de la r28.
- **Courant de la carte** (U41) : 20 mΩ, 125 µA par pas si on règle la calibration à 2048.
- **Jauge** (U38) : 10 mΩ, cellules en série, capacité à recopier de la fiche des cellules.
- **Pitot** (U26) : zéro à relever moteurs et ventilateur arrêtés, à chaque mise en route.

## Ce que le programme ne peut pas faire

- Garantir l'arrêt des moteurs : il lit le levier rouge et envoie un ordre par CAN, sans aucune liaison câblée. J27 et `CHAUSSETTES_ARRET` ne coupent que le 24 V des chaussettes.
- Rester allumé si le fil MARCHE casse : la coupure est câblée. Le second câble sur J23 est la parade.
- Commander l'alarme incendie prévue par `IHM/code/docs/INTERFACE_facade_materiel_logiciel.md` : aucune carte n'a encore le détecteur, la diode ni le buzzer. IO32 (TP7), P11 (TP8) et P12 (TP9) sont libres pour eux.
