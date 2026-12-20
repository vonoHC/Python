import os
import csv
import time
import base64
from email.message import EmailMessage
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ['https://www.googleapis.com/auth/gmail.compose']

# --- CONFIGURACIÓN ---
ARCHIVO_DESTINATARIOS = 'destinatarios.csv'
ARCHIVO_MENSAJE = 'mensaje.txt'
ARCHIVO_CV = 'Virgilio Herrera - Pasante de Tecnologia.pdf'  # <-- Cambia esto por el nombre real de tu PDF
ASUNTO = 'Solicitud de pasantía en TI / Redes y Ciberseguridad – Virgilio Herrera'
PAUSA_SEGUNDOS = 3  # Pausa entre envíos


def obtener_servicio():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)


def cargar_destinatarios(ruta):
    destinatarios = []
    with open(ruta, 'r', encoding='utf-8-sig') as f:
        lector = csv.DictReader(f)
        for fila in lector:
            correo = fila['correo'].strip()
            destino = fila['destino'].strip()
            if correo and destino:
                destinatarios.append((correo, destino))
    return destinatarios


def cargar_plantilla(ruta):
    with open(ruta, 'r', encoding='utf-8') as f:
        return f.read()


def crear_mensaje(destinatario, asunto, cuerpo, ruta_cv):
    msg = EmailMessage()
    msg['To'] = destinatario
    msg['Subject'] = asunto
    msg.set_content(cuerpo)

    # Adjuntar CV en PDF
    if ruta_cv and os.path.exists(ruta_cv):
        with open(ruta_cv, 'rb') as f:
            datos_pdf = f.read()
        msg.add_attachment(
            datos_pdf,
            maintype='application',
            subtype='pdf',
            filename=os.path.basename(ruta_cv)
        )
    else:
        raise FileNotFoundError(f'No se encontró el archivo adjunto: {ruta_cv}')

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode('utf-8')
    return {'raw': raw}


def main():
    destinatarios = cargar_destinatarios(ARCHIVO_DESTINATARIOS)
    plantilla = cargar_plantilla(ARCHIVO_MENSAJE)

    if not destinatarios:
        print('No hay destinatarios válidos en el archivo CSV.')
        return

    print(f'Se enviarán {len(destinatarios)} correos con el CV: {ARCHIVO_CV}')
    print('Destinos:')
    for correo, destino in destinatarios:
        print(f'  - {destino} ({correo})')

    confirmacion = input('\n¿Confirmas el envío? (s/n): ').strip().lower()
    if confirmacion != 's':
        print('Envío cancelado.')
        return

    service = obtener_servicio()

    enviados = 0
    for i, (correo, destino) in enumerate(destinatarios, start=1):
        try:
            cuerpo_personalizado = plantilla.format(destino=destino)
            mensaje = crear_mensaje(correo, ASUNTO, cuerpo_personalizado, ARCHIVO_CV)
            service.users().messages().send(userId='me', body=mensaje).execute()
            print(f'[{i}/{len(destinatarios)}] Enviado a {destino} ({correo})')
            enviados += 1
        except HttpError as e:
            print(f'[{i}/{len(destinatarios)}] Error de API con {destino} ({correo}): {e}')
        except FileNotFoundError as e:
            print(f'Error crítico: {e}')
            break

        if i < len(destinatarios):
            time.sleep(PAUSA_SEGUNDOS)

    print(f'\nProceso terminado. Total enviados: {enviados}/{len(destinatarios)}')


if __name__ == '__main__':
    main()
