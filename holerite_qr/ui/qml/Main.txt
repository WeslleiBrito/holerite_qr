import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

ApplicationWindow {
    id: root
    width: 1360
    height: 820
    minimumWidth: 1100
    minimumHeight: 640
    visibility: Window.Maximized
    title: "Holerite QR"
    color: Theme.t.background

    property int pagina: 0

    function toast(texto) {
        toastBox.texto = texto
        toastBox.opacity = 1
        toastTimer.restart()
    }

    component RailBotao: Rectangle {
        id: rb
        property string icone
        property string dica
        property bool ativo: false
        signal clicado()
        Layout.alignment: Qt.AlignHCenter
        width: 48; height: 48; radius: 14
        color: ativo ? Theme.t.accent : (ma.containsMouse ? Qt.rgba(1, 1, 1, 0.08) : "transparent")
        Text {
            anchors.centerIn: parent
            text: rb.icone
            font.pixelSize: 20
            color: rb.ativo ? Theme.t.onAccent : "#C9CED8"
        }
        MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; onClicked: rb.clicado() }
        ToolTip.visible: ma.containsMouse
        ToolTip.text: rb.dica
    }

    Connections {
        target: viewModel
        function onMensagem(t) { root.toast(t) }
        function onErro(t) { erroDialog.text = t; erroDialog.open() }
    }
    Connections {
        target: funcionarios
        function onMensagem(t) { root.toast(t) }
        function onErro(t) { erroDialog.text = t; erroDialog.open() }
    }
    Connections {
        target: relatorio
        ignoreUnknownSignals: true
        function onMensagem(t) { root.toast(t) }
        function onErro(t) { erroDialog.text = t; erroDialog.open() }
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            Layout.fillHeight: true
            Layout.preferredWidth: 76
            color: Theme.t.rail
            ColumnLayout {
                anchors.fill: parent
                anchors.topMargin: 18
                anchors.bottomMargin: 18
                spacing: 10
                RailBotao { icone: "▤"; dica: "Holerites"; ativo: root.pagina === 0; onClicado: root.pagina = 0 }
                RailBotao { icone: "👥"; dica: "Funcionários"; ativo: root.pagina === 1; onClicado: root.pagina = 1 }
                RailBotao {
                    icone: "📊"; dica: "Relatórios"; ativo: root.pagina === 2
                    onClicado: { root.pagina = 2; relatorio.recarregar() }
                }
                Item { Layout.fillHeight: true }
                RailBotao { icone: "◐"; dica: "Alternar tema"; onClicado: Theme.alternar() }
            }
        }

        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: root.pagina
            PaginaHolerites {}
            PaginaFuncionarios {}
            PaginaRelatorio {}
        }
    }

    MessageDialog { id: erroDialog; title: "Atenção"; buttons: MessageDialog.Ok }

    Rectangle {
        id: toastBox
        property string texto
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 28
        width: toastTxt.implicitWidth + 40
        height: 44
        radius: 22
        color: Theme.t.text
        opacity: 0
        visible: opacity > 0
        z: 100
        Behavior on opacity { NumberAnimation { duration: 220 } }
        Text {
            id: toastTxt
            anchors.centerIn: parent
            text: toastBox.texto
            color: Theme.t.background
            font.family: Theme.t.fontes.texto
            font.pixelSize: 14
            font.weight: 600
        }
        Timer { id: toastTimer; interval: 2600; onTriggered: toastBox.opacity = 0 }
    }
}
