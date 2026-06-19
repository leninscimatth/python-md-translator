import regex

def count_words(sentence: str, mask_map: dict = None) -> int:
    """
    Counts words in a sentence with custom weights for protected elements.
    Normal words/numbers = 1 word.
    Inline Math ($...$) = 2 words.
    Block Math ($$...$$) = 5 words.
    Other masks = 1 word.
    """
    if mask_map is None:
        mask_map = {}
        
    tokens = sentence.split()
    total_words = 0
    for token in tokens:
        masks = regex.findall(r'<<<MASK_\d+>>>', token)
        if masks:
            for mask in masks:
                if mask in mask_map:
                    orig = mask_map[mask]
                    if orig.startswith('$$') and orig.endswith('$$'):
                        total_words += 5
                    elif orig.startswith('$') and orig.endswith('$'):
                        total_words += 2
                    else:
                        total_words += 1
                else:
                    total_words += 1
                    
            clean_token = regex.sub(r'<<<MASK_\d+>>>', '', token)
            if any(c.isalnum() for c in clean_token):
                total_words += 1
        else:
            if any(c.isalnum() for c in token):
                total_words += 1
                
    return total_words

def split_sentences(text: str) -> list[str]:
    """
    Splits a paragraph into sentences based on periods (.).
    Preserves the period at the end of each sentence.
    """
    if not text.strip():
        return []
    raw_sentences = regex.split(r'(?<=\.)\s+', text)
    return [s.strip() for s in raw_sentences if s.strip()]

def split_super_long_sentence(sentence: str) -> list[str]:
    """
    Splits a sentence > 27 words based on commas, semicolons, or colons.
    - 1 mark -> split after 1st.
    - 2, 3, 4, 5 marks -> split after 2nd.
    - 6+ marks -> split after 3rd.
    """
    # Split by spaces following a comma, semicolon, or colon
    parts = regex.split(r'(?<=[,;:])\s+', sentence)
    num_marks = len(parts) - 1
    
    if num_marks == 0:
        return [sentence]
        
    if num_marks == 1:
        split_idx = 1
    elif 2 <= num_marks <= 5:
        split_idx = 2
    else:
        split_idx = 3
        
    first_part = " ".join(parts[:split_idx])
    second_part = " ".join(parts[split_idx:])
    
    # Filter out empty parts just in case
    return [p for p in [first_part, second_part] if p.strip()]

def format_text_block(text: str, mask_map: dict = None) -> str:
    """
    Applies the new Context-Aware Line Breaking algorithm:
    - <= 20 words: merge into current line up to 23 words.
    - 21 - 27 words: force stand alone on a single line.
    - > 27 words: split by commas, semicolons, or colons.
    """
    paragraphs = text.split('\n')
    formatted_paragraphs = []
    
    for paragraph in paragraphs:
        if not paragraph.strip():
            formatted_paragraphs.append(paragraph)
            continue
            
        sentences = split_sentences(paragraph)
        if not sentences:
            formatted_paragraphs.append(paragraph)
            continue
            
        finished_lines = []
        current_line = []
        current_word_count = 0
        
        for sentence in sentences:
            w_count = count_words(sentence, mask_map)
            
            if w_count > 27:
                # Flush current line first
                if current_line:
                    finished_lines.append(" ".join(current_line))
                    current_line = []
                    current_word_count = 0
                
                # Split the super long sentence and add its parts as separate lines
                split_parts = split_super_long_sentence(sentence)
                finished_lines.extend(split_parts)
                
            elif 20 < w_count <= 27:
                # Force stand alone on one line
                if current_line:
                    finished_lines.append(" ".join(current_line))
                    current_line = []
                    current_word_count = 0
                finished_lines.append(sentence)
                
            else:
                # w_count <= 20
                if current_word_count + w_count <= 23:
                    current_line.append(sentence)
                    current_word_count += w_count
                else:
                    if current_line:
                        finished_lines.append(" ".join(current_line))
                    current_line = [sentence]
                    current_word_count = w_count
                    
        if current_line:
            finished_lines.append(" ".join(current_line))
            
        formatted_paragraphs.append("\n".join(finished_lines))
        
    return "\n".join(formatted_paragraphs)
