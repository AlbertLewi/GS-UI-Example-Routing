"""
Adding queue based data on a loop into UI
"""

import threading
import time
from queue import Queue
import random

q = Queue()

def telemetry_producer():
    alt = 100
    while True:
        data = {
            "alt": alt,
            "vel": random.randint(0, 200),
            "ax": round(random.uniform(-10,10),2),
            "ay": round(random.uniform(-10,10),2),
            "az": round(random.uniform(-10,10),2)
        }
        q.put(data)
        alt += 1
        time.sleep(0.5)  # simulate telemetry

threading.Thread(target=telemetry_producer, daemon=True).start()



