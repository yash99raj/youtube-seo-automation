from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess, sys, os, shutil, threading

# Replace these with your actual API keys
os.environ["YOUTUBE_API_KEY"] = "your_youtube_api_key_here"
os.environ["GROQ_API_KEY"]    = "your_groq_api_key_here"

PROJECT_DIR = "C:\\Users\\YOUR_USERNAME\\seo-automation"
REPORT_SRC  = "C:\\Users\\YOUR_USERNAME\\seo-automation\\output\\seo_report.md"
REPORT_DST  = "C:\\N8N\\seo_report.md"

def run_and_copy():
    process = subprocess.run(
        [sys.executable, "run_pipeline.py"],
        cwd=PROJECT_DIR
    )
    if process.returncode == 0:
        shutil.copy(REPORT_SRC, REPORT_DST)
        print(f"Report copied to {REPORT_DST}")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/run':
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Pipeline started!")
            thread = threading.Thread(target=run_and_copy)
            thread.daemon = True
            thread.start()

    def log_message(self, *args):
        pass

print("Server running on http://localhost:8000")
HTTPServer(('', 8000), Handler).serve_forever()