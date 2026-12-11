# Script format

A script is a JSON file that describes one page. Unknown settings and values are
refused with an error that lists the valid ones.

## Page

| Setting | Value |
| --- | --- |
| `panels` | **Required.** A list of one to four panels, in reading order |
| `title` | Read by screen readers and shown as a tooltip; not drawn on the page |
| `layout` | Optional. One of the layouts below |

| Layout | Panels | Arrangement |
| --- | --- | --- |
| `single` | 1 | One wide panel |
| `duo` | 2 | Two narrow panels side by side |
| `strip` | 3 | Three very narrow panels side by side |
| `splash` | 3 | One wide panel, then two narrow |
| `grid` | 4 | Two rows of two narrow panels |
| `story` | 4 | One wide panel, two narrow, one wide |

Without `layout`, the number of panels decides: `single`, `duo`, `splash` or
`story`.

## Panel

Everything is optional.

| Setting | Value |
| --- | --- |
| `scene` | `desk` (default), or `story`, where code flies off the screen and becomes comic panels |
| `view` | `wide` (default), or a close-up: `monitor`, `mug`, `window` |
| `caption` | The narrator's words, in a yellow box at the top left; up to three lines |
| `characters` | A list of up to three characters |
| `bubbles` | A list of bubbles, in the order they are read |

Use `story` only for tales about code or comics. Its flying panels look out of
place anywhere else. Close-ups make a page less repetitive. In `monitor` and
`window` close-ups, characters are shown from the waist up.

## Character

Each character can appear once per panel.

| Setting | Value |
| --- | --- |
| `name` | **Required.** `blot`, `folio` or `nit` |
| `pose` | `stand` (default), `wave`, `point`, `cheer`, `think`, `shrug`, `run`, `slump` |
| `expression` | `happy` (default), `calm`, `sad`, `angry`, `surprised`, `worried`, `smug`, `sleepy` |
| `at` | `left`, `center` or `right`. By default one character stands in the center, two stand left and right, and three fill all the places in the order listed |
| `facing` | `left` or `right`. By default characters at the right face left and the others face right |

In `wide` views the monitor is in the center and the mug is at the right, so
`left` and `right` usually look clearer than `center`.

## Bubble

| Setting | Value |
| --- | --- |
| `text` | **Required.** The words |
| `kind` | `speech` (default), `whisper`, `thought`, `shout` |
| `speaker` | A character in this panel, or `monitor`, `mug` or `moon`. Without it, the voice comes from outside the panel |
| `side` | `left`, `center` or `right`. Leave it out: a good place is found for you |

List the character on the left first when both talk. Then both bubbles fit next
to each other, because people read from left to right.

## Common errors

| Error | What to do |
| --- | --- |
| `bubble 1 does not fit` | Use fewer words, remove the panel's caption, or move the line to a wide panel |
| `the caption covers a character` | Shorten the caption, or move the character to the `right` |
| `layout 'grid' needs 4 panels` | Match the number of panels, or remove `layout` |
| `unknown speaker` | Add the character to that panel's `characters` |
