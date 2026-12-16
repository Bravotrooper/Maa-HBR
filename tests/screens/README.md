# Saved EN screens for recognition replay

`python tools/en_replay.py --table tests/screens/replay.json` checks that each node
still recognises what it should — and still rejects what it must reject — on these
screens. The `*.png` files are gitignored: they are full captures of the game, and
re-capturing is cheaper than shipping them.

To add one:

1. Put the game on the screen, client size 1280x720 (the runner's watchdog does this).
2. Save a frame as `tests/screens/<name>.png` (720p short side, no scaling).
3. Add an entry to `replay.json` with the nodes that must match and must not match.
4. Run the table; every line prints the box and text it actually found.

`GetGift` is the reason negatives are in the table: on `giftbox_empty.png` the gift box
with nothing to claim still draws `Claim All` (grey), OCR still reads the label, and
the node must refuse it anyway — otherwise it clicks a dead pill forever.
`giftbox_full.png` is its positive twin: same node, same roi, enabled pink pill, hits.
