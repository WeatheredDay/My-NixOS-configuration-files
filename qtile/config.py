import os
import glob
from collections.abc import Callable

import libqtile.resources
from libqtile import bar, layout, qtile, widget
from libqtile.config import Click, Drag, Group, Key, Match, Output, Screen
from libqtile.lazy import lazy
from libqtile.utils import guess_terminal
import subprocess
from libqtile import hook

# Set resolution, refresh rate and scale at startup
@hook.subscribe.startup_once
def set_monitor():
    subprocess.Popen(["wlr-randr", "--output", "DP-2", "--mode", "2560x1440@180Hz", "--scale", "1.25"])


mod = "mod4"
terminal = "kitty"


keys = [
    # A list of available commands that can be bound to keys can be found
    # at https://docs.qtile.org/en/latest/manual/config/lazy.html
    # Switch between windows
    Key([mod], "h", lazy.layout.left(), desc="Move focus to left"),
    Key([mod], "l", lazy.layout.right(), desc="Move focus to right"),
    Key([mod], "j", lazy.layout.down(), desc="Move focus down"),
    Key([mod], "k", lazy.layout.up(), desc="Move focus up"),
    Key([mod], "space", lazy.layout.next(), desc="Move window focus to other window"),
    # Move windows between left/right columns or move up/down in current stack.
    # Moving out of range in Columns layout will create new column.
    Key([mod, "shift"], "h", lazy.layout.shuffle_left(), desc="Move window to the left"),
    Key([mod, "shift"], "l", lazy.layout.shuffle_right(), desc="Move window to the right"),
    Key([mod, "shift"], "j", lazy.layout.shuffle_down(), desc="Move window down"),
    Key([mod, "shift"], "k", lazy.layout.shuffle_up(), desc="Move window up"),
    # Grow windows. If current window is on the edge of screen and direction
    # will be to screen edge - window would shrink.
    Key([mod, "control"], "h", lazy.layout.grow_left(), desc="Grow window to the left"),
    Key([mod, "control"], "l", lazy.layout.grow_right(), desc="Grow window to the right"),
    Key([mod, "control"], "j", lazy.layout.grow_down(), desc="Grow window down"),
    Key([mod, "control"], "k", lazy.layout.grow_up(), desc="Grow window up"),
    Key([mod], "n", lazy.layout.normalize(), desc="Reset all window sizes"),
    #Taking screen
    Key([mod], "p", lazy.spawn("""sh -c 'mkdir -p ~/Pictures/Screenshots; f=~/Pictures/Screenshots/$(date +%Y-%m-%d_%H-%M-%S).png; grim -g "$(slurp)" "$f" && wl-copy < "$f"'"""), desc="Capturar un área"),
    # Toggle between split and unsplit sides of stack.
    # Split = all windows displayed
    # Unsplit = 1 window displayed, like Max layout, but still with
    # multiple stack panes
    Key(
        [mod, "shift"],
        "Return",
        lazy.layout.toggle_split(),
        desc="Toggle between split and unsplit sides of stack",
    ),
    Key([mod], "Return", lazy.spawn(terminal), desc="Launch terminal"),
    # Toggle between different layouts as defined below
    Key([mod], "Tab", lazy.next_layout(), desc="Toggle between layouts"),
    Key([mod], "w", lazy.window.kill(), desc="Kill focused window"),
    Key(
        [mod],
        "f",
        lazy.window.toggle_fullscreen(),
        desc="Toggle fullscreen on the focused window",
    ),
    Key([mod], "t", lazy.window.toggle_floating(), desc="Toggle floating on the focused window"),
    Key([mod, "control"], "r", lazy.reload_config(), desc="Reload the config"),
    Key([mod, "control"], "q", lazy.shutdown(), desc="Shutdown Qtile"),
    Key([mod], "r", lazy.spawn("rofi -show drun -show-icons"), desc="App launcher"),
    ]
# Add key bindings to switch VTs in Wayland.
# We can't check qtile.core.name in default config as it is loaded before qtile is started
# We therefore defer the check until the key binding is run by using .when(func=...)
for vt in range(1, 8):
    keys.append(
        Key(
            ["control", "mod1"],
            f"f{vt}",
            lazy.core.change_vt(vt).when(func=lambda: qtile.core.name == "wayland"),
            desc=f"Switch to VT{vt}",
        )
    )

roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
groups = [Group(name, label=label) for name, label in zip("1234567890", roman)]
for i in groups:
    keys.extend(
        [
            # mod + group number = switch to group
            Key(
                [mod],
                i.name,
                lazy.group[i.name].toscreen(),
                desc=f"Switch to group {i.name}",
            ),
            # mod + shift + group number = switch to & move focused window to group
            Key(
                [mod, "shift"],
                i.name,
                lazy.window.togroup(i.name, switch_group=True),
                desc=f"Switch to & move focused window to group {i.name}",
            ),
            # Or, use below if you prefer not to switch to that group.
            # # mod + shift + group number = move focused window to group
            # Key([mod, "shift"], i.name, lazy.window.togroup(i.name),
            #     desc="move focused window to group {}".format(i.name)),
        ]
    )

# Window layouts (switch between them with Super+Tab by default)
layouts = [
    layout.Columns(
        border_width=0,            # no border on tiled windows
        border_on_single=False,    # no border when there's only one window
    ),
    layout.Max(),                  # no border by default
]

# Nord color palette, so each color is defined only once
nord = {
    "bg": "#4C566A",       # bar background (Nord gray)
    "bg_alt": "#2E3440",   # highlight for the current group
    "gray": "#8C96AA",     # empty groups (lighter, visible on the gray bar)
    "white": "#FFFFFF",    # text and window title
    "blue": "#88C0D0",     # accent
    "red": "#BF616A",      # alerts
}

# Default settings applied to every widget
widget_defaults = dict(
    font="JetBrainsMono Nerd Font Bold",  # bold gives thicker letters
    fontsize=15,                          # raise this for larger letters
    padding=4,
    foreground=nord["white"],
)
extension_defaults = widget_defaults.copy()

logo = os.path.join(os.path.dirname(libqtile.resources.__file__), "logo.png")

# Read the speed of the first spinning fan that Linux reports
def fan_speed():
    for path in sorted(glob.glob("/sys/class/hwmon/hwmon*/fan*_input")):
        try:
            with open(path) as f:
                rpm = int(f.read())
        except (OSError, ValueError):
            continue
        if rpm > 0:
            return f"FAN {rpm} RPM"
    return "FAN N/A"

screens = [
    
    Screen(
        top=bar.Bar(
            [
                # Group numbers (I to X)
                widget.GroupBox(
                    highlight_method="block",
                    active=nord["white"],            # groups with windows
                    inactive=nord["gray"],           # empty groups
                    this_current_screen_border=nord["bg_alt"],
                    urgent_border=nord["red"],
                    rounded=False,
                ),
                # Box for running commands (Super+R)
                widget.Prompt(foreground=nord["blue"]),
                # Title of the focused window, always white
                widget.WindowName(foreground=nord["white"]),
                # Active key chord
                widget.Chord(
                    chords_colors={"launch": (nord["red"], nord["white"])},
                    name_transform=lambda name: name.upper(),
                ),
                # Opening pipe
                widget.TextBox("|"),
                # RAM in use, number always 4 characters wide
                widget.Memory(measure_mem="G", format="RAM {MemUsed:4.1f} GB"),
                widget.TextBox("|"),
                # Internet speed, fixed width for number and unit
                widget.Net(format="↓ {down:5.1f}{down_suffix:<2} ↑ {up:5.1f}{up_suffix:<2}"),
                widget.TextBox("|"),
                # Fan speed
                widget.GenPollText(func=fan_speed, update_interval=2),
                widget.TextBox("|"),
                # CPU usage, number always 5 characters wide
                widget.CPU(format="CPU {load_percent:5.1f}%"),
                # Closing pipe
                widget.TextBox("|"),
            ],
            28,                        # taller bar to fit the bigger text
            background=nord["bg"],
        ),
        background="#000000",
        wallpaper=os.path.expanduser("~/Pictures/wallpapers/11356529.jpg"),
        wallpaper_mode="scaled",
    ),
]

# Instead of screens, you can define a function here to specify which Screen
# should correspond to which Output.
fake_screens: list[Screen] | None = None

# Instead of screens or fake screens, you can define a function here that
# returns a list of Screen objects based on the list of Outputs; that way you
# can decide based on e.g. the number of screens, or which ports are plugged
# in exactly what do render in each bar for each screen.
generate_screens: Callable[[list[Output]], list[Screen]] | None = None

# Drag floating layouts.
mouse = [
    Drag([mod], "Button1", lazy.window.set_position_floating(), start=lazy.window.get_position()),
    Drag([mod], "Button3", lazy.window.set_size_floating(), start=lazy.window.get_size()),
    Click([mod], "Button2", lazy.window.bring_to_front()),
]

dgroups_key_binder = None
dgroups_app_rules = []  # type: list
follow_mouse_focus = True
bring_front_click = False
floats_kept_above = True
cursor_warp = False
floating_layout = layout.Floating(
    border_width=0,
    float_rules=[
        # Run the utility of `xprop` to see the wm class and name of an X client.
        *layout.Floating.default_float_rules,
        Match(wm_class="confirmreset"),  # gitk
        Match(wm_class="makebranch"),  # gitk
        Match(wm_class="maketag"),  # gitk
        Match(wm_class="ssh-askpass"),  # ssh-askpass
        Match(title="branchdialog"),  # gitk
        Match(title="pinentry"),  # GPG key password entry
    ]
)
auto_fullscreen = True
focus_on_window_activation = "smart"
focus_previous_on_window_remove = False
reconfigure_screens = True

# How long (in seconds) to wait after a screen change event before firing the
# screen_change hook, coalescing bursts of events into a single one.
screen_change_debounce_timeout = 1

# If things like steam games want to auto-minimize themselves when losing
# focus, should we respect this or not?
auto_minimize = True

# When using the Wayland backend, this can be used to configure input devices.
wl_input_rules = None

# xcursor theme (string or None) and size (integer) for Wayland backend
wl_xcursor_theme = None
wl_xcursor_size = 32

idle_timers = []  # type: list
idle_inhibitors = []  # type: list

# XXX: Gasp! We're lying here. In fact, nobody really uses or cares about this
# string besides java UI toolkits; you can see several discussions on the
# mailing lists, GitHub issues, and other WM documentation that suggest setting
# this string if your java app doesn't work correctly. We may as well just lie
# and say that we're a working one by default.
#
# We choose LG3D to maximize irony: it is a 3D non-reparenting WM written in
# java that happens to be on java's whitelist.
wmname = "LG3D"
