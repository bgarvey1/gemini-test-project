"""
Basic text generation with Gemini API
"""
import os
from google import genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    # Initialize the client
    client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
    model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
    
    print("🤖 Gemini Text Generation Demo\n")
    print("=" * 50)
    print(f"Using model: {model}\n")
    
    # Example 1: Simple text generation
    print("\n📝 Example 1: Simple Question")
    print("-" * 50)
    
    response = client.models.generate_content(
        model=model,
        contents="Explain quantum computing in 3 sentences"
    )
    print(response.text)
    
    # Example 2: Creative writing
    print("\n✍️  Example 2: Creative Writing")
    print("-" * 50)
    
    response = client.models.generate_content(
        model=model,
        contents="Write a haiku about artificial intelligence"
    )
    print(response.text)
    
    # Example 3: Code generation
    print("\n💻 Example 3: Code Generation")
    print("-" * 50)
    
    response = client.models.generate_content(
        model=model,
        contents="Write a Python function to calculate fibonacci numbers"
    )
    print(response.text)
    
    # Example 4: Interactive mode
    print("\n🎯 Interactive Mode")
    print("-" * 50)
    print("(Type 'quit' to exit)\n")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("Goodbye! 👋")
            break
            
        response = client.models.generate_content(
            model=model,
            contents=user_input
        )
        print(f"\nGemini: {response.text}\n")

if __name__ == "__main__":
    main()
