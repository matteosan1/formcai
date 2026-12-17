import requests, urllib3

from typing import Any

from models import Manutentore

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class ManutentoriAPI:
    def __init__(self, base_url: str, timeout: int = 15, verify: bool= False):
        self.base_url = base_url.strip()
        self.timeout = timeout
        self.verify = verify

    def list_all(self) -> list[Manutentore]:
        resp = requests.get(self.base_url, timeout=self.timeout, verify=self.verify)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "Errore sconosciuto in lettura"))
        raw_items: list[dict[str, Any]] = payload.get("data", [])
        return [Manutentore.model_validate(item) for item in raw_items]

    def create(self, record: Manutentore) -> dict[str, Any]:
        body = {"action": "create", "data": record.to_sheet_payload()}
        resp = requests.post(self.base_url, json=body, timeout=self.timeout, verify=self.verify)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "Errore in inserimento"))
        return payload

    def update(self, record_cf: str, record: Manutentore) -> dict[str, Any]:
        body = {"action": "update", "cf": record_cf, "data": record.to_sheet_payload(),}
        resp = requests.post(self.base_url, json=body, timeout=self.timeout, verify=self.verify)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "Errore in aggiornamento"))
        return payload

    def delete(self, record_cf: str) -> dict[str, Any]:
        body = {"action": "delete", "cf": record_cf}
        resp = requests.post(self.base_url, json=body, timeout=self.timeout, verify=self.verify)
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error", "Errore in cancellazione"))
        return payload
