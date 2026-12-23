# MythicUI API

`import "mythic/mythic"` gives you everything below. Your frame function declares the UI each frame, and a widget returns true when the user changed or clicked it.

Give the functions and globals of your program names of two words, such as `draw_row`. Mettle reads an integer parameter of a library with the type of a function or global in your program that has the same name ([issue 421](https://github.com/suidvandiewereld/Mettle/issues/421)), and a function named `row` or `step` can meet one here.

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
fn mythic_set_theme(ui: MythicUi*, theme: MythicTheme)
fn mythic_set_title(ui: MythicUi*, title: string)
fn mythic_scale(ui: MythicUi*) -> float32
fn mythic_set_scale(ui: MythicUi*, scale: float32)
```

`mythic_run` opens a window, calls your frame function until the window closes and returns the exit code. `mythic_quit` ends the loop after this frame. `mythic_renderer` returns `MYTHIC_RENDERER_GL` or `MYTHIC_RENDERER_CPU`, and `mythic_frame_ms` gives the milliseconds the last drawn frame took. `mythic_set_theme` switches the base theme, for example to `mythic_theme_dark()`. `mythic_set_title` changes the title of the window and may be called every frame.

OpenGL draws when a graphics card does the work, and the CPU renderer otherwise. To pick a renderer, set `renderer: MYTHIC_RENDERER_CPU` in the app description, or `MYTHIC_RENDERER=cpu` or `gl` in the environment. The CPU renderer draws large changes with up to four threads, which sleep the rest of the time. `MYTHIC_THREADS=1` in the environment leaves it at one. Your frame function always runs on the thread that called `mythic_run`.

`mythic_scale` is the number of screen pixels per logical pixel. It comes from the monitor the window is on and changes when the window moves to a monitor of another density. The window then gets as many more or fewer pixels and shows the same, unless its window manager tiles it. On Linux it is 1 at up to about 120 dpi and grows in quarters up to 3. `Xft.dpi` in the X resources goes before the monitor, and `MYTHIC_SCALE` in the environment goes before both. `mythic_set_scale` sets it from the program, between 0.5 and 8, from the next frame on. The window keeps its size, so a larger scale shows less at once. With 0 the monitor decides again. It may be called every frame.

## Layout

```mettle
fn mythic_column_begin(ui: MythicUi*, box: MythicBox)
fn mythic_row_begin(ui: MythicUi*, box: MythicBox)
fn mythic_card_begin(ui: MythicUi*, box: MythicBox)
fn mythic_end(ui: MythicUi*)
fn mythic_spacer(ui: MythicUi*)
fn mythic_pad(all: float32) -> MythicInsets
fn mythic_grow() -> MythicSize
fn mythic_fixed(value: float32) -> MythicSize
fn mythic_push_id_int(ui: MythicUi*, row_number: int64)
fn mythic_pop_id(ui: MythicUi*)
fn mythic_last(ui: MythicUi*) -> MythicResp
```

`mythic_column_begin` and `mythic_row_begin` open a vertical or horizontal container, and `mythic_card_begin` opens a card. Close each with `mythic_end`. `mythic_spacer` adds a gap that grows along the main axis. `mythic_pad`, `mythic_grow` and `mythic_fixed` fill the fields of a `MythicBox`.

Widgets with the same label, such as the rows of a list, each need an ID scope from `mythic_push_id_int` and `mythic_pop_id`. `mythic_last` returns the response of the item declared last, for example its `.submitted` flag.

## Widgets

```mettle
fn mythic_label(ui: MythicUi*, text: string)
fn mythic_heading(ui: MythicUi*, text: string)
fn mythic_button(ui: MythicUi*, label: string) -> bool
fn mythic_checkbox(ui: MythicUi*, label: string, value: bool*) -> bool
fn mythic_switch(ui: MythicUi*, label: string, value: bool*) -> bool
fn mythic_radio(ui: MythicUi*, label: string, current: int32*, value: int32) -> bool
fn mythic_slider(ui: MythicUi*, label: string, value: float32*, min: float32, max: float32) -> bool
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
  options: MythicInputOpts
) -> bool
```

`mythic_text_input` edits one line of text in a buffer your app owns, and a zeroed buffer is empty. It returns true when the user changed the text, and `mythic_last(ui).submitted` is set on Enter. `mythic_text_input_ex` takes options such as `placeholder`, `icon`, `error` and `read_only`.

```mettle
fn mythic_text_area(ui: MythicUi*, label: string, buf: MythicTextBuf*) -> bool
fn mythic_text_area_ex(
  ui: MythicUi*,
  label: string,
  buf: MythicTextBuf*,
  options: MythicAreaOpts
) -> bool
```

`mythic_text_area` is a text input with several lines for messages and notes. It wraps words at its width and scrolls when the text does not fit. Enter starts a line, and Ctrl+Enter sets `mythic_last(ui).submitted`. `MythicAreaOpts` has these fields beside `placeholder`, `size`, `width`, `error` and `read_only`:

- `rows` is the number of rows it shows, 3 unless you set it.
- `max_rows` lets it grow with the text up to that many. With `rows` 1 it starts as high as a text input.
- `height` replaces both, for example `mythic_grow()` for a pane of notes.
- `enter_submits` is for a chat: Enter submits and Shift+Enter starts a line.

Each change lays out the whole text again, so it suits pages of text and not files of a megabyte.

```mettle
fn mythic_number(ui: MythicUi*, label: string, value: float32*, min: float32, max: float32) -> bool
fn mythic_number_int(ui: MythicUi*, label: string, value: int32*, options: MythicNumberOpts) -> bool
fn mythic_number_ex(
  ui: MythicUi*,
  label: string,
  value: float32*,
  options: MythicNumberOpts
) -> bool
```

A number to type or to step: with the small buttons in the field, with Up and Down, and with the wheel while the field has the focus and the pointer is over it. Shift takes ten steps at once. A typed number counts on Enter, when the focus leaves and when the window closes, and that is when the call returns true. Escape brings the old value back, and so does text that is no number. `MythicNumberOpts` holds `min`, `max`, `step` (1 unless you set it), `decimals`, `unit`, `size` and `width`. The `unit` stands behind the number, and the user may type it too. With `min` and `max` both 0 there are no limits, and with `max` below `min` there is no upper one.

```mettle
fn mythic_scroll_begin(ui: MythicUi*, id_label: string, box: MythicBox)
fn mythic_list_begin(ui: MythicUi*, id_label: string, box: MythicBox)
fn mythic_list_item(ui: MythicUi*, label: string, selected: bool) -> bool
fn mythic_list_item_ex(
  ui: MythicUi*,
  label: string,
  selected: bool,
  options: MythicListItemOpts
) -> bool
fn mythic_list_visible_range(
  ui: MythicUi*,
  row_h: float32,
  count: int64,
  first: int64*,
  last: int64*
)
```

`mythic_scroll_begin` opens a scroll view and `mythic_list_begin` opens a list. Close both with `mythic_end`. `mythic_list_item` adds a row and returns true when clicked. `mythic_list_item_ex` takes an `icon` and a `text`, which is shown as it is while the label only makes the ID. Call `mythic_list_visible_range` right after `mythic_list_begin` and declare only the rows from `first` up to `last`:

```mettle
mythic_list_begin(ui, "files", { width: mythic_grow(), height: mythic_grow() });
  var first: int64 = 0;
  var last: int64 = 0;
  mythic_list_visible_range(ui, 32, app->count, &first, &last);

  for i: int64 in first..last {
    mythic_push_id_int(ui, i);

    if (mythic_list_item(ui, app->names[i], i == app->selected)) {
      app->selected = i;
    }

    mythic_pop_id(ui);
  }

mythic_end(ui);
```

## Icons

```mettle
fn mythic_icon(ui: MythicUi*, icon: int32, size: float32, color: uint32)
fn mythic_paint_icon(painter: MythicPainter*, icon: int32, rect: MythicRect, color: uint32, draw: float32)
fn mythic_icon_add(shape: string) -> int32
```

`mythic_icon` shows an icon in a box of its own, 16 px wide with size 0 and in the color of secondary text with color 0. Buttons, inputs, list rows and menu rows take the same numbers as `icon`. `mythic_paint_icon` draws one in a custom node, with 1 for `draw`. The names begin with `MYTHIC_ICON_`:

`CHECK`, `INDETERMINATE`, `CHEVRON_DOWN`, `CHEVRON_UP`, `CHEVRON_LEFT`, `CHEVRON_RIGHT`, `CLOSE`, `PLUS`, `MINUS`, `SEARCH`, `INFO`, `WARNING`, `ARROW_RIGHT`, `MENU`, `FOLDER`, `FILE`, `RUN`, `CONTINUE`, `PAUSE`, `STOP`, `RESTART`, `STEP_OVER`, `STEP_INTO`, `STEP_OUT`, `BUILD`, `DOT`, `RING`, `BUG`, `PROCESSOR`, `MEMORY`, `CLOCK`, `CHART`, `TERMINAL`, `SAVE`, `UNDO`, `REDO`, `CUT`, `COPY`, `PASTE`, `TRASH`, `EDIT`, `SETTINGS`, `REFRESH`, `BRANCH`, `SPLIT_RIGHT`, `SPLIT_DOWN`, `WINDOW`, `OPEN_OUTSIDE`, `MORE`, `GRIP`, `ARROW_LEFT`, `ARROW_UP`, `ARROW_DOWN`, `DOWNLOAD`, `UPLOAD`, `FILTER`, `LIST`, `FOLDER_OPEN`, `IMAGE`, `COMMENT`, `BOOK`, `HELP`, `ERROR`, `SUCCESS`, `EYE`, `LOCK`, `PIN`, `STAR`, `HOME`, `USER`, `SUN`, `MOON`, `FOLD_OPEN`, `FOLD_CLOSED`.

`mythic_icon_add` makes an icon of your own and returns its number, which works everywhere the others do. Call it once per icon, before the first frame. The shape is a text of letters and numbers on a grid of 16 by 16, drawn with a line 1.5 wide:

- `M x y` starts a line, `L x y` goes on to a point, `H x` and `V y` go on across and down
- `A x y r from to` goes on along a circle around a point, in degrees, clockwise from the right
- `Z` closes the line, `F` closes and fills it
- `R x y w h` is a rectangle, `O x y r` a circle and `D x y r` a filled circle

```mettle
app->kiln = mythic_icon_add("R2.5 6 11 7.5 M5 6 V2.5 H8 V6 D8 9.75 1.5");
```

## Settings pages

```mettle
fn mythic_setting_section(ui: MythicUi*, title: string)
fn mythic_setting_begin(ui: MythicUi*, label: string, note: string)
fn mythic_setting_reset(ui: MythicUi*, label: string, changed: bool) -> bool
```

`mythic_setting_begin` opens a row with a label, a quieter `note` under it (or `""`) and a column of 240 px for the control at the right edge. Declare the control next and close the row with `mythic_end`. Selects, sliders, number fields and text inputs fill the column, and other controls stand at its right edge. A row narrower than 480 px puts the control under the words. A click on the label or the note reaches a switch or checkbox in the row.

The label is the row's ID scope, so its control can have a short label of its own that starts with `##`. `mythic_setting_reset` goes after the control. While `changed` is true it shows a small button behind the label, and it returns true when the user clicks that, which is where you put the default back. `mythic_setting_section` puts a title over the rows that follow. The rows bring their own space, so give their column no `gap`.

```mettle
mythic_column_begin(ui, { width: { mode: MYTHIC_GROW, value: 1, max: 720 }, pad: mythic_pad(24) });
  mythic_setting_section(ui, "Text");
  mythic_setting_begin(ui, "Font size", "");
    mythic_number_int(ui, "##size", &app->size, { min: 8, max: 72, unit: "px" });

    if (mythic_setting_reset(ui, "Reset to 14 px", app->size != 14)) {
      app->size = 14;
    }

  mythic_end(ui);
  mythic_setting_begin(ui, "Ligatures", "Joins pairs such as -> into one sign.");
    mythic_switch(ui, "##on", &app->ligatures);
  mythic_end(ui);
mythic_end(ui);
```

## Document tabs

```mettle
fn mythic_doc_tabs(
  ui: MythicUi*,
  id_label: string,
  tabs: MythicDocTab*,
  tab_count: int32,
  selected: int32*
) -> MythicDocTabsEvent
```

A strip of tabs for open files. A [dock](#docking) has such strips built in. Your app owns the list: each `MythicDocTab` has an `id` of its own, a `label` and `changed`, which shows a dot until the file is saved. Tabs that do not fit scroll with the wheel, and the selected one comes into view. A button at the end lists them all. A label that is cut shows in full in a tooltip.

The result tells what the user did. `selected` is true when `*selected` changed. `close` is the tab to close, or -1: the user clicked its cross, middle-clicked it or pressed Delete. `from` and `to` ask you to move a tab to a new place in your list, or are -1. `*selected` already fits the list after the move. `menu` and `twice` are the tab that was right clicked or double-clicked, or -1.

```mettle
var ev: MythicDocTabsEvent = mythic_doc_tabs(ui, "docs", &app->tabs[0], app->count, &app->current);

if (ev.close >= 0) {
  close_file(app, ev.close);
}

if (ev.from >= 0) {
  move_file(app, ev.from, ev.to);
}
```

## Popups and menus

```mettle
fn mythic_popup_open(ui: MythicUi*, id_label: string)
fn mythic_popup_open_at(ui: MythicUi*, id_label: string, point: MythicVec2)
fn mythic_popup_open_rect(ui: MythicUi*, id_label: string, rect: MythicRect)
fn mythic_popup_toggle(ui: MythicUi*, id_label: string)
fn mythic_popup_close(ui: MythicUi*, id_label: string)
fn mythic_popup_is_open(ui: MythicUi*, id_label: string) -> bool
fn mythic_popup_begin(ui: MythicUi*, id_label: string) -> bool
```

`mythic_popup_open` opens a popup under the last item, `mythic_popup_open_at` at a point and `mythic_popup_open_rect` under a rect, both in logical px. `mythic_popup_toggle` also closes it. Call `mythic_popup_begin` every frame, in the same ID scope. While it returns true, declare the content and close it with `mythic_end`.

A popup moves to stay inside the window and takes the focus, which goes back when it closes. A press outside closes it and does not reach the page. Escape closes the top popup, and Tab stays inside. While a popup has the keyboard, `mythic_key_pressed` returns false outside it.

```mettle
fn mythic_menubar_begin(ui: MythicUi*)
fn mythic_menu_begin(ui: MythicUi*, label: string) -> bool
fn mythic_menu_popup_begin(ui: MythicUi*, id_label: string) -> bool
fn mythic_context_menu_begin(ui: MythicUi*, id_label: string) -> bool
fn mythic_menu_item(ui: MythicUi*, label: string, shortcut: string, icon: int32) -> bool
fn mythic_menu_separator(ui: MythicUi*)
```

`mythic_menubar_begin` opens a menu bar, and Alt or F10 moves the focus there. `mythic_menu_begin` adds a menu to the bar, or a submenu inside a menu. `mythic_menu_popup_begin` is a menu that the `mythic_popup_open` calls open. `mythic_context_menu_begin` goes right after an item and opens on a right click there. Close the bar, and each menu that returns true, with `mythic_end`.

`mythic_menu_item` returns true when the user chooses the row, and its menus close. The app handles the `shortcut` key itself. `icon` is a `MYTHIC_ICON_*` value or 0. Rows between `mythic_disabled_begin(ui, true)` and `mythic_disabled_end(ui)` cannot be chosen. In an open menu the arrows, Home, End and typed letters move, and Enter and Space choose.

```mettle
fn mythic_select(
  ui: MythicUi*,
  label: string,
  items: string[],
  count: int32,
  selected: int32*
) -> bool
fn mythic_select_ex(
  ui: MythicUi*,
  label: string,
  items: string[],
  count: int32,
  selected: int32*,
  options: MythicSelectOpts
) -> bool
```

`mythic_select` shows `items[*selected]` and opens a list of the first `count` items. It returns true when the user changed `*selected`. `mythic_select_ex` takes the options `size`, `width`, `max_height` of the open list and `placeholder`, which shows while `*selected` is out of range.

```mettle
fn mythic_dialog_begin(ui: MythicUi*, title: string, open: bool*) -> bool
fn mythic_dialog_buttons_begin(ui: MythicUi*)
fn mythic_dialog_default(ui: MythicUi*)
fn mythic_dialog_cancelled(ui: MythicUi*) -> bool
```

`mythic_dialog_begin` shows a dialog while `*open` is true, and the page under it gets no input. It also returns true while the dialog fades out. Set `*open` to false to close it. Escape does the same, and `mythic_dialog_cancelled` is then true in that frame. `mythic_dialog_buttons_begin` opens the row of buttons, and `mythic_end` closes it. `mythic_dialog_default` goes right after the button that Enter presses. The first text field gets the focus, or else the default button.

```mettle
mythic_menubar_begin(ui);

  if (mythic_menu_begin(ui, "File")) {
    if (mythic_menu_item(ui, "Save", "Ctrl+S", 0)) {
      save(app);
    }

    if (mythic_menu_item(ui, "Quit", "", 0)) {
      app->asking = true;
    }

    mythic_end(ui);
  }

mythic_end(ui);

if (mythic_dialog_begin(ui, "Quit without saving?", &app->asking)) {
  mythic_dialog_buttons_begin(ui);

    if (mythic_button(ui, "Cancel")) {
      app->asking = false;
    }

    if (mythic_button(ui, "Quit")) {
      mythic_quit(ui);
    }

    mythic_dialog_default(ui);
  mythic_end(ui);
  mythic_end(ui);
}
```

## File dialog

```mettle
fn mythic_file_dialog(ui: MythicUi*, kind: int32, open: bool*, path: MythicTextBuf*) -> bool
```

Shows while `*open` is true. `kind` is `MYTHIC_FILE_OPEN`, `MYTHIC_FILE_SAVE` or `MYTHIC_FILE_FOLDER`. The dialog starts at `path`, or in the folder the program runs in when `path` is empty. It returns true once when the user chose, with the full path in `path`. Saving over a file asks first. The dialog reads folders but never writes a file.

```mettle
if (mythic_button(ui, "Open")) {
  app->opening = true;
}

if (mythic_file_dialog(ui, MYTHIC_FILE_OPEN, &app->opening, &app->path)) {
  load(app, mythic_textbuf_str(&app->path));
}
```

## Splitters

```mettle
fn mythic_split_begin(ui: MythicUi*, id_label: string, dir: int32, pos: float32*, box: MythicBox)
fn mythic_split_begin_ex(
  ui: MythicUi*,
  id_label: string,
  dir: int32,
  pos: float32*,
  outer: MythicBox,
  options: MythicSplitOpts
)
fn mythic_split_next(ui: MythicUi*)
fn mythic_split_end(ui: MythicUi*) -> bool
```

A splitter shows two panes with a divider the user drags. `dir` is `MYTHIC_DIR_ROW` for panes side by side or `MYTHIC_DIR_COLUMN` for one above the other, and `*pos` is the first pane's share from 0 to 1. With `pixels` set in the options, `*pos` is its size in logical px and stays the same when the window grows. `min_a` and `min_b` are the smallest pane sizes, 48 px unless you set them. `line` is the color of the divider while nobody touches it: the page color hides it, and the user still finds it with the pointer. `mythic_split_end` returns true when the user moved the divider.

```mettle
var all: MythicBox = { width: mythic_grow(), height: mythic_grow() };
mythic_split_begin(ui, "main", MYTHIC_DIR_ROW, &app->share, all);
  mythic_label(ui, "Files");
mythic_split_next(ui);
  mythic_label(ui, "Editor");
mythic_split_end(ui);
```

## Docking

```mettle
fn mythic_dock_begin(
  ui: MythicUi*,
  id_label: string,
  dock: MythicDock*,
  panels: MythicPanel*,
  panel_count: int32,
  around: MythicBox
)
fn mythic_dock_next(ui: MythicUi*, index: int32*) -> bool
fn mythic_dock_end(ui: MythicUi*) -> MythicDockEvent
```

A dock arranges panels in splits and stacks of tabs. The user drags a tab to an edge of another panel, to the rim of the dock or into another row of tabs, moves the lines between panels, and double-clicks a tab to let it fill the dock. Dragging the empty part of a row of tabs moves the whole stack. Escape stops a drag. Outside of the windows the name of the panel follows the pointer, and a tab dropped there gets a window of its own, which can be split and take more tabs like the main one. Closing it closes its panels and sends its files back to the main window. Set `one_window` in the dock to do without. The name of the tab in front has the style `label_strong` of the theme once you give it a size, for example `label` with a bold face. In a narrow stack of panels the tabs lose their close buttons, then their names get shorter, and when that is not enough the row scrolls and has a list of all tabs at its right end.

Your app owns the `MythicDock` and hands over every panel that exists, each frame. A `MythicPanel` has a `name`, which tells it from the others and is what a saved arrangement keeps, and a `title` for its tab. `side` is where it goes the first time it is shown. With `hidden` it takes no room for a while and keeps its place. `min_width` and `min_height` are its least size.

`mythic_dock_next` opens a box for each panel that is seen and gives its index in your list, or -1 for the middle when no file is open.

A panel with `file` set is an open document. Panels with files share the room that the others leave, and the middle stays when the last one is closed. The cross on its tab only asks: the event's `close` is its index, and leaving it out of the list closes it. Any other panel closes by itself and keeps its place. `menu` is the panel whose tab was right clicked. Both are -1 for none. `changed` tells you to save the arrangement.

```mettle
mythic_dock_begin(ui, "dock", &app->dock, &app->panels[0], app->count, all);
var at: int32 = 0;

while (mythic_dock_next(ui, &at)) {
  draw_panel(ui, app, at);
}

var ev: MythicDockEvent = mythic_dock_end(ui);

if (ev.close >= 0) {
  close_file(app, ev.close);
}
```

```mettle
fn mythic_dock_show(dock: MythicDock*, name: string)
fn mythic_dock_close(dock: MythicDock*, name: string)
fn mythic_dock_is_open(dock: MythicDock*, name: string) -> bool
fn mythic_dock_move(dock: MythicDock*, name: string, beside: string, side: int32)
fn mythic_dock_float(dock: MythicDock*, name: string)
fn mythic_dock_fill(dock: MythicDock*, name: string)
fn mythic_dock_active(dock: MythicDock*) -> string
fn mythic_dock_forget(dock: MythicDock*, name: string)
fn mythic_dock_text(ui: MythicUi*, dock: MythicDock*) -> string
fn mythic_dock_load(dock: MythicDock*, text: string) -> bool
fn mythic_dock_free(dock: MythicDock*)
```

These do the same from menus and keys. `mythic_dock_show` opens a panel in its place and brings it to the front. `mythic_dock_move` puts a panel at a side of another one, or of the whole dock when `beside` is empty: `MYTHIC_SIDE_LEFT`, `RIGHT`, `TOP`, `BOTTOM`, or `MIDDLE` for a tab next to it. `mythic_dock_float` gives a panel a window of its own, and `mythic_dock_move` brings it back. `mythic_dock_fill` lets a panel fill the dock and puts it back. `mythic_dock_active` is the name of the panel used last.

`mythic_dock_text` gives the arrangement as one line of text, valid for the frame, and `mythic_dock_load` takes it back. A damaged text returns false and changes nothing. Files that are not in your list are left out of the text, so list the open ones before the first frame after a load.

```text
dock1 (c 0 (r 700 (t 240 *"files" +"outline") (m 0 *f"main.c")) (t 230 *"output" -"search"))
```

`r` is a row, `c` a column, `t` a stack of tabs and `m` the stack for files. The number is the size along the split in logical px. `*` marks the tab in front, `+` an open one, `-` a closed one, and `f` a file. Each window beside the main one follows as `@x,y,w,h` and its panes, with the place in pixels of the screen and the size in logical px. Moving a window does not count as a change, so save the text when your app closes too.

## More windows

```mettle
fn mythic_window_begin(ui: MythicUi*, id_label: string, options: MythicWindowOpts) -> bool
fn mythic_window_size(ui: MythicUi*) -> MythicVec2
```

`mythic_window_begin` opens a second window and stays open as long as you declare it in every frame. Declare its content as in a box and close it with `mythic_end`, also when the call returns false. It does that once, when the user asks to close the window:

```mettle
if (app->shows_log) {
  app->shows_log = mythic_window_begin(ui, "log", { title: "Log", width: 500.0, height: 300.0 });
  draw_log(ui, app);
  mythic_end(ui);
}
```

`MythicWindowOpts` also has `min_width`, `min_height`, `box` for the layout of the content, and `placed` with `x` and `y` to open it at a place on the screen. A window that would reach past its monitor moves in, and becomes smaller when the monitor is. One that lies across two monitors stays there. With `marker` set it has no frame, never takes the keyboard and goes along with `x` and `y`, for a name or a picture beside the pointer during a drag. The window stays above the main one and goes with it. All windows share the state and the frame function. Each has the scale of the monitor it is on, which `mythic_scale` gives while you declare it, and keeps its own widget with the keyboard. The CPU renderer draws the extra ones. Each window remembers which widget had the keyboard. A widget that moves to another window, as in a dock panel, takes the keyboard and its caret along.

`mythic_window_size` is the size of the window you are declaring in.

## Graphs

```mettle
fn mythic_graph(
  ui: MythicUi*,
  id_label: string,
  lines: MythicGraphLine*,
  line_count: int32,
  options: MythicGraphOpts
) -> MythicGraphEvent
fn mythic_graph_ring(
  values: float64*,
  room: int64,
  written: int64,
  step: float64
) -> MythicGraphLine
fn mythic_sparkline(ui: MythicUi*, line: MythicGraphLine, options: MythicSparklineOpts)
```

`mythic_graph` draws `n` lines over one horizontal axis. The samples stay in your memory and are read until the frame is drawn, so another thread must not write to them meanwhile.

A `MythicGraphLine` has a `name` and `count` values at `y`. Their x is `start`, `start + step` and so on, or comes from `x`, where it never falls. `stride` is the number of bytes from one sample to the next when `x` and `y` point into an array of structs. For a ring of `room` places `first` is the place of the oldest sample. A value that is not a number is a missing sample and leaves a gap. So does a way longer than `gap` between two samples. `mythic_graph_ring` fills a line for a ring in which you have `written` values in turn.

The options:

- `seconds` makes the graph live: the newest sample is at the right edge, and the graph shows this much. With 0 it shows all samples. `from` and `to` show a part of your choice.
- `kind` tells what the values are: `MYTHIC_GRAPH_NUMBER` with a `unit` such as `"%"`, `MYTHIC_GRAPH_BYTES` in KB, MB and GB of 1024, or `MYTHIC_GRAPH_SECONDS`. The horizontal axis is in seconds, or in plain numbers with `x_numbers`.
- `y_min` and `y_max` fix the vertical range. Otherwise it grows at once and shrinks after 1.2 s in which a smaller one would do. `zero` keeps 0 in it.
- `marks` are `mark_count` vertical lines with a `label`, sorted by x. `lit` highlights the place from `lit_from` to `lit_to`.
- `width` grows and `height` is 120 px unless you set them.

A place under the pointer shows the time and the value of each line. With the focus the arrows move from sample to sample, Page Up and Page Down by a tenth, and Home and End to the ends. The result has `shown` while there is such a place. `line` is the line whose sample is nearest, `index` the place of the sample in your array, and `x` and `y` its values. `mark` is the marker there, or -1. `clicked` is true on a click, Enter or Space.

The colors of the first four lines differ for color-blind readers too. The theme has six, then they start again. `color` sets your own.

```mettle
struct Sensor {
  values: float64[600];
  written: int64;
}

fn sensor_view(ui: MythicUi*, s: Sensor*) {
  s->values[s->written % 600] = read_temperature();
  s->written = s->written + 1;
  var line: MythicGraphLine = mythic_graph_ring(&s->values[0], 600, s->written, 0.1);
  line.name = "Temperature";
  var ev: MythicGraphEvent = mythic_graph(ui, "sensor", &line, 1, { seconds: 30.0, unit: "°C" });

  if (ev.clicked) {
    show_code_at(ev.x);
  }

  mythic_request_frame_in(ui, 100);
}
```

This view reads its sensor in every frame. An app that also draws for other reasons reads it by the clock, or when `mythic_wake` or `mythic_watch` tells that data came.

A graph whose samples stay the same asks for no frame. While a live one moves, it asks for a frame per pixel. Where a pixel holds many samples, it shows the lowest and the highest.

`mythic_sparkline` is a bare line for a table cell, 20 px high unless you set `height`. `seconds`, `y_min` and `y_max` work as above.

## Styled text

```mettle
fn mythic_text_runs(
  ui: MythicUi*,
  text: string,
  style: MythicTextStyle,
  color: uint32,
  runs: MythicTextRun*,
  count: int32
)
fn mythic_paint_text_runs(
  painter: MythicPainter*,
  pos: MythicVec2,
  text: string,
  style: MythicTextStyle,
  color: uint32,
  runs: MythicTextRun*,
  run_count: int32
)
fn mythic_text_layout_runs(
  fonts: MythicFonts*,
  spec: MythicTextSpec,
  text: string,
  runs: MythicTextRun*,
  run_count: int32
) -> MythicTextLayout*
```

A `MythicTextRun` styles the bytes from `start` up to `end` with a `color`, a `font` (-1 keeps the style's font) and a `deco` made of `MYTHIC_DECO_UNDERLINE`, `MYTHIC_DECO_WAVY` and `MYTHIC_DECO_STRIKE`. `deco_color` 0 uses the run's color. Sort the runs and do not let them overlap. `color` covers the bytes outside every run. `mythic_text_runs` adds a text node and `mythic_paint_text_runs` draws from a paint callback. A run's color does not change the layout, so recoloring text costs no new layout.

```mettle
fn mythic_paint_cells(
  painter: MythicPainter*,
  pos: MythicVec2,
  cells: MythicCell*,
  cell_count: int32,
  width: float32,
  style: MythicTextStyle
)
```

`mythic_paint_cells` draws one line of letters in places of one `width`, for a terminal or a hex view. A `MythicCell` holds a `code`, a `color`, a `font` (-1 for the font of the style, or a face from `mythic_font_face`) and a `span`, the number of places the letter is centered in. A letter two places wide has `span` 2, and the cell behind it stays 0. An accent that takes no room lands over its place, so draw accents with a second call.

## Custom nodes

```mettle
fn mythic_box_begin(ui: MythicUi*, box: MythicBox)
fn mythic_id(ui: MythicUi*, label: string) -> uint64
fn mythic_interact(ui: MythicUi*, id: uint64, flags: int32) -> MythicResp
fn mythic_node_paint(
  ui: MythicUi*,
  mythic_paint_cb: fn(MythicUi*, MythicPainter*, MythicRect, rawptr) -> void,
  data: rawptr
)
fn mythic_focusable(ui: MythicUi*, id: uint64, flags: int32)
fn mythic_focus_move(ui: MythicUi*, back: bool)
fn mythic_key_pressed(ui: MythicUi*, key: int32, mods: int32) -> bool
```

Open a box whose `id` comes from `mythic_id`, then call `mythic_interact` with the same ID. `mythic_focusable` adds the box to the Tab order. With `MYTHIC_FOCUS_WANTS_TAB` the focused box also receives Tab and Shift+Tab as keys and focus stays, and `mythic_focus_move` moves it on.

Pass `MYTHIC_SENSE_DRAG` to `mythic_interact` to fill the drag fields of `MythicResp`. A drag starts 3 px from the press and goes on outside the box.

- `press_count` is 1, 2 or 3 on the frame of a single, double or triple press.
- `dragging` stays true through the frame of the release.
- `drag` is the motion of this frame, and its sum is always `pointer - drag_start`.
- `released` is true on the frame the press ends, also when the window loses focus.

```mettle
var r: MythicResp = mythic_interact(ui, id, MYTHIC_SENSE_DRAG);

if (r.dragging) {
  width += r.drag.x;
}
```

Two calls are for views that keep their own scroll position:

```mettle
fn mythic_wheel_take(ui: MythicUi*, id: uint64) -> MythicWheel
fn mythic_scrollbars(ui: MythicUi*, pos: MythicPos*, content: MythicPos) -> bool
```

`mythic_wheel_take` gives a box the wheel while the pointer is over it, so the scroll views around it stay still. Call it every frame. It returns whole `notches` and touchpad `px`, both with +y up. `mythic_scrollbars` draws the usual bars on the open box for a position in float64, and returns true when the user dragged one and `*pos` changed.

`ui->in.mods` always holds the modifier keys that are down.

`ui->in.keys` lists the keys pressed since the last frame. Besides `key` and `mods` each has two fields for a view that takes the whole keyboard, such as a terminal:

- `letter` is what the key types without Ctrl and Alt in the layout of the user, with Shift counted. It is 0 when the key comes as text anyway, so Alt+ö has `letter` ö and `key` 0, and AltGr+Q on a German keyboard is the text @ alone.
- `pad` is true for the number pad. Its keys have the codes of the others: Enter is `MYTHIC_KEY_ENTER`, plus is `43`, and 7 is `55` with Num Lock and `MYTHIC_KEY_HOME` without. The 5 without Num Lock is `MYTHIC_KEY_PAD_MIDDLE`.

## Waking the app

```mettle
fn mythic_wake(ui: MythicUi*)
fn mythic_watch(ui: MythicUi*, handle: int64) -> bool
fn mythic_unwatch(ui: MythicUi*, handle: int64)
fn mythic_watch_ready(ui: MythicUi*, handle: int64) -> bool
fn mythic_watch_space(ui: MythicUi*, handle: int64) -> bool
fn mythic_unwatch_space(ui: MythicUi*, handle: int64)
fn mythic_space_ready(ui: MythicUi*, handle: int64) -> bool
```

The app sleeps until there is input. `mythic_wake` runs a frame from any thread. `mythic_watch` runs one whenever a handle is ready: on Linux a file descriptor with data or a closed far end, on Windows a signaled `HANDLE`. In that frame `mythic_watch_ready` is true for the handle. Read a descriptor until it would block, or the app keeps waking. An app can watch 32 handles. Unwatch a handle before you close it. Windows cannot wait on an anonymous pipe, so read it in a thread that calls `mythic_wake`.

`mythic_watch_space` is for a long write that would block. It runs a frame whenever the descriptor takes more bytes, and `mythic_space_ready` is true in that frame. Call `mythic_unwatch_space` once all is written, or the app keeps waking. A descriptor can be in both lists. On Windows it returns false, so write in a thread there.

```mettle
fn mythic_ask_attention(ui: MythicUi*)
```

`mythic_ask_attention` marks the window in the task bar until the user goes to it, for a finished build or the bell of a terminal. It does nothing while the window has the keyboard.

## Dropped files

```mettle
fn mythic_dropped_files(ui: MythicUi*) -> string[]
fn mythic_drop_over(ui: MythicUi*) -> bool
```

`mythic_dropped_files` returns the paths of files dropped on the window this frame, and copy the ones you keep. The pointer is where they landed, so `mythic_in_rect(r, ui->in.mouse)` tells which part of the window they belong to. `mythic_drop_over` is true while files are held over the window. Windows reports only the drop.

## Clipboard

```mettle
fn mythic_clipboard_set(ui: MythicUi*, text: string)
fn mythic_clipboard_get(ui: MythicUi*) -> string
fn mythic_clipboard_failed(ui: MythicUi*) -> bool
fn mythic_clipboard_keep(ui: MythicUi*, on: bool)
fn mythic_primary_set(ui: MythicUi*, text: string)
fn mythic_primary_get(ui: MythicUi*) -> string
```

`mythic_clipboard_set` copies text, on Linux to the primary selection as well. `mythic_clipboard_get` returns the text, so copy it if you keep it. It is empty when the clipboard holds no text, and also when the program that owns the text stays silent for half a second. `mythic_clipboard_failed` is true in the second case until the next `mythic_clipboard_get`.

Copied text stays available after the window closes. On Linux it belongs to your app, so the app hands it to the clipboard manager of the desktop. Without a manager a small process named `mythic-clipboard` keeps it until something else is copied. An app that is killed cannot hand it over. `mythic_clipboard_keep(ui, false)` makes copies from then on end with your app, for a password for example.

On Linux the middle mouse button pastes the text that was chosen last in any program, without a copy. The text field does this by itself. A view with its own text calls `mythic_primary_set` when the user has finished choosing, and `mythic_primary_get` on a press of the middle button. The clipboard keeps its text. On Windows `mythic_primary_get` is always empty.

## Images

```mettle
fn mythic_image_load(ui: MythicUi*, path: string) -> int32
fn mythic_image_create(
  ui: MythicUi*,
  pixel_width: int32,
  pixel_height: int32,
  rgba: uint8*
) -> int32
fn mythic_image_update(ui: MythicUi*, image: int32, rgba: uint8*)
fn mythic_image_free(ui: MythicUi*, image: int32)
fn mythic_image_size(ui: MythicUi*, image: int32) -> MythicVec2
fn mythic_image(ui: MythicUi*, image: int32, width: MythicSize, height: MythicSize, radius: float32)
fn mythic_image_fit(
  ui: MythicUi*,
  image: int32,
  width: MythicSize,
  height: MythicSize,
  radius: float32,
  fit: int32
)
fn mythic_picture_read(data: uint8*, len: int64, out_width: int32*, out_height: int32*) -> uint8*
```

`mythic_image_load` opens a PNG or JPEG file and returns an ID, or -1 when it cannot be read. `mythic_image_create` copies `pixel_width` by `pixel_height` pixels of 4 bytes, red, green, blue and alpha, and returns an ID or -1. `mythic_image` stretches it over the box. `mythic_image_fit` keeps its proportions: `MYTHIC_IMAGE_INSIDE` shows all of it, `MYTHIC_IMAGE_COVER` fills the box and cuts off the rest, and `MYTHIC_IMAGE_WHOLE` is like `INSIDE` but enlarges only by whole factors, with sharp pixels. `mythic_image_free` gives the memory back, and the ID must not be used after that. `mythic_picture_read` only turns the bytes of a file into pixels, for your app to free, and may run on another thread.

## Pictures of another program

```mettle
fn mythic_image_write(ui: MythicUi*, image: int32, pixels: MythicPixels) -> bool
fn mythic_image_resize(
  ui: MythicUi*,
  image: int32,
  pixel_width: int32,
  pixel_height: int32
) -> bool
fn mythic_screen(
  ui: MythicUi*,
  label: string,
  image: int32,
  options: MythicScreenOpts
) -> MythicScreen
```

These show what a game or an emulator draws. Make an image of its size with `mythic_image_create`, with `0` for the bytes, and call `mythic_image_write` in the frame function whenever there is something new. It reads from memory of your app, which may be shared with the other program, and reads it only during the call. `MythicPixels` has these fields:

- `data` points to the first pixel of the whole picture, also when only a part changed.
- `stride` is the number of bytes from one row to the next, or 0 when the rows follow each other.
- `format` is `MYTHIC_PIXELS_RGBA`, `MYTHIC_PIXELS_BGRA`, `MYTHIC_PIXELS_RGBX` or `MYTHIC_PIXELS_BGRX`, in the order of the bytes. X is a byte without meaning, and these two are read fastest.
- `changed` is the part to read, in pixels of the picture, or empty for all of it.

Only the blocks of 16 by 16 pixels that the part touches are uploaded and drawn again. Call it once for each part. The frame function may run three times for one frame, so remember that a part is written. The other program wakes the window with `mythic_wake` or through a handle for `mythic_watch`.

`mythic_screen` shows the image in its proportions. With `whole` it grows only by whole factors and its pixels stay sharp. `background` colors the space beside it. A click gives the view the keyboard, with Tab, Enter and the arrow keys. The result has these fields:

- `over` is true while the pointer is on the picture, and `x` and `y` are the pixel under it. Beside the picture they are the nearest one, which is what a drag needs.
- `wheel` is the wheel over the view, as from `mythic_wheel_take`.
- `focused` tells that what is typed is for the picture. When it turns false, release the keys that are still down.
- `rect` is the place of the picture in the window.

```mettle
if (app->frame_ready) {
  app->frame_ready = false;
  mythic_image_write(ui, app->image, { data: app->shared, format: MYTHIC_PIXELS_BGRX });
}

var screen: MythicScreen = mythic_screen(ui, "##game", app->image, { whole: true });

if (screen.over && ui->in.mouse_pressed[1]) {
  send_button(app, 1, screen.x, screen.y);
}

if (screen.focused) {
  for i: int64 in 0..ui->in.strokes.len {
    var stroke: MythicStroke = ui->in.strokes.data[i];
    send_key(app, stroke.place, stroke.down);
  }
}
```

```mettle
fn mythic_pointer_hold(ui: MythicUi*) -> bool
```

A game that turns with the mouse needs a pointer without an end. `mythic_pointer_hold` hides the pointer and keeps it in the window for as long as you call it in every frame. While it returns true, `ui->in.turn` is the motion since the last frame in pixels of the screen, and `ui->in.mouse` stays where it was. The pointer is free again when you stop calling, or when the window loses the keyboard. Show the user the key that ends it, for example Ctrl+Alt, which `ui->in.mods` tells you. For a program that draws a pointer of its own, call `mythic_set_cursor` with `MYTHIC_CURSOR_NONE` while the pointer is over the picture.

`ui->in.strokes` lists every key that went down or up since the last frame, Shift and the other modifiers too. `place` tells where the key is and not what it types. It is the scan code of a PC keyboard in set 1, with `0xE000` added for the keys that came later, so the left Ctrl is `0x1D` and the right one `0xE01D`. `repeat` is true while a key is held. For text and shortcuts use `ui->in.keys` and `mythic_take_text`.

## Fonts

Geist Serif sets body text, Geist Sans sets labels, buttons and titles, and JetBrains Mono sets monospace text. All three are built in. To use IBM Plex Mono for monospace text, set `mythic_theme(ui)->type.mono.font = MYTHIC_FONT_MONO_ALT;`.

```mettle
fn mythic_font_load(ui: MythicUi*, path: string) -> int32
fn mythic_font_add(ui: MythicUi*, data: uint8*, len: int64) -> int32
fn mythic_font_fallback(ui: MythicUi*, font: int32, other: int32)
fn mythic_font_fallback_last(ui: MythicUi*, font: int32, other: int32) -> bool
fn mythic_font_system(ui: MythicUi*, on: bool)
fn mythic_font_face(ui: MythicUi*, font: int32, flags: int32) -> int32
fn mythic_font_face_set(ui: MythicUi*, font: int32, flags: int32, face: int32)
```

`mythic_font_load` reads a `.ttf` or `.otf` file, or the first font of a `.ttc`, and returns the font to put in `MythicTextStyle.font`, or -1 when the file is no font. `mythic_font_add` does the same for bytes your app keeps.

`mythic_font_face` gives the bold or italic face of a font, for `MYTHIC_FACE_BOLD`, `MYTHIC_FACE_ITALIC` or both added up. It goes where a font ID goes, for example into a run of styled text. The face is made from the font's own outlines and keeps the width of every letter, so columns of a code font stay in line. `mythic_font_face_set` puts a font you loaded in its place.

A character a font lacks comes from another font. The built-in ones cover Latin, Greek, Cyrillic, arrows, math, box drawing and block characters, `mythic_font_fallback` puts a font of yours in front of them and `mythic_font_fallback_last` behind them. A font takes 12. For any other character, such as Japanese, a window looks through the fonts of the system. That takes a few frames, and a box shows until then. `mythic_font_system(ui, false)` turns the search off.

A tab character moves to the next multiple of 4 spaces, or of `MythicTextStyle.tab` spaces when that is set.

## Emoji

Emoji are drawn in color in every label, field and styled text, with the emoji font of the system or one you add with `mythic_font_fallback`. Flags, families, skin tones and keys such as 1️⃣ are one picture. The caret, the arrow keys, the mouse and Backspace take each of them as one character, and a line can end between two of them. A sign that has both forms, such as ☎, is drawn like a letter unless U+FE0F follows it, and U+FE0E asks for the letter form.

Fonts with PNG pictures (CBDT) and with flat layers of color (COLR version 0) work. Gradients of COLR version 1, SVG and the pictures of Apple fonts do not.

```mettle
fn mythic_text_step_next(bytes: uint8*, len: int64, byte_index: int64) -> int64
fn mythic_text_step_prev(bytes: uint8*, len: int64, byte_index: int64) -> int64
```

These are for an editor of your own. They give the end of the character at `byte_index` and the start of the one before it, as a reader counts them: a letter with its marks, or a whole emoji.

## Arabic and Hebrew

Text in Arabic and Hebrew reads from right to left, also in the middle of an English line, and numbers in it stay as they are. Arabic letters join, and vowel marks sit on their letters, as the rules in the font say. Every label, field and styled text does this by itself. A line whose first letter is Arabic or Hebrew starts at the right in a text that wraps and in a field. The shipped fonts have no such letters, so they come from a font of the system or from one you add with `mythic_font_fallback`.

Set `MYTHIC_TEXT_LTR` in the flags of a `MythicTextStyle` to start every line at the left, for source code with a Hebrew comment. Characters that force a direction have no effect, because they can disguise source code.

```mettle
fn mythic_text_offset_at(layout: MythicTextLayout*, point: MythicVec2) -> int64
fn mythic_text_caret_pos(layout: MythicTextLayout*, offset: int64) -> MythicVec2
fn mythic_text_spans(
  layout: MythicTextLayout*,
  line: int32,
  from: int64,
  to: int64,
  spans: MythicVec2*,
  most: int32
) -> int32
fn mythic_row_step(layout: MythicTextLayout*, offset: int64, to_right: bool) -> int64
```

These are for a view that draws text itself. In a line that reads both ways the x of a glyph does not grow with its offset, so do not work out places from `glyphs`. `mythic_text_spans` gives the stretches from `x` to `y` that a selection takes on a line, up to `most` of them. `mythic_row_step` is where the caret goes with an arrow key, or -1 at the edge. It is for layouts whose `levels` is not 0. In all others the next character lies to the right.

## Scripts of India

Devanagari, Bengali, Gurmukhi, Gujarati, Oriya, Tamil, Telugu, Kannada and Malayalam are drawn in syllables, as the rules in the font say: vowel signs go to their side of the letter, and consonants without a vowel join the next one. The caret, the arrow keys and the mouse go from one syllable to the next, and Backspace takes one character off it. The shipped fonts have none of these letters, so they come from a font of the system or from one you add with `mythic_font_fallback`.

Sinhala, Khmer, Burmese, Tibetan and other scripts of Southeast Asia are drawn letter by letter.

## A smaller program

`mythic/mythic` brings OpenGL and six fonts. A program that leaves some of it out imports the parts by itself:

```mettle
import "mythic/mythic_parts";
import "mythic/mythic_app_no_gl";
import "mythic/mythic_face_serif";
import "mythic/mythic_face_mono_alt";

export fn mythic_font_bytes(font: int32) -> string {
  if (font == MYTHIC_FONT_MONO_ALT) {
    return mythic_face_mono_alt();
  }

  return if (font == MYTHIC_FONT_REGULAR) mythic_face_serif() else "";
}
```

`mythic_app_gl` in place of `mythic_app_no_gl` keeps OpenGL, and `mythic_fonts_all` in place of the faces and the function keeps all fonts. `mythic_font_bytes` returns the bytes of a font file for each of `MYTHIC_FONT_REGULAR`, `MEDIUM`, `SEMIBOLD`, `MONO`, `MONO_ALT` and `BOX`, and `""` for one the program does without. Text in such a font is drawn with the first one there is. The faces are `serif`, `medium`, `semibold`, `mono`, `mono_alt` and `box`. The bytes can also come from a font of your own.

A window with a label is 1.57 MB in a release build on Linux, 1.27 MB without OpenGL and 1.05 MB with one font as well.

## Memory

```mettle
fn mythic_on_out_of_memory(mythic_oom_cb: fn() -> void)
```

When memory runs out, MythicUI ends the program with a message. The function you give here runs first, once, so an app can save its work. It should not allocate.
