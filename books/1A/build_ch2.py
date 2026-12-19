import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
import weixue_builder
from weixue_builder import ChapterBuilder, text_to_pt
from crop_3x_tool import smart_crop_3x, make_verification_sheets

# Extend split_parts locally for Ch2 so:
# 1) Parts (a)-(h) (e.g. Consolidation 2 #1) all split cleanly;
# 2) Inline part references like "in (a)," or "of (b)(i)," never falsely split a stem.
CH2_LINE_PART_RE = re.compile(r"^\(([a-h])\)\s+(?=\S)", re.MULTILINE)
CH2_PART_RE = re.compile(r"(?:^|(?<=\s))\(([a-h])\)\s*(?=\S)")


def ch2_split_parts(text: str):
    line_matches = list(CH2_LINE_PART_RE.finditer(text))
    line_labels = [m.group(1) for m in line_matches]
    if len(line_labels) >= 2 and line_labels == [chr(ord("a") + i) for i in range(len(line_labels))]:
        matches = line_matches
    else:
        matches = [
            m for m in CH2_PART_RE.finditer(text)
            if not text[max(0, m.start() - 12):m.start()].lower().endswith(("figure ", "in ", "of ", "from "))
        ]
        labels = [m.group(1) for m in matches]
        if len(labels) < 2 or labels != [chr(ord("a") + i) for i in range(len(labels))]:
            return text, []
    prefix = text[:matches[0].start()].strip()
    parts = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts.append((m.group(1), text[m.start():end].strip()))
    return prefix, parts


weixue_builder.split_parts = ch2_split_parts

FIG_DIR = r"D:\work\agent\录题\workspaces\1A\ch2\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Crop all genuine figures / number lines / tables from 3x refined textbook pages
# Optional color_thresh override can be supplied as 6th tuple element if needed.
CROP_SPECS = [
    ("ch2_cw_04", 76, [714, 192, 942, 296], "cw2_4.png", "Classwork 2.4 Octopus card balance table"),
    ("ch2_cc1_01a", 72, [642, 140, 936, 277], "cc1_q1a.png", "Concept Check 1 #1(a) mountain sea level"),
    ("ch2_cc1_01b", 72, [642, 277, 936, 398], "cc1_q1b.png", "Concept Check 1 #1(b) submarine sea level"),
    ("ch2_cc2_01", 74, [588, 122, 934, 168], "cc2_q1.png", "Concept Check 2 #1 number line C, B, A"),
    ("ch2_cc2_02", 74, [588, 188, 934, 234], "cc2_q2.png", "Concept Check 2 #2 number line R, Q, P"),
    ("ch2_cc2_03", 74, [145, 264, 778, 304], "cc2_q3.png", "Concept Check 2 #3 number line -1, 0, +1"),
    ("ch2_cc2_04", 74, [145, 338, 868, 378], "cc2_q4.png", "Concept Check 2 #4 number line -0.5, 0, +1"),
    ("ch2_cc4_01", 81, [692, 102, 904, 162], "cc4_q1.png", "Concept Check 4 #1 number line (-4)+(+2)"),
    ("ch2_cc4_02", 81, [116, 260, 454, 300], "cc4_q2.png", "Concept Check 4 #2 number line -11..-5"),
    ("ch2_cc4_03", 81, [538, 260, 876, 300], "cc4_q3.png", "Concept Check 4 #3 number line -5..+1"),
    ("ch2_cc5_01", 82, [718, 248, 926, 306], "cc5_q1.png", "Concept Check 5 #1 number line (+1)-(+3)"),
    ("ch2_cc5_02", 82, [144, 408, 482, 448], "cc5_q2.png", "Concept Check 5 #2 number line -4..+2"),
    ("ch2_cc5_03", 82, [568, 408, 906, 448], "cc5_q3.png", "Concept Check 5 #3 number line -8..-2"),
    ("ch2_cc5_04", 82, [144, 474, 776, 514], "cc5_q4.png", "Concept Check 5 #4 number line -6..+20"),
    ("ch2_c1_02_debate", 76, [144, 592, 686, 764], "c1_q2_debate.png", "Consolidation 1 #2 Hugo and Amy debate"),
    ("ch2_c1_02_nl", 76, [165, 794, 564, 826], "c1_q2_nl.png", "Consolidation 1 #2(a) number line -4..+2"),
    ("ch2_ex2_1_07", 77, [230, 714, 764, 752], "ex2_1_q07.png", "Ex 2.1 Q7 number line C, -3, B, 0, A"),
    ("ch2_ex2_1_08", 77, [468, 782, 522, 924], "ex2_1_q08.png", "Ex 2.1 Q8 vertical number line P, Q, R"),
    ("ch2_ex2_1_09", 78, [234, 94, 854, 132], "ex2_1_q09.png", "Ex 2.1 Q9 number line A, B, C, D"),
    ("ch2_ex2_1_10", 78, [274, 164, 812, 202], "ex2_1_q10.png", "Ex 2.1 Q10 number line -1, +2"),
    ("ch2_ex2_1_11", 78, [320, 229, 766, 267], "ex2_1_q11.png", "Ex 2.1 Q11 number line -6, +2"),
    ("ch2_ex2_1_12", 78, [230, 298, 858, 336], "ex2_1_q12.png", "Ex 2.1 Q12 number line -1.5, +0.5"),
    ("ch2_ex2_1_20", 79, [108, 266, 656, 330], "ex2_1_q20.png", "Ex 2.1 Q20 five girls weight table"),
    ("ch2_ex2_1_21", 79, [108, 458, 656, 534], "ex2_1_q21.png", "Ex 2.1 Q21 Monopoly balance table"),
    ("ch2_ex2_2_01a", 91, [132, 192, 648, 230], "ex2_2_q01a.png", "Ex 2.2 Q1(a) number line -3..+9"),
    ("ch2_ex2_2_01b", 91, [132, 258, 648, 296], "ex2_2_q01b.png", "Ex 2.2 Q1(b) number line -7..+5"),
    ("ch2_ex2_2_01c", 91, [132, 323, 648, 361], "ex2_2_q01c.png", "Ex 2.2 Q1(c) number line +2..+14"),
    ("ch2_ex2_2_01d", 91, [132, 388, 648, 426], "ex2_2_q01d.png", "Ex 2.2 Q1(d) number line -12..0"),
    ("ch2_ex2_2_24_tbl", 92, [140, 748, 558, 798], "ex2_2_q24_tbl.png", "Ex 2.2 Q24 Octopus balance table"),
    ("ch2_ex2_2_24_cond", 92, [694, 714, 966, 845], "ex2_2_q24_cond.png", "Ex 2.2 Q24 Octopus conditions column"),
    ("ch2_ex2_2_26", 93, [108, 234, 676, 296], "ex2_2_q26.png", "Ex 2.2 Q26 company income table"),
    ("ch2_ex2_2_27", 93, [108, 406, 676, 482], "ex2_2_q27.png", "Ex 2.2 Q27 Adrian & Billy cards table"),
    ("ch2_ex2_3_17", 102, [750, 220, 902, 266], "ex2_3_q17.png", "Ex 2.3 Q17 numbered balls 16, 16, -2"),
    ("ch2_ex2_3_32", 103, [115, 562, 615, 666], "ex2_3_q32.png", "Ex 2.3 Q32 moving track soldiers"),
    ("ch2_quiz2_08", 104, [160, 704, 636, 735], "quiz2_q08.png", "Chapter Quiz Q8 number line A, 0, +2"),
    ("ch2_quiz2_11", 105, [108, 640, 656, 700], "quiz2_q11.png", "Chapter Quiz Q11 cities A-E temp table"),
    ("ch2_rev2_01", 106, [136, 210, 618, 250], "rev2_q01.png", "Rev Ex 2 Q1 number line A, B, C, D"),
    ("ch2_rev2_02", 106, [136, 282, 940, 320], "rev2_q02.png", "Rev Ex 2 Q2 number line 0, +1"),
    ("ch2_rev2_27", 108, [166, 464, 774, 574], "rev2_q27.png", "Rev Ex 2 Q27 Jack home number line"),
    ("ch2_rev2_28", 108, [138, 660, 530, 782], "rev2_q28.png", "Rev Ex 2 Q28 ball colour score table"),
    ("ch2_rev2_37", 110, [165, 584, 460, 624], "rev2_q37.png", "Rev Ex 2 Q37 number line Q, 0, P"),
    ("ch2_rev2_38", 110, [136, 758, 508, 796], "rev2_q38.png", "Rev Ex 2 Q38 number line Y, 0, +2, X"),
    ("ch2_rev2_39", 110, [568, 176, 938, 207], "rev2_q39.png", "Rev Ex 2 Q39 number line A, 0, +1, B"),
    ("ch2_inv2_01", 111, [76, 270, 652, 342], "inv2_q1.png", "Investigation Task Q1 time diff table"),
    ("ch2_inv2_02", 111, [108, 588, 736, 682], "inv2_q2.png", "Investigation Task Q2 office hours table"),
]

crop_results = []
for qid, pg, box, fname, desc in CROP_SPECS:
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=22, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})

# Remove old verify_ch2_*.png first
SCRATCH = r"D:\work\agent\录题\workspaces\1A\verify_sheets"
for f in os.listdir(SCRATCH):
    if f.startswith("verify_ch2_") and f.endswith(".png"):
        os.remove(os.path.join(SCRATCH, f))

sheets = make_verification_sheets(crop_results, os.path.join(SCRATCH, "verify_ch2"), per_sheet=8)
print("Generated Ch2 verification sheets:", sheets)

cb = ChapterBuilder(2, "02 Chapter 2 Directed Numbers", "ch2", "1A")


def attach_subq_figures(item, sub_figs_by_idx: dict):
    """Attach figures directly into specific subquestions (1-based sort index) and record in _meta."""
    fig_list = list(item["_meta"]["figure"]) if isinstance(item["_meta"]["figure"], list) else (
        [item["_meta"]["figure"]] if item["_meta"]["figure"] else []
    )
    for sq_idx, fig_name in sub_figs_by_idx.items():
        sq = item["exercise"]["item_list"][sq_idx - 1]
        img_blocks = text_to_pt("", f"{item['id']}_sq{sq_idx}_fig", figure=fig_name, fig_url_prefix=cb.fig_url_prefix)
        sq["text"].extend(img_blocks)
        if fig_name not in fig_list:
            fig_list.append(fig_name)
    item["_meta"]["figure"] = fig_list if len(fig_list) > 1 else (fig_list[0] if fig_list else None)
    if "HAS_FIGURE" not in item["_meta"]["flags"]:
        item["_meta"]["flags"].append("HAS_FIGURE")


# ==================== 02.01 Classwork (2.1 - 2.19) ====================
N = "02.01 Classwork"
K = "classwork"
cb.add(K, N, 1, 72, "Classwork", "short_answer",
       "[Classwork 2.1] $+500\\text{ m}$ represents an increase of $500\\text{ m}$ for the height of a helicopter.\n"
       "(a) Use directed numbers to represent the following situations.\n"
       "(i) The height of the helicopter is increased by $250\\text{ m}$.\n"
       "(ii) The height of the helicopter is decreased by $360\\text{ m}$.\n"
       "(b) Write down the meaning of $-342\\text{ m}$.",
       "(a) (i) $+250\\text{ m}$  (ii) $-360\\text{ m}$\n"
       "(b) The height of the helicopter is decreased by $342\\text{ m}$.", title_num="#2.1")
cb.add(K, N, 2, 75, "Classwork", "short_answer",
       "[Classwork 2.2] By comparing each of the following pairs of numbers on the number line, fill in the blank with the symbol '$>$' or '$<$'.\n"
       "(a) $+2 \\quad \\text{____} \\quad +7$\n"
       "(b) $+4 \\quad \\text{____} \\quad -5$\n"
       "(c) $-3 \\quad \\text{____} \\quad 0$\n"
       "(d) $-6 \\quad \\text{____} \\quad -8$",
       "(a) $<$\n(b) $>$\n(c) $<$\n(d) $>$", title_num="#2.2")
cb.add(K, N, 3, 75, "Classwork", "short_answer",
       "[Classwork 2.3]\n"
       "(a) Arrange $+4, -3, -5, 0$ and $+2$ in ascending order using the symbol '$<$'.\n"
       "(b) Arrange $-6, -4.5, +2.5, +4$ and $-3$ in descending order using the symbol '$>$'.",
       "(a) $-5 < -3 < 0 < +2 < +4$\n"
       "(b) $+4 > +2.5 > -3 > -4.5 > -6$", title_num="#2.3")
cb.add(K, N, 4, 76, "Classwork", "short_answer",
       "[Classwork 2.4] $+\\$1$ represents $\\$1$ more than $\\$0$ and $-\\$1$ represents $\\$1$ less than $\\$0$. The following table shows the balances of the Octopus cards of a group of $6$ people.\n"
       "(a) Arrange the above balances in descending order using the symbol '$>$'.\n"
       "(b) Whose Octopus card has the lowest balance?",
       "(a) $+\\$20.6 > +\\$15.6 > +\\$2.4 > -\\$3.8 > -\\$9.6 > -\\$18.4$\n"
       "(b) Billy's", figure="cw2_4.png", title_num="#2.4")
cb.add(K, N, 5, 87, "Classwork", "short_answer",
       "[Classwork 2.5] Calculate each of the following expressions.\n"
       "(a) $(-13) + (+9)$\n"
       "(b) $(-11) + (-12)$",
       "(a) $-4$\n(b) $-23$", title_num="#2.5")
cb.add(K, N, 6, 88, "Classwork", "short_answer",
       "[Classwork 2.6] Calculate each of the following expressions.\n"
       "(a) $(+11) + (-19) + (+17)$\n"
       "(b) $(+16) + [(+20) + (-13)]$",
       "(a) $9$\n(b) $23$", title_num="#2.6")
cb.add(K, N, 7, 88, "Classwork", "short_answer",
       "[Classwork 2.7] Calculate each of the following expressions.\n"
       "(a) $(+12) - (-4)$\n"
       "(b) $(-7) - (+16)$\n"
       "(c) $(-18) - (-7)$",
       "(a) $16$\n(b) $-23$\n(c) $-11$", title_num="#2.7")
cb.add(K, N, 8, 89, "Classwork", "short_answer",
       "[Classwork 2.8] Calculate each of the following expressions.\n"
       "(a) $(+6) - (+6.8) - (-4.7)$\n"
       "(b) $(-8.3) - [(+7.5) - (+2.3)]$",
       "(a) $3.9$\n(b) $-13.5$", title_num="#2.8")
cb.add(K, N, 9, 89, "Classwork", "short_answer",
       "[Classwork 2.9] Calculate each of the following expressions.\n"
       "(a) $(-7.9) + (-2.3) - (-6.4)$\n"
       "(b) $(+3.8) - [(+4.8) - (-3.6)] + (+7.7)$",
       "(a) $-3.8$\n(b) $3.1$", title_num="#2.9")
cb.add(K, N, 10, 90, "Classwork", "short_answer",
       "[Classwork 2.10] Shop $A$ gained $\\$500$ on Monday, lost $\\$700$ on Tuesday and gained $\\$300$ on Wednesday. Shop $B$ lost $\\$300$ on Monday, lost $\\$200$ on Tuesday and gained $\\$800$ on Wednesday. A loss is taken as negative.\n"
       "(a) Find the overall gain of shop $A$ from Monday to Wednesday.\n"
       "(b) Mary claims that shop $B$ made a greater overall gain than shop $A$ from Monday to Wednesday. Do you agree? Explain your answer.",
       "(a) $\\$100$\n(b) Yes", title_num="#2.10")
cb.add(K, N, 11, 95, "Classwork", "short_answer",
       "[Classwork 2.11] Calculate each of the following expressions.\n"
       "(a) $(-4) \\times (-7)$\n"
       "(b) $(+6) \\times (-5)$",
       "(a) $28$\n(b) $-30$", title_num="#2.11")
cb.add(K, N, 12, 96, "Classwork", "short_answer",
       "[Classwork 2.12] Calculate each of the following expressions.\n"
       "(a) $(-4) \\times (-3.5) \\times (+7)$\n"
       "(b) $(-3)(-4)(-6)$",
       "(a) $98$\n(b) $-72$", title_num="#2.12")
cb.add(K, N, 13, 97, "Classwork", "short_answer",
       "[Classwork 2.13] Calculate each of the following expressions.\n"
       "(a) $(+40) \\div (-8)$\n"
       "(b) $\\frac{(-180)}{(-45)}$",
       "(a) $-5$\n(b) $4$", title_num="#2.13")
cb.add(K, N, 14, 97, "Classwork", "short_answer",
       "[Classwork 2.14] Calculate each of the following expressions.\n"
       "(a) $(+48) \\div (-8) \\div (-3)$\n"
       "(b) $(-84) \\div (-14) \\div (-2)$",
       "(a) $2$\n(b) $-3$", title_num="#2.14")
cb.add(K, N, 15, 98, "Classwork", "short_answer",
       "[Classwork 2.15] Calculate each of the following expressions.\n"
       "(a) $(-20) \\times (-6) \\div 3$\n"
       "(b) $45 \\div (-5) \\times 3$",
       "(a) $40$\n(b) $-27$", title_num="#2.15")
cb.add(K, N, 16, 98, "Classwork", "short_answer",
       "[Classwork 2.16] Calculate each of the following expressions.\n"
       "(a) $8 \\div \\left(-\\frac{1}{3}\\right) \\times 4$\n"
       "(b) $\\left(-1\\frac{3}{4}\\right) \\div (-7) \\times (-8)$",
       "(a) $-96$\n(b) $-2$", title_num="#2.16")
cb.add(K, N, 17, 99, "Classwork", "short_answer",
       "[Classwork 2.17] Calculate each of the following expressions.\n"
       "(a) $\\frac{3 - (-7)}{(-9) + 4}$\n"
       "(b) $\\frac{-14 - (-6) \\times (-7)}{-8}$",
       "(a) $-2$\n(b) $7$", title_num="#2.17")
cb.add(K, N, 18, 99, "Classwork", "short_answer",
       "[Classwork 2.18] Calculate each of the following expressions.\n"
       "(a) $(-12) \\times [15 + (-7)]$\n"
       "(b) $-[5 - (+23)] \\div (-3)$",
       "(a) $-96$\n(b) $-6$", title_num="#2.18")
cb.add(K, N, 19, 100, "Classwork", "short_answer",
       "[Classwork 2.19] In a quiz, $8$ marks are given for answering each question correctly and $-6$ marks are given for answering each question wrongly. The lowest score of the quiz is $-90$ marks.\n"
       "(a) Find the number of questions in the quiz.\n"
       "(b) Sam answered all questions in the quiz. He got $9$ correct answers and the rest were wrong. Find his score.",
       "(a) $15$\n(b) $36$ marks", title_num="#2.19")

# ==================== 02.02 Concept Check (1 - 42) ====================
N = "02.02 Concept Check"
K = "concept_check"
cc = 0
def add_cc(page, qtype, stem, ans, options=None, correct=None, figure=None):
    global cc
    cc += 1
    cb.add(K, N, cc, page, "Concept Check", qtype, stem, ans, options, correct, figure)


# CC1 (p.72 = 2.5)
add_cc(72, "short_answer",
       "[CC1 #1] $+2\\text{ m}$ represents $2\\text{ m}$ above the sea level and $-3\\text{ m}$ represents $3\\text{ m}$ below the sea level. Use a directed number to represent each of the following.\n"
       "(a) The peak of a mountain is $8000\\text{ m}$ above the sea level. The peak of the mountain is at ____ $\\text{m}$.\n"
       "(b) A submarine is located at $200\\text{ m}$ below the sea level. The submarine is located at ____ $\\text{m}$.",
       "(a) $+8000$\n(b) $-200$")
attach_subq_figures(cb.items[-1], {1: "cc1_q1a.png", 2: "cc1_q1b.png"})

add_cc(72, "short_answer",
       "[CC1 #2] Use positive numbers, negative numbers or zero to represent the following situations.\n"
       "(a) A profit of $\\$200$\n"
       "(b) A loss of $\\$300$\n"
       "(c) No gain and no loss",
       "(a) $+\\$200$\n(b) $-\\$300$\n(c) $\\$0$")
add_cc(72, "short_answer",
       "[CC1 #3] Use positive numbers, negative numbers or zero to represent the following situations.\n"
       "(a) An increase of $\\$1000$\n"
       "(b) No change\n"
       "(c) A decrease of $\\$800$",
       "(a) $+\\$1000$\n(b) $\\$0$\n(c) $-\\$800$")
add_cc(72, "short_answer",
       "[CC1 #4] Use positive numbers, negative numbers or zero to represent the following situations.\n"
       "(a) No move\n"
       "(b) $3$ steps forward\n"
       "(c) $5$ steps backward",
       "(a) $0$\n(b) $+3$\n(c) $-5$")

# CC2 (p.74 = 2.7)
add_cc(74, "short_answer", "[CC2 #1] Write down the directed numbers represented by $A, B$ and $C$.", "$A = +3, B = -2, C = -5$", figure="cc2_q1.png")
add_cc(74, "short_answer", "[CC2 #2] Write down the directed numbers represented by $P, Q$ and $R$.", "$P = +2, Q = -6, R = -10$", figure="cc2_q2.png")
add_cc(74, "short_answer", "[CC2 #3] Mark $A = +3, B = -2$ and $C = -6$ on the given number line.", "（数轴作图题，答案页略）", figure="cc2_q3.png")
add_cc(74, "short_answer", "[CC2 #4] Mark $P = +1.5, Q = -2$ and $R = -3.5$ on the given number line.", "（数轴作图题，答案页略）", figure="cc2_q4.png")
add_cc(74, "short_answer", "[CC2 #5] The opposite number of $-82$ is ____.", "$+82$")
add_cc(74, "short_answer", "[CC2 #6] ____ is the opposite number of $+7.4$.", "$-7.4$")

# CC3 (p.75 = 2.8)
add_cc(75, "short_answer", "[CC3 #1] The numbers on the horizontal number line are arranged in ____ order from left to right.", "ascending")
add_cc(75, "short_answer", "[CC3 #2] The numbers on the vertical number line are arranged in ____ order from top to bottom.", "descending")

# CC4 (p.81 = 2.14)
add_cc(81, "short_answer",
       "[CC4 #1] The number line shows the process of calculating $(-4) + (+2)$. Fill in the blanks.\n"
       "Starting from ____, move ____ units to the ____. Finally, reach ____. The required answer is ____.",
       "$-4, 2, \\text{right}, -2, -2$", figure="cc4_q1.png")
add_cc(81, "short_answer", "[CC4 #2] Find the answer by using the number line: $(-8) + (+3)$.", "$-5$", figure="cc4_q2.png")
add_cc(81, "short_answer", "[CC4 #3] Find the answer by using the number line: $(-4) + (+5)$.", "$+1$", figure="cc4_q3.png")

# CC5 (p.82 = 2.15)
add_cc(82, "short_answer",
       "[CC5 #1] The number line shows the process of calculating $(+1) - (+3)$. Fill in the blanks.\n"
       "Starting from ____, move ____ units to the ____. Finally, reach ____. The required answer is ____.",
       "$+1, 3, \\text{left}, -2, -2$", figure="cc5_q1.png")
add_cc(82, "short_answer", "[CC5 #2] Find the answer by using the number line: $(+2) - (+6)$.", "$-4$", figure="cc5_q2.png")
add_cc(82, "short_answer", "[CC5 #3] Find the answer by using the number line: $(-3) - (+5)$.", "$-8$", figure="cc5_q3.png")
add_cc(82, "short_answer", "[CC5 #4] Find the answer by using the number line: $(+14) - (+20)$.", "$-6$", figure="cc5_q4.png")

# CC6 (p.84 = 2.17) — expanded individually, #1 fixed to (+3) - (+9) = 3 - 9
add_cc(84, "short_answer", "[CC6 #1] Write down the expression obtained by removing the brackets: $(+3) - (+9) = \\text{____}$", "$3 - 9$")
add_cc(84, "short_answer", "[CC6 #2] Write down the expression obtained by removing the brackets: $(+3) - (-9) = \\text{____}$", "$3 + 9$")
add_cc(84, "short_answer", "[CC6 #3] Write down the expression obtained by removing the brackets: $(-3) + (+9) = \\text{____}$", "$-3 + 9$")
add_cc(84, "short_answer", "[CC6 #4] Write down the expression obtained by removing the brackets: $(-3) + (-9) = \\text{____}$", "$-3 - 9$")
add_cc(84, "short_answer", "[CC6 #5] Write down the expression obtained by removing the brackets: $(-3) - (+9) = \\text{____}$", "$-3 - 9$")
add_cc(84, "short_answer", "[CC6 #6] Write down the expression obtained by removing the brackets: $(-3) - (-9) = \\text{____}$", "$-3 + 9$")

# CC7 (p.85 = 2.18)
add_cc(85, "short_answer", "[CC7 #1] Fill in the blanks: $-3 - 15 = \\square(\\text{____} + \\text{____})$.", "$-(3 + 15)$")
add_cc(85, "short_answer", "[CC7 #2] Fill in the blanks: $-24 - 9 = \\square(\\text{____} + \\text{____})$.", "$-(24 + 9)$")

# CC8 (p.86 = 2.19)
add_cc(86, "short_answer", "[CC8 #1] Fill in the blanks: $4 - 17 = \\square(\\text{____} - \\text{____})$.", "$-(17 - 4)$")
add_cc(86, "short_answer", "[CC8 #2] Fill in the blanks: $-13 + 5 = \\square(\\text{____} - \\text{____})$.", "$-(13 - 5)$")
add_cc(86, "short_answer", "[CC8 #3] Fill in the blanks: $-9 + 24 = \\square(\\text{____} - \\text{____})$.", "$+(24 - 9)$")

# CC9 (p.95 = 2.28) — expanded individually
add_cc(95, "short_answer", "[CC9 #1] Fill in the blank with '$+$' or '$-$': $(+3) \\times (+7) = \\text{____}(3 \\times 7)$", "$+$")
add_cc(95, "short_answer", "[CC9 #2] Fill in the blank with '$+$' or '$-$': $(-8) \\times (+4) = \\text{____}(8 \\times 4)$", "$-$")
add_cc(95, "short_answer", "[CC9 #3] Fill in the blank with '$+$' or '$-$': $(-9) \\times (-6) = \\text{____}(9 \\times 6)$", "$+$")
add_cc(95, "short_answer", "[CC9 #4] Fill in the blank with '$+$' or '$-$': $(+2) \\times (-8) = \\text{____}(2 \\times 8)$", "$-$")
add_cc(95, "short_answer", "[CC9 #5] The product of two numbers with the same sign is always a ____ number.", "positive")
add_cc(95, "short_answer", "[CC9 #6] The product of two numbers with different signs is always a ____ number.", "negative")

# CC10 (p.97 = 2.30) — expanded individually
add_cc(97, "short_answer", "[CC10 #1] Determine whether the result of $(+50) \\div (+10)$ is positive ($+$) or negative ($-$) without calculation.", "$+$")
add_cc(97, "short_answer", "[CC10 #2] Determine whether the result of $(-60) \\div (-12)$ is positive ($+$) or negative ($-$) without calculation.", "$+$")
add_cc(97, "short_answer", "[CC10 #3] Determine whether the result of $\\frac{(-18)}{(+3)}$ is positive ($+$) or negative ($-$) without calculation.", "$-$")
add_cc(97, "short_answer", "[CC10 #4] Determine whether the result of $\\frac{(+28)}{(-4)}$ is positive ($+$) or negative ($-$) without calculation.", "$-$")
add_cc(97, "short_answer", "[CC10 #5] The quotient of two numbers with the same sign is always a ____ number.", "positive")
add_cc(97, "short_answer", "[CC10 #6] The quotient of two numbers with different signs is always a ____ number.", "negative")

# ==================== 02.03 Consolidation (1 - 7) ====================
N = "02.03 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 76, "Consolidation", "short_answer",
       "[C1 #1] An amount deposited in a bank is represented by a *positive / negative* number while an amount withdrawn from the bank is represented by a *positive / negative* number.",
       "positive, negative")
cb.add(K, N, 2, 76, "Consolidation", "short_answer",
       "[C1 #2] Hugo and Amy start a debate. Hugo says '$-5$ is greater than $-3$ because $+5$ is greater than $+3$'. Amy says '$-3$ is greater than $-5$'.\n"
       "(a) Mark $-5$ and $-3$ on the following number line.\n"
       "(b) Circle the answer.\n"
       "$\\because -5$ is on the *left / right* of $-3$.\n"
       "$\\therefore -3$ ($<$ / $>$) $-5$\n"
       "(c) Who is wrong?",
       "(a) （数轴作图题，答案页略）\n(b) left, $>$\n(c) Hugo",
       figure="c1_q2_debate.png")
attach_subq_figures(cb.items[-1], {1: "c1_q2_nl.png"})

cb.add(K, N, 3, 76, "Consolidation", "short_answer",
       "[C1 #3]\n"
       "(a) What is the greatest negative integer?\n"
       "(b) What is the smallest non-negative integer?",
       "(a) $-1$\n(b) $0$")
cb.add(K, N, 4, 90, "Consolidation", "short_answer",
       "[C2 #1] All combinations for the addition and subtraction of two directed numbers are listed below. Calculate each of the following expressions.\n"
       "(a) $(+12) + (+15)$\n"
       "(b) $(+13) + (-16)$\n"
       "(c) $(+14) - (+17)$\n"
       "(d) $(+15) - (-18)$\n"
       "(e) $(-16) + (+19)$\n"
       "(f) $(-17) + (-20)$\n"
       "(g) $(-18) - (+21)$\n"
       "(h) $(-19) - (-22)$",
       "(a) $27$\n(b) $-3$\n(c) $-3$\n(d) $33$\n(e) $3$\n(f) $-37$\n(g) $-39$\n(h) $3$")
cb.add(K, N, 5, 100, "Consolidation", "short_answer",
       "[C3 #1(a)] Calculate each of the following expressions.\n"
       "(i) $-12 \\times 5 \\times 8$\n"
       "(ii) $(-12 \\times 5) \\times 8$\n"
       "(iii) $-12 \\times (5 \\times 8)$",
       "(i) $-480$  (ii) $-480$  (iii) $-480$")
cb.add(K, N, 6, 100, "Consolidation", "short_answer",
       "[C3 #1(b)] Calculate each of the following expressions.\n"
       "(i) $160 \\div 20 \\div (-4)$\n"
       "(ii) $(160 \\div 20) \\div (-4)$\n"
       "(iii) $160 \\div [20 \\div (-4)]$",
       "(i) $-2$  (ii) $-2$  (iii) $-32$")
cb.add(K, N, 7, 100, "Consolidation", "short_answer",
       "[C3 #1(c)] Calculate each of the following expressions.\n"
       "(i) $-160 \\div 20 \\times 4$\n"
       "(ii) $(-160 \\div 20) \\times 4$\n"
       "(iii) $-160 \\div (20 \\times 4)$",
       "(i) $-32$  (ii) $-32$  (iii) $-2$")

# ==================== 02.04 Exercise 2.1 (1 - 21) ====================
N = "02.04 Exercise 2.1"
K = "ex2_1"
cb.add(K, N, 1, 77, "Warm-up", "short_answer",
       "Classify the following numbers into positive numbers and negative numbers.\n"
       "$+3, -2, -3.2, +2.4, -\\frac{3}{4}, +2\\frac{1}{5}$",
       "Positive numbers: $+3, +2.4, +2\\frac{1}{5}$\nNegative numbers: $-2, -3.2, -\\frac{3}{4}$")
cb.add(K, N, 2, 77, "Warm-up", "short_answer",
       "Write down the opposite number of each of the following directed numbers.\n"
       "(a) $+3$\n(b) $-8$\n(c) $+6.5$\n(d) $+\\frac{3}{4}$\n(e) $-\\frac{7}{3}$",
       "(a) $-3$\n(b) $+8$\n(c) $-6.5$\n(d) $-\\frac{3}{4}$\n(e) $+\\frac{7}{3}$")
cb.add(K, N, 3, 77, "Level 1", "short_answer",
       "$+1^{\\circ}\\text{C}$ represents an increase of $1^{\\circ}\\text{C}$ and $-1^{\\circ}\\text{C}$ represents a decrease of $1^{\\circ}\\text{C}$. Use directed numbers to represent the following situations.\n"
       "(a) An increase of $5^{\\circ}\\text{C}$\n"
       "(b) A decrease of $8^{\\circ}\\text{C}$",
       "(a) $+5^{\\circ}\\text{C}$\n(b) $-8^{\\circ}\\text{C}$")
cb.add(K, N, 4, 77, "Level 1", "short_answer",
       "$+\\$5$ represents a gain of $\\$5$. Use directed numbers to represent the following situations.\n"
       "(a) A gain of $\\$8$\n"
       "(b) A loss of $\\$10$",
       "(a) $+\\$8$\n(b) $-\\$10$")
cb.add(K, N, 5, 77, "Level 1", "short_answer",
       "$-6$ represents $6$ people leaving a room. Use directed numbers to represent the following situations.\n"
       "(a) $8$ people leaving the room\n"
       "(b) $12$ people entering the room",
       "(a) $-8$\n(b) $+12$")
cb.add(K, N, 6, 77, "Level 1", "short_answer",
       "Andy uses a positive number to represent that a person travels to the east. Use directed numbers to represent the following situations.\n"
       "(a) The person travels to the east for $3\\text{ m}$.\n"
       "(b) The person travels to the west for $5\\text{ m}$.",
       "(a) $+3\\text{ m}$\n(b) $-5\\text{ m}$")
cb.add(K, N, 7, 77, "Level 1", "short_answer",
       "Find the directed numbers represented by $A, B$ and $C$ on the number line below.",
       "$A = +2, B = -1, C = -5$", figure="ex2_1_q07.png")
cb.add(K, N, 8, 77, "Level 1", "short_answer",
       "Find the directed numbers represented by $P, Q$ and $R$ on the number line below.",
       "$P = +4, Q = -2, R = -6$", figure="ex2_1_q08.png")
cb.add(K, N, 9, 78, "Level 1", "short_answer",
       "Find the directed numbers represented by $A, B, C$ and $D$ on the number line below.",
       "$A = -3.5, B = -0.5, C = +2.5, D = +3$", figure="ex2_1_q09.png")
cb.add(K, N, 10, 78, "Level 1", "short_answer",
       "Mark the numbers $+3, -3, -5$ on the number line below.",
       "（数轴作图题，答案页略）", figure="ex2_1_q10.png")
cb.add(K, N, 11, 78, "Level 1", "short_answer",
       "Mark the numbers $+4, -2, -8$ on the number line below.",
       "（数轴作图题，答案页略）", figure="ex2_1_q11.png")
cb.add(K, N, 12, 78, "Level 1", "short_answer",
       "Mark the numbers $-2, -2.5, +1.5$ on the number line below.",
       "（数轴作图题，答案页略）", figure="ex2_1_q12.png")
cb.add(K, N, 13, 78, "Level 1", "short_answer",
       "By comparing each of the following pairs of numbers on the number line, fill in the blank with the symbol '$>$' or '$<$'.\n"
       "(a) $0 \\quad \\text{____} \\quad +2$\n"
       "(b) $-3 \\quad \\text{____} \\quad 0$\n"
       "(c) $+5 \\quad \\text{____} \\quad -8$\n"
       "(d) $-6 \\quad \\text{____} \\quad -2$",
       "(a) $<$\n(b) $<$\n(c) $>$\n(d) $<$")
cb.add(K, N, 14, 78, "Level 1", "short_answer",
       "By comparing each of the following pairs of numbers on the number line, fill in the blank with the symbol '$>$' or '$<$'.\n"
       "(a) $+3.8 \\quad \\text{____} \\quad -5.2$\n"
       "(b) $-8.3 \\quad \\text{____} \\quad -4.6$\n"
       "(c) $+\\frac{2}{5} \\quad \\text{____} \\quad -\\frac{4}{5}$\n"
       "(d) $-\\frac{2}{7} \\quad \\text{____} \\quad -\\frac{5}{7}$",
       "(a) $>$\n(b) $<$\n(c) $>$\n(d) $>$")
cb.add(K, N, 15, 78, "Level 1", "short_answer",
       "(a) Arrange $-4, +6, 0, +3$ and $-2$ in ascending order using the symbol '$<$'.\n"
       "(b) Arrange $-8, +2, +4, 0$ and $-6$ in descending order using the symbol '$>$'.",
       "(a) $-4 < -2 < 0 < +3 < +6$\n(b) $+4 > +2 > 0 > -6 > -8$")
cb.add(K, N, 16, 78, "Level 1", "short_answer",
       "(a) Arrange $+1, -3, +4, -3\\frac{4}{5}$ and $-2$ in ascending order using the symbol '$<$'.\n"
       "(b) Arrange $+2\\frac{3}{7}, -3\\frac{6}{7}, +3, +2$ and $-3$ in descending order using the symbol '$>$'.",
       "(a) $-3\\frac{4}{5} < -3 < -2 < +1 < +4$\n(b) $+3 > +2\\frac{3}{7} > +2 > -3 > -3\\frac{6}{7}$")
cb.add(K, N, 17, 78, "Level 2", "short_answer",
       "Arrange $-4.2, -2.8, +3, -3\\frac{2}{5}$ and $+2\\frac{1}{5}$ in ascending order using the symbol '$<$'.",
       "$-4.2 < -3\\frac{2}{5} < -2.8 < +2\\frac{1}{5} < +3$")
cb.add(K, N, 18, 78, "Level 2", "short_answer",
       "Arrange $-3.8, +1.2, +2\\frac{3}{8}, -3, -1\\frac{1}{8}$ and $-2\\frac{5}{8}$ in descending order using the symbol '$>$'.",
       "$+2\\frac{3}{8} > +1.2 > -1\\frac{1}{8} > -2\\frac{5}{8} > -3 > -3.8$")
cb.add(K, N, 19, 79, "Level 2", "short_answer",
       "$+\\$130$ represents a profit of $\\$130$ and $-\\$100$ represents a loss of $\\$100$.\n"
       "(a) Use directed numbers to represent the following situations.\n"
       "(i) A profit of $\\$120$  (ii) A loss of $\\$150$\n"
       "(b) Write down the meaning of each of the following directed numbers.\n"
       "(i) $+\\$200$  (ii) $-\\$180$",
       "(a) (i) $+\\$120$  (ii) $-\\$150$\n(b) (i) A profit of $\\$200$  (ii) A loss of $\\$180$")
cb.add(K, N, 20, 79, "Level 2", "short_answer",
       "$+1\\text{ kg}$ represents an increase of $1\\text{ kg}$ and $-1\\text{ kg}$ represents a decrease of $1\\text{ kg}$. The following table shows the changes in weights of five girls from January to June.\n"
       "(a) Which girls lose weight from January to June?\n"
       "(b) Who loses the greatest amount of weight?",
       "(a) Amy, Betty and Emily\n(b) Emily", figure="ex2_1_q20.png")
cb.add(K, N, 21, 79, "Level 2", "short_answer",
       "Five people participate in the game Monopoly. Each player has the same amount of money at the beginning of the game. $+\\$1$ represents an increase of $\\$1$ and $-\\$1$ represents a decrease of $\\$1$. The following table shows the changes in their balances after playing the game for a period of time.\n"
       "(a) Arrange the changes in balances of all players in ascending order using the symbol '$<$'.\n"
       "(b) Who has the greatest balance?\n"
       "(c) The player with the second lowest balance is in the 'jail'. Who is in the 'jail'?",
       "(a) $-\\$50 < -\\$30 < -\\$10 < +\\$15 < +\\$40$\n(b) Billy\n(c) Calvin", figure="ex2_1_q21.png")

# ==================== 02.05 Exercise 2.2 (1 - 29) ====================
N = "02.05 Exercise 2.2"
K = "ex2_2"
cb.add(K, N, 1, 91, "Warm-up", "short_answer",
       "In each of the following, find the answer by using the number line.\n"
       "(a) $(+3) + (+5)$\n"
       "(b) $(-5) + (+7)$\n"
       "(c) $(+8) - (+6)$\n"
       "(d) $(-5) - (+7)$",
       "(a) $+8$\n(b) $+2$\n(c) $+2$\n(d) $-12$")
attach_subq_figures(cb.items[-1], {
    1: "ex2_2_q01a.png",
    2: "ex2_2_q01b.png",
    3: "ex2_2_q01c.png",
    4: "ex2_2_q01d.png",
})

cb.add(K, N, 2, 91, "Warm-up", "short_answer",
       "In each of the following, write down the expression obtained by removing the brackets.\n"
       "(a) $(+4) - (+9)$\n"
       "(b) $(-6) - (+5)$\n"
       "(c) $(-7) + (+8)$\n"
       "(d) $(+8) + (-9)$",
       "(a) $4 - 9$\n(b) $-6 - 5$\n(c) $-7 + 8$\n(d) $8 - 9$")
cb.add(K, N, 3, 91, "Warm-up", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $-6 + 3$\n(b) $4 - 8$\n(c) $-3 - 5$\n(d) $-2 + 7$",
       "(a) $-3$\n(b) $-4$\n(c) $-8$\n(d) $5$")
cb.add(K, N, 4, 91, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+3) + (+14)$\n(b) $(+17) + (+6)$\n(c) $(+18) + (+23)$",
       "(a) $17$\n(b) $23$\n(c) $41$")
cb.add(K, N, 5, 91, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+23) + (-4)$\n(b) $(+7) + (-25)$\n(c) $(+12) + (-39)$",
       "(a) $19$\n(b) $-18$\n(c) $-27$")
cb.add(K, N, 6, 91, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(-9) + (+35)$\n(b) $(-34) + (+7)$\n(c) $(-36) + (+24)$",
       "(a) $26$\n(b) $-27$\n(c) $-12$")
cb.add(K, N, 7, 91, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(-8) + (-45)$\n(b) $(-46) + (-9)$\n(c) $(-45) + (-57)$",
       "(a) $-53$\n(b) $-55$\n(c) $-102$")
cb.add(K, N, 8, 91, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+5) - (-16)$\n(b) $(+14) - (-9)$\n(c) $(+28) - (-17)$",
       "(a) $21$\n(b) $23$\n(c) $45$")
cb.add(K, N, 9, 91, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+25) - (+9)$\n(b) $(+6) - (+28)$\n(c) $(+34) - (+17)$",
       "(a) $16$\n(b) $-22$\n(c) $17$")
cb.add(K, N, 10, 91, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(-49) - (+4)$\n(b) $(-6) - (+42)$\n(c) $(-27) - (+34)$",
       "(a) $-53$\n(b) $-48$\n(c) $-61$")
cb.add(K, N, 11, 91, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(-52) - (-5)$\n(b) $(-5) - (-59)$\n(c) $(-41) - (-56)$",
       "(a) $-47$\n(b) $54$\n(c) $15$")
cb.add(K, N, 12, 92, "Level 1", "short_answer",
       "Mandy has $+\\$50$ in her credit card account. If Mandy uses her credit card to pay for a book of $\\$75$, what is the balance of her credit card account?",
       "$-\\$25$")
cb.add(K, N, 13, 92, "Level 1", "short_answer",
       "In a shooting game, Sam hit two targets marked with $-35$ points and $-68$ points respectively. Find the total points that Sam got.",
       "$-103$ points")
cb.add(K, N, 14, 92, "Level 1", "short_answer",
       "A number is more than $-85$ by $37$. Find the number.",
       "$-48$")
cb.add(K, N, 15, 92, "Level 1", "short_answer",
       "Tom uses directed numbers to represent the heights of his classmates. For example, $+3\\text{ cm}$ represents a height $3\\text{ cm}$ taller than Tom. Ken is $12\\text{ cm}$ taller than Tom. Mary is $15\\text{ cm}$ shorter than Ken. Use a directed number to represent Mary's height.",
       "$-3\\text{ cm}$")
cb.add(K, N, 16, 92, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+2.8) + (+5.1)$\n(b) $(-6.4) + (+4.5)$\n(c) $(-5.4) + (-7.2)$",
       "(a) $7.9$\n(b) $-1.9$\n(c) $-12.6$")
cb.add(K, N, 17, 92, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+6.8) - (+2.9)$\n(b) $(-1.9) - (-8.7)$\n(c) $(+3.5) - (+5.3)$",
       "(a) $3.9$\n(b) $6.8$\n(c) $-1.8$")
cb.add(K, N, 18, 92, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+9) + (+16) + (-14)$\n"
       "(b) $(+5) + (-18) + (+17)$\n"
       "(c) $(-4) + (+12) + (-5)$",
       "(a) $11$\n(b) $4$\n(c) $3$")
cb.add(K, N, 19, 92, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(-8) + (-13) + (+4.4)$\n"
       "(b) $(+9.2) + (-17) + (-14.3)$\n"
       "(c) $(-1.3) + (-12.7) + (-15.9)$",
       "(a) $-16.6$\n(b) $-22.1$\n(c) $-29.9$")
cb.add(K, N, 20, 92, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+14) - (+6) - (+15)$\n"
       "(b) $(+16) - (-5) - (+18)$\n"
       "(c) $(-7) - (+15) - (-12)$",
       "(a) $-7$\n(b) $3$\n(c) $-10$")
cb.add(K, N, 21, 92, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(-7.2) - (-16.4) - (+5.3)$\n"
       "(b) $(+6.2) - (+14.7) - (-18.3)$\n"
       "(c) $(-13.4) - (-4.2) - (-12.6)$",
       "(a) $3.9$\n(b) $9.8$\n(c) $3.4$")
cb.add(K, N, 22, 92, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(-13.2) + (-8.5) - (-7.6)$\n"
       "(b) $(-16.5) - (-5.8) + (-6.3)$\n"
       "(c) $(-7.4) + (-15.3) - (-18.2)$",
       "(a) $-14.1$\n(b) $-17$\n(c) $-4.5$")
cb.add(K, N, 23, 92, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+12) - [(-30) + (-24)] + (-36)$\n"
       "(b) $(-24) + \\{(-30) - [(-45) - (+12)]\\}$",
       "(a) $30$\n(b) $3$")
cb.add(K, N, 24, 92, "Level 2", "short_answer",
       "Refer to the Open Problem on p. 2.2. The following table shows the balances of the Octopus cards owned by three students. Answer the following questions by considering the conditions of using Octopus card.\n"
       "(a) Whose Octopus card can be used for transaction?\n"
       "(b) For each student in (a), find the maximum amount that can be spent by his/her Octopus card.\n"
       "(c) Amy, Mike and Tina want to buy a STEM kit of $\\$47$. Who can buy the STEM kit by his/her Octopus card?",
       "(a) Mike's, Tina's\n(b) Mike: $\\$57$, Tina: $\\$55$\n(c) Mike, Tina",
       figure=["ex2_2_q24_tbl.png", "ex2_2_q24_cond.png"])
cb.add(K, N, 25, 93, "Level 2", "short_answer",
       "The air temperature of city $A$ was $-10^{\\circ}\\text{C}$ in the morning. It rose by $6^{\\circ}\\text{C}$ in the afternoon and dropped by $8^{\\circ}\\text{C}$ at night.\n"
       "(a) Find the air temperature of city $A$ at night.\n"
       "(b) The air temperature of city $B$ was $-12^{\\circ}\\text{C}$ in the morning. It rose by $10^{\\circ}\\text{C}$ in the afternoon and dropped by $15^{\\circ}\\text{C}$ at night. Peter claims that city $B$ has a higher air temperature than city $A$ at night. Do you agree? Explain your answer.",
       "(a) $-12^{\\circ}\\text{C}$\n(b) No")
cb.add(K, N, 26, 93, "Level 2", "short_answer",
       "A company uses a negative number to represent a loss. The incomes of the company in 2018, 2019 and 2020 are as follows.\n"
       "(a) Find the overall income of the company from 2018 to 2020.\n"
       "(b) Someone claims that if the income of the company in 2021 is less than $-\\$19\\,000$, the overall income from 2018 to 2021 will become positive. Do you agree? Explain your answer.",
       "(a) $+\\$19\\,000$\n(b) No", figure="ex2_2_q26.png")
cb.add(K, N, 27, 93, "Level 2", "short_answer",
       "In a game, there are some cards and each of them is marked with a directed number. Both Adrian and Billy draw three cards. The table below shows the results.\n"
       "(a) Find the sums of the three numbers drawn by Adrian and Billy respectively.\n"
       "(b) To win the game, the player has to get the largest difference between any two of the three numbers drawn. Who is the winner? Explain your answer.",
       "(a) Adrian: $40$, Billy: $-46$\n(b) Billy", figure="ex2_2_q27.png")
cb.add(K, N, 28, 93, "Challenging", "short_answer",
       "Amy and Billy walk from the same starting point. Amy first walks $6\\text{ m}$ due north, then $8\\text{ m}$ due south and $5\\text{ m}$ due north again. Billy walks $8\\text{ m}$ due north, and then walks $10\\text{ m}$ due south. $-2\\text{ m}$ represents $2\\text{ m}$ due south from starting point.\n"
       "(a) Use a directed number to represent Amy's final position.\n"
       "(b) Billy claims that he is due north of Amy eventually. Do you agree? Explain your answer.",
       "(a) $+3\\text{ m}$\n(b) No")
cb.add(K, N, 29, 93, "Challenging", "short_answer",
       "A library uses directed numbers to represent the return dates of borrowed books. For example, $+1$ represents returning a book $1$ day before the due date.\n"
       "(a) What is the meaning of a record of $-2$?\n"
       "(b) Book $A$ is returned today and the record of book $A$ is $+5$. If the due date of book $A$ is 16th March, what date is today?\n"
       "(c) If Gary returns a book on 16th May, the record of the book is $-45$. Now, Gary plans to return the book $10$ days before the due date, on what date should he return the book?",
       "(a) Returning a book $2$ days after the due date\n(b) 11th March\n(c) 22nd March")

# ==================== 02.06 Exercise 2.3 (1 - 32) ====================
N = "02.06 Exercise 2.3"
K = "ex2_3"
cb.add(K, N, 1, 101, "Warm-up", "short_answer",
       "Fill in the blanks.\n"
       "(a) $(+12) \\times (+6) = \\text{____}(\\text{____} \\times \\text{____})$\n"
       "(b) $(+3) \\times (-15) = \\text{____}(\\text{____} \\times \\text{____})$\n"
       "(c) $(-4) \\times (+27) = \\text{____}(\\text{____} \\times \\text{____})$\n"
       "(d) $(-16) \\times (-18) = \\text{____}(\\text{____} \\times \\text{____})$",
       "(a) $+(12 \\times 6)$\n(b) $-(3 \\times 15)$\n(c) $-(4 \\times 27)$\n(d) $+(16 \\times 18)$")
cb.add(K, N, 2, 101, "Warm-up", "short_answer",
       "Fill in the blanks.\n"
       "(a) $(+18) \\div (+3) = \\text{____}(\\text{____} \\div \\text{____})$\n"
       "(b) $(+24) \\div (-6) = \\text{____}(\\text{____} \\div \\text{____})$\n"
       "(c) $(-21) \\div (+7) = \\text{____}(\\text{____} \\div \\text{____})$\n"
       "(d) $(-5) \\div (-35) = \\text{____}(\\text{____} \\div \\text{____})$",
       "(a) $+(18 \\div 3)$\n(b) $-(24 \\div 6)$\n(c) $-(21 \\div 7)$\n(d) $+(5 \\div 35)$")
cb.add(K, N, 3, 101, "Warm-up", "short_answer",
       "Fill in the blanks.\n"
       "(a) $\\frac{(+10)}{(+2)} = \\text{____}\\left(\\frac{\\square}{\\square}\\right)$\n"
       "(b) $\\frac{(+4)}{(-16)} = \\text{____}\\left(\\frac{\\square}{\\square}\\right)$\n"
       "(c) $\\frac{(-24)}{(+3)} = \\text{____}\\left(\\frac{\\square}{\\square}\\right)$\n"
       "(d) $\\frac{(-39)}{(-13)} = \\text{____}\\left(\\frac{\\square}{\\square}\\right)$",
       "(a) $+\\left(\\frac{10}{2}\\right)$\n(b) $-\\left(\\frac{4}{16}\\right)$\n(c) $-\\left(\\frac{24}{3}\\right)$\n(d) $+\\left(\\frac{39}{13}\\right)$")
cb.add(K, N, 4, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+6) \\times (-7)$\n(b) $(-12) \\times (+9)$\n(c) $(-7) \\times (-14)$",
       "(a) $-42$\n(b) $-108$\n(c) $98$")
cb.add(K, N, 5, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+8) \\times 0$\n(b) $(+19) \\times (-1)$\n(c) $(-1) \\times (-1)$",
       "(a) $0$\n(b) $-19$\n(c) $1$")
cb.add(K, N, 6, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+26) \\div (-2)$\n(b) $(-12) \\div (+3)$\n(c) $(-18) \\div (-2)$",
       "(a) $-13$\n(b) $-4$\n(c) $9$")
cb.add(K, N, 7, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\frac{(+22)}{(+11)}$\n(b) $\\frac{(-32)}{(+8)}$\n(c) $\\frac{(-42)}{(-7)}$",
       "(a) $2$\n(b) $-4$\n(c) $6$")
cb.add(K, N, 8, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+3) \\times (+4) \\times (+5)$\n"
       "(b) $(+12) \\times (-4) \\times (+2)$\n"
       "(c) $(-1) \\times (-15) \\times (-10)$",
       "(a) $60$\n(b) $-96$\n(c) $-150$")
cb.add(K, N, 9, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+12) \\div (+2) \\div (-3)$\n"
       "(b) $(-36) \\div (+3) \\div (-4)$\n"
       "(c) $(-48) \\div (-4) \\div (+6)$",
       "(a) $-2$\n(b) $3$\n(c) $2$")
cb.add(K, N, 10, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $12 \\div (-3) \\times 2$\n"
       "(b) $14 \\times (-4) \\div 8$\n"
       "(c) $(-14) \\times 8 \\div (-4)$",
       "(a) $-8$\n(b) $-7$\n(c) $28$")
cb.add(K, N, 11, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $12 + (-5) \\times 2$\n"
       "(b) $7 \\times (-2) - (-16)$\n"
       "(c) $(-5) \\times (-8) - 28$",
       "(a) $2$\n(b) $2$\n(c) $12$")
cb.add(K, N, 12, 101, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $5 + (-12) \\div 4$\n"
       "(b) $9 - (-38) \\div 2$\n"
       "(c) $-17 - (-48) \\div 6$",
       "(a) $2$\n(b) $28$\n(c) $-9$")
cb.add(K, N, 13, 101, "Level 1", "short_answer", "A number is $8$ times $-38$. Find the number.", "$-304$")
cb.add(K, N, 14, 101, "Level 1", "short_answer", "A number is one-fifth of $-45$. Find the number.", "$-9$")
cb.add(K, N, 15, 102, "Level 1", "short_answer",
       "The temperature inside a container drops $2^{\\circ}\\text{C}$ for every minute. At 9 a.m., the temperature inside the container is $16^{\\circ}\\text{C}$. What is the temperature inside the container at 9:10 a.m.?",
       "$-4^{\\circ}\\text{C}$")
cb.add(K, N, 16, 102, "Level 1", "short_answer",
       "The balance of Janice's Octopus card is $\\$24$. Janice pays for $3$ bottles of juice by her Octopus card. If the balance of her Octopus card becomes $-\\$12$, find the price of each bottle of juice.",
       "$\\$12$")
cb.add(K, N, 17, 102, "Level 1", "short_answer",
       "In a *lucky draw*, Ken draws two balls numbered $16$ and one ball numbered $-2$. A prize is given if the average value of the three numbers drawn is greater than $10$. Can Ken win the prize? Explain your answer.",
       "No", figure="ex2_3_q17.png")
cb.add(K, N, 18, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+5) \\times (-6) \\times (+2.2)$\n"
       "(b) $(-5)(+7)(-8)$\n"
       "(c) $(-6)(-4.5)(+3)$",
       "(a) $-66$\n(b) $280$\n(c) $81$")
cb.add(K, N, 19, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+18) \\div (+1.5) \\div (-3)$\n"
       "(b) $(+34) \\div (-3.4) \\div (-2)$\n"
       "(c) $(-13.5) \\div (-3) \\div (+1.5)$",
       "(a) $-4$\n(b) $5$\n(c) $3$")
cb.add(K, N, 20, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $9 \\div \\left(-\\frac{3}{2}\\right) \\times 8$\n"
       "(b) $(-16) \\div (-5) \\times \\left(3\\frac{3}{4}\\right)$\n"
       "(c) $(-7) \\div \\left(-\\frac{1}{6}\\right) \\times \\left(-\\frac{3}{2}\\right)$",
       "(a) $-48$\n(b) $12$\n(c) $-63$")
cb.add(K, N, 21, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\frac{(6)(-8)}{12}$\n"
       "(b) $\\frac{(-36)}{(-16)(-9)}$",
       "(a) $-4$\n(b) $-\\frac{1}{4}$")
cb.add(K, N, 22, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\frac{42 + (-18)}{(-4)}$\n"
       "(b) $\\frac{(-70)}{(-32) - (-18)}$",
       "(a) $-6$\n(b) $5$")
cb.add(K, N, 23, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\frac{(+46) + (-14)}{(-6) - (+10)}$\n"
       "(b) $\\frac{(-29) + (-25)}{(+15) - (-12)}$",
       "(a) $-2$\n(b) $-2$")
cb.add(K, N, 24, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\frac{(-80) + (-8)(-4)}{(+12)}$\n"
       "(b) $\\frac{(-16)(+4) - (-14)}{(-25)}$",
       "(a) $-4$\n(b) $2$")
cb.add(K, N, 25, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $[(-15) + 21] \\times (-9)$\n"
       "(b) $(-33) \\div [2 - (-9)]$",
       "(a) $-54$\n(b) $-3$")
cb.add(K, N, 26, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $-(-14) \\times [12 + (-8)] \\div (-8)$\n"
       "(b) $[14 + (-8)] \\times \\{-[12 + (-8)]\\}$",
       "(a) $-7$\n(b) $-24$")
cb.add(K, N, 27, 102, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $[(-30) + 12] \\times [(-15) \\div (-2.5)]$\n"
       "(b) $[(-36) - (-15)] \\div \\left[\\left(-\\frac{3}{2}\\right) - (+18)\\right]$",
       "(a) $-108$\n(b) $\\frac{14}{13}$")
cb.add(K, N, 28, 103, "Level 2", "short_answer",
       "Tom threw a dice five times and the outcomes were $2, 4, 1, 1$ and $3$.\n"
       "(a) Which of them are prime numbers?\n"
       "(b) $8$ points are given for a prime number and $-5$ points are given for a *non-prime number*. Find the total point(s) given to Tom.",
       "(a) $2, 3$\n(b) $1$ point")
cb.add(K, N, 29, 103, "Level 2", "short_answer",
       "In a quiz, each correct answer carries $5$ marks and each wrong answer carries $-3$ marks. There are $20$ questions in the quiz and each question has one answer.\n"
       "(a) Find the highest and lowest possible scores in the quiz.\n"
       "(b) Jason answered all the questions and got $9$ correct answers. Find his score.",
       "(a) Highest: $100$ marks, lowest: $-60$ marks\n(b) $12$ marks")
cb.add(K, N, 30, 103, "Level 2", "short_answer",
       "In 2020, a company lost $\\$600$ each month for $5$ months and gained $\\$800$ each month for the rest of months. If $-\\$100$ represents a loss of $\\$100$, find the overall gain or loss in 2020.",
       "Overall gain $= \\$2600$")
cb.add(K, N, 31, 103, "Level 2", "short_answer",
       "According to mountain climate, the air temperature decreases by $1^{\\circ}\\text{C}$ for every increase in altitude of $150\\text{ m}$. A campsite is at an altitude of $200\\text{ m}$ and the air temperature is $5^{\\circ}\\text{C}$. If the air temperature at the peak of a mountain near the campsite is $-2^{\\circ}\\text{C}$, find the height of the mountain.",
       "$1250\\text{ m}$")
cb.add(K, N, 32, 103, "Challenging", "short_answer",
       "In a shooting game, there are $10$ red soldiers and $10$ blue soldiers. All soldiers are placed on a moving track.\n"
       "The points for each shot are shown below:\n"
       "$10$ points for hitting a blue soldier\n"
       "$-5$ points for hitting a red soldier\n"
       "$-10$ points for a missed shot\n"
       "(a) If Ken takes $6$ shots, find his highest possible score.\n"
       "(b) Mary takes $10$ shots and hits $8$ soldiers. Is it possible that Mary's score is $45$ points? Explain your answer.",
       "(a) $60$ points\n(b) Yes", figure="ex2_3_q32.png")

# ==================== 02.07 Chapter Quiz (1 - 11) ====================
N = "02.07 Chapter Quiz"
K = "ch2_quiz"
cb.add(K, N, 1, 104, "True-or-false", "single_choice", "$(-6)(+8) = -6 + 8$", "False", options=["True", "False"], correct=2)
cb.add(K, N, 2, 104, "True-or-false", "single_choice", "$-9 > -4$", "False", options=["True", "False"], correct=2)
cb.add(K, N, 3, 104, "True-or-false", "single_choice", "The smallest non-negative number is $1$.", "False", options=["True", "False"], correct=2)
cb.add(K, N, 4, 104, "True-or-false", "single_choice", "On a number line, $-15$ is on the left of $+3$.", "True", options=["True", "False"], correct=1)
cb.add(K, N, 5, 104, "Multiple-choice", "single_choice",
       "Which of the following does NOT give a result of $-12$?",
       "D", options=["$-16 + 4$", "$-9 - 3$", "$(-3)(+4)$", "$(-6)(-2)$"], correct=4)
cb.add(K, N, 6, 104, "Multiple-choice", "single_choice",
       "Which of the following does NOT have the same result as $(-5) - (+3)$?",
       "B", options=["$(-5) + (-3)$", "$-(5 - 3)$", "$(-3) - (+5)$", "$(-3) + (-5)$"], correct=2)
cb.add(K, N, 7, 104, "Multiple-choice", "single_choice",
       "How many integers are there between $-4.7$ and $3.8$?",
       "A", options=["$8$", "$9$", "$10$", "$11$"], correct=1)
cb.add(K, N, 8, 104, "Multiple-choice", "single_choice",
       "Refer to the number line below. Which of the following numbers is a possible value of $A$?",
       "C", options=["$-2.4$", "$-2.7$", "$-3.3$", "$-3.9$"], correct=3, figure="quiz2_q08.png")
cb.add(K, N, 9, 105, "Conventional", "short_answer",
       "Calculate each of the following expressions. (6 marks)\n"
       "(a) $\\frac{(+3)(-8)}{(-6)}$\n"
       "(b) $\\frac{-24}{(+2) - (-6)}$\n"
       "(c) $(-8) - [(-15) + (-4.5)(-3)]$",
       "(a) $4$\n(b) $-3$\n(c) $-6.5$")
cb.add(K, N, 10, 105, "Conventional", "short_answer",
       "$-\\frac{7}{2}, +1, +\\frac{3}{2}, -1$ and $0$ are arranged on a horizontal number line.\n"
       "(a) Which of them lies at the rightmost position?\n"
       "(b) Which of them lies on the left of $-1$?\n"
       "(c) Write down all integer(s) that lie(s) between $-\\frac{7}{2}$ and $-1$ (excluding $-1$). (6 marks)",
       "(a) $+\\frac{3}{2}$\n(b) $-\\frac{7}{2}$\n(c) $-3, -2$")
cb.add(K, N, 11, 105, "Conventional", "short_answer",
       "The air temperatures of cities $A, B, C, D$ and $E$ at midnight on a certain day are as follows:\n"
       "(a) Which two cities have the greatest difference in air temperature? Explain your answer.\n"
       "(b) (i) Find the average air temperature of the five cities.\n"
       "(ii) The air temperature of city $F$ at midnight on that day is $12^{\\circ}\\text{C}$. Using the result of (b)(i), find the average air temperature of cities $A$ to $F$. (8 marks)",
       "(a) $A$ and $C$\n(b) (i) $5.4^{\\circ}\\text{C}$  (ii) $6.5^{\\circ}\\text{C}$", figure="quiz2_q11.png")

# ==================== 02.08 Revision Exercise 2 (1 - 43) ====================
N = "02.08 Revision Exercise 2"
K = "rev2"
cb.add(K, N, 1, 106, "Level 1", "short_answer",
       "Write down the numbers represented by $A, B, C$ and $D$ on the number line below.",
       "$A = -10, B = -6, C = -2, D = +4$", figure="rev2_q01.png")
cb.add(K, N, 2, 106, "Level 1", "short_answer",
       "Mark the numbers $-2.8, +2.6, -1.4, +1.4$ on the number line below.",
       "（数轴作图题，答案页略）", figure="rev2_q02.png")
cb.add(K, N, 3, 106, "Level 1", "short_answer",
       "Arrange the following numbers in ascending order using the symbol '$<$'.\n"
       "$+12.2, -24.3, -18, +16, +20.5$",
       "$-24.3 < -18 < +12.2 < +16 < +20.5$")
cb.add(K, N, 4, 106, "Level 1", "short_answer",
       "Arrange the following numbers in descending order using the symbol '$>$'.\n"
       "$-12\\frac{1}{3}, +18, -24, +21\\frac{1}{4}, -6\\frac{2}{5}$",
       "$+21\\frac{1}{4} > +18 > -6\\frac{2}{5} > -12\\frac{1}{3} > -24$")
cb.add(K, N, 5, 106, "Level 1", "short_answer",
       "$-2$ represents $2$ people leaving a room. Use directed numbers to represent the following situations.\n"
       "(a) $10$ people leaving the room\n"
       "(b) $5$ people entering the room",
       "(a) $-10$\n(b) $+5$")
cb.add(K, N, 6, 106, "Level 1", "short_answer",
       "James uses a positive number to represent an increase in weight (in kg) and a negative number to represent a decrease in weight (in kg). Use suitable numbers to represent the following situations.\n"
       "(a) An increase of $3\\text{ kg}$\n"
       "(b) A decrease of $4\\text{ kg}$\n"
       "(c) No change in weight",
       "(a) $+3\\text{ kg}$\n(b) $-4\\text{ kg}$\n(c) $0\\text{ kg}$")
cb.add(K, N, 7, 106, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+12) + (+18)$\n(b) $(+14) + (-19)$\n(c) $(-12) + (-17)$\n(d) $(-17) + (+10.5)$",
       "(a) $30$\n(b) $-5$\n(c) $-29$\n(d) $-6.5$")
cb.add(K, N, 8, 106, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+11) - (-15)$\n(b) $(+13) - (-20)$\n(c) $(-21) - (-12)$\n(d) $(-22) - (+11.2)$",
       "(a) $26$\n(b) $33$\n(c) $-9$\n(d) $-33.2$")
cb.add(K, N, 9, 107, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+8) + (-12) + (-15)$\n(b) $(-18) + (-16) - (-24)$\n(c) $(-24) - (-18) + (-12)$\n(d) $(+28) + (-30) - (+18)$",
       "(a) $-19$\n(b) $-10$\n(c) $-18$\n(d) $-20$")
cb.add(K, N, 10, 107, "Level 1", "short_answer", "What is the sum of $-25$ and $+52$?", "$27$")
cb.add(K, N, 11, 107, "Level 1", "short_answer", "What is the result of subtracting $-29$ from $+15$?", "$44$")
cb.add(K, N, 12, 107, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+14) \\times (-3)$\n(b) $(-12) \\times (+6)$\n(c) $(-7.5) \\times (-4)$\n(d) $(+5) \\times (-2.4)$",
       "(a) $-42$\n(b) $-72$\n(c) $30$\n(d) $-12$")
cb.add(K, N, 13, 107, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+42) \\div (-14)$\n(b) $(-50) \\div (+12.5)$\n(c) $\\frac{(-56)}{(-14)}$\n(d) $\\frac{(+34)}{(-8.5)}$",
       "(a) $-3$\n(b) $-4$\n(c) $4$\n(d) $-4$")
cb.add(K, N, 14, 107, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+14) \\times (-3) \\times (-3)$\n(b) $(+14) \\div (-3) \\div (-3)$\n(c) $(+14) \\div (-3) \\times (-3)$\n(d) $(+14) \\times (-3) \\div (-3)$",
       "(a) $126$\n(b) $\\frac{14}{9}$\n(c) $14$\n(d) $14$")
cb.add(K, N, 15, 107, "Level 1", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(+45) \\times \\left(-\\frac{2}{9}\\right)$\n"
       "(b) $\\left(+\\frac{5}{6}\\right) \\times (-54)$\n"
       "(c) $(+36) \\div \\left(-\\frac{4}{7}\\right)$\n"
       "(d) $\\left(-\\frac{8}{15}\\right) \\div (-4)$",
       "(a) $-10$\n(b) $-45$\n(c) $-63$\n(d) $\\frac{2}{15}$")
cb.add(K, N, 16, 107, "Level 1", "short_answer", "What is the product of $-12$ and $+15$?", "$-180$")
cb.add(K, N, 17, 107, "Level 1", "short_answer", "What is the quotient of dividing $-84$ by $+21$?", "$-4$")
cb.add(K, N, 18, 107, "Level 2", "short_answer",
       "Arrange the following numbers in ascending order using the symbol '$<$'.\n"
       "$4.4, -5, 5\\frac{1}{2}, -4\\frac{1}{3}, 5, -5.6$",
       "$-5.6 < -5 < -4\\frac{1}{3} < 4.4 < 5 < 5\\frac{1}{2}$")
cb.add(K, N, 19, 107, "Level 2", "short_answer",
       "Arrange the following numbers in descending order using the symbol '$>$'.\n"
       "$4.4, -4.7, 3, -\\frac{4}{5}, \\frac{2}{5}$",
       "$4.4 > 3 > \\frac{2}{5} > -\\frac{4}{5} > -4.7$")
cb.add(K, N, 20, 107, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\frac{(+10)(-21)}{(-14)}$\n"
       "(b) $\\frac{(-48)}{(-6)(-4)}$",
       "(a) $15$\n(b) $-2$")
cb.add(K, N, 21, 107, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\left(+1\\frac{3}{4}\\right) \\times \\left(-\\frac{48}{28}\\right)$\n"
       "(b) $\\left(-\\frac{12}{7}\\right) \\div \\left(-2\\frac{2}{35}\\right)$",
       "(a) $-3$\n(b) $\\frac{5}{6}$")
cb.add(K, N, 22, 108, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $(16)(-4) + (-17)(3)$\n"
       "(b) $(-18)(-5) - (-4)(-16)$",
       "(a) $-115$\n(b) $26$")
cb.add(K, N, 23, 108, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\frac{(-3) + (-7)(6)}{15}$\n"
       "(b) $\\frac{(-17)(5) - (-13)}{(-18)}$",
       "(a) $-3$\n(b) $4$")
cb.add(K, N, 24, 108, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $25 + \\frac{(-54) + (-18)}{(-19) - (-13)}$\n"
       "(b) $(-18) + \\frac{(-29) + (-25)}{15 - (-12)}$",
       "(a) $37$\n(b) $-20$")
cb.add(K, N, 25, 108, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $\\left[(+42.5) + (-8)\\left(\\frac{1}{2}\\right)\\right] \\div \\frac{1}{4}$\n"
       "(b) $\\left\\{\\left(-2\\frac{4}{5}\\right) \\div [(-15) - (-4)]\\right\\} \\times \\frac{5}{3}$",
       "(a) $154$\n(b) $\\frac{14}{33}$")
cb.add(K, N, 26, 108, "Level 2", "short_answer",
       "Calculate each of the following expressions.\n"
       "(a) $[42 + (-8)(5)] \\times 9 - (-13)$\n"
       "(b) $(-36) + [(-15) - (-4) \\div (+2)] - (+18)$",
       "(a) $31$\n(b) $-67$")
cb.add(K, N, 27, 108, "Level 2", "short_answer",
       "$+10$ represents $10\\text{ m}$ to the east of Jack's home. Jack walks $15\\text{ m}$ from his home due west to Albert's home. Then Jack keeps walking $20\\text{ m}$ further to Billy's home. After that, Jack walks $60\\text{ m}$ due east to Calvin's home.\n"
       "(a) Mark the positions of Albert's home, Billy's home and Calvin's home on the number line below.\n"
       "(b) Which two of them have the greatest distance between their homes? Explain your answer.",
       "(a) （数轴作图题，答案页略）\n(b) Billy and Calvin", figure="rev2_q27.png")
cb.add(K, N, 28, 108, "Level 2", "short_answer",
       "In a game, each player draws $10$ balls from a bag. The table below shows the score obtained by the player according to the colours of the balls drawn.\n"
       "(a) Kate draws $2$ yellow balls, $3$ purple balls and $5$ white balls. Find the score of Kate.\n"
       "(b) In Martin's turn, he has drawn $6$ white balls and $2$ blue balls. Is it possible that Martin gets a higher score than Kate? Explain your answer.",
       "(a) $1$ point\n(b) No", figure="rev2_q28.png")
cb.add(K, N, 29, 109, "Level 2", "short_answer",
       "A chemical solution is put inside a freezer which has an initial temperature of $-4^{\\circ}\\text{C}$. The temperature inside the freezer drops by $2^{\\circ}\\text{C}$ every minute. Suppose the temperature inside the freezer and the temperature of the chemical solution are the same.\n"
       "(a) Find the temperature inside the freezer after $10$ minutes.\n"
       "(b) The freezing point of the chemical solution is $-30^{\\circ}\\text{C}$. What is the time required for the chemical solution to freeze after it has been put inside the freezer?",
       "(a) $-24^{\\circ}\\text{C}$\n(b) $13$ minutes")
cb.add(K, N, 30, 109, "Level 2", "short_answer",
       "In a $200\\text{-m}$ race, the *best record* is $25\\text{ s}$. $+2\\text{ s}$ represents $2\\text{ s}$ behind the best record and $-3\\text{ s}$ represents $3\\text{ s}$ ahead of the best record.\n"
       "(a) Terry's result can be represented by $+5\\text{ s}$. What is Terry's finishing time?\n"
       "(b) Later, Ken broke the record and the new best record became $21\\text{ s}$. Suppose that Terry's finishing time is the same as that in (a). Use a directed number to represent Terry's finishing time.",
       "(a) $30\\text{ s}$\n(b) $+9\\text{ s}$")
cb.add(K, N, 31, 109, "Level 2", "short_answer",
       "In a *rock-paper-scissors* game, two players take $10$ moves. In each move, $3$ points are awarded for the winner and $2$ points are deducted for the loser. If it is a draw, both players get $1$ point.\n"
       "(a) Find the lowest possible score of a player in the game.\n"
       "(b) In the game, Calvin has $5$ wins, David has $3$ wins and the remaining moves are draw. Find the score of Calvin.\n"
       "(c) If Calvin wins the first $4$ moves in the game, is it possible that Calvin and David get the same score? Explain your answer.",
       "(a) $-20$ points\n(b) $11$ points\n(c) Yes")
cb.add(K, N, 32, 109, "Level 2", "short_answer",
       "Four directed numbers $a, b, c$ and $d$ are represented by four points $A, B, C$ and $D$ respectively on a number line. The following information are known:\n"
       "I. $B$ is on the right of $A$ and $C$.\n"
       "II. $D$ is between $A$ and $C$.\n"
       "III. $A$ is on the left of $B$ and $C$.\n"
       "(a) Arrange $a, b, c$ and $d$ in ascending order using the symbol '$<$'.\n"
       "(b) If $a = -2, b = +1$ and $c, d$ are both integers, find the values of $c$ and $d$.",
       "(a) $a < d < c < b$\n(b) $c = 0, d = -1$")
cb.add(K, N, 33, 109, "Challenging", "short_answer",
       "(a) Calculate $2 - 4 + 6 - 8$.\n"
       "(b) Calculate $(+2) + (-4) + (+6) + (-8) + (+10) + (-12)$.\n"
       "(c) Calculate $(+2) + (-4) + (+6) + (-8) + (+10) + (-12) + \\cdots + (+2014) + (-2016)$.",
       "(a) $-4$\n(b) $-6$\n(c) $-1008$")
cb.add(K, N, 34, 110, "Multiple-choice", "single_choice",
       "Which of the following is true?", "B",
       options=["$0 < -4 < 6$", "$-6 < 0 < 4$", "$0 < -6 < 4$", "$6 < 0 < -4$"], correct=2)
cb.add(K, N, 35, 110, "Multiple-choice", "single_choice",
       "Arrange the following numbers in ascending order.\n$8, 4.5, -2.5, -8.3$", "C",
       options=["$-2.5 < 4.5 < -8.3 < 8$", "$-2.5 < -8.3 < 4.5 < 8$", "$-8.3 < -2.5 < 4.5 < 8$", "$8 < 4.5 < -2.5 < -8.3$"], correct=3)
cb.add(K, N, 36, 110, "Multiple-choice", "single_choice",
       "Arrange the following numbers in descending order.\n$4\\frac{2}{3}, 3, -2, -3\\frac{1}{3}$", "D",
       options=[
           "$-3\\frac{1}{3} > -2 > 3 > 4\\frac{2}{3}$",
           "$4\\frac{2}{3} > 3 > -3\\frac{1}{3} > -2$",
           "$-2 > -3\\frac{1}{3} > 3 > 4\\frac{2}{3}$",
           "$4\\frac{2}{3} > 3 > -2 > -3\\frac{1}{3}$",
       ], correct=4)
cb.add(K, N, 37, 110, "Multiple-choice", "single_choice",
       "Two directed numbers $P$ and $Q$ are marked on the number line below. (The diagram is not in scale.)\nWhich of the following expressions must give a positive result?", "B",
       options=["$P + Q$", "$P - Q$", "$P \\times Q$", "$P \\div Q$"], correct=2, figure="rev2_q37.png")
cb.add(K, N, 38, 110, "Multiple-choice", "single_choice",
       "Refer to the number line below. $X + Y =$", "A",
       options=["$+1$.", "$-1$.", "$0$.", "$5$."], correct=1, figure="rev2_q38.png")
cb.add(K, N, 39, 110, "Multiple-choice", "single_choice",
       "The number line below shows two directed numbers $A$ and $B$. Which of the following expressions does NOT give a result lying between $A$ and $B$ inclusively?", "D",
       options=["$(-3) + (+5)$", "$(+2) - (+5)$", "$(-4) - (-3)$", "$(+4) - (-3)$"], correct=4, figure="rev2_q39.png")
cb.add(K, N, 40, 110, "Multiple-choice", "single_choice",
       "Which of the following is NOT equal to $-4.5$?", "C",
       options=["$(-3) - (+1.5)$", "$(-3) + (-1.5)$", "$(-3) - (-1.5)$", "$(-3) \\times (+1.5)$"], correct=3)
cb.add(K, N, 41, 110, "Multiple-choice", "single_choice",
       "Evaluate $\\frac{4 - (-4)}{-4}$.", "A",
       options=["$-2$", "$2$", "$4$", "$-4$"], correct=1)
cb.add(K, N, 42, 110, "Multiple-choice", "single_choice",
       "Which of the following expressions gives a positive result?", "A",
       options=["$(-4) - (-7)$", "$(+4) + (-7)$", "$\\frac{-3 - (-5)}{(-2)}$", "$(-3)(-5)(-2)$"], correct=1)
cb.add(K, N, 43, 110, "Multiple-choice", "single_choice",
       "In a quiz of $10$ questions, $3$ marks are awarded for each correct answer and $2$ marks are deducted for each wrong answer. Mary answered all the questions and got $6$ correct answers. Which of the following expressions can calculate her marks in the quiz?", "B",
       options=["$6(3) + 4(2)$", "$6(3) + 4(-2)$", "$6(-3) + 4(2)$", "$3(-6) + 2(4)$"], correct=2)

# ==================== 02.09 Investigation Task (1 - 4) ====================
N = "02.09 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 111, "Investigation Task", "short_answer",
       "John, Mary, Tom and Susan are in Berlin, Hong Kong, Tokyo and Sydney respectively. They want to arrange a $1$-hour online meeting in June. The table below shows the time differences between the cities and Hong Kong.\n"
       "$-1$ represents the local time of that city is $1$ hour behind Hong Kong time and $+1$ represents the local time of city is $1$ hour ahead of Hong Kong time.\n"
       "When Hong Kong time is at noon, what are the local times in those cities?\n"
       "(a) Berlin\n"
       "(b) Tokyo\n"
       "(c) Sydney",
       "(a) 6:00 a.m.\n(b) 1:00 p.m.\n(c) 2:00 p.m.", figure="inv2_q1.png")
cb.add(K, N, 2, 111, "Investigation Task", "short_answer",
       "Suppose that the meeting is held during their office hours (local time 9 a.m. to 6 p.m.). Express the office hours of the cities in Hong Kong time.",
       "Berlin: 3 p.m. to Midnight; Hong Kong: 9 a.m. to 6 p.m.; Tokyo: 8 a.m. to 5 p.m.; Sydney: 7 a.m. to 4 p.m.",
       figure="inv2_q2.png")
cb.add(K, N, 3, 111, "Investigation Task", "short_answer",
       "Refer to Q2. Is there any time session (Hong Kong time) overlapped among the office hours in Berlin, Hong Kong, Tokyo and Sydney? If there is, write down the time session.",
       "Yes, 3 p.m. to 4 p.m.")
cb.add(K, N, 4, 111, "Investigation Task", "short_answer",
       "Can John, Mary, Tom and Susan hold the meeting during the office hours in their local times? If yes, the meeting should be held at ____ (Hong Kong time).",
       "Yes, 3 p.m.")

cb.save("教图 创新数学 1A · Chapter 2 (Directed Numbers)", update_manifest=False)
