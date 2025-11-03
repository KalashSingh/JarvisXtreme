# JARVIS_XTREME/modules/voice_engine.py
import speech_recognition as sr
import pyttsx3
import logging

class VoiceEngine:
    def __init__(self, voice_name='Rishi'):
        """Initializes the text-to-speech engine and recognizer."""
        try:
            self.engine = pyttsx3.init()
            # Try to set a specific voice for better quality
            voices = self.engine.getProperty('voices')
            target_voice = None
            for voice in voices:
                if voice_name in voice.name:
                    target_voice = voice.id
                    break
            
            if target_voice:
                self.engine.setProperty('voice', target_voice)
            
            self.engine.setProperty('rate', 190)
            
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            logging.info("Voice Engine initialized.")

        except Exception as e:
            logging.error(f"Failed to initialize Voice Engine: {e}")
            self.engine = None
            self.recognizer = None
            self.microphone = None

    def speak(self, text):
        """Bolne wala function."""
        if not self.engine:
            logging.error("TTS Engine not initialized. Cannot speak.")
            print(f"JARVIS (Fallback): {text}")
            return

        print(f"JARVIS: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self):
        """Sunne wala function."""
        if not self.recognizer or not self.microphone:
            logging.error("Recognizer or Microphone not initialized.")
            return None

        with self.microphone as source:
            print("Listening... (Awaaz de, boss!)")
            self.recognizer.pause_threshold = 1
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = self.recognizer.listen(source)

        try:
            print("Recognizing...")
            # Use 'en-in' for better Indian English/Hinglish recognition
            command = self.recognizer.recognize_google(audio, language='en-in') 
            print(f"User said: {command}\n")
            logging.info(f"User command: {command}")
            return command.lower()

        except sr.UnknownValueError:
            logging.warning("Google Speech Recognition could not understand audio.")
            return None
        except sr.RequestError as e:
            logging.error(f"Could not request results from Google Speech Recognition; {e}")
            return None
        except Exception as e:
            logging.error(f"Error in listen(): {e}")
            return None

# Singleton instance for easy access
try:
    voice_engine = VoiceEngine(voice_name='Rishi')
except Exception as e:
    print(f"Could not initialize voice engine: {e}")
    voice_engine = None

def speak(text):
    if voice_engine:
        voice_engine.speak(text)
    else:
        print(text)

def listen():
    if voice_engine:
        return voice_engine.listen()
    else:
        logging.warning("Voice engine not available. Switching to text input.")
        return input("Aapka command (text): ")