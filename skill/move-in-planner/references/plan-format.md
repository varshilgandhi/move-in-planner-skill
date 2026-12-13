# plan.json format (for render_layout.py)

Units are centimetres. Coordinates start at the room's top-left corner as seen in the sketch, with north at the top if known.
`x` runs left to right, `y` top to bottom. `w` is the width along x, `d` the depth along y. Rotate an item by swapping w and d.

```json
{
  "title": "Shah family - new home plan",
  "subtitle": "3BHK, Bopal - move-in 14 Jan 2027",
  "north_known": true,
  "budget": 30000,
  "three_months": ["Nothing lives on the dining table", "Shoes go in the cabinet, always"],
  "big_moves": ["Sofa on the long wall facing the window", "..."],
  "rooms": [
    {
      "name": "Living room",
      "w": 420, "d": 360, "measured": true,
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
  "add":     [{"item": "Rug 5x8 ft", "room": "Living", "why": "joins the sofa group", "price": "Rs 3-8k", "cost_min": 3000, "cost_max": 8000, "priority": 1}],
  "steps":   ["Day 1: pooja corner, kitchen basics, beds made", "..."],
  "first_night_box": ["Medicines", "Chargers", "..."]
}
```

Item fields:
- `status`: `keep` (from the old home), `add` (new), `storage` (closed storage unit), `builtin` (already in the new home).
- `on_wall: true`: wall-mounted (TV, art, shelf). It is not checked for overlap with the floor items.
- `stack_ok: true`: rugs and things that sit under other items.
- `touch_ok: true`: things placed close on purpose, so no walkway check (a bedside table next to the bed, a coffee table about 45 cm from the sofa, a chair at a desk).
- `walk: true`: put this on big pieces people walk between. The script then warns when the gap is under 75 cm.
- `note`: shown next to the item. Start with `~` for sizes that were only estimated.

Plan fields:
- `north_known`: print "N ↑" on the sketches only when true.
- `budget`: plus each add item's `cost_min`/`cost_max`, the page shows the total and warns when it goes over.
- Room `measured: true`: size from a tape or the floor plan. If any room isn't measured, the page is marked "draft layout".
- Item `rotate: 90`: turns the item (width and depth swap).
- Door `type: "opening"`: an open side with no door, so no keep-clear square. Built-in items are never flagged for blocking a door.
- An L-shaped or open-plan space: split it into two or three rectangular rooms that share an `opening`.
- Walkway checks run between all big floor items (about 0.5 m² or more) and anything marked `walk`.

Each door gets a dashed 90 cm "keep clear" square. Any floor item inside it is flagged.
A room with no `w`/`d` (size unknown) gets lists only, no sketch.
