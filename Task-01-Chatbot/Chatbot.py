import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(dotenv_path=r"E:\Github\SharkStack AI Automation\.env")

API_KEY = os.getenv("GROQ_API_KEY") 
API_URL = "https://api.groq.com/openai/v1/chat/completions" 

# Conversation tracking with timestamps
conversation_log = []

def save_conversation():
    """Save conversation to a log file"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Tasks/Task-01-Chatbot/chat_log_{timestamp}.json"
    
    with open(filename, 'w') as f:
        json.dump(conversation_log, f, indent=2)
    print(f"\n✓ Conversation saved to {filename}")

def customer_support_bot(user_message, context_length=10):
    """
    Enhanced chatbot with conversation memory and logging
    
    Args:
        user_message: The user's input
        context_length: Number of previous messages to remember (default: 10)
    """
    
    # Log user message with timestamp
    conversation_log.append({
        "timestamp": datetime.now().isoformat(),
        "role": "user",
        "content": user_message
    })
    
    # Build conversation context (last N messages)
    messages = [
        {"role": "system", "content": "You are a helpful customer support agent for SharkStack Solutions. Keep answers short, polite, and professional."}
    ]
    
    # Add recent conversation history (smart context management)
    recent_messages = conversation_log[-(context_length * 2):] if len(conversation_log) > 2 else conversation_log
    for msg in recent_messages:
        if msg["role"] in ["user", "assistant"]:
            messages.append({"role": msg["role"], "content": msg["content"]})
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": messages,
        "temperature": 0.7,  # Balanced creativity
        "max_tokens": 500    # Limit response length
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()  # Raise error for bad status codes
        
        bot_reply = response.json()["choices"][0]["message"]["content"]
        
        # Log bot response
        conversation_log.append({
            "timestamp": datetime.now().isoformat(),
            "role": "assistant",
            "content": bot_reply
        })
        
        return bot_reply
        
    except requests.exceptions.Timeout:
        return "⚠ Request timed out. Please try again."
    except requests.exceptions.RequestException as e:
        return f"⚠ Connection error: {str(e)}"
    except KeyError:
        return "⚠ Unexpected API response format."
    except Exception as e:
        return f"⚠ Error: {str(e)}"

def main():
    """Main chatbot interface"""
    print("=" * 50)
    print("🤖 SharkStack Solutions - AI Support Agent")
    print("=" * 50)
    print("\nCommands:")
    print("  'exit' or 'quit' - End conversation")
    print("  'save' - Save conversation log")
    print("  'clear' - Clear conversation history")
    print("\nStart chatting below:\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
                
            # Handle special commands
            if user_input.lower() in ['exit', 'quit']:
                save_prompt = input("\nSave conversation before leaving? (y/n): ")
                if save_prompt.lower() == 'y':
                    save_conversation()
                print("👋 Thank you for contacting SharkStack Solutions!")
                break
                
            elif user_input.lower() == 'save':
                save_conversation()
                continue
                
            elif user_input.lower() == 'clear':
                conversation_log.clear()
                print("✓ Conversation history cleared.\n")
                continue
            
            # Get bot response
            bot_response = customer_support_bot(user_input)
            print(f"Bot: {bot_response}\n")
            
        except KeyboardInterrupt:
            print("\n\n⚠ Interrupted. Exiting...")
            break

if __name__ == "__main__":
    main()