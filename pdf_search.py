"""
Quick PDF Search - Simplified version
"""
import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# Your PDF file
PDF_FILE = "/Users/brendangarvey/Documents/SEQ DSCR Program Guides Released 7.18.2025.pdf"

def main():
    print("📄 PDF Document Search\n")
    
    # Check file exists
    if not os.path.exists(PDF_FILE):
        print(f"❌ File not found: {PDF_FILE}")
        return
    
    file_size = os.path.getsize(PDF_FILE) / (1024 * 1024)
    print(f"✓ Found: {os.path.basename(PDF_FILE)}")
    print(f"✓ Size: {file_size:.2f} MB\n")
    
    # Initialize client
    try:
        client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
        model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
        print("✓ Client initialized")
        print(f"✓ Using model: {model}\n")
    except Exception as e:
        print(f"❌ Failed to initialize client: {e}")
        return
    
    # Create file search store
    try:
        print("📦 Creating file search store...")
        file_search_store = client.file_search_stores.create(
            config={'display_name': 'SEQ DSCR Program Guides'}
        )
        print(f"✓ Store: {file_search_store.name}\n")
    except Exception as e:
        print(f"❌ Failed to create store: {e}")
        return
    
    # Upload file
    try:
        print("⬆️  Uploading PDF (this may take a minute for large files)...")
        operation = client.file_search_stores.upload_to_file_search_store(
            file=PDF_FILE,
            file_search_store_name=file_search_store.name,
            config={'display_name': os.path.basename(PDF_FILE)}
        )
        
        # Wait for indexing
        print("⏳ Indexing document...")
        while not operation.done:
            time.sleep(3)
            operation = client.operations.get(operation)
            print("   ...")
        
        print("✓ Document indexed!\n")
        
    except Exception as e:
        print(f"❌ Upload failed: {e}")
        # Cleanup
        try:
            client.file_search_stores.delete(name=file_search_store.name, config={'force': True})
        except:
            pass
        return
    
    # Interactive Q&A
    print("=" * 60)
    print("🤖 Ask questions about your document")
    print("=" * 60)
    print("(Type 'quit' to exit)\n")
    
    while True:
        question = input("❓ Your question: ")
        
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
        print("✓ Store deleted")
    except Exception as e:
        print(f"⚠️  Cleanup warning: {e}")
    
    print("\n👋 Done!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
