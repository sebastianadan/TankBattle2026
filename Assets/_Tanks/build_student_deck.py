"""
Generate the student-facing PowerPoint deck for the Tank Battle 2026 AI tournament.
Run from anywhere:  python build_student_deck.py
Produces: TankBattle2026_StudentDeck.pptx in the same folder.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import os

# -----------------------------------------------------------------------------
# Theme
# -----------------------------------------------------------------------------
BG       = RGBColor(0x0F, 0x14, 0x1E)   # near-black navy
PANEL    = RGBColor(0x1A, 0x22, 0x33)   # dark panel
ACCENT   = RGBColor(0xFF, 0xB7, 0x00)   # tank yellow
ACCENT2  = RGBColor(0x4F, 0xC3, 0xF7)   # cyan
GOOD     = RGBColor(0x66, 0xBB, 0x6A)   # green
BAD      = RGBColor(0xEF, 0x53, 0x50)   # red
TEXT     = RGBColor(0xEC, 0xEF, 0xF4)   # off white
MUTED    = RGBColor(0x9A, 0xA5, 0xB1)   # muted gray
CODE_BG  = RGBColor(0x10, 0x18, 0x24)
CODE_FG  = RGBColor(0xE6, 0xE6, 0xE6)

FONT_TITLE = "Bahnschrift"
FONT_BODY  = "Segoe UI"
FONT_CODE  = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------

def new_pres():
    p = Presentation()
    p.slide_width  = SLIDE_W
    p.slide_height = SLIDE_H
    return p

def add_blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])  # blank

def paint_bg(slide, color=BG):
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    rect.line.fill.background()
    rect.fill.solid()
    rect.fill.fore_color.rgb = color
    return rect

def add_textbox(slide, left, top, width, height, text,
                font=FONT_BODY, size=18, bold=False, color=TEXT,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    # first line in tf.paragraphs[0]
    lines = text.split("\n") if isinstance(text, str) else [text]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb

def add_panel(slide, left, top, width, height, color=PANEL, line_color=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shp.adjustments[0] = 0.05
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    if line_color is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(1)
    shp.shadow.inherit = False
    return shp

def add_accent_bar(slide, left, top, width=Inches(0.18), height=Inches(0.6), color=ACCENT):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    bar.line.fill.background()
    bar.fill.solid()
    bar.fill.fore_color.rgb = color
    return bar

def add_slide_header(slide, title, subtitle=None):
    """Standard slide header: accent bar + title + optional subtitle."""
    add_accent_bar(slide, Inches(0.6), Inches(0.55), Inches(0.18), Inches(0.7))
    add_textbox(slide, Inches(0.9), Inches(0.45), Inches(11.5), Inches(0.9),
                title, font=FONT_TITLE, size=34, bold=True, color=TEXT)
    if subtitle:
        add_textbox(slide, Inches(0.9), Inches(1.15), Inches(11.5), Inches(0.5),
                    subtitle, font=FONT_BODY, size=16, color=MUTED)
    # thin divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                  Inches(0.6), Inches(1.65),
                                  Inches(12.13), Emu(8000))
    line.line.fill.background()
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0x2A, 0x35, 0x47)

def add_footer(slide, page_num, total):
    add_textbox(slide, Inches(0.6), Inches(7.05), Inches(8.0), Inches(0.35),
                "Tank Battle 2026  -  AI Tournament Activity",
                font=FONT_BODY, size=10, color=MUTED)
    add_textbox(slide, Inches(11.5), Inches(7.05), Inches(1.2), Inches(0.35),
                f"{page_num} / {total}",
                font=FONT_BODY, size=10, color=MUTED, align=PP_ALIGN.RIGHT)

def add_bullets(slide, left, top, width, height, items, size=18, gap=8,
                bullet_color=ACCENT, text_color=TEXT):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(gap)
        # bullet marker
        r1 = p.add_run()
        r1.text = "▸  "
        r1.font.name = FONT_BODY
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = bullet_color
        # text
        r2 = p.add_run()
        r2.text = item
        r2.font.name = FONT_BODY
        r2.font.size = Pt(size)
        r2.font.color.rgb = text_color
    return tb

def add_code_block(slide, left, top, width, height, code, size=14, lang_label=None):
    panel = add_panel(slide, left, top, width, height, color=CODE_BG,
                      line_color=RGBColor(0x2A, 0x35, 0x47))
    if lang_label:
        tag = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                     left + Inches(0.15), top + Inches(0.12),
                                     Inches(0.85), Inches(0.32))
        tag.adjustments[0] = 0.4
        tag.fill.solid()
        tag.fill.fore_color.rgb = ACCENT
        tag.line.fill.background()
        ttf = tag.text_frame
        ttf.margin_left = ttf.margin_right = Emu(0)
        ttf.margin_top = ttf.margin_bottom = Emu(0)
        ttf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tp = ttf.paragraphs[0]
        tp.alignment = PP_ALIGN.CENTER
        tr = tp.add_run()
        tr.text = lang_label
        tr.font.name = FONT_BODY
        tr.font.size = Pt(10)
        tr.font.bold = True
        tr.font.color.rgb = BG

    tb = slide.shapes.add_textbox(left + Inches(0.25),
                                  top + (Inches(0.55) if lang_label else Inches(0.2)),
                                  width - Inches(0.5),
                                  height - (Inches(0.7) if lang_label else Inches(0.4)))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    lines = code.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = line if line else " "
        r.font.name = FONT_CODE
        r.font.size = Pt(size)
        r.font.color.rgb = CODE_FG

def add_check_row(slide, left, top, width, text, ok=True, size=15):
    icon = "[OK]" if ok else "[NO]"
    color = GOOD if ok else BAD
    tb = slide.shapes.add_textbox(left, top, width, Inches(0.4))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = icon + "  "
    r1.font.name = FONT_CODE
    r1.font.bold = True
    r1.font.size = Pt(size)
    r1.font.color.rgb = color
    r2 = p.add_run()
    r2.text = text
    r2.font.name = FONT_BODY
    r2.font.size = Pt(size)
    r2.font.color.rgb = TEXT

# -----------------------------------------------------------------------------
# Slide builders
# -----------------------------------------------------------------------------

def slide_title(prs, total):
    s = add_blank(prs)
    paint_bg(s)
    # big accent block on left
    block = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                               0, 0, Inches(4.2), SLIDE_H)
    block.line.fill.background()
    block.fill.solid()
    block.fill.fore_color.rgb = ACCENT
    # subtitle tag
    add_textbox(s, Inches(0.5), Inches(0.6), Inches(3.0), Inches(0.4),
                "VIDEOGAME CLASS", font=FONT_TITLE, size=14, bold=True, color=BG)
    add_textbox(s, Inches(0.5), Inches(1.1), Inches(3.5), Inches(2.4),
                "TANK\nBATTLE\n2026",
                font=FONT_TITLE, size=72, bold=True, color=BG)
    add_textbox(s, Inches(0.5), Inches(5.6), Inches(3.5), Inches(0.5),
                "AI Tournament Activity",
                font=FONT_TITLE, size=22, bold=True, color=BG)

    # right side content
    add_textbox(s, Inches(4.8), Inches(1.4), Inches(8.0), Inches(0.7),
                "Build your own AI tank.",
                font=FONT_TITLE, size=44, bold=True, color=TEXT)
    add_textbox(s, Inches(4.8), Inches(2.4), Inches(8.0), Inches(0.6),
                "Drop it in the arena. Last tank standing wins.",
                font=FONT_BODY, size=22, color=ACCENT2)

    add_panel(s, Inches(4.8), Inches(3.5), Inches(8.0), Inches(2.6))
    add_textbox(s, Inches(5.1), Inches(3.65), Inches(7.5), Inches(0.4),
                "TODAY YOU WILL:", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    add_bullets(s, Inches(5.1), Inches(4.05), Inches(7.5), Inches(2.0), [
        "Write a C# class that controls one tank",
        "Use sensors to read the battlefield and actuators to drive & shoot",
        "Package your AI as a Unity prefab and submit it for the tournament",
    ], size=17)

    add_textbox(s, Inches(4.8), Inches(6.5), Inches(8.0), Inches(0.5),
                "Goal:  outsmart everyone else in the class.",
                font=FONT_BODY, size=16, bold=True, color=MUTED)
    return s

def slide_agenda(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "What we'll cover", "A quick map of this session")
    add_footer(s, page, total)

    items_left = [
        "1.  The challenge",
        "2.  How a tank is built (the components)",
        "3.  Your job: write a TankAIBase subclass",
        "4.  Step-by-step: script -> prefab -> test",
    ]
    items_right = [
        "5.  Sensors you can read",
        "6.  Actuators you can call",
        "7.  Worked example: SimpleHunterAI",
        "8.  Rules, submission & tournament format",
    ]
    add_panel(s, Inches(0.6), Inches(2.0), Inches(6.0), Inches(4.6))
    add_bullets(s, Inches(0.9), Inches(2.2), Inches(5.5), Inches(4.2),
                items_left, size=18, gap=14)
    add_panel(s, Inches(6.8), Inches(2.0), Inches(6.0), Inches(4.6))
    add_bullets(s, Inches(7.1), Inches(2.2), Inches(5.5), Inches(4.2),
                items_right, size=18, gap=14)
    return s

def slide_challenge(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "The challenge",
                     "Every student writes one AI. All AIs fight at the same time.")
    add_footer(s, page, total)

    add_panel(s, Inches(0.6), Inches(2.0), Inches(6.0), Inches(4.6))
    add_textbox(s, Inches(0.9), Inches(2.2), Inches(5.5), Inches(0.5),
                "THE GAME", font=FONT_TITLE, size=16, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.9), Inches(2.7), Inches(5.5), Inches(3.8), [
        "3D top-down arena with NavMesh navigation",
        "Each tank: move, rotate, charge & fire a shell",
        "Shells have splash damage; tanks have HP",
        "When only one tank is alive, the round ends",
        "Multiple rounds -> most wins is the champion",
    ], size=17)

    add_panel(s, Inches(6.8), Inches(2.0), Inches(6.0), Inches(4.6))
    add_textbox(s, Inches(7.1), Inches(2.2), Inches(5.5), Inches(0.5),
                "YOUR JOB", font=FONT_TITLE, size=16, bold=True, color=ACCENT)
    add_bullets(s, Inches(7.1), Inches(2.7), Inches(5.5), Inches(3.8), [
        "Decide WHO to target",
        "Decide WHERE to drive",
        "Decide WHEN to start charging a shot",
        "Decide WHEN to release the shot",
        "Decide WHEN to flee",
    ], size=17, bullet_color=ACCENT2)
    return s

def slide_tank_anatomy(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Anatomy of a tank",
                     "Pre-built Unity components - you don't write these")
    add_footer(s, page, total)

    cards = [
        ("TankMovement",  "Drives the Rigidbody.\nWe set IsComputerControlled = true.", ACCENT),
        ("TankShooting",  "Charges & fires shells.\nExposes IsCharging, StartCharging, StopCharging.", ACCENT2),
        ("TankHealth",    "Tracks HP, handles death\n& explosion FX.", GOOD),
        ("NavMeshAgent\n(via NavMesh)", "Pathfinding around\nobstacles in the arena.", BAD),
    ]
    card_w = Inches(2.85); card_h = Inches(2.2)
    gap = Inches(0.15)
    start_x = Inches(0.6); y = Inches(2.1)
    for i, (title, body, color) in enumerate(cards):
        x = start_x + (card_w + gap) * i
        add_panel(s, x, y, card_w, card_h)
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, card_w, Inches(0.12))
        bar.line.fill.background(); bar.fill.solid(); bar.fill.fore_color.rgb = color
        add_textbox(s, x + Inches(0.2), y + Inches(0.25), card_w - Inches(0.4), Inches(0.8),
                    title, font=FONT_TITLE, size=18, bold=True, color=TEXT)
        add_textbox(s, x + Inches(0.2), y + Inches(1.1), card_w - Inches(0.4), Inches(1.0),
                    body, font=FONT_BODY, size=13, color=MUTED)

    # Big takeaway panel
    add_panel(s, Inches(0.6), Inches(4.6), Inches(12.13), Inches(2.0),
              color=RGBColor(0x1F, 0x2B, 0x1F), line_color=GOOD)
    add_textbox(s, Inches(0.9), Inches(4.75), Inches(11.5), Inches(0.5),
                "THE TAKEAWAY", font=FONT_TITLE, size=14, bold=True, color=GOOD)
    add_textbox(s, Inches(0.9), Inches(5.15), Inches(11.5), Inches(1.4),
                "All of this already works. You just plug in the BRAIN.\n"
                "Your AI is one C# class that decides what the tank should do this frame.",
                font=FONT_BODY, size=20, bold=True, color=TEXT)
    return s

def slide_architecture(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Where YOUR code fits",
                     "You write one subclass of TankAIBase. That is it.")
    add_footer(s, page, total)

    # Three stacked layers
    layers = [
        ("Unity Engine",         "Rigidbody, NavMesh, Renderers", MUTED),
        ("Tank Scripts (provided)", "TankMovement, TankShooting, TankHealth, TankAIBase",
         ACCENT2),
        ("YOUR AI",              "YourTankAI : TankAIBase  ->  OnTankUpdate()", ACCENT),
    ]
    y = Inches(2.0); h = Inches(1.3); gap = Inches(0.15)
    for i, (name, sub, col) in enumerate(layers):
        top = y + (h + gap) * i
        add_panel(s, Inches(0.6), top, Inches(7.5), h,
                  color=PANEL, line_color=col)
        add_accent_bar(s, Inches(0.6), top, Inches(0.18), h, color=col)
        add_textbox(s, Inches(0.95), top + Inches(0.2),
                    Inches(7.0), Inches(0.5),
                    name, font=FONT_TITLE, size=20, bold=True, color=TEXT)
        add_textbox(s, Inches(0.95), top + Inches(0.7),
                    Inches(7.0), Inches(0.5),
                    sub, font=FONT_CODE, size=13, color=MUTED)

    # Side flow callout
    add_panel(s, Inches(8.4), Inches(2.0), Inches(4.3), Inches(4.55),
              color=RGBColor(0x1C, 0x24, 0x16), line_color=ACCENT)
    add_textbox(s, Inches(8.6), Inches(2.15), Inches(4.0), Inches(0.5),
                "EVERY FRAME", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    add_bullets(s, Inches(8.6), Inches(2.65), Inches(4.0), Inches(3.8), [
        "Unity calls OnTankUpdate()",
        "You read sensors  (enemies, distance...)",
        "You call actuators (move, charge, fire)",
        "Engine moves the tank for you",
    ], size=15, gap=10)
    return s

def slide_step1_script(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Step 1  -  Create your AI script",
                     "Project window -> Right click -> Create -> C# Script")
    add_footer(s, page, total)

    add_panel(s, Inches(0.6), Inches(2.0), Inches(5.0), Inches(4.6))
    add_textbox(s, Inches(0.9), Inches(2.15), Inches(4.5), Inches(0.5),
                "WHERE", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    add_bullets(s, Inches(0.9), Inches(2.6), Inches(4.5), Inches(3.6), [
        "Folder: Assets/_Tanks/Scripts/Tank/_StudentAIs/YourName/",
        "Right-click -> Create -> C# Script",
        "Name MUST match the class name",
        "Example file: AliceTankAI.cs",
    ], size=16, gap=10)
    add_textbox(s, Inches(0.9), Inches(5.7), Inches(4.5), Inches(0.5),
                "RULE", font=FONT_TITLE, size=14, bold=True, color=BAD)
    add_textbox(s, Inches(0.9), Inches(6.05), Inches(4.5), Inches(0.6),
                "Only edit YOUR file. Don't touch shared scripts.",
                font=FONT_BODY, size=14, color=TEXT)

    code = ("using UnityEngine;\n"
            "\n"
            "namespace Tanks.Complete\n"
            "{\n"
            "    public class AliceTankAI : TankAIBase\n"
            "    {\n"
            "        protected override void OnTankUpdate()\n"
            "        {\n"
            "            // YOUR AI GOES HERE\n"
            "        }\n"
            "    }\n"
            "}\n")
    add_code_block(s, Inches(5.85), Inches(2.0), Inches(6.9), Inches(4.6),
                   code, size=16, lang_label="C#")
    return s

def slide_step2_prefab(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Step 2  -  Make a prefab variant",
                     "One prefab per student = one tank in the tournament")
    add_footer(s, page, total)

    steps = [
        ("1", "Open Project window",
              "Navigate to Assets/_Tanks/Prefabs/Tanks/"),
        ("2", "Right-click Tank.prefab",
              "Choose: Create -> Prefab Variant"),
        ("3", "Rename your variant",
              "Tank_Alice  (use your own name)"),
        ("4", "Double-click to open",
              "Edit it in the Prefab editor"),
        ("5", "Select the root Tank",
              "Add Component -> search 'AliceTankAI'"),
        ("6", "Fill in identity fields",
              "m_TankName, m_AuthorName, m_TankColor"),
    ]
    cols = 3; rows = 2
    card_w = Inches(3.95); card_h = Inches(2.05)
    x0 = Inches(0.6); y0 = Inches(2.0); gx = Inches(0.2); gy = Inches(0.2)
    for i, (n, title, body) in enumerate(steps):
        r = i // cols; c = i % cols
        x = x0 + (card_w + gx) * c
        y = y0 + (card_h + gy) * r
        add_panel(s, x, y, card_w, card_h)
        # number badge
        badge = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                   x + Inches(0.2), y + Inches(0.2),
                                   Inches(0.6), Inches(0.6))
        badge.fill.solid(); badge.fill.fore_color.rgb = ACCENT
        badge.line.fill.background()
        btf = badge.text_frame
        btf.margin_left = btf.margin_right = Emu(0)
        btf.margin_top = btf.margin_bottom = Emu(0)
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run(); br.text = n
        br.font.name = FONT_TITLE; br.font.size = Pt(20); br.font.bold = True
        br.font.color.rgb = BG
        add_textbox(s, x + Inches(0.95), y + Inches(0.25),
                    card_w - Inches(1.1), Inches(0.55),
                    title, font=FONT_TITLE, size=16, bold=True, color=TEXT)
        add_textbox(s, x + Inches(0.25), y + Inches(0.95),
                    card_w - Inches(0.4), Inches(1.0),
                    body, font=FONT_BODY, size=13, color=MUTED)
    return s

def slide_lifecycle(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "The lifecycle of your AI",
                     "Three optional hooks. Only OnTankUpdate is required.")
    add_footer(s, page, total)

    hooks = [
        ("OnTankSpawned()",
         "Called ONCE when this tank enters the arena.",
         "Set up any per-round state. Optional.", ACCENT2),
        ("OnTankUpdate()",
         "Called EVERY FRAME while the tank is alive.",
         "This is where your AI lives. Required.", ACCENT),
        ("OnTankDestroyed()",
         "Called ONCE when the tank dies or the round ends.",
         "Cleanup if needed. Optional.", BAD),
    ]
    y = Inches(2.05); h = Inches(1.45); gap = Inches(0.15)
    for i, (name, when, why, col) in enumerate(hooks):
        top = y + (h + gap) * i
        add_panel(s, Inches(0.6), top, Inches(12.13), h,
                  color=PANEL, line_color=col)
        add_accent_bar(s, Inches(0.6), top, Inches(0.18), h, color=col)
        add_textbox(s, Inches(0.95), top + Inches(0.18),
                    Inches(5.5), Inches(0.55),
                    name, font=FONT_CODE, size=20, bold=True, color=TEXT)
        add_textbox(s, Inches(0.95), top + Inches(0.7),
                    Inches(8.0), Inches(0.4),
                    when, font=FONT_BODY, size=13, color=MUTED)
        add_textbox(s, Inches(0.95), top + Inches(1.0),
                    Inches(8.0), Inches(0.4),
                    why, font=FONT_BODY, size=13, color=TEXT)
    return s

def slide_sensors(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Sensors  -  read the battlefield",
                     "All available inside OnTankUpdate()")
    add_footer(s, page, total)

    sensors_left = [
        ("MyPosition", "Vector3", "Your world position"),
        ("MyForward", "Vector3", "Direction your gun points"),
        ("MyHealth01", "float 0..1", "Your current HP fraction"),
        ("MaxShotDistance", "float", "How far a max-charged shot lands"),
        ("CanShoot", "bool", "Cooldown done & not charging"),
        ("IsCharging / CurrentChargeRatio", "bool / 0..1", "Shot charge status"),
    ]
    sensors_right = [
        ("GetNearestEnemy()", "TankAIBase", "Closest live enemy"),
        ("GetWeakestEnemy()", "TankAIBase", "Lowest HP enemy"),
        ("GetEnemies()", "List", "All live enemies"),
        ("DistanceTo(target)", "float", "Flat-plane distance"),
        ("HasLineOfSight(point)", "bool", "Clear NavMesh line"),
        ("IsAimedAt(point, deg)", "bool", "Aimed within tolerance"),
    ]
    add_panel(s, Inches(0.6), Inches(2.0), Inches(6.0), Inches(4.7))
    add_textbox(s, Inches(0.9), Inches(2.1), Inches(5.5), Inches(0.45),
                "SELF / SHOOTING", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    _draw_api_rows(s, Inches(0.9), Inches(2.6), Inches(5.5), sensors_left)

    add_panel(s, Inches(6.8), Inches(2.0), Inches(6.0), Inches(4.7))
    add_textbox(s, Inches(7.1), Inches(2.1), Inches(5.5), Inches(0.45),
                "ENEMIES / WORLD", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    _draw_api_rows(s, Inches(7.1), Inches(2.6), Inches(5.5), sensors_right)
    return s

def _draw_api_rows(slide, left, top, width, rows):
    row_h = Inches(0.62)
    for i, (name, typ, desc) in enumerate(rows):
        y = top + row_h * i
        # name
        add_textbox(slide, left, y, width * 0.55, Inches(0.3),
                    name, font=FONT_CODE, size=13, bold=True, color=TEXT)
        # type tag
        add_textbox(slide, left + Inches(3.3), y, Inches(2.0), Inches(0.3),
                    typ, font=FONT_CODE, size=11, color=ACCENT2)
        # description below
        add_textbox(slide, left, y + Inches(0.3), width, Inches(0.3),
                    desc, font=FONT_BODY, size=11, color=MUTED)

def slide_actuators(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Actuators  -  do things",
                     "Call these to drive the tank and fire")
    add_footer(s, page, total)

    move_rows = [
        ("MoveTowards(position)", "bool", "Path to a point. Throttled, safe each frame."),
        ("MoveTowards(pos, false)", "bool", "Force a fresh repath right now."),
        ("FleeFrom(danger, dist)", "bool", "Move opposite of a danger point."),
        ("Stop()", "void", "Stop following the current path."),
        ("AimTarget = point", "Vector3?", "Rotate to face a point while stopped."),
    ]
    shoot_rows = [
        ("StartCharging()", "void", "Begin a shot. No-op if on cooldown."),
        ("ReleaseShot()", "void", "Fire at current charge level."),
        ("EstimateShotLandingPosition(0..1)", "Vector3", "Where the shell will land."),
    ]
    add_panel(s, Inches(0.6), Inches(2.0), Inches(6.0), Inches(4.7))
    add_textbox(s, Inches(0.9), Inches(2.1), Inches(5.5), Inches(0.45),
                "MOVEMENT", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    _draw_api_rows(s, Inches(0.9), Inches(2.6), Inches(5.5), move_rows)

    add_panel(s, Inches(6.8), Inches(2.0), Inches(6.0), Inches(4.7))
    add_textbox(s, Inches(7.1), Inches(2.1), Inches(5.5), Inches(0.45),
                "SHOOTING", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    _draw_api_rows(s, Inches(7.1), Inches(2.6), Inches(5.5), shoot_rows)
    return s

def slide_shooting_loop(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "The shooting loop",
                     "Charging takes TIME. Hold until the shell will reach the target.")
    add_footer(s, page, total)

    steps = [
        ("1", "CanShoot?",          "Cooldown done & not already charging.", ACCENT),
        ("2", "StartCharging()",    "Power begins to build up.",             ACCENT2),
        ("3", "Check estimate",     "EstimateShotLandingPosition(charge).",  ACCENT),
        ("4", "Aimed + in range?",  "IsAimedAt() AND est. dist >= target.",  ACCENT2),
        ("5", "ReleaseShot()",      "Fires. Cooldown starts (m_TimeBetweenShots).", BAD),
    ]
    # flow arrows
    card_w = Inches(2.35); card_h = Inches(2.2)
    x0 = Inches(0.6); y = Inches(2.1); gx = Inches(0.1)
    for i, (n, title, body, col) in enumerate(steps):
        x = x0 + (card_w + gx) * i
        add_panel(s, x, y, card_w, card_h, color=PANEL, line_color=col)
        add_accent_bar(s, x, y, card_w, Inches(0.1), color=col)
        add_textbox(s, x + Inches(0.25), y + Inches(0.25),
                    card_w - Inches(0.5), Inches(0.4),
                    "STEP " + n, font=FONT_BODY, size=11, bold=True, color=col)
        add_textbox(s, x + Inches(0.25), y + Inches(0.65),
                    card_w - Inches(0.5), Inches(0.55),
                    title, font=FONT_TITLE, size=17, bold=True, color=TEXT)
        add_textbox(s, x + Inches(0.25), y + Inches(1.25),
                    card_w - Inches(0.5), Inches(0.9),
                    body, font=FONT_BODY, size=12, color=MUTED)
        # arrow between cards
        if i < len(steps) - 1:
            arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                     x + card_w - Inches(0.05),
                                     y + card_h/2 - Inches(0.12),
                                     Inches(0.18), Inches(0.24))
            arr.fill.solid(); arr.fill.fore_color.rgb = ACCENT
            arr.line.fill.background()

    add_panel(s, Inches(0.6), Inches(4.55), Inches(12.13), Inches(2.05),
              color=RGBColor(0x2A, 0x1F, 0x1F), line_color=BAD)
    add_textbox(s, Inches(0.9), Inches(4.7), Inches(11.5), Inches(0.5),
                "COMMON MISTAKE", font=FONT_TITLE, size=14, bold=True, color=BAD)
    add_textbox(s, Inches(0.9), Inches(5.1), Inches(11.5), Inches(1.5),
                "Calling StartCharging() and ReleaseShot() in the SAME frame fires a "
                "weak shot into the ground.\nRelease ONLY when CurrentChargeRatio is high enough "
                "that the estimated landing distance covers your target.",
                font=FONT_BODY, size=15, color=TEXT)
    return s

def slide_example_hunter(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Worked example  -  SimpleHunterAI",
                     "The full strategy in ~20 lines of code")
    add_footer(s, page, total)

    code = (
        "protected override void OnTankUpdate()\n"
        "{\n"
        "    TankAIBase target = GetNearestEnemy();\n"
        "    if (target == null) { Stop(); return; }\n"
        "\n"
        "    float distance = DistanceTo(target);\n"
        "    bool canSee   = HasLineOfSight(target.MyPosition);\n"
        "    bool inRange  = distance < MaxShotDistance;\n"
        "\n"
        "    if (canSee && inRange) {\n"
        "        Stop();\n"
        "        AimTarget = target.MyPosition;\n"
        "        if (IsCharging) {\n"
        "            var land = EstimateShotLandingPosition(CurrentChargeRatio);\n"
        "            if (Vector3.Distance(land, MyPosition) >= distance - 2f\n"
        "                && IsAimedAt(target.MyPosition, 1.5f))\n"
        "                ReleaseShot();\n"
        "        } else if (CanShoot) {\n"
        "            StartCharging();\n"
        "        }\n"
        "        return;\n"
        "    }\n"
        "    AimTarget = null;\n"
        "    MoveTowards(target.MyPosition);\n"
        "}\n"
    )
    add_code_block(s, Inches(0.6), Inches(2.0), Inches(8.0), Inches(4.7),
                   code, size=12, lang_label="C#")

    # right column - logic in words
    add_panel(s, Inches(8.8), Inches(2.0), Inches(3.95), Inches(4.7))
    add_textbox(s, Inches(9.0), Inches(2.15), Inches(3.7), Inches(0.5),
                "IN ENGLISH", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    add_bullets(s, Inches(9.0), Inches(2.6), Inches(3.7), Inches(4.0), [
        "Pick the closest enemy",
        "Can I see it and reach it?",
        "Yes -> stop, aim, charge",
        "Wait until the shot will reach",
        "Fire",
        "Otherwise -> drive closer",
    ], size=14, gap=10)
    return s

def slide_strategy_ideas(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Strategy ideas",
                     "Pick a personality for your tank")
    add_footer(s, page, total)

    cards = [
        ("Aggressive Hunter", "Chase nearest enemy. Fire constantly.",   ACCENT),
        ("Patient Sniper",    "Keep distance. Pick off weak enemies.",   ACCENT2),
        ("Coward Kiter",      "Stay alive, let others kill each other.", GOOD),
        ("Predictor",         "Lead the shot. Aim where they WILL be.",  BAD),
        ("Camper",            "Sit behind cover. Only fire on LOS.",     RGBColor(0xAB, 0x47, 0xBC)),
        ("Berserker",         "Charge HP < 50%. Suicide ramming.",       RGBColor(0xFF, 0x8A, 0x65)),
    ]
    cols = 3; card_w = Inches(3.95); card_h = Inches(2.05)
    x0 = Inches(0.6); y0 = Inches(2.0); gx = Inches(0.2); gy = Inches(0.2)
    for i, (title, body, col) in enumerate(cards):
        r = i // cols; c = i % cols
        x = x0 + (card_w + gx) * c
        y = y0 + (card_h + gy) * r
        add_panel(s, x, y, card_w, card_h, color=PANEL, line_color=col)
        add_accent_bar(s, x, y, Inches(0.12), card_h, color=col)
        add_textbox(s, x + Inches(0.3), y + Inches(0.25),
                    card_w - Inches(0.5), Inches(0.6),
                    title, font=FONT_TITLE, size=18, bold=True, color=TEXT)
        add_textbox(s, x + Inches(0.3), y + Inches(0.95),
                    card_w - Inches(0.5), Inches(1.0),
                    body, font=FONT_BODY, size=13, color=MUTED)
    return s

def slide_rules(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Rules of engagement",
                     "Keep the tournament fair - cheaters are disqualified")
    add_footer(s, page, total)

    add_panel(s, Inches(0.6), Inches(2.0), Inches(6.0), Inches(4.6),
              color=RGBColor(0x1F, 0x2B, 0x1F), line_color=GOOD)
    add_textbox(s, Inches(0.9), Inches(2.15), Inches(5.5), Inches(0.5),
                "ALLOWED", font=FONT_TITLE, size=16, bold=True, color=GOOD)
    rows = [
        "Edit YOUR AI script",
        "Edit YOUR prefab variant",
        "Tune m_TimeBetweenShots & m_RepathInterval",
        "Add private [SerializeField] tuning fields",
        "Add helper methods inside your class",
    ]
    for i, t in enumerate(rows):
        add_check_row(s, Inches(0.95), Inches(2.7) + Inches(0.55)*i, Inches(5.4), t, ok=True)

    add_panel(s, Inches(6.8), Inches(2.0), Inches(6.0), Inches(4.6),
              color=RGBColor(0x2B, 0x1F, 0x1F), line_color=BAD)
    add_textbox(s, Inches(7.1), Inches(2.15), Inches(5.5), Inches(0.5),
                "FORBIDDEN", font=FONT_TITLE, size=16, bold=True, color=BAD)
    rows = [
        "Modify TankAIBase / TankMovement / TankShooting / TankHealth",
        "Modify other students' tanks at runtime",
        "Spawn extra objects, projectiles, or components",
        "Change Rigidbody, colliders, mass on your prefab",
        "FindObjectsByType every frame (use GetEnemies())",
    ]
    for i, t in enumerate(rows):
        add_check_row(s, Inches(7.15), Inches(2.7) + Inches(0.55)*i, Inches(5.4), t, ok=False)
    return s

def slide_test(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Test your tank",
                     "Before you submit, prove it works")
    add_footer(s, page, total)

    steps = [
        ("Open Main scene",      "Assets/_Tanks/Scenes/Main.unity"),
        ("Drop your prefab in",  "Place next to an existing Tank"),
        ("Press Play",           "Watch it drive and shoot"),
        ("Check the Console",    "Zero red errors before submitting"),
    ]
    for i, (t, sub) in enumerate(steps):
        x = Inches(0.6) + Inches(3.05) * i
        add_panel(s, x, Inches(2.05), Inches(2.95), Inches(2.2))
        badge = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                   x + Inches(1.18), Inches(2.25),
                                   Inches(0.6), Inches(0.6))
        badge.fill.solid(); badge.fill.fore_color.rgb = ACCENT
        badge.line.fill.background()
        btf = badge.text_frame
        btf.margin_left = btf.margin_right = Emu(0)
        btf.margin_top = btf.margin_bottom = Emu(0)
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run(); br.text = str(i+1)
        br.font.name = FONT_TITLE; br.font.size = Pt(20); br.font.bold = True
        br.font.color.rgb = BG
        add_textbox(s, x + Inches(0.15), Inches(2.95),
                    Inches(2.65), Inches(0.55),
                    t, font=FONT_TITLE, size=16, bold=True, color=TEXT,
                    align=PP_ALIGN.CENTER)
        add_textbox(s, x + Inches(0.15), Inches(3.5),
                    Inches(2.65), Inches(0.7),
                    sub, font=FONT_BODY, size=12, color=MUTED,
                    align=PP_ALIGN.CENTER)

    # checklist
    add_panel(s, Inches(0.6), Inches(4.6), Inches(12.13), Inches(2.0))
    add_textbox(s, Inches(0.9), Inches(4.75), Inches(11.5), Inches(0.5),
                "SANITY CHECK", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    items = [
        "Class is in namespace Tanks.Complete and inherits from TankAIBase",
        "AI component is on the ROOT of the prefab",
        "m_TankName and m_AuthorName are filled in",
        "Tank moves AND fires in a sandbox scene",
    ]
    for i, t in enumerate(items):
        add_check_row(s, Inches(0.95), Inches(5.15) + Inches(0.35)*i, Inches(11.5), t, ok=True, size=13)
    return s

def slide_submission(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Submission",
                     "Two files. That's it.")
    add_footer(s, page, total)

    items = [
        ("1.  YourTankAI.cs",          "Your AI source file",                ACCENT),
        ("2.  Tank_YourName.prefab",   "Your prefab variant",                ACCENT2),
        ("    + Tank_YourName.prefab.meta", "Unity needs the .meta file too", MUTED),
    ]
    for i, (title, sub, col) in enumerate(items):
        y = Inches(2.1) + Inches(1.3) * i
        add_panel(s, Inches(0.6), y, Inches(8.0), Inches(1.1),
                  color=PANEL, line_color=col)
        add_accent_bar(s, Inches(0.6), y, Inches(0.18), Inches(1.1), color=col)
        add_textbox(s, Inches(0.95), y + Inches(0.15),
                    Inches(7.5), Inches(0.55),
                    title, font=FONT_CODE, size=20, bold=True, color=TEXT)
        add_textbox(s, Inches(0.95), y + Inches(0.65),
                    Inches(7.5), Inches(0.4),
                    sub, font=FONT_BODY, size=13, color=MUTED)

    add_panel(s, Inches(8.8), Inches(2.1), Inches(3.95), Inches(4.5),
              color=RGBColor(0x1C, 0x24, 0x16), line_color=ACCENT)
    add_textbox(s, Inches(9.0), Inches(2.25), Inches(3.7), Inches(0.5),
                "DEADLINE", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    add_textbox(s, Inches(9.0), Inches(2.75), Inches(3.7), Inches(0.8),
                "[Teacher: write the date]",
                font=FONT_TITLE, size=22, bold=True, color=TEXT)
    add_textbox(s, Inches(9.0), Inches(3.8), Inches(3.7), Inches(0.5),
                "DELIVERY METHOD", font=FONT_TITLE, size=14, bold=True, color=ACCENT)
    add_textbox(s, Inches(9.0), Inches(4.3), Inches(3.7), Inches(1.4),
                "[Teacher: Teams / GitHub / USB / etc.]",
                font=FONT_BODY, size=14, color=TEXT)
    return s

def slide_tournament(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Tournament day",
                     "How the matches will run")
    add_footer(s, page, total)

    facts = [
        ("Number of rounds",  "5 rounds (default - teacher can change)",        ACCENT),
        ("Spawn points",      "Shuffled every round - no positional advantage", ACCENT2),
        ("Tank colors",       "Auto-assigned from arena palette",               GOOD),
        ("Round time limit",  "90 s. If unresolved -> draw, no winner.",        BAD),
        ("Win condition",     "Last tank alive = 1 win",                        ACCENT),
        ("Champion",          "Most wins across all rounds. Ties allowed.",     ACCENT2),
    ]
    cols = 2; card_w = Inches(6.0); card_h = Inches(1.45)
    x0 = Inches(0.6); y0 = Inches(2.0); gx = Inches(0.13); gy = Inches(0.13)
    for i, (title, body, col) in enumerate(facts):
        r = i // cols; c = i % cols
        x = x0 + (card_w + gx) * c
        y = y0 + (card_h + gy) * r
        add_panel(s, x, y, card_w, card_h, color=PANEL, line_color=col)
        add_accent_bar(s, x, y, Inches(0.12), card_h, color=col)
        add_textbox(s, x + Inches(0.3), y + Inches(0.2),
                    card_w - Inches(0.5), Inches(0.45),
                    title, font=FONT_TITLE, size=14, bold=True, color=col)
        add_textbox(s, x + Inches(0.3), y + Inches(0.65),
                    card_w - Inches(0.5), Inches(0.75),
                    body, font=FONT_BODY, size=16, color=TEXT)
    return s

def slide_tips(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    add_slide_header(s, "Tips & pitfalls",
                     "Read this before you start coding")
    add_footer(s, page, total)

    tips = [
        ("DO  -  start simple", "Get something that moves & shoots, THEN add cleverness."),
        ("DO  -  test often",   "After every change, press Play and see what happens."),
        ("DO  -  watch the example AIs", "Copy SimpleHunterAI and modify rules one at a time."),
        ("DON'T  -  spam StartCharging", "It does nothing while you're already charging."),
        ("DON'T  -  ignore LOS", "Shooting through walls just wastes your cooldown."),
        ("DON'T  -  call MoveTowards every frame with NEW positions",
         "It thrashes the pathfinder. Use AimTarget instead, or throttle."),
    ]
    add_panel(s, Inches(0.6), Inches(2.0), Inches(12.13), Inches(4.7))
    y = Inches(2.2)
    for title, body in tips:
        is_do = title.startswith("DO")
        color = GOOD if is_do else BAD
        add_textbox(s, Inches(0.9), y, Inches(4.0), Inches(0.4),
                    title, font=FONT_TITLE, size=14, bold=True, color=color)
        add_textbox(s, Inches(4.9), y, Inches(7.7), Inches(0.6),
                    body, font=FONT_BODY, size=14, color=TEXT)
        y += Inches(0.7)
    return s

def slide_closing(prs, page, total):
    s = add_blank(prs); paint_bg(s)
    # left accent block
    block = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                               0, 0, SLIDE_W, Inches(2.4))
    block.line.fill.background()
    block.fill.solid()
    block.fill.fore_color.rgb = ACCENT
    add_textbox(s, Inches(0.6), Inches(0.5), Inches(12.0), Inches(0.6),
                "READY?",
                font=FONT_TITLE, size=22, bold=True, color=BG)
    add_textbox(s, Inches(0.6), Inches(1.0), Inches(12.0), Inches(1.4),
                "Now go build the smartest tank in the class.",
                font=FONT_TITLE, size=44, bold=True, color=BG)

    # bottom: references
    add_textbox(s, Inches(0.6), Inches(3.0), Inches(12.0), Inches(0.5),
                "WHERE TO LOOK", font=FONT_TITLE, size=16, bold=True, color=ACCENT)
    refs = [
        ("Full guide",  "Assets/_Tanks/StudentActivity_README.md"),
        ("Base class",  "Assets/_Tanks/Scripts/Tank/TankAIBase.cs"),
        ("Example 1",   "Assets/_Tanks/Scripts/Tank/TankAIExamples/SimpleHunterAI.cs"),
        ("Example 2",   "Assets/_Tanks/Scripts/Tank/TankAIExamples/SniperAI.cs"),
        ("Tournament runner", "Assets/_Tanks/Scripts/Tournament/ArenaManager.cs"),
    ]
    y = Inches(3.5)
    for label, path in refs:
        add_textbox(s, Inches(0.6), y, Inches(3.0), Inches(0.4),
                    label, font=FONT_TITLE, size=14, bold=True, color=ACCENT2)
        add_textbox(s, Inches(3.6), y, Inches(9.0), Inches(0.4),
                    path, font=FONT_CODE, size=14, color=TEXT)
        y += Inches(0.45)

    add_textbox(s, Inches(0.6), Inches(6.5), Inches(12.0), Inches(0.6),
                "Good luck.  May the smartest tank win.",
                font=FONT_TITLE, size=22, bold=True, color=ACCENT,
                align=PP_ALIGN.CENTER)
    return s

# -----------------------------------------------------------------------------
# Build
# -----------------------------------------------------------------------------

def main():
    prs = new_pres()

    builders = [
        slide_title,
        slide_agenda,
        slide_challenge,
        slide_tank_anatomy,
        slide_architecture,
        slide_step1_script,
        slide_step2_prefab,
        slide_lifecycle,
        slide_sensors,
        slide_actuators,
        slide_shooting_loop,
        slide_example_hunter,
        slide_strategy_ideas,
        slide_rules,
        slide_test,
        slide_submission,
        slide_tournament,
        slide_tips,
        slide_closing,
    ]
    total = len(builders)
    # first slide has no footer
    builders[0](prs, total)
    for i, fn in enumerate(builders[1:], start=2):
        fn(prs, i, total)

    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(out_dir, "TankBattle2026_StudentDeck.pptx")
    prs.save(out_path)
    print(f"Wrote {out_path}  ({total} slides)")

if __name__ == "__main__":
    main()
