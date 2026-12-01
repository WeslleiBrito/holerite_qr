import QtQuick
import QtQuick.Controls

TextField {
    id: c
    implicitHeight: 38
    leftPadding: 12
    color: Theme.t.text
    placeholderTextColor: Theme.t.muted
    selectByMouse: true
    font.family: Theme.t.fontes.texto
    font.pixelSize: 13
    background: Rectangle {
        radius: Theme.t.radius - 4
        color: Theme.t.surfaceAlt
        border.color: c.activeFocus ? Theme.t.accent : Theme.t.border
    }
}
