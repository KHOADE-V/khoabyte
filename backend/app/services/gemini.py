from itertools import count
from threading import Lock

from google import genai
from app.config import GEMINI_API_KEYS, GEMINI_MODEL

SYSTEM_NOTE = (
    "Você é o assistente analítico do KHOABYTE. Analise apenas dados públicos "
    "fornecidos pelo usuário ou coletados por fontes públicas. Diferencie fatos, "
    "inferências e lacunas. Nunca invente resultados, identidades ou relações. "
    "Não auxilie invasão, perseguição, doxxing, obtenção de credenciais ou acesso "
    "não autorizado. Seja claro sobre limitações e cite as fontes presentes no contexto."
)

# Rotação simples entre as chaves configuradas. As chaves nunca são exibidas nos erros.
_counter = count()
_counter_lock = Lock()


def _next_start(total: int) -> int:
    with _counter_lock:
        return next(_counter) % total


async def analyze(prompt: str, evidence: str):
    if not GEMINI_API_KEYS:
        raise RuntimeError("Nenhuma chave Gemini configurada. Preencha GEMINI_API_KEYS no .env.")

    contents = (
        f"{SYSTEM_NOTE}\n\nDADOS DE CONTEXTO:\n{evidence[:25000]}"
        f"\n\nPERGUNTA:\n{prompt}"
    )
    start = _next_start(len(GEMINI_API_KEYS))
    last_error = None

    for offset in range(len(GEMINI_API_KEYS)):
        api_key = GEMINI_API_KEYS[(start + offset) % len(GEMINI_API_KEYS)]
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=contents,
            )
            return response.text or "O modelo não retornou texto."
        except Exception as exc:
            # Tenta a próxima chave; não registra nem devolve o segredo.
            last_error = exc

    raise RuntimeError(
        f"Todas as {len(GEMINI_API_KEYS)} chave(s) Gemini falharam. "
        "Confira se estão ativas, se têm cota disponível e se o modelo está habilitado."
    ) from last_error
