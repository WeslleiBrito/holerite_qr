import QtQuick
import QtQuick.Controls

// Etiqueta clicável PIX ⇄ Dinheiro
Rectangle {
    id: f
    property bool pix: true
    signal clicado()
    radius: 6
    color: pix ? Theme.t.status.infoSoft : Theme.t.status.alertaSoft
    implicitWidth: txt.implicitWidth + 14
    implicitHeight: 22
    Text {
        id: txt
        anchors.centerIn: parent
        text: f.pix ? "PIX" : "Dinheiro"
        color: f.pix ? Theme.t.status.info : Theme.t.status.alerta
        font.family: Theme.t.fontes.texto
        font.pixelSize: 11
        font.weight: 600
    }
    HoverHandler { id: hv; cursorShape: Qt.PointingHandCursor }
    TapHandler { onTapped: f.clicado() }
    ToolTip.visible: hv.hovered
    ToolTip.text: "Clique para alternar PIX / dinheiro"
}
