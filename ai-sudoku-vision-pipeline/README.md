# Sudoku Vision Pipeline

An AI-powered Sudoku solver that reads puzzle images and finds all solutions.

## Features

- **OCR Processing** - Uses OpenAI Vision API to extract digits from Sudoku images
- **Backtracking Solver** - Finds all valid solutions
- **PyQt5 GUI** - Interactive display with color-coded results
- **Multiple Solutions** - Shows all possible solutions for a puzzle

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python sudoku.py
```

1. Click "Load Image" to select a Sudoku puzzle photo
2. OCR extracts the digits automatically
3. Click "Solution(s)" to cycle through all solutions
4. Green numbers = solved, Black numbers = original

## Requirements

- Python 3.8+
- OpenCV
- OpenAI API key
- PyQt5

## How It Works

1. **Image Processing** - Divides Sudoku into 3×3 blocks
2. **OCR** - Recognizes digits using OpenAI Vision API
3. **Solving** - Uses backtracking algorithm to find solutions
4. **Display** - Shows results in interactive GUI

## Status

- ✅ SATISFIABLE - Puzzle has valid solution(s)
- ❌ UNSATISFIABLE - Puzzle has no solution
