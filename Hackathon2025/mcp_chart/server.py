import os
import io
import base64
import matplotlib
matplotlib.use('Agg')  # Use Agg backend for non-interactive mode

# Performance optimizations for matplotlib
matplotlib.rcParams['path.simplify'] = True
matplotlib.rcParams['path.simplify_threshold'] = 1.0
matplotlib.rcParams['agg.path.chunksize'] = 10000

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime

# Import only FastMCP from mcp.server, not database components
from mcp.server import FastMCP

# Create MCP server for chart generation
mcp = FastMCP("chart-mcp", port=8003)

### --- Helper Functions --- ###
def fig_to_base64(fig):
    """Convert a matplotlib figure to a base64 encoded string."""
    buf = io.BytesIO()
    # Use a lower dpi (e.g., 80 instead of 100) for faster rendering
    # Remove bbox_inches='tight' which is computationally expensive
    fig.savefig(buf, format='png', dpi=80)
    buf.seek(0)
    img_str = base64.b64encode(buf.getvalue()).decode('utf-8')
    plt.close(fig)  # Close the figure to free memory
    return img_str

def create_html_img_tag(base64_img):
    """
    Create both an HTML img tag with the base64 encoded image
    and data for Chainlit elements.
    
    Returns:
        Dictionary with HTML and data for Chainlit
    """
    # Minimize string concatenation for better performance
    html_tag = '<img src="data:image/png;base64,' + base64_img + '" alt="Chart" />'
    
    # Return direct dictionary without intermediate variables
    return {
        "html": html_tag,
        "chainlit_data": {
            "type": "image",
            "content": base64_img,
            "mime": "image/png"
        }
    }

### --- Tool: Bar Chart --- ###
@mcp.tool()
def create_bar_chart(
    data: List[Dict[str, Any]],
    x_column: str,
    y_column: str,
    title: str = "Bar Chart",
    x_label: Optional[str] = None,
    y_label: Optional[str] = None,
    horizontal: bool = False
) -> Dict[str, Any]:
    """
    Create a bar chart from provided data.
    
    Args:
        data: List of dictionaries containing the data for the chart
        x_column: Name of the column to use for the x-axis (categories)
        y_column: Name of the numeric column to use for the y-axis (values)
        title: Chart title
        x_label: Label for x-axis (defaults to x_column name)
        y_label: Label for y-axis (defaults to y_column name)
        horizontal: If True, creates a horizontal bar chart
    
    Returns:
        Dictionary with HTML img tag, base64 encoded image, and Chainlit data
    """
    # Optimize by creating a smaller figure size and using a faster renderer
    fig, ax = plt.subplots(figsize=(8, 5), dpi=80)
    
    # For faster rendering with large datasets, consider downsampling if needed
    if len(data) > 50:
        # Use pandas efficient data handling
        df = pd.DataFrame(data).nlargest(50, y_column)
    else:
        df = pd.DataFrame(data)
    
    # Plot horizontal or vertical bar chart
    if horizontal:
        ax.barh(df[x_column], df[y_column])
    else:
        ax.bar(df[x_column], df[y_column])
    
    # Set labels and title
    ax.set_title(title)
    ax.set_xlabel(x_label if x_label else x_column)
    ax.set_ylabel(y_label if y_label else y_column)
    
    # Rotate x-axis labels for better readability if not horizontal
    if not horizontal and len(df) > 5:
        plt.xticks(rotation=45)
    
    # Use tight_layout with less padding for faster computation
    fig.tight_layout(pad=1.0)
    
    # Convert figure to base64
    img_base64 = fig_to_base64(fig)
    
    # Get both HTML and Chainlit data
    img_data = create_html_img_tag(img_base64)
    
    return {
        "html": img_data["html"],
        "base64": img_base64,
        "chainlit_data": img_data["chainlit_data"]
    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
