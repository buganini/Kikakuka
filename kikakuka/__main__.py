#!/usr/bin/env python3
import sys
from pathlib import Path


# ``python kikakuka/`` executes this file outside package context, so expose
# the repository's source modules just as ``python -m kikakuka`` does.
if not __package__ and not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

inputs = sys.argv[1:]
if inputs[:1] == ["--killall"]:
    from kikakuka.process_control import (
        kill_all_cad_instances,
        normalize_cad_application,
    )

    if len(inputs) > 2:
        print("Usage: --killall [freecad|kicad]", file=sys.stderr)
        sys.exit(2)
    try:
        application = normalize_cad_application(
            inputs[1] if len(inputs) == 2 else None)
    except ValueError as exc:
        print(f"--killall: {exc}", file=sys.stderr)
        sys.exit(2)
    sys.exit(kill_all_cad_instances(application=application))
if inputs[:1] == ["--freecadcmd"]:
    from kikakuka.freecad_cli import run_freecadcmd

    sys.exit(run_freecadcmd(inputs[1:]))
if (len(inputs) == 2
        and inputs[0].lower().endswith(".kkkk_asm")
        and inputs[1].lower().endswith((".step", ".stp", ".stl"))):
    from kikakuka.freecad_cli import run_freekicad_export

    sys.exit(run_freekicad_export(inputs[0], inputs[1]))

fabplanner_requested = inputs[:1] == ["--fabplanner"]
if fabplanner_requested:
    inputs = inputs[1:]
if "--open" in inputs or "--fresh" in inputs:
    from kikakuka.pcb_open import open_requested_kicad_files

    open_requested_kicad_files(inputs)
    sys.exit(0)

from kikakuka.differ import *
from kikakuka.workspace import *
from kikakuka.panelizer import *
from kikakuka.gerber import *

if inputs:
    if inputs[0] == "--differ":
        ui = DifferUI(*inputs[1:])
        ui.run()
    elif inputs[0] == "--help" or inputs[0] == "-h":
        print("Usage:")
        print("  # Just open it")
        print(f"  {sys.argv[0]}")
        print()
        print("  # Start Fab Planner")
        print(f"  {sys.argv[0]} --fabplanner [a.kicad_pcb ...]")
        print()
        print("  # Start with PCB files")
        print(f"  {sys.argv[0]} a.kicad_pcb b.kicad_pcb...")
        print()
        print("  # Open KiCad files through the instance manager")
        print(f"  {sys.argv[0]} --open [--fresh] a.kicad_pcb [b.kicad_pcb ...]")
        print("  # --fresh reloads only already-open .kicad_pcb files from disk")
        print()
        print("  # Run the detected FreeCADCmd with pass-through arguments")
        print(f"  {sys.argv[0]} --freecadcmd [arguments ...]")
        print()
        print("  # Stop all same-user KiCad and FreeCAD GUI instances")
        print(f"  {sys.argv[0]} --killall [freecad|kicad]")
        print("  # Warning: unsaved work may be lost")
        print()
        print("  # Headless FreekiCAD assembly export")
        print(f"  {sys.argv[0]} input.kkkk_asm output.step|output.stp|output.stl")
        print()
        print("  # Load file (.kkkk, .kkkk_fab, or legacy .kikit_pnl)")
        print(f"  {sys.argv[0]} a.kkkk_fab")
        print()
        print("  # Start a blank FabPlan that saves to a.kkkk_fab, ignoring any existing content")
        print(f"  {sys.argv[0]} --new a.kkkk_fab")
        print()
        print("  # Headless export for panelization or build variants")
        print(f"  {sys.argv[0]} a.kkkk_fab out.kicad_pcb")
        print()
        print("  # Differ")
        print(f"  {sys.argv[0]} --differ a.kicad_sch b.kicad_sch")
        print(f"  {sys.argv[0]} --differ a.kicad_pcb gerber_folder")
        print(f"  {sys.argv[0]} --differ gerber.zip b.kicad_pcb")
        print()
        print("  # Gerber to KiCAD Conversion")
        print(f"  {sys.argv[0]} gerber.gbr out.kicad_pcb")
        print(f"  {sys.argv[0]} gerber.zip out.kicad_pcb")
        print(f"  {sys.argv[0]} gerber_folder out.kicad_pcb # BOM/CPL will be detected if they are in the folder")
        print()
        print("  # Gerber to KiCAD Conversion with extra BOM/CPL files")
        print(f"  {sys.argv[0]} gerber.zip out.kicad_pcb bom_or_cpl_1.csv bom_or_cpl_2.csv # BOM/CPL files are determined by filename regardless of argument order")
    elif inputs[0] == "--version" or inputs[0] == "-v":
        print(f"Kikakuka v{VERSION}")
        print(f"KiCad {pcbnew.Version()}")
        print(f"KiKit {kikit.__version__}")
        print(f"Shapely {shapely.__version__}")
        print(f"PUI {PUI.__version__} ({PUI_BACKEND})")
    elif inputs[0] == "--new":
        if len(inputs) != 2 or not inputs[1].lower().endswith(PNL_SUFFIX):
            print(f"Usage: {sys.argv[0]} --new a{PNL_SUFFIX}", file=sys.stderr)
            sys.exit(2)
        ui = PanelizerUI()
        ui.state.target_path = os.path.realpath(inputs[1])
        ui.build()
        ui.run()
    elif all([input.endswith(WORKSPACE_SUFFIX) for input in inputs]):
        ui = MainUI(inputs)
        ui.run()
    elif inputs[0].lower().endswith(PNL_SUFFIXES):
        ui = PanelizerUI()
        ui.load(None, inputs[0])
        if len(inputs) > 1:
            ui.build(export=inputs[1], open_export=False)
            sys.exit(0)
        else:
            ui.build()
            ui.run()
    elif len(inputs) >= 2 and (is_gerber_dir(inputs[0]) or is_gerber_zip(inputs[0]) or is_gerber_file(inputs[0])) and inputs[1].endswith(PCB_SUFFIX):
        errors = convert_to_kicad(inputs[0], inputs[1], required_edge_cuts=False, extra_files=inputs[2:])
        if errors:
            print("Errors:")
            for error in errors:
                print(error)
    else:
        ui = PanelizerUI()
        for path in inputs:
            if path.endswith(PCB_SUFFIX) or is_gerber_dir(path) or is_gerber_zip(path) or is_gerber_file(path):
                ui.addFile(path)

        ui.build()
        ui.run()
else:
    if fabplanner_requested or "FABPLANNER" in os.environ:
        ui = PanelizerUI()
        ui.run()
    else:
        ui = MainUI()
        ui.run()
