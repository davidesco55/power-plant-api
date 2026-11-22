
from pydantic import BaseModel, Field, ConfigDict

class FuelSchema(BaseModel):
    """Fuel prices and wind strength"""

    model_config = ConfigDict(populate_by_name=True)

    gas: float = Field(alias="gas(euro/MWh)")
    kerosine: float = Field(alias="kerosine(euro/MWh)")
    co2: float = Field(alias="co2(euro/ton)")
    wind: float = Field(alias="wind(%)")


class PowerPlantSchema(BaseModel):
    """Power plant information"""

    model_config = ConfigDict(populate_by_name=True)

    name: str
    plant_type: str = Field(alias="type")
    efficiency: float
    pmin: float
    pmax: float
    merit: float = None
    providedLoad: float = 0
    cost: float = 0
    elegible: bool = True

class PowerContextRequest(BaseModel):
    """Main API payload"""

    load: float
    fuels: FuelSchema
    powerplants: list[PowerPlantSchema]


class PowerPlantOutputSchema(BaseModel):
    """Powerplants output list (name and produced power)"""

    name: str
    p: float


class ProductionPlanResponseDetailed(BaseModel):
    """Response to /powerplants api call giving the production plan"""

    load: float
    providedLoad: float
    totalCost: float
    powerplants: list[PowerPlantSchema]
