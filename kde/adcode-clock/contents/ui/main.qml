import QtQuick
import QtQuick.Layouts
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root

    property date now: new Date()

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    Timer {
        interval: 1000
        running: true
        repeat: true
        onTriggered: root.now = new Date()
    }

    fullRepresentation: ColumnLayout {
        spacing: 0
        Layout.minimumWidth: 480
        Layout.minimumHeight: 240

        Text {
            text: Qt.formatTime(root.now, "HH:mm")
            color: "white"
            font.pixelSize: 150
            font.weight: Font.ExtraLight
            font.letterSpacing: -4
            style: Text.Raised
            styleColor: "#60000000"
        }
        Text {
            text: Qt.formatDate(root.now, "dddd d MMMM")
            color: "#e7e9ee"
            font.pixelSize: 28
            font.weight: Font.Medium
            Layout.leftMargin: 8
        }
        Item { Layout.fillHeight: true }
    }
}
