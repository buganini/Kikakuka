# FreekiCAD

<img src="readme-icon.svg" alt="Logo" width="64" height="64">

FreekiCAD bridges KiCad and FreeCAD, providing a FreeCAD-based workflow for
PCB editing and mechanical assembly.

FreekiCAD and Kikakuka discover each other on demand through local Unix sockets
or Windows named pipes. No board, assembly, or usage data is sent to third
parties. Kikakuka can find open FreeCAD documents and reuse an existing
instance when opening a file; see [CADhoc](https://github.com/buganini/Kikakuka/blob/main/cadhoc/README.md)
for details.

> [!NOTE]
> FreeCAD installed through Snap is not supported. Snap confinement isolates
> the filesystem and local sockets, preventing FreekiCAD from connecting to
> KiCad's IPC endpoint. Selecting the Snap executable manually does not remove
> this isolation; use a non-Snap FreeCAD installation or the official AppImage.
>
> Affected Windows builds expose only one IPC endpoint for multiple instances
> due to [KiCad issue #23994](https://gitlab.com/kicad/code/kicad/-/work_items/23994).
> Close all running KiCad applications before first using Kikakuka or
> FreekiCAD. CADhoc creates a persistent filesystem sentinel that
> makes subsequently launched instances use PID-specific named pipes.
>
> With an older Kikakuka or FreekiCAD release, close all KiCad applications,
> create the `%TEMP%\kicad` directory if it does not exist, and create an empty
> regular file named `%TEMP%\kicad\api.sock`. Leave this sentinel file in place
> for future KiCad launches.

![Bending+Assembly](https://github.com/buganini/Kikakuka/raw/main/demo/freekicad_bending_assembly.png)

## Features

- Opening, importing, or dragging external `.kicad_pcb` files as linked PCB
  objects with automatic source reload
- Adding reloadable linked STEP and native STL mesh objects
- Editing board outlines and synchronizing component placement changes back to
  KiCad
- Optionally importing copper, solder mask, and silkscreen display layers
- Importing solid stiffeners from annotated `F.Stiffener` and `B.Stiffener`
  layers
- Bending flexible PCBs from a KiCad user layer named `FreekiCAD`
- Automatically aligning linked PCBs with matching `CouplerFixed` and
  `CouplerMoving` footprints or an absolute `CouplerAt`
- Assembling linked PCBs, STEP models, and STL meshes with FreeCAD Assembly,
  Manipulator, or direct transforms
- Importing and exporting portable `.kkkk_asm` assembly manifests, including
  flattened FreeCAD Assembly and `App::Link` placements
- Exporting `.kkkk_asm` assemblies or individual `.kicad_pcb` boards to STEP
  or STL with `freecadcmd`
- Running independently of the Kikakuka main program through the local
  per-process CADhoc mesh

## Independent CADhoc deployment

FreekiCAD is packaged and deployed independently from the Kikakuka application.
Its release contains a regular package-local copy of the shared `cadhoc`
package plus `cadhoc_client.py` and `kicad_paths.py`; it never imports
Kikakuka-root modules at runtime. Every FreeCAD process starts its node when the FreekiCAD
package is imported, including FreeCADCmd, so KiCad PCB operations do not
require the Workspace Manager.

When a FreekiCAD request resolves or opens a KiCad PCB, its mesh event carries
the verified editor PID and full IPC socket path. A concurrently running
Kikakuka Instance Manager therefore updates the row and displayed socket
basename automatically. Process discovery and socket inspection remain limited
to current-user editor processes. FreekiCAD-linked operations do not normally
activate the KiCad window. If a pre-existing KiCad lock may show an **Open
Anyway** prompt, CADhoc brings that newly launched KiCad process to
the foreground before waiting for its IPC endpoint. User-initiated file opens
always activate KiCad. On macOS, linked operations restore the originating
FreeCAD process after launch and again when PCB IPC becomes ready because PCB
Editor can activate itself despite LaunchServices' background option. The
complete policy is documented in
[CADhoc](https://github.com/buganini/Kikakuka/blob/main/cadhoc/README.md#file-opening-and-foreground-policy).

`.kicad_pcb` boards, STEP models, and STL meshes remain linked to their external
source files. When an assembly is saved as an `.FCStd` document, that document caches
the generated objects and geometry while retaining each source path so the
linked object can be reloaded. `AutoReload` is enabled by default and can be
disabled independently on each linked object.

By contrast, a `.kkkk_asm` manifest never contains cached objects or generated
geometry. It stores the linked source paths, object settings, placements, and
an optional structured 3D viewport camera, and prefers paths relative to the
manifest, falling back to an absolute path only when a relative path cannot be
represented. On import, relative paths are resolved from the manifest's
directory and every source is loaded fresh. GUI import restores each available
camera field independently after recomputation, skipping invalid or unsupported
fields, while headless STEP/STL export ignores it. This also makes FreekiCAD
useful for assembling external models without KiCad. STL files have
no unit metadata, so linked `StlObject` instances interpret one coordinate unit
as one millimetre by default and expose `LengthPerUnit` for other source units.
`LengthPerUnit` is a FreeCAD length field, so values such as `1 mm`, `1 in`, or
`1 mil` may be entered directly. Portable manifests store its canonical
millimetre value as `LengthPerUnitMM`.

The [FPC assembly example][fpc-assembly-example] shows a `.kkkk_asm` manifest
containing linked KiCad PCB files.

FreeCAD's Open and Import commands and drag-and-drop all create the same linked
`PcbObject` as **FreekiCAD > Add KiCad PCB**. STEP and STL extensions remain
assigned to FreeCAD's built-in importers; use **FreekiCAD > Add STEP** or
**FreekiCAD > Add STL** when a reloadable linked object is wanted. STL models
referenced by KiCad footprints are converted to faceted Part geometry so they
can use the existing component placement and export pipeline.

## Manual Installation

You can install FreekiCAD from Kikakuka's **Add-ons** tab, which installs
FreekiCAD and its required `psutil`, `kicad-python`, and `shapely` packages
together. Kikakuka release builds already contain the addon package. When
running Kikakuka from source, generate the packages with
`python3 build-tools/build_addon_archives.py` (or `make archive-zips`) before using its
Add-ons tab.

FreekiCAD requires FreeCAD 1.0 or later, KiCad 9.0 or later, `psutil>=7.2.2`,
`kicad-python>=0.9.2,<0.10`, and `shapely>=2.0.7`. FreeCAD Addon Manager may not
automatically install packages where its allowed-package list excludes them;
install them manually inside FreeCAD if necessary.

For a fully manual installation:

1. Open **View > Panels > Python Console** in FreeCAD.
2. Run `print(os.path.join(App.getUserAppDataDir(), "Mod"))` to find the addon
   installation directory.
3. Create the `Mod` directory if it does not exist, then copy the `FreekiCAD`
   folder into it.
4. Install the required Python packages inside FreeCAD. This waits for pip to
   finish, then prints its output:

   ```python
   import subprocess,os,sys; print(subprocess.run([os.path.join(os.path.dirname(sys.executable),"python"),"-m","pip","install","kicad-python>=0.9.2,<0.10","shapely>=2.0.7","psutil>=7.2.2"],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout)
   ```

## Headless STEP and STL Export

Use `kkkk_export.py` with FreeCAD's command-line executable to convert a
`.kkkk_asm` assembly or a single `.kicad_pcb` board to STEP or STL without
opening the FreeCAD GUI:

```text
freecadcmd scripts/kkkk_export.py input.kkkk_asm output.step
freecadcmd scripts/kkkk_export.py input.kicad_pcb output.step
freecadcmd scripts/kkkk_export.py input.kkkk_asm output.stl
```

The exporter synchronously loads every object and component model before it
writes the output file. STEP output converts linked STL meshes to faceted
B-Rep solids and rejects meshes that are not closed and manifold; it cannot
recover analytic CAD surfaces from STL triangles. STL output keeps linked STL
objects as meshes and tessellates PCB/STEP Part geometry. Standard STL does not
preserve colors or materials. Assemblies containing only STEP/STL objects need
no KiCad-specific Python dependencies beyond FreekiCAD's core packages. For
assemblies containing KiCad PCB objects, install the KiCad extras above;
FreekiCAD resolves or starts the matching KiCad
instance itself and waits for its IPC API.
Direct `.kicad_pcb` input has the same requirements.

Run `scripts/kkkk_export.py` from the FreekiCAD directory. The actual FreeCAD
user-data directory can be printed from FreeCAD's Python console with
`print(App.getUserAppDataDir())`.

### macOS

```sh
"/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd" scripts/kkkk_export.py input.kkkk_asm output.step
```

### Windows PowerShell

```powershell
& "C:\Program Files\FreeCAD 1.1\bin\FreeCADCmd.exe" scripts/kkkk_export.py input.kkkk_asm output.step
```

For `cmd.exe`, use the same command without the leading `&`.

### Linux

```sh
/usr/bin/freecadcmd scripts/kkkk_export.py input.kkkk_asm output.step
```

When `freecadcmd` is already in `PATH`, its full path can be omitted. For an
AppImage, use its `--console` mode:

```sh
./FreeCAD_1.1-Linux-x86_64.AppImage --console scripts/kkkk_export.py input.kkkk_asm output.step
```

In the platform-specific commands above, `input.kkkk_asm` may be replaced by
`input.kicad_pcb`.

## FreeCAD Assembly Workbench

FreekiCAD `PcbObject`, `StepObject`, and `StlObject` objects can be inserted as
components in FreeCAD's built-in Assembly workbench. Assembly creates an
`App::Link` for each instance, so one linked source may be used multiple times
with independent placements while source-file reloads continue to update its
geometry.

FreeCAD Assembly currently cannot resolve faces belonging to child objects
inside a linked `PcbObject`. The GUI can select a board, component, or connector
face, but the joint resolver stops at the `App::Link` instead of resolving the
child and its Placement. Consequently, joints made from PCB child faces,
including connector faces on bent sections, may not align correctly. This
limitation does not affect direct `App::Link` placement, Manipulator alignment,
coupler-based alignment, or flattened `.kkkk_asm` export. `StepObject` geometry
is stored directly on the linked object and is not subject to this limitation.
`StlObject` supports direct placement but mesh facets do not provide the same
stable analytic faces as STEP for precision Assembly joints.
Use the Manipulator workbench when a PCB child or bent-section face cannot be
aligned with an Assembly joint.

When exporting `.kkkk_asm`, the selection determines which placement is
exported:

- Selecting an original `PcbObject`, `StepObject`, or `StlObject` exports that
  source object's own Placement.
- Selecting an `App::Link` exports its linked source at the instance's final
  global placement.
- Selecting an `Assembly::AssemblyObject` recursively expands its direct and
  nested Links. Multiple Links to the same source are exported as separate
  manifest entries at their respective final global placements.

An Assembly or Link export is a flattened placement snapshot. The manifest
does not preserve `App::Link` objects, joints, constraints, remaining degrees
of freedom, or Assembly hierarchy. Importing it creates independent linked
objects at the solved positions. For a PCB exported through an `App::Link`,
the manifest entry sets `SnapToCoupler` to false so coupler alignment cannot
replace the Assembly placement. This does not change `SnapToCoupler` on the
source object in the current FreeCAD document.

## Coupler-Based PCB Alignment

The following video demonstrates coupler-based alignment:

### Tutorial Video

[![Kikakuka/FreekiCAD – STL/STEP and KiCad PCB Assembly](https://img.youtube.com/vi/geRS6CZaJ4s/0.jpg)](https://www.youtube.com/watch?v=geRS6CZaJ4s)

![Coupler-Arguments](https://github.com/buganini/Kikakuka/raw/main/demo/coupler-args.png)

Use the bundled `CouplerFixed` and `CouplerMoving` KiCad footprints to align
two linked PCBs. Place `CouplerFixed` on the reference board and
`CouplerMoving` on the board that should move, then give both footprints the
same KiCad reference. FreekiCAD moves the entire `CouplerMoving` board so the
two coupler planes meet face-to-face. `SnapToCoupler` is enabled by default on
linked PCB objects; disable it to exclude a board from automatic alignment.

Alternatively, place one `CouplerAt` footprint on a PCB to align its plane
with the absolute FreeCAD world coordinates stored in its `TargetX`,
`TargetY`, and `TargetZ` properties. All three default to `0 mm`, which
places the plane at the world origin.
Usually place `CouplerAt` on B.Cu so the PCB bottom surface is positioned at
`TargetZ`; use F.Cu only when the top surface should be the reference.
A PCB may use only one positioning source: one `CouplerMoving` or one
`CouplerAt`. Alignment is
recalculated in dependency order after linked boards reload and uses the
coupler planes after flexible-PCB bending.

FreekiCAD treats `CouplerFixed`, `CouplerMoving`, and `CouplerAt` as
positioning markers and does not import any 3D models attached to those
footprints. This keeps the optional KiCad 3D Viewer helper models out of the
FreeCAD assembly.

The plane is defined by the footprint position, board side, rotation, and
custom footprint properties:

- `CouplerFixed` and `CouplerMoving` use `Z` to offset the plane origin along
  the PCB surface normal. The origin starts at the PCB surface, including
  board thickness on the front side, and the direction is reversed on the
  back side.
- `Offset` moves the plane origin on the PCB surface in the direction shown by
  the footprint triangle. Both `Z` and `Offset` default to `0 mm`; unitless
  values are millimetres, and `mm`, `cm`, `in`, `mil` (`0.001 in`), and `um`/`µm`
  are supported.
- `Tilt` rotates the plane around its local X axis, in degrees, and defaults
  to `0`. Placement applies the footprint pose, `Offset`, `Z`, then `Tilt`;
  the tilt axis passes through the offset origin and does not redirect either
  displacement.

`CouplerAt` also has `TargetX`, `TargetY`, and `TargetZ` properties for its
absolute FreeCAD world target. All three default to `0 mm`; unitless values
are millimetres, and `mm`, `cm`, `in`, `mil` (`0.001 in`), and `um`/`µm` are
supported.
It has no local `Z` property. B.Cu is recommended for the usual bottom-surface
placement at `TargetZ`; use F.Cu only to reference the top surface.

Each coupler is represented by a FreeCAD child object whose plane marker is
hidden by default and can be shown for inspection. Its footprint-position and
`Z`/`Offset`/`Tilt` properties are
editable in FreeCAD; edits update alignment immediately and are written back
to the live KiCad footprint. Older footprints without `Offset` load with a
zero offset; the field is created automatically when `Offset` is first edited
in FreeCAD. FreekiCAD also checks the live KiCad document
every second, so unsaved position, side, rotation, and plane-property edits
update the marker
and alignment; `CouplerAt` target edits update its absolute alignment as well.
Adding or removing couplers, or changing their identity, takes
effect after reloading the PCB.

The footprints are available in Kikakuka's
[`kicad-addon/library` directory][coupler-library].

## Flexible PCB Stiffener

![Stiffener](https://github.com/buganini/Kikakuka/raw/main/demo/freekicad_stiffener.png)

Rename KiCad user layers to `F.Stiffener` and/or `B.Stiffener`
(case-insensitive). Each closed rectangle, circle, polygon, or connected
line/arc outline is imported as one stiffener area, regardless of its KiCad
display-fill setting. Put one text annotation inside each area and separate
properties with `/` or newlines:

```text
Name=Tail reinforcement
Material=Polyimide
Color=#C87518
Opacity=0.65
Thickness=25 um
```

`Material` and `Thickness` are required. `Name`, `Color`, and `Opacity` are
optional and property names are case-insensitive. A non-empty `Name` becomes
the suffix of the FreeCAD child name and label (`F_Stiffener_<Name>` or
`B_Stiffener_<Name>`) and is included in warning messages. Thickness accepts
`mm`, `cm`, `in`, `mil` (`0.001 in`), and `um`; a unitless value is interpreted as
millimetres.

| Material | Default color | Default opacity |
| --- | --- | ---: |
| `FR4` | `#C8B45A` | `0.90` |
| `Polyimide` | `#C87518` | `0.65` |
| `Stainless_Steel` | `#A7ADB4` | `1.00` |
| `3M468` | `#F2E3BD` | `0.28` |
| `tesa8854` | `#EEE8D8` | `0.45` |
| `3M9077` | `#DDE8EE` | `0.30` |

Other material names are accepted with a warning. When `Color` or `Opacity`
is omitted for an unlisted material, the corresponding `Polyimide` default is
used.

Front and back stiffeners extend outward from the corresponding finished board
surface. The silkscreen's viewport-only depth bias does not move them. Pad,
via, and explicit mask-graphic openings on `F.Mask` are cut through front
stiffeners, while `B.Mask` openings are cut through back stiffeners. This still
applies when `ImportSolderMask` is disabled.

Stiffener thickness is additive outside the finished PCB; it is not included
in the board thickness and is never subtracted from the board body.

Stiffeners remain rigid during flexible-PCB bending. If a stiffener overlaps a
full bend band, FreekiCAD prints a warning containing its name, the bend name,
and the overlap area. If an area contains multiple property-text objects, it is
reported as an error and skipped. Invalid annotations and annotations outside
an area are also errors; unannotated areas are skipped with a warning. The
[FPC sample board][fpc-sample] contains a complete stiffener example.

## Flexible PCB Bending
### Tutorial Video

[![Kikakuka/FreekiCAD – Flexible PCB Bending](https://img.youtube.com/vi/iNXvksXA2hA/0.jpg)](https://www.youtube.com/watch?v=iNXvksXA2hA)

<!--
![Flexible PCB bending](https://github.com/buganini/Kikakuka/raw/main/demo/freekicad_fpc.png)
-->

Rename an unused KiCad user layer to `FreekiCAD` (case-insensitive). This is
the layer name used for flexible-PCB bending. Draw each bend as a line segment
on that layer, then add parameter text on the same layer within `0.1 mm` of
either endpoint, for example:

```text
a=-70 r=0.5
```

Alternatively, specify the complete bend span instead of the radius:

```text
a=-70 s=0.61
```

- `a` is the bend angle in degrees.
- `r` is the bend radius.
- `s` is the full bend span; when `r` is omitted, FreekiCAD
  derives the radius from `s`, the angle, and the KiCad stackup thickness.

Both `r` and `s` accept `mm`, `cm`, `um` (also `µm`/`μm`), `in`, and `mil`.
Unitless lengths are millimetres; suffixes are case-insensitive and may be
separated from the number by whitespace. For example, `r=0.05cm`, `r=500um`,
and `r=0.5mm` are equivalent. If both `r` and `s` are present, `r` takes
precedence. Unsupported units are rejected rather than treated as millimetres.

Parameters may appear in any order, with whitespace on either side of `=`
and between the number and its unit. These examples all specify a 5 mm radius
and a 60-degree bend:

```text
a=60 r=5mm
r= 5 mm a=60
r  =  5 mm   a  =  60
```

Each imported bend line becomes a FreeCAD child object with editable `Angle`,
`Radius`, and `Active` properties. A line without parameter text still loads
and can be configured in FreeCAD. Use the linked PCB object's `EnableBending`
property to toggle all deformation.

The board solid, components, copper, solder mask, silkscreen, and coupler
markers follow the resulting bend geometry. Stiffeners stay rigid and generate
a warning when they overlap a bend band. The [FPC sample board][fpc-sample]
contains both bending and stiffener examples.

## Upstream

This repository is a release mirror. Development takes place in the
[FreekiCAD directory of the Kikakuka repository][upstream].

[upstream]: https://github.com/buganini/Kikakuka/tree/main/FreekiCAD
[coupler-library]: https://github.com/buganini/Kikakuka/tree/main/kicad-addon/library
[coupler-screenshots]: https://github.com/buganini/Kikakuka/tree/main#coupler-based-pcb-alignment
[fpc-assembly-example]: https://github.com/buganini/Kikakuka/blob/main/samples/fpc-assembly.kkkk_asm
[fpc-sample]: https://github.com/buganini/Kikakuka/blob/main/samples/fpc.kicad_pcb
