# autoG

Herramienta en Python para el envío automático y personalizado de correos electrónicos a través de la API de Gmail.

## 1. Descripción general

autoG lee una lista de destinatarios desde un archivo CSV, personaliza un mensaje a partir de una plantilla de texto y envía un correo individual a cada destinatario desde la cuenta de Gmail del usuario, adjuntando un archivo PDF (por ejemplo, un CV). Antes de enviar muestra un resumen de los destinos y pide confirmación, y durante el proceso informa el avance de cada envío.

El caso de uso para el que fue creada es el envío de solicitudes de pasantía o empleo a múltiples destinos, donde el cuerpo del mensaje es el mismo pero el nombre del destino cambia en cada correo.

### Características

- Autenticación con OAuth 2.0 mediante la API de Gmail, sin guardar la contraseña de la cuenta.
- Reutilización de sesión: el token se guarda en `token.json` y se renueva automáticamente.
- Personalización del mensaje con el marcador `{destino}`.
- Adjunto de un archivo PDF en todos los correos.
- Resumen de destinatarios y confirmación manual (`s/n`) antes de enviar.
- Pausa configurable entre envíos para no saturar la API.
- Contador de progreso (`[3/26] Enviado a ...`) y manejo de errores de la API por destinatario.

## 2. Requisitos

- Python 3 con `pip` y soporte para entornos virtuales (`venv`).
- Una cuenta de Google (Gmail) que realizará los envíos.
- Un proyecto en Google Cloud con la Gmail API habilitada y un ID de cliente OAuth de tipo aplicación de escritorio (ver sección 5).
- Navegador web en el equipo donde se ejecuta, necesario para la primera autorización.
- Librerías de Python:
  - `google-api-python-client`
  - `google-auth-httplib2`
  - `google-auth-oauthlib`

## 3. Estructura del proyecto

Archivos necesarios en la raíz del proyecto:

[Captura pendiente: estructura de directorio del proyecto]

| Archivo o carpeta | Descripción |
| --- | --- |
| `code` | Script principal de Python. Se ejecuta con `python3 code`. |
| `credentials.json` | Credenciales OAuth descargadas de Google Cloud (se genera en la sección 5). |
| `token.json` | Token de acceso generado automáticamente en la primera ejecución. |
| `destinatarios.csv` | Lista de destinatarios (columnas `correo` y `destino`). |
| `mensaje.txt` | Plantilla del cuerpo del correo. |
| `CV en PDF` | Archivo adjunto que se envía en cada correo. Su nombre debe coincidir con la constante `ARCHIVO_CV`. |
| `venv/` | Entorno virtual de Python con las dependencias instaladas. |

## 4. Instalación

1. Ubicarse en la carpeta del proyecto y crear el entorno virtual:
