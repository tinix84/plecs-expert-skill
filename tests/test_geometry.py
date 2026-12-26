import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/plecs-layout/scripts"))
import autolayout  # noqa: E402
import geometry  # noqa: E402
import lint_schematic  # noqa: E402
import plecs_file  # noqa: E402
import preview  # noqa: E402


@pytest.mark.parametrize(
    ("params", "terminals"),
    [
        ({"NumInputs": "1", "NumOutputs": "1"}, {"1": (100, 165), "2": (100, 235)}),
        (
            {"NumInputs": "[1 1]", "NumOutputs": "[1 1]"},
            {"1": (105, 165), "2": (95, 165), "3": (105, 235), "4": (95, 235)},
        ),
    ],
)
def test_cscript_calibrated_variant_has_terminals(params, terminals):
    shape = geometry.shape("CScript", (100, 200), "right", False, params)

    assert shape.measured
    assert shape.terminals == terminals


def test_known_kind_unknown_variant_is_unmeasured():
    params = {"@Axes": "99"}
    shape = geometry.shape("Scope", (100, 200), params=params)
    assert not shape.measured

    netlist = autolayout.Netlist()
    netlist.part("scope99", "Scope", params, zone="control")
    _, report = netlist.layout(zones=["control"])

    assert report["unmeasured"] == ["Scope"]
    assert report["geometry_coverage"] == [
        {
            "component": "scope99",
            "kind": "Scope",
            "variant": "99in",
            "direction": "right",
            "flip": False,
            "reason": "variant '99in' is not calibrated",
        }
    ]


def test_cscript_scalar_width_and_vector_port_count_are_distinct():
    scalar = {"NumInputs": "7", "NumOutputs": "1"}
    vector = {"NumInputs": "[1 1 1]", "NumOutputs": "1"}

    assert geometry.variant_of("CScript", scalar) == "1in1out"
    assert geometry.shape("CScript", (100, 200), params=scalar).measured
    assert geometry.variant_of("CScript", vector) == "3in1out"
    assert not geometry.shape("CScript", (100, 200), params=vector).measured


def test_cscript_zero_ports_are_explicitly_unmeasured():
    params = {"NumInputs": "0", "NumOutputs": "1"}

    assert geometry.variant_of("CScript", params) == "0in1out"
    assert not geometry.shape("CScript", (100, 200), params=params).measured


def test_cscript_parameter_expressions_are_reported_as_unresolved():
    params = {"NumInputs": "input_count", "NumOutputs": "1"}

    assert not geometry.shape("CScript", (100, 200), params=params).measured
    issue = geometry.coverage_issue("CScript", params)
    assert issue["reason"] == "C-Script port parameters must be literal widths or vectors"


def test_component_shape_uses_parsed_component_parameters():
    component = plecs_file.parse('''Component {
  Type CScript
  Name "Controller"
  Position [100, 200]
  Direction up
  Parameter {
    Variable "NumInputs"
    Value "1"
  }
  Parameter {
    Variable "NumOutputs"
    Value "1"
  }
}''').children[0]

    resolved = geometry.component_shape(component)

    assert resolved.measured
    assert resolved.terminals == geometry.shape(
        "CScript", (100, 200), "up", params={"NumInputs": "1", "NumOutputs": "1"}
    ).terminals


def test_component_shape_reads_top_level_scope_axes():
    component = plecs_file.parse('''Component {
  Type Scope
  Name "View"
  Position [100, 200]
  Direction right
  Axes "2"
}''').children[0]

    assert geometry.component_params(component) == {"@Axes": "2"}
    assert geometry.component_shape(component).measured


def test_subsystem_shape_uses_serialized_frame_and_ordered_terminal_positions():
    component = plecs_file.parse('''Component {
  Type Subsystem
  Name "Controller"
  Position [100, 200]
  Direction up
  Flipped off
  Frame [-25, -15; 25, 15]
  Terminal {
    Type Input
    Position [-25, 0]
    Direction left
    Index "1"
  }
  Terminal {
    Type Output
    Position [29, 0]
    Direction right
    Index "1"
  }
  Terminal {
    Type Input
    Position [0, -15]
    Direction up
    Index "2"
  }
  Schematic {
    Component {
      Type Gain
      Name "NestedGain"
      Position [80, 90]
    }
  }
}''').children[0]

    resolved = geometry.component_shape(component)

    assert resolved.measured
    assert resolved.box == (75, 185, 125, 215)
    assert resolved.terminals == {
        "1": (75, 200),
        "2": (129, 200),
        "3": (100, 185),
    }
    assert geometry.component_coverage_issue(component) is None
    assert lint_schematic._shape(component) == resolved
    svg = preview.render(plecs_file.schematic(plecs_file.parse(
        f"Plecs {{\n  Schematic {{\n{plecs_file.dump(component)}  }}\n}}"
    )))
    assert '<rect x="75.0" y="185.0" width="50.0" height="30.0"' in svg
    assert '<circle cx="75.0" cy="200.0"' in svg


def test_subsystem_shape_requires_frame_and_terminal_records():
    component = plecs_file.parse('''Component {
  Type Subsystem
  Name "Unknown"
  Position [0, 0]
  Direction up
  Terminal {
    Type Input
    Direction left
  }
}''').children[0]

    resolved = geometry.component_shape(component)

    assert not resolved.measured
    assert resolved.terminals == {}
    assert "Frame" in geometry.component_coverage_issue(component)["reason"]


def test_subsystem_shape_rejects_unverified_orientation():
    component = plecs_file.parse('''Component {
  Type Subsystem
  Name "Rotated"
  Position [0, 0]
  Direction right
  Flipped off
  Frame [-25, -15; 25, 15]
  Terminal {
    Type Input
    Position [-25, 0]
    Direction left
  }
}''').children[0]

    assert not geometry.component_shape(component).measured
    assert geometry.component_coverage_issue(component)["reason"] == (
        "Subsystem geometry is verified only for Direction up, Flipped off"
    )


def test_text_estimate_inset_covers_measured_controller_label_dimensions():
    # PLECS 4.9.8 at ZoomFactor 1; see the external visual-measurement worksheet.
    measurements = {"Ref": (16, 8), "controller_output": (67, 9)}

    for text, (measured_width, measured_height) in measurements.items():
        x0, y0, x1, y1 = geometry.estimate_text_box(text, (0, 0))

        assert measured_width <= (x1 - x0) - 2 * geometry.TEXT_MARGIN
        assert measured_height <= (y1 - y0) - 2 * geometry.TEXT_MARGIN


def test_three_input_mux_has_four_distinct_measured_terminals():
    # Retained calibration PDF: the input arrows lie inside the narrow Mux body.
    shape = geometry.shape("SignalMux", (0, 0), params={"Width": "3"})
    assert shape.measured
    assert shape.terminals == {"1": (10, 0), "2": (-5, -10),
                               "3": (-5, 0), "4": (-5, 10)}


ORIENTATIONS = [f"{d}/{f}" for d in ("right", "down", "left", "up") for f in ("off", "on")]


def _rotated(point, direction, flipped):
    """Carry a right/off offset into another orientation, as PLECS does."""
    x, y = point
    quarter_turns = {"right": 0, "down": 1, "left": 2, "up": 3}[direction]
    if flipped:
        y = -y
        quarter_turns += 2
    for _ in range(quarter_turns % 4):
        x, y = -y, x
    return x, y


@pytest.mark.parametrize("flipped", [False, True])
@pytest.mark.parametrize("direction", ["right", "down", "left", "up"])
@pytest.mark.parametrize("width", [2, 3, 4])
@pytest.mark.parametrize("kind", ["SignalMux", "SignalDemux"])
def test_mux_and_demux_rotate_rigidly_in_every_orientation(kind, width, direction, flipped):
    # Terminal 1 is the bus side. The others are 10 px apart, centred on the block.
    base = {"1": (10, 0)}
    base.update({str(i + 2): (-5, 10 * i - 5 * (width - 1)) for i in range(width)})
    corners = [_rotated(c, direction, flipped) for c in ((-5, -5 * width), (10, 5 * width))]
    xs, ys = zip(*corners)

    shape = geometry.shape(kind, (0, 0), direction, flipped, {"Width": str(width)})

    assert shape.measured
    assert shape.terminals == {n: _rotated(p, direction, flipped) for n, p in base.items()}
    assert shape.box == (min(xs), min(ys), max(xs), max(ys))


@pytest.mark.parametrize("orientation", ORIENTATIONS)
@pytest.mark.parametrize(
    ("kind", "params", "inputs"),
    [("Product", {"Inputs": "2"}, ("2", "3")), ("Scope", {"@Axes": "2"}, ("1", "2"))],
)
def test_two_input_product_and_scope_inputs_are_20_px_from_the_centre(kind, params, inputs, orientation):
    # Measured in the PLECS 4.9 window: the same distance as the inputs of a two-input Sum.
    direction, flip = orientation.split("/")

    shape = geometry.shape(kind, (0, 0), direction, flip == "on", params)

    expected = [_rotated(p, direction, flip == "on") for p in ((5, -20), (-5, -20))]
    assert [shape.terminals[n] for n in inputs] == expected
    assert all(shape.box[0] <= x <= shape.box[2] and shape.box[1] <= y <= shape.box[3]
               for x, y in expected)


# Terminals in right/off, measured on the detail sheet of PLECS 4.9.
DETAIL_TERMINALS = [
    ("ThreePhaseMeter", {}, {"1": (10, -15), "2": (0, -15), "3": (-10, -15),
                             "4": (10, 15), "5": (0, 15), "6": (-10, 15),
                             "7": (20, -5), "8": (20, 5), "9": (-20, 0)}),
    ("ToFile", {}, {"1": (-25, 0)}),
    ("SignalSwitch", {}, {"1": (20, 0), "2": (-20, -5), "3": (-20, 5), "4": (0, -20)}),
    ("RelationalOperator", {}, {"1": (-20, -5), "2": (-20, 5), "3": (20, 0)}),
    ("TriangleGenerator", {}, {"1": (20, 0)}),
    ("Scope", {"@Axes": "4"}, {"1": (15, -20), "2": (5, -20), "3": (-5, -20), "4": (-15, -20)}),
    ("CScript", {"NumInputs": "[1 1]", "NumOutputs": "[1 1]"},
     {"1": (5, -35), "2": (-5, -35), "3": (5, 35), "4": (-5, 35)}),
    ("CScript", {"NumInputs": "[1 1 1 1]", "NumOutputs": "[1 1]"},
     {"1": (15, -35), "2": (5, -35), "3": (-5, -35), "4": (-15, -35), "5": (5, 35), "6": (-5, 35)}),
]


@pytest.mark.parametrize("orientation", ORIENTATIONS)
@pytest.mark.parametrize(("kind", "params", "terminals"), DETAIL_TERMINALS)
def test_blocks_of_the_detail_sheet_have_all_terminals_in_every_orientation(kind, params, terminals, orientation):
    direction, flip = orientation.split("/")

    shape = geometry.shape(kind, (0, 0), direction, flip == "on", params)

    assert shape.measured
    assert shape.terminals == {n: _rotated(p, direction, flip == "on") for n, p in terminals.items()}
    x0, y0, x1, y1 = shape.box
    assert all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in shape.terminals.values())


def _extractor():
    pytest.importorskip("pymupdf", reason="maintainer dependency of the extractor")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "maintainer/geometry"))
    import extract_geometry
    return extract_geometry


def _printed(orientation, terminals):
    """An orientation cell as (box, points), from (x, y, kind) terminals given in 'right/off'.
    The box reaches from the centre to the terminals, as for port markers at the outline."""
    direction, flip = orientation.split("/")
    points = [(*_rotated((x, y), direction, flip == "on"), kind) for x, y, kind in terminals]
    xs, ys = [0, *(p[0] for p in points)], [0, *(p[1] for p in points)]
    return [min(xs), min(ys), max(xs), max(ys)], points


def test_extractor_rounds_a_rigid_block_the_same_in_every_orientation():
    # Only right/off prints the first terminal below the 12.5 px rounding limit. It is 2.6 px off
    # the others, which is the largest difference in the real print. The terminals have no mirror
    # symmetry, and their order differs, so they must be turned back and matched by position.
    printed = {o: _printed(o, [(-5, 5, "sig"), (-5, -13, "elec")]) for o in ORIENTATIONS}
    printed["right/off"] = _printed("right/off", [(-5, -10.4, "elec"), (-5, 5, "sig")])

    settled = _extractor().snap_orientations(printed)

    for orientation in ORIENTATIONS:
        assert settled[orientation] == _printed(orientation, [(-5, -15, "elec"), (-5, 5, "sig")]), orientation


def test_extractor_keeps_the_measured_points_of_a_block_that_does_not_rotate_rigidly():
    # When the block is upright, its terminal is one grid step closer to the centre.
    def cells(level, upright, y):
        return {o: _printed(o, [(level if o[0] in "rl" else upright, y, "sig")]) for o in ORIENTATIONS}

    assert _extractor().snap_orientations(cells(-19.6, -15.4, 4.7)) == cells(-20, -15, 5)


GREEN, BLACK, WHITE = (0.0, 0.698, 0.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
FRAME = (-15, -15, 15, 15)


def _drawing(box, fill=BLACK, ops="llll"):
    """A printed path as the extractor sees it: its PyMuPDF record and its box."""
    return {"fill": fill, "items": [(op,) for op in ops]}, box


def test_extractor_does_not_let_the_first_terminal_dot_enlarge_the_outline():
    # At a small print scale the round dot next to terminal 1 has straight lines only. It lies
    # outside the port arrows, so as a part of the outline it would hide them.
    arrow = (1, -19, 10, -14)
    items = [_drawing(FRAME), _drawing((8, -21, 11, -18), ops="lllll"), _drawing(arrow, GREEN)]

    assert _extractor().classify(items)[2] == [arrow]


def test_extractor_does_not_let_green_symbol_graphics_enlarge_the_outline():
    # The green waveform of a Triangle Generator reaches to the tip of the output arrow.
    arrow = (14, -3, 19, 3)
    items = [_drawing(FRAME), _drawing((-12, -10, 19, 10), GREEN), _drawing(arrow, GREEN)]

    assert _extractor().classify(items)[2] == [arrow]


def test_extractor_reads_signal_switch_contacts_as_graphics_and_arrows_as_ports():
    contacts = [(9, 0, 15, 2), (-15, -5, -10, -3)]
    arrows = [(14, -3, 19, 3), (-19, -9, -14, -2), (-19, 2, -14, 9), (-3, -19, 4, -14)]
    items = [_drawing(FRAME), *(_drawing(r, GREEN) for r in contacts + arrows)]

    body, _, ports, _ = _extractor().classify(items)

    assert ports == arrows
    assert body == [FRAME, *contacts]


@pytest.mark.parametrize("dimmed", [(0.702, 0.910, 0.702), (0.639, 0.745, 0.639)])
def test_extractor_reads_the_port_arrow_of_a_disabled_block(dimmed):
    # PLECS draws a commented-out block in dimmed colours. The first value is from the PDF print,
    # the second from the SVG export.
    arrow = (-24, -3, -19, 4)
    items = [_drawing((-20, -10, 20, 10), (0.7, 0.7, 0.7)), _drawing(arrow, dimmed)]

    assert _extractor().classify(items)[2] == [arrow]


def test_extractor_reads_the_stroked_markers_of_an_svg_export():
    # The print turns every line into a filled shape. The SVG export keeps the port arrows as
    # green lines, and fills the disc of an open electrical terminal with light grey.
    arrow, disc = (15, -3, 19, 3), (-22, -2, -18, 2)
    items = [({"fill": None, "color": BLACK, "items": [("l",)] * 4}, FRAME),
             ({"fill": None, "color": GREEN, "items": [("l",)] * 2}, arrow),
             ({"fill": (0.753, 0.753, 0.753), "color": BLACK, "items": [("c",)] * 4}, disc)]

    body, circles, ports, _ = _extractor().classify(items)

    assert (body, circles, ports) == ([FRAME], [disc], [arrow])


def test_extractor_does_not_merge_a_signal_lead_line_with_its_port_arrow():
    # The green leads of a Three-Phase Meter are shorter than a marker, and they end in the arrow.
    lead, arrow = (10, -5, 18, -5), (15, -8, 19, -2)
    items = [_drawing((-15, -15, 12, 15)), _drawing(lead, GREEN, "l"), _drawing(arrow, GREEN, "ll")]

    body, _, ports, _ = _extractor().classify(items)

    assert ports == [arrow]
    assert lead in body


@pytest.mark.parametrize("scale", [0.07, 0.28])
def test_extractor_finds_the_fiducial_corners_at_any_print_scale(scale):
    pymupdf = pytest.importorskip("pymupdf", reason="maintainer dependency of the extractor")

    def line(x0, y0, x1, y1):
        return {"rect": pymupdf.Rect(*(v * scale for v in (x0, y0, x1, y1)))}

    corners = [(100, 100), (2100, 2600)]
    drawings = [line(1000, 1000, 1060, 1001)]   # a 60 px wire in a cell must not be taken
    for x, y in corners:
        drawings += [line(x, y, x + 60, y + 1), line(x, y, x + 1, y + 40),
                     line(x - 50, y + 90, x - 30, y + 91), line(x + 70, y + 90, x + 90, y + 91)]

    found = _extractor().find_fiducials(drawings, corners)

    for point, corner in zip(found, corners):
        assert point == pytest.approx([v * scale for v in corner], abs=1e-3)
