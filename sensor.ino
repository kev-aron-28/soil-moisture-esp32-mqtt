#include <WiFi.h>
#include <PubSubClient.h>

const char *ssid = "";
const char *password = "";

const char* mqtt_server = "192.168.100.24";

WiFiClient espClient;
PubSubClient client(espClient);

#define SENSOR_PIN 34 

int dryValue = 636;
int wetValue = 265;

void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Conectando a ");
  Serial.println(ssid);

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("");
  Serial.println("WiFi conectado");
  Serial.print("IP ESP32: ");
  Serial.println(WiFi.localIP());
}

void reconnect() {
  while (!client.connected()) {
    Serial.print("Intentando conexión MQTT...");
    if (client.connect("ESP32Client")) {
      Serial.println("conectado");
    } else {
      Serial.print("falló, rc=");
      Serial.print(client.state());
      Serial.println(" reintentando en 5 segundos");
      delay(5000);
    }
  }
}


int leerHumedad() {
  int lectura = analogRead(SENSOR_PIN);

  lectura = constrain(lectura, wetValue, dryValue);

  int humedad = map(lectura, dryValue, wetValue, 0, 100);

  return humedad;
}

void setup() {
  Serial.begin(115200);
  setup_wifi();
  client.setServer(mqtt_server, 1883);

  delay(1000);
}

void loop() {
  if (!client.connected()) {
    reconnect();
  }
  client.loop();

  int humedad = leerHumedad();

  char payload[50];
  sprintf(payload, "%d", humedad);

  client.publish("riego/humedad", payload);

  Serial.print("Humedad (%): ");
  Serial.println(humedad);

  delay(2000);
}
