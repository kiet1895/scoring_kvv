import pandas as pd
import re
import os
from typing import List, Dict

class ExcelProcessor:
    @staticmethod
    def extract_subject(filename: str) -> str:
        """Extracts subject name from filename pattern."""
        basename = os.path.basename(filename)
        # Pattern: danh_gia_dinh_ky_[grade]_[subject]_CK2.xlsx
        # Flexible to match any grade numbers like 3_3, 4_1, etc.
        match = re.search(r"danh_gia_dinh_ky_[\d_]+_(.*)_CK2\.xlsx", basename)
        if match:
            return match.group(1)
        return basename.replace(".xlsx", "")

    @staticmethod
    def process_files(file_paths: List[str], custom_headers_map: Dict[str, List[str]]) -> pd.DataFrame:
        master_df = None

        for path in file_paths:
            subject = ExcelProcessor.extract_subject(path)
            is_nlpc = any(word in path.lower() for word in ["danh_gia_nang_luc", "nang_luc", "nlpc"])
            
            try:
                # Read the entire sheet first to find the data row dynamically
                # For NLPC, the data is usually on Sheet 2 (index 1)
                sheet_to_read = 1 if is_nlpc else 0
                
                # Check how many sheets are in the file first to avoid error
                xl = pd.ExcelFile(path, engine='openpyxl')
                if len(xl.sheet_names) <= sheet_to_read:
                    sheet_to_read = 0 # Fallback to sheet 1 if sheet 2 doesn't exist
                
                full_df = pd.read_excel(
                    path, 
                    sheet_name=sheet_to_read,
                    header=None,
                    engine='openpyxl'
                )
                
                # Find the row where Column A (index 0) contains the number 1 (start of students)
                data_start_row = 0
                for idx, row_val in full_df.iloc[:, 0].items():
                    if str(row_val).strip() == "1":
                        data_start_row = idx
                        break
                
                # If we couldn't find "1", fallback to row 10 (index 9)
                if data_start_row == 0 and str(full_df.iloc[0, 0]).strip() != "1":
                    data_start_row = 9
                
                df = full_df.iloc[data_start_row:].copy()
                
                # Re-index to handle slicing correctly
                # B is index 1, C is index 2
                if is_nlpc:
                    # Logic mới: Tìm cột bắt đầu của khối NLPC
                    # 1. Tìm từ khóa trong các dòng tiêu đề (Header rows)
                    start_data_col = 7 # Mặc định
                    found_by_header = False
                    header_rows = full_df.iloc[max(0, data_start_row-5):data_start_row]
                    for c in range(3, full_df.shape[1]):
                        # Sử dụng .str.contains của pandas để tránh lỗi với kiểu dữ liệu không phải chuỗi
                        header_col = header_rows.iloc[:, c].astype(str).str.lower()
                        if header_col.str.contains("tự chủ|năng lực", na=False).any():
                            start_data_col = c
                            found_by_header = True
                            break
                    
                    # 2. Nếu không tìm thấy bằng tiêu đề, tìm cột đầu tiên có chứa mã T, Đ, H, C
                    if not found_by_header:
                        for c in range(3, df.shape[1]):
                            sample = df.iloc[:20, c].astype(str).str.upper().str.strip()
                            if sample.isin(["T", "Đ", "H", "C"]).any():
                                start_data_col = c
                                break
                    
                    # Lấy 15 cột liên tiếp từ cột bắt đầu cho Năng lực & Phẩm chất
                    attr_indices = list(range(start_data_col, start_data_col + 15))
                    
                    # Tìm 3 cột nhận xét (có thể không liên tiếp nếu có cột trống xen giữa)
                    rem_indices = []
                    search_start = start_data_col + 15
                    while len(rem_indices) < 3 and search_start < df.shape[1]:
                        sample = df.iloc[:20, search_start].astype(str)
                        # Nếu cột này có chứa nhận xét (có ô > 15 ký tự)
                        if any(len(str(s)) > 15 for s in sample if str(s).lower() not in ["nan", "none", ""]):
                            rem_indices.append(search_start)
                        search_start += 1
                    
                    # Nếu vẫn không đủ 3 cột, lấy các cột kế tiếp làm dự phòng
                    current_idx = rem_indices[-1] + 1 if rem_indices else start_data_col + 15
                    while len(rem_indices) < 3:
                        rem_indices.append(current_idx)
                        current_idx += 1
                    
                    data_indices = attr_indices + rem_indices
                    
                    cols_to_keep = [1, 2] + data_indices
                else:
                    # Đối với các môn học, lấy Name(1), DOB(2), và các cột dữ liệu từ index 7
                    # (Hoặc có thể lấy theo config nếu cần)
                    available_cols = [1, 2]
                    # Thông thường các môn học có 4 cột dữ liệu bắt đầu từ cột H (index 7)
                    for target in [7, 8, 9, 10]:
                        if target < df.shape[1]:
                            available_cols.append(target)
                    cols_to_keep = available_cols
                
                df = df.iloc[:, cols_to_keep]
                
            except Exception as e:
                raise Exception(f"Error reading {path}: {str(e)}")

            # Determine column names
            col_names = ["Họ và tên", "Ngày sinh"]
            
            if is_nlpc:
                # Full Vietnamese names as requested
                nlpc_headers = [
                    "NL_Tự chủ", "NL_Giao tiếp", "NL_Giải quyết",
                    "NL_Ngôn ngữ", "NL_Tính toán", "NL_Khoa học", "NL_Công nghệ", "NL_Tin học", "NL_Thẩm mĩ", "NL_Thể chất",
                    "PC_Yêu nước", "PC_Nhân ái", "PC_Chăm chỉ", "PC_Trung thực", "PC_Trách nhiệm",
                    "NX_NLC", "NX_Đặc thù", "NX_Chủ yếu"
                ]
                # Match column count
                col_names = ["Họ và tên", "Ngày sinh"] + nlpc_headers
                df.columns = col_names[:df.shape[1]]
            else:
                # Subject files (4 columns)
                subject_headers = custom_headers_map.get(subject, ["Col1", "Col2", "Col3", "Col4"])
                for i in range(4):
                    header_name = subject_headers[i] if i < len(subject_headers) else f"Col_{i+1}"
                    if not header_name.strip():
                        header_name = f"_{subject}_{i+1}"
                    col_names.append(header_name)
            
            # Assign columns (ensure length matches)
            if len(col_names) > df.shape[1]:
                col_names = col_names[:df.shape[1]]
            elif len(col_names) < df.shape[1]:
                for i in range(len(col_names), df.shape[1]):
                    col_names.append(f"Extra_{i}")
                    
            df.columns = col_names
            
            # Clean Name and DOB for better matching
            df["Họ và tên"] = df["Họ và tên"].astype(str).str.replace(r'\s+', ' ', regex=True).str.strip()
            df["Ngày sinh"] = df["Ngày sinh"].astype(str).str.strip()
            
            # Remove rows where Name is empty or invalid
            mask = (
                df["Họ và tên"].notna() & 
                (df["Họ và tên"].astype(str).str.lower() != "nan") &
                (df["Họ và tên"].astype(str).str.lower() != "none") &
                (df["Họ và tên"].astype(str).str.len() > 2) # Must be a real name
            )
            df = df[mask].copy()
            
            # Debug NLPC data
            if is_nlpc and not df.empty:
                print(f"\n[DEBUG] Đã tìm thấy file NLPC: {os.path.basename(path)}")
                print(f"[DEBUG] Số học sinh đọc được: {len(df)}")
                first_student = df.iloc[0]["Họ và tên"]
                print(f"[DEBUG] Học sinh đầu tiên: {first_student}")
                if "NX_NLC" in df.columns:
                    val = str(df.iloc[0]["NX_NLC"])
                    print(f"[DEBUG] Nhận xét của học sinh đầu tiên: {val[:50]}...")
            
            # De-duplicate each file to prevent row multiplication
            df = df.drop_duplicates(subset=["Họ và tên", "Ngày sinh"], keep='first')
            
            if df.empty:
                continue

            if master_df is None:
                master_df = df
                print(f"[INFO] File gốc chuẩn: {os.path.basename(path)} - Số HS: {len(df)}")
            else:
                # Use left merge to STRICTLY keep the order and list of the first file
                before_count = len(master_df)
                master_df = pd.merge(
                    master_df, 
                    df, 
                    on=["Họ và tên", "Ngày sinh"], 
                    how="left",
                    suffixes=('', f'_{subject}')
                )
                
                # Validation: How many matched?
                # A student is matched if their new columns are not all NaN (optional check)
                # But simpler: check if any students from 'df' are missing in 'master_df'
                unmatched_mask = ~df.set_index(["Họ và tên", "Ngày sinh"]).index.isin(master_df.set_index(["Họ và tên", "Ngày sinh"]).index)
                unmatched_count = unmatched_mask.sum()
                
                if unmatched_count > 0:
                    print(f"[!] CẢNH BÁO: Có {unmatched_count} học sinh trong file {subject} KHÔNG khớp với danh sách gốc.")
                
                print(f"[INFO] Đã gộp dữ liệu môn: {subject} (Khớp thành công)")

        if master_df is not None:
            # Ensure no NaNs in the final result
            master_df = master_df.fillna("")
            
            # Insert STT column at the beginning
            master_df.insert(0, "STT", range(1, len(master_df) + 1))

        return master_df

    @staticmethod
    def save_to_excel(df: pd.DataFrame, output_path: str):
        """Saves the dataframe to an Excel file with auto-fitted columns and row limit check."""
        MAX_EXCEL_ROWS = 1048576
        
        if len(df) >= MAX_EXCEL_ROWS:
            raise Exception(
                f"Dữ liệu quá lớn ({len(df):,} dòng) để lưu vào Excel (.xlsx).\n"
                f"Giới hạn của Excel là {MAX_EXCEL_ROWS:,} dòng.\n"
                "Nguyên nhân thường do file đầu vào có nhiều dòng trống hoặc trùng lặp.\n"
                "Hãy kiểm tra lại các file Excel đầu vào."
            )

        # Rename our internal unique empty names back to empty strings for the final file
        # Columns like _Math_3 will become empty
        new_cols = []
        for col in df.columns:
            if isinstance(col, str) and col.startswith("_") and col.endswith("_3"):
                new_cols.append("") # Truly empty header
            else:
                new_cols.append(col)
        df.columns = new_cols
        
        # Ensure column names are unique to avoid "ambiguous" errors during auto-fit
        cols = list(df.columns)
        counts = {}
        unique_cols = []
        for col in cols:
            if col in counts:
                counts[col] += 1
                unique_cols.append(f"{col}_{counts[col]}")
            else:
                counts[col] = 0
                unique_cols.append(col)
        df.columns = unique_cols

        # Save using xlsxwriter to allow column width adjustment
        try:
            writer = pd.ExcelWriter(output_path, engine='xlsxwriter')
            df.to_excel(writer, index=False, sheet_name='Sheet1')
            
            workbook = writer.book
            worksheet = writer.sheets['Sheet1']

            # Set a default format for better visual
            header_format = workbook.add_format({
                'bold': True,
                'text_wrap': False,
                'valign': 'vcenter',
                'border': 1
            })

            # Auto-fit columns
            for i, col in enumerate(df.columns):
                # Calculate max length of data in this column
                # Use iloc to be safe against duplicate column issues if any remain
                series = df.iloc[:, i].dropna().astype(str)
                if not series.empty:
                    # Use float() and max() carefully to get a scalar
                    column_len = float(series.map(len).max())
                else:
                    column_len = 0.0
                
                # Consider the header length too
                header_len = float(len(str(col)))
                
                # Calculate final width
                max_len = max(column_len, header_len) * 1.2 + 4
                
                # Limit max width (force to float)
                max_len_val = float(max_len)
                if max_len_val > 70.0: max_len_val = 70.0
                if max_len_val < 12.0: max_len_val = 12.0
                
                worksheet.set_column(i, i, max_len_val)

            writer.close()
        except Exception as e:
            # Fallback to standard save if anything goes wrong
            # Check if file is open in another program
            if "Permission denied" in str(e):
                raise Exception(f"Không thể lưu file vì file đang mở ở một chương trình khác (Excel).\nVui lòng đóng file '{os.path.basename(output_path)}' và thử lại.")
            
            # Print for debugging
            print(f"Lỗi dãn cột: {e}")
            df.to_excel(output_path, index=False)
