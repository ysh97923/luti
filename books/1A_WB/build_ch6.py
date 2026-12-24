import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder, text_to_pt

PDF_PATH = os.path.join(ROOT, "workspaces", "1A_WB", "merged_source.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "1A_WB", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "1A_WB", "ch6", "figures")
VERIFY_PREFIX = os.path.join(ROOT, "workspaces", "1A_WB", "verify_sheets", "verify_ch6")

set_source(PDF_PATH, PAGES_3X)

os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# (id, page, [x1, y1, x2, y2], filename, desc, optional erase_rects)
CROP_SPECS = [
    # 6.1 Solids — question figures (p.43 - p.46)
    ("ch6_s6_1_01a", 43, [172, 472, 342, 576], "s6_1_q01a.png", "6.1 Q1(a) polyhedron solid"),
    ("ch6_s6_1_01b", 43, [508, 458, 686, 582], "s6_1_q01b.png", "6.1 Q1(b) curved-surface solid"),
    ("ch6_s6_1_02a", 43, [172, 630, 312, 736], "s6_1_q02a.png", "6.1 Q2(a) cube"),
    ("ch6_s6_1_02b", 43, [508, 616, 622, 742], "s6_1_q02b.png", "6.1 Q2(b) non-regular polyhedron"),
    ("ch6_s6_1_03a", 43, [174, 788, 336, 880], "s6_1_q03a.png", "6.1 Q3(a) inverted pyramid"),
    ("ch6_s6_1_03b", 43, [508, 773, 660, 906], "s6_1_q03b.png", "6.1 Q3(b) prism", [[504, 755, 664, 773.5]]),
    ("ch6_s6_1_04", 44, [280, 118, 718, 232], "s6_1_q04.png", "6.1 Q4 solids P, Q, R, S"),
    ("ch6_s6_1_05a", 44, [174, 458, 338, 562], "s6_1_q05a.png", "6.1 Q5(a) triangular prism"),
    ("ch6_s6_1_05b", 44, [174, 590, 332, 699], "s6_1_q05b.png", "6.1 Q5(b) cylinder"),
    ("ch6_s6_1_07a", 45, [188, 160, 392, 232], "s6_1_q07a.png", "6.1 Q7(a) incomplete trapezoidal prism"),
    ("ch6_s6_1_07b", 45, [566, 160, 686, 236], "s6_1_q07b.png", "6.1 Q7(b) incomplete inverted pentagonal pyramid"),
    ("ch6_s6_1_08", 45, [188, 299, 362, 440], "s6_1_q08.png", "6.1 Q8 shaded prism", [[184, 280, 366, 299.5]]),
    ("ch6_s6_1_09_solid", 45, [188, 520, 404, 620], "s6_1_q09_solid.png", "6.1 Q9 triangular prism"),
    ("ch6_s6_1_09_grid", 45, [496, 474, 730, 644], "s6_1_q09_grid.png", "6.1 Q9 isometric grid paper", [[492, 462, 734, 480.0]]),
    ("ch6_s6_1_10_solid", 45, [188, 698, 386, 808], "s6_1_q10_solid.png", "6.1 Q10 inverted pyramid"),
    ("ch6_s6_1_10_grid", 45, [490, 672, 738, 826], "s6_1_q10_grid.png", "6.1 Q10 oblique grid paper", [[486, 660, 742, 678.2]]),
    ("ch6_s6_1_11", 46, [652, 114, 882, 232], "s6_1_q11.png", "6.1 Q11 right prism ABCDEFGH", [[650, 108, 712, 128]]),
    ("ch6_s6_1_12", 46, [202, 474, 328, 562], "s6_1_q12.png", "6.1 Q12 right pyramid cut along AB"),
    ("ch6_s6_1_13_ref", 46, [386, 634, 602, 738], "s6_1_q13_ref.png", "6.1 Q13 reference triangular prism", [[382, 614, 608, 634.0]]),
    ("ch6_s6_1_13_inc", 46, [398, 788, 602, 884], "s6_1_q13_inc.png", "6.1 Q13 incomplete cuboid"),

    # 6.1 Solids — SolQAS solution diagrams (p.160 - p.164)
    ("ch6_s6_1_05a_sol", 160, [168, 472, 266, 534], "s6_1_q05a_sol.png", "6.1 Q5(a) solution triangle"),
    ("ch6_s6_1_05b_sol", 160, [168, 560, 262, 626], "s6_1_q05b_sol.png", "6.1 Q5(b) solution circle"),
    ("ch6_s6_1_07a_sol", 161, [180, 426, 388, 498], "s6_1_q07a_sol.png", "6.1 Q7(a) solution trapezoidal prism"),
    ("ch6_s6_1_07b_sol", 161, [226, 534, 344, 610], "s6_1_q07b_sol.png", "6.1 Q7(b) solution inverted pentagonal pyramid"),
    ("ch6_s6_1_08_sol", 162, [156, 102, 294, 206], "s6_1_q08_sol.png", "6.1 Q8 solution sketch"),
    ("ch6_s6_1_09_sol", 162, [160, 500, 398, 660], "s6_1_q09_sol.png", "6.1 Q9 solution isometric sketch"),
    ("ch6_s6_1_10_sol", 163, [144, 104, 394, 248], "s6_1_q10_sol.png", "6.1 Q10 solution oblique sketch"),
    ("ch6_s6_1_11bi_sol", 163, [230, 696, 316, 778], "s6_1_q11bi_sol.png", "6.1 Q11(b)(i) horizontal cross-section"),
    ("ch6_s6_1_11bii_sol", 163, [218, 808, 420, 862], "s6_1_q11bii_sol.png", "6.1 Q11(b)(ii) vertical cross-section through B and H"),
    ("ch6_s6_1_12_sol", 164, [172, 324, 260, 374], "s6_1_q12_sol.png", "6.1 Q12 solution rectangular cross-section"),
    ("ch6_s6_1_13_sol", 164, [166, 750, 376, 846], "s6_1_q13_sol.png", "6.1 Q13 solution completed cuboid"),

    # 6.2 Volumes and Total Surface Areas of Prisms (p.47 - p.50)
    ("ch6_s6_2_01a", 47, [194, 348, 416, 440], "s6_2_q01a.png", "6.2 Q1(a) prism base area 65 cm^2 height 10 cm"),
    ("ch6_s6_2_01b", 47, [512, 356, 718, 454], "s6_2_q01b.png", "6.2 Q1(b) triangular prism 7, 6, 20 cm"),
    ("ch6_s6_2_02", 47, [638, 496, 880, 594], "s6_2_q02.png", "6.2 Q2 hexagonal-base prism"),
    ("ch6_s6_2_03", 47, [672, 610, 880, 702], "s6_2_q03.png", "6.2 Q3 pentagonal-base prism"),
    ("ch6_s6_2_04a", 47, [184, 794, 380, 896], "s6_2_q04a.png", "6.2 Q4(a) cuboid k, 8, 9 cm"),
    ("ch6_s6_2_04b", 47, [518, 788, 720, 896], "s6_2_q04b.png", "6.2 Q4(b) trapezoidal prism 8, 12, 6, h cm"),
    ("ch6_s6_2_05", 48, [720, 100, 872, 216], "s6_2_q05.png", "6.2 Q5 tank with 4 metal balls"),
    ("ch6_s6_2_07", 48, [632, 536, 874, 642], "s6_2_q07.png", "6.2 Q7 metal container 3 m x 1.4 m x 1.5 m, thickness 20 cm"),
    ("ch6_s6_2_08", 48, [644, 732, 882, 878], "s6_2_q08.png", "6.2 Q8 tank and 4 cm cubes"),
    ("ch6_s6_2_09a", 49, [198, 140, 414, 232], "s6_2_q09a.png", "6.2 Q9(a) triangular prism 13, 14, 15, 12, 20 cm"),
    ("ch6_s6_2_09b", 49, [532, 124, 744, 232], "s6_2_q09b.png", "6.2 Q9(b) rhombus-base prism 10, 9, 12 cm"),
    ("ch6_s6_2_10", 49, [662, 316, 878, 424], "s6_2_q10.png", "6.2 Q10 pentagonal-base prism TSA"),
    ("ch6_s6_2_11a", 49, [184, 546, 380, 642], "s6_2_q11a.png", "6.2 Q11(a) cuboid 20, 12, x cm"),
    ("ch6_s6_2_11b", 49, [530, 532, 750, 642], "s6_2_q11b.png", "6.2 Q11(b) trapezoidal prism 29, 36, 24, 25, h cm"),
    ("ch6_s6_2_13", 50, [638, 114, 880, 220], "s6_2_q13.png", "6.2 Q13 pentagonal-base prism volume & TSA"),
    ("ch6_s6_2_14", 50, [298, 346, 696, 452], "s6_2_q14.png", "6.2 Q14 cuboid melted into triangular prism"),
    ("ch6_s6_2_15", 50, [648, 612, 874, 702], "s6_2_q15.png", "6.2 Q15 right prism area 60 cm^2"),
    ("ch6_s6_2_16", 50, [680, 778, 852, 868], "s6_2_q16.png", "6.2 Q16 right-angled triangular prism 8, 15, 17, 10 cm"),
]

crop_results = []
tight_warnings = []
for spec in CROP_SPECS:
    qid, pg, box, fname, desc = spec[:5]
    er = spec[5] if len(spec) > 5 else None
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=20, color_thresh=18, erase_rects=er)
    crop_results.append({"id": qid, "stem": desc, "info": info})
    if min(info["ink_margins"]) < 4:
        tight_warnings.append((qid, fname, pg, box, info["ink_margins"]))

sheets = make_verification_sheets(crop_results, VERIFY_PREFIX, per_sheet=8)
print(f"Generated {len(crop_results)} Ch6 crops and {len(sheets)} verification sheets.")
if tight_warnings:
    print("EDGE_CLIP_RISK:", tight_warnings)
else:
    print("ZERO EDGE_CLIP_RISK in Ch6!")


cb = ChapterBuilder(
    ch_num=6,
    ch_title="06 Chapter 6 Area and Volume (1)",
    ws_sub="ch6",
    book_prefix="1A_WB",
    book_name="教图 创新数学【作业簿 英文版】 1A",
    source_pdf=PDF_PATH,
)


def attach_subq_figures(item: dict, sq_figs: dict):
    """Attach per-subquestion figure(s) inside item_list[idx]['text'] (1-indexed sort) and update _meta."""
    fig_list = list(item["_meta"]["figure"]) if isinstance(item["_meta"]["figure"], list) else (
        [item["_meta"]["figure"]] if item["_meta"]["figure"] else []
    )
    for il in item["exercise"]["item_list"]:
        fn = sq_figs.get(il["sort"])
        if fn:
            img_blocks = text_to_pt("", f"{item['id']}_sq{il['sort']}_fig", figure=fn, fig_url_prefix=cb.fig_url_prefix)
            il["text"].extend(img_blocks)
            fns = fn if isinstance(fn, (list, tuple)) else [fn]
            for f in fns:
                if f not in fig_list:
                    fig_list.append(f)
    item["_meta"]["figure"] = fig_list if len(fig_list) > 1 else (fig_list[0] if fig_list else None)
    if "HAS_FIGURE" not in item["_meta"]["flags"]:
        item["_meta"]["flags"].append("HAS_FIGURE")


# ==================== 06.01 6.1 Solids (1 - 13) ====================
N = "06.01 6.1 Solids"
K = "s6_1"

cb.add(
    K, N, 1, 43, "Basic", "short_answer",
    "Determine whether each of the following solids is a polyhedron.\n"
    "(a) Is this solid a polyhedron? (Yes / No)\n"
    "(b) Is this solid a polyhedron? (Yes / No)",
    "(a) Yes\n(b) No",
    answer_page=158,
    analysis={
        "a": "The solid is a polyhedron.",
        "b": "The solid is not a polyhedron.",
    },
)
attach_subq_figures(cb.items[-1], {1: "s6_1_q01a.png", 2: "s6_1_q01b.png"})

cb.add(
    K, N, 2, 43, "Basic", "short_answer",
    "Determine whether each of the following solids is a regular polyhedron.\n"
    "(a) Is this solid a regular polyhedron? (Yes / No)\n"
    "(b) Is this solid a regular polyhedron? (Yes / No)",
    "(a) Yes\n(b) No",
    answer_page=158,
    analysis={
        "a": "The solid is a regular polyhedron.",
        "b": "The solid is not a regular polyhedron.",
    },
)
attach_subq_figures(cb.items[-1], {1: "s6_1_q02a.png", 2: "s6_1_q02b.png"})

cb.add(
    K, N, 3, 43, "Basic", "short_answer",
    "Determine whether each of the following solids is a prism or a pyramid.\n"
    "(a) Prism / Pyramid\n"
    "(b) Prism / Pyramid",
    "(a) Pyramid\n(b) Prism",
    answer_page=159,
    analysis={
        "a": "The solid is a pyramid.",
        "b": "The solid is a prism.",
    },
)
attach_subq_figures(cb.items[-1], {1: "s6_1_q03a.png", 2: "s6_1_q03b.png"})

cb.add(
    K, N, 4, 44, "Basic", "short_answer",
    "Consider the following solids.\n"
    "(a) When each of the above solids is cut horizontally, which of them have hexagonal cross-sections?\n"
    "(b) When each of the above solids is cut vertically, which of them have rectangular cross-sections?\n"
    "(c) Suppose that solid $S$ is cut in an arbitrary direction. Name the shape of the cross-section.",
    "(a) $P, Q$\n(b) $P, R$\n(c) Circle",
    figure="s6_1_q04.png",
    answer_page=159,
    analysis={
        "a": "$P$ and $Q$ have hexagonal cross-sections when each of them is cut horizontally.",
        "b": "$P$ and $R$ have rectangular cross-sections when each of them is cut vertically.",
        "c": "The shape of the cross-section of $S$ is a circle.",
    },
)

cb.add(
    K, N, 5, 44, "Basic", "short_answer",
    "Sketch the uniform cross-section of each of the following solids.\n"
    "(a) Triangular prism\n"
    "(b) Cylinder",
    "(a) Triangle (see solution diagram)\n"
    "(b) Circle (see solution diagram)",
    answer_page=160,
    analysis={
        "a": "The uniform cross-section of the triangular prism is a triangle (as shown below).",
        "b": "The uniform cross-section of the cylinder is a circle (as shown below).",
    },
    analysis_figure={"a": "s6_1_q05a_sol.png", "b": "s6_1_q05b_sol.png"},
)
attach_subq_figures(cb.items[-1], {1: "s6_1_q05a.png", 2: "s6_1_q05b.png"})

cb.add(
    K, N, 6, 44, "Basic", "short_answer",
    "Determine whether each of the following solids has uniform cross-sections. If it has, name the shape of the cross-section.\n"
    "(a) Cuboid\n"
    "(b) Sphere\n"
    "(c) Cone",
    "(a) Yes, rectangle\n(b) No\n(c) No",
    answer_page=160,
    analysis={
        "a": "The solid has uniform cross-sections.\nThe shape of the cross-section is a rectangle.",
        "b": "The solid does not have uniform cross-sections.",
        "c": "The solid does not have uniform cross-sections.",
    },
)

cb.add(
    K, N, 7, 45, "Basic", "short_answer",
    "Each of the figures below is an incomplete diagram. Add solid line(s) and dotted line(s) in the figure so as to form a diagram of the specified solid.\n"
    "(a) Trapezoidal prism\n"
    "(b) Inverted pentagonal pyramid",
    "(a) Complete the trapezoidal prism with solid and dotted lines (see solution diagram).\n"
    "(b) Complete the inverted pentagonal pyramid with solid and dotted lines (see solution diagram).",
    answer_page=161,
    analysis={
        "a": "Add solid lines for visible edges and dotted lines for hidden edges to form the trapezoidal prism (as shown below).",
        "b": "Add solid lines for visible edges and dotted lines for hidden edges to form the inverted pentagonal pyramid (as shown below).",
    },
    analysis_figure={"a": "s6_1_q07a_sol.png", "b": "s6_1_q07b_sol.png"},
)
attach_subq_figures(cb.items[-1], {1: "s6_1_q07a.png", 2: "s6_1_q07b.png"})

cb.add(
    K, N, 8, 45, "Basic", "short_answer",
    "Sketch the following solid. Use dotted lines to represent hidden edges.",
    "Sketch the solid with solid lines for visible edges and dotted lines for hidden edges (see solution diagram).",
    figure="s6_1_q08.png",
    answer_page=161,
    analysis="Sketch the prism using solid lines for visible edges and dotted lines for hidden edges (as shown below).",
    analysis_figure="s6_1_q08_sol.png",
)

cb.add(
    K, N, 9, 45, "Basic", "short_answer",
    "Sketch the following solid on the given piece of isometric grid paper.",
    "Sketch the triangular prism on the isometric grid paper (see solution diagram; or other reasonable answers).",
    figure=["s6_1_q09_solid.png", "s6_1_q09_grid.png"],
    answer_page=162,
    analysis="Sketch the triangular prism on the isometric grid paper using solid lines for visible edges and dotted lines for hidden edges (as shown below; or other reasonable answers).",
    analysis_figure="s6_1_q09_sol.png",
)

cb.add(
    K, N, 10, 45, "Basic", "short_answer",
    "Sketch the following solid on the given piece of oblique grid paper.",
    "Sketch the inverted rectangular pyramid on the oblique grid paper (see solution diagram; or other reasonable answers).",
    figure=["s6_1_q10_solid.png", "s6_1_q10_grid.png"],
    answer_page=162,
    analysis="Sketch the inverted rectangular pyramid on the oblique grid paper using solid lines for visible edges and dotted lines for hidden edges (as shown below; or other reasonable answers).",
    analysis_figure="s6_1_q10_sol.png",
)

cb.add(
    K, N, 11, 46, "Integrated", "short_answer",
    "In the figure, $ABCDEFGH$ is a right prism. $BCHG$ is a horizontal plane.\n"
    "(a) Is it a polyhedron?\n"
    "(b) In each of the following cases, sketch the cross-section of the solid.\n"
    "    (i) The solid is cut horizontally.\n"
    "    (ii) The solid is cut vertically through $B$ and $H$.\n"
    "(c) Name a face which has the shape of the uniform cross-section of the right prism.",
    "(a) Yes\n"
    "(b) (i) Rectangle (see solution diagram)  (ii) Trapezium with base $BH$ (see solution diagram)\n"
    "(c) $ABCD$ (or $EFGH$)",
    figure="s6_1_q11.png",
    answer_page=163,
    analysis={
        "a": "The prism is a polyhedron.",
        "b": "(i) Cutting the solid horizontally gives a rectangle (first diagram below).\n(ii) Cutting the solid vertically through $B$ and $H$ gives a trapezium with base $BH$ (second diagram below).",
        "c": "$ABCD$ (or $EFGH$) has the shape of the uniform cross-section of the prism.",
    },
    analysis_figure={"b": ["s6_1_q11bi_sol.png", "s6_1_q11bii_sol.png"]},
)

cb.add(
    K, N, 12, 46, "Exam Practice", "short_answer",
    "A right pyramid is placed as shown. It is cut horizontally along the line $AB$. Sketch the cross-section obtained. (Refer to TSA 2017 9ME4 Q32)",
    "Rectangle (see solution diagram).",
    figure="s6_1_q12.png",
    answer_page=164,
    analysis="The horizontal cross-section obtained along the line $AB$ is a rectangle (as shown below).",
    analysis_figure="s6_1_q12_sol.png",
)

cb.add(
    K, N, 13, 46, "Exam Practice", "short_answer",
    "The figure shows the diagram of a triangular prism. Referring to the sketch shown above, add 3 solid lines and 2 dotted lines in the figure below so as to form a diagram of a cuboid. (Refer to TSA 2019 9ME3 Q28)",
    "Add 3 solid lines for visible edges and 2 dotted lines for hidden edges to form a cuboid (see solution diagram).",
    figure=["s6_1_q13_ref.png", "s6_1_q13_inc.png"],
    answer_page=164,
    analysis="Add 3 solid lines for the visible edges and 2 dotted lines for the hidden edges to complete the cuboid (as shown below).",
    analysis_figure="s6_1_q13_sol.png",
)

# ==================== 06.02 6.2 Volumes and Total Surface Areas of Prisms (1 - 16) ====================
N = "06.02 6.2 Volumes and Total Surface Areas of Prisms"
K = "s6_2"

cb.add(
    K, N, 1, 47, "Basic", "short_answer",
    "Find the volume of each of the following prisms.\n"
    "(a) Find the volume of the prism.\n"
    "(b) Find the volume of the prism.",
    r"(a) $650\text{ cm}^3$" + "\n"
    r"(b) $420\text{ cm}^3$",
    answer_page=165,
    analysis={
        "a": "Volume\n" + r"$= 65 \times 10\text{ cm}^3$" + "\n" + r"$= 650\text{ cm}^3$",
        "b": "Base area\n" + r"$= \frac{7 \times 6}{2}\text{ cm}^2$" + "\n" + r"$= 21\text{ cm}^2$" + "\nVolume\n" + r"$= 21 \times 20\text{ cm}^3$" + "\n" + r"$= 420\text{ cm}^3$",
    },
)
attach_subq_figures(cb.items[-1], {1: "s6_2_q01a.png", 2: "s6_2_q01b.png"})

cb.add(
    K, N, 2, 47, "Basic", "short_answer",
    "In the figure, the base of the prism is a hexagon. Find the volume of the prism.",
    r"$900\text{ cm}^3$",
    figure="s6_2_q02.png",
    answer_page=165,
    analysis=(
        "Base area\n"
        + r"$= \left\{\frac{[5 + (12 - 5)] \times (6 - 4)}{2} + 12 \times 4\right\}\text{ cm}^2$" + "\n"
        + r"$= 60\text{ cm}^2$" + "\n"
        + "Volume\n"
        + r"$= 60 \times 15\text{ cm}^3$" + "\n"
        + r"$= 900\text{ cm}^3$"
    ),
)

cb.add(
    K, N, 3, 47, "Basic", "short_answer",
    "In the figure, the base of the prism is a pentagon. Find the volume of the prism.",
    r"$500\text{ cm}^3$",
    figure="s6_2_q03.png",
    answer_page=166,
    analysis=(
        "Base area\n"
        + r"$= \left[10 \times 7 - \frac{10 \times (7 - 3)}{2}\right]\text{ cm}^2$" + "\n"
        + r"$= 50\text{ cm}^2$" + "\n"
        + "Volume\n"
        + r"$= 50 \times 10\text{ cm}^3$" + "\n"
        + r"$= 500\text{ cm}^3$"
    ),
)

cb.add(
    K, N, 4, 47, "Basic", "short_answer",
    "Find the unknown in each of the following prisms.\n"
    r"(a) Volume $= 864\text{ cm}^3$" + "\n"
    r"(b) Volume $= 900\text{ cm}^3$",
    "(a) $12$\n(b) $15$",
    answer_page=166,
    analysis={
        "a": r"$\because$ The volume of the prism is $864\text{ cm}^3$." + "\n" + r"$\therefore k \times 8 \times 9 = 864$" + "\n$72k = 864$\n$k = 12$",
        "b": r"$\because$ The volume of the prism is $900\text{ cm}^3$." + "\n" + r"$\therefore \frac{(8 + 12) \times 6}{2} \times h = 900$" + "\n$60h = 900$\n$h = 15$",
    },
)
attach_subq_figures(cb.items[-1], {1: "s6_2_q04a.png", 2: "s6_2_q04b.png"})

cb.add(
    K, N, 5, 48, "Basic", "short_answer",
    r"In the figure, four identical metal balls are put into a rectangular tank. $3872\text{ cm}^3$ of water is poured into the tank such that the depth of water is $15\text{ cm}$. Find the volume of each ball.",
    r"$112\text{ cm}^3$",
    figure="s6_2_q05.png",
    answer_page=167,
    analysis=(
        "Volume of each ball\n"
        + r"$= [(18 \times 16 \times 15 - 3872) \div 4]\text{ cm}^3$" + "\n"
        + r"$= [(4320 - 3872) \div 4]\text{ cm}^3$" + "\n"
        + r"$= (448 \div 4)\text{ cm}^3$" + "\n"
        + r"$= 112\text{ cm}^3$"
    ),
)

cb.add(
    K, N, 6, 48, "Basic", "short_answer",
    r"A cube of side length $12\text{ cm}$ is melted and recast into a prism. The base of the prism is a right-angled triangle of base $8\text{ cm}$ and height $18\text{ cm}$." + "\n"
    "(a) Find the height of the prism.\n"
    r"(b) A rectangular box of dimensions $36\text{ cm}$ by $24\text{ cm}$ by $24\text{ cm}$ is used for packing prisms. At most how many triangular prisms in (a) can be placed inside the box?",
    r"(a) $24\text{ cm}$" + "\n"
    "(b) $12$",
    answer_page=167,
    analysis={
        "a": (
            r"Let $x\text{ cm}$ be the height of the prism." + "\n"
            + r"$\because$ The volume remains unchanged." + "\n"
            + r"$\therefore 12 \times 12 \times 12 = \frac{8 \times 18}{2} \times x$" + "\n"
            + "$1728 = 72x$\n"
            + "$x = 24$\n"
            + r"$\therefore$ The height of the prism is $24\text{ cm}$."
        ),
        "b": (
            r"$\because 36 \div 18 = 2$, $24 \div 8 = 3$ and $24 \div 24 = 1$." + "\n"
            + r"$\therefore$ At most $2 \times 3 \times 1 \times 2 = 12$ triangular prisms in (a) can be placed inside the box."
        ),
    },
)

cb.add(
    K, N, 7, 48, "Basic", "short_answer",
    r"A metal container is in the shape of a cuboid. The length, the width and the height of the container are $3\text{ m}$, $1.4\text{ m}$ and $1.5\text{ m}$ respectively. Its thickness is $20\text{ cm}$." + "\n"
    r"(a) Find the capacity of the container in the unit $\text{m}^3$." + "\n"
    r"(b) If the cost of each $\text{cm}^3$ of metal is \$0.001, find the cost of making the container.",
    r"(a) $3.38\text{ m}^3$" + "\n"
    r"(b) \$2920",
    figure="s6_2_q07.png",
    answer_page=168,
    analysis={
        "a": (
            "Capacity of the container\n"
            + r"$= (3 - 0.2 \times 2) \times (1.4 - 0.2 \times 2) \times (1.5 - 0.2)\text{ m}^3$" + "\n"
            + r"$= 2.6 \times 1 \times 1.3\text{ m}^3$" + "\n"
            + r"$= 3.38\text{ m}^3$"
        ),
        "b": (
            "Cost of making the container\n"
            + r"$= $ \$0.001 $\times (3 \times 1.4 \times 1.5 - 3.38) \times 1\,000\,000$" + "\n"
            + r"$= $ \$0.001 $\times (6.3 - 3.38) \times 1\,000\,000$" + "\n"
            + r"$= $ \$0.001 $\times 2.92 \times 1\,000\,000$" + "\n"
            + r"$= $ \$2920"
        ),
    },
)

cb.add(
    K, N, 8, 48, "Basic", "short_answer",
    r"In the figure, the depth of water in the rectangular tank is $6\text{ cm}$. Some cubes are put into the tank one by one and completely immersed in the water. When the 17th cube is put into the tank, water starts overflowing. Find the height of the tank, correct to the nearest $\text{cm}$.",
    r"$10\text{ cm}$",
    figure="s6_2_q08.png",
    answer_page=169,
    analysis=(
        "Base area of the tank\n"
        + r"$= 15 \times 18\text{ cm}^2$" + "\n"
        + r"$= 270\text{ cm}^2$" + "\n"
        + "Total volume of $16$ cubes\n"
        + r"$= 4 \times 4 \times 4 \times 16\text{ cm}^3$" + "\n"
        + r"$= 1024\text{ cm}^3$" + "\n"
        + r"Note that $1024 \div 270 \approx 3.792\,59$." + "\n"
        + "Total volume of $17$ cubes\n"
        + r"$= 4 \times 4 \times 4 \times 17\text{ cm}^3$" + "\n"
        + r"$= 1088\text{ cm}^3$" + "\n"
        + r"Note that $1088 \div 270 \approx 4.029\,63$." + "\n"
        + r"$\therefore$ Height of the tank $= 10\text{ cm}$ (cor. to the nearest $\text{cm}$)"
    ),
)

cb.add(
    K, N, 9, 49, "Basic", "short_answer",
    "Find the total surface area of each of the following prisms.\n"
    "(a) Find the total surface area of the prism.\n"
    "(b) Find the total surface area of the prism.",
    r"(a) $1008\text{ cm}^2$" + "\n"
    r"(b) $660\text{ cm}^2$",
    answer_page=169,
    analysis={
        "a": (
            "Base area\n"
            + r"$= \frac{14 \times 12}{2}\text{ cm}^2$" + "\n"
            + r"$= 84\text{ cm}^2$" + "\n"
            + "Total surface area\n"
            + r"$= [84 \times 2 + (13 + 14 + 15) \times 20]\text{ cm}^2$" + "\n"
            + r"$= (168 + 840)\text{ cm}^2$" + "\n"
            + r"$= 1008\text{ cm}^2$"
        ),
        "b": (
            "Base area\n"
            + r"$= 10 \times 9\text{ cm}^2$" + "\n"
            + r"$= 90\text{ cm}^2$" + "\n"
            + "Total surface area\n"
            + r"$= (90 \times 2 + 10 \times 4 \times 12)\text{ cm}^2$" + "\n"
            + r"$= (180 + 480)\text{ cm}^2$" + "\n"
            + r"$= 660\text{ cm}^2$"
        ),
    },
)
attach_subq_figures(cb.items[-1], {1: "s6_2_q09a.png", 2: "s6_2_q09b.png"})

cb.add(
    K, N, 10, 49, "Basic", "short_answer",
    "In the figure, the base of the prism is a pentagon. Find the total surface area of the prism.",
    r"$1218\text{ cm}^2$",
    figure="s6_2_q10.png",
    answer_page=170,
    analysis=(
        "Base area\n"
        + r"$= \left[7 \times 12 + \frac{(22 - 7) \times (12 - 4)}{2}\right]\text{ cm}^2$" + "\n"
        + r"$= 144\text{ cm}^2$" + "\n"
        + "Total surface area\n"
        + r"$= [144 \times 2 + (12 + 22 + 17 + 4 + 7) \times 15]\text{ cm}^2$" + "\n"
        + r"$= (288 + 930)\text{ cm}^2$" + "\n"
        + r"$= 1218\text{ cm}^2$"
    ),
)

cb.add(
    K, N, 11, 49, "Basic", "short_answer",
    "Find the unknown in each of the following prisms.\n"
    r"(a) Total surface area $= 1504\text{ cm}^2$" + "\n"
    r"(b) Total surface area $= 7260\text{ cm}^2$",
    "(a) $16$\n(b) $50$",
    answer_page=171,
    analysis={
        "a": (
            r"$20 \times 12 \times 2 + (20 + 12) \times 2 \times x = 1504$" + "\n"
            + "$480 + 64x = 1504$\n"
            + "$64x = 1024$\n"
            + "$x = 16$"
        ),
        "b": (
            r"$\frac{(29 + 36) \times 24}{2} \times 2 + (24 + 36 + 25 + 29) \times h = 7260$" + "\n"
            + "$1560 + 114h = 7260$\n"
            + "$114h = 5700$\n"
            + "$h = 50$"
        ),
    },
)
attach_subq_figures(cb.items[-1], {1: "s6_2_q11a.png", 2: "s6_2_q11b.png"})

cb.add(
    K, N, 12, 49, "Basic", "short_answer",
    r"A cube of side length $24\text{ cm}$ is cut into a number of cuboids of length $8\text{ cm}$, width $6\text{ cm}$ and height $12\text{ cm}$." + "\n"
    "(a) Find the number of cuboids obtained.\n"
    r"(b) Suppose that the cost of painting solids is \$375 for each $\text{m}^2$ of surface. Find the cost of painting all surfaces of the cuboids.",
    "(a) $24$\n"
    r"(b) \$388.8",
    answer_page=171,
    analysis={
        "a": (
            "Number of cuboids obtained\n"
            + r"$= (24 \div 8) \times (24 \div 6) \times (24 \div 12)$" + "\n"
            + r"$= 3 \times 4 \times 2$" + "\n"
            + "$= 24$"
        ),
        "b": (
            "Total surface area of each cuboid\n"
            + r"$= [8 \times 6 \times 2 + (8 + 6) \times 2 \times 12]\text{ cm}^2$" + "\n"
            + r"$= (96 + 336)\text{ cm}^2$" + "\n"
            + r"$= 432\text{ cm}^2$" + "\n"
            + "Cost of painting all surfaces of the cuboids\n"
            + r"$= $ \$375 $\times (432 \times 24 \div 10\,000)$" + "\n"
            + r"$= $ \$375 $\times 1.036\,8$" + "\n"
            + r"$= $ \$388.8"
        ),
    },
)

cb.add(
    K, N, 13, 50, "Integrated", "short_answer",
    "In the figure, the base of the prism is a pentagon. Find the volume and the total surface area of the prism.",
    r"Volume $= 820\text{ cm}^3$, total surface area $= 544\text{ cm}^2$",
    figure="s6_2_q13.png",
    answer_page=172,
    analysis=(
        "Base area\n"
        + r"$= \left(13 \times 4 + \frac{12 \times 5}{2}\right)\text{ cm}^2$" + "\n"
        + r"$= 82\text{ cm}^2$" + "\n"
        + "Volume\n"
        + r"$= 82 \times 10\text{ cm}^3$" + "\n"
        + r"$= 820\text{ cm}^3$" + "\n"
        + "Total surface area\n"
        + r"$= [82 \times 2 + (5 + 4 + 13 + 4 + 12) \times 10]\text{ cm}^2$" + "\n"
        + r"$= (164 + 380)\text{ cm}^2$" + "\n"
        + r"$= 544\text{ cm}^2$"
    ),
)

cb.add(
    K, N, 14, 50, "Integrated", "short_answer",
    "In the figure, a cuboid is melted and recast into a triangular prism. A student claims that the total surface area remains unchanged. Do you agree? Explain your answer.",
    "No",
    figure="s6_2_q14.png",
    answer_page=172,
    analysis=(
        "Base area of the cuboid\n"
        + r"$= 14 \times 25\text{ cm}^2$" + "\n"
        + r"$= 350\text{ cm}^2$" + "\n"
        + "Base area of the triangular prism\n"
        + r"$= \frac{20 \times 21}{2}\text{ cm}^2$" + "\n"
        + r"$= 210\text{ cm}^2$" + "\n"
        + r"Let $x\text{ cm}$ be the height of the triangular prism." + "\n"
        + r"$\because$ The volume remains unchanged." + "\n"
        + r"$\therefore 350 \times 9 = 210 \times x$" + "\n"
        + "$3150 = 210x$\n"
        + "$x = 15$\n"
        + r"$\therefore$ The height of the triangular prism is $15\text{ cm}$." + "\n"
        + "Total surface area of the cuboid\n"
        + r"$= [350 \times 2 + (14 + 25) \times 2 \times 9]\text{ cm}^2$" + "\n"
        + r"$= (700 + 702)\text{ cm}^2$" + "\n"
        + r"$= 1402\text{ cm}^2$" + "\n"
        + "Total surface area of the triangular prism\n"
        + r"$= [210 \times 2 + (21 + 20 + 29) \times 15]\text{ cm}^2$" + "\n"
        + r"$= (420 + 1050)\text{ cm}^2$" + "\n"
        + r"$= 1470\text{ cm}^2$" + "\n"
        + r"$\therefore$ The claim is disagreed."
    ),
)

cb.add(
    K, N, 15, 50, "Exam Practice", "short_answer",
    r"The figure shows a right prism. Its base area is $60\text{ cm}^2$ and its volume is $480\text{ cm}^3$. Find the height of the prism. (Refer to TSA 2017 9ME4 Q41)",
    r"$8\text{ cm}$",
    figure="s6_2_q15.png",
    answer_page=173,
    analysis=(
        r"Let $x\text{ cm}$ be the height of the prism." + "\n"
        + r"$60 \times x = 480$" + "\n"
        + "$x = 8$\n"
        + r"$\therefore$ The height of the prism is $8\text{ cm}$."
    ),
)

cb.add(
    K, N, 16, 50, "Exam Practice", "short_answer",
    "The figure shows a solid triangular prism. Its base is a right-angled triangle. Find the total surface area of the prism. (Refer to TSA 2015 9ME1 Q11)",
    r"$520\text{ cm}^2$",
    figure="s6_2_q16.png",
    answer_page=174,
    analysis=(
        "Base area\n"
        + r"$= \frac{8 \times 15}{2}\text{ cm}^2$" + "\n"
        + r"$= 60\text{ cm}^2$" + "\n"
        + "Total surface area\n"
        + r"$= [60 \times 2 + (15 + 8 + 17) \times 10]\text{ cm}^2$" + "\n"
        + r"$= (120 + 400)\text{ cm}^2$" + "\n"
        + r"$= 520\text{ cm}^2$"
    ),
)

cb.save("教图 创新数学 1A 作业簿 · Chapter 6", update_manifest=False)
