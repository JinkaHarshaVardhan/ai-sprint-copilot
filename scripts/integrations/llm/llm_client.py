import re

import requests

from scripts.backend.config import (
    LLM_PROVIDER,
    OLLAMA_MODEL,
    OLLAMA_HOST
)


def is_ollama_available():

    try:

        response = requests.get(
            f"{OLLAMA_HOST}/api/tags",
            timeout=3
        )

        return response.status_code == 200

    except requests.RequestException:

        return False


def _generate_ollama(
    system_prompt,
    user_prompt
):

    url = f"{OLLAMA_HOST}/api/chat"

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "stream": False
    }

    response = requests.post(
        url,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    return data["message"]["content"].strip()


def _generate_claude(
    system_prompt,
    user_prompt
):

    raise NotImplementedError(
        "Claude provider is not implemented yet."
    )


def _generate_gemini(
    system_prompt,
    user_prompt
):

    raise NotImplementedError(
        "Gemini provider is not implemented yet."
    )


def _generate_openai(
    system_prompt,
    user_prompt
):

    raise NotImplementedError(
        "OpenAI provider is not implemented yet."
    )


_PROVIDERS = {
    "ollama": _generate_ollama,
    "claude": _generate_claude,
    "gemini": _generate_gemini,
    "openai": _generate_openai
}


def generate_response(
    system_prompt,
    user_prompt
):

    provider = (LLM_PROVIDER or "ollama").lower()

    if provider not in _PROVIDERS:

        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )

    generator = _PROVIDERS[provider]

    return generator(
        system_prompt,
        user_prompt
    )


def parse_sections(text):

    sections = {
        "narrative": "",
        "health_explanation": "",
        "recommendations": "",
        "priority": "",
        "risk_explanation": "",
        "refined_answer": ""
    }

    patterns = {
        "narrative": r"NARRATIVE:\s*(.*?)(?=\n[A-Z_]+:|$)",
        "health_explanation": (
            r"HEALTH(?:_EXPLANATION)?:\s*"
            r"(.*?)(?=\n[A-Z_]+:|$)"
        ),
        "recommendations": (
            r"RECOMMENDATIONS:\s*"
            r"(.*?)(?=\n[A-Z_]+:|$)"
        ),
        "priority": r"PRIORITY:\s*(.*?)(?=\n[A-Z_]+:|$)",
        "risk_explanation": (
            r"RISK(?:_EXPLANATION)?:\s*"
            r"(.*?)(?=\n(?:PRIORITY|RECOMMENDATIONS|[A-Z_]+):|$)"
        ),
        "refined_answer": (
            r"REFINED_ANSWER:\s*"
            r"(.*?)(?=\n[A-Z_]+:|$)"
        )
    }

    for key, pattern in patterns.items():

        match = re.search(
            pattern,
            text,
            re.DOTALL | re.IGNORECASE
        )

        if match:

            sections[key] = match.group(1).strip()

    return sections
