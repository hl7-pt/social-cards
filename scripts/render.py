#!/usr/bin/env python3
"""Renderiza os cartões pedidos em jobs/*.json para out/<slug>.png.

Cada pedido gera também out/<slug>.json com {"ok", "errors", "alt", "file"}.
Um pedido já renderizado (PNG mais recente que o JSON do pedido) é ignorado.

Uso: python3 scripts/render.py [jobs/x.json ...]
Requer: pip install playwright && playwright install chromium
Não acede à rede: template, fonte, ícones e logótipo são ficheiros locais.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
JOBS, OUT = ROOT / "jobs", ROOT / "out"
TEMPLATE = ROOT / "template" / "card.html"
ICONS = json.loads((ROOT / "assets" / "icons.json").read_text(encoding="utf-8"))
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{2,80}$")
TIPOS = {"cadeia", "campos", "mosaicos", "lista"}


def check(job):
    """Validação mínima do pedido. Devolve lista de erros."""
    e = []
    if not SLUG.match(str(job.get("slug", ""))):
        e.append("slug inválido (minúsculas, números e hífens)")
    tpl = job.get("template", "serie")
    if tpl not in ("serie", "noticia"):
        e.append("template deve ser serie ou noticia")
    if tpl == "serie" and (not job.get("serie") or not isinstance(job.get("numero"), int) or job["numero"] < 1):
        e.append("série: faltam serie e numero (inteiro ≥ 1)")
    if tpl == "noticia" and not job.get("categoria"):
        e.append("notícia: falta categoria")
    for k in ("titulo", "alt"):
        if not isinstance(job.get(k), str) or not job[k].strip():
            e.append(f"falta {k}")
    il = job.get("ilustracao") or {}
    if il.get("tipo") not in TIPOS:
        e.append("ilustracao.tipo deve ser um de: " + ", ".join(sorted(TIPOS)))
    # todos os valores de texto são strings curtas (o template usa textContent, nunca HTML)
    def walk(v, path):
        if isinstance(v, str) and len(v) > 220:
            e.append(f"texto demasiado longo em {path}")
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, f"{path}.{k}")
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{path}[{i}]")
    walk(job, "job")
    for o in il.get("itens", []) + il.get("linhas", []):
        if o.get("icone") not in ICONS:
            e.append(f"ícone desconhecido: {o.get('icone')}")
    return e


def main(paths):
    jobs = [pathlib.Path(p) for p in paths] if paths else sorted(JOBS.glob("*.json"))
    OUT.mkdir(exist_ok=True)
    todo = []
    for p in jobs:
        job = json.loads(p.read_text(encoding="utf-8"))
        slug = job.get("slug") or p.stem
        png = OUT / f"{slug}.png"
        if not paths and png.exists() and png.stat().st_mtime >= p.stat().st_mtime:
            continue
        todo.append((p, job))
    if not todo:
        print("Nada para renderizar.")
        return 0

    from playwright.sync_api import sync_playwright
    failed = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for p, job in todo:
            slug = job.get("slug") or p.stem
            report = {"slug": slug, "ok": False, "errors": check(job), "alt": job.get("alt", "")}
            if not report["errors"]:
                page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
                page.add_init_script(f"window.JOB={json.dumps(job, ensure_ascii=False)};window.ICONS={json.dumps(ICONS)};")
                page.goto(TEMPLATE.as_uri())
                page.wait_for_selector("body[data-ready=true]", timeout=15000)
                report["errors"] = json.loads(page.evaluate("document.body.dataset.errors") or "[]")
                if not report["errors"]:
                    page.locator("#card").screenshot(path=str(OUT / f"{slug}.png"))
                    report.update(ok=True, file=f"out/{slug}.png")
                page.close()
            if not report["ok"]:
                failed += 1
                (OUT / f"{slug}.png").unlink(missing_ok=True)
            (OUT / f"{slug}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            print(json.dumps(report, ensure_ascii=False))
        browser.close()
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
