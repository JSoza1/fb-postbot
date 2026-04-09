import os
import json
import time
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# ==============================================================
# 1. CONFIGURATION LOADING
# ==============================================================

# Inicializa y carga las variables de entorno definidas en el archivo .env
load_dotenv()

# Constantes de configuración global
ARCHIVO_SESION = "sesion_facebook.json"
TEXTO_DEFAULT_PUBLICACION = os.getenv("TEXTO_DEFAULT_PUBLICACION", "Hola grupo! Les comparto esta imagen.")
TITULO_DEFAULT_PUBLICACION = os.getenv("TITULO_DEFAULT_PUBLICACION", "Desarrollo web")
TIEMPO_ESPERA_ELEMENTOS_MS = int(os.getenv("TIEMPO_ESPERA_ELEMENTOS_MS", 30000))
MOSTRAR_NAVEGADOR_VISIBLE = os.getenv("MOSTRAR_NAVEGADOR_VISIBLE", "True").lower() in ('true', '1', 't')

CARPETA_IMAGENES = "images"
ARCHIVO_GRUPOS = "grupos.json"

# ==============================================================
# 2. UTILITY AND INITIALIZATION FUNCTIONS
# ==============================================================

def listar_imagenes():
    """
    Verifica la existencia del directorio de imágenes y retorna 
    una lista de los archivos con formatos de imagen válidos.
    """
    if not os.path.exists(CARPETA_IMAGENES):
        os.makedirs(CARPETA_IMAGENES)
        print(f"⚠️ Se creó la carpeta '{CARPETA_IMAGENES}'.")
        return []

    # Se obtienen y filtran los archivos que cumplan con la extensión requerida
    archivos_encontrados = [
        archivo for archivo in os.listdir(CARPETA_IMAGENES) 
        if archivo.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
    ]
    return archivos_encontrados

def solicitar_imagen_al_usuario(imagenes_disponibles):
    """
    Presenta en consola las imágenes disponibles y solicita al usuario
    que elija una mediante ingreso numérico.
    """
    print("\n--- IMÁGENES DISPONIBLES EN LA CARPETA 'images' ---")
    for indice, nombre_imagen in enumerate(imagenes_disponibles):
        print(f"{indice + 1}. {nombre_imagen}")
    
    while True:
        seleccion_usuario = input("\n👉 ¿Qué imagen querés publicar? (Ingresa el número): ")
        if seleccion_usuario.isdigit():
            indice_entero = int(seleccion_usuario) - 1
            if 0 <= indice_entero < len(imagenes_disponibles):
                return imagenes_disponibles[indice_entero]
        print("❌ Selección inválida. Por favor, ingresa el número correspondiente a la imagen.")

def cargar_grupos():
    """
    Lee y valida el archivo JSON de grupos estructurado, 
    retornando la lista de URLs destino.
    """
    if not os.path.exists(ARCHIVO_GRUPOS):
        print(f"❌ No se encontró el archivo '{ARCHIVO_GRUPOS}'.")
        print("Asegúrate de haber renombrado el archivo 'grupos.json.example' a 'grupos.json' y de colocar tus links allí.")
        return []
    
    with open(ARCHIVO_GRUPOS, "r", encoding="utf-8") as archivo_json:
        try:
            return json.load(archivo_json)
        except json.JSONDecodeError:
            print(f"❌ El archivo '{ARCHIVO_GRUPOS}' tiene un formato inválido.")
            return []

def validar_o_crear_sesion():
    """
    Gestiona la sesión persistente de Playwright. Si el archivo de estado
    no existe, permite al usuario autenticarse manualmente en el navegador 
    y guarda las cookies generadas para uso futuro.
    """
    if os.path.exists(ARCHIVO_SESION):
        print("✅ Sesión encontrada (usuario ya logueado).")
        return True
        
    print("\n⚠️ NO SE ENCONTRÓ SESIÓN DE FACEBOOK (Archivos de cookies).")
    print("▶️ Se abrirá una ventana de navegador para que inicies sesión manualmente.")
    print("▶️ Una vez inicies sesión y entres al inicio de Facebook, el programa guardará tu acceso y se cerrará.")
    print("▶️ Esto se guardará en un archivo para que no tengas que hacerlo la próxima vez.")
    input("\nPresiona ENTER cuando estés listo para que se abra el navegador...")
    
    with sync_playwright() as playwright_instance:
        browser = playwright_instance.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.goto("https://www.facebook.com/")
        
        print("\n⏳ ESPERANDO EL LOGIN...")
        print("Por favor, pon tu usuario y contraseña en la ventana de Facebook emergente.")
        print("¡ATENCIÓN! Si manejas varias páginas o perfiles con esta cuenta,")
        print("asegúrate de CAMBIAR al perfil exacto con el que deseas publicar AHORA.")
        print("IMPORTANTE: Vuelve a esta consola SIN CERRAR EL NAVEGADOR cuando lo hayas hecho.")
        
        while True:
            estado_usuario = input("\n[❓] ¿Ya iniciaste sesión y estás viendo la pantalla de inicio? (Escribe 'S' para Confirmar): ").strip().lower()
            
            if estado_usuario == 's':
                try:
                    # Validación básica de la url actual para descartar checkpoint o ventana login local
                    if 'login' in page.url or 'checkpoint' in page.url:
                        print("❌ El sistema detecta que aún sigues en la pantalla de inicio de sesión o te rebotó. Intenta completar el login en el navegador.")
                        continue
                        
                    print("Guardando cookies y datos locales, por favor espera un momento...")
                    page.wait_for_timeout(3000) 
                    
                    # Persistencia de estado de autenticación (cookies y local storage)
                    context.storage_state(path=ARCHIVO_SESION)
                    print("\n✅ ¡LOGIN COMPLETADO Y GUARDADO CON ÉXITO!")
                    print(f"La sesión fue guardada exitosamente en el archivo '{ARCHIVO_SESION}'.")
                    break 
                    
                except Exception as error_guardado:
                    print(f"❌ Hubo un error procesando el guardado: {error_guardado}")
                    return False
            else:
                print("Esperando... Tómate tu tiempo. Vuelve a intentarlo cuando estés en el inicio.")
                
        browser.close()
            
    time.sleep(2)
    return True

# ==============================================================
# 3. CORE AUTOMATION FUNCTIONS
# ==============================================================

def publicar_en_grupo(page, url_grupo, ruta_imagen_absoluta, texto, titulo):
    """
    Ejecuta el flujo de automatización robótico completo para publicación.
    Involucra direccionamiento UI de React, bypass de eventos DOM y subida binaria.
    """
    print(f"\n🚀 Navegando a: {url_grupo}")
    page.goto(url_grupo, wait_until="domcontentloaded")
    
    # Manejo de tiempos dinámicos del DOM de Facebook React
    page.wait_for_timeout(6000)
    
    try:
        print("Buscando el botón para crear publicación...")
        
        # Interacción Inicial: Abrir el modal interactivo de creación de post
        try:
            boton_crear_post = page.locator("span:has-text('Escribe algo'), [aria-label='Escribe un comentario público…'], div[role='button']:has-text('Write something')").first
            boton_crear_post.wait_for(state="visible", timeout=15000) 
            boton_crear_post.click(force=True)
            page.wait_for_timeout(5000) 
        except Exception as error_boton:
            print("❌ No se pudo abrir la caja principal de publicación. Espera agotada o elemento no visible.")
            return False
        
        # Flujo de subida de archivos multimedia interactuando programáticamente con event listener FileChooser de Playwright
        print("Subiendo la imagen...")
        with page.expect_file_chooser() as escuchador_archivos:
            page.locator("[aria-label='Foto/vídeo'], [aria-label='Foto/video'], [aria-label='Photo/video'], div[role='button']:has-text('Foto')").first.click()
        carga_archivo = escuchador_archivos.value
        carga_archivo.set_files(ruta_imagen_absoluta)
        
        print("Escribiendo el mensaje...")
        page.wait_for_timeout(3000) 
        
        # Detección condicional: Campos específicos de grupos compra/venta integrados
        contenedor_titulo = page.locator("textarea[aria-label='Añadir un título'], textarea[aria-label='Add a title']")
        if contenedor_titulo.count() > 0:
            print("Formato Nuevo: Título detectado. Escribiendo título...")
            contenedor_titulo.first.evaluate("elemento => elemento.focus()")
            page.wait_for_timeout(500)
            page.keyboard.type(titulo, delay=50)
            page.wait_for_timeout(1000)
        
        # Interacción principal textual delegada al div contenteditable
        print("Escribiendo el cuerpo principal...")
        cuerpo_texto = page.locator("div[role='textbox'][contenteditable='true']").last
        cuerpo_texto.evaluate("elemento => elemento.focus()")
        page.wait_for_timeout(1000)
        
        # Simulación de eventos Keyboard a bajo nivel para eludir restricciones Anti-Scraping 
        page.keyboard.type(texto, delay=50)
        page.wait_for_timeout(2000)
        
        # Flujo de finalización
        print("Haciendo click en Publicar...")
        boton_publicar = page.locator("div[role='button'][aria-label='Publicar'], div[role='button']:has-text('Publicar'), div[role='button']:has-text('Post')").first
        page.wait_for_timeout(2000) 
        boton_publicar.click()
        
        page.wait_for_timeout(5000)
        print("✅ ¡Publicación exitosa!")
        return True

    except PlaywrightTimeoutError:
        print("❌ Error: No se encontraron los elementos. (O la cuenta fue deslogueada/baneada).")
        return False
    except Exception as error_inesperado:
        print(f"❌ Error inesperado interceptando la estructura DOM: {str(error_inesperado)}")
        return False

# ==============================================================
# 4. ENTRY POINT
# ==============================================================

def proceso_principal():
    """
    Función orquestadora. Gestiona el ciclo de vida de todo el proceso en red: 
    pre-validación de recursos locales, inicialización asíncrona de driver (Playwright),
    ciclo iterativo lógico, y agregación metadatos (reporting final).
    """
    print("=======================================")
    print(" 🤖 FB POSTBOT ")
    print("=======================================\n")
    
    lista_grupos = cargar_grupos()
    if not lista_grupos:
        print("\nPrograma detenido por falta de grupos. Presiona ENTER para salir y configurarlos.")
        input()
        return
        
    lista_imagenes = listar_imagenes()
    if not lista_imagenes:
        print("\nPrograma detenido. Presiona ENTER para salir y agregar imágenes en la carpeta 'images'.")
        input()
        return
    
    estado_login = validar_o_crear_sesion()
    if not estado_login:
        return
        
    print(f"\n✅ Se encontraron {len(lista_grupos)} grupos de destino configurados.")
    
    imagen_seleccionada = solicitar_imagen_al_usuario(lista_imagenes)
    ruta_absoluta = os.path.abspath(os.path.join(CARPETA_IMAGENES, imagen_seleccionada))
    
    print("\nIniciando navegador automatizado...")
    
    # Manejador de contexto (Context Manager) para levantar el proceso de Chrome
    with sync_playwright() as playwright_instance:
        browser = playwright_instance.chromium.launch(headless=not MOSTRAR_NAVEGADOR_VISIBLE)
        
        # Inyección de las cookies autenticadas globales previamente generadas en el disco local
        context = browser.new_context(storage_state=ARCHIVO_SESION)
        page = context.new_page()
        page.set_default_timeout(TIEMPO_ESPERA_ELEMENTOS_MS)
        
        print("\nEmpezando rondas de publicación...\n")
        marcador_resultados = {"exitosos": 0, "fallidos": 0}
        
        for indice_grupo, url_grupo in enumerate(lista_grupos):
            print(f"--- GRUPO {indice_grupo + 1}/{len(lista_grupos)} ---")
            
            exito = publicar_en_grupo(page, url_grupo, ruta_absoluta, TEXTO_DEFAULT_PUBLICACION, TITULO_DEFAULT_PUBLICACION)
            
            if exito:
                marcador_resultados["exitosos"] += 1
            else:
                marcador_resultados["fallidos"] += 1
            
            # Anti-ban / Rate limiting: Pausa artificial entre el procesamiento loteado de cada URL
            if indice_grupo < len(lista_grupos) - 1:
                tiempo_espera = 15
                print(f"⏳ Esperando {tiempo_espera} segundos antes del siguiente grupo para evitar soft-ban...")
                time.sleep(tiempo_espera)
                
        browser.close()
        
        print("\n=======================================")
        print(" RESUMEN FINAL")
        print("=======================================")
        print(f"Grupos exitosos: {marcador_resultados['exitosos']}")
        print(f"Grupos fallidos: {marcador_resultados['fallidos']}")
        print("Programa finalizado.")
        
    print("\nPresiona ENTER para cerrar la consola...")
    input()

if __name__ == "__main__":
    proceso_principal()
