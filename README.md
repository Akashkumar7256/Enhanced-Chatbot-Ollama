# 📚 Document Q&A Chatbot with Ollama (RAG-powered)

A fully **local, free, and private** RAG (Retrieval-Augmented Generation) chatbot built with Streamlit and LangChain, powered by **Ollama** — no API key, no internet, no external server required! Upload your own PDF, Word, or Excel documents and get answers **grounded strictly in your data** — not the model's general training knowledge.

---

## ✨ Features

- 🔒 **100% Local & Private** — documents, embeddings, and answers never leave your machine
- 📂 **Multi-format support** — upload PDF, DOCX, and XLSX files together
- 🎯 **Grounded answers only** — chatbot answers strictly from your uploaded documents; if the answer isn't there, it says so instead of guessing
- 🧩 **Retrieval-Augmented Generation (RAG)** — documents are chunked, embedded locally, and searched with FAISS before every answer
- 📎 **Source transparency** — every answer shows exactly which document chunks it was generated from
- 🤖 **Multiple Models** — switch between `mistral` and `llama3.1`
- 🌡️ **Temperature & Top-K Control** — tune response creativity and how many chunks are retrieved
- 💸 **Completely Free** — no API costs, runs entirely on your own hardware

---

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| [Streamlit](https://streamlit.io/) | Web UI framework |
| [LangChain](https://python.langchain.com/) | LLM orchestration, prompt management, retrieval |
| [Ollama](https://ollama.com/) | Local LLM runner (Mistral, LLaMA 3.1) + local embeddings (`nomic-embed-text`) |
| [FAISS](https://github.com/facebookresearch/faiss) | Local vector store for similarity search |
| [pdfplumber](https://github.com/jsvine/pdfplumber) | PDF text extraction |
| [python-docx](https://python-docx.readthedocs.io/) | Word (.docx) text & table extraction |
| [pandas](https://pandas.pydata.org/) / [openpyxl](https://openpyxl.readthedocs.io/) | Excel (.xlsx) sheet extraction |

---

## 📋 Prerequisites

- Python 3.9 or higher
- **Ollama installed** on your machine → [ollama.com](https://ollama.com)
- At least one Ollama **chat model** downloaded (`mistral` or `llama3.1`)
- The Ollama **embedding model** `nomic-embed-text` (used for RAG — see setup below)

---

## 🚀 Getting Started

### 1. Install Ollama & pull required models

Download and install Ollama from [ollama.com](https://ollama.com/download)

```bash
# Chat models (pick one or both)
ollama pull mistral
ollama pull llama3.1

# Embedding model — required for RAG
ollama pull nomic-embed-text
```

Verify Ollama is running:
```bash
ollama list
```

### 2. Clone the Repository

```bash
git clone https://github.com/Akashkumar7256/Enhanced-Chatbot-Ollama.git
cd Enhanced-Chatbot-Ollama
```

### 3. Create a Virtual Environment (Recommended)

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirement.txt
```

### 5. Run the App

```bash
streamlit run app.py
```

App opens at: **http://localhost:8501**

---

## 💡 How to Use

1. **Upload documents** from the sidebar — PDF, DOCX, and/or XLSX (multiple files supported)
2. Click **"Process Documents"** — the app extracts text, splits it into chunks, generates local embeddings, and builds a FAISS index
3. **Select a Model** (`mistral` or `llama3.1`) and adjust **Temperature** / **Top-K** if needed
4. **Ask a question** in the input box
5. The chatbot retrieves the most relevant chunks from your documents and answers using **only that context**
6. Expand **"Sources used"** under any answer to see exactly which document chunks it came from

If a question can't be answered from the uploaded documents, the chatbot will clearly say so instead of making something up.

---

## ⚙️ How It Works (RAG Pipeline)

```
Uploaded PDF / DOCX / XLSX
          │
          ▼
   Text Extraction
 (pdfplumber / python-docx / pandas)
          │
          ▼
      Chunking
(RecursiveCharacterTextSplitter)
          │
          ▼
  Local Embeddings
 (Ollama: nomic-embed-text)
          │
          ▼
  FAISS Vector Store
          │
User Question ──► Embedding ──► Similarity Search (top-k chunks)
                                        │
                                        ▼
                         Context + Question ──► Ollama LLM
                          (mistral / llama3.1)
                                        │
                                        ▼
                              StrOutputParser
                                        │
                                        ▼
                          Streamlit Display + Sources ✅
```

Everything above — extraction, embeddings, vector search, and answer generation — runs **entirely on your local machine**. No document content or question is ever sent to an external API.

---

## 🆚 Ollama vs OpenAI — Comparison

| Feature | Ollama (This App) | OpenAI |
|--------|------------------|--------|
| Cost | ✅ Free | ❌ Paid |
| Privacy | ✅ 100% Local | ❌ Data sent to cloud |
| Internet Required | ❌ No | ✅ Yes |
| Speed | Depends on hardware | Fast |
| Model Quality | Good | Excellent |

---

## 📁 Project Structure

```
📦 Enhanced-Chatbot-Ollama/
├── app.py               # Main Streamlit application (RAG pipeline + UI)
├── requirement.txt      # Python dependencies
├── .gitignore           # Files excluded from Git
└── README.md            # Project documentation
```

---

## 🔧 Customization

### Add More Ollama Models

```python
engine = st.sidebar.selectbox(
    "Select Ollama Model:",
    ["mistral", "llama3.1", "gemma2", "phi3", "codellama"]
)
```

Pull the new model first:
```bash
ollama pull gemma2
```

### Change chunk size / overlap

```python
splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
```
Smaller chunks → more precise retrieval but less context per chunk. Larger chunks → more context but less precise matching.

### Change the strictness of answers

The system prompt controls how strictly the model sticks to the uploaded documents:
```python
"Answer the user's question using ONLY the context provided below... "
"If the answer is not present in the given context, clearly say: "
"'I could not find this information in the uploaded documents.'"
```

---

## 🤝 Contributing

Pull requests are welcome!

1. Fork the repo
2. Create your branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -m 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Open a Pull Request

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 👤 Author

**Akash Kumar**
GitHub: [@Akashkumar7256](https://github.com/Akashkumar7256)

---

> 📚 *"Your documents. Your answers. Nothing leaves your machine — Powered by Ollama, LangChain & FAISS."*
