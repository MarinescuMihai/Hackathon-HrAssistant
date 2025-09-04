import os
import asyncio
import re
import base64
import aiohttp
import requests
import json
from openai import AsyncOpenAI
import chainlit as cl
from uuid import uuid4
from chainlit.logger import logger
from realtime import RealtimeClient
from realtime.tools import tools

client = AsyncOpenAI()

async def setup_openai_realtime():
    """Instantiate and configure the OpenAI Realtime Client"""
    openai_realtime = RealtimeClient(api_key=os.getenv("OPENAI_API_KEY"))
    cl.user_session.set("track_id", str(uuid4()))
    cl.user_session.set("transcript_message", None)

    async def handle_conversation_updated(event):
        item = event.get("item")
        delta = event.get("delta")
        """Currently used to stream audio back to the client."""
        if delta:
            # Only one of the following will be populated for any given event
            if "audio" in delta:
                audio = delta["audio"]  # Int16Array, audio added
                await cl.context.emitter.send_audio_chunk(
                    cl.OutputAudioChunk(
                        mimeType="pcm16",
                        data=audio,
                        track=cl.user_session.get("track_id"),
                    )
                )
            if "transcript" in delta:
                transcript = delta["transcript"]  # string, transcript added
                # Display or update the transcript in the chatbox
                transcript_message = cl.user_session.get("transcript_message")
                if transcript_message is None:
                    # Create a new message for the first transcript chunk
                    transcript_message = cl.Message(content=transcript, author="You")
                    await transcript_message.send()
                    cl.user_session.set("transcript_message", transcript_message)
                else:
                    # Update the existing transcript message
                    await transcript_message.update(content=transcript)
            if "arguments" in delta:
                arguments = delta["arguments"]  # string, function arguments added
                pass

    async def handle_item_completed(item):
        """Used to populate the chat context with transcription once an item is completed."""
        # Reset the transcript message so new voice inputs start fresh
        cl.user_session.set("transcript_message", None)
        # print(item) # TODO
        pass

    async def handle_conversation_interrupt(event):
        """Used to cancel the client previous audio playback."""
        cl.user_session.set("track_id", str(uuid4()))
        await cl.context.emitter.send_audio_interrupt()

    async def handle_error(event):
        logger.error(event)

    openai_realtime.on("conversation.updated", handle_conversation_updated)
    openai_realtime.on("conversation.item.completed", handle_item_completed)
    openai_realtime.on("conversation.interrupted", handle_conversation_interrupt)
    openai_realtime.on("error", handle_error)

    cl.user_session.set("openai_realtime", openai_realtime)
    coros = [
        openai_realtime.add_tool(tool_def, tool_handler)
        for tool_def, tool_handler in tools
    ]
    await asyncio.gather(*coros)


@cl.on_chat_start
async def start():
    await cl.Message(
        content="Welcome to Hackathon 2025!"
    ).send()
    await setup_openai_realtime()

@cl.on_message
async def on_message(message: cl.Message):
    openai_realtime: RealtimeClient = cl.user_session.get("openai_realtime")
    if openai_realtime and openai_realtime.is_connected():
        # TODO: Try image processing with message.elements
        await openai_realtime.send_user_message_content(
            [{"type": "input_text", "text": message.content}]
        )
    else:
        msg = cl.Message(content="")
        api_url = "http://localhost:9000/ask"
        prompt = {"query": message.content, "history": cl.chat_context.to_openai()}

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(api_url, json=prompt) as r:
                    async for data in r.content.iter_any():
                        await msg.stream_token(data.decode())
                    await msg.send()
        
            history = cl.chat_context.get()
            last_msg = history[-1]
            content = last_msg.content

            img_pattern = r'<img src="data:image/png;base64,([^"]+)"'
            image_matches = re.findall(img_pattern, content)

            request_files_pattern = r'Now we need more details about the employee'
            request_files_matches = re.findall(request_files_pattern, content)
            
            if image_matches:
                for i, base64_data in enumerate(image_matches):
                    try:
                        # Decode base64 image
                        image_data = base64.b64decode(base64_data)
                        
                        # Create a new message with the image included as an element
                        elements = [
                            cl.Image(
                                name=f"chart_{i+1}",
                                display="inline",
                                content=image_data,
                                size="large"
                            )
                        ]
                        
                        # Replace the <img> tag in the content with a placeholder
                        # This makes the content more readable while still showing images
                        cleaned_content = f"Here is the requested chart visualization:"
                        chart_msg = cl.Message(content=cleaned_content, elements=elements)
                        await chart_msg.send()
                    except Exception as e:
                        print(f"Error processing image: {e}")
            
            if request_files_matches:
                files = None
                while files == None:
                    files = await cl.AskFileMessage(
                        content="Please upload an image:", accept=["image/png", "image/jpeg"]
                    ).send()
                if files:
                    # Read the file content from the path
                    with open(files[0].path, "rb") as f:
                        file_content = f.read()
                    
                    response = requests.post(
                        "http://localhost:9000/upload",
                        files={"file": (files[0].name, file_content, files[0].type)}
                    )

                    data = json.loads(response.text)
                    text = data['text']
                    text = text.replace('\n', ' ')

                    new_empoyee_promt = f"We add a new employee into the database with the following details: {text}"
                    await cl.Message(content=new_empoyee_promt, author='system').send()

                    new_history = cl.chat_context.to_openai()

                    print(f'new history: {new_history}')

                    prompt2 = {"query": new_empoyee_promt, "history": new_history}

                    print(prompt2)

                    msg = cl.Message(content="")
                    async with aiohttp.ClientSession() as session:
                        async with session.post(api_url, json=prompt2) as r:
                            async for data in r.content.iter_any():
                                await msg.stream_token(data.decode())
                            await msg.send()

        except Exception as e:
            print(e)
            elements = [
                cl.Text(name="Description", content=f"Error: {e}", display="inline")
            ]
            await cl.Message(
                content="The backend server appears to be unavailable. Please make sure to run `server_start.bat` to start all required services."
            ).send()
            return


@cl.on_audio_start
async def on_audio_start():
    try:
        openai_realtime: RealtimeClient = cl.user_session.get("openai_realtime")
        await openai_realtime.connect()
        logger.info("Connected to OpenAI realtime")
        # TODO: might want to recreate items to restore context
        # openai_realtime.create_conversation_item(item)
        return True
    except Exception as e:
        await cl.ErrorMessage(
            content=f"Failed to connect to OpenAI realtime: {e}"
        ).send()
        return False


@cl.on_audio_chunk
async def on_audio_chunk(chunk: cl.InputAudioChunk):
    openai_realtime: RealtimeClient = cl.user_session.get("openai_realtime")
    if openai_realtime.is_connected():
        await openai_realtime.append_input_audio(chunk.data)
    else:
        logger.info("RealtimeClient is not connected")


@cl.on_audio_end
@cl.on_chat_end
@cl.on_stop
async def on_end():
    openai_realtime: RealtimeClient = cl.user_session.get("openai_realtime")
    if openai_realtime and openai_realtime.is_connected():
        await openai_realtime.disconnect()
