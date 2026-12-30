# Modèles 3D de la pile BSR Flight Power Module

| Modèle | Fichier |
|---|---|
| **Instrument complet, r28** | [`KHEPRI_instrument_r28.zip`](../BSR%20flight%20power%20module/fabrication/maquette/KHEPRI_instrument_r28.zip) (STEP de l'assemblage) |
| **Drive KHEPRI r28** | [`Drive_KHEPRI_r28_encombrement.step`](../BSR%20flight%20power%20module/fabrication/circuits/bsr_drive_instrument/3_schema/Drive_KHEPRI_r28_encombrement.step) et [`Drive_KHEPRI_r28_circuit_nu.step`](../BSR%20flight%20power%20module/fabrication/circuits/bsr_drive_instrument/3_schema/Drive_KHEPRI_r28_circuit_nu.step) |
| `carte_controle.step` | carte de contrôle **r29**, équipée, export KiCad 9 du 30 décembre 2026. L'assemblage complet ci-dessus contient encore celle de la r28 |
| `carte_pmp.step` | carte de charge PMP, export KiCad 9 du 4 novembre 2026 (circuit nu, voir son README) |

Les anciens modèles de la Drive (v3.7) et de l'instrument (r05 et r16) ont été retirés le
29 décembre 2026. Ils restent dans l'historique du dépôt, au commit `4b8c5c5`.

## Calage

- `carte_controle.step` et `carte_pmp.step` sont dans **le même repère** (repère
  KiCad, carte de x 104,2 à 183,8 et y 28,85 à 178,85 mm) : ils se superposent
  directement, seul l'empilement en Z est à régler.
- Dans ce repère (Y vers le bas), les trous M3 (Ø 3,4) communs avec la Drive sont en
  (124,53 ; 66,30), (148,13 ; 66,30), (124,53 ; 104,80), (148,13 ; 104,80),
  (124,53 ; 147,30), (148,13 ; 147,30) et (166,53 ; 157,30), plus quatre trous au-dessus
  du bord haut des cartes (y 21,8 et 26,3).
- `instrument/r16/marquage/` : marquage de la façade, toujours utilisé.
