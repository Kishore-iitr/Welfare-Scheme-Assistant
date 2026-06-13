import streamlit as st
from utils.llm_helper import get_llm_client, load_schemes_db, generate_response
from utils.export_helper import format_conversation_for_export, summarize_for_sms, send_sms

# Configure page
st.set_page_config(
    page_title="Welfare Scheme Assistant",
    page_icon="🇮🇳",
    layout="centered"
)

# Custom CSS for a better UI look
st.markdown("""
<style>
    .stChatFloatingInputContainer {
        padding-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.title("🇮🇳 Haqdarshak: Welfare Scheme Assistant")
st.markdown("Discover government schemes you are eligible for in your own language.")

# Sidebar for Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Model Provider Selection
    model_provider = st.radio("Model Provider", ["OpenRouter", "Local GGUF Model"])
    use_local = (model_provider == "Local GGUF Model")
    
    api_key = ""
    if not use_local:
        # API Key Input
        api_key = st.text_input("OpenRouter API Key", type="password", help="Enter your OpenRouter API key to use the LLM.")
        if api_key:
            st.session_state.api_key = api_key
    else:
        st.info("Using local model: qwen2.5-0.5b-instruct-q5_k_m.gguf")
    
    # Language Selector
    language = st.selectbox(
        "Preferred Language / पसंदीदा भाषा",
        ["English", "Hindi (हिन्दी)", "Marathi (मराठी)", "Tamil (தமிழ்)", "Bengali (বাংলা)"]
    )
    st.session_state.language = language

    st.markdown("---")
    st.header("📱 SMS Export Settings")
    twilio_sid = st.text_input("Twilio Account SID", type="password")
    twilio_auth = st.text_input("Twilio Auth Token", type="password")
    twilio_from = st.text_input("Twilio Phone Number", help="e.g. +1234567890")
    
    st.session_state.twilio_sid = twilio_sid
    st.session_state.twilio_auth = twilio_auth
    st.session_state.twilio_from = twilio_from

    st.markdown("---")
    st.markdown("### How it works")
    st.markdown("1. Select your model provider and language.")
    st.markdown("2. Chat with the bot to check eligibility.")
    st.markdown("3. Download the checklist or send it via SMS.")

# Initialize session state variables
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "api_key" not in st.session_state:
    st.session_state.api_key = ""

# Load Knowledge Base
schemes_db = load_schemes_db()

# Main Chat Interface
if not use_local and not st.session_state.api_key:
    st.warning("⚠️ Please enter your OpenRouter API Key in the sidebar to start.")
else:
    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Initial greeting if no messages
    if len(st.session_state.messages) == 0:
        greeting = "Namaste! I can help you find government schemes you are eligible for. Could you tell me your age and occupation?"
        
        client = get_llm_client(st.session_state.api_key if not use_local else None, use_local=use_local)
        
        with st.spinner("Initializing..."):
             initial_prompt = f"Say a polite greeting in {st.session_state.language} asking the user for their age, gender, and occupation to help find welfare schemes."
             
             try:
                 if use_local and client:
                     response = client.create_chat_completion(
                         messages=[{"role": "user", "content": initial_prompt}],
                         max_tokens=200
                     )
                     first_msg = response["choices"][0]["message"]["content"]
                 elif not use_local and client:
                     import requests
                     resp = requests.post(
                         "https://openrouter.ai/api/v1/chat/completions",
                         headers={"Authorization": f"Bearer {client}"},
                         json={
                             "model": "google/gemini-2.5-flash",
                             "messages": [{"role": "user", "content": initial_prompt}],
                             "max_tokens": 200
                         }
                     )
                     if resp.status_code == 200:
                         first_msg = resp.json()["choices"][0]["message"]["content"]
                     else:
                         first_msg = greeting
                 else:
                     first_msg = greeting
             except Exception as e:
                 first_msg = greeting # Fallback
                 
        st.session_state.messages.append({"role": "assistant", "content": first_msg})
        st.rerun()

    # React to user input
    if prompt := st.chat_input("Type your message here..."):
        # Display user message in chat message container
        st.chat_message("user").markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        client = get_llm_client(st.session_state.api_key if not use_local else None, use_local=use_local)
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response_text = generate_response(
                    client=client,
                    conversation_history=st.session_state.messages,
                    schemes_db=schemes_db,
                    language=st.session_state.language,
                    use_local=use_local
                )
                st.markdown(response_text)
                
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response_text})

    # Export Section
    st.markdown("---")
    st.subheader("Offline Export Options")
    col1, col2 = st.columns(2)
    
    with col1:
        # Download Checklist Button
        export_data = format_conversation_for_export(st.session_state.messages)
        st.download_button(
            label="⬇️ Download Full Checklist",
            data=export_data,
            file_name="welfare_scheme_checklist.txt",
            mime="text/plain"
        )
        
    with col2:
        # SMS Form
        with st.form("sms_form"):
            target_phone = st.text_input("Send to Mobile Number", placeholder="+91...")
            submit_sms = st.form_submit_button("📱 Send SMS Summary")
            
            if submit_sms:
                if not target_phone:
                    st.error("Please enter a phone number.")
                else:
                    with st.spinner("Generating short summary..."):
                        if use_local:
                            sms_body = "Mock local summary: Bring Aadhaar & Bank Details to CSC for PM-KISAN & Ayushman Bharat."
                        else:
                            sms_body = summarize_for_sms(
                                api_key=st.session_state.api_key,
                                conversation_history=st.session_state.messages,
                                language=st.session_state.language
                            )
                    
                    with st.spinner("Sending SMS via Twilio..."):
                        success, result_msg = send_sms(
                            twilio_sid=st.session_state.twilio_sid,
                            twilio_auth=st.session_state.twilio_auth,
                            twilio_from=st.session_state.twilio_from,
                            target_number=target_phone,
                            message_body=sms_body
                        )
                        if success:
                            st.success(result_msg)
                        else:
                            st.error(result_msg)
