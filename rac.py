import pdfplumber
import faiss
import numpy as np
import ollama
import os
import pickle
import torch
from sentence_transformers import SentenceTransformer

class RAGSystem:
    def __init__(self, model_name=r"C:\all-mpnet-base-v2", pdf_files=None, index_path="vector.index", chunks_path="chunks.pkl"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device: {self.device}")
        
        # Determine if the provided model_name exists as a local directory
        model_exists = os.path.exists(model_name)
        
        # If the local path doesn't exist, fall back to the standard model name
        if not model_exists:
            print(f"Local model path {model_name} not found. Falling back to downloading 'all-mpnet-base-v2'.")
            model_to_load = "all-mpnet-base-v2"
            local_only = False
        else:
            model_to_load = model_name
            local_only = True
        
        # Load embedding model
        self.embed_model = SentenceTransformer(
            model_to_load, 
            device=self.device,
            local_files_only=local_only
        )
        
        self.index_path = index_path
        self.chunks_path = chunks_path
        self.pdf_files = pdf_files or []
        self.index = None
        self.all_chunks = []

    def initialize(self):
        """Load or create vector store."""
        if os.path.exists(self.index_path) and os.path.exists(self.chunks_path):
            self.index, self.all_chunks = self.load_vector_store()
        else:
            existing_pdfs = [f for f in self.pdf_files if os.path.exists(f)]
            if not existing_pdfs:
                print(f"Warning: No PDF files found at {self.pdf_files}")
                self.index = None
                self.all_chunks = []
                return
            
            self.index, self.all_chunks = self.build_vector_store(existing_pdfs)
            self.save_vector_store()

    def read_pdf(self, file_path):
        """Extracts text and tables from a PDF and returns as chunks."""
        chunks = []
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                if text:
                    chunks.append({"type": "text", "page": page_num, "file": file_path, "content": text})
                table = page.extract_table()
                if table:
                    for row in table[1:]:
                        if row and any(row):
                            row_text = " | ".join([str(x) for x in row if x])
                            chunks.append({"type": "table", "page": page_num, "file": file_path, "content": row_text})
        return chunks

    def create_embeddings(self, chunks):
        texts = [c["content"] for c in chunks]
        embeddings = []
        batch_size = 16
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            batch_embeddings = self.embed_model.encode(
                batch_texts,
                convert_to_tensor=True,
                normalize_embeddings=True,
                show_progress_bar=False
            )
            embeddings.append(batch_embeddings.cpu())
            
            if torch.cuda.is_available():
                print(f"Batch {i//batch_size + 1}: "
                      f"Allocated: {torch.cuda.memory_allocated() / 1024**2:.1f} MB, "
                      f"Reserved: {torch.cuda.memory_reserved() / 1024**2:.1f} MB")
        
        embeddings = torch.cat(embeddings, dim=0).numpy().astype("float32")
        return embeddings

    def create_faiss_index(self, embeddings):
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)
        index.add(embeddings)
        return index

    def build_vector_store(self, pdf_files):
        all_chunks = []
        for pdf in pdf_files:
            print(f"Reading PDF: {pdf}")
            all_chunks.extend(self.read_pdf(pdf))
        if not all_chunks:
            return None, []
        embeddings = self.create_embeddings(all_chunks)
        index = self.create_faiss_index(embeddings)
        print("Vector store created successfully.")
        return index, all_chunks

    def retrieve_chunks(self, question, top_k=8):
        if not self.index:
            return []
        q_emb = self.embed_model.encode([question], normalize_embeddings=True).astype("float32")
        _, indices = self.index.search(q_emb, top_k)
        return [self.all_chunks[i] for i in indices[0]]

    def ask_llm(self, question, retrieved_chunks):
        context = "\n\n".join(f"(Page {c['page']}) {c['content']}" for c in retrieved_chunks)
        prompt = f"""
You are a helpful assistant.
Use ONLY the context below to answer the question.
If answer is not present, say "I could not find this information".

Context:
{context}

Question:
{question}
"""
        response = ollama.chat(
            model="mistral",
            messages=[{"role": "user", "content": prompt}]
        )
        return response["message"]["content"]

    def save_vector_store(self):
        if self.index:
            faiss.write_index(self.index, self.index_path)
            with open(self.chunks_path, "wb") as f:
                pickle.dump(self.all_chunks, f)
            print("Vector store saved.")

    def load_vector_store(self):
        index = faiss.read_index(self.index_path)
        with open(self.chunks_path, "rb") as f:
            chunks = pickle.load(f)
        print("Vector store loaded.")
        return index, chunks

if __name__ == "__main__":
    pdf_files = [
        r"C:\tkmits_document\Leave.pdf",
        r"C:\tkmits_document\Insurance.pdf"
    ]
    
    rag = RAGSystem(pdf_files=pdf_files)
    rag.initialize()

    while True:
        question = input("\nAsk a question (type 'exit'): ")
        if question.lower() == "exit":
            break
        retrieved = rag.retrieve_chunks(question)
        answer = rag.ask_llm(question, retrieved)
        print("\nAnswer:\n", answer)
