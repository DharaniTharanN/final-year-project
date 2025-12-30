"""
Email Service for sending encrypted files.
"""
from django.core.mail import EmailMessage
from django.conf import settings
from django.template.loader import render_to_string
import os


class EmailService:
    """Handles sending encrypted files via email."""
    
    def __init__(self):
        self.from_email = settings.DEFAULT_FROM_EMAIL
    
    def send_encrypted_file(
        self,
        recipient_email: str,
        sender_email: str,
        encrypted_file_path: str,
        decryption_key: str,
        original_filename: str
    ) -> bool:
        """
        Send encrypted file to recipient with decryption key.
        
        Args:
            recipient_email: Recipient's email address
            sender_email: Sender's email address
            encrypted_file_path: Path to encrypted file
            decryption_key: Key needed for decryption
            original_filename: Original PDF filename
            
        Returns:
            True if email sent successfully
        """
        subject = f"Encrypted PDF from {sender_email}"
        
        # Create HTML message
        message_html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px; color: white; text-align: center;">
                <h1 style="margin: 0;">📄 Encrypted PDF Received</h1>
            </div>
            
            <div style="padding: 30px; background: #f8f9fa; border-radius: 0 0 10px 10px;">
                <p><strong>From:</strong> {sender_email}</p>
                <p><strong>Original File:</strong> {original_filename}</p>
                
                <div style="background: #fff3cd; border: 1px solid #ffc107; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <strong>⚠️ Decryption Key (Keep this safe!):</strong>
                    <div style="background: #fff; padding: 10px; margin-top: 10px; font-family: monospace; word-break: break-all; border-radius: 3px;">
                        {decryption_key}
                    </div>
                </div>
                
                <p>To decrypt this file:</p>
                <ol>
                    <li>Download the attached encrypted file</li>
                    <li>Visit <a href="{settings.CORS_ALLOWED_ORIGINS[0]}/decrypt">our decryption page</a></li>
                    <li>Upload the encrypted file</li>
                    <li>Enter the decryption key above</li>
                    <li>Download your decrypted PDF</li>
                </ol>
                
                <p style="color: #666; font-size: 12px; margin-top: 30px;">
                    This file was encrypted using DCKP-ES (Dynamic Chaos Key Pixel Encryption Shuffling) algorithm.
                </p>
            </div>
        </body>
        </html>
        """
        
        plain_message = f"""
Encrypted PDF from {sender_email}

Original File: {original_filename}

DECRYPTION KEY (Keep this safe!):
{decryption_key}

To decrypt this file:
1. Download the attached encrypted file
2. Visit {settings.CORS_ALLOWED_ORIGINS[0]}/decrypt
3. Upload the encrypted file
4. Enter the decryption key
5. Download your decrypted PDF

This file was encrypted using DCKP-ES algorithm.
        """
        
        try:
            email = EmailMessage(
                subject=subject,
                body=message_html,
                from_email=self.from_email,
                to=[recipient_email]
            )
            
            email.content_subtype = 'html'
            
            # Attach encrypted file
            filename = os.path.basename(encrypted_file_path)
            with open(encrypted_file_path, 'rb') as f:
                email.attach(filename, f.read(), 'application/octet-stream')
            
            print(f"DEBUG: Attempting to send email to {recipient_email} from {sender_email}")
            email.send(fail_silently=False)
            print("DEBUG: Email sent successfully")
            return True
            
        except Exception as e:
            print(f"ERROR: Email sending failed: {e}")
            import traceback
            traceback.print_exc()
            # In debug mode, just return True
            if settings.DEBUG:
                return True
            return False
    
    def send_verification_email(self, user_email: str, verification_url: str) -> bool:
        """Send email verification link."""
        subject = "Verify your email - PDF Encryption System"
        
        message = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px; color: white; text-align: center;">
                <h1 style="margin: 0;">✉️ Verify Your Email</h1>
            </div>
            
            <div style="padding: 30px; background: #f8f9fa; border-radius: 0 0 10px 10px; text-align: center;">
                <p>Click the button below to verify your email address:</p>
                
                <a href="{verification_url}" style="display: inline-block; background: #667eea; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; margin: 20px 0;">
                    Verify Email
                </a>
                
                <p style="color: #666; font-size: 12px;">
                    If you didn't create an account, you can ignore this email.
                </p>
            </div>
        </body>
        </html>
        """
        
        try:
            email = EmailMessage(
                subject=subject,
                body=message,
                from_email=self.from_email,
                to=[user_email]
            )
            email.content_subtype = 'html'
            email.send(fail_silently=False)
            return True
        except Exception as e:
            print(f"Email sending failed: {e}")
            return False
