# 🤖 FB PostBot

Esto es un bot en consola desarrollado en Python que permite automatizar la publicación de imágenes y texto en múltiples grupos de Facebook.

El diferencial es su **Sistema de Inicios de Sesión Nativo**. No se necesitan extensiones. La propia aplicación se dará cuenta cuando te falte iniciar sesión, abrirá Facebook, esperará a que tú mismo lo hagas de manera nativa (sin consola), y se guardará tu cuenta en un archivo local.

---

## 🛠️ Tecnologías Utilizadas

-   **Python 3**: Lenguaje de programación base del script.
-   **Playwright**: Librería de automatización web. Permite levantar un navegador (Chromium), interactuar con él simulando clics de un usuario real, e interceptar y guardar de manera persistente las sesiones y cookies. ¡El bot navega la web como si fueras tú!
-   **python-dotenv**: Permite gestionar de manera fácil variables globales como tiempos de espera y mensajes mediante un simple bloc de notas.

---

## 📁 Estructura del Proyecto

Antes de empezar, esto es lo que encontrarás dentro de la carpeta del proyecto (`facebook-publicador/`):

```text
facebook-publicador/
│
├── .env.example             # Plantilla de variables. ¡Debes renombrarlo a .env!
├── .gitignore               # Archivo de seguridad para no subir tus contraseñas a GitHub
├── facebook_publisher.py    # El corazón del bot (código fuente en Python)
├── grupos.json.example      # Plantilla de los grupos. ¡Debes renombrarlo a grupos.json!
├── iniciar.bat              # 🚀 El acceso directo que debes hacerle doble clic para empezar todo
├── main.py                  # 🚀 Ejecutor autónomo desde Python (alternativa a iniciar.bat)
├── README.md                # Este manual que estás leyendo
├── requirements.txt         # Lista de dependencias (se instala solo)
├── venv/                    # Entorno virtual aislado (se crea solo)
│
└── images/                  # ¡Aquí debes poner tus fotos! (Ej: zapatillas.jpg)
```
*(Nota: Tras iniciar sesión por primera vez se creará un archivo oculto clave llamado `sesion_facebook.json` conteniendo la sesión de tu cuenta).*

---

## 🚀 Requisitos y Verificación Inicial

1.  **Instalar Python** en tu máquina (recomendado desde la [página oficial](https://www.python.org/downloads/) o la tienda Microsoft de Windows).
    -   *Crucial*: Durante la instalación, **Asegúrate de marcar la casilla "Add Python to PATH"** en la primera ventana.
2.  **Verificar Instalación:**
    Para asegurarte de tener todo listo, abre tu consola en Windows (presiona la tecla Windows, escribe `cmd` y dale Enter) y escribe lo siguiente:
    ```cmd
    python --version
    ```
    Si te responde algo como `Python 3.10.x`, todo está perfecto. Si arroja error, significa que no lo instalaste o te olvidaste de agregarlo al PATH.
3.  Descomprime esta carpeta y ubícate dentro de ella.

---

## ⚙️ Configuración por unica vez

### 1. El archivo de Variables `.env`
Renombra el archivo `.env.example` y ponle de nombre simplemente `.env` (si tu sistema oculta la extensión ignora el ".example"). Dentro podrás ajustar el mensaje principal (`TEXTO_DEFAULT_PUBLICACION`), el título (`TITULO_DEFAULT_PUBLICACION`) y los tiempos de espera.

### 2. Grupos de Destino: `grupos.json`
El bot no es adivino, debes proveerle una lista de *URLs directas a los grupos* donde quieres publicar.
Renombra el archivo `grupos.json.example` a simplemente `grupos.json` (al igual que hiciste con el de variables). Abre este archivo y coloca tus propias URLs de Facebook cuidando estrictamente su estructura:

```json
[
    "https://www.facebook.com/groups/tu-grupo-principal-1",
    "https://www.facebook.com/groups/ventas-y-trueques-7"
]
```

### 3. Tus Productos / Fotos: `images/`
Crea una carpeta llamada `images/` en el directorio de tu proyecto si no existe aún.
Guarda la foto que quieras publicar dentro de la carpeta `images/` (por ejemplo: `mi-tele.jpg`, `coche_rojo.png`).

---

## ▶️ Ejecución y Uso

### Opción A (Recomendado para Usuarios): Ejecución Rápida
¡El uso ahora es muy simple en Windows!
Simplemente haz doble clic en el archivo llamado:
**`iniciar.bat`**
(Si es la primera vez que lo ejecutas, la pantalla negra instalará automáticamente Playwright y las librerías indicadas en el bloque de tecnologías, tardando un par de minutos).

### Opción B: Ejecución Autónoma con Python
Si estás abriendo el proyecto desde tu editor de código (Cursor, VS Code) o Mac/Linux:
Ejecuta directamente el archivo **`main.py`** (dale al botón de iniciar/play). 
Este script de Python cuenta con auto-preparación: chequeará la existencia del entorno virtual y de no existir, lo creará, actualizará las librerías y automáticamente correrá el bot, en un solo clic.

### Opción C: Ejecución Manual
Si prefieres no usar el script `.bat` ni el `main.py` y tienes experiencia con la consola, puedes iniciar el programa creando un entorno virtual y luego instalando las dependencias manualmente una única vez:
```cmd
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python -m playwright install chromium
```
Y luego, para correr el programa siempre que quieras publicas (recuerda activar el venv):
```cmd
venv\Scripts\activate
python facebook_publisher.py
```

### Flujo de Programa una vez iniciado:

1. El bot de Consola negra encenderá.
2. Leerá tus `grupos.json` y listará en la consola tus fotos de la carpeta `images/`.
3. Te pedirá que escribas con el teclado: `1, 2, 3...` para elegir qué imagen publicar.
4. **Si es la primera vez que abres tu perfil o cambiaste de cuenta:**
   - La consola dirá "No hay sesión", abrirá un navegador de Chrome y te llevará a facebook.com.
   - Accede a Facebook poniendo tu Usuario y Contraseña directamente con tu teclado.
   - **⚠️ PASO CRÍTICO:** Si manejas múltiples páginas o perfiles (por ejemplo, posteas como "Página de Tienda" en vez de tu perfil personal), haz clic en tu foto de perfil arriba a la derecha en la web de Facebook y **cambia al perfil correcto AHORA**, antes de continuar.
   - Una vez en la pantalla de inicio correcta, confirma en la consola (presionando 'S'). El sistema dirá _*¡Login Guardado exitosamente!*_ y cerrará para guardarlo. Se creará automáticamente un archivo local para que en el futuro saltees ese paso para siempre.
5. El bot proseguirá iniciando la fase de Auto-publicación secuencial grupo por grupo (hará pausas en medio para no parecer SPAM y no ser baneado).
6. Te entregará un resumen al finalizar la ronda.

---

## 🧹 ¿Quiero cambiar de Cuenta / Borrar los datos?
Si quieres que el bot postee en nombre de otra cuenta, simplemente ve a esta carpeta y **elimina el archivo generado `sesion_facebook.json`**.
A la siguiente vez que des doble click a `iniciar.bat` volverá a pedirte que inicies sesión en Facebook.

---

Desarrollado por Jsoza