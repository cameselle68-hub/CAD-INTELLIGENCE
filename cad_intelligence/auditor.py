from pathlib import Path
import ezdxf


def audit_dxf(path: str | Path) -> dict:
    """Auditoría inicial: capas existentes, entidades y referencias a capas."""
    path = Path(path)
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()

    layers = {layer.dxf.name for layer in doc.layers}
    entity_counts = {}
    missing_layer_refs = []

    for entity in msp:
        kind = entity.dxftype()
        entity_counts[kind] = entity_counts.get(kind, 0) + 1
        layer_name = entity.dxf.layer
        if layer_name not in layers:
            missing_layer_refs.append({
                "entity": kind,
                "handle": entity.dxf.get("handle"),
                "layer": layer_name,
            })

    return {
        "file": str(path),
        "valid_dxf_read": True,
        "layers": sorted(layers),
        "entity_counts": entity_counts,
        "modelspace_entity_total": len(msp),
        "missing_layer_references": missing_layer_refs,
        "passed": len(missing_layer_refs) == 0,
    }
