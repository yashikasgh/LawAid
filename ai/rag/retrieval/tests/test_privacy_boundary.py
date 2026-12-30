import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ai.rag.retrieval import retrieve_bns


class EmptyCollection:
    def get(self, **kwargs):
        return {"ids": [], "documents": [], "metadatas": []}

    def query(self, **kwargs):
        return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}


class FakeClient:
    def get_collection(self, name):
        return EmptyCollection()


class RetrievalPrivacyBoundaryTests(unittest.TestCase):
    def test_direct_retrieval_redacts_before_embedding_call(self):
        observed = {}

        def fake_embed(model, input):
            observed["input"] = input
            return {"embeddings": [[0.0] * 384]}

        with patch.object(retrieve_bns.chromadb, "PersistentClient", return_value=FakeClient()), \
             patch.object(retrieve_bns.OLLAMA_EMBED_CLIENT, "embed", side_effect=fake_embed):
            retrieve_bns.retrieve("Contact citizen@example.com at 9876543210", db_path=".")

        self.assertIn("EMAIL_1", observed["input"])
        self.assertIn("PHONE_1", observed["input"])
        self.assertNotIn("citizen@example.com", observed["input"])
        self.assertNotIn("9876543210", observed["input"])

    def test_lexical_ablation_does_not_call_embedding_backend(self):
        with patch.object(retrieve_bns.chromadb, "PersistentClient", return_value=FakeClient()), \
             patch.object(retrieve_bns.OLLAMA_EMBED_CLIENT, "embed", side_effect=AssertionError("dense embedding called")):
            self.assertEqual(
                retrieve_bns.retrieve("theft of a phone", db_path=".", retrieval_mode="lexical"),
                [],
            )

    def test_vector_dimension_mismatch_uses_collection_embedding_function(self):
        from unittest.mock import Mock
        collection = Mock()
        collection.query.side_effect = [ValueError("expected 768, got 384"), {
            "ids": [["bns_303"]], "documents": [["Theft"]],
            "metadatas": [[{"section": "303", "title": "Theft"}]], "distances": [[0.1]],
        }]
        fake_client = Mock()
        fake_client.get_collection.return_value = collection
        with patch.object(retrieve_bns.chromadb, "PersistentClient", return_value=fake_client), \
             patch.object(retrieve_bns.OLLAMA_EMBED_CLIENT, "embed", return_value={"embeddings": [[0.0] * 384]}):
            results = retrieve_bns.retrieve("theft", db_path=".", retrieval_mode="dense")
        self.assertEqual(results[0]["section"], "303")
        self.assertEqual(collection.query.call_count, 2)
        self.assertIn("query_texts", collection.query.call_args.kwargs)


if __name__ == "__main__":
    unittest.main()
