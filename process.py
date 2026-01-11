import os
from google import genai
from google.genai import types

def process_paste(content, paste_id):
    """
    Process the paste content after upload using Gemini AI.
    """
    # API key from environment variable
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return "Error: GOOGLE_API_KEY environment variable not set."
    
    client = genai.Client(api_key=api_key)

    model = "gemini-flash-latest"
    
    prompt = "User's Minecraft instance has crashed. Analyze the crash report and provide a solution.\n\n" + content

    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=prompt),
            ],
        ),
    ]
    
    tools = [
        types.Tool(url_context=types.UrlContext()),
        types.Tool(googleSearch=types.GoogleSearch(
        )),
    ]
    generate_content_config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_budget=-1,
        ),
        tools=tools,
    )

    try:
        # Collect the response text
        full_response = ""
        # We can use stream or just generate_content. 
        # Using stream to be safe as per user snippet, though we return it all at once.
        for chunk in client.models.generate_content_stream(
            model=model,
            contents=contents,
            config=generate_content_config,
        ):
            if chunk.text:
                full_response += chunk.text
                
        return full_response
    except Exception as e:
        return f"Error during AI analysis: {str(e)}"

