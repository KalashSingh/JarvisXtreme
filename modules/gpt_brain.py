# JARVIS_XTREME/modules/gpt_brain.py
import openai
import config
import logging

# Conversation history - for contextual memory
conversation_history = [
    {
        "role": "system",
        "content": "You are JARVIS XTREME, a futuristic AI assistant for macOS. Your user is your boss. "
                   "Respond in natural, friendly, and slightly witty Hinglish (a mix of Hindi and English). "
                   "Be concise, helpful, and act like a world-class assistant."
                   "Example: 'Sir, kaam ho gaya.' or 'Boss, yeh file mil gayi.' or 'Kya baat hai, sir!'."
    }
]

try:
    openai.api_key = config.OPENAI_API_KEY
    if not openai.api_key.startswith('sk-'):
        logging.warning("OpenAI API key missing or invalid.")
    logging.info("GPT Brain module loaded.")
except Exception as e:
    logging.error(f"Failed to set OpenAI API key: {e}")
    openai.api_key = None

def get_gpt_response(prompt):
    """GPT se conversational response leta hai."""
    if not openai.api_key or not openai.api_key.startswith('sk-'):
        return "Sir, mera dimaag (OpenAI) abhi connect nahi ho paa raha hai. Config check karein."

    try:
        # Context maintain karne ke liye history update karein
        conversation_history.append({"role": "user", "content": prompt})
        
        response = openai.chat.completions.create(
            model="gpt-4o", # Best model for fast, multimodal, and Hinglish tasks
            messages=conversation_history,
            temperature=0.7,
        )
        
        ai_response = response.choices[0].message.content.strip()
        
        # Response ko bhi history mein add karein
        conversation_history.append({"role": "assistant", "content": ai_response})
        
        # History ko zyada lamba hone se rokein
        if len(conversation_history) > 21: # (1 system + 10 user + 10 assistant)
            conversation_history.pop(1) 
            conversation_history.pop(1)
            
        logging.info(f"GPT Response: {ai_response}")
        return ai_response

    except openai.AuthenticationError:
        logging.error("OpenAI Authentication Failed. Check API Key.")
        return "Sir, aapka OpenAI key galat hai. Please config file check karein."
    except Exception as e:
        logging.error(f"Error getting GPT response: {e}")
        return f"Sir, mujhe response generate karne mein error aa raha hai: {e}"