import os
import json
import tempfile

import streamlit as st
import pandas as pd
import pdfplumber
from docx import Document as DocxDocument

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter


def read_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def read_docx(path):
    doc = DocxDocument(path)
    text = ""

    for para in doc.paragraphs:
        if para.text.strip():
            text += para.text + "\n"

    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells)
            if row_text.strip(" |"):
                text += row_text + "\n"

    return text


def read_excel_as_row_chunks(path):
    """Each row becomes its own chunk, formatted as a plain sentence.
    This matters for spreadsheets: dumping the whole sheet as one blob and
    then cutting it every N characters splits rows apart randomly, so a
    specific lookup (e.g. one college's row) can end up missing from every
    retrieved chunk. One row = one chunk fixes that."""
    row_chunks = []
    sheets = pd.read_excel(path, sheet_name=None)
    for sheet_name, df in sheets.items():
        for _, row in df.iterrows():
            parts = []
            for col in df.columns:
                value = row[col]
                if isinstance(value, float) and value.is_integer():
                    value = int(value)
                parts.append(f"{col}: {value}")
            row_chunks.append(", ".join(parts))
    return row_chunks


def get_chunks_from_file(uploaded_file, text_splitter):
    extension = uploaded_file.name.split(".")[-1].lower()

    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix="." + extension)
    temp_file.write(uploaded_file.getbuffer())
    temp_file.close()

    try:
        if extension == "pdf":
            text = read_pdf(temp_file.name)
            raw_chunks = text_splitter.split_text(text) if text.strip() else []
        elif extension == "docx":
            text = read_docx(temp_file.name)
            raw_chunks = text_splitter.split_text(text) if text.strip() else []
        elif extension in ("xlsx", "xls"):
            raw_chunks = read_excel_as_row_chunks(temp_file.name)
        else:
            raw_chunks = []
    finally:
        os.remove(temp_file.name)

    return [f"[{uploaded_file.name}]\n{chunk}" for chunk in raw_chunks]


def create_knowledge_base(uploaded_files):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=150,
    )

    all_chunks = []
    for uploaded_file in uploaded_files:
        all_chunks.extend(get_chunks_from_file(uploaded_file, text_splitter))

    if not all_chunks:
        return None, []

    embedding_model = OllamaEmbeddings(model="nomic-embed-text")
    vectorstore = FAISS.from_texts(all_chunks, embedding_model)

    save_knowledge_base(vectorstore, all_chunks)

    return vectorstore, all_chunks


INDEX_DIR = "DOC_DB"
CHUNKS_FILE = os.path.join(INDEX_DIR, "chunks.json")


def save_knowledge_base(vectorstore, all_chunks):
    """Persist the FAISS index and chunk list to disk so documents don't
    need to be re-uploaded and re-processed every time the app restarts."""
    os.makedirs(INDEX_DIR, exist_ok=True)
    vectorstore.save_local(INDEX_DIR)
    with open(CHUNKS_FILE, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f)


def load_saved_knowledge_base():
    """Load a previously saved index from disk, if one exists."""
    if not os.path.exists(CHUNKS_FILE):
        return None, []

    try:
        embedding_model = OllamaEmbeddings(model="nomic-embed-text")
        vectorstore = FAISS.load_local(
            INDEX_DIR, embedding_model, allow_dangerous_deserialization=True
        )
        with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
            all_chunks = json.load(f)
        return vectorstore, all_chunks
    except Exception:
        return None, []


RAG_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are a helpful document question-answering assistant.

Answer strictly using the provided context.

Rules:
1. Do not use outside knowledge.
2. Do not guess, infer, or assume anything.
3. For list questions, return ALL matching items present in the context.
4. Do not add items that are not present in the context.
5. If the question asks for a list, use a clear numbered or bulleted list.
6. If multiple documents are present, use only the document containing the relevant information.
7. If the answer is not present in the context, reply exactly:
"I could not find this information in the uploaded documents."
8. Keep the answer concise, but do not shorten a requested list.
""",
    ),
    ("user", "Context:\n{context}\n\nQuestion: {question}"),
])


STOPWORDS = {
    "the", "is", "are", "and", "for", "kya", "hai", "kaise", "mein", "ka",
    "ki", "ke", "se", "ko", "par", "aur", "kis", "kaun", "hain", "about",
    "what", "does", "do", "you", "please", "tell",
}


def clean_tokens(question):
    return [w.strip("?.,!।'\"").lower() for w in question.split()]


def phrase_search(question, all_chunks):
    """Matches multi-word phrases from the question (e.g. 'north campus' or
    'hindu college') against chunks. This is far more precise than matching
    single words, which often over-match (e.g. 'campus' or 'college' appear
    in almost every row of a college list) or completely miss a specific
    name buried among many similar-looking chunks."""
    tokens = clean_tokens(question)
    phrases = set()
    for i in range(len(tokens) - 1):
        bigram = f"{tokens[i]} {tokens[i + 1]}"
        if len(bigram) > 7:
            phrases.add(bigram)

    return [chunk for chunk in all_chunks if any(p in chunk.lower() for p in phrases)]


def keyword_search(question, all_chunks, max_results=10):
    """Single-word substring match as a broader fallback net. Used when
    phrase matching doesn't find enough — catches cases like a rare,
    specific term (e.g. 'ragging') that reliably identifies the right
    chunk even on its own."""
    words = [w.strip("?.,!।'\"").lower() for w in question.split()]
    keywords = [w for w in words if len(w) > 3 and w not in STOPWORDS]
    limit = len(all_chunks) if max_results is None else max_results

    matches = []
    for chunk in all_chunks:
        chunk_lower = chunk.lower()
        if any(keyword in chunk_lower for keyword in keywords):
            matches.append(chunk)
        if len(matches) >= limit:
            break
    return matches


def ask_question(question, knowledge_base, all_chunks, model_name, temperature, num_chunks):
    phrase_matches = phrase_search(question, all_chunks)

    if len(phrase_matches) >= 3:
        combined_chunks = phrase_matches[:num_chunks]
    else:
        semantic_docs = knowledge_base.similarity_search(question, k=num_chunks)
        semantic_texts = [doc.page_content for doc in semantic_docs]
        keyword_texts = keyword_search(question, all_chunks, max_results=15)

        combined_chunks = []
        seen = set()
        for text in phrase_matches + semantic_texts + keyword_texts:
            if text not in seen:
                seen.add(text)
                combined_chunks.append(text)
        combined_chunks = combined_chunks[:num_chunks]

    context_text = "\n\n".join(combined_chunks)

    llm = Ollama(model=model_name, temperature=temperature)
    chain = RAG_PROMPT | llm | StrOutputParser()
    answer = chain.invoke({"context": context_text, "question": question})

    return answer, combined_chunks

st.set_page_config(page_title="ShivGyaan AI", page_icon="📚")
st.title("Shiv Saarthi Chatbot")
st.write("Upload your documents. The chatbot answers strictly from their content.")

with st.sidebar:
    st.subheader("Settings")
    model_name = st.selectbox("Ollama Model", ["llama3.1", "mistral"])
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3)
    num_chunks = st.slider("Chunks to retrieve (k)", 1, 15, 8)

    st.markdown("---")
    st.subheader("Upload Documents")
    uploaded_files = st.file_uploader(
        "Choose files...",
        type=["pdf", "docx", "xlsx", "xls"],
        accept_multiple_files=True,
    )
    process_button = st.button("Process Documents")

    st.markdown("---")
    clear_button = st.button("Remove saved documents")

if "knowledge_base" not in st.session_state:
    kb, chunks = load_saved_knowledge_base()
    st.session_state.knowledge_base = kb
    st.session_state.all_chunks = chunks
    if kb is not None:
        st.sidebar.info(f"Loaded previously saved documents ({len(chunks)} chunks).")

if process_button:
    if not uploaded_files:
        st.sidebar.error("Please upload at least one file first.")
    else:
        with st.spinner("Processing documents..."):
            kb, chunks = create_knowledge_base(uploaded_files)
            st.session_state.knowledge_base = kb
            st.session_state.all_chunks = chunks

        if st.session_state.knowledge_base is None:
            st.sidebar.error("Could not extract any text from the uploaded files.")
        else:
            st.sidebar.success(
                f"Documents processed and saved — {len(chunks)} chunks indexed. "
                f"You can ask questions now."
            )

if clear_button:
    st.session_state.knowledge_base = None
    st.session_state.all_chunks = []
    if os.path.exists(INDEX_DIR):
        import shutil
        shutil.rmtree(INDEX_DIR)
    st.sidebar.success("Saved documents cleared.")

st.markdown("---")

if st.session_state.knowledge_base is None:
    st.info("Upload and process your documents from the sidebar.")
else:
    question = st.text_input("Your question:")

    if question:
        with st.spinner("Generating answer..."):
            answer, sources = ask_question(
                question,
                st.session_state.knowledge_base,
                st.session_state.all_chunks,
                model_name,
                temperature,
                num_chunks,
            )

        st.markdown("### Answer")
        st.write(answer)

        with st.expander(f"Sources used ({len(sources)} chunks)"):
            for i, chunk_text in enumerate(sources, start=1):
                st.markdown(f"**Chunk {i}:**")
                st.text(chunk_text[:400])
                st.markdown("---")
