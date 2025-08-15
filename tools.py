"""
Tools module for RAG Chatbot
Contains the document search tool and related functionality
"""

from langchain_core.tools import tool
from config import supabase, FALLBACK_THRESHOLD


@tool
def search_documents(query: str) -> str:
    """Search for relevant documents in the knowledge base to answer questions."""
    try:
        print(f"🔍 Searching for: '{query}'")
        
        # Import here to avoid circular imports
        from database import SupabaseVectorStore
        
        # Create vector store instance
        vector_store = SupabaseVectorStore(supabase)
        
        # First check if any documents exist at all
        doc_check = supabase.table("documents").select("id").limit(1).execute()
        if not doc_check.data:
            return "No documents found in the knowledge base. Please add some documents first using 'add_doc' or 'add_text' commands."
        
        relevant_docs = vector_store.similarity_search(query, k=5)
        
        if not relevant_docs:
            # Try with an even lower threshold as fallback
            try:
                query_embedding = vector_store.embeddings.embed_query(query)
                fallback_response = supabase.rpc(
                    'match_documents',
                    {
                        'query_embedding': query_embedding,
                        'match_threshold': FALLBACK_THRESHOLD,
                        'match_count': 3
                    }
                ).execute()
                
                if fallback_response.data:
                    print(f"📊 Fallback search found {len(fallback_response.data)} results")
                    context = "\n\n".join([
                        f"Document: {item.get('metadata', {}).get('title', 'Unknown')}\nSimilarity: {item.get('similarity', 'N/A'):.3f}\nContent: {item['content'][:500]}{'...' if len(item['content']) > 500 else ''}"
                        for item in fallback_response.data
                    ])
                    return f"Found {len(fallback_response.data)} documents (using broader search):\n\n{context}"
            except Exception as fallback_error:
                print(f"Fallback search also failed: {fallback_error}")
            
            return "No relevant documents found. The documents in the knowledge base might not be related to your query, or the similarity threshold might be too strict."
        
        context = "\n\n".join([
            f"Document: {doc.metadata.get('title', 'Unknown')}\nSimilarity: {doc.metadata.get('similarity', 'N/A')}\nContent: {doc.page_content[:500]}{'...' if len(doc.page_content) > 500 else ''}"
            for doc in relevant_docs
        ])
        
        return f"Found {len(relevant_docs)} relevant documents:\n\n{context}"
        
    except Exception as e:
        print(f"❌ Search error: {e}")
        return f"Error searching documents: {e}"