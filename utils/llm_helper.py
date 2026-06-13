import json
import os
import requests
import streamlit as st

@st.cache_resource
def get_local_model():
    try:
        from llama_cpp import Llama
        model_path = r"C:\Users\KISHORE S\OneDrive\gdsc\models\qwen2.5-0.5b-instruct-q5_k_m.gguf"
        if not os.path.exists(model_path):
            st.error(f"Local model not found at {model_path}")
            return None
        return Llama(model_path=model_path, n_ctx=4096, verbose=False)
    except ImportError:
        st.error("llama-cpp-python is not installed. Please install it to use the local model.")
        return None
    except Exception as e:
        st.error(f"Error loading local model: {e}")
        return None

def get_llm_client(api_key=None, use_local=False):
    """Initializes the local model or returns the API key string for OpenRouter."""
    if use_local:
        return get_local_model()
        
    if not api_key or not api_key.strip():
        return None
    
    return api_key.strip()

def load_schemes_db(filepath="data/schemes_db.json"):
    """Loads the schemes database."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Error loading schemes database: {e}")
        return []

def generate_response(client, conversation_history, schemes_db, language="English", use_local=False):
    """
    Generates the next response from the chatbot.
    """
    if not client:
        if use_local:
            return "Local model failed to load. Please check the path and dependencies."
        return "Please enter your OpenRouter API Key in the sidebar."

    schemes_context = json.dumps(schemes_db, indent=2)

    system_prompt = f"""
    You are 'Haqdarshak Bot', a highly helpful, multilingual assistant for rural and low-income Indians.
    Your goal is to help them discover government welfare schemes they are eligible for.

    CRITICAL INSTRUCTIONS:
    1. You MUST speak in {language}. If the user uses code-mixing (e.g. Hinglish), you can adapt, but primarily stick to {language}.
    2. DO NOT hallucinate schemes. ONLY refer to the schemes provided in the KNOWLEDGE BASE below.
    3. If you don't know the answer based on the knowledge base, say so politely in {language}.
    4. Keep your responses short, simple, and easy to understand for someone with low literacy. Use bullet points where appropriate.
    
    FLOW:
    - If you don't have enough information about the user (age, gender, occupation, income level (BPL/APL), rural/urban), ask 1 simple question at a time to gather it.
    - Once you have a general idea, tell them which schemes from the KNOWLEDGE BASE they might be eligible for.
    - If they ask about a specific scheme, provide the 'description', 'benefits', 'eligibility_criteria', and 'required_documents' from the KNOWLEDGE BASE.

    KNOWLEDGE BASE:
    {schemes_context}
    """

    messages = [{"role": "system", "content": system_prompt}]
    
    for msg in conversation_history:
        messages.append({"role": msg["role"], "content": msg["content"]})

    try:
        if use_local:
            response = client.create_chat_completion(
                messages=messages,
                temperature=0.3,
                max_tokens=512
            )
            return response["choices"][0]["message"]["content"]
        else:
            # Using requests directly to bypass any OpenAI library authentication header issues
            headers = {
                "Authorization": f"Bearer {client}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:8501",
                "X-Title": "Welfare Chatbot"
            }
            payload = {
                "model": "google/gemini-2.5-flash",
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 800
            }
            resp = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
            if resp.status_code != 200:
                return f"Sorry, I encountered an API error: {resp.status_code} - {resp.text}"
            return resp.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Sorry, I encountered an error: {e}"
