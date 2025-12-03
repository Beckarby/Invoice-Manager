import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from os import getenv
from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader, select_autoescape

load_dotenv()

MAIL_USERNAME = getenv("MAIL_USERNAME")
MAIL_PASSWORD = getenv("MAIL_PASSWORD")
MAIL_SERVER = getenv("MAIL_SERVER")
MAIL_PORT = int(getenv("MAIL_PORT", 587))
BASE_URL = getenv("BASE_URL", "http://127.0.0.1:5000")


def create_interactive_email_html(invoice_data):
    """Renderiza la plantilla Jinja2 `templates/invoice_email.html` con los datos de la factura."""
    templates_path = os.path.join(os.path.dirname(__file__), 'templates')
    env = Environment(
        loader=FileSystemLoader(templates_path),
        autoescape=select_autoescape(['html', 'xml'])
    )

    template = env.get_template('invoice_email.html')

    invoice_ctx = {
        'provider': getattr(invoice_data, 'provider_name', '') or '',
        'invoice_number': getattr(invoice_data, 'invoice_number', '') or '',
        'issue_date': invoice_data.issue_date.strftime('%Y-%m-%d') if getattr(invoice_data, 'issue_date', None) else '',
        'total_amount': f"${getattr(invoice_data, 'total_amount', 0.0):.2f}",
        'id': getattr(invoice_data, 'id', '')
    }

    approve_url = f"{BASE_URL}/api/v1/invoice/webhook?invoice_id={invoice_ctx['id']}&action=approve"
    reject_url = f"{BASE_URL}/api/v1/invoice/webhook?invoice_id={invoice_ctx['id']}&action=reject"

    return template.render(invoice=invoice_ctx, approve_url=approve_url, reject_url=reject_url)

def send_invoice_notification(invoice_data, recipient_email):
    """
    Servicio de envío de correos electrónicos automatizados.
    """
    if not all([MAIL_USERNAME, MAIL_PASSWORD, BASE_URL]):
        print("Error: Configuración de correo incompleta. No se pudo enviar el correo.")
        return False
        
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"FACTURA PENDIENTE DE APROBACIÓN - No. {invoice_data.invoice_number}"
    msg['From'] = MAIL_USERNAME
    msg['To'] = recipient_email

    html_body = create_interactive_email_html(invoice_data)
    
    part = MIMEText(html_body, 'html')
    msg.attach(part)

    try:
        server = smtplib.SMTP(MAIL_SERVER, MAIL_PORT)
        server.starttls()
        server.login(MAIL_USERNAME, MAIL_PASSWORD)
        server.sendmail(MAIL_USERNAME, recipient_email, msg.as_string())
        server.quit()
        print(f"Correo enviado a {recipient_email} para la factura ID {invoice_data.id}.")
        return True
    except Exception as e:
        print(f"Fallo al enviar el correo: {e}")
        return False