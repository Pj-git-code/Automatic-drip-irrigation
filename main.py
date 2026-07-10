import time
import board
import busio
import adafruit_ads1x15.ads1115 as ADS
from adafruit_ads1x15.analog_in import AnalogIn

# ---------------------------------------------------------------------
# Setup I2C bus and ADS1115
# ---------------------------------------------------------------------
i2c = busio.I2C(board.SCL, board.SDA)
ads = ADS.ADS1115(i2c)
ads.gain = 1  # +/-4.096V range; adjust if your sensor output exceeds this

# Analog input channel where pH sensor "Po" is connected
chan = AnalogIn(ads, ADS.P0)

# ---------------------------------------------------------------------
# Calibration constants (REPLACE with your own values after calibrating)
# Linear model: pH = slope * voltage + intercept
# ---------------------------------------------------------------------
SLOPE = -5.70
INTERCEPT = 21.34

NUM_SAMPLES = 10        # samples to average per reading
SAMPLE_DELAY = 0.05     # seconds between samples


def read_voltage_avg(samples=NUM_SAMPLES, delay=SAMPLE_DELAY):
    """Return the averaged voltage reading from the ADC channel."""
    total = 0.0
    for _ in range(samples):
        total += chan.voltage
        time.sleep(delay)
    return total / samples


def voltage_to_ph(voltage):
    """Convert a voltage reading to a pH value using the linear model."""
    return SLOPE * voltage + INTERCEPT


def calibrate():
    """
    Interactive helper: dip the probe in each buffer solution and press
    Enter to record the stabilized voltage. Use the printed voltages to
    compute SLOPE and INTERCEPT (simple 2-point linear fit), then update
    the constants above.
    """
    points = []
    for target_ph in (4.0, 6.86, 9.18):
        input(f"\nRinse probe, place in pH {target_ph} buffer, wait to "
              f"stabilize, then press Enter...")
        v = read_voltage_avg(samples=20, delay=0.1)
        print(f"  Voltage at pH {target_ph}: {v:.4f} V")
        points.append((v, target_ph))

    # Simple linear regression across collected points
    n = len(points)
    sum_v = sum(p[0] for p in points)
    sum_ph = sum(p[1] for p in points)
    sum_vv = sum(p[0] * p[0] for p in points)
    sum_vph = sum(p[0] * p[1] for p in points)

    slope = (n * sum_vph - sum_v * sum_ph) / (n * sum_vv - sum_v * sum_v)
    intercept = (sum_ph - slope * sum_v) / n

    print(f"\nCalculated SLOPE = {slope:.4f}, INTERCEPT = {intercept:.4f}")
    print("Update these constants at the top of the script.")


def main():
    print("Reading pH sensor. Press Ctrl+C to stop.\n")
    try:
        while True:
            voltage = read_voltage_avg()
            ph = voltage_to_ph(voltage)
            print(f"Voltage: {voltage:.4f} V   |   pH: {ph:.2f}")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    # Run main() for continuous readings, or call calibrate() once to
    # determine your SLOPE/INTERCEPT values, e.g.:
    #   calibrate()
    main()