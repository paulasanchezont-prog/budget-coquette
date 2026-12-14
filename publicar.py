"""
Prepara la web de la app para subirla a Netlify, en un solo paso.

Uso (desde la carpeta del proyecto, con el entorno activado):
    python publicar.py

Hace dos cosas:
  1. Ejecuta "flet publish" con el nombre de la app.
  2. Si en esta carpeta hay una imagen "pantalla_carga.png", la pone como
     pantalla de carga (la que se ve mientras se abre la app), a pantalla completa.

Después solo tienes que arrastrar la carpeta src/dist a Netlify.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

NOMBRE_APP = "Budget Coquette"
# Nombre que sale debajo del icono del móvil (si es largo, el iPhone lo corta con "...")
NOMBRE_CORTO = "Budget Coquette"

# Dónde vas a subir la web:
#  - GitHub Pages: el nombre de tu repositorio entre barras, p. ej. "/budget-coquette/"
#    (la web quedará en https://TU-USUARIO.github.io/budget-coquette/)
#  - Netlify, o un repositorio llamado TU-USUARIO.github.io: pon "/"
BASE_URL = "/budget-coquette/"
# (En GitHub, la publicación automática lo calcula sola a partir del nombre del repositorio)
BASE_URL = os.environ.get("BASE_URL", BASE_URL)
IMAGEN_CARGA = Path("pantalla_carga.png")
CARPETA_WEB = Path("src/dist")


def color_esquina(img):
    r, g, b = img.convert("RGB").getpixel((0, 0))
    return f"#{r:02X}{g:02X}{b:02X}"


def publicar(color_fondo):
    flet = shutil.which("flet")
    if not flet:
        print("No encuentro el comando 'flet'. ¿Has activado el entorno (.venv)?")
        sys.exit(1)
    orden = [
        flet, "publish", "src/main.py",
        "--app-name", NOMBRE_APP,
        "--app-short-name", NOMBRE_CORTO,
        "--pwa-background-color", color_fondo,
        "--base-url", BASE_URL,
    ]
    if BASE_URL != "/":
        # En una subcarpeta (GitHub Pages) las rutas con "#" son más seguras
        orden += ["--route-url-strategy", "hash"]
    print("Creando la web con flet publish...")
    if subprocess.run(orden).returncode != 0:
        print("flet publish ha dado un error (mira los mensajes de arriba).")
        sys.exit(1)


def poner_pantalla_carga(img, color_fondo):
    # Imagen optimizada (máx. 1080 px de ancho) para que cargue rápido
    if img.width > 1080:
        img = img.resize((1080, round(img.height * 1080 / img.width)), Image.LANCZOS)
    img.convert("RGB").save(CARPETA_WEB / "icons" / "pantalla-carga.png", optimize=True)

    index = CARPETA_WEB / "index.html"
    html = index.read_text(encoding="utf-8")
    nueva = f"""<div id="loading" role="status" aria-label="Cargando">
    <style>
      html, body {{ background: {color_fondo}; }}
      #loading {{
        position: fixed;
        inset: 0;
        background: {color_fondo} url("icons/pantalla-carga.png") center / cover no-repeat;
      }}
    </style>
  </div>"""
    html, cambios = re.subn(r'<div id="loading".*?</div>', nueva, html, count=1, flags=re.S)
    if not cambios:
        print("Aviso: no he encontrado la pantalla de carga en index.html.")
        return
    index.write_text(html, encoding="utf-8")
    print("Pantalla de carga personalizada añadida.")


def main():
    img = Image.open(IMAGEN_CARGA) if IMAGEN_CARGA.exists() else None
    color_fondo = color_esquina(img) if img else "#FAF7F2"
    publicar(color_fondo)
    # GitHub Pages: este archivo vacío evita que GitHub ignore carpetas o archivos
    (CARPETA_WEB / ".nojekyll").write_text("")
    if img:
        poner_pantalla_carga(img, color_fondo)
    else:
        print(f"(No hay '{IMAGEN_CARGA}': se mantiene la pantalla de carga con el logo.)")
    print("\n¡Listo! La web está creada en la carpeta src/dist.")


main()
