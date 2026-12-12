# 8.4.2:
* FabPlanner
    * Export frame tooling holes with the configured diameter instead of always 1 mm #37
* Source and packaging
    * Package Windows builds from checkouts without Git symlink support: add-on archives follow Git's symlink placeholders or use materialized copies, and the application build stops with instructions instead of silently omitting modules such as `cadhoc.kicad_compat`

# 8.4.1:
* Source and packaging
    * Require kicad-python 0.9.3 or later in the 0.9 release series for Kikakuka and the KiCad plugin
    * Require kicad-python 0.9.2 or later in the 0.9 release series for the FreekiCAD workbench, matching the version FreeCAD's add-on constraints currently allow

# 8.4:
* CADhoc
    * Rename the shared Instance Manager coordination library to CADhoc and add dedicated icon assets and Python API documentation
    * Add a confirmation-protected **Close All FreeCAD/KiCad** action for same-user KiCad and FreeCAD GUI instances
    * List running Fab Planner and Differ windows with their documents in Instance Manager, separating generic application registration from CAD file opening
* Command Line
    * Allow `--killall` to optionally stop only FreeCAD or KiCad, accepting the application name case-insensitively
    * Add `--new a.kkkk_fab` to start a blank FabPlan that saves to the given path without loading its existing content
* Workspace Manager
    * Rename the **Add-ons** tab to **Integration**
    * Start **New FabPlan** blank even when an existing file is chosen in the save dialog, and keep the Workspace Manager open after **Open FabPlan** #36
* FabPlanner
    * Place PCBs dropped onto the canvas at the drop position
* FreekiCAD
    * Show the finished stackup thickness in the PCB object's tree description
    * Prevent translucent substrate triangles from washing through outer copper in close perspective views using a constant viewport depth offset on the substrate, without changing stackup geometry or silkscreen rendering
    * Composite translucent solder mask after the substrate while preserving transparent triangle rendering, and separate outer copper from the substrate in viewport depth
    * Stabilize zero-thickness copper, solder mask, and silkscreen using outward surface orientation, constant polygon offsets, and a 5 µm camera-space silk correction during rendering; close views retain lettering and component occlusion without changing model dimensions
    * Save and best-effort restore each active structured 3D camera field independently in `.kkkk_asm` manifests while keeping headless exports GUI-independent
* Differ
    * Draw the comparison cursor at the correct position in flipped board view
    * Preserve the visible board area and comparison cursor position when toggling **Flip Board View**
    * Ask before also applying a dropped file to the empty opposite side
* Gerber Conversion
    * Apply dark and clear polarity across strokes, flashes, regions, and aperture macros when converting Gerber layers
* Source and packaging
    * Support both `python -m kikakuka` and `python kikakuka/` through the package entry point
    * Move Kikakuka runtime modules and the maintained `pcb_tools` submodule under `kikakuka/`
    * Group build scripts under `build-tools/` and screenshots and recording scripts under `demo/`
    * Require QPUIQ 1.11 for portable drag-and-drop events and structured file dialog filters

# 8.3.4:
* Add-on Management
    * Discover host KiCad installations and query their versions using the original desktop environment when running from a Linux AppImage

# 8.3.3:
* Add-on Management
    * Preserve FreeCAD's writable AdditionalPythonPackages directory when its pip helper removes the installation target, preventing dependency installation from modifying a read-only AppImage
    * Show pip's error details when FreekiCAD dependency installation fails

# 8.3.2:
* Add-on Management
    * Isolate FreeCAD add-on helper commands from Kikakuka's Python, Qt, and library settings on all platforms, preventing runtime conflicts during FreekiCAD installation, update, status checks, and removal from Linux AppImage builds

# 8.3.1:
* Command Line
    * Add `--freecadcmd` to pass arguments through to the detected FreeCAD console executable
    * Export `.kkkk_asm` assemblies directly to STEP, STP, or STL through the bundled FreekiCAD exporter and detected FreeCAD console
    * Add `--killall` to stop all same-user KiCad and FreeCAD GUI instances, escalating from terminate to kill when necessary
* Workspace Manager
    * Open PCB, schematic, and project files with their matching editor when a custom KiCad AppImage is selected
    * Ignore transient `.mount_*` paths from running KiCad AppImages so they are not shown or selected as duplicate installations
* Linux
    * Register persistent launchers and icons for Workspace Manager, Fab Planner, and Differ so docks identify and reopen each tool correctly from source and AppImage builds
    * Add a dedicated `--fabplanner` launch mode used by the Fab Planner desktop entry
    * Keep PyInstaller's bootloader paired with the bundled glibc to prevent startup crashes after the AppDir is relocated
    * Use `opencv-python-headless` and discard stale OpenCV Qt plugin paths before creating PySide6 windows
    * Use Qt file dialogs inside AppImages to avoid loading incompatible host GTK image helpers
* Windows Development
    * Add `tools/materialize-symlinks.ps1` to replace tracked symlinks with working-tree copies on systems without symlink checkout support
* Documentation
    * Convert the main SVG icon's text to paths while retaining an editable Inkscape source
    * Revise the project title, feature descriptions, quick navigation, source-install requirements, and CLI examples, and fix README links
    * Add panelization video links and refine the Fab Planner panelization recording script

# 8.3:
* FabPlanner
    * Add a distinct application and window icon for FabPlanner
    * Merge collinear Edge.Cuts segments after panel outline serialization, eliminating 2 µm splits introduced at auto-tab seams
    * Add an **Open in KiCad** action for selected KiCad PCB sources, opening and focusing them through Instance Manager
    * Avoid a redundant full-board shape query before refreshing an already-open exported panel in KiCad
    * Preserve the canvas scale when only its width or height changes, refitting after both dimensions change
* Differ
    * Add a distinct application and window icon for Differ
* FreekiCAD
    * Add a distinct icon for the FreeCAD Addon and workbench, with a matching **Open in FreeCAD** KiCad plugin icon
    * Restore FreeCAD after background linked-PCB launches activate KiCad on macOS, while keeping a possible **Open Anyway** prompt visible until resolved
    * Rename the PCB context-menu action from **Goto KiCad** to **Open in KiCad**
    * Include Edge.Cuts holes in the editable FreeCAD board-outline sketch #35
* Gerber Conversion
    * Skip blank BOM/CPL rows and report invalid data rows without aborting conversion
    * Preserve modal G02/G03 interpolation within Gerber regions so circular clearances do not become polygons

# 8.2:
* Cross-platform
    * Test the KiCad/FreeCAD add-on and Instance Manager workflows on Linux (X11), macOS, and Windows
    * Build a Linux AppImage
* FreekiCAD
    * Add reloadable native STL mesh objects with a unit-aware `LengthPerUnit` field, STL footprint-model import, portable assembly support, and headless STEP/STL export with closed-mesh validation for STEP conversion; preserve linked STEP/STL placements across source reloads
    * Add Goto KiCad to the PCB object's context menu to open or focus the linked PCB in KiCad
    * Support mm, cm, um, in, and mil units in bending r/s annotations instead of ignoring unit suffixes
    * Add cm support to length fields in FreekiCAD and the KiCad add-on, including coupler coordinates and offsets, stiffener thickness, and placeholder dimensions
    * Speed up bending and importing copper layers and silkscreen
    * Fix board outline distortion during sketch import and synchronization back to KiCad by preserving arc geometry and matching coincident endpoints correctly
* KiCad Addons
    * Add Open in FreeCAD to refresh the current PCB in a matching FreeCAD document, prioritizing the active document, or create a new document when no match exists, and bring FreeCAD to the front
* Workspace Manager
    * Allow selecting custom KiCad and FreeCAD installations in the Add-ons tab, with an option to restore automatic detection
    * Identify unsupported Snap-installed FreeCAD installations in the Add-ons tab, including manually selected Snap executables
    * Bring Linux X11 and XWayland windows to the front through EWMH `_NET_ACTIVE_WINDOW`, and report native Wayland activation as unsupported
    * Launch Linux KiCad editors directly instead of through `xdg-open` so Wayland sessions with XWayland can set `GDK_BACKEND=x11`; select the editor by file type and use the system `libX11` without a `python-xlib` dependency
* Differ
    * Add file-location buttons for both comparison inputs that open the location of the currently selected working, revision-checkout, or converted file
* Gerber Conversion
    * Recognize CAM350 `.GBX` files and map `L<n>[LQ|T|P]` filenames to copper, solder-mask, silkscreen, and paste layers
    * Preserve ordered dark/clear Gerber layer polarity when converting regions
    * Read `.xlsx` CPL tables, recognize SMT filenames and localized CPL headers, and create reference-only footprints when no BOM is present

# 8.1.1:
* Fix Windows Instance Manager lock sharing, FreeCAD file launching, and add-on management errors
* Keep FreekiCAD-triggered KiCad launches in the background unless KiCad may require **Open Anyway** confirmation
* Improve Windows add-on permission guidance and normalize KiCad/FreeCAD names in status messages

# 8.1:
* TL;DR
    * Smoother PCB and schematic diff navigation with synchronized views, layer presets, tolerance-aware highlights, and similarity metrics
    * More reliable cross-platform KiCad and FreeCAD instance discovery, focusing, refresh, and standalone operation, including a workaround for KiCad's Windows multi-instance named-pipe collision
    * Built-in offline installation, update, and removal for Kikakuka's KiCad and FreekiCAD add-ons
    * New KiCad placeholder and coupler 3D tools, bundled models, and improved Panelizer and Gerber workflows
* Differ
    * Preserve selected revisions when switching between PCB and schematic diffs, choosing the nearest older board revision when the schematic commit is absent from filtered PCB history
    * Add a default-on Sync Page option that aligns schematic page selections
    * Default the comparison overlap to 13% of the viewport width and accent changed content red for A and blue for B
    * Preserve pan and zoom across diff rebuilds, clipping the old view to the new page and viewport bounds
    * Toggle the top-rendered PCB layer off by clicking its label again
    * Show each PCB layer's render color beside its name in the layer list
    * Prioritize tiles around the canvas center when the cursor is outside the diff canvas
    * Add a default-on 5 µm per-layer geometry tolerance to suppress narrow highlights from equivalent curve discretization while preserving isolated changes
    * Add a default Fabrication preset containing all copper, adhesive, paste, silkscreen, mask, and Edge.Cuts layers
    * Show tolerance-aware visual similarity for each enabled PCB layer over the currently visible detailed tiles
    * Calculate and cache 2304 DPI (32x) full-board similarity for every PCB layer with progress reported in the message area
    * Normalize drilled Paste flashes only in Differ's temporary Gerber conversion so KiCad's native PDF drill overlay renders source and converted boards consistently
* Workspace Manager
    * Open known file locations directly from Instance Manager rows
    * Start an Instance Manager node on demand in standalone Kikakuka tools before opening KiCad files
    * Add `python3 -m im` and `python3 im` foreground node entry points with endpoint, request, reply, mapping, socket, and shutdown logs
    * Add `python -m kikakuka --open [--fresh] FILE...` to open or focus mixed KiCad files through Instance Manager and refresh already-open PCB files from disk
    * Work around KiCad's Windows multi-instance IPC collision by creating a filesystem sentinel that selects PID-specific named pipes
    * Resolve generic KiCad IPC owners with same-user per-process socket inspection on macOS/Linux and `GetNamedPipeServerProcessId()` on Windows, with bounded startup retries and no extra Windows dependency
    * Filter every process inspection, reuse, and focus operation by current OS user and match only exact KiCad editor executable names, excluding helpers such as `kicad-api` and `kicad-cli`
    * Show the KiCad IPC socket basename in Instance Manager rows and propagate verified PID/socket mappings through mesh events, including editors opened by independently deployed FreekiCAD nodes
    * Accept supported project and design files dropped onto the workspace tree
* Add-on Management
    * Add an Add-ons tab for installing, updating, and uninstalling the bundled KiCad plugin, KiCad library, and FreekiCAD addon from offline packages
    * Detect supported KiCad 10 and FreeCAD 1.0-or-later installations, require their instances to be closed before changes, and install required FreekiCAD Python dependencies through FreeCAD's console runtime
    * Generate portable versioned addon archives from Python for release and source-tree use, and support FreekiCAD installation and removal through PySide-less Windows FreeCADCmd builds
* Panelizer
    * Open newly exported boards automatically, or refresh and focus them through KiCad IPC when already open
    * Accept FabPlans, KiCad boards, and Gerber inputs dropped onto the canvas
    * Publish GUI-open FabPlans through Instance Manager so Workspace Manager activates an existing Fabrication Planner instead of opening a duplicate; headless builds remain unpublished
* Gerber Conversion
    * Preserve component drills as PTH pads instead of vias, keeping drill and mask rendering accurate while excluding generated drill helpers from BOM and position outputs
* FreekiCAD
    * Exclude 3D models attached to `CouplerFixed`, `CouplerMoving`, and `CouplerAt` positioning footprints from FreeCAD assemblies while retaining coupler alignment
* KiCad Addons
    * Rename the footprint package to Kikakuka Library and include its supporting 3D models in the versioned library archive
    * Add a scalable unit-cube model and the **Populate Placeholder 3D Models** IPC action for footprints with `SizeX`, `SizeY`, and `SizeZ` properties
    * Add symmetric colored `CouplerFixed` and `CouplerMoving` helper models, classified as virtual models through their `Unspecified` footprints
    * Refine `CouplerAt` and `CouplerFixed` footprint markers with GD&T-inspired target and cross symbols
    * Add **Coupler 3D Viewer** and **Hide Couplers** actions to update helper transforms from `Z`, `Tilt`, and `Offset`, control their visibility, and open KiCad's 3D Viewer

# 8.0:
* TL;DR
    * Faster PCB and schematic diffs with improved viewing controls
    * Faster FPC bending
    * Seamless FreeCAD navigation
* FreekiCAD
    * Accept a single `.kicad_pcb` as direct input to `kkkk_export.py`
    * Allow custom stiffener materials with a warning and Polyimide color/opacity defaults
    * Update coupler placements from cached bend-partition transforms without rebending the board
    * Improve initial bending and rebending performance by roughly 7-12x on representative multi-bend FPC benchmarks through 2D partitioning, reusable geometry caches, and optimized wedge construction
    * Fix bend traversal across adjacent wedge pieces
    * Prepare package metadata, icons, scripts, screenshots, and documentation for FreeCAD Addon Manager submission
    * Host a local IPC Instance Manager node in each FreeCAD process, including FreeCADCmd, so linked KiCad boards work without a running Workspace Manager; GUI FreeCAD also publishes document open/save/close state
* Differ
    * Add a shared PDF tile scheduler for PCB and schematic diffs, with cached adaptively prioritized viewport tiles, coarse previews, physical-pixel LOD fallback, and cancellation outside the viewport
    * Render PCB layer PDFs through grayscale compositing and direct QImage buffers; equal-resolution full-page builds are roughly 5x faster, while the documented visible-area benchmark is about 16x faster
    * Render selected schematic vector PDF pages through reusable PDFium buffers instead of fixed-resolution full-page intermediates
    * Add synchronized previous/next page controls for schematic comparisons
    * Fill the unset comparison side automatically when selecting the first file
    * Limit PCB revision selectors to commits that changed the selected board file; schematic selectors retain all repository commits to account for changes in hierarchical sheets
    * Increase PCB diff zoom to 64x with sharper high-zoom rasterization and more efficient tile compositing
    * Set the comparison overlap as 0–30% of the viewport width, with linear Ctrl+Wheel adjustment
    * Add KiCad-ordered layer controls, visibility presets, and a flipped board view
    * Open either selected working-tree or historical KiCad file through the Instance Manager mesh, with a system fallback when no node runs and clear errors for missing revision files
* Workspace Manager
    * Replace the single `kikakuka.sock` daemon with a per-user local IPC Instance Manager mesh: on-demand discovery, lowest-PID capable executor election, failover, serialized per-file and per-program launches, and replicated PID state
    * Open or focus KiCad and FreeCAD files through the Instance Manager mesh, verifying existing KiCad PCB mappings against its IPC API
* Panelizer
    * Open exported boards through the Instance Manager mesh, falling back to the system file association only when no node is running

# 7.5:
* FreekiCAD
    * Add `CouplerAt` for absolute FreeCAD world positioning with `TargetX`, `TargetY`, and `TargetZ`, replacing `CouplerOrigin`
    * Add `Offset` to `CouplerFixed` and `CouplerMoving` for displacement along the footprint triangle direction without moving the footprint origin
    * Register `.kicad_pcb` with FreeCAD so Open, Import, and drag-and-drop create linked PCB objects
    * Fix FreeCAD-to-KiCad component movement synchronization on bent PCBs while ignoring unrelated placement notifications
* KiCad Footprint Addon
    * Package the public Kikakuka footprint library as a KiCad addon with descriptions, archive generation, and publish metadata tooling

# 7.4:
* FreekiCAD
    * Fix solder-mask color fallback when the stackup has no explicit mask color

# 7.3:
* FreekiCAD
    * Export FreeCAD Assembly and `App::Link` instances as flattened `.kkkk_asm` placement snapshots
    * Avoid unnecessary linked-file reloads during Assembly workbench recomputes
    * Ignore unrelated Assembly workbench edit events in the PCB outline observer

# 7.1:
* FreekiCAD
    * Add named, material-aware solid stiffeners from annotated `F.Stiffener` and `B.Stiffener` layers, cut by same-side solder-mask openings
    * Accept micrometres (`um`) and mils (`mil`, 0.001 inch) for stiffener thickness and coupler Z offsets
    * Add portable `.kkkk_asm` assemblies with independently reloadable PCB/STEP objects and Workspace Manager integration
    * Add `kkkk_export.py` for headless `.kkkk_asm` to STEP export with `freecadcmd`
    * Add optional copper, solder-mask, and silkscreen display layers without changing finished component Z
    * Add automatic multi-board alignment and live synchronization through editable couplers
    * Improve linked-file reload reliability, material appearance, and relative-path handling
    * Report a missing `kicad-python` dependency as an error when loading PCB objects
* Workspace Manager
    * Serialize simultaneous KiCad editor launches to avoid PID and IPC socket conflicts
* Panelizer / Fabrication Planner
    * Accept multi-board `.kicad_pcb` files #33
    * Add `Variable` and `StringTemplate` footprints for build-dependent text
    * Add vertex and midpoint-handle editing for panel holes
    * Rename `.kikit_pnl` to `.kkkk_fab`
    * Rename the Panelizer to Fabrication Planner
    * Preserve FreekiCAD bend drawings across panels using one collision-free canonical layer

# 6.12:
* Panelizer
    * Automatically reload modified PCB files and rebuild the panel
    * Add a button to open the most recently exported board
    * Load a multiboard file as multiple objects #33
    * Preserve alignment clearance when cloning panel cells
    * Fix saving panel files
    * Show the complete traceback when loading a PCB fails
    * Ignore empty build variant fields when collecting and applying build settings
* Workspace Manager
    * Support adding .FCStd and .step files
    * Reuse a pending KiCad instance while waiting for its IPC API instead of opening duplicate instances
    * Rebuild the filepath-to-PID map from existing KiCad IPC sockets at startup
    * Display the kipy version in the window title
* Differ
    * Show short commit hashes in revision history
    * Hide commit timestamps and show longer commit subjects in revision history
* FreekiCAD
    * Add and pin kicad-python to the 0.8 release series
    * Support circular Edge.Cuts outlines containing cutouts
    * Import STEP assemblies in merged mode independently of FreeCAD's global import preferences
    * Preserve footprint 3D models when synchronizing component placement to KiCad
    * Prevent board reloads from triggering component move synchronization
    * Skip 3D models for footprints marked DNP
    * Make Reload All reload linked boards even when file timestamps are unchanged

# 6.10:
* Panelizer
    * Recalculate autoscale when canvas size changes
    * Update message panel background color
* Differ
    * Recalculate autoscale when canvas size changes

# 6.9:
* Panelizer
    * Copy first PCB constraints to panel
    * Integrate KiKit copperfill function #32
    * Add fiducial layer selector #32
    * Add panel cell source area tolerance #30
    * Move warnings and errors to a standalone panel #32
    * Show a crosshair when clicking messages with coordinates
    * Work around KiCad project settings save crash
* FreekiCAD
    * Wait for KiCad board API readiness
    * Avoid reusing unverified KiCad sockets
* Add release workflow with submodule support
* Update KiKit to 1.8.1
* Update PUI
* Add hard discontinued sample board

# 6.8
* Panelizer
    * Display build exceptions as warnings
    * Display a warning for unsupported Shapely versions
    * Warn on mouse bites along curved edges
    * Patch KiKit outline chaining tolerance
* Add all-samples test runner
* Add discontinued sample board
* Update documentation

# 6.7
* Gerber: fix KiCad 10 compatibility
* Add memory appendBoard test
* Update documentation

# 6.6
* Panelizer
    * Reuse loaded PCB to reduce memory footprint

# 6.5
* Panelizer
    * Restore board layer/thickness check
    * Avoid appendBoard in non-exporting build
    * Speed up non-exporting build
    * Process footprint/silkscreen only in exporting build
    * Reduce render trigger

# 6.4
* Panelizer
    * Run garbage collection after build
    * Prevent silent build errors
    * Early return when there is no PCB
* Update Shapely to 2.0.7
* Update PUI
* Fix Windows build missing DLLs

# 6.3
* Differ: make Windows KiCad CLI path version-agnostic
* Update Windows instructions

# 6.2
* Workspace Manager
    * Deduplicate files
    * Set directory for workspace-to-new-panelization flow
* Panelizer: omit tooling holes and fiducials when frame is not used
* Update PUI

# 6.1
* FreekiCAD
    * Add flex PCB bending support via User.4 layer bend lines
    * Support bend angle/radius from User.4 text annotations
    * Improve bend cutting, wedge reconstruction, adjacency handling, and debug views
    * Move components with bent board geometry
    * Improve KiCad IPC readiness handling and retry logging
    * Add FPC/maze/radius bending samples and screenshot
* Fix KiCad 10 BUILDEXPR compatibility #28
* Gerber: exclude NPTH in string matching in find_PTH() #29
* Update KiKit

# 6.0
* Add FreekiCAD addon for linking KiCad boards into FreeCAD
    * Render board outlines, drill holes, colors, and 3D models
    * Support outline editing through FreeCAD sketches
    * Add auto-reload and per-object reload
    * Add KiCad/FreeCAD workspace bus integration
    * Support KiCad IPC socket discovery on macOS, Windows, and Linux/POSIX
    * Improve STEP model loading, color extraction, reuse, and reload performance
* Update README with FreekiCAD setup notes
* Add .gitignore files and remove committed pyc files

# 5.9
* Panelizer
    * Support frame PCB
    * Add tolerance for v-cuts building #27
    * Fix auto tabbing bug
    * Avoid loading empty frame PCB
    * Display memory usage
* Add rounded 8x8 panel sample
* Update pypdfium2 to 5.4.0
* Update PUI for Canvas.drawShapely()

# 5.8
* Panelizer
    * Implement build options
    * Fix build variants for boards not renamed
    * Display PCB loading errors
* Differ: enumerate layers in kicad_pcb
* Workspace Manager: save .kkkk with ensure_ascii=False
* Update README with git submodule instructions
* Update PUI

# 5.7
* Panelizer: add buttons for adding gerber folder & gerber zip

# 5.6:
* Gerber: write footprint name to the converted .kicad_pcb

# 5.5:
* Experimental Gerber support
    * Allow attaching BOM/CPL (converted to reference-only footprints)
* Add tooling holes
* Add fiducials
* Fix opening differ

# 5.4
* trim flags

# 5.3
* fix extracting flags from BUILDEXPR containing parentesis

# 5.2
* Panelizer
    * Fix island removal

# 5.1
* Workspace Manager:
    * Convert to relative path: don't convert non-existent path

# 5.0
* Panelizer
    * Support spacing=0 #22
    * Add frame size "Fit" button #22
    * Add pcb clearance setting #22
    * Add "move by distance" function
    * Wrap rotation to 360 deg to work around numerical errors #22
    * Update the render function to improve the display of the substrate area.
    * Add vcut_or_skip and hidden vcut_unsafe cut methods
    * Add "Generate Holes" for user to determine which area should be holes/fills in tight frame + zero-spacing scenario #22
    * Fix mousebites offset by preserving cut line direction #23
    * Add configurable angle setting for manual tabs #24
    * Tabs: better handling of non-perpendicular approaching angle #24

* Built variants

* Workspace Manager:
    * Display libraries
    * "Convert to relative path" button (related to KIPRJMOD)

# 4.6.1
* Fix compatibility with pypdfmium2 v5.0.0 #21

# 4.6
* Workspace display project with folder name
* Differ display file path with folder name
* Fix error in remove_tab() when the button is clicked again before the UI finishes refreshing #19
* Allow specifying tab width individually #20
* Implement dragging for manual tabs #20

# 4.5.1
* Fix memeory leak (in PUI) #16
* Remove non-existed workspace file

# 4.5
* Bugfixes
* UI/UX improvements
* Preserve silkscreen text regardless of reference renaming

# 4.4.1
* Fix updating canvas when highlighting manual tab

# 4.4
* Panelizer
    * Remove isolated substrates
* Fix false conflicts in frames area when both X/Y frames are used
* Speedup drawing board substrate
* Workspace Manager
    * Fix updating files list after creating new panelization

# 4.3.2
* Fix recalling project window
* Fix bug in tabs management (PUI 0.19)

# 4.3.1
* Fix open panelizer in no-workspace context
* Fix opening differ in no-workspace context

# 4.3
* Workspace Manager Allow Opening multiple workspaces
* Differ Update rendering
* Panelizer Update auto tabbing

# 4.2.1
* Fix kicad-cli pcb export pdf with KiCad v9.0.2

# 4.2
* Implement window recalling on windows
* Rework macos window recalling improve PID finding, handle closed PID

# 4.1
* Fix subprocess.run on non-windows
* Hide console when running kicad-cli on windows

# 4.0
* Rename to Kikakuka
* Update kikit to 1.7.1
* Update instruction with kicad v9
* Workspace manager with window recalling on macOS
* Differ with git support

# 3.5
* Add edge.cuts to v-cut output layer options #7
* Implement v-cuts merging #8
* Improve scrolling to zoom #9
* Bugfixes

# 3.4
* Fix numerical error in V-Cut check
* Add "None" cut method
* Display components' version info
* Codesign + notarize for macOS build

# 3.3
* Fix numerical error in oblique mousebites
* Add a checkbox to toggle pcb display
* Add a checkbox to toggle hole display
* Add icon

# 3.2
* Support mousebites offset #5
* Fix outward manual tab direction
* Fix numerical error in making tabs

# 3.1
* Fix coordinate check for hide_outside_reference_value

# 3.0
* Manual tab
* Autotabs find tabs to the interiors of substrates
* Add net/ref renamer configs

# 2.2
* Add macOS build script
* Add option for exporting mill fillets
* Bundle files required for mousebites #1

# 2.1
* Add windows build script
* Fix types arg for files dialogs

# 2.0
* Arbitrary rotation
* Compact alignment by collision detection
* Implement "Hide Out-of-Board References/Values"
* Add vc+mb cut method

# 1.0
* Free-form arrangement
* 90x rotation
* Alignment by bounds
* Hole
