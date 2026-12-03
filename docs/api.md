# MythicUI API

`import "mythic/mythic"` gives you everything below. Your frame function declares the UI each frame, and a widget returns true when the user changed or clicked it.

## App

```mettle
fn mythic_run(
  desc: MythicAppDesc,
  mythic_frame_cb: fn(MythicUi*, rawptr) -> void,
  ud: rawptr
) -> int32
fn mythic_quit(ui: MythicUi*)
fn mythic_renderer(ui: MythicUi*) -> int32
fn mythic_frame_ms(ui: MythicUi*) -> float32
fn mythic_set_theme(ui: MythicUi*, t: MythicTheme)
```

`mythic_run` opens a window, calls your frame function until the window closes and returns the exit code. `mythic_quit` ends the loop after this frame. `mythic_renderer` returns `MYTHIC_RENDERER_GL` or `MYTHIC_RENDERER_CPU`, and `mythic_frame_ms` gives the milliseconds the last drawn frame took. `mythic_set_theme` switches the base theme, for example to `mythic_theme_dark()`.

GL draws when it works. To pick a renderer, set `renderer: MYTHIC_RENDERER_CPU` in the app description, or `MYTHIC_RENDERER=cpu` or `gl` in the environment.

## Layout

```mettle
fn mythic_column_begin(ui: MythicUi*, b: MythicBox)
fn mythic_row_begin(ui: MythicUi*, b: MythicBox)
fn mythic_card_begin(ui: MythicUi*, b: MythicBox)
fn mythic_end(ui: MythicUi*)
fn mythic_spacer(ui: MythicUi*)
fn mythic_pad(all: float32) -> MythicInsets
fn mythic_grow() -> MythicSize
fn mythic_fixed(v: float32) -> MythicSize
fn mythic_push_id_int(ui: MythicUi*, i: int64)
fn mythic_pop_id(ui: MythicUi*)
fn mythic_last(ui: MythicUi*) -> MythicResp
```

`mythic_column_begin` and `mythic_row_begin` open a vertical or horizontal container, and `mythic_card_begin` opens a card. Close each with `mythic_end`. `mythic_spacer` adds a gap that grows along the main axis. `mythic_pad`, `mythic_grow` and `mythic_fixed` fill the fields of a `MythicBox`.

Widgets with the same label, such as the rows of a list, each need an ID scope from `mythic_push_id_int` and `mythic_pop_id`. `mythic_last` returns the response of the item declared last, for example its `.submitted` flag.

## Widgets

```mettle
fn mythic_label(ui: MythicUi*, s: string)
fn mythic_heading(ui: MythicUi*, s: string)
fn mythic_button(ui: MythicUi*, label: string) -> bool
fn mythic_checkbox(ui: MythicUi*, label: string, v: bool*) -> bool
fn mythic_switch(ui: MythicUi*, label: string, v: bool*) -> bool
fn mythic_radio(ui: MythicUi*, label: string, current: int32*, value: int32) -> bool
fn mythic_slider(ui: MythicUi*, label: string, v: float32*, min: float32, max: float32) -> bool
fn mythic_progress(ui: MythicUi*, value: float32)
fn mythic_separator(ui: MythicUi*)
fn mythic_tabs(ui: MythicUi*, id_label: string, labels: string[], selected: int32*) -> bool
fn mythic_tooltip(ui: MythicUi*, text: string) -> bool
```

`mythic_label` and `mythic_heading` draw text. `mythic_button` returns true when clicked. Text after `##` in a label is part of the ID but not shown. `mythic_checkbox` and `mythic_switch` toggle `*v`. `mythic_radio` is one button of the group bound to `current` and sets it to `value`. `mythic_slider` moves `*v` between `min` and `max`. `mythic_progress` draws a bar from 0 to 1, and a value below 0 is indeterminate. `mythic_separator` draws a hairline. `mythic_tabs` draws underline tabs and returns true when the selection changed. `mythic_tooltip` goes right after the item it describes and returns true while the tooltip shows.

```mettle
fn mythic_text_input(ui: MythicUi*, label: string, buf: MythicTextBuf*) -> bool
fn mythic_text_input_ex(
  ui: MythicUi*,
  label: string,
  buf: MythicTextBuf*,
  o: MythicInputOpts
) -> bool
```

`mythic_text_input` edits one line of text in a buffer your app owns, and a zeroed buffer is empty. It returns true when the user changed the text, and `mythic_last(ui).submitted` is set on Enter. `mythic_text_input_ex` takes options such as `placeholder`, `icon`, `error` and `read_only`.

```mettle
fn mythic_scroll_begin(ui: MythicUi*, id_label: string, b: MythicBox)
fn mythic_list_begin(ui: MythicUi*, id_label: string, b: MythicBox)
fn mythic_list_item(ui: MythicUi*, label: string, selected: bool) -> bool
fn mythic_list_visible_range(
  ui: MythicUi*,
  row_h: float32,
  count: int64,
  first: int64*,
  last: int64*
)
```

`mythic_scroll_begin` opens a scroll view and `mythic_list_begin` opens a list. Close both with `mythic_end`. `mythic_list_item` adds a row and returns true when clicked. Call `mythic_list_visible_range` right after `mythic_list_begin` and declare only the rows from `first` up to `last`:

```mettle
mythic_list_begin(ui, "files", { width: mythic_grow(), height: mythic_grow() });
  var first: int64 = 0;
  var last: int64 = 0;
  mythic_list_visible_range(ui, 32, app->count, &first, &last);
  for i: int64 in first..last {
    mythic_push_id_int(ui, i);
    if (mythic_list_item(ui, app->names[i], i == app->selected)) { app->selected = i; }
    mythic_pop_id(ui);
  }
mythic_end(ui);
```

## Fonts

Geist Serif sets body text, Geist Sans sets labels, buttons and titles, and JetBrains Mono sets monospace text. All three are built in. To use IBM Plex Mono for monospace text, set `mythic_theme(ui)->type.mono.font = MYTHIC_FONT_MONO_ALT;`.
