"""
File Search Demo: RAG (Retrieval Augmented Generation) with Gemini API
Upload documents and ask questions about them!
"""
import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def create_sample_document():
    """Create a sample document for testing"""
    content = """
    The History of Artificial Intelligence
    
    Artificial Intelligence (AI) has a rich history dating back to the 1950s. 
    
    1950s - The Birth of AI:
    - 1950: Alan Turing published "Computing Machinery and Intelligence" and proposed the Turing Test
    - 1956: The Dartmouth Conference marked the official birth of AI as a field
    - John McCarthy coined the term "Artificial Intelligence"
    
    1960s-1970s - Early Progress:
    - Development of expert systems
    - ELIZA, one of the first chatbots, was created in 1966
    - Shakey the Robot demonstrated AI-powered robotics
    
    1980s-1990s - AI Winter and Revival:
    - Funding cuts led to the "AI Winter"
    - Machine learning algorithms gained prominence
    - Deep Blue defeated chess champion Garry Kasparov in 1997
    
    2000s-2010s - Machine Learning Era:
    - 2012: Deep learning breakthrough with AlexNet
    - 2016: AlphaGo defeated world champion Lee Sedol at Go
    - Rise of big data and GPU computing
    
    2020s - Modern AI:
    - Large Language Models (LLMs) like GPT, Claude, and Gemini
    - Multimodal AI systems that understand text, images, and audio
    - AI assistants becoming mainstream
    
    Key Pioneers:
    - Alan Turing: Father of computer science and AI
    - John McCarthy: Coined "Artificial Intelligence"
    - Marvin Minsky: Co-founder of MIT AI Laboratory
    - Geoffrey Hinton: Godfather of deep learning
    - Yann LeCun: Pioneer of convolutional neural networks
    - Yoshua Bengio: Deep learning researcher
    """
    
    filename = "ai_history.txt"
    with open(filename, 'w') as f:
        f.write(content)
    
    return filename


def demo_file_search():
    """Demonstrate file search capabilities"""
    
    client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
    model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
    
    print("📚 Gemini File Search Demo (RAG)\n")
    print("=" * 60)
    print(f"Using model: {model}\n")
    
    # Step 1: Create sample document
    print("\n📝 Step 1: Creating sample document...")
    sample_file = create_sample_document()
    print(f"✓ Created: {sample_file}")
    
    # Step 2: Create a file search store
    print("\n📦 Step 2: Creating file search store...")
    file_search_store = client.file_search_stores.create(
        config={'display_name': 'AI History Knowledge Base'}
    )
    print(f"✓ Store created: {file_search_store.name}")
    
    # Step 3: Upload and import the file
    print("\n⬆️  Step 3: Uploading file to search store...")
    operation = client.file_search_stores.upload_to_file_search_store(
        file=sample_file,
        file_search_store_name=file_search_store.name,
        config={
            'display_name': 'AI History Document',
        }
    )
    
    # Wait for import to complete
    print("⏳ Waiting for indexing to complete...")
    while not operation.done:
        time.sleep(2)
        operation = client.operations.get(operation)
    print("✓ File indexed successfully!")
    
    # Step 4: Ask questions about the document
    print("\n" + "=" * 60)
    print("🤖 Now you can ask questions about the document!")
    print("=" * 60)
    
    questions = [
        "When was the Dartmouth Conference and why was it important?",
        "Who defeated Garry Kasparov at chess?",
        "What happened in 2012 that was a breakthrough for AI?",
        "List the key pioneers mentioned and their contributions",
    ]
    
    for i, question in enumerate(questions, 1):
        print(f"\n❓ Question {i}: {question}")
        print("-" * 60)
        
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
        
        print(f"💡 Answer: {response.text}")
        
        # Show citations if available
        if hasattr(response.candidates[0], 'grounding_metadata'):
            grounding = response.candidates[0].grounding_metadata
            if grounding:
                print(f"\n📎 Citation info available: {grounding}")
    
    # Interactive mode
    print("\n\n" + "=" * 60)
    print("🎯 Interactive Mode - Ask your own questions!")
    print("=" * 60)
    print("(Type 'quit' to exit and cleanup)\n")
    
    while True:
        user_question = input("Your question: ")
        
        if user_question.lower() in ['quit', 'exit', 'q']:
            break
        
        if not user_question.strip():
            continue
        
        response = client.models.generate_content(
            model=model,
            contents=user_question,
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
    
    # Cleanup
    print("\n🧹 Cleaning up...")
    try:
        client.file_search_stores.delete(
            name=file_search_store.name,
            config={'force': True}
        )
        print("✓ File search store deleted")
    except Exception as e:
        print(f"⚠️  Cleanup error: {e}")
    
    # Delete local file
    if os.path.exists(sample_file):
        os.remove(sample_file)
        print(f"✓ Local file {sample_file} deleted")
    
    print("\n👋 Demo complete!")


def main():
    try:
        demo_file_search()
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure you have:")
        print("1. Set your GEMINI_API_KEY in .env file")
        print("2. Are using a supported model (gemini-2.5-flash or gemini-2.5-pro)")


if __name__ == "__main__":
    main()
