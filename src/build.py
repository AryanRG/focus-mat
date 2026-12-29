"""Builds the Focus Mat theme for T3 Code.
Usage: python3 build.py   -> writes theme.json (the installable theme file) and theme.css next to this file.
Needs Pillow. Set FM_MOCK to a folder holding index.html and empty.html test pages to also write test copies.
"""
import base64, json, os, re, sys

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OUT)   # quotes.py and squeeze.py sit next to this file
MOCK = os.environ.get('FM_MOCK', '')   # optional: test pages are only written when this folder exists

# ---------------------------------------------------------------- colour roles
# One shared fill for every see-through panel: sidebar, message bubble, composer and details card.
PANEL_A = float(os.environ.get('FM_PANEL', '0.6'))
PANEL = 'rgba(10,10,10,' + ('%.2f' % PANEL_A).lstrip('0').rstrip('0') + ')'
PANEL_HEX = '%02x' % round(PANEL_A * 255)
PANEL_PCT = round(PANEL_A * 100)
COLORS = {
    "canvas": "#090909", "chrome": "#070707",
    "toolbar": "#090909", "toolbarForeground": "#d9ceb8", "toolbarBorder": "#3c3b39",
    "toolbarControl": "#ffffff0f", "toolbarControlForeground": "#d9ceb8", "toolbarControlHover": "#ffffff1f",
    "surface": "#151514", "surfaceRaised": "#201f1e", "surfaceOverlay": "#1a1a19",
    "text": "#d9ceb8", "textMuted": "#a39a89", "border": "#3c3b39", "input": "#4b4a47",
    "focus": "#d1aa8b", "accent": "#d1aa8b", "accentForeground": "#17100a",
    "secondary": "#272625", "secondaryForeground": "#d9ceb8",
    "muted": "#1a1a19", "mutedForeground": "#a39a89", "placeholder": "#a39a89",
    "secondaryLabel": "#b5ab98", "iconMuted": "#958c7d",
    "error": "#fb5a63", "errorForeground": "#ff8a90", "errorSurface": "#2a1016",
    "warning": "#fea31a", "warningForeground": "#ffc266", "warningSurface": "#2a1d0a",
    "update": "#d1aa8b", "updateForeground": "#e7d1bb", "updateSurface": "#2a241f",
    "accentSurface": "#2a2928", "accentSurfaceForeground": "#ddd2bc",
    "messageSurface": "#0a0a0a29", "messageForeground": "#dfd4be",
    "messageAction": "#cfc4ae", "messageActionForeground": "#141413", "messageActionHover": "#e2d7c1",
    "codeBackground": "#0b0b0ad9", "codeForeground": "#d0c5b0",
    "searchMatchBackground": "#72503a", "searchMatchForeground": "#f6eedd",
    "searchMatchActiveBackground": "#d1aa8b", "searchMatchActiveForeground": "#17100a",
    "sidebar": "#0a0a0a" + PANEL_HEX, "sidebarForeground": "#d3c8b2", "sidebarMutedForeground": "#aaa08e",
    "sidebarControlSurface": "#ffffff0d", "sidebarRowHover": "#ffffff0d",
    "sidebarRowActive": "#ffffff17", "sidebarRowSelected": "#ffffff10", "sidebarBorder": "#3c3b39",
    "terminalBackground": "#090909", "terminalForeground": "#d0c5b0", "terminalCursor": "#ddc0a6",
    "terminalSelection": "#503e31", "terminalScrollbar": "#3c3b39", "terminalScrollbarHover": "#5d5b58",
}

# ---------------------------------------------------------------- svg helpers
def uri(svg):
    """Percent-encoded SVG data URI: double quotes outside, single quotes inside, no backslash, no url( inside."""
    s = re.sub(r'\s*\n\s*', '', svg.strip())
    assert '"' not in s and '\\' not in s and 'url(' not in s
    s = s.replace('%', '%25').replace('#', '%23').replace('<', '%3C').replace('>', '%3E')
    return 'url("data:image/svg+xml,' + s + '")'

NS = "xmlns='http://www.w3.org/2000/svg'"
def b64(svg):
    """Base64 SVG data URI, for SVG that needs an internal filter reference."""
    return 'url("data:image/svg+xml;base64,' + base64.b64encode(re.sub(r'\s*\n\s*', '', svg.strip()).encode()).decode() + '")'
GRAIN = b64(f"""<svg {NS} width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/>
<feColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .55 0'/></filter><rect width='100%' height='100%' filter='url(#n)' opacity='.08'/></svg>""")
MARK_BLUR = float(os.environ.get('FM_MBLUR', '0.9'))
_BF = f"<filter id='b' x='-20%' y='-20%' width='140%' height='140%'><feGaussianBlur stdDeviation='{MARK_BLUR}'/></filter>"
PLUS = b64(f"<svg {NS} width='32' height='32' stroke='#c9c0ae'>{_BF}<g filter='url(#b)'><path d='M16 -12v56M-12 16h56' stroke-opacity='.085'/><path d='M16 12.5v7M12.5 16h7' stroke-opacity='.26'/></g></svg>")
CORNER = b64(f"""<svg {NS} width='2400' height='2400' fill='none' stroke='#c9c0ae'>{_BF}<g filter='url(#b)'>
<path d='M0 2400L2400 0' stroke-opacity='.16'/>
<path d='M0 2400L2400 1757M0 2400L2400 1014M0 2400L1386 0M0 2400L643 0' stroke-opacity='.11' stroke-dasharray='2 6'/>
<g stroke-opacity='.26' stroke-dasharray='7 6' stroke-width='1.6'>
<path d='M0 2315A85 85 0 0 1 85 2400'/><path d='M0 2048A352 352 0 0 1 352 2400'/></g></g>
</svg>""")
MARKS = os.environ.get('FM_MARKS', '0') != '0'   # 1 = plus marks, grid lines and corner guide lines on the chat area (FM_MARKS=1 FM_BUBBLE=0 FM_MSG=bubble rebuilds the earlier look)
WORDS = os.environ.get('FM_WORDS', '1') != '0'   # 0 = no "Stay Focused." and no quotes
MAT = f',{CORNER} left bottom no-repeat,{PLUS} 0 0' if MARKS else ''
# The message bubble: FM_BUBBLE is the strength of a soft warm lift over the shared panel fill, with no outline and no sheen.
# 0 = the older look (same fill as the other panels, thin light outline, sheen at the top).
BUBBLE = float(os.environ.get('FM_BUBBLE', '0.09'))
BUBBLE_RULE = (f'border:1px solid transparent;background:var(--fm-g),linear-gradient(rgba(238,232,220,{("%.3f" % BUBBLE).rstrip("0").lstrip("0")}) 0 0),{PANEL}' if BUBBLE else
               f'border:1px solid rgba(238,232,220,.1);background:var(--fm-g),linear-gradient(180deg,rgba(255,255,255,.035),transparent 40%),{PANEL}')
# Personal messages stay right aligned. The label sits outside the fold mask.
# FM_MSG=line and FM_MSG=bubble preserve the two earlier layouts.
MSG = os.environ.get('FM_MSG', 'label')
MSG_RULE = {
    'label': """
[data-user-message-bubble].bg-message.p-3{background:none;border:0;border-radius:0;padding:1px 0 2px}
[data-message-role=user] :not([data-user-message-attribution]):not(:has(>[data-user-message-attribution]))>[data-user-message-bubble].bg-message.p-3{
    &::before{content:"You" / "";display:block;margin-bottom:4px;text-align:right;font-size:12px;line-height:18px;
      font-weight:500;color:var(--app-theme-secondary-label,#b5ab98);pointer-events:none;user-select:none}
}
""",
    'line': '[data-user-message-bubble].bg-message.p-3{background:none;border:0;border-inline-end:2px solid var(--app-theme-accent);border-radius:0;padding-block:1px 2px;padding-inline:0 14px}',
    'bubble': '[data-user-message-bubble].p-3{padding:9px 17px 12px}'
}[MSG]
# Existing inline documents paint their own near-black background. Blend just
# the inline frame, keeping viewer controls and full-screen documents intact.
# T3 reuses absolute slots, so DOM neighbours need not touch. Use alternating
# anchors within the list to check the previous slot's bottom against the new
# reply's top. A gap or missing anchor collapses the line to zero height.
# Anchor the decoration to the list, preserving the native footer and its controls.
TURN_RULES = """
html.dark [data-timeline-row-kind=html-render] .html-preview-lane iframe:not(:fullscreen){mix-blend-mode:lighten}
@supports (top:clamp(0px,abs(anchor(--a top,0px)),1px)) and (anchor-scope:all){
.messages-timeline-scroll div:has(>div>.messages-timeline-row-frame>[data-timeline-root]){
  contain:layout;
  anchor-scope:--turn-a,--turn-b;
  &>div:has(>.messages-timeline-row-frame>[data-timeline-root]>[data-message-role=assistant]){
    &:nth-child(odd){anchor-name:--turn-a;--turn-here:--turn-a;--turn-prior:--turn-b}
    &:nth-child(even){anchor-name:--turn-b;--turn-here:--turn-b;--turn-prior:--turn-a}
  }
  &>div:has(>.messages-timeline-row-frame>[data-timeline-root]>[data-message-role=assistant] [data-thread-find-text]+.flex.tabular-nums>p.tabular-nums)+div:has(>.messages-timeline-row-frame>[data-timeline-root]>[data-message-role=assistant]){
    contain:style!important;
    &::after{
      content:"";pointer-events:none;position:fixed;
      inset-inline:0;margin-inline:auto;max-width:var(--chat-content-max-width);
      top:calc(anchor(var(--turn-here) top,0px) + clamp(0px,abs(anchor(var(--turn-here) top,0px) - anchor(var(--turn-prior) bottom,-20px)) - 1px,1px));
      bottom:calc(anchor(var(--turn-here) top,100%) - 1px);
      transform:translateY(-10px);background:linear-gradient(90deg,transparent,#dfd5c02b 18% 82%,transparent)
    }
  }
}
}
"""
# Use the main frame's free ::before. T3 owns ::after for attached banners.
# One thin stroke and a wider translucent falloff share the same center.
COMPOSER_RULES = '' if os.environ.get('FM_COMPOSER', '1') == '0' else """
[data-slot=composer-shell]{
  &:has([data-testid=composer-editor][aria-placeholder^="Ask anything"]) :is(.text-placeholder.leading-relaxed,[data-chat-composer-transition-prompt].text-placeholder):not(:has(*)){opacity:0}
  &:has(.composer-tiptap:focus){--chat-composer-outline:#57534c}
  & .composer-tiptap{caret-color:#d1aa8b}
  & [data-chat-composer-main-surface]::before{
    content:"";position:absolute;pointer-events:none;inset:-15px 0 auto;height:31px;opacity:.78;
    mask-image:linear-gradient(90deg,transparent 16px,black 13%,black 87%,transparent calc(100% - 16px));
    background-image:radial-gradient(ellipse 40% 1px at 46% 50%,#e4c9b2,#d1aa8bc7 27%,#b9907160 60%,transparent),
                     radial-gradient(ellipse 40% 15px at 46% 50%,#d1aa8b26,#b9907112 45%,transparent);
    background-size:100% 1px,100% 31px;background-position:50% 50%;background-repeat:no-repeat
  }
  & button.rounded-full[class*="bg-destructive/90"]{
    position:relative;background:#34322f;color:#e3c7ad;box-shadow:none;
    &:enabled:hover{background:#514c45;color:#fff6e4}
    &:focus-visible{outline:2px solid #e0d7c6;outline-offset:3px}
    &:enabled::after{content:"";position:absolute;inset:-3px;border-radius:50%;pointer-events:none;
      border:1px solid #d1aa8b70}
  }
}
@media(prefers-reduced-motion:no-preference){
  [data-slot=composer-shell]:has(button.rounded-full[class*="bg-destructive/90"]:enabled) [data-chat-composer-main-surface]::before{
    background-size:150% 1px,150% 31px;
    animation:fm-rim-drift 5.4s ease-in-out infinite alternate,fm-light 3.4s ease-in-out infinite
  }

}
@keyframes fm-rim-drift{from{background-position:18% 50%}to{background-position:75% 50%}}
@keyframes fm-light{0%,100%{opacity:.507}50%{opacity:.78}}
"""
COMPOSER_STATES = """/* Reserve the wide animated beam for active turns. An empty editor often
   receives automatic focus. Detect a draft from the editor content. */
[data-slot=composer-shell]:not(:has(button.rounded-full[class*="bg-destructive/90"])){
  & [data-chat-composer-main-surface]::before{
    opacity:.32;
    background-image:radial-gradient(ellipse 12% 1px at 50% 50%,#c4b7a6,transparent),
                     radial-gradient(ellipse 13% 7px at 50% 50%,#c4b7a61f,transparent)
  }
  &:has(.composer-tiptap:focus > :not(:empty)):not(:has(.composer-tiptap:focus > p:only-child > br:only-child)){
    --chat-composer-outline:#eee8dc20;
    & [data-chat-composer-main-surface]::before{
      inset:0;height:auto;border-radius:inherit;opacity:.78;
      background:none;
      box-shadow:inset 0 0 0 1px #e3c7ad,inset 0 0 15px 3px #d1aa8b48,0 0 14px 2px #d1aa8b4d;
      mask-image:radial-gradient(ellipse 36% 68% at 22px 22px,black,#000c 30%,transparent),
                 radial-gradient(ellipse 36% 68% at calc(100% - 22px) calc(100% - 22px),black,#000c 26%,transparent);
      mask-size:calc(100% + 44px) calc(100% + 44px);mask-position:center;mask-repeat:no-repeat;mask-clip:no-clip
    }
  }
}
/* Only the working row is unique. Keep each completed fold in history.
   Reserve real height in the measured composer lane, outside its controls.
   Restore normal flow when the user scrolls back. */
@supports (bottom:anchor(--clock-dock top)) and (anchor-scope:all){
  [data-chat-canvas]:has([data-chat-composer-overlay]:not(.inset-0) [data-slot=composer-shell] button.rounded-full[class*="bg-destructive/90"]:enabled):has([data-timeline-row-kind=working]>.border-b){
    & [data-chat-composer-stack]{anchor-name:--clock-dock}
    & [data-chat-composer-overlay] > .chat-composer-lane{padding-top:calc(2.5rem + 12px)}
    &:not(:has([data-scroll-to-end])) .messages-timeline-scroll div:has(>div>.messages-timeline-row-frame>[data-timeline-root]>[data-timeline-row-kind=working]){
      contain:none;
      &>div:has(>.messages-timeline-row-frame>[data-timeline-root]>[data-message-role=assistant])::after{
        position-anchor:var(--turn-here);left:anchor(left);right:anchor(right)
      }
      &>div:has(>.messages-timeline-row-frame>[data-timeline-root]>[data-timeline-row-kind=working]){contain:style!important;z-index:5}
    }
    &:not(:has([data-scroll-to-end])) [data-timeline-row-kind=working]>.border-b{
      position:fixed;position-anchor:--clock-dock;
      bottom:calc(anchor(top) + 12px);left:anchor(left);z-index:12;
      border-bottom-color:transparent;
      width:anchor-size(width);box-sizing:border-box;pointer-events:none;
      & button{pointer-events:auto}
      & button[aria-expanded] > span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    }
  }
}"""
SCRIM = 'linear-gradient(rgba(5,5,4,.24),rgba(5,5,4,.24)),linear-gradient(90deg,rgba(5,5,4,.16),rgba(5,5,4,.56) 24%,rgba(5,5,4,.56) 76%,rgba(5,5,4,.16))'

# Frames of the wallpaper's own shader (Universe palette), rendered zoomed out so several patches of each colour fit a window.
# Each background layer holds its frames stacked in one tall picture and jumps between them with a
# stepped transform, so the whole effect is transform and opacity only (runs on the compositor).
FIELD = os.environ.get('FM_FIELD') or os.path.join(OUT, 'frames')
FRAME_N = 17                  # z0..z16
CELL = (96, 54)
CELLS = (FRAME_N + 1) // 2    # cells per layer
STEP = 2.7                    # seconds per cross-fade (0.75x of the wallpaper's pace at its 0.55x speed setting)
HOLD = 0.1                    # seconds the top layer rests fully clear or fully solid around each jump
TICK = 0.1                    # every animation steps on this beat
NPOS = 2 * (FRAME_N - 1)      # z0..z16 and back again
LOOP = STEP * NPOS
PURPLE_KEEP = float(os.environ.get('FM_PURPLE', '0.85'))   # how much of the purple's brightness survives
WARM_GAIN = float(os.environ.get('FM_WARM', '0.81'))       # the orange band is kept, slightly lifted
PURPLE_LO = float(os.environ.get('FM_PLO', '0.45'))
PURPLE_HI = float(os.environ.get('FM_PHI', '1.0'))
WARM_SHIFT = 0.32                                           # blue taken out of the warm band so it reads orange, not pink
INDIGO = float(os.environ.get('FM_INDIGO', '1'))              # how far a purple patch is turned toward indigo blue
INDIGO_PK = float(os.environ.get('FM_INDIGO_PK', '0'))        # 0 = the whole patch turns indigo; a value such as 3 leaves its peak violet
INDIGO_G = float(os.environ.get('FM_INDIGO_G', '0.1'))     # a touch of green added with it, so the blue is not electric
EDGE_FADE = float(os.environ.get('FM_DS', '2'))             # higher = only the peaks of a purple patch keep colour, the rest goes grey
SPRITE_Q = int(os.environ.get('FM_Q', '80'))                 # WebP quality of the two background pictures; lower values wash the colour out of small patches
def _grade(im):
    """Darken by hue: purple and dim areas go most of the way to black, the warm band stays."""
    px = []
    for r, g, b in (im.get_flattened_data() if hasattr(im, 'get_flattened_data') else im.getdata()):
        w = min(1.0, max(0.0, (r - 0.72 * b) / 36.0))
        v = min(1.0, max(r, g, b) / 118.0)
        t = min(1.0, max(0.0, (v - PURPLE_LO) / (PURPLE_HI - PURPLE_LO)))
        kp = PURPLE_KEEP * t * t * (3 - 2 * t)        # purple under the threshold is black; only its peaks stay
        k = kp + (WARM_GAIN - kp) * w
        rr, gg, bb = r * k, g * k, b * k * (1 - WARM_SHIFT * w)
        h = INDIGO * (1 - w) * (1 - t ** INDIGO_PK if INDIGO_PK else 1)           # red taken out of the patch body, a little green put in: violet becomes indigo blue
        rr, gg = rr * (1 - h), gg + INDIGO_G * h * bb
        ds = (1 - w) * (1 - t ** EDGE_FADE)           # the dim edge of a purple blob loses its colour, so no purple cast is left on the black
        y = 0.3 * rr + 0.4 * gg + 0.3 * bb
        rr, gg, bb = rr + (y - rr) * ds, gg + (y - gg) * ds, bb + (y - bb) * ds
        px.append((min(255, int(rr + .5)), min(255, int(gg + .5)), min(255, int(bb + .5))))
    out = im.copy(); out.putdata(px); return out
def _sprite(ids):
    import io
    from PIL import Image
    sp = Image.new('RGB', (CELL[0], CELL[1] * CELLS))
    for k, i in enumerate(ids):
        sp.paste(_grade(Image.open(os.path.join(FIELD, f'z{i}.png')).convert('RGB').resize(CELL, Image.LANCZOS)), (0, CELL[1] * k))
    b = io.BytesIO(); sp.save(b, 'WEBP', quality=SPRITE_Q, method=6)
    return 'url("data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode() + '")'
_even = list(range(0, FRAME_N, 2)); _odd = list(range(1, FRAME_N, 2))
SB = _sprite(_even); SA = _sprite(_odd + [_odd[-1]] * (CELLS - len(_odd)))
def _pct(x):
    return ('%.3f' % x).rstrip('0').rstrip('.') + '%'
def _jump(name, items):
    """items: (position index where the layer jumps, frame index). Groups equal frames into one keyframe selector."""
    by = {}
    for pos, fr in items:
        by.setdefault(fr // 2, []).append(pos)
    return '@keyframes ' + name + '{' + ''.join(
        ','.join(_pct(100.0 * x / NPOS) for x in sorted(set(ps))) + '{transform:translateY(' + ('0' if cell == 0 else '-' + _pct(100.0 * cell / CELLS)) + ')}'
        for cell, ps in sorted(by.items())) + '}'
_seq = lambda k: k if k < FRAME_N else NPOS - k
# base layer shows the even positions, top layer the odd ones; each jumps to its next frame while the other covers it
KF_B = _jump('fm-jb', [(0, 0), (NPOS, 0), (NPOS - 1, 0)] + [(k - 1, _seq(k)) for k in range(2, NPOS, 2)])
KF_A = _jump('fm-ja', [(NPOS, 1)] + [(k - 1, _seq(k)) for k in range(1, NPOS, 2)])
FADE_STEPS = round((STEP - 2 * HOLD) / TICK)
DRIFT = 120
ORIGIN = _pct(50.0 / CELLS)
def _y(v):   # a vertical shift given in percent of one cell
    return _pct(v / CELLS)

# Calm quotes that rotate under "Stay Focused.". The texts live in quotes.json; quotes.py turns them into one
# small animated picture. Only as many as fit the css limit are used (see main()).
import quotes as _quotes
QUOTES = [tuple(x) for x in json.load(open(os.path.join(OUT, 'quotes.json')))]
Q_HOLD = int(os.environ.get('FM_QHOLD', '120'))   # seconds each one stays
Q_W = 260
Q_H = _quotes.slot_height()
QSVG = '@@QUOTES@@'                                # filled in by main()
LIMIT = int(os.environ.get('FM_LIMIT', '50000'))   # T3 Code's limit on theme css (50000 from the mid November 2026 builds)
Q_COUNTS = [72, 64, 60, 54, 48, 45, 40, 36, 32, 30, 27, 25, 24, 20, 18, 16, 15, 12, 10, 9, 8, 6, 5, 4, 3]   # counts the picture can cycle cheaply

CSS = f"""
html[data-theme-id]{{--fm-serif:Constantia,"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;--fm-line:rgba(255,255,255,.1);--fm-q:{QSVG};--fm-g:{GRAIN}}}
html.dark[data-theme-id]{{--guest:#a8856c;--guest-foreground:#dab99e;--color-violet-300:#e2d7c1;--color-indigo-300:#d1aa8b;--color-fuchsia-300:#e2d7c1;--app-scrollbar-thumb:#ffffff24;--app-scrollbar-thumb-hover:#ffffff47}}
diffs-container{{--code-background:#090908}}
::selection{{background:rgba(185,144,113,.40)}}
:is(.chat-markdown,.composer-tiptap) ::selection{{color:#f6eedd}}
::highlight(t3-assistant-citation-comment){{background-color:rgba(185,144,113,.40)}}
::highlight(t3-assistant-citation){{background-color:color-mix(in oklab,#b99071 calc(var(--assistant-citation-highlight-opacity)*100%),transparent)}}

[data-slot="sidebar-wrapper"]{{position:relative;isolation:isolate;overflow:clip}}
[data-slot="sidebar-wrapper"]::before,[data-slot="sidebar-wrapper"]::after{{content:"";position:absolute;left:-9%;right:-9%;top:-9%;height:{_pct(118*CELLS)};z-index:-1;pointer-events:none;background:0 0/100% 100% no-repeat;transform-origin:50% {ORIGIN};scale:1.14}}
[data-slot="sidebar-wrapper"]::before{{background-image:{SB}}}
[data-slot="sidebar-wrapper"]::after{{background-image:{SA};opacity:0}}
@media (prefers-reduced-motion:no-preference){{
[data-slot="sidebar-wrapper"]::before{{animation:fm-drift {DRIFT}s steps({round(DRIFT/TICK)}) infinite alternate,fm-jb {LOOP:g}s step-end infinite}}
[data-slot="sidebar-wrapper"]::after{{animation:fm-drift {DRIFT}s steps({round(DRIFT/TICK)}) infinite alternate,fm-ja {LOOP:g}s step-end infinite,fm-fade {STEP:g}s steps({FADE_STEPS}) infinite alternate}}
[data-base-ui-inert] [data-slot="sidebar-wrapper"]::before,[data-base-ui-inert] [data-slot="sidebar-wrapper"]::after{{animation-play-state:paused}}
}}
@keyframes fm-drift{{from{{translate:-2.5% -{_y(1.5)};rotate:-2deg;scale:1.1}}to{{translate:2.5% {_y(2)};rotate:3deg;scale:1.24}}}}
@keyframes fm-fade{{0%,{_pct(100*HOLD/STEP)}{{opacity:0}}{_pct(100-100*HOLD/STEP)},100%{{opacity:1}}}}
{KF_B}
{KF_A}

[data-slot="sidebar-inset"]:has([data-chat-column]),[data-slot="sidebar-inset"]>div,html[data-theme-id] [data-chat-header],[data-workspace-area="conversation"],[data-timeline-loading]{{background-color:transparent}}
[data-chat-column]{{background:var(--fm-g),linear-gradient(180deg,rgba(255,255,255,.03),transparent 140px),{SCRIM}{MAT};box-shadow:inset 0 1px 0 rgba(255,255,255,.1)}}
html[data-theme-id] [data-chat-header]{{background-image:linear-gradient(90deg,transparent,rgba(255,255,255,.16) 30%,rgba(209,170,139,.23) 70%,transparent),linear-gradient(rgba(5,5,4,.42),rgba(5,5,4,.42));background-size:100% 1px,100% 100%;background-position:0 100%,0 0;background-repeat:no-repeat}}
[data-slot="sidebar-inner"]{{background-image:var(--fm-g),linear-gradient(180deg,rgba(255,255,255,.035),transparent 40%);background-size:auto;box-shadow:inset -1px 0 0 rgba(255,255,255,.07),inset 0 1px 0 rgba(255,255,255,.1)}}
/*words*/[data-app-sidebar] [data-slot="sidebar-footer"]::before{{content:"Stay Focused.";font:400 14px/1 var(--fm-serif);color:#d9ceb8;opacity:.62;padding:6px 8px 2px}}/*end*/

[data-chat-composer-stack] h1{{font-family:var(--fm-serif);letter-spacing:0}}
[data-timeline-row-kind] div.chat-markdown{{font-size:.90625rem;line-height:1.7}}
.chat-markdown :is(h1,h2,h3,h4,h5,h6){{font-weight:650;letter-spacing:-.01em}}
html[data-theme-id] :is(.chat-markdown,.composer-tiptap) .chat-markdown-codeblock{{border-color:var(--fm-line)}}
span[class*="app-theme-message-action,var(--color-emerald"]{{color:#fda4af}}
[data-user-message-bubble].bg-message{{{BUBBLE_RULE}}}
[data-thread-details-card]{{background:var(--fm-g),linear-gradient(180deg,rgba(255,255,255,.035),transparent 40%),{PANEL}}}
[data-thread-details-panel=inline]>[data-thread-details-card]{{backdrop-filter:none}}
[data-slot="composer-shell"]{{anchor-scope:--fm-m;anchor-name:--fm-s;--glass-opacity:{PANEL_PCT}%;--chat-composer-glass-surface:#0a0a0a;--chat-composer-highlight:transparent;--chat-composer-outline:rgba(238,232,220,.1)}}
[data-slot="composer-shell"]::before{{background-image:var(--fm-g),linear-gradient(180deg,rgba(255,255,255,.035),transparent 40%)}}
[data-chat-composer-main-surface]{{anchor-name:--fm-m}}
[data-slot="composer-shell"]:is([data-context-row],:has([data-composer-banner-surface=attached]))::before{{display:block;top:anchor(--fm-m top,0px)}}
[data-slot="composer-shell"][data-context-row]::before{{bottom:-12px}}
[data-slot="composer-shell"]:has([data-composer-banner-surface=attached]) [data-chat-composer-main-surface],[data-context-row] [data-slot="composer-context-strip"]{{background:none;backdrop-filter:none}}
[data-context-row] [data-slot="composer-host"]::before{{display:none}}

[data-slot=project-monogram]{{--color-indigo-400:#b8a88c;--color-violet-400:#c9b48f;--color-purple-400:#c49a7a;--color-fuchsia-400:#d08a7a}}
[data-markdown-alert=important]{{border-color:rgba(207,196,174,.7)}}
[data-markdown-alert=important]>[data-markdown-alert-label]{{color:#e2d7c1}}
pre :is([style*="9d6afb" i],[style*="157, 106, 251"]){{color:#e6d5b0!important}}
pre :is([style*="d568ea" i],[style*="213, 104, 234"]){{color:#d1aa8b!important}}
[data-pierre-icon]:is([data-icon-token=css],[data-icon-token=bootstrap],[data-icon-token=eslint],[data-icon-token=terraform],[data-icon-token=wasm]){{color:#c9b48f!important}}
[data-pierre-icon]:is([data-icon-token=astro],[data-icon-token=database],[data-icon-token=vite]){{color:#d1aa8b!important}}
file-tree-container{{--trees-icon-indigo:#c9b48f;--trees-icon-purple:#d1aa8b}}
[role=switch][data-unchecked]{{background-color:#6a6864}}
[data-slot="sidebar"][data-mobile="true"]{{background-color:#070706}}
[data-chat-canvas]{{anchor-scope:--fm-c,--fm-d,--fm-s,--clock-dock;anchor-name:--fm-c}}
aside[data-density=full]{{anchor-name:--fm-d}}
/*words*/aside[data-density=full]::before,aside[data-density=full]::after,[data-chat-composer-overlay].inset-0>.chat-composer-lane::before,[data-chat-composer-overlay].inset-0>.chat-composer-lane::after{{position:fixed;position-visibility:no-overflow;justify-self:center;pointer-events:none}}
aside[data-density=full]::before,[data-chat-composer-overlay].inset-0>.chat-composer-lane::before{{content:"Stay Focused.";font:400 24px/1 var(--fm-serif);height:1em;color:#e2d7c1;opacity:.85;white-space:nowrap}}
aside[data-density=full]::after,[data-chat-composer-overlay].inset-0>.chat-composer-lane::after{{content:var(--fm-q)/"";width:{Q_W}px;height:{Q_H}px;opacity:.8}}
aside[data-density=full]::before,aside[data-density=full]::after{{left:anchor(--fm-s right);right:anchor(--fm-c right);align-self:end}}
aside[data-density=full]::before{{top:calc(anchor(--fm-d bottom) + 28px);bottom:calc(anchor(--fm-c bottom) + {Q_H + 38}px)}}
aside[data-density=full]::after{{top:calc(anchor(--fm-d bottom) + 66px);bottom:calc(anchor(--fm-c bottom) + 24px)}}
[data-chat-composer-overlay].inset-0>.chat-composer-lane::before,[data-chat-composer-overlay].inset-0>.chat-composer-lane::after{{left:anchor(--fm-s left);right:anchor(--fm-s right);align-self:center}}
[data-chat-composer-overlay].inset-0>.chat-composer-lane::before{{font-size:clamp(28px,3.4vw,46px);top:calc(anchor(--fm-s bottom) + 34px);bottom:calc(anchor(--fm-c bottom) + {Q_H + 30}px)}}
[data-chat-composer-overlay].inset-0>.chat-composer-lane::after{{top:calc(anchor(--fm-s bottom) + 48px + clamp(28px,3.4vw,46px));bottom:calc(anchor(--fm-c bottom) + 16px)}}
.z-20.inset-0~[data-thread-details-panel]::before,.z-20.inset-0~[data-thread-details-panel]::after{{display:none}}/*end*/
{MSG_RULE}
{TURN_RULES}
{COMPOSER_RULES}
"""
CSS = re.sub(r'/\*words\*/(.*?)/\*end\*/', (lambda m: m.group(1)) if WORDS else '', CSS, flags=re.S)
if not WORDS:
    CSS = CSS.replace(f'--fm-q:{QSVG};', '')

MOCKFIX = '[data-slot="scroll-area"]{max-height:calc(100vh - 134px - 84px - 30px)!important;overflow:hidden!important}'

def minify(css):
    css = re.sub(r'\n+', '\n', css.strip())
    return css

def var_name(role):
    if role == 'terminalSelection':
        return '--app-theme-terminal-selection-background'
    return '--app-theme-' + re.sub(r'([A-Z])', lambda m: '-' + m.group(1).lower(), role)

def main():
    from squeeze import squeeze
    extra = open(os.path.join(OUT, 'clawd-set.css')).read()      # layout rules adapted from T3 Clawd (MIT), see CREDITS.md
    extra += open(os.path.join(OUT, 'surfaces.css')).read()      # menus, popups, tooltips and dialogs in the same frosted look
    extra += open(os.path.join(OUT, 'sidebar-more.css')).read()  # section headers with a Recents label, thinner sidebar icons, amber Settle (also adapted from T3 Clawd)
    extra += open(os.path.join(OUT, 'pickers-more.css')).read()  # one line project rows, quieter palette footer, soft link underline, favourites star (also adapted from T3 Clawd)
    extra += open(os.path.join(OUT, 'surfaces-more.css')).read().replace('@@PANEL@@', PANEL)   # right panel, settings window and pull requests page in the same look
    if LIMIT > 20000:
        extra += open(os.path.join(OUT, 'reasoning-slider.css')).read()
    if WORDS:
        extra += _quotes.KEEPER_CSS                              # keeps the quote picture's clock running between screens
        extra += '@media(prefers-reduced-motion:reduce){html[data-theme-id]{--fm-q:none}}'   # no quote rotation when reduced motion is asked for
    if WORDS and LIMIT > 20000:                                         # room to spare: hide the new chat words while a notice banner shows
        extra += '[data-chat-composer-overlay]:has([data-composer-banner-stack])>.chat-composer-lane::before,[data-chat-composer-overlay]:has([data-composer-banner-stack])>.chat-composer-lane::after{display:none}'
    want = int(os.environ.get('FM_QUOTES', '0'))
    for n in ([want] if want else [c for c in Q_COUNTS if c <= len(QUOTES)]):
        pic, h = _quotes.quotes_svg(QUOTES[:n], hold_seconds=Q_HOLD, width=Q_W)
        assert h == Q_H
        css = squeeze(minify(CSS).replace('@@QUOTES@@', pic) + extra)
        # Keep the desktop timer and three draft states together. The legacy
        # 20k export keeps its existing controls.
        if LIMIT > 20000 and COMPOSER_RULES:
            css += COMPOSER_STATES
        if len(css) <= LIMIT:
            break
    print('quotes used', n, 'of', len(QUOTES))
    theme = {"version": 1, "name": "Focus Mat", "appearance": "dark", "canvas": COLORS['canvas'],
             "accent": COLORS['accent'], "colors": COLORS, "css": css}
    open(os.path.join(OUT, 'theme.css'), 'w').write(css)
    js = json.dumps(theme, indent=2)
    open(os.path.join(OUT, 'theme.json'), 'w').write(js)
    cap = 32768 if LIMIT <= 20000 else 6 * LIMIT + 16384   # the app's cap on the whole theme file
    print('css chars', len(css), '/', LIMIT, '| json bytes', len(js.encode()), '/', cap)
    assert len(css) <= LIMIT and len(js.encode()) <= cap
    if not os.path.isdir(MOCK):
        return
    vars_css = 'html[data-theme-id]{' + ';'.join(f'{var_name(k)}:{v}' for k, v in COLORS.items()) + '}'
    for page in ('index', 'empty'):
        src = open(os.path.join(MOCK, page + '.html')).read()
        a = src.index('<style id="theme-vars">'); b = src.index('</style>', a)
        src = src[:a] + '<style id="theme-vars">\n' + vars_css + '\n' + src[b:]
        a = src.index('<style id="theme-css">'); b = src.index('</style>', a)
        for tag, extra in [('', '')] + [(f'-t{i}', f'[data-slot="sidebar-wrapper"]::before,[data-slot="sidebar-wrapper"]::after{{animation-delay:-{d}s!important;animation-play-state:paused!important}}') for i, d in enumerate([0, 1, 2, 11, 31])]:
            out = src[:a] + '<style id="theme-css">\n' + css + '\n' + extra + '\n' + MOCKFIX + '\n' + src[b:]
            open(os.path.join(OUT, f'test-{page}{tag}.html'), 'w').write(out)

if __name__ == '__main__':
    main()
