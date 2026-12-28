# Réglages de départ de la Drive KHEPRI r28 (micrologiciel ODrive 0.5.x de BSR, branche main de mod-drive + drive_khepri_r28.patch).
# Dans odrivetool :  %run -i configuration_khepri.py     (odrv0 doit être connecté, moteurs à l'arrêt, hélices démontées)
# Noms vérifiés dans odrive-interface.yaml de la branche main de mod-drive. Valeurs calculées ou prises dans la fiche du moteur : À VÉRIFIER AU BANC.
from odrive.utils import set_motor_thermistor_coeffs

c = odrv0.config
c.enable_brake_resistor = False            # l'étage de frein n'existe plus sur la r28
c.dc_bus_undervoltage_trip_level = 36.0    # batterie 14S LFP : 42 V en fin de décharge
c.dc_bus_overvoltage_trip_level = 54.0     # 50,5 V en fin de charge ; les condensateurs sont des 63 V, le DRV8301 est limité à 65 V
c.dc_max_positive_current = 120.0          # A pris à la batterie pour les deux moteurs ; 150 quand les essais à 61 A efficaces sont passés
c.dc_max_negative_current = -5.0           # A rendus à la batterie ; à accorder avec le BMS avant tout essai de récupération
c.gpio3_mode = GPIO_MODE_ANALOG_IN         # sonde de température du moteur M0 (J8 broche 5)
c.gpio4_mode = GPIO_MODE_ANALOG_IN         # sonde de température du moteur M1 (J4 broche 5)
for g in ("gpio9_mode", "gpio10_mode", "gpio11_mode", "gpio12_mode", "gpio13_mode", "gpio14_mode"):
    setattr(c, g, GPIO_MODE_DIGITAL)       # capteurs à effet Hall sur les entrées de codeur

for axe, broche in ((odrv0.axis0, 3), (odrv0.axis1, 4)):          # axis0 = M0 = moteur droit (J8), axis1 = M1 = moteur gauche (J4)
    m = axe.motor.config
    m.motor_type = MOTOR_TYPE_HIGH_CURRENT
    m.pole_pairs = 7                       # FreeRchobby 6368 : 14 pôles
    m.torque_constant = 8.27 / 190         # 190 tr/min par volt
    m.requested_current_range = 120.0      # gain 20 : pleine échelle de 148 A (pris en compte après redémarrage)
    m.current_lim = 70.0                   # A crête = 50 A efficaces, premiers essais ; 86 au plus (61 A efficaces) après les essais 5
    m.current_lim_margin = 20.0
    m.calibration_current = 15.0
    m.resistance_calib_max_voltage = 4.0
    axe.encoder.config.mode = ENCODER_MODE_HALL
    axe.encoder.config.cpr = 6 * 7
    axe.config.watchdog_timeout = 0.5      # OBLIGATOIRE : sans message pendant 0,5 s, le moteur se coupe
    axe.config.enable_watchdog = True
    # sonde du moteur : 10 kOhm à 25 °C vers la masse, rappel de 10 kOhm (R86, R87). Beta à lire sur la fiche de la sonde.
    set_motor_thermistor_coeffs(axe, 10000, 10000, 3950, 0, 130, thermistor_bottom=True)
    axe.motor.motor_thermistor.config.gpio_pin = broche
    axe.motor.motor_thermistor.config.temp_limit_lower = 80
    axe.motor.motor_thermistor.config.temp_limit_upper = 110
    axe.motor.motor_thermistor.config.enabled = True

print("Réglages écrits, pas encore enregistrés. Les relire, puis : odrv0.save_configuration()")
