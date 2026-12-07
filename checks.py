import os 
from dotenv import load_dotenv

load_dotenv()

SUNRISE_LAMP_URL = os.getenv("SUNRISE_LAMP_URL", "http://127.0.0.1:5000/status")
KAVITA_URL = os.getenv("KAVITA_URL", "http://127.0.0.1:5001")
KAVITA_API_KEY = os.getenv("KAVITA_API_KEY", "")

import subprocess
import shutil
import psutil
import requests
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).parent / "logs" / "health.log"


def run_command(command):
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        return {
            "ok": result.returncode == 0,
            "output": (result.stdout + result.stderr).strip()
        }
    except Exception as error:
        return {
            "ok": False,
            "output": str(error)
        }

def check_system():
    disk = psutil.disk_usage("/")
    memory = psutil.virtual_memory()
    temperature = None

    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as file:
            temperature = round(int(file.read()) / 1000, 1)
    except Exception:
        pass

    disk_percent = disk.percent
    memory_percent = memory.percent

    status = "Correcto"

    if disk_percent >= 90 or memory_percent >= 90:
        status = "Crítico"
    elif disk_percent >= 80 or memory_percent >= 80:
        status = "Atención"

    return {
        "name": "Raspberry Pi",
        "status": status,
        "details": {
            "Uso del CPU": f"{psutil.cpu_percent(interval=1)}%",
            "Uso de memoria": f"{memory_percent}%",
            "Uso del disco": f"{disk_percent}%",
            "Temperatura": f"{temperature}°C" if temperature else "Desconocida"
        },
        "alerts": []
    }

def check_internet():
    result = run_command("ping -c 2 -W 3 1.1.1.1")

    return {
        "name": "Conexión a Internet",
        "status": "Correcto" if result["ok"] else "Crítico",
        "details": {
            "Ping test": "Ping exitoso" if result["ok"] else "Fallo de conexión"
        },
        "alerts": [] if result["ok"] else [
            "No hay conexión a internet."
        ]
    }

def check_service(service_name):
    result = run_command(f"systemctl is-active {service_name}")
    active = result["output"].strip() == "active"

    return {
        "name": f"Service: {service_name}",
        "status": "Correcto" if active else "Crítico",
        "details": {
            "Service status": result["output"] or "Unknown"
        },
        "alerts": [] if active else [
            f"{service_name} no funciona."
        ]
    }

def check_sunrise_lamp():
    try:
        response = requests.get(SUNRISE_LAMP_URL, timeout=5)
        response.raise_for_status()
        data = response.json()

        brightness = data.get("brightness", 0)
        colour = data.get("current_color", {})
        red = colour.get("r", 0)
        green = colour.get("g", 0)
        blue = colour.get("b", 0)

        if brightness > 0:
            lamp_state = "Encendida"
        else:
            lamp_state = "Apagada"

        colour_hex = "#{:02x}{:02x}{:02x}".format(red, green, blue)

        return {
            "name": "Sunrise Lamp",
            "status": "Correcto",
            "details": {
                "Estado": lamp_state,
                "Amanecer automático": data.get("auto_sunrise", "Desconocido"),
                "Atardecer automático": data.get("auto_sunset", "Desconocido"),
                "Hora actual": data.get("current_time", "Desconocida"),
            },
            "alerts": []
        }

    except Exception as error:
        return {
            "name": "Sunrise Lamp",
            "status": "Crítico",
            "details": {
                "Error": str(error)
            },
            "alerts": [
                "La API de la Sunrise Lamp no responde."
            ]
        }

def check_kavita():
    headers = {
        "x-api-key": KAVITA_API_KEY
    }

    if not KAVITA_API_KEY:
        return {
            "name": "Kavita",
            "status": "Atención",
            "details": {
                "API status": "No hay API configurada."
            },
            "alerts": [
                "Agregue una Auth Key en el archivo .env."
            ]
        }

    try:
        info = requests.get(
            f"{KAVITA_URL}/api/Server/server-info-slim",
            headers=headers,
            timeout=5
        )
        info.raise_for_status()
        info_data = info.json()

        update = requests.get(
            f"{KAVITA_URL}/api/Server/check-update",
            headers=headers,
            timeout=5
        )
        update.raise_for_status()
        update_data = update.json()
       
        alerts = []

        if update_data and update_data.get("isReleaseNewer"):
            alerts.append("Actualización de Kavita disponible.")
       
        update_available = bool(update_data and update_data.get("isReleaseNewer"))

        return {
            "name": "Kavita",
            "status": "Correcto",
            "details": {
                "Versión de Kavita": info_data.get("kavitaVersion", "Unknown"),
                "Actualización disponible": "Sí" if update_available else "No"
            },
            "alerts": alerts
        }

    except Exception as error:
        return {
            "name": "Kavita",
            "status": "Crítico",
            "details": {
                "Error": str(error)
            },
            "alerts": [
                "Kavita no responde o su clave de API es inválida."
            ]
        }
        

def run_all_checks():
    results = [
        check_system(),
        check_internet(),
        check_sunrise_lamp(),
        check_kavita()
    ]

    overall = "Correcto"

    if any(item["status"] == "Crítico" for item in results):
        overall = "Crítico"
    elif any(item["status"] == "Atención" for item in results):
        overall = "Atención"

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "overall_status": overall,
        "checks": results
    }

def save_log(report):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(f"\n=== {report['timestamp']} ===\n")
        file.write(f"Overall status: {report['overall_status']}\n")

        for item in report["checks"]:
            file.write(f"{item['name']}: {item['status']}\n")

            for alert in item["alerts"]:
                file.write(f"ALERT: {alert}\n")
