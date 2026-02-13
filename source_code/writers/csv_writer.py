from .base import BaseWriter
import json

class CSVWriter(BaseWriter):

    async def stream(self):

        header = ",".join(col["target"] for col in self.columns) + "\n"
        yield header.encode()

        async with self.pool.acquire() as conn:
            async with conn.transaction():
                async for record in conn.cursor("SELECT * FROM records"):

                    row_values = []
                    for col in self.columns:
                        value = record[col["source"]]

                        # JSONB must be stringified
                        if isinstance(value, dict):
                            value = json.dumps(value)

                        row_values.append(str(value))

                    row = ",".join(row_values) + "\n"
                    yield row.encode()
