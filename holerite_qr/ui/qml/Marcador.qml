import QtQuick
import QtQuick.Controls

CheckBox {
    id: m
    font.family: Theme.t.fontes.texto
    font.pixelSize: 12
    contentItem: Text {
        leftPadding: m.indicator.width + m.spacing
        text: m.text
        color: Theme.t.text
        font: m.font
        verticalAlignment: Text.AlignVCenter
    }
}
