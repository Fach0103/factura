import os
import json
import base64
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
from fastapi.templating import Jinja2Templates
from app.config import EMAIL_FROM, SENDGRID_API_KEY

templates = Jinja2Templates(directory="templates")

def send_invoice_email(invoice_id: str, to_email: str, request):
    try:
        with open(f"data/{invoice_id}.json", "r", encoding="utf-8") as f:
            data = json.load(f)

        html_content = f"""
        <h3>Factura {data['numero_factura']} pendiente</h3>
        <p>Proveedor: {data['proveedor']}</p>
        <p>Monto: {data['monto_total']}</p>
        <img src="cid:invoice_image">
        """

        message = Mail(
            from_email=EMAIL_FROM,
            to_emails=to_email,
            subject=f"Factura {data['numero_factura']} pendiente",
            html_content=html_content
        )

        # Adjuntar imagen inline
        image_path = f"static/invoices/{invoice_id}.png"
        with open(image_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()

        attachment = Attachment(
            FileContent(encoded),
            FileName(f"{invoice_id}.png"),
            FileType("image/png"),
            Disposition("inline"),
            content_id="invoice_image"
        )
        message.attachment = attachment

        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        print("SendGrid response:", response.status_code, response.body, response.headers)

    except Exception as e:
        print("Error al enviar correo:", e)
        raise
