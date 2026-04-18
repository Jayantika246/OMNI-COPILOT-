"""Property-based tests for semantic search service."""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from unittest.mock import Mock, MagicMock, patch

from app.services.semantic_search_service import SemanticSearchService


# Strategies
@st.composite
def valid_text(draw):
    """Generate valid text for embedding."""
    return draw(st.text(min_size=1, max_size=500, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))))


@st.composite
def valid_metadata(draw):
    """Generate valid metadata dict."""
    return {
        "source": draw(st.sampled_from(["gmail", "drive", "calendar", "notion", "slack"])),
        "title": draw(st.text(min_size=1, max_size=100)),
        "user_id": draw(st.integers(min_value=1, max_value=1000))
    }


class TestSemanticSearchProperties:
    """Property-based tests for semantic search."""
    
    @given(text=valid_text())
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_generate_embedding_returns_list(self, text):
        """Property: generate_embedding returns a list."""
        service = SemanticSearchService()
        
        if not service.enabled:
            pytest.skip("Semantic search not enabled")
        
        with patch.object(service.openai_client.embeddings, 'create') as mock_create:
            mock_response = MagicMock()
            mock_response.data = [MagicMock(embedding=[0.1] * 1536)]
            mock_create.return_value = mock_response
            
            result = service.generate_embedding(text)
            
            assert isinstance(result, list)
            assert len(result) == 1536
    
    @given(text=valid_text(), metadata=valid_metadata())
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_upsert_document_returns_bool(self, text, metadata):
        """Property: upsert_document returns a boolean."""
        service = SemanticSearchService()
        
        if not service.enabled:
            pytest.skip("Semantic search not enabled")
        
        with patch.object(service, 'generate_embedding') as mock_embed, \
             patch.object(service.index, 'upsert') as mock_upsert:
            mock_embed.return_value = [0.1] * 1536
            
            result = service.upsert_document("test-id", text, metadata)
            
            assert isinstance(result, bool)
            assert result is True
            mock_upsert.assert_called_once()
    
    @given(query=valid_text())
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_search_returns_list(self, query):
        """Property: search returns a list of results."""
        service = SemanticSearchService()
        
        if not service.enabled:
            pytest.skip("Semantic search not enabled")
        
        with patch.object(service, 'generate_embedding') as mock_embed, \
             patch.object(service.index, 'query') as mock_query:
            mock_embed.return_value = [0.1] * 1536
            mock_query.return_value = MagicMock(matches=[])
            
            result = service.search(query)
            
            assert isinstance(result, list)
    
    @given(query=valid_text(), top_k=st.integers(min_value=1, max_value=20))
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_search_respects_top_k(self, query, top_k):
        """Property: search respects top_k parameter."""
        service = SemanticSearchService()
        
        if not service.enabled:
            pytest.skip("Semantic search not enabled")
        
        with patch.object(service, 'generate_embedding') as mock_embed, \
             patch.object(service.index, 'query') as mock_query:
            mock_embed.return_value = [0.1] * 1536
            mock_query.return_value = MagicMock(matches=[])
            
            service.search(query, top_k=top_k)
            
            call_kwargs = mock_query.call_args[1]
            assert call_kwargs['top_k'] == top_k
    
    @given(text=valid_text())
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_search_handles_empty_embedding(self, text):
        """Property: search handles empty embedding gracefully."""
        service = SemanticSearchService()
        
        if not service.enabled:
            pytest.skip("Semantic search not enabled")
        
        with patch.object(service, 'generate_embedding') as mock_embed:
            mock_embed.return_value = []
            
            result = service.search(text)
            
            assert isinstance(result, list)
            assert len(result) == 0
    
    @given(doc_id=st.text(min_size=1, max_size=50))
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_delete_document_returns_bool(self, doc_id):
        """Property: delete_document returns a boolean."""
        service = SemanticSearchService()
        
        if not service.enabled:
            pytest.skip("Semantic search not enabled")
        
        with patch.object(service.index, 'delete') as mock_delete:
            result = service.delete_document(doc_id)
            
            assert isinstance(result, bool)
            assert result is True
            mock_delete.assert_called_once_with(ids=[doc_id])
    
    def test_disabled_service_returns_safe_defaults(self):
        """Property: disabled service returns safe defaults."""
        with patch.dict('os.environ', {}, clear=True):
            service = SemanticSearchService()
            
            assert service.enabled is False
            assert service.generate_embedding("test") == []
            assert service.upsert_document("id", "text", {}) is False
            assert service.search("query") == []
            assert service.delete_document("id") is False
