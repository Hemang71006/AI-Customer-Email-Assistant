from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import GEMINI_MODEL, GOOGLE_API_KEY, MAX_OUTPUT_TOKENS


def get_llm() -> ChatGoogleGenerativeAI:
    # Check for missing settings and the sample API key before creating the client.
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "your_api_key_here":
        raise ValueError("Set GOOGLE_API_KEY in .env before testing Gemini.")
    if not GEMINI_MODEL:
        raise ValueError("Set GEMINI_MODEL in .env before testing Gemini.")

    # Create a LangChain chat client for the selected Gemini model.
    return ChatGoogleGenerativeAI(
        model=GEMINI_MODEL, api_key=GOOGLE_API_KEY, max_output_tokens=MAX_OUTPUT_TOKENS
    )


# Run the connection test only when this module is executed directly.
if __name__ == "__main__":
    try:
        llm = get_llm()
    except ValueError:
        raise SystemExit("Check GOOGLE_API_KEY and GEMINI_MODEL in .env.") from None

    try:
        response = llm.invoke("Reply with only the words: Connection successful")
        print(response.text)
    except Exception as error:
        # Show only the error type to avoid printing sensitive request details.
        raise SystemExit(
            f"Gemini request failed ({type(error).__name__}). "
            "Check your API key, model, network and quota."
        ) from None
