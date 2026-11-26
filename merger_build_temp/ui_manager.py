import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from config import APP_TITLE, WINDOW_SIZE, DEFAULT_HEADERS
from excel_processor import ExcelProcessor

class UIManager(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        
        # Set theme
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green") # Change to green for a fresh look

        self.selected_files = []
        self.subject_abbr_entries = {} # Maps subject name to the abbreviation entry object

        self.setup_ui()

    def setup_ui(self):
        # Configure grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar for file selection
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=15)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        self.sidebar_label = ctk.CTkLabel(self.sidebar, text="QUẢN LÝ FILE", font=ctk.CTkFont(size=22, weight="bold"))
        self.sidebar_label.pack(pady=30, padx=10)

        self.select_btn = ctk.CTkButton(
            self.sidebar, 
            text="Chọn File Excel", 
            command=self.select_files,
            height=40,
            corner_radius=20, # Rounded
            font=ctk.CTkFont(weight="bold")
        )
        self.select_btn.pack(pady=10, padx=20)

        self.file_list_box = ctk.CTkTextbox(self.sidebar, width=200, height=200, corner_radius=10)
        self.file_list_box.pack(pady=20, padx=20, fill="x")
        self.file_list_box.configure(state="disabled")

        self.clear_btn = ctk.CTkButton(
            self.sidebar, 
            text="Xóa danh sách", 
            command=self.clear_files, 
            fg_color="transparent", 
            border_width=2,
            corner_radius=20, # Rounded
            hover_color="#333333"
        )
        self.clear_btn.pack(pady=10, padx=20)

        # Copyright Label
        self.copyright_label = ctk.CTkLabel(
            self.sidebar, 
            text="© kiet1895-NGT", 
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="#888888"
        )
        self.copyright_label.pack(side="bottom", pady=15)

        # Main Content Area
        self.main_frame = ctk.CTkFrame(self, corner_radius=15)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        self.header_label = ctk.CTkLabel(self.main_frame, text="CẤU HÌNH TÊN VIẾT TẮT", font=ctk.CTkFont(size=20, weight="bold"))
        self.header_label.pack(pady=(20, 10))

        # Scrollable frame for headers
        self.headers_frame = ctk.CTkScrollableFrame(self.main_frame, label_text="Danh sách môn học", corner_radius=10)
        self.headers_frame.pack(fill="both", expand=True, padx=15, pady=10)

        # Action Buttons
        self.action_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.action_frame.pack(fill="x", pady=20, padx=15)

        self.process_btn = ctk.CTkButton(
            self.action_frame, 
            text="Gộp và Xuất Excel", 
            height=55, 
            font=ctk.CTkFont(size=18, weight="bold"), 
            command=self.start_processing,
            corner_radius=25, # Extra rounded
            fg_color="#27ae60", # Strong green for light mode
            hover_color="#2ecc71"
        )
        self.process_btn.pack(side="right", padx=10)

        self.status_label = ctk.CTkLabel(self.action_frame, text="Sẵn sàng", font=ctk.CTkFont(slant="italic"), text_color="#666666")
        self.status_label.pack(side="left", padx=10)

    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Chọn các file điểm học sinh",
            filetypes=[("Excel Files", "*.xlsx")]
        )
        if files:
            self.selected_files = list(files)
            self.update_file_list()
            self.generate_header_inputs()
            self.status_label.configure(text=f"Đã chọn {len(self.selected_files)} file", text_color="#27ae60")

    def clear_files(self):
        self.selected_files = []
        self.update_file_list()
        self.generate_header_inputs()
        self.status_label.configure(text="Đã xóa danh sách", text_color="#7f8c8d")

    def update_file_list(self):
        self.file_list_box.configure(state="normal")
        self.file_list_box.delete("1.0", "end")
        for f in self.selected_files:
            self.file_list_box.insert("end", os.path.basename(f) + "\n")
        self.file_list_box.configure(state="disabled")

    def generate_header_inputs(self):
        # Clear existing inputs
        for widget in self.headers_frame.winfo_children():
            widget.destroy()
        
        self.subject_abbr_entries = {} # Maps subject name to the abbreviation entry object

        for file_path in self.selected_files:
            subject = ExcelProcessor.extract_subject(file_path)
            
            # Subject container
            subject_frame = ctk.CTkFrame(self.headers_frame)
            subject_frame.pack(fill="x", pady=10, padx=5)
            
            lbl_title = ctk.CTkLabel(subject_frame, text=f"Môn học: {subject}", font=ctk.CTkFont(weight="bold"))
            lbl_title.pack(side="left", padx=10, pady=10)
            
            # Abbreviation input
            abbr_frame = ctk.CTkFrame(subject_frame, fg_color="transparent")
            abbr_frame.pack(side="right", padx=10, pady=5)
            
            lbl_abbr = ctk.CTkLabel(abbr_frame, text="Viết tắt: ", font=ctk.CTkFont(size=12))
            lbl_abbr.pack(side="left", padx=5)
            
            # Clean up the subject name to use as default abbreviation
            default_abbr = subject.replace("_", " ").title().replace(" ", "")
            # If it's too long, maybe just keep it as is
            if len(subject) > 15:
                default_abbr = subject[:10]

            entry = ctk.CTkEntry(abbr_frame, placeholder_text="Nhập tên viết tắt...", width=150)
            entry.insert(0, subject) # Keep original subject as default but allow edit
            entry.pack(side="left", padx=5)
            
            self.subject_abbr_entries[subject] = entry

    def start_processing(self):
        if not self.selected_files:
            messagebox.showwarning("Chưa chọn file", "Vui lòng chọn ít nhất một file Excel.")
            return

        # Construct headers from abbreviations
        headers_config = {}
        for subject, entry in self.subject_abbr_entries.items():
            abbr = entry.get().strip()
            if not abbr:
                messagebox.showwarning("Thiếu tên viết tắt", f"Vui lòng nhập tên viết tắt cho môn: {subject}")
                return
            
            # Pattern: M_abbr, Đ_abbr, (empty), NX_abbr
            headers_config[subject] = [
                f"M_{abbr}",
                f"Đ_{abbr}",
                "",
                f"NX_{abbr}"
            ]

        # Select output location
        output_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx")],
            initialfile="Ket_Qua_Gop_Diem.xlsx"
        )

        if not output_path:
            return

        try:
            self.status_label.configure(text="Đang xử lý...", text_color="#e67e22")
            self.update()
            
            # Run processing
            df = ExcelProcessor.process_files(self.selected_files, headers_config)
            ExcelProcessor.save_to_excel(df, output_path)
            
            self.status_label.configure(text="Xuất file thành công!", text_color="#27ae60")
            messagebox.showinfo("Thành công", f"Dữ liệu đã được lưu tại:\n{output_path}")
            
        except Exception as e:
            self.status_label.configure(text="Lỗi xảy ra", text_color="#c0392b")
            messagebox.showerror("Lỗi", f"Không thể xử lý file:\n{str(e)}")

if __name__ == "__main__":
    app = UIManager()
    app.mainloop()
