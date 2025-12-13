# Documentación del Componente 1: Programador de ESP32 (Aplicación de Escritorio)

Este componente es la interfaz gráfica de usuario (GUI) que permite al usuario configurar un nuevo nodo sensor ESP32 y flashear el firmware oficial del sistema con la configuración de red y la identidad de la planta preestablecida. Su objetivo principal es garantizar que cada ESP32 arranque, se conecte al broker MQTT de la Raspberry Pi y comience a publicar datos con la identidad correcta de la planta, automatizando el proceso de provisioning.

---

## 1.  Características Clave

| Característica              | Propósito                                                                 |
|-----------------------------|--------------------------------------------------------------------------|
| Detección COM Automática    | Escanea los puertos COM/USB disponibles, facilitando la selección del ESP32 conectado. |
| Generación Dinámica de Firmware | Crea `config.json` con metadatos y lo empaqueta en la imagen del sistema de archivos (LittleFS). |
| Flasheo de un Clic          | Ejecuta la secuencia completa de comandos `littlefs` y `esptool.py` para flashear el código y los datos de forma fiable. |
| Configuración de Identidad  | Permite introducir el Nombre de la planta y la Ubicación opcional.       |

---

## 2.  Tecnologías Utilizadas

La aplicación está construida en Python para aprovechar su robusto ecosistema de manejo de scripts y hardware:

- **Lenguaje:** Python 3.x  
- **GUI:** `tkinter` (para la interfaz de escritorio)  
- **Empaquetado de Datos:** Librería `littlefs` (para crear `fs_image.bin`)  
- **Flasheo:** Librería `esptool` (para la comunicación de bajo nivel con el ESP32)  

---

## 3.  Flujo de Trabajo y Operación del Flasheo

El proceso de flasheo y provisioning se ejecuta secuencialmente mediante la GUI (`gui_flasher.py`) con un solo clic.

### A. Generación de `config.json`

La GUI recopila los datos ingresados por el usuario y los guarda como `config.json` en la carpeta temporal `.\data`.

### B. Generación de Imagen LittleFS (`fs_image.bin`)

El script utiliza la librería `littlefs` para comprimir la carpeta `data` en el binario `fs_image.bin`.

**Comando:**
```bash
python -m littlefs create --fs-size 983040 --block-size 4096 data .\firmware\fs_image.bin
```

### C. Flasheo completo
El comando clave que garantiza el éxito del proceso (replicando el comportamiento exacto del Arduino IDE) flashea:
| Archivo                     | Offset (Hex) | Propósito              |
| --------------------------- | ------------ | ---------------------- |
| `bootloader.bin`            | 0x1000       | Arranque inicial       |
| `partitions.bin`            | 0x8000       | Mapa de memoria        |
| `boot_app0.bin`             | 0xe000       | Config. de arranque    |
| `WiFiClientConnect.ino.bin` | 0x10000      | Aplicación principal   |
| `fs_image.bin`              | 0x210000     | Datos de Configuración |

E comando que se ejectua es esto

```bash
python -m esptool --chip esp32 --port COM5 --baud 921600 --before default-reset --after hard-reset write_flash -z --flash-mode dio --flash-freq 80m --flash-size 4MB \
0x1000 .\firmware\WiFiClientConnect.ino.bootloader.bin \
0x8000 .\firmware\WiFiClientConnect.ino.partitions.bin \
0xe000 .\firmware\boot_app0.bin \
0x10000 .\firmware\WiFiClientConnect.ino.bin \
0x210000 .\firmware\fs_image.bin
```

![Imagen de progamrador](./images/image.png)