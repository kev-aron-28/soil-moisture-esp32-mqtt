import paho.mqtt.client as mqtt
from influxdb import InfluxDBClient
from datetime import datetime

influx = InfluxDBClient(host='localhost', port=8086)
influx.switch_database('riego')

def on_message(client, userdata, msg):
    humedad = int(msg.payload.decode())

    print(f"Humedad recibida: {humedad}%")

    json_body = [
        {
            "measurement": "humedad_suelo",
            "tags": {
                "sensor": "maceta_1"
            },
            "time": datetime.utcnow().isoformat(),
            "fields": {
                "valor": humedad
            }
        }
    ]

    influx.write_points(json_body)

client = mqtt.Client()
client.on_message = on_message

client.connect("localhost", 1883, 60)
client.subscribe("riego/humedad")

print("Backend escuchando MQTT...")
client.loop_forever()
