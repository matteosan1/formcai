import requests

from typing import Any, Union

class InterventiAPI:
    def __init__(self, base_url: str, timeout: int = 60, verify: Union[bool, str] = False):
        self.base_url = base_url.strip()
        self.timeout = timeout
        self.verify = verify

    def list_all(self) -> list[dict[str, Any]]:
        resp = requests.get(self.base_url, params={"type": "interventi"}, timeout=self.timeout, verify=self.verify,)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "Errore nella lettura degli interventi"))
        return payload.get("data", [])

    def get_by_id(self, intervento_id: int | str) -> dict[str, Any]:
        resp = requests.get(self.base_url, params={"type": "intervento", "id": intervento_id}, timeout=self.timeout, verify=self.verify,)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "Errore nella lettura del dettaglio intervento"))
        return payload["data"]    

    def create(self, data: dict[str, Any]) -> dict[str, Any]:
        body = {"action": "create_intervento", "data": data}
        resp = requests.post(self.base_url, json=body, timeout=self.timeout, verify=self.verify,)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "Errore nel salvataggio dell'intervento"))
        return payload
    