# Modes de défaillance

Une seule panne à la fois, étudiée sur le schéma. Ce n'est pas une AMDEC quantifiée : aucun taux de défaillance n'est calculé, et rien ici ne vaut un accord de navigabilité.

## Garder l'instrument allumé

| Panne | Carte de la r28 | r29 | Comment on la voit |
|---|---|---|---|
| Batterie principale débranchée ou vide | passage sur les cellules | passage sur les cellules | `ALIM_24V_OK` à 0 |
| U2 en panne | passage sur les cellules | passage sur les cellules | `ALIM_24V_OK` à 0 alors que le bus est présent |
| U47 bloqué à 0, ou C106 en court-circuit | sans objet | aucun des deux 24 V ne démarre : l'instrument reste sur ses cellules, les chaussettes sont sans courant | `ALIM_24V_OK` à 0 alors que le bus est présent |
| U47 absent, ou C106 ouvert | sans objet | départ immédiat, comme avant : la précharge ne se termine pas | essais 11 et 12 de la procédure |
| F2 fondu, ou rompu par les vibrations | passage sur les cellules | passage sur les cellules ; plot souple conseillé sous la carte | tension du bus lue à 0 |
| Instrument oublié sur MARCHE, batterie débranchée | les cellules se vident jusqu'à la coupure de leur circuit de protection | idem : la carte n'a pas de coupure basse tension | jauge U38 ; le programme prévient sous 6,8 V et éteint la façade sous 6,4 V |
| Cellules mortes ou débranchées | instrument alimenté par la batterie seule | idem | jauge U38, tension |
| U36 ou Q12 en court-circuit | les cellules alimentent U2 à l'envers, sans dégât | idem | consommation anormale sur U41 |
| **Fil MARCHE coupé (W02, broche 2)** | **tout s'éteint** | **tout s'éteint, sauf si un second câble est branché sur J23** | non détectable avant la coupure |
| Contact MARCHE qui saute moins de 4 ms, cellules branchées | l'instrument s'éteint et redémarre au-delà de 0,3 ms environ | sans effet (C108, C109) | essai 29 de la procédure |
| Fil MARCHE à la masse | impossible d'éteindre | idem | l'interrupteur n'a plus d'effet |
| U30 en court-circuit d'entrée à sortie | 24 V sur la façade | idem : aucune protection en aval | façade détruite |
| Capteur qui bloque le bus I2C | tous les capteurs perdus | remise à zéro par IO2, un canal perdu | absence de réponse sur un seul canal |
| U1 en panne, ou 3,3 V en court-circuit | calculateur arrêté, CAN muet ; la Drive garde son dernier ordre sans chien de garde | idem | façade figée ; le chien de garde de la BSR Drive doit couper les moteurs |
| Programme bloqué | affichage figé, ventilateur au dernier réglage | idem | chien de garde de l'ESP32, à activer |

## Alimenter les chaussettes

| Panne | Carte de la r28 | r29 | Comment on la voit |
|---|---|---|---|
| Q18 percé | bus de 50 V sur la sortie, Q19 fermé provoque un court-circuit, F2 fond | idem : D12 écrête, F2 coupe (1500 A) | F2 fondu |
| Court-circuit dans une chaussette | limite de courant de U43, 12,7 à 21 A | 11,3 à 18,9 A, redémarrages répétés | `CHAUSSETTES_OK` à 0 |
| J27 ouvert ou son fil coupé | sortie coupée | sortie coupée | `BOUCLE_J27` à 0 |
| Fils de J27 pincés ensemble | la coupure manuelle n'agit plus | idem, le programme peut encore couper | `BOUCLE_J27` reste à 1 |
| 24 V sur un fil du CAN (câble W09 abîmé) | U3 détruit au-delà de 16 V | U3 tient 36 V, bus CAN muet | erreurs CAN |

## Tensions excessives

| Panne | Carte de la r28 | r29 |
|---|---|---|
| Batterie débranchée pendant que les moteurs freinent, bus à 60 V | U2, D2 et C24 à leur limite ou au-delà | U2 tient 80 V, Q18 et Q19 100 V, D8 conduit dès 60 V |
| Batterie branchée à l'envers | F2 fond à travers U8 | F2 fond à travers D8 et Q19 |
| Cellule branchée à l'envers | destruction de U35 et U38 | idem : **aucune protection, voltmètre obligatoire avant de brancher** |

## Causes communes, à connaître

- Le câble W02 porte la ligne MARCHE et les deux inverseurs de la façade : le perdre éteint l'instrument.
- J26 porte le 24 V et le CAN des chaussettes : l'arracher coupe les deux.
- J21, J22, J23 et J27 ont la même prise à deux points : une cellule branchée sur J23 est en court-circuit à travers D13. Étiqueter les câbles.
- Le levier rouge n'a aucune liaison câblée avec la puissance : il passe par W02, l'extenseur U42, le programme de l'ESP32, puis le CAN.
