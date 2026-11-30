from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment
from .models import CADProject, CreateLayer, CreatePolyline, CreateCircle

DXF_UNITS = {
    "in": 1,
    "ft": 2,
    "mm": 4,
    "cm": 5,
    "m": 6,
}


def compile_project(project: CADProject, output_path: str | Path) -> dict:
    """Compila un proyecto CAD-IR validado a un archivo DXF."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = ezdxf.new("R2013")
    doc.units = DXF_UNITS[project.units]
    doc.header["$INSUNITS"] = DXF_UNITS[project.units]
    msp = doc.modelspace()

    counts = {"layers": 0, "polylines": 0, "circles": 0}

    for operation in project.operations:
        if isinstance(operation, CreateLayer):
            doc.layers.new(
                name=operation.name,
                dxfattribs={
                    "color": operation.color,
                    "linetype": operation.linetype,
                },
            )
            counts["layers"] += 1

        elif isinstance(operation, CreatePolyline):
            msp.add_lwpolyline(
                operation.points,
                close=operation.closed,
                dxfattribs={"layer": operation.layer},
            )
            counts["polylines"] += 1

        elif isinstance(operation, CreateCircle):
            msp.add_circle(
                operation.center,
                operation.radius,
                dxfattribs={"layer": operation.layer},
            )
            counts["circles"] += 1

    doc.saveas(output_path)
    return {
        "project_name": project.project_name,
        "output_file": str(output_path),
        "units": project.units,
        "created": counts,
    }
