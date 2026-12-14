import calendar
import copy
import json
from datetime import date, datetime

import flet as ft

# ---------- Estilo ----------
FONDO = "#FAF7F2"
TARJETA = "#FFFFFF"
CAJA = "#F3EEE7"
TEXTO = "#4A4A4A"
TEXTO_SUAVE = "#9A9A9A"
ACENTO = "#B8A9E3"
ACENTO_CLARO = "#EDE7FA"
VERDE = "#7FB77E"
ROJO = "#E57373"

# Colores pastel que el usuario puede elegir para sus categorías
# (paletas de Design Pixie, ordenadas por tonos y sin colores casi iguales)
PALETA = [
    # ===== Rosas =====
    "#FFE7F5", "#FFE5E7", "#FFD8E7", "#FFD6EE", "#F7DAE0", "#FFD2EC",
    "#FFD4D9", "#FFCEDA", "#ECD2E0", "#FFC6CA", "#FEC3E1", "#FFBBE7",
    "#FFB0B5", "#FFA5D6", "#FFA5C5", "#FFA7A6",
    # ===== Corales y naranjas =====
    "#FFDCD4", "#FFDAB4", "#FFCABE", "#FFC697", "#F5BCA9", "#F9B288",
    "#FDA88C", "#DEB499",
    # ===== Amarillos =====
    "#FEF2DB", "#FEF1C8", "#FFECD2", "#F2EBCC", "#FFE6BB", "#F9E892",
    "#F9E1A8", "#F2D894", "#F0D7A9", "#F7D379", "#EECE9D", "#E7C484",
    # ===== Verdes =====
    "#D3EADA", "#D6E5BD", "#D2E0D3", "#CBD3AD", "#ACC791", "#99AC73",
    "#859E91",
    # ===== Verdes agua =====
    "#C6E2E7", "#C3DCD8", "#97B3AE", "#82B2C0",
    # ===== Azules =====
    "#CBE6FF", "#D4E0EE", "#BCD8EC", "#B6D8F7", "#CED1F8", "#C8CEEE",
    "#B0C7E3", "#9BABBE",
    # ===== Morados y lilas =====
    "#F6E5FC", "#F0D9EF", "#E9CEF2", "#F2CAEA", "#DCCCEC", "#DDC3E3",
    "#E9BCEC", "#D8BEE5", "#C3C2D5", "#A7ABDE",
    # ===== Beiges y marrones =====
    "#F7E5C3", "#FFDECA", "#F9DCC0", "#F9D5C9", "#E7D9CC", "#EED6C1",
    "#F6C7B3", "#F6C4B3", "#DCC3B4", "#D0BBA8", "#C5BD96",
    # ===== Neutros y cremas =====
    "#FFF2F1", "#F9F0E7", "#F2F0EE", "#E7F1F9", "#F9EDE1", "#F7E5E1",
    "#DCECE9", "#E2E3F2", "#F0DDD6", "#DBD9DA", "#D6CBBF",
]

# Iconos que el usuario puede elegir
ICONOS = [
    ft.Icons.RESTAURANT, ft.Icons.SHOPPING_CART, ft.Icons.DIRECTIONS_BUS,
    ft.Icons.HOME, ft.Icons.FAVORITE, ft.Icons.CELEBRATION,
    ft.Icons.LOCAL_CAFE, ft.Icons.CHECKROOM, ft.Icons.PETS,
    ft.Icons.SCHOOL, ft.Icons.FLIGHT, ft.Icons.FITNESS_CENTER,
    ft.Icons.SPA, ft.Icons.SPORTS_ESPORTS, ft.Icons.PHONE_IPHONE,
    ft.Icons.CARD_GIFTCARD, ft.Icons.SAVINGS, ft.Icons.MORE_HORIZ,
]

# Tipografías (Google Fonts). None = la fuente del sistema
URL_FUENTES = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FUENTES = {
    "Nunito": URL_FUENTES + "nunito/Nunito%5Bwght%5D.ttf",
    "Quicksand": URL_FUENTES + "quicksand/Quicksand%5Bwght%5D.ttf",
    "Poppins": URL_FUENTES + "poppins/Poppins-Regular.ttf",
    "DM Sans": URL_FUENTES + "dmsans/DMSans%5Bopsz,wght%5D.ttf",
    "Comfortaa": URL_FUENTES + "comfortaa/Comfortaa%5Bwght%5D.ttf",
    "Playfair Display": URL_FUENTES + "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "Lora": URL_FUENTES + "lora/Lora%5Bwght%5D.ttf",
    "Caveat": URL_FUENTES + "caveat/Caveat%5Bwght%5D.ttf",
}

# Colores de fondo que se pueden elegir (todos claros para que se lea bien)
FONDOS = [
    "#FAF7F2", "#FFFFFF", "#FFF1F3", "#FFF4EA", "#FFFBE8",
    "#F0FAF4", "#EEF5FD", "#F5F2FC", "#F4F4F4",
]

# Colores que se pueden elegir para los títulos (pasteles oscuros, para que se lean bien)
COLORES_TITULO = [
    "#4A4A4A",  # gris
    "#2F2F2F",  # negro
    "#5C2A33",  # burdeos marrón oscuro
    "#C76B8A",  # rosa
    "#D9735B",  # coral
    "#C9962B",  # mostaza
    "#5A9A72",  # verde salvia
    "#3E9A9A",  # turquesa
    "#5A86C4",  # azul
    "#7B6CC4",  # lavanda
    "#9A5C9E",  # ciruela
]

# Para gastos cuya categoría se ha borrado
SIN_CATEGORIA = {"nombre": "Sin categoría", "color": "#E6E6E6", "icono": ft.Icons.HELP_OUTLINE}


def euros(cantidad: float) -> str:
    return f"{cantidad:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def a_numero(texto) -> float:
    """Convierte '8,50', '8.50' o '1.234,50' en número. Si no es válido, devuelve 0."""
    t = (texto or "").strip().replace(" ", "")
    if "," in t and "." in t:
        # el último signo es el decimal; los demás son separadores de miles
        ultimo = max(t.rfind(","), t.rfind("."))
        t = t[:ultimo].replace(",", "").replace(".", "") + "." + t[ultimo + 1 :]
    else:
        t = t.replace(",", ".")
    try:
        valor = float(t)
        return valor if valor > 0 else 0.0
    except ValueError:
        return 0.0


# Opciones de los campos de dinero: teclado normal (el numérico del iPhone no
# tiene coma) y sin autocorrector ni sugerencias, que molestan al escribir números.
# Nota: no usamos "input_filter" porque impedía borrar el último número.
CAMPO_DINERO = dict(autocorrect=False, enable_suggestions=False)


def numero_a_texto(valor: float) -> str:
    return f"{valor:g}".replace(".", ",") if valor > 0 else ""


def subtitulo(texto):
    return ft.Text(texto, size=14, color=TEXTO_SUAVE)


def contenido_icono(cat, tamano):
    """Si la categoría tiene emoji lo muestra; si no, su icono."""
    if cat.get("emoji"):
        return ft.Text(cat["emoji"], size=tamano * 0.5)
    return ft.Icon(cat["icono"], size=tamano * 0.45, color=TEXTO)


def cuadro_icono(cat, tamano=36):
    return ft.Container(
        content=contenido_icono(cat, tamano),
        bgcolor=cat["color"],
        width=tamano,
        height=tamano,
        border_radius=tamano * 0.3,
        alignment=ft.Alignment.CENTER,
    )


# =====================================================================
# SELECTOR DE COLOR CON DEGRADADO
# =====================================================================
ARCOIRIS = ["#FF0000", "#FFFF00", "#00FF00", "#00FFFF", "#0000FF", "#FF00FF", "#FF0000"]


def hex_a_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def rgb_a_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(255, c))):02X}" for c in rgb)


def mezclar(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def es_hex_valido(texto):
    t = (texto or "").strip().lstrip("#")
    return len(t) == 6 and all(c in "0123456789abcdefABCDEF" for c in t)


def boton_arcoiris(elegido, al_tocar):
    """Botón que abre el selector de color personalizado (con el degradado)."""
    return ft.Container(
        width=38,
        height=38,
        border_radius=19,
        bgcolor=CAJA,
        border=ft.Border.all(3, TEXTO) if elegido else ft.Border.all(1, "#DDD5CB"),
        content=ft.Icon(ft.Icons.PALETTE_OUTLINED, size=18, color=TEXTO),
        alignment=ft.Alignment.CENTER,
        tooltip="Color personalizado",
        on_click=al_tocar,
    )


def crear_selector_degradado(page, al_elegir, ancho=280, alto=160):
    """Área con todos los colores: de izquierda a derecha cambia el tono,
    arriba es más claro (pastel) y abajo más oscuro. También se puede
    escribir el código del color a mano."""

    def color_en(x, y):
        x = max(0, min(ancho, x))
        y = max(0, min(alto, y))
        tramo = x / ancho * 6
        i = min(int(tramo), 5)
        puro = mezclar(hex_a_rgb(ARCOIRIS[i]), hex_a_rgb(ARCOIRIS[i + 1]), tramo - i)
        t = y / alto
        if t < 0.5:
            rgb = mezclar((255, 255, 255), puro, t / 0.5)
        else:
            rgb = mezclar(puro, (0, 0, 0), (t - 0.5) / 0.5)
        return rgb_a_hex(rgb)

    marcador = ft.Container(
        width=20,
        height=20,
        border_radius=10,
        border=ft.Border.all(3, "white"),
        shadow=ft.BoxShadow(blur_radius=4, color="#55000000"),
        visible=False,
    )
    muestra = ft.Container(width=38, height=38, border_radius=19, bgcolor="#FFFFFF",
                           border=ft.Border.all(1, "#DDDDDD"))
    campo_hex = ft.TextField(
        hint_text="#FFC6CA",
        width=130,
        capitalization=ft.TextCapitalization.CHARACTERS,
        **{**ESTILO_CAMPO, "fill_color": CAJA},
    )

    def mostrar(color, x=None, y=None):
        muestra.bgcolor = color
        campo_hex.value = color
        if x is not None:
            marcador.left = max(0, min(ancho, x)) - 10
            marcador.top = max(0, min(alto, y)) - 10
            marcador.visible = True

    def tocar(e):  # al tocar o al soltar: elige el color
        x, y = e.local_position.x, e.local_position.y
        color = color_en(x, y)
        mostrar(color, x, y)
        al_elegir(color)
        page.update()

    def arrastrar(e):  # mientras se arrastra: solo se ve la muestra
        x, y = e.local_position.x, e.local_position.y
        mostrar(color_en(x, y), x, y)
        page.update()

    def soltar(e):
        if campo_hex.value:
            al_elegir(campo_hex.value)
            page.update()

    def escribir_hex(e):
        if es_hex_valido(campo_hex.value):
            color = "#" + campo_hex.value.strip().lstrip("#").upper()
            mostrar(color)
            marcador.visible = False
            al_elegir(color)
            page.update()

    campo_hex.on_change = escribir_hex

    area = ft.GestureDetector(
        content=ft.Stack(
            [
                ft.Container(
                    width=ancho,
                    height=alto,
                    border_radius=14,
                    gradient=ft.LinearGradient(
                        begin=ft.Alignment.CENTER_LEFT,
                        end=ft.Alignment.CENTER_RIGHT,
                        colors=ARCOIRIS,
                    ),
                ),
                ft.Container(
                    width=ancho,
                    height=alto,
                    border_radius=14,
                    gradient=ft.LinearGradient(
                        begin=ft.Alignment.TOP_CENTER,
                        end=ft.Alignment.BOTTOM_CENTER,
                        colors=["#FFFFFFFF", "#00FFFFFF", "#00000000", "#FF000000"],
                        stops=[0, 0.5, 0.5, 1],
                    ),
                ),
                marcador,
            ],
            width=ancho,
            height=alto,
        ),
        on_tap_down=tocar,
        on_pan_start=arrastrar,
        on_pan_update=arrastrar,
        on_pan_end=soltar,
    )

    return ft.Column(
        [
            area,
            ft.Row([muestra, campo_hex, ft.Text("o escribe el código", size=12, color=TEXTO_SUAVE)],
                   spacing=10),
        ],
        spacing=10,
        visible=False,
    )


ESTILO_CAMPO = dict(
    border_radius=14,
    border_color="transparent",
    focused_border_color=ACENTO,
    filled=True,
    fill_color=TARJETA,
    color=TEXTO,
    text_size=15,
)


CLAVE_GUARDADO = "control_gastos_v1"

# Hueco debajo de la barra de abajo para que el sello "Powered by Netlify"
# no tape los botones. Si algún día lo quitas o cambias de web, pon 0.
ESPACIO_SELLO = 45



# ---------- Meses ----------
MESES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]
MESES_CORTOS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
DIAS_SEMANA = ["L", "M", "X", "J", "V", "S", "D"]


def clave_mes(d) -> str:
    """date(2026, 11, 27) -> '2026-11'"""
    return f"{d.year}-{d.month:02d}"


def partes_mes(clave):
    anio, mes = clave.split("-")
    return int(anio), int(mes)


def nombre_mes(clave, corto=False, con_anio=True):
    anio, mes = partes_mes(clave)
    nombre = (MESES_CORTOS if corto else MESES)[mes - 1]
    return f"{nombre} {anio}" if con_anio else nombre


def sumar_meses(clave, n):
    anio, mes = partes_mes(clave)
    total = anio * 12 + (mes - 1) + n
    return f"{total // 12}-{total % 12 + 1:02d}"


def mes_vacio():
    return {"ingreso": 0.0, "presupuestos": {}}


async def main(page: ft.Page):
    page.title = "Budget Coquette"
    page.bgcolor = FONDO
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ACENTO)
    page.fonts = FUENTES
    # Calendarios y textos del sistema en español
    page.locale_configuration = ft.LocaleConfiguration(
        supported_locales=[ft.Locale("es", "ES")], current_locale=ft.Locale("es", "ES")
    )

    # Apariencia elegida por el usuario
    ajustes = {"fuente": None, "fondo": FONDO, "color_titulos": TEXTO}
    titulos = []  # guardamos los títulos para poder cambiarles el color

    def titulo(texto):
        t = ft.Text(texto, size=24, weight=ft.FontWeight.W_300, color=ajustes["color_titulos"])
        titulos.append(t)
        return t

    def actualizar(*controles):
        """Actualiza solo esos controles (no toda la pantalla).
        Así, mientras escribes, el cursor no salta ni se pierden letras."""
        for c in controles:
            try:
                c.update()
            except Exception:
                page.update()
                return

    def limpiar_dinero(campo):
        """Quita lo que no sean números, comas o puntos de un campo de dinero.
        Solo toca el campo si has escrito una letra (así borrar funciona siempre)."""
        texto = campo.value or ""
        limpio = "".join(c for c in texto if c in "0123456789.,")
        if limpio != texto:
            campo.value = limpio
            actualizar(campo)
        return limpio

    # =====================================================================
    # DATOS
    # =====================================================================
    categorias = [
        {"id": 1, "nombre": "Comida", "color": "#FFDAB4", "icono": ft.Icons.RESTAURANT, "emoji": ""},
        {"id": 2, "nombre": "Transporte", "color": "#BCD8EC", "icono": ft.Icons.DIRECTIONS_BUS, "emoji": ""},
        {"id": 3, "nombre": "Ocio", "color": "#FFC6CA", "icono": ft.Icons.CELEBRATION, "emoji": ""},
        {"id": 4, "nombre": "Casa", "color": "#D6E5BD", "icono": ft.Icons.HOME, "emoji": ""},
    ]
    gastos = []  # cada gasto: {"concepto", "cantidad", "cat_id", "fecha", "sub"}
    # Un apartado por mes: {"2026-11": {"ingreso": 1200, "presupuestos": {"3": {"total": 50,
    #   "desglose": [{"nombre": "Cine", "cantidad": 20}, ...]}}}}
    meses = {}
    hoy = date.today()
    estado = {
        "siguiente_id": 5,
        "cat_elegida": 1,
        "ordenando": False,
        "mes": clave_mes(hoy),     # mes que se está viendo
        "abiertas": set(),         # categorías con el desglose abierto
        "vista_gastos": "lista",   # "lista" o "calendario"
        "dia": None,               # día elegido en el calendario
        "sub_elegido": None,       # concepto del desglose elegido al añadir un gasto
        "fecha_nuevo": None,       # fecha del gasto que se va a añadir
        "ultima_copia": None,      # fecha de la última copia de seguridad
    }

    def buscar_categoria(cat_id):
        return next((c for c in categorias if c["id"] == cat_id), None)

    def datos_mes(clave=None):
        """Datos del mes. Cada mes tiene su propio presupuesto: un mes nuevo
        empieza vacío (se puede copiar el anterior con el botón)."""
        clave = clave or estado["mes"]
        if clave not in meses:
            meses[clave] = mes_vacio()
        return meses[clave]

    def presupuesto_de(cat, clave=None):
        return datos_mes(clave)["presupuestos"].setdefault(
            str(cat["id"]), {"total": 0.0, "desglose": []}
        )

    def gastos_del_mes(clave=None):
        clave = clave or estado["mes"]
        return [g for g in gastos if clave_mes(g["fecha"]) == clave]

    def mes_tiene_registro(clave):
        if any(clave_mes(g["fecha"]) == clave for g in gastos):
            return True
        m = meses.get(clave)
        return bool(m) and (
            m["ingreso"] > 0 or any(p["total"] > 0 for p in m["presupuestos"].values())
        )

    def fecha_por_defecto():
        anio, mes = partes_mes(estado["mes"])
        return hoy if clave_mes(hoy) == estado["mes"] else date(anio, mes, 1)

    def refrescar_todo():
        for etiqueta in etiquetas_mes:
            etiqueta.value = nombre_mes(estado["mes"], corto=True)
        texto_ingreso.value = f"Ingreso de {nombre_mes(estado['mes'], con_anio=False).lower()}"
        campo_ingreso.value = numero_a_texto(datos_mes()["ingreso"])
        pintar_categorias_presupuesto()
        actualizar_sin_asignar()
        pintar_selector()
        pintar_fecha()
        pintar_gastos()
        pintar_resumen()
        page.update()
        guardar_datos()

    # =====================================================================
    # GUARDAR Y CARGAR DATOS (se guardan en el propio móvil / navegador)
    # =====================================================================
    preferencias = ft.SharedPreferences()

    def datos_a_texto():
        return json.dumps(
            {
                "categorias": [{**c, "icono": c["icono"].name} for c in categorias],
                "gastos": [{**g, "fecha": g["fecha"].isoformat()} for g in gastos],
                "meses": meses,
                "estado": {k: estado[k] for k in ("siguiente_id", "cat_elegida", "mes", "ultima_copia")},
                "ajustes": ajustes,
            },
            ensure_ascii=False,
        )

    def texto_a_datos(texto):
        datos = json.loads(texto)
        categorias.clear()
        for c in datos.get("categorias", []):
            c["icono"] = getattr(ft.Icons, c.get("icono", ""), ft.Icons.MORE_HORIZ)
            c.setdefault("emoji", "")
            categorias.append(c)
        gastos.clear()
        for g in datos.get("gastos", []):
            g["fecha"] = date.fromisoformat(g["fecha"])
            gastos.append(g)
        meses.clear()
        meses.update(datos.get("meses", {}))
        if "meses" not in datos:
            # Datos de la versión anterior (sin meses): pasan al mes actual
            meses[clave_mes(hoy)] = {
                "ingreso": datos.get("estado", {}).get("ingreso", 0.0),
                "presupuestos": {
                    str(c["id"]): {"total": c.get("presupuesto", 0.0), "desglose": []}
                    for c in categorias
                },
            }
        for c in categorias:
            c.pop("presupuesto", None)
        guardado = datos.get("estado", {})
        for clave in ("siguiente_id", "cat_elegida", "mes", "ultima_copia"):
            if clave in guardado:
                estado[clave] = guardado[clave]
        ajustes.update(datos.get("ajustes", {}))

    async def _guardar():
        try:
            await preferencias.set(CLAVE_GUARDADO, datos_a_texto())
        except Exception as error:
            print("No se pudieron guardar los datos:", error)

    def guardar_datos():
        page.run_task(_guardar)

    # =====================================================================
    # SELECTOR DE MES (lista o calendario)
    # =====================================================================
    etiquetas_mes = []

    def boton_mes():
        etiqueta = ft.Text(nombre_mes(estado["mes"], corto=True), size=14, color=TEXTO)
        etiquetas_mes.append(etiqueta)
        return ft.Container(
            content=ft.Row(
                [etiqueta, ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN, size=18, color=TEXTO)],
                spacing=2,
                tight=True,
            ),
            bgcolor=TARJETA,
            border_radius=20,
            padding=ft.Padding.only(left=14, right=8, top=7, bottom=7),
            on_click=lambda e: abrir_selector_mes(),
        )

    def cabecera(texto):
        return ft.Row(
            [titulo(texto), boton_mes()],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def elegir_mes(clave):
        estado["mes"] = clave
        estado["dia"] = None
        estado["fecha_nuevo"] = None
        estado["sub_elegido"] = None
        page.pop_dialog()
        refrescar_todo()

    def abrir_selector_mes():
        sel = {"modo": "lista", "anio": partes_mes(estado["mes"])[0]}
        cuerpo = ft.Column(spacing=8, tight=True)
        pestanas = ft.Row(spacing=8)

        def chip(texto, activo, al_tocar):
            return ft.Container(
                content=ft.Text(texto, size=13, color=TEXTO),
                bgcolor=ACENTO_CLARO if activo else TARJETA,
                border=ft.Border.all(1, ACENTO if activo else "#E5DED5"),
                border_radius=20,
                padding=ft.Padding.symmetric(horizontal=14, vertical=7),
                on_click=al_tocar,
            )

        def cambiar_modo(modo):
            sel["modo"] = modo
            pintar()
            page.update()

        def cambiar_anio(salto):
            sel["anio"] += salto
            pintar()
            page.update()

        def vista_lista():
            mes_actual = clave_mes(hoy)
            claves = {k for k in meses if mes_tiene_registro(k)}
            claves |= {clave_mes(g["fecha"]) for g in gastos}
            claves |= {mes_actual, sumar_meses(mes_actual, 1), estado["mes"]}
            filas = []
            anio_previo = None
            for clave in sorted(claves, reverse=True):
                anio, _ = partes_mes(clave)
                if anio != anio_previo:
                    filas.append(ft.Text(str(anio), size=13, color=TEXTO_SUAVE,
                                         weight=ft.FontWeight.W_500))
                    anio_previo = anio
                gastado = sum(g["cantidad"] for g in gastos_del_mes(clave))
                elegido = clave == estado["mes"]
                filas.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Text(nombre_mes(clave, con_anio=False), size=15,
                                        color=TEXTO, expand=True),
                                ft.Text("Actual" if clave == mes_actual else "", size=11,
                                        color=ACENTO),
                                ft.Text(euros(gastado) if gastado else "", size=13,
                                        color=TEXTO_SUAVE),
                                ft.Icon(ft.Icons.CHECK, size=18, color=ACENTO, visible=elegido),
                            ],
                            spacing=8,
                        ),
                        bgcolor=ACENTO_CLARO if elegido else TARJETA,
                        border_radius=12,
                        padding=ft.Padding.symmetric(horizontal=14, vertical=10),
                        on_click=lambda e, k=clave: elegir_mes(k),
                    )
                )
            return ft.Container(
                content=ft.Column(filas, spacing=6, scroll=ft.ScrollMode.AUTO),
                height=340,
            )

        def vista_calendario():
            anio = sel["anio"]
            celdas = []
            for mes in range(1, 13):
                clave = f"{anio}-{mes:02d}"
                elegido = clave == estado["mes"]
                es_actual = clave == clave_mes(hoy)
                con_datos = mes_tiene_registro(clave)
                celdas.append(
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(
                                    MESES_CORTOS[mes - 1],
                                    size=14,
                                    color=TEXTO,
                                    weight=ft.FontWeight.BOLD if es_actual else None,
                                ),
                                ft.Container(width=5, height=5, border_radius=3,
                                             bgcolor=ACENTO if con_datos else "transparent"),
                            ],
                            spacing=3,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        bgcolor=ACENTO_CLARO if elegido else TARJETA,
                        border=ft.Border.all(2, ACENTO) if elegido
                        else (ft.Border.all(1, TEXTO_SUAVE) if es_actual else None),
                        border_radius=14,
                        alignment=ft.Alignment.CENTER,
                        height=54,
                        expand=True,
                        on_click=lambda e, k=clave: elegir_mes(k),
                    )
                )
            filas = [ft.Row(celdas[i:i + 3], spacing=8) for i in range(0, 12, 3)]
            return ft.Column(
                [
                    ft.Row(
                        [
                            ft.IconButton(ft.Icons.CHEVRON_LEFT, icon_color=TEXTO,
                                          on_click=lambda e: cambiar_anio(-1)),
                            ft.Text(str(anio), size=17, color=TEXTO),
                            ft.IconButton(ft.Icons.CHEVRON_RIGHT, icon_color=TEXTO,
                                          on_click=lambda e: cambiar_anio(1)),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    *filas,
                    ft.Text("● meses con datos", size=11, color=TEXTO_SUAVE),
                ],
                spacing=8,
                tight=True,
            )

        def pintar():
            pestanas.controls = [
                chip("Lista", sel["modo"] == "lista", lambda e: cambiar_modo("lista")),
                chip("Calendario", sel["modo"] == "calendario",
                     lambda e: cambiar_modo("calendario")),
            ]
            cuerpo.controls = [vista_lista() if sel["modo"] == "lista" else vista_calendario()]

        pintar()
        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Elige el mes", size=18, color=TEXTO),
                content=ft.Column([pestanas, cuerpo], spacing=14, tight=True, width=300),
                actions=[
                    ft.TextButton(
                        content=ft.Text("Ir al mes actual", color=ACENTO),
                        on_click=lambda e: elegir_mes(clave_mes(hoy)),
                    ),
                    ft.TextButton(
                        content=ft.Text("Cerrar", color=TEXTO_SUAVE),
                        on_click=lambda e: page.pop_dialog(),
                    ),
                ],
                bgcolor=ajustes["fondo"],
                shape=ft.RoundedRectangleBorder(radius=24),
            )
        )

    # =====================================================================
    # DIÁLOGO: CREAR / EDITAR CATEGORÍA
    # =====================================================================
    def abrir_editor(cat=None):
        es_nueva = cat is None
        eleccion = {
            "color": cat["color"] if cat else PALETA[len(categorias) % len(PALETA)],
            "icono": cat["icono"] if cat else ft.Icons.MORE_HORIZ,
            "emoji": cat.get("emoji", "") if cat else "",
        }
        campo_nombre = ft.TextField(
            value=cat["nombre"] if cat else "",
            hint_text="Nombre de la categoría",
            autofocus=True,
            **{**ESTILO_CAMPO, "fill_color": CAJA},
        )
        error = ft.Text("", size=12, color=ROJO)
        fila_colores = ft.Row(wrap=True, spacing=8, run_spacing=8)
        fila_iconos = ft.Row(wrap=True, spacing=6, run_spacing=6)
        vista_previa = ft.Container(width=48, height=48, border_radius=14,
                                    alignment=ft.Alignment.CENTER)

        def color_personalizado(color):
            eleccion["color"] = color
            pintar_opciones()

        selector_degradado = crear_selector_degradado(page, color_personalizado)

        def alternar_degradado(e):
            selector_degradado.visible = not selector_degradado.visible
            page.update()

        def cambio_emoji(e):
            eleccion["emoji"] = (campo_emoji.value or "").strip()[:8]
            pintar_opciones()
            actualizar(vista_previa, fila_iconos)

        campo_emoji = ft.TextField(
            value=eleccion["emoji"],
            hint_text="😊",
            width=90,
            text_align=ft.TextAlign.CENTER,
            on_change=cambio_emoji,
            **{**ESTILO_CAMPO, "fill_color": CAJA, "text_size": 22},
        )

        def pintar_opciones():
            vista_previa.bgcolor = eleccion["color"]
            vista_previa.content = contenido_icono(eleccion, 48)
            fila_colores.controls = [
                ft.Container(
                    width=34,
                    height=34,
                    bgcolor=color,
                    border_radius=17,
                    border=ft.Border.all(3, TEXTO) if color == eleccion["color"] else None,
                    on_click=lambda e, c=color: elegir("color", c),
                )
                for color in PALETA
            ]
            fila_colores.controls.append(
                boton_arcoiris(eleccion["color"] not in PALETA, alternar_degradado)
            )
            usa_emoji = bool(eleccion["emoji"])
            fila_iconos.controls = [
                ft.Container(
                    content=ft.Icon(icono, size=18, color=TEXTO),
                    width=38,
                    height=38,
                    border_radius=12,
                    bgcolor=eleccion["color"]
                    if icono == eleccion["icono"] and not usa_emoji
                    else CAJA,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda e, i=icono: elegir("icono", i),
                )
                for icono in ICONOS
            ]

        def elegir(clave, valor):
            eleccion[clave] = valor
            if clave == "icono":  # si eliges un icono, se quita el emoji
                eleccion["emoji"] = ""
                campo_emoji.value = ""
            pintar_opciones()
            page.update()

        def guardar(e):
            nombre = (campo_nombre.value or "").strip()
            if not nombre:
                error.value = "Ponle un nombre"
                page.update()
                return
            repetida = any(
                c["nombre"].lower() == nombre.lower() and c is not cat for c in categorias
            )
            if repetida:
                error.value = "Ya tienes una categoría con ese nombre"
                page.update()
                return
            if es_nueva:
                categorias.append(
                    {
                        "id": estado["siguiente_id"],
                        "nombre": nombre,
                        "color": eleccion["color"],
                        "icono": eleccion["icono"],
                        "emoji": eleccion["emoji"],
                    }
                )
                estado["siguiente_id"] += 1
            else:
                cat.update(
                    nombre=nombre,
                    color=eleccion["color"],
                    icono=eleccion["icono"],
                    emoji=eleccion["emoji"],
                )
            page.pop_dialog()
            refrescar_todo()

        def eliminar(e):
            categorias.remove(cat)
            page.pop_dialog()
            refrescar_todo()

        acciones = []
        if not es_nueva:
            acciones.append(
                ft.TextButton(content=ft.Text("Eliminar", color=ROJO), on_click=eliminar)
            )
        acciones += [
            ft.TextButton(
                content=ft.Text("Cancelar", color=TEXTO_SUAVE), on_click=lambda e: page.pop_dialog()
            ),
            ft.Button(
                content=ft.Text("Guardar"),
                on_click=guardar,
                bgcolor=ACENTO,
                color="white",
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12), elevation=0),
            ),
        ]

        pintar_opciones()
        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text(
                    "Nueva categoría" if es_nueva else "Editar categoría",
                    size=18,
                    color=TEXTO,
                ),
                content=ft.Column(
                    [
                        ft.Row([vista_previa, ft.Container(campo_nombre, expand=True)], spacing=12),
                        error,
                        subtitulo("Color"),
                        fila_colores,
                        selector_degradado,
                        subtitulo("Emoji (usa el teclado de emojis del móvil)"),
                        campo_emoji,
                        subtitulo("O elige un icono"),
                        fila_iconos,
                    ],
                    tight=True,
                    spacing=10,
                    width=320,
                    scroll=ft.ScrollMode.AUTO,
                ),
                actions=acciones,
                bgcolor=ajustes["fondo"],
                shape=ft.RoundedRectangleBorder(radius=24),
            )
        )

    # =====================================================================
    # PESTAÑA 1: PRESUPUESTO
    # =====================================================================
    texto_ingreso = subtitulo("")
    sin_asignar = ft.Text("", size=28, weight=ft.FontWeight.W_300, color=VERDE)
    explicacion = ft.Text("", size=12, color=TEXTO_SUAVE)
    lista_categorias = ft.Column(spacing=10)

    def actualizar_sin_asignar():
        mes = datos_mes()
        resto = mes["ingreso"] - sum(presupuesto_de(c)["total"] for c in categorias)
        sin_asignar.value = euros(resto)
        if resto > 0:
            sin_asignar.color = VERDE
            explicacion.value = "Aún te queda dinero por repartir"
        elif resto == 0:
            sin_asignar.color = TEXTO
            explicacion.value = "¡Todo repartido! Cada euro tiene su sitio ✨"
        else:
            sin_asignar.color = ROJO
            explicacion.value = "Has repartido más de lo que ingresas"

    def cambio_ingreso(e):
        datos_mes()["ingreso"] = a_numero(limpiar_dinero(e.control))
        actualizar_sin_asignar()
        actualizar(sin_asignar, explicacion)
        guardar_datos()

    def suma_conceptos(p):
        return sum(d["cantidad"] for d in p["desglose"])

    def cambio_presupuesto(e, cat, ui):
        p = presupuesto_de(cat)
        p["total"] = a_numero(limpiar_dinero(e.control))
        # Si ya hay conceptos con cantidad y cambias el total a mano, se respeta tu cifra
        if any(d["cantidad"] > 0 for d in p["desglose"]):
            p["manual"] = True
        actualizar_sin_asignar()
        texto_resumen_desglose(p, ui)
        actualizar(sin_asignar, explicacion, ui["texto"], ui["boton"])
        guardar_datos()

    def usar_suma(cat):
        p = presupuesto_de(cat)
        p["manual"] = False
        p["total"] = suma_conceptos(p)
        actualizar_sin_asignar()
        pintar_categorias_presupuesto()
        page.update()
        guardar_datos()

    def texto_resumen_desglose(p, ui):
        """Texto bajo la categoría y botón para volver a la suma automática."""
        texto, boton = ui["texto"], ui["boton"]
        if not p["desglose"]:
            texto.visible = boton.visible = False
            return
        desglosado = suma_conceptos(p)
        texto.visible = True
        if not p.get("manual"):
            texto.value = "El total es la suma de los conceptos"
            texto.color = TEXTO_SUAVE
            boton.visible = False
            return
        resto = p["total"] - desglosado
        if resto >= 0:
            texto.value = f"Desglosado {euros(desglosado)} · Sin desglosar {euros(resto)}"
            texto.color = TEXTO_SUAVE
        else:
            texto.value = f"Desglosado {euros(desglosado)} · Te pasas en {euros(-resto)}"
            texto.color = ROJO
        boton.content = ft.Text(f"↺ Usar la suma ({euros(desglosado)})", size=12, color=ACENTO)
        boton.visible = True

    def mover(cat, salto):
        i = categorias.index(cat)
        j = i + salto
        if 0 <= j < len(categorias):
            categorias[i], categorias[j] = categorias[j], categorias[i]
            refrescar_todo()

    def alternar_orden(e):
        estado["ordenando"] = not estado["ordenando"]
        boton_ordenar.content = ft.Text(
            "Listo" if estado["ordenando"] else "Ordenar", color=ACENTO
        )
        pintar_categorias_presupuesto()
        page.update()

    def alternar_desglose(cat):
        abiertas = estado["abiertas"]
        abiertas.symmetric_difference_update({cat["id"]})
        pintar_categorias_presupuesto()
        page.update()

    def anadir_concepto(cat):
        presupuesto_de(cat)["desglose"].append({"nombre": "", "cantidad": 0.0})
        estado["abiertas"].add(cat["id"])
        pintar_categorias_presupuesto()
        page.update()
        guardar_datos()

    def borrar_concepto(cat, concepto):
        p = presupuesto_de(cat)
        p["desglose"].remove(concepto)
        if p["desglose"] and not p.get("manual"):
            p["total"] = suma_conceptos(p)
        actualizar_sin_asignar()
        pintar_categorias_presupuesto()
        page.update()
        guardar_datos()

    def fila_concepto(cat, concepto, ui, es_ultimo):
        p = presupuesto_de(cat)

        def cambio_nombre(e):
            concepto["nombre"] = (e.control.value or "").strip()
            guardar_datos()

        def cambio_cantidad(e):
            concepto["cantidad"] = a_numero(limpiar_dinero(e.control))
            if not p.get("manual"):
                # El total de la categoría se suma solo
                p["total"] = suma_conceptos(p)
                ui["campo"].value = numero_a_texto(p["total"])
                actualizar_sin_asignar()
                actualizar(ui["campo"], sin_asignar, explicacion)
            texto_resumen_desglose(p, ui)
            actualizar(ui["texto"], ui["boton"])
            guardar_datos()

        return ft.Row(
            [
                ft.Container(width=6, height=6, border_radius=3, bgcolor=cat["color"]),
                ft.TextField(
                    value=concepto["nombre"],
                    hint_text="Concepto (ej. Cine)",
                    expand=True,
                    autofocus=es_ultimo and not concepto["nombre"],
                    on_change=cambio_nombre,
                    **{**ESTILO_CAMPO, "fill_color": CAJA, "text_size": 14},
                ),
                ft.TextField(
                    value=numero_a_texto(concepto["cantidad"]),
                    hint_text="0,00",
                    suffix="€",
                    keyboard_type=ft.KeyboardType.TEXT,
                    **CAMPO_DINERO,
                    width=100,
                    on_change=cambio_cantidad,
                    **{**ESTILO_CAMPO, "fill_color": CAJA, "text_size": 14},
                ),
                ft.IconButton(
                    ft.Icons.CLOSE,
                    icon_size=16,
                    icon_color=TEXTO_SUAVE,
                    on_click=lambda e: borrar_concepto(cat, concepto),
                ),
            ],
            spacing=6,
        )

    def fila_categoria(cat, posicion):
        p = presupuesto_de(cat)
        abierta = cat["id"] in estado["abiertas"]
        ui = {
            "texto": ft.Text("", size=12, color=TEXTO_SUAVE),
            "boton": ft.TextButton(on_click=lambda e: usar_suma(cat), visible=False),
            "campo": None,
        }
        texto_resumen_desglose(p, ui)

        if estado["ordenando"]:
            derecha = ft.Row(
                [
                    ft.IconButton(
                        ft.Icons.KEYBOARD_ARROW_UP,
                        icon_color=TEXTO,
                        disabled=posicion == 0,
                        on_click=lambda e: mover(cat, -1),
                    ),
                    ft.IconButton(
                        ft.Icons.KEYBOARD_ARROW_DOWN,
                        icon_color=TEXTO,
                        disabled=posicion == len(categorias) - 1,
                        on_click=lambda e: mover(cat, 1),
                    ),
                ],
                spacing=0,
            )
        else:
            ui["campo"] = ft.TextField(
                value=numero_a_texto(p["total"]),
                hint_text="0,00",
                suffix="€",
                keyboard_type=ft.KeyboardType.TEXT,
                **CAMPO_DINERO,
                width=110,
                on_change=lambda e: cambio_presupuesto(e, cat, ui),
                **{**ESTILO_CAMPO, "fill_color": CAJA},
            )
            derecha = ft.Row(
                [
                    ui["campo"],
                    ft.IconButton(
                        ft.Icons.KEYBOARD_ARROW_UP if abierta else ft.Icons.KEYBOARD_ARROW_DOWN,
                        icon_color=TEXTO_SUAVE,
                        tooltip="Desglosar",
                        on_click=lambda e: alternar_desglose(cat),
                    ),
                ],
                spacing=0,
            )

        partes = [
            ft.Row(
                [
                    ft.Container(
                        content=ft.Row(
                            [
                                cuadro_icono(cat),
                                ft.Text(cat["nombre"], size=15, color=TEXTO, expand=True),
                            ],
                            spacing=12,
                        ),
                        on_click=lambda e: abrir_editor(cat),
                        expand=True,
                    ),
                    derecha,
                ],
                spacing=4,
            ),
        ]
        if abierta and not estado["ordenando"]:
            conceptos = p["desglose"]
            partes += [
                fila_concepto(cat, c, ui, i == len(conceptos) - 1)
                for i, c in enumerate(conceptos)
            ]
            partes.append(
                ft.TextButton(
                    content=ft.Text("+ Añadir concepto", size=13, color=ACENTO),
                    on_click=lambda e: anadir_concepto(cat),
                )
            )
        partes.append(ft.Row([ui["texto"], ui["boton"]], spacing=4, wrap=True))

        return ft.Container(
            content=ft.Column(partes, spacing=6),
            bgcolor=TARJETA,
            border_radius=16,
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        )

    def pintar_categorias_presupuesto():
        if categorias:
            lista_categorias.controls = [
                fila_categoria(cat, i) for i, cat in enumerate(categorias)
            ]
        else:
            lista_categorias.controls = [
                ft.Text("Aún no tienes categorías. ¡Crea la primera!", color=TEXTO_SUAVE)
            ]

    def confirmar(titulo_texto, mensaje, boton_texto, al_aceptar):
        def aceptar(e):
            page.pop_dialog()
            al_aceptar()

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text(titulo_texto, size=18, color=TEXTO),
                content=ft.Text(mensaje, color=TEXTO),
                actions=[
                    ft.TextButton(content=ft.Text("Cancelar", color=TEXTO_SUAVE),
                                  on_click=lambda e: page.pop_dialog()),
                    ft.TextButton(content=ft.Text(boton_texto, color=ACENTO), on_click=aceptar),
                ],
                bgcolor=ajustes["fondo"],
                shape=ft.RoundedRectangleBorder(radius=24),
            )
        )

    def copiar_mes_anterior(e):
        actual = estado["mes"]
        anteriores = [k for k in meses if k < actual and mes_tiene_registro(k)]
        if not anteriores:
            avisar("No hay ningún mes anterior con presupuesto para copiar.")
            return
        origen = max(anteriores)

        def copiar():
            meses[actual] = {
                "ingreso": meses[origen]["ingreso"],
                "presupuestos": copy.deepcopy(meses[origen]["presupuestos"]),
            }
            refrescar_todo()
            avisar(f"Presupuesto de {nombre_mes(origen)} copiado.")

        confirmar(
            "¿Copiar el mes anterior?",
            f"Se copiarán el ingreso y el presupuesto de {nombre_mes(origen)} en "
            f"{nombre_mes(actual)}, sustituyendo lo que tengas ahora. Los gastos no se tocan.",
            "Copiar",
            copiar,
        )

    def vaciar_mes(e):
        actual = estado["mes"]

        def vaciar():
            meses[actual] = mes_vacio()
            refrescar_todo()

        confirmar(
            "¿Vaciar este mes?",
            f"Se borrarán el ingreso y el presupuesto de {nombre_mes(actual)}. "
            "Los gastos y los demás meses no se tocan.",
            "Vaciar",
            vaciar,
        )

    campo_ingreso = ft.TextField(
        hint_text="0,00",
        suffix="€",
        keyboard_type=ft.KeyboardType.TEXT,
        **CAMPO_DINERO,
        on_change=cambio_ingreso,
        **ESTILO_CAMPO,
    )

    boton_ordenar = ft.TextButton(
        content=ft.Text("Ordenar", color=ACENTO), on_click=alternar_orden
    )

    vista_presupuesto = ft.Column(
        [
            cabecera("Presupuesto"),
            texto_ingreso,
            campo_ingreso,
            ft.Container(
                content=ft.Column([subtitulo("Sin asignar"), sin_asignar, explicacion], spacing=2),
                bgcolor=CAJA,
                border_radius=20,
                padding=16,
                width=float("inf"),
            ),
            ft.Row(
                [
                    ft.TextButton(
                        content=ft.Text("Copiar mes anterior", size=13, color=ACENTO),
                        icon=ft.Icons.CONTENT_COPY,
                        on_click=copiar_mes_anterior,
                    ),
                    ft.TextButton(
                        content=ft.Text("Vaciar este mes", size=13, color=TEXTO_SUAVE),
                        icon=ft.Icons.DELETE_OUTLINE,
                        on_click=vaciar_mes,
                    ),
                ],
                wrap=True,
            ),
            ft.Row(
                [subtitulo("Tus categorías"), boton_ordenar],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Text(
                "Toca una categoría para cambiar su nombre, color o icono. "
                "Con la flecha ⌄ puedes desglosarla en conceptos.",
                size=12,
                color=TEXTO_SUAVE,
            ),
            lista_categorias,
            ft.OutlinedButton(
                content=ft.Text("+  Añadir categoría", color=TEXTO),
                on_click=lambda e: abrir_editor(),
                height=46,
                width=float("inf"),
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=14),
                    side=ft.BorderSide(1, ACENTO),
                ),
            ),
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # =====================================================================
    # PESTAÑA 2: GASTOS
    # =====================================================================
    campo_concepto = ft.TextField(hint_text="¿En qué has gastado?", **ESTILO_CAMPO)
    campo_cantidad = ft.TextField(
        hint_text="0,00",
        suffix="€",
        keyboard_type=ft.KeyboardType.TEXT,
        **CAMPO_DINERO,
        width=120,
        on_change=lambda e: limpiar_dinero(e.control),
        **ESTILO_CAMPO,
    )
    selector = ft.Row(wrap=True, spacing=8, run_spacing=8)
    selector_sub = ft.Row(wrap=True, spacing=6, run_spacing=6)
    texto_fecha = ft.Text("", size=13, color=TEXTO)
    aviso = ft.Text("", size=12, color=ROJO)
    total_mes = ft.Text("", size=14, color=TEXTO_SUAVE)

    def pintar_selector():
        if not categorias:
            selector.controls = [
                ft.Text("Crea una categoría en Presupuesto", size=13, color=TEXTO_SUAVE)
            ]
            selector_sub.controls = []
            return
        if buscar_categoria(estado["cat_elegida"]) is None:
            estado["cat_elegida"] = categorias[0]["id"]
        selector.controls = [
            ft.Container(
                content=ft.Text(cat["nombre"], size=13, color=TEXTO),
                bgcolor=cat["color"] if cat["id"] == estado["cat_elegida"] else TARJETA,
                border=ft.Border.all(1, cat["color"]),
                border_radius=20,
                padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                on_click=lambda e, i=cat["id"]: elegir_categoria(i),
            )
            for cat in categorias
        ]
        # Conceptos del desglose de la categoría elegida (opcional)
        cat = buscar_categoria(estado["cat_elegida"])
        nombres = [d["nombre"] for d in presupuesto_de(cat)["desglose"] if d["nombre"]]
        if estado["sub_elegido"] not in nombres:
            estado["sub_elegido"] = None
        selector_sub.controls = (
            [ft.Text("Concepto:", size=12, color=TEXTO_SUAVE)]
            + [
                ft.Container(
                    content=ft.Text(n, size=12, color=TEXTO),
                    bgcolor=cat["color"] if n == estado["sub_elegido"] else TARJETA,
                    border=ft.Border.all(1, cat["color"]),
                    border_radius=16,
                    padding=ft.Padding.symmetric(horizontal=10, vertical=5),
                    on_click=lambda e, n=n: elegir_sub(n),
                )
                for n in nombres
            ]
            if nombres
            else []
        )

    def elegir_categoria(cat_id):
        estado["cat_elegida"] = cat_id
        estado["sub_elegido"] = None
        pintar_selector()
        page.update()
        guardar_datos()

    def elegir_sub(nombre):
        estado["sub_elegido"] = None if estado["sub_elegido"] == nombre else nombre
        pintar_selector()
        page.update()

    def pintar_fecha():
        f = estado["fecha_nuevo"] or fecha_por_defecto()
        texto_fecha.value = f"{f.day} {MESES_CORTOS[f.month - 1].lower()}"

    def abrir_fecha(e):
        anio, mes = partes_mes(estado["mes"])
        ultimo_dia = calendar.monthrange(anio, mes)[1]

        def elegida(ev):
            if ev.control.value:
                estado["fecha_nuevo"] = ev.control.value.date()
                pintar_fecha()
                page.update()

        page.show_dialog(
            ft.DatePicker(
                first_date=datetime(anio, mes, 1),
                last_date=datetime(anio, mes, ultimo_dia),
                value=datetime.combine(estado["fecha_nuevo"] or fecha_por_defecto(),
                                       datetime.min.time()),
                help_text="Fecha del gasto",
                cancel_text="Cancelar",
                confirm_text="Aceptar",
                on_change=elegida,
            )
        )

    def anadir(e):
        cat = buscar_categoria(estado["cat_elegida"])
        cantidad = a_numero(campo_cantidad.value)
        if cat is None:
            aviso.value = "Primero crea una categoría en Presupuesto"
        elif cantidad == 0:
            aviso.value = "Escribe una cantidad válida"
        else:
            sub = estado["sub_elegido"]
            gastos.insert(
                0,
                {
                    "concepto": (campo_concepto.value or "").strip() or sub or cat["nombre"],
                    "cantidad": cantidad,
                    "cat_id": cat["id"],
                    "fecha": estado["fecha_nuevo"] or fecha_por_defecto(),
                    "sub": sub,
                },
            )
            campo_concepto.value = ""
            campo_cantidad.value = ""
            aviso.value = ""
            pintar_gastos()
            guardar_datos()
        page.update()

    formulario = ft.Container(
        content=ft.Column(
            [
                ft.Row([ft.Container(campo_concepto, expand=True), campo_cantidad]),
                selector,
                selector_sub,
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Row(
                                [ft.Icon(ft.Icons.CALENDAR_MONTH, size=16, color=TEXTO),
                                 texto_fecha],
                                spacing=6,
                                tight=True,
                            ),
                            bgcolor=TARJETA,
                            border_radius=20,
                            padding=ft.Padding.symmetric(horizontal=12, vertical=7),
                            on_click=abrir_fecha,
                        ),
                        aviso,
                    ],
                    spacing=10,
                ),
                ft.Button(
                    content=ft.Text("Añadir gasto", size=15, weight=ft.FontWeight.W_500),
                    on_click=anadir,
                    bgcolor=ACENTO,
                    color="white",
                    height=48,
                    width=float("inf"),
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14), elevation=0),
                ),
            ],
            spacing=12,
        ),
        bgcolor=CAJA,
        border_radius=20,
        padding=16,
    )

    selector_vista = ft.Row(spacing=8)
    calendario_gastos = ft.Column(spacing=6)
    lista_gastos = ft.Column(spacing=10)

    def cambiar_vista(vista):
        estado["vista_gastos"] = vista
        estado["dia"] = None
        pintar_gastos()
        page.update()

    def elegir_dia(dia):
        estado["dia"] = None if estado["dia"] == dia else dia
        pintar_gastos()
        page.update()

    def borrar_gasto(gasto):
        gastos.remove(gasto)
        pintar_gastos()
        page.update()
        guardar_datos()

    def fila_gasto(gasto):
        cat = buscar_categoria(gasto["cat_id"]) or SIN_CATEGORIA
        detalle = cat["nombre"]
        if gasto.get("sub") and gasto["sub"] != gasto["concepto"]:
            detalle += f' · {gasto["sub"]}'
        return ft.Container(
            content=ft.Row(
                [
                    cuadro_icono(cat, 40),
                    ft.Column(
                        [
                            ft.Text(gasto["concepto"], size=15, color=TEXTO),
                            ft.Text(
                                f'{detalle} · {gasto["fecha"]:%d/%m}',
                                size=12,
                                color=TEXTO_SUAVE,
                            ),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.Text(euros(gasto["cantidad"]), size=15, color=TEXTO),
                    ft.IconButton(
                        ft.Icons.CLOSE,
                        icon_size=16,
                        icon_color=TEXTO_SUAVE,
                        on_click=lambda e: borrar_gasto(gasto),
                    ),
                ],
                spacing=12,
            ),
            bgcolor=TARJETA,
            border_radius=16,
            padding=ft.Padding.only(left=12, top=10, bottom=10, right=4),
        )

    def pintar_calendario(del_mes):
        anio, mes = partes_mes(estado["mes"])
        por_dia = {}
        for g in del_mes:
            por_dia[g["fecha"].day] = por_dia.get(g["fecha"].day, 0) + g["cantidad"]
        filas = [
            ft.Row(
                [ft.Text(d, size=11, color=TEXTO_SUAVE, text_align=ft.TextAlign.CENTER,
                         expand=True) for d in DIAS_SEMANA],
                spacing=4,
            )
        ]
        for semana in calendar.Calendar(firstweekday=0).monthdayscalendar(anio, mes):
            celdas = []
            for dia in semana:
                if dia == 0:
                    celdas.append(ft.Container(expand=True, height=50))
                    continue
                total = por_dia.get(dia, 0)
                elegido = estado["dia"] == dia
                es_hoy = date(anio, mes, dia) == hoy
                celdas.append(
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(str(dia), size=13, color=TEXTO,
                                        weight=ft.FontWeight.BOLD if es_hoy else None),
                                ft.Text(f"{total:.0f}€" if total else "", size=9,
                                        color=TEXTO),
                            ],
                            spacing=0,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                        bgcolor=ACENTO_CLARO if total else TARJETA,
                        border=ft.Border.all(2, ACENTO) if elegido
                        else (ft.Border.all(1, TEXTO_SUAVE) if es_hoy else None),
                        border_radius=10,
                        height=50,
                        expand=True,
                        alignment=ft.Alignment.CENTER,
                        on_click=lambda e, d=dia: elegir_dia(d),
                    )
                )
            filas.append(ft.Row(celdas, spacing=4))
        calendario_gastos.controls = filas

    def pintar_gastos():
        del_mes = sorted(gastos_del_mes(), key=lambda g: g["fecha"], reverse=True)
        nombre = nombre_mes(estado["mes"], con_anio=False).lower()
        total_mes.value = f"Total de {nombre}: {euros(sum(g['cantidad'] for g in del_mes))}"

        vista = estado["vista_gastos"]
        selector_vista.controls = [
            ft.Container(
                content=ft.Row([ft.Icon(icono, size=16, color=TEXTO),
                                ft.Text(texto, size=13, color=TEXTO)], spacing=4, tight=True),
                bgcolor=ACENTO_CLARO if vista == clave else TARJETA,
                border_radius=20,
                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                on_click=lambda e, c=clave: cambiar_vista(c),
            )
            for clave, texto, icono in [
                ("lista", "Lista", ft.Icons.VIEW_LIST),
                ("calendario", "Calendario", ft.Icons.CALENDAR_MONTH),
            ]
        ]

        calendario_gastos.visible = vista == "calendario"
        if vista == "calendario":
            pintar_calendario(del_mes)
        mostrar = del_mes
        if vista == "calendario" and estado["dia"]:
            mostrar = [g for g in del_mes if g["fecha"].day == estado["dia"]]

        if mostrar:
            lista_gastos.controls = [fila_gasto(g) for g in mostrar]
        else:
            lista_gastos.controls = [
                ft.Container(
                    content=ft.Text(
                        "No hay gastos este día" if estado["dia"]
                        else f"Aún no hay gastos en {nombre}. 🌱",
                        color=TEXTO_SUAVE,
                    ),
                    alignment=ft.Alignment.CENTER,
                    padding=30,
                )
            ]

    vista_gastos = ft.Column(
        [
            cabecera("Gastos"),
            total_mes,
            formulario,
            ft.Row(
                [subtitulo("Gastos del mes"), selector_vista],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            calendario_gastos,
            lista_gastos,
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # =====================================================================
    # PESTAÑA 3: RESUMEN
    # =====================================================================
    resumen_col = ft.Column(spacing=16)

    def tarjeta_dato(etiqueta, valor, color):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(etiqueta, size=12, color=TEXTO_SUAVE),
                    ft.Text(valor, size=15, weight=ft.FontWeight.W_500, color=color),
                ],
                spacing=2,
            ),
            bgcolor=TARJETA,
            border_radius=16,
            padding=12,
            expand=True,
        )

    def fila_sub_resumen(cat, nombre, gastado, limite):
        progreso = min(gastado / limite, 1) if limite else 0
        pasado = limite and gastado > limite
        return ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(nombre, size=13, color=TEXTO, expand=True),
                        ft.Text(
                            f"{euros(gastado)} / {euros(limite)}" if limite else euros(gastado),
                            size=12,
                            color=ROJO if pasado else TEXTO_SUAVE,
                        ),
                    ]
                ),
                ft.ProgressBar(
                    value=progreso,
                    color=ROJO if pasado else cat["color"],
                    bgcolor=CAJA,
                    bar_height=5,
                    border_radius=5,
                ),
            ],
            spacing=4,
        )

    def fila_resumen(cat, gastado, limite, desglose=(), gastos_cat=()):
        if limite > 0:
            progreso = min(gastado / limite, 1)
            restante = limite - gastado
            if restante >= 0:
                detalle = ft.Text(f"Te quedan {euros(restante)}", size=12, color=TEXTO_SUAVE)
            else:
                detalle = ft.Text(f"Te has pasado {euros(-restante)}", size=12, color=ROJO)
            cifras = f"{euros(gastado)} / {euros(limite)}"
        else:
            progreso = 0
            detalle = ft.Text("Sin presupuesto asignado", size=12, color=TEXTO_SUAVE)
            cifras = euros(gastado)

        partes = [
            ft.Row(
                [
                    cuadro_icono(cat, 32),
                    ft.Text(cat["nombre"], size=15, color=TEXTO, expand=True),
                    ft.Text(cifras, size=13, color=TEXTO),
                ],
                spacing=10,
            ),
            ft.ProgressBar(
                value=progreso,
                color=ROJO if limite and gastado > limite else cat["color"],
                bgcolor=CAJA,
                bar_height=8,
                border_radius=8,
            ),
            detalle,
        ]
        conceptos = [d for d in desglose if d["nombre"]]
        if conceptos:
            sub_filas = []
            for d in conceptos:
                gastado_sub = sum(g["cantidad"] for g in gastos_cat if g.get("sub") == d["nombre"])
                sub_filas.append(fila_sub_resumen(cat, d["nombre"], gastado_sub, d["cantidad"]))
            sin_concepto = sum(g["cantidad"] for g in gastos_cat
                               if g.get("sub") not in {d["nombre"] for d in conceptos})
            if sin_concepto:
                sub_filas.append(fila_sub_resumen(cat, "Otros", sin_concepto, 0))
            partes.append(
                ft.Container(
                    content=ft.Column(sub_filas, spacing=10),
                    padding=ft.Padding.only(left=42, top=4),
                )
            )

        return ft.Container(
            content=ft.Column(partes, spacing=8),
            bgcolor=TARJETA,
            border_radius=16,
            padding=14,
        )

    def pintar_resumen():
        del_mes = gastos_del_mes()
        mes = datos_mes()
        ingreso = mes["ingreso"]
        gastado = sum(g["cantidad"] for g in del_mes)
        asignado = sum(presupuesto_de(c)["total"] for c in categorias)
        disponible = ingreso - gastado
        nombre = nombre_mes(estado["mes"], con_anio=False).lower()

        resumen_col.controls = [
            subtitulo(f"Te queda en {nombre}"),
            ft.Text(
                euros(disponible),
                size=40,
                weight=ft.FontWeight.W_300,
                color=TEXTO if disponible >= 0 else ROJO,
            ),
        ]
        if ingreso == 0:
            resumen_col.controls.append(
                ft.Container(
                    content=ft.Text(
                        "Empieza en la pestaña Presupuesto: pon tu ingreso de este mes "
                        "y reparte cuánto quieres gastar en cada cosa.",
                        size=13,
                        color=TEXTO,
                    ),
                    bgcolor=ACENTO_CLARO,
                    border_radius=14,
                    padding=12,
                )
            )
        resumen_col.controls += [
            ft.Row(
                [
                    tarjeta_dato("Ingreso", euros(ingreso), TEXTO),
                    tarjeta_dato("Gastado", euros(gastado), TEXTO),
                    tarjeta_dato(
                        "Sin asignar",
                        euros(ingreso - asignado),
                        VERDE if ingreso - asignado >= 0 else ROJO,
                    ),
                ],
                spacing=8,
            ),
            subtitulo("Por categoría"),
        ]
        for cat in categorias:
            p = presupuesto_de(cat)
            gastos_cat = [g for g in del_mes if g["cat_id"] == cat["id"]]
            resumen_col.controls.append(
                fila_resumen(cat, sum(g["cantidad"] for g in gastos_cat), p["total"],
                             p["desglose"], gastos_cat)
            )

        huerfanos = sum(g["cantidad"] for g in del_mes if buscar_categoria(g["cat_id"]) is None)
        if huerfanos > 0:
            resumen_col.controls.append(fila_resumen(SIN_CATEGORIA, huerfanos, 0))

    vista_resumen = ft.Column(
        [cabecera("Resumen"), resumen_col], spacing=12, scroll=ft.ScrollMode.AUTO, expand=True
    )

    # =====================================================================
    # PESTAÑA 4: AJUSTES (apariencia)
    # =====================================================================
    opciones_fuente = ft.Column(spacing=8)
    opciones_fondo = ft.Row(wrap=True, spacing=10, run_spacing=10)
    opciones_titulo = ft.Row(wrap=True, spacing=10, run_spacing=10)
    degradado_fondo = crear_selector_degradado(page, lambda c: cambiar_ajuste("fondo", c))
    degradado_titulo = crear_selector_degradado(
        page, lambda c: cambiar_ajuste("color_titulos", c)
    )

    def alternar(selector):
        selector.visible = not selector.visible
        page.update()

    def circulo_color(color, elegido, al_tocar, borde_claro=False):
        return ft.Container(
            width=38,
            height=38,
            bgcolor=color,
            border_radius=19,
            border=ft.Border.all(
                3 if elegido else 1,
                TEXTO if elegido else ("#DDDDDD" if borde_claro else color),
            ),
            on_click=al_tocar,
        )

    def pintar_ajustes():
        opciones_fuente.controls = []
        for nombre in [None, *FUENTES]:
            elegida = nombre == ajustes["fuente"]
            opciones_fuente.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Text("Aa", size=22, font_family=nombre, color=ajustes["color_titulos"]),
                            ft.Text(
                                nombre or "Predeterminada",
                                size=15,
                                font_family=nombre,
                                color=TEXTO,
                                expand=True,
                            ),
                            ft.Icon(ft.Icons.CHECK_CIRCLE, color=ACENTO, size=20, visible=elegida),
                        ],
                        spacing=14,
                    ),
                    bgcolor=ACENTO_CLARO if elegida else TARJETA,
                    border_radius=14,
                    padding=ft.Padding.symmetric(horizontal=14, vertical=10),
                    on_click=lambda e, n=nombre: cambiar_ajuste("fuente", n),
                )
            )
        opciones_fondo.controls = [
            circulo_color(
                c,
                c == ajustes["fondo"],
                lambda e, c=c: cambiar_ajuste("fondo", c),
                borde_claro=True,
            )
            for c in FONDOS
        ]
        opciones_fondo.controls.append(
            boton_arcoiris(ajustes["fondo"] not in FONDOS, lambda e: alternar(degradado_fondo))
        )
        opciones_titulo.controls = [
            circulo_color(
                c, c == ajustes["color_titulos"], lambda e, c=c: cambiar_ajuste("color_titulos", c)
            )
            for c in COLORES_TITULO
        ]
        opciones_titulo.controls.append(
            boton_arcoiris(
                ajustes["color_titulos"] not in COLORES_TITULO,
                lambda e: alternar(degradado_titulo),
            )
        )

    def aplicar_apariencia():
        page.theme = ft.Theme(color_scheme_seed=ACENTO, font_family=ajustes["fuente"])
        page.bgcolor = ajustes["fondo"]
        for t in titulos:
            t.color = ajustes["color_titulos"]

    def cambiar_ajuste(clave, valor):
        ajustes[clave] = valor
        aplicar_apariencia()
        pintar_ajustes()
        page.update()
        guardar_datos()

    def restablecer(e):
        ajustes.update(fuente=None, fondo=FONDO, color_titulos=TEXTO)
        aplicar_apariencia()
        pintar_ajustes()
        page.update()
        guardar_datos()

    def borrar_todo(e):
        def confirmar(e):
            categorias.clear()
            gastos.clear()
            meses.clear()
            estado.update(cat_elegida=None, dia=None, fecha_nuevo=None, sub_elegido=None)
            page.pop_dialog()
            refrescar_todo()

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("¿Borrar todos los datos?", size=18, color=TEXTO),
                content=ft.Text(
                    "Se borrarán tus categorías, los presupuestos de todos los meses "
                    "y todos tus gastos. No se puede deshacer. La apariencia se mantiene.",
                    color=TEXTO,
                ),
                actions=[
                    ft.TextButton(
                        content=ft.Text("Cancelar", color=TEXTO_SUAVE),
                        on_click=lambda e: page.pop_dialog(),
                    ),
                    ft.TextButton(content=ft.Text("Borrar todo", color=ROJO), on_click=confirmar),
                ],
                bgcolor=ajustes["fondo"],
                shape=ft.RoundedRectangleBorder(radius=24),
            )
        )

    # ---------- Copia de seguridad ----------
    selector_archivos = ft.FilePicker()
    portapapeles = ft.Clipboard()
    texto_ultima_copia = ft.Text("", size=12, color=TEXTO_SUAVE)

    def avisar(mensaje):
        page.show_dialog(ft.SnackBar(content=ft.Text(mensaje), duration=3000))

    def pintar_ultima_copia():
        if estado["ultima_copia"]:
            f = date.fromisoformat(estado["ultima_copia"])
            texto_ultima_copia.value = f"Última copia: {f.day} {MESES_CORTOS[f.month - 1].lower()} {f.year}"
        else:
            texto_ultima_copia.value = "Aún no has hecho ninguna copia"

    def marcar_copia():
        estado["ultima_copia"] = date.today().isoformat()
        pintar_ultima_copia()
        page.update()
        guardar_datos()

    async def guardar_copia_archivo(e):
        try:
            await selector_archivos.save_file(
                file_name=f"budget-coquette-copia-{date.today().isoformat()}.json",
                src_bytes=datos_a_texto().encode("utf-8"),
            )
            marcar_copia()
            avisar("Copia guardada. En el iPhone la encontrarás en la app Archivos → Descargas.")
        except Exception as error:
            avisar(f"No se pudo guardar el archivo: {error}")

    async def copiar_copia(e):
        try:
            await portapapeles.set(datos_a_texto())
            marcar_copia()
            avisar("Copia copiada. Pégala en una nota (por ejemplo, en la app Notas) para guardarla.")
        except Exception as error:
            avisar(f"No se pudo copiar: {error}")

    def es_copia_valida(texto):
        try:
            datos = json.loads(texto)
            return isinstance(datos, dict) and "categorias" in datos and "gastos" in datos
        except Exception:
            return False

    def confirmar_restaurar(texto):
        def restaurar(e):
            texto_a_datos(texto)
            estado["abiertas"] = set()
            aplicar_apariencia()
            pintar_ajustes()
            pintar_ultima_copia()
            page.pop_dialog()
            refrescar_todo()
            avisar("¡Copia restaurada!")

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("¿Restaurar esta copia?", size=18, color=TEXTO),
                content=ft.Text(
                    "Los datos que tienes ahora en la app se sustituirán por los de la copia.",
                    color=TEXTO,
                ),
                actions=[
                    ft.TextButton(content=ft.Text("Cancelar", color=TEXTO_SUAVE),
                                  on_click=lambda e: page.pop_dialog()),
                    ft.TextButton(content=ft.Text("Restaurar", color=ACENTO), on_click=restaurar),
                ],
                bgcolor=ajustes["fondo"],
                shape=ft.RoundedRectangleBorder(radius=24),
            )
        )

    async def restaurar_desde_archivo(e):
        try:
            archivos = await selector_archivos.pick_files(
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["json"],
                with_data=True,
            )
        except Exception as error:
            avisar(f"No se pudo abrir el archivo: {error}")
            return
        if not archivos or not archivos[0].bytes:
            return
        texto = bytes(archivos[0].bytes).decode("utf-8", errors="replace")
        if es_copia_valida(texto):
            confirmar_restaurar(texto)
        else:
            avisar("Ese archivo no es una copia de Budget Coquette.")

    def restaurar_pegando(e):
        campo = ft.TextField(
            hint_text="Pega aquí el texto de tu copia",
            multiline=True,
            min_lines=4,
            max_lines=8,
            **{**ESTILO_CAMPO, "fill_color": CAJA, "text_size": 12},
        )
        error = ft.Text("", size=12, color=ROJO)

        def continuar(ev):
            texto = (campo.value or "").strip()
            if not es_copia_valida(texto):
                error.value = "Ese texto no es una copia válida. Cópialo entero, de { a }."
                page.update()
                return
            page.pop_dialog()
            confirmar_restaurar(texto)

        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Pegar copia", size=18, color=TEXTO),
                content=ft.Column([campo, error], tight=True, width=320),
                actions=[
                    ft.TextButton(content=ft.Text("Cancelar", color=TEXTO_SUAVE),
                                  on_click=lambda e: page.pop_dialog()),
                    ft.TextButton(content=ft.Text("Continuar", color=ACENTO), on_click=continuar),
                ],
                bgcolor=ajustes["fondo"],
                shape=ft.RoundedRectangleBorder(radius=24),
            )
        )

    def boton_copia(texto, icono, al_tocar):
        return ft.Container(
            content=ft.Row(
                [ft.Icon(icono, size=18, color=TEXTO), ft.Text(texto, size=14, color=TEXTO)],
                spacing=10,
            ),
            bgcolor=TARJETA,
            border_radius=14,
            padding=ft.Padding.symmetric(horizontal=14, vertical=12),
            on_click=al_tocar,
        )

    seccion_copia = ft.Column(
        [
            subtitulo("Copia de seguridad"),
            ft.Text(
                "Tus datos solo están guardados en este móvil. Haz una copia de vez en "
                "cuando por si lo cambias o se borran.",
                size=12,
                color=TEXTO_SUAVE,
            ),
            texto_ultima_copia,
            boton_copia("Guardar copia en un archivo", ft.Icons.DOWNLOAD, guardar_copia_archivo),
            boton_copia("Copiar copia (para pegarla en Notas)", ft.Icons.CONTENT_COPY, copiar_copia),
            boton_copia("Restaurar desde un archivo", ft.Icons.UPLOAD_FILE, restaurar_desde_archivo),
            boton_copia("Restaurar pegando el texto", ft.Icons.CONTENT_PASTE, restaurar_pegando),
        ],
        spacing=10,
    )

    vista_ajustes = ft.Column(
        [
            titulo("Ajustes"),
            subtitulo("Tipografía"),
            opciones_fuente,
            subtitulo("Color de fondo"),
            opciones_fondo,
            degradado_fondo,
            subtitulo("Color de los títulos"),
            opciones_titulo,
            degradado_titulo,
            seccion_copia,
            ft.TextButton(
                content=ft.Text("Restablecer apariencia", color=TEXTO_SUAVE),
                on_click=restablecer,
            ),
            ft.TextButton(
                content=ft.Text("Borrar todos mis datos", color=ROJO),
                on_click=borrar_todo,
            ),
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # =====================================================================
    # NAVEGACIÓN INFERIOR
    # =====================================================================
    vistas = [vista_presupuesto, vista_gastos, vista_resumen, vista_ajustes]
    contenido = ft.Container(content=vista_presupuesto, expand=True)

    def cambiar_pestana(e):
        indice = e.control.selected_index
        if indice == 2:
            pintar_resumen()
        contenido.content = vistas[indice]
        page.update()

    barra_navegacion = ft.NavigationBar(
        destinations=[
            ft.NavigationBarDestination(
                icon=ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED,
                selected_icon=ft.Icons.ACCOUNT_BALANCE_WALLET,
                label="Presupuesto",
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.RECEIPT_LONG_OUTLINED,
                selected_icon=ft.Icons.RECEIPT_LONG,
                label="Gastos",
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.PIE_CHART_OUTLINE,
                selected_icon=ft.Icons.PIE_CHART,
                label="Resumen",
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.SETTINGS_OUTLINED,
                selected_icon=ft.Icons.SETTINGS,
                label="Ajustes",
            ),
        ],
        selected_index=0,
        on_change=cambiar_pestana,
        bgcolor=TARJETA,
        indicator_color=ACENTO_CLARO,
        elevation=0,
    )

    # ---------- Cargar lo guardado la última vez ----------
    try:
        guardado = await preferencias.get(CLAVE_GUARDADO)
        if guardado:
            texto_a_datos(guardado)
    except Exception as error:
        print("No se pudieron cargar los datos guardados:", error)

    aplicar_apariencia()
    pintar_ajustes()
    pintar_ultima_copia()
    page.add(
        ft.Column(
            [
                ft.Container(
                    ft.SafeArea(contenido, expand=True),
                    padding=ft.Padding.only(left=20, top=20, right=20),
                    expand=True,
                ),
                barra_navegacion,
                ft.Container(height=ESPACIO_SELLO, bgcolor=TARJETA),
            ],
            spacing=0,
            expand=True,
        )
    )
    refrescar_todo()


ft.run(main)
