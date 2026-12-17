from datetime import datetime
from typing import Annotated, Any, Literal
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

MISSING_TOKENS = {"", "unknown", "n/a", "na", "null", "none"}


def missing_to_none(v: Any) -> Any:
    if isinstance(v, str) and v.strip().lower() in MISSING_TOKENS:
        return None
    return v


def missing_to_zero_float(v: Any) -> Any:
    if v is None:
        return 0.0
    if isinstance(v, str) and v.strip().lower() in MISSING_TOKENS:
        return 0.0
    return v


def int_or_str_to_opt_str(v: Any) -> Any:
    if v is None:
        return None
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        stripped = v.strip()
        if stripped.lower() in MISSING_TOKENS:
            return None
        return stripped
    return v


OptStr = Annotated[str | None, BeforeValidator(missing_to_none)]
OptIstatStr = Annotated[str | None, BeforeValidator(int_or_str_to_opt_str)]
OptDatetime = Annotated[datetime | None, BeforeValidator(missing_to_none)]
OptFloat = Annotated[float | None, BeforeValidator(missing_to_none)]
ZeroFloat = Annotated[float, BeforeValidator(missing_to_zero_float)]

I18nOrStr = Annotated[dict[str, str] | str | None, BeforeValidator(missing_to_none)]
DurationVal = Annotated[int | float | str | None, BeforeValidator(missing_to_none)]

Coord2D = tuple[float, float]
Coord3D = tuple[float, float, float]
GeoPoint = Coord2D | Coord3D


class LocalizedName(BaseModel):
    model_config = ConfigDict(extra="allow")

    it: str = ""
    en: str = ""
    es: str = ""
    de: str = ""
    fr: str = ""
    pt: str = ""


class TrackProperties(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: int
    created_at: OptDatetime = None
    updated_at: OptDatetime = None
    osm2cai_status: int | None = None
    validation_date: OptDatetime = None
    relation_id: int | None = None
    ref: OptStr = None
    ref_REI: OptStr = None
    gpx_url: OptStr = None
    cai_scale: OptStr = None
    cai_scale_string: I18nOrStr = None
    cai_scale_description: I18nOrStr = None
    survey_date: OptDatetime = None
    from_: OptStr = Field(default=None, alias="from")
    city_from: OptStr = None
    city_from_istat: OptIstatStr = None
    region_from: OptStr = None
    region_from_istat: OptIstatStr = None
    to: OptStr = None
    city_to: OptStr = None
    city_to_istat: OptIstatStr = None
    region_to: OptStr = None
    region_to_istat: OptIstatStr = None
    name: LocalizedName = Field(default_factory=LocalizedName)
    roundtrip: OptStr = None
    abstract: I18nOrStr = None
    distance: OptFloat = None
    ascent: OptFloat = None
    descent: OptFloat = None
    duration_forward: DurationVal = None
    duration_backward: DurationVal = None
    ele_from: ZeroFloat = 0.0
    ele_to: ZeroFloat = 0.0
    ele_max: ZeroFloat = 0.0
    ele_min: ZeroFloat = 0.0
    issues_status: OptStr = None
    issues_last_update: OptDatetime = None
    issues_description: OptStr = None
    
class LineStringGeometry(BaseModel):
    type: Literal["LineString"]
    coordinates: list[GeoPoint] = Field(default_factory=list)

class MultiLineStringGeometry(BaseModel):
    type: Literal["MultiLineString"]
    coordinates: list[list[GeoPoint]] = Field(default_factory=list)

TrackGeometry = LineStringGeometry | MultiLineStringGeometry

class TrackFeature(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: Literal["Feature"]
    properties: TrackProperties
    geometry: TrackGeometry

TracksDataset = dict[str, TrackFeature]