"""
Crea todos los iconos de la app a partir de una imagen tuya.

Uso (desde la carpeta del proyecto, con el entorno activado):
    python crear_iconos.py mi_icono.png

Los iconos se guardan en src/assets/, y "flet publish" los usa
en lugar del logo de Flet.
"""
import sys
from pathlib import Path

from PIL import Image

CARPETA = Path("src/assets")
FONDO_POR_DEFECTO = (250, 247, 242)  # crema, el mismo fondo de la app


def cuadrada(img):
    """Recorta la imagen por el centro para que sea cuadrada."""
    lado = min(img.size)
    izq = (img.width - lado) // 2
    arr = (img.height - lado) // 2
    return img.crop((izq, arr, izq + lado, arr + lado))


def color_de_fondo(img):
    """Usa el color de la esquina si es opaco; si es transparente, el crema."""
    r, g, b, a = img.getpixel((0, 0))
    return (r, g, b) if a > 200 else FONDO_POR_DEFECTO


def sin_transparencia(img, fondo):
    """El iPhone pone en negro las zonas transparentes, así que las rellenamos."""
    base = Image.new("RGB", img.size, fondo)
    base.paste(img, mask=img.split()[3])
    return base


def con_margen(img, fondo, tamano, proporcion=0.72):
    """Icono con margen alrededor (algunos móviles recortan los bordes)."""
    base = Image.new("RGB", (tamano, tamano), fondo)
    interior = int(tamano * proporcion)
    pequena = img.resize((interior, interior), Image.LANCZOS)
    pos = (tamano - interior) // 2
    base.paste(pequena, (pos, pos), mask=pequena.split()[3])
    return base


def main():
    if len(sys.argv) < 2:
        print("Indica la imagen. Ejemplo: python crear_iconos.py mi_icono.png")
        return
    origen = Path(sys.argv[1])
    if not origen.exists():
        print(f"No encuentro la imagen '{origen}'. ¿Está en esta carpeta?")
        return

    img = cuadrada(Image.open(origen).convert("RGBA"))
    fondo = color_de_fondo(img)
    (CARPETA / "icons").mkdir(parents=True, exist_ok=True)

    def guardar(imagen, nombre, tamano):
        imagen.resize((tamano, tamano), Image.LANCZOS).save(CARPETA / nombre)

    plana = sin_transparencia(img, fondo)
    guardar(img, "favicon.png", 32)                               # pestaña del navegador
    guardar(plana, "icons/apple-touch-icon-192.png", 192)         # pantalla de inicio del iPhone
    guardar(plana, "icons/icon-192.png", 192)
    guardar(plana, "icons/icon-512.png", 512)
    con_margen(img, fondo, 192).save(CARPETA / "icons/icon-maskable-192.png")
    con_margen(img, fondo, 512).save(CARPETA / "icons/icon-maskable-512.png")
    guardar(img, "icons/loading-animation.png", 512)              # imagen mientras carga

    print("¡Listo! Iconos creados en src/assets/")
    print("Ahora ejecuta: python publicar.py")


main()
