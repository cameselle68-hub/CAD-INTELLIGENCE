from typing import Annotated, Literal, Union
from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CreateLayer(StrictModel):
    type: Literal["create_layer"]
    name: str = Field(min_length=1, max_length=255)
    color: int = Field(default=7, ge=1, le=255)
    linetype: str = "CONTINUOUS"


class CreatePolyline(StrictModel):
    type: Literal["create_polyline"]
    layer: str = Field(min_length=1)
    points: list[tuple[float, float]] = Field(min_length=2)
    closed: bool = False

    @model_validator(mode="after")
    def check_closed_polygon(self):
        if self.closed and len(self.points) < 3:
            raise ValueError("Una polilínea cerrada necesita al menos 3 puntos")
        return self


class CreateCircle(StrictModel):
    type: Literal["create_circle"]
    layer: str = Field(min_length=1)
    center: tuple[float, float]
    radius: float = Field(gt=0)


Operation = Annotated[
    Union[CreateLayer, CreatePolyline, CreateCircle],
    Field(discriminator="type")
]


class CADProject(StrictModel):
    schema_version: Literal["0.1"] = "0.1"
    project_name: str = Field(min_length=1)
    units: Literal["mm", "cm", "m", "in", "ft"] = "m"
    operations: list[Operation] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_layer_order(self):
        known_layers = {"0"}
        for operation in self.operations:
            if isinstance(operation, CreateLayer):
                if operation.name in known_layers:
                    raise ValueError(f"La capa '{operation.name}' ya existe")
                known_layers.add(operation.name)
            elif isinstance(operation, (CreatePolyline, CreateCircle)):
                if operation.layer not in known_layers:
                    raise ValueError(
                        f"La capa '{operation.layer}' debe crearse antes de utilizarla"
                    )
        return self
