# MythicUI

MythicUI is an immediate-mode GUI library for [Mettle](https://github.com/suidvandiewereld/Mettle), written in Mettle with no C glue. It runs on Windows and Linux (X11) and draws with OpenGL through [Glint](https://github.com/Lex-Dellimere/Glint), falling back to a CPU renderer.

<img width="1127" height="1140" alt="MythicUI showcase" src="https://github.com/user-attachments/assets/bcf643e7-159a-4028-96a5-16d915453587" />

Add it to an mbuild project in `deps()`, with Glint cloned next to it:

```mettle
mb_dep_path("mythic", "path/to/MythicUI");
```

Without mbuild, put `mythic=path/to/MythicUI/src` in a `mettle.deps` file next to your app.

```mettle
import "mythic/mythic";

struct App {
  count: int32;
}

fn frame(ui: MythicUi*, data: rawptr) {
  var app: App* = (App*)data;
  mythic_column_begin(ui, { pad: mythic_pad(24), gap: 12 });

  if (mythic_button(ui, "Click me")) {
    app->count += 1;
  }

  mythic_label(ui, "Clicked {app->count} times");
  mythic_end(ui);
}

fn main() -> int32 {
  var app: App;

  return mythic_run({ title: "Hello", width: 480, height: 320 }, &frame, (rawptr)&app);
}
```

The API reference is in [docs/api.md](docs/api.md). `examples/showcase` shows the widgets.

## License

Apache-2.0, see [LICENSE](LICENSE). The fonts in `assets/fonts` are under the SIL Open Font License 1.1, see [NOTICE](NOTICE).
