# RAG Chatbot - Refactored Architecture

A modular RAG (Retrieval-Augmented Generation) chatbot built with LangChain, LangGraph, and Supabase.

## 📁 Project Structure

```
├── main.py              # Main application entry point
├── config.py            # Configuration and environment setup
├── database.py          # Supabase chat history and vector store
├── chatbot.py           # Main RAG chatbot class and LangGraph workflow
├── tools.py             # Document search tools
├── file_utils.py        # File upload and processing utilities
├── visualization.py     # Workflow graph visualization
├── graph_visualizer.py  # Advanced graph visualization (standalone)
├── debug_search.py      # Search debugging utilities
├── test_visualization.py # Visualization testing
├── .env                 # Environment variables
└── README.md           # This file
```

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install langchain langchain-openai langgraph supabase python-dotenv matplotlib networkx
   ```

2. **Set up environment variables in `.env`:**
   ```
   OPENAI_API_KEY=your_openai_key
   SUPABASE_URL=your_supabase_url
   SUPABASE_KEY=your_supabase_key
   ```

3. **Run the chatbot:**
   ```bash
   python main.py
   ```

## 📋 Module Descriptions

### `config.py`
- Environment variable loading
- Global configuration constants
- Supabase client initialization
- Model and vector store settings

### `database.py`
- `SupabaseChatMessageHistory`: Chat history management
- `SupabaseVectorStore`: Document storage and vector search
- Database operations and embedding generation

### `chatbot.py`
- `RAGChatbot`: Main chatbot class
- LangGraph workflow definition
- Force search node implementation
- Chat processing and response generation

### `tools.py`
- `search_documents`: Document search tool
- Fallback search with lower thresholds
- Search result formatting

### `file_utils.py`
- File dialog operations (Windows/cross-platform)
- Document reading (TXT, PDF, DOCX, MD)
- File metadata creation
- Upload functionality

### `visualization.py`
- Workflow graph visualization
- Text-based diagram fallback
- Graph information display

### `main.py`
- Command-line interface
- User interaction handling
- Command processing (add_doc, visualize, etc.)
- Main application loop

## 🎯 Key Features

- **Always searches documents first** - Every user query triggers document search
- **Multiple file format support** - TXT, PDF, DOCX, MD files
- **Vector similarity search** - Using OpenAI embeddings
- **Chat history persistence** - Stored in Supabase
- **Workflow visualization** - Visual and text-based diagrams
- **Modular architecture** - Easy to extend and maintain

## 🔧 Available Commands

- `add_doc` - Upload document from file
- `add_text` - Manually enter document text
- `list_docs` - Show all documents in database
- `test_search` - Debug search functionality
- `visualize` - Show workflow graph
- `graph_info` - Display workflow details
- `clear_docs` - Delete all documents
- `clear_history` - Clear chat history
- `exit` - Quit application

## 🛠️ Development

Each module is self-contained with clear responsibilities:
- Import only what you need
- Easy to test individual components
- Clear separation of concerns
- Minimal circular dependencies

## 📊 Architecture Benefits

1. **Maintainability** - Each module has a single responsibility
2. **Testability** - Components can be tested in isolation
3. **Extensibility** - Easy to add new features or modify existing ones
4. **Readability** - Code is organized logically and easy to understand
5. **Reusability** - Modules can be reused in other projects