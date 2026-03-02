import flet as ft
import certifi
import pymongo
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# ---------------------------------------------------------
# 1. CONFIGURACIÓN DE LA BASE DE DATOS
# ---------------------------------------------------------
def obtener_datos_mongo():
    uri = "mongodb+srv://LogicalDuck:puffle2121@practica1carrillohernan.jtf6hpp.mongodb.net/?appName=Practica1CarrilloHernandez"

    print("--- INICIO DE PRUEBA DE CONEXIÓN ---")
    
    try:
        client = MongoClient(
            uri,
            tls=True,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=5000
        )
        
        client.admin.command('ping')
        print("✅ Conexión a MongoDB Atlas EXITOSA.")
        
        db = client['sample_mflix']
        collection = db['movies']
        
        filtro = {"year": {"$gte": 2000}} 
        proyeccion = {
            "title": 1, 
            "year": 1, 
            "genres": 1, 
            "plot": 1, 
            "imdb.rating": 1, 
            "poster": 1
        }
        
        # Traemos 50 peliculas
        cursor = collection.find(filtro, proyeccion).sort("title", 1).limit(50)
        peliculas_cache = list(cursor)
        
        print(f"✅ Se han cargado {len(peliculas_cache)} películas en memoria.")
        return peliculas_cache, None 

    except Exception as e:
        print(f"❌ Error: {e}")
        return [], str(e)

# ---------------------------------------------------------
# 2. INTERFAZ GRÁFICA (APP)
# ---------------------------------------------------------
def main(page: ft.Page):
    page.title = "Catálogo de Películas"
    page.theme_mode = ft.ThemeMode.DARK
    page.scroll = "auto"
    page.padding = 20

    # Cabecera (Usando Hex para evitar error de colores)
    titulo_app = ft.Text("🎬 Catálogo de Películas", size=30, weight="bold", color="#00FFFF") # Cyan
    estado_msg = ft.Text("Conectando...", color="#FFFF00") # Yellow
    page.add(titulo_app, estado_msg)

    # Carga de datos
    peliculas, error = obtener_datos_mongo()

    if error:
        estado_msg.value = error
        estado_msg.color = "#FF0000" # Red
        page.update()
        return

    estado_msg.value = "Datos cargados. Selecciona una película y presiona 'Ver Detalles'."
    estado_msg.color = "#00FF00" # Green

    # --- CONTROLES DE DETALLE ---
    txt_titulo = ft.Text(size=24, weight="bold")
    txt_anio = ft.Text(size=16, italic=True)
    txt_generos = ft.Text(size=16)
    txt_rating = ft.Text(size=16)
    txt_plot = ft.Text(size=14, text_align="justify")
    
    img_poster = ft.Image(src="", width=200, height=300, fit="contain", visible=False)

    contenedor_detalle = ft.Column(
        visible=False,
        controls=[
            ft.Divider(),
            ft.Row([img_poster, 
                    ft.Column([txt_titulo, txt_anio, txt_generos, txt_rating], expand=True)
                   ], alignment="start"),
            
            # Fondo gris oscuro en HEX
            ft.Container(content=txt_plot, padding=10, bgcolor="#222222", border_radius=10)
        ]
    )

    # --- FUNCIÓN DEL BOTÓN ---
    def evento_boton_ver(e):
        nombre_seleccionado = dropdown.value
        print(f"👉 Botón presionado. Buscando: {nombre_seleccionado}")

        if not nombre_seleccionado:
            estado_msg.value = "⚠️ Por favor selecciona una película primero."
            estado_msg.color = "#FFA500" # Orange
            page.update()
            return

        pelicula_seleccionada = next((p for p in peliculas if p.get("title") == nombre_seleccionado), None)

        if pelicula_seleccionada:
            txt_titulo.value = pelicula_seleccionada.get("title", "Sin título")
            txt_anio.value = f"Año: {pelicula_seleccionada.get('year', 'N/A')}"
            txt_generos.value = f"Géneros: {', '.join(pelicula_seleccionada.get('genres', []))}"
            
            rating = pelicula_seleccionada.get("imdb", {}).get("rating", "N/A")
            txt_rating.value = f"⭐ Rating: {rating}"
            
            txt_plot.value = pelicula_seleccionada.get("plot", "Sin descripción.")
            
            poster_url = pelicula_seleccionada.get("poster")
            if poster_url:
                img_poster.src = poster_url
                img_poster.visible = True
            else:
                img_poster.visible = False
            
            contenedor_detalle.visible = True
            estado_msg.value = "Película mostrada."
            estado_msg.color = "#0000FF" # Blue
            page.update()
        else:
            print("Error lógico: Película no encontrada en lista.")

    # --- CREACIÓN DEL MENÚ Y BOTÓN ---
    opciones = [ft.dropdown.Option(p["title"]) for p in peliculas]
    
    dropdown = ft.Dropdown(
        label="Selecciona una película",
        hint_text="Elige una opción...",
        options=opciones,
        width=400
    )
    
    # ---------------------------------------------------------------
    # SOLUCIÓN DEFINITIVA V2:
    # Usamos ft.Alignment(0, 0) en lugar de ft.alignment.center
    # Usamos Colores HEX
    # ---------------------------------------------------------------
    btn_ver = ft.Container(
        content=ft.Text("Ver Detalles", color="#FFFFFF", weight="bold"),
        on_click=evento_boton_ver,
        bgcolor="#1976D2", # Azul bonito
        padding=10,
        border_radius=5,
        alignment=ft.Alignment(0, 0), # <--- ESTO ES LO QUE FALLABA, AHORA ESTÁ MANUAL
        ink=True,
        width=150
    )

    fila_controles = ft.Row([dropdown, btn_ver], alignment="start")

    page.add(fila_controles, contenedor_detalle)

ft.app(target=main)