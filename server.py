import os
import tornado.ioloop
import tornado.web
import tornado.websocket
import json
import asyncio
from datetime import datetime

# Gestion dynamique du mode capteur réel/simulation
sensor_mode = os.getenv('SENSOR_MODE', 'sim').lower()
try:
    if sensor_mode == 'real':
        from HardwareSensor import HardwareSensor
        pseudo_sensor = HardwareSensor(pin_bcm=22, sensor_type="11")  # DHT11 sur D22
    else:
        from pseudoSensor import PseudoSensor
        pseudo_sensor = PseudoSensor()
except Exception as e:
    print(f"[WARN] Capteur réel indisponible ({e}), bascule en simulation.")
    from pseudoSensor import PseudoSensor
    pseudo_sensor = PseudoSensor()

sensor_data = []  # Stocke les (timestamp, humidité, température)
clients = set()   # Suivi des clients WS connectés
alarm_thresholds = {
    'temperature': 85.0,  # Seuil alarme température par défaut
    'humidity': 75.0      # Seuil alarme humidité par défaut
}

class WebSocketHandler(tornado.websocket.WebSocketHandler):
    def open(self):
        print("WebSocket opened")
        clients.add(self)
        self.write_message(json.dumps({
            'type': 'alarm_thresholds',
            'temperature': alarm_thresholds['temperature'],
            'humidity': alarm_thresholds['humidity']
        }))
        self.check_connection_status()
    def on_message(self, message):
        print(f"Received message: {message}")
        try:
            command = json.loads(message)
            command_type = command.get('type')
            if command_type == 'READ_SINGLE':
                self.read_single_value()
            elif command_type == 'READ_10':
                asyncio.ensure_future(self.read_10_values())
            elif command_type == 'CALC_STATS':
                self.calculate_statistics()
            elif command_type == 'SET_ALARM':
                self.set_alarm_thresholds(command.get('temperature'), command.get('humidity'))
            elif command_type == 'QUIT':
                self.close()
                tornado.ioloop.IOLoop.current().stop()
            else:
                self.write_message(json.dumps({'type': 'error', 'message': 'Unknown command'}))
        except json.JSONDecodeError:
            self.write_message(json.dumps({'type': 'error', 'message': 'Invalid JSON format'}))
        except Exception as e:
            self.write_message(json.dumps({'type': 'error', 'message': str(e)}))
    def on_close(self):
        print("WebSocket closed")
        clients.discard(self)
    def check_origin(self, origin):
        return True
    def check_connection_status(self):
        self.write_message(json.dumps({'type': 'status', 'server_status': 'connected', 'python_status': 'connected'}))
    def read_single_value(self):
        hum, temp = pseudo_sensor.generate_values()
        timestamp = datetime.now().isoformat()
        sensor_data.append({'timestamp': timestamp, 'humidity': hum, 'temperature': temp})
        self.broadcast_message({'type': 'sensor_update', 'humidity': f'{hum:.2f}', 'temperature': f'{temp:.2f}'})
        self.check_alarms(hum, temp)
    async def read_10_values(self):
        global sensor_data
        sensor_data = []
        self.broadcast_message({'type': 'info', 'message': 'Reading 10 values...'})
        for i in range(10):
            hum, temp = pseudo_sensor.generate_values()
            timestamp = datetime.now().isoformat()
            sensor_data.append({'timestamp': timestamp, 'humidity': hum, 'temperature': temp})
            self.broadcast_message({'type': 'sensor_update', 'humidity': f'{hum:.2f}', 'temperature': f'{temp:.2f}'})
            self.check_alarms(hum, temp)
            await asyncio.sleep(1)
        self.broadcast_message({'type': 'info', 'message': '10 readings completed.'})
    def calculate_statistics(self):
        if not sensor_data:
            self.write_message(json.dumps({'type': 'info', 'message': 'No data to analyze.'}))
            return
        last_10_data = sensor_data[-10:]
        if not last_10_data:
            self.write_message(json.dumps({'type': 'info', 'message': 'Not enough data for statistics.'}))
            return
        humidities = [d['humidity'] for d in last_10_data]
        temperatures = [d['temperature'] for d in last_10_data]
        min_hum = min(humidities)
        max_hum = max(humidities)
        avg_hum = sum(humidities) / len(humidities)
        min_temp = min(temperatures)
        max_temp = max(temperatures)
        avg_temp = sum(temperatures) / len(temperatures)
        stats = {
            'type': 'statistics',
            'humidity': {'min': f'{min_hum:.2f}', 'max': f'{max_hum:.2f}', 'avg': f'{avg_hum:.2f}'},
            'temperature': {'min': f'{min_temp:.2f}', 'max': f'{max_temp:.2f}', 'avg': f'{avg_temp:.2f}'}
        }
        self.broadcast_message(stats)
    def set_alarm_thresholds(self, temp_threshold, hum_threshold):
        global alarm_thresholds
        try:
            alarm_thresholds['temperature'] = float(temp_threshold)
            alarm_thresholds['humidity'] = float(hum_threshold)
            self.broadcast_message({'type': 'info', 'message': 'Alarm thresholds updated.'})
            if sensor_data:
                last_hum = sensor_data[-1]['humidity']
                last_temp = sensor_data[-1]['temperature']
                self.check_alarms(last_hum, last_temp)
        except ValueError:
            self.write_message(json.dumps({'type': 'error', 'message': 'Invalid alarm threshold values.'}))
    def check_alarms(self, humidity, temperature):
        alarm_triggered = False
        alarm_message = "OK"
        if temperature > alarm_thresholds['temperature']:
            alarm_triggered = True
            alarm_message = f"ALARME: Température ({temperature:.2f}°F) > Seuil ({alarm_thresholds['temperature']:.2f}°F)"
        if humidity > alarm_thresholds['humidity']:
            alarm_triggered = True
            if alarm_message == "OK":
                alarm_message = f"ALARME: Humidité ({humidity:.2f}%) > Seuil ({alarm_thresholds['humidity']:.2f}%)"
            else:
                alarm_message += f" et Humidité ({humidity:.2f}%) > Seuil ({alarm_thresholds['humidity']:.2f}%)"
        self.broadcast_message({'type': 'alarm_status', 'triggered': alarm_triggered, 'message': alarm_message})
    def broadcast_message(self, message):
        for client in clients:
            client.write_message(json.dumps(message))

class MainHandler(tornado.web.RequestHandler):
    def get(self):
        self.render("index.html")

def make_app():
    return tornado.web.Application([
        (r"/", MainHandler),
        (r"/websocket", WebSocketHandler),
        (r"/(.*)", tornado.web.StaticFileHandler, {"path": "."}) # Sert les fichiers statiques depuis le dossier courant
    ])

if __name__ == "__main__":
    app = make_app()
    port = 8888
    app.listen(port)
    print(f"Tornado server started on http://localhost:{port}")
    print(f"WebSocket endpoint: ws://localhost:{port}/websocket")
    tornado.ioloop.IOLoop.current().start()
