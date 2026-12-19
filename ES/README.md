MANUAL RÁPIDO DE USO - Descargador de Issues GitHub
===================================================

📂 ARCHIVOS IMPORTANTES EN LA CARPETA:
--------------------------------------
1. config.txt
   ➜ Archivo de configuración (repo, token, prefijos, etc.)

2. Script GitHub extraction Session 0003.exe
   ➜ El programa ejecutable. ¡Haz doble clic o ejecútalo desde CMD!

3. archivos_descargados.txt
   ➜ Guarda los archivos ya procesados para no repetir descargas.(Este aparecerá después de ejecutar por primera vez el programa)

---------------------------------------------------
⚙️ ¿QUÉ HACE ESTE PROGRAMA?
---------------------------------------------------
- Busca archivos (PDF, ZIP, imágenes, etc.) en las issues de un repositorio de GitHub.
- Abre los enlaces de descarga automáticamente en el navegador.
- Mueve esos archivos a carpetas separadas (según prefijos en el nombre).
- Evita descargar el mismo archivo más de una vez.

---------------------------------------------------
🛠️ CÓMO USARLO (PASOS RÁPIDOS):
---------------------------------------------------
1. Edita el archivo config.txt con tus datos:
---------------------------------------------------
repo = usuario/repositorio
token = tu_token_personal_de_github
labels = label1,label2  # (opcional)
prefijos = 2713,4250
carpeta_descargas = C:\Users\TuUsuario\Downloads
espera_segundos = 20
historial = archivos_descargados.txt
---------------------------------------------------

2. Ejecuta el programa:
   - Doble clic en Script GitHub extraction Session 0003.exe

3. El programa hará automáticamente:
   - Buscará issues con labels (si están definidos).
   - Abrirá los enlaces de archivos que contengan los prefijos.
   - Esperará el tiempo indicado (espera_segundos) para descargar.
   - Moverá los archivos descargados a carpetas según su prefijo.
   - Guardará en archivos_descargados.txt los archivos ya procesados.

---------------------------------------------------
📝 NOTA IMPORTANTE SOBRE ERRORES DE DESCARGA:
---------------------------------------------------
Si algún archivo se descargó mal o deseas volver a descargarlo,
puedes abrir el archivo 'archivos_descargados.txt' y borrar la línea
que contiene el nombre de ese archivo.

Al ejecutar de nuevo el programa, buscará y procesará ese archivo otra vez.

También se deberá tener en cuenta que solo descargara los archivos en caso
de que la cuenta de Google tenga una sesión de GitHub con permisos de 
lectura.
