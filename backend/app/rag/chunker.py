import re
from typing import List, Dict, Any

def chunk_markdown(content: str, max_chunk_words: int = 350, overlap_words: int = 40) -> List[Dict[str, Any]]:
    """
    Parses markdown content, tracks section headers (e.g., #, ##, ###),
    and chunks the text into blocks of 300-500 tokens (approx 250-350 words)
    maintaining a 10-15% overlap.
    """
    lines = content.split("\n")
    chunks = []
    
    current_section = "Introduction"
    current_text = []
    word_count = 0
    
    for line in lines:
        # Check if line is a header (allowing optional leading whitespace)
        header_match = re.match(r"^\s*(#{1,6})\s+(.*)$", line)
        if header_match:
            # If we already have accumulated text, chunk it before moving to the next section
            if current_text:
                section_chunks = _split_into_overlapping_chunks(
                    " ".join(current_text), current_section, max_chunk_words, overlap_words
                )
                chunks.extend(section_chunks)
                current_text = []
                word_count = 0
            
            # Update active section heading
            current_section = header_match.group(2).strip()
            continue
            
        # Accumulate standard text lines
        cleaned_line = line.strip()
        if cleaned_line:
            current_text.append(cleaned_line)
            word_count += len(cleaned_line.split())
            
            # Chunk dynamically if text gets too large
            if word_count >= max_chunk_words:
                section_chunks = _split_into_overlapping_chunks(
                    " ".join(current_text), current_section, max_chunk_words, overlap_words
                )
                chunks.extend(section_chunks)
                
                # Keep overlap words for the next block
                all_words = " ".join(current_text).split()
                overlap_text = all_words[-overlap_words:] if len(all_words) > overlap_words else all_words
                current_text = [" ".join(overlap_text)]
                word_count = len(overlap_text)
                
    # Process remaining trailing text
    if current_text:
        section_chunks = _split_into_overlapping_chunks(
            " ".join(current_text), current_section, max_chunk_words, overlap_words
        )
        chunks.extend(section_chunks)
        
    return chunks


def _split_into_overlapping_chunks(
    text: str, section: str, max_words: int, overlap: int
) -> List[Dict[str, Any]]:
    """Splits a single block of text into sub-chunks with overlap."""
    words = text.split()
    if len(words) <= max_words:
        return [{
            "section": section,
            "text": text,
            "word_count": len(words)
        }]
        
    sub_chunks = []
    start = 0
    while start < len(words):
        end = start + max_words
        chunk_words = words[start:end]
        sub_chunks.append({
            "section": section,
            "text": " ".join(chunk_words),
            "word_count": len(chunk_words)
        })
        start += (max_words - overlap)
        
    return sub_chunks
