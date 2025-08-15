"""
Main chatbot module for RAG Chatbot
Contains the RAGChatbot class and LangGraph workflow
"""

from typing import TypedDict, Annotated
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage, ToolCall
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from supabase import Client

from config import MODEL_NAME, MODEL_TEMPERATURE, SESSION_ID, TABLE_NAME
from database import SupabaseChatMessageHistory, SupabaseVectorStore
from tools import search_documents
from visualization import create_workflow_visualization, create_text_visualization, print_graph_info


# Define the state for our graph
class State(TypedDict):
    messages: Annotated[list, add_messages]


class RAGChatbot:
    """RAG-enabled chatbot using LangGraph."""
    
    def __init__(self, supabase_client: Client, session_id: str):
        self.supabase_client = supabase_client
        self.session_id = session_id
        self.chat_history = SupabaseChatMessageHistory(
            session_id=session_id,
            table_name=TABLE_NAME,
            supabase_client=supabase_client
        )
        self.vector_store = SupabaseVectorStore(supabase_client)
        self.model = ChatOpenAI(model=MODEL_NAME, temperature=MODEL_TEMPERATURE)
        
        # Bind the search tool to the model
        self.model_with_tools = self.model.bind_tools([search_documents])
        
        # Create the graph
        self.graph = self._create_graph()
    
    def _create_graph(self):
        """Create the LangGraph workflow."""
        
        def chatbot_node(state: State):
            """Main chatbot node that can call tools."""
            messages = state["messages"]
            
            # Add system message and chat history for context
            system_msg = SystemMessage(content="""You are a helpful AI assistant with access to a document knowledge base. 

IMPORTANT: For every user question or request, you MUST first search the documents using the search_documents tool to find relevant information. Always start by searching the knowledge base before providing any answer.

After searching:
- If relevant documents are found, use that information to answer the user's question
- If no relevant documents are found, you can provide a general answer based on your knowledge
- Always mention whether your answer is based on the documents or general knowledge

Never skip the document search step - always search first, then respond.""")   
         
            # Include recent chat history for context
            recent_history = self.chat_history.messages[-10:] if self.chat_history.messages else []
            all_messages = [system_msg] + recent_history + messages
            
            response = self.model_with_tools.invoke(all_messages)
            return {"messages": [response]}
        
        def should_continue(state: State):
            """Decide whether to continue to tools or end."""
            messages = state["messages"]
            last_message = messages[-1]
            
            # If the last message has tool calls, go to tools
            if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                return "tools"
            
            # Otherwise, we're done
            return "end"
        
        def force_search_node(state: State):
            """Force a document search for every user question."""
            messages = state["messages"]
            user_message = None
            
            # Find the user message
            for msg in reversed(messages):
                if isinstance(msg, HumanMessage):
                    user_message = msg.content
                    break
            
            if user_message:
                # Create a tool call to search documents
                tool_call = ToolCall(
                    name="search_documents",
                    args={"query": user_message},
                    id="forced_search"
                )
                
                ai_message = AIMessage(
                    content="Let me search the documents for relevant information...",
                    tool_calls=[tool_call]
                )
                
                return {"messages": [ai_message]}
            
            return {"messages": []}
        
        # Create the graph
        workflow = StateGraph(State)
        
        # Add nodes
        workflow.add_node("force_search", force_search_node)
        workflow.add_node("tools", ToolNode([search_documents]))
        workflow.add_node("chatbot", chatbot_node)
        
        # Add edges - force search first, then tools, then chatbot
        workflow.set_entry_point("force_search")
        workflow.add_edge("force_search", "tools")  # Always go to tools after forced search
        workflow.add_edge("tools", "chatbot")  # After tools, go to chatbot for final response
        workflow.add_conditional_edges(
            "chatbot",
            should_continue,
            {
                "tools": "tools",
                "end": END
            }
        )
        
        return workflow.compile()
    
    def add_document(self, title: str, content: str, metadata: dict = None):
        """Add a document to the knowledge base."""
        self.vector_store.add_document(title, content, metadata)
    
    def visualize_graph(self, save_path: str = "workflow_graph.png", show: bool = True):
        """Visualize the LangGraph workflow."""
        success = create_workflow_visualization(save_path, show)
        if not success:
            create_text_visualization()
    
    def print_graph_info(self):
        """Print information about the graph structure."""
        print_graph_info()
    
    def chat(self, user_input: str) -> str:
        """Process user input with LangGraph."""
        try:
            # Create initial state with just the user message
            initial_state = {
                "messages": [HumanMessage(content=user_input)]
            }
            
            # Run the graph
            result = self.graph.invoke(initial_state)
            
            # Get the final AI response
            ai_messages = [msg for msg in result["messages"] if isinstance(msg, AIMessage)]
            if ai_messages:
                final_response = ai_messages[-1].content
            else:
                final_response = "I apologize, but I couldn't generate a response."
            
            # Save to chat history
            self.chat_history.add_user_message(user_input)
            self.chat_history.add_ai_message(final_response)
            
            return final_response
            
        except Exception as e:
            print(f"Error in chat: {e}")
            return "Sorry, I encountered an error processing your request."