import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.taskmanager as TaskManager

PlasmoidItem {
    id: root

    preferredRepresentation: fullRepresentation

    TaskManager.VirtualDesktopInfo { id: desktops }

    function step(by) {
        const ids = desktops.desktopIds
        const next = ids.indexOf(desktops.currentDesktop) + by
        if (next >= 0 && next < ids.length)
            desktops.requestActivate(ids[next])
    }

    fullRepresentation: MouseArea {
        Layout.minimumWidth: dots.implicitWidth + 12
        Layout.preferredWidth: dots.implicitWidth + 12
        onWheel: wheel => root.step(wheel.angleDelta.y < 0 ? 1 : -1)

        Row {
            id: dots
            anchors.centerIn: parent

            Repeater {
                model: desktops.desktopIds

                // The click area is larger than the dot
                MouseArea {
                    required property var modelData
                    required property int index
                    readonly property bool current: modelData === desktops.currentDesktop

                    width: dot.width + 10
                    height: 24
                    onClicked: desktops.requestActivate(modelData)
                    Accessible.role: Accessible.Button
                    Accessible.name: desktops.desktopNames[index]

                    Rectangle {
                        id: dot
                        anchors.centerIn: parent
                        width: parent.current ? 22 : 8
                        height: 8
                        radius: 4
                        color: parent.current ? "#00e588" : "#5c6274"
                        Behavior on width { NumberAnimation { duration: 120 } }
                    }
                }
            }
        }
    }
}
