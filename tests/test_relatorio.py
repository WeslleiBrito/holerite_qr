from decimal import Decimal as D

import fitz

from holerite_qr.domain.holerite import Holerite
from holerite_qr.domain.pagamento import Adicional, Pagamento
from holerite_qr.domain.relatorio import totalizar
from holerite_qr.infrastructure.database import funcionarios_repository as frepo
from holerite_qr.infrastructure.database import pagamentos_repository as prepo
from holerite_qr.infrastructure.database.conexao import conectar
from holerite_qr.infrastructure.pdf.relatorio_pdf import exportar

CPF = "52998224725"


def _registrar(con, competencia, liquido, adicionais):
    h = Holerite(0, CPF, "FULANO", "", competencia, "", D(liquido), D("0"), D(liquido))
    prepo.registrar(con, Pagamento(h, adicionais=adicionais), "x.pdf")


def _banco():
    con = conectar(":memory:")
    frepo.salvar_funcionario(con, CPF, "FULANO", "", "")
    _registrar(con, "10/2026", "1000", [Adicional("Comissão", D("200")),
                                        Adicional("Vale", D("50"), inclui_pix=False)])
    _registrar(con, "11/2026", "1000", [])
    return con


def test_relatorio_separa_formas():
    con = _banco()
    [linha] = prepo.relatorio(con, "10/2026")
    assert linha.total_pix == D("1200")
    assert linha.total_dinheiro == D("50")
    assert linha.total == D("1250")
    assert prepo.itens_salvos(con, CPF, "10/2026")[1].inclui_pix is False
    con.close()


def test_relatorio_todas_competencias():
    con = _banco()
    assert prepo.competencias(con) == ["11/2026", "10/2026"]
    linhas = prepo.relatorio(con)
    t = totalizar(linhas)
    assert linhas[0].meses == 2
    assert t.total_pix == D("2200") and t.total == D("2250")
    con.close()


def test_exporta_pdf(tmp_path):
    con = _banco()
    destino = tmp_path / "rel.pdf"
    exportar(destino, prepo.relatorio(con), "Relatório")
    with fitz.open(destino) as doc:
        texto = doc[0].get_text()
    assert "FULANO" in texto and "2.250,00" in texto
    con.close()
