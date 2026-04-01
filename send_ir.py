#!/usr/bin/env python3
import pigpio
import time
import sys

# GPIO pin for IR LED (BCM numbering)
TX_PIN = 18

# 38 kHz carrier at 50% duty cycle
CARRIER_FREQ = 38000     # Hz
CARRIER_DUTY = 330_000   # range is 0 (off) to 1_000_000 (100%)

# Your Flipper-captured NEC timings (µs)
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
     416, 1335, 1306,  474,  386, 1336,  416, 8565,
]
def main():
    pi = pigpio.pi()
    if not pi.connected:
        print("ERROR: Cannot connect to pigpio daemon. Is pigpiod running?", file=sys.stderr)
        sys.exit(1)

    try:
        for i, gap in enumerate(TIMINGS):
            if i % 2 == 0:
                # ON-burst: enable hardware PWM
                pi.hardware_PWM(TX_PIN, CARRIER_FREQ, CARRIER_DUTY)
            else:
                # OFF-gap: shut off PWM
                pi.hardware_PWM(TX_PIN, 0, 0)
            time.sleep(gap / 1_000_000)
    finally:
        # Always turn off PWM and cleanup
        pi.hardware_PWM(TX_PIN, 0, 0)
        pi.stop()

if __name__ == "__main__":
    main()
