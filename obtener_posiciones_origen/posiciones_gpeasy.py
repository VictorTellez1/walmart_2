import json
import requests
import time
from datetime import datetime, timezone
from conexion_origen.Conexion_iopgps import ConexionAPI


class Posiciones:
    def __init__(self, imeis):
        self.conexion = ConexionAPI()
        self.conexion.conexion()
        self.accessToken = self.conexion.response.json()['accessToken']
        self.imeis = imeis
        self.urls = []
        self.datos_a_enviar = []

    def generar_urls(self):
        for imei in self.imeis:
            url = f'{self.conexion.url}/device/status?accessToken={self.accessToken}&imei={imei}'
            self.urls.append(url)

    def verificar_sos(self, imei):
        """Consulta /device/alarm en los ultimos 10 minutos y retorna 911 si hay SOS, 0 si no."""
        ahora = int(time.time())
        hace_10min = ahora - 600

        url = (
            f'{self.conexion.url}/device/alarm'
            f'?imei={imei}'
            f'&startTime={hace_10min}'
            f'&endTime={ahora}'
            f'&accessToken={self.accessToken}'
        )

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('code') == 0:
                for alarma in data.get('data', []):
                    if alarma.get('alarmCode') == 'SOS':
                        print(f"Alerta SOS detectada en IMEI {imei}")
                        return "911"
        except Exception as e:
            print(f"Error consultando alarmas para {imei}: {e}")

        return "0"

    def obtener_y_formatear(self):
        self.generar_urls()
        print(f"Consultando {len(self.urls)} dispositivo(s)...")

        for url in self.urls:
            try:
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                data_json = response.json()

                if not data_json.get('data'):
                    print(f"No hay datos para la URL: {url}")
                    continue

                data = data_json['data'][0]
                print(data)

                fecha_utc = datetime.fromtimestamp(data['signalTime'], tz=timezone.utc)
                fecha_formateada = fecha_utc.strftime("%Y-%m-%dT%H:%M:%S")

                imei = data.get('imei') or data.get('device', {}).get('imei')

                # Verificar SOS en los ultimos 10 minutos
                event_code = self.verificar_sos(imei)

                diccionario = {
                    "IMEI": imei,
                    "Event_Code": event_code,  # "911" si hay SOS, "0" si no
                    "Date": fecha_formateada,
                    "latitude": float(data['lat']),
                    "longitude": float(data['lng']),
                    "plate": data.get('licenseNumber', "04BA48"),
                    "speed": int(data.get('speed', 0)),
                    "Identificador": "10746",
                    "Nombre": "66319",
                    "Shipment": 0,
                    "accStatus": data.get('accStatus', False),
                }

                self.datos_a_enviar.append(diccionario)
                print(json.dumps({k: v for k, v in diccionario.items() if k != 'accStatus'}, indent=4))

            except requests.exceptions.RequestException as e:
                print(f"Error al obtener datos desde {url}: {e}")
            except Exception as e:
                print(f"Error al procesar datos desde {url}: {e}")

        print(f"\nTotal de posiciones procesadas: {len(self.datos_a_enviar)}")
        return self.datos_a_enviar