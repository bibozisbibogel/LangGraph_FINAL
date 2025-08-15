# 🔄 How the Loops Work in RAG Chatbot

## 1. 📱 **Main Application Loop** (User Interface)

```
START
  ↓
┌─────────────────────────────────────┐
│ while True:                         │
│   ┌─────────────────────────────┐   │
│   │ user_input = input("You: ") │   │
│   └─────────────────────────────┘   │
│                 ↓                   │
│   ┌─────────────────────────────┐   │
│   │ Check if command:           │   │
│   │ • exit → break              │   │
│   │ • add_doc → upload file     │   │
│   │ • visualize → show graph    │   │
│   │ • etc. → continue           │   │
│   └─────────────────────────────┘   │
│                 ↓                   │
│   ┌─────────────────────────────┐   │
│   │ If regular chat:            │   │
│   │ response = rag_chatbot.chat │   │
│   │ print(response)             │   │
│   └─────────────────────────────┘   │
│                 ↓                   │
│   └─────────── LOOP BACK ──────────┘│
└─────────────────────────────────────┘
```

**What happens:**
- Waits for user input
- Checks if it's a command (add_doc, visualize, etc.)
- If command: executes it and continues loop
- If regular chat: processes through LangGraph
- Repeats forever until "exit"

## 2. 🤖 **LangGraph Workflow Loop** (AI Processing)

```
User Question
     ↓
┌─────────────────────────────────────┐
│ LANGGRAPH WORKFLOW                  │
│                                     │
│ ┌─────────────┐                     │
│ │Force Search │ (Always first)      │
│ └─────┬───────┘                     │
│       ↓                             │
│ ┌─────────────┐                     │
│ │   Tools     │ (Document search)   │
│ └─────┬───────┘                     │
│       ↓                             │
│ ┌─────────────┐                     │
│ │  Chatbot    │ (Generate response) │
│ └─────┬───────┘                     │
│       ↓                             │
│ ┌─────────────┐                     │
│ │  Decision   │ (Need more tools?)  │
│ └─────┬───────┘                     │
│       ↓                             │
│   ┌───────┐                         │
│   │ More? │                         │
│   └───┬───┘                         │
│    Yes│   │No                       │
│       ↓   ↓                         │
│   ┌───────────┐                     │
│   │    END    │                     │
│   └───────────┘                     │
│       ↑                             │
│   ┌───┴────┐                        │
│   │ LOOP   │ (Back to Tools)        │
│   └────────┘                        │
└─────────────────────────────────────┘
```

**What happens:**
1. **Force Search**: Always creates a document search
2. **Tools**: Executes the search in vector database
3. **Chatbot**: AI generates response using search results
4. **Decision**: Checks if AI wants to use more tools
5. **Loop**: If yes, goes back to Tools; if no, ends

## 3. 🔄 **The Complete Flow**

```
User types: "What is Python?"
         ↓
┌─────────────────────────────────────┐
│ MAIN LOOP                           │
│ • Receives input                    │
│ • Not a command, so...              │
│ • Calls rag_chatbot.chat()         │
└─────────────┬───────────────────────┘
              ↓
┌─────────────────────────────────────┐
│ LANGGRAPH WORKFLOW                  │
│                                     │
│ 1. Force Search                     │
│    → Creates search for "Python"    │
│                                     │
│ 2. Tools                            │
│    → Searches vector DB             │
│    → Finds Python documents        │
│                                     │
│ 3. Chatbot                          │
│    → Uses found docs               │
│    → Generates answer              │
│                                     │
│ 4. Decision                         │
│    → "I have enough info"          │
│    → Returns "end"                 │
└─────────────┬───────────────────────┘
              ↓
┌─────────────────────────────────────┐
│ MAIN LOOP (continued)               │
│ • Receives AI response              │
│ • Prints: "🤖 AI: Python is..."    │
│ • Waits for next input             │
└─────────────────────────────────────┘
```

## 4. 🎯 **Key Points**

### Main Loop:
- **Infinite loop** until user types "exit"
- **Command processing** for special actions
- **Chat processing** for regular questions
- **Error handling** for crashes

### LangGraph Loop:
- **Always searches first** (Force Search node)
- **Can loop back** if AI needs more tools
- **Usually runs once** per user question
- **Deterministic flow** through nodes

### Why Two Loops?
- **Main Loop**: Handles user interface and commands
- **LangGraph Loop**: Handles AI reasoning and tool usage
- **Separation of concerns**: UI vs AI logic
- **Flexibility**: Can add more commands without changing AI flow

## 5. 🔧 **Loop Control**

### Main Loop Exits When:
- User types "exit"
- Ctrl+C (KeyboardInterrupt)
- Unhandled exception (with error message)

### LangGraph Loop Exits When:
- AI decides no more tools needed
- Maximum iterations reached (safety)
- Error in processing

This design ensures your chatbot is both user-friendly and robust! 🚀