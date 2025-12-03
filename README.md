# Invoice Manager

Este repositorio implementa un servicio sencillo para procesar facturas: recepción (subida de PDF/imagen), OCR, extracción de campos, persistencia en SQLite y notificación por correo para aprobación.

Resumen:
- Recibe PDFs o imágenes a través de una API web (Flask).
- Convierte PDFs a imágenes (Poppler) y realiza OCR (Tesseract + pytesseract).
- Extrae campos clave mediante reglas/regex y valida extracciones básicas.
- Persiste facturas en una base SQLite (`invoices.db`) usando SQLAlchemy.
- Envía correos de aprobación usando una plantilla Jinja2 y `yagmail` o `smtplib`.

---

**Requisitos**

- Python 3.8+
- Virtualenv (recomendado)
- Paquetes Python: instalar con `pip install -r requirements.txt`.
- Binarios nativos (no instalables por pip):
	- Tesseract OCR
	- Poppler (para `pdf2image`)

Estos binarios deben instalarse en Windows y sus rutas indicarse en `processor.py` o cargarse desde `.env` si decides modificar el código para leer variables de entorno.

---

## Instalación y puesta en marcha (Windows / PowerShell)

1) Crear y activar el virtualenv (desde la carpeta `invoice_managet`):

```powershell
cd C:\Users\HOME\Desktop\prueba-ia\invoice_managet
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2) Instalar dependencias Python:

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

3) Instalar y comprobar Tesseract y Poppler:

```powershell
# Verifica instalación de Tesseract
tesseract --version

# Poppler: asegúrate de extraer y conocer la ruta al subdirectorio 'bin'
```

4) Configurar rutas en `processor.py` (o desde `.env` si lo prefieres):

```py
# Ejemplo (ajusta según tu instalación):
POPPLER_PATH = r"C:\ruta\a\poppler\bin"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

---

## Variables de entorno (.env)

Se recomienda crear `invoice_managet/.env` con al menos estas variables:

```env
FLASK_RUN_PORT=5000
BASE_URL=http://127.0.0.1:5000

EMAIL_USER=you@example.com
EMAIL_PASSWORD=your-email-password
APPROVER_EMAIL=approver@example.com

MAIL_USERNAME=you@example.com
MAIL_PASSWORD=your-email-password
MAIL_SERVER=smtp.example.com
MAIL_PORT=587
```


---

## Inicializar la base de datos

Para crear las tablas iniciales ejecuta:

```powershell
python database.py
```

Si quieres recrear la base (borrar datos previos):

```powershell
# Asegúrate de detener cualquier proceso que use invoices.db
Remove-Item .\invoices.db -Force
python database.py
```

---

## Ejecutar la aplicación

```powershell
python app.py
```

Abre `http://127.0.0.1:5000/` para la interfaz de prueba o usa `curl.exe`:

```powershell
curl.exe -X POST -F "file=@C:\ruta\a\factura.pdf" http://127.0.0.1:5000/api/v1/invoice/upload
```

---

## Estructura y responsabilidades de los módulos

- `app.py`: servidor Flask — endpoints para subir facturas, webhook de aprobación/rechazo y consulta de estado.
- `processor.py`: OCR y extracción — usa `pytesseract` y `pdf2image`; contiene regex y funciones de extracción.
- `database.py`: modelo SQLAlchemy `Invoice`, `init_db()` y utilidades para actualizar estado.
- `notification_service.py`: renderiza `templates/invoice_email.html` (Jinja2) y envía correos con `yagmail`.
- `mailer.py`: alternativa con `smtplib` (puede unificarse con `notification_service`).
- `templates/`: plantillas Jinja2 (email y páginas web como `index.html`).

---

## Problemas comunes y soluciones rápidas

- SyntaxError por f-strings con `{`/`}`: Ocurre si se construye CSS/HTML dentro de un f-string y no se escapan las llaves. Solución: usar plantillas Jinja2 en `templates/`.
- `ModuleNotFoundError`: activa el virtualenv e instala las dependencias (`pip install -r requirements.txt`).
- `invoices.db` bloqueado: cierra la app (Ctrl+C) o detén el proceso Python, luego elimina el archivo.
- Tesseract/Poppler: instala los binarios y actualiza rutas en `processor.py`.
