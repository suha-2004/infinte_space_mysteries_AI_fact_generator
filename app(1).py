# =========================
# INSTALL REQUIREMENTS
# =========================
!pip install -q gradio wikipedia-api groq

# =========================
# IMPORTS
# =========================
import gradio as gr
import wikipediaapi
import random
from groq import Groq
import os

# =========================
# GROQ API KEY
# =========================
# Put your key here OR use Hugging Face secret env variable
client = Groq(
    api_key=os.environ.get("GROQ_API_KEY", "YOUR_API_KEY")
)

# =========================
# WIKIPEDIA SETUP
# =========================
wiki = wikipediaapi.Wikipedia(
    language="en",
    user_agent="space-mystery-app"
)

# =========================
# GLOBAL STORAGE
# =========================
chunks = []
topic_name = ""

# =========================
# LOAD TOPIC
# =========================
def load_topic(topic):

    global chunks, topic_name

    topic_name = topic

    page = wiki.page(topic)

    if not page.exists():
        return "❌ Topic not found in Wikipedia"

    text = page.text.replace("\n", " ")

    # split into chunks
    chunks = [
        text[i:i+800]
        for i in range(0, len(text), 800)
        if len(text[i:i+800].strip()) > 100
    ]

    return f"✅ Loaded: {topic} | Chunks: {len(chunks)}"

# =========================
# GENERATE FACT
# =========================
def generate_fact():

    if not chunks:
        return "⚠️ Please load a topic first"

    chunk = random.choice(chunks)

    prompt = f"""
You are a space science educator.

STRICT RULES:
- Do NOT write questions
- Do NOT use "Did you know"
- Do NOT use "Have you ever"
- Do NOT add introductions or titles
- Only write factual statements
- Maximum 2 sentences
- Must be simple, direct, and scientific

OUTPUT:
One clean fact sentence only.

TEXT:
{chunk}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=80
    )

    return response.choices[0].message.content

# ===========
# UI 
# ===========
with gr.Blocks() as app:

    gr.Markdown("# 🌌 Infinite Space Mysteries Feed")
    gr.Markdown("Enter a space topic and explore endless AI-generated facts.")

    topic_input = gr.Textbox(label="Enter Space Topic (e.g. Black hole, Mars, Galaxy)")

    load_btn = gr.Button("Load Topic")

    status = gr.Textbox(label="Status")

    fact_box = gr.Textbox(label="🌠 Space Fact", lines=4)

    next_btn = gr.Button("Next Fact ➜")

    load_btn.click(load_topic, inputs=topic_input, outputs=status)
    next_btn.click(generate_fact, outputs=fact_box)

app.launch(share=True)
