import QtQuick
import QtQuick.Controls

Button {
    id: b
    property bool primario: false
    property bool perigo: false
    implicitHeight: 38
    leftPadding: 16
    rightPadding: 16
    font.family: Theme.t.fontes.texto
    font.pixelSize: 13
    font.weight: 600

    contentItem: Text {
        text: b.text
        font: b.font
        color: b.primario ? Theme.t.onAccent : (b.perigo ? Theme.t.status.perigo : Theme.t.text)
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        opacity: b.enabled ? 1 : 0.45
    }
    background: Rectangle {
        radius: Theme.t.radius - 4
        color: b.primario ? (b.down ? Qt.darker(Theme.t.accent, 1.15) : Theme.t.accent)
                          : (b.hovered ? Theme.t.surfaceAlt : Theme.t.surface)
        border.color: b.primario ? "transparent" : Theme.t.border
        opacity: b.enabled ? 1 : 0.6
    }
}
