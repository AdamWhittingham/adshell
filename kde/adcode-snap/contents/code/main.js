// Meta+arrow snaps the active window to that side of the screen. Press the
// same arrow again to change the size: a half, a third, then two thirds.
const SIZES = [1 / 2, 1 / 3, 2 / 3];
const TOLERANCE = 2; // pixels

const lastSnaps = new Map(); // window id -> { side, step }

const near = (a, b) => Math.abs(a - b) <= TOLERANCE;

// True if the window touches the side, but does not fill the screen
function isOnSide(frame, area, side) {
  if (near(frame.width, area.width) && near(frame.height, area.height)) return false;
  switch (side) {
    case "Left": return near(frame.x, area.x);
    case "Right": return near(frame.x + frame.width, area.x + area.width);
    case "Top": return near(frame.y, area.y);
    case "Bottom": return near(frame.y + frame.height, area.y + area.height);
  }
}

function snap(side) {
  const win = workspace.activeWindow;
  if (!win || !win.normalWindow || win.fullScreen || !win.moveable || !win.resizeable) return;

  const id = String(win.internalId);
  const area = workspace.clientArea(KWin.MaximizeArea, win);
  const last = lastSnaps.get(id);
  const repeated = last && last.side === side && isOnSide(win.frameGeometry, area, side);
  const step = repeated ? (last.step + 1) % SIZES.length : 0;
  lastSnaps.set(id, { side, step });

  const horizontal = side === "Left" || side === "Right";
  // Some apps have a minimum size, which can be more than a third
  const width = horizontal ? Math.max(Math.round(area.width * SIZES[step]), win.minSize.width) : area.width;
  const height = horizontal ? area.height : Math.max(Math.round(area.height * SIZES[step]), win.minSize.height);

  if (win.tile) win.tile.unmanage(win);
  win.setMaximize(false, false);
  win.frameGeometry = {
    x: side === "Right" ? area.x + area.width - width : area.x,
    y: side === "Bottom" ? area.y + area.height - height : area.y,
    width,
    height,
  };
}

workspace.windowRemoved.connect(win => lastSnaps.delete(String(win.internalId)));

for (const [side, key] of [["Left", "Left"], ["Right", "Right"], ["Top", "Up"], ["Bottom", "Down"]]) {
  registerShortcut(`Adcode Snap ${side}`, `Snap Window to the ${side} (Half, Third, Two Thirds)`,
                   `Meta+${key}`, () => snap(side));
}
