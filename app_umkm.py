#!/usr/bin/env python3
"""Layanan katalog UMKM sederhana dengan endpoint beban memori terkontrol."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from urllib.parse import parse_qs, urlparse

PRODUK = [
    {"sku": "KOP-01", "nama": "Kopi Arabika 250g", "harga": 38000, "stok": 42},
    {"sku": "TEH-02", "nama": "Teh Hijau Celup", "harga": 18000, "stok": 65},
    {"sku": "GUL-03", "nama": "Gula Aren Cair 500ml", "harga": 29000, "stok": 30},
]

BLOCKS = []


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send(200, {"status": "ok", "alokasi_mb": len(BLOCKS)})
            return
        if parsed.path == "/produk":
            self._send(200, {"produk": PRODUK, "alokasi_mb": len(BLOCKS)})
            return
        if parsed.path == "/alokasi":
            qs = parse_qs(parsed.query)
            mb = max(0, min(120, int(qs.get("mb", ["16"])[0])))
            # Sentuh tiap halaman 4 KB agar kernel mengalokasikan frame fisik/swap nyata.
            for _ in range(mb):
                buf = bytearray(1024 * 1024)
                for off in range(0, len(buf), 4096):
                    buf[off] = 1
                BLOCKS.append(buf)
            self._send(200, {"ditambah_mb": mb, "total_alokasi_mb": len(BLOCKS)})
            return
        if parsed.path == "/bebas":
            freed = len(BLOCKS)
            BLOCKS.clear()
            self._send(200, {"dilepas_mb": freed, "total_alokasi_mb": 0})
            return
        self._send(404, {"error": "endpoint tidak ditemukan"})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
