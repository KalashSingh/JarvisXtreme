# JARVIS_XTREME/modules/command_center.py
import os
import subprocess
import webbrowser
import datetime
import re
import logging
from . import database_manager
from . import data_analyzer
from . import gpt_brain

def _run_applescript(script):
    """Helper function to run AppleScript on macOS."""
    try:
        # Use osascript via subprocess
        subprocess.run(["osascript", "-e", script], check=True, capture_output=True, text=True)
        return True, "Done, sir."
    except subprocess.CalledProcessError as e:
        logging.error(f"AppleScript Error: {e.stderr}")
        return False, f"Error: {e.stderr}"

def _get_battery_percentage():
    """macOS se battery percentage laata hai."""
    try:
        # Use pmset to get battery info on macOS
        result = subprocess.check_output(["pmset", "-g", "batt"], text=True)
        percentage = re.search(r'(\d+)%', result)
        status = re.search(r"'(.*?)'", result).group(1)
        
        if percentage:
            return f"Sir, battery {percentage.group(1)}% par hai aur status '{status}' hai."
        else:
            return "Sir, battery info nahi mil raha."
    except Exception as e:
        logging.error(f"Failed to get battery status: {e}")
        return "Battery info fetch karne mein error aa gaya, sir."

def process_command(command):
    """User ke command ko process karta hai. Flow: System Commands -> GPT Fallback"""
    logging.info(f"Processing command: {command}")
    
    # 1. Greetings and Simple Chat (Hardcoded for speed)
    if "hello" in command or "namaste" in command or "jarvis" in command.split()[:1]:
        return "Ji sir. Hukam karein."
    
    if "kaise ho" in command or "kya haal" in command:
        return "Main badhiya hoon, sir. Aap batayein?"

    if "thank you" in command or "shukriya" in command:
        return "My pleasure, sir. Anytime."

    # 2. System Info
    if "time" in command:
        now = datetime.datetime.now().strftime("%I:%M %p")
        return f"Sir, abhi {now} baj rahe hain."

    if "date" in command or "tareekh" in command:
        today = datetime.datetime.now().strftime("%A, %d %B, %Y")
        return f"Sir, aaj {today} hai."

    if "battery" in command:
        return _get_battery_percentage()

    # 3. macOS Automation (AppleScript)
    if command.startswith("open"):
        app_name = command.replace("open", "").strip()
        if not app_name: return "Kaunsi app open karni hai, sir?"
        
        app_name_formatted = app_name.title()
        logging.info(f"Attempting to open app: {app_name_formatted}")
        
        success, msg = _run_applescript(f'tell application "{app_name_formatted}" to activate')
        if success: return f"{app_name_formatted} open kar raha hoon, sir."
        else:
            success, msg = _run_applescript(f'tell application "{app_name}" to activate')
            if success: return f"{app_name} open kar raha hoon, sir."
            else: return f"Sir, '{app_name}' ko open nahi kar paaya. Error: {msg}"

    if command.startswith("close") or command.startswith("quit"):
        app_name = command.replace("close", "").replace("quit", "").strip()
        if not app_name: return "Kaunsi app band karni hai, sir?"
        
        app_name_formatted = app_name.title()
        logging.info(f"Attempting to close app: {app_name_formatted}")
        
        success, msg = _run_applescript(f'tell application "{app_name_formatted}" to quit')
        if success: return f"Theek hai sir, {app_name_formatted} band kar diya."
        else: return f"Sir, '{app_name_formatted}' ko band nahi kar paaya. Shayad woh open hi nahi hai."

    # 4. Web Search
    if "google search" in command or "google par" in command:
        query = re.sub(r'google (search|par)', '', command, flags=re.IGNORECASE).strip()
        if not query: return "Google par kya search karna hai, sir?"
        webbrowser.open(f"https://google.com/search?q={query}")
        return f"Yeh rahe results Google par '{query}' ke liye."

    if "youtube par" in command or "play" in command and "youtube" in command:
        query = re.sub(r'youtube par|play|on youtube', '', command, flags=re.IGNORECASE).strip()
        if not query: return "YouTube par kya search/play karna hai, sir?"
        webbrowser.open(f"https://youtube.com/results?search_query={query}")
        return f"Sir, YouTube par '{query}' search kar raha hoon."

    # 5. Database Integration
    client_match = re.search(r'add (?:new |)client (?:named |)(.*) with age (\d+)', command, re.IGNORECASE)
    if client_match:
        name = client_match.group(1).strip()
        age = int(client_match.group(2).strip())
        return database_manager.add_client(name, age)

    get_client_match = re.search(r'(?:get|find) (?:client|info for) (.*)', command, re.IGNORECASE)
    if get_client_match:
        name = get_client_match.group(1).strip()
        return database_manager.get_client_info(name)

    # 6. Data Analysis
    analyze_match = re.search(r'analyze (.*\.csv)', command, re.IGNORECASE)
    if analyze_match:
        file_path = analyze_match.group(1).strip()
        return data_analyzer.analyze_csv(file_path)

    # 7. Fallback to GPT
    logging.info("No specific command matched. Sending to GPT Brain.")
    return gpt_brain.get_gpt_response(command)