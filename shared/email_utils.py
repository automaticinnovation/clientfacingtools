"""Email utilities for sending notifications and reports."""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import List, Optional
from jinja2 import Template
from shared.config import Config
from loguru import logger


class EmailService:
    """Service for sending emails with attachments and templates."""

    def __init__(self):
        self.smtp_host = Config.SMTP_HOST
        self.smtp_port = Config.SMTP_PORT
        self.smtp_user = Config.SMTP_USER
        self.smtp_password = Config.SMTP_PASSWORD
        self.from_email = Config.SMTP_FROM
        self.from_name = Config.SMTP_FROM_NAME

    def send_email(
        self,
        to_emails: List[str],
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        attachments: Optional[List[Path]] = None,
        cc_emails: Optional[List[str]] = None,
        bcc_emails: Optional[List[str]] = None
    ) -> bool:
        """
        Send an email with optional HTML content and attachments.

        Args:
            to_emails: List of recipient email addresses
            subject: Email subject
            body: Plain text email body
            html_body: Optional HTML email body
            attachments: Optional list of file paths to attach
            cc_emails: Optional list of CC recipients
            bcc_emails: Optional list of BCC recipients

        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = ', '.join(to_emails)
            msg['Subject'] = subject

            if cc_emails:
                msg['Cc'] = ', '.join(cc_emails)

            # Add body
            msg.attach(MIMEText(body, 'plain'))
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))

            # Add attachments
            if attachments:
                for attachment_path in attachments:
                    if not attachment_path.exists():
                        logger.warning(f"Attachment not found: {attachment_path}")
                        continue

                    with open(attachment_path, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {attachment_path.name}'
                        )
                        msg.attach(part)

            # Combine all recipients
            all_recipients = to_emails.copy()
            if cc_emails:
                all_recipients.extend(cc_emails)
            if bcc_emails:
                all_recipients.extend(bcc_emails)

            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                if self.smtp_user and self.smtp_password:
                    server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Email sent successfully to {', '.join(to_emails)}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False

    def send_template_email(
        self,
        to_emails: List[str],
        subject: str,
        template_name: str,
        template_data: dict,
        attachments: Optional[List[Path]] = None
    ) -> bool:
        """
        Send an email using a Jinja2 template.

        Args:
            to_emails: List of recipient email addresses
            subject: Email subject
            template_name: Name of the template file
            template_data: Data to pass to the template
            attachments: Optional list of file paths to attach

        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            template_path = Path(__file__).parent.parent / 'templates' / 'email' / template_name
            with open(template_path, 'r') as f:
                template = Template(f.read())

            html_body = template.render(**template_data)
            # Create plain text version by stripping HTML
            plain_body = html_body  # TODO: Implement proper HTML to text conversion

            return self.send_email(
                to_emails=to_emails,
                subject=subject,
                body=plain_body,
                html_body=html_body,
                attachments=attachments
            )
        except Exception as e:
            logger.error(f"Failed to send template email: {str(e)}")
            return False


# Email templates
NOTIFICATION_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(90deg, {primary_color} 0%, {secondary_color} 100%);
                   color: white; padding: 20px; border-radius: 5px; }}
        .content {{ padding: 20px; background: #f9f9f9; margin: 20px 0; border-radius: 5px; }}
        .button {{ background-color: {primary_color}; color: white; padding: 12px 30px;
                   text-decoration: none; border-radius: 5px; display: inline-block; }}
        .footer {{ text-align: center; color: #666; padding: 20px; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{title}</h1>
        </div>
        <div class="content">
            {content}
        </div>
        <div class="footer">
            <p>Powered by {company_name}</p>
            <p>This is an automated message. Please do not reply directly to this email.</p>
        </div>
    </div>
</body>
</html>
"""


def send_notification(
    to_emails: List[str],
    title: str,
    message: str,
    button_text: Optional[str] = None,
    button_url: Optional[str] = None
) -> bool:
    """
    Send a simple notification email.

    Args:
        to_emails: List of recipient email addresses
        title: Email title
        message: Email message
        button_text: Optional button text
        button_url: Optional button URL

    Returns:
        True if email sent successfully, False otherwise
    """
    content = f"<p>{message}</p>"
    if button_text and button_url:
        content += f'<p><a href="{button_url}" class="button">{button_text}</a></p>'

    template = Template(NOTIFICATION_TEMPLATE)
    html_body = template.render(
        title=title,
        content=content,
        company_name=Config.COMPANY_NAME,
        primary_color=Config.PRIMARY_COLOR,
        secondary_color=Config.SECONDARY_COLOR
    )

    email_service = EmailService()
    return email_service.send_email(
        to_emails=to_emails,
        subject=title,
        body=message,
        html_body=html_body
    )


def send_report_email(
    to_emails: List[str],
    report_name: str,
    report_path: Path,
    summary: Optional[str] = None
) -> bool:
    """
    Send a report via email.

    Args:
        to_emails: List of recipient email addresses
        report_name: Name of the report
        report_path: Path to the report file
        summary: Optional summary of the report

    Returns:
        True if email sent successfully, False otherwise
    """
    message = f"Your {report_name} is ready."
    if summary:
        message += f"\n\n{summary}"

    return send_notification(
        to_emails=to_emails,
        title=f"{report_name} - Ready",
        message=message
    )
