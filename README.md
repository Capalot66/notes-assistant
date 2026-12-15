# Notes Assistant

A local AI-powered study assistant that allows students to upload lecture PDFs, search their contents using semantic similarity, and generate explanations based on retrieved lecture material.

The project explores Retrieval-Augmented Generation (RAG) by combining document processing, vector-based information retrieval, and local language model inference.

## Features

- **PDF processing:** Extracts text from uploaded lecture PDFs.
- **Text chunking:** Splits extracted text into smaller overlapping sections.
- **Semantic search:** Uses sentence embeddings to find lecture passages relevant to a student's question.
- **Vector storage:** Uses ChromaDB to store and retrieve document embeddings.
- **Local AI responses:** Uses Ollama to generate answers from retrieved lecture passages.
- **Source references:** Displays retrieved passages and their corresponding page numbers.

## How It Works

The application follows a Retrieval-Augmented Generation (RAG) flow:

1. **Upload:** The student uploads a lecture PDF through the interface.
2. **Text extraction:** The application extracts text from the PDF, keeping track of the page numbers as well.
3. **Chunking:** Extracted text is divided into smaller, overlapping sections.
4. **Embedding:** Each text chunk is converted into a numerical vector using a sentence-transformer model.
5. **Indexing:** The vectors, text and associated metadata are added to a ChromaDB collection.
6. **Retrieval:** When a student asks a question, the question is embedded and compared against the stored vectors to retrieve relevant passages.
7. **Answer generation:** The retrieved passages and question are sent to a local language model through Ollama(Ollama3.2:3b).
8. **Results:** The generated answer and retrieved source passages are displayed in the interface.

## Technologies Used

- Python
- Streamlit
- PyPDF
- Sentence Transformers
- ChromaDB
- Ollama
