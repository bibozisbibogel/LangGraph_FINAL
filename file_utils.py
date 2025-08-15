"""
File utilities module for RAG Chatbot
Handles file upload, dialog operations, and document processing
"""

import os
import tkinter as tk
from tkinter import filedialog
from pathlib import Path
import platform
import subprocess


def open_file_dialog_windows():
    """Windows-specific file dialog using PowerShell."""
    try:
        # PowerShell command to open file dialog
        ps_command = '''
        Add-Type -AssemblyName System.Windows.Forms
        $dialog = New-Object System.Windows.Forms.OpenFileDialog
        $dialog.Title = "Select a document to upload"
        $dialog.Filter = "Text files (*.txt)|*.txt|PDF files (*.pdf)|*.pdf|Word documents (*.docx)|*.docx|Markdown files (*.md)|*.md|All files (*.*)|*.*"
        $dialog.FilterIndex = 5
        $result = $dialog.ShowDialog()
        if ($result -eq "OK") {
            Write-Output $dialog.FileName
        }
        '''
        
        result = subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        return None
        
    except Exception as e:
        print(f"PowerShell dialog failed: {e}")
        return None


def get_file_path():
    """Get file path using various methods."""
    file_path = None
    
    # Try tkinter first
    try:
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        root.lift()
        root.focus_force()
        
        print("📁 Opening file dialog...")
        
        file_path = filedialog.askopenfilename(
            parent=root,
            title="Select a document to upload",
            filetypes=[
                ("Text files", "*.txt"),
                ("PDF files", "*.pdf"),
                ("Word documents", "*.docx"),
                ("Markdown files", "*.md"),
                ("All files", "*.*")
            ]
        )
        
        root.destroy()
        
    except Exception as e:
        print(f"❌ Tkinter dialog failed: {e}")
        
        # Try Windows PowerShell dialog
        if platform.system() == "Windows":
            print("🔄 Trying Windows native dialog...")
            file_path = open_file_dialog_windows()
    
    # If both methods fail, ask for manual input
    if not file_path:
        print("💡 Please enter the file path manually:")
        file_path = input("File path (drag & drop file here or type path): ").strip().strip('"')
        
        if not file_path or not os.path.exists(file_path):
            print("❌ Invalid file path or file doesn't exist.")
            return None
    
    return file_path


def read_file_content(file_path: str) -> tuple[str, str]:
    """Read file content based on extension. Returns (content, title)."""
    try:
        file_path = Path(file_path)
        
        # Read file content based on extension
        if file_path.suffix.lower() == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        elif file_path.suffix.lower() == '.md':
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        elif file_path.suffix.lower() == '.pdf':
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    content = ""
                    for page in reader.pages:
                        content += page.extract_text() + "\n"
            except ImportError:
                print("❌ PyPDF2 not installed. Install with: pip install PyPDF2")
                return None, None
        elif file_path.suffix.lower() == '.docx':
            try:
                import docx
                doc = docx.Document(file_path)
                content = ""
                for paragraph in doc.paragraphs:
                    content += paragraph.text + "\n"
            except ImportError:
                print("❌ python-docx not installed. Install with: pip install python-docx")
                return None, None
        else:
            # Try to read as text file
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                print("❌ Unable to read file. Please ensure it's a text-based file.")
                return None, None
        
        if not content.strip():
            print("❌ File appears to be empty.")
            return None, None
        
        # Use filename as title
        title = file_path.stem
        
        return content, title
        
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return None, None


def create_file_metadata(file_path: str) -> dict:
    """Create metadata dictionary for a file."""
    file_path = Path(file_path)
    
    return {
        "filename": file_path.name,
        "file_extension": file_path.suffix,
        "file_size": file_path.stat().st_size,
        "upload_source": "file_dialog"
    }


def upload_document_from_file(rag_chatbot):
    """Open file dialog and upload selected document."""
    file_path = get_file_path()
    
    if not file_path:
        return
    
    content, title = read_file_content(file_path)
    
    if not content or not title:
        return
    
    # Create metadata
    metadata = create_file_metadata(file_path)
    
    # Add document to knowledge base
    rag_chatbot.add_document(title, content, metadata)
    print(f"✅ Successfully uploaded '{title}' ({len(content)} characters)")