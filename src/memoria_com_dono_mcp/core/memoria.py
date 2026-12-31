"""Memória de agente fechada por padrão, com dono obrigatório.

Cada registro pertence a um dono, expira, pode ser apagado com prova e
nunca aparece na busca de outro dono. Token por usuário é guardado só
como hash SHA-256 e comparado em tempo constante.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import threading
import time
import unicodedata


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).lower()


class MemoriaComDono:
    def __init__(self, teto_por_dono: int = 1000) -> None:
        self._registros: dict[str, dict[str, dict]] = {}
        self._tokens: dict[str, str] = {}
        self._trava = threading.Lock()
        self._teto = teto_por_dono
        self._auditoria: list[dict] = []

    def registrar_token(self, dono: str, token: str) -> None:
        if not dono or len(token) < 16:
            raise ValueError("dono e token de ao menos 16 caracteres são obrigatórios")
        with self._trava:
            self._tokens[dono] = hashlib.sha256(token.encode()).hexdigest()

    def autenticar(self, dono: str, token: str) -> bool:
        esperado = self._tokens.get(dono)
        if not esperado or not token:
            return False
        calculado = hashlib.sha256(token.encode()).hexdigest()
        return hmac.compare_digest(calculado, esperado)

    def dono_do_token(self, token: str) -> str | None:
        if not token:
            return None
        calculado = hashlib.sha256(token.encode()).hexdigest()
        for dono, esperado in self._tokens.items():
            if hmac.compare_digest(calculado, esperado):
                return dono
        return None

    def registrar(
        self,
        dono: str,
        texto: str,
        tags: list[str] | None = None,
        ttl_segundos: int = 86400,
        agora: float | None = None,
    ) -> dict:
        if not dono:
            raise ValueError("dono é obrigatório: memória sem dono é recusada")
        texto_limpo = " ".join(str(texto).split())[:4000]
        if not texto_limpo:
            raise ValueError("texto vazio não vira memória")
        ttl = max(60, min(30 * 86400, int(ttl_segundos)))
        instante = time.time() if agora is None else agora
        with self._trava:
            caixa = self._registros.setdefault(dono, {})
            self._expirar_caixa(caixa, instante)
            if len(caixa) >= self._teto:
                raise ValueError("teto de registros do dono atingido")
            identificador = secrets.token_hex(8)
            registro = {
                "id": identificador,
                "dono": dono,
                "texto": texto_limpo,
                "tags": sorted({str(t)[:40] for t in (tags or [])})[:10],
                "criado_em": instante,
                "expira_em": instante + ttl,
            }
            caixa[identificador] = registro
            self._auditar("registrar", dono, identificador)
            return dict(registro)

    def buscar(self, dono: str, termo: str = "", agora: float | None = None) -> list[dict]:
        if not dono:
            raise ValueError("dono é obrigatório: busca sem dono é recusada")
        instante = time.time() if agora is None else agora
        alvo = _normalizar(termo.strip())
        with self._trava:
            caixa = self._registros.get(dono, {})
            self._expirar_caixa(caixa, instante)
            resultados = [
                dict(r)
                for r in caixa.values()
                if not alvo
                or alvo in _normalizar(r["texto"])
                or any(alvo in _normalizar(t) for t in r["tags"])
            ]
        return sorted(resultados, key=lambda r: r["criado_em"], reverse=True)

    def apagar(self, dono: str, identificador: str) -> dict:
        if not dono:
            raise ValueError("dono é obrigatório")
        with self._trava:
            caixa = self._registros.get(dono, {})
            existia = caixa.pop(identificador, None) is not None
            self._auditar("apagar", dono, identificador)
            return {
                "apagado": existia,
                "id": identificador,
                "prova": "registro removido da caixa do dono"
                if existia
                else "nada com esse id na caixa do dono",
            }

    def metricas(self, dono: str, agora: float | None = None) -> dict:
        instante = time.time() if agora is None else agora
        with self._trava:
            caixa = self._registros.get(dono, {})
            expirados = self._expirar_caixa(caixa, instante)
            return {
                "dono": dono,
                "registros": len(caixa),
                "expirados_agora": expirados,
                "teto": self._teto,
            }

    def _expirar_caixa(self, caixa: dict, instante: float) -> int:
        vencidos = [i for i, r in caixa.items() if r["expira_em"] <= instante]
        for identificador in vencidos:
            del caixa[identificador]
        return len(vencidos)

    def _auditar(self, acao: str, dono: str, identificador: str) -> None:
        self._auditoria.append(
            {
                "acao": acao,
                "dono_hash": hashlib.sha256(dono.encode()).hexdigest()[:12],
                "id": identificador,
                "em": time.time(),
            }
        )
        self._auditoria = self._auditoria[-500:]

    def auditoria(self) -> list[dict]:
        return list(self._auditoria)
