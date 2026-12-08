# Mariscope design system

## Direction

Mariscope uses a calm, dense operator interface. The map and evidence take priority over decoration. Surfaces are flat with a 1px border; colour is reserved for the brand and operational status.

## Tokens

The final light and dark tokens live at the top of [`src/styles.css`](./src/styles.css). Light uses `#F7F8FA`, `#FFFFFF`, `#F1F3F6`, `#E3E7ED`, `#0F1720`, `#5B6675`, and `#0B6E99`. Dark uses `#0B0F14`, `#121820`, `#18202A`, `#263140`, `#E8ECF1`, `#9AA6B5`, and `#38A9D6`. Status colours are always paired with an icon and label.

## Layout and type

The app shell uses a 56px collapsed rail, 240px expanded sidebar, and 48px top bar. Controls use 4–8px spacing and 5–8px corner radii. Body text starts at 11–14px for the dense data views; IDs, coordinates, and timestamps use a mono fallback with tabular numerals.

## Writing

Use sentence case and short, factual labels. Buttons start with verbs. “Detection confidence” is a model score. A risk score prioritises review and is not a conclusion about activity. Synthetic data is always labelled.

## Map

The current map is a deterministic prototype surface. A production MapLibre style URL must come from `VITE_MAP_STYLE_URL`, with provider attribution visible in the map overlay. Markers use rings and semantic colours rather than decorative pins.

## Brand

The selected mark is [`brand/mark.svg`](./brand/mark.svg). Alternate concepts are retained in the same folder for future brand review.
