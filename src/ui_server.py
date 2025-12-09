# src/ui_server.py
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from src.database import PromoDatabase

class PromoRequestHandler(BaseHTTPRequestHandler):
    """
    Serves the UI and provides promo data as JSON for the web interface.
    """
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            with open('ui.html', 'r', encoding='utf-8') as f:
                html = f.read()
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(html.encode('utf-8'))
        elif self.path == '/promos':
            db = PromoDatabase('promo_history.json')
            promos = []
            for promo in db.data.get('promos', {}).values():
                models = []
                for model in promo.get('models', []):
                    price_hist = db.get_price_history(model)
                    if price_hist:
                        best = min(price_hist, key=lambda x: x['price'])
                        models.append({
                            'name': model,
                            'price': best['price'],
                            'store': best['store'],
                            'url': best['url']
                        })
                promos.append({
                    'title': promo.get('title'),
                    'url': promo.get('url'),
                    'models': models
                })
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(promos).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_ui_server(port=8080):
    """Starts the UI HTTP server on the given port."""
    server = HTTPServer(('0.0.0.0', port), PromoRequestHandler)
    print(f"UI server running at http://localhost:{port}")
    server.serve_forever()
