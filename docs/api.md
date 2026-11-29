# MythicUI API

`import "mythic/mythic"` gives everything below. A frame function declares the UI each frame and widgets return true when the user changed them.

## App

| Function | What it does |
|----------|--------------|
| `mythic_run(desc: MythicAppDesc, frame_cb: fn(MythicUi*, rawptr) -> void, ud: rawptr) -> int32` | Opens a window and runs `frame_cb` until it closes; returns the exit code. |
| `mythic_quit(ui)` | Ends the loop after this frame. |
| `mythic_renderer(ui) -> int32` | `MYTHIC_RENDERER_GL` or `MYTHIC_RENDERER_CPU`. |
| `mythic_frame_ms(ui) -> float32` | Milliseconds the last drawn frame took. |
| `mythic_set_theme(ui, t: MythicTheme)` | Switches the base theme. |

`MYTHIC_RENDERER=cpu` or `gl` in the environment, or `renderer: MYTHIC_RENDERER_CPU` in the app description, picks the renderer. GL is the default when it works.

## Layout

| Function | What it does |
|----------|--------------|
| `mythic_column_begin(ui, b: MythicBox)`, `mythic_row_begin(ui, b)` | Open a vertical or horizontal container; close it with `mythic_end(ui)`. |
| `mythic_card_begin(ui, b)` | A card container; close with `mythic_end`. |
| `mythic_spacer(ui)` | A growing gap on the main axis. |
| `mythic_pad(all: float32) -> MythicInsets`, `mythic_grow() -> MythicSize`, `mythic_fixed(v: float32) -> MythicSize` | Box fields. |
| `mythic_push_id_int(ui, i: int64)`, `mythic_pop_id(ui)` | Scope IDs for widgets with the same label, such as list rows. |
| `mythic_last(ui) -> MythicResp` | The response of the last item, for example `.submitted`. |

## Widgets

| Function | What it does |
|----------|--------------|
| `mythic_label(ui, s: string)`, `mythic_heading(ui, s)` | Text. |
| `mythic_button(ui, label: string) -> bool` | True when clicked. |
| `mythic_checkbox(ui, label, v: bool*) -> bool`, `mythic_switch(ui, label, v: bool*) -> bool` | Toggles. |
| `mythic_radio(ui, label, current: int32*, value: int32) -> bool` | A radio button of the group bound to `current`. |
| `mythic_slider(ui, label, v: float32*, min, max) -> bool` | A slider. |
| `mythic_progress(ui, value: float32)` | A progress bar from 0 to 1; a negative value is indeterminate. |
| `mythic_separator(ui)` | A hairline. |
| `mythic_text_input(ui, label, buf: MythicTextBuf*) -> bool` | A single-line input editing a buffer your app owns (a zeroed one is empty). `mythic_text_input_ex` adds options such as `placeholder`. |
| `mythic_tabs(ui, id_label, labels: string[], selected: int32*) -> bool` | Underline tabs. |
| `mythic_tooltip(ui, text: string) -> bool` | A tooltip for the item declared just before it. |
| `mythic_scroll_begin(ui, id_label, b)` | A scroll view; close with `mythic_end`. |
| `mythic_list_begin(ui, id_label, b)` | A list of `mythic_list_item(ui, label, selected) -> bool` rows; close with `mythic_end`. |
| `mythic_list_visible_range(ui, row_h: float32, count: int64, first: int64*, last: int64*)` | The rows in view; declare only those. |

```mettle
mythic_list_begin(ui, "files", { width: mythic_grow(), height: mythic_grow() });
  var first: int64 = 0; var last: int64 = 0;
  mythic_list_visible_range(ui, 32, app->count, &first, &last);
  for i: int64 in first..last {
    mythic_push_id_int(ui, i);
    if (mythic_list_item(ui, app->names[i], i == app->selected)) { app->selected = i; }
    mythic_pop_id(ui);
  }
mythic_end(ui);
```

## Fonts

Geist Serif is the body font, Geist Sans the label font, JetBrains Mono the monospace, all built in. `mythic_theme(ui)->type.mono.font = MYTHIC_FONT_MONO_ALT;` picks IBM Plex Mono instead.
