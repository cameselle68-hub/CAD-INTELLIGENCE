# CAD-INTELLIGENCE — Prototype 0.1

Primer núcleo de CAD-INTELLIGENCE: CAD-IR (representación intermedia) + compilador DXF.

## Qué hace
- Lee un proyecto CAD-IR en JSON.
- Valida sus operaciones y parámetros.
- Genera un archivo DXF con capas, polilíneas y círculos.
- Comprueba que las entidades generadas están en las capas declaradas.
- Produce un informe JSON.

**Importante:** esta versión no modifica DWG ni controla todavía ZWCAD. Genera un DXF neutral que después abriremos en ZWCAD 2026. El adaptador directo ZWCAD será la siguiente etapa.

## Requisitos
- Windows 11
- Python 3.12
- Conexión a Internet solo para instalar dependencias

## Instalación
Abre PowerShell en esta carpeta y ejecuta:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Si PowerShell bloquea la activación:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Primera prueba
```powershell
python -m cad_intelligence.cli examples\parcela_demo.json --out output\parcela_demo.dxf
```

El programa debe indicar que ha generado el DXF y el informe de auditoría.

Abre `output\parcela_demo.dxf` en ZWCAD 2026 y comprueba:
- Capa `LINDEROS`
- Polilínea rectangular cerrada de 20 × 30 unidades
- Capa `REFERENCIAS`
- Círculo de radio 2

El ejemplo utiliza metros como unidad de dibujo. En CAD, las coordenadas se almacenan numéricamente; la variable de unidades del DXF indica cómo interpretarlas.

## Ejecutar pruebas
```powershell
pytest -q
```

## Estructura
```text
cad_intelligence/
  __init__.py
  models.py       # Contrato CAD-IR y validación
  compiler.py     # Traduce CAD-IR a DXF
  auditor.py      # Comprueba el resultado
  cli.py          # Interfaz de línea de comandos
examples/
  parcela_demo.json
tests/
  test_compiler.py
output/
```

## Diseño
CAD-IR describe **qué** debe existir en el dibujo, no **cómo** lo dibuja cada programa.
En el futuro:
- ZWCAD adapter: ejecutará operaciones mediante DXF, AutoLISP y/o COM.
- AutoCAD adapter: utilizará sus APIs.
- FreeCAD adapter: traducirá operaciones a objetos de FreeCAD.
- Otros adaptadores: implementarán las operaciones que realmente soporten.

No se ejecuta código generado por la IA. La IA podrá proponer documentos CAD-IR, que serán validados antes de compilarse.
