# Reference clip: animation and transition system

Source: a 29 s, 9:16 pixel-art explainer of how a cut heals, with chiptune music. There are **no hard cuts until the end card**. The whole piece is one virtual camera moving over a few large pixel-art "worlds".

## 1. Scene structure (worlds)
| Time | World | Role |
|---|---|---|
| 0.0–2.4 s | Hand on a teal grid, knife cuts | Hook / opening shot |
| 2.4–3.6 s | Skin-texture close-ups (cut line → blood drop) | Zoom-through bridge |
| 3.6–22.0 s | Skin cross-section (epidermis / dermis / fat), dark sky above | Main explainer "map" |
| 22.0–24.5 s | Skin texture → hand again | Return path |
| 24.6–29 s | Dimmed, recoloured hand plus logo | End card (the only hard cut) |

## 2. Camera
- **Opening creep:** 0.5–2.0 s, about ×1.05 per 0.5 s, drifting up toward the cut. It reads as "look here".
- **Punch-in / zoom-through:** 2.1–3.1 s, ×1.5–1.7 per 0.5 s with ease-in. It dives into the cut and lands on more detailed close-ups of the same spot.
- **Inside the main map:** the camera never stops. It alternates slow push-ins (×1.02–1.06 per 0.5 s, 4–8 s and 12–14 s) with slow pull-outs and lateral drifts (×0.94–0.97 per 0.5 s, 8.6–11 s), always re-framing on whatever the current label points at.
- **Accent punches:** a single fast zoom (×1.57 at 14.1 s) marks the start of a new phase (keratinocytes).
- **Fast lateral push:** about −320 px in 0.5 s at 16.1 s moves to a neighbouring part of the map without a cut.
- **Big pull-out:** ×0.79–0.86 per 0.5 s at 18–20 s, followed by the vertical push at 22 s.
- **Ending:** ×0.74–0.88 per 0.5 s pulls back to the exact opening framing (23–25 s). Then the camera is locked, with frame diff about 0.

## 3. Transitions
1. **Zoom-through** (hand → texture): continuous zoom with ease-in, then a swap to a higher-detail world at matching scale.
2. **Push-up** (3.6 s): the new world slides in from the bottom and pushes the old one up. A thin light seam line marks the edge (the visible light line at the top of the cross-section at 3.5 s).
3. **Push-down** (22 s): the same move in reverse; the surface view drops in from the top.
4. **Hard cut** only into the end card.

## 4. Labels
- Small pixel/monospace font. **Line 1 in white** names the thing (FIBRIN, NEUTROPHIL), **line 2 in warm yellow** says what it does (CLOT NET, EATS GERMS).
- **Typewriter reveal**, character by character: line 1 first, then line 2.
- **Callout:** a thin 1 px light line runs from the label down to the target, ending in a small square/cross marker on the object.
- Labels are **anchored in the world**, so they move with the camera. They sit above the target in the dark area or over the tissue, with the left edge near the target.

## 5. Pacing
- One label at a time, each about **1.5–2 s** on screen; it is replaced, never faded.
- About **1 label per phase**, around 10 phases in 18 s: epidermis/dermis → platelets → fibrin → neutrophil → macrophage → fibroblast → capillaries → keratinocytes → cells divide → closed → scar tissue.
- Camera moves are timed so that each new label coincides with a re-frame.

## 6. Ending
Pull back to the opening shot → big outlined pixel title ("HEALED") typed in at the top → a hard cut to a dimmed, desaturated version of the opening frame with a pulsing, colour-cycling logo and handle, held for about 4 s.

---

# How the ATM video reuses this system
`build/make_atm_video.py` (Python + Pillow + ffmpeg, everything procedural):

| Reference element | ATM video |
|---|---|
| Hand + knife opening, slow creep | Bank street, hand holding a card, slow creep toward the ATM (0–2 s) |
| Zoom-through into the cut | Punch-in into the card slot → card close-up "جهّز بطاقتك" (2–4.8 s) |
| Push-up into the cross-section, light seam | Push-up into the full ATM front view (4.8 s) |
| Camera drifts / pans between labelled parts | Slot → screen → keypad → screen → punch-in "processing" → fast lateral push to slot → pull-out to dispenser → receipt |
| White + yellow two-line typewriter labels, callout + square marker | Same, in Arabic, right-aligned (RTL), with a translucent plate for readability |
| 8–10 labels, about 1.6 s each | 9 labels (card + 8 numbered steps), 1.3–2.3 s each |
| Push-down back, zoom out to the opening shot, big title | Push-down to the street, zoom out, «تمّ السحب بنجاح» |
| Dimmed end card, pulsing logo | Dimmed street, pulsing lock icon, PIN-safety warning |
| Chiptune | Procedural chiptune (C–Am–F–G) + SFX: key beeps, card whoosh, cash counter, receipt printer, typing blips |
