"""Testes offline do MVP: classificação, repositório e API HTTP."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from app import criar_servidor
from repositorio import conectar, criar_chamado, listar_chamados
from triagem import classificar


def test_classifica_area_ti_urgente() -> None:
    """Senha/urgente → TI com prioridade alta."""
    r = classificar("senha expirada, urgente para hoje")
    assert r["area"] == "TI"
    assert r["prioridade"] == "alta"
    assert r["revisao_humana"] is False


def test_classifica_financeiro() -> None:
    """Reembolso → Financeiro."""
    assert classificar("reembolso de viagem pendente")["area"] == "Financeiro"


def test_classifica_rh() -> None:
    """Férias → RH."""
    assert classificar("dúvida sobre férias e holerite")["area"] == "RH"


def test_texto_sem_regra_usa_fallback_com_revisao() -> None:
    """Texto genérico cai em TI com revisão humana."""
    r = classificar("preciso de ajuda com uma coisa")
    assert r["revisao_humana"] is True
    assert r["confianca"] == 0.5


def test_texto_vazio_rejeitado() -> None:
    """Texto vazio levanta ValueError."""
    with pytest.raises(ValueError, match="texto"):
        classificar("   ")


def test_repositorio_criar_e_listar(tmp_path: Path) -> None:
    """Cria chamado e recupera na listagem."""
    conn = conectar(str(tmp_path / "t.db"))
    try:
        criado = criar_chamado(conn, "senha", classificar("senha expirada"))
        assert criado["id"] == 1
        assert criado["area"] == "TI"
        assert [c["id"] for c in listar_chamados(conn)] == [1]
    finally:
        conn.close()


def test_api_http_post_e_get(tmp_path: Path) -> None:
    """Sobe servidor real em porta efêmera e testa POST+GET."""
    servidor = criar_servidor("127.0.0.1", 0, str(tmp_path / "api.db"))
    porta = servidor.server_address[1]
    thread = threading.Thread(target=servidor.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{porta}"
    try:
        pagina = urllib.request.urlopen(f"{base}/", timeout=5).read().decode("utf-8")  # nosec B310
        assert "Triagem de chamados" in pagina

        req = urllib.request.Request(
            f"{base}/api/chamados",
            data=json.dumps({"texto": "urgente: sistema fora do ar"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:  # nosec B310
            assert resp.status == 201
            criado = json.loads(resp.read())
        assert criado["prioridade"] == "alta"

        with urllib.request.urlopen(f"{base}/api/chamados", timeout=5) as resp:  # nosec B310
            dados = json.loads(resp.read())
        assert len(dados["chamados"]) == 1
    finally:
        servidor.shutdown()
        servidor.server_close()


def test_api_http_texto_vazio_retorna_400(tmp_path: Path) -> None:
    """POST sem texto retorna 400."""
    servidor = criar_servidor("127.0.0.1", 0, str(tmp_path / "api2.db"))
    porta = servidor.server_address[1]
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    try:
        req = urllib.request.Request(
            f"http://127.0.0.1:{porta}/api/chamados",
            data=b'{"texto": ""}',
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(req, timeout=5)  # nosec B310
        assert exc.value.code == 400
    finally:
        servidor.shutdown()
        servidor.server_close()
