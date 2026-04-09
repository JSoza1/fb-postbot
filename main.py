import os
import sys
import subprocess
import venv

def setup_and_run():
    print("=======================================")
    print(" 🛠️  INICIANDO PREPARADOR AUTOMÁTICO  ")
    print("=======================================\n")

    venv_dir = "venv"
    
    # 1. Rutas cruzadas (Windows / Mac / Linux) para el Python virtual
    if os.name == 'nt':
        venv_python = os.path.join(venv_dir, "Scripts", "python.exe")
    else:
        venv_python = os.path.join(venv_dir, "bin", "python")

    # 2. Creación del entorno (solo Python base, no requiere dependencias externas)
    if not os.path.exists(venv_python):
        print("⏳ Creando entorno virtual aislado 'venv' por primera vez...")
        try:
            venv.create(venv_dir, with_pip=True)
            print("✅ Entorno virtual creado existosamente.")
        except Exception as e:
            print(f"❌ Error al crear el entorno virtual: {e}")
            sys.exit(1)

    # Verifica si existen los requerimientos
    if not os.path.exists("requirements.txt"):
        print("❌ Error: No se encontró el archivo 'requirements.txt'.")
        sys.exit(1)

    # 3. Instalación de librerías usando el Python virtual recién creado
    print("⏳ Revisando paquetes y actualizaciones (por favor espera)...")
    try:
        # Actualizamos pip por las dudas
        subprocess.check_call([venv_python, "-m", "pip", "install", "-q", "--upgrade", "pip"])
        # Instalamos el requirements.txt
        subprocess.check_call([venv_python, "-m", "pip", "install", "-q", "-r", "requirements.txt"])
        
        # Le pedimos a Playwright que descargue Chromium
        subprocess.check_call([venv_python, "-m", "playwright", "install", "chromium"])
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Ocurrió un fallo al intentar instalar las dependencias: {e}")
        sys.exit(1)

    print("✅ ¡Entorno perfectamente configurado!\n")
    print("=======================================")
    print(" 🚀 LANZANDO FACEBOOK PUBLISHER")
    print("=======================================\n")

    # 4. Lanzamiento del archivo principal mediante nuestro entorno protegido
    try:
        subprocess.check_call([venv_python, "facebook_publisher.py"])
    except KeyboardInterrupt:
        print("\n\n⚠️ Ejecución detenida manualmente por el usuario.")
    except Exception as e:
        print(f"\n❌ El bot finalizó debido a un error: {e}")

if __name__ == "__main__":
    setup_and_run()
