"""
Test the new Pinecone hosted inference API embeddings.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

def test_embeddings():
    """Test the embedding generation with Pinecone inference API."""
    print("=" * 60)
    print("TESTING PINECONE HOSTED INFERENCE API")
    print("=" * 60)
    
    pinecone_api_key = os.getenv("PINECONE_API_KEY")
    if not pinecone_api_key:
        print("\n✗ PINECONE_API_KEY not set in .env")
        return False
    
    print(f"\n✓ PINECONE_API_KEY: {pinecone_api_key[:20]}...")
    
    print("\n1. Initializing Pinecone client...")
    try:
        from pinecone import Pinecone
        pc = Pinecone(api_key=pinecone_api_key)
        print("✓ Pinecone client initialized")
    except Exception as e:
        print(f"✗ Failed to initialize Pinecone: {e}")
        return False
    
    print("\n2. Testing hosted inference API...")
    test_texts = [
        "Hello, how are you?",
        "Find emails from last week",
        "Search for documents about project planning"
    ]
    
    for text in test_texts:
        try:
            embeddings = pc.inference.embed(
                model="llama-text-embed-v2",
                inputs=[text],
                parameters={"input_type": "passage"}
            )
            vector = embeddings[0].values
            print(f"✓ '{text[:40]}...'")
            print(f"  Dimension: {len(vector)}")
            print(f"  First 5 values: {vector[:5]}")
        except Exception as e:
            print(f"✗ Failed to generate embedding: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    print("\n3. Testing semantic search service...")
    try:
        from app.services.semantic_search_service import SemanticSearchService
        service = SemanticSearchService()
        
        if service.enabled:
            print("✓ Semantic search service initialized")
            
            # Test embedding generation
            test_embedding = service.generate_embedding("Test query")
            if test_embedding:
                print(f"✓ Generated embedding with {len(test_embedding)} dimensions")
                
                if len(test_embedding) == 1024:
                    print("✓ Correct dimension (1024) for llama-text-embed-v2")
                else:
                    print(f"✗ Wrong dimension: expected 1024, got {len(test_embedding)}")
                    return False
            else:
                print("✗ Failed to generate embedding")
                return False
        else:
            print("✗ Semantic search service disabled")
            return False
    except Exception as e:
        print(f"✗ Error testing service: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 60)
    print("✓ ALL TESTS PASSED")
    print("=" * 60)
    print("\nSummary:")
    print("• Model: llama-text-embed-v2 (Pinecone hosted)")
    print("• Embedding dimension: 1024")
    print("• No local models needed")
    print("• Uses Pinecone inference API")
    print("• No OpenAI or sentence-transformers needed")
    
    return True

if __name__ == "__main__":
    success = test_embeddings()
    sys.exit(0 if success else 1)
