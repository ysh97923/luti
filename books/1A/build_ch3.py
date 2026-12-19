import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
import weixue_builder
from weixue_builder import ChapterBuilder, text_to_pt
from crop_3x_tool import smart_crop_3x, make_verification_sheets

# Extend split_parts locally for Ch3 so:
# 1) Parts (a)-(j) (e.g. Exercise 3.1 #1) all split cleanly;
# 2) Inline part references like "in (a)," or "of (a)," never falsely split a stem.
CH3_LINE_PART_RE = re.compile(r"^\(([a-j])\)\s+(?=\S)", re.MULTILINE)
CH3_PART_RE = re.compile(r"(?:^|(?<=\s))\(([a-j])\)\s*(?=\S)")


def ch3_split_parts(text: str):
    for pat in (CH3_LINE_PART_RE, CH3_PART_RE):
        raw_matches = [
            m for m in pat.finditer(text)
            if pat is CH3_LINE_PART_RE
            or not text[max(0, m.start() - 12):m.start()].lower().endswith(("figure ", "in ", "of ", "from "))
        ]
        matches_ah = [m for m in raw_matches if m.group(1) <= "h"]
        labels_ah = [m.group(1) for m in matches_ah]
        labels_all = [m.group(1) for m in raw_matches]
        if len(labels_all) >= 9 and labels_all == [chr(ord("a") + i) for i in range(len(labels_all))]:
            matches = raw_matches
        elif len(labels_ah) >= 2 and labels_ah == [chr(ord("a") + i) for i in range(len(labels_ah))]:
            matches = matches_ah
        else:
            continue
        prefix = text[:matches[0].start()].strip()
        parts = []
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            parts.append((m.group(1), text[m.start():end].strip()))
        return prefix, parts
    return text, []


weixue_builder.split_parts = ch3_split_parts

FIG_DIR = r"D:\work\agent\录题\workspaces\1A\ch3\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Crop all genuine figures / tables / patterns / diagrams from 3x refined textbook pages
# Tuple: (qid, page, [x1, y1, x2, y2], out_name, desc[, pad])
CROP_SPECS = [
    ("ch3_cw_19", 155, [613, 151, 907, 214], "cw3_19.png", "Classwork 3.19 L-shaped dot figures (3, 5, 7, 9)", 16),
    ("ch3_cc1_01", 121, [140, 598, 450, 658], "cc3_1.png", "Concept Check 1 #1 Figures 1-3 dots (2, 4, 6)", 20),
    ("ch3_cc3_01", 127, [136, 572, 606, 652], "cc3_3_q1.png", "Concept Check 3 #1 m^a index/base diagram", 20),
    ("ch3_cc4_02a", 143, [172, 745, 320, 822], "cc3_4_q2a.png", "Concept Check 4 #2(a) right triangle a, b, c cm", 16),
    ("ch3_cc4_02b", 143, [172, 828, 320, 906], "cc3_4_q2b.png", "Concept Check 4 #2(b) parallelogram a, b, h cm", 16),
    ("ch3_cc5_02", 148, [162, 696, 592, 748], "cc3_5_q2.png", "Concept Check 5 #2 dot sequence (5, 7, 9, 11)", 20),
    ("ch3_c2_02", 139, [106, 374, 745, 632], "cons3_2_2.png", "Consolidation 2 #2 6-line simplification procedure", 20),
    ("ch3_c3_01_ref", 145, [286, 437, 464, 552], "cons3_3_ref.png", "Consolidation 3 #1 general trapezium u, l, w", 16),
    ("ch3_c3_01_a", 145, [732, 606, 895, 724], "cons3_3_1.png", "Consolidation 3 #1(a) Trapezium I (3 cm)", 20),
    ("ch3_c3_01_b", 145, [732, 738, 895, 852], "cons3_3_2.png", "Consolidation 3 #1(b) Trapezium II (9 cm)", 20),
    ("ch3_ex3_1_01", 129, [108, 168, 888, 300], "ex3_1_q01.png", "Ex 3.1 Q1 description tables", 20),
    ("ch3_ex3_1_09", 130, [706, 164, 810, 256], "ex3_1_q09.png", "Ex 3.1 Q9 square side d cm", 20),
    ("ch3_ex3_3_12", 147, [742, 68, 914, 168], "ex3_3_q12.png", "Ex 3.3 Q12 parallelogram a cm, b cm", 20),
    ("ch3_ex3_3_17", 147, [674, 594, 914, 704], "ex3_3_q17.png", "Ex 3.3 Q17 circle r cm & circular cone r, h cm", 20),
    ("ch3_ex3_4_04a", 156, [184, 511, 566, 561], "ex3_4_q04a.png", "Ex 3.4 Q4(a) dot figures 1st-3rd", 10),
    ("ch3_ex3_4_04b", 156, [184, 560, 566, 623], "ex3_4_q04b.png", "Ex 3.4 Q4(b) dot figures 1st-3rd", 10),
    ("ch3_ex3_4_12", 157, [154, 430, 616, 486], "ex3_4_q12.png", "Ex 3.4 Q12 dot sequence (4, 8, 12)", 16),
    ("ch3_quiz_14", 159, [164, 764, 578, 819], "quiz3_q14.png", "Chapter Quiz Q14 dot sequence (1, 4, 7)", 16),
    ("ch3_rev3_27", 163, [706, 196, 914, 268], "rev3_q27.png", "Rev Ex 3 Q27 rectangle width x cm", 20),
    ("ch3_rev3_35", 164, [166, 675, 612, 728], "rev3_q35.png", "Rev Ex 3 Q35(b) distance vs taxi fare table", 16),
    ("ch3_rev3_45", 165, [570, 662, 882, 716], "rev3_q45.png", "Rev Ex 3 Q45 dot pattern (4, 8, 12)", 10),
    ("ch3_inv3_02", 166, [148, 509, 946, 640], "inv3_q2.png", "Investigation Task Q2 Fibonacci Phi grids 1 & 2", 12),
]

crop_results = []
for spec in CROP_SPECS:
    qid, pg, box, fname, desc = spec[:5]
    pad = spec[5] if len(spec) > 5 else 20
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=pad, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})

SCRATCH = r"D:\work\agent\录题\workspaces\1A\verify_sheets"
for f in os.listdir(SCRATCH):
    if f.startswith("verify_ch3_") and f.endswith(".png"):
        os.remove(os.path.join(SCRATCH, f))

sheets = make_verification_sheets(crop_results, os.path.join(SCRATCH, "verify_ch3"), per_sheet=8)
print("Generated Ch3 verification sheets:", sheets)

cb = ChapterBuilder(3, "03 Chapter 3 Algebraic Expressions", "ch3", "1A")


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


# ==================== 03.01 Quick Drill (1 - 5) ====================
N = "03.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 124, "Quick Drill", "short_answer",
       "[Quick Drill 1] Represent the following sentences or phrases by algebraic expressions.\n"
       "(a) $15$ plus $k$\n(b) Subtract $8$ from $t$.\n(c) Divide $s$ by $20$.\n(d) Multiply $m$ by $7$.",
       "(a) $15 + k$\n(b) $t - 8$\n(c) $\\frac{s}{20}$\n(d) $7m$")
cb.add(K, N, 2, 133, "Quick Drill", "short_answer",
       "[Quick Drill 2] Simplify each of the following expressions.\n"
       "(a) $5k + 2k$\n(b) $8a - 5a$\n(c) $x + 4x - 9x$",
       "(a) $7k$\n(b) $3a$\n(c) $-4x$")
cb.add(K, N, 3, 137, "Quick Drill", "short_answer",
       "[Quick Drill 3] Simplify each of the following expressions.\n"
       "(a) $\\frac{6x}{5} + \\frac{3x}{10}$\n(b) $\\frac{5x}{8} - \\frac{5x}{12}$",
       "(a) $\\frac{3x}{2}$\n(b) $\\frac{5x}{24}$")
cb.add(K, N, 4, 144, "Quick Drill", "short_answer",
       "[Quick Drill 4] Consider the formula $y = 5(x + 10)$. Find the value of $y$ in each of the following cases.\n"
       "(a) $x = 4$\n(b) $x = -2$",
       "(a) $70$\n(b) $40$")
cb.add(K, N, 5, 154, "Quick Drill", "short_answer",
       "[Quick Drill 5] Find the 17th term of the sequence of\n"
       "(a) odd numbers,\n(b) even numbers,\n(c) square numbers,\n(d) triangular numbers.",
       "(a) $33$\n(b) $34$\n(c) $289$\n(d) $153$")

# ==================== 03.02 Test Yourself (1 - 5) ====================
N = "03.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 124, "Test Yourself", "short_answer",
       "[Test Yourself 1] Represent the following phrases by algebraic expressions.\n"
       "(a) The sum of $5$ and $m$\n(b) $n$ minus $28$\n(c) $25$ over $t$\n(d) The product of $x$ and $40$",
       "(a) $5 + m$\n(b) $n - 28$\n(c) $\\frac{25}{t}$\n(d) $40x$")
cb.add(K, N, 2, 133, "Test Yourself", "short_answer",
       "[Test Yourself 2] Simplify each of the following expressions.\n"
       "(a) $t + 11t$\n(b) $-4x - 7x$\n(c) $3y - 5y - 4y$",
       "(a) $12t$\n(b) $-11x$\n(c) $-6y$")
cb.add(K, N, 3, 137, "Test Yourself", "short_answer",
       "[Test Yourself 3] Simplify each of the following expressions.\n"
       "(a) $\\frac{x}{3} + \\frac{5x}{6}$\n(b) $\\frac{x}{4} + \\frac{x}{5}$\n(c) $\\frac{3x}{8} - \\frac{x}{4}$\n(d) $\\frac{x}{6} - \\frac{8x}{9}$",
       "(a) $\\frac{7x}{6}$\n(b) $\\frac{9x}{20}$\n(c) $\\frac{x}{8}$\n(d) $-\\frac{13x}{18}$")
cb.add(K, N, 4, 144, "Test Yourself", "short_answer",
       "[Test Yourself 4] Consider the formula $y = 12 - 3x$. Find the value of $y$ in each of the following cases.\n"
       "(a) $x = 5$\n(b) $x = -4$",
       "(a) $-3$\n(b) $24$")
cb.add(K, N, 5, 154, "Test Yourself", "short_answer",
       "[Test Yourself 5] Find the 22nd term of the sequence of\n"
       "(a) odd numbers,\n(b) even numbers,\n(c) square numbers,\n(d) triangular numbers.",
       "(a) $43$\n(b) $44$\n(c) $484$\n(d) $253$")

# ==================== 03.03 Classwork (3.1 - 3.19) ====================
N = "03.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 125, "Classwork", "short_answer",
       "[Classwork 3.1] Represent the following sentences by algebraic expressions.\n"
       "(a) Divide the product of $8$ and $a$ by $b$.\n"
       "(b) Add $7$ to $h$, then divide the sum by $10$.\n"
       "(c) Multiply $3$ by $x$, then subtract the product from $y$.\n"
       "(d) Subtract $n$ from $m$, then multiply the difference by $6$.",
       "(a) $\\frac{8a}{b}$\n(b) $\\frac{h + 7}{10}$\n(c) $y - 3x$\n(d) $6(m - n)$", title_num="#3.1")
cb.add(K, N, 2, 126, "Classwork", "short_answer",
       "[Classwork 3.2] Express the following algebraic expressions in sentences.\n"
       "(a) $y + \\frac{x}{4}$\n(b) $a - 10 + b$",
       "(a) Divide $x$ by $4$, then add the quotient to $y$.\n"
       "(b) Subtract $10$ from $a$, then add $b$ to the difference.", title_num="#3.2")
cb.add(K, N, 3, 126, "Classwork", "short_answer",
       "[Classwork 3.3] Peter's weight is $w\\text{ kg}$. Ken's weight is $3$ times Peter's weight.\n"
       "(a) Find Ken's weight in terms of $w$.\n"
       "(b) If Alex's weight is $10\\text{ kg}$ less than Ken's weight, express Alex's weight in terms of $w$.",
       "(a) $3w\\text{ kg}$\n(b) $(3w - 10)\\text{ kg}$", title_num="#3.3")
cb.add(K, N, 4, 126, "Classwork", "short_answer",
       "[Classwork 3.4] The weights of a pen and a ruler are $x\\text{ g}$ and $y\\text{ g}$ respectively.\n"
       "(a) Express the weight of $4$ pens in terms of $x$.\n"
       "(b) The weight of a pencil case is $5$ times the total weight of $4$ pens and $6$ rulers. Find the weight of the pencil case in terms of $x$ and $y$.",
       "(a) $4x\\text{ g}$\n(b) $5(4x + 6y)\\text{ g}$", title_num="#3.4")
cb.add(K, N, 5, 128, "Classwork", "short_answer",
       "[Classwork 3.5] Represent the following sentences by algebraic expressions.\n"
       "(a) Divide the cube of $y$ by $2$, then add $x$ to the quotient.\n"
       "(b) Subtract $k$ from $h$, then take the square of the difference.",
       "(a) $\\frac{y^3}{2} + x$\n(b) $(h - k)^2$", title_num="#3.5")
cb.add(K, N, 6, 133, "Classwork", "short_answer",
       "[Classwork 3.6] Simplify each of the following expressions.\n"
       "(a) $-2x + 3 + 7x$\n(b) $-5 + 4n - 9n + 2$\n(c) $4b - 4 - 3b + 7$",
       "(a) $5x + 3$\n(b) $-3 - 5n$\n(c) $b + 3$", title_num="#3.6")
cb.add(K, N, 7, 134, "Classwork", "short_answer",
       "[Classwork 3.7] Simplify each of the following expressions.\n"
       "(a) $-4(3x)$\n(b) $\\frac{5(-2y)}{4}$\n(c) $(-8) \\times 6a \\div (-9)$\n(d) $(-3b \\div 2) \\times 6$",
       "(a) $-12x$\n(b) $\\frac{-5y}{2}$\n(c) $\\frac{16a}{3}$\n(d) $-9b$", title_num="#3.7")
cb.add(K, N, 8, 134, "Classwork", "short_answer",
       "[Classwork 3.8] Remove brackets in each of the following expressions.\n"
       "(a) $4(y + 3)$\n(b) $3(2 - 5y)$\n(c) $-4(-1 + 3z)$\n(d) $(-2x - 5)(3)$",
       "(a) $4y + 12$\n(b) $6 - 15y$\n(c) $4 - 12z$\n(d) $-6x - 15$", title_num="#3.8")
cb.add(K, N, 9, 135, "Classwork", "short_answer",
       "[Classwork 3.9] Simplify each of the following expressions.\n"
       "(a) $(-5 - 10u) + 2$\n(b) $-4m + (3m - 5)$\n(c) $2(3 - 4y) + 2y - 3$\n(d) $11x + 7(1 - 2x) - 1$",
       "(a) $-3 - 10u$\n(b) $-m - 5$\n(c) $-6y + 3$\n(d) $-3x + 6$", title_num="#3.9")
cb.add(K, N, 10, 135, "Classwork", "short_answer",
       "[Classwork 3.10] Simplify each of the following expressions.\n"
       "(a) $5x - (-6x + 4)$\n(b) $-5y - 2(y - 3)$\n(c) $8k - 4(-2 - 3k)$",
       "(a) $11x - 4$\n(b) $-7y + 6$\n(c) $20k + 8$", title_num="#3.10")
cb.add(K, N, 11, 136, "Classwork", "short_answer",
       "[Classwork 3.11] Simplify each of the following expressions.\n"
       "(a) $4(2x - 1) + 3(4 + x)$\n(b) $2(x - 2) - 4(-3x + 2)$",
       "(a) $11x + 8$\n(b) $14x - 12$", title_num="#3.11")
cb.add(K, N, 12, 136, "Classwork", "short_answer",
       "[Classwork 3.12] The price of a football is $\\$y$ and the price of a basketball is $3$ times that of the football.\n"
       "(a) Find the price of the basketball in terms of $y$.\n"
       "(b) What is the total price of the football and the basketball? Express the answer in terms of $y$.",
       "(a) $\\$3y$\n(b) $\\$4y$", title_num="#3.12")
cb.add(K, N, 13, 138, "Classwork", "short_answer",
       "[Classwork 3.13] Simplify each of the following expressions.\n"
       "(a) $\\frac{x}{2} - \\frac{3 + x}{6}$\n(b) $\\frac{a + b}{12} + (a - b) \\div 8$",
       "(a) $\\frac{2x - 3}{6}$\n(b) $\\frac{5a - b}{24}$", title_num="#3.13")
cb.add(K, N, 14, 138, "Classwork", "short_answer",
       "[Classwork 3.14] A string $\\frac{25}{2}\\text{ m}$ long is cut into $4$ pieces. $3$ of the $4$ pieces are $\\frac{3t}{4}\\text{ m}$, $\\frac{3t}{5}\\text{ m}$ and $4\\text{ m}$ long respectively. Find the length of the remaining piece in terms of $t$.",
       "$\\frac{170 - 27t}{20}\\text{ m}$", title_num="#3.14")
cb.add(K, N, 15, 144, "Classwork", "short_answer",
       "[Classwork 3.15] Consider the formula $T = \\frac{a - b}{2}$. Find the value of $T$ in each of the following cases.\n"
       "(a) $a = 9$ and $b = 17$\n(b) $a = 13$ and $b = -7$",
       "(a) $-4$\n(b) $10$", title_num="#3.15")
cb.add(K, N, 16, 145, "Classwork", "short_answer",
       "[Classwork 3.16] Wendy buys $a$ apples at $\\$6$ each, $b$ lemons at $\\$3$ each and $c$ oranges at $\\$5$ each. Let $\\$P$ be the total price of the apples, lemons and oranges.\n"
       "(a) Write down the formula for $P$.\n"
       "(b) If Wendy buys $6$ apples, $4$ lemons and $10$ oranges, find the value of $P$.",
       "(a) $P = 6a + 3b + 5c$\n(b) $98$", title_num="#3.16")
cb.add(K, N, 17, 149, "Classwork", "short_answer",
       "[Classwork 3.17] In each of the following sequences, guess the 5th term and the 6th term, and give an explanation.\n"
       "(a) $20, 17, 14, 11, \\dots$\n(b) $5, 10, 20, 40, \\dots$",
       "(a) $T_5 = 8, T_6 = 5$\n(b) $T_5 = 80, T_6 = 160$", title_num="#3.17")
cb.add(K, N, 18, 154, "Classwork", "short_answer",
       "[Classwork 3.18] Suppose that $T_n = \\frac{1}{4} + 3n$ is the general term of a sequence.\n"
       "(a) Find the first $3$ terms of the sequence.\n"
       "(b) Is $\\frac{39}{4}$ a term of the sequence? Explain your answer.",
       "(a) $T_1 = \\frac{13}{4}, T_2 = \\frac{25}{4}, T_3 = \\frac{37}{4}$\n(b) No", title_num="#3.18")
cb.add(K, N, 19, 155, "Classwork", "short_answer",
       "[Classwork 3.19] The numbers of dots in the following figures form a sequence.\n"
       "(a) Guess the number of dots in the 6th figure, and give an explanation.\n"
       "(b) (i) Write down the first $6$ terms of the sequence.\n"
       "(ii) Let $a_n$ be the $n$th term of the sequence. If $a_n = 2n + 1$ for all positive integers $n$, find $a_{n-1}$ in terms of $n$.",
       "(a) $13$\n(b) (i) $3, 5, 7, 9, 11, 13$  (ii) $2n - 1$", figure="cw3_19.png", title_num="#3.19")

# ==================== 03.04 Concept Check (1 - 13) ====================
N = "03.04 Concept Check"
K = "concept_check"
cc = 0


def add_cc(page, qtype, stem, ans, options=None, correct=None, figure=None):
    global cc
    cc += 1
    cb.add(K, N, cc, page, "Concept Check", qtype, stem, ans, options, correct, figure)


# CC1 (p.121 = 3.4)
add_cc(121, "short_answer",
       "[CC1 #1] Figures $1$ to $3$ consist of $2, 4$ and $6$ dots respectively. Each successive figure is formed by adding $2$ dots to the previous figure.\n"
       "(a) How many dots are there in Figure $4$?\n"
       "(b) How many dots are there in Figure $5$?\n"
       "(c) Express the number of dots in Figure $k$ in terms of $k$.",
       "(a) $8$\n(b) $10$\n(c) $2 \\times k$", figure="cc3_1.png")
add_cc(121, "single_choice",
       "[CC1 #2] Mary owns $6$ apples. If she buys $n$ more apples, then the total number of apples is",
       "A", options=["$6 + n$.", "$6 - n$.", "$6 \\times n$.", "$6 \\div n$."], correct=1)

# CC2 (p.122 = 3.5)
add_cc(122, "short_answer",
       "[CC2 #1] Match the identical expressions.\n"
       "Choices: $a \\times b \\times 2 \\times a$, $b \\times (-2 + a)$, $(-a) + b + 2$, $-b \\times (a - 2)$, $2 \\times a \\times b$.\n"
       "(a) $a \\times (b \\times 2)$\n"
       "(b) $2 + b - a$\n"
       "(c) $(a - 2) \\times b$",
       "(a) $2 \\times a \\times b$\n(b) $(-a) + b + 2$\n(c) $b \\times (-2 + a)$")

# CC3 (p.127 = 3.10)
add_cc(127, "short_answer",
       "[CC3 #1] Fill in the blanks for $m^a = \\underbrace{m \\times m \\times \\cdots \\times m \\times m}_{\\text{____ times}}$: The index is ____; the ____ is $m$.",
       "The index is $a$. The base is $m$. $a$ times", figure="cc3_3_q1.png")
add_cc(127, "single_choice",
       "[CC3 #2] $\\underbrace{s \\times s \\times \\cdots \\times s}_{12\\text{ times}} =$",
       "C", options=["$12 \\times s$.", "$12^s$.", "$s^{12}$.", "$s \\times 12$."], correct=3)
add_cc(127, "single_choice",
       "[CC3 #3] The $n$th power of $5$ is",
       "B", options=["$n^5$.", "$5^n$.", "$5 \\times n$.", "$n \\times 5$."], correct=2)

# CC4 (p.143 = 3.26)
add_cc(143, "short_answer",
       "[CC4 #1] Determine whether each of the following is an algebraic expression or a formula.\n"
       "(a) $lw$\n(b) $P = 4l$\n(c) $v = u + at$\n(d) $n + 2$\n(e) $A = \\pi r^2$\n(f) $2(l + w)$",
       "(a) Algebraic expression\n(b) Formula\n(c) Formula\n(d) Algebraic expression\n(e) Formula\n(f) Algebraic expression")
add_cc(143, "short_answer",
       "[CC4 #2] For each of the following, denote the area of the figure by $A\\text{ cm}^2$. Write down the formula for $A$ in terms of variables.\n"
       "(a) Triangle ($A = \\text{____}$)\n"
       "(b) Parallelogram ($A = \\text{____}$)",
       "(a) $\\frac{ab}{2}$\n(b) $ah$")
attach_subq_figures(cb.items[-1], {1: "cc3_4_q2a.png", 2: "cc3_4_q2b.png"})

# CC5 (p.148 = 3.31)
add_cc(148, "short_answer",
       "[CC5 #1] Consider the sequence: $4, 7, 10, 13, 16$. Let $T_n$ be the $n$th term of the sequence. Fill in the blanks.\n"
       "$T_1 = 4, \\quad T_3 = \\text{____}, \\quad \\text{____} = 7, \\quad \\text{____} = 16$",
       "$10, T_2, T_5$")
add_cc(148, "short_answer",
       "[CC5 #2] The following figures are composed of dots. Let $a_n$ be the number of dots in the $n$th figure. Find $a_1, a_2, a_3$ and $a_4$.",
       "$a_1 = 5, a_2 = 7, a_3 = 9, a_4 = 11$", figure="cc3_5_q2.png")

# CC6 (p.149 = 3.32) — expanded individually
add_cc(149, "short_answer", "[CC6 #1] Write down the first $8$ terms of the sequence of odd numbers.", "$1, 3, 5, 7, 9, 11, 13, 15$")
add_cc(149, "short_answer", "[CC6 #2] Write down the first $8$ terms of the sequence of even numbers.", "$2, 4, 6, 8, 10, 12, 14, 16$")

# CC7 (p.152 = 3.35)
add_cc(152, "short_answer",
       "[CC7 #1] Write down the 9th and the 10th terms of the sequence of\n"
       "(a) triangular numbers,\n(b) square numbers.",
       "(a) $45, 55$\n(b) $81, 100$")

# ==================== 03.05 Consolidation (1 - 8) ====================
N = "03.05 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 128, "Consolidation", "short_answer",
       "[C1 #1] Determine whether each of the following is true or false.\n"
       "(a) $x + (y + z)$ is equivalent to $y + (u + z)$.\n"
       "(b) 'Multiply the sum of $x$ and $y$ by $3$' can be written as $3x + y$.\n"
       "(c) 'The $p$th power of $q$' can be written as $q^p$.",
       "(a) False\n(b) False\n(c) True")
cb.add(K, N, 2, 128, "Consolidation", "short_answer",
       "[C1 #2] Match the identical expressions.\n"
       "Choices: $\\frac{y}{x} + 4$, $\\frac{y}{x + 4}$, $\\frac{4 - x}{y}$, $\\frac{xy}{4}$, $4 - \\frac{x}{y}$.\n"
       "(a) $y \\times x \\div 4$\n"
       "(b) $y \\div x + 4$\n"
       "(c) $4 - x \\div y$",
       "(a) $\\frac{xy}{4}$\n(b) $\\frac{y}{x} + 4$\n(c) $4 - \\frac{x}{y}$")
cb.add(K, N, 3, 128, "Consolidation", "short_answer",
       "[C1 #3] This year, Sam's age is $x$ and his mother's age is $y$. Write down\n"
       "(a) the difference between Sam's age and his mother's age in terms of $x$ and $y$,\n"
       "(b) Sam's age after $30$ years in terms of $x$,\n"
       "(c) the sum of Sam's age and his mother's age after $40$ years in terms of $x$ and $y$,\n"
       "(d) the difference between Sam's age and his mother's age after $50$ years in terms of $x$ and $y$.",
       "(a) $y - x$\n(b) $x + 30$\n(c) $x + 40 + y + 40$ or $x + y + 80$\n(d) $y + 50 - (x + 50)$ or $y - x$")
cb.add(K, N, 4, 139, "Consolidation", "single_choice",
       "[C2 #1] Which of the following are identical?\n"
       "I. $-3(x + 2)$\n"
       "II. $4(7x - 3) - 5(-6 + 5x)$\n"
       "III. $15x - 3(4x - 2) + 12$\n"
       "IV. $-\\frac{6x + 9}{3} + \\frac{3x}{2}$",
       "C", options=["I and III only", "I and IV only", "II and III only", "II and IV only"], correct=3)
cb.add(K, N, 5, 139, "Consolidation", "short_answer",
       "[C2 #2] The following shows the procedure of simplifying an algebraic expression $-3(2x + 4) - \\frac{-3 + 5x}{4}$.\n"
       "Determine on which line a mistake first appeared. Correct the procedure from that line.",
       "The 3rd line (Correction: 3rd line $= \\frac{-12(2x) + (-12)(4) - (-3) - 5x}{4}$, 4th line $= \\frac{-24x - 48 + 3 - 5x}{4}$, 5th line $= \\frac{-24x - 5x + 3 - 48}{4}$, 6th line $= \\frac{-29x - 45}{4}$)",
       figure="cons3_2_2.png")
cb.add(K, N, 6, 145, "Consolidation", "short_answer",
       "[C3 #1] Consider the following trapezium, where $u$: upper base, $l$: lower base, $w$: height.\n"
       "(a) (i) Write down a formula for the area $A$ of trapezium I in terms of $w$ and $l$.\n"
       "(ii) If the lower base and height of trapezium I are $7\\text{ cm}$ and $8\\text{ cm}$ respectively, find its area.\n"
       "(b) (i) Write down a formula for the area $A$ of trapezium II in terms of $u$ and $l$.\n"
       "(ii) If the upper base and lower base of trapezium II are $6\\text{ cm}$ and $12\\text{ cm}$ respectively, find its area.",
       "(a) (i) $A = \\frac{w(3 + l)}{2}$  (ii) $40\\text{ cm}^2$\n"
       "(b) (i) $A = \\frac{9(u + l)}{2}$  (ii) $81\\text{ cm}^2$",
       figure="cons3_3_ref.png")
attach_subq_figures(cb.items[-1], {1: "cons3_3_1.png", 2: "cons3_3_2.png"})

cb.add(K, N, 7, 155, "Consolidation", "short_answer",
       "[C4 #1] Consider the sequence of triangular numbers below:\n$1, 3, 6, 10, x, y, \\dots$\nFind the values of $x$ and $y$.",
       "$x = 15, y = 21$")
cb.add(K, N, 8, 155, "Consolidation", "short_answer",
       "[C4 #2] Suppose that $P_n = n^2 - n + 5$ is the $n$th term of a sequence.\n"
       "(a) Find the first $4$ terms of the sequence.\n"
       "(b) A student claims that all terms of the sequence are prime numbers. Do you agree? Explain your answer.",
       "(a) $P_1 = 5, P_2 = 7, P_3 = 11, P_4 = 17$\n(b) No")

# ==================== 03.06 Exercise 3.1 (1 - 16) ====================
N = "03.06 Exercise 3.1"
K = "ex3_1"
cb.add(K, N, 1, 129, "Warm-up", "short_answer",
       "Fill in the blanks.\n"
       "(a) For $x + 6$: Add ____ to ____.\n"
       "(b) For $x + 6$: $x$ ____ $6$.\n"
       "(c) For $x + 6$: The ____ of $x$ and $6$.\n"
       "(d) For $a - 8$: Subtract ____ from ____.\n"
       "(e) For $a - 8$: $a$ ____ $8$.\n"
       "(f) For $4 \\times k$: Multiply ____ by ____.\n"
       "(g) For $4 \\times k$: $4$ ____ $k$.\n"
       "(h) For $4 \\times k$: The ____ of $4$ and $k$.\n"
       "(i) For $m \\div 5$: Divide ____ by ____.\n"
       "(j) For $m \\div 5$: $m$ ____ $5$.",
       "(a) $6, x$\n(b) plus\n(c) sum\n(d) $8, a$\n(e) minus\n(f) $4, k$\n(g) times\n(h) product\n(i) $m, 5$\n(j) over",
       figure="ex3_1_q01.png")
cb.add(K, N, 2, 129, "Warm-up", "short_answer",
       "Use the basic algebraic conventions to rewrite the following expressions.\n"
       "(a) $a \\times 3 \\times b$\n(b) $b \\div (c \\times 7)$\n(c) $x + (-4) \\times y$\n(d) $1 \\times h \\times h + k \\times k$",
       "(a) $3ab$\n(b) $\\frac{b}{7c}$\n(c) $x - 4y$\n(d) $h^2 + k^2$")
cb.add(K, N, 3, 129, "Level 1", "short_answer",
       "Represent the following sentences by algebraic expressions.\n"
       "(a) Divide the product of $x$ and $y$ by $2$.\n"
       "(b) Add $c$ to $a$, then divide $4$ by the sum.\n"
       "(c) Subtract $h$ from $k$, then multiply the difference by $4$.\n"
       "(d) Add $k$ to the product of $8$ and $h$.\n"
       "(e) Divide $4$ by $k$, then subtract $h$ from the quotient.\n"
       "(f) Subtract $b$ from $a$, then add $c$ to the difference.",
       "(a) $\\frac{xy}{2}$\n(b) $\\frac{4}{a + c}$\n(c) $4(k - h)$\n(d) $8h + k$\n(e) $\\frac{4}{k} - h$\n(f) $a - b + c$")
cb.add(K, N, 4, 129, "Level 1", "short_answer",
       "Represent the following phrases by algebraic expressions.\n"
       "(a) $q$ plus $p$ to the power $4$\n"
       "(b) the $n$th power of $2$ minus $5$\n"
       "(c) the square of $y$ times $z$\n"
       "(d) $x$ cubed over $4$",
       "(a) $q + p^4$\n(b) $2^n - 5$\n(c) $y^2 z$\n(d) $\\frac{x^3}{4}$")
cb.add(K, N, 5, 129, "Level 1", "short_answer",
       "Express the following algebraic expressions in sentences or phrases.\n"
       "(a) $\\frac{a}{b} + 9$\n(b) $8 - \\frac{y}{x}$\n(c) $4p + q$\n(d) $h - 3k$",
       "(a) Divide $a$ by $b$, then add $9$ to the quotient.\n"
       "(b) Divide $y$ by $x$, then subtract the quotient from $8$.\n"
       "(c) Add $q$ to the product of $4$ and $p$.\n"
       "(d) Subtract the product of $3$ and $k$ from $h$.")
cb.add(K, N, 6, 129, "Level 1", "short_answer",
       "Express the following algebraic expressions in sentences or phrases.\n"
       "(a) $c^2 - d$\n(b) $(m + n)^2$",
       "(a) Subtract $d$ from the square of $c$.\n(b) The square of the sum of $m$ and $n$.")
cb.add(K, N, 7, 129, "Level 1", "short_answer",
       "Use the basic algebraic conventions to rewrite the following expressions.\n"
       "(a) $m \\times m \\div 2 + (-3) \\div n$\n(b) $(k \\times h) \\div (3 \\times 3 \\times p)$",
       "(a) $\\frac{m^2}{2} - \\frac{3}{n}$\n(b) $\\frac{kh}{9p}$")
cb.add(K, N, 8, 130, "Level 1", "short_answer",
       "Judy is $x$ years old now. Kelvin is older than Judy by $3$ years.\n"
       "(a) Express Kelvin's present age in terms of $x$.\n"
       "(b) Peter's present age is $3$ times Kelvin's present age. Express Peter's present age in terms of $x$.",
       "(a) $(x + 3)$ years old\n(b) $3(x + 3)$ years old")
cb.add(K, N, 9, 130, "Level 1", "short_answer",
       "In the figure, the side length of the square is $d\\text{ cm}$.\n"
       "(a) Find the perimeter of the square in terms of $d$.\n"
       "(b) Find the area of the square in terms of $d$.",
       "(a) $4d\\text{ cm}$\n(b) $d^2\\text{ cm}^2$", figure="ex3_1_q09.png")
cb.add(K, N, 10, 130, "Level 2", "short_answer",
       "Represent the following sentences by algebraic expressions.\n"
       "(a) Divide $m$ by $8$, then add the 5th power of $p$ to the result.\n"
       "(b) Add $b$ cubed to $a$ squared, then multiply the result by $c$.",
       "(a) $\\frac{m}{8} + p^5$\n(b) $(a^2 + b^3)c$")
cb.add(K, N, 11, 130, "Level 2", "short_answer",
       "Represent the following sentences by algebraic expressions.\n"
       "(a) Multiply the sum of $p$ and $q$ by the product of $3$ and $r$.\n"
       "(b) Subtract the product of $x$ squared and $y$ from the product of $x$ and the 4th power of $y$.",
       "(a) $3r(p + q)$\n(b) $xy^4 - x^2 y$")
cb.add(K, N, 12, 130, "Level 2", "short_answer",
       "Express the following algebraic expressions in sentences.\n"
       "(a) $\\frac{uv}{2} - 3$\n(b) $\\frac{x}{n^2 - 5}$",
       "(a) Divide the product of $u$ and $v$ by $2$, then subtract $3$ from the result.\n"
       "(b) Subtract $5$ from $n$ squared, then divide $x$ by the difference.")
cb.add(K, N, 13, 130, "Level 2", "short_answer",
       "The weights of a desk and a chair are $b\\text{ kg}$ and $c\\text{ kg}$ respectively. Express the total weight of $5$ desks and $8$ chairs in terms of $b$ and $c$.",
       "$(5b + 8c)\\text{ kg}$")
cb.add(K, N, 14, 130, "Level 2", "short_answer",
       "Jacky uses $y$ $\\$20$ *notes* and a $\\$5$ coin to buy $7$ pencil cases. Find the price of each pencil case in terms of $y$.",
       "$\\$\\frac{20y + 5}{7}$")
cb.add(K, N, 15, 130, "Level 2", "short_answer",
       "The volumes of a bottle of juice and a can of juice are $1.5\\text{ L}$ and $1\\text{ L}$ respectively.\n"
       "(a) Express the total volume of $h$ bottles of juice and $k$ cans of juice in terms of $h$ and $k$.\n"
       "(b) Tom buys $h$ bottles of juice and $k$ cans of juice, and distributes the juice evenly into $20$ glasses. Express the volume of juice in each glass in terms of $h$ and $k$.",
       "(a) $(1.5h + k)\\text{ L}$\n(b) $\\frac{1.5h + k}{20}\\text{ L}$")
cb.add(K, N, 16, 130, "Challenging", "short_answer",
       "Express $x^2 - 2x + 1$ in a sentence.",
       "Subtract the product of $2$ and $x$ from the square of $x$, then add $1$ to the difference.")

# ==================== 03.07 Exercise 3.2 (1 - 23) ====================
N = "03.07 Exercise 3.2"
K = "ex3_2"
cb.add(K, N, 1, 140, "Warm-up", "short_answer",
       "Fill in the blanks.\n"
       "(a) $3m + 4m = \\text{____}m$\n"
       "(b) $2(x - 1) = 2x - \\text{____}$\n"
       "(c) $4 \\times 5u = \\text{____}u$\n"
       "(d) $6a \\div 2 = \\text{____}a$",
       "(a) $7$\n(b) $2$\n(c) $20$\n(d) $3$")
cb.add(K, N, 2, 140, "Warm-up", "short_answer",
       "Determine whether each of the following is true or false.\n"
       "(a) $3 + 4a$ and $7a$ are identical.\n"
       "(b) $3(y - 3)$ and $3y - 9$ are identical.\n"
       "(c) $2x + 3x$ and $5x$ are identical.\n"
       "(d) $\\frac{b}{3} + \\frac{b}{2}$ and $\\frac{b}{5}$ are identical.",
       "(a) False\n(b) True\n(c) True\n(d) False")
cb.add(K, N, 3, 140, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $5m + 2m$\n(b) $-3x + 5x$\n(c) $9k - 9k$\n(d) $-x - x - 6x$\n(e) $2t - 13t + 5t$\n(f) $2n - 3n + 4n$",
       "(a) $7m$\n(b) $2x$\n(c) $0$\n(d) $-8x$\n(e) $-6t$\n(f) $3n$")
cb.add(K, N, 4, 140, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $3a + 2 + 4a$\n(b) $p + 2p + 1$\n(c) $k - 3 - 3k$\n(d) $-8 + 9b + 1 - 2b$\n(e) $2x - 3 + 5x + 8$\n(f) $-3 - 2x + x - 5$",
       "(a) $7a + 2$\n(b) $3p + 1$\n(c) $-3 - 2k$\n(d) $7b - 7$\n(e) $7x + 5$\n(f) $-x - 8$")
cb.add(K, N, 5, 140, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $(4a)(2)$\n(b) $\\frac{(-15)(k)}{3}$\n(c) $3m \\times 2 \\div (-3)$\n(d) $2x \\times 3 + 5x$\n(e) $7r - 10r \\div 2$\n(f) $28u \\div 4 - 10u$",
       "(a) $8a$\n(b) $-5k$\n(c) $-2m$\n(d) $11x$\n(e) $2r$\n(f) $-3u$")
cb.add(K, N, 6, 140, "Level 1", "short_answer",
       "Remove brackets in each of the following expressions.\n"
       "(a) $5 \\times (x - 3)$\n(b) $3(-m + 5)$\n(c) $-2(u + 1)$\n(d) $(-2k - 1) \\times 8$\n(e) $(1 + s)(-3)$\n(f) $(-5 - y) \\times (-4)$",
       "(a) $5x - 15$\n(b) $-3m + 15$\n(c) $-2u - 2$\n(d) $-16k - 8$\n(e) $-3 - 3s$\n(f) $20 + 4y$")
cb.add(K, N, 7, 140, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $(9a + 2) - 6$\n(b) $(-4 + 7b) + 2b$\n(c) $(-2c - 13) - 3c$\n(d) $5s + 3(4 + s)$\n(e) $4 + 5(2t - 3)$\n(f) $u + 2(-3u - 4)$",
       "(a) $9a - 4$\n(b) $9b - 4$\n(c) $-5c - 13$\n(d) $8s + 12$\n(e) $10t - 11$\n(f) $-5u - 8$")
cb.add(K, N, 8, 140, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $10 - (a + 1)$\n(b) $2b - (b - 4)$\n(c) $c - (-3c - 5)$\n(d) $7 - 5(2s + 3)$\n(e) $-2 - 3(3t - 1)$\n(f) $8u - 2(-3u - 4)$",
       "(a) $-a + 9$\n(b) $b + 4$\n(c) $4c + 5$\n(d) $-10s - 8$\n(e) $-9t + 1$\n(f) $14u + 8$")
cb.add(K, N, 9, 141, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $\\frac{2x}{3} + \\frac{x}{9}$\n(b) $\\frac{5m}{6} - \\frac{m}{2}$\n(c) $\\frac{7h}{8} + \\frac{3h}{4}$\n(d) $\\frac{x}{3} + \\frac{x}{2}$\n(e) $\\frac{3y}{4} - \\frac{2y}{7}$\n(f) $\\frac{k}{6} - \\frac{3k}{8}$",
       "(a) $\\frac{7x}{9}$\n(b) $\\frac{m}{3}$\n(c) $\\frac{13h}{8}$\n(d) $\\frac{5x}{6}$\n(e) $\\frac{13y}{28}$\n(f) $-\\frac{5k}{24}$")
cb.add(K, N, 10, 141, "Level 1", "short_answer",
       "Jenny has $n$ stamps. The number of stamps that Tom has is $4$ times the number of stamps that Jenny has.\n"
       "(a) How many stamps does Tom have?\n"
       "(b) Express, in terms of $n$, the difference between the numbers of stamps that Tom and Jenny have.",
       "(a) $4n$\n(b) $3n$")
cb.add(K, N, 11, 141, "Level 1", "short_answer",
       "Mandy has $S$ badges. The number of badges that Karen has is $2$ less than $3$ times the number of badges that Mandy has.\n"
       "(a) Express the number of badges that Karen has in terms of $S$.\n"
       "(b) How many badges do they have in total?",
       "(a) $3S - 2$\n(b) $4S - 2$")
cb.add(K, N, 12, 141, "Level 1", "short_answer",
       "The volume of a bottle of coke is $x\\text{ L}$. Peter drinks one-fifth of the coke. Sandy drinks two-fifths of the coke.\n"
       "(a) Express the volume of coke that Peter drinks in terms of $x$.\n"
       "(b) What volume of coke do Peter and Sandy drink in total?",
       "(a) $\\frac{x}{5}\\text{ L}$\n(b) $\\frac{3x}{5}\\text{ L}$")
cb.add(K, N, 13, 141, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $-x + 4 - 2x - 3 + 2 + 3x$\n(b) $2y + 3 + 5y - 2 - 3y - 7$\n(c) $5m - 3m + 4 - 6m + 7 - 8$\n(d) $-2n + 11 - 4n - 5 + 9n - 6$",
       "(a) $3$\n(b) $4y - 6$\n(c) $-4m + 3$\n(d) $3n$")
cb.add(K, N, 14, 141, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $3a \\times 5 - 8a \\div 2 + 7 \\times 2a$\n"
       "(b) $7 \\times (-b) \\times 3 - 8 \\times 3b \\div 6$\n"
       "(c) $(-8)(3x) - \\frac{8x}{4} - (-2x)(5)$\n"
       "(d) $\\frac{(2)(-6y)}{3} - (-3)(-2y)(5)$",
       "(a) $25a$\n(b) $-25b$\n(c) $-16x$\n(d) $-34y$")
cb.add(K, N, 15, 141, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $4(a + 3) + 2(3a - 2)$\n(b) $-7(-2b + 1) + 6(-2 - 3b)$\n(c) $3(4x - 2) - 4(3x + 2)$\n(d) $-(-3y + 4)(-2) - 3(-4y - 5)$",
       "(a) $10a + 8$\n(b) $-4b - 19$\n(c) $-14$\n(d) $18y + 7$")
cb.add(K, N, 16, 141, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $4(a + 3) + 2(-3a - 2) - 3(2a - 9)$\n(b) $-3(4x - 2) + 4(3x + 2) - 5(-7 - 2x)$",
       "(a) $-8a + 35$\n(b) $10x + 49$")
cb.add(K, N, 17, 142, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $\\frac{3a}{8} + \\frac{a - 2}{4}$\n"
       "(b) $\\frac{b}{12} - \\frac{-5 + 2b}{9}$\n"
       "(c) $\\frac{5x - 2}{6} + (3 - 4x) \\div 3$\n"
       "(d) $\\frac{y + 4}{8} - \\frac{2y - 5}{12}$",
       "(a) $\\frac{5a - 4}{8}$\n(b) $\\frac{-5b + 20}{36}$\n(c) $\\frac{4 - 3x}{6}$\n(d) $\\frac{-y + 22}{24}$")
cb.add(K, N, 18, 142, "Level 2", "short_answer",
       "For three *consecutive integers*, denote the smallest integer by $x$. Express the sum of the three consecutive integers in terms of $x$.",
       "$3x + 3$")
cb.add(K, N, 19, 142, "Level 2", "short_answer",
       "Ken's monthly salary is $\\$x$. He spends $\\$\\frac{1}{4}x$ on transport, $\\$\\frac{1}{3}x$ on food, $\\$1000$ on *entertainment* and saves the rest every month. Find the amount that Ken can save in a year in terms of $x$.",
       "$\\$(5x - 12\\,000)$")
cb.add(K, N, 20, 142, "Level 2", "short_answer",
       "David buys $10$ packs of candies and each pack contains $a$ pieces. He first shares one-fifth of the candies with Amy, then he shares one-fourth of the rest with Betty.\n"
       "(a) Find the number of candies that Betty gets in terms of $a$.\n"
       "(b) Find the number of candies that remain in terms of $a$.",
       "(a) $2a$\n(b) $6a$")
cb.add(K, N, 21, 142, "Level 2", "short_answer",
       "John owns $y$ eggs. The number of eggs owned by Kitty is $1$ more than twice that owned by John.\n"
       "(a) Express the number of eggs owned by Kitty in terms of $y$.\n"
       "(b) Suppose that the number of eggs owned by Susan is $4$ less than twice that owned by Kitty. Find, in terms of $y$,\n"
       "(i) the number of eggs owned by Susan;\n"
       "(ii) the total number of eggs owned by John, Kitty and Susan.",
       "(a) $2y + 1$\n(b) (i) $4y - 2$  (ii) $7y - 1$")
cb.add(K, N, 22, 142, "Challenging", "short_answer",
       "There are $y$ marbles in a box. Mr. Lee and his $4$ students take turns to draw marbles from the box as follows:\n"
       "Step 1: Mr. Lee draws $1$ marble from the box.\n"
       "Step 2: One of the students takes half of the marbles remaining in the box. (Each student can only draw once.)\n"
       "Step 3: Repeat steps $1$ and $2$ until all students get the marbles.\n"
       "It is given that all students can draw marble(s) according to the above steps.\n"
       "(a) Express the number of marbles that the second student gets in terms of $y$.\n"
       "(b) Express the number of marbles that the last student gets in terms of $y$.\n"
       "(c) Find two possible values of $y$.",
       "(a) $\\frac{y - 3}{4}$\n(b) $\\frac{y - 15}{16}$\n(c) $31, 47, 63, \\dots$ (Any two)")
cb.add(K, N, 23, 142, "Challenging", "short_answer",
       "Simplify $\\frac{1}{2}\\left(-\\frac{3}{4}y + \\frac{1}{3}\\right) - \\frac{1}{3}(1.2y - 2) + 0.4\\left(-3 - \\frac{1}{2}y\\right)$.",
       "$-\\frac{39}{40}y - \\frac{11}{30}$")

# ==================== 03.08 Exercise 3.3 (1 - 18) ====================
N = "03.08 Exercise 3.3"
K = "ex3_3"
cb.add(K, N, 1, 146, "Warm-up", "short_answer",
       "Determine whether each of the following is a formula.\n"
       "(a) $4l$\n(b) $F = ma$\n(c) $A = 4\\pi r^2$\n(d) $\\pi rl$\n(e) $n(n - 5)$\n(f) $T = a + (n - 1)d$",
       "(a) No\n(b) Yes\n(c) Yes\n(d) No\n(e) No\n(f) Yes")
cb.add(K, N, 2, 146, "Warm-up", "short_answer",
       "When $x = 2$, find the value of $y$ in each of the following formulas.\n"
       "(a) $y = 13 + x$\n(b) $y = 10 - x$\n(c) $y = -3x$\n(d) $y = \\frac{x}{6}$",
       "(a) $15$\n(b) $8$\n(c) $-6$\n(d) $\\frac{1}{3}$")
cb.add(K, N, 3, 146, "Level 1", "short_answer",
       "Consider the formula $r = 5a + 3$. Find the value of $r$ if\n(a) $a = 2$,\n(b) $a = -4$.",
       "(a) $13$\n(b) $-17$")
cb.add(K, N, 4, 146, "Level 1", "short_answer",
       "Consider the formula $t = \\frac{15 - s}{8}$. Find the value of $t$ if\n(a) $s = 7$,\n(b) $s = -9$.",
       "(a) $1$\n(b) $3$")
cb.add(K, N, 5, 146, "Level 1", "short_answer",
       "Consider the formula $F = 2(3x + 1)$. Find the value of $F$ if\n(a) $x = 5$,\n(b) $x = -2$.",
       "(a) $32$\n(b) $-10$")
cb.add(K, N, 6, 146, "Level 1", "short_answer",
       "Consider the formula $m = \\frac{-5T + 6}{7}$. Find the value of $m$ if\n(a) $T = 4$,\n(b) $T = -3$.",
       "(a) $-2$\n(b) $3$")
cb.add(K, N, 7, 146, "Level 1", "short_answer",
       "Consider the formula $y = 4x + c$. Find the value of $y$ if\n(a) $x = 6$ and $c = 3$;\n(b) $x = -3$ and $c = -7$.",
       "(a) $27$\n(b) $-19$")
cb.add(K, N, 8, 146, "Level 1", "short_answer",
       "Consider the formula $D = \\frac{a - 4}{b}$. Find the value of $D$ if\n(a) $a = -1$ and $b = 10$;\n(b) $a = 2$ and $b = -8$.",
       "(a) $-\\frac{1}{2}$\n(b) $\\frac{1}{4}$")
cb.add(K, N, 9, 146, "Level 1", "short_answer",
       "Consider the formula $u = 7(a - 8) + 2b$. Find the value of $u$ if\n(a) $a = 8$ and $b = -3$;\n(b) $a = -2$ and $b = 6$.",
       "(a) $-6$\n(b) $-58$")
cb.add(K, N, 10, 146, "Level 1", "short_answer",
       "Consider the formula $Q = \\frac{36}{x} - 2y$. Find the value of $Q$ if\n(a) $x = 9$ and $y = 9$;\n(b) $x = -6$ and $y = -3$.",
       "(a) $-14$\n(b) $0$")
cb.add(K, N, 11, 146, "Level 1", "short_answer",
       "The taxi fare $\\$F$ for travelling $x\\text{ km}$ can be calculated by the formula $F = 9x + 24$. Find the taxi fare for travelling\n"
       "(a) $5\\text{ km}$,\n(b) $12\\text{ km}$.",
       "(a) $\\$69$\n(b) $\\$132$")
cb.add(K, N, 12, 147, "Level 1", "short_answer",
       "The figure on the right shows a parallelogram with perimeter $P\\text{ cm}$.\n"
       "(a) Write down a formula for $P$.\n"
       "(b) If $a = 7$ and $b = 9$, find the perimeter of the parallelogram.",
       "(a) $P = 2a + 2b$\n(b) $32\\text{ cm}$", figure="ex3_3_q12.png")
cb.add(K, N, 13, 147, "Level 2", "short_answer",
       "Consider the formula $S = \\frac{n(a + l)}{2}$. Find the value of $S$ if\n"
       "(a) $a = 4, l = 76$ and $n = 25$;\n(b) $a = -13, l = 24$ and $n = -18$.",
       "(a) $1000$\n(b) $-99$")
cb.add(K, N, 14, 147, "Level 2", "short_answer",
       "Using the method of substitution, find the value of the remaining unknown in each of the following formulas.\n"
       "(a) $D = b^2 - 4ac \\qquad a = -2, b = 4 \\text{ and } c = -7$\n"
       "(b) $s = ut + \\frac{1}{2}at^2 \\qquad a = -10, t = 8 \\text{ and } u = 3$\n"
       "(c) $A = \\pi r^2 + \\pi rl \\qquad \\pi = 3, r = 2 \\text{ and } l = 4$",
       "(a) $-40$\n(b) $-296$\n(c) $36$")
cb.add(K, N, 15, 147, "Level 2", "short_answer",
       "Consider the formula $T = \\frac{1}{x} - \\frac{1}{y}$. If $x = \\frac{2}{5}$ and $y = -\\frac{1}{2}$, find the value of $T$.",
       "$\\frac{9}{2}$")
cb.add(K, N, 16, 147, "Level 2", "short_answer",
       "The weights of a Chinese book and an English book are $160\\text{ g}$ and $200\\text{ g}$ respectively. There are $C$ Chinese books and $E$ English books on a bookshelf.\n"
       "(a) Write down the formula for the total weight $W\\text{ g}$ of the books on the bookshelf.\n"
       "(b) If there are $5$ Chinese books and $2$ English books on the bookshelf, find the total weight of the books on the bookshelf.",
       "(a) $W = 160C + 200E$\n(b) $1200\\text{ g}$")
cb.add(K, N, 17, 147, "Level 2", "short_answer",
       "The area $A\\text{ cm}^2$ of a circle with radius $r\\text{ cm}$ is given by $A = \\pi r^2$. (Take $\\pi = \\frac{22}{7}$.)\n"
       "(a) Find the area of a circle with radius $14\\text{ cm}$.\n"
       "(b) The volume $V\\text{ cm}^3$ of a *circular cone* with base area $A\\text{ cm}^2$ and height $h\\text{ cm}$ is given by $V = \\frac{1}{3}Ah$. Find the volume of the circular cone if its base radius is $14\\text{ cm}$ and its height is $9\\text{ cm}$.",
       "(a) $616\\text{ cm}^2$\n(b) $1848\\text{ cm}^3$", figure="ex3_3_q17.png")
cb.add(K, N, 18, 147, "Challenging", "short_answer",
       "The rental fee ($\\$X$) of a car from company $A$ is given by the formula $X = 300 + 150t$, where $t$ is the number of rental hours. Jason wants to rent a car for $8$ hours.\n"
       "(a) If Jason rents a car from company $A$, find the rental fee.\n"
       "(b) The rental fee ($\\$Y$) of a car from company $B$ is given by the formula $Y = 200t$. Should Jason rent a car from company $B$? Explain your answer.",
       "(a) $\\$1500$\n(b) No")

# ==================== 03.09 Exercise 3.4 (1 - 15) ====================
N = "03.09 Exercise 3.4"
K = "ex3_4"
cb.add(K, N, 1, 156, "Warm-up", "short_answer",
       "Consider the sequence: $12, 17, 22, 27, 32, \\dots$\n"
       "Let $T_n$ be the $n$th term of the sequence. Fill in the blanks.\n"
       "$\\text{____} = 12 \\qquad \\text{____} = 22 \\qquad T_5 = \\text{____}$",
       "$T_1, T_3, 32$")
cb.add(K, N, 2, 156, "Warm-up", "short_answer",
       "Fill in the blanks and complete the matching.\n"
       "Choices: Sequence of square numbers, Sequence of even numbers, Sequence of triangular numbers, Sequence of ____ numbers.\n"
       "(a) $1, 3, 5, 7, 9, \\dots$\n"
       "(b) $1, \\text{____}, 6, \\text{____}, 15, \\dots$\n"
       "(c) $1, 4, 9, 16, \\text{____}, \\dots$\n"
       "(d) $\\text{____}, \\text{____}, 6, 8, 10, \\dots$",
       "(a) odd\n(b) $3, 10$; triangular\n(c) $25$; square\n(d) $2, 4$; even")
cb.add(K, N, 3, 156, "Level 1", "short_answer",
       "In each of the following sequences, guess the next two terms and give an explanation.\n"
       "(a) $2, 5, 8, 11, \\dots$\n(b) $2, 6, 18, 54, \\dots$\n(c) $-20, -13, -6, 1, \\dots$\n(d) $-1, -4, -16, -64, \\dots$",
       "(a) $14, 17$\n(b) $162, 486$\n(c) $8, 15$\n(d) $-256, -1024$")
cb.add(K, N, 4, 156, "Level 1", "short_answer",
       "For each of the following, guess the number of dots in the 4th figure, and give an explanation.\n"
       "(a) Find the number of dots in the 4th figure.\n"
       "(b) Find the number of dots in the 4th figure.",
       "(a) $6$\n(b) $9$")
attach_subq_figures(cb.items[-1], {1: "ex3_4_q04a.png", 2: "ex3_4_q04b.png"})

cb.add(K, N, 5, 156, "Level 1", "short_answer",
       "In each of the following sequences, guess the next two terms and give an explanation.\n"
       "(a) $15, 11, 7, 3, \\dots$\n(b) $81, 27, 9, 3, \\dots$\n(c) $-5, -11, -17, -23, \\dots$\n(d) $-100, -10, -1, -0.1, \\dots$",
       "(a) $-1, -5$\n(b) $1, \\frac{1}{3}$\n(c) $-29, -35$\n(d) $-0.01, -0.001$")
cb.add(K, N, 6, 156, "Level 1", "short_answer",
       "In each of the following sequences, guess the values of $x$ and $y$, and give an explanation.\n"
       "(a) $4, 7, 12, 19, x, y, \\dots$\n(b) $1, 2, 8, 48, x, y, \\dots$",
       "(a) $28, 39$\n(b) $384, 3840$")
cb.add(K, N, 7, 156, "Level 1", "short_answer",
       "Write down the 12th and the 13th terms of the sequence of\n"
       "(a) odd numbers,\n(b) even numbers,\n(c) triangular numbers,\n(d) square numbers.",
       "(a) $23, 25$\n(b) $24, 26$\n(c) $78, 91$\n(d) $144, 169$")
cb.add(K, N, 8, 156, "Level 1", "short_answer",
       "In each of the following, $T_n$ is the general term of the sequence. Find the first $4$ terms of each of the following sequences.\n"
       "(a) $T_n = 3n$\n(b) $T_n = n + 4$\n(c) $T_n = 3n + 1$\n(d) $T_n = \\frac{n - 2}{n}$",
       "(a) $3, 6, 9, 12$\n(b) $5, 6, 7, 8$\n(c) $4, 7, 10, 13$\n(d) $-1, 0, \\frac{1}{3}, \\frac{1}{2}$")
cb.add(K, N, 9, 157, "Level 2", "short_answer",
       "Suppose that $T_n = \\frac{3n + 1}{2}$ is the general term of a sequence.\n"
       "(a) Find the 5th and the 7th terms of the sequence.\n"
       "(b) Is $12.5$ a term of the sequence? Explain your answer.",
       "(a) $T_5 = 8, T_7 = 11$\n(b) Yes")
cb.add(K, N, 10, 157, "Level 2", "short_answer",
       "In each of the following sequences, guess the next two terms and give an explanation.\n"
       "(a) $3, -12, 48, -192, \\dots$\n(b) $-\\frac{1}{27}, \\frac{1}{9}, -\\frac{1}{3}, 1, \\dots$\n(c) $-16, 8, -4, 2, \\dots$\n(d) $81, -54, 36, -24, \\dots$",
       "(a) $768, -3072$\n(b) $-3, 9$\n(c) $-1, \\frac{1}{2}$\n(d) $16, -\\frac{32}{3}$")
cb.add(K, N, 11, 157, "Level 2", "short_answer",
       "In each of the following, $T_n$ is the general term of the sequence. Find the first $4$ terms of each of the following sequences.\n"
       "(a) $T_n = (3 - n)(n + 4)$\n(b) $T_n = 3n^2 + 1$\n(c) $T_n = \\frac{n + 1}{2n + 3}$\n(d) $T_n = \\frac{n^2 - 3}{2}$",
       "(a) $10, 6, 0, -8$\n(b) $4, 13, 28, 49$\n(c) $\\frac{2}{5}, \\frac{3}{7}, \\frac{4}{9}, \\frac{5}{11}$\n(d) $-1, \\frac{1}{2}, 3, \\frac{13}{2}$")
cb.add(K, N, 12, 157, "Level 2", "short_answer",
       "The numbers of dots in the following figures form a sequence.\n"
       "(a) Guess the numbers of dots in the 4th figure and the 5th figure, and give an explanation.\n"
       "(b) (i) Write down the first $5$ terms of the sequence.\n"
       "(ii) Let $a_n$ be the $n$th term of the sequence. If $a_n = 4n$ for all positive integers $n$, find $a_{n-1}$ in terms of $n$.",
       "(a) $16, 20$\n(b) (i) $4, 8, 12, 16, 20$  (ii) $4n - 4$", figure="ex3_4_q12.png")
cb.add(K, N, 13, 157, "Level 2", "short_answer",
       "Suppose that the $(n + 1)$th term of a sequence is formed by adding $4$ to the $n$th term. If the 4th term of the sequence is $17$, find the 7th term of the sequence.",
       "$29$")
cb.add(K, N, 14, 157, "Level 2", "short_answer",
       "The numbers of cards owned by a group of students form a sequence. The 1st student has $4$ cards. The number of cards owned by the $(n + 1)$th student is $6$ more than that of the $n$th student. Susan claims that the first four students have $50$ cards in total. Do you agree? Explain your answer.",
       "No")
cb.add(K, N, 15, 157, "Challenging", "short_answer",
       "$a_n$ is the general term of a sequence. It is given that $a_1 = 1$ and $a_2 = 1$. The terms after the 2nd term are calculated by the formula $a_{n+2} = a_{n+1} + a_n$.\n"
       "That is, $a_3 = a_2 + a_1 = 1 + 1 = 2$, $a_4 = a_3 + a_2 = 2 + 1 = 3$, $a_5 = a_4 + a_3 = 3 + 2 = 5$.\n"
       "Find the 10th term of the sequence.",
       "$55$")

# ==================== 03.10 Chapter Quiz (1 - 14) ====================
N = "03.10 Chapter Quiz"
K = "ch3_quiz"
cb.add(K, N, 1, 158, "True-or-false", "single_choice", "$x - 3 + 3x + 5$ is identical to $(x + 3x) - (3 + 5)$.", "False", options=["True", "False"], correct=2)
cb.add(K, N, 2, 158, "True-or-false", "single_choice", "Denote the side length and the perimeter of a rhombus by $k\\text{ cm}$ and $P\\text{ cm}$ respectively. The formula for $P$ is $P = 4k$.", "True", options=["True", "False"], correct=1)
cb.add(K, N, 3, 158, "True-or-false", "single_choice", "The 8th term of the sequence of triangular numbers is $37$.", "False", options=["True", "False"], correct=2)
cb.add(K, N, 4, 158, "Multiple-choice", "single_choice",
       "Which of the following algebraic expressions represents 'divide the sum of $y$ and $10$ by the cube of $x$'?", "A",
       options=["$\\frac{y + 10}{x^3}$", "$\\frac{y + 10}{3x}$", "$\\frac{x^3}{y + 10}$", "$\\frac{3x}{y + 10}$"], correct=1)
cb.add(K, N, 5, 158, "Multiple-choice", "single_choice", "$5 - b - b =$", "D",
       options=["$5$.", "$5b^2$.", "$5 + b^2$.", "$5 - 2b$."], correct=4)
cb.add(K, N, 6, 158, "Multiple-choice", "single_choice", "$3 \\times k \\times k \\times k \\times k =$", "C",
       options=["$7k$.", "$12k$.", "$3k^4$.", "$12k^4$."], correct=3)
cb.add(K, N, 7, 158, "Multiple-choice", "single_choice",
       "Consider the formula $y = (x - 1)(2 - x)$. When $x = 3$, $y =$", "B",
       options=["$2$.", "$-2$.", "$3$.", "$-3$."], correct=2)
cb.add(K, N, 8, 158, "Multiple-choice", "single_choice",
       "Suppose that $T_n = 3 - 4n$ is the general term of a sequence. The 4th term of the sequence is", "B",
       options=["$-19$.", "$-13$.", "$13$.", "$19$."], correct=2)
cb.add(K, N, 9, 159, "Conventional", "short_answer", "Express the algebraic expression $ab - 3$ by a sentence. (2 marks)", "Subtract $3$ from the product of $a$ and $b$.")
cb.add(K, N, 10, 159, "Conventional", "short_answer", "Simplify $4(2 - 3b) - 3(2b + 1)$. (3 marks)", "$-18b + 5$")
cb.add(K, N, 11, 159, "Conventional", "short_answer", "Simplify $\\frac{5x}{18} + \\frac{6 - x}{12}$. (3 marks)", "$\\frac{7x + 18}{36}$")
cb.add(K, N, 12, 159, "Conventional", "short_answer",
       "Last month, Amy read $a$ books and Billy read $3$ books less than Amy. Express, in terms of $a$,\n"
       "(a) the number of books Billy read last month;\n"
       "(b) the total number of books Amy and Billy read last month. (3 marks)",
       "(a) $a - 3$\n(b) $2a - 3$")
cb.add(K, N, 13, 159, "Conventional", "short_answer",
       "Consider the formula $E = \\frac{3p}{2 - V}$. If $p = 50$ and $V = -4$, find the value of $E$. (3 marks)", "$25$")
cb.add(K, N, 14, 159, "Conventional", "short_answer",
       "In the figure, the 1st pattern consists of $1$ dot. For any positive integer $n$, the $(n + 1)$th pattern is formed by adding $3$ dots to the $n$th pattern.\n"
       "(a) Draw the 4th and 5th patterns.\n"
       "(b) If the $n$th pattern consists of $(3n - 2)$ dots, find the number of dots in the $(n + 2)$th pattern in terms of $n$. (3 marks)",
       "(a) （作图题，答案页略）\n(b) $3n + 4$", figure="quiz3_q14.png")

# ==================== 03.11 Revision Exercise 3 (1 - 45) ====================
N = "03.11 Revision Exercise 3"
K = "rev3"
cb.add(K, N, 1, 160, "Level 1", "short_answer",
       "Represent the following sentences or phrases by algebraic expressions.\n"
       "(a) The 4th power of $n$ plus $m$\n"
       "(b) Subtract $k$ from $h$ cubed.\n"
       "(c) The product of $x$ squared and $-4$\n"
       "(d) Divide $k$ by the square of $7$.",
       "(a) $n^4 + m$\n(b) $h^3 - k$\n(c) $-4x^2$\n(d) $\\frac{k}{49}$ (or $\\frac{k}{7^2}$)")
cb.add(K, N, 2, 160, "Level 1", "short_answer",
       "Express the following algebraic expressions in sentences.\n"
       "(a) $u^2 + v$\n(b) $-3 - n$\n(c) $-5 \\times a^3$\n(d) $x^5 \\div y$",
       "(a) Add $v$ to the square of $u$.\n(b) Subtract $n$ from $-3$.\n(c) Multiply $-5$ by the cube of $a$.\n(d) Divide the 5th power of $x$ by $y$.")
cb.add(K, N, 3, 160, "Level 1", "short_answer", "The speed of a car is $y\\text{ km/h}$. How long does the car take to travel $120\\text{ km}$? Express the answer in the unit h.", "$\\frac{120}{y}\\text{ h}$")
cb.add(K, N, 4, 160, "Level 1", "short_answer", "Yesterday, the price of each kg of grapes was $\\$k$. Today, the price of each kg of grapes is reduced by $\\$1$. Find the maximum possible weight of grapes that Mrs. Li can buy with $\\$60$ today.", "$\\frac{60}{k - 1}\\text{ kg}$")
cb.add(K, N, 5, 160, "Level 1", "short_answer", "Mr. Lee buys $n$ boxes of eggs. Each box contains $k$ eggs, but $2$ eggs in each box are rotten. Express the total number of eggs that are not rotten in terms of $n$ and $k$.", "$n(k - 2)$")
cb.add(K, N, 6, 160, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $9h - 2.5h - 8.5h$\n(b) $-3(-k + 4k)$\n(c) $-3m + 17 + 5m$\n(d) $2 + 5n - 3n - 4$",
       "(a) $-2h$\n(b) $-9k$\n(c) $2m + 17$\n(d) $2n - 2$")
cb.add(K, N, 7, 160, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $2(3x - 8)$\n(b) $(-5u - 2) \\times (-2)$\n(c) $11v - 2(3.5 + 3v)$\n(d) $4(-y + 2) - 3 + y$",
       "(a) $6x - 16$\n(b) $10u + 4$\n(c) $5v - 7$\n(d) $-3y + 5$")
cb.add(K, N, 8, 160, "Level 1", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $\\frac{a}{2} + \\frac{5a}{6}$\n(b) $-\\frac{3b}{5} + \\frac{b}{4}$\n(c) $\\frac{c}{2} + \\frac{3c}{4} - \\frac{5c}{8}$",
       "(a) $\\frac{4a}{3}$\n(b) $-\\frac{7b}{20}$\n(c) $\\frac{5c}{8}$")
cb.add(K, N, 9, 161, "Level 1", "short_answer",
       "Mandy has $x$ *stickers*. The number of stickers that Sandy has is $15$ less than $2$ times the number of stickers that Mandy has.\n"
       "(a) Find the number of stickers that Sandy has in terms of $x$.\n"
       "(b) Express the total number of stickers that Mandy and Sandy have in terms of $x$.",
       "(a) $2x - 15$\n(b) $3x - 15$")
cb.add(K, N, 10, 161, "Level 1", "short_answer",
       "Andy and Ben have $\\$x$ and $\\$2x$ respectively. The amount that Calvin has is $\\$7$ more than $4$ times the amount that Andy has.\n"
       "(a) Express the amount that Calvin has in terms of $x$.\n"
       "(b) By how much is the amount owned by Calvin more than the sum owned by Andy and Ben?",
       "(a) $\\$(4x + 7)$\n(b) $\\$(x + 7)$")
cb.add(K, N, 11, 161, "Level 1", "short_answer",
       "Consider the formula $S = 180(n - 2)$. Find the value of $S$ if\n(a) $n = 7$,\n(b) $n = 10$.",
       "(a) $900$\n(b) $1440$")
cb.add(K, N, 12, 161, "Level 1", "short_answer",
       "Consider the formula $X = \\frac{3x_1 + x_2}{4}$. Find the value of $X$ if\n"
       "(a) $x_1 = 10$ and $x_2 = -6$,\n(b) $x_1 = -3$ and $x_2 = 9$.",
       "(a) $6$\n(b) $0$")
cb.add(K, N, 13, 161, "Level 1", "short_answer", "Denote the weights of two children by $A\\text{ kg}$ and $B\\text{ kg}$. Write down the formula for the *average weight* $W\\text{ kg}$ of the two children.", "$W = \\frac{A + B}{2}$")
cb.add(K, N, 14, 161, "Level 1", "short_answer", "The number of days $N$ taken by $x$ people to complete a *construction* can be calculated by the formula $N = \\frac{24}{x} + 2$. Find the value of $N$ if the construction is completed by $8$ people.", "$5$")
cb.add(K, N, 15, 161, "Level 1", "short_answer",
       "In each of the following sequences, guess the next two terms and give an explanation.\n"
       "(a) $-2, 2, 6, 10, \\dots$\n(b) $17, 14, 11, 8, \\dots$\n(c) $3, 6, 12, 24, \\dots$\n(d) $324, 108, 36, 12, \\dots$",
       "(a) $14, 18$\n(b) $5, 2$\n(c) $48, 96$\n(d) $4, \\frac{4}{3}$")
cb.add(K, N, 16, 161, "Level 1", "short_answer",
       "Write down the 14th and the 15th terms of the sequence of\n"
       "(a) odd numbers,\n(b) even numbers,\n(c) triangular numbers,\n(d) square numbers.",
       "(a) $27, 29$\n(b) $28, 30$\n(c) $105, 120$\n(d) $196, 225$")
cb.add(K, N, 17, 162, "Level 1", "short_answer",
       "In each of the following, $T_n$ is the general term of a sequence. Find the first $3$ terms of the following sequences.\n"
       "(a) $T_n = 7n + 2$\n(b) $T_n = -4n - 6$\n(c) $T_n = 3n^2$",
       "(a) $9, 16, 23$\n(b) $-10, -14, -18$\n(c) $3, 12, 27$")
cb.add(K, N, 18, 162, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $3x \\div 5 - 5xy \\times 2 \\div y - 2.5x$\n"
       "(b) $5x - 2(x - 3y) + 24xy \\div (-4x)$",
       "(a) $-11.9x$\n(b) $3x$")
cb.add(K, N, 19, 162, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $3 + 6h - (8k + 7 - 4h)$\n(b) $-3x + 3(-2 + 5y - 2x)$",
       "(a) $-4 + 10h - 8k$\n(b) $-9x + 15y - 6$")
cb.add(K, N, 20, 162, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $\\frac{x + 1}{6} - \\frac{2x}{9}$\n(b) $\\frac{2x - 3}{18} + \\frac{5 - 4x}{12}$",
       "(a) $\\frac{-x + 3}{18}$\n(b) $\\frac{-8x + 9}{36}$")
cb.add(K, N, 21, 162, "Level 2", "short_answer",
       "Simplify each of the following expressions.\n"
       "(a) $-5[h + 2(h - 3)] - 4h$\n(b) $3[-k - 3(2 + k)] - 2(k - 4)$",
       "(a) $-19h + 30$\n(b) $-14k - 10$")
cb.add(K, N, 22, 162, "Level 2", "short_answer",
       "(a) Simplify $(17a - 5)(2)$ by removing the brackets.\n"
       "(b) Using the result of (a), or otherwise, simplify $\\frac{7a}{10} - \\frac{3a + 2}{14}$.",
       "(a) $34a - 10$\n(b) $\\frac{17a - 5}{35}$")
cb.add(K, N, 23, 162, "Level 2", "short_answer",
       "Represent the following sentences by algebraic expressions.\n"
       "(a) Multiply $m$ by $8$ and divide the product by the sum of $5$ and $n$.\n"
       "(b) Subtract $k$ from $2$ and divide the sum of $h$ and $7$ by the difference.\n"
       "(c) Add $b$ cubed to $a$ and subtract the product of $3$ and $c$ from the sum.\n"
       "(d) Divide $x$ by the product of $10$ and $y$, then subtract the quotient from $z$.",
       "(a) $\\frac{8m}{5 + n}$\n(b) $\\frac{h + 7}{2 - k}$\n(c) $a + b^3 - 3c$\n(d) $z - \\frac{x}{10y}$")
cb.add(K, N, 24, 162, "Level 2", "short_answer",
       "Consider the formula $s = \\frac{u + v}{1 + uv}$. If $u = \\frac{1}{2}$ and $v = \\frac{1}{4}$, find the value of $s$.",
       "$\\frac{2}{3}$")
cb.add(K, N, 25, 162, "Level 2", "short_answer",
       "In each of the following sequences, guess the values of $x$ and $y$, and give an explanation.\n"
       "(a) $-13, -12, -9, -4, 3, 12, x, y, \\dots$\n(b) $2, -4, 12, -48, 240, -1440, x, y, \\dots$",
       "(a) $x = 23, y = 36$\n(b) $x = 10\\,080, y = -80\\,640$")
cb.add(K, N, 26, 163, "Level 2", "short_answer",
       "In each of the following, $T_n$ is the general term of a sequence. Find the first $3$ terms of the following sequences.\n"
       "(a) $T_n = n^2 + 3n - 1$\n(b) $T_n = \\frac{n^2}{2 + n}$",
       "(a) $3, 9, 17$\n(b) $\\frac{1}{3}, 1, \\frac{9}{5}$")
cb.add(K, N, 27, 163, "Level 2", "short_answer",
       "In a rectangle, its width is $8\\text{ cm}$ less than its length. Denote the width of the rectangle by $x\\text{ cm}$. Express, in terms of $x$,\n"
       "(a) its length,\n(b) its perimeter.",
       "(a) $(x + 8)\\text{ cm}$\n(b) $(4x + 16)\\text{ cm}$", figure="rev3_q27.png")
cb.add(K, N, 28, 163, "Level 2", "short_answer",
       "Suppose $T_n = \\frac{1}{2}(5n + 1)$ is the general term of a sequence. Peter claims that $6$ is a term of the sequence. Do you agree? Explain your answer.",
       "No")
cb.add(K, N, 29, 163, "Level 2", "short_answer",
       "Tony drinks $3$ cans of tea and eats $y$ *burgers*. Suppose that Tony absorbs $x$ *calories* and $290\\,000$ calories of energy from each can of tea and each burger respectively.\n"
       "(a) Express the total energy that Tony absorbs in terms of $x$ and $y$.\n"
       "(b) Tony knows that $7000$ calories of energy is consumed by swimming for $1$ minute. Express the duration that Tony needs to swim in terms of $x$ and $y$ in order to consume all energy absorbed.",
       "(a) $(3x + 290\\,000y)\\text{ calories}$\n(b) $\\frac{3x + 290\\,000y}{7000}\\text{ minutes}$")
cb.add(K, N, 30, 163, "Level 2", "short_answer",
       "Consider the formula $P = 2a + 6b - 5c$.\n"
       "(a) If $a = 3, b = -2$ and $c = -0.5$, find the value of $P$.\n"
       "(b) If the values of $a, b$ and $c$ are all doubled, will the value of $P$ be doubled? Explain your answer.",
       "(a) $-3.5$\n(b) Yes")
cb.add(K, N, 31, 163, "Level 2", "short_answer",
       "The weights of cookies $P, Q$ and $R$ are $8\\text{ g}, 10\\text{ g}$ and $5\\text{ g}$ respectively. Suppose that there are $p$ cookie $P$, $q$ cookie $Q$ and $r$ cookie $R$.\n"
       "(a) Write down the formula for the total weight $W\\text{ g}$ of all the cookies.\n"
       "(b) If $p = 5, q = 7$ and $r = 8$, find the average weight of a cookie.",
       "(a) $W = 8p + 10q + 5r$\n(b) $7.5\\text{ g}$")
cb.add(K, N, 32, 164, "Level 2", "short_answer",
       "A bookstore sells posters at the price of $\\$60$ each. The printing cost of $m$ posters is $\\$100\\,000$. Let $\\$I$ be the income of selling $n$ posters. Let $\\$C$ be the average printing cost of a poster.\n"
       "(a) Write down the formula for $I$ in terms of $n$.\n"
       "(b) Write down the formula for $C$ in terms of $m$.\n"
       "(c) Let $\\$P$ be the profit of selling $n$ posters. It is given that $P = I - Cn$.\n"
       "(i) Write down the formula for $P$ in terms of $m$ and $n$.\n"
       "(ii) It is given that $m = 2000$. Find the profit of selling $500$ posters.",
       "(a) $I = 60n$\n"
       "(b) $C = \\frac{100\\,000}{m}$\n"
       "(c) (i) $P = 60n - \\frac{100\\,000n}{m}$  (ii) $\\$5000$")
cb.add(K, N, 33, 164, "Level 2", "short_answer",
       "The formula for converting temperatures in *degrees Celsius* $C$ (in $^{\\circ}\\text{C}$) to *degrees Fahrenheit* $F$ (in $^{\\circ}\\text{F}$) is given by $F = \\frac{9}{5}C + 32$.\n"
       "(a) Convert $37.5$ degrees Celsius to degrees Fahrenheit.\n"
       "(b) Convert $102.2$ degrees Fahrenheit to degrees Celsius.\n"
       "(c) A person has a low-grade fever if his/her body temperature lies between $37.5^{\\circ}\\text{C}$ and $39^{\\circ}\\text{C}$. Suppose that Peter's body temperature is $100.4^{\\circ}\\text{F}$. Does Peter have a low-grade fever? Explain your answer.",
       "(a) $99.5^{\\circ}\\text{F}$\n(b) $39^{\\circ}\\text{C}$\n(c) Yes")
cb.add(K, N, 34, 164, "Challenging", "short_answer",
       "(a) Simplify $4(n + 1) - 5$.\n"
       "(b) It is given that the $(n + 1)$th term of a sequence is $4n - 1$. Find the $n$th term of the sequence.",
       "(a) $4n - 1$\n(b) $4n - 5$")
cb.add(K, N, 35, 164, "Challenging", "short_answer",
       "(a) For each of the following general terms of sequences, write down the first four terms of the sequence.\n"
       "(i) $d_n = 0.2n + 2$  (ii) $f_n = 1.7n + 24$\n"
       "(b) The taxi fare depends on the distance travelled. The taxi fare for the first $2\\text{ km}$ or less is $\\$24$ and the taxi fare for every subsequent $0.2\\text{ km}$ is $\\$1.7$. The following table shows the distance travelled (starting from $2.2\\text{ km}$) and the corresponding taxi fare.\n"
       "It is given that the values of the distance travelled ($2.2, 2.4, 2.6, \\dots$) form a sequence with general term $0.2n + 2$ and the values of the taxi fares ($25.7, 27.4, 29.1, \\dots$) form a sequence with general term $1.7n + 24$.\n"
       "(i) Find the taxi fare if the distance travelled is $5.8\\text{ km}$.\n"
       "(ii) Someone claims that the taxi fare can be exactly $\\$70$. Do you agree? Explain your answer.",
       "(a) (i) $2.2, 2.4, 2.6, 2.8$  (ii) $25.7, 27.4, 29.1, 30.8$\n"
       "(b) (i) $\\$56.3$  (ii) No")
attach_subq_figures(cb.items[-1], {2: "rev3_q35.png"})

cb.add(K, N, 36, 165, "Multiple-choice", "single_choice",
       "Which of the following algebraic expressions is identical to $-x^4$?", "B",
       options=["$-(x + x + x + x)$", "$-(x \\times x \\times x \\times x)$", "$(-x) + (-x) + (-x) + (-x)$", "$(-x)(-x)(-x)(-x)$"], correct=2)
cb.add(K, N, 37, 165, "Multiple-choice", "single_choice",
       "Which of the following algebraic expressions represents 'Subtract $a$ from $b$, then subtract $c$ from the difference.'?", "B",
       options=["$a - b - c$", "$b - a - c$", "$c - a - b$", "$c - b - a$"], correct=2)
cb.add(K, N, 38, 165, "Multiple-choice", "single_choice",
       "There are $p$ apples in each box of apples. Helen buys $6$ boxes and discovers that $14$ apples are rotten. Find the number of apples that are not rotten.", "C",
       options=["$p - 14$", "$p + 14$", "$6p - 14$", "$6p + 14$"], correct=3)
cb.add(K, N, 39, 165, "Multiple-choice", "single_choice",
       "Which of the following must be true?\n"
       "I. $5x + 4 = 9x$\n"
       "II. $6x - 4(2x - 3) = 12 - 2x$\n"
       "III. $-5[4x - 3(2x + 3)] = 10x + 45$", "D",
       options=["I only", "II only", "I and III only", "II and III only"], correct=4)
cb.add(K, N, 40, 165, "Multiple-choice", "single_choice",
       "Denote the base, height and area of a triangle by $x, y$ and $z$ respectively. The formula of the area of the triangle is", "C",
       options=["$x = \\frac{yz}{2}$.", "$y = \\frac{xz}{2}$.", "$z = \\frac{xy}{2}$.", "$z = \\frac{x + y}{2}$."], correct=3)
cb.add(K, N, 41, 165, "Multiple-choice", "single_choice", "$2y^2 + 3y^2 =$", "A",
       options=["$5y^2$.", "$6y^2$.", "$5y^4$.", "$6y^4$."], correct=1)
cb.add(K, N, 42, 165, "Multiple-choice", "single_choice",
       "Consider $S = v^2 - u^2$. If $v = 2a$ and $u = 3a$, then $S =$", "A",
       options=["$-5a^2$.", "$-a^2$.", "$-5$.", "$-1$."], correct=1)
cb.add(K, N, 43, 165, "Multiple-choice", "single_choice",
       "Which of the following numbers is a term in both the sequences of square numbers and triangular numbers?", "B",
       options=["$28$", "$36$", "$49$", "$64$"], correct=2)
cb.add(K, N, 44, 165, "Multiple-choice", "single_choice",
       "The general term of a sequence is $T_n = -4n + 8$. The sum of the 4th and 5th terms of the sequence is", "D",
       options=["$-8$.", "$-12$.", "$-16$.", "$-20$."], correct=4)
cb.add(K, N, 45, 165, "Multiple-choice", "single_choice",
       "In the figure, the 1st pattern consists of $4$ dots. For any positive integer $n$, the $(n + 1)$th pattern is formed by adding $4$ dots to the $n$th pattern. Find the number of dots in the 6th pattern.", "B",
       options=["$20$", "$24$", "$28$", "$32$"], correct=2, figure="rev3_q45.png")

# ==================== 03.12 Investigation Task (1 - 3) ====================
N = "03.12 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 166, "Investigation Task", "short_answer",
       "The first $10$ terms of the Fibonacci sequence are $1, 1, 2, 3, 5$, ____, ____, ____, ____ and ____.",
       "$8, 13, 21, 34, 55$")
cb.add(K, N, 2, 166, "Investigation Task", "short_answer",
       "The following shows the steps of constructing the Phi grid by using the first $5$ terms of the Fibonacci sequence. Construct squares with sides equal to the terms of the Fibonacci sequence.\n"
       "The purple dashed lines form symmetric Grids $1$ and $2$.\n"
       "(a) Find the values of $\\frac{a}{b}$ and $\\frac{m}{n}$ in Grids $1$ and $2$.\n"
       "(b) Hence, by using the relationship between the Fibonacci sequence and the value $\\frac{a}{b}$ of the grids, find the values of $\\frac{a}{b}$ in Grids $3, 4$ and $5$.",
       "(a) Grid $1$: $\\frac{a}{b} = 2, \\frac{m}{n} = 1$; Grid $2$: $\\frac{a}{b} = 1.5, \\frac{m}{n} = 2$\n"
       "(b) Grid $3$: $1\\frac{2}{3}$, Grid $4$: $1.6$, Grid $5$: $1.625$", figure="inv3_q2.png")
cb.add(K, N, 3, 166, "Investigation Task", "short_answer",
       "If we keep adding squares to form new grids, the value of $\\frac{a}{b}$ will be close to ____.",
       "the golden ratio (or $1.618$)")

cb.save("教图 创新数学 1A · Chapter 3 (Algebraic Expressions)", update_manifest=False)
