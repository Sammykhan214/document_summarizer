import ollama
import streamlit as st
import tempfile
import os

def process_file(uploaded_file):
    """
    Reads the uploaded file and returns its text content.
    Handles .txt, .pdf, amd other text-based files.
    """

    text=""

    #Create a temporary file to save the upload
    with tempfile.NamedTemporaryFile(delete=False, suffix=uploaded_file.name) as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_path = tmp_file.name
    
    try:
        #For txt files
        if uploaded_file.name.endswith('.txt'):
            with open(tmp_path,'r', encoding='utf-8') as f:
                text = f.read()
        
        #For PDF files (install PyPDF2 )
        elif uploaded_file.name.endswith('pdf'):
            try:
                import PyPDF2
                with open(tmp_path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    for page in pdf_reader.pages:
                        text +=page.extract_text() + "\n"
            except ImportError:
                st.error("PDF support requires PyPDF2. Install it with: pip install PyPDF2")
                return None
        
        #Can add support for other file types(e.g., .docx) here
    except Exception as e:
        st.error(f"Error reading file: {e}")
        return None
    finally:
        #Clean up the temporary file
        os.unlink(tmp_path)
    
    return text

def summarize_text(text, model_name="llama3.2:latest", summary_length="medium"):
    """
    Sends the text to Ollama for summarization with a tailored prompt.
    """

    #Map summary length to word count guidance
    length_guidance = {
        "short":"2-3 sentences",
        "medium":"a paragraph",
        "long":"3-4 paragraphs"
    }

    #Create a precise prompt for summarization
    prompt = f"""
    Please provide a comprehensive summary of the following text.
    The summary should be {length_guidance[summary_length]} long and capture:
    1. The main thesis or primary objective
    2. Key points and supporting arguments
    3. Important conclusions or findings
    4. Any critical data or statistics mentioned

    TEXT TO SUMMARIZE:
    {text}

    SUMMARY:
    """

    try:
        #send the prompt to Ollama
        response = ollama.generate(
            model=model_name,
            prompt=prompt,
            options={
                'temperature':0.3 #lower temperature for more factual, less creative output
            }
        )
        return response['response']
    except Exception as e:
        st.error(f"Error communicating with Ollama: {e}")
        return None


def main():
    st.set_page_config(
        page_title="Document Summarizer",
        page_icon="📄",
        layout="wide"
    )

    st.title("📄 Document Summarize with Ollama")
    st.markdown("Upload a document and get an AI-powered summary using local LLMs!")

    #Sidebar for settings
    with st.sidebar:
        st.header("Settings")
        model_name = st.selectbox(
            "Choose Model",
            options=["llama3.2:latest"],
            help="Select the Ollama Model to use for summarization"
        )

        summary_length = st.selectbox(
            "Summary Length",
            options = ["short", "medium", "long"],
            index=1,
            help="How detailed should the summary be?"
        )
    
    #Main content area
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Upload Document")
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['txt', 'pdf'],
            help="Supported formats: TXT, PDF"
        )

        if uploaded_file is not None:
            st.success(f"File uploaded: {uploaded_file.name}")
            st.write(f"File size: {uploaded_file.size} bytes")
        
    with col2:
        st.subheader("Summary")
        
        if uploaded_file is not None:
            with st.spinner("Reading and processing document..."):
                # Read the file content
                text_content = process_file(uploaded_file)
                
                if text_content:
                    # Show text preview (first 500 characters)
                    with st.expander("View Document Preview"):
                        st.text(text_content[:500] + "..." if len(text_content) > 500 else text_content)
                    
                    # Add a button to trigger summarization
                    if st.button("Generate Summary", type="primary"):
                        with st.spinner("Generating summary with Ollama..."):
                            summary = summarize_text(text_content, model_name, summary_length)
                            
                            if summary:
                                st.success("Summary Generated!")
                                st.write(summary)
                                # Add a download button for the summary
                                st.download_button(
                                    label="Download Summary",
                                    data=summary,
                                    file_name=f"summary_{uploaded_file.name}.txt",
                                    mime="text/plain"
                                )
                else:
                    st.error("Could not read the file content.")
    
    # Add some usage instructions
    with st.expander("ℹ️ How to use"):
        st.markdown("""
        1. **Upload a document** (TXT or PDF format)
        2. **Adjust settings** in the sidebar if needed
        3. **Click 'Generate Summary'**
        4. **Wait** for the AI to process your document
        5. **Read or download** the summary!
        """)

if __name__=="__main__":
    main()
