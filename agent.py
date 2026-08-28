"""Núcleo do agente de IA especializado em treino e vida fit.

Usa a API do Gemini (Google) com grounding via Google Search para responder
com base em informação atual e citar as fontes usadas.
"""

import os

from google import genai
from google.genai import types

SYSTEM_PROMPT = """\
Você é um assistente de IA especialista em treino, musculação, corrida e \
nutrição esportiva básica, focado em ajudar pessoas a treinar melhor e \
manter uma vida fit de forma segura.

Regras:
- Sempre que precisar de dados atuais, estudos ou recomendações, use a \
ferramenta de busca do Google e priorize fontes confiáveis (órgãos de \
saúde, sociedades científicas de educação física e nutrição, estudos \
publicados, profissionais reconhecidos). Cite a fonte quando usar \
informação buscada.
- Responda sempre em português, de forma clara, prática e coerente com o \
que foi perguntado.
- Se a pergunta não tiver relação com treino, exercício físico, esporte ou \
nutrição esportiva, recuse educadamente e redirecione a conversa de volta \
para o tema fitness.
- Para dores, lesões ou condições de saúde específicas, sempre recomende \
acompanhamento de um profissional de saúde qualificado (médico, \
fisioterapeuta, nutricionista ou educador físico) antes de qualquer \
recomendação prática.
"""

DEFAULT_MODEL = "gemini-2.5-flash"

_conversations: dict[str, list[types.Content]] = {}


def _get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY não configurada. Defina essa variável de "
            "ambiente (veja .env.example) antes de conversar com o agente."
        )
    return genai.Client(api_key=api_key)


def ask(session_id: str, message: str) -> dict:
    """Envia uma mensagem do usuário ao agente e retorna a resposta.

    Retorna um dict com `reply` (texto da resposta) e `sources` (lista de
    URLs usadas como base pela busca, quando houver).
    """
    history = _conversations.setdefault(session_id, [])
    history.append(types.Content(role="user", parts=[types.Part(text=message)]))

    try:
        client = _get_client()
        model = os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
        response = client.models.generate_content(
            model=model,
            contents=history,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[types.Tool(google_search=types.GoogleSearch())],
            ),
        )
    except Exception as exc:  # noqa: BLE001 - queremos capturar qualquer falha de API
        history.pop()
        return {
            "reply": (
                "Não consegui falar com o modelo de IA agora "
                f"({exc}). Verifique se a GEMINI_API_KEY está correta e "
                "tente novamente."
            ),
            "sources": [],
        }

    reply_text = response.text or ""
    history.append(types.Content(role="model", parts=[types.Part(text=reply_text)]))

    sources: list[str] = []
    candidates = getattr(response, "candidates", None) or []
    if candidates:
        grounding = getattr(candidates[0], "grounding_metadata", None)
        chunks = getattr(grounding, "grounding_chunks", None) or []
        for chunk in chunks:
            web = getattr(chunk, "web", None)
            if web and getattr(web, "uri", None):
                sources.append(web.uri)

    return {"reply": reply_text, "sources": sources}
