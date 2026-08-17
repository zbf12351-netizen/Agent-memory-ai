from typing import Any, Dict, List, Optional, Sequence, Union


try:
    import ollama
except ImportError:  # pragma: no cover
    ollama = None


try:
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover
    SentenceTransformer = None


class MemoryEmbedding:
    """Memory embedding helper for Ollama and optional sentence-transformers fallback."""

    def __init__(
        self,
        model: str = "nomic-embed-text",
        backend: str = "ollama",
        sentence_transformers_model: str = "all-MiniLM-L6-v2",
        dimensions: Optional[int] = None,
    ):
        self.model = model
        self.backend = backend
        self.sentence_transformers_model = sentence_transformers_model
        self.dimensions = dimensions
        self._st_model: Optional[SentenceTransformer] = None

        if self.backend == "ollama" and ollama is None:
            raise ImportError(
                "Ollama SDK is required for Ollama backend. Install with `pip install ollama`."
            )

        if self.backend == "sentence_transformers" and SentenceTransformer is None:
            raise ImportError(
                "sentence-transformers is required for the sentence_transformers backend. "
                "Install with `pip install sentence-transformers`."
            )

    def embed(self, texts: Union[str, Sequence[str]]) -> Union[List[float], List[List[float]]]:
        """Convert text or a list of texts to embedding vectors."""
        if isinstance(texts, str):
            input_data = texts
        else:
            input_data = list(texts)

        if self.backend == "ollama":
            return self._embed_ollama(input_data)

        return self._embed_sentence_transformers(input_data)

    def embed_memory_item(self, memory_item: Dict[str, Any]) -> List[float]:
        """Create an embedding for a single memory item."""
        text = self._memory_to_text(memory_item)
        return self.embed(text)  # type: ignore[return-value]

    def embed_memory_store(self, memory_store: Dict[str, Any]) -> Dict[str, List[float]]:
        """Embed each memory entry from a memory store."""
        embeddings: Dict[str, List[float]] = {}
        for key, item in memory_store.items():
            try:
                embeddings[key] = self.embed_memory_item(item)
            except Exception:
                continue
        return embeddings

    def _embed_ollama(self, input_data: Union[str, List[str]]) -> Union[List[float], List[List[float]]]:
        try:
            response = ollama.embed(
                model=self.model,
                input=input_data,
                dimensions=self.dimensions,
            )
        except Exception as exc:
            message = str(exc).lower()
            if (
                "embeddings" in message
                and SentenceTransformer is not None
                and self.backend == "ollama"
            ):
                return self._embed_sentence_transformers(input_data)
            raise

        embeddings = getattr(response, "embeddings", None)
        if embeddings is None:
            embeddings = response.dict().get("embeddings")

        if isinstance(input_data, str):
            if isinstance(embeddings, list) and len(embeddings) == 1:
                return list(embeddings[0])
            return list(embeddings)

        return [list(item) for item in embeddings]

    def _embed_sentence_transformers(
        self, input_data: Union[str, List[str]]
    ) -> Union[List[float], List[List[float]]]:
        if self._st_model is None:
            if SentenceTransformer is None:
                raise ImportError(
                    "sentence-transformers is not installed. Install with `pip install sentence-transformers`."
                )
            self._st_model = SentenceTransformer(self.sentence_transformers_model)

        if isinstance(input_data, str):
            vector = self._st_model.encode(input_data, convert_to_numpy=False)
            return list(vector)

        vectors = self._st_model.encode(input_data, convert_to_numpy=False)
        return [list(vec) for vec in vectors]

    def _memory_to_text(self, memory_item: Dict[str, Any]) -> str:
        """Serialize a memory item to text for embedding."""
        parts: List[str] = []
        if not isinstance(memory_item, dict):
            return str(memory_item)

        if "value" in memory_item:
            value = memory_item["value"]
            if isinstance(value, list):
                parts.extend(str(item) for item in value if item is not None)
            else:
                parts.append(str(value))

        for field in ["source", "importance", "confidence", "created_time", "updated_time"]:
            if field in memory_item:
                parts.append(f"{field}:{memory_item[field]}")

        return " ".join(parts).strip()
