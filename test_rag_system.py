import unittest
import tempfile
import os
from main import RAGSystem
from config import Config

class TestRAGSystem(unittest.TestCase):
    def setUp(self):
        self.rag_system = RAGSystem()
    
    def test_initialization(self):
        """Test RAG system initialization"""
        self.assertIsNotNone(self.rag_system)
        self.assertIsNotNone(self.rag_system.embedding_model)
        self.assertEqual(len(self.rag_system.documents), 0)
        self.assertEqual(len(self.rag_system.chunks), 0)
    
    def test_chunk_creation(self):
        """Test text chunking functionality"""
        test_text = "This is a test document. " * 100  # Long text
        test_chunks = [{
            'text': test_text,
            'page': 1,
            'document_id': 'test_doc'
        }]
        
        processed_chunks = self.rag_system.create_chunks(test_chunks, 200)
        self.assertGreater(len(processed_chunks), 1)
        
        # Check that chunks don't exceed max size (with some tolerance for sentence boundaries)
        for chunk in processed_chunks:
            self.assertLessEqual(len(chunk['text']), 300)  # Allow some tolerance
    
    def test_search_functionality(self):
        """Test similarity search"""
        # Add some test chunks
        self.rag_system.chunks = [
            {
                'id': '1',
                'text': 'Machine learning is a subset of artificial intelligence',
                'page': 1,
                'document_id': 'test_doc'
            },
            {
                'id': '2',
                'text': 'Neural networks are inspired by biological neurons',
                'page': 2,
                'document_id': 'test_doc'
            }
        ]
        
        # Build index
        self.rag_system.build_vector_index()
        
        # Search for relevant chunks
        results = self.rag_system.search_similar_chunks("machine learning", max_results=5)
        self.assertGreater(len(results), 0)
        
        # Check if most relevant result contains the query term
        if results:
            self.assertIn('machine learning', results[0]['text'].lower())

if __name__ == '__main__':
    # Create test directory structure
    os.makedirs('tests', exist_ok=True)
    
    unittest.main()