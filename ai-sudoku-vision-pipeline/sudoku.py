import cv2
from PIL import Image
import base64
import openai
import io
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QPushButton, QWidget, QGridLayout, QFileDialog, QVBoxLayout
from PyQt5.QtCore import Qt




# ---------------------------
# 1️⃣ API Key
# ---------------------------
openai.api_key = "OPENAI_API_KEY_HERE"  

# ---------------------------
# 2️⃣ Görüntüyü aç ve griye çevir
# ---------------------------

def ocr_image_to_matrix(image_path):
    sudoku_matrix = []
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Grid boyutlarını al
    height, width = gray.shape
    block_height = height // 3
    block_width = width // 3

  

    for i in range(3):  # 3 satır bloğu
        for j in range(3):  # 3 sütun bloğu
            block = gray[i*block_height:(i+1)*block_height,
                         j*block_width:(j+1)*block_width]

            # PIL formatına çevir
            pil_block = Image.fromarray(block)
            buffered = io.BytesIO()
            pil_block.save(buffered, format="PNG")
            img_bytes = buffered.getvalue()
            img_b64 = base64.b64encode(img_bytes).decode('utf-8')

            # OpenAI API çağrısı
            prompt_text = (
                 """
    You are an OCR engine specialized in reading 3x3 Sudoku grid blocks.

    TASK RULES (IMPORTANT):
    1. Read the numbers inside the provided 3x3 Sudoku block image.
    2. Return ONLY a 3x3 matrix of digits.
    3. Use digits 1–9 for numbers in the image.
    4. Use digit 0 for empty or unreadable cells.
    5. Format MUST be EXACTLY:

    d d d
    d d d
    d d d

    where d = a single digit.

    6. Do NOT include explanations, comments, labels, markdown, or extra text.
    7. Do NOT add punctuation, commas, brackets, quotes, or words.
    8. The output MUST contain exactly 9 digits separated only by spaces and newlines.

    VALID OUTPUT EXAMPLE:
    1 0 3
    0 5 6
    7 8 9

    If unsure about any cell, output 0 there.
    """

            )

            response = openai.chat.completions.create(
                model="gpt-5-mini",
                messages=[
                    {"role": "user", "content": [
                        {"type":"text","text":prompt_text},
                        {"type":"image_url","image_url":{"url":f"data:image/png;base64,{img_b64}"}}
                    ]}
                ]
            )

            # API cevabını matris formatına çevir
            block_text = response.choices[0].message.content.strip()
            block_rows = block_text.split("\n")
            for r_idx, row_text in enumerate(block_rows):
                if len(sudoku_matrix) <= i*3 + r_idx:
                    sudoku_matrix.append([])
                sudoku_matrix[i*3 + r_idx].extend([int(x) if x.isdigit() else 0 for x in row_text.split()])

    return sudoku_matrix


solutions = []
def is_valid(grid, row, col, num):
    for i in range(9):
        if grid[row][i] == num or grid[i][col] == num:
            return False
    start_row, start_col = 3*(row//3), 3*(col//3)
    for i in range(3):
        for j in range(3):
            if grid[start_row+i][start_col+j] == num:
                return False
    return True


def solve_all(grid, solutions, row=0, col=0):
    if row == 9:
        solutions.append([r[:] for r in grid])
        return
    if col == 9:
        solve_all(grid, solutions, row+1, 0)
        return
    if grid[row][col] != 0:
        solve_all(grid, solutions, row, col+1)
        return
    for num in range(1, 10):
        if is_valid(grid, row, col, num):
            grid[row][col] = num
            solve_all(grid, solutions, row, col+1)
            grid[row][col] = 0 
# ---------------------------
# 3️⃣ GUI
# ---------------------------


app = QApplication([])

window = QMainWindow()
window.setWindowTitle("Sudoku Solver")
window.setGeometry(100, 100, 500, 550)

central_widget = QWidget()
window.setCentralWidget(central_widget)

# Ana dikey layout
main_layout = QVBoxLayout()
central_widget.setLayout(main_layout)

# Büyük kare için QFrame veya QWidget
sudoku_frame = QWidget()
sudoku_frame.setStyleSheet("background-color: white; border:3px solid black;")
main_layout.addWidget(sudoku_frame)

# Sudoku hücreleri için grid layout
grid_layout = QGridLayout()
grid_layout.setSpacing(0)  # Hücreler arasındaki boşluğu sıfırla
sudoku_frame.setLayout(grid_layout)

# 9x9 hücreler
cells = [[QLabel("0") for j in range(9)] for i in range(9)]
for i in range(9):
    for j in range(9):
        cells[i][j].setAlignment(Qt.AlignCenter)
        top = 2 if i % 3 == 0 else 1
        left = 2 if j % 3 == 0 else 1
        bottom = 2 if i == 8 else 1
        right = 2 if j == 8 else 1

        cells[i][j].setStyleSheet(f"""
            border-top:{top}px solid black;
            border-left:{left}px solid black;
            border-bottom:{bottom}px solid black;
            border-right:{right}px solid black;
            font-size:18px;
            min-width:40px;
            min-height:40px;
            background-color: white;
            color: black;
        """)
        grid_layout.addWidget(cells[i][j], i, j)

def display_sudoku(sudoku_matrix):
    for i in range(9):
        for j in range(9):
            val = sudoku_matrix[i][j]
            cells[i][j].setText("" if val == 0 else str(val))


status_label = QLabel("SATISFIABLE ?")
status_label.setAlignment(Qt.AlignCenter)
main_layout.addWidget(status_label)



button_load = QPushButton("Load Image")
main_layout.addWidget(button_load)

button_next = QPushButton("Solution(s)")
main_layout.addWidget(button_next)



data = {"ocr_matrix": [], "solutions": [], "current": 0}

# -------------------------------
# Fonksiyonlar
# -------------------------------

def load_image():
    file_name, _ = QFileDialog.getOpenFileName(window, "Sudoku Resmini Seç", "", "Images (*.png *.jpg)")
    if file_name:


        sudoku_matrix = ocr_image_to_matrix(file_name)
        data["ocr_matrix"] = sudoku_matrix       # OCR matrisi kaydediliyor
        display_sudoku(sudoku_matrix)            # Önce OCR matrisi göster
       
        
        # SAT yerine Backtracking ile tüm çözümleri bul
        data["solutions"] = []
        solve_all([r[:] for r in sudoku_matrix], data["solutions"])
 # Burada Backtracking fonksiyonunu kullan
        data["current"] = 0
        if data["solutions"]:
            status_label.setText("SATISFIABLE ✅")
        else:
            status_label.setText("UNSATISFIABLE ❌")

def show_solution():
    if not data["solutions"]:
        return
    
    solution = data["solutions"][data["current"]]
    ocr_matrix = data["ocr_matrix"]  # orijinal boş/dolu bilgisi

    for i in range(9):
        for j in range(9):
            val = solution[i][j]
            if ocr_matrix[i][j] == 0:  # orijinalde boştu, yeşil sayı
                color = "green"
            else:  # orijinalde doluydu, siyah sayı
                color = "black"
            cells[i][j].setText("" if val == 0 else str(val))
            cells[i][j].setStyleSheet(f"""
                color: {color};
                font-size: 18px;
                border: 1px solid black;
                min-width: 40px;
                min-height: 40px;
                background-color: white;
            """)
    
    status_label.setText(f"Solution(s) {data['current']+1} / {len(data['solutions'])}")
    data["current"] = (data["current"] + 1) % len(data["solutions"])

# -------------------------------
# Butonları bağla
# -------------------------------
button_load.clicked.connect(load_image)
button_next.clicked.connect(show_solution)



# -------------------------------
# GUI Göster
# -------------------------------
window.show()
app.exec_()