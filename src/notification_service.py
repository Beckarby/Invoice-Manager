import os
import yagmail
from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader, select_autoescape

load_dotenv()

EMAIL_USER = os.environ.get("EMAIL_USER")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")
APPROVER_EMAIL = os.environ.get("APPROVER_EMAIL")

if not EMAIL_USER or not APPROVER_EMAIL:
    print("ADVERTENCIA: Variables EMAIL_USER o APPROVER_EMAIL no configuradas en .env. El envío de correos fallará.")


def generate_email_body(invoice):
    """Renderiza la `templates/invoice_email.html` con los datos de la factura."""
    BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:5000")

    templates_path = os.path.join(os.path.dirname(__file__), 'templates')
    env = Environment(
        loader=FileSystemLoader(templates_path),
        autoescape=select_autoescape(['html', 'xml'])
    )

    template = env.get_template('invoice_email.html')

    invoice_ctx = {
        'provider': getattr(invoice, 'provider_name', '') or '',
        'invoice_number': getattr(invoice, 'invoice_number', '') or '',
        'issue_date': invoice.issue_date.strftime('%d/%m/%Y') if getattr(invoice, 'issue_date', None) else '',
        'total_amount': f"${getattr(invoice, 'total_amount', 0.0):.2f}",
        'id': getattr(invoice, 'id', '')
    }

    approve_url = f"{BASE_URL}/api/v1/invoice/webhook?invoice_id={invoice_ctx['id']}&action=approve"
    reject_url = f"{BASE_URL}/api/v1/invoice/webhook?invoice_id={invoice_ctx['id']}&action=reject"

    return template.render(invoice=invoice_ctx, approve_url=approve_url, reject_url=reject_url)

def send_approval_email(invoice):
    """
    Función principal para enviar el correo de notificación al aprobador.
    """
    if not EMAIL_USER or not EMAIL_PASSWORD or not APPROVER_EMAIL:
        print("ADVERTENCIA: No se pudo enviar el correo. Verifique las variables de entorno.")
        return False
        
    try:
        yag = yagmail.SMTP(EMAIL_USER, EMAIL_PASSWORD)
        
        subject = f"ACTION REQUERIDA: Aprobación de Factura #{invoice.invoice_number}"
        body_html = generate_email_body(invoice)
        
        yag.send(
            to=APPROVER_EMAIL,
            subject=subject,
            contents=body_html
        )
        print(f"✅ Notificación enviada para la factura ID {invoice.id} a {APPROVER_EMAIL}")
        return True
    except Exception as e:
        print(f"❌ Error al enviar el correo para la factura ID {invoice.id}: {e}")
        return False