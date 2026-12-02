import io
import re
from typing import List
import requests
import instaloader
import img2pdf
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="SlidePDF — Instagram Carousel to PDF")

L = instaloader.Instaloader(
    download_pictures=False,
    download_videos=False,
    download_video_thumbnails=False,
    download_geotags=False,
    download_comments=False,
    save_metadata=False,
)

class PostRequest(BaseModel):
    url: str

def extract_shortcode(url: str):
    match = re.search(r"instagram\.com/(?:p|reel|tv)/([A-Za-z0-9_-]+)", url)
    return match.group(1) if match else None

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SlidePDF — Free Unlimited Instagram Carousel to PDF</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #090d16;
            --surface: #111827;
            --surface-hover: #1f2937;
            --border: #1e293b;
            --text: #f8fafc;
            --muted: #94a3b8;
            --accent: #6366f1;
            --accent-hover: #4f46e5;
            --success: #10b981;
            --danger: #ef4444;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'Inter', -apple-system, sans-serif;
            background: radial-gradient(circle at top, #1e1b4b 0%, var(--bg) 45%);
            color: var(--text);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        nav {
            max-width: 960px;
            width: 100%;
            margin: 0 auto;
            padding: 1.25rem 1.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .logo {
            font-weight: 700;
            font-size: 1.2rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            letter-spacing: -0.02em;
        }
        .logo span {
            background: linear-gradient(135deg, #818cf8, #c084fc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .badge {
            font-size: 0.75rem;
            background: rgba(99, 102, 241, 0.15);
            color: #a5b4fc;
            border: 1px solid rgba(99, 102, 241, 0.3);
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            font-weight: 500;
        }
        main {
            flex: 1;
            max-width: 680px;
            width: 100%;
            margin: 2rem auto;
            padding: 0 1.5rem;
            text-align: center;
        }
        h1 {
            font-size: 2.35rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            line-height: 1.2;
            margin-bottom: 0.75rem;
        }
        .subtitle {
            color: var(--muted);
            font-size: 1rem;
            line-height: 1.6;
            margin-bottom: 2rem;
        }
        .card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 1.75rem;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.45);
            text-align: left;
        }
        .tabs {
            display: flex;
            gap: 0.5rem;
            background: var(--bg);
            padding: 0.35rem;
            border-radius: 10px;
            margin-bottom: 1.5rem;
        }
        .tab {
            flex: 1;
            padding: 0.6rem;
            border: none;
            background: transparent;
            color: var(--muted);
            font-weight: 600;
            font-size: 0.875rem;
            border-radius: 7px;
            cursor: pointer;
            transition: 0.2s;
        }
        .tab.active {
            background: var(--surface-hover);
            color: var(--text);
            box-shadow: 0 2px 6px rgba(0,0,0,0.2);
        }
        .input-group {
            display: flex;
            flex-direction: column;
            gap: 0.85rem;
        }
        input[type="text"] {
            width: 100%;
            padding: 0.9rem 1rem;
            background: var(--bg);
            border: 1px solid var(--border);
            border-radius: 10px;
            color: var(--text);
            font-size: 0.95rem;
            outline: none;
            transition: border-color 0.2s;
        }
        input[type="text"]:focus { border-color: var(--accent); }
        .dropzone {
            border: 2px dashed #334155;
            border-radius: 12px;
            padding: 2rem 1rem;
            text-align: center;
            cursor: pointer;
            transition: 0.2s;
            background: rgba(15, 23, 42, 0.5);
        }
        .dropzone:hover, .dropzone.dragover {
            border-color: var(--accent);
            background: rgba(99, 102, 241, 0.08);
        }
        .dropzone p { color: var(--muted); font-size: 0.9rem; margin-top: 0.4rem; }
        .file-list {
            margin-top: 1rem;
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
            max-height: 220px;
            overflow-y: auto;
        }
        .file-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: var(--bg);
            padding: 0.55rem 0.85rem;
            border-radius: 8px;
            font-size: 0.85rem;
            border: 1px solid var(--border);
        }
        .file-actions button {
            background: var(--surface-hover);
            border: none;
            color: var(--text);
            padding: 0.25rem 0.5rem;
            border-radius: 5px;
            cursor: pointer;
            margin-left: 0.25rem;
            font-size: 0.75rem;
        }
        .btn-primary {
            width: 100%;
            padding: 0.95rem;
            background: var(--accent);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
            transition: 0.2s;
            margin-top: 0.5rem;
        }
        .btn-primary:hover { background: var(--accent-hover); }
        .btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
        .status {
            margin-top: 1rem;
            font-size: 0.875rem;
            text-align: center;
            line-height: 1.5;
        }
        .features {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1rem;
            margin-top: 2rem;
            text-align: left;
        }
        .feat {
            background: rgba(17, 24, 39, 0.6);
            border: 1px solid var(--border);
            padding: 1rem;
            border-radius: 12px;
        }
        .feat h3 { font-size: 0.875rem; margin-bottom: 0.3rem; }
        .feat p { font-size: 0.8rem; color: var(--muted); line-height: 1.4; }
        footer {
            text-align: center;
            padding: 2rem 1rem;
            color: var(--muted);
            font-size: 0.85rem;
            border-top: 1px solid rgba(30, 41, 59, 0.5);
            margin-top: 3rem;
        }
        footer a {
            color: #a5b4fc;
            text-decoration: none;
            font-weight: 500;
        }
        footer a:hover { text-decoration: underline; }
        .hidden { display: none; }
        @media (max-width: 600px) {
            h1 { font-size: 1.85rem; }
            .features { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <nav>
        <div class="logo">📑 <span>SlidePDF</span></div>
        <div class="badge">100% Free · No Watermarks</div>
    </nav>

    <main>
        <h1>Turn Instagram Carousels into Clean PDFs</h1>
        <p class="subtitle">Paste a public post link or drop your slides to merge unlimited images into a crisp, full-resolution PDF in exact slide order.</p>

        <div class="card">
            <div class="tabs">
                <button class="tab active" id="tab-link" onclick="switchTab('link')">🔗 From Post Link</button>
                <button class="tab" id="tab-upload" onclick="switchTab('upload')">🖼️ Upload Images (Unlimited)</button>
            </div>

            <!-- Mode 1: Instagram Link -->
            <div id="panel-link" class="input-group">
                <input type="text" id="postUrl" placeholder="https://www.instagram.com/p/DgZq2j9kzq5/" />
                <button class="btn-primary" id="linkBtn" onclick="convertFromLink()">Fetch & Download PDF</button>
            </div>

            <!-- Mode 2: Manual Batch Upload -->
            <div id="panel-upload" class="input-group hidden">
                <div class="dropzone" id="dropzone" onclick="document.getElementById('fileInput').click()">
                    <strong>Click to select images or drag & drop here</strong>
                    <p>Supports JPG, PNG, WEBP · Unlimited slides · Reorder freely</p>
                    <input type="file" id="fileInput" multiple accept="image/jpeg,image/png,image/webp" class="hidden" onchange="handleFiles(this.files)" />
                </div>
                <div class="file-list" id="fileList"></div>
                <button class="btn-primary" id="uploadBtn" onclick="convertFromFiles()" disabled>Merge Selected Images into PDF</button>
            </div>

            <div class="status" id="status"></div>
        </div>

        <div class="features">
            <div class="feat">
                <h3>Zero Limits</h3>
                <p>Convert 2 or 20+ slides without paywalls, credits, or account sign-ups.</p>
            </div>
            <div class="feat">
                <h3>Lossless Quality</h3>
                <p>Embeds original image resolution directly without blurry re-compression.</p>
            </div>
            <div class="feat">
                <h3>LinkedIn Ready</h3>
                <p>One slide per page in exact sequence—ready to upload as a LinkedIn document.</p>
            </div>
        </div>
    </main>

    <footer>
        Designed & Developed by <strong>Abhishek Mannatharaj</strong> · 
        <a href="https://github.com/abhishekmannatharaj" target="_blank">GitHub</a> · 
        <a href="https://www.linkedin.com/in/abhishekmannatharaj" target="_blank">LinkedIn</a>
    </footer>

    <script>
        let selectedFiles = [];

        function switchTab(mode) {
            document.getElementById('tab-link').classList.toggle('active', mode === 'link');
            document.getElementById('tab-upload').classList.toggle('active', mode === 'upload');
            document.getElementById('panel-link').classList.toggle('hidden', mode !== 'link');
            document.getElementById('panel-upload').classList.toggle('hidden', mode !== 'upload');
            setStatus('', '');
        }

        function setStatus(msg, color) {
            const el = document.getElementById('status');
            el.textContent = msg;
            el.style.color = color || 'var(--muted)';
        }

        function triggerDownload(blob, filename) {
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            a.remove();
            URL.revokeObjectURL(url);
        }

        async function convertFromLink() {
            const url = document.getElementById('postUrl').value.trim();
            const btn = document.getElementById('linkBtn');
            if (!url) {
                setStatus('Please paste an Instagram post URL.', 'var(--danger)');
                return;
            }

            btn.disabled = true;
            btn.textContent = 'Fetching & Merging Slides...';
            setStatus('Downloading high-res images in exact post order...', 'var(--muted)');

            try {
                const res = await fetch('/api/convert-link', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ url })
                });

                if (!res.ok) {
                    const err = await res.json();
                    throw new Error(err.detail || 'Could not fetch post.');
                }

                const blob = await res.blob();
                triggerDownload(blob, 'instagram_carousel.pdf');
                setStatus('PDF downloaded successfully!', 'var(--success)');
            } catch (err) {
                setStatus(err.message + ' — Tip: Switch to "Upload Images" tab if Instagram rate-limits cloud servers.', 'var(--danger)');
            } finally {
                btn.disabled = false;
                btn.textContent = 'Fetch & Download PDF';
            }
        }

        // Drag & Drop Handlers
        const dz = document.getElementById('dropzone');
        dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('dragover'); });
        dz.addEventListener('dragleave', () => dz.classList.remove('dragover'));
        dz.addEventListener('drop', e => {
            e.preventDefault();
            dz.classList.remove('dragover');
            handleFiles(e.dataTransfer.files);
        });

        function handleFiles(files) {
            const sorted = Array.from(files).sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
            selectedFiles = [...selectedFiles, ...sorted];
            renderFileList();
        }

        function moveFile(index, dir) {
            const target = index + dir;
            if (target < 0 || target >= selectedFiles.length) return;
            [selectedFiles[index], selectedFiles[target]] = [selectedFiles[target], selectedFiles[index]];
            renderFileList();
        }

        function removeFile(index) {
            selectedFiles.splice(index, 1);
            renderFileList();
        }

        function renderFileList() {
            const list = document.getElementById('fileList');
            const btn = document.getElementById('uploadBtn');
            list.innerHTML = '';
            selectedFiles.forEach((file, idx) => {
                const div = document.createElement('div');
                div.className = 'file-item';
                div.innerHTML = `
                    <span><strong>#${idx + 1}</strong> ${file.name}</span>
                    <div class="file-actions">
                        <button onclick="moveFile(${idx}, -1)" title="Move Up">↑</button>
                        <button onclick="moveFile(${idx}, 1)" title="Move Down">↓</button>
                        <button onclick="removeFile(${idx})" title="Remove">✕</button>
                    </div>
                `;
                list.appendChild(div);
            });
            btn.disabled = selectedFiles.length === 0;
            btn.textContent = selectedFiles.length ? `Merge ${selectedFiles.length} Images into PDF` : 'Merge Selected Images into PDF';
        }

        async function convertFromFiles() {
            if (!selectedFiles.length) return;
            const btn = document.getElementById('uploadBtn');
            btn.disabled = true;
            btn.textContent = 'Building PDF...';
            setStatus('Merging images into lossless PDF...', 'var(--muted)');

            const formData = new FormData();
            selectedFiles.forEach(f => formData.append('files', f));

            try {
                const res = await fetch('/api/convert-files', { method: 'POST', body: formData });
                if (!res.ok) {
                    const err = await res.json();
                    throw new Error(err.detail || 'Failed to merge files.');
                }
                const blob = await res.blob();
                triggerDownload(blob, 'carousel_slides.pdf');
                setStatus('PDF generated and downloaded!', 'var(--success)');
            } catch (err) {
                setStatus(err.message, 'var(--danger)');
            } finally {
                btn.disabled = false;
                btn.textContent = `Merge ${selectedFiles.length} Images into PDF`;
            }
        }
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_PAGE

@app.post("/api/convert-link")
async def convert_link(req: PostRequest):
    shortcode = extract_shortcode(req.url)
    if not shortcode:
        raise HTTPException(status_code=400, detail="Invalid Instagram post URL.")

    try:
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        images = []

        if post.typename == "GraphSidecar":
            for node in post.get_sidecar_nodes():
                if not node.is_video:
                    r = requests.get(node.display_url, timeout=15)
                    r.raise_for_status()
                    images.append(r.content)
        elif not post.is_video:
            r = requests.get(post.url, timeout=15)
            r.raise_for_status()
            images.append(r.content)

        if not images:
            raise HTTPException(status_code=400, detail="No images found in this post.")

        pdf_bytes = img2pdf.convert(images)
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=instagram_{shortcode}.pdf"}
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Instagram blocked request or post is private ({str(e)})")

@app.post("/api/convert-files")
async def convert_files(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")
    try:
        image_bytes = [await f.read() for f in files]
        pdf_bytes = img2pdf.convert(image_bytes)
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=carousel_slides.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not convert images: {str(e)}")