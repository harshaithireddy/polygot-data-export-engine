from .base import BaseWriter
import pyarrow as pa
import pyarrow.parquet as pq

class ParquetWriter(BaseWriter):

    async def stream(self):

        sink = pa.BufferOutputStream()
        writer = None

        async with self.pool.acquire() as conn:
            async with conn.transaction():
                async for record in conn.cursor("SELECT * FROM records"):

                    data = [
                        [record[col["source"]]]
                        for col in self.columns
                    ]

                    batch = pa.RecordBatch.from_arrays(
                        [pa.array(col_data) for col_data in data],
                        names=[col["target"] for col in self.columns]
                    )

                    if writer is None:
                        writer = pq.ParquetWriter(sink, batch.schema)

                    writer.write_batch(batch)

        if writer:
            writer.close()

        yield sink.getvalue().to_pybytes()
