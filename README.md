# RAG AI Chatbot

A Streamlit-based chatbot that allows you to chat with your PDF documents using Retrieval-Augmented Generation (RAG). Built with Python, FAISS, and Ollama (Mistral).

## Prerequisites

1.  **Python 3.10+**: Ensure you have Python installed.
2.  **Ollama**: Install Ollama from [ollama.com](https://ollama.com/).
3.  **Mistral Model**: Once Ollama is installed, run the following command to download the Mistral model:
    ```bash
    ollama pull mistral
    ```

## Installation

1.  **Clone or Copy the Project**:
    Ensure all project files are in a single directory.

2.  **Create a Virtual Environment**:
    ```bash
    python -m venv .venv
    ```

3.  **Activate the Virtual Environment**:
    -   Windows: `.venv\Scripts\activate`
    -   macOS/Linux: `source .venv/bin/activate`

4.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Setup & Usage

1.  **Add Your Documents**:
    Place the PDF files you want to chat with into the `documents/` folder in the project directory. (The folder will be created automatically if it doesn't exist).

2.  **Run the Application**:
    ```bash
    streamlit run streamlit_app.py
    ```

3.  **Start Chatting**:
    The application will automatically scan the `documents/` folder, create a vector index (first time might take a moment), and open a browser window where you can ask questions.

## Project Structure

- `streamlit_app.py`: The frontend UI built with Streamlit.
- `rac.py`: The core RAG logic (PDF extraction, embedding, vector store).
- `requirements.txt`: List of Python dependencies.
- `documents/`: Folder for your PDF documents.
- `vector.index` & `chunks.pkl`: Persisted vector store (generated automatically).

## Troubleshooting

- **Model Not Found**: If you see an error about 'mistral' not found, ensure you ran `ollama pull mistral`.
- **Permission Denied**: On Windows, if `streamlit` command is not found, try `python -m streamlit run streamlit_app.py`.
