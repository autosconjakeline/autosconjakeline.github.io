"""Crea una página por carro (sitio/v/REF/) para que WhatsApp muestre su foto."""
import hashlib, html, io, json, os, urllib.request
from PIL import Image

SITIO = "https://autosconjakeline.github.io"
os.makedirs("fotos", exist_ok=True)
os.makedirs("sitio/f", exist_ok=True)

def miniatura(c):
    if not c["foto"]:
        return f"{SITIO}/portada.jpg"
    nombre = f'{c["ref"]}-{hashlib.md5(c["foto"].encode()).hexdigest()[:8]}.jpg'
    origen = f"fotos/{nombre}"
    try:
        if not os.path.exists(origen):
            datos = urllib.request.urlopen(c["foto"], timeout=30).read()
            img = Image.open(io.BytesIO(datos)).convert("RGB")
            img.thumbnail((900, 900))
            img.save(origen, quality=75)
        with open(origen, "rb") as a, open(f"sitio/f/{nombre}", "wb") as b:
            b.write(a.read())
        return f"{SITIO}/f/{nombre}"
    except Exception as e:  # una foto dañada no debe detener la publicación
        print("Sin miniatura", c["ref"], e)
        return f"{SITIO}/portada.jpg"

minis = {}
for c in json.load(open("data.json", encoding="utf-8"))["carros"]:
    ref = int(c["ref"])
    titulo = html.escape(f'{c["marca"]} {c["linea"]} {c["anio"]} · Ref. {ref}')
    precio = "$ " + f'{c["precio"]:,}'.replace(",", ".")
    detalle = html.escape(f'{precio} · {c["km"]:,}'.replace(",", ".") + " km · Jakeline Villegas")
    foto = miniatura(c)
    if foto.startswith(SITIO + "/f/"):
        minis[ref] = foto[len(SITIO) + 1:]
    os.makedirs(f"sitio/v/{ref}", exist_ok=True)
    with open(f"sitio/v/{ref}/index.html", "w", encoding="utf-8") as f:
        f.write(f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{titulo}</title>
<meta name="robots" content="noindex,nofollow">
<meta property="og:title" content="{titulo}"><meta property="og:description" content="{detalle}">
<meta property="og:image" content="{foto}"><meta property="og:url" content="{SITIO}/v/{ref}/">
<script>location.replace("/?ref={ref}")</script></head><body><a href="/?ref={ref}">Ver vehículo</a></body></html>''')

with open("sitio/mini.json", "w", encoding="utf-8") as f:
    json.dump(minis, f)
