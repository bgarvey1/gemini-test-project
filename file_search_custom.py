"""
Custom File Search Demo: Upload your own documents
"""
import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()


def upload_and_search(file_path, store_name="My Document Store"):
    """Upload a file and enable question answering"""
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    # Initialize client
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not found in environment variables")
        print("Make sure you have a .env file with your API key")
        return
    
    client = genai.Client(api_key=api_key)
    model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
    
    # Verify client has file_search_stores
    if not hasattr(client, 'file_search_stores'):
        print(f"❌ Client object missing file_search_stores attribute")
        print(f"Client type: {type(client)}")
        print("This may be an SDK version issue. Try: pip install --upgrade google-genai")
        return
    
    print(f"📚 Uploading: {file_path}")
    print("=" * 60)
    print(f"Using model: {model}\n")
    
    # Create file search store
    print("\n📦 Creating file search store...")
    file_search_store = client.file_search_stores.create(
        config={'display_name': store_name}
    )
    print(f"✓ Store created: {file_search_store.name}")
    
    # Upload and import
    print(f"\n⬆️  Uploading {os.path.basename(file_path)}...")
    operation = client.file_search_stores.upload_to_file_search_store(
        file=file_path,
        file_search_store_name=file_search_store.name,
        config={
            'display_name': os.path.basename(file_path),
        }
    )
    
    # Wait for indexing
    print("⏳ Indexing document (this may take a moment)...")
    while not operation.done:
        time.sleep(2)
        operation = client.operations.get(operation)
    
    print("✓ Document ready for questions!\n")
    
    # Interactive Q&A
    print("=" * 60)
    print("🤖 Ask questions about your document")
    print("=" * 60)
    print("(Type 'quit' to exit)\n")
    
    while True:
        question = input("Your question: ")
        
        if question.lower() in ['quit', 'exit', 'q']:
            break
        
        if not question.strip():
            continue
        
        try:
            response = client.models.generate_content(
                model=model,
                contents=question,
                config=types.GenerateContentConfig(
                    tools=[
                        types.Tool(
                            file_search=types.FileSearch(
                                file_search_store_names=[file_search_store.name]
                            )
                        )
                    ]
                )
            )
            
            print(f"\n💡 {response.text}\n")
            
        except Exception as e:
            print(f"❌ Error: {e}\n")
    
    # Cleanup
    print("\n🧹 Cleaning up...")
    try:
        client.file_search_stores.delete(
            name=file_search_store.name,
            config={'force': True}
        )
        print("✓ File search store deleted")
    except Exception as e:
        print(f"⚠️  Cleanup warning: {e}")
    
    print("👋 Done!")


def main():
    """Main function to handle file selection"""
    
    print("📄 Custom File Search - Upload Your Own Documents\n")
    
    # Check for files in current directory
    supported_extensions = ['.txt', '.pdf', '.doc', '.docx', '.md']
    local_files = [f for f in os.listdir('.') if any(f.endswith(ext) for ext in supported_extensions)]
    
    if local_files:
        print("Found documents in current directory:")
        for i, file in enumerate(local_files, 1):
            print(f"  {i}. {file}")
        print()
    
    # Get file path from user
    file_path = input("Enter file path (or drag & drop file here): ").strip()
    
    # Clean up path (remove quotes if present)
    file_path = file_path.strip("'\"")
    
    if not file_path:
        print("No file specified. Exiting.")
        return
    
    # Check if it's a relative path
    if not os.path.isabs(file_path):
        file_path = os.path.abspath(file_path)
    
    upload_and_search(file_path)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
