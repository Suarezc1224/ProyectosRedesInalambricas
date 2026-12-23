"""Verifica memoria y recursos sin inferencia, entrenamiento, red ni escrituras."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
DOCS = "README CONTEXTO PROGRESO DECISIONES ARQUITECTURA ENTORNO RESTRICCIONES PENDIENTES HISTORIAL MIGRACION INVENTARIO VALIDACION".split()


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def verify(data=False, originals=False):
    errors, checks = [], {}
    required = [ROOT / "AGENTS.md", ROOT / ".agents/skills/continuidad-redes/SKILL.md"]
    required += [ROOT / "Codex" / (name + ".md") for name in DOCS]
    for path in required:
        if not path.is_file() or not path.stat().st_size:
            errors.append(f"Falta archivo con contenido: {path.relative_to(ROOT)}")
    checks["documentos_requeridos"] = len(required)
    markdown = list((ROOT / "Codex").rglob("*.md"))
    markdown = [p for p in markdown if "backups" not in p.relative_to(ROOT).parts]
    markdown += [p for p in required[:2] if p.is_file()]
    links = 0
    for path in markdown:
        content = path.read_text(encoding="utf-8-sig")
        for target in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", content):
            target = target.strip().strip("<>")
            if re.match(r"^[a-z]+://", target) or target.startswith("#"):
                continue
            target = unquote(target.split("#", 1)[0])
            resolved = (path.parent / target).resolve()
            links += 1
            if not resolved.is_relative_to(ROOT) or not resolved.exists():
                errors.append(f"Enlace local inválido en {path.relative_to(ROOT)}: {target}")
    checks["enlaces_locales"] = links
    skill = required[1]
    if skill.is_file():
        text = skill.read_text(encoding="utf-8-sig")
        if not re.match(r"^---\r?\nname: continuidad-redes\r?\ndescription: .+\r?\n---", text):
            errors.append("Frontmatter de la habilidad inesperado")
    summary_path = ROOT / "Algoritmo/modelos/entregable_1_2/resumen_entrenamiento.json"
    model_path = summary_path.with_name("modelo_entrenado.pt")
    if not summary_path.is_file() or not model_path.is_file():
        errors.append("Falta resumen o modelo seleccionado 1.2")
    else:
        summary = json.loads(summary_path.read_text(encoding="utf-8-sig"))
        actual = digest(model_path)
        checks["modelo_sha256"] = actual
        checks["piloto_completado"] = summary.get("completed") is True
        if actual != summary.get("model_sha256") or summary.get("completed") is not True:
            errors.append("Hash del modelo o estado de finalización no coincide")
    manifest_path = ROOT / "Algoritmo/datos/coco_piloto/manifiesto.json"
    if not manifest_path.is_file():
        errors.append("Falta manifiesto COCO piloto")
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        items = manifest["items"]
        checks["particiones"] = dict(Counter(i["split"] for i in items))
        missing, changed = [], []
        for item in items:
            path = (manifest_path.parent / item["path"]).resolve()
            if not path.is_relative_to(manifest_path.parent):
                errors.append(f"Ruta fuera del dataset: {item['id']}")
            elif not path.is_file():
                missing.append(item["id"])
            elif data and digest(path) != item["sha256"]:
                changed.append(item["id"])
        checks["datos"] = {"faltantes": missing, "hashes_verificados": data, "modificados": changed}
        if missing or changed:
            errors.append("Dataset local incompleto o distinto del manifiesto")
        for field in ("id", "sha256", "path"):
            if len({i[field] for i in items}) != len(items):
                errors.append(f"Duplicados en manifiesto: {field}")
    if originals:
        base = ROOT / "Codex/config/inventario_base.json"
        files = json.loads(base.read_text(encoding="utf-8-sig"))
        changed, missing = [], []
        for entry in files:
            path = (ROOT / entry["path"]).resolve()
            if not path.is_relative_to(ROOT):
                errors.append("Ruta inválida en inventario base")
            elif not path.is_file():
                missing.append(entry["path"])
            elif digest(path) != entry["sha256"]:
                changed.append(entry["path"])
        checks["originales"] = {"verificados": len(files), "faltantes": missing, "modificados": changed}
        if missing or changed:
            errors.append("Hay diferencias respecto al inventario inicial; revisar si son cambios posteriores legítimos")
    return {"fecha_utc": datetime.now(timezone.utc).isoformat(), "correcto": not errors,
            "alcance": "Lectura e integridad; no prueba funcional completa ni migración en otro equipo",
            "comprobaciones": checks, "errores": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", action="store_true", help="Recalcular SHA-256 de las imágenes")
    parser.add_argument("--originales", action="store_true", help="Comparar los originales con el corte inicial; cambios legítimos posteriores pueden diferir")
    args = parser.parse_args()
    try:
        result = verify(args.datos, args.originales)
    except (OSError, ValueError, KeyError, TypeError) as error:
        result = {"correcto": False, "errores": [str(error)]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["correcto"] else 1


if __name__ == "__main__":
    sys.exit(main())
