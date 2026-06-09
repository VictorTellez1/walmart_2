import time
from datetime import datetime

from obtener_posiciones_origen.posiciones_gpeasy import Posiciones
from peticiones_walmart.envio_walmart import EnvioWalmart
from peticiones_walmart.token import TokenWalmart


# ============================================================
# CONFIGURACIÓN
# ============================================================
IMEIS = ["867019050394917"]
URL_WM = "http://gps.rcontrol.com.mx/Tracking/wcf/RCService.svc"
USER_WM = "wm_10746_i0pgps"
PASS_WM = "bhRn_150aTTb$9"

INTERVALO_ENCENDIDO = 60 * 5   # 5 minutos
INTERVALO_APAGADO   = 60 * 10  # 10 minutos


# ============================================================
# INICIALIZACIÓN
# ============================================================
walmart = TokenWalmart(USER_WM, PASS_WM, URL_WM)
envio = EnvioWalmart(walmart)

print("Iniciando servicio... 5 min encendido / 10 min apagado")


# ============================================================
# CICLO PRINCIPAL
# ============================================================
intervalo = INTERVALO_ENCENDIDO  # valor inicial por defecto

while True:
    print("\n====================================================")
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Iniciando ciclo...")
    print("====================================================")

    try:
        posiciones = Posiciones(IMEIS)
        datos = posiciones.obtener_y_formatear()

        if not datos:
            print("No se obtuvieron posiciones válidas.")
        else:
            token = walmart.obtener_token()
            print(f"Token Walmart: {token}\n")

            for evento in datos:
                acc = evento.get('accStatus', False)
                intervalo = INTERVALO_ENCENDIDO if acc else INTERVALO_APAGADO
                estado = "ENCENDIDO" if acc else "APAGADO"
                print(f"Ignicion: {estado} - proximo ciclo en {intervalo // 60} min")

                print(f"Enviando placa: {evento['plate']} - Fecha: {evento['Date']}")
                respuesta = envio.enviar_evento(evento)

                if respuesta:
                    print("\n--- XML RESPUESTA ---")
                    print(respuesta)
                    print("--- FIN XML ---\n")
                else:
                    print("Fallo en el envio.\n")

    except Exception as e:
        print(f"Error general en el ciclo: {e}")

    print(f"Esperando {intervalo // 60} minutos...\n")
    time.sleep(intervalo)