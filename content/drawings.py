"""The drawings of General Surgery, as SVG: sharp at any zoom, and the page can hide their labels.

Add one: write a function that returns Draw(title)....svg(), and name it in the topic's "diagrams" list with "drawing": "<its name>".
A drawing is 640 wide. Colours carry meaning: red = danger, bleeding or infection, blue = structure, green = safe or normal, amber = caution.
"""
from html import escape

BLUE, GREEN, RED, AMBER, VIOLET, TEAL = "#60a5fa", "#4ade80", "#f87171", "#fbbf24", "#a78bfa", "#2dd4bf"
WORDS, SOFT, PANEL, PAPER = "#e2e8f0", "#a8b5c8", "#14213d", "#0b1226"
W = 640


def wide(text, size):
    """About how wide a text is."""
    return size * sum(0.3 if c in " ilj.,'|:;()!" else 0.9 if c in "mwMW%" else 0.7 if c.isupper() else 0.57 for c in text)


def wrap(text, size, room):
    lines, now = [], ""
    for word in text.split():
        if now and wide(now + " " + word, size) > room:
            lines.append(now)
            now = word
        else:
            now = (now + " " + word).strip()
    return lines + [now]


def T(x, y, text, size=14, fill=WORDS, at="middle", bold=False):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}"' + (f' text-anchor="{at}"' if at != "start" else "") + (' font-weight="700"' if bold else "") + f">{escape(text)}</text>"


def lines(x, y, text, size=14, fill=WORDS, at="middle", bold=False):
    """Several lines, written with | between them."""
    return "".join(T(x, y + i * size * 1.3, t, size, fill, at, bold) for i, t in enumerate(text.split("|")))


def box(x, y, w, h, stroke=BLUE, fill=PANEL, rx=10, dash=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"


def path(d, stroke=SOFT, width=2, fill="none", dash=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"


def oval(x, y, rx, ry, fill, stroke="none", width=1.5):
    return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def arrow(x1, y1, x2, y2, colour=SOFT, width=2):
    n = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 or 1
    ux, uy = (x2 - x1) / n, (y2 - y1) / n
    bx, by = x2 - ux * 9, y2 - uy * 9
    return path(f"M{x1:g} {y1:g}L{bx:.1f} {by:.1f}", colour, width) + f'<polygon points="{x2:g},{y2:g} {bx - uy * 5:.1f},{by + ux * 5:.1f} {bx + uy * 5:.1f},{by - ux * 5:.1f}" fill="{colour}"/>'


class Draw:
    def __init__(self, title):
        self.y, self.out, self.title = 30, [], title
        for t in wrap(title, 18, 600):
            self.out.append(T(W / 2, self.y, t, 18, "#f8fafc", bold=True))
            self.y += 24
        self.y -= 4

    def scene(self, height, *parts):
        self.out.append(f'<g transform="translate(0 {self.y:g})">{"".join(parts)}</g>')
        self.y += height
        return self

    def cards(self, items, cols=2):
        """items: (heading, colour, [points]). The cards of a row are equally high."""
        w = (W - 32 - 12 * (cols - 1)) / cols
        for r in range(0, len(items), cols):
            row = [(wrap(h, 15, w - 24), c, [wrap(p, 13.5, w - 38) for p in points]) for h, c, points in items[r:r + cols]]
            high = max(len(h) * 20 + sum(len(p) * 18 + 5 for p in pts) for h, c, pts in row) + 20
            for k, (h, c, pts) in enumerate(row):
                x, y = 16 + k * (w + 12), self.y + 24
                self.out.append(box(x, self.y, w, high, c))
                for t in h:
                    self.out.append(T(x + 12, y, t, 15, c, "start", True))
                    y += 20
                for p in pts:
                    y += 2
                    self.out.append(f'<circle cx="{x + 15:g}" cy="{y - 5:g}" r="2" fill="{c}"/>')
                    for t in p:
                        self.out.append(T(x + 24, y, t, 13.5, WORDS, "start"))
                        y += 18
                    y += 3
            self.y += high + 12
        return self

    def table(self, head, rows, widths, colour=BLUE):
        x0, scale = 16, (W - 32) / sum(widths)
        for n, row in enumerate([head] + rows):
            cells = [wrap(c, 13, w * scale - 14) for c, w in zip(row, widths)]
            high, x = max(map(len, cells)) * 17 + 13, x0
            self.out.append(box(x0, self.y, W - 32, high, "#4a6396", "#1c2d52" if not n else PANEL, 0))
            for k, (cell, w) in enumerate(zip(cells, widths)):
                for i, t in enumerate(cell):
                    self.out.append(T(x + 8, self.y + 19 + i * 17, t, 13, colour if not n else WORDS, "start", not n or not k))
                x += w * scale
            self.y += high
        self.y += 12
        return self

    def svg(self):
        h = self.y + 4
        return f'<svg viewBox="0 0 {W} {h:g}" xmlns="http://www.w3.org/2000/svg" font-family="inherit" role="img"><title>{escape(self.title)}</title><rect width="{W}" height="{h:g}" fill="{PAPER}"/>{"".join(self.out)}</svg>'


# ------------------------------ General surgery and critical care ------------------------------

def shock_circuit():
    d = Draw("Cardiac circuit in shock: preload, contractility and afterload")
    stations = [("Veins", BLUE), ("Right heart", BLUE), ("Lungs", TEAL), ("Left heart", RED), ("Arteries", RED)]
    d.scene(82, *[box(16 + i * 126, 4, 104, 36, c) + T(68 + i * 126, 27, name, 14) for i, (name, c) in enumerate(stations)],
            *[arrow(121 + i * 126, 22, 141 + i * 126, 22) for i in range(4)],
            T(131, 62, "Preload", 14, BLUE, bold=True), T(509, 62, "Afterload", 14, VIOLET, bold=True))
    d.cards([("Preload (venous return)", BLUE, ["End-diastolic volume", "CVP, normal 5-10 cmH2O", "Hypovolemic: CVP falls", "Cardiogenic: CVP rises"]),
             ("Pump (contractility, rate)", RED, ["CO = SV x HR", "Stroke volume depends on inotropy", "Myocardial infarction: CO falls", "Hyperdynamic septic: CO rises"]),
             ("Afterload (SVR)", VIOLET, ["BP = CO x SVR", "SVR rises: hypovolemic, cardiogenic", "SVR falls: septic, neurogenic, anaphylactic"])], 3)
    return d.scene(236, T(320, 18, "Frank-Starling curve", 15, SOFT, bold=True), path("M90 34V196H560", SOFT, 2),
                   path("M90 196C150 100 220 62 330 54S470 56 500 60", BLUE, 2.5, dash="7 5"), path("M90 196C160 122 230 88 330 80S470 82 500 86", GREEN, 2.5),
                   path("M90 196C180 164 250 150 330 148S460 154 500 162", RED, 2.5), T(508, 62, "With inotropes", 13.5, BLUE, "start"),
                   T(508, 90, "Normal", 13.5, GREEN, "start"), T(508, 167, "Failing heart", 13.5, RED, "start"), T(325, 220, "End-diastolic volume (preload, CVP)", 13.5, SOFT),
                   '<g transform="translate(74 116) rotate(-90)">' + T(0, 0, "Stroke volume", 13.5, SOFT) + "</g>").svg()


def shock_cells():
    def chain(x, colour, steps):
        out = ""
        for n, s in enumerate(steps):
            out += box(x, n * 58, 298, 38, colour) + T(x + 149, n * 58 + 24, s, 13.5)
            if n:
                out += arrow(x + 149, n * 58 - 19, x + 149, n * 58 - 1, colour)
        return out
    d = Draw("Cell metabolism in shock: with and without oxygen")
    d.scene(26, T(165, 14, "Normal, enough oxygen", 15, GREEN, bold=True), T(475, 14, "Shock, little or no oxygen", 15, RED, bold=True))
    d.scene(226, chain(16, GREEN, ["1 glucose, by glycolysis", "2 pyruvate + 2 ATP", "Citric acid cycle in the mitochondria", "36 to 38 ATP + CO2 + H2O"]),
            chain(326, RED, ["1 glucose, by glycolysis", "2 pyruvate, lactic dehydrogenase", "2 lactic acid + only 2 ATP (95% less)", "Lactic acidosis, arterial pH below 7.30"]))
    return d.cards([("Cell membrane", GREEN, ["Na+/K+ ATPase works", "K+ kept in, Na+ pumped out", "Normal cell volume and organelles"]),
                    ("Without ATP the pump stops", RED, ["Na+ and water rush in: cell edema", "Ca2+ overload and acidosis in the cell", "Lysosomes rupture: irreversible cell lysis"])]).cards([
                    ("Lactate", AMBER, ["Serum lactate above 2 mmol/L", "Severe: above 4 mmol/L", "Base deficit beyond -6 mEq/L", "Direct measure of the oxygen debt"]),
                    ("Heart stunned", AMBER, ["Acidosis blunts inotropes", "Beta receptors down-regulated", "Refractory hypotension"]),
                    ("Lethal triad, MODS", AMBER, ["Acidosis, hypothermia, coagulopathy", "Leaking endothelium (ARDS)", "Acute tubular necrosis"])], 3).svg()


def hemorrhage_classes():
    return Draw("ATLS classes of hemorrhagic shock and massive transfusion").table(
        ["", "Class I", "Class II", "Class III", "Class IV"],
        [["Blood lost", "Below 15%", "15-30%", "30-40%", "Above 40%"], ["In a 70 kg adult", "Below 750 mL", "750-1500 mL", "1500-2000 mL", "Above 2000 mL"],
         ["Heart rate", "Below 100", "100-120", "120-140", "Above 140"], ["Blood pressure", "Normal", "Normal, narrow pulse pressure", "Decreased", "Severe drop"],
         ["Breaths per minute", "14-20", "20-30", "30-40", "Above 35, air hunger"], ["Urine per hour", "Above 30 mL", "20-30 mL", "5-15 mL", "0-5 mL, anuric"],
         ["Mental state", "Slightly anxious", "Mildly anxious", "Confused, agitated", "Lethargic, comatose"], ["Replace with", "Crystalloid (RL)", "Crystalloid (RL)", "Crystalloid + blood", "Massive transfusion 1:1:1"]],
        [1.15, 1, 1.05, 1.1, 1.2]).cards([("Massive transfusion protocol", RED, [
            "More than one blood volume (over 10 units of PRBC) in 24 hours, or over 4 units in 1 hour with bleeding that goes on",
            "Ratio 1:1:1 = 1 unit PRBC : 1 unit fresh frozen plasma : 1 unit platelets", "Tranexamic acid 1 g IV within 3 hours, then 1 g over 8 hours (CRASH-2)",
            "Prevent the lethal triad: core temperature above 36°C with warmers, ionized Ca2+ above 1.1 mmol/L with calcium gluconate"])], 1).svg()


def layers(rows, x=16, w=608):
    """Bands of tissue, from the surface down: (height, colour, name)."""
    out, y = "", 0
    for h, colour, name in rows:
        out += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>'
        y += h
    return out


def infection_depth():
    fat = "".join(oval(122 + (i % 17) * 30 + (i // 17 % 2) * 12, 140 + (i // 17) * 22, 13, 10, "#e9c46a", "#b98a2f", 1) for i in range(51))
    return Draw("Depth of skin infection: erysipelas and cellulitis").scene(
        262, layers([(18, "#d9a07c", ""), (110, "#e7b9a0", ""), (68, "#f0d58c", ""), (10, "#8fa3bf", ""), (36, "#b4534f", "")], 104, 520), fat,
        path("M136 6C180 -14 284 -14 328 6C332 40 318 62 296 66H168C146 62 134 36 136 6Z", "#b91c1c", 2, "#ef4444"), oval(496, 130, 118, 62, "#ef4444"), oval(496, 130, 88, 42, "#dc2626"),
        path("M364 0V242", "#0b1226", 6), T(232, 36, "Sharp, raised edge", 14, "#ffffff", bold=True), T(496, 134, "Diffuse, no clear edge", 14, "#ffffff", bold=True),
        *[T(96, y, n, 13, WORDS, "end") for y, n in ((14, "Epidermis"), (78, "Dermis"), (167, "Fat"), (206, "Deep fascia"), (230, "Muscle"))]
    ).cards([("Erysipelas", RED, ["Superficial dermis and its lymphatic vessels", "Raised, well-demarcated margin"]),
             ("Cellulitis", AMBER, ["Subcutaneous fat, down to the deep fascia", "Diffuse, ill-defined margin"])]).svg()


def hilton():
    def scene(n, x, tool, pus="#eab308"):
        return (box(x, 0, 145, 150, "#2b3a5c") + path(f"M{x + 6} 42H{x + 139}", "#e7b9a0", 5) + path(f"M{x + 6} 70H{x + 139}", "#8fa3bf", 3, dash="9 5") +
                oval(x + 72, 112, 44, 24, pus, "#a16207") + tool + T(x + 12, 20, str(n), 14, SOFT, "start", True))
    steel = "#cbd5e1"
    return Draw("Hilton's method of incision and drainage").scene(
        184, scene(1, 16, path("M88 46L108 10", steel, 5) + path("M76 42H100", RED, 4)), scene(2, 170, path("M242 104L240 12M242 104L246 12", steel, 3)),
        scene(3, 324, path("M396 60L372 112M396 60L420 112M396 60L388 12M396 60L404 12", steel, 3)), scene(4, 478, path("M550 112V16", "#fca5a5", 9) + path("M550 112V16", "#7f1d1d", 1.5, dash="3 4"), "#3b2a12"),
        T(88, 170, "Skin incision", 13.5, BLUE), T(242, 170, "Closed forceps in", 13.5, AMBER), T(396, 170, "Open, withdraw", 13.5, RED), T(550, 170, "Drain", 13.5, GREEN)
    ).cards([("1. Skin incision", BLUE, ["Through skin and subcutaneous fat only", "Along Langer's cleavage lines, for a small scar", "Over the most prominent, dependent, fluctuant point", "The scalpel is never plunged into deep structures"]),
             ("2. Sinus forceps go in closed", AMBER, ["Blunt sinus forceps (or hemostat) in the cut", "Pushed gently through the deep fascia into the cavity", "Protects vessels and nerves from a sharp cut", "A sudden 'give' is felt on entry"]),
             ("3. Blades opened inside", RED, ["Opened in the cavity and withdrawn open", "Breaks loculi and fibrous septa", "Trapped pus comes out under pressure", "Pus goes for Gram stain, culture and sensitivity"]),
             ("4. Drainage and packing", GREEN, ["Gloved finger explores: no loculus left", "Copious normal saline irrigation", "Corrugated rubber drain keeps it open", "Heals by secondary intention from the base up"])]).cards([
             ("When", VIOLET, ["Deep abscess near vital vessels and nerves: neck, axilla, groin"])], 1).svg()


def ssi_depth():
    tone = [(20, "#d9a07c", ""), (62, "#f0d58c", ""), (14, "#8fa3bf", ""), (50, "#b4534f", ""), (74, "#6d4a7c", "")]
    names = [(14, "Skin", "#1e293b"), (54, "Subcutaneous tissue", "#1e293b"), (93, "Deep fascia", "#1e293b"), (126, "Muscle", "#ffffff"), (186, "Organ or space opened at operation", "#ffffff")]
    return Draw("CDC classes of surgical site infection").scene(
        236, layers(tone, 16, 400), path("M330 0V146", "#7f1d1d", 5), *[T(28, y, n, 13, c, "start", True) for y, n, c in names],
        path("M428 2H438V80H428", BLUE, 2.5), path("M428 86H438V144H428", AMBER, 2.5), path("M428 150H438V218H428", RED, 2.5), T(448, 46, "1. Superficial incisional", 14, BLUE, "start", True),
        T(448, 119, "2. Deep incisional", 14, AMBER, "start", True), T(448, 189, "3. Organ / space", 14, RED, "start", True)
    ).cards([("1. Superficial incisional SSI", BLUE, ["Only skin and subcutaneous tissue of the incision", "Within 30 days of the operation", "Pus from the superficial incision, or an organism from its culture, or local pain, redness and heat with the wound opened by the surgeon"]),
             ("2. Deep incisional SSI", AMBER, ["Deep soft tissue (fascia and muscle) of the incision", "Within 30 days, or 90 days if an implant is present", "Pus from the deep incision, or it gapes by itself or is opened when the patient has fever above 38°C or local pain, or an abscess found on histopathology, imaging or re-operation"]),
             ("3. Organ / space SSI", RED, ["Any part of the anatomy other than the incision that was opened or handled", "Within 30 days, or 90 days if an implant is present", "Examples: subphrenic abscess, pelvic abscess after appendectomy, joint sepsis after arthroplasty",
                                             "Pus from a drain in the space, or an organism from its fluid or tissue, or an abscess on histopathology, CT, ultrasound or re-operation"])], 1).svg()


def clostridia():
    rod = lambda x, y, tip: "".join(f'<rect x="{x + i * 46}" y="{y + (i % 2) * 18}" width="34" height="11" rx="5.5" fill="#a78bfa"/>' + (oval(x + i * 46 + 34, y + 5.5 + (i % 2) * 18, 8, 8, "#fbbf24") if tip else oval(x + i * 46 + 22, y + 5.5 + (i % 2) * 18, 6, 4, "#fbbf24")) for i in range(4))
    return Draw("Clostridial infections: gas gangrene and tetanus").scene(
        66, rod(70, 8, False), rod(386, 8, True), T(165, 56, "Spore inside the rod", 13, SOFT), T(480, 56, "Terminal spore: drumstick", 13, SOFT)
    ).cards([("Gas gangrene (clostridial myonecrosis)", RED, ["Clostridium perfringens type A: anaerobic, Gram-positive, spore-forming rod"]), ("Tetanus (lockjaw)", VIOLET, ["Clostridium tetani: Gram-positive rod with drumstick terminal spores"]),
             ("Toxins", RED, ["Alpha toxin (lecithinase C, phospholipase C) lyses cell membranes and destroys red cells, platelets and capillary endothelium", "Theta toxin depresses the myocardium", "Glycogen fermentation gives H2 and CO2 in the tissue: crepitus"]),
             ("Toxin", VIOLET, ["Tetanospasmin, a metalloproteinase neurotoxin, taken up at the motor endplate, goes up the axon (250 mm/day) to the spinal cord", "Cleaves synaptobrevin (VAMP)", "Blocks release of GABA and glycine from Renshaw cells: motor neurons fire without a brake"]),
             ("What you see", RED, ["Sudden, excruciating pain out of proportion", "Tachycardia out of proportion to a mild fever", "Bronzed, dusky skin with hemorrhagic bullae", "Dishwater discharge, sickly sweet smell", "Palpable subcutaneous and subfascial crepitus"]),
             ("What you see", VIOLET, ["Trismus (lockjaw) from masseter spasm", "Risus sardonicus from facial spasm", "Opisthotonos: the back arches", "Autonomic storm: labile BP, hyperpyrexia, sweating", "Sensorium intact: fully conscious"]),
             ("Emergency treatment", RED, ["Radical debridement at once: cut out muscle that does not bleed or contract", "IV penicillin G 24 MU a day + clindamycin", "Hyperbaric oxygen: 3 ATA, 100% O2"]),
             ("Treatment", VIOLET, ["Wound debridement removes the anaerobic focus", "Human tetanus immunoglobulin 3,000-6,000 IU", "Metronidazole 500 mg every 6 hours (penicillin is a GABA antagonist)", "Spasms: IV diazepam or midazolam, tracheostomy"])]).svg()


# ------------------------------ Neck and face ------------------------------

def neck_triangles():
    area = lambda points, colour: f'<polygon points="{points}" fill="{colour}"/>'
    name = lambda x, y, x2, y2, text, colour, at="start": arrow(x, y - 5, x2, y2, colour, 1.5) + T(x + (6 if at == "start" else -6), y, text, 14, colour, at, True)
    muscle = "#c0565b"
    return Draw("Triangles of the neck, seen from the left side").scene(
        346, '<g transform="translate(74 0)">', path("M40 6C60 30 70 52 84 66C96 74 110 70 128 66L292 72C322 66 344 44 352 8H40Z", "none", 0, "#e8dcc0"), area("92,74 126,68 190,142 160,152", "#fde047"), area("126,68 292,74 352,46 192,140", "#4ade80"),
        area("198,146 350,50 256,216", "#f87171"), area("162,154 194,150 254,218 212,298 198,298", "#60a5fa"), area("396,36 438,34 474,282 306,250", "#a78bfa"), area("302,260 474,292 480,300 286,300", "#fbbf24"),
        path("M350 30L394 28L286 304H210Z", "#7f2d31", 1.5, muscle), path("M440 26C470 90 486 200 482 304L540 304V26Z", "#7f2d31", 1.5, muscle), path("M126 68L192 143L356 44", muscle, 8), path("M194 148L258 220M300 256L478 288", muscle, 8),
        path("M198 306C290 296 380 318 520 300", "#e8dcc0", 13), oval(188, 146, 20, 7, "#e8dcc0", "#b8a77c"), T(222, 46, "Mandible", 14, "#1e293b", bold=True), T(298, 172, "SCM", 14, "#ffffff", bold=True), T(511, 160, "Trapezius", 12.5, "#ffffff", bold=True), T(390, 331, "Clavicle", 13, "#e8dcc0", bold=True), T(212, 94, "Submandibular", 11.5, "#1e293b", bold=True), T(252, 138, "Carotid", 13.5, "#1e293b", bold=True), T(396, 150, "Occipital", 14, "#1e293b", bold=True), T(388, 293, "Supraclavicular", 12.5, "#1e293b", bold=True), "</g>",
        name(112, 112, 222, 108, "Submental", "#fde047", "end"), name(112, 170, 262, 146, "Hyoid bone", "#e8dcc0", "end"), name(112, 238, 276, 232, "Muscular", BLUE, "end")
    ).cards([("Submental", "#fde047", ["Anterior belly of digastric, hyoid, midline"]), ("Submandibular (digastric)", GREEN, ["Lower border of the mandible, both bellies of digastric"]), ("Carotid", RED, ["Posterior belly of digastric, superior belly of omohyoid, front edge of SCM"]), ("Muscular", BLUE, ["Superior belly of omohyoid, front edge of SCM, midline"]),
             ("Occipital", VIOLET, ["SCM, trapezius, inferior belly of omohyoid"]), ("Supraclavicular (omoclavicular)", AMBER, ["Inferior belly of omohyoid, SCM, clavicle"])]).cards([
             ("The two big triangles", TEAL, ["Anterior: midline, mandible, front edge of SCM. It holds the first four", "Posterior: back edge of SCM, front edge of trapezius, middle third of the clavicle. It holds the last two"])], 1).svg()


def thyroglossal():
    return Draw("Thyroglossal cyst: its tract and the Sistrunk operation").scene(
        356, path("M96 58C120 16 230 0 296 26C330 42 322 88 286 96C230 108 130 128 104 104C84 88 84 76 96 58Z", "#e88b9c", 2, "#a8475a"), T(190, 66, "Tongue", 15, "#ffffff", bold=True),
        oval(296, 50, 6, 6, "#fde68a"), path("M296 50C286 110 292 130 292 150C280 172 296 190 296 206V232", "#fde68a", 3, dash="3 6"), box(232, 112, 120, 74, RED, "none", 8, "6 5"), oval(292, 150, 50, 15, "#e8dcc0", "#b8a77c"),
        T(292, 155, "Hyoid", 13, "#1e293b", bold=True), oval(296, 226, 36, 20, "#2dd4bf", "#0f766e"), T(296, 231, "Cyst", 13.5, "#0b1226", bold=True),
        path("M250 290C226 280 214 318 236 340C258 350 276 330 278 316H314C316 330 334 350 356 340C378 318 366 280 342 290C326 298 322 306 314 306H278C270 306 266 298 250 290Z", "#e88b9c", 2, "#a8475a"), T(296, 317, "Thyroid", 12.5, "#ffffff", bold=True),
        path("M296 246V304", "#fde68a", 3, dash="3 6"), arrow(392, 34, 308, 49), T(400, 30, "Foramen cecum", 14, AMBER, "start", True), T(400, 48, "Its origin, at the V-shaped sulcus", 12.5, SOFT, "start"),
        arrow(392, 148, 356, 148), T(400, 128, "Removed in Sistrunk's operation", 14, RED, "start", True), lines(400, 146, "Cyst, central 1-2 cm of the hyoid|body, core of the tongue base", 12.5, SOFT, "start"),
        arrow(392, 226, 336, 226), T(400, 222, "Subhyoid cyst (65%)", 14, TEAL, "start", True), lines(400, 240, "Moves up on swallowing and on|putting the tongue out", 12.5, SOFT, "start")
    ).cards([("Remember", TEAL, ["Moves with both swallowing and tongue protrusion: it is tied to the foramen cecum through the genioglossus",
                                 "Cyst, the central 1-2 cm of the hyoid body and a core of genioglossus up to the tongue base come out together",
                                 "Simple enucleation: over 50% come back. Sistrunk's operation: below 3%"])], 1).svg()


def lipoma():
    cells = lambda pts: "".join(oval(x, y, 11, 10, "#fde68a", "#b98a2f", 1) for x, y in pts)
    inside = [(100 + (i % 6) * 24 + (i // 6 % 2) * 12, 86 + (i // 6) * 20) for i in range(24)]
    spread = [(344 + (i % 9) * 32 + (i * 7) % 11, 46 + (i // 9) * 29 + (i * 5) % 13) for i in range(45)]
    return Draw("Lipoma: encapsulated and diffuse").scene(
        262, *[f'<rect x="{x}" y="0" width="298" height="28" fill="#d9a07c"/><rect x="{x}" y="28" width="298" height="156" fill="#caa14a"/><rect x="{x}" y="184" width="298" height="32" fill="#b4534f"/>' + T(x + 149, 19, "Skin", 13, "#1e293b", bold=True) + T(x + 100, 205, "Muscle and deep fascia", 13, "#ffffff", bold=True) for x in (16, 326)],
        oval(165, 116, 96, 56, "#fef3c7", "#7c3aed", 3.5), cells(inside), cells(spread), arrow(236, 238, 236, 156, "#7c3aed", 2.5), T(165, 254, "Thin, true fibrous capsule", 13.5, VIOLET, bold=True), T(475, 254, "No capsule: merges with normal fat", 13.5, RED, bold=True)
    ).cards([("Encapsulated lipoma", VIOLET, ["Discrete, benign, subcutaneous tumor", "Slip sign: the edge slips from under the finger, because of the capsule", "Capsule allows easy, blunt enucleation"]),
             ("Diffuse lipomatosis", RED, ["Fat grows without a capsule", "Adipocytes run into the normal subcutaneous fat", "Poor cleavage plane: cannot be enucleated bluntly, high risk that some is left behind"])]).svg()


def collar_stud():
    def scene(n, x, parts, name):
        return box(x, 0, 116, 150, "#2b3a5c") + path(f"M{x + 4} 34H{x + 112}", "#e7b9a0", 5) + "".join(parts) + T(x + 12, 20, str(n), 14, SOFT, "start", True) + lines(x + 58, 170, name, 13, WORDS)
    fascia = lambda x: path(f"M{x + 4} 78H{x + 112}", "#8fa3bf", 3)
    open_fascia = lambda x: path(f"M{x + 4} 78H{x + 50}M{x + 66} 78H{x + 112}", "#8fa3bf", 3)
    node = lambda x, y, r=11: oval(x, y, r, r * 0.85, "#60a5fa", "#1d4ed8")
    pus = "#eab308"
    return Draw("Tuberculous lymph nodes: five stages to the collar-stud abscess").scene(
        204, scene(1, 16, [fascia(16), node(42, 102), node(78, 98), node(106, 122), node(60, 128)], "Separate|nodes"), scene(2, 139, [fascia(139), oval(197, 112, 42, 26, "#1e3a8a", "#60a5fa"), node(178, 106), node(200, 104), node(188, 122), node(212, 119)], "Matted|nodes"),
        scene(3, 262, [fascia(262), oval(320, 112, 40, 24, pus, "#a16207")], "Cold abscess,|deep"), scene(4, 385, [open_fascia(385), oval(443, 114, 38, 22, pus, "#a16207"), oval(443, 57, 30, 14, pus, "#a16207"), f'<rect x="436" y="66" width="14" height="32" fill="{pus}"/>'], "Collar-stud|abscess"),
        scene(5, 508, [open_fascia(508), oval(566, 116, 32, 16, "#a16207"), path("M566 110V30", "#7f1d1d", 7), path("M554 33H578", "#7c3aed", 5)], "Sinus")
    ).cards([("1. Lymphadenitis", BLUE, ["Discrete, firm, non-tender nodes, mobile and separate", "Caseating epithelioid granulomas with Langhans giant cells"]), ("2. Periadenitis", GREEN, ["Caseation breaks through the capsule", "Neighboring nodes stick together: matted, the classical sign"]),
             ("3. Cold abscess", AMBER, ["Caseous material liquefies, deep to the investing deep fascia", "'Cold': no heat, redness or tenderness", "Fluctuation felt deep"]), ("4. Collar-stud abscess", RED, ["Pus erodes a hole in the deep fascia", "A second collection forms under the skin", "Dumbbell shape: deep and superficial parts joined by a narrow neck"]),
             ]).cards([("5. Tuberculous sinus", VIOLET, ["The superficial abscess bursts through the skin: chronic discharging sinus", "Bluish, undermined edge, watery discharge, scrofuloderma around it"])], 1).svg()


def wound_healing():
    bar = lambda x, w, y, c, name, day: f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="6" fill="{c}"/>' + T(x + w + 8, y + 20, day, 13, SOFT, "start") + T(28, y + 20, name, 13.5, c, "start", True)
    return Draw("Wound healing: four phases that overlap, then the scar").scene(
        168, bar(146, 40, 0, BLUE, "Hemostasis", "Day 0-1"), bar(166, 96, 38, RED, "Inflammation", "Day 1-4"), bar(238, 190, 76, AMBER, "Proliferation", "Day 4-21"), bar(390, 130, 114, GREEN, "Remodeling", "Day 21-1 year"), path("M146 152H620", SOFT, 1.5)
    ).cards([("1. Hemostasis", BLUE, ["Vasoconstriction, platelet plug", "Fibrin clot matrix", "PDGF and TGF-beta released"]), ("2. Inflammation", RED, ["Neutrophils arrive, then macrophages dominate", "Phagocytosis of debris: the wound is cleaned"]),
             ("3. Proliferation", AMBER, ["Angiogenesis (VEGF), type III collagen", "Granulation tissue, myofibroblasts pull"]), ("4. Remodeling", GREEN, ["Type III collagen becomes type I", "Tensile strength reaches 80% at most", "Vessels regress, the scar matures"])]).table(
        ["", "Hypertrophic scar", "Keloid"], [["Edge", "Stays strictly inside the original wound", "Overgrows and invades normal skin, like claws"], ["Who", "Any race; lies along tension lines (flexor surfaces)", "African and Asian heritage (15 times), runs in families"],
                                                 ["Course", "Appears within 4 weeks, regresses by itself", "Appears months later, persists and keeps growing"], ["Histology", "Fine, parallel type III collagen bundles", "Thick, disorganized, glassy hyalinized collagen"],
                                                 ["Treatment", "Improves with pressure garments and silicone sheets", "Over 50% recur after excision alone; needs steroid into the lesion"]], [0.7, 1.4, 1.5]).svg()


def electrosurgery():
    body = lambda x, y, w: f'<rect x="{x}" y="{y}" width="{w}" height="46" rx="20" fill="#e7b9a0" stroke="#b7795c" stroke-width="1.5"/>'
    return Draw("Electrosurgery: monopolar and bipolar circuits").scene(
        222, box(30, 0, 110, 44, BLUE), T(85, 27, "Generator", 13.5, bold=True), body(40, 128, 250), T(110, 156, "Patient", 13.5, "#1e293b", bold=True), path("M140 14H214V86", BLUE, 2.5), path("M208 84L214 126L220 84Z", BLUE, 2, "#cbd5e1"),
        T(228, 98, "Active electrode", 13, BLUE, "start"), f'<rect x="60" y="176" width="130" height="10" rx="3" fill="{GREEN}"/>', path("M60 181H16V22H28", GREEN, 2.5), path("M214 132C200 160 170 170 140 174", RED, 2.5, dash="5 5"), T(125, 206, "Return plate (grounding pad)", 13, GREEN),
        box(350, 0, 110, 44, GREEN), T(405, 27, "Generator", 13.5, bold=True), body(360, 128, 250), T(420, 156, "Patient", 13.5, "#1e293b", bold=True), path("M460 14H512L500 128", GREEN, 3), path("M460 30H530L520 128", GREEN, 3), path("M501 134C505 142 515 142 519 134", RED, 2.5, dash="4 4"),
        lines(540, 66, "Forceps: one|tip active, one|tip return", 13, GREEN, "start"), T(485, 206, "Current only between the two tips", 13, RED)
    ).cards([("Monopolar", BLUE, ["Generator, high-frequency AC (300 kHz-3 MHz)", "Active electrode, a tiny tip: extreme current density, cuts and coagulates", "Current travels through the whole body", "Dispersive return plate: large surface, negligible density, no heat injury there"]),
             ("Bipolar", GREEN, ["Forceps with two tips: one active, one return", "Current passes only through the tissue held between the tips", "No grounding pad needed"]),
             ("Hazards", RED, ["Burns at another site (ECG leads, contact with a metal table)", "Direct coupling: the active electrode touches bowel", "Capacitive coupling: current induced across a cannula", "Interferes with pacemakers and ICDs"]),
             ("Why it is safer", GREEN, ["No current through the body", "Safe with a pacemaker or AICD", "Heat spreads 1-2 mm, against 5-6 mm", "Precise near critical nerves (facial nerve)"]),
             ("Use it for", BLUE, ["Broad dissection, laparotomy hemostasis, cutting"]), ("Use it for", GREEN, ["Neurosurgery, parotidectomy, microvascular surgery"])]).svg()


def mandible():
    bone = "#e8dcc0"
    return Draw("Fractures of the mandible: sites, and Champy's lines").scene(
        286, path("M150 24C166 8 192 14 190 36C188 58 182 70 186 84C200 74 206 48 226 36C240 30 250 44 250 62C252 100 268 124 300 128C380 134 460 132 520 122C540 122 550 140 546 168C542 200 520 216 480 220C390 228 290 230 226 218C186 208 168 180 162 130C158 96 140 50 150 24Z", "#b8a77c", 2, bone),
        *[f'<rect x="{298 + i * 24}" y="{112 + (i > 7) * -1}" width="19" height="22" rx="5" fill="#ffffff" stroke="#b8a77c"/>' for i in range(10)],
        path("M146 72L196 62", RED, 3.5, dash="7 5"), path("M190 214L262 122", RED, 3.5, dash="7 5"), path("M380 138L360 224", RED, 3.5, dash="7 5"), path("M476 138L470 218", RED, 3.5, dash="7 5"), path("M528 126L532 196", RED, 3.5, dash="7 5"), path("M222 40L256 56", RED, 3.5, dash="7 5"),
        path("M244 112C300 154 380 156 440 152", GREEN, 3.5), path("M446 152C480 150 510 148 540 142M446 196C480 196 510 192 540 184", GREEN, 3.5),
        T(100, 60, "Condyle 30%", 14.5, RED, bold=True), T(276, 28, "Coronoid, rare", 14.5, RED, "start", True), T(120, 240, "Angle 25%", 14.5, RED, bold=True), T(312, 248, "Body 20%", 14.5, RED, bold=True), T(470, 248, "Parasymphysis 15%", 14.5, RED, bold=True), T(584, 112, "Symphysis", 14.5, RED, bold=True), T(584, 130, "5-10%", 14.5, RED, bold=True),
        T(330, 176, "Champy's lines", 13.5, "#047857", bold=True), path("M60 274H84", RED, 3.5, dash="7 5"), T(94, 279, "Fracture site", 13, SOFT, "start"), path("M250 274H274", GREEN, 3.5), T(284, 279, "Where the miniplates go", 13, SOFT, "start")
    ).cards([("Condyle", RED, ["Most frequent site; intracapsular or extracapsular", "Jaw deviates to the affected side on opening"]), ("Angle", RED, ["At the ramus, often with an impacted third molar", "Masseter and medial pterygoid pull the fragment up"]),
             ("Body", RED, ["Between canine and angle", "Unfavorable if the line lets mylohyoid and digastric pull the front fragment down"]), ("Parasymphysis and symphysis", RED, ["Parasymphysis: tongue falls back if bilateral, an airway emergency", "Symphysis: midline, stable if single, unstable if comminuted"])]).cards([
             ("Champy's principle: lines of ideal fixation", GREEN, ["Tension band along the upper (alveolar) border with miniplates; compression band along the lower cortical border", "Coronoid fracture: from avulsion by the temporalis tendon", "Bilateral fractures: secure the airway at once"])], 1).svg()


def le_fort():
    def face(x, line, name, colour):
        return (path(f"M{x} 14C{x + 52} 10 {x + 72} 46 {x + 68} 88C{x + 66} 112 {x + 58} 122 {x + 48} 130C{x + 46} 160 {x + 28} 176 {x} 178C{x - 28} 176 {x - 46} 160 {x - 48} 130C{x - 58} 122 {x - 66} 112 {x - 68} 88C{x - 72} 46 {x - 52} 10 {x} 14Z", "#b8a77c", 2, "#e8dcc0") +
                oval(x - 28, 80, 18, 15, "#3b4a66") + oval(x + 28, 80, 18, 15, "#3b4a66") + path(f"M{x} 92L{x - 11} 118H{x + 11}Z", "none", 0, "#3b4a66") +
                f'<rect x="{x - 26}" y="138" width="52" height="11" rx="4" fill="#ffffff" stroke="#b8a77c"/>' + path(line, colour, 4) + T(x, 202, name, 15, colour, bold=True))
    return Draw("Le Fort fractures of the midface").scene(
        220, face(112, "M62 124C84 118 94 128 112 126S142 118 162 124", "I: floating palate", BLUE), face(320, "M272 130C284 116 290 104 296 96L310 68H330L344 96C350 104 356 116 368 130", "II: pyramidal", AMBER),
        face(528, "M460 84C476 88 484 70 500 70C512 70 516 66 528 66S544 70 556 70C572 70 580 88 596 84", "III: craniofacial", RED)
    ).cards([("Le Fort I (Guerin, floating palate)", BLUE, ["Transverse, through the maxilla above the tooth roots", "Crosses nasal septum, piriform aperture, lateral nasal wall, zygomaticomaxillary buttress and pterygoid plates", "Floating palate, open bite, epistaxis; the cranial base is not involved"]),
             ("Le Fort II (pyramidal)", AMBER, ["Pyramid through the central midface", "Nasal bones, frontal process of the maxilla, lacrimal bone, inferior orbital rim, pterygoid plates", "Raccoon eyes, subconjunctival hemorrhage, floating maxilla"]),
             ("Le Fort III (craniofacial dysjunction)", RED, ["The facial skeleton separates from the cranial base: dish face", "Frontonasal suture, cribriform plate of the ethmoid, lacrimal bone, superior orbital fissure, zygomatic arch", "CSF rhinorrhea (torn cribriform plate), massive edema, whole face mobile, airway at risk"])], 1).svg()


# ------------------------------ Infections, nerves, operation theater ------------------------------

def abdominal_tb():
    gut = lambda x: f'<rect x="{x}" y="0" width="178" height="80" rx="16" fill="#e7a08f" stroke="#b45b48" stroke-width="2"/>'
    return Draw("Abdominal tuberculosis: types and X-ray signs").scene(
        122, gut(16), path("M90 3C82 26 82 54 90 77M108 3C100 26 100 54 108 77", "#7f1d1d", 7), gut(231), f'<rect x="231" y="24" width="178" height="32" rx="8" fill="{PAPER}"/>', path("M233 24H407M233 56H407", "#7f1d1d", 3), gut(446), path("M470 40H600", "#7f1d1d", 9),
        T(105, 100, "Tuberculous ulcer: across", 13.5, RED, bold=True), T(320, 100, "Thick wall, narrow lumen", 13.5, BLUE, bold=True), T(535, 100, "Typhoid ulcer: along", 13.5, SOFT, bold=True)
    ).cards([("Ulcerative", RED, ["Multiple shallow transverse ulcers", "They follow the circular lymphatics", "Heal by fibrosis all round: strictures, subacute obstruction"]), ("Hyperplastic", BLUE, ["Exuberant chronic granulomatous mass", "Ileocecal region massively thickened", "Mimics carcinoma of the cecum and Crohn's disease", "Enlarged mesenteric nodes"]),
             ("Sclerotic, peritoneal", GREEN, ["Doughy abdomen", "Dense adhesions, matted loops", "Ascites with high protein and high ADA", "Many strictures: string of beads on CT"])], 3).cards([
             ("Signs of ileocecal tuberculosis on barium and CT", VIOLET, ["Pulled-up cecum: fibrosis draws the cecum up to below the liver", "Inverted umbrella (Fleischner's sign): wide, gaping ileocecal valve with thick lips",
                                                                          "Stierlin's sign: the inflamed, ulcerated cecum does not fill, ileum and colon beside it do", "Goose-neck deformity: narrow, elongated terminal ileum"])], 1).svg()


def actinomycosis():
    from math import cos, sin, pi
    clubs = "".join(path(f"M{150 + 48 * cos(a):.1f} {92 + 48 * sin(a):.1f}L{150 + 74 * cos(a):.1f} {92 + 74 * sin(a):.1f}", "#fb7185", 8) for a in (i * pi / 12 for i in range(24)))
    mesh = "".join(path(f"M{150 + 42 * cos(a):.1f} {92 + 42 * sin(a):.1f}Q{150 + 12 * cos(a + 1.6):.1f} {92 + 12 * sin(a + 1.6):.1f} {150 + 42 * cos(a + 2.4):.1f} {92 + 42 * sin(a + 2.4):.1f}", "#a78bfa", 2) for a in (i * pi / 9 for i in range(18)))
    return Draw("Actinomycosis: the sulfur granule").scene(
        190, oval(150, 92, 48, 48, "#312e81"), mesh, clubs, arrow(300, 60, 196, 84), T(308, 56, "Center: mesh of branching filaments", 13.5, VIOLET, "start", True), T(308, 74, "(Gram-positive)", 13, SOFT, "start"), arrow(300, 118, 228, 106),
        T(308, 114, "Edge: club-shaped eosinophilic rays", 13.5, "#fb7185", "start", True), T(308, 132, "(Splendore-Hoeppli phenomenon)", 13, SOFT, "start")
    ).cards([("Cervicofacial actinomycosis (lumpy jaw)", AMBER, ["Actinomyces israelii: a Gram-positive branching filamentous bacterium, not a fungus", "Normal in the mouth; enters after an extraction, trauma or a compound jaw fracture",
                                                                "Woody hard induration of the submandibular and cervical tissue", "Spreads straight through fascial planes; lymphatic spread is rare", "Many chronic sinuses discharge pus on the neck"]),
             ("Sulfur granules", RED, ["To the eye: yellow, pinhead-sized granules floating in the pus", "Treatment: IV penicillin G, 18-24 million units a day for 2-6 weeks", "Then oral penicillin V or amoxicillin for 6-12 months, because of the dense fibrosis"])]).svg()


def trigeminal():
    return Draw("Trigeminal neuralgia: divisions, compression and Jannetta's operation").scene(
        226, path("M70 96C70 30 120 0 172 6C222 12 240 56 234 92L250 124L232 132C234 170 220 190 186 188L176 216H104L100 176C78 156 70 130 70 96Z", "#b7795c", 2, "#e7b9a0"), path("M112 12C150 -2 220 10 233 70L196 84C170 66 130 60 92 40Z", "none", 0, "#60a5fa"),
        path("M100 66C130 64 170 68 196 88L248 124L200 128C160 126 120 106 100 66Z", "none", 0, "#fbbf24"), path("M94 72C108 116 150 134 200 134L231 136C232 168 218 186 186 186C140 180 104 130 94 72Z", "none", 0, "#4ade80"),
        T(162, 42, "V1", 15, "#0b1226", bold=True), T(170, 104, "V2", 15, "#0b1226", bold=True), T(178, 162, "V3", 15, "#0b1226", bold=True), box(300, 0, 324, 210, "#2b3a5c"), T(462, 22, "In the cerebellopontine angle", 13.5, SOFT),
        path("M316 60C330 40 350 50 352 100S330 170 316 164Z", "#b7795c", 2, "#e7b9a0"), T(330, 188, "Pons", 13, SOFT), path("M352 104H600", "#fde047", 16), T(560, 134, "Nerve V", 13.5, "#fde047", bold=True),
        path("M388 40C392 84 416 86 432 74C450 62 470 60 500 44", RED, 11), T(520, 48, "Artery", 13.5, RED, "start", True), f'<rect x="392" y="85" width="42" height="11" rx="5" fill="#ffffff"/>', arrow(420, 160, 414, 100), T(424, 178, "Teflon felt between them", 13.5, WORDS, bold=True)
    ).cards([("V1 ophthalmic, 5%", BLUE, ["Forehead, cornea, upper eyelid", "Least often involved"]), ("V2 maxillary, 40%", AMBER, ["Cheek, upper lip, palate, maxillary teeth"]), ("V3 mandibular, 55%", GREEN, ["Lower lip, chin, mandibular teeth, front two thirds of the tongue", "Most common"])], 3).cards([
             ("Attack", RED, ["Sudden, lancinating, electric-shock pain on one side, seconds to 2 minutes", "Triggers: light touch, washing the face, chewing, brushing the teeth, a cool breeze"]),
             ("Cause", VIOLET, ["Vessel presses on the root entry zone of nerve V in the cerebellopontine angle", "Superior cerebellar artery 85%, AICA 10%"]),
             ("First line", TEAL, ["Carbamazepine 200-1200 mg a day: the response also confirms the diagnosis"]), ("Surgery: Jannetta's decompression", GREEN, ["Retrosigmoid craniotomy under the microscope", "The artery is lifted off the nerve and Teflon felt is placed between them"])]).svg()


def head_injury():
    head = lambda x: oval(x, 112, 108, 108, "#e8edf5", "#94a3b8") + oval(x, 112, 96, 97, "#64748b") + path(f"M{x} 18V80M{x} 146V206", "#94a3b8", 2)
    vent = lambda x: path(f"M{x - 6} 92C{x - 22} 84 {x - 20} 122 {x - 6} 130M{x + 6} 92C{x + 22} 84 {x + 20} 122 {x + 6} 130", "#1e293b", 7)
    return Draw("Extradural and subdural hematoma").scene(
        262, head(164), path("M84 60C120 80 120 146 84 166C62 136 62 90 84 60Z", "none", 0, "#ffffff"), vent(188), head(476), path("M452 18C380 30 366 100 384 150C396 184 420 202 446 206C414 180 402 150 402 114C402 72 420 40 452 18Z", "none", 0, "#ffffff"), vent(500),
        T(164, 244, "Biconvex (lens): stops at sutures", 14, RED, bold=True), T(476, 244, "Crescent: crosses sutures", 14, BLUE, bold=True)
    ).cards([("Epidural / extradural (EDH)", RED, ["Between the inner table of the skull and the dura", "Middle meningeal artery, 85%", "With a fracture at the pterion or temporal bone"]), ("Subdural (SDH)", BLUE, ["Between dura and arachnoid", "Bridging cortical veins crossing the subdural space", "Torn by acceleration and deceleration"]),
             ("On CT", RED, ["Biconvex, lens-shaped, hyperdense clot", "Limited by the sutures, where the dura is attached", "Can cross the dural folds (falx, tentorium)"]), ("On CT", BLUE, ["Crescent, concave-convex, hyperdense", "Crosses the sutures freely", "Limited by the dural folds (falx cerebri)"]),
             ("Course", RED, ["Unconscious at first, from the concussion", "Lucid interval: hours of normal consciousness", "Then rapid worsening: fixed dilated pupil on the same side (CN III), weakness on the other side (uncal herniation)"]),
             ("Types", BLUE, ["Acute, below 3 days: mortality 50-80%, with contusion", "Subacute, 3-21 days: isodense on CT", "Chronic, above 21 days: hypodense; elderly and alcoholics with brain atrophy"]),
             ("Treatment", RED, ["Surgical emergency: craniotomy or burr hole, clot removed at once"]), ("Treatment", BLUE, ["Craniotomy for acute SDH, burr hole irrigation for chronic"])]).svg()


def spaulding():
    return Draw("Spaulding: how clean must an instrument be?").cards([
        ("Critical: enters sterile tissue or blood", RED, ["Sterile body tissue, the vascular system, sterile cavities", "Scalpels, forceps, implants, laparoscopes, cardiac catheters", "Needs sterilization: every microorganism killed, bacterial spores too", "Autoclave: steam, 121°C at 15 psi for 15 min, or 134°C at 30 psi for 3 min", "Ethylene oxide or plasma if heat would damage it"]),
        ("Semi-critical: touches mucosa or broken skin", AMBER, ["Does not enter sterile tissue", "Flexible GI endoscopes, endotracheal tubes, respiratory equipment, laryngoscope blades", "Needs high-level disinfection: vegetative bacteria, viruses and spores", "2% glutaraldehyde (Cidex), 20 min immersion, or ortho-phthalaldehyde (OPA) 0.55%"]),
        ("Non-critical: touches intact skin only", GREEN, ["Does not touch mucous membrane", "Stethoscopes, blood pressure cuffs, stretchers, bed rails", "Needs low-level disinfection: most vegetative bacteria and lipid viruses", "70% isopropyl alcohol, quaternary ammonium compounds, sodium hypochlorite"])], 1).svg()


def sutures():
    tip = lambda x, shape, name, colour: path(f"M{x - 52} 26C{x - 44} 84 {x + 44} 84 {x + 52} 26", "#cbd5e1", 5) + box(x - 27, 88, 54, 50, "#2b3a5c") + shape + T(x, 158, name, 13.5, colour, bold=True)
    return Draw("Suture needles and suture materials").scene(
        176, T(320, 10, "Cross-section at the tip, inner curve on top", 13, SOFT), tip(92, '<polygon points="92,96 77,128 107,128" fill="#f87171"/>', "Cutting", RED), tip(244, '<polygon points="244,130 229,98 259,98" fill="#4ade80"/>', "Reverse cutting", GREEN),
        tip(396, oval(396, 113, 15, 15, "#60a5fa"), "Round bodied", BLUE), tip(548, oval(548, 113, 18, 13, "#a78bfa"), "Blunt taperpoint", VIOLET)
    ).cards([("Cutting", RED, ["Apex on the inner, concave curve", "High risk of cutting out"]), ("Reverse cutting", GREEN, ["Apex on the outer, convex curve", "Ideal for skin closure"]), ("Round bodied, taper", BLUE, ["Pierces and spreads, does not cut", "Bowel, vessels, fat"]), ("Blunt taperpoint", VIOLET, ["Rounded blunt point protects gloves", "Liver, spleen (friable organs)"])]).table(
        ["", "Absorbable", "Non-absorbable"], [["Synthetic monofilament", "Polydioxanone (PDS II), 180-210 days: mass closure of the abdomen. Poliglecaprone 25 (Monocryl), 90-120 days: subcuticular skin", "Polypropylene (Prolene): vascular anastomosis, hernia mesh. Polyamide (Nylon, Ethilon): skin closure, cosmetic repair"],
                                              ["Synthetic braided", "Polyglactin 910 (Vicryl), 56-70 days: bowel anastomosis, fascia", "Polyester (Ethibond): valve replacement, tendon repair"],
                                              ["Natural", "Catgut, chromic 21 days, plain 10 days: broken down by enzymes", "Surgical silk: ties very well, high tissue drag"]], [0.8, 1.5, 1.5]).svg()


def drains():
    return Draw("Surgical drains: closed suction and open gravity").scene(
        182, path("M16 40H300M16 40", "#e7b9a0", 6), path("M60 96H150C190 96 190 20 230 18H246", "#cbd5e1", 6), *[f'<circle cx="{70 + i * 16}" cy="96" r="2.4" fill="#0b1226"/>' for i in range(5)], path("M250 4C292 4 296 60 270 62C244 60 238 22 250 4Z", BLUE, 2.5, "#1e3a8a"),
        T(104, 124, "Holes in the cavity", 13, SOFT), T(248, 92, "Squeezed bulb sucks", 13, BLUE), T(158, 166, "Active, closed", 15, BLUE, bold=True), path("M340 40H624", "#e7b9a0", 6), path("M470 108V8", "#fca5a5", 22), path("M464 108V8M470 108V8M476 108V8", "#b91c1c", 1.5),
        path("M458 16L486 24", "#cbd5e1", 3), T(496, 22, "Safety pin", 13, SOFT, "start"), arrow(440, 104, 440, 52, AMBER), T(470, 140, "Fluid climbs the grooves", 13, SOFT), T(470, 166, "Passive, open", 15, AMBER, bold=True)
    ).cards([("Active, closed suction", BLUE, ["Negative pressure from a squeezed silicone bulb or a spring-loaded vacuum bottle", "Pulls the tissues together and closes dead space", "Sealed: few bacteria can go back up the tube"]), ("Passive: gravity and capillary action", AMBER, ["Works by pressure gradient and gravity", "Fluid runs along the outside and the grooves of the rubber", "Open: high risk of infection climbing in after 48-72 hours, so the dressing is kept aseptic"]),
             ("Examples", BLUE, ["Jackson-Pratt: flexible silicone bulb; mastectomy, axillary dissection, thyroidectomy", "Redivac: high-vacuum rigid plastic bottle; joint replacement, major orthopedics"]),
             ("Examples", AMBER, ["Corrugated rubber: grooves add capillary flow; superficial abscess, neck hematoma", "Penrose: soft collapsible latex cylinder", "T-tube (Kehr's): common bile duct decompression and drainage after choledochotomy"]),
             ("Take it out", BLUE, ["When it drains less than 25-30 mL in 24 hours"]), ("Safety", AMBER, ["A safety pin through the drain, fixed to the skin, stops it slipping in"])]).svg()


# ------------------------------ Technology, anesthesia, thyroid ------------------------------

def laser():
    wave = "".join(path(f"M{150 + i * 60} {60 + (i % 2) * 22}q8 -10 16 0t16 0", "#f87171", 2) for i in range(5))
    return Draw("Laser: the optical cavity, and four surgical lasers").scene(
        160, box(120, 34, 350, 72, VIOLET, "#2a1f55", 8), wave, T(295, 26, "Laser medium: solid, gas, dye or semiconductor", 13.5, VIOLET), f'<rect x="78" y="28" width="12" height="84" fill="#e2e8f0"/>', f'<rect x="496" y="28" width="12" height="84" fill="#64748b" stroke="#e2e8f0"/>',
        path("M94 70H494", "#f87171", 2, dash="4 5"), arrow(508, 70, 620, 70, RED, 5), T(564, 58, "Beam", 14, RED, bold=True), *[arrow(x, 134, x, 109, AMBER) for x in (190, 295, 400)], T(295, 150, "Pumping energy: flashlamp or electric discharge", 13.5, AMBER),
        T(62, 132, "Mirror 100%", 13, SOFT), lines(536, 128, "Mirror 95%,|lets 5% out", 13, SOFT)
    ).cards([("How it works", VIOLET, ["Light Amplification by Stimulated Emission of Radiation", "Pumping excites the atoms: population inversion", "A passing photon makes an excited atom drop and release an identical twin photon", "The beam is monochromatic (one wavelength), coherent (in phase) and collimated (parallel)"])], 1).table(
        ["Laser", "Absorbed by", "Depth", "Used for"], [["CO2, 10,600 nm", "Water", "0.1 mm, superficial", "Cutting, vaporizing laryngeal lesions, skin"], ["Nd:YAG, 1064 nm", "Pigment, protein", "3-5 mm, deep", "Deep coagulation, GI bleeding through the endoscope, tumors"],
                                                         ["Argon, 488-514 nm", "Hemoglobin, melanin", "1-2 mm", "Retinal photocoagulation, port-wine stains"], ["KTP, 532 nm", "Hemoglobin", "1-2 mm", "Vocal cord lesions, telangiectasia, vascular ablation"]], [1.05, 1, 0.9, 1.7], VIOLET).svg()


def cryosurgery():
    return Draw("Cryosurgery: the ice ball and its zones").scene(
        232, oval(170, 126, 150, 96, "#1e3a5f"), oval(170, 126, 116, 74, "#2563eb"), oval(170, 126, 76, 48, "#93c5fd"), oval(170, 126, 34, 22, "#a8475a"), path("M170 0V122", "#cbd5e1", 9), T(196, 16, "Cryoprobe", 13.5, SOFT, "start"), T(170, 131, "Tumor", 12.5, "#ffffff", bold=True),
        arrow(372, 70, 236, 112, "#93c5fd"), T(380, 66, "Core, below -40°C", 14.5, "#93c5fd", "start", True), T(380, 84, "Complete, irreversible necrosis", 13, SOFT, "start"), arrow(372, 128, 280, 140, BLUE), T(380, 124, "Middle, -20 to -40°C", 14.5, BLUE, "start", True), T(380, 142, "Apoptosis, most cells die", 13, SOFT, "start"),
        arrow(372, 186, 306, 164, SOFT), T(380, 182, "Outer edge, 0 to -20°C", 14.5, WORDS, "start", True), T(380, 200, "Chilling injury, reversible edema", 13, SOFT, "start")
    ).cards([("How the cold is made", BLUE, ["Liquid nitrogen (-196°C) or nitrous oxide (-89°C) through a closed probe", "Joule-Thomson effect: compressed gas expands through a narrow opening and its temperature drops fast"]),
             ("How cells die", RED, ["Rapid freezing (below -20 to -40°C): ice inside the cell cuts organelles and membranes", "Slow thawing: concentrated solutes pull a lethal flood of water into the cells", "Vessels thrombose: ischemic necrosis"])]).cards([
             ("Two rules", GREEN, ["Freeze and thaw twice: the second cycle completes the destruction", "The ice ball must pass the tumor margin by at least 5 mm, so that the tumor itself reaches -40°C"])], 1).svg()


def mallampati():
    def mouth(x, n):
        top = path(f"M{x - 58} 66C{x - 50} 14 {x + 50} 14 {x + 58} 66C{x + 48} 128 {x - 48} 128 {x - 58} 66Z", "#be5a6c", 5, "#7f1d2d")
        palate = path(f"M{x - 50} 58C{x - 40} 26 {x + 40} 26 {x + 50} 58" + {1: f"C{x + 32} 60 {x + 20} 50 {x + 6} 56L{x} 78L{x - 6} 56C{x - 20} 50 {x - 32} 60", 2: f"C{x + 32} 60 {x + 20} 50 {x + 6} 56L{x} 74L{x - 6} 56C{x - 20} 50 {x - 32} 60", 3: f"C{x + 30} 62 {x + 16} 56 {x + 7} 60L{x} 68L{x - 7} 60C{x - 16} 56 {x - 30} 62", 4: f"C{x + 30} 50 {x - 30} 50"}[n] + f" {x - 50} 58Z", "none", 0, "#f3a9b3")
        pillars = path(f"M{x - 34} 60C{x - 26} 76 {x - 26} 88 {x - 30} 100M{x + 34} 60C{x + 26} 76 {x + 26} 88 {x + 30} 100", "#f3a9b3", 6) if n == 1 else ""
        up = {1: 96, 2: 80, 3: 66, 4: 50}[n]
        tongue = path(f"M{x - 46} 92C{x - 40} {up - 6} {x + 40} {up - 6} {x + 46} 92C{x + 34} 118 {x - 34} 118 {x - 46} 92Z", "#c2566a", 1.5, "#e2748a")
        return top + palate + pillars + tongue
    names = [(88, GREEN, "Class I"), (243, BLUE, "Class II"), (398, AMBER, "Class III"), (552, RED, "Class IV")]
    return Draw("Mallampati classes: how hard will intubation be?").scene(
        150, *[mouth(x, n + 1) + T(x, 140, name, 15, c, bold=True) for n, (x, c, name) in enumerate(names)]
    ).cards([("Class I", GREEN, ["Soft palate, fauces, uvula and pillars", "Easy (Cormack-Lehane 1)"]), ("Class II", BLUE, ["Soft palate, fauces and uvula; pillars hidden", "Normal (Cormack-Lehane 1-2)"]),
             ("Class III", AMBER, ["Soft palate and base of the uvula", "May be difficult (Cormack-Lehane 2-3)"]), ("Class IV", RED, ["Hard palate only; soft palate hidden", "Severely difficult (Cormack-Lehane 3-4)"])]).cards([
             ("LEMON: predict a difficult airway", VIOLET, ["L: look from outside (facial trauma, beard, morbid obesity)", "E: evaluate 3-3-2 (mouth opening, hyoid to chin, thyroid notch)", "M: Mallampati score (III and IV are high risk)",
                                                       "O: obstruction (epiglottitis, hematoma, Ludwig's angina)", "N: neck mobility (cervical spine injury or ankylosis limits extension at the atlanto-occipital joint)"])], 1).svg()


def grafts():
    rungs = ["1. Secondary intention: granulation, contraction, dressing", "2. Primary closure: edges brought together without tension", "3. Skin graft: STSG or FTSG", "4. Local flap: transposition, rotation, Z-plasty, V-Y advancement", "5. Distant pedicled flap: axial pattern (PMMC, LD flap)", "6. Free microvascular flap: artery and vein joined (free fibula, DIEP)"]
    ladder = "".join(box(70, 236 - i * 42, 500, 32, GREEN) + T(84, 257 - i * 42, r, 13.5, WORDS, "start") for i, r in enumerate(rungs))
    return Draw("Skin grafts, and the reconstructive ladder").scene(
        190, layers([(22, "#d9a07c", ""), (92, "#e7b9a0", ""), (54, "#f0d58c", "")], 16, 360), *[path(f"M{x} 0C{x + 6} 40 {x - 4} 70 {x} 104", "#7c4a2d", 2.5) for x in (70, 180, 290)], T(40, 16, "Epidermis", 13, "#1e293b", "start", True), T(40, 94, "Dermis", 13, "#1e293b", "start", True), T(40, 146, "Fat", 13, "#1e293b", "start", True),
        path("M16 48H400", BLUE, 3, dash="8 5"), path("M16 114H400", RED, 3, dash="8 5"), T(408, 44, "Split-thickness graft", 14, BLUE, "start", True), T(408, 62, "epidermis + part of the dermis", 13, SOFT, "start"), T(408, 110, "Full-thickness graft", 14, RED, "start", True), T(408, 128, "epidermis + all of the dermis", 13, SOFT, "start")
    ).cards([("Split-thickness (Thiersch)", BLUE, ["0.008-0.012 inch thick", "Taken with Humby's knife or a dermatome", "Donor site heals by re-epithelialization", "Takes better, even on a poor bed", "More secondary contraction, poorer texture and color"]),
             ("Full-thickness (Wolfe)", RED, ["Donor site has to be closed", "Takes less easily: needs a clean vascular bed", "No secondary contraction, excellent color and texture", "Face, eyelid, nose tip, palm"])]).cards([
             ("How a graft takes", VIOLET, ["Serum imbibition, 0-48 h; then inosculation, 48-72 h; then revascularization, day 4-7"])], 1).scene(
        300, T(320, 16, "Reconstructive ladder: start at the bottom, climb only if you must", 14.5, GREEN, bold=True), path("M58 26V276M582 26V276", GREEN, 5), ladder).svg()


def thyroid():
    lobe = lambda s: path(f"M{320 + s * 24} 158C{320 + s * 40} 130 {320 + s * 44} 74 {320 + s * 74} 60C{320 + s * 112} 60 {320 + s * 120} 170 {320 + s * 92} 220C{320 + s * 66} 240 {320 + s * 40} 210 {320 + s * 24} 182Z", "#e88b9c", 2, "#a8475a")
    return Draw("Thyroid gland: arteries, nerves and where to tie").scene(
        300, '<g transform="translate(-46 0)">', path("M296 40H344V286H296Z", "#64748b", 2, "#334a63"), *[path(f"M296 {y}H344", "#64748b", 2) for y in range(200, 290, 18)], path("M280 14C300 4 340 4 360 14L350 92H290Z", "#94a3b8", 2, "#475b78"), T(320, 52, "Larynx", 13, "#ffffff", bold=True), T(320, 246, "Trachea", 13, "#ffffff", bold=True),
        lobe(-1), lobe(1), f'<rect x="294" y="156" width="52" height="28" fill="#a8475a"/>', T(320, 175, "Isthmus", 12.5, "#ffffff", bold=True),
        path("M480 0C470 30 430 40 400 66", RED, 6), path("M476 -4C452 30 410 32 356 46", "#fde047", 3), path("M520 210C490 180 450 176 408 184", RED, 6), path("M382 292C384 250 398 220 392 184C388 140 370 110 352 88", "#fde047", 3),
        path("M396 52L412 74", GREEN, 5), path("M478 168L470 196", GREEN, 5), T(490, 18, "Superior thyroid artery", 14, RED, "start", True), T(420, 82, "Tie close to the gland", 13.5, GREEN, "start", True), T(266, 34, "EBSLN", 14, "#fde047", "end", True), arrow(268, 30, 366, 42, "#fde047", 1.5),
        T(498, 228, "Inferior thyroid artery", 14, RED, "start", True), T(490, 164, "Tie away from the gland", 13.5, GREEN, "start", True), T(396, 284, "Recurrent laryngeal nerve", 14, "#fde047", "start", True), "</g>",
        T(16, 110, "Lobe", 14, "#e88b9c", "start", True), arrow(54, 106, 166, 120, "#e88b9c", 1.5), T(16, 200, "Ligament of Berry", 14, VIOLET, "start", True), arrow(148, 196, 246, 200, VIOLET, 1.5)
    ).cards([("Rule 1: superior thyroid artery", RED, ["Branch of the external carotid artery", "Runs with the external branch of the superior laryngeal nerve (nerve of Galli-Curci)", "Tie it close to the upper pole: saves the EBSLN", "Injury: cricothyroid paralyzed, high-pitched voice lost"]),
             ("Rule 2: inferior thyroid artery", RED, ["Branch of the thyrocervical trunk (subclavian artery)", "Crosses the recurrent laryngeal nerve", "Tie it far from the gland, at the sheath: saves the RLN (intrinsic laryngeal muscles) and the blood supply of the parathyroids", "One RLN cut: hoarse voice. Both: stridor"]),
             ("Capsules", VIOLET, ["True capsule: peripheral connective tissue of the gland", "False capsule: pretracheal layer of the deep fascia", "Venous plexus lies between them: stay on the true capsule to keep the field dry"]),
             ("Ligament of Berry", VIOLET, ["Condensed pretracheal fascia that ties the gland to the cricoid cartilage", "Why the thyroid moves on swallowing", "The RLN passes directly under or through it: never clamp blindly here"])]).svg()


DRAWINGS = {f.__name__: f for f in (
    shock_circuit, shock_cells, hemorrhage_classes, infection_depth, hilton, ssi_depth, clostridia, neck_triangles, thyroglossal, lipoma, collar_stud, wound_healing, electrosurgery, mandible, le_fort,
    abdominal_tb, actinomycosis, trigeminal, head_injury, spaulding, sutures, drains, laser, cryosurgery, mallampati, grafts, thyroid)}
