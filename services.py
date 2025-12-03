import os
import json
import base64
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import (
    Mail, Attachment, FileContent, FileName, FileType, Disposition
)
from fastapi.templating import Jinja2Templates
from app.config import EMAIL_FROM, SENDGRID_API_KEY

templates = Jinja2Templates(directory="templates")

def validate_extracted(data: dict) -> bool:
    """Valida que el JSON tenga los campos mínimos requeridos."""
    return all(data.get(field) for field in ["proveedor", "numero_factura", "monto_total"])

def send_invoice_email(invoice_id: str, to_email: str, request):
    try:
        # Verificar que el JSON existe
        json_path = f"data/{invoice_id}.json"
        if not os.path.exists(json_path):
            raise FileNotFoundError(f"No existe el archivo {json_path}")

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Contenido HTML del correo
        html_content = f"""
        <h3>Factura {data['numero_factura']} pendiente</h3>
        <p>Proveedor: {data['proveedor']}</p>
        <p>Monto: {data['monto_total']}</p>
        <p>Imagen escaneada:</p>
        <img src="cid:invoice_image">
        <p>También encontrarás la imagen adjunta.</p>
        """

        # Crear mensaje
        message = Mail(
            from_email=EMAIL_FROM,
            to_emails=to_email,
            subject=f"Factura {data['numero_factura']} pendiente",
            html_content=html_content
        )

        # Verificar que la imagen existe
        image_path = f"static/invoices/{invoice_id}.png"
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"No existe la imagen {image_path}")

        # Codificar imagen en base64
        with open(image_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()

        # Imagen inline (CID)
        inline_attachment = Attachment(
            FileContent(encoded),
            FileName(f"{invoice_id}.png"),
            FileType("image/png"),
            Disposition("inline"),
            content_id="invoice_image"
        )

        # Imagen adjunta clásica
        file_attachment = Attachment(
            FileContent(encoded),
            FileName(f"{invoice_id}.png"),
            FileType("image/png"),
            Disposition("attachment")
        )

        # Agregar ambas versiones
        message.attachment = [inline_attachment, file_attachment]

        # Enviar correo con SendGrid
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        print("SendGrid response:", response.status_code, response.body, response.headers)

        return response.status_code

    except Exception as e:
        print("Error al enviar correo:", e)
        raise
