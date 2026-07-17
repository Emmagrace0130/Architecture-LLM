import httpx

from app.core.config import Settings


class OllamaClient:
    """Thin client for a remote Ollama server, optionally behind HTTP basic auth."""

    def __init__(self, settings: Settings):
        auth = None
        if settings.ollama_username and settings.ollama_password:
            auth = (settings.ollama_username, settings.ollama_password)

        self._client = httpx.AsyncClient(
            base_url=settings.ollama_base_url,
            auth=auth,
            timeout=httpx.Timeout(connect=10.0, read=120.0, write=10.0, pool=10.0),
        )
        self.default_model = settings.ollama_model
        self.embedding_model = settings.embedding_model_id

    async def embed(self, inputs: list[str], model: str | None = None) -> list[list[float]]:
        """Return one embedding vector per input string."""
        payload = {"model": model or self.embedding_model, "input": inputs}
        resp = await self._client.post("/api/embed", json=payload)
        resp.raise_for_status()
        return resp.json()["embeddings"]

    async def list_models(self) -> list[str]:
        resp = await self._client.get("/api/tags")
        resp.raise_for_status()
        return [m["name"] for m in resp.json().get("models", [])]

    async def chat(
        self,
        messages: list[dict],
        model: str | None = None,
        *,
        json_format: bool = False,
        temperature: float | None = None,
    ) -> str:
        payload: dict = {
            "model": model or self.default_model,
            "messages": messages,
            "stream": False,
        }
        if json_format:
            # Ollama constrains output to valid JSON when format="json".
            payload["format"] = "json"
        if temperature is not None:
            payload["options"] = {"temperature": temperature}
        resp = await self._client.post("/api/chat", json=payload)
        resp.raise_for_status()
        return resp.json()["message"]["content"]

    async def aclose(self) -> None:
        await self._client.aclose()
