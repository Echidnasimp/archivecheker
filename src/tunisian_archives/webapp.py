"""Local server-rendered BM25 explorer; retrieval only, no generated answers."""

from pathlib import Path
from typing import Annotated, Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .bm25 import BM25, TOKENIZATION_VERSION
from .chunking import DEFAULT_MANIFEST, DEFAULT_OUTPUT, load_chunks

ROOT = Path(__file__).parent


def create_app(
    index: BM25 | None = None,
    *,
    chunks: Path = DEFAULT_OUTPUT,
    manifest: Path = DEFAULT_MANIFEST,
) -> FastAPI:
    if index is None:
        rows, metadata = load_chunks(chunks, manifest)
        index = BM25(rows, metadata)
    engine = index
    app = FastAPI(title="Tunisian Archives Explorer", docs_url="/docs")
    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
    templates = Jinja2Templates(directory=ROOT / "templates")

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "engine": "BM25",
            "chunk_count": len(engine.chunks),
            "page_count": engine.metadata.get("page_count"),
            "manifest_sha256": engine.metadata.get("manifest_sha256"),
            "chunks_sha256": engine.metadata.get("chunks_sha256"),
            "tokenization_version": TOKENIZATION_VERSION,
            "parameters": {"k1": engine.k1, "b": engine.b},
            "documents": engine.metadata.get("corpus_summary", []),
        }

    @app.get("/api/search")
    def api_search(
        q: Annotated[str, Query(min_length=1, max_length=500)],
        limit: Annotated[int, Query(ge=1, le=50)] = 5,
    ) -> dict[str, Any]:
        if not q.strip():
            raise HTTPException(422, "Query must contain non-whitespace characters")
        results = engine.search(q.strip(), limit)
        return {
            "query": q.strip(),
            "engine": "BM25",
            "count": len(results),
            "manifest_sha256": engine.metadata.get("manifest_sha256"),
            "results": results,
        }

    @app.get("/", response_class=HTMLResponse)
    def home(
        request: Request,
        q: Annotated[str, Query(max_length=500)] = "",
        limit: Annotated[int, Query(ge=1, le=50)] = 5,
    ) -> HTMLResponse:
        query = q.strip()
        results = engine.search(query, limit) if query else []
        return templates.TemplateResponse(
            request=request,
            name="search.html",
            context={
                "query": query,
                "limit": limit,
                "results": results,
                "metadata": engine.metadata,
                "chunk_count": len(engine.chunks),
            },
        )

    return app
