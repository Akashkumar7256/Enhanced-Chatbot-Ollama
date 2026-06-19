# 🦙 Enhanced Chatbot with Ollama

A fully **local, free, and private** Q&A Chatbot built with Streamlit and LangChain, powered by **Ollama** — no API key required! Run powerful LLMs like Mistral and LLaMA 3.1 completely on your own machine.

---

## ✨ Features

- 🔒 **100% Local & Private** — No data sent to any external server
- 💸 **Completely Free** — No API costs, runs on your own hardware
- 🤖 **Multiple Models** — Switch between `Mistral` and `LLaMA 3.1`
- 🌡️ **Temperature Control** — Adjust creativity of responses
- 📏 **Max Tokens Slider** — Control response length
- 📊 **LangSmith Tracing** — Built-in monitoring & debugging support
- ⚡ **Fast & Lightweight** — Streamlit UI with instant responses

---

## 🖼️ App Preview

```
┌─────────────────────────────────────────────────────┐
│  🦙 Enhanced Chatbot with Ollama                    │
│                                                     │
│  ┌─────────────┐  ┌─────────────────────────────┐  │
│  │  ⚙️ Settings │  │  Go ahead and ask your      │  │
│  │             │  │  question                   │  │
│  │  Model 🤖   │  │                             │  │
│  │  Temp 🌡️    │  │  Your Question: [__________]│  │
│  │  Tokens 📏  │  │                             │  │
│  │             │  │  Answer appears here...     │  │
│  └─────────────┘  └─────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| [Streamlit](https://streamlit.io/) | Web UI framework |
| [LangChain](https://python.langchain.com/) | LLM orchestration & prompt management |
| [Ollama](https://ollama.com/) | Local LLM runner (Mistral, LLaMA 3.1) |
| [LangSmith](https://smith.langchain.com/) | Tracing & monitoring (optional) |
| [Python Dotenv](https://pypi.org/project/python-dotenv/) | Environment variable management |

---

## 📋 Prerequisites

- Python 3.9 or higher
- **Ollama installed** on your machine → [ollama.com](https://ollama.com)
- At least one Ollama model downloaded (Mistral or LLaMA 3.1)
- A **LangChain API Key** (optional, for tracing) → [smith.langchain.com](https://smith.langchain.com)

---

## 🚀 Getting Started

### 1. Install Ollama

Download and install Ollama from [ollama.com](https://ollama.com/download)

Then pull the models you want to use:

```bash
# Pull Mistral (4GB)
ollama pull mistral

# Pull LLaMA 3.1 (4.7GB)
ollama pull llama3.1
```

Verify Ollama is running:
```bash
ollama list
```

---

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

### 5. Set Up Environment Variables

Create a `.env` file in the root directory:

```env
LANGCHAIN_API_KEY=your_langchain_api_key_here
```

> 💡 LangChain API key is optional — only needed for LangSmith tracing.

### 6. Run the App

```bash
streamlit run app.py
```

App opens at: **http://localhost:8501**

---

## 💡 How to Use

1. **Select a Model** from the sidebar (`mistral` or `llama3.1`)
2. **Adjust Temperature** — 0.0 for precise answers, 1.0 for creative ones
3. **Set Max Tokens** — controls response length (50–300)
4. **Type your question** in the input box
5. **Get instant local answers!**

---

## 💬 Example

```
Question: Explain the concept of neural networks in simple terms.

Answer:
A neural network is like a brain made of math. It has layers of 
"neurons" (numbers) that pass information to each other. It learns 
by looking at examples and adjusting itself to get better over time — 
just like how humans learn from experience.
```

---

## ⚙️ How It Works

```
User Question
     │
     ▼
ChatPromptTemplate
(System + User message)
     │
     ▼
Ollama LLM
(Mistral / LLaMA 3.1 — runs locally)
     │
     ▼
StrOutputParser
     │
     ▼
Streamlit Display ✅
```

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
├── app.py               # Main Streamlit application
├── requirement.txt      # Python dependencies
├── .env                 # API keys (NOT committed to Git)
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

### Change System Prompt

```python
("system", "You are an expert Python developer. Give code examples in every answer.")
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

> 🦙 *"Local AI. Zero Cost. Full Privacy — Powered by Ollama & LangChain."*