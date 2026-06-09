import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone


class TokenWalmart:
    def __init__(self, user, password, url):
        self.user = user
        self.password = password
        self.url = url
        self.token = None
        self.expiration = None

    def _solicitar_token(self):
        """Envía la solicitud SOAP para obtener un nuevo token."""
        soap_body = f"""
        <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
                          xmlns:tem="http://tempuri.org/">
            <soapenv:Header/>
            <soapenv:Body>
                <tem:GetUserToken>
                    <tem:userId>{self.user}</tem:userId>
                    <tem:password>{self.password}</tem:password>
                </tem:GetUserToken>
            </soapenv:Body>
        </soapenv:Envelope>
        """

        headers = {
            "Content-Type": "text/xml; charset=utf-8",
            "SOAPAction": "http://tempuri.org/IRCService/GetUserToken"
        }

        try:
            response = requests.post(self.url, data=soap_body.encode("utf-8"), headers=headers, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Error al conectar con Walmart: {e}")

        # Analiza el XML recibido para extraer el token
        try:
            tree = ET.fromstring(response.text)
            ns = {"a": "http://schemas.datacontract.org/2004/07/IronTracking"}
            token = tree.find(".//a:token", ns).text
        except Exception as e:
            raise ValueError(f"No se pudo extraer el token del XML: {e}")

        # Guarda token y fecha de expiración (24 h)
        self.token = token
        self.expiration = datetime.utcnow() + timedelta(hours=24)
        hora_local= (datetime.utcnow()+timedelta(hours=24)).replace(tzinfo=timezone.utc).astimezone()
        print(f"Token nuevo obtenido correctamente. Expira: {self.expiration.isoformat()} UTC")
        print(f"Expira localmente: {hora_local.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        return self.token

    def obtener_token(self):
        """Devuelve el token actual si sigue vigente, o solicita uno nuevo."""
        if self.token is None or datetime.utcnow() >= self.expiration:
            return self._solicitar_token()
        return self.token


#