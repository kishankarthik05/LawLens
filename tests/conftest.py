
import sys
from types import ModuleType
from unittest.mock import MagicMock

# Stub the heavy embedding library during unit testing.
# This prevents loading the blocked native DLL.

sentence_transformers_stub = ModuleType("sentence_transformers")

sentence_transformers_stub.SentenceTransformer = MagicMock(
    name="SentenceTransformer"
)

sys.modules.setdefault(
    "sentence_transformers",
    sentence_transformers_stub
)
