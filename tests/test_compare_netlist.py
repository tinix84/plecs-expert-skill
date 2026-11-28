import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/plecs-layout/scripts"))
import compare_netlist  # noqa: E402
import layout  # noqa: E402


def rc_model(*, r_at=(200, 100), r_value="1", use_label=False, swap=False, via=None):
    """Source V1, resistor R1, capacitor C1 to ground, a Goto/From pair to a scope."""
    sheet = layout.Sheet()
    sheet.add("DCVoltageSource", "V1", (100, 150), "up", params={"V": "10"})
    sheet.add("Resistor", "R1", r_at, params={"R": r_value})
    sheet.add("Capacitor", "C1", (300, 150), "up", params={"C": "1e-6", "v_init": "0"})
    sheet.add("Ground", "G1", (100, 220), "up", show_name=False)
    sheet.add("Ground", "G2", (300, 220), "up", show_name=False)
    sheet.add("Voltmeter", "Vm", (380, 150), "up")
    sheet.add("Scope", "Scope", (520, 150))
    sheet.goto("Goto_v", "vc", (430, 150))
    sheet.from_("From_v", "vc", (480, 150))
    sheet.wire(("V1", 1), ("R1", 2), via=via)
    if use_label:
        sheet.label("L_a", "out", (260, 100))
        sheet.label("L_b", "out", (300, 80))
        sheet.wire(("R1", 1), ("L_a", 1))
        sheet.wire(("L_b", 1), ("C1", 1))
    else:
        sheet.wire(("R1", 1), ("C1", 1))
    sheet.wire(("C1", 1), ("Vm", 1))
    sheet.wire(("V1", 2), ("G1", 1))
    sheet.wire(("C1", 2), [("G2", 1), ("Vm", 2)] if not swap else [("G2", 1), ("Vm", 1)])
    sheet.signal(("Vm", 3), ("Goto_v", 1))
    sheet.signal(("From_v", 1), ("Scope", 1))
    return sheet.model("t")


def test_layout_only_change_is_equal():
    old = rc_model()
    new = rc_model(r_at=(220, 60), via=[(100, 60)])

    assert compare_netlist.compare(old, new) == []


def test_wire_replaced_by_label_pair_is_equal():
    assert compare_netlist.compare(rc_model(), rc_model(use_label=True)) == []


def test_moved_terminal_is_reported():
    findings = compare_netlist.compare(rc_model(), rc_model(swap=True))

    assert any("net only in" in f for f in findings)


def test_changed_parameter_is_reported():
    findings = compare_netlist.compare(rc_model(), rc_model(r_value="2"))

    assert findings == ["component /R1 differs: R '1' -> '2'"]


def test_removed_component_is_reported():
    old = rc_model()
    new = old.replace('Name          "Scope"', 'Name          "Scope2"')

    findings = compare_netlist.compare(old, new)

    assert "component /Scope only in the old model" in findings
    assert "component /Scope2 only in the new model" in findings


def test_cli_exit_codes(tmp_path):
    old, same, other = tmp_path / "old.plecs", tmp_path / "same.plecs", tmp_path / "other.plecs"
    old.write_text(rc_model())
    same.write_text(rc_model(r_at=(220, 60)))
    other.write_text(rc_model(swap=True))

    assert compare_netlist.main([str(old), str(same)]) == 0
    assert compare_netlist.main([str(old), str(other)]) == 1
