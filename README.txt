### Smart Office Utilisation – Quick Start Guide

This project processes fisheye images to detect people and groups, and exports the results to a CSV file for dashboard visualisation.

---

### 📁 Folder Contents

```
/raw_images/           → Input folder for image files (.jpg, .jpeg, .png)  
/output/               → Output folder for generated CSV (auto-created)  
process_images.py      → Python script for local processing  
process_images.ipynb   → Google Colab-compatible notebook  
run_pipeline.bat       → Windows batch script  
run_pipeline.sh        → macOS/Linux shell script  
requirements.txt       → Python package list  
README.txt             → This file  
```

---

### ⚙️ Quick Start (Local Execution)

**Windows:**

1. Add images to `raw_images/`
2. Double-click `run_pipeline.bat`

**macOS:**

1. Add images to `raw_images/`
2. In Terminal:

   ```bash
   chmod +x run_pipeline.sh
   ./run_pipeline.sh
   ```

**Colab:**

1. Open `process_images.ipynb` in [Google Colab](https://colab.research.google.com)
2. Upload images, run all cells, download output CSV

---

### 📦 Download Project Files

You can access the complete project via Google Drive:
🔗 \[Insert your link here]

---

### 📘 Full Documentation

For a complete user manual, system requirements, and CSV format, refer to the `User Manual` included in the Drive link or main project folder.