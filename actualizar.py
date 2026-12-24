"""Lee el inventario publicado y genera data.json. Solo usa la biblioteca estándar."""
import json, re, sys, time, urllib.request, datetime

BASE = "https://usados.casatoro.com"
EXCLUIR_MARCAS = {"AUDI", "BMW", "MERCEDES BENZ", "BYD"}  # carros premium

def pagina(n):
    req = urllib.request.Request(f"{BASE}/catalogo?page={n}", headers={"User-Agent": "Mozilla/5.0 (catalogo)"})
    for intento in range(3):
        try:
            html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
            break
        except OSError:
            if intento == 2: raise
            time.sleep(5)
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    return json.loads(m.group(1))["props"]["pageProps"]

def carro(v):
    foto = v.get("mainImage") or ""
    if "placeholder" in foto or not foto.startswith("https://"): foto = ""
    return {"ref": v["id"], "marca": v["brand"], "linea": v["line"], "version": v["version"],
            "anio": v["year"], "km": v["mileage"], "precio": v["price"], "caja": v.get("transmission") or "",
            "combustible": v.get("fuel") or "", "tipo": v.get("type") or "",
            "sede": " ".join((v.get("locationName") or "").split()), "foto": foto}

def main():
    primera = pagina(1)
    total, paginas = int(primera["total"]), int(primera["totalPages"])
    vistos = {}
    for n in range(1, paginas + 1):
        for v in (primera if n == 1 else pagina(n))["vehicles"]:
            vistos[v["id"]] = v
    # Si la lectura quedó incompleta, se conserva la revista anterior.
    if not vistos or len(vistos) < total * 0.95:
        sys.exit(f"Lectura incompleta: {len(vistos)} de {total}")
    carros = [carro(v) for v in vistos.values() if v["brand"].strip().upper() not in EXCLUIR_MARCAS]
    carros.sort(key=lambda c: (c["marca"], c["precio"], c["ref"]))
    ahora = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5)))
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump({"actualizado": ahora.strftime("%d/%m/%Y %H:%M"), "carros": carros}, f, ensure_ascii=False)
    print(len(carros), "carros en la revista")

if __name__ == "__main__":
    main()
