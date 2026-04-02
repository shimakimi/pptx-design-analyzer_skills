"""One-shot HTTP server: runs PPTX analysis and serves result as JSON."""
import sys
import json
import http.server
import threading

# Add skill scripts to path
sys.path.insert(0, r"C:\Users\imper\.claude\skills\pptx-design-analyzer\scripts")

try:
    from analyze import analyze
    PPTX_PATH = r"C:\Users\imper\Downloads\配布教材01_共有用のコピー.pptx"
    try:
        result = analyze(PPTX_PATH, max_slides=0)
        RESULT_JSON = json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as e:
        RESULT_JSON = json.dumps({"error": str(e)})
except Exception as e:
    RESULT_JSON = json.dumps({"error": f"Import failed: {e}"})


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = RESULT_JSON.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass  # suppress logs


if __name__ == "__main__":
    port = 7823
    server = http.server.HTTPServer(("127.0.0.1", port), Handler)
    print(f"Serving on port {port}", flush=True)
    server.serve_forever()
