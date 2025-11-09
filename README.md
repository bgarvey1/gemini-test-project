# Gemini API Starter Project

A simple project to get started with Google's Gemini API, featuring text generation and image understanding capabilities.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- A Gemini API key (get one for free at [Google AI Studio](https://aistudio.google.com/app/apikey))

### Installation

1. **Clone or navigate to this project directory**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your API key**
   
   Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and configure:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   GEMINI_MODEL=gemini-2.5-flash
   ```
   
   Available models:
   - `gemini-2.5-flash` - Fast and efficient (recommended)
   - `gemini-2.5-pro` - Most powerful for complex tasks
   - `gemini-2.0-flash-exp` - Experimental features

## 📝 What's Included

### 1. **Streamlit Chat UI (`app.py`)** ⭐ NEW!

A beautiful web interface with three modes:
- **💬 Text Chat**: Interactive conversation with Gemini
- **🖼️ Image Analysis**: Upload and analyze images
- **📄 Document Q&A**: Upload documents and ask questions (RAG)

Run it:
```bash
streamlit run app.py
# Or use the launcher:
chmod +x run_app.sh
./run_app.sh
```

### 2. Text Generation (`text_generation.py`)

Demonstrates various text generation capabilities:
- Simple question answering
- Creative writing (haiku generation)
- Code generation
- Interactive chat mode

Run it:
```bash
python text_generation.py
```

### 3. Image Understanding (`image_understanding.py`)

Shows multi-modal capabilities:
- Analyzing images from URLs
- Asking multiple questions about the same image
- Describing image content, colors, and mood

Run it:
```bash
python image_understanding.py
```

### 4. PDF Document Search (`pdf_search.py`)

Upload and query your PDF documents using RAG:
- Automatic document indexing
- Semantic search
- Citation support

Run it:
```bash
python pdf_search.py
```

### 5. Demo Scripts

- `file_search_demo.py` - Automated file search demo
- `file_search_custom.py` - Upload custom documents

## 🎯 Key Features Demonstrated

- **Text Generation**: Ask questions, generate creative content, write code
- **Multi-modal**: Analyze and understand images
- **Interactive Mode**: Real-time conversation with Gemini
- **Simple API**: Clean, easy-to-understand code

## 📚 Learn More

- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Available Models](https://ai.google.dev/gemini-api/docs/models)
- [API Reference](https://ai.google.dev/api)
- [Cookbook Examples](https://github.com/google-gemini/cookbook)

## 🔑 API Key Best Practices

- Never commit your `.env` file to version control
- Keep your API key secure
- Use environment variables for production deployments
- Monitor your usage in [Google AI Studio](https://aistudio.google.com/)

## 💡 Next Steps

Once you're comfortable with these basics, explore:
- Function calling for tool use
- Structured output generation
- Long context understanding
- Embeddings for semantic search
- Streaming responses
- Context caching

## 🆘 Troubleshooting

**Error: API key not found**
- Make sure you created the `.env` file
- Check that `GEMINI_API_KEY` is set correctly
- Verify the `.env` file is in the same directory as the scripts

**Error: Module not found**
- Run `pip install -r requirements.txt`
- Ensure you're using Python 3.8 or higher

**API errors**
- Check your API key is valid at [Google AI Studio](https://aistudio.google.com/)
- Verify you haven't exceeded rate limits
- Check the [troubleshooting guide](https://ai.google.dev/gemini-api/docs/troubleshooting)
