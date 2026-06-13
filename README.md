# 🇮🇳 Haqdarshak: AI-Based Multilingual Chatbot for Welfare Scheme Awareness


DEMO : [LINK](https://iitracin-my.sharepoint.com/:f:/g/personal/kishore_s_ph_iitr_ac_in/IgDjkXcnwXndSJi1OIQHWosUAU5XQ8xqB4uG2nA72m8CIkI?e=mmORTn)


##  Overview
India runs over 950 central and state welfare schemes. However, a massive awareness gap exists—fewer than 40% of eligible rural beneficiaries know about the schemes they qualify for. The bottlenecks are information asymmetry, language barriers, and intimidating documentation.

**Haqdarshak** is a low-bandwidth, multilingual conversational assistant built to solve this problem. It helps rural users discover schemes they're eligible for, understand the required documents, and walk through the application process entirely in their native language and dialect.

##  Features
- **Multilingual Support**: Chat seamlessly in English, Hindi, Marathi, Tamil, or Bengali. Supports natural code-mixing (e.g., Hinglish).
- **Intelligent Profiling**: Asks 4-5 simple questions to determine eligibility without overwhelming the user.
- **Grounded Responses (RAG)**: Uses a strict Retrieval-Augmented Generation approach. It references a local scheme database (`data/schemes_db.json`) to completely eliminate LLM hallucination. It will simply state it does not know if a scheme isn't in its database.
- **Offline Exports**:
  - **SMS Summaries**: Integrates with Twilio to send a highly compressed, offline SMS containing the eligible schemes and required documents to a ₹500 keypad phone. Includes a "Mock Mode" for easy demoing without API keys.
  - **Downloadable Checklists**: Click to download the entire conversation and document checklist as a `.txt` file for printing at a Common Service Centre (CSC).
- **Dual LLM Engine**: Toggle between using cloud-based models via OpenRouter or running entirely offline using local GGUF models via `llama-cpp-python`.

##  Architecture
- **Frontend**: Streamlit
- **LLM Layer**: OpenRouter (Gemini 2.5 Flash) OR Local GGUF (e.g., Qwen 2.5)
- **Knowledge Base**: Local JSON (`schemes_db.json`) containing high-impact schemes like PM-KISAN, Ayushman Bharat, MGNREGA, and PMAY.
- **SMS Gateway**: Twilio REST API

##  Setup & Installation

1. **Clone the repository and navigate to the directory**:
   ```bash
   cd "path/to/NSS"
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: The `llama-cpp-python` package requires C++ Build Tools to install from source. If you encounter errors, you can safely ignore them if you plan to use OpenRouter, or install a pre-compiled wheel for your system).*

3. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

##  Usage

### 1. Using OpenRouter (Recommended for Demos)
- Select **OpenRouter** as the Model Provider in the sidebar.
- Enter your OpenRouter API Key.
- Select your preferred language and start chatting.

### 2. Using Local Offline Models
- Ensure `llama-cpp-python` is successfully installed.
- Ensure you have downloaded a `.gguf` model file and updated the `model_path` in `utils/llm_helper.py`.
- Select **Local GGUF Model** from the sidebar. No API keys or internet connection required.

### 3. Testing SMS Features
- If you have a Twilio Account, enter your SID, Auth Token, and Twilio Phone Number in the sidebar. Entering a target phone number will send a real SMS.
- **Mock Mode**: For hackathon presentations, simply leave the Twilio credentials blank. Entering a phone number and clicking send will simulate the SMS generation and display the exact 160-character summary on the screen without needing credits.

##  Impact
If adopted by a single district administration with 10,000 beneficiaries, even a 20% lift in scheme uptake translates to crores of rupees in entitlements reaching households that currently miss out—preventing medical-debt spirals and providing crucial income support.
