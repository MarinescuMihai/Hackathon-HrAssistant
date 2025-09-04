import random
import os
import yagmail
import pywhatkit
import time
from fpdf import FPDF
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional, Union
from sqlalchemy import create_engine, text

# Load environment variables
load_dotenv()

# SQL Connection config
server = os.getenv("SQL_SERVER")
database = os.getenv("SQL_DATABASE")
username = os.getenv("SQL_USERNAME")
password = os.getenv("SQL_PASSWORD")


# SQLAlchemy engine for MS SQL
engine = create_engine(os.getenv("SQL_CONNECTION_STRING"))

async def send_email_handler(email: str, message: str, subject: str = "Message from Hackathon2025") -> bool:
    """
    Sends an email using the yagmail library.

    Parameters:
        email (str): The recipient's email address.
        message (str): The content/body of the email.
        subject (str, optional): The subject line of the email. Defaults to "Message from Hackathon2025".

    Returns:
        bool: Returns True if the email was sent successfully. Returns False if there was an error.
    """
     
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
        
    except Exception as e:
        print(f"Unexpected error sending email: {str(e)}")
        return False

async def send_whatsapp_handler(phone_number: str, message: str) -> bool:
    """
    Sends a WhatsApp message using the pywhatkit library.

    Parameters:
        phone_number (str): The recipient's phone number in E.164 format (e.g., "+1234567890").
        message (str): The text content of the WhatsApp message to send.

    Returns:
        bool: Returns True if the message was sent successfully. Returns False if an error occurred.
    """
    print(f"Sending WhatsApp message to {phone_number}: {message}")
    
    try:
        # Send WhatsApp message instantly using pywhatkit
        pywhatkit.sendwhatmsg_instantly(
            phone_number, 
            message, 
            wait_time=8,  # Time to wait before clicking the send button
            tab_close=True,  # Close the tab after sending
            close_time=5  # Time to wait before closing the tab
        )
        
        print(f"WhatsApp message sent successfully to {phone_number}")
        return True
        
    except Exception as e:
        print(f"Unexpected error sending WhatsApp message: {str(e)}")
        return False

async def query_employees_handler() -> List[Dict[str, Any]]:
    """
    Retrieves all employee records from the database.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each representing an employee record
        with keys corresponding to column names and values to their respective data.
    """
    try:
        # Build the SQL query with optional filtering
        query = "SELECT * FROM employees"
        
        # Execute query
        with engine.connect() as conn:
            result = conn.execute(text(query))
            columns = result.keys()
            employees = [dict(zip(columns, row)) for row in result.fetchall()]
            
        print(f"Retrieved {len(employees)} employees from database")
        return employees
        
    except Exception as e:
        print(f"Error querying employees from database: {str(e)}")
        # Return an empty list in case of error
        return []

async def create_pdf_handler(title: str, content: str) -> str:
    """
    Create a PDF document with the given title and content.
    
    Args:
        title: Title of the PDF document
        content: Content to be included in the PDF
        
    Returns:
        str: HTML link to the created PDF file
    """
    try:
        # Generate a filename with timestamp if not provided
        filename = f"document-{int(time.time() * 1000)}.pdf"
            
        # Create PDF object
        pdf = FPDF()
        pdf.add_page()
        
        # Add title with centered alignment
        pdf.set_font("Arial", "B", size=16)
        pdf.cell(200, 10, txt=title, ln=True, align='C')
        pdf.ln(10)
        
        # Add content
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, txt=content)
        
        # Save the PDF to a file
        pdf.output(filename)
        
        print(f"PDF document created successfully: {filename}")
        return f'http://localhost:9000/file/{filename}'
        
    except Exception as e:
        print(f"Error creating PDF document: {str(e)}")
        return f"Error: {str(e)}"

# Define tool definitions and handlers
tools = [
    (
        {
            "name": "query_employees",
            "description": "Retrieve all employee records from the database. Each record contains details such as name, age, email, and other available fields.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        },
        query_employees_handler
    ),
    # Email Tool
    (
        {
            "name": "send_email",
            "description": "Send an email to a specified recipient.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string",
                        "description": "Recipient email address"
                    },
                    "message": {
                        "type": "string",
                        "description": "Email message content"
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email subject line (optional)",
                        "default": "Message from Hackathon2025"
                    }
                },
                "required": ["email", "message"]
            }
        },
        send_email_handler
    ),
    # WhatsApp Tool
    (
        {
            "name": "send_whatsapp",
            "description": "Send a WhatsApp message to a specified phone number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "phone_number": {
                        "type": "string",
                        "description": "Recipient phone number in E.164 format (e.g., '+1234567890')"
                    },
                    "message": {
                        "type": "string",
                        "description": "WhatsApp message content"
                    }
                },
                "required": ["phone_number", "message"]
            }
        },
        send_whatsapp_handler
    ),
    # PDF Document Creation Tool
    (
        {
            "name": "create_pdf_document",
            "description": "Create a PDF document with a title and content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Title of the PDF document"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to be included in the PDF document"
                    },
                    "filename": {
                        "type": "string",
                        "description": "Optional custom filename (default: generated based on timestamp)"
                    }
                },
                "required": ["title", "content"]
            }
        },
        create_pdf_handler
    )
]
