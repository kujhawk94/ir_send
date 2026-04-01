#!/usr/bin/env python3
import pigpio
import time
import sys

# === Configuration ===
TX_GPIO = 18               # GPIO pin connected to IR LED (must support PWM)
CARRIER_FREQ = 38000       # 38 kHz carrier
CARRIER_DUTY = 0.33        # ~33% duty cycle
CARRIER_PERIOD_US = int(1_000_000 / CARRIER_FREQ)           # ~26 µs
CARRIER_MARK_US = int(CARRIER_PERIOD_US * CARRIER_DUTY)     # high time
CARRIER_SPACE_US = CARRIER_PERIOD_US - CARRIER_MARK_US      # low time

# === Flipper-captured IR NEC timings (microseconds) ===
TIMINGS = [
    1304,  475, 1276,  475,  386, 1338, 1304,  475,
    1275,  475,  386, 1336,  417, 1336,  415, 1336,
     416, 1335, 1306,  474,  386, 1336,  416, 8565,
    1304,  475, 1276,  475,  386, 1338, 1304,  475,
    1275,  475,  386, 1336,  417, 1336,  415, 1336,
     416, 1335, 1306,  474,  386, 1336,  416, 8565,
    1304,  475, 1276,  475,  386, 1338, 1304,  475,
    1275,  475,  386, 1336,  417, 1336,  415, 1336,
     416, 1335, 1306,  474,  386, 1336,  416, 8565,
    1304,  475, 1276,  475,  386, 1338, 1304,  475,
    1275,  475,  386, 1336,  417, 1336,  415, 1336,
     416, 1335, 1306,  474,  386, 1336,  416, 8565
]

def generate_carrier_wave(pi, mark_time_us):
    """Generate a burst of 38 kHz modulated PWM for mark_time_us."""
    pulses = []
    total = 0
    while total + CARRIER_PERIOD_US <= mark_time_us:
        pulses.append(pigpio.pulse(1<<TX_GPIO, 0, CARRIER_MARK_US))   # ON
        pulses.append(pigpio.pulse(0, 1<<TX_GPIO, CARRIER_SPACE_US))  # OFF
        total += CARRIER_PERIOD_US
    remainder = mark_time_us - total
    if remainder > 0:
        pulses.append(pigpio.pulse(1<<TX_GPIO, 0, remainder))  # leftover
    return pulses

def build_ir_wave(pi, timings):
    pi.set_mode(TX_GPIO, pigpio.OUTPUT)
    pi.wave_clear()

    pulses = []
    for i, t in enumerate(timings):
        if i % 2 == 0:
            pulses.extend(generate_carrier_wave(pi, t))
        else:
            pulses.append(pigpio.pulse(0, 0, t))  # idle (gap)
    pi.wave_add_generic(pulses)
    wave_id = pi.wave_create()
    return wave_id

def main():
    pi = pigpio.pi()
    if not pi.connected:
        print("ERROR: pigpio daemon not running", file=sys.stderr)
        sys.exit(1)

    try:
        wave_id = build_ir_wave(pi, TIMINGS)
        pi.wave_send_once(wave_id)
        while pi.wave_tx_busy():
            time.sleep(0.01)
        pi.wave_delete(wave_id)
    finally:
        pi.stop()

if __name__ == "__main__":
    main()
