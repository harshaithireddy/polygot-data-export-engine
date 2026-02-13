from .base import BaseWriter
import json

class JSONWriter(BaseWriter):

    async def stream(self):

        yield b"["
        first = True

        async with self.pool.acquire() as conn:
            async with conn.transaction():
                async for record in conn.cursor("SELECT * FROM records"):

                    if not first:
                        yield b","
                    first = False

                    obj = {
                        col["target"]: record[col["source"]]
                        for col in self.columns
                    }

                    yield json.dumps(obj).encode()

        yield b"]"
