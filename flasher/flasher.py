import tkinter as tk
from tkinter import messagebox
import json
import subprocess
import os

PARTITION_SIZE = 983040  # 960 KB
BLOCK_SIZE = 4096
FLASH_OFFSET = "0x210000"
BAUD_RATE = 921600

BINARIOS_ESTATICOS = [
    f"0x1000 .\\firmware\\WiFiClientConnect.ino.bootloader.bin",
    f"0x8000 .\\firmware\\WiFiClientConnect.ino.partitions.bin",
    f"0xe000 .\\firmware\\boot_app0.bin",
    f"0x10000 .\\firmware\\WiFiClientConnect.ino.bin",
]

def generate_config_file(data):
    config_path = os.path.join("data", "config.json")
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    
    try:
        with open(config_path, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        messagebox.showerror("Error de Archivo", f"No se pudo escribir config.json: {e}")
        return False

def generate_littlefs_image():
    """Ejecuta el comando littlefs para crear fs_image.bin."""
    littlefs_cmd = [
        "python", 
        "-m", 
        "littlefs", 
        "create", 
        
        "--fs-size", str(PARTITION_SIZE), 
        
        "--block-size", str(BLOCK_SIZE), 
        
        "data", 
        f".\\firmware\\fs_image.bin"
    ]
    
    print(littlefs_cmd)

    result = subprocess.run(littlefs_cmd, capture_output=True, text=True, shell=True)
    
    if result.returncode != 0:
        messagebox.showerror("Error LittleFS", f"Fallo al generar imagen:\n{result.stderr}")
        return False
        
    return True

def flash_esp32(com_port):
    esptool_cmd_list = [
        "python", "-m", "esptool", "--chip", "esp32", 
        "--port", com_port, "--baud", str(BAUD_RATE),
        "--before", "default-reset", "--after", "hard-reset",
        "write_flash", "-z", "--flash-mode", "dio", "--flash-freq", "80m", "--flash-size", "4MB"
    ]
    
    for item in BINARIOS_ESTATICOS:
        esptool_cmd_list.extend(item.split())
        
    esptool_cmd_list.extend([FLASH_OFFSET, ".\\firmware\\fs_image.bin"])
    
    result = subprocess.run(esptool_cmd_list, capture_output=True, text=True, shell=True)
    
    if result.returncode != 0:
        messagebox.showerror("Error de Flasheo", f"Fallo de esptool:\n{result.stderr}\n\nSALIDA:\n{result.stdout}")
        return False
    
    messagebox.showinfo("¡Éxito!", f"Flasheo COMPLETADO en {com_port}.\n\n{result.stdout}")
    return True

# Main function to execute each step 
def start_flashing_process(entries, com_entry):
    try:
        config_data = {
            "deviceId": entries["deviceId"].get(),
            "plantName": entries["plantName"].get(),
            "wifi": {
                "ssid": entries["ssid"].get(),
                "password": entries["password"].get()
            },
            "mqtt": {
                "server": entries["mqttServer"].get()
            },
            "sensor": {
                "dry": int(entries["sensorDry"].get()),
                "wet": int(entries["sensorWet"].get())
            }
        }
        com_port = com_entry.get().upper()
        
        if not all(entries[key].get() for key in entries):
             messagebox.showwarning("Advertencia", "Por favor, complete todos los campos.")
             return

    except ValueError:
        messagebox.showerror("Error de Entrada", "Los valores de 'dry' y 'wet' deben ser números enteros.")
        return

    if not generate_config_file(config_data):
        return

    if not generate_littlefs_image():
        return

    flash_esp32(com_port)

# GUI
def create_gui():
    root = tk.Tk()
    root.title("Flash Tool ESP32 - Configuración WiFi/MQTT")
    root.geometry("450x450")
    
    root.option_add('*Font', 'Arial 10')
    
    entries = {}
    
    tk.Label(root, text="--- Dispositivo ---", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, pady=5)
    
    fields = [
        ("ID del Dispositivo:", "deviceId"),
        ("Nombre de Planta:", "plantName"),
    ]
    
    for i, (label_text, key) in enumerate(fields):
        tk.Label(root, text=label_text).grid(row=i + 1, column=0, sticky='w', padx=10, pady=2)
        entry = tk.Entry(root, width=35)
        entry.grid(row=i + 1, column=1, padx=10, pady=2)
        entries[key] = entry
        
    tk.Label(root, text="--- Red Wi-Fi ---", font=('Arial', 12, 'bold')).grid(row=3, column=0, columnspan=2, pady=5)
    
    fields_wifi = [
        ("SSID:", "ssid"),
        ("Contraseña:", "password"),
    ]
    
    for i, (label_text, key) in enumerate(fields_wifi):
        tk.Label(root, text=label_text).grid(row=i + 4, column=0, sticky='w', padx=10, pady=2)
        entry = tk.Entry(root, width=35, show='*' if 'password' in key else '')
        entry.grid(row=i + 4, column=1, padx=10, pady=2)
        entries[key] = entry

    tk.Label(root, text="--- MQTT / Sensor ---", font=('Arial', 12, 'bold')).grid(row=6, column=0, columnspan=2, pady=5)
    
    fields_mqtt_sensor = [
        ("Servidor MQTT (IP):", "mqttServer"),
        ("Sensor (Seco, int):", "sensorDry"),
        ("Sensor (Húmedo, int):", "sensorWet"),
    ]

    for i, (label_text, key) in enumerate(fields_mqtt_sensor):
        tk.Label(root, text=label_text).grid(row=i + 7, column=0, sticky='w', padx=10, pady=2)
        entry = tk.Entry(root, width=35)
        entry.grid(row=i + 7, column=1, padx=10, pady=2)
        entries[key] = entry
    
    tk.Label(root, text="--- Flasheo ---", font=('Arial', 12, 'bold')).grid(row=10, column=0, columnspan=2, pady=10)
    
    tk.Label(root, text="Puerto COM (ej. COM5):").grid(row=11, column=0, sticky='w', padx=10, pady=2)
    com_entry = tk.Entry(root, width=15)
    com_entry.grid(row=11, column=1, sticky='w', padx=10, pady=2)
    com_entry.insert(0, "COM5")
    
    flash_button = tk.Button(root, text="Generar Config y Flashear", 
                             command=lambda: start_flashing_process(entries, com_entry), 
                             bg='lightblue', padx=10, pady=5)
    flash_button.grid(row=12, column=0, columnspan=2, pady=20)
    
    root.mainloop()

if __name__ == "__main__":
    create_gui()