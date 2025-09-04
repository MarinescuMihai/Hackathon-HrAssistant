from mcp.server.fastmcp import FastMCP
from fpdf import FPDF
import time

mcp = FastMCP("document-mcp", port=8005)

def create_pdf(filename, title, content):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=title, ln=True, align='C')
    pdf.ln(10)
    pdf.multi_cell(0, 10, txt=content)
    pdf.output(filename)

@mcp.tool("create_pdf_document")
def create_pdf_document(title: str, content: str)-> str:
    """
    Create a PDF document with the given title and content. Returns the url of the filename.
    """
    filename = f"delegate_document-{int(time.time() * 1000)}.pdf"
    create_pdf(filename, title, content)
    return f'http://localhost:9000/file/{filename}'

if __name__ == "__main__":
    # Use HTTP transport instead of stdio for Windows compatibility
    print("Starting Documet Tool server...")
    mcp.run(transport="streamable-http")