import math
import random

class PseudoSensor:
    def __init__(self):
        self.ticks = 0
        self.humVal = 50.0
        self.tempVal = 72.0  # °F

    def generate_values(self):
        self.ticks += 1
        angle = (self.ticks % 600) / 600.0 * 2 * math.pi
        hum = max(30, min(70, 50 + 10 * math.sin(angle) + random.gauss(0, 2)))
        temp = max(65, min(82, 73 + 4 * math.sin(angle + 1.2) + random.gauss(0, 1)))
        self.humVal, self.tempVal = hum, temp
        return self.humVal, self.tempVal
