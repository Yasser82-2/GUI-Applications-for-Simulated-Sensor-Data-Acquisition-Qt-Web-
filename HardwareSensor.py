import time
from seeed_dht import DHT

class HardwareSensor:
    def __init__(self, pin_bcm=22, sensor_type="11"):
        self.d = DHT(sensor_type, pin_bcm)
        self.last_h = 50.0
        self.last_t_f = 72.0
        self._last_ts = 0.0
        self.min_interval = 2.0

    def generate_values(self):
        now = time.time()
        if now - self._last_ts < self.min_interval:
            return self.last_h, self.last_t_f
        for _ in range(3):
            h, tC = self.d.read()
            if h is not None and tC is not None:
                tF = tC * 9.0 / 5.0 + 32.0
                self.last_h, self.last_t_f = float(h), float(tF)
                self._last_ts = time.time()
                return self.last_h, self.last_t_f
            time.sleep(2)
        return self.last_h, self.last_t_f
