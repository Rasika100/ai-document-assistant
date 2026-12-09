import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)

# CONTEXT CONSTRUCTION (Construct the string from list of dict)
def build_context(reranked_chunks):
    
    context_parts = []
    
    for index, chunk in enumerate(reranked_chunks, start=1):
        
        metadata = chunk["metadata"]
        
        section_title = metadata.get("section_title", "Unknown")
        page_numbers = metadata.get("page_numbers", [])
        text = chunk["text"]
        
        pages = page_numbers
        
        context = f"""
        source {index}
        section: {section_title}
        pages: {pages}
        content: {text}
        """
        
        context_parts.append(context)
    return "\n\n".join(context_parts)

# Answer generation (prompt)
def generate_answer(question, context):

    prompt = f"""
    You are a document question-answering assistant.

    Answer the user's question using ONLY the provided document context.

    Rules:
    - Do not use outside knowledge.
    - Do not invent or assume information.
    - Include page references in your answer.
    - If the answer is not available in the context, respond:
      "I couldn't find this information in the uploaded document."

    Document Context:
    {context}

    User Question:
    {question}

    Answer:
    """

    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt
    )

    return response.output_text