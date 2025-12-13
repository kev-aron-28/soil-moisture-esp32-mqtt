from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
import json
import paho.mqtt.client as mqtt
from influxdb import InfluxDBClient
from datetime import datetime
import threading

# -----------------------------
# Flask y SocketIO
# -----------------------------
app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")
devices = {}

# -----------------------------
# InfluxDB
# -----------------------------
influx = InfluxDBClient(host='localhost', port=8086)
db_name = 'riego'
influx.switch_database(db_name)

# -----------------------------
# MQTT
# -----------------------------
MQTT_BROKER = "18.224.40.233"
MQTT_PORT = 1883
MQTT_TOPIC_HUMEDAD = "riego/humedad"
MQTT_TOPIC_STATUS = "planta/+/status"

def on_connect(client, userdata, flags, rc):
    print("Conectado a MQTT:", rc)
    client.subscribe(MQTT_TOPIC_HUMEDAD)
    client.subscribe(MQTT_TOPIC_STATUS)

def on_message(client, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode()

    # Estado online de devices
    if topic.startswith("planta/") and topic.endswith("/status"):
        device_id = topic.split("/")[1]
        if device_id not in devices:
            devices[device_id] = {"plant": device_id, "humidity": 0}
        socketio.emit("update_device", devices[device_id])
        return

    # Datos de humedad
    if topic == "riego/humedad":
        try:
            data = json.loads(payload)
            device_id = data["device"]
            plant = data["plant"]
            humedad = data["humidity"]

            devices[device_id] = {"plant": device_id, "humidity": humedad}
            socketio.emit("update_device", devices[device_id])

            # Guardar en InfluxDB
            json_body = [
                {
                    "measurement": "humedad_suelo",
                    "tags": {
                        "device": device_id,
                        "plant": plant
                    },
                    "time": datetime.utcnow().isoformat(),
                    "fields": {
                        "humidity": humedad
                    }
                }
            ]
            influx.write_points(json_body)

        except Exception as e:
            print("Error decodificando JSON:", payload, e)

mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)

# -----------------------------
# Flask routes
# -----------------------------
@app.route("/")
def index():
    return render_template("index.html", devices=devices)

@app.route("/historico/<device_id>")
def historico(device_id):
    query = f'SELECT "humidity" FROM "humedad_suelo" WHERE "device"=\'{device_id}\' ORDER BY time DESC LIMIT 100'
    result = influx.query(query)
    points = list(result.get_points())
    return jsonify(points)

@app.route("/historico/<device_id>/view")
def historico_view(device_id):
    return render_template("historico.html", device_id=device_id)

# -----------------------------
# Hilo para MQTT
# -----------------------------
def mqtt_loop():
    mqtt_client.loop_forever()

threading.Thread(target=mqtt_loop).start()

# -----------------------------
# Main
# -----------------------------
if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)