import os
import logging
from typing import Tuple

logger = logging.getLogger("ai_router")


def _chat_gemini(prompt: str) -> Tuple[str, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip() or "gemini-2.0-flash"
    if not api_key:
        return "", "missing GEMINI_API_KEY"

    try:
        from google import genai

        logger.info("Trying Gemini model=%s", model)
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=model, contents=prompt)
        text = getattr(response, "text", "")
        if text:
            logger.info("Gemini success model=%s chars=%d", model, len(text))
            return text.strip(), ""
        return "", f"empty response from Gemini model={model}"
    except Exception as exc:
        return "", f"Gemini error: {exc}"


def _chat_ollama(prompt: str) -> Tuple[str, str]:
    model = os.getenv("OLLAMA_MODEL", "llama3.1").strip() or "llama3.1"

    try:
        import ollama

        logger.info("Trying Ollama model=%s", model)
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        logger.info(
            "Ollama success model=%s chars=%d",
            model,
            len(response["message"]["content"]),
        )
        return response["message"]["content"].strip(), ""
    except Exception as exc:
        return "", f"Ollama error (model={model}): {exc}"


def chat(prompt: str) -> str:
    """
    Route chat to configured provider.

    AI_PROVIDER options:
      - gemini (Gemini only)
      - ollama (Ollama only)
      - gemini_then_ollama (default)
      - ollama_then_gemini
    """
    provider = os.getenv("AI_PROVIDER", "gemini_then_ollama").strip().lower()
    if provider not in {"gemini", "ollama", "gemini_then_ollama", "ollama_then_gemini"}:
        provider = "gemini_then_ollama"
    logger.info("AI provider route=%s", provider)

    errors = []

    if provider == "gemini":
        text, err = _chat_gemini(prompt)
        if text:
            return text
        errors.append(err)
    elif provider == "ollama":
        text, err = _chat_ollama(prompt)
        if text:
            return text
        errors.append(err)
    elif provider == "gemini_then_ollama":
        text, err = _chat_gemini(prompt)
        if text:
            return text
        errors.append(err)
        text, err = _chat_ollama(prompt)
        if text:
            return text
        errors.append(err)
    else:
        text, err = _chat_ollama(prompt)
        if text:
            return text
        errors.append(err)
        text, err = _chat_gemini(prompt)
        if text:
            return text
        errors.append(err)

    compact_errors = "; ".join([e for e in errors if e]) or "unknown error"
    return (
        "AI backend unavailable. "
        "Set GEMINI_API_KEY for fast replies or run Ollama locally. "
        f"Details: {compact_errors}"
    )
