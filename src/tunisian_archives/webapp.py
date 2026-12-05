"""Local page search and canonical archival reader; the chunk API stays compatible."""

from pathlib import Path
from typing import Annotated, Any, Literal
from urllib.parse import urlencode

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .archival_reader import Archive, highlight, page_search, search_url
from .bm25 import BM25, TOKENIZATION_VERSION, tokens
from .chunking import DEFAULT_MANIFEST, DEFAULT_OUTPUT, load_chunks

ROOT = Path(__file__).parent


def create_app(
    index: BM25 | None = None,
    *,
    chunks: Path = DEFAULT_OUTPUT,
    manifest: Path = DEFAULT_MANIFEST,
    archive: Archive | None = None,
) -> FastAPI:
    if index is None:
        rows, metadata = load_chunks(chunks, manifest)
        index = BM25(rows, metadata)
    engine = index
    app = FastAPI(title="Tunisian Archives Explorer", docs_url="/docs")
    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
    templates = Jinja2Templates(directory=ROOT / "templates")
    templates.env.filters["highlight"] = highlight
    templates.env.globals["search_url"] = search_url
    templates.env.globals["urlencode"] = urlencode
    shelf = engine.metadata.get("corpus_summary", [])

    def repository() -> Archive:
        nonlocal archive
        if archive is None:
            archive = Archive(manifest)
        return archive

    def document_record(ark: str) -> dict[str, Any]:
        try:
            return repository().document(ark)
        except KeyError:
            raise HTTPException(404, "Document not in this archive") from None

    def page_record(ark: str, number: int) -> dict[str, Any]:
        document_record(ark)
        try:
            return repository().page(ark, number)
        except KeyError:
            raise HTTPException(404, "Physical page not in this document") from None

    def check_filter(ark: str) -> None:
        if ark and ark not in {d["ark"] for d in shelf}:
            raise HTTPException(404, "Document filter not in this archive")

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
            "documents": shelf,
            "archival_page_count": sum(d["physical_pages"] for d in shelf),
        }

    # Original API: same chunk ranking, limit semantics and result fields.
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

    @app.get("/api/pages/search")
    def api_pages(
        q: Annotated[str, Query(min_length=1, max_length=500)],
        limit: Annotated[int, Query(ge=10, le=30)] = 10,
        page: Annotated[int, Query(ge=1)] = 1,
        ark: str = "",
    ) -> dict[str, Any]:
        if not q.strip():
            raise HTTPException(422, "Query must contain non-whitespace characters")
        check_filter(ark)
        result = page_search(engine, q.strip(), ark=ark, page=page, limit=limit)
        for hit in result["results"]:
            hit.pop("highlighted_excerpt")  # JSON stays plain text; HTML marking is a view concern.
        return {"query": q.strip(), "document_filter": ark, **result}

    @app.get("/", response_class=HTMLResponse)
    def home(
        request: Request,
        q: Annotated[str, Query(max_length=500)] = "",
        limit: Annotated[int, Query(ge=10, le=30)] = 10,
        page: Annotated[int, Query(ge=1)] = 1,
        ark: str = "",
    ) -> HTMLResponse:
        check_filter(ark)
        result = page_search(engine, q.strip(), ark=ark, page=page, limit=limit)
        return templates.TemplateResponse(
            request=request,
            name="search.html",
            context={
                "query": q.strip(),
                "limit": limit,
                "page": page,
                "filter_ark": ark,
                "results": result["results"],
                "pagination": result,
                "metadata": engine.metadata,
                "chunk_count": len(engine.chunks),
            },
        )

    @app.get("/documents/{ark}", response_class=HTMLResponse)
    def document_view(
        request: Request,
        ark: str,
        q: Annotated[str, Query(max_length=500)] = "",
        browse: Annotated[str, Query(max_length=200)] = "",
        browse_page: Annotated[int, Query(ge=1)] = 1,
        limit: Annotated[int, Query(ge=10, le=30)] = 10,
        result_page: Annotated[int, Query(ge=1)] = 1,
        filter_ark: str = "",
    ) -> HTMLResponse:
        doc = document_record(ark)
        numbers = repository().page_numbers(ark)
        filtered = []
        for n in numbers:
            record = repository().page(ark, n)
            if (
                not browse.strip()
                or browse.strip() in {str(n), str(record["printed_page_label"])}
                or (
                    bool(tokens(browse))
                    and set(tokens(browse))
                    <= set(tokens(record["index_text"] or record["raw_text"]))
                )
            ):
                filtered.append(record)
        offset = (browse_page - 1) * 50
        state = {"q": q, "limit": limit, "result_page": result_page, "filter_ark": filter_ark}
        return templates.TemplateResponse(
            request=request,
            name="document.html",
            context={
                "doc": doc,
                "query": q,
                "state": state,
                "browse": browse,
                "browse_page": browse_page,
                "page_records": filtered[offset : offset + 50],
                "browse_total": len(filtered),
                "browse_previous": browse_page - 1 if browse_page > 1 else None,
                "browse_next": browse_page + 1 if offset + 50 < len(filtered) else None,
                "start_page": numbers[0],
                "hits": page_search(engine, q, ark=ark, limit=10)["results"],
                "back_url": search_url(q, limit, result_page, filter_ark),
            },
        )

    @app.get("/documents/{ark}/pages/{physical_page}/scan", response_model=None)
    def scan(ark: str, physical_page: int) -> FileResponse | RedirectResponse:
        page_record(ark, physical_page)
        local = repository().local_scan(ark, physical_page)
        if local is not None:
            return FileResponse(
                local, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=3600"}
            )
        return RedirectResponse(repository().scan_fallback(ark, physical_page))

    @app.get("/documents/{ark}/pages/{physical_page}", response_class=HTMLResponse)
    def reader(
        request: Request,
        ark: str,
        physical_page: int,
        q: Annotated[str, Query(max_length=500)] = "",
        mode: Literal["side-by-side", "transcription", "scan"] = "side-by-side",
        text: Literal["index", "raw"] = "index",
        limit: Annotated[int, Query(ge=10, le=30)] = 10,
        result_page: Annotated[int, Query(ge=1)] = 1,
        filter_ark: str = "",
    ) -> HTMLResponse:
        record = page_record(ark, physical_page)
        previous, following = repository().navigation(ark, physical_page)
        state = {
            "q": q,
            "mode": mode,
            "text": text,
            "limit": limit,
            "result_page": result_page,
            "filter_ark": filter_ark,
        }
        transcription = (
            record["index_text"] if text == "index" and record["indexable"] else record["raw_text"]
        )
        return templates.TemplateResponse(
            request=request,
            name="reader.html",
            context={
                "doc": document_record(ark),
                "record": record,
                "transcription": transcription,
                "query": q,
                "mode": mode,
                "text_kind": text,
                "state": state,
                "previous": previous,
                "following": following,
                "back_url": search_url(q, limit, result_page, filter_ark),
                "document_url": f"/documents/{ark}?"
                + urlencode({k: v for k, v in state.items() if k not in {"mode", "text"}}),
            },
        )

    return app
