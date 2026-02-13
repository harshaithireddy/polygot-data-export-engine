from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import uuid
import gzip
from typing import Dict

from source_code.db import get_pool
from source_code.export_service import stream_export, benchmark_all

app = FastAPI()
jobs: Dict[str, dict] = {}

@app.on_event("startup")
async def startup():
    app.state.pool = await get_pool()

@app.post("/exports", status_code=201)
async def create_export(payload: dict):

    format_ = payload.get("format")
    columns = payload.get("columns")
    compression = payload.get("compression")

    if format_ not in ["csv", "json", "xml", "parquet"]:
        raise HTTPException(400, "Invalid format")

    if not columns or not isinstance(columns, list):
        raise HTTPException(400, "Columns required")

    export_id = str(uuid.uuid4())

    jobs[export_id] = {
        "format": format_,
        "columns": columns,
        "compression": compression
    }

    return {
        "exportId": export_id,
        "status": "pending"
    }

@app.get("/exports/{export_id}/download")
async def download(export_id: str):

    job = jobs.get(export_id)
    if not job:
        raise HTTPException(404, "Export job not found")

    format_ = job["format"]
    compression = job.get("compression")

    generator = stream_export(app.state.pool, job)

    headers = {
        "Content-Disposition": f'attachment; filename="export.{format_}"'
    }

    content_type_map = {
        "csv": "text/csv",
        "json": "application/json",
        "xml": "application/xml",
        "parquet": "application/octet-stream"
    }

    headers["Content-Type"] = content_type_map[format_]

    # GZIP for text formats only
    if compression == "gzip" and format_ != "parquet":
        async def gzip_stream():
            compressor = gzip.compress
            async for chunk in generator:
                yield compressor(chunk)
        headers["Content-Encoding"] = "gzip"
        return StreamingResponse(gzip_stream(), headers=headers)

    return StreamingResponse(generator, headers=headers)

@app.get("/exports/benchmark")
async def benchmark():
    return await benchmark_all(app.state.pool)
