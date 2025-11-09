"""
Multi-modal demo: Image understanding with Gemini API
"""
import os
import urllib.request
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def analyze_image_from_url(client, model, image_url, prompt="What's in this image?"):
    """Analyze an image from a URL"""
    # Download the image first
    with urllib.request.urlopen(image_url) as response:
        image_data = response.read()
    
    response = client.models.generate_content(
        model=model,
        contents=[
            prompt,
            types.Part.from_bytes(data=image_data, mime_type="image/jpeg")
        ]
    )
    return response.text

def analyze_local_image(client, model, image_path, prompt="Describe this image in detail"):
    """Analyze a local image file"""
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # Determine mime type from extension
    if image_path.lower().endswith('.png'):
        mime_type = "image/png"
    elif image_path.lower().endswith('.jpg') or image_path.lower().endswith('.jpeg'):
        mime_type = "image/jpeg"
    elif image_path.lower().endswith('.webp'):
        mime_type = "image/webp"
    else:
        mime_type = "image/jpeg"  # default
    
    response = client.models.generate_content(
        model=model,
        contents=[
            prompt,
            types.Part.from_bytes(data=image_data, mime_type=mime_type)
        ]
    )
    return response.text

def main():
    # Initialize the client
    client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
    model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
    
    print("🖼️  Gemini Image Understanding Demo\n")
    print("=" * 50)
    print(f"Using model: {model}\n")
    
    # Example 1: Analyze an image from URL
    print("\n📷 Example 1: Analyzing an image from URL")
    print("-" * 50)
    
    # Using a sample image URL (Google's cat image)
    image_url = "https://storage.googleapis.com/generativeai-downloads/images/cat.jpg"
    
    print(f"Image: {image_url}")
    print("\nPrompt: What's in this image?")
    
    result = analyze_image_from_url(client, model, image_url)
    print(f"\nGemini's response:\n{result}")
    
    # Example 2: Multiple questions about the same image
    print("\n\n🔍 Example 2: Detailed Analysis")
    print("-" * 50)
    
    questions = [
        "What colors do you see in this image?",
        "What is the mood or feeling of this image?",
        "If this were a movie poster, what would be the title?"
    ]
    
    for i, question in enumerate(questions, 1):
        print(f"\nQuestion {i}: {question}")
        result = analyze_image_from_url(client, model, image_url, question)
        print(f"Answer: {result}")
    
    # Example 3: Local image (if available)
    print("\n\n📁 Example 3: Local Image Analysis")
    print("-" * 50)
    print("To analyze a local image, place an image file in this directory")
    print("and update the code with the filename.\n")
    
    # Uncomment and modify this section when you have a local image:
    # local_image_path = "your_image.jpg"
    # if os.path.exists(local_image_path):
    #     result = analyze_local_image(client, model, local_image_path)
    #     print(f"Analysis of {local_image_path}:\n{result}")
    # else:
    #     print(f"Image file '{local_image_path}' not found.")

if __name__ == "__main__":
    main()
