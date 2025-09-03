app.py has 3 functions including 1 driver function.
function 1 : process_file(uploaded_file) -> 
    """
    Reads the uploaded file and returns its text content.
    Handles .txt, .pdf, and other text-based files.
    """
function 2 : summarize_text(text, model_name="llama3.2:latest", summary_length="medium")->
    """
    Sends the text to Ollama for summarization with a tailored prompt.
    """
function 3 : main() -> Driver function 
