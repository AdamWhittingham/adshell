import QtQuick
import QtQuick.Layouts
import org.kde.ksysguard.sensors as Sensors
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage" }
    Sensors.Sensor { id: memory; sensorId: "memory/physical/usedPercent" }
    Sensors.Sensor { id: download; sensorId: "network/all/download" }
    Sensors.Sensor { id: upload; sensorId: "network/all/upload" }

    component Reading: RowLayout {
        property alias label: name.text
        property alias value: reading.text
        spacing: 10

        Text { id: name; color: "#8b92a3"; font.pixelSize: 15 }
        Text { id: reading; color: "#e7e9ee"; font.pixelSize: 15 }
    }

    fullRepresentation: Item {
        Layout.minimumWidth: 840
        Layout.minimumHeight: 48

        RowLayout {
            anchors.centerIn: parent
            spacing: 56

            Reading { label: "CPU"; value: cpu.formattedValue }
            Reading { label: "Memory"; value: memory.formattedValue }
            Reading { label: "Network"; value: "↓ " + download.formattedValue + "   ↑ " + upload.formattedValue }
        }
    }
}
