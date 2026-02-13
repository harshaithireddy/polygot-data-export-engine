from abc import ABC, abstractmethod
from typing import AsyncGenerator, List, Dict
import asyncpg

class BaseWriter(ABC):

    def __init__(self, pool: asyncpg.Pool, columns: List[Dict]):
        self.pool = pool
        self.columns = columns

    @abstractmethod
    async def stream(self) -> AsyncGenerator[bytes, None]:
        pass
