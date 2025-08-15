"""
Main application entry point for RAG Chatbot
Handles the command-line interface and user interactions
"""

from config import supabase, SESSION_ID
from chatbot import RAGChatbot
from file_utils import upload_document_from_file


def add_sample_documents(rag_chatbot):
    """Add some sample documents for testing."""
    sample_docs = [
        {
            "title": "Python Basics",
            "content": "Python is a high-level programming language. It supports multiple programming paradigms including procedural, object-oriented, and functional programming. Python uses indentation to define code blocks."
        },
        {
            "title": "Machine Learning Overview",
            "content": "Machine learning is a subset of artificial intelligence that enables computers to learn and make decisions from data without being explicitly programmed. Common types include supervised learning, unsupervised learning, and reinforcement learning."
        },
        {
            "title": "LangGraph Framework",
            "content": "LangGraph is a library for building stateful, multi-actor applications with LLMs. It extends LangChain with the ability to coordinate multiple chains (or actors) across multiple steps of computation in a cyclic manner. It's particularly useful for creating agent workflows and complex reasoning systems."
        }
    ]
    
    for doc in sample_docs:
        rag_chatbot.add_document(doc["title"], doc["content"])


def handle_list_docs():
    """List all documents in the database."""
    try:
        response = supabase.table("documents").select("id, metadata").execute()
        if response.data:
            print(f"📚 Found {len(response.data)} documents in database:")
            for doc in response.data:
                metadata = doc.get('metadata', {})
                title = metadata.get('title', metadata.get('chunk_title', f"Document {doc['id']}"))
                print(f"  • {title}")
        else:
            print("📚 No documents found in database")
    except Exception as e:
        print(f"❌ Error listing documents: {e}")


def handle_clear_docs():
    """Clear all documents from the database."""
    confirm = input("⚠️  Are you sure you want to delete ALL documents? This cannot be undone! (type 'yes' to confirm): ").strip().lower()
    if confirm == 'yes':
        try:
            response = supabase.table("documents").delete().neq("id", 0).execute()
            print("✅ All documents cleared from database!")
        except Exception as e:
            print(f"❌ Error clearing documents: {e}")
    else:
        print("❌ Document clearing cancelled.")


def handle_test_search(vector_store):
    """Test the document search functionality."""
    test_query = input("Enter search query to test: ").strip()
    if test_query:
        print(f"\n🧪 Testing search for: '{test_query}'")
        try:
            # Test with very low threshold
            query_embedding = vector_store.embeddings.embed_query(test_query)
            response = supabase.rpc(
                'match_documents',
                {
                    'query_embedding': query_embedding,
                    'match_threshold': 0.1,  # Very low threshold
                    'match_count': 10
                }
            ).execute()
            
            print(f"📊 Raw response: {len(response.data) if response.data else 0} results")
            if response.data:
                for i, item in enumerate(response.data):
                    metadata = item.get('metadata', {})
                    title = metadata.get('title', f"Doc {item.get('id', i)}")
                    similarity = item.get('similarity', 0)
                    content_preview = item['content'][:200] + "..." if len(item['content']) > 200 else item['content']
                    print(f"\n📄 Result {i+1}:")
                    print(f"   Title: {title}")
                    print(f"   Similarity: {similarity:.4f}")
                    print(f"   Content: {content_preview}")
            else:
                print("❌ No results found even with very low threshold")
        except Exception as e:
            print(f"❌ Test search error: {e}")


def print_welcome_message():
    """Print the welcome message and available commands."""
    print("🤖 LangGraph RAG Chatbot initialized!")
    print("Features:")
    print("• Chat normally - I'll use document search when needed")
    print("• Type 'add_doc' to upload a document from your computer")
    print("• Type 'add_text' to manually enter document text")
    print("• Type 'list_docs' to see what documents are in the database")
    print("• Type 'test_search' to debug search functionality")
    print("• Type 'visualize' to show the workflow graph")
    print("• Type 'graph_info' to see workflow details")
    print("• Type 'clear_docs' to delete ALL documents from database")
    print("• Type 'clear_history' to clear chat history")
    print("• Type 'exit' to quit")
    print()


def main():
    """Main function to run the LangGraph RAG chatbot."""
    # Initialize RAG chatbot
    rag_chatbot = RAGChatbot(supabase, SESSION_ID)

    # Uncomment the next line to add sample documents
    # add_sample_documents(rag_chatbot)

    print_welcome_message()

    while True:
        try:
            user_input = input("You: ").strip()
            
            if user_input.lower() == "exit":
                print("Goodbye! 👋")
                break
            elif user_input.lower() == "add_doc":
                print("📁 Opening file dialog...")
                upload_document_from_file(rag_chatbot)
                continue
            elif user_input.lower() == "add_text":
                title = input("Document title: ").strip()
                content = input("Document content: ").strip()
                if title and content:
                    rag_chatbot.add_document(title, content)
                    print("✅ Document added successfully!")
                else:
                    print("❌ Please provide both title and content.")
                continue
            elif user_input.lower() == "clear_history":
                rag_chatbot.chat_history.clear()
                print("✅ Chat history cleared!")
                continue
            elif user_input.lower() == "list_docs":
                handle_list_docs()
                continue
            elif user_input.lower() == "clear_docs":
                handle_clear_docs()
                continue
            elif user_input.lower() == "test_search":
                handle_test_search(rag_chatbot.vector_store)
                continue
            elif user_input.lower() == "visualize":
                print("🎨 Creating workflow visualization...")
                rag_chatbot.visualize_graph()
                continue
            elif user_input.lower() == "graph_info":
                rag_chatbot.print_graph_info()
                continue
            elif not user_input:
                print("Please enter a message.")
                continue
            
            print("🤔 Thinking...")
            response = rag_chatbot.chat(user_input)
            print(f"🤖 AI: {response}")
            print()
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"❌ An error occurred: {e}")
            print("Please try again.")


if __name__ == "__main__":
    main()