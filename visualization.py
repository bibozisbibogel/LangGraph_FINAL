"""
Visualization module for RAG Chatbot
Handles workflow graph visualization
"""

def create_workflow_visualization(save_path: str = "workflow_graph.png", show: bool = True):
    """Create a visual representation of the LangGraph workflow."""
    try:
        print("🎨 Creating workflow visualization...")
        
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches
        from matplotlib.patches import FancyBboxPatch
        
        # Create figure
        fig, ax = plt.subplots(1, 1, figsize=(14, 8))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.set_aspect('equal')
        ax.axis('off')
        
        # Define positions and draw nodes
        nodes = [
            (1, 4, "User Input", "#4CAF50"),
            (3, 4, "Force Search", "#2196F3"),
            (5, 4, "Document Search", "#FF9800"),
            (7, 4, "AI Response", "#9C27B0"),
            (8.5, 2.5, "Decision", "#FFC107"),
            (8.5, 1, "End", "#F44336")
        ]
        
        # Draw nodes
        for x, y, label, color in nodes:
            if label == "Decision":
                # Diamond shape
                diamond = patches.RegularPolygon((x, y), 4, radius=0.4, 
                                               orientation=3.14159/4, 
                                               color=color, alpha=0.8)
                ax.add_patch(diamond)
            else:
                # Rectangle
                width = 1.2 if len(label) > 10 else 1.0
                rect = FancyBboxPatch((x-width/2, y-0.3), width, 0.6,
                                    boxstyle="round,pad=0.1", 
                                    facecolor=color, alpha=0.8,
                                    edgecolor='black', linewidth=1)
                ax.add_patch(rect)
            
            # Add text
            ax.text(x, y, label, ha='center', va='center', 
                   fontsize=9, fontweight='bold', color='white')
        
        # Draw arrows
        arrows = [
            ((1.5, 4), (2.5, 4)),  # User → Force Search
            ((3.5, 4), (4.5, 4)),  # Force Search → Tools
            ((5.5, 4), (6.5, 4)),  # Tools → Chatbot
            ((7.5, 4), (8.1, 3.2)),  # Chatbot → Decision
            ((8.5, 2.1), (8.5, 1.4)),  # Decision → End
            ((8.1, 2.8), (5.5, 3.7))   # Decision → Tools (feedback)
        ]
        
        for (x1, y1), (x2, y2) in arrows:
            if (x1, y1) == (8.1, 2.8):  # Feedback arrow
                ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                           arrowprops=dict(arrowstyle='->', lw=2, color='red',
                                         connectionstyle="arc3,rad=-0.3"))
            else:
                ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                           arrowprops=dict(arrowstyle='->', lw=2, color='black'))
        
        # Add title
        ax.text(5, 5.5, "RAG Chatbot LangGraph Workflow", 
               fontsize=16, fontweight='bold', ha='center')
        
        # Add description
        description = "Always searches documents first → Uses vector similarity → AI generates response"
        ax.text(5, 0.5, description, fontsize=12, ha='center', 
               bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7))
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Graph visualization saved as: {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
            
        return True
            
    except ImportError:
        print("❌ Matplotlib not available. Install with: pip install matplotlib")
        return False
    except Exception as e:
        print(f"❌ Error creating visualization: {e}")
        return False


def create_text_visualization():
    """Create a simple text-based visualization of the workflow."""
    print("\n🎨 Text-based Workflow Visualization:")
    print("=" * 50)
    print("┌─────────────┐")
    print("│ User Input  │")
    print("└─────┬───────┘")
    print("      │")
    print("      ▼")
    print("┌─────────────┐")
    print("│Force Search │")
    print("└─────┬───────┘")
    print("      │")
    print("      ▼")
    print("┌─────────────┐")
    print("│Doc Search   │◄──┐")
    print("│(Vector DB)  │   │")
    print("└─────┬───────┘   │")
    print("      │           │")
    print("      ▼           │")
    print("┌─────────────┐   │")
    print("│AI Response  │   │")
    print("│(GPT-4)      │   │")
    print("└─────┬───────┘   │")
    print("      │           │")
    print("      ▼           │")
    print("    ◊─────◊       │")
    print("   ╱ More  ╲      │")
    print("  ╱ Tools? ╲─────┘")
    print(" ╱_________╲")
    print("      │")
    print("      ▼")
    print("┌─────────────┐")
    print("│    End      │")
    print("└─────────────┘")
    print("\n🔄 Flow: Always searches documents first!")
    print("📊 Key: ◊ = Decision, □ = Process, ◄── = Feedback loop")


def print_graph_info():
    """Print information about the graph structure."""
    print("🔍 LangGraph Workflow Information:")
    print("=" * 40)
    print("📋 Workflow Steps:")
    print("  1. User Input → Force Search Node")
    print("  2. Force Search → Tools (Document Search)")
    print("  3. Tools → Chatbot (AI Response)")
    print("  4. Chatbot → Decision (Check if more tools needed)")
    print("  5. Decision → Tools (if more info needed) OR End")
    print()
    print("🔧 Components:")
    print("  • Force Search: Automatically creates document search")
    print("  • Tools: Vector database search using OpenAI embeddings")
    print("  • Chatbot: GPT-4 generates response using found documents")
    print("  • Decision: Determines if additional tool calls are needed")
    print()
    print("🎯 Key Features:")
    print("  • Always searches documents first")
    print("  • Uses vector similarity search")
    print("  • Maintains chat history")
    print("  • Supports multiple document formats")