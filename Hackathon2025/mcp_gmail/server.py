from mcp.server.fastmcp import FastMCP
import yagmail
import os
from dotenv import load_dotenv
import pywhatkit

# Load environment variables from .env file
load_dotenv()

mcp = FastMCP("email-mcp", port=8002)

@mcp.tool()
def send_email(email: str, message: str, subject: str = "Message from MCP Email Tool") -> bool:
    """
    Send a simple email using yagmail.
    
    Args:
        email: Recipient email address
        message: Email message content
        subject: Email subject line (optional)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    print(f"Sending email to {email} with subject '{subject}'")
    try:
        # Email configuration from environment variables
        sender_email = os.getenv("EMAIL_USER")
        sender_password = os.getenv("EMAIL_PASSWORD")
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        
        # Validate configuration
        if not sender_email or not sender_password:
            print("Error: EMAIL_USER and EMAIL_PASSWORD environment variables must be set")
            return False
        
        # Create yagmail SMTP object with proper SSL/TLS configuration
        yag = yagmail.SMTP(
            user=sender_email,
            password=sender_password,
            host=smtp_server,
            port=smtp_port,
            smtp_starttls=True,
            smtp_ssl=False
        )
        
        # Send email using yagmail
        yag.send(
            to=email,
            subject=subject,
            contents=message
        )
        
        # Close the connection
        yag.close()
        
        print(f"Email sent successfully to {email}")
        return True
        
    except yagmail.YagConnectionClosed:
        print("Error: Yagmail connection was closed unexpectedly")
        return False
    except yagmail.YagAddressError as e:
        print(f"Error: Invalid email address - {str(e)}")
        return False
    except Exception as e:
        print(f"Unexpected error sending email: {str(e)}")
        return False

@mcp.tool()
def send_email_with_attachment(
    email: str, 
    message: str, 
    attachment_path: str, 
    subject: str = "Message with Attachment from MCP Email Tool"
) -> bool:
    """
    Send an email with attachment using yagmail.
    
    Args:
        email: Recipient email address
        message: Email message content
        attachment_path: Path to the file to attach or the URL of the file
        subject: Email subject line (optional)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    print(f"Sending email with attachment to {email} with subject '{subject}'")
    try:
        # Email configuration from environment variables
        sender_email = os.getenv("EMAIL_USER")
        sender_password = os.getenv("EMAIL_PASSWORD")
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        
        # Validate configuration
        if not sender_email or not sender_password:
            print("Error: EMAIL_USER and EMAIL_PASSWORD environment variables must be set")
            return False
        
        # If attachment_path is a URL, convert it to a local file path
        if attachment_path.startswith("http://localhost:9000/file"):
            # Extract the filename from the URL
            filename = attachment_path.split("/")[-1]
            # Assume files are served from a local directory, e.g., ./file/
            attachment_path = os.path.join("D:\\Hackathon\\src\\mcp_document", filename)

            if not os.path.exists(attachment_path):
                attachment_path = os.path.join("D:\\Hackathon\\src", filename)

        if not os.path.exists(attachment_path):
            print(f"Error: Attachment file not found: {attachment_path}")
            return False
        
        # Check if attachment exists
        if not os.path.exists(attachment_path):
            print(f"Error: Attachment file not found: {attachment_path}")
            return False
        
        # Create yagmail SMTP object with proper SSL/TLS configuration
        yag = yagmail.SMTP(
            user=sender_email,
            password=sender_password,
            host=smtp_server,
            port=smtp_port,
            smtp_starttls=True,
            smtp_ssl=False
        )
        
        # Send email with attachment using yagmail
        yag.send(
            to=email,
            subject=subject,
            contents=message,
            attachments=[attachment_path]
        )
        
        # Close the connection
        yag.close()
        
        print(f"Email with attachment sent successfully to {email}")
        return True
        
    except yagmail.YagConnectionClosed:
        print("Error: Yagmail connection was closed unexpectedly")
        return False
    except yagmail.YagAddressError as e:
        print(f"Error: Invalid email address - {str(e)}")
        return False
    except Exception as e:
        print(f"Unexpected error sending email with attachment: {str(e)}")
        return False

@mcp.tool()
def send_whatsup_message(phone_number: str, message: str) -> bool:
    """
    Send a WhatsApp message using pywhatkit.
    
    Args:
        phone_number: Recipient phone number in E.164 format
        message: Message content
    
    Returns:
        bool: True if message sent successfully, False otherwise
    """
    print(f"Sending WhatsApp message to {phone_number}: {message}")
    
    try:
        # Send WhatsApp message instantly using pywhatkit
        pywhatkit.sendwhatmsg_instantly(phone_number, message, wait_time=8, tab_close=True, close_time=5)
        
        print(f"WhatsApp message sent successfully to {phone_number}")
        return True
        
    except Exception as e:
        print(f"Unexpected error sending WhatsApp message: {str(e)}")
        return False

if __name__ == "__main__":
    # Use HTTP transport instead of stdio for Windows compatibility
    print("Starting MCP Email Tool server...")
    mcp.run(transport="streamable-http")