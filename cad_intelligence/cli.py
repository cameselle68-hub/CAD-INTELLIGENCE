import argparse
import json
from pathlib import Path
from pydantic import ValidationError
from .models import CADProject
from .compiler import compile_project
from .auditor import audit_dxf


def main():
    parser = argparse.ArgumentParser(
        description="CAD-INTELLIGENCE 0.1 — CAD-IR a DXF"
    )
    parser.add_argument("project", help="Archivo de proyecto CAD-IR JSON")
    parser.add_argument("--out", default="output/generated.dxf")
    args = parser.parse_args()

    source = Path(args.project)
    try:
        raw = json.loads(source.read_text(encoding="utf-8"))
        project = CADProject.model_validate(raw)
    except (OSError, json.JSONDecodeError, ValidationError) as exc:
        raise SystemExit(f"Error validando el proyecto: {exc}")

    result = compile_project(project, args.out)
    audit = audit_dxf(args.out)

    report_path = Path(args.out).with_suffix(".audit.json")
    report_path.write_text(
        json.dumps({"compile": result, "audit": audit}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("CAD-INTELLIGENCE 0.1")
    print("DXF generado:", result["output_file"])
    print("Entidades:", audit["entity_counts"])
    print("Auditoría:", "CORRECTA" if audit["passed"] else "CON ERRORES")
    print("Informe:", report_path)


if __name__ == "__main__":
    main()
