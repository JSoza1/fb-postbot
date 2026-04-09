@echo off
:: Oculta la impresión de los comandos ejecutados en la consola.

title FB PostBot
:: Define el título de la ventana del CMD.

color 0B
:: Establece el esquema de colores (0 = Fondo negro, B = Texto celeste).

echo INICIANDO PROGRAMA DE PUBLICACIONES...
:: Imprime el texto visible para el usuario.
echo.
:: Imprime una línea en blanco.

:: Verifica si python está instalado (breve checkout)
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] No se reconoce "python". Asegurate de tener Python instalado y agregado al PATH.
    pause
    exit
)

:: Creación y activación de entorno virtual para aislar dependencias
IF NOT EXIST "venv\Scripts\activate.bat" (
    echo [INFO] Creando entorno virtual venv...
    python -m venv venv
)
call venv\Scripts\activate.bat

:: Verifica si las dependencias estan instaladas en el entorno virtual
:: Por simplicidad, instalamos sigilosamente playwright cada vez que el programa corra, si ya está lo ignora (rápido)
python -m pip show playwright >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [INFO] Instalando dependencias en el entorno virtual por primera vez...
    python -m pip install -q --upgrade pip
    python -m pip install -r requirements.txt
    python -m playwright install chromium
)

:: Iniciamos la consola base
python facebook_publisher.py

:: Desactivamos el entorno
deactivate
