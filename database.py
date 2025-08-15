"""
Database module for RAG Chatbot
Handles Supabase chat history and vector store operations
"""

from typing import List, Optional
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from supabase import Client
from config import CHUNK_SIZE, CHUNK_OVERLAP, SIMILARITY_THRESHOLD


class SupabaseChatMessageHistory(BaseChatMessageHistory):
    """Chat message history stored in Supabase."""

    def __init__(self, session_id: str, table_name: str, supabase_client: Client):
        self.session_id = session_id
        self.table_name = table_name
        self.supabase_client = supabase_client

    @property
    def messages(self) -> List[BaseMessage]:
        """Retrieve messages from Supabase."""
        response = (
            self.supabase_client
            .table(self.table_name)
            .select("message")
            .eq("session_id", self.session_id)
            .order("created_at")
            .execute()
        )

        messages = []
        if response.data:
            for item in response.data:
                role = item["message"]["role"]
                content = item["message"]["content"]
                if role == "user":
                    messages.append(HumanMessage(content=content))
                else:
                    messages.append(AIMessage(content=content))
        return messages

    def add_message(self, message: BaseMessage) -> None:
        """Add a message to Supabase."""
        try:
            if isinstance(message, HumanMessage):
                message_dict = {"role": "user", "content": message.content}
            elif isinstance(message, AIMessage):
                message_dict = {"role": "assistant", "content": message.content}
            else:
                message_dict = {"role": "system", "content": message.content}
            
            self.supabase_client.table(self.table_name).insert({
                "session_id": self.session_id,
                "message": message_dict
            }).execute()
        except Exception as e:
            print(f"Error adding messages: {e}")
            
    def add_user_message(self, message: str) -> None:
        """Add a user message to Supabase."""
        self.supabase_client.table(self.table_name).insert({
            "session_id": self.session_id,
            "message": {"role": "user", "content": message}
        }).execute()

    def add_ai_message(self, message: str) -> None:
        """Add an AI message to Supabase."""
        self.supabase_client.table(self.table_name).insert({
            "session_id": self.session_id,
            "message": {"role": "assistant", "content": message}
        }).execute()

    def clear(self) -> None:
        """Clear all messages for this session."""
        try:
            self.supabase_client.table(self.table_name).delete().eq(
                "session_id", self.session_id
            ).execute()
        except Exception as e:
            print(f"Error clearing messages: {e}")


class SupabaseVectorStore:
    """Vector store for documents using Supabase with pgvector."""
    
    def __init__(self, supabase_client: Client, table_name: str = "documents"):
        self.supabase_client = supabase_client
        self.table_name = table_name
        self.embeddings = OpenAIEmbeddings()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
    
    def add_document(self, title: str, content: str, metadata: dict = None) -> None:
        """Add a document to the vector store."""
        try:
            # Split the document into chunks
            chunks = self.text_splitter.split_text(content)
            
            for i, chunk in enumerate(chunks):
                # Generate embedding for the chunk
                embedding = self.embeddings.embed_query(chunk)
                
                # Prepare metadata
                chunk_metadata = metadata or {}
                chunk_metadata.update({
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "title": title,
                    "chunk_title": f"{title} (chunk {i+1})"
                })
                
                # Insert into Supabase
                self.supabase_client.table(self.table_name).insert({
                    "content": chunk,
                    "metadata": chunk_metadata,
                    "embedding": embedding
                }).execute()
                
            print(f"Added document '{title}' with {len(chunks)} chunks")
            
        except Exception as e:
            print(f"Error adding document: {e}")
    
    def similarity_search(self, query: str, k: int = 3) -> List[Document]:
        """Search for similar documents using vector similarity."""
        try:
            # Generate embedding for the query
            query_embedding = self.embeddings.embed_query(query)
            
            # Perform similarity search
            response = self.supabase_client.rpc(
                'match_documents',
                {
                    'query_embedding': query_embedding,
                    'match_threshold': SIMILARITY_THRESHOLD,
                    'match_count': k
                }
            ).execute()
            
            print(f"🔍 Search query: '{query}'")
            print(f"📊 Found {len(response.data) if response.data else 0} matching documents")
            
            documents = []
            if response.data:
                for item in response.data:
                    metadata = item.get('metadata', {})
                    title = metadata.get('title', metadata.get('chunk_title', 'Unknown Document'))
                    
                    doc = Document(
                        page_content=item['content'],
                        metadata={
                            'title': title,
                            'similarity': item['similarity'],
                            **metadata
                        }
                    )
                    documents.append(doc)
                    print(f"📄 Found: {title} (similarity: {item['similarity']:.3f})")
            else:
                print("❌ No documents found in search")
            
            return documents
            
        except Exception as e:
            print(f"❌ Error in similarity search: {e}")
            return []