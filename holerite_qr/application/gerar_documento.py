from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from holerite_qr.domain.dinheiro import ZERO, para_br
from holerite_qr.domain.pagamento import Pagamento
from holerite_qr.infrastructure import pix
from holerite_qr.infrastructure.database import pagamentos_repository as prepo
from holerite_qr.infrastructure.database.conexao import conectar
from holerite_qr.infrastructure.pdf.gerador import inserir_qrcodes


@dataclass
class Resultado:
    destino: Path
    gerados: list[str] = field(default_factory=list)
    sem_chave: list[str] = field(default_factory=list)
    sem_espaco: list[str] = field(default_factory=list)
    invalidos: list[str] = field(default_factory=list)
    total_pix: Decimal = ZERO
    total_dinheiro: Decimal = ZERO

    @property
    def total(self) -> Decimal:
        return self.total_pix + self.total_dinheiro

    def resumo(self) -> str:
        linhas = [f"{len(self.gerados)} QR Code(s) gerado(s)",
                  f"PIX: R$ {para_br(self.total_pix)}",
                  f"Dinheiro: R$ {para_br(self.total_dinheiro)}",
                  f"Total geral: R$ {para_br(self.total)}"]
        for titulo, nomes in (("Sem chave PIX", self.sem_chave),
                              ("Sem espaço livre", self.sem_espaco),
                              ("Valor PIX menor ou igual a zero", self.invalidos)):
            if nomes:
                linhas.append(f"\n{titulo}:\n• " + "\n• ".join(nomes))
        return "\n".join(linhas)


def gerar(origem: Path, destino: Path, pagamentos: list[Pagamento], cidade: str, banco: Path) -> Resultado:
    if destino.resolve() == origem.resolve():
        raise ValueError("Escolha um arquivo de saída diferente do PDF original.")
    res = Resultado(destino)
    itens: dict[int, str] = {}
    por_pagina: dict[int, Pagamento] = {}
    for p in pagamentos:
        nome = p.holerite.nome
        if p.chave is None:
            res.sem_chave.append(nome)
            continue
        if p.total_pix <= 0:
            res.invalidos.append(nome)
            continue
        itens[p.holerite.pagina] = pix.gerar_payload(p.chave.chave, nome, cidade, p.total_pix)
        por_pagina[p.holerite.pagina] = p

    falhas = set(inserir_qrcodes(origem, destino, itens))

    con = conectar(banco)
    try:
        with con:
            for pagina, p in por_pagina.items():
                if pagina in falhas:
                    res.sem_espaco.append(p.holerite.nome)
                    continue
                prepo.registrar(con, p, str(destino))
                res.gerados.append(p.holerite.nome)
                res.total_pix += p.total_pix
                res.total_dinheiro += p.total_dinheiro
    finally:
        con.close()
    return res
