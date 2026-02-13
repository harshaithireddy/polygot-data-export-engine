from .base import BaseWriter
import json
import html

class XMLWriter(BaseWriter):

    async def stream(self):

        yield b"<records>"

        async with self.pool.acquire() as conn:
            async with conn.transaction():
                async for record in conn.cursor("SELECT * FROM records"):

                    yield b"<record>"

                    for col in self.columns:
                        value = record[col["source"]]

                        if isinstance(value, dict):
                            # Convert JSONB to nested XML
                            nested = ""
                            for k, v in value.items():
                                nested += f"<{k}>{html.escape(str(v))}</{k}>"
                            yield f"<{col['target']}>{nested}</{col['target']}>".encode()
                        else:
                            yield f"<{col['target']}>{html.escape(str(value))}</{col['target']}>".encode()

                    yield b"</record>"

        yield b"</records>"
