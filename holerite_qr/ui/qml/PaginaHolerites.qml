import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

Item {
    id: pagina

    component Celula: Text {
        property bool numero: false
        color: Theme.t.text
        font.family: Theme.t.fontes.texto
        font.pixelSize: 13
        elide: Text.ElideRight
        horizontalAlignment: numero ? Text.AlignRight : Text.AlignLeft
        Layout.alignment: Qt.AlignVCenter
    }
    component Cab: Celula {
        color: Theme.t.muted
        font.pixelSize: 12
        font.weight: 600
    }
    component LinhaTotal: RowLayout {
        property string rotulo
        property string valor
        property color cor: Theme.t.text
        property int tamanho: 14
        Layout.fillWidth: true
        Text { text: parent.rotulo; color: Theme.t.muted; font.family: Theme.t.fontes.texto; font.pixelSize: 13; Layout.fillWidth: true }
        Text { text: parent.valor; color: parent.cor; font.family: Theme.t.fontes.texto; font.pixelSize: parent.tamanho; font.weight: 700 }
    }

    FileDialog {
        id: abrirDialog
        title: "Selecione o PDF de holerites"
        nameFilters: ["PDF (*.pdf)"]
        onAccepted: viewModel.importar(selectedFile.toString())
    }
    FileDialog {
        id: salvarDialog
        title: "Salvar PDF com QR Codes"
        fileMode: FileDialog.SaveFile
        defaultSuffix: "pdf"
        nameFilters: ["PDF (*.pdf)"]
        onAccepted: viewModel.gerar(selectedFile.toString())
    }
    MessageDialog {
        id: concluidoDialog
        property string destino
        title: "PDF gerado"
        informativeText: "Deseja abrir o arquivo agora?"
        buttons: MessageDialog.Ok | MessageDialog.Cancel
        onAccepted: viewModel.abrirArquivo(destino)
    }
    Connections {
        target: viewModel
        function onConcluido(destino, resumo) {
            concluidoDialog.destino = destino
            concluidoDialog.text = resumo
            concluidoDialog.open()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 18

        // ---------- Cabeçalho ----------
        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            ColumnLayout {
                spacing: 2
                Text {
                    text: "Holerites"
                    color: Theme.t.text
                    font.family: Theme.t.fontes.titulo
                    font.pixelSize: 26
                    font.weight: 700
                }
                Text {
                    text: viewModel.origem || "Importe o PDF de holerites para começar"
                    color: Theme.t.muted
                    font.family: Theme.t.fontes.texto
                    font.pixelSize: 13
                }
            }
            Item { Layout.fillWidth: true }
            Text { text: "Cidade PIX"; color: Theme.t.muted; font.family: Theme.t.fontes.texto; font.pixelSize: 12 }
            Campo {
                Layout.preferredWidth: 180
                text: viewModel.cidade
                onEditingFinished: viewModel.definirCidade(text)
            }
            Botao { text: "Importar PDF"; enabled: !viewModel.ocupado; onClicked: abrirDialog.open() }
            Botao {
                text: "Gerar PDF com QR"
                primario: true
                enabled: !viewModel.ocupado && viewModel.resumo.quantidade > 0
                onClicked: salvarDialog.open()
            }
        }

        // ---------- Resumo ----------
        RowLayout {
            Layout.fillWidth: true
            spacing: 12
            Repeater {
                model: [
                    { titulo: "Funcionários", valor: String(viewModel.resumo.quantidade), cor: "" },
                    { titulo: "Líquido dos holerites", valor: viewModel.resumo.liquido, cor: "" },
                    { titulo: "Adicionais", valor: viewModel.resumo.adicional, cor: Theme.t.accent },
                    { titulo: "Total PIX (QR)", valor: viewModel.resumo.pix, cor: Theme.t.status.info },
                    { titulo: "Em dinheiro", valor: viewModel.resumo.dinheiro, cor: Theme.t.status.alerta },
                    { titulo: "Total geral", valor: viewModel.resumo.total, cor: Theme.t.status.sucesso },
                    { titulo: "Sem chave PIX", valor: String(viewModel.resumo.semChave),
                      cor: viewModel.resumo.semChave > 0 ? Theme.t.status.perigo : "" }
                ]
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true
                    Layout.preferredHeight: 80
                    radius: Theme.t.radius
                    color: Theme.t.surface
                    border.color: Theme.t.border
                    Column {
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 6
                        Text { text: modelData.titulo; color: Theme.t.muted; font.family: Theme.t.fontes.texto; font.pixelSize: 12 }
                        Text {
                            text: modelData.valor
                            color: modelData.cor !== "" ? modelData.cor : Theme.t.text
                            font.family: Theme.t.fontes.titulo
                            font.pixelSize: 19
                            font.weight: 700
                        }
                    }
                }
            }
        }

        // ---------- Tabela + painel ----------
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 16

            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: Theme.t.radius
                color: Theme.t.surface
                border.color: Theme.t.border
                clip: true

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 1
                    spacing: 0

                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 44
                        color: Theme.t.surfaceAlt
                        radius: Theme.t.radius
                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 16
                            anchors.rightMargin: 16
                            spacing: 12
                            Cab { text: "Funcionário"; Layout.fillWidth: true }
                            Cab { text: "Líquido"; numero: true; Layout.preferredWidth: 95 }
                            Cab { text: "Adic. PIX"; numero: true; Layout.preferredWidth: 95 }
                            Cab { text: "Total PIX"; numero: true; Layout.preferredWidth: 105 }
                            Cab { text: "Dinheiro"; numero: true; Layout.preferredWidth: 95 }
                            Cab { text: "Chave PIX"; Layout.preferredWidth: 220 }
                        }
                    }

                    ListView {
                        id: lista
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        boundsBehavior: Flickable.StopAtBounds
                        model: viewModel.model
                        ScrollBar.vertical: ScrollBar {}

                        delegate: Rectangle {
                            id: linha
                            required property int index
                            required property var model
                            width: ListView.view.width
                            height: 56
                            color: viewModel.selecionado === index ? Theme.t.accentSoft
                                 : (hover.hovered ? Theme.t.surfaceAlt : "transparent")
                            HoverHandler { id: hover }
                            TapHandler { onTapped: viewModel.selecionar(linha.index) }
                            Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Theme.t.border }

                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 16
                                anchors.rightMargin: 16
                                spacing: 12
                                ColumnLayout {
                                    Layout.fillWidth: true
                                    spacing: 1
                                    Celula { text: linha.model.nome; font.weight: 600; Layout.fillWidth: true }
                                    Celula { text: linha.model.cpf + " · " + linha.model.funcao; color: Theme.t.muted; font.pixelSize: 11; Layout.fillWidth: true }
                                }
                                Celula { text: linha.model.liquido; numero: true; Layout.preferredWidth: 95 }
                                Celula {
                                    text: linha.model.adicional + (linha.model.qtdItens > 0 ? " (" + linha.model.qtdItens + ")" : "")
                                    numero: true
                                    color: linha.model.qtdItens > 0 ? Theme.t.accent : Theme.t.muted
                                    Layout.preferredWidth: 95
                                }
                                Celula { text: linha.model.totalPix; numero: true; font.weight: 700; color: Theme.t.status.info; Layout.preferredWidth: 105 }
                                Celula {
                                    text: linha.model.dinheiro
                                    numero: true
                                    color: linha.model.temDinheiro ? Theme.t.status.alerta : Theme.t.muted
                                    Layout.preferredWidth: 95
                                }
                                Seletor {
                                    Layout.preferredWidth: 220
                                    model: linha.model.chaves
                                    textRole: "texto"
                                    currentIndex: linha.model.chaveIndex
                                    enabled: !viewModel.ocupado && linha.model.chaves.length > 0
                                    displayText: linha.model.chaves.length > 0 ? currentText : "⚠ Sem chave PIX"
                                    onActivated: (i) => viewModel.definirChave(linha.index, i)
                                }
                            }
                        }

                        Text {
                            anchors.centerIn: parent
                            visible: lista.count === 0
                            text: "Nenhum holerite importado"
                            color: Theme.t.muted
                            font.family: Theme.t.fontes.texto
                            font.pixelSize: 15
                        }
                    }
                }

                BusyIndicator { anchors.centerIn: parent; running: viewModel.ocupado; visible: running }
            }

            // ---------- Painel de adicionais ----------
            Rectangle {
                id: painel
                Layout.preferredWidth: 340
                Layout.fillHeight: true
                visible: viewModel.selecionado >= 0
                radius: Theme.t.radius
                color: Theme.t.surface
                border.color: Theme.t.border

                function adicionar() {
                    if (viewModel.adicionarItem(descricao.text, valor.text, fixo.checked, incluiPix.checked)) {
                        descricao.text = ""
                        valor.text = ""
                        fixo.checked = false
                        incluiPix.checked = true
                        descricao.forceActiveFocus()
                    }
                }

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 18
                    spacing: 10

                    RowLayout {
                        Layout.fillWidth: true
                        Text { text: "Adicionais"; color: Theme.t.text; font.family: Theme.t.fontes.titulo; font.pixelSize: 18; font.weight: 700; Layout.fillWidth: true }
                        Botao { text: "✕"; implicitHeight: 30; leftPadding: 10; rightPadding: 10; onClicked: viewModel.selecionar(-1) }
                    }
                    Text { text: viewModel.nomeSelecionado; color: Theme.t.muted; font.family: Theme.t.fontes.texto; font.pixelSize: 13; elide: Text.ElideRight; Layout.fillWidth: true }

                    ListView {
                        id: itens
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        spacing: 6
                        model: viewModel.itensSelecionado
                        delegate: Rectangle {
                            id: item
                            required property var modelData
                            required property int index
                            width: ListView.view.width
                            height: 44
                            radius: 8
                            color: Theme.t.surfaceAlt
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 10
                                anchors.rightMargin: 6
                                spacing: 6
                                Text { text: item.modelData.descricao; color: Theme.t.text; font.family: Theme.t.fontes.texto; font.pixelSize: 13; elide: Text.ElideRight; Layout.fillWidth: true }
                                Rectangle {
                                    visible: item.modelData.fixo
                                    radius: 6; color: Theme.t.accentSoft
                                    implicitWidth: fixoTxt.implicitWidth + 12; implicitHeight: 22
                                    Text { id: fixoTxt; anchors.centerIn: parent; text: "fixo"; color: Theme.t.accent; font.pixelSize: 11; font.weight: 600 }
                                }
                                Forma { pix: item.modelData.incluiPix; onClicado: viewModel.alternarPixItem(item.index) }
                                Text { text: item.modelData.valor; color: Theme.t.text; font.family: Theme.t.fontes.texto; font.pixelSize: 13; font.weight: 600 }
                                Botao { text: "✕"; perigo: true; implicitHeight: 28; leftPadding: 8; rightPadding: 8; onClicked: viewModel.removerItem(item.index) }
                            }
                        }
                        Text {
                            anchors.centerIn: parent
                            visible: itens.count === 0
                            text: "Nenhum adicional"
                            color: Theme.t.muted
                            font.pixelSize: 13
                        }
                    }

                    Rectangle { Layout.fillWidth: true; height: 1; color: Theme.t.border }

                    Campo { id: descricao; Layout.fillWidth: true; placeholderText: "Descrição (não sai no PDF)" }
                    Campo { id: valor; Layout.fillWidth: true; placeholderText: "Valor (ex.: 150,00 ou -50,00)"; onAccepted: painel.adicionar() }
                    Marcador { id: incluiPix; text: "Inclui valor ao PIX?"; checked: true }
                    Marcador { id: fixo; text: "Salvar como bônus fixo do funcionário" }
                    Botao { text: "Adicionar"; primario: true; Layout.fillWidth: true; enabled: !viewModel.ocupado; onClicked: painel.adicionar() }

                    Rectangle { Layout.fillWidth: true; height: 1; color: Theme.t.border }
                    LinhaTotal { rotulo: "No QR Code (PIX)"; valor: viewModel.pixSelecionado; cor: Theme.t.status.info }
                    LinhaTotal { rotulo: "Em dinheiro"; valor: viewModel.dinheiroSelecionado; cor: Theme.t.status.alerta }
                    LinhaTotal { rotulo: "Total geral"; valor: viewModel.totalSelecionado; cor: Theme.t.status.sucesso; tamanho: 18 }
                }
            }
        }
    }
}
