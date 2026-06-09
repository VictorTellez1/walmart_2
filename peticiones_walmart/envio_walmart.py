import requests
import xml.etree.ElementTree as ET

class EnvioWalmart:
    def __init__(self, token_manager):
        self.token_manager = token_manager
        self.url = token_manager.url

    def _enviar(self, evento, token):
        """Envía un solo evento con el token indicado."""
        headers = {
            "Content-Type": "text/xml; charset=utf-8",
            "SOAPAction": "http://tempuri.org/IRCService/GPSAssetTracking"
        }

        soap_body = f"""
        <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
                          xmlns:tem="http://tempuri.org/"
                          xmlns:iron="http://schemas.datacontract.org/2004/07/IronTracking">
            <soapenv:Header/>
            <soapenv:Body>
                <tem:GPSAssetTracking>
                    <tem:token>{token}</tem:token>
                    <tem:events>
                        <iron:Event>
                            <iron:altitude>0</iron:altitude>
                            <iron:asset>{evento['plate']}</iron:asset>
                            <iron:battery>0</iron:battery>
                            <iron:code>{evento['Event_Code']}</iron:code>
                            <iron:course>0</iron:course>
                            <iron:customer>
                                <iron:id>{evento['Identificador']}</iron:id>
                                <iron:name>{evento['Nombre']}</iron:name>
                            </iron:customer>
                            <iron:date>{evento['Date']}</iron:date>
                            <iron:direction>0</iron:direction>
                            <iron:humidity>0</iron:humidity>
                            <iron:ignition>{str(evento.get('accStatus', False)).lower()}</iron:ignition>
                            <iron:latitude>{evento['latitude']}</iron:latitude>
                            <iron:longitude>{evento['longitude']}</iron:longitude>
                            <iron:odometer>0</iron:odometer>
                            <iron:serialNumber>{evento['IMEI']}</iron:serialNumber>
                            <iron:shipment>{evento['Shipment']}</iron:shipment>
                            <iron:speed>{evento['speed']}</iron:speed>
                            <iron:temperature>0</iron:temperature>
                            <iron:vehicleType>tracto</iron:vehicleType>
                            <iron:vehicleBrand>ford</iron:vehicleBrand>
                            <iron:vehicleModel>f150</iron:vehicleModel>
                        </iron:Event>
                    </tem:events>
                </tem:GPSAssetTracking>
            </soapenv:Body>
        </soapenv:Envelope>
        """

        print("\n--- XML QUE SE ESTA ENVIANDO ---")
        print(soap_body)
        print("--- FIN XML ---\n")

        response = requests.post(self.url, data=soap_body.encode("utf-8"), headers=headers, timeout=10)
        response.raise_for_status()
        return response.text

    def enviar_evento(self, evento):
        """Envía el evento y si el token expiro lo renueva y reintenta una sola vez."""
        token = self.token_manager.obtener_token()

        try:
            respuesta = self._enviar(evento, token)

            if "token" in respuesta.lower() and ("invalid" in respuesta.lower() or "expired" in respuesta.lower()):
                print("Token vencido o invalido. Solicitando nuevo token...")
                token = self.token_manager._solicitar_token()
                respuesta = self._enviar(evento, token)

            try:
                tree = ET.fromstring(respuesta)
                ns = {"a": "http://schemas.datacontract.org/2004/07/IronTracking"}
                id_job_elem = tree.find(".//a:idJob", ns)
                if id_job_elem is not None:
                    id_job = int(id_job_elem.text)
                    if id_job > 0:
                        print(f"Envio exitoso. ID de trabajo: {id_job}")
                    else:
                        print(f"Envio fallido. ID de trabajo: {id_job}")
                else:
                    print("No se encontro idJob en la respuesta.")
            except Exception as parse_err:
                print(f"Error al analizar respuesta XML: {parse_err}")

            return respuesta

        except requests.exceptions.RequestException as e:
            print(f"Error al enviar evento: {e}")
            return None