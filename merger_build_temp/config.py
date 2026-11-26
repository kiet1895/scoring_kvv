import os

# Application Constants
APP_TITLE = "Grade Merger Pro"
WINDOW_SIZE = "900x700"

# Excel Data Constants
START_ROW = 10  
NAME_COL = "B"
DOB_COL = "C"
DATA_COLS_RANGE = "H:K"  # 4 columns (H, I, J, K)

# Default Headers (Can be changed in UI)
DEFAULT_HEADERS = [
    "Mức độ hoàn thành",
    "Điểm KTĐK",
    "Ghi chú",
    "Nhận xét"
]

# File patterns
FILENAME_PATTERN = r"danh_gia_dinh_ky_3_3_(.*)_CK2\.xlsx"
