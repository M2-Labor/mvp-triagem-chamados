"""MVP — triagem de chamados: HTTP + SQLite + front-end mínimo.

Endpoints:
- ``GET /`` — página HTML
- ``POST /api/chamados`` — recebe ``{"texto": "..."}``, classifica e persiste
- ``GET /api/chamados`` — lista chamados
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from repositorio import conectar, criar_chamado, listar_chamados
from triagem import classificar

RAIZ = Path(__file__).resolve().parent


def criar_servidor(
    host: str = "127.0.0.1", port: int = 8000, db_path: str = "chamados.db"
) -> ThreadingHTTPServer:
    """Cria o servidor HTTP do MVP com banco no caminho informado."""

    class Handler(BaseHTTPRequestHandler):
        def _json(self, status: int, corpo: Any) -> None:
            dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self) -> None:
            if self.path in ("/", "/index.html"):
                conteudo = (RAIZ / "index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(conteudo)))
                self.end_headers()
                self.wfile.write(conteudo)
                return
            if self.path == "/api/chamados":
                conn = conectar(db_path)
                try:
                    self._json(200, {"chamados": listar_chamados(conn)})
                finally:
                    conn.close()
                return
            self._json(404, {"erro": "rota não encontrada"})

        def do_POST(self) -> None:
            if self.path != "/api/chamados":
                self._json(404, {"erro": "rota não encontrada"})
                return
            tamanho = int(self.headers.get("Content-Length", "0"))
            try:
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                texto = str(corpo.get("texto", "")).strip()
                if not texto:
                    raise ValueError("texto obrigatório")
                resultado = classificar(texto)
            except (json.JSONDecodeError, ValueError, AttributeError) as erro:
                self._json(400, {"erro": str(erro)})
                return
            conn = conectar(db_path)
            try:
                registro = criar_chamado(conn, texto, resultado)
            finally:
                conn.close()
            self._json(201, registro)

        def log_message(self, format: str, *args: Any) -> None:
            """Silencia log padrão em testes."""

    return ThreadingHTTPServer((host, port), Handler)


def main() -> int:
    """Sobe o servidor e imprime a URL."""
    servidor = criar_servidor()
    print("MVP em http://localhost:8000 (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nencerrado")
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
