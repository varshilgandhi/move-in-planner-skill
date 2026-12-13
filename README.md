# move-in-planner

A Claude Code skill for shifting home. Record a video of your **old home** (everything you own) and of
your **new, empty home**. Claude works out where each thing should go, what to keep in closed storage,
what to let go (gently), and the few things worth buying, so the new home looks calm, spacious and
expensive, mostly with what you already have. It also draws a to-scale sketch of every room that
catches what won't fit before moving day.

It was built for a friend who was shifting house with a full home of old things and an empty new flat.

## Why

AI interior apps restyle one room and fill it with new things to buy. None of them start from **what you
already own**. Moving is also one of the most stressful things families do, and half of the stress is
deciding about old things. This skill handles both. It plans with your own furniture, and it treats
your belongings with respect: the owner decides, take a photo before you donate, sentimental things last.

## How it works

1. **Reads your videos** (or photos, or the builder's floor plan). It pulls the key frames with ffmpeg and makes an inventory of what you own and a map of the new rooms.
2. **Asks up to 7 short questions** it can't answer from the video: who lives there, budget (zero is fine), must-keep items, Vastu yes/no, move-in date, and the 3-4 measurements that decide fit.
3. **Writes the plan**: the big moves, then room by room (where each item goes, the focal point, lighting, storage), what to let go and how, a short ranked list of things to add with prices, the setup order, and a first-night box.
4. **Draws the sketch**: one HTML page with every room to scale. It flags items that overlap, block a door or leave a walkway under 75 cm.
5. **Optional picture** of the finished room if you have an image tool, or a ready prompt to paste into ChatGPT or Gemini with a frame of your empty room.

![sample](examples/sample-2bhk-plan.png)

See [`examples/sample-2bhk-plan.html`](examples/sample-2bhk-plan.html) for a full sample plan.

## Install

You need [Claude Code](https://claude.com/claude-code), Python 3 and ffmpeg.

```sh
git clone https://github.com/varshilgandhi/move-in-planner-skill
cp -r move-in-planner-skill/skill/move-in-planner ~/.claude/skills/
```
ffmpeg: `brew install ffmpeg` (Mac) · `sudo apt install ffmpeg` (Ubuntu) · `winget install ffmpeg` (Windows).

## Use it

Put both videos in one folder, open Claude Code in that folder, and type:

```
/move-in-planner We are shifting home. old-home.mp4 is our current home with all our things,
new-home.mp4 is the new flat (empty). Plan where everything goes so it looks calm, clean and
premium. Ask me whatever you need first.
```

Any language works. Only one video, of the home you live in now? Ask it to re-arrange that home instead.

**How to film:** walk slowly room by room, phone sideways at chest height, turn slowly to show all four
walls, open wardrobes and kitchen cabinets for a second. 1-3 minutes per home. Say each room's name
as you enter. The builder's floor plan helps a lot with sizes.

## Try the sketch alone

```sh
python3 skill/move-in-planner/scripts/render_layout.py examples/sample-2bhk-plan.json -o plan.html
```

## Known limits

- Sizes read from a phone video are estimates. The skill asks for the few measurements that decide fit and marks everything else `~`.
- The sketch is a top-down plan, not a 3D render.
- Design rules lean toward Indian homes (pooja corner, steel almirahs, lofts, Vastu as an option), but they work anywhere.
- Your videos stay on your computer. The skill never uploads them.

MIT licensed.
