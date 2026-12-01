import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: pagina
    Component.onCompleted: funcionarios.recarregar()

    function adicionarChave() {
        if (funcionarios.adicionarChave(funcionarios.tipos[tipoChave.currentIndex].id, novaChave.text))
            novaChave.text = ""
    }
    function adicionarBonus() {
        if (funcionarios.adicionarBonus(bonusDesc.text, bonusValor.text, bonusPix.checked)) {
            bonusDesc.text = ""
            bonusValor.text = ""
            bonusPix.checked = true
        }
    }

    component Titulo: Text {
        color: Theme.t.text
        font.family: Theme.t.fontes.titulo
        font.pixelSize: 18
        font.weight: 700
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 16

        // ---------- Lista ----------
        Rectangle {
            Layout.preferredWidth: 380
            Layout.fillHeight: true
            radius: Theme.t.radius
            color: Theme.t.surface
            border.color: Theme.t.border

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 12
                Text { text: "Funcionários"; color: Theme.t.text; font.family: Theme.t.fontes.titulo; font.pixelSize: 26; font.weight: 700 }
                Campo { Layout.fillWidth: true; placeholderText: "Buscar por nome ou CPF"; onTextChanged: funcionarios.buscar(text) }

                ListView {
                    id: listaFunc
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    clip: true
                    spacing: 4
                    model: funcionarios.funcionarios
                    ScrollBar.vertical: ScrollBar {}
                    delegate: Rectangle {
                        id: f
                        required property var modelData
                        width: ListView.view.width
                        height: 58
                        radius: 10
                        color: funcionarios.cpf === modelData.cpf ? Theme.t.accentSoft
                             : (h.hovered ? Theme.t.surfaceAlt : "transparent")
                        HoverHandler { id: h }
                        TapHandler { onTapped: funcionarios.selecionar(f.modelData.cpf) }
                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 12
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 2
                                Text { text: f.modelData.nome; color: Theme.t.text; font.family: Theme.t.fontes.texto; font.pixelSize: 13; font.weight: 600; elide: Text.ElideRight; Layout.fillWidth: true }
                                Text { text: f.modelData.cpfFmt + " · " + f.modelData.funcao; color: Theme.t.muted; font.pixelSize: 11; elide: Text.ElideRight; Layout.fillWidth: true }
                            }
                            Rectangle {
                                visible: !f.modelData.temChave
                                radius: 6; color: Theme.t.status.perigoSoft
                                implicitWidth: semTxt.implicitWidth + 12; implicitHeight: 20
                                Text { id: semTxt; anchors.centerIn: parent; text: "sem PIX"; color: Theme.t.status.perigo; font.pixelSize: 11; font.weight: 600 }
                            }
                        }
                    }
                    Text {
                        anchors.centerIn: parent
                        visible: listaFunc.count === 0
                        width: parent.width - 40
                        wrapMode: Text.WordWrap
                        horizontalAlignment: Text.AlignHCenter
                        text: "Os funcionários são cadastrados automaticamente ao importar um PDF."
                        color: Theme.t.muted
                        font.pixelSize: 13
                    }
                }
            }
        }

        // ---------- Detalhes ----------
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 16
            visible: funcionarios.cpf !== ""

            ColumnLayout {
                spacing: 2
                Text { text: funcionarios.nome; color: Theme.t.text; font.family: Theme.t.fontes.titulo; font.pixelSize: 24; font.weight: 700 }
                Text { text: "CPF " + funcionarios.cpfFormatado; color: Theme.t.muted; font.family: Theme.t.fontes.mono; font.pixelSize: 13 }
            }

            // Chaves PIX
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: Theme.t.radius
                color: Theme.t.surface
                border.color: Theme.t.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 18
                    spacing: 10
                    Titulo { text: "Chaves PIX" }
                    ListView {
                        id: listaChaves
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        spacing: 6
                        model: funcionarios.chaves
                        delegate: Rectangle {
                            id: ch
                            required property var modelData
                            width: ListView.view.width
                            height: 46
                            radius: 8
                            color: Theme.t.surfaceAlt
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 12
                                anchors.rightMargin: 6
                                spacing: 10
                                Rectangle {
                                    visible: ch.modelData.padrao
                                    radius: 6; color: Theme.t.status.sucessoSoft
                                    implicitWidth: padTxt.implicitWidth + 12; implicitHeight: 20
                                    Text { id: padTxt; anchors.centerIn: parent; text: "padrão"; color: Theme.t.status.sucesso; font.pixelSize: 11; font.weight: 600 }
                                }
                                Text { text: ch.modelData.tipo; color: Theme.t.muted; font.pixelSize: 12; Layout.preferredWidth: 70 }
                                Text { text: ch.modelData.chave; color: Theme.t.text; font.family: Theme.t.fontes.mono; font.pixelSize: 13; elide: Text.ElideRight; Layout.fillWidth: true }
                                Botao { text: "Tornar padrão"; visible: !ch.modelData.padrao; implicitHeight: 32; onClicked: funcionarios.definirPadrao(ch.modelData.id) }
                                Botao { text: "Remover"; perigo: true; implicitHeight: 32; onClicked: funcionarios.removerChave(ch.modelData.id) }
                            }
                        }
                        Text { anchors.centerIn: parent; visible: listaChaves.count === 0; text: "Nenhuma chave cadastrada"; color: Theme.t.muted; font.pixelSize: 13 }
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        Seletor { id: tipoChave; Layout.preferredWidth: 140; implicitHeight: 38; model: funcionarios.tipos; textRole: "nome" }
                        Campo { id: novaChave; Layout.fillWidth: true; placeholderText: "Nova chave PIX"; onAccepted: pagina.adicionarChave() }
                        Botao { text: "Adicionar"; primario: true; onClicked: pagina.adicionarChave() }
                    }
                }
            }

            // Bônus fixos
            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: Theme.t.radius
                color: Theme.t.surface
                border.color: Theme.t.border
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 18
                    spacing: 10
                    Titulo { text: "Bônus fixos (somados todo mês)" }
                    ListView {
                        id: listaBonus
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        spacing: 6
                        model: funcionarios.bonus
                        delegate: Rectangle {
                            id: bn
                            required property var modelData
                            width: ListView.view.width
                            height: 46
                            radius: 8
                            color: Theme.t.surfaceAlt
                            opacity: bn.modelData.ativo ? 1 : 0.55
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 12
                                anchors.rightMargin: 6
                                spacing: 10
                                Text { text: bn.modelData.descricao; color: Theme.t.text; font.pixelSize: 13; elide: Text.ElideRight; Layout.fillWidth: true }
                                Forma { pix: bn.modelData.incluiPix; onClicado: funcionarios.alternarPixBonus(bn.modelData.id) }
                                Text { text: bn.modelData.valor; color: Theme.t.text; font.pixelSize: 13; font.weight: 600 }
                                Botao { text: bn.modelData.ativo ? "Desativar" : "Ativar"; implicitHeight: 32; onClicked: funcionarios.alternarBonus(bn.modelData.id) }
                                Botao { text: "Remover"; perigo: true; implicitHeight: 32; onClicked: funcionarios.removerBonus(bn.modelData.id) }
                            }
                        }
                        Text { anchors.centerIn: parent; visible: listaBonus.count === 0; text: "Nenhum bônus fixo"; color: Theme.t.muted; font.pixelSize: 13 }
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        Campo { id: bonusDesc; Layout.fillWidth: true; placeholderText: "Descrição (ex.: Comissão)" }
                        Campo { id: bonusValor; Layout.preferredWidth: 130; placeholderText: "Valor"; onAccepted: pagina.adicionarBonus() }
                        Marcador { id: bonusPix; text: "Inclui no PIX"; checked: true }
                        Botao { text: "Adicionar"; primario: true; onClicked: pagina.adicionarBonus() }
                    }
                }
            }
        }

        Text {
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: funcionarios.cpf === ""
            text: "Selecione um funcionário para gerenciar chaves PIX e bônus"
            color: Theme.t.muted
            font.pixelSize: 15
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }
    }
}
