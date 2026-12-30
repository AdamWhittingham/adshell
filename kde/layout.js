// Plasma desktop script, run by kde/install: a pill with the launcher and
// workspaces at the top left, a status pill at the top right, a dock at the bottom, a clock on the main screen and system readings at the
// bottom of a portrait screen. Replaces all panels.
panels().forEach(p => p.remove())

const workspaces = new Panel
workspaces.location = "top"
workspaces.height = 34
workspaces.floating = true
workspaces.alignment = "left"
workspaces.lengthMode = "fit"
workspaces.opacity = "translucent"
workspaces.addWidget("org.kde.plasma.kickoff") // also opens on the Meta key
workspaces.addWidget("org.adcode.workspaces")

const pill = new Panel
pill.location = "top"
pill.height = 34
pill.floating = true
pill.alignment = "right"
pill.lengthMode = "fit"
pill.opacity = "translucent"
pill.addWidget("org.kde.plasma.systemtray")
const time = pill.addWidget("org.kde.plasma.digitalclock")
time.currentConfigGroup = ["Appearance"]
time.writeConfig("showDate", false)

const dock = new Panel
dock.location = "bottom"
dock.height = 64
dock.floating = true
dock.alignment = "center"
dock.lengthMode = "fit"
dock.hiding = "dodgewindows"
dock.opacity = "translucent"
const tasks = dock.addWidget("org.kde.plasma.icontasks")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", [
  "applications:systemsettings.desktop",
  "preferred://filemanager",
  "preferred://browser",
  "applications:com.mitchellh.ghostty.desktop",
  "applications:steam.desktop"
])

desktops().forEach(d => d.widgets("org.adcode.clock").forEach(w => w.remove()))
desktops().filter(d => d.screen === 0).forEach(d =>
  d.addWidget("org.adcode.clock", 96, 80, 560, 272))

desktops().forEach(d => d.widgets("org.adcode.stats").forEach(w => w.remove()))
desktops().filter(d => d.screen >= 0).forEach(d => {
  const g = screenGeometry(d.screen)
  if (g.height > g.width)
    d.addWidget("org.adcode.stats", (g.width - 880) / 2, g.height - 176, 880, 80)
})
