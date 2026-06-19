import logging
from django.core.mail import EmailMultiAlternatives
from django.conf import settings

logger = logging.getLogger(__name__)


def send_rfp_admin_notification(submission):
    """
    Send email to admin with all RFP details
    """
    subject = f'New RFP Submission from {submission.first_name} {submission.last_name}'
    
    text_content = f"""
New RFP Submission Received

Contact Information:
--------------------
Name: {submission.first_name} {submission.last_name}
Job Title: {submission.job_title}
Company: {submission.company}
Email: {submission.email}
Phone: {submission.phone}
Address: {submission.address}

Additional Comments:
--------------------
{submission.comments or 'No comments provided'}

Attachment: {'Yes' if submission.attachment else 'No'}

Submitted at: {submission.submitted_at.strftime('%B %d, %Y at %I:%M %p')}

---
View in Admin: {settings.SITE_URL}/{settings.DJANGO_ADMIN_PREFIX}/core/rfpsubmission/{submission.id}/change/
    """
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #1B4F72; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
            .header h1 {{ margin: 0; font-size: 22px; }}
            .content {{ padding: 25px; background-color: #f9f9f9; }}
            .section {{ margin-bottom: 20px; }}
            .section-title {{ font-size: 15px; font-weight: bold; color: #1B4F72; border-bottom: 2px solid #1B4F72; padding-bottom: 8px; margin-bottom: 12px; }}
            .field {{ margin-bottom: 10px; }}
            .field-label {{ font-weight: bold; color: #555; display: inline-block; width: 100px; }}
            .field-value {{ color: #333; }}
            .footer {{ padding: 15px; text-align: center; font-size: 12px; color: #666; background-color: #eee; border-radius: 0 0 8px 8px; }}
            .btn {{ display: inline-block; padding: 10px 20px; background-color: #1B4F72; color: white; text-decoration: none; border-radius: 5px; margin-top: 15px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📋 New RFP Submission</h1>
            </div>
            <div class="content">
                <div class="section">
                    <div class="section-title">Contact Information</div>
                    <div class="field">
                        <span class="field-label">Name:</span>
                        <span class="field-value">{submission.first_name} {submission.last_name}</span>
                    </div>
                    <div class="field">
                        <span class="field-label">Job Title:</span>
                        <span class="field-value">{submission.job_title}</span>
                    </div>
                    <div class="field">
                        <span class="field-label">Company:</span>
                        <span class="field-value">{submission.company}</span>
                    </div>
                    <div class="field">
                        <span class="field-label">Email:</span>
                        <span class="field-value"><a href="mailto:{submission.email}">{submission.email}</a></span>
                    </div>
                    <div class="field">
                        <span class="field-label">Phone:</span>
                        <span class="field-value"><a href="tel:{submission.phone}">{submission.phone}</a></span>
                    </div>
                    <div class="field">
                        <span class="field-label">Address:</span>
                        <span class="field-value">{submission.address}</span>
                    </div>
                </div>
                
                <div class="section">
                    <div class="section-title">Additional Comments</div>
                    <p style="margin: 0;">{submission.comments or 'No comments provided'}</p>
                </div>
                
                <div class="section">
                    <div class="section-title">Attachment</div>
                    <p style="margin: 0;">{'📎 File attached (see attachment below)' if submission.attachment else '❌ No attachment'}</p>
                </div>
                
                <p style="color: #888; font-size: 13px; margin-top: 20px;">
                    Submitted on {submission.submitted_at.strftime('%B %d, %Y at %I:%M %p')}
                </p>
                
                <center>
                    <a href="{settings.SITE_URL}/{settings.DJANGO_ADMIN_PREFIX}/core/rfpsubmission/{submission.id}/change/" class="btn">View in Admin Panel</a>
                </center>
            </div>
            <div class="footer">
                <p>This is an automated notification from Harshwal & Company LLP website.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.RFP_ADMIN_EMAIL],
            reply_to=[submission.email]
        )
        email.attach_alternative(html_content, "text/html")

        if submission.attachment:
            try:
                email.attach_file(submission.attachment.path)
            except Exception:
                pass  # file missing on disk; send email without attachment

        email.send(fail_silently=False)
        return True
    except Exception as e:
        logger.error("Error sending admin RFP email: %s", e, exc_info=True)
        return False


def send_rfp_user_confirmation(submission):
    """
    Send thank you email to the user
    """
    subject = 'Thank You for Your RFP Submission - Harshwal & Company LLP'
    
    text_content = f"""
Dear {submission.first_name},

Thank you for submitting your Request for Proposal to Harshwal & Company LLP.

We have received your submission and our team will review it shortly. You can expect to hear from us within 2-3 business days.

Here's a summary of your submission:
------------------------------------
Company: {submission.company}
Email: {submission.email}
Phone: {submission.phone}

If you have any immediate questions, please don't hesitate to contact us:
- Phone: (602) 264-3077
- Email: info@harshwal.com

Thank you for considering Harshwal & Company LLP for your professional service needs.

Best regards,
The Harshwal & Company Team

---
Harshwal & Company LLP
Certified Public Accountants
www.harshwal.com
    """
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; }}
            .header {{ background-color: #1B4F72; color: white; padding: 30px; text-align: center; }}
            .header h1 {{ margin: 0; font-size: 24px; }}
            .header p {{ margin: 10px 0 0; opacity: 0.9; }}
            .content {{ padding: 30px; background-color: #ffffff; }}
            .highlight-box {{ background-color: #e8f4f8; border-left: 4px solid #1B4F72; padding: 15px 20px; margin: 20px 0; }}
            .summary {{ background-color: #f9f9f9; padding: 20px; border-radius: 8px; margin: 20px 0; }}
            .summary h3 {{ margin-top: 0; color: #1B4F72; font-size: 16px; }}
            .summary-item {{ margin-bottom: 8px; }}
            .summary-label {{ font-weight: bold; color: #555; }}
            .footer {{ padding: 25px; text-align: center; background-color: #f5f5f5; border-top: 1px solid #ddd; }}
            .footer p {{ margin: 5px 0; font-size: 13px; color: #666; }}
            .contact-info {{ margin: 20px 0; }}
            .contact-info a {{ color: #1B4F72; text-decoration: none; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>✓ Thank You!</h1>
                <p>We've received your RFP submission</p>
            </div>
            <div class="content">
                <p>Dear <strong>{submission.first_name}</strong>,</p>
                
                <p>Thank you for submitting your Request for Proposal to Harshwal & Company LLP. We appreciate your interest in our services.</p>
                
                <div class="highlight-box">
                    <strong>📅 What happens next?</strong>
                    <p style="margin: 10px 0 0;">Our team will review your submission and get back to you within <strong>2-3 business days</strong>.</p>
                </div>
                
                <div class="summary">
                    <h3>📄 Submission Summary</h3>
                    <div class="summary-item">
                        <span class="summary-label">Company:</span> {submission.company}
                    </div>
                    <div class="summary-item">
                        <span class="summary-label">Email:</span> {submission.email}
                    </div>
                    <div class="summary-item">
                        <span class="summary-label">Phone:</span> {submission.phone}
                    </div>
                    <div class="summary-item">
                        <span class="summary-label">Submitted:</span> {submission.submitted_at.strftime('%B %d, %Y at %I:%M %p')}
                    </div>
                </div>
                
                <div class="contact-info">
                    <p><strong>Need immediate assistance?</strong></p>
                    <p>📞 Phone: <a href="tel:+16022643077">(602) 264-3077</a></p>
                    <p>✉️ Email: <a href="mailto:info@harshwal.com">info@harshwal.com</a></p>
                </div>
                
                <p>Thank you for considering Harshwal & Company LLP for your professional service needs.</p>
                
                <p>Best regards,<br><strong>The Harshwal & Company Team</strong></p>
            </div>
            <div class="footer">
                <p><strong>Harshwal & Company LLP</strong></p>
                <p>Certified Public Accountants</p>
                <p><a href="https://www.harshwal.com" style="color: #1B4F72;">www.harshwal.com</a></p>
            </div>
        </div>
    </body>
    </html>
    """
    
    try:
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[submission.email]
        )
        email.attach_alternative(html_content, "text/html")
        email.send(fail_silently=False)
        return True
    except Exception as e:
        logger.error("Error sending user RFP confirmation email: %s", e, exc_info=True)
        return False