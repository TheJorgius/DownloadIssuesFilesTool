import requests
import re
import webbrowser
import os
import time
import shutil
import argparse
import zipfile

# Cargar configuración desde un archivo .txt (formato clave=valor)
def cargar_configuracion_desde_archivo(ruta_config):
    config = {}
    try:
        with open(ruta_config, 'r') as f:
            for linea in f:
                if "=" in linea and not linea.strip().startswith("#"):
                    clave, valor = linea.strip().split("=", 1)
                    config[clave.strip()] = valor.strip()
    except FileNotFoundError:
        print(f"⚠️ Archivo de configuración no encontrado: {ruta_config}")
    return config

# Cargar historial de archivos descargados (para no repetir descargas)
def cargar_historial_descargas(archivo_historial):
    if os.path.exists(archivo_historial):
        with open(archivo_historial, 'r') as f:
            return set(linea.strip() for linea in f if linea.strip())
    return set()

# Guardar en el historial los nombres de los archivos descargados/movidos
def guardar_en_historial(archivo_historial, nombres_archivos):
    with open(archivo_historial, 'a') as f:
        for nombre in nombres_archivos:
            f.write(nombre + '\n')

# Obtener las issues del repositorio que tienen ciertos labels
def obtener_issues_con_labels(repo, labels, headers):
    print("Obteniendo issues...")
    url = f"https://api.github.com/repos/{repo}/issues"
    params = {
        "state": "all",  
        "labels": ",".join(labels),
        "per_page": 100  
    }
    resp = requests.get(url, headers=headers, params=params)
    resp.raise_for_status()
    issues = resp.json()
    print(f"{len(issues)} issues encontrados con los labels {labels}")
    return issues

# Extraer links de archivos de un texto
def extraer_links_archivos(texto, prefijos):
    texto = texto or ""
    patron_prefijos = "|".join(prefijos)
    regex = rf'(https?://[^\s]+(?:{patron_prefijos})[^\s]*\.(?:png|jpg|jpeg|zip|csv|pdf|txt|xlsx|docx))'
    return re.findall(regex, texto)

# Procesar issues y abrir links
def procesar_issues(issues, prefijos, headers, archivos_descargados):
    for issue in issues:
        numero = issue["number"]
        print(f"\n📌 Issue #{numero}: {issue.get('title', '')}")
        textos = [issue.get("body") or ""]

        comments_url = issue["comments_url"]
        comentarios = requests.get(comments_url, headers=headers).json()
        textos.extend([(c.get("body") or "") for c in comentarios])

        for texto in textos:
            links = extraer_links_archivos(texto, prefijos)
            for link in links:
                nombre_archivo = os.path.basename(link.split("?")[0])
                if nombre_archivo in archivos_descargados:
                    print(f"  ⏩ Ya descargado: {nombre_archivo}")
                    continue
                print(f"  🌐 Abriendo: {link}")
                webbrowser.open(link)

# Descomprimir y borrar ZIP
def descomprimir_zip(ruta_zip, carpeta_destino):
    try:
        with zipfile.ZipFile(ruta_zip, 'r') as zip_ref:
            zip_ref.extractall(carpeta_destino)
        os.remove(ruta_zip)  # borrar el .zip tras descomprimir
        print(f"✅ Descomprimido y borrado: {os.path.basename(ruta_zip)}")
    except Exception as e:
        print(f"❌ Error descomprimiendo {ruta_zip}: {e}")

# Mover archivos descargados
def mover_archivos_descargados(carpeta_descargas, carpetas_destino, prefijos, espera_segundos, archivos_descargados, archivo_historial):
    print(f"\n⏳ Esperando {espera_segundos} segundos para que los archivos se descarguen...")
    time.sleep(int(espera_segundos))

    for carpeta in carpetas_destino.values():
        os.makedirs(carpeta, exist_ok=True)

    archivos = os.listdir(carpeta_descargas)
    movidos = 0
    nuevos_archivos = []

    for archivo in archivos:
        ruta_archivo = os.path.join(carpeta_descargas, archivo)
        if not os.path.isfile(ruta_archivo):
            continue

        if archivo in archivos_descargados:
            continue  

        for prefijo in prefijos:
            if prefijo in archivo:
                destino = os.path.join(carpetas_destino[prefijo], archivo)
                shutil.move(ruta_archivo, destino)
                print(f"📁 Movido a {prefijo}: {archivo}")
                nuevos_archivos.append(archivo)
                movidos += 1

                # Si es ZIP, lo descomprime y borra
                if archivo.lower().endswith(".zip"):
                    descomprimir_zip(destino, carpetas_destino[prefijo])
                break

    guardar_en_historial(archivo_historial, nuevos_archivos)
    print(f"\n✅ {movidos} archivos movidos a sus respectivas carpetas.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Descarga y organiza archivos desde issues de GitHub")
    parser.add_argument("--repo", help="Repositorio GitHub (ejemplo: usuario/repositorio)")
    parser.add_argument("--token", help="Token de acceso personal de GitHub")
    parser.add_argument("--labels", help="Etiquetas para filtrar issues (separadas por comas)", default="")
    parser.add_argument("--prefijos", help="Prefijos para identificar archivos (ej: 2713,4250)", default="2713,4250")
    parser.add_argument("--carpeta_descargas", help="Ruta donde se descargan los archivos")
    parser.add_argument("--espera_segundos", help="Segundos para esperar la descarga")
    parser.add_argument("--config", help="Ruta al archivo de configuración", default="config.txt")
    parser.add_argument("--historial", help="Archivo para registrar archivos descargados")

    args = parser.parse_args()
    config_file = cargar_configuracion_desde_archivo(args.config)

    GITHUB_REPO = args.repo or config_file.get("repo")
    GITHUB_TOKEN = args.token or config_file.get("token")
    LABELS = (args.labels or config_file.get("labels", "")).split(",") if (args.labels or config_file.get("labels")) else []
    PREFIJOS = (args.prefijos or config_file.get("prefijos", "2713,4250")).split(",")
    CARPETA_DESCARGAS = args.carpeta_descargas or config_file.get("carpeta_descargas") or os.path.join(os.path.expanduser("~"), "Downloads")
    ESPERA_SEGUNDOS = args.espera_segundos or config_file.get("espera_segundos") or "20"
    ARCHIVO_HISTORIAL = args.historial or config_file.get("historial") or "archivos_descargados.txt"

    LABELS = [label.strip() for label in LABELS if label.strip()]
    PREFIJOS = [prefijo.strip() for prefijo in PREFIJOS if prefijo.strip()]

    if not GITHUB_REPO or not GITHUB_TOKEN:
        print("❌ Error: Debes proporcionar al menos --repo y --token")
        exit(1)

    HEADERS = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"token {GITHUB_TOKEN}"
    }

    carpetas_destino = {
        prefijo: os.path.join(CARPETA_DESCARGAS, prefijo) for prefijo in PREFIJOS
    }

    archivos_descargados = cargar_historial_descargas(ARCHIVO_HISTORIAL)

    print(f"📁 Directorio actual: {os.getcwd()}")
    print(f"🔧 Configuración:")
    print(f" - Repo: {GITHUB_REPO}")
    print(f" - Labels: {LABELS}")
    print(f" - Prefijos: {PREFIJOS}")
    print(f" - Carpeta Descargas: {CARPETA_DESCARGAS}")
    print(f" - Espera (segundos): {ESPERA_SEGUNDOS}")
    print(f" - Historial: {ARCHIVO_HISTORIAL}")

    issues = obtener_issues_con_labels(GITHUB_REPO, LABELS, HEADERS)
    procesar_issues(issues, PREFIJOS, HEADERS, archivos_descargados)
    mover_archivos_descargados(CARPETA_DESCARGAS, carpetas_destino, PREFIJOS, ESPERA_SEGUNDOS, archivos_descargados, ARCHIVO_HISTORIAL)

    #Sript realizado y creado propiedad revisión 0003 por la empresa Uncrewed Aerosystems Iberica