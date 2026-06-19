import os
import threading
import time
import customtkinter as ctk
from tkinter import filedialog, messagebox
from translator_core import MarkdownTranslatorCore

# Configure CustomTkinter settings
ctk.set_appearance_mode("System")  # Options: "System", "Dark", "Light"
ctk.set_default_color_theme("blue")  # Options: "blue", "green", "dark-blue"

class MarkdownTranslatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Window Configuration
        self.title("Markdown Translator Pro (Vietnamese)")
        self.geometry("900x650")
        self.minsize(850, 600)
        
        # Internal State
        self.selected_files = []
        self.output_directory = ""
        self.is_translating = False
        
        # Grid layout configuration
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=4) # Left Panel (Settings & DNT)
        self.grid_columnconfigure(1, weight=5) # Right Panel (Logs & Progress)
        
        # Create UI Panels
        self.create_left_panel()
        self.create_right_panel()
        
        # Log initial greeting
        self.log_message("Phần mềm Dịch Markdown Sẵn sàng.")
        self.log_message("Vui lòng chọn tệp Markdown để bắt đầu.")

    def create_left_panel(self):
        # Left Panel Container
        left_frame = ctk.CTkFrame(self, corner_radius=15)
        left_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        left_frame.grid_columnconfigure(0, weight=1)
        left_frame.grid_rowconfigure(3, weight=1) # DNT textbox expands
        
        # Title Header
        title_label = ctk.CTkLabel(left_frame, text="MD Translator", font=ctk.CTkFont(size=22, weight="bold"))
        title_label.grid(row=0, column=0, padx=20, pady=(15, 10), sticky="w")
        
        # --- Section 1: File Selection ---
        file_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        file_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        file_frame.grid_columnconfigure(0, weight=1)
        
        self.file_label = ctk.CTkLabel(file_frame, text="Chưa chọn tệp nào", anchor="w", font=ctk.CTkFont(size=13))
        self.file_label.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        btn_select_files = ctk.CTkButton(file_frame, text="Chọn Tệp Markdown...", command=self.select_files, height=35)
        btn_select_files.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        
        # --- Section 2: Output Settings ---
        settings_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        settings_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        settings_frame.grid_columnconfigure(1, weight=1)
        
        # Suffix
        suffix_label = ctk.CTkLabel(settings_frame, text="Hậu tố tên tệp:", font=ctk.CTkFont(size=12))
        suffix_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.suffix_entry = ctk.CTkEntry(settings_frame, width=120)
        self.suffix_entry.insert(0, "_vi")
        self.suffix_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        # Output Directory Option
        self.save_in_source_var = ctk.StringVar(value="yes")
        self.chk_save_in_source = ctk.CTkCheckBox(
            settings_frame, 
            text="Lưu cùng thư mục nguồn", 
            variable=self.save_in_source_var, 
            onvalue="yes", 
            offvalue="no",
            command=self.toggle_output_directory_widgets
        )
        self.chk_save_in_source.grid(row=1, column=0, columnspan=2, padx=5, pady=10, sticky="w")
        
        # Output folder row
        self.output_dir_label = ctk.CTkLabel(settings_frame, text="Thư mục lưu: Chưa chọn", anchor="w", font=ctk.CTkFont(size=11), text_color="gray")
        self.output_dir_label.grid(row=2, column=0, columnspan=2, padx=5, pady=2, sticky="ew")
        self.btn_select_output = ctk.CTkButton(settings_frame, text="Chọn Thư Mục Lưu...", command=self.select_output_directory, state="disabled", height=30)
        self.btn_select_output.grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        
        # --- Section 3: Forbidden Words (DNT) ---
        dnt_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        dnt_frame.grid(row=3, column=0, padx=20, pady=(10, 15), sticky="nsew")
        dnt_frame.grid_columnconfigure(0, weight=1)
        dnt_frame.grid_rowconfigure(1, weight=1)
        
        dnt_label = ctk.CTkLabel(dnt_frame, text="Từ điển cấm dịch (DNT) - Mỗi từ 1 dòng:", font=ctk.CTkFont(size=12, weight="bold"))
        dnt_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        self.dnt_textbox = ctk.CTkTextbox(dnt_frame, activate_scrollbars=True)
        # Prepopulate with common terms
        default_dnt = "API\nJSON\nMarkdown\nHTML\nLaTeX\nGoogle\nOpenAI\nGemini\nGithub\nC#\n.NET\nC++\nPython"
        self.dnt_textbox.insert("0.0", default_dnt)
        self.dnt_textbox.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")

    def create_right_panel(self):
        # Right Panel Container
        right_frame = ctk.CTkFrame(self, corner_radius=15)
        right_frame.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        right_frame.grid_columnconfigure(0, weight=1)
        right_frame.grid_rowconfigure(2, weight=1) # Log box expands
        
        # Theme / Appearance Toggle in header
        header_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(15, 10), sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)
        
        theme_label = ctk.CTkLabel(header_frame, text="Tiến trình & Logs", font=ctk.CTkFont(size=18, weight="bold"))
        theme_label.grid(row=0, column=0, sticky="w")
        
        self.theme_switch = ctk.CTkSwitch(header_frame, text="Giao diện Tối", command=self.toggle_theme)
        # Match current mode
        if ctk.get_appearance_mode() == "Dark":
            self.theme_switch.select()
        self.theme_switch.grid(row=0, column=1, sticky="e")
        
        # --- Section 1: Progress Control ---
        progress_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        progress_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        progress_frame.grid_columnconfigure(0, weight=1)
        
        self.progress_label = ctk.CTkLabel(progress_frame, text="Đang chờ dịch...", font=ctk.CTkFont(size=13, weight="bold"))
        self.progress_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        self.progress_bar = ctk.CTkProgressBar(progress_frame)
        self.progress_bar.set(0)
        self.progress_bar.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        
        # --- Section 2: Log Box ---
        log_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        log_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        log_frame.grid_columnconfigure(0, weight=1)
        log_frame.grid_rowconfigure(0, weight=1)
        
        self.log_textbox = ctk.CTkTextbox(log_frame, state="disabled", font=ctk.CTkFont(family="Courier New", size=11))
        self.log_textbox.grid(row=0, column=0, sticky="nsew")
        
        # --- Section 3: Action Trigger ---
        self.btn_translate = ctk.CTkButton(
            right_frame, 
            text="BẮT ĐẦU DỊCH", 
            command=self.start_translation, 
            fg_color="#1f538d", 
            hover_color="#14375e", 
            font=ctk.CTkFont(size=15, weight="bold"),
            height=45
        )
        self.btn_translate.grid(row=3, column=0, padx=20, pady=(10, 20), sticky="ew")

    # --- Interaction Handlers ---
    
    def toggle_theme(self):
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")

    def toggle_output_directory_widgets(self):
        if self.save_in_source_var.get() == "yes":
            self.btn_select_output.configure(state="disabled")
            self.output_dir_label.configure(text="Thư mục lưu: Chưa chọn", text_color="gray")
        else:
            self.btn_select_output.configure(state="normal")
            if self.output_directory:
                self.output_dir_label.configure(text=f"Thư mục lưu: {os.path.basename(self.output_directory)}", text_color=("black", "white"))
            else:
                self.output_dir_label.configure(text="Thư mục lưu: Hãy chọn thư mục", text_color="#d35400")

    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Chọn các tệp Markdown",
            filetypes=[("Markdown Files", "*.md"), ("All Files", "*.*")]
        )
        if files:
            self.selected_files = list(files)
            file_count = len(self.selected_files)
            self.file_label.configure(text=f"Đã chọn {file_count} tệp .md")
            self.log_message(f"Đã chọn các tệp:")
            for f in self.selected_files:
                self.log_message(f" - {os.path.basename(f)}")
        else:
            self.selected_files = []
            self.file_label.configure(text="Chưa chọn tệp nào")

    def select_output_directory(self):
        directory = filedialog.askdirectory(title="Chọn Thư Mục Lưu Tệp Dịch")
        if directory:
            self.output_directory = directory
            self.output_dir_label.configure(text=f"Thư mục lưu: {os.path.basename(directory)}", text_color=("black", "white"))
            self.log_message(f"Thư mục đầu ra được chọn: {directory}")

    def log_message(self, message: str):
        # Thread-safe log writing
        self.after(0, self._add_log_line, message)

    def _add_log_line(self, message: str):
        self.log_textbox.configure(state="normal")
        # Prepend human readable timestamp
        timestamp = time.strftime("%H:%M:%S")
        self.log_textbox.insert("end", f"[{timestamp}] {message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def start_translation(self):
        if self.is_translating:
            return
            
        if not self.selected_files:
            messagebox.showerror("Lỗi", "Vui lòng chọn ít nhất một tệp Markdown (.md) để dịch!")
            return
            
        if self.save_in_source_var.get() == "no" and not self.output_directory:
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục đầu ra để lưu bản dịch!")
            return
            
        suffix = self.suffix_entry.get().strip()
        if not suffix:
            messagebox.showerror("Lỗi", "Hậu tố tên tệp không được để trống!")
            return

        # Start background translation thread
        self.is_translating = True
        self.btn_translate.configure(state="disabled", text="ĐANG DỊCH...")
        self.progress_bar.set(0)
        
        # Read DNT terms
        dnt_content = self.dnt_textbox.get("0.0", "end")
        forbidden_words = [line.strip() for line in dnt_content.split('\n') if line.strip()]
        
        thread = threading.Thread(
            target=self.run_translation_worker, 
            args=(self.selected_files, forbidden_words, suffix, self.save_in_source_var.get() == "yes", self.output_directory),
            daemon=True
        )
        thread.start()

    def run_translation_worker(self, files, forbidden_words, suffix, save_in_source, out_dir):
        total_files = len(files)
        translator_core = MarkdownTranslatorCore(forbidden_words=forbidden_words, log_callback=self.log_message)
        
        success_count = 0
        
        for idx, file_path in enumerate(files):
            file_name = os.path.basename(file_path)
            self.log_message(f"==================================================")
            self.log_message(f"BẮT ĐẦU DỊCH TỆP ({idx+1}/{total_files}): {file_name}")
            
            # Update status label
            self.after(0, self.update_status, f"Đang dịch tệp {idx+1}/{total_files}: {file_name}")
            
            try:
                # Read content
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                # Execute Core pipeline
                translated_content = translator_core.translate_markdown(content)
                
                # Determine destination file path
                base, ext = os.path.splitext(file_name)
                output_filename = f"{base}{suffix}{ext}"
                
                if save_in_source:
                    dest_dir = os.path.dirname(file_path)
                else:
                    dest_dir = out_dir
                    
                dest_path = os.path.join(dest_dir, output_filename)
                
                # Write file
                with open(dest_path, "w", encoding="utf-8") as f:
                    f.write(translated_content)
                
                self.log_message(f"ĐÃ LƯU TỆP THÀNH CÔNG: {dest_path}")
                success_count += 1
                
            except Exception as e:
                self.log_message(f"LỖI KHÔNG THỂ DỊCH TỆP {file_name}: {e}")
                
            # Update progress bar
            progress = (idx + 1) / total_files
            self.after(0, self.progress_bar.set, progress)
            
        # Finalization
        self.log_message(f"==================================================")
        self.log_message(f"HOÀN THÀNH: Đã dịch thành công {success_count}/{total_files} tệp.")
        self.after(0, self.translation_finished, success_count, total_files)

    def update_status(self, text):
        self.progress_label.configure(text=text)

    def translation_finished(self, success, total):
        self.is_translating = False
        self.btn_translate.configure(state="normal", text="BẮT ĐẦU DỊCH")
        self.progress_label.configure(text="Đã hoàn thành dịch tất cả các tệp.")
        messagebox.showinfo("Thành công", f"Đã hoàn thành dịch tuần tự {success}/{total} tệp thành công!")

if __name__ == "__main__":
    app = MarkdownTranslatorApp()
    app.mainloop()
