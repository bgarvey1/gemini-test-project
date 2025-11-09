"""
Streamlit Chat UI for Gemini AI
Multi-modal interface supporting text chat, image analysis, and document Q&A
"""
import os
import streamlit as st
from google import genai
from google.genai import types
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Gemini AI Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "file_search_store" not in st.session_state:
    st.session_state.file_search_store = None

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []

if "use_google_search" not in st.session_state:
    st.session_state.use_google_search = False


def get_client():
    """Get initialized Gemini client"""
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        st.error("⚠️ GEMINI_API_KEY not found in environment variables")
        st.stop()
    return genai.Client(api_key=api_key)


def get_model():
    """Get model name from environment"""
    return os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')


def text_chat(client, model, conversation_history, use_google_search=False):
    """Simple text chat with optional Google Search grounding and conversation history"""
    if use_google_search:
        # Enable Google Search grounding
        grounding_tool = types.Tool(
            google_search=types.GoogleSearch()
        )
        config = types.GenerateContentConfig(
            tools=[grounding_tool]
        )
        response = client.models.generate_content(
            model=model,
            contents=conversation_history,
            config=config
        )
    else:
        response = client.models.generate_content(
            model=model,
            contents=conversation_history
        )
    return response


def image_chat(client, model, conversation_history, image):
    """Chat with image analysis and conversation history"""
    # Read image bytes
    image_bytes = image.read()
    
    # Determine mime type
    mime_type = f"image/{image.type.split('/')[-1]}"
    
    # Build contents with history and image
    contents = []
    for msg in conversation_history[:-1]:  # All except current message
        contents.append(msg)
    
    # Add current message with image
    contents.append(conversation_history[-1])
    contents.append(types.Part.from_bytes(data=image_bytes, mime_type=mime_type))
    
    response = client.models.generate_content(
        model=model,
        contents=contents
    )
    return response.text


def document_chat(client, model, conversation_history, file_search_store_name):
    """Chat with document context and conversation history"""
    response = client.models.generate_content(
        model=model,
        contents=conversation_history,
        config=types.GenerateContentConfig(
            tools=[
                types.Tool(
                    file_search=types.FileSearch(
                        file_search_store_names=[file_search_store_name]
                    )
                )
            ]
        )
    )
    return response  # Return full response, not just text


def upload_document(client, uploaded_file):
    """Upload and index a document for search"""
    with st.spinner("📤 Uploading and indexing document..."):
        # Create file search store if needed
        if st.session_state.file_search_store is None:
            store = client.file_search_stores.create(
                config={'display_name': 'Streamlit Document Store'}
            )
            st.session_state.file_search_store = store.name
        
        # Save uploaded file temporarily
        temp_path = f"/tmp/{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Upload to file search store
        operation = client.file_search_stores.upload_to_file_search_store(
            file=temp_path,
            file_search_store_name=st.session_state.file_search_store,
            config={'display_name': uploaded_file.name}
        )
        
        # Wait for indexing
        while not operation.done:
            time.sleep(2)
            operation = client.operations.get(operation)
        
        # Clean up temp file
        os.remove(temp_path)
        
        st.session_state.uploaded_files.append(uploaded_file.name)
        
    return True


def cleanup_file_store(client):
    """Clean up file search store"""
    if st.session_state.file_search_store:
        try:
            client.file_search_stores.delete(
                name=st.session_state.file_search_store,
                config={'force': True}
            )
            st.session_state.file_search_store = None
            st.session_state.uploaded_files = []
            return True
        except Exception as e:
            st.error(f"Error cleaning up: {e}")
            return False
    return True


def main():
    # Initialize client
    client = get_client()
    model = get_model()
    
    # Sidebar
    with st.sidebar:
        st.title("🤖 Gemini AI Chat")
        st.markdown(f"**Model:** `{model}`")
        st.markdown("---")
        
        # Mode selection
        mode = st.radio(
            "Select Mode:",
            ["💬 Text Chat", "🖼️ Image Analysis", "📄 Document Q&A"],
            key="mode"
        )
        
        st.markdown("---")
        
        # Google Search toggle for text chat
        if mode == "💬 Text Chat":
            st.subheader("🔍 Options")
            use_search = st.toggle(
                "Enable Google Search",
                value=st.session_state.use_google_search,
                help="Let the model search Google for real-time information when needed"
            )
            st.session_state.use_google_search = use_search
            
            if use_search:
                st.info("🌐 Model will search the web when needed for accurate, up-to-date information")
        
        st.markdown("---")
        
        # Image upload for image mode
        uploaded_image = None
        if mode == "🖼️ Image Analysis":
            st.subheader("Upload Image")
            uploaded_image = st.file_uploader(
                "Choose an image",
                type=['png', 'jpg', 'jpeg', 'webp'],
                key="image_uploader"
            )
            if uploaded_image:
                st.image(uploaded_image, caption="Uploaded Image", use_container_width=True)
        
        # Document upload for document mode
        if mode == "📄 Document Q&A":
            st.subheader("Upload Documents")
            uploaded_doc = st.file_uploader(
                "Choose a document",
                type=['pdf', 'txt', 'doc', 'docx', 'md'],
                key="doc_uploader"
            )
            
            if uploaded_doc:
                if st.button("📤 Upload & Index"):
                    if upload_document(client, uploaded_doc):
                        st.success(f"✅ {uploaded_doc.name} indexed!")
            
            if st.session_state.uploaded_files:
                st.markdown("**Indexed Documents:**")
                for doc in st.session_state.uploaded_files:
                    st.markdown(f"- {doc}")
                
                if st.button("🗑️ Clear All Documents"):
                    if cleanup_file_store(client):
                        st.success("✅ All documents cleared!")
                        st.rerun()
        
        st.markdown("---")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
        
        # Info
        st.markdown("---")
        st.markdown("### 💡 Tips")
        if mode == "💬 Text Chat":
            st.markdown("- Ask any question\n- Request creative writing\n- Generate code")
            if st.session_state.use_google_search:
                st.markdown("- Ask about recent events\n- Get real-time information\n- Answers include citations")
        elif mode == "🖼️ Image Analysis":
            st.markdown("- Upload an image first\n- Ask about image content\n- Request descriptions")
        else:
            st.markdown("- Upload documents first\n- Ask questions about them\n- Get cited answers")
    
    # Main chat area
    st.title("Gemini AI Assistant")
    
    # Display mode-specific instructions
    if mode == "🖼️ Image Analysis" and not uploaded_image:
        st.info("👈 Please upload an image in the sidebar to get started")
    elif mode == "📄 Document Q&A" and not st.session_state.uploaded_files:
        st.info("👈 Please upload and index documents in the sidebar to get started")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "image" in message:
                st.image(message["image"], width=300)
    
    # Chat input
    if prompt := st.chat_input("What would you like to know?"):
        # Validate mode requirements
        if mode == "🖼️ Image Analysis" and not uploaded_image:
            st.error("Please upload an image first!")
            return
        
        if mode == "📄 Document Q&A" and not st.session_state.uploaded_files:
            st.error("Please upload and index documents first!")
            return
        
        # Add user message to chat
        user_message = {"role": "user", "content": prompt}
        if mode == "🖼️ Image Analysis" and uploaded_image:
            user_message["image"] = uploaded_image
        
        st.session_state.messages.append(user_message)
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
            if mode == "🖼️ Image Analysis" and uploaded_image:
                st.image(uploaded_image, width=300)
        
        # Build conversation history for the model
        conversation_history = []
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                conversation_history.append(msg["content"])
            elif msg["role"] == "assistant":
                conversation_history.append(msg["content"])
        
        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    if mode == "💬 Text Chat":
                        response = text_chat(client, model, conversation_history, st.session_state.use_google_search)
                        response_text = response.text
                        
                        # Show search info if grounding was used
                        if st.session_state.use_google_search and hasattr(response.candidates[0], 'grounding_metadata'):
                            metadata = response.candidates[0].grounding_metadata
                            if metadata and hasattr(metadata, 'web_search_queries') and metadata.web_search_queries:
                                with st.expander("🔍 Search Details", expanded=False):
                                    st.markdown("**Queries used:**")
                                    for query in metadata.web_search_queries:
                                        st.markdown(f"- {query}")
                                    
                                    if hasattr(metadata, 'grounding_chunks') and metadata.grounding_chunks:
                                        st.markdown("**Sources:**")
                                        for i, chunk in enumerate(metadata.grounding_chunks[:5], 1):
                                            if hasattr(chunk, 'web'):
                                                st.markdown(f"{i}. [{chunk.web.title}]({chunk.web.uri})")
                    
                    elif mode == "🖼️ Image Analysis":
                        # Reset file pointer
                        uploaded_image.seek(0)
                        response_text = image_chat(client, model, conversation_history, uploaded_image)
                    else:  # Document Q&A
                        response = document_chat(
                            client, model, conversation_history,
                            st.session_state.file_search_store
                        )
                        response_text = response.text
                        
                        # Show document citations if available
                        if hasattr(response.candidates[0], 'grounding_metadata'):
                            metadata = response.candidates[0].grounding_metadata
                            if metadata and hasattr(metadata, 'grounding_chunks') and metadata.grounding_chunks:
                                with st.expander("📎 Document Sources & Citations", expanded=False):
                                    st.markdown("**Retrieved from your documents:**")
                                    
                                    for i, chunk in enumerate(metadata.grounding_chunks, 1):
                                        if hasattr(chunk, 'retrieved_context'):
                                            st.markdown(f"**Source {i}: {chunk.retrieved_context.title}**")
                                            
                                            # Show the actual text that was retrieved
                                            with st.container():
                                                st.text_area(
                                                    f"Retrieved Text {i}",
                                                    chunk.retrieved_context.text,
                                                    height=150,
                                                    disabled=True,
                                                    key=f"chunk_{i}_{len(st.session_state.messages)}"
                                                )
                                    
                                    # Show which parts of the answer are supported by which chunks
                                    if hasattr(metadata, 'grounding_supports') and metadata.grounding_supports:
                                        st.markdown("---")
                                        st.markdown("**Citation Mappings:**")
                                        for support in metadata.grounding_supports:
                                            if hasattr(support, 'segment') and support.grounding_chunk_indices:
                                                chunk_refs = ", ".join([f"Source {i+1}" for i in support.grounding_chunk_indices])
                                                st.markdown(f"- *\"{support.segment.text}\"* → {chunk_refs}")
                    
                    st.markdown(response_text)
                    
                    # Add assistant response to chat
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response_text
                    })
                
                except Exception as e:
                    st.error(f"Error: {e}")
                    st.error("Please check your API key and try again.")


if __name__ == "__main__":
    main()
