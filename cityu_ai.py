Python 3.11.0 (main, Oct 24 2022, 18:26:48) [MSC v.1933 64 bit (AMD64)] on win32
Type "help", "copyright", "credits" or "license()" for more information.
>>> # ==========================================
... # 🛡️ CITYU GUARDIAN AI – BUILT-IN DATA VERSION
... # ==========================================
... 
... import os, sys
... print("📦 Installing packages...")
... !{sys.executable} -m pip install -q langchain langchain-community langchain-text-splitters sentence-transformers chromadb transformers accelerate gradio pypdf python-pptx
... 
... import hashlib
... import gradio as gr
... 
... from langchain_text_splitters import RecursiveCharacterTextSplitter
... from langchain_community.embeddings import HuggingFaceEmbeddings
... from langchain_community.vectorstores import Chroma
... 
... from transformers import T5Tokenizer, T5ForConditionalGeneration
... from pypdf import PdfReader
... from pptx import Presentation
... 
... 
... # ==========================================
... # LOAD MODEL
... # ==========================================
... 
... print("🤖 Loading AI brain...")
... 
... tokenizer = T5Tokenizer.from_pretrained("google/flan-t5-base")
... model = T5ForConditionalGeneration.from_pretrained("google/flan-t5-base")
... 
... 
... # ==========================================
... # YOUR 20 DOCUMENT FILES (EDIT THIS)
... # ==========================================
... 
... DOCUMENTS = [
...     "1_Centre_Of_Foundation.pptx",
...     "1_STAD.pptx",
...     "2_EXAM.pptx",
...     "2_Faculty_Of_English_Language_Studies.pptx",
...     "3_LIBRARY.pptx",
...     "3_2_Faculty_of_Interior_Design.pdf",
...     "4_PPTIN.pptx",
...     "5_Faculty_Of_Business.pptx",
...     "6_Faculty_Of_Art_Design_Fashion.pdf",
...     "6_VISA.pptx",
...     "7_Faculty_Of_Information_Technology.pptx",
...     "8_Centre_Of_Language_Studies.pdf",
...     "9_Faculty_Of_Safety_Health.pptx",
...     "11_Faculty_Of_Allied_Health_Science.pptx",
...     "12_TESL.pptx",
...     "13_Faculty_Of_Art_Design_Graphic.pdf",
...     "14_CITYU_POSTGRADUATE_STUDENT_HANDBOOK.pdf",
...     "128_CITYU_INTERNATIONAL_STUDENT_HANDBOOK.pdf",
...     "129_CITYU_LOCAL_STUDENT_HANDBOOK.pdf",
...     "NOTICE_Bursar_Portal.pdf"
... ] 


# ==========================================
# EXTRACT TEXT
# ==========================================

def extract_text(filepath):

    text = ""

    try:
        if filepath.endswith(".pdf"):
            reader = PdfReader(filepath)
            for page in reader.pages:
                content = page.extract_text()
                if content:
                    text += content + " "

        elif filepath.endswith(".txt"):
            with open(filepath, "r", encoding="utf-8") as f:
                text += f.read()

        elif filepath.endswith(".pptx"):
            prs = Presentation(filepath)
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + " "

    except:
        pass

    return text


# ==========================================
# BUILD DATABASE (AUTO RUN)
# ==========================================

def build_db():

    print("📄 Loading all documents...")

    all_text = ""

    for doc in DOCUMENTS:
        all_text += extract_text(doc)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=150
    )

    chunks = splitter.split_text(all_text)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print("🧠 Training AI...")

    return Chroma.from_texts(chunks, embeddings)


vector_db = build_db()


# ==========================================
# FAKE NEWS DETECTION
# ==========================================

def detect(query, history):

    docs = vector_db.similarity_search(query, k=6)
    context = " ".join([d.page_content for d in docs])

    prompt = f"""
You are CityU Guardian AI.

Speak naturally like ChatGPT.

Verify the claim using documents.

Return:

Verdict:
Confidence:
Explanation:
Evidence:

---

Claim:
{query}

Context:
{context}
"""

    inputs = tokenizer(prompt, return_tensors="pt", truncation=True)
    outputs = model.generate(**inputs, max_new_tokens=350)

    answer = tokenizer.decode(outputs[0], skip_special_tokens=True)

    hash_id = hashlib.sha256(answer.encode()).hexdigest()[:10]

    return answer + f"\n\n🔐 ID: {hash_id}"


# ==========================================
# UI
# ==========================================

with gr.Blocks() as demo:

    gr.Markdown("# 🛡️ CityU Guardian AI")
    gr.Markdown("### Fake News Detection System (Pre-Trained Version)")
    gr.Markdown("AI is already trained on 20 official documents.")

    chatbot = gr.Chatbot(height=500)

    msg = gr.Textbox(
        placeholder="Enter a claim...",
        label="Claim"
    )

    send = gr.Button("Analyze")

    def respond(message, chat_history):

        chat_history.append((message, "🔍 Analyzing..."))

        reply = detect(message, chat_history)

        chat_history[-1] = (message, reply)

        return "", chat_history

    send.click(respond, [msg, chatbot], [msg, chatbot])
    msg.submit(respond, [msg, chatbot], [msg, chatbot])


