import requests

class ConexionAPI:
    def __init__(self):
        self.url = "https://open.iopgps.com/api"
        self.data = {
            "appid": "GPeaSy",
            "time": "1689918057",
            "signature": "da28314146541b51f46e83d9f18bbd2a"
        }
        self.response = None

    def conexion(self):
        try:
            self.response = requests.post(f'{self.url}/auth', json=self.data, timeout=10)
            self.response.raise_for_status()  # ✅ detecta códigos HTTP de error
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Error autenticando con iopgps: {e}")