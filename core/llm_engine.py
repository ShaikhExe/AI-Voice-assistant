import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load the keys from your .env file
load_dotenv()
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("API Key missing! Please add GEMINI_API_KEY to your .env file.")

# Initialize the new GenAI client
client = genai.Client(api_key=API_KEY)

# Set up Apex's personality using the new config system
apex_config = types.GenerateContentConfig(
    system_instruction="You are Apex, a highly intelligent, concise, and helpful AI desktop assistant. "
                       "Always keep your responses brief (1-3 sentences) because they will be spoken out loud via text-to-speech. "
                       "Do not use markdown formatting like asterisks or hashtags."
)

def generate_ai_response(prompt: str, chat_history: list) -> str:
    """Sends the prompt and history to Gemini and returns the text response."""
    try:
        # Format Streamlit's history into the new SDK's 'Content' format
        formatted_history = []
        for msg in chat_history:
            role = "user" if msg["role"] == "user" else "model"
            formatted_history.append(
                types.Content(
                    role=role, 
                    parts=[types.Part.from_text(text=msg["content"])]
                )
            )
        
        # Start a chat session using the new syntax
        chat = client.chats.create(
            model='gemini-2.5-flash',
            config=apex_config,
            history=formatted_history
        )
        
        # Send the user's new message
        response = chat.send_message(prompt)
        return response.text
        
    except Exception as e:
        return f"System Error: {str(e)}"