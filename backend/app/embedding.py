from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

tokenizer = model.tokenizer


def count_tokens(text):
    encoded = tokenizer(
        text,
        add_special_tokens=True,
        truncation=False
    )

    return len(encoded["input_ids"])


def generate_embeddings(texts):
    embeddings = model.encode(texts)
    return embeddings

