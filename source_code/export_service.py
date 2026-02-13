import time
import psutil

from source_code.writers.csv_writer import CSVWriter
from source_code.writers.json_writer import JSONWriter
from source_code.writers.xml_writer import XMLWriter
from source_code.writers.parquet_writer import ParquetWriter

DATASET_COUNT = 10000000

WRITER_MAP = {
    "csv": CSVWriter,
    "json": JSONWriter,
    "xml": XMLWriter,
    "parquet": ParquetWriter
}


def stream_export(pool, job):
    writer_class = WRITER_MAP[job["format"]]
    writer = writer_class(pool, job["columns"])
    return writer.stream()


# ---------------------------
# BENCHMARK ALL FORMATS
# ---------------------------
async def benchmark_all(pool):

    results = []

    columns = [
        {"source": "id", "target": "id"},
        {"source": "name", "target": "name"},
        {"source": "value", "target": "value"},
        {"source": "metadata", "target": "metadata"}
    ]

    for fmt, writer_class in WRITER_MAP.items():

        writer = writer_class(pool, columns)

        process = psutil.Process()
        start_time = time.time()
        peak_memory = 0
        total_bytes = 0

        async for chunk in writer.stream():
            total_bytes += len(chunk)
            current_mem = process.memory_info().rss
            peak_memory = max(peak_memory, current_mem)

        duration = time.time() - start_time

        results.append({
            "format": fmt,
            "durationSeconds": round(duration, 2),
            "fileSizeBytes": total_bytes,
            "peakMemoryMB": round(peak_memory / 1024 / 1024, 2)
        })

    return {
        "datasetRowCount": DATASET_COUNT,
        "results": results
    }
