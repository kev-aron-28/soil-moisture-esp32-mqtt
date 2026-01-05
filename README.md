# Sistema de Monitoreo de Humedad de Plantas con ESP32

---

## 1. Elección del Problema

El monitoreo de plantas es un desafío frecuente tanto en hogares como en invernaderos pequeños. Muchas personas no saben con certeza cuándo deben regar una planta, ya sea por falta de tiempo, experiencia o por la variabilidad de las condiciones ambientales. Esto provoca dos problemas comunes: **exceso de riego**, que puede pudrir las raíces, y **falta de riego**, que frena el crecimiento o incluso provoca la muerte de la planta.

El problema se agrava debido a la ausencia de una **medición objetiva**. La mayoría de las personas riega “a ojo”, sin considerar que pequeñas variaciones ambientales pueden alterar significativamente las necesidades de agua de una planta. En México, diversos estudios muestran que el manejo inadecuado del agua afecta tanto a cultivos agrícolas como a la jardinería urbana, generando pérdidas económicas y deterioro de la vegetación [1][2].

A nivel internacional, se estima que para el año 2030 aproximadamente el **47 % de la población mundial** vivirá en zonas con **estrés hídrico**, lo que vuelve indispensable un uso más eficiente y controlado del agua [3]. En este contexto, contar con herramientas de monitoreo confiables resulta clave no solo para la agricultura, sino también para el cuidado responsable de plantas en entornos urbanos y domésticos.

Además del impacto ambiental, la falta de monitoreo afecta a aficionados, jardineros urbanos y pequeños productores que requieren información clara y confiable para mantener plantas saludables y evitar pérdidas innecesarias.

---

## 2. Aplicaciones Relacionadas con el Riego Inteligente

### 2.1 Agricultura de Precisión (Enfoque de Monitoreo)

En sistemas agrícolas modernos se utilizan sensores de humedad, temperatura y otras variables para conocer el estado del suelo en tiempo real. Esta información permite tomar decisiones informadas y programar riegos más eficientes. Aunque algunos sistemas incluyen automatización, muchos se enfocan únicamente en el **monitoreo y análisis**, permitiendo que el usuario decida cuándo y cómo regar [6].

### 2.2 Jardinería Urbana Inteligente

En ciudades y hogares se han comenzado a implementar sensores IoT que envían información del suelo hacia aplicaciones móviles o plataformas web. Esto permite revisar el estado de parques, jardines o macetas sin necesidad de inspecciones constantes, reduciendo significativamente la pérdida de vegetación causada por descuido [7].

### 2.3 Soluciones Domésticas de Bajo Costo

Actualmente existen soluciones basadas en ESP32, Arduino y sensores básicos que permiten mostrar al usuario la humedad de sus plantas. Estas soluciones suelen ofrecer monitoreo en tiempo real mediante Wi-Fi y paneles sencillos, siendo accesibles, escalables y fáciles de instalar [8].

---

## 3. Funcionamiento General de las Aplicaciones IoT de Monitoreo

De forma general, las aplicaciones IoT de monitoreo de plantas siguen la siguiente estructura:

1. **Sensado**  
   Sensores de humedad, temperatura y, en algunos casos, luz, registran el estado de cada planta.

2. **Transmisión de datos**  
   Cada ESP32 envía sus lecturas mediante el protocolo MQTT hacia un servidor local, en este proyecto una Raspberry Pi.

3. **Procesamiento**  
   La Raspberry Pi recibe, almacena y procesa los datos en un backend que registra plantas, sensores y lecturas asociadas.

4. **Visualización**  
   Un panel web permite al usuario visualizar todas sus plantas, asignarles nombre y ubicación, identificar el sensor asociado y consultar el nivel de humedad en tiempo real.

---

## 4. Propuesta de Solución IoT

Se propone un **sistema de monitoreo inteligente de plantas basado en IoT**, donde múltiples nodos sensores ESP32 envían información de humedad del suelo hacia una **Raspberry Pi 5**, la cual actúa como servidor central.

El sistema está diseñado con un enfoque de **monitoreo y prevención**, no de riego automático. Su objetivo principal es informar al usuario para que este tome decisiones conscientes sobre el riego, evitando errores por automatización incorrecta.

Una característica clave del sistema es que está pensado para ser **escalable y automatizado**, facilitando el registro de nuevos sensores sin configuraciones manuales complejas.

---

## 5. Programador de ESP32 (Aplicación de Escritorio)

Uno de los componentes más importantes del proyecto es el **programador de ESP32**, una aplicación de escritorio desarrollada en Python con Tkinter. Esta herramienta funciona de manera similar a un IDE, pero está diseñada exclusivamente para preparar y configurar los ESP32 del sistema.

### Funciones Principales

- Detectar automáticamente puertos COM/USB con ESP32 conectados.
- Permitir al usuario introducir:
  - Nombre de la planta.
  - Ubicación opcional.
- Generar dinámicamente un archivo de configuración (`config.json`).
- Crear la imagen de sistema de archivos (`fs_image.bin`) usando LittleFS.
- Flashear el firmware oficial del sistema al ESP32 con un solo clic.
- Verificar parámetros básicos de calibración del sensor si aplica.

### Resultado del Proceso

Cuando un ESP32 arranca por primera vez, ya cuenta con:

- Un **ID único**.
- El **nombre de la planta**.
- El **topic MQTT** al que debe publicar.
- La **red Wi-Fi preconfigurada** (pública o privada).
- Parámetros de calibración del sensor.

Esto permite que el sistema registre automáticamente nuevos sensores sin intervención manual en el backend o frontend.

---

## 6. Nodos ESP32 (Sensores IoT)

Cada nodo ESP32 cuenta con:

- Un sensor capacitivo de humedad del suelo.
- Firmware personalizado generado por el programador.
- Conectividad Wi-Fi.
- Comunicación mediante MQTT.

El ESP32 publica periódicamente la siguiente información:

- ID del sensor.
- Nombre de la planta.
- Lectura de humedad.
- Fecha y hora.
- Estado del dispositivo (online/offline).

---

## 7. Raspberry Pi 5 (Servidor Central)

La Raspberry Pi actúa como el núcleo del sistema y contiene los siguientes componentes:

### 7.1 Broker MQTT (Mosquitto)

- Recibe todos los mensajes enviados por los nodos ESP32.
- Centraliza la comunicación IoT del sistema.

### 7.2 Backend Automático

El backend se encarga de:

- Detectar cuando llega información de un ESP32 no registrado.
- Crear automáticamente una nueva planta en la base de datos.
- Registrar el sensor asociado.
- Guardar todas las lecturas históricas.
- Mantener el estado online/offline de cada sensor.
- Proveer una API REST consumida por el frontend.

### 7.3 Base de Datos

La base de datos almacena:

- Plantas registradas automáticamente.
- Sensores asociados.
- Lecturas históricas de humedad.
- Metadatos como fechas, nombres y ubicaciones.

---

## 8. Frontend Web

El frontend tiene como propósito exclusivo la **visualización de la información** del sistema.

### Funcionalidades

- Mostrar automáticamente nuevas plantas detectadas por el backend.
- Visualizar la humedad en tiempo real.
- Consultar el historial de lecturas mediante gráficas.
- Mostrar el estado del sensor (online/offline).
- Ver información adicional como nombre, ubicación y fecha de registro.

---

## 9. Enfoque del Proyecto (Sin Riego Automático)

Este proyecto **no implementa riego automático**.  

El enfoque principal es:

- Monitoreo constante.
- Prevención de daños en las plantas.
- Uso eficiente del agua.
- Apoyo a la toma de decisiones humanas.

El usuario decide cuándo regar basándose en datos reales y confiables.

---

## 10. Importancia del Proyecto

La parte más importante del sistema es la **integración entre monitoreo, configuración dinámica y automatización del registro de sensores**, lo que permite:

- Escalabilidad.
- Fácil mantenimiento.
- Reducción de errores humanos.
- Uso responsable del agua.

---

## 11. Tecnologías Utilizadas

- ESP32
- Arduino Framework
- Python
- Tkinter
- MQTT (Mosquitto)
- LittleFS
- JSON
- Raspberry Pi 5
- Frontend Web
- Backend REST

---

## 12. Referencias

[1] El Economista, *Poca agua para agricultores y alto desperdicio: reto en la tecnificación de riego en México*, 2025.  
[2] El Universal, *Arranca programa de tecnificación de riego*, 2024.  
[3] iAgua, *El 47% de la población mundial vivirá en zonas de alto estrés hídrico en 2030*, 2014.  
[4] Revista Tecnología y Ciencias del Agua, *Efectos del riego ineficiente en suelos agrícolas*, 2024.  
[5] Cadena SER, *Un sistema de riego inteligente permite ahorrar un 30% de agua*, 2025.  
[6] CTS Café, *IoT aplicado a la agricultura de precisión*, 2023.  
[7] Cadena SER, *Riego inteligente en jardinería urbana*, 2025.  
[8] ResearchGate, *IoT based Smart Irrigation Systems: A Review*, 2022.
