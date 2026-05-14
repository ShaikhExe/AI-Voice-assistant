import pyttsx3
import os
import speech_recognition as sr

def generate_audio_bytes(text: str) -> bytes:
    """Generates speech instantly using your computer's offline voice engine."""
    engine = pyttsx3.init()
    engine.setProperty('rate', 175) 
    temp_file = "apex_temp_voice.mp3"
    engine.save_to_file(text, temp_file)
    engine.runAndWait()
    
    try:
        with open(temp_file, "rb") as f:
            audio_data = f.read()
    except Exception:
        return b""
        
    if os.path.exists(temp_file):
        os.remove(temp_file)
        
    return audio_data

def listen_for_command() -> str:
    """Activates the microphone, listens for a command, and returns it as text."""
    recognizer = sr.Recognizer()
    
    # Use the default microphone as the audio source
    with sr.Microphone() as source:
        # Give the mic a second to adjust to background noise
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        try:
            # Listen to the user (waits until they stop talking)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            # Use Google's free speech recognition to convert it to text
            text = recognizer.recognize_google(audio)
            return text
            
        except sr.WaitTimeoutError:
            return "Error: I didn't hear anything."
        except sr.UnknownValueError:
            return "Error: Sorry, I couldn't understand what you said."
        except sr.RequestError as e:
            return f"Error: Could not request results from service; {e}"
        except Exception as e:
            return f"Error: An unexpected error occurred: {e}"