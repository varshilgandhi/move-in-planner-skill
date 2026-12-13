# plan.json format (for render_layout.py)

Units are centimetres. Coordinates start at the room's top-left corner as seen in the sketch, with north at the top if known.
`x` runs left to right, `y` top to bottom. `w` is the width along x, `d` the depth along y. Rotate an item by swapping w and d.

```json
{
  "title": "Shah family - new home plan",
  "subtitle": "3BHK, Bopal - move-in 14 Jan 2027",
  "big_moves": ["Sofa on the long wall facing the window", "..."],
  "rooms": [
    {
      "name": "Living room",
      "w": 420, "d": 360,
      "idea": "Calm sitting room facing the balcony light; TV on the east wall.",
      "doors":   [{"wall": "S", "at": 30, "width": 100}],
      "windows": [{"wall": "N", "at": 120, "width": 180}],
      "items": [
        {"name": "3-seater sofa (old)", "x": 100, "y": 250, "w": 210, "d": 90, "status": "keep", "walk": true, "note": "~ measure length"},
        {"name": "Rug 5x8 ft", "x": 90, "y": 150, "w": 240, "d": 150, "status": "add", "stack_ok": true},
        {"name": "Wall art", "x": 150, "y": 0, "w": 120, "d": 4, "status": "add", "on_wall": true}
      ],
      "tips": ["Warm bulbs (2700K) only", "Nothing on the TV unit but one tray"]
    }
  ],
  "let_go":  [{"item": "Old plastic chairs (4)", "why": "4 dining chairs already come", "way": "Give to building watchman / donate", "who_decides": "Papa"}],
  "add":     [{"item": "Rug 5x8 ft", "room": "Living", "why": "joins the sofa group", "price": "Rs 3-8k", "priority": 1}],
  "steps":   ["Day 1: pooja corner, kitchen basics, beds made", "..."],
  "first_night_box": ["Medicines", "Chargers", "..."]
}
```

Item fields:
- `status`: `keep` (from the old home), `add` (new), `storage` (closed storage unit), `builtin` (already in the new home).
- `on_wall: true`: wall-mounted (TV, art, shelf). It is not checked for overlap with the floor items.
- `stack_ok: true`: rugs and things that sit under other items.
- `touch_ok: true`: things meant to touch (bedside table next to the bed).
- `walk: true`: put this on big pieces people walk between. The script then warns when the gap is under 75 cm.
- `note`: shown next to the item. Start with `~` for sizes that were only estimated.

Each door gets a dashed 90 cm "keep clear" square. Any floor item inside it is flagged.
A room with no `w`/`d` (size unknown) gets lists only, no sketch.
