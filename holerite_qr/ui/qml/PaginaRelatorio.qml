import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

Item {
    id: pagina
    Component.onCompleted: relatorio.recarregar()

    component Celula: Text {
        property bool numero: true
        color: Theme.t.text
        font.family: Theme.t.fontes.texto
        font.pixelSize: 13
        elide: Text.ElideRight
        horizontalAlignment: numero ? Text.AlignRight : Text.AlignLeft
        Layout.alignment: Qt.AlignVCenter
        Layout.preferredWidth: 110
    }
    component Colunas: RowLayout {
        property var d
        property bool cabecalho: false
        anchors.fill: parent
        anchors.leftMargin: 16
        anchors.rightMargin: 16
        spacing: 12
        Celula { text: d.nome; numero: false; Layout.fillWidth: true; Layout.preferredWidth: -1; font.weight: 600; color: cabecalho ? Theme.t.muted : Theme.t.text }
        Celula { text: d.liquido; color: cabecalho ? Theme.t.muted : Theme.t.text; font.weight: cabecalho ? 600 : 400 }
        Celula { text: d.bonusPix; color: cabecalho ? Theme.t.muted : Theme.t.text; font.weight: cabecalho ? 600 : 400 }
        Celula { text: d.bonusDinheiro; color: cabecalho ? Theme.t.muted : Theme.t.status.alerta; font.weight: cabecalho ? 600 : 400 }
        Celula { text: d.totalPix; color: cabecalho ? Theme.t.muted : Theme.t.status.info; font.weight: 600 }
        Celula { text: d.totalDinheiro; color: cabecalho ? Theme.t.muted : Theme.t.status.alerta; font.weight: 600 }
        Celula { text: d.total; color: cabecalho ? Theme.t.muted : Theme.t.status.sucesso; font.weight: 700; Layout.preferredWidth: 120 }
    }

    FileDialog {
        id: exportarDialog
        title: "Salvar relatório"
        fileMode: FileDialog.SaveFile
        defaultSuffix: "pdf"
        nameFilters: ["PDF (*.pdf)"]
        onAccepted: relatorio.exportar(selectedFile.toString())
    }
    MessageDialog {
        id: exportadoDialog
        property string destino
        title: "Relatório salvo"
        text: "Relatório exportado com sucesso."
        informativeText: "Deseja abrir o arquivo agora?"
        buttons: MessageDialog.Ok | MessageDialog.Cancel
        onAccepted: relatorio.abrirArquivo(destino)
    }
    Connections {
        target: relatorio
        function onExportado(destino) {
            exportadoDialog.destino = destino
            exportadoDialog.open()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 18

        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            ColumnLayout {
                spacing: 2
                Text { text: "Relatório de pagamentos"; color: Theme.t.text; font.family: Theme.t.fontes.titulo; font.pixelSize: 26; font.weight: 700 }
                Text { text: "Valores registrados ao gerar o PDF com QR"; color: Theme.t.muted; font.family: Theme.t.fontes.texto; font.pixelSize: 13 }
            }
            Item { Layout.fillWidth: true }
            Seletor {
                Layout.preferredWidth: 220
                implicitHeight: 38
                model: relatorio.opcoes
                textRole: "nome"
                currentIndex: relatorio.indice
                onActivated: (i) => relatorio.selecionar(relatorio.opcoes[i].id)
            }
            Botao {
                text: "Exportar PDF"
                primario: true
                enabled: relatorio.totais.quantidade > 0
                onClicked: exportarDialog.open()
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 12
            Repeater {
                model: [
                    { titulo: "Funcionários", valor: String(relatorio.totais.quantidade), cor: "" },
                    { titulo: "Líquido", valor: relatorio.totais.liquido, cor: "" },
                    { titulo: "Total PIX", valor: relatorio.totais.totalPix, cor: Theme.t.status.info },
                    { titulo: "Total em dinheiro", valor: relatorio.totais.totalDinheiro, cor: Theme.t.status.alerta },
                    { titulo: "Total geral", valor: relatorio.totais.total, cor: Theme.t.status.sucesso }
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
                        Text { text: modelData.valor; color: modelData.cor !== "" ? modelData.cor : Theme.t.text; font.family: Theme.t.fontes.titulo; font.pixelSize: 20; font.weight: 700 }
                    }
                }
            }
        }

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
                    Colunas {
                        cabecalho: true
                        d: ({ nome: "Funcionário", liquido: "Líquido", bonusPix: "Bônus PIX",
                              bonusDinheiro: "Bônus dinheiro", totalPix: "Total PIX",
                              totalDinheiro: "Total dinheiro", total: "Total geral" })
                    }
                }

                ListView {
                    id: lista
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    boundsBehavior: Flickable.StopAtBounds
                    model: relatorio.linhas
                    ScrollBar.vertical: ScrollBar {}
                    delegate: Rectangle {
                        required property var modelData
                        width: ListView.view.width
                        height: 46
                        color: hv.hovered ? Theme.t.surfaceAlt : "transparent"
                        HoverHandler { id: hv }
                        Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: Theme.t.border }
                        Colunas { d: modelData }
                    }
                    Text {
                        anchors.centerIn: parent
                        visible: lista.count === 0
                        text: "Nenhum pagamento registrado. Gere um PDF com QR para alimentar o relatório."
                        color: Theme.t.muted
                        font.pixelSize: 14
                    }
                }

                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    visible: lista.count > 0
                    color: Theme.t.accentSoft
                    radius: Theme.t.radius
                    Colunas { d: relatorio.totais }
                }
            }
        }
    }
}
