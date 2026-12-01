import QtQuick
import QtQuick.Controls

ComboBox {
    id: cb
    implicitHeight: 34
    font.family: Theme.t.fontes.texto
    font.pixelSize: 12

    contentItem: Text {
        leftPadding: 10
        rightPadding: 26
        text: cb.displayText
        color: Theme.t.text
        font: cb.font
        elide: Text.ElideRight
        verticalAlignment: Text.AlignVCenter
    }
    background: Rectangle {
        radius: 8
        color: Theme.t.surfaceAlt
        border.color: cb.activeFocus ? Theme.t.accent : Theme.t.border
    }
    delegate: ItemDelegate {
        required property var modelData
        required property int index
        width: cb.width
        highlighted: cb.highlightedIndex === index
        contentItem: Text {
            text: modelData[cb.textRole]
            color: Theme.t.text
            font: cb.font
            elide: Text.ElideRight
            verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle { color: highlighted ? Theme.t.accentSoft : Theme.t.surface }
    }
    popup.background: Rectangle {
        color: Theme.t.surface
        border.color: Theme.t.border
        radius: 8
    }
}
