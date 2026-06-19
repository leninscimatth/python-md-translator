import time
import regex
import concurrent.futures
from deep_translator import GoogleTranslator
from formatting import format_text_block

class Masker:
    def __init__(self, forbidden_words=None):
        self.mask_map = {}
        self.counter = 0
        self.forbidden_words = sorted(forbidden_words or [], key=len, reverse=True)
        
    def add_mask(self, text: str) -> str:
        mask = f"<<<MASK_{self.counter}>>>"
        self.mask_map[mask] = text
        self.counter += 1
        return mask
        
    def mask_text(self, text: str) -> str:
        text = regex.sub(r'\A---\s*\n(.*?)\n---\s*\n', lambda m: self.add_mask(m.group(0)), text, flags=regex.DOTALL)
        text = regex.sub(r'\$\$(.*?)\$\$', lambda m: self.add_mask(m.group(0)), text, flags=regex.DOTALL)
        text = regex.sub(r'(?<!\$)\$(?!\$)([^$\n]+?)(?<!\$)\$(?!\$)', lambda m: self.add_mask(m.group(0)), text)
        text = regex.sub(r'```(.*?)```', lambda m: self.add_mask(m.group(0)), text, flags=regex.DOTALL)
        text = regex.sub(r'`([^`\n]+?)`', lambda m: self.add_mask(m.group(0)), text)
        text = regex.sub(r'\\[a-zA-Z]+(?:\s*\[[^\]]*\])?(?:\s*\{[^{}]*\})*', lambda m: self.add_mask(m.group(0)), text)
        text = regex.sub(r'<[^>]+>', lambda m: m.group(0) if "MASK_" in m.group(0) else self.add_mask(m.group(0)), text)
        text = regex.sub(r'(?<=]\()[^)]+(?=\))', lambda m: self.add_mask(m.group(0)), text)
        
        for word in self.forbidden_words:
            if not word.strip(): continue
            escaped_word = regex.escape(word.strip())
            pattern = rf'(?<!\w){escaped_word}(?!\w)'
            text = regex.sub(pattern, lambda m: self.add_mask(m.group(0)), text, flags=regex.IGNORECASE)
            
        return text
        
    def unmask_text(self, text: str) -> str:
        for _ in range(10):
            has_masks = False
            matches = regex.findall(r'<<<[^>]*?MASK[^>]*?_?\s*(\d+)\s*>>>', text, flags=regex.IGNORECASE)
            if not matches: break
                
            for match in matches:
                mask_id = int(match)
                mask_key = f"<<<MASK_{mask_id}>>>"
                if mask_key in self.mask_map:
                    pattern = rf'<<<\s*(?i:MASK)\s*_\s*{mask_id}\s*>>>'
                    orig = self.mask_map[mask_key]
                    text = regex.sub(pattern, lambda m: orig, text)
                    has_masks = True
            
            if not has_masks: break
                
        for mask_key, orig in self.mask_map.items():
            if mask_key in text:
                text = text.replace(mask_key, orig)
                
        return text

class MarkdownTranslatorCore:
    def __init__(self, forbidden_words=None, log_callback=None):
        self.forbidden_words = forbidden_words or []
        self.log_callback = log_callback or (lambda msg: print(msg))
        self.translator = GoogleTranslator(source='auto', target='vi')
        self.cache = {}
        
    def log(self, message: str):
        self.log_callback(message)

    def is_table_separator_row(self, line: str) -> bool:
        stripped = line.strip()
        if not stripped or '|' not in stripped:
            return False
        return all(c in '|:- \t' for c in stripped) and '-' in stripped

    def translate_chunks_concurrently(self, texts: list[str]) -> list[str]:
        results = [None] * len(texts)
        jobs_to_run = []
        
        # 1. Bypass and Cache checks
        for i, text in enumerate(texts):
            stripped = text.strip()
            # Bypass if purely spaces or just masks
            if not stripped or regex.match(r'^(?:\s*<<<\s*MASK_\d+\s*>>>\s*)+$', stripped):
                results[i] = text
            elif stripped in self.cache:
                results[i] = text.replace(stripped, self.cache[stripped])
            else:
                jobs_to_run.append((i, stripped))
                
        if not jobs_to_run:
            return results
            
        # 2. Batching (Chunking) logic
        chunks = []
        current_chunk = []
        current_len = 0
        # Limit Google Translate size to ~2000-3000 chars
        for i, text in jobs_to_run:
            if current_len + len(text) > 2500 and current_chunk:
                chunks.append(current_chunk)
                current_chunk = []
                current_len = 0
            current_chunk.append((i, text))
            current_len += len(text)
        if current_chunk:
            chunks.append(current_chunk)
            
        # 3. ThreadPool Worker
        def process_chunk(chunk):
            texts_only = [item[1] for item in chunk]
            separator = "\n\n<<<###>>>\n\n"
            combined = separator.join(texts_only)
            
            for attempt in range(3):
                try:
                    translated = self.translator.translate(combined)
                    if translated:
                        parts = regex.split(r'<<<\s*#+\s*>>>', translated)
                        if len(parts) >= len(chunk):
                            return [p.strip() for p in parts[:len(chunk)]]
                except Exception as e:
                    time.sleep(1)
                    
            # Fallback to individual sequential translation if batch fails
            fallback_res = []
            for t in texts_only:
                try:
                    res = self.translator.translate(t)
                    fallback_res.append(res if res else t)
                except:
                    fallback_res.append(t)
            return fallback_res

        # 4. Execute Multi-threading
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_chunk = {executor.submit(process_chunk, c): c for c in chunks}
            for future in concurrent.futures.as_completed(future_to_chunk):
                chunk = future_to_chunk[future]
                try:
                    res = future.result()
                    for (i, original), translated in zip(chunk, res):
                        self.cache[original] = translated
                        results[i] = translated
                except Exception as e:
                    self.log(f"Lỗi khi dịch lô dữ liệu: {e}")
                    for i, original in chunk:
                        results[i] = original
                        
        return results

    def translate_markdown(self, markdown_content: str) -> str:
        self.log("Bắt đầu chuẩn bị tài liệu (Lexing & Masking)...")
        masker = Masker(self.forbidden_words)
        
        masked_text = masker.mask_text(markdown_content)
        self.log(f"Đã khóa thành công {masker.counter} phần tử cấu trúc & thuật ngữ cấm dịch.")
        
        lines = masked_text.split('\n')
        
        # Group lines into blocks
        blocks = []
        current_block_type = None
        current_block_lines = []
        
        def flush_block():
            nonlocal current_block_type, current_block_lines
            if current_block_lines:
                blocks.append((current_block_type, current_block_lines))
                current_block_lines = []
            current_block_type = None

        for line in lines:
            stripped = line.strip()
            if not stripped:
                if current_block_type != 'blank': flush_block()
                current_block_type = 'blank'
                current_block_lines.append(line)
                continue
            if regex.match(r'^#+\s+', stripped):
                flush_block()
                blocks.append(('header', [line]))
                continue
            if '|' in line:
                if current_block_type != 'table': flush_block()
                current_block_type = 'table'
                current_block_lines.append(line)
                continue
            if regex.match(r'^(\s*[-*+]\s+|\s*\d+\.\s+)', line):
                if current_block_type != 'list': flush_block()
                current_block_type = 'list'
                current_block_lines.append(line)
                continue
            if current_block_type != 'paragraph':
                flush_block()
            current_block_type = 'paragraph'
            current_block_lines.append(line)
            
        flush_block()
        
        total_blocks = len(blocks)
        self.log(f"Đã phân tích Markdown thành {total_blocks} khối nội dung.")
        
        # Phase 1: Gather texts to translate
        texts_to_translate = []
        for b_type, b_lines in blocks:
            if b_type == 'header':
                match = regex.match(r'^(\s*#+\s+)(.*)', b_lines[0])
                if match: texts_to_translate.append(match.group(2))
            elif b_type == 'table':
                for line in b_lines:
                    if not self.is_table_separator_row(line):
                        cells = line.split('|')
                        for cell in cells:
                            if cell.strip(): texts_to_translate.append(cell.strip())
            elif b_type == 'list':
                for line in b_lines:
                    match = regex.match(r'^(\s*[-*+]\s+|\s*\d+\.\s+)(.*)', line)
                    if match: texts_to_translate.append(match.group(2))
            elif b_type == 'paragraph':
                texts_to_translate.append(" ".join(b_lines))

        # Phase 2: Concurrent Translation
        self.log(f"Bắt đầu dịch hàng loạt {len(texts_to_translate)} phân đoạn (Đa luồng)...")
        start_time = time.time()
        translated_texts = self.translate_chunks_concurrently(texts_to_translate)
        elapsed = time.time() - start_time
        self.log(f"Hoàn thành dịch hàng loạt trong {elapsed:.1f} giây.")
        
        trans_iter = iter(translated_texts)
        
        # Phase 3: Reconstruct formatting with results
        self.log("Đang định dạng lại văn bản và ngắt dòng (Context-Aware Line Breaking)...")
        output_lines = []
        for b_type, b_lines in blocks:
            if b_type == 'blank':
                output_lines.extend(b_lines)
            elif b_type == 'header':
                line = b_lines[0]
                match = regex.match(r'^(\s*#+\s+)(.*)', line)
                if match:
                    translated = next(trans_iter)
                    output_lines.append(f"{match.group(1)}{translated}")
                else:
                    output_lines.append(line)
            elif b_type == 'table':
                for line in b_lines:
                    if self.is_table_separator_row(line):
                        output_lines.append(line)
                    else:
                        cells = line.split('|')
                        trans_cells = []
                        for cell in cells:
                            if not cell.strip():
                                trans_cells.append(cell)
                            else:
                                translated = next(trans_iter)
                                num_leading = len(cell) - len(cell.lstrip())
                                num_trailing = len(cell) - len(cell.rstrip())
                                leading = cell[:num_leading]
                                trailing = cell[len(cell)-num_trailing:] if num_trailing > 0 else ""
                                trans_cells.append(f"{leading}{translated}{trailing}")
                        output_lines.append("|".join(trans_cells))
            elif b_type == 'list':
                for line in b_lines:
                    match = regex.match(r'^(\s*[-*+]\s+|\s*\d+\.\s+)(.*)', line)
                    if match:
                        prefix = match.group(1)
                        translated = next(trans_iter)
                        formatted = format_text_block(translated, masker.mask_map)
                        indent = " " * len(prefix)
                        parts = formatted.split('\n')
                        reconstructed = parts[0]
                        for part in parts[1:]:
                            reconstructed += f"\n{indent}{part}"
                        output_lines.append(f"{prefix}{reconstructed}")
                    else:
                        output_lines.append(line)
            elif b_type == 'paragraph':
                translated = next(trans_iter)
                formatted = format_text_block(translated, masker.mask_map)
                output_lines.append(formatted)
                
        translated_document = "\n".join(output_lines)
        
        self.log("Đang khôi phục các định dạng và thuật ngữ đã khóa (Unmasking)...")
        final_document = masker.unmask_text(translated_document)
        
        return final_document
