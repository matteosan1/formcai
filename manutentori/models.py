from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "si", "sì", "x", "yes", "vero"}
    if isinstance(value, (int, float)):
        return bool(value)
    return False

class Manutentore(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    cognome: str = Field(default="")
    nome: str = Field(default="")
    cf: str = Field(default="")
    gilet: str = Field(default="")
    piattaforma: bool = False
    attivo: bool = True
    telefono: str = Field(default="")
    email: str = Field(default="")
    sentieri: list[str] = Field(default_factory=list)
    note: str = Field(default="")

    @field_validator("cf", mode="before")
    @classmethod
    def parse_optional_int(cls, v: Any) -> Optional[str]:
        if v is None or v == "":
            return None
        try:
            return str(v)
        except (ValueError, TypeError):
            return None

    @field_validator("cognome", "nome", "cf", "gilet", "telefono", "email", "note", mode="before",)
    @classmethod
    def none_to_empty_str(cls, v: Any) -> str:
        if v is None:
            return ""
        return str(v).strip()

    @field_validator("gilet", mode="after")
    @classmethod
    def uppercase_str(cls, v: str) -> str:
        return v.upper()

    @field_validator("piattaforma", "attivo", mode="before")
    @classmethod
    def parse_bool_fields(cls, v: Any) -> bool:
        return _to_bool(v)

    @field_validator("sentieri", mode="before")
    @classmethod
    def parse_sentieri(cls, v: Any) -> list[str]:
        if v is None or v == "":
            return []
        if isinstance(v, list):
            return [str(item).strip() for item in v if str(item).strip()]
        if isinstance(v, (int, float)):
            s = str(int(v)) if float(v).is_integer() else str(v)
            return [s.strip()] if s.strip() else []
        if isinstance(v, str):
            parts = [p.strip() for p in v.replace(";", ",").replace("|", ",").split(",")]
            return [p for p in parts if p]
        return []

    def to_sheet_payload(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"cognome": self.cognome, "nome": self.nome, "cf": self.cf, "gilet": self.gilet,
                                   "piattaforma": self.piattaforma, "attivo": self.attivo, "telefono": self.telefono,
                                   "email": self.email, "sentieri": ", ".join(self.sentieri), "note": self.note,}
        if self.cf is not None:
            payload["cf"] = self.cf
        return payload
    