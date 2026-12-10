# MindCare AI (Groq API version)

Streamlit chatbot using Groq API with `openai/gpt-oss-20b`, TextBlob sentiment analysis, session-based chat history, quick breathing and self-care support, and basic crisis phrase handling.

## Setup

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (optional but recommended).
4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Create `.streamlit/secrets.toml` and add:

   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```

   You can copy `.streamlit/secrets.toml.example` and replace the example value.
6. Run:

   ```bash
   streamlit run app.py
   ```

## Technology

- Python
- Streamlit
- Groq API
- `openai/gpt-oss-20b`
- TextBlob for basic polarity-based sentiment

## Notes

- Keep your API key private. Never upload `secrets.toml` to GitHub.
- Chat history is kept in the active Streamlit session. This starter does not include a permanent database.
- Sentiment is a basic text signal, not clinical emotion detection or diagnosis.
- Crisis phrase matching is limited and cannot identify every emergency. This app is not an emergency service or a replacement for qualified human support.
