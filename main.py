import io
import re
import requests
import instaloader
import img2pdf
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel

app = FastAPI()
L = instaloader.Instaloader()

class PostRequest(BaseModel):
    url: str

def extract_shortcode(url: str):
    match = re.search(r'instagram\.com/(?:p|reel|tv)/([A-Za-z0-9_-]+)', url)
    return match.group(1) if match else None

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IG Carousel to PDF (Free & Unlimited)</title>
    <style>
        body { font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #f8fafc; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .box { background: #1e293b; padding: 2rem; border-radius: 14px; box-shadow: 0 10px 25px rgba(0,0,0,0.4); width: 100%; max-width: 440px; text-align: center; }
        h2 { margin-top: 0; font-size: 1.5rem; }
        p { color: #94a3b8; font-size: 0.9rem; margin-bottom: 1.5rem; }
        input { width: 100%; padding: 12px; border-radius: 8px; border: 1px solid #334155; background: #0f172a; color: white; font-size: 1rem; box-sizing: border-box; margin-bottom: 1rem; }
        button { width: 100%; padding: 12px; border: none; border-radius: 8px; background: #3b82f6; color: white; font-size: 1rem; font-weight: 600; cursor: pointer; transition: 0.2s; }
        button:hover { background: #2563eb; }
        button:disabled { opacity: 0.5; cursor: not-allowed; }
        #msg { margin-top: 1rem; font-size: 0.9rem; }
    </style>
</head>
<body>
    <div class="box">
        <h2>IG Post → PDF</h2>
        <p>No watermarks. Unlimited slides. Exact order.</p>
        <input type="text" id="url" placeholder="https://www.instagram.com/p/DgZq2j9kzq5/" />
        <button id="btn" onclick="convert()">Download PDF</button>
        <div id="msg"></div>
    </div>
    <script>
        async function convert() {
            const url = document.getElementById('url').value.trim();
            const btn = document.getElementById('btn');
            const msg = document.getElementById('msg');
            if (!url) return;

            btn.disabled = true;
            btn.textContent = "Fetching slides...";
            msg.style.color = "#94a3b8";
            msg.textContent = "Downloading images in order and building PDF...";

            try {
                const res = await fetch('/api/convert', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ url })
                });

                if (!res.ok) {
                    const err = await res.json();
                    throw new Error(err.detail || "Failed to fetch post");
                }

                const blob = await res.blob();
                const a = document.createElement('a');
                a.href = URL.createObjectURL(blob);
                a.download = "instagram_carousel.pdf";
                a.click();

                msg.style.color = "#4ade80";
                msg.textContent = "Done! Check your downloads.";
            } catch (e) {
                msg.style.color = "#f87171";
                msg.textContent = e.message;
            } finally {
                btn.disabled = false;
                btn.textContent = "Download PDF";
            }
        }
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_PAGE

@app.post("/api/convert")
async def convert_post(req: PostRequest):
    shortcode = extract_shortcode(req.url)
    if not shortcode:
        raise HTTPException(status_code=400, detail="Invalid Instagram link.")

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

        # Lossless conversion: 1 image per page, exact native resolution (1440x1865)
        pdf_bytes = img2pdf.convert(images)

        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=instagram_{shortcode}.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Instagram blocked or post is private: {str(e)}")