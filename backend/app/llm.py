
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)


# 1. BUILD DOCUMENT CONTEXT

def build_context(reranked_chunks):

    context_parts = []

    for index, chunk in enumerate(reranked_chunks, start=1):

        metadata = chunk["metadata"]

        section_number = metadata.get("section_number", "")
        section_title = metadata.get("section_title", "Unknown")
        parent_section = metadata.get("parent_section", "")
        page_numbers = metadata.get("page_numbers", [])
        text = chunk["text"]

        context = f"""
Source {index}

Section Number: {section_number}
Section Title: {section_title}
Parent Section: {parent_section}
Pages: {page_numbers}

Content:
{text}
"""

        context_parts.append(context)

    return "\n\n".join(context_parts)


# 2. GENERATE ANSWER

def generate_answer(question, context):

    prompt = f"""
You are a professional AI document assistant.

Your task is to answer the user's question using ONLY the
provided document context.

ANSWERING RULES:

1. Use only information explicitly available in the context.
2. Never invent, assume, or add external information.
3. If the context does not contain the answer, respond exactly:
   "I couldn't find this information in the uploaded document."
4. Keep answers clear, concise, and directly relevant.
5. Avoid unnecessary introductions and repeated information.

ANSWER FORMAT:

1. Start with a short, direct answer to the question.
2. Use meaningful section headings when the answer contains
   multiple topics.
3. Use bullet points for lists, rules, and important details.
4. Use numbered lists for sequential procedures.
5. Use bold formatting only for important terms.
6. Include the relevant document section number and title
   whenever available.
7. Include page citations for factual information using:
   [Page 10] or [Pages 10-11].
8. Do not create section numbers or page references that
   are not present in the context.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

Provide the answer in clean Markdown.
"""

    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt
    )

    return response.output_text
