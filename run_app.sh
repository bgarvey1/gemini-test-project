#!/bin/bash
# Simple launcher for the Streamlit app

echo "🚀 Starting Gemini AI Chat..."
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Run streamlit
streamlit run app.py
