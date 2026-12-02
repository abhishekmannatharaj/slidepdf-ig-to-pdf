# 📑 SlidePDF — Free, Unlimited Instagram Carousel to PDF Converter

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fabhishekmannatharaj%2Fslidepdf-ig-to-pdf)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

**Turn any Instagram carousel into a crisp, multi-page PDF in seconds — 100% free, unlimited slides, zero watermarks, and no sign-up required.**

Most online carousel-to-PDF tools cap free exports at 5 slides, compress image resolution, or stamp watermarks across your work unless you buy credits. **SlidePDF** solves this with a dual-mode FastAPI engine that preserves original image dimensions (one slide per page) in exact sequence—ready to publish directly as a **LinkedIn Document Carousel** or archive offline.

---

## ✨ Features

- **🔗 One-Click Post Link Conversion:** Paste any public Instagram carousel URL (`/p/...`) to automatically fetch all slides in exact post order and compile them into a single PDF.
- **🖼️ Unlimited Batch Image Merger:** Drag-and-drop or upload unlimited JPG, PNG, or WEBP slides with instant button reordering—ideal when Instagram rate-limits cloud IPs or for local image sets.
- **💎 Lossless Native Quality:** Powered by `img2pdf` to embed raw image streams directly into PDF pages without blurry re-encoding or aspect-ratio cropping.
- **🚫 Zero Paywalls & Watermarks:** No slide limits, no credit packs, and no tracking accounts.
- **⚡ Single-File Full-Stack Architecture:** Zero-build dark-mode UI served directly from FastAPI for instant deployment on Vercel, Render, or Docker.

---

## 🚀 Live Demo

👉 **Try it live:** [https://slidepdf-ig-to-pdf.vercel.app](https://slidepdf-ig-to-pdf.vercel.app) *(Update with your deployed Vercel URL)*

---

## 📂 Project Structure

```text
ig-to-pdf/
├── main.py              # FastAPI backend + embedded dark-mode frontend UI
├── requirements.txt     # Python dependencies for local & cloud builds
├── .gitignore           # Excludes virtual environments and cache files
└── README.md            # Project documentation
```

---

## 🛠️ Tech Stack

- **Backend:** Python 3.12, FastAPI, Uvicorn
- **Extraction & PDF Engine:** Instaloader, `img2pdf`, Requests
- **Frontend:** Vanilla HTML5, CSS3 (Responsive Dark UI), Fetch API
- **Deployment:** Vercel Serverless Functions / Render

---

## 💻 Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/abhishekmannatharaj/slidepdf-ig-to-pdf.git
cd slidepdf-ig-to-pdf
```

### 2. Create a virtual environment & install dependencies

**Using `uv` (recommended):**
```bash
uv venv

# Windows PowerShell:
.venv\Scripts\Activate.ps1

# macOS / Linux:
source .venv/bin/activate

uv pip install -r requirements.txt
```

**Or using standard `pip`:**
```bash
python -m venv .venv

# Windows:
.venv\Scripts\activate

# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Start the server
```bash
python -m uvicorn main:app --reload
```
Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)** in your browser.

---

## ☁️ One-Click Cloud Deployment

### Deploy on Vercel (Free)
1. Fork this repository to your GitHub account.
2. Go to [Vercel](https://vercel.com/new) and import the forked repository.
3. Leave build settings as default and click **Deploy** — Vercel automatically detects `main.py` as a FastAPI entrypoint.

### Deploy on Render (For Large 20+ Slide Batches)
1. Create a new **Web Service** on [Render](https://render.com) linked to your repo.
2. Set the **Build Command** to `pip install -r requirements.txt`.
3. Set the **Start Command** to `uvicorn main:app --host 0.0.0.0 --port $PORT`.

---

## ⚠️ Note on Instagram Rate Limits
Instagram occasionally rate-limits automated requests coming from shared cloud datacenter IP addresses (such as Vercel or AWS). If **From Post Link** is temporarily blocked by Instagram on the hosted version:
- Switch to the **Upload Images (Unlimited)** tab in the app to merge your downloaded slides locally with full reordering, **or**
- Run SlidePDF locally on your own machine where your residential IP has unrestricted access.

---

## 🤝 Contributing

Contributions, feature ideas, and pull requests are welcome! Feel free to open an issue if you want to add custom LinkedIn aspect-ratio padding, ZIP exports, or drag-and-drop touch sorting.

---

## 👨‍💻 Author

**Abhishek Mannatharaj**
- GitHub: [@abhishekmannatharaj](https://github.com/abhishekmannatharaj)
- LinkedIn: [Abhishek Mannatharaj](https://www.linkedin.com/in/abhishekmannatharaj)

⭐ **If SlidePDF saved you from paying for watermarks or slide credits, give this repo a star!**