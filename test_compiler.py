import json
from pathlib import Path
import ezdxf
import pytest
from pydantic import ValidationError
from cad_intelligence.models import CADProject
from cad_intelligence.compiler import compile_project
from cad_intelligence.auditor import audit_dxf


def load_demo():
    path = Path(__file__).parents[1] / "examples" / "parcela_demo.json"
    return CADProject.model_validate(json.loads(path.read_text(encoding="utf-8")))


def test_compile_and_audit(tmp_path):
    output = tmp_path / "demo.dxf"
    result = compile_project(load_demo(), output)
    audit = audit_dxf(output)

    assert output.exists()
    assert result["created"]["layers"] == 2
    assert audit["passed"] is True
    assert audit["entity_counts"]["LWPOLYLINE"] == 1
    assert audit["entity_counts"]["CIRCLE"] == 1


def test_reject_entity_on_unknown_layer():
    data = {
        "project_name": "Invalid",
        "units": "m",
        "operations": [
            {
                "type": "create_polyline",
                "layer": "NO_EXISTE",
                "points": [[0, 0], [1, 0]],
                "closed": False
            }
        ]
    }
    with pytest.raises(ValidationError):
        CADProject.model_validate(data)


def test_reject_closed_polyline_with_two_points():
    data = {
        "project_name": "Invalid",
        "units": "m",
        "operations": [
            {"type": "create_layer", "name": "A"},
            {
                "type": "create_polyline",
                "layer": "A",
                "points": [[0, 0], [1, 0]],
                "closed": True
            }
        ]
    }
    with pytest.raises(ValidationError):
        CADProject.model_validate(data)
