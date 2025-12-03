from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import json

from app.database import Base, engine, get_db
from app.models import Invoice
from app.services import validate_extracted, send_invoice_email

# Crear aplicación FastAPI
app = FastAPI(title="Factura Workflow")

# Montar carpeta estática (sirve imágenes y otros archivos)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Inicializar BD
Base.metadata.create_all(bind=engine)

# Configurar plantillas
templates = Jinja2Templates(directory="templates")


@app.post("/api/v1/invoices/")
def upload_invoice(file: str, db: Session = Depends(get_db)):
    """
    Carga un JSON desde data/{file}.json y crea registro en BD.
    Ejemplo: POST /api/v1/invoices/?file=F12345
    """
    try:
        with open(f"data/{file}.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Archivo {file}.json no encontrado")

    if not validate_extracted(data):
        raise HTTPException(status_code=400, detail="Factura inválida")

    invoice = Invoice(
        invoice_id=data["numero_factura"],
        provider_name=data["proveedor"],
        invoice_number=data["numero_factura"],
        total_amount=float(data["monto_total"]),
        tax_amount=float(data["impuestos"]),
        currency="USD"
    )
    db.add(invoice)
    db.commit()
    return {"invoice_id": invoice.invoice_id}


@app.get("/invoices/{invoice_id}/html", response_class=HTMLResponse)
def render_invoice_html(invoice_id: str, request: Request):
    """
    Renderiza la plantilla HTML con los datos del JSON.
    """
    try:
        with open(f"data/{invoice_id}.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Factura {invoice_id}.json no encontrada")

    return templates.TemplateResponse("invoice_pending.html", {**data, "request": request})


@app.post("/invoices/{invoice_id}/send")
def send_invoice(invoice_id: str, request: Request, to_email: str):
    """
    Envía el HTML de la factura al correo indicado.
    Ejemplo: POST /invoices/F12345/send?to_email=chourioabraham0301@gmail.com
    """
    try:
        send_invoice_email(invoice_id, to_email, request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al enviar correo: {e}")

    return {"status": "sent", "invoice_id": invoice_id, "to": to_email}
