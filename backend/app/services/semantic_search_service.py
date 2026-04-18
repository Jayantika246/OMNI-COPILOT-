"""Semantic search service using Pinecone with hosted inference API."""
import os
import logging
from typing import List, Dict, Any
from pinecone import Pinecone, ServerlessSpec

logger = logging.getLogger(__name__)


class SemanticSearchService:
    """Service for semantic search using Pinecone with hosted inference API."""
    
    def __init__(self):
        """Initialize Pinecone client with hosted inference."""
        self.pinecone_api_key = os.getenv("PINECONE_API_KEY")
        self.pinecone_index_name = os.getenv("PINECONE_INDEX_NAME", "omni-copilot")
        
        if not self.pinecone_api_key:
            logger.warning("PINECONE_API_KEY not set - semantic search disabled")
            self.enabled = False
            return
        
        try:
            # Initialize Pinecone
            self.pc = Pinecone(api_key=self.pinecone_api_key)
            
            # Get or create index with 1024 dimensions for llama-text-embed-v2
            if self.pinecone_index_name not in [index.name for index in self.pc.list_indexes()]:
                logger.info(f"Creating Pinecone index: {self.pinecone_index_name}")
                self.pc.create_index(
                    name=self.pinecone_index_name,
                    dimension=1024,  # llama-text-embed-v2 dimension
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1"
                    )
                )
            
            self.index = self.pc.Index(self.pinecone_index_name)
            
            self.enabled = True
            logger.info("Semantic search service initialized successfully (using Pinecone hosted inference)")
            
        except Exception as e:
            logger.error(f"Failed to initialize semantic search: {str(e)}")
            self.enabled = False
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding using Pinecone's hosted inference API."""
        if not self.enabled:
            return []
        
        try:
            # Use Pinecone's hosted inference API
            embeddings = self.pc.inference.embed(
                model="llama-text-embed-v2",
                inputs=[text],
                parameters={"input_type": "passage"}
            )
            
            # Extract the vector from the response
            vector = embeddings[0].values
            return vector
            
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            return []
    
    def upsert_document(
        self,
        doc_id: str,
        text: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """Store a document in the vector database."""
        if not self.enabled:
            return False
        
        try:
            embedding = self.generate_embedding(text)
            if not embedding:
                return False
            
            self.index.upsert(
                vectors=[(doc_id, embedding, metadata)]
            )
            return True
        except Exception as e:
            logger.error(f"Error upserting document: {str(e)}")
            return False
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        filter_dict: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar documents."""
        if not self.enabled:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.generate_embedding(query)
            if not query_embedding:
                return []
            
            # Search Pinecone
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True,
                filter=filter_dict
            )
            
            # Format results
            formatted_results = []
            for match in results.matches:
                formatted_results.append({
                    "id": match.id,
                    "score": match.score,
                    "metadata": match.metadata
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching: {str(e)}")
            return []
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document from the vector database."""
        if not self.enabled:
            return False
        
        try:
            self.index.delete(ids=[doc_id])
            return True
        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}")
            return False


# Global instance
semantic_search_service = SemanticSearchService()
