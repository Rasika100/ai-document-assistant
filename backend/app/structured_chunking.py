import re
from backend.app.embedding import count_tokens, tokenizer

CHUNK_SIZE = 200
CHUNK_OVERLAP = 30

HEADING_PATTERN = re.compile(
    r"^\s*(?P<section_number>\d+(?:\.\d+)*)(?:\.)?\s+(?P<section_title>.+?)\s*$"
)


# Extract section number and title
def extract_heading(line):
    match = HEADING_PATTERN.match(line.strip())

    if match is None:
        return None

    return {
        "section_number": match.group("section_number"),
        "section_title": match.group("section_title")
    }


def is_heading(line):
    heading = extract_heading(line["text"])

    if heading is None:
        return None

    spans = line["spans"]

    if not spans:
        return None

    font_size = max(span["font_size"] for span in spans)
    is_bold = any(span["is_bold"] for span in spans)

    if not is_bold:
        return None

    if font_size >= 18:
        return {
            **heading,
            "level": "main"
        }

    if 12 <= font_size <= 13:
        return {
            **heading,
            "level": "subsection"
        }

    return None


# Exclude table-of-contents pages
def classify_front_matter(pages):
    content_pages = []

    for page in pages:
        text = page["text"].lower()

        if "table of contents" in text or "contents" in text:
            continue

        content_pages.append(page)

    return content_pages


# Group paragraphs under their respective sections

def split_into_sections(pages):
    sections = []
    current_section = None
    current_main_section = None

    for page in pages:
        page_number = page["page_number"]

        for line in page["lines"]:
            heading = is_heading(line)

            if heading is not None:

                if current_section is not None:
                    sections.append(current_section)

                if heading["level"] == "main":
                    current_main_section = heading["section_number"]
                    parent_section = None

                else:
                    parent_section = current_main_section

                current_section = {
                    "section_number": heading["section_number"],
                    "section_title": heading["section_title"],
                    "level": heading["level"],
                    "parent_section": parent_section,
                    "text": "",
                    "page_numbers": [page_number]
                }

            else:
                if current_section is not None:
                    current_section["text"] += line["text"] + "\n"

                    if page_number not in current_section["page_numbers"]:
                        current_section["page_numbers"].append(page_number)

    if current_section is not None:
        sections.append(current_section)

    return sections

# Splitting single big para
def split_large_text(text):
    
    # tokenizer converts readable text into numerical token IDs.
    # It is used to count total tokens
    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False
    )

    text_chunks = []
    
    step = CHUNK_SIZE - CHUNK_OVERLAP
    for start in range(0, len(token_ids), step):
        token_part = token_ids[start:start + CHUNK_SIZE]

        text_part = tokenizer.decode(token_part)

        text_chunks.append(text_part)

    return text_chunks

#splitting sections on tokens
# Split sections into smaller chunks
def chunk_sections(sections):

    chunks = []

    # Process each section independently
    for section in sections:

        section_text = section["text"].strip()

        if not section_text:
            continue

        paragraphs = section_text.split("\n\n")

        current_chunk = ""
        current_tokens = 0

        for paragraph in paragraphs:

            paragraph = paragraph.strip()

            if not paragraph:
                continue

            paragraph_tokens = count_tokens(paragraph)

            # Handle a paragraph larger than the chunk size
            if paragraph_tokens > CHUNK_SIZE:

                # First, save any text already in the buffer
                if current_chunk:
                    chunks.append({
                        "text": current_chunk.strip(),
                        "section_number": section["section_number"],
                        "section_title": section["section_title"],
                        "parent_section": section["parent_section"],
                        "level": section["level"],
                        "page_numbers": section["page_numbers"]
                    })

                    current_chunk = ""
                    current_tokens = 0

                # Split the oversized paragraph into smaller pieces
                paragraph_parts = split_large_text(paragraph)

                # Create a chunk for each piece
                for part in paragraph_parts:

                    chunks.append({
                        "text": part,
                        "section_number": section["section_number"],
                        "section_title": section["section_title"],
                        "parent_section": section["parent_section"],
                        "level": section["level"],
                        "page_numbers": section["page_numbers"]
                    })

                # Do not process this paragraph again
                continue

            # Add paragraph if it fits in the current chunk
            if current_tokens + paragraph_tokens <= CHUNK_SIZE:

                current_chunk += paragraph + "\n\n"
                current_tokens = count_tokens(current_chunk)

            else:

                # Save the current chunk
                if current_chunk:
                    chunks.append({
                        "text": current_chunk.strip(),
                        "section_number": section["section_number"],
                        "section_title": section["section_title"],
                        "parent_section": section["parent_section"],
                        "level": section["level"],
                        "page_numbers": section["page_numbers"]
                    })

                # Start a new chunk with the current paragraph
                current_chunk = paragraph + "\n\n"
                current_tokens = count_tokens(current_chunk)

        # Save the remaining text after processing all paragraphs
        if current_chunk:

            chunks.append({
                "text": current_chunk.strip(),
                "section_number": section["section_number"],
                "section_title": section["section_title"],
                "parent_section": section["parent_section"],
                "level": section["level"],
                "page_numbers": section["page_numbers"]
            })

    return chunks

if __name__ == "__main__":

    long_paragraph = "Employees must protect company information. " * 60

    test_sections = [
        {
            "section_number": "1",
            "section_title": "Introduction",
            "parent_section": None,
            "level": "main",
            "text": long_paragraph,
            "page_numbers": [1]
        }
    ]

    test_chunks = chunk_sections(test_sections)

    for index, chunk in enumerate(test_chunks):
        print(f"\nCHUNK {index + 1}")
        print("Tokens:", count_tokens(chunk["text"]))
        print("Text preview:", chunk["text"][:100])