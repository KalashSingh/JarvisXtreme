# JARVIS_XTREME/main.py
import logging
from modules import voice_engine, command_center, database_manager, gpt_brain
import config # Yeh config.py se keys check karne ke liye hai

def setup_logging():
    """Sets up the global logger."""
    logging.basicConfig(
        filename='jarvis.log',
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(module)s - %(message)s',
        filemode='a' # 'a' matlab append (purane log save rakhega)
    )
    # Console par bhi log dikhao (INFO level ka)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
    logging.getLogger().addHandler(console_handler)

def check_configurations():
    """Startup par check karega ki main keys set hain ya nahi."""
    all_configs_ok = True
    
    if not config.OPENAI_API_KEY or config.OPENAI_API_KEY == "sk-YOUR_OPENAI_API_KEY_HERE":
        logging.warning("OpenAI API key missing in config.py. GPT Brain kaam nahi karega.")
        all_configs_ok = False
        
    if not config.DB_PASSWORD or config.DB_PASSWORD == "YOUR_MYSQL_PASSWORD_HERE":
        logging.warning("MySQL password missing in config.py. Database features fail ho sakte hain.")
        all_configs_ok = False
        
    return all_configs_ok

def main():
    setup_logging()
    logging.info("=======================================")
    logging.info("JARVIS XTREME System starting...")

    # 1. Check Configs
    if not check_configurations():
        voice_engine.speak("Warning: Sir, kuch configurations missing hain. Please config.py file check karein.")
    
    # 2. Check Voice Engine
    if not voice_engine.voice_engine:
        logging.critical("Voice Engine failed to load. Exiting.")
        print("CRITICAL: Voice Engine (pyttsx3/PyAudio) load nahi hua. Check dependencies.")
        return

    # 3. Setup Database
    try:
        database_manager.setup_database()
        logging.info("Database setup verified.")
    except Exception as e:
        logging.error(f"Database setup failed: {e}")
        voice_engine.speak("Sir, main MySQL database se connect nahi kar paa raha hoon. Please setup check karein.")
        
    # --- Welcome Message & Main Loop ---
    voice_engine.speak("JARVIS XTREME online hai, sir. Main kya kar sakta hoon aapke liye?")

    try:
        while True:
            # 1. Listen for command
            # Debugging ke liye 'text' use karein, normal use ke liye 'voice'
            input_mode = 'voice' 
            
            if input_mode == 'voice':
                command = voice_engine.listen()
            else:
                command = input("Aapka command (text): ").lower()

            if not command:
                continue

            # 2. Check for exit command
            if command in ["exit", "quit", "band ho jao", "goodbye"]:
                logging.info("Exit command received. Shutting down.")
                voice_engine.speak("Alvida, sir. Have a good day.")
                break
            
            # 3. Process command
            response = command_center.process_command(command)
            
            # 4. Speak response
            if response:
                voice_engine.speak(response)
            else:
                logging.warning(f"No response generated for command: {command}")

    except KeyboardInterrupt:
        logging.info("User interrupted (Ctrl+C). Shutting down.")
        voice_engine.speak("System manually stop kar diya gaya hai. Goodbye, sir.")
    except Exception as e:
        logging.error(f"An unexpected error occurred in main loop: {e}", exc_info=True)
        voice_engine.speak(f"Sir, ek critical error hua hai: {e}")

if __name__ == "__main__":
    main()