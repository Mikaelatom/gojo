# Side-view walk, run and jump cycles

Everything here was learned the hard way: each rule below fixes something a user saw and
rejected. Follow all of them.

## Hard rules

1. **Layering never changes.** Draw in this order in *every* frame:
   back leg → back foot → body (torso, arms, tail…) → front leg → front foot.
   The back leg and foot are never drawn over the front leg, not even to show off a toe. If the
   back foot pops in front for one frame, the legs read as one spinning around the other.
2. **Hips nearly overlap in side view** (2–3px apart). If the hips are as far apart as in the
   front view (e.g. 7px), the legs cross into an X every time they swap, which again reads as
   spinning. Contact frames should make a clean upside-down V.
3. **Each leg keeps its colours.** A two-tone/harlequin character has one light and one dark leg
   in every frame and every animation. Don't "darken the far leg" for depth if that erases the
   design's colours — layering plus the outline already gives depth.
4. **Both feet are the same shoe**, same shape, same toe and decoration. The back one is only
   partly hidden where the front leg covers it, and only in the frames where it really is behind.
5. **Feet stay flat.** Raise a lifted foot 2–6px; don't rotate or bend the foot. Tilted
   heel-up shoes at this resolution look broken.
6. **Knees bend a little:** 1–2px forward, only on the lifting leg. A planted leg is straight.
   Big knee kinks read as a broken leg ("horror movie").
7. **Legs need length.** With 4px legs, nothing reads but the shoes. About 10–12px legs on a ~60px
   character gives a readable cycle. If the legs are too short, say so and offer to lengthen them
   (it changes the look, so update the turnaround too).
8. **Positions must flow.** Treat the planted foot as sliding back a steady few px per frame, and
   the swinging foot as moving forward through the air. Never let a foot teleport from front to
   back between two frames. Define one foot's positions for the whole cycle and run the other foot
   half a cycle behind it, so the two are always mirror images in time.

## Walk: 8 frames at ~10 fps

The standard poses are contact → down → passing → up, then the same with the legs swapped.

Pose table for the near foot (p = ankle x relative to the body centre, lift = px off the ground);
the far foot uses the entry 4 frames later:

| frame | pose    | near (p, lift) | body dy |
|-------|---------|----------------|---------|
| 0     | contact | (+8, 0)        | +1 (low) |
| 1     | down    | (+5, 0)        | +1      |
| 2     | passing | (+1, 0)        | 0 (high) |
| 3     | up      | (−3, 0)        | 0       |
| 4     | contact | (−8, 0)        | +1      |
| 5     | down    | (−5, 1)        | +1      |
| 6     | passing | (0, 3)         | 0       |
| 7     | up      | (+4, 2)        | 0       |

- Head and body are highest at passing and lowest when the legs are spread.
- Swing the arm opposite the near leg (a couple of px at the hand).
- In the passing frames the lifted back foot tucks partly behind the planted front leg. That's correct.

## Run: 6 frames at ~12 fps

Near foot: (+9,0) contact, (+2,0) down, (−6,2) push-off, (−2,5) knee up, (+4,4) reach,
(+9,2) about to land. The far foot runs 3 frames behind. Lean the head/torso 1px forward,
dip the body 1px on the down frames, and use a bigger arm swing.

## Jump: 6 frames at ~10 fps, played once

Crouch (body +2–3px, both knees bent forward) → launch (legs straight) → rise (feet tucked up
5–7px) → apex (tucked most) → fall (legs reaching down) → land (squash like the crouch).
Keep the jump **in place**. The game engine moves the character up and down; a sprite that rises
inside its own frame gets clipped by the canvas and fights the engine.

## Implementation notes

- Build frames in code. Copy the base sprite's body (everything above the hips) into each frame,
  shifted by the body bob. Redraw the legs per frame as a 3px-wide line hip → knee → ankle and the
  shoe at the ankle, then auto-outline.
- When a front part is drawn, paint K on its neighbours where it touches something already drawn,
  so it separates from the part behind it. Skip that against its own limb (shoe vs its own leg),
  or a dark line cuts the foot off the leg.
- Render each animation for both facing directions. For an asymmetric character, build the
  left-facing frames from the left-side sprite, not by mirroring the right-facing frames (see
  Turnarounds in SKILL.md).
- Review the sheet zoomed on the legs, frame by frame, in both directions, and look specifically
  for: a back foot drawn over the front leg, crossing legs, a frame where a foot jumps, a missing
  colour, a missing toe.
