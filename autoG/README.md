# autoG

Herramienta en Python para el envío automático y personalizado de correos electrónicos a través de la API de Gmail.

## 1. Descripción general

autoG lee una lista de destinatarios desde un archivo CSV, personaliza un mensaje a partir de una plantilla de texto y envía un correo individual a cada destinatario desde la cuenta de Gmail del usuario, adjuntando un archivo PDF (por ejemplo, un CV). Antes de enviar muestra un resumen de los destinos y pide confirmación, y durante el proceso informa el avance de cada envío.

El caso de uso para el que fue creada es el envío de solicitudes de pasantía o empleo a múltiples destinos, donde el cuerpo del mensaje es el mismo pero el nombre del destino cambia en cada correo.

### Características

- Autenticación con OAuth 2.0 mediante la API de Gmail, sin guardar la contraseña de la cuenta.
- Reutilización de sesión: el token se guarda en `token.json` y se renueva automáticamente.
- Personalización del mensaje con el marcador `{destinatario}`.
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

&#91;Captura pendiente: estructura de directorio del proyecto\]

| Archivo o carpeta | Descripción |
| --- | --- |
| `code` | Script principal de Python. Se ejecuta con `python3 code`. |
| `credentials.json` | Credenciales OAuth descargadas de Google Cloud (se genera en la sección 5). |
| `token.json` | Token de acceso generado automáticamente en la primera ejecución. |
| `destinatarios.csv` | Lista de destinatarios (columnas `correo` y `destinatario`). |
| `mensaje.txt` | Plantilla del cuerpo del correo. |
| `CV en PDF` | Archivo adjunto que se envía en cada correo. Su nombre debe coincidir con la constante `ARCHIVO_CV`. |
| `venv/` | Entorno virtual de Python con las dependencias instaladas. |

## 4. Instalación

1. Ubicarse en la carpeta del proyecto y crear el entorno virtual:

```
python3 -m venv venv
```

2. Activar el entorno virtual:

```
source venv/bin/activate
```

En Windows se activa con `venv\Scripts\activate`.

3. Instalar las dependencias:

```
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

## 5. Configuración de credenciales y generación del token (Gmail API)

### 5.1 Crear el proyecto y habilitar la API

1. Acceder a [Google Cloud Console](https://console.cloud.google.com/) e iniciar sesión con la cuenta de Google que se usará para los envíos.
2. Crear un nuevo proyecto (o seleccionar uno existente).
3. Ir a **API y servicios > Biblioteca**.
4. Buscar **Gmail API**, seleccionarla y hacer clic en **Habilitar**.

&#91;Captura pendiente: Gmail API habilitada\]

### 5.2 Configurar la pantalla de consentimiento OAuth

1. Ir a **API y servicios > Pantalla de consentimiento de OAuth**.
2. Seleccionar el tipo de usuario **Externo**.
3. Completar los campos obligatorios (nombre de la aplicación, correo de soporte y correo de desarrollador) y guardar.
4. En **Permisos (Scopes)**, agregar el scope requerido por la herramienta: `https://www.googleapis.com/auth/gmail.compose` (permite crear borradores y enviar correos, sin acceso de lectura a la bandeja de entrada).
5. En **Usuarios de prueba (Test users)**, agregar la dirección de Gmail que realizará los envíos y guardar los cambios. Este paso es obligatorio mientras la aplicación esté en modo de prueba.

&#91;Captura pendiente: pantalla de consentimiento y usuarios de prueba\]

### 5.3 Generar el archivo `credentials.json`

1. Ir a **API y servicios > Credenciales**.
2. Hacer clic en **Crear credenciales > ID de cliente de OAuth**.
3. En **Tipo de aplicación**, seleccionar **App de escritorio**.
4. Asignar un nombre y hacer clic en **Crear**.
5. Descargar el archivo JSON generado, renombrarlo a `credentials.json` y colocarlo en la raíz del proyecto (junto al script principal).

&#91;Captura pendiente: creación del ID de cliente OAuth\]

### 5.4 Generar el archivo `token.json`

1. Ejecutar el script por primera vez desde la terminal con el entorno virtual activo.
2. Se abrirá automáticamente el navegador para iniciar sesión en la cuenta de Google autorizada.
3. Si aparece el aviso “Google no ha verificado esta aplicación”, seleccionar **Configuración avanzada > Ir a \[nombre de la app\] (no seguro)** y hacer clic en **Continuar**.
4. Conceder los permisos solicitados. Al finalizar, la herramienta crea automáticamente el archivo `token.json` en la raíz del proyecto para futuras ejecuciones sin volver a pedir inicio de sesión.

&#91;Captura pendiente: autorización en el navegador\]

## 6. Preparación de los archivos de entrada

### 6.1 Lista de destinatarios (`destinatarios.csv`)

Archivo CSV con codificación UTF-8 y una fila de encabezado con exactamente estas dos columnas: `correo` y `destinatario`. Las filas con alguno de los dos campos vacío se ignoran.

```
correo,destinatario
reclutamiento@ejemplo-banco.local,Banco Ejemplo Norte
talento@ejemplo-tech.local,Soluciones Tech Caribe
rrhh@ejemplo-telecom.local,Telecomunicaciones del Sur
pasantias@ejemplo-sec.local,CyberGuard Dominicana
```

### 6.2 Plantilla del mensaje (`mensaje.txt`)

Texto plano con el cuerpo del correo. El marcador `{destinatario}` se reemplaza por el nombre del destinatario de cada fila del CSV. Ejemplo del inicio de la plantilla:

```
Estimado equipo de {destinatario}:

Me llamo Sofía Morales y soy estudiante de Grado en Diseño Gráfico y Multimedia.
Les escribo para consultar si cuentan con un programa de prácticas o pasantías...
```

Importante: el reemplazo se hace con `str.format()`, por lo que cualquier otra llave `{` o `}` en el texto debe escribirse duplicada (`{{` y `}}`); de lo contrario el script falla al generar el mensaje.

### 6.3 Archivo adjunto

Colocar el PDF a adjuntar en la raíz del proyecto. Es obligatorio: si el archivo no existe, el script detiene el proceso con un error crítico.

### 6.4 Constantes de configuración

En la parte superior del script se encuentran los parámetros que se pueden modificar:

| Constante | Descripción |
| --- | --- |
| `ARCHIVO_DESTINATARIOS` | Nombre del CSV de destinatarios (por defecto `destinatarios.csv`). |
| `ARCHIVO_MENSAJE` | Nombre de la plantilla del mensaje (por defecto `mensaje.txt`). |
| `ARCHIVO_CV` | Nombre del PDF a adjuntar. Debe coincidir exactamente con el archivo real. |
| `ASUNTO` | Asunto del correo, igual para todos los destinatarios. |
| `PAUSA_SEGUNDOS` | Segundos de espera entre un envío y el siguiente (por defecto 3). |
| `SCOPES` | Permisos solicitados a Google. Solo debe cambiarse si cambia la funcionalidad. |

## 7. Ejecución

Con el entorno virtual activo, desde la raíz del proyecto:

```
python3 code
```

Flujo de ejecución:

1. El script carga el CSV y la plantilla.
2. Muestra la cantidad de correos a enviar, el archivo adjunto y la lista de destinos.
3. Solicita confirmación: `¿Confirmas el envío? (s/n)`. Cualquier respuesta distinta de `s` cancela el proceso sin enviar nada.
4. Si hay confirmación, se autentica con Gmail (usando `token.json`, o abriendo el navegador si es la primera vez).
5. Envía un correo por destinatario, mostrando el progreso, con una pausa entre cada uno.
6. Al terminar, muestra el total de correos enviados.

Ejemplo de salida (con los datos de prueba):

```
Se enviarán 4 correos con el CV: CV.pdf
Destinos:
  - Banco Ejemplo Norte (reclutamiento@ejemplo-banco.local)
  - Soluciones Tech Caribe (talento@ejemplo-tech.local)
  - Telecomunicaciones del Sur (rrhh@ejemplo-telecom.local)
  - CyberGuard Dominicana (pasantias@ejemplo-sec.local)

¿Confirmas el envío? (s/n): s
[1/4] Enviado a Banco Ejemplo Norte (reclutamiento@ejemplo-banco.local)
[2/4] Enviado a Soluciones Tech Caribe (talento@ejemplo-tech.local)
[3/4] Enviado a Telecomunicaciones del Sur (rrhh@ejemplo-telecom.local)
[4/4] Enviado a CyberGuard Dominicana (pasantias@ejemplo-sec.local)

Proceso terminado. Total enviados: 4/4
```

&#91;Captura pendiente: ejecución del script en la terminal\]

## 8. Funcionamiento interno

| Función | Qué hace |
| --- | --- |
| `obtener_servicio()` | Carga `token.json` si existe; si el token expiró lo renueva con el refresh token; si no hay token válido inicia el flujo OAuth con `credentials.json` (abre el navegador), guarda el nuevo `token.json` y devuelve el cliente de la API de Gmail. |
| `cargar_destinatarios(ruta)` | Lee el CSV con `csv.DictReader` (codificación `utf-8-sig`) y devuelve una lista de pares `(correo, destinatario)`, omitiendo filas incompletas. |
| `cargar_plantilla(ruta)` | Lee el archivo de texto con el cuerpo del mensaje. |
| `crear_mensaje(...)` | Construye el correo con `EmailMessage` (destinatario, asunto, cuerpo y PDF adjunto) y lo codifica en base64 URL-safe, el formato que exige la API de Gmail. Lanza `FileNotFoundError` si no existe el adjunto. |
| `main()` | Orquesta todo: carga datos, muestra el resumen, pide confirmación y envía con `users().messages().send()`, manejando errores por destinatario y aplicando la pausa entre envíos. |

### Manejo de errores

- Error de la API (`HttpError`): se muestra el mensaje para ese destinatario y el script continúa con el siguiente.
- Adjunto no encontrado (`FileNotFoundError`): se considera un error crítico y se detiene todo el proceso.

## 9. Seguridad y buenas prácticas

- No subir `credentials.json` ni `token.json` a repositorios públicos; agregarlos al `.gitignore`. Tampoco subir datos personales como el CV o listas reales de correos.
- `token.json` da acceso a enviar correos desde la cuenta: tratarlo como una contraseña.
- Si se cambian los scopes en Google Cloud o en el código, eliminar `token.json` y volver a ejecutar el script para regenerar el token con los nuevos permisos.
- Probar siempre primero con un CSV de prueba que contenga direcciones propias antes de enviar a destinatarios reales.
- Usar la herramienta solo para correos legítimos y dirigidos a destinatarios apropiados, respetando las políticas de uso de Gmail y de Google Cloud.

## 10. Limitaciones y solución de problemas

### Limitaciones

- El asunto, el cuerpo base y el adjunto son iguales para todos los destinatarios; solo cambia `{destinatario}`.
- Los mensajes se envían en texto plano (sin formato HTML).
- Solo se admite un archivo adjunto.
- Gmail aplica límites diarios de envío (aproximadamente 500 destinatarios por día en cuentas personales), por lo que las listas muy grandes deben dividirse.
- Mientras la aplicación de Google Cloud esté en modo de prueba, la autorización caduca a los 7 días y hay que volver a generar `token.json`.

### Problemas frecuentes

| Problema | Causa probable y solución |
| --- | --- |
| `FileNotFoundError` al adjuntar | El nombre en `ARCHIVO_CV` no coincide con el PDF real. Corregir la constante o renombrar el archivo. |
| `KeyError: 'correo'` o `'destinatario'` | El CSV no tiene los encabezados exactos `correo` y `destinatario`. |
| `KeyError` al generar el mensaje | `mensaje.txt` contiene llaves que no son `{destinatario}`. Duplicarlas (`{{ }}`) o eliminarlas. |
| Error 403 `access_denied` al iniciar sesión | La cuenta no fue agregada como usuario de prueba en la pantalla de consentimiento (paso 5.2). |
| Error de permisos insuficientes (scopes) | `token.json` fue generado con otros permisos. Eliminarlo y volver a ejecutar. |
| `invalid_grant` al renovar el token | El token caducó o fue revocado. Eliminar `token.json` y autorizar de nuevo. |
| Errores de cuota o de límite de velocidad | Aumentar `PAUSA_SEGUNDOS` o dividir la lista en lotes. |
