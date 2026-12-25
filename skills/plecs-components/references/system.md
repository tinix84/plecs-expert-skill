# system

## Subsystem

`Lib/System/Subsystem`. Hierarchical container. Atomic or virtual. Atomic adds sample-time + execution boundary.

Wrapped in pyplecs: no.

<!-- BEGIN TABLE: subsystem-execution-settings -->

| Name | Description |
| --- | --- |
| Treat as atomic unit | On = atomic subsystem. Off = virtual subsystem. |
| Minimize occurrence of algebraic loops | Atomic subsystems only. Off: every input counts as direct feedthrough, so the blocks that feed it must run first. In a feedback loop this can give an algebraic loop error that a virtual subsystem does not give. On: PLECS reads the feedthrough of each input from the inner wiring. An input that reaches only non-feedthrough inputs (Integrator, Memory, Delay) then has no direct feedthrough, so fewer algebraic loops occur. |
| Sample time | Sample time of the atomic subsystem and its contents, in s. Period, or `[period offset]`. Default `auto` = derived from the components inside. Locked for virtual subsystems. |
| Enable code generation | On: subsystem appears in the list of the Coder Options dialog. Makes the subsystem atomic and turns loop minimization off. Not possible when a parent or a nested subsystem has it on. |
| Discretization step size | Base sample time of the generated code, in s. Used to discretize the physical model and the continuous states of control blocks. Needs code generation on. |
| Simulation mode | `Normal` (default): runs as a normal atomic subsystem. `CodeGen`: PLECS compiles the generated code, links it and runs it in place of the subsystem. Scope traces then compare both results. Needs code generation on. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/subsystem/_

<!-- END TABLE: subsystem-execution-settings -->

### Notes
- Atomic = single execution unit. Virtual = inlined for sorting.
- Code-gen requires atomic. Disables algebraic-loop minimization.
- CodeGen sim mode swaps generated C in for the subsystem at run time.

## Configurable Subsystem

`Lib/System/Configurable Subsystem`. Subsystem with multiple internal schematics; one is selected at run time.

Wrapped in pyplecs: no.

<!-- BEGIN TABLE: conf_subsystem-parameters -->

| Name | Description |
| --- | --- |
| Configuration | Name of the active inner schematic. In mask initialization commands, variable `Configuration` holds its index as an integer, first = `1`. |

_Source: https://docs.plexim.com/plecs/latest/components-by-category/conf_subsystem/_

<!-- END TABLE: conf_subsystem-parameters -->

### Notes
- `Configuration` variable holds 1-based index of active schematic.
- Useful for swap-in test rigs (e.g. ideal vs lossy switch model).

## Masking Subsystems

`Lib/System/Masking`. Wraps a subsystem with a custom dialog, icon, and Lua-based init.

Wrapped in pyplecs: no.

<!-- BEGIN TABLE: masking-subsystems-table-0 -->

| Property | Description |
| --- | --- |
| FontSize | Text size, integer. |
| TextFormat | `PlainText` (default) = no markup. `RichText` = HTML tags such as `<b></b>` and `<sup></sup>`. |
| Color | Three forms. Name string (best choice): one of the PLECS colors that adapt to the appearance. Vector `{r, g, b}`, integers `0` to `255`: color for light mode; dark mode gets the same hue with inverted lightness. Table `{light = {r, g, b}, dark = {r2, g2, b2}}`: one RGB color per appearance. Without `dark`, the light color applies in both modes, so `{light = {r, g, b}}` is a fixed color. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-table-0 -->

<!-- BEGIN TABLE: masking-subsystems-table-1 -->

| Command | Syntax |
| --- | --- |
| Text | text('text') text(x, y, 'text') |
| Line | line(xvec, yvec) |
| Patch | patch(xvec, yvec) |
| Circle | circle(x, y, r) |
| Color | color(r, g, b) |
| Image | image(xvec, yvec, imread('filename')) image(xvec, yvec, imread('filename'), 'on') |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-table-1 -->

<!-- BEGIN TABLE: masking-subsystems-table-2 -->

| Color name | Light | Dark | Description |
| --- | --- | --- | --- |
| "text" |  |  | text (default) |
| "electrical" |  |  | electrical domain |
| "signal" |  |  | signal wires |
| "axis" |  |  | icon axes |
| "thermal" |  |  | thermal domain |
| "thermalBg" |  |  | thermal domain, background |
| "magnetic" |  |  | magnetic domain |
| "magneticBg" |  |  | magnetic domain, background |
| "rotational" |  |  | rotational domain |
| "rotationalBg" |  |  | rotational domain, background |
| "translational" |  |  | translational domain |
| "translationalBg" |  |  | translational domain, background |
| "event" |  |  | event wires |
| "normalFg" |  |  | foreground, normal |
| "normalBg" |  |  | background of the schematic (user can change it for dark mode) |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-table-2 -->

<!-- BEGIN TABLE: masking-subsystems-table-3 -->

| Component | Function Call |
| --- | --- |
| Node | IconLib.node(x0, y0) |
| Resistor | IconLib.resistor(x0, y0, params) |
| Capacitor | IconLib.capacitor(x0, y0, params) |
| Inductor | IconLib.inductor(x0, y0, params) |
| Ideal Transformer | IconLib.transformer(x0, y0, params) |
| Diode | IconLib.diode(x0, y0, params) |
| Thyristor | IconLib.thyristor(x0, y0, params) |
| MOSFET | IconLib.mosfet(x0, y0, params) |
| MOSFET with Diode | IconLib.mosfetDiode(x0, y0, params) |
| IGBT | IconLib.igbt(x0, y0, params) |
| IGBT with Diode | IconLib.igbtDiode(x0, y0, params) |
| Bipolar Junction Transistor | IconLib.bjt(x0, y0, params) |
| Junction Field Effect Transistor | IconLib.jfet(x0, y0, params) |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-table-3 -->

<!-- BEGIN TABLE: masking-subsystems-table-4 -->

| Keyword | Data Type | Description | Elements |
| --- | --- | --- | --- |
| rotate | Number | Clockwise angle in degrees. Integer multiple of 90. | all elements |
| flip | Boolean | Mirrors the icon about the x-axis, before rotation. | all elements |
| wireLength | Number Table of Numbers | Extra length of the terminal wires. Number = all terminals. Table = one number per terminal. Default `0` = icon as in the library browser. | all elements |
| showArrow | Boolean | Arrow for the positive current direction. | inductor |
| showPolarity | Boolean | Polarity mark. | capacitor transformer |
| polarity | String | Transformer polarity: `"+"`, `"-"`, `"+-"` or `"-+"`. Visible only with `showPolarity`. | transformer |
| showCore | Boolean | Magnetic core lines. | transformer |
| deviceType | String | Transistor type. MOSFET and JFET channel: `"n"` (default) or `"p"`. BJT: `"npn"` (default) or `"pnp"`. | mosfet mosfetDiode bjt jfet |
| shiftGate | Boolean | Moves the gate from the center (default) toward the source (MOSFET, JFET) or the emitter (IGBT). | mosfet mosfetDiode igbt igbtDiode jfet |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-table-4 -->

<!-- BEGIN TABLE: masking-subsystems-table-5 -->

| Type | Description |
| --- | --- |
| Edit | Text field. Content = MATLAB/Octave expression, evaluated at simulation start. |
| String | Text field plus selector: literal string, or MATLAB/Octave expression that gives a string. |
| Combo Box | Drop-down list. Editor `Combo box values` below the parameter list holds the options, each with its own integer. The variable gets that integer. No integer twice. |
| String-Valued Combo Box | Drop-down list. Editor `String-valued combo box values` below the parameter list holds the options, each with a string. The variable gets that string. |
| Thermal | Editor for a thermal description. Field `Device type filter` below the parameter list limits the choice to one device type. Empty = all descriptions. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-table-5 -->

<!-- BEGIN TABLE: masking-subsystems-table-6 -->

| Property | Description |
| --- | --- |
| Value | Parameter value, as string. |
| Enable | `true` / `false`. `false` = greyed out, no edits in the dialog. |
| Visible | `true` / `false`. `false` = not in the dialog. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-table-6 -->

<!-- BEGIN TABLE: masking-subsystems-mask-icon-properties -->

| Name | Description |
| --- | --- |
| Show subsystem frame | On = rectangle around the block. Off = no rectangle. |
| Hide terminal labels | On = no terminal labels below the icon. Off = label appears if the name of its port block is visible. |
| Icon rotates | On = drawn icon turns with the component. Off = drawn icon keeps its orientation. Needs drawing commands. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-mask-icon-properties -->

<!-- BEGIN TABLE: masking-subsystems-mask-help -->

| Name | Description |
| --- | --- |
| Remote URL | Web address, form `https://www.plexim.com`. Opens in the default browser of the system. |
| Local HTML File | File on disk. Absolute: `file:///C:/absolute/path/helpdoc.html`. Relative: `file:relative/helpdoc.html`, counted from the folder of the model file. For a library link or model reference: folder of the source library or model. Opens in the default browser of the system. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-mask-help -->

<!-- BEGIN TABLE: masking-subsystems-types-and-variables -->

| Name | Description |
| --- | --- |
| Nil | One value only: `nil`. Means “no value”. |
| Booleans | `true`, `false`. In a condition, only `false` and `nil` count as false. `0`, `''` and `""` count as true. Operators: `and`, `or`, `not`. |
| Numbers | Two kinds: 64-bit integer and double-precision float. A decimal point or an exponent makes a float, otherwise integer. |
| Strings | Quotes: `'...'` or `"..."`. One kind can hold the other without an escape. Escape character `\`, with C sequences such as `\n`. Long strings: `[[...]]` or `[==[...]==]` with the same count of equal signs on both sides; they can cover several lines, and escapes have no effect inside. |
| Tables | General container type: arrays, sets, records. Maps keys to values. Key = any value except `nil`. Constructor: `t = {gain = 2, offset = 5}`. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-types-and-variables -->

<!-- BEGIN TABLE: masking-subsystems-control-structures -->

| Name | Description |
| --- | --- |
| if, then, else | Runs the `then` branch on true, otherwise the `else` branch. Only `nil` and `false` are false; `0` and `''` are true. `elseif` adds a further test without an extra `end`. Example: `if Dialog:get('mode') == '1' then Icon:text('A') elseif Dialog:get('mode') == '2' then Icon:text('B') else Icon:text('C') end`. |
| for | Form: `for k = first, last, step do ... end`. `k` exists only inside the loop. Default step `1`. Example with three horizontal lines: `for y = -8, 8, 8 do Icon:line({-20, 20}, {y, y}) end`. |

_Source: https://docs.plexim.com/plecs/latest/using-plecs/masking-subsystems/_

<!-- END TABLE: masking-subsystems-control-structures -->

### Notes
- Mask language is Lua. Tables = generic data structure, double-quoted strings, escape backslash.
- Icon drawing API: `Icon:line`, `Icon:text`, `Icon:patch`, plus `IconLib.<device>` shortcuts.
- Domain colors are name-based (`"electrical"`, `"thermal"`, etc.) — auto-adapt in dark mode.
