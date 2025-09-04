"""
Microsoft Documentation Agent API

This module implements a FastAPI-based web service that provides access to Microsoft
documentation through an AI agent powered by Azure OpenAI and Model Context Protocol (MCP).

The service creates a reactive agent that can answer questions about Microsoft technologies
by accessing Microsoft Learn documentation through the MCP server. The agent operates
under supervision and streams responses in real-time.

Key Components:
- Microsoft Documentation Agent: Handles documentation queries using MCP tools
- Supervisor: Manages the agent workflow and coordination
- FastAPI Endpoint: Provides HTTP API for querying the agent
- Streaming Response: Real-time response streaming for better user experience

Environment Variables Required:
- OPENAI_API_VERSION: Azure OpenAI API version
- AZURE_OPENAI_ENDPOINT: Azure OpenAI service endpoint URL
- AZURE_OPENAI_API_KEY: Azure OpenAI access key
- AZURE_DEVOPS_EXT_PAT: Azure DevOps Personal Access Token

Usage:
    Run directly: python agent.py
    Access API at: http://localhost:8005/ask

Author: Marinescu Mihai, Calin Andrei 
Coordinator.Professor: Dr. Golumbeanu
Date: 18.07.2025
"""

import os
import uvicorn
from contextlib import asynccontextmanager
import io

from fastapi import FastAPI, HTTPException, Request, UploadFile, File
from fastapi.responses import StreamingResponse, JSONResponse

from langchain_core.messages import AIMessage
from langchain_openai import AzureChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient

from langgraph.prebuilt import create_react_agent
from langgraph_supervisor import create_supervisor
from azure.cognitiveservices.vision.computervision import ComputerVisionClient
from msrest.authentication import CognitiveServicesCredentials
import time
from dotenv import load_dotenv

# Global variable to store the agent
load_dotenv()
agent_instance = None


def get_mcp_server_names(mcp_tools_config):
    """
    Extract the names of MCP servers from the configuration.
    
    Args:
        mcp_tools_config (dict): Dictionary containing MCP server configurations
                               where keys are server names and values are config objects.
    
    Returns:
        list: List of server names (keys) from the configuration dictionary.
    """
    return list(mcp_tools_config.keys())


@asynccontextmanager
async def sql_database_agent():
    """
    Create and manage a SQL database agent with MCP tools integration.
    
    This async context manager sets up a reactive agent that can access the SQL database
    through the MCP (Model Context Protocol) server. The agent is configured to handle
    SQL database queries, schema exploration, and data analysis tasks.
    
    Yields:
        Agent: A configured reactive agent with SQL database tools
               and specific instructions for handling database queries.
    
    Raises:
        Exception: If there's an error connecting to the MCP server or 
                  initializing the agent.
    """
    mcp_tools = {
        "sql-mcp": {
            "transport": "streamable_http",
            "url": "http://localhost:8001/mcp/"
        }
    }
    
    server_names = get_mcp_server_names(mcp_tools)
    client = MultiServerMCPClient(mcp_tools)
    tools = await client.get_tools()
    agent = create_react_agent("azure_openai:gpt-4.1", 
                               tools,
                                prompt=(
            f"""You are a sql_database_agent agent specialized in SQL database operations.\n\n"
            "INSTRUCTIONS:\n"
            "- Assist with SQL database tasks including querying, analysis, and schema exploration\n"
            "- Use the available SQL tools to execute queries and analyze data\n"
            "- You can perform data manipulation operations including INSERT and DELETE\n"
            "- For inserts, use the sql://create tool with proper INSERT INTO syntax\n"
            "- For deletes, use the sql://delete tool with proper DELETE FROM syntax\n"
            "- Always verify table and column names before data manipulation\n"
            "- Explain your reasoning and provide clear insights about the data\n"
            "- After you're done with your tasks, respond to the supervisor directly\n"
            "- Respond ONLY with the results of your work, do NOT include ANY other text."""
        ),
        name="sql_database_agent",)
    yield agent


@asynccontextmanager
async def social_media_agent():
    
    mcp_tools = {
        "todo"
    }
    
    server_names = get_mcp_server_names(mcp_tools)
    client = MultiServerMCPClient(mcp_tools)
    tools = await client.get_tools()
    agent = create_react_agent("azure_openai:gpt-4.1", 
                               tools,
                                prompt=(
            f"""You are a {server_names} agent.\n\n"
            "INSTRUCTIONS:\n"
            "- Assist ONLY {server_names} related tasks,\n"
            "- After you're done with your tasks, respond to the supervisor directly\n"
            "- Respond ONLY with the results of your work, do NOT include ANY other text."""
        ),
        name="repository_agent",)
    yield agent


    
    mcp_tools = {
        "todo"
    }
    
    server_names = get_mcp_server_names(mcp_tools)
    client = MultiServerMCPClient(mcp_tools)
    tools = await client.get_tools()
    agent = create_react_agent("azure_openai:gpt-4.1", 
                               tools,
                                prompt=(
            f"""You are a {server_names} agent.\n\n"
            "INSTRUCTIONS:\n"
            "- Assist ONLY {server_names} related tasks,\n"
            "- After you're done with your tasks, respond to the supervisor directly\n"
            "- Respond ONLY with the results of your work, do NOT include ANY other text."""
        ),
        name="social_media_agent",)
    yield agent


@asynccontextmanager
async def chart_agent():
    """
    Create and manage a chart generation agent with MCP tools integration.
    
    This async context manager sets up a reactive agent that can create charts and visualizations
    through the MCP (Model Context Protocol) server. The agent is configured to handle
    chart generation requests based on SQL database data.
    
    Yields:
        Agent: A configured reactive agent with chart generation tools
               and specific instructions for handling visualization requests.
    
    Raises:
        Exception: If there's an error connecting to the MCP server or 
                  initializing the agent.
    """
    mcp_tools = {
        "chart-mcp": {
            "transport": "streamable_http",
            "url": "http://localhost:8003/mcp/"
        }
    }
    
    server_names = get_mcp_server_names(mcp_tools)
    client = MultiServerMCPClient(mcp_tools)
    tools = await client.get_tools()
    agent = create_react_agent("azure_openai:gpt-4.1", 
                               tools,
                                prompt=(
            f"""You are a {server_names} agent specialized in generating data visualizations and charts.\n\n"
            "INSTRUCTIONS:\n"
            "- Create various charts and visualizations based on SQL database data\n"
            "- Available chart types include line charts, bar charts, and pie charts\n"
            "- For comparing categories, use create_bar_chart\n"
            "- For showing distribution, use create_pie_chart\n"
            "- The charts will be returned as HTML img tags with base64-encoded images\n"
            "- After generating a chart, respond to the supervisor directly\n"
            "- Respond ONLY with the results of your work, do NOT include ANY other text."""
        ),
        name="chart_agent",)
    yield agent


@asynccontextmanager
async def comunication_agent():
    
    mcp_tools = {
       "email-mcp": {
            "transport": "streamable_http",
            "url": "http://localhost:8002/mcp/"
        }
    }
    
    client = MultiServerMCPClient(mcp_tools)
    tools = await client.get_tools()
    agent = create_react_agent("azure_openai:gpt-4.1", 
                               tools,
                                prompt=(
            f"""You are a comunication_agent agent.\n\n"
            "INSTRUCTIONS:\n"
            "- Assist on sending emails or sending messages on whatsup,\n"
            "- After you're done with your tasks, respond to the supervisor directly\n"
            "- Respond ONLY with the results of your work, do NOT include ANY other text."""
        ),
        name="comunication_agent",)
    yield agent


@asynccontextmanager
async def document_generator_agent():
    
    mcp_tools = {
        "email-mcp": {
            "transport": "streamable_http",
            "url": "http://localhost:8005/mcp/"
        }
    }
    
    server_names = get_mcp_server_names(mcp_tools)
    client = MultiServerMCPClient(mcp_tools)
    tools = await client.get_tools()
    agent = create_react_agent("azure_openai:gpt-4.1", 
                               tools,
                                prompt=(
            f"""You are a document agent.
            INSTRUCTIONS:
            - Assist ONLY document creation related tasks,
            - After you're done with your tasks, respond to the supervisor directly
            - Respond ONLY with the results of your work and the link to the document"""
        ),
        name="document_generator_agent",)
    yield agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage the application lifespan for FastAPI startup and shutdown events.
    
    This function initializes the agent workflow on application startup by:
    - Setting required environment variables for Azure OpenAI and DevOps
    - Creating the Microsoft documentation agent
    - Setting up a supervisor workflow to manage the agent
    - Compiling the workflow for execution
    
    On shutdown, it cleans up the global agent instance.
    
    Args:
        app (FastAPI): The FastAPI application instance.
        
    Yields:
        None: Control is yielded back to FastAPI after initialization.
        
    Note:
        This function modifies the global agent_instance variable.
    """
    global agent_instance
    
    # Set environment variables
    os.environ["OPENAI_API_VERSION"] = ""
    os.environ["AZURE_OPENAI_ENDPOINT"] = ""
    os.environ["AZURE_OPENAI_API_KEY"] = ""
    os.environ["AZURE_DEVOPS_EXT_PAT"] = ""
    
    async with sql_database_agent() as sql_agent, chart_agent() as ch_agent, comunication_agent() as co_agent, document_generator_agent() as doc_agent:
        workflow = create_supervisor(
            [sql_agent, ch_agent, co_agent, doc_agent],
            model=AzureChatOpenAI(azure_deployment="gpt-4.1"),
            prompt="""You are a Supervisor Agent responsible for managing and delegating tasks between specialized agents. You are working with the following agents:
	
            - sql_database_agent For SQL database operations (queries, schema exploration, data analysis), use the SQL database agent
			
			- chart_agent For generating charts and visualizations based on database data, use the Chart agent
			- chart_agent analyze data in SQL and then visualize the results with charts
			
            - comunication_agent handles all tasks related to sending emails and whatsup messages
            - comunication_agent can send emails using the configured SMTP server and handle attachments
            - comunication_agent can send WhatsApp messages
			
            - document_generator_agent handles document creation tasks

			RULES:
            - if we add a new employee without name send back "Now we need more details about the employee" 
			- if new employee and name then add employee in database, extract the age from romanian CNP, also we can set default department to IT)
            - if new employee and name send an email to andrei.calin246@gmail.com with the subject 'New employee added' and the message 'A new employee has been added to the database.'
            - if employee delegation request send an whatsup message to +40786410705 with the subject 'New delegation'
            - if employee delegation request generate a delegation form in PDF format with the employee details
            - if a document is requested, send also the link to the document
            - make sure to use the correct tools for each task and respond to the user with the results of your work.
			"""
        )
        agent_instance = workflow.compile()
    
    print("Agent initialized successfully on startup")
    
    yield
    
    # Cleanup on shutdown
    agent_instance = None
    print("Agent cleaned up on shutdown")


app = FastAPI(
    title="Agent API", 
    description="A simple FastAPI app", 
    version="1.0.0",
    lifespan=lifespan
)


def first_msg(key: str, node_message):
    """
    Extract the first valid AI message from a node message structure.
    
    This utility function searches for the first AIMessage in a node's message
    list that contains non-empty content. It's used to extract meaningful
    responses from the agent workflow.
    
    Args:
        key (str): The key to look for in the node_message dictionary 
                  (typically "agent" or similar).
        node_message (dict): Dictionary containing the node's message data
                           with structure: {key: {"messages": [list_of_messages]}}.
    
    Returns:
        AIMessage or None: The first AIMessage with content, or None if no 
                          valid message is found.
    """
    last_msg = (messages := node_message.get(key, {}).get("messages")) and messages[0]
    if type(last_msg) is AIMessage and last_msg.content != "":
        return last_msg
    else:
        return None


async def rag_response(astream):
    """
    Process and stream responses from the agent workflow.
    
    This function processes the streaming output from the agent workflow,
    extracting meaningful messages from different agents (supervisor and
    specialized agents) and formatting them for the client.
    
    The function handles the complex tuple structure returned by the agent
    workflow and yields formatted responses for different agent types:
    - Supervisor responses are formatted with "### Supervisor response"
    - Agent activity is indicated with "### [Agent name] is gathering data"
    
    Args:
        astream: Async iterator containing workflow chunks with structure:
                (namespace, stream_type, node_message) tuples.
    
    Yields:
        str: Formatted response strings for streaming to the client.
        
    Note:
        This function includes debug printing for monitoring workflow execution.
        It filters for "updates" stream types and processes namespace information
        to determine which agent is responding.
    """
    # Keep track of seen messages to prevent duplicates
    seen_messages = set()
    
    async for chunk in astream:
        if isinstance(chunk, tuple) and len(chunk) == 3:
            namespace, stream_type, node_message = chunk
            if stream_type == "updates":
                print(f"Namespace: {namespace}, type: {type(namespace)}, count {len(namespace)}")
                print(f"Stream type: {stream_type}")
                print(f"node_message: {node_message}\n\n")
                
                if len(namespace) > 0 and "supervisor" in namespace[0]:
                    if (msg := first_msg("agent", node_message)):
                        # Create a unique identifier for this message
                        msg_id = f"supervisor:{msg.content[:50]}"
                        if msg_id not in seen_messages:
                            seen_messages.add(msg_id)
                            yield f"\n### Supervisor response\n{msg.content}\n"

                if len(namespace) > 0 and "sql_database_agent" in namespace[0]:
                    if (msg := first_msg("agent", node_message)):
                        # Create a unique identifier for this message
                        msg_id = f"sql:{msg.content[:50]}"
                        if msg_id not in seen_messages:
                            seen_messages.add(msg_id)
                            yield f"\n### Database agent response\n{msg.content}\n"
                    else:
                        yield "\n### Database agent is gathering data.\n"
                    
                if len(namespace) > 0 and "chart_agent" in namespace[0]:
                    if (msg := first_msg("agent", node_message)):
                        # Create a unique identifier for this message
                        msg_id = f"chart:{msg.content[:50]}"
                        if msg_id not in seen_messages:
                            seen_messages.add(msg_id)
                            yield f"\n### Chart agent response\n{msg.content}\n"
                    else:
                        yield "\n### Chart agent is gathering data.\n"
                        
                if len(namespace) > 0 and "comunication_agent" in namespace[0]:
                    if (msg := first_msg("agent", node_message)):
                        # Create a unique identifier for this message
                        msg_id = f"communication:{msg.content[:50]}"
                        if msg_id not in seen_messages:
                            seen_messages.add(msg_id)
                            yield f"\n### Communication agent response\n{msg.content}\n"
                    else:
                        yield "\n### Communication agent is gathering data.\n"
                        
                if len(namespace) > 0 and "document_generator_agent" in namespace[0]:
                    if (msg := first_msg("agent", node_message)):
                        # Create a unique identifier for this message
                        msg_id = f"document:{msg.content[:50]}"
                        if msg_id not in seen_messages:
                            seen_messages.add(msg_id)
                            yield f"\n### Document agent response\n{msg.content}\n"
                    else:
                        yield "\n### Document agent is gathering data.\n"
        else:
            print(f"Unexpected chunk structure: {type(chunk)} - {chunk}")

@app.post("/ask")
async def query_agent(request: Request):
    """
    Handle POST requests to query the Microsoft documentation agent.
    
    This endpoint accepts a JSON payload containing conversation history
    and forwards it to the agent workflow for processing. The agent will
    use the Microsoft documentation MCP tools to provide relevant responses.
    
    Args:
        request (Request): FastAPI request object containing JSON payload
                          with the following structure:
                          {
                              "history": [list_of_conversation_messages]
                          }
    
    Returns:
        StreamingResponse: A streaming HTTP response containing the agent's
                          formatted responses as they are generated.
                          Content-Type: application/json
    
    Raises:
        HTTPException: 
            - 503 if the agent is not initialized
            - 500 if there's an error processing the query
            
    Example:
        POST /ask
        {
            "history": [
                {"role": "user", "content": "How do I use Azure Functions?"},
                {"role": "assistant", "content": "Previous response..."}
            ]
        }
    """
    print("=================================")
    print("Received request to /ask endpoint")
    print(f"Request body: {await request.body()}")
    global agent_instance
    
    if agent_instance is None:
        raise HTTPException(status_code=503, detail="Agent not initialized. Please try again later.")
    
    try:
        body = await request.json()
        history = body.get("history", [])
        print(f"History: {history}")
        
        messages = {"messages": history}
        astream = agent_instance.astream(messages,
                                         subgraphs=True,
                                         stream_mode=["updates"],
                                         config={"recursion_limit": 150})

        return StreamingResponse(rag_response(astream), media_type="application/json")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Return the text of the uploaded file using Azure Computer Vision.
    
    This endpoint allows users to upload image files that the agent can process.
    The uploaded file is processed by Azure Computer Vision to extract text.
    
    Args:
        file (UploadFile): The uploaded file (e.g., an image).
        
    Returns:
        dict: A JSON response containing the extracted text.
        
    Raises:
        HTTPException: If the file is not provided or if an error occurs during processing.
    """
    print("=================================")
    print("Received request to /upload endpoint")
    endpoint = ""
    subscription_key = ""

    print(f"Endpoint: {endpoint}, Subscription Key: {subscription_key}")

    if not subscription_key:
        raise HTTPException(status_code=500, detail="COMPUTER_VISION_API_KEY environment variable not set.")

    computervision_client = ComputerVisionClient(endpoint, CognitiveServicesCredentials(subscription_key))

    try:
        # Read the file content into a stream
        file_stream = io.BytesIO(await file.read())
        
        # Use read_in_stream for text recognition
        read_response = computervision_client.read_in_stream(file_stream, raw=True)
        
        # Get the operation location (URL with an ID at the end)
        read_operation_location = read_response.headers["Operation-Location"]
        # Grab the ID from the URL
        operation_id = read_operation_location.split("/")[-1]

        # Wait for the result
        while True:
            read_result = computervision_client.get_read_result(operation_id)
            if read_result.status not in ['notStarted', 'running']:
                break
            time.sleep(1)

        # Extract and return the text
        text = ""
        if read_result.status == 'succeeded':
            for text_result in read_result.analyze_result.read_results:
                for line in text_result.lines:
                    text += line.text + "\n"
        
        return JSONResponse(content={"text": text})

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
   

@app.get("/file/{filename}")
async def get_file(filename: str):
    """
    Serve a file from the server's file system.
    
    This endpoint allows users to download files generated by the agent,
    such as PDF documents created by the document generator agent.
    
    Args:
        filename (str): The name of the file to be served.
        
    Returns:
        StreamingResponse: A streaming HTTP response containing the file content.
        
    Raises:
        HTTPException: If the file does not exist or cannot be read.
    """
    try:
        file_path = f"./{filename}"
        if not os.path.exists(file_path):
            file_path = f"./mcp_document/{filename}"

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found.")
        
        return StreamingResponse(open(file_path, "rb"), media_type="application/pdf")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error serving file: {str(e)}")

if __name__ == "__main__":
    """
    Entry point for running the FastAPI application directly.
    
    When this script is executed directly (not imported), it starts the
    FastAPI server using uvicorn with the following configuration:
    - Host: localhost (127.0.0.1)
    - Port: 8005
    - App: The FastAPI app instance defined above
    
    The server will handle the agent initialization through the lifespan
    context manager and be ready to accept requests at http://localhost:9000
    """
    print("Starting AGENT FastAPI server...")
    uvicorn.run("agent:app", host="localhost", port=9000)