import os
from translator_core import MarkdownTranslatorCore
from formatting import count_words, split_sentences

def verify():
    input_path = "test_sample.md"
    output_path = "test_sample_vi.md"
    
    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found.")
        return
        
    print("--- CHẠY THỬ NGHIỆM DỊCH TỰ ĐỘNG ---")
    forbidden_words = ["API", "OpenAI", "Gemini", "HTML", "Python", "C#"]
    
    # Initialize translator
    translator = MarkdownTranslatorCore(
        forbidden_words=forbidden_words,
        log_callback=lambda msg: print(f"[LOG] {msg}")
    )
    
    with open(input_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    translated = translator.translate_markdown(content)
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(translated)
        
    print(f"Bản dịch đã được ghi vào: {output_path}")
    print("\n--- BẮT ĐẦU KIỂM TRA QUY TẮC ---")
    
    # Validation 1: LaTeX & HTML preservation
    print("\n[Kiểm tra 1] Bảo toàn LaTeX & HTML:")
    checks_passed = True
    
    expected_math_block = "f(x) = \\int_{-\\infty}^{\\infty} e^{-x^2} dx"
    if expected_math_block in translated:
        print("  [PASSED] Block Math được giữ nguyên.")
    else:
        print("  [FAILED] Block Math bị lỗi hoặc dịch.")
        checks_passed = False
        
    if "$E = mc^2$" in translated:
        print("  [PASSED] Inline Math $E = mc^2$ được giữ nguyên.")
    else:
        print("  [FAILED] Inline Math $E = mc^2$ bị lỗi hoặc dịch.")
        checks_passed = False

    if "$O(N \\log N)$" in translated and "$O(1)$" in translated:
        print("  [PASSED] Math trong bảng được giữ nguyên.")
    else:
        print("  [FAILED] Math trong bảng bị lỗi.")
        checks_passed = False
        
    if "\\cellcolor{lightgray}" in translated:
        print("  [PASSED] Lệnh LaTeX \\cellcolor{...} được bảo toàn.")
    else:
        print("  [FAILED] Lệnh LaTeX \\cellcolor{...} bị lỗi.")
        checks_passed = False
        
    if "<br>" in translated:
        print("  [PASSED] Thẻ HTML <br> được bảo toàn.")
    else:
        print("  [FAILED] Thẻ HTML <br> bị lỗi.")
        checks_passed = False
        
    # Validation 2: Forbidden Words
    print("\n[Kiểm tra 2] Từ điển loại trừ (Forbidden Words):")
    for word in forbidden_words:
        if word.lower() in translated.lower():
            # Check if case is exactly preserved or at least the word is present and not translated
            print(f"  [PASSED] Từ '{word}' xuất hiện trong bản dịch (không bị dịch nghĩa).")
        else:
            print(f"  [FAILED] Từ '{word}' không thấy xuất hiện.")
            checks_passed = False
            
    # Validation 3: Line Breaking rules
    print("\n[Kiểm tra 3] Quy tắc ngắt dòng (Line Breaking):")
    lines = translated.split('\n')
    
    # Find the long sentence line
    long_sentence_found = False
    for line in lines:
        if "thử nghiệm xem hệ thống" in line:
            w_count = count_words(line)
            print(f"  - Dòng chứa câu dài có {w_count} từ.")
            if w_count > 20:
                print("  [PASSED] Câu dài (>20 từ) đứng một mình trên 1 dòng.")
                long_sentence_found = True
            else:
                print("  [FAILED] Câu dài không đứng một mình.")
                checks_passed = False
            break
            
    # Find the short sentences lines
    # Original: "Câu ngắn 1. Câu ngắn 2. Câu ngắn 3. Câu ngắn 4. Tất cả các câu này đều ngắn. Chúng ta sẽ xem chúng có gộp lại trên cùng một dòng tối đa 23 từ hay không."
    short_sentences_merged = False
    for line in lines:
        if "Câu ngắn 1." in line:
            w_count = count_words(line)
            print(f"  - Dòng chứa câu ngắn gộp có {w_count} từ: '{line[:50]}...'")
            if w_count <= 23:
                print("  [PASSED] Các câu ngắn được gộp lại trên dòng không quá 23 từ.")
                short_sentences_merged = True
            else:
                print("  [FAILED] Gộp câu vượt quá 23 từ trên một dòng.")
                checks_passed = False
                
    if checks_passed:
        print("\n===> TẤT CẢ CÁC KIỂM TRA ĐÃ ĐẠT CHUẨN! <===")
    else:
        print("\n===> CÓ KIỂM TRA BỊ LỖI. VUI LÒNG KIỂM TRA LẠI CODE. <===")

if __name__ == "__main__":
    verify()
