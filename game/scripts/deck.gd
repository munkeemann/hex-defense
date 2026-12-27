class_name Deck
extends Node
## The Steam Deck: is this one, what is drawn more cheaply there, and the guard that keeps the game smooth on it.
## Everything that differs from the PC stands in LOOK. Whoever draws asks Deck.look("..."); what belongs to the whole picture is set by dress().
##     --deck: play that this is a Deck, to try it all on the PC.   --full: a Deck with the PC's picture.   --look=msaa:0,carved:70: single values, for measuring (tools/cost.sh)
##     --guard: the guard watches in pictures too (tools/shot.sh run7_live7), where it is away otherwise
const LOOK := {          # what: [PC, Deck]
	"shadow_map": [4096, 2048],          ## dots along each side of the shadow map
	"shadow_soft": [RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_LOW],          ## how often the edge of a shadow is looked up
	"shadow_far": [96.0, 84.0],          ## shadows reach so far from the eye
	"msaa": [Viewport.MSAA_2X, Viewport.MSAA_DISABLED],          ## edges: drawn twice as fine
	"edges": [Viewport.SCREEN_SPACE_AA_SMAA, Viewport.SCREEN_SPACE_AA_SMAA],          ## edges: smoothed afterwards
	"lod": [2.5, 2.5],          ## a model may be this many dots coarser than it was made. At 3.5 the paved roads fall apart into brown earth
	"ssao": [1, 0],          ## soft shade in the corners, only from very near
	"carved": [100.0, 74.0],          ## land further from the eye than this is drawn in plain columns (grown.gd)
	"woods_shade": [46.0, 28.0],         ## how far from the eye they still throw a shadow
	"woods": [58.0, 44.0],          ## and the wild woods outside with plain trees (fill.gd)
	"limbs": [1, 2],          ## seen from afar the enemies' arms and legs move in every so many-th frame (foe.gd)
	"birds": [5, 3],          ## over the castle by day (life.gd)
	"fireflies": [30, 15],
	"inner": [1.0, 0.87],          ## the land is drawn at this part of the screen's size and then enlarged (FSR); the interface always keeps every dot
}
const STEPS := [1.0, 0.88, 0.78, 0.69]          ## the guard's steps: parts of "inner", never below 0.6 of the screen
static var step := 0                     ## the one it stands on
static var _here := -1
static var _own := {}                    ## --look=

## Is this a Steam Deck? Steam says so (SteamDeck=1); started outside Steam, the machine's own name does (Jupiter: LCD, Galileo: OLED).
static func here() -> bool:
	if _here < 0:
		_here = int("--deck" in OS.get_cmdline_user_args() or OS.get_environment("SteamDeck") == "1")
		if not _here and OS.get_name() == "Linux":
			var f := FileAccess.open("/sys/devices/virtual/dmi/id/product_name", FileAccess.READ); _here = int(f != null and f.get_line().strip_edges() in ["Jupiter", "Galileo"])
		for a in OS.get_cmdline_user_args(): if a.begins_with("--look="): for q in a.substr(7).split(","): _own[q.get_slice(":", 0)] = float(q.get_slice(":", 1))
	return _here == 1
## The lighter picture is wanted.
static func light() -> bool: return here() and not "--full" in OS.get_cmdline_user_args()
static func look(what: String) -> Variant: var l: int = int(light()); return type_convert(_own[what], typeof(LOOK[what][0])) if _own.has(what) else LOOK[what][l]
## What the whole program holds in memory, in MB (a Deck shares its 16 GB between the program and the pictures).
static func memory() -> int:
	var f := FileAccess.open("/proc/self/statm", FileAccess.READ) if OS.get_name() == "Linux" else null; return int(f.get_line().get_slice(" ", 1)) * 4096 / 1048576 if f else OS.get_static_memory_usage() / 1048576
## The part of the screen's size the land is drawn at.
static func inner() -> float: return maxf(look("inner") * STEPS[step], minf(look("inner"), 0.6))

# ------------------------------------------------------------------ the whole picture
static func open(game: Node3D) -> void:
	var args := OS.get_cmdline_user_args(); dress(game); if not light() or Array(args).any(func(a): return a.begins_with("--shot")) and not "--guard" in args: return
	var d := Deck.new(); d.g = game; d.name = "Deck"; d.process_mode = Node.PROCESS_MODE_ALWAYS; game.add_child(d)
static func dress(game: Node3D) -> void:
	var v := game.get_viewport(); var rs := RenderingServer
	rs.directional_shadow_atlas_set_size(look("shadow_map"), true); rs.directional_soft_shadow_filter_set_quality(look("shadow_soft"))
	(game.sun as DirectionalLight3D).directional_shadow_max_distance = look("shadow_far")
	v.msaa_3d = look("msaa"); v.screen_space_aa = look("edges"); v.mesh_lod_threshold = look("lod"); scale(v)
static func scale(v: Viewport) -> void:
	var s := inner(); v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if s < 0.999 else Viewport.SCALING_3D_MODE_BILINEAR; v.fsr_sharpness = 0.8; v.scaling_3d_scale = s

# ------------------------------------------------------------------ the guard
## If the chip is too slow for some seconds the land is drawn one step smaller. It comes back late and never twice in a row: nobody shall see it breathe.
## It looks at the time the chip itself needs, so a frame limit that the player has set on the Deck, or a slow processor, never costs him sharpness.
const SLOW := 19.0                       ## ms a frame: fewer than 53 a second
const ROOM := 13.5                       ## so quick the next larger step would have to be
const FILLS := 0.88                      ## the chip is what a frame waits for if it needs this much of it
var g: Node3D
var slow := 0.0                          ## seconds it has been too slow
var quick := 0.0                         ## seconds there was room for the larger step
var wait := 20.0                         ## so long there must be room; longer after every fall
var calm := 4.0                          ## seconds in which it does not judge: the start, a new valley, a step just taken
var before := 0.0                        ## what a frame took before the last step down
var chip_before := 0.0                   ## and the chip
var barred := false                      ## the last step down did not help: it was not the chip. From now on only when the chip plainly is what a frame waits for
var _was := 0
var _ms := 16.0                          ## a frame, smoothed over about a second
var _chip := 10.0                        ## the chip's part of it
func _ready() -> void: RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
func _process(_dt: float) -> void:
	var t := Time.get_ticks_usec(); var ms := (t - _was) / 1000.0; _was = t; if ms > 250.0: calm = maxf(calm, 1.0); return          # loading, or the Deck slept
	judge(ms, RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()))
func judge(ms: float, chip: float) -> void:
	var s := ms / 1000.0; var k := 1.0 - exp(-s); _ms = lerpf(_ms, minf(ms, _ms * 1.5), k); _chip = lerpf(_chip, chip, k)
	if calm > 0.0:
		calm -= s; if calm > 0.0 or before == 0.0: return
		if _ms > before * 0.94 and _chip < _ms * FILLS and (_chip > chip_before * 0.94 or _chip < _ms * 0.7): barred = true; go(-1)          # smaller and no quicker, because the chip only goes slower now (a frame limit) or something else is waited for: put it back and leave it. Otherwise the fight has grown meanwhile, and the smaller picture is needed all the more
		before = 0.0
	slow = slow + s if _ms > SLOW and _chip > (_ms * FILLS if barred else SLOW * 0.8) else 0.0
	if slow > 3.0 and step < STEPS.size() - 1 and inner() > 0.601: before = _ms; chip_before = _chip; wait = minf(wait * 2.0, 300.0); go(1); return
	var room: bool = _chip * pow(STEPS[maxi(step - 1, 0)] / STEPS[step], 2.0) < ROOM; var steady: bool = _ms < SLOW - 1.5 and (g == null or g.foes.is_empty())          # a chip that has little to do goes slower to save power, and then never seems to have room: so by day smooth frames count too, a third as much
	quick = quick + (s if room else s / 3.0) if step > 0 and (room or steady) else 0.0
	if quick > wait: go(-1)
func go(by: int) -> void:
	step = clampi(step + by, 0, STEPS.size() - 1); slow = 0.0; quick = 0.0; calm = 4.0; if not is_inside_tree(): return
	scale(get_viewport()); if "--guard" in OS.get_cmdline_user_args(): print("GUARD at %.1f s: frame %.1f ms, chip %.1f ms, now drawn at %.2f%s" % [Time.get_ticks_msec() / 1000.0, _ms, _chip, inner(), ", barred" if barred else ""])
