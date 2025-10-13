# Lightweight routing stub for tests (no FastAPI dependency)
from typing import List, Tuple

# Agent Configuration (copied from router)
AGENTS = {
    "bengali_nlp": {"url": "http://127.0.0.1:8002", "name": "Bengali NLP", "type": "language"},
    "code_generation": {"url": "http://127.0.0.1:8003", "name": "Code Generation", "type": "coding"},
    "code_review": {"url": "http://127.0.0.1:8004", "name": "Code Review", "type": "coding"},
    "documentation": {"url": "http://127.0.0.1:8005", "name": "Documentation", "type": "writing"},
    "testing": {"url": "http://127.0.0.1:8006", "name": "Testing", "type": "coding"},
    "deployment": {"url": "http://127.0.0.1:8007", "name": "Deployment", "type": "infrastructure"},
    "voice_processor": {"url": "http://127.0.0.1:8014", "name": "Voice Processor", "type": "audio"}
}

OPENAI_MODELS = {
    "gpt-3.5-turbo": "bengali_nlp",
    "gpt-4": "code_review",
    "gpt-4-turbo": "testing",
    "codex": "code_generation",
    "davinci-codex": "deployment",
    "claude-instant": "documentation",
    "claude": "documentation",
    "tts-1": "voice_processor",
    "whisper-1": "voice_processor"
}

async def route_to_agent(model: str, messages: List[dict]) -> Tuple[str, str]:
    """Route request to appropriate agent based on model and content - test stub"""
    content = " ".join([msg.get('content','') for msg in messages if msg.get('role') == 'user'])
    content_lower = content.lower()

    # Bengali language detection (improved)
    bengali_count = sum(1 for ch in content if '\u0980' <= ch <= '\u09FF')
    alpha_count = sum(1 for ch in content if ch.isalpha())
    if bengali_count >= 3 or (alpha_count > 0 and (bengali_count / alpha_count) > 0.3):
        return "bengali_nlp", AGENTS["bengali_nlp"]["url"]

    review_keywords = ["review", "check", "analyze", "security", "bug", "error", "fix", "improve", "optimize"]
    if any(keyword in content_lower for keyword in review_keywords):
        return "code_review", AGENTS["code_review"]["url"]

    test_keywords = ["test", "unit test", "pytest", "assert", "mock", "coverage", "testing", "spec", "validate"]
    if any(keyword in content_lower for keyword in test_keywords):
        return "testing", AGENTS["testing"]["url"]

    deploy_keywords = ["deploy", "docker", "kubernetes", "server", "production", "infrastructure", "container", "ci/cd", "pipeline"]
    if any(keyword in content_lower for keyword in deploy_keywords):
        return "deployment", AGENTS["deployment"]["url"]

    doc_keywords = ["documentation", "doc", "readme", "api", "guide", "manual", "tutorial", "explain", "describe"]
    if any(keyword in content_lower for keyword in doc_keywords):
        return "documentation", AGENTS["documentation"]["url"]

    code_keywords = ["create", "generate", "write", "build", "function", "class", "def", "import", "code", "program", "script", "algorithm"]
    if any(keyword in content_lower for keyword in code_keywords):
        return "code_generation", AGENTS["code_generation"]["url"]

    audio_keywords = ["speech", "audio", "voice", "sound", "tts", "text-to-speech", "speak"]
    if any(keyword in content_lower for keyword in audio_keywords):
        return "voice_processor", AGENTS["voice_processor"]["url"]

    if model in OPENAI_MODELS:
        agent_key = OPENAI_MODELS[model]
        return agent_key, AGENTS[agent_key]["url"]

    return "code_generation", AGENTS["code_generation"]["url"]
