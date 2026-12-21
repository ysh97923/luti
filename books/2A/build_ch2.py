import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2A", "ch2", "figures")
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

set_source(PDF_PATH, PAGES_3X)

# Each tuple: (qid, page_3x, [x1, y1, x2, y2], filename, desc, pad)
CROP_SPECS = [
    ("ch2_ex2_0_03", 47, [655, 303, 922, 472], "ex2_0_q03.png", "Ex 2.0 Q3 coordinate plane P, Q", 16),
    ("ch2_ex2_0_06", 47, [655, 750, 922, 952], "ex2_0_q06.png", "Ex 2.0 Q6 coordinate plane A, B, C, D", 16),
    ("ch2_cc2_04", 51, [615, 795, 875, 902], "cc2_q04.png", "CC2 #4 graph of x+3y=6", 16),
    ("ch2_cw2_3", 52, [718, 165, 940, 298], "cw2_3.png", "Classwork 2.3 graph of 2x+3y=12", 16),
    ("ch2_ex2_1_12", 55, [112, 385, 306, 478], "ex2_1_q12.png", "Ex 2.1 Q12 graph of 2x+5y=9", 16),
    ("ch2_ex2_1_13", 55, [402, 385, 560, 526], "ex2_1_q13.png", "Ex 2.1 Q13 graph of 3x-2y=-10", 16),
    ("ch2_ex2_1_14", 55, [675, 380, 825, 498], "ex2_1_q14.png", "Ex 2.1 Q14 graph of y=2x-6", 16),
    ("ch2_ex2_1_20", 55, [675, 756, 925, 896], "ex2_1_q20.png", "Ex 2.1 Q20 graph of 3x+5y+15=0", 16),
    ("ch2_ex2_1_27", 56, [725, 772, 950, 910], "ex2_1_q27.png", "Ex 2.1 Q27 graph of 2x+3y=6", 16),
    ("ch2_ex2_1_29", 57, [650, 148, 925, 265], "ex2_1_q29.png", "Ex 2.1 Q29 graph of 2x-ay=-8", 16),
    ("ch2_ex2_1_30", 57, [678, 290, 922, 435], "ex2_1_q30.png", "Ex 2.1 Q30 graph of ax+by=4", 16),
    ("ch2_cc3_01", 59, [122, 240, 365, 428], "cc3_q01.png", "CC3 #1 graphical method", 14),
    ("ch2_cc3_02", 59, [405, 240, 648, 428], "cc3_q02.png", "CC3 #2 graphical method", 14),
    ("ch2_cw2_6", 60, [658, 218, 932, 376], "cw2_6.png", "Classwork 2.6 graph of 5x-3y=15", 14),
    ("ch2_cons2_01", 62, [235, 152, 858, 358], "cons2_q01_ab.png", "Consolidation 2 #1 Figures (a) & (b)", 16),
    ("ch2_cons2_02", 62, [708, 708, 952, 862], "cons2_q02.png", "Consolidation 2 #2 graphs", 14),
    ("ch2_ex2_2_01", 63, [650, 148, 922, 330], "ex2_2_q01.png", "Ex 2.2 Q1 graphs", 14),
    ("ch2_ex2_2_02", 63, [675, 340, 922, 492], "ex2_2_q02.png", "Ex 2.2 Q2 graphs", 14),
    ("ch2_ex2_2_03", 63, [632, 505, 922, 695], "ex2_2_q03.png", "Ex 2.2 Q3 graphs", 14),
    ("ch2_ex2_2_04", 63, [650, 708, 922, 860], "ex2_2_q04.png", "Ex 2.2 Q4 graphs", 14),
    ("ch2_ex2_2_05", 64, [662, 68, 950, 294], "ex2_2_q05.png", "Ex 2.2 Q5 graphs", 14),
    ("ch2_ex2_2_06", 64, [662, 312, 950, 502], "ex2_2_q06.png", "Ex 2.2 Q6 graphs", 14),
    ("ch2_ex2_2_12", 65, [658, 502, 922, 706], "ex2_2_q12.png", "Ex 2.2 Q12 graphs", 14),
    ("ch2_ex2_2_13", 65, [658, 756, 922, 958], "ex2_2_q13.png", "Ex 2.2 Q13 three lines L1, L2, L3", 14),
    ("ch2_cons5_02", 80, [768, 545, 952, 622], "cons5_q02.png", "Consolidation 5 #2 rectangle ABCD", 16),
    ("ch2_ex2_5_07", 81, [422, 492, 610, 568], "ex2_5_q07.png", "Ex 2.5 Q7 rectangle x cm by y cm", 16),
    ("ch2_ex2_5_17", 82, [452, 212, 638, 308], "ex2_5_q17.png", "Ex 2.5 Q17 isosceles triangle ABC", 16),
    ("ch2_ex2_5_18", 82, [434, 355, 658, 442], "ex2_5_q18.png", "Ex 2.5 Q18 trapezium ABCD", 16),
    ("ch2_ex2_5_19", 82, [434, 474, 658, 570], "ex2_5_q19.png", "Ex 2.5 Q19 straight line AOC", 16),
    ("ch2_ex2_5_32", 83, [650, 424, 922, 522], "ex2_5_q32.png", "Ex 2.5 Q32 equilateral triangle", 16),
    ("ch2_quiz_02", 84, [268, 272, 562, 426], "quiz_q02.png", "Chapter Quiz Q2 graph", 16),
    ("ch2_quiz_04", 84, [140, 545, 592, 750], "quiz_q04_opts.png", "Chapter Quiz Q4 options A-D", 16),
    ("ch2_quiz_06", 85, [675, 68, 922, 222], "quiz_q06.png", "Chapter Quiz Q6 graphs", 14),
    ("ch2_rev2_05", 86, [708, 418, 952, 606], "rev2_q05.png", "Rev 2 Q5 graph of 3x+2y=12", 14),
    ("ch2_rev2_06", 86, [682, 642, 952, 756], "rev2_q06.png", "Rev 2 Q6 graphs", 14),
    ("ch2_rev2_07", 86, [662, 772, 952, 926], "rev2_q07.png", "Rev 2 Q7 graphs", 14),
    ("ch2_rev2_08", 87, [632, 68, 922, 290], "rev2_q08.png", "Rev 2 Q8 graphs", 14),
    ("ch2_rev2_38", 89, [662, 198, 922, 316], "rev2_q38.png", "Rev 2 Q38 cube", 16),
    ("ch2_rev2_43", 90, [140, 98, 390, 286], "rev2_q43.png", "Rev 2 Q43 graphs", 14),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=pad, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    os.path.join(ROOT, "workspaces", "2A", "verify_sheets", "verify_ch2"),
    per_sheet=6,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(2, "02 Simultaneous Equations", "ch2", "2A")

# ==================== 02.01 Review Quiz (1) ====================
N = "02.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 46, "Review Quiz", "short_answer",
       "Solve the following equations.\n(a) $-2(x + 3) + x = -10$\n(b) $7r - (-r + 3) = 1$",
       "(a) $4$\n(b) $\\frac{1}{2}$")

# ==================== 02.02 Exercise 2.0 (1 - 6) ====================
N = "02.02 Exercise 2.0"
K = "ex2_0"
ex2_0_items = [
    (1, 47, "Level 1", "short_answer",
     "Solve the following equations.\n(a) $2(x + 4) = 14$\n(b) $3(x - 3) = -15$\n(c) $-5(2x - 3) = 25$\n(d) $-4(-5x - 6) = -76$",
     "(a) $3$\n(b) $-2$\n(c) $-1$\n(d) $-5$", None),
    (2, 47, "Level 1", "short_answer",
     "Solve the following equations.\n(a) $2(x + 6) - 7x = 27$\n(b) $7(3 - 2x) = -34 - 3x$\n(c) $4x - 3(3x - 4) = 17$\n(d) $-2x - (4x + 8) = 10$",
     "(a) $-3$\n(b) $5$\n(c) $-1$\n(d) $-3$", None),
    (3, 47, "Level 1", "short_answer",
     "(a) Plot $P(4, 3)$ and $Q(-2, -3)$ on the given rectangular coordinate plane.\n(b) Join $PQ$. Write down the coordinates of the point of intersection of $PQ$ and the $y$-axis.",
     "(a) Plot points on coordinate plane.\n(b) $(0, -1)$", "ex2_0_q03.png"),
    (4, 47, "Level 2", "short_answer",
     "Solve the following equations.\n(a) $-3\\left(\\frac{2x}{3}\\right) + 4x = 8$\n(b) $4y - 8\\left(\\frac{5y}{2}\\right) = 32$\n(c) $5x + 2\\left(\\frac{4x}{3}\\right) = -23$\n(d) $5\\left(-\\frac{7y}{2}\\right) + 12y = -33$",
     "(a) $4$\n(b) $-2$\n(c) $-3$\n(d) $6$", None),
    (5, 47, "Level 2", "short_answer",
     "Solve the following equations.\n(a) $2\\left(\\frac{2x - 1}{3}\\right) - 5x = 36$\n(b) $-4\\left(\\frac{y + 5}{3}\\right) + 6y = -16$\n(c) $11x - 5\\left(\\frac{3 + 7x}{4}\\right) = 12$\n(d) $-8y + 3\\left(\\frac{5y - 4}{2}\\right) = -10$",
     "(a) $-10$\n(b) $-2$\n(c) $7$\n(d) $8$", None),
    (6, 47, "Level 2", "short_answer",
     "(a) Plot $A(2, 6)$, $B(-3, 4)$, $C(4, -2)$ and $D(6, 1)$ on the given rectangular coordinate plane.\n(b) Join $AC$ and $BD$. Write down the coordinates of the point of intersection of $AC$ and $BD$.",
     "(a) Plot points on coordinate plane.\n(b) $(3, 2)$", "ex2_0_q06.png"),
]
for qn, pg, lv, qt, st, an, fig in ex2_0_items:
    cb.add(K, N, qn, pg, lv, qt, st, an, figure=fig)

# ==================== 02.03 Quick Drill (1) ====================
N = "02.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 67, "Quick Drill", "short_answer",
       "Solve the simultaneous equations $\\begin{cases} x = y + 3 \\\\ 4x + y = 7 \\end{cases}$ by the method of substitution.",
       "$x = 2, y = -1$")

# ==================== 02.04 Test Yourself (1) ====================
N = "02.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 67, "Test Yourself", "short_answer",
       "Solve the simultaneous equations $\\begin{cases} y = x + 3 \\\\ 3x + 2y = -19 \\end{cases}$ by the method of substitution.",
       "$x = -5, y = -2$")

# ==================== 02.05 Classwork (2.1 - 2.18) ====================
N = "02.05 Classwork"
K = "classwork"
cw_rows = [
    (1, 49, "[Classwork 2.1] Determine whether each of the following is a solution of the equation $3x + y = 10$.\n(a) $(9, 3)$\n(b) $(3, 1)$", "(a) No\n(b) Yes", None),
    (2, 49, "[Classwork 2.2] If $(a, 5)$ is a solution of $2x + 3y = 7$, find the value of $a$.", "$-4$", None),
    (3, 52, "[Classwork 2.3] In the figure, $C$ is a point on the graph of the equation $2x + 3y = 12$. Find the coordinates of $C$.", "$(3, 2)$", "cw2_3.png"),
    (4, 52, "[Classwork 2.4] Without drawing the graphs, determine whether $A(1, -3)$ lies on the graphs of the following equations.\n(a) $5x - y = 8$\n(b) $x + 2y = 2$", "(a) Yes\n(b) No", None),
    (5, 53, "[Classwork 2.5] Consider the equation $2x - y = 2$.\n(a) Draw the graph of the equation $2x - y = 2$ on the given rectangular coordinate plane.\n(b) Using the graph drawn in (a), answer the following questions.\n(i) If $Q(-1, b)$ lies on the graph, find the value of $b$.\n(ii) Is $(0, 1)$ a solution of the equation $2x - y = 2$? Explain your answer.", "(a) Draw the line through $(0, -2)$ and $(1, 0)$.\n(b) (i) $-4$  (ii) No", None),
    (6, 60, "[Classwork 2.6] The figure shows the graph of the equation $5x - 3y = 15$.\n(a) Draw the graph of the equation $2x + 3y = 6$ on the same coordinate plane.\n(b) Solve the simultaneous equations $\\begin{cases} 5x - 3y = 15 \\\\ 2x + 3y = 6 \\end{cases}$ graphically.", "(a) Draw the line through $(0, 2)$ and $(3, 0)$.\n(b) $x = 3, y = 0$", "cw2_6.png"),
    (7, 61, "[Classwork 2.7] Solve the simultaneous equations $\\begin{cases} x - 2y = 0 \\\\ x + 4y = 8 \\end{cases}$ graphically. Give the answer correct to the nearest $0.1$.", "$x = 2.7, y = 1.3$", None),
    (8, 67, "[Classwork 2.8] Solve the simultaneous equations $\\begin{cases} x - y = 3 \\\\ 3x + 4y = 2 \\end{cases}$ by the method of substitution.", "$x = 2, y = -1$", None),
    (9, 68, "[Classwork 2.9] Solve the simultaneous equations $3x - 5y = 5x - 6y = 7$ by the method of substitution.", "$x = -1, y = -2$", None),
    (10, 68, "[Classwork 2.10] Solve the simultaneous equations $\\begin{cases} 4x + y = 6 \\\\ 12x + 3y = 14 \\end{cases}$ by the method of substitution.", "No solutions", None),
    (11, 69, "[Classwork 2.11] Find the number of solutions of the simultaneous equations $\\begin{cases} x - 3y = 4 \\\\ 2x - 6y = 8 \\end{cases}$ by the method of substitution.", "Infinitely many solutions", None),
    (12, 73, "[Classwork 2.12] Solve the simultaneous equations $\\begin{cases} 5x + 2y = 6 \\\\ 3x + 2y = 2 \\end{cases}$ by the method of elimination.", "$x = 2, y = -2$", None),
    (13, 73, "[Classwork 2.13] Solve the simultaneous equations $\\begin{cases} 4x - y = 6 \\\\ -3x + 4y = 2 \\end{cases}$ by the method of elimination.", "$x = 2, y = 2$", None),
    (14, 74, "[Classwork 2.14] Solve the simultaneous equations $\\begin{cases} 3x + 2y = 10 \\\\ 5x - 3y = 4 \\end{cases}$ by the method of elimination.", "$x = 2, y = 2$", None),
    (15, 78, "[Classwork 2.15] The sum of two numbers is $45$ and the larger number is $4$ times the smaller number. Find the two numbers.", "$9, 36$", None),
    (16, 79, "[Classwork 2.16] Simon has some $\\$2$ and $\\$5$ coins. If the total number of coins is $50$ and their total value is $\\$145$, find the number of $\\$5$ coins.", "$15$", None),
    (17, 79, "[Classwork 2.17] Marco is $8$ years younger than Tom. $6$ years later, the sum of the age of Tom and $2$ times the age of Marco will be $47$. Find the sum of the present ages of Marco and Tom.", "$22$", None),
    (18, 80, "[Classwork 2.18] Susan and Paul have some marbles. The number of marbles that Susan has is $40\\%$ less than that Paul has. If Susan has $34$ less marbles than Paul, find the total number of marbles they have.", "$136$", None),
]
for qn, pg, st, an, fig in cw_rows:
    cb.add(K, N, qn, pg, "Classwork", "short_answer", st, an, figure=fig, title_num=f"#2.{qn}")

# ==================== 02.06 Concept Check (1 - 16) ====================
N = "02.06 Concept Check"
K = "concept_check"
cc_idx = 0
def add_cc(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cc_idx
    cc_idx += 1
    cb.add(K, N, cc_idx, pg, "Concept Check", qtype, st, an, options=options, correct=correct, figure=figure)

# CC 1 (p.48)
add_cc(48, "single_choice", "[CC1 #1] Determine whether $x + 5x = 14$ is a linear equation in two unknowns.", "No", options=["Yes", "No"], correct=2)
add_cc(48, "single_choice", "[CC1 #2] Determine whether $3a - 7b = -2$ is a linear equation in two unknowns.", "Yes", options=["Yes", "No"], correct=1)
add_cc(48, "single_choice", "[CC1 #3] Determine whether $y^2 + 3y = 5$ is a linear equation in two unknowns.", "No", options=["Yes", "No"], correct=2)
add_cc(48, "single_choice", "[CC1 #4] Determine whether $x - 3y = 5xy$ is a linear equation in two unknowns.", "No", options=["Yes", "No"], correct=2)
add_cc(48, "single_choice", "[CC1 #5] Determine whether $-5k - 3h + 18 = 0$ is a linear equation in two unknowns.", "Yes", options=["Yes", "No"], correct=1)
add_cc(48, "single_choice", "[CC1 #6] Determine whether $6a - b^2 = -4$ is a linear equation in two unknowns.", "No", options=["Yes", "No"], correct=2)
# CC 2 (p.51)
add_cc(51, "short_answer", "[CC2 #1] Complete the table for $y = x - 1$ with $x = -1, 0, 1$ and draw its graph.", "$x = -1, 0, 1$; $y = -2, -1, 0$")
add_cc(51, "short_answer", "[CC2 #2] Complete the table for $y = 4x - 2$ with $x = 0, 1, 2$ and draw its graph.", "$x = 0, 1, 2$; $y = -2, 2, 6$")
add_cc(51, "short_answer", "[CC2 #3] Complete the table for $2x + y = 5$ with $x = 0, 1, 3$ and draw its graph.", "$x = 0, 1, 3$; $y = 5, 3, -1$")
add_cc(51, "short_answer", "[CC2 #4] The figure shows the graph of the equation $x + 3y = 6$ and four points. Determine whether each of the following is a solution of the equation $x + 3y = 6$.\n(a) $(3, 1)$\n(b) $(-3, 3)$\n(c) $(1, 2)$\n(d) $(-1, 2)$", "(a) Yes\n(b) Yes\n(c) No\n(d) No", figure="cc2_q04.png")
# CC 3 (p.59)
add_cc(59, "short_answer", "[CC3 #1] Solve the simultaneous equations $\\begin{cases} 2x + y = 5 \\\\ -3x + 4y = 9 \\end{cases}$ graphically.", "$(1, 3)$", figure="cc3_q01.png")
add_cc(59, "short_answer", "[CC3 #2] Solve the simultaneous equations $\\begin{cases} y - x = 3 \\\\ 2y - x = 4 \\end{cases}$ graphically.", "$(-2, 1)$", figure="cc3_q02.png")
# CC 4 (p.72)
add_cc(72, "short_answer", "[CC4 #1] Determine whether the unknown is eliminated by addition ($+$) or subtraction ($-$) for $\\begin{cases} x + y = 5 \\\\ x - 2y = 2 \\end{cases}$.\nEliminate $x$ by $(1)$ ___ $(2)$ or $(2)$ ___ $(1)$.", "$-, -$",)
add_cc(72, "short_answer", "[CC4 #2] Determine whether the unknown is eliminated by addition ($+$) or subtraction ($-$) for $\\begin{cases} 2x + y = 2 \\\\ 5x - y = 5 \\end{cases}$.\nEliminate $y$ by $(1)$ ___ $(2)$ or $(2)$ ___ $(1)$.", "$+, +$")
add_cc(72, "short_answer", "[CC4 #3] Determine whether the unknown is eliminated by addition ($+$) or subtraction ($-$) for $\\begin{cases} 2x + y = 2 \\\\ 2x - y = 5 \\end{cases}$.\nEliminate $x$ by $(1)$ ___ $(2)$ or $(2)$ ___ $(1)$.\nEliminate $y$ by $(1)$ ___ $(2)$ or $(2)$ ___ $(1)$.", "$-, -, +, +$")
# CC 5 (p.78)
add_cc(78, "short_answer", "[CC5 #1] The price of $4$ rubbers and $2$ rulers is $\\$26$, while the price of $2$ rubbers and $3$ rulers is $\\$23$. Let $\\$x$ and $\\$y$ be the prices of a rubber and a ruler respectively. Write down a pair of simultaneous equations in $x$ and $y$.", "$\\begin{cases} 4x + 2y = 26 \\\\ 2x + 3y = 23 \\end{cases}$")

# ==================== 02.07 Consolidation (1 - 8) ====================
N = "02.07 Consolidation"
K = "consolidation"
cs_idx = 0
def add_cs(pg, st, an, figure=None):
    global cs_idx
    cs_idx += 1
    cb.add(K, N, cs_idx, pg, "Consolidation", "short_answer", st, an, figure=figure)

# C1 (p.53)
add_cs(53, "[C1 #1] Consider the equations $2x + y = 3$ and $3x + 4y = 2$.\n(a) Determine whether each of the following ordered pairs is one of the solutions: $(0, 3)$, $\\left(0, \\frac{1}{2}\\right)$, $(2, -1)$, $\\left(1, -\\frac{1}{2}\\right)$.\n(i) $2x + y = 3$\n(ii) $3x + 4y = 2$\n(b) If $(a, 0)$ is a solution of the equation $2x + y = 3$, does it lie on the graph of the equation $3x + 4y = 2$? Explain your answer.",
       "(a) (i) Yes, no, yes, no\n(ii) No, yes, yes, no\n(b) No")
# C2 (p.62)
add_cs(62, "[C2 #1] Figure (a) shows the graphs of the equations $2x - y = 6$ and $x - y = 4$. Figure (b) shows the graphs of the equations $2x - y = 6$ and $5x - y = 0$.\n(a) Consider $A(3, 1)$, $B(4, 0)$, $C(1, 5)$, $D(0, 0)$ and $E(0, -4)$. Determine which points lie on the graphs of the following equations.\n(i) $x - y = 4$\n(ii) $5x - y = 0$\n(b) Draw the graphs of the equations $x - y = 4$ and $5x - y = 0$ on the given rectangular coordinate plane.\n(c) Hence, solve the simultaneous equations $\\begin{cases} x - y = 4 \\\\ 5x - y = 0 \\end{cases}$ graphically.",
       "(a) (i) $B, E$\n(ii) $C, D$\n(b) Draw the two straight lines.\n(c) $(-1, -5)$", figure="cons2_q01_ab.png")
add_cs(62, "[C2 #2] The figure shows the graphs of the simultaneous equations $\\begin{cases} 5x - 13y = 24 \\\\ 5x - 7y = 6 \\end{cases}$. Jack claims that there is no solution because the graphs do not intersect at a point. Do you agree? Explain your answer.",
       "No", figure="cons2_q02.png")
# C3 (p.69)
add_cs(69, "[C3 #1] Hugo and Tina are trying to solve the simultaneous equations $\\begin{cases} 2x = y + 6 \\\\ 4x - y = -10 \\end{cases}$ by the method of substitution. Hugo makes $x$ the subject and Tina makes $y$ the subject.\n(a) Solve the simultaneous equations by Hugo's method.\n(b) Solve the simultaneous equations by Tina's method.",
       "(a) $x = -8, y = -22$\n(b) $x = -8, y = -22$")
# C5 (p.80)
add_cs(80, "[C5 #1] If the numerator of a fraction is increased by $17$, the fraction becomes $1$. If $3$ is subtracted from the numerator, the resulting fraction can be simplified to $\\frac{1}{3}$. Find the original fraction.",
       "$\\frac{13}{30}$")
add_cs(80, "[C5 #2] In the figure, the perimeter of rectangle $ABCD$ is $36\\text{ cm}$. It is given that $AB$ is $6\\text{ cm}$ longer than $BC$.\n(a) Find the lengths of $AB$ and $BC$.\n(b) Hence, find the area of $ABCD$.",
       "(a) $AB = 12\\text{ cm}, BC = 6\\text{ cm}$\n(b) $72\\text{ cm}^2$", figure="cons5_q02.png")
add_cs(80, "[C5 #3] Refer to the Open Problem (p. 2.2). In the inter-school basketball league, each team gains $3$ points for a win and $1$ point for a loss. Each team plays $15$ games and the champion gains a total of $39$ points. Solve the problem by setting up a pair of simultaneous equations.",
       "$12$")
add_cs(80, "[C5 #4] Consider a rectangle of length $x\\text{ cm}$ and width $y\\text{ cm}$. When the length is decreased by $4\\text{ cm}$ and the width is increased by $3\\text{ cm}$, it becomes a square with the same area as the original rectangle.\n(a) According to the above scenario, find the length and the width of the rectangle.\n(b) Hence, find the area of the square.",
       "(a) Length $= 16\\text{ cm}$, width $= 9\\text{ cm}$\n(b) $144\\text{ cm}^2$")

# ==================== 02.08 Exercise 2.1 (1 - 32) ====================
N = "02.08 Exercise 2.1"
K = "ex2_1"
ex2_1_items = [
    (1, 54, "Warm-up", "short_answer",
     "Determine whether each of the following is a linear equation in two unknowns.\n(a) $2x + 3y = 5z$\n(b) $2x + 4y = 2y$\n(c) $2x - 3 = 7x$\n(d) $2x = 7y$\n(e) $5x = 3y^2$\n(f) $3xy = 7x - 2y$",
     "(a) No\n(b) Yes\n(c) No\n(d) Yes\n(e) No\n(f) No", None),
    (2, 54, "Warm-up", "short_answer",
     "Determine whether each of the following is true or false.\n(a) If $(a, b)$ lies on the graph of an equation, then $(a, b)$ is a solution of the equation.\n(b) If $(a, b)$ is a solution of an equation, then $(a, b)$ lies on the graph of the equation.",
     "(a) True\n(b) True", None),
    (3, 54, "Level 1", "short_answer",
     "Complete the following tables such that the ordered pairs satisfy the given equations.\n(a) $y = x + 4$ ($x = 0, 1, 2$)\n(b) $y = 2x - 5$ ($x = 0, 2, 4$)\n(c) $y = 3 - 4x$ ($x = -2, 0, 2$)\n(d) $x + y = 0$ ($x = -1, 0, 1$)\n(e) $x - 3y = 3$ ($y = -1, 0, 1$)\n(f) $2x - 3y = 6$ ($x = -2, 2$ and $y = 0$)",
     "(a) $y = 4, 5, 6$\n(b) $y = -5, -1, 3$\n(c) $y = 11, 3, -5$\n(d) $y = 1, 0, -1$\n(e) $x = 0, 3, 6$\n(f) $x = -2, 3, 2$; $y = -\\frac{10}{3}, 0, -\\frac{2}{3}$", None),
    (4, 54, "Level 1", "short_answer",
     "Determine whether each of the following is a solution of the equation $3x + 4y = 18$.\n(a) $(3, 2)$\n(b) $(10, -3)$",
     "(a) No\n(b) Yes", None),
    (5, 54, "Level 1", "short_answer",
     "Determine whether each of the following is a solution of the equation $3x = 5y - 6$.\n(a) $(-1, 2)$\n(b) $(-7, -3)$",
     "(a) No\n(b) Yes", None),
    (6, 54, "Level 1", "short_answer", "Complete the table for $y = 2x - 1$ ($x = -1, 0, 1$) and draw its graph.", "$y = -3, -1, 1$", None),
    (7, 54, "Level 1", "short_answer", "Complete the table for $y = 3x + 2$ ($x = -2, -1, 0$) and draw its graph.", "$y = -4, -1, 2$", None),
    (8, 54, "Level 1", "short_answer", "Complete the table for $y = \\frac{4}{3}x$ ($x = -3, 0, 3$) and draw its graph.", "$y = -4, 0, 4$", None),
    (9, 55, "Level 1", "short_answer", "Complete the table for $y = \\frac{1}{2}x - 1$ ($x = -2, 0, 2$) and draw its graph.", "$y = -2, -1, 0$", None),
    (10, 55, "Level 1", "short_answer", "Complete the table for $y = \\frac{5 - x}{2}$ ($x = -3, -1, 1$) and draw its graph.", "$y = 4, 3, 2$", None),
    (11, 55, "Level 1", "short_answer", "Complete the table for $4x + y = 2$ ($x = 0, 1, 2$) and draw its graph.", "$y = 2, -2, -6$", None),
    (12, 55, "Level 1", "short_answer", "In the figure, $C$ is a point on the graph of $2x + 5y = 9$ with $y$-coordinate $1$. Find the coordinates of $C$.", "$(2, 1)$", "ex2_1_q12.png"),
    (13, 55, "Level 1", "short_answer", "In the figure, $C$ is a point on the graph of $3x - 2y = -10$ with $x$-coordinate $-2$. Find the coordinates of $C$.", "$(-2, 2)$", "ex2_1_q13.png"),
    (14, 55, "Level 1", "short_answer", "In the figure, $C$ is a point on the graph of $y = 2x - 6$ with $y$-coordinate $-2$. Find the coordinates of $C$.", "$(2, -2)$", "ex2_1_q14.png"),
    (15, 55, "Level 1", "short_answer", "If $(2, a)$ is a solution of the equation $2x + y = -1$, find the value of $a$.", "$-5$", None),
    (16, 55, "Level 1", "short_answer", "If $(m, 7)$ is a solution of the equation $y = -2x + 3$, find the value of $m$.", "$-2$", None),
    (17, 55, "Level 1", "short_answer", "It is given that $(h, h)$ is a solution of the equation $x + 2y = 6$. Find the value of $h$.", "$2$", None),
    (18, 55, "Level 1", "short_answer",
     "Without drawing the graphs, determine whether $B(-1, 3)$ lies on the graphs of the following equations.\n(a) $2x + 3y = 7$\n(b) $2y = -2x + 3$",
     "(a) Yes\n(b) No", None),
    (19, 55, "Level 1", "short_answer",
     "Determine whether each of the following points lies on the graph of the equation $3x - 4y = 8$.\n(a) $P(8, -4)$\n(b) $Q(-4, -5)$",
     "(a) No\n(b) Yes", None),
    (20, 55, "Level 1", "short_answer",
     "The figure shows the graph of the equation $3x + 5y + 15 = 0$. If the graph cuts the $y$-axis and the $x$-axis at $A$ and $B$ respectively, find the coordinates of $A$ and $B$.",
     "$A(0, -3), B(-5, 0)$", "ex2_1_q20.png"),
    (21, 56, "Level 2", "short_answer",
     "Determine whether each of the following ordered pairs is a solution of the equation $5x + 3y - 9 = 0$.\n(a) $\\left(\\frac{14}{5}, -2\\right)$\n(b) $\\left(-4, \\frac{29}{3}\\right)$",
     "(a) No\n(b) Yes", None),
    (22, 56, "Level 2", "short_answer",
     "Determine whether $(2a, a + 3)$ is a solution of each of the following equations, where $a$ is a constant.\n(a) $x - 2y - 6 = 0$\n(b) $y = x - (3 + a)$",
     "(a) No\n(b) No", None),
    (23, 56, "Level 2", "short_answer", "Draw the graph of $3x = 2y - 7$ on the rectangular coordinate plane. [From $x = -3$ to $x = 1$]", "Graph of $3x = 2y - 7$ (a straight line through $(-3, -1)$ and $(1, 5)$).", None),
    (24, 56, "Level 2", "short_answer", "Draw the graph of $x + 3y + 2 = 0$ on the rectangular coordinate plane. [From $x = -3$ to $x = 5$]", "Graph of $x + 3y + 2 = 0$ (a straight line through $(-2, 0)$ and $(4, -2)$).", None),
    (25, 56, "Level 2", "short_answer", "Draw the graph of $\\frac{1}{2}x + \\frac{3}{4}y = 1$ on the rectangular coordinate plane. [From $x = -2$ to $x = 6$]", "Graph of $\\frac{1}{2}x + \\frac{3}{4}y = 1$ (a straight line through $(2, 0)$ and $(-1, 2)$).", None),
    (26, 56, "Level 2", "short_answer",
     "Consider the equation $2x + y = 5$.\n(a) Draw the graph of the equation $2x + y = 5$.\n(b) Using the graph drawn in (a), answer the following questions.\n(i) If $P(1.5, a)$ lies on the graph, find the value of $a$.\n(ii) Is $(2, 0.5)$ a solution of the equation $2x + y = 5$? Explain your answer.",
     "(a) Draw the line through $(0, 5)$ and $(2.5, 0)$.\n(b) (i) $2$\n(ii) No", None),
    (27, 56, "Level 2", "short_answer",
     "The figure shows the graph of the equation $2x + 3y = 6$.\n(a) If the points $B$ and $C$ lie on the graph of the equation, find the coordinates of $B$ and $C$.\n(b) If the graph cuts the $y$-axis and the $x$-axis at $A$ and $D$ respectively, find the coordinates of $A$ and $D$.",
     "(a) $B\\left(\\frac{3}{2}, 1\\right), C\\left(2, \\frac{2}{3}\\right)$\n(b) $A(0, 2), D(3, 0)$", "ex2_1_q27.png"),
    (28, 57, "Level 2", "short_answer",
     "Consider the equation $ax + 2y = a$, where $a$ is a constant.\n(a) If $(-1, 5)$ is a solution of $ax + 2y = a$, find the value of $a$.\n(b) Hence, determine whether $(2, -1)$ is another solution of $ax + 2y = a$.",
     "(a) $5$\n(b) No", None),
    (29, 57, "Level 2", "short_answer",
     "The figure shows the graph of the equation $2x - ay = -8$, where $a$ is a constant.\n(a) Find the values of $a$ and $b$.\n(b) Does $\\left(\\frac{b}{2}, \\frac{a}{4}\\right)$ lie on the graph of the equation? Explain your answer.",
     "(a) $a = 4, b = -4$\n(b) Yes", "ex2_1_q29.png"),
    (30, 57, "Level 2", "short_answer",
     "The figure shows the graph of the equation $ax + by = 4$, where $a \\neq 0$ and $b \\neq 0$.\n(a) Determine whether each of the following ordered pairs is a solution of $ax + by = 4$.\n(i) $(3, 3)$\n(ii) $(5, 4)$\n(b) (i) From the graph, write down another integral solution of $ax + by = 4$.\n(ii) Using the result of (b)(i), find the value of $b$.",
     "(a) (i) No\n(ii) Yes\n(b) (i) $(0, 2)$\n(ii) $2$", "ex2_1_q30.png"),
    (31, 57, "Level 2", "short_answer",
     "Consider the equation $4x - 3y + 6 = 0$.\n(a) Draw the graph of the equation $4x - 3y + 6 = 0$.\n(b) Refer to the graph drawn in (a). If $Q(b, 4)$ lies on the graph, find the value of $b$.\n(c) It is given that the graph of another equation $y = mx + c$ passes through $R(6, 2)$ and the origin, where $m$ and $c$ are constants.\n(i) Find the values of $m$ and $c$.\n(ii) Does $S\\left(-\\frac{1}{2}, \\frac{4}{3}\\right)$ lie on both the graphs of $4x - 3y + 6 = 0$ and $y = mx + c$? Explain your answer.",
     "(a) Draw the line through $(0, 2)$ and $(3, 6)$.\n(b) $\\frac{3}{2}$\n(c) (i) $m = \\frac{1}{3}, c = 0$\n(ii) No", None),
    (32, 57, "Challenging", "short_answer",
     "Suppose $P(h, k)$ lies on the graphs of the equations $2x + 3y = 3$ and $3x + 4y = 8$. Does $P$ also lie on the graph of the equation $5x + 7y = 11$? Explain your answer.",
     "Yes", None),
]
for qn, pg, lv, qt, st, an, fig in ex2_1_items:
    cb.add(K, N, qn, pg, lv, qt, st, an, figure=fig)

# ==================== 02.09 Exercise 2.2 (1 - 13) ====================
N = "02.09 Exercise 2.2"
K = "ex2_2"
ex2_2_items = [
    (1, 63, "Level 1", "The figure shows the graphs of the equations $x + y = 4$ and $2x - y = 5$. Write down the solution of the simultaneous equations $\\begin{cases} x + y = 4 \\\\ 2x - y = 5 \\end{cases}$.", "$x = 3, y = 1$", "ex2_2_q01.png"),
    (2, 63, "Level 1", "The figure shows the graphs of the equations $x - 3y = 2$ and $x + y = 2$. Write down the solution of the simultaneous equations $\\begin{cases} x + y = 2 \\\\ x - 3y = 2 \\end{cases}$.", "$x = 2, y = 0$", "ex2_2_q02.png"),
    (3, 63, "Level 1", "The figure shows the graph of the equation $3x + 2y = 3$ and the incomplete graph of the equation $x + 2y = 5$. Extend the latter and write down the solution of the simultaneous equations $\\begin{cases} 3x + 2y = 3 \\\\ x + 2y = 5 \\end{cases}$.", "$x = -1, y = 3$", "ex2_2_q03.png"),
    (4, 63, "Level 1", "The figure shows the incomplete graphs of the equations $3x + 5y = 15$ and $2x - 4y = -1$. Extend both straight lines and write down the solution of the simultaneous equations $\\begin{cases} 3x + 5y = 15 \\\\ 2x - 4y = -1 \\end{cases}$.", "$x = 2.5, y = 1.5$", "ex2_2_q04.png"),
    (5, 64, "Level 1", "The figure shows the graph of the equation $y = -x + 4$.\n(a) Draw the graph of the equation $y = 2x - 5$ on the same coordinate plane.\n(b) Solve the simultaneous equations $\\begin{cases} y = -x + 4 \\\\ y = 2x - 5 \\end{cases}$ graphically.", "(a) Draw $y = 2x - 5$.\n(b) $x = 3, y = 1$", "ex2_2_q05.png"),
    (6, 64, "Level 1", "The figure shows the graph of the equation $4x + y = -6$.\n(a) Draw the graph of the equation $x + 3y = 4$ on the same coordinate plane.\n(b) Solve the simultaneous equations $\\begin{cases} 4x + y = -6 \\\\ x + 3y = 4 \\end{cases}$ graphically.", "(a) Draw $x + 3y = 4$.\n(b) $x = -2, y = 2$", "ex2_2_q06.png"),
    (7, 64, "Level 1", "(a) Complete the tables for $y = 3 - x$ ($x = 0, 2, 3$) and $y = 4 - 2x$ ($x = 0, 1, 2$).\n(b) Draw the graphs of the equations $y = 3 - x$ and $y = 4 - 2x$.\n(c) Solve the simultaneous equations $\\begin{cases} y = 3 - x \\\\ y = 4 - 2x \\end{cases}$ graphically.", "(a) $y = 3, 1, 0$; $y = 4, 2, 0$\n(b) Draw both straight lines.\n(c) $(1, 2)$", None),
    (8, 64, "Level 1", "(a) Complete the tables for $3x - 2y = -7$ ($x = -1, -2, -3$) and $x + 2y = 3$ ($x = 0, -2, -3$).\n(b) Draw the graphs of the equations $3x - 2y = -7$ and $x + 2y = 3$.\n(c) Solve the simultaneous equations $\\begin{cases} 3x - 2y = -7 \\\\ x + 2y = 3 \\end{cases}$ graphically.", "(a) $y = 2, 0.5, -1$; $y = 1.5, 2.5, 3$\n(b) Draw both straight lines.\n(c) $(-1, 2)$", None),
    (9, 65, "Level 2", "Solve the following simultaneous equations graphically.\n(a) $\\begin{cases} 3x + y - 4 = 0 \\\\ x = -2y + 3 \\end{cases}$\n(b) $\\begin{cases} 2y = -x + 4 \\\\ 2x + y = -1 \\end{cases}$\n(c) $\\begin{cases} -x + 2y = 2 \\\\ y = \\frac{1}{4}x \\end{cases}$\n(d) $\\begin{cases} 2x - y = 2 \\\\ 2x + 4y = -3 \\end{cases}$", "(a) $x = 1, y = 1$\n(b) $x = -2, y = 3$\n(c) $x = -4, y = -1$\n(d) $x = 0.5, y = -1$", None),
    (10, 65, "Level 2", "Solve the following simultaneous equations graphically. Give the answers correct to the nearest $0.1$.\n(a) $\\begin{cases} x - y = 2 \\\\ 2x + y = 2 \\end{cases}$\n(b) $\\begin{cases} x + y = -2 \\\\ 4x - 3y = 1 \\end{cases}$\n(c) $\\begin{cases} x - 2y = -2 \\\\ 2x + 3y = -3 \\end{cases}$\n(d) $\\begin{cases} x - 3y = 2 \\\\ 3x - 2y = 3 \\end{cases}$", "(a) $x = 1.3, y = -0.7$\n(b) $x = -0.7, y = -1.3$\n(c) $x = -1.7, y = 0.1$\n(d) $x = 0.7, y = -0.4$", None),
    (11, 65, "Level 2", "(a) Draw the graphs of the equations $x - y = -2$, $x + 2y = 0$ and $2x + y = 3$ on the same coordinate plane.\n(b) Using the graphs in (a), solve the following simultaneous equations. (Give the answers correct to the nearest $0.1$ if necessary.)\n(i) $\\begin{cases} x + 2y = 0 \\\\ 2x + y = 3 \\end{cases}$\n(ii) $\\begin{cases} x - y = -2 \\\\ x + 2y = 0 \\end{cases}$", "(a) Draw the three straight lines.\n(b) (i) $x = 2, y = -1$\n(ii) $x = -1.3, y = 0.7$", None),
    (12, 65, "Level 2", "The figure shows the graphs of the equations $y = \\frac{3}{4}x + 1$ and $7x - 6y = 14$. David redraws the graphs with the scales '10 divisions = 2 units' for both axes. If he uses another graph paper of the same size, can he solve the simultaneous equations $\\begin{cases} y = \\frac{3}{4}x + 1 \\\\ 7x - 6y = 14 \\end{cases}$ graphically? Explain your answer.", "Yes", "ex2_2_q12.png"),
    (13, 65, "Challenging", "The figure shows the graphs of three lines $L_1, L_2$ and $L_3$. It is given that the equations of the three lines are $-2x + y = 1$, $-x + 2y = -4$ and $x + y = 4$.\n(a) By substituting suitable points, find the equations of $L_1, L_2$ and $L_3$.\n(b) Solve the simultaneous equations $\\begin{cases} -2x + y = 1 \\\\ -x + 2y = -4 \\end{cases}$ graphically.\n(c) Solve the simultaneous equations $\\begin{cases} -x + 2y = -4 \\\\ x + y = 4 \\end{cases}$ graphically.", "(a) $L_1: x + y = 4$, $L_2: -x + 2y = -4$, $L_3: -2x + y = 1$\n(b) $x = -2, y = -3$\n(c) $x = 4, y = 0$", "ex2_2_q13.png"),
]
for qn, pg, lv, st, an, fig in ex2_2_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 02.10 Exercise 2.3 (1 - 24) ====================
N = "02.10 Exercise 2.3"
K = "ex2_3"
ex2_3_items = [
    (1, 70, "Warm-up", "(a) Make $y$ the subject of $2x + y = 4$.\n(b) Hence, solve the simultaneous equations $\\begin{cases} 2x + y = 4 \\\\ -x + y = 1 \\end{cases}$ by the method of substitution.", "(a) $y = 4 - 2x$\n(b) $x = 1, y = 2$"),
    (2, 70, "Warm-up", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} y = -4x \\\\ y = 5 + x \\end{cases}$\n(b) $\\begin{cases} x = y - 4 \\\\ x = 11 - 2y \\end{cases}$", "(a) $x = -1, y = 4$\n(b) $x = 1, y = 5$"),
    (3, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} x = 2 - y \\\\ x + 2y = 3 \\end{cases}$\n(b) $\\begin{cases} y = x - 3 \\\\ 2x + y = 12 \\end{cases}$", "(a) $x = 1, y = 1$\n(b) $x = 5, y = 2$"),
    (4, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} y = 4 - x \\\\ 3x + y = 8 \\end{cases}$\n(b) $\\begin{cases} x = -y - 5 \\\\ x - 3y = 3 \\end{cases}$", "(a) $x = 2, y = 2$\n(b) $x = -3, y = -2$"),
    (5, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} x = y - 8 \\\\ 2x + 9y = -5 \\end{cases}$\n(b) $\\begin{cases} y = 4 - 3x \\\\ 5x + 3y = 20 \\end{cases}$", "(a) $x = -7, y = 1$\n(b) $x = -2, y = 10$"),
    (6, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} y = 8 - 5x \\\\ 4x - y = 10 \\end{cases}$\n(b) $\\begin{cases} x = 3y - 2 \\\\ -3x + 8y = 3 \\end{cases}$", "(a) $x = 2, y = -2$\n(b) $x = 7, y = 3$"),
    (7, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} x + y = 4 \\\\ x + 3y = 2 \\end{cases}$\n(b) $\\begin{cases} x - y = -1 \\\\ 3x + y = 17 \\end{cases}$", "(a) $x = 5, y = -1$\n(b) $x = 4, y = 5$"),
    (8, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} 2x - 5y = -5 \\\\ 3x + y = -16 \\end{cases}$\n(b) $\\begin{cases} 5x + 4y = -1 \\\\ x - 2y = 11 \\end{cases}$", "(a) $x = -5, y = -1$\n(b) $x = 3, y = -4$"),
    (9, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} 3x + y = 2 \\\\ 2x - y = 8 \\end{cases}$\n(b) $\\begin{cases} x + 4y = 9 \\\\ 5x - y = -18 \\end{cases}$", "(a) $x = 2, y = -4$\n(b) $x = -3, y = 3$"),
    (10, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} y = 2x - 3 \\\\ 2x - y = 9 \\end{cases}$\n(b) $\\begin{cases} -3x + 3y = 9 \\\\ -x + y = -3 \\end{cases}$", "(a) No solutions\n(b) No solutions"),
    (11, 70, "Level 1", "Find the number of solutions of each of the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} x = 4y + 12 \\\\ x - 4y = 12 \\end{cases}$\n(b) $\\begin{cases} x + 3y = 9 \\\\ 2x + 6y = 18 \\end{cases}$", "(a) Infinitely many solutions\n(b) Infinitely many solutions"),
    (12, 70, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} x = -3y - 9 \\\\ 2x - 3y - 3 = 0 \\end{cases}$\n(b) $\\begin{cases} 4x = y - 7 \\\\ 0 = -2x + 6y - 9 \\end{cases}$", "(a) $x = -2, y = -\\frac{7}{3}$\n(b) $x = -\\frac{3}{2}, y = 1$"),
    (13, 71, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} 6 = x - 5y \\\\ y - 15 = 2x \\end{cases}$\n(b) $\\begin{cases} y + 4x = -13 \\\\ -19 = x - 2y \\end{cases}$", "(a) $x = -9, y = -3$\n(b) $x = -5, y = 7$"),
    (14, 71, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} x + 7y = 0 \\\\ 2x + 5y + 9 = 0 \\end{cases}$\n(b) $\\begin{cases} -3x + 2y - 6 = 0 \\\\ 4x - y + 8 = 0 \\end{cases}$", "(a) $x = -7, y = 1$\n(b) $x = -2, y = 0$"),
    (15, 71, "Level 1", "Solve the following simultaneous equations by the method of substitution.\n(a) $-x - y = 3x - 4y = 7$\n(b) $9x + y = -3x - y = 3$", "(a) $x = -3, y = -4$\n(b) $x = 1, y = -6$"),
    (16, 71, "Level 2", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} 3x - 2y = 9 \\\\ 9x - 8y = 21 \\end{cases}$\n(b) $\\begin{cases} 4x + 5y = 1 \\\\ -8x - 15y = 13 \\end{cases}$", "(a) $x = 5, y = 3$\n(b) $x = 4, y = -3$"),
    (17, 71, "Level 2", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} 2x - 3y = 11 \\\\ 3x + 6y = 6 \\end{cases}$\n(b) $\\begin{cases} -3x + 4y = -8 \\\\ 15x - 16y = 20 \\end{cases}$", "(a) $x = 4, y = -1$\n(b) $x = -4, y = -5$"),
    (18, 71, "Level 2", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} 3x + 2y = -7 \\\\ 5x - 3y = 39 \\end{cases}$\n(b) $\\begin{cases} 2x - 6y = 9 \\\\ 5x + 4y = 13 \\end{cases}$", "(a) $x = 3, y = -8$\n(b) $x = 3, y = -\\frac{1}{2}$"),
    (19, 71, "Level 2", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} 2y - 5x = 7 \\\\ 21 + 6y = 15x \\end{cases}$\n(b) $\\begin{cases} \\frac{1}{5}x - \\frac{2}{3}y = 14 \\\\ \\frac{4}{3}y - \\frac{2}{5}x = -7 \\end{cases}$", "(a) No solutions\n(b) No solutions"),
    (20, 71, "Level 2", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} \\frac{1}{2}x + \\frac{1}{3}y = 6 \\\\ x - \\frac{1}{4}y = 1 \\end{cases}$\n(b) $\\begin{cases} \\frac{2}{3}x - \\frac{3}{4}y = -12 \\\\ \\frac{5}{3}x + \\frac{1}{2}y = -11 \\end{cases}$", "(a) $x = 4, y = 12$\n(b) $x = -9, y = 8$"),
    (21, 71, "Level 2", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} 2x - 5y - 3 = 0 \\\\ 3y + 9x - 5 = 0 \\end{cases}$\n(b) $\\begin{cases} 5y + 3x - 2 = 0 \\\\ 12x - 10y + 1 = 0 \\end{cases}$", "(a) $x = \\frac{2}{3}, y = -\\frac{1}{3}$\n(b) $x = \\frac{1}{6}, y = \\frac{3}{10}$"),
    (22, 71, "Level 2", "Solve the following simultaneous equations by the method of substitution.\n(a) $\\begin{cases} -2.7x - 3.5y = 2.9 \\\\ 2.1x + 1.8y = 4.2 \\end{cases}$\n(b) $\\begin{cases} 2.5x + 3.4y + 5.7 = 0 \\\\ 0.5x - 1.7y + 5.9 = 0 \\end{cases}$", "(a) $x = 8, y = -7$\n(b) $x = -5, y = 2$"),
    (23, 71, "Level 2", "Solve the following simultaneous equations by the method of substitution.\n(a) $2x - 3y = \\frac{1}{3}x + 6y + 2 = 5$\n(b) $-(4x + 7y) = \\frac{2x + 17y}{4} = 6$", "(a) $x = 3, y = \\frac{1}{3}$\n(b) $x = -5, y = 2$"),
    (24, 71, "Challenging", "(a) Solve the simultaneous equations $\\begin{cases} 3x + 5y = 4 \\\\ x + 4y = 6 \\end{cases}$ by the method of substitution.\n(b) Using the result of (a), solve the simultaneous equations $\\begin{cases} \\frac{3}{a} + \\frac{5}{b} = 4 \\\\ \\frac{1}{a} + \\frac{4}{b} = 6 \\end{cases}$.", "(a) $x = -2, y = 2$\n(b) $a = -\\frac{1}{2}, b = \\frac{1}{2}$"),
]
for qn, pg, lv, st, an in ex2_3_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 02.11 Exercise 2.4 (1 - 21) ====================
N = "02.11 Exercise 2.4"
K = "ex2_4"
ex2_4_items = [
    (1, 76, "Warm-up", "For each unknown in each of the following simultaneous equations, determine which operation (addition / subtraction) can be used to perform the method of elimination.\n(a) $\\begin{cases} x - 2y = 9 \\\\ x + 2y = -11 \\end{cases}$\n(b) $\\begin{cases} -2x - 3y = 1 \\\\ 2x - 3y = -5 \\end{cases}$", "(a) Eliminate $x$: subtraction, Eliminate $y$: addition\n(b) Eliminate $x$: addition, Eliminate $y$: subtraction"),
    (2, 76, "Level 1", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} x + y = 8 \\\\ x - y = 4 \\end{cases}$\n(b) $\\begin{cases} -x + y = 1 \\\\ x + y = 7 \\end{cases}$", "(a) $x = 6, y = 2$\n(b) $x = 3, y = 4$"),
    (3, 76, "Level 1", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} x - y = 4 \\\\ 3x - y = 10 \\end{cases}$\n(b) $\\begin{cases} x - 5y = -15 \\\\ -x + 3y = 11 \\end{cases}$", "(a) $x = 3, y = -1$\n(b) $x = -5, y = 2$"),
    (4, 76, "Level 1", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} x + 3y = -5 \\\\ 4x - 3y = 25 \\end{cases}$\n(b) $\\begin{cases} 5x - 2y = 0 \\\\ 5x - 4y = 10 \\end{cases}$", "(a) $x = 4, y = -3$\n(b) $x = -2, y = -5$"),
    (5, 76, "Level 1", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} x = 3y - 16 \\\\ -x = 2y + 1 \\end{cases}$\n(b) $\\begin{cases} 3x = -2y + 10 \\\\ 5x = 2y + 22 \\end{cases}$", "(a) $x = -7, y = 3$\n(b) $x = 4, y = -1$"),
    (6, 76, "Level 1", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} 2x - 3y = -19 \\\\ 2x = y - 7 \\end{cases}$\n(b) $\\begin{cases} 3x = y - 10 \\\\ 4x - y = -13 \\end{cases}$", "(a) $x = -\\frac{1}{2}, y = 6$\n(b) $x = -3, y = 1$"),
    (7, 76, "Level 1", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} 4y = 3x - 2 \\\\ 6x = 4y + 1 \\end{cases}$\n(b) $\\begin{cases} x + 2y - 3 = 0 \\\\ -3y = x + 4 \\end{cases}$", "(a) $x = -\\frac{1}{3}, y = -\\frac{3}{4}$\n(b) $x = 17, y = -7$"),
    (8, 76, "Level 1", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} 2x + 4y + 6 = 0 \\\\ x + 4y + 3 = 0 \\end{cases}$\n(b) $\\begin{cases} 3x - 4y - 12 = 0 \\\\ 3x - 5y - 15 = 0 \\end{cases}$", "(a) $x = -3, y = 0$\n(b) $x = 0, y = -3$"),
    (9, 76, "Level 1", "Solve the following simultaneous equations by the method of elimination.\n(a) $x + y = -x + 2y = 3$\n(b) $4x + 3y - 15 = -x + 3y + 30 = 0$", "(a) $x = 1, y = 2$\n(b) $x = 9, y = -7$"),
    (10, 76, "Level 2", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} 3x - 5y = 22 \\\\ x + 8y = -12 \\end{cases}$\n(b) $\\begin{cases} 2x + y = -5 \\\\ 3x - 2y = -4 \\end{cases}$", "(a) $x = 4, y = -2$\n(b) $x = -2, y = -1$"),
    (11, 77, "Level 2", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} -8x + 9y = -13 \\\\ 2x - 7y = -11 \\end{cases}$\n(b) $\\begin{cases} 3x + 5y = 14 \\\\ -4x + 15y = 68 \\end{cases}$", "(a) $x = 5, y = 3$\n(b) $x = -2, y = 4$"),
    (12, 77, "Level 2", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} 4x - 3y = 14 \\\\ 5x - 4y = 17 \\end{cases}$\n(b) $\\begin{cases} 2x + 3y = -3 \\\\ 3x - 4y = -13 \\end{cases}$", "(a) $x = 5, y = 2$\n(b) $x = -3, y = 1$"),
    (13, 77, "Level 2", "Solve the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} 2x + 7y = 8 \\\\ -3x - 2y = 5 \\end{cases}$\n(b) $\\begin{cases} 6x - 2y = -4 \\\\ 5x + 3y = -1 \\end{cases}$", "(a) $x = -3, y = 2$\n(b) $x = -\\frac{1}{2}, y = \\frac{1}{2}$"),
    (14, 77, "Level 2", "Find the number of solutions of each of the following simultaneous equations by the method of elimination.\n(a) $\\begin{cases} 9y = 4x + 13 \\\\ 5x - 7y = 5 \\end{cases}$\n(b) $\\begin{cases} x + 3y = 4 \\\\ 2x + 6y = 8 \\end{cases}$\n(c) $\\begin{cases} 3y = 2x - 2 \\\\ 3x = 7y + 13 \\end{cases}$\n(d) $\\begin{cases} -3x + 2y = 8 \\\\ 6x - 4y = 16 \\end{cases}$", "(a) $1$\n(b) Infinitely many solutions\n(c) $1$\n(d) No solutions"),
    (15, 77, "Level 2", "Solve the following simultaneous equations by algebraic method.\n(a) $\\begin{cases} x - 3y = 11 \\\\ 4x = -(5y + 7) \\end{cases}$\n(b) $\\begin{cases} 2(2x - 3y) + 1 = 15 \\\\ 6y - 5x = -17 \\end{cases}$", "(a) $x = 2, y = -3$\n(b) $x = 3, y = -\\frac{1}{3}$"),
    (16, 77, "Level 2", "Solve the following simultaneous equations by algebraic method.\n(a) $\\begin{cases} \\frac{1}{3}x + \\frac{1}{2}y = 6 \\\\ -\\frac{1}{2}x + \\frac{1}{4}y = -1 \\end{cases}$\n(b) $\\begin{cases} \\frac{2}{3}x = \\frac{1}{4}y + \\frac{13}{6} \\\\ \\frac{1}{3}x + \\frac{3}{4}y = \\frac{17}{6} \\end{cases}$", "(a) $x = 6, y = 8$\n(b) $x = 4, y = 2$"),
    (17, 77, "Level 2", "Solve the following simultaneous equations by algebraic method.\n(a) $\\begin{cases} 0.3x - 0.4y = -0.6 \\\\ -0.47x + 0.9y = 0.12 \\end{cases}$\n(b) $\\frac{4x + 3y}{2} = \\frac{-5x + 8y - 8}{3} = -10$", "(a) $x = -6, y = -3$\n(b) $x = -2, y = -4$"),
    (18, 77, "Level 2", "Solve the following simultaneous equations by algebraic method.\n(a) $3x + 5y + 3 = 7x + 9y + 15 = 0$\n(b) $0.2x - 0.3y = -0.6x + 0.2y = -1.4$", "(a) $x = -6, y = 3$\n(b) $x = 5, y = 8$"),
    (19, 77, "Level 2", "Solve $5x + 4y + 3 = -\\frac{1}{3}x - 10y + 9 = 4x + \\frac{1}{3}y + 1$ by algebraic method.", "$x = 9, y = -3$"),
    (20, 77, "Challenging", "Let $a$ and $b$ be constants. It is given that $(3, -1)$ is the solution of the simultaneous equations $\\begin{cases} ax + 5by = -16 \\\\ 3ax - by = 32 \\end{cases}$. Find the values of $a$ and $b$.", "$a = 3, b = 5$"),
    (21, 77, "Challenging", "(a) Solve the simultaneous equations $\\begin{cases} 5x - 4y = 23 \\\\ 3x + 8y = 19 \\end{cases}$.\n(b) Hence, or otherwise, solve the simultaneous equations $\\begin{cases} 5\\left(\\frac{3m + n}{2}\\right) - 4\\left(\\frac{m + n}{8}\\right) = 23 \\\\ 3\\left(\\frac{3m + n}{2}\\right) + 8\\left(\\frac{m + n}{8}\\right) = 19 \\end{cases}$.", "(a) $x = 5, y = \\frac{1}{2}$\n(b) $m = 3, n = 1$"),
]
for qn, pg, lv, st, an in ex2_4_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 02.12 Exercise 2.5 (1 - 35) ====================
N = "02.12 Exercise 2.5"
K = "ex2_5"
ex2_5_items = [
    (1, 81, "Warm-up", "Set up the simultaneous equations: $x$ is $14$ more than $y$ and the sum of $x$ and $y$ is $70$.", "$\\begin{cases} x - y = 14 \\\\ x + y = 70 \\end{cases}$", None),
    (2, 81, "Warm-up", "Set up the simultaneous equations: $u$ is equal to two times $v$ and the sum of $u$ and $v$ is $60$.", "$\\begin{cases} u = 2v \\\\ u + v = 60 \\end{cases}$", None),
    (3, 81, "Warm-up", "Set up the simultaneous equations: $s$ is larger than $t$. The sum of $s$ and $t$ is $25$ and their difference is $5$.", "$\\begin{cases} s + t = 25 \\\\ s - t = 5 \\end{cases}$", None),
    (4, 81, "Level 1", "The difference of two numbers is $6$. If the sum of the larger number and twice the smaller number is $42$, find the two numbers.", "$12, 18$", None),
    (5, 81, "Level 1", "Find two numbers such that the larger number is twice the smaller number and their sum is $81$.", "$27, 54$", None),
    (6, 81, "Level 1", "The price of an apple is $\\$2$ greater than that of an orange. The total price of $2$ apples and $3$ oranges is $\\$24$. Find the price of an apple and the price of an orange.", "Apple: $\\$6$, orange: $\\$4$", None),
    (7, 81, "Level 1", "The figure shows a rectangle with length $x\\text{ cm}$ and width $y\\text{ cm}$. If the length is longer than the width by $7\\text{ cm}$ and the perimeter is $34\\text{ cm}$, find the length of the rectangle.", "$12\\text{ cm}$", "ex2_5_q07.png"),
    (8, 81, "Level 1", "$h$ is greater than $3$ times $k$ by $2$ but less than $4$ times $k$ by $6$. Find the values of $h$ and $k$.", "$h = 26, k = 8$", None),
    (9, 81, "Level 1", "In a class of students, there are $7$ fewer girls than boys. If four times the number of girls is $4$ less than three times the number of boys, find the number of boys and the number of girls in the class.", "Boys: $24$, girls: $17$", None),
    (10, 81, "Level 1", "Each candy box $A$ contains $3$ candies and each candy box $B$ contains $4$ candies. If there are $5$ candy boxes and altogether $18$ candies, find the number of candy box $A$.", "$2$", None),
    (11, 81, "Level 1", "The prices of a child ticket and an adult ticket for a museum are $\\$25$ and $\\$40$ respectively. Mr. Wong spent $\\$1550$ to buy $50$ tickets. How many child tickets and how many adult tickets did he buy?", "Child: $30$, adult: $20$", None),
    (12, 81, "Level 1", "The total cost of making an egg tart and a chicken pie is $\\$5$ and the total cost of making $3$ egg tarts and $5$ chicken pies is $\\$21$. Find the cost of making a chicken pie.", "$\\$3$", None),
    (13, 81, "Level 1", "The total number of chickens and pigs in a farm is $30$. The total number of legs of chickens and pigs is $96$. Find the number of pigs.", "$18$", None),
    (14, 81, "Level 1", "For a test of $50$ multiple-choice questions, each correct answer carries $2$ marks and each wrong answer carries $-1$ mark. If Ken answers all the questions and gets $58$ marks, find the number of correct answers that he gets.", "$36$", None),
    (15, 82, "Level 1", "Peter distributes some stickers to his friends. If each friend receives $4$ stickers, $21$ stickers remain. If each friend receives $7$ stickers, $3$ stickers remain. Find the number of his friends and the total number of stickers.", "His friends: $6$, stickers: $45$", None),
    (16, 82, "Level 1", "It is given that $4x + 7 \\equiv (h + k)x + 3h - 2k$, where $h$ and $k$ are constants. By comparing the coefficients of the like terms, find the values of $h$ and $k$.", "$h = 3, k = 1$", None),
    (17, 82, "Level 1", "In the figure, $ABC$ is an isosceles triangle. If $AB$ is shorter than $BC$ by $2\\text{ cm}$ and the sum of $AB$ and $AC$ is longer than $BC$ by $6\\text{ cm}$, find the length of $BC$.", "$10\\text{ cm}$", "ex2_5_q17.png"),
    (18, 82, "Level 1", "In the figure, the area of trapezium $ABCD$ is $45\\text{ cm}^2$. If the length of $CD$ is $2$ times that of $AB$, find the lengths of $AB$ and $CD$.", "$AB = 6\\text{ cm}, CD = 12\\text{ cm}$", "ex2_5_q18.png"),
    (19, 82, "Level 1", "In the figure, $AOC$ is a straight line. $b$ is $15^\\circ$ smaller than two times $a$. Find $a$ and $b$.", "$a = 65^\\circ, b = 115^\\circ$", "ex2_5_q19.png"),
    (20, 82, "Level 2", "For a football match, the price of $2$ adult tickets and $3$ child tickets is $\\$540$. If the price of $4$ adult tickets and $2$ child tickets is $\\$760$, find the price of an adult ticket and the price of a child ticket.", "Adult: $\\$150$, child: $\\$80$", None),
    (21, 82, "Level 2", "Tom bought $2$ toy bears and $4$ toy cars for $\\$200$. John bought $4$ toy bears and $3$ toy cars for the same price. Find the price of a toy bear and the price of a toy car.", "Toy bear: $\\$20$, toy car: $\\$40$", None),
    (22, 82, "Level 2", "Zoe is $28$ years younger than her father. $2$ years later, Zoe's age will be $\\frac{1}{3}$ of her father's age. Find the sum of the present ages of Zoe and her father.", "$52$", None),
    (23, 82, "Level 2", "Mr. Lee's present age is $3$ times his son's present age. After $13$ years, Mr. Lee's age will be twice his son's age. Find the age of Mr. Lee when his son was born.", "$26$", None),
    (24, 82, "Level 2", "A sum of money is shared among David and Eric. The amount that David gets is $60\\%$ less than that Eric gets. If Eric gives $\\$450$ to David, they will have the same amount of money. Find the amount of the sum of money.", "$\\$2100$", None),
    (25, 82, "Level 2", "The price of $6$ tables and $7$ chairs is equal to that of $5$ tables and $9$ chairs. If the price of $2$ tables and $3$ chairs is $\\$1470$, find the price of a table and the price of a chair.", "Table: $\\$420$, chair: $\\$210$", None),
    (26, 83, "Level 2", "Tom invested a total of $\\$10\\,000$ in two banks, $A$ and $B$. Now, Tom earns $5\\%$ in bank $A$ and $7\\%$ in bank $B$. If Tom has a total profit of $\\$620$, find the original amounts invested in bank $A$ and bank $B$ respectively.", "$A$: $\\$4000$, $B$: $\\$6000$", None),
    (27, 83, "Level 2", "Ben wants to buy a shirt and a jacket. If the shirt and the jacket are bought separately, there will be no discount and Ben will pay a total of $\\$500$. If they are bought together, the shirt will be sold at $10\\%$ off and the jacket will be sold at $20\\%$ off. Now, Ben buys the shirt and the jacket together and saves $\\$65$. Find the marked price of the shirt.", "$\\$350$", None),
    (28, 83, "Level 2", "The costs of rice $A$ and rice $B$ are $\\$12/\\text{kg}$ and $\\$18/\\text{kg}$ respectively. A shopkeeper mixes some rice $A$ with some rice $B$ to produce $10\\text{ kg}$ of rice $C$. If the cost of rice $C$ is $\\$14.4/\\text{kg}$, find the weights of rice $A$ and rice $B$ in rice $C$.", "$A$: $6\\text{ kg}$, $B$: $4\\text{ kg}$", None),
    (29, 83, "Level 2", "Car $A$ and car $B$ are $200\\text{ km}$ apart. Each car travels at a constant speed. If the two cars travel in the same direction, car $A$ will catch up with car $B$ after $10$ hours. If they travel towards each other, they will meet each other after $2$ hours. Find the speed of car $A$.", "$60\\text{ km/h}$", None),
    (30, 83, "Level 2", "It is given that $x^2 + 3ax + 2a \\equiv (x + 2)(x + b) - b - 1$, where $a$ and $b$ are constants. By comparing the coefficients of the like terms, find the values of $a$ and $b$.", "$a = 3, b = 7$", None),
    (31, 83, "Level 2", "The sum of the digits of a two-digit number is $9$. If the digits of the two-digit number are reversed, its value is increased by $9$. Find the two-digit number.", "$45$", None),
    (32, 83, "Level 2", "The figure shows an equilateral triangle.\n(a) Find the values of $x$ and $y$.\n(b) Find the perimeter of the triangle.", "(a) $x = 2, y = 5$\n(b) $45\\text{ cm}$", "ex2_5_q32.png"),
    (33, 83, "Level 2", "Solution $A$ contains $15\\%$ of alcohol by volume while solution $B$ contains $30\\%$ of alcohol by volume. How much of each solution should be used to form a $200\\text{ mL}$ solution with $24\\%$ of alcohol by volume?", "$A$: $80\\text{ mL}$, $B$: $120\\text{ mL}$", None),
    (34, 83, "Level 2", "If the numerator of a fraction is decreased by $6$, its value becomes $\\frac{1}{2}$. If $1$ is added to both the numerator and the denominator, its value becomes $\\frac{2}{3}$. Find the fraction.", "$\\frac{25}{38}$", None),
    (35, 83, "Level 2", "It is given that when the numerator and the denominator of $\\frac{3}{10}$ are added by $x$ and $y$ respectively, the resulting fraction can be simplified to $\\frac{1}{3}$.\n(a) Express $y$ in terms of $x$.\n(b) When the numerator and the denominator of $\\frac{3}{10}$ are added by $2x$ and $2y$ respectively, a new fraction is formed. Is it possible to find a pair of values of $x$ and $y$ such that the new fraction can also be simplified to $\\frac{1}{3}$? Explain your answer.", "(a) $y = 3x - 1$\n(b) No", None),
]
for qn, pg, lv, st, an, fig in ex2_5_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 02.13 Chapter Quiz (1 - 11) ====================
N = "02.13 Chapter Quiz"
K = "chapter_quiz"
quiz_items = [
    (1, 84, "True-or-false", "single_choice", "The graph of the equation $2x - y = 4$ passes through $(3, 2)$.", "True", ["True", "False"], 1, None),
    (2, 84, "True-or-false", "single_choice", "According to the graph below, $(a, b)$ is the solution of the simultaneous equations $\\begin{cases} x - 3y = h \\\\ x + 2y = k \\end{cases}$.", "False", ["True", "False"], 2, "quiz_q02.png"),
    (3, 84, "True-or-false", "single_choice", "The simultaneous equations $\\begin{cases} 4x - 2y = 5 \\\\ 4x - 2y = 3 \\end{cases}$ have no solutions.", "True", ["True", "False"], 1, None),
    (4, 84, "Multiple-choice", "single_choice", "Which of the following may represent the graph of the equation $2x + 3y = 6$?", "C", ["Graph A", "Graph B", "Graph C", "Graph D"], 3, "quiz_q04_opts.png"),
    (5, 84, "Multiple-choice", "single_choice", "Which of the following is NOT a solution of the equation $2x + y = -8$?", "B", ["$(0, -8)$", "$(-1, -7)$", "$(-2, -4)$", "$(-4, 0)$"], 2, None),
    (6, 85, "Multiple-choice", "single_choice", "The figure shows the graphs of the equations $2x + 3y = 2$ and $3x - 4y = -9$. Which of the following is true for the simultaneous equations $\\begin{cases} 2x + 3y = 2 \\\\ 3x - 4y = -9 \\end{cases}$?", "A", ["The approximate solution is $(-1.1, 1.4)$ (cor. to the nearest $0.1$).", "The approximate solution is $(-1.0, 1.5)$ (cor. to the nearest $0.1$).", "The exact solution is $(-1.1, 1.4)$.", "The exact solution is $(-1, 1.5)$."], 1, "quiz_q06.png"),
    (7, 85, "Multiple-choice", "single_choice", "The prices of a pen and a ruler are $\\$x$ and $\\$y$ respectively. The price of a ruler is higher than that of a pen by $\\$1.5$. The price of $2$ rulers is equal to the price of $3$ pens. Which of the following pairs of simultaneous equations shows the relation between $x$ and $y$?", "D", ["$\\begin{cases} x - y = 1.5 \\\\ 2x = 3y \\end{cases}$", "$\\begin{cases} x - y = 1.5 \\\\ 3x = 2y \\end{cases}$", "$\\begin{cases} y - x = 1.5 \\\\ 2x = 3y \\end{cases}$", "$\\begin{cases} y - x = 1.5 \\\\ 3x = 2y \\end{cases}$"], 4, None),
    (8, 85, "Conventional", "short_answer", "Solve the simultaneous equations $\\begin{cases} y = 3x + 12 \\\\ x + 2y = -4 \\end{cases}$ by the method of substitution.", "$x = -4, y = 0$", None, None, None),
    (9, 85, "Conventional", "short_answer", "Solve the simultaneous equations $\\begin{cases} 6x + 25y = 13 \\\\ 4x - 15y = -23 \\end{cases}$ by the method of elimination.", "$x = -2, y = 1$", None, None, None),
    (10, 85, "Conventional", "short_answer", "Solve the simultaneous equations $\\begin{cases} \\frac{1}{2}x + \\frac{1}{3}y = \\frac{1}{2} \\\\ \\frac{3}{2}x - \\frac{4}{3}y = \\frac{1}{3} \\end{cases}$.", "$x = \\frac{2}{3}, y = \\frac{1}{2}$", None, None, None),
    (11, 85, "Conventional", "short_answer", "Cathy plans to buy some apples and oranges in a supermarket. The price of a bag of oranges is $\\$10$ more than that of a bag of apples. If Cathy buys $5$ bags of apples and $6$ bags of oranges, she needs to pay $\\$390$.\n(a) Find the price of a bag of oranges.\n(b) If Cathy has $\\$300$ only, can she buy $4$ bags of apples and $4$ bags of oranges? Explain your answer.", "(a) $\\$40$\n(b) Yes", None, None, None),
]
for qn, pg, lv, qt, st, an, opts, corr, fig in quiz_items:
    cb.add(K, N, qn, pg, lv, qt, st, an, options=opts, correct=corr, figure=fig)

# ==================== 02.14 Revision Exercise 2 (1 - 57) ====================
N = "02.14 Revision Exercise 2"
K = "rev2"
rev2_items = [
    (1, 86, "Level 1", "short_answer", "Determine whether each of the following is a solution of the equation $x + 3y = 8$.\n(a) $(2, 2)$\n(b) $(1, -3)$", "(a) Yes\n(b) No", None, None, None),
    (2, 86, "Level 1", "short_answer", "Does $(4, -1)$ lie on the graph of the equation $x - 3y + 7 = 0$? Explain your answer.", "No", None, None, None),
    (3, 86, "Level 1", "short_answer", "Complete the table for $3x = 1 - y$ ($x = -2, -1, 0$) and draw its graph.", "$y = 7, 4, 1$", None, None, None),
    (4, 86, "Level 1", "short_answer", "Complete the table for $3x + 4y - 12 = 0$ ($x = -4, 0, 4$) and draw its graph.", "$y = 6, 3, 0$", None, None, None),
    (5, 86, "Level 1", "short_answer", "The figure shows the graph of the equation $3x + 2y = 12$.\n(a) If $P(a, 3)$ lies on the graph, find the value of $a$.\n(b) Is $(3, 2)$ a solution of the equation $3x + 2y = 12$? Explain your answer.", "(a) $2$\n(b) No", None, None, "rev2_q05.png"),
    (6, 86, "Level 1", "short_answer", "The figure shows the graphs of the equations $3y - x = 0$ and $x + 3y - 6 = 0$. Solve the simultaneous equations $\\begin{cases} 3y - x = 0 \\\\ x + 3y - 6 = 0 \\end{cases}$ graphically.", "$x = 3, y = 1$", None, None, "rev2_q06.png"),
    (7, 86, "Level 1", "short_answer", "The figure shows the graph of the equation $3x + 2 = 2y$.\n(a) Complete the table for the equation $x + 2y = 2$ ($x = -2, 1, 2$).\n(b) Draw the graph of the equation $x + 2y = 2$ on the same coordinate plane.\n(c) Solve the simultaneous equations $\\begin{cases} 3x + 2 = 2y \\\\ x + 2y = 2 \\end{cases}$ graphically.", "(a) $y = 2, 0.5, 0$\n(b) Draw the line.\n(c) $x = 0, y = 1$", None, None, "rev2_q07.png"),
    (8, 87, "Level 1", "short_answer", "The figure shows the graph of the equation $2x - 3y - 3 = 0$.\n(a) Draw the graphs of the equations $2y = 5 - x$ and $3x + 2y - 3 = 0$ on the same coordinate plane.\n(b) Solve the following simultaneous equations graphically. Give the answers correct to the nearest $0.1$ if necessary.\n(i) $\\begin{cases} 2y = 5 - x \\\\ 3x + 2y - 3 = 0 \\end{cases}$\n(ii) $\\begin{cases} 2x - 3y - 3 = 0 \\\\ 3x + 2y - 3 = 0 \\end{cases}$", "(a) Draw both straight lines.\n(b) (i) $x = -1, y = 3$\n(ii) $x = 1.2, y = -0.2$", None, None, "rev2_q08.png"),
    (9, 87, "Level 1", "short_answer", "Solve $\\begin{cases} y = 2x - 12 \\\\ 4x + 3y = -6 \\end{cases}$ by the method of substitution.", "$x = 3, y = -6$", None, None, None),
    (10, 87, "Level 1", "short_answer", "Solve $\\begin{cases} x = 2y + 1 \\\\ -2x + 3y = -5 \\end{cases}$ by the method of substitution.", "$x = 7, y = 3$", None, None, None),
    (11, 87, "Level 1", "short_answer", "Solve $\\begin{cases} x + y = -8 \\\\ 3x - 2y = 26 \\end{cases}$ by the method of substitution.", "$x = 2, y = -10$", None, None, None),
    (12, 87, "Level 1", "short_answer", "Solve $\\begin{cases} 3x + 5y = -19 \\\\ 1 - x = -2y \\end{cases}$ by the method of substitution.", "$x = -3, y = -2$", None, None, None),
    (13, 87, "Level 1", "short_answer", "Solve $\\begin{cases} 5x + y + 9 = 0 \\\\ 3x - 2y - 5 = 0 \\end{cases}$ by the method of substitution.", "$x = -1, y = -4$", None, None, None),
    (14, 87, "Level 1", "short_answer", "Solve $3x + 5y = x - 2y - 16 = -2$ by the method of substitution.", "$x = 6, y = -4$", None, None, None),
    (15, 87, "Level 1", "short_answer", "Solve $\\begin{cases} 3x + y = 2 \\\\ 4x - y = 5 \\end{cases}$ by the method of elimination.", "$x = 1, y = -1$", None, None, None),
    (16, 87, "Level 1", "short_answer", "Solve $\\begin{cases} x + 5y = 25 \\\\ 3x - 5y = -5 \\end{cases}$ by the method of elimination.", "$x = 5, y = 4$", None, None, None),
    (17, 87, "Level 1", "short_answer", "Solve $\\begin{cases} 3x - 2y - 7 = 0 \\\\ x - 2y - 9 = 0 \\end{cases}$ by the method of elimination.", "$x = -1, y = -5$", None, None, None),
    (18, 87, "Level 1", "short_answer", "Solve $\\begin{cases} 2x - 3y = 2 \\\\ 5y - 2x = -4 \\end{cases}$ by the method of elimination.", "$x = -\\frac{1}{2}, y = -1$", None, None, None),
    (19, 87, "Level 1", "short_answer", "Solve $\\begin{cases} 5x = 2 + 4y \\\\ 3x = 4y - 18 \\end{cases}$ by the method of elimination.", "$x = 10, y = 12$", None, None, None),
    (20, 87, "Level 1", "short_answer", "Solve $\\begin{cases} x - 2y = -13 \\\\ 3x = 9 - 2y \\end{cases}$ by the method of elimination.", "$x = -1, y = 6$", None, None, None),
    (21, 87, "Level 1", "short_answer", "The sum of two numbers is $33$ and the larger number is $3$ less than $3$ times the smaller number. Find the two numbers.", "$9, 24$", None, None, None),
    (22, 87, "Level 1", "short_answer", "When a number is added by $2y + 1$, the sum is $18$. When the number is subtracted from $14 + 5y$, the difference is $11$. Find the number.", "$13$", None, None, None),
    (23, 87, "Level 1", "short_answer", "Christy has several $\\$5$ coins and $\\$2$ coins. It is given that the total value of the coins is $\\$38$. If she uses two $\\$5$ coins to buy a pen, then the numbers of $\\$5$ coins and $\\$2$ coins will be the same. Find the original number of coins.", "$10$", None, None, None),
    (24, 88, "Level 1", "short_answer", "The Chan family has $2$ adults and $2$ teenagers with a total entrance fee of $\\$1260$. The Lam family has $3$ adults and $4$ teenagers with a total entrance fee of $\\$2070$. Find the entrance fee of an adult to the theme park.", "$\\$450$", None, None, None),
    (25, 88, "Level 2", "short_answer", "Solve the simultaneous equations $\\begin{cases} 8x + 5y - 10 = 0 \\\\ 2x + 4y - 5 = 0 \\end{cases}$ graphically. Give the answer correct to the nearest $0.1$.", "$x = 0.7, y = 0.9$", None, None, None),
    (26, 88, "Level 2", "short_answer", "Solve $\\begin{cases} 3x - 5y = 3 \\\\ 4x - 3y = 15 \\end{cases}$.", "$x = 6, y = 3$", None, None, None),
    (27, 88, "Level 2", "short_answer", "Solve $\\begin{cases} 3x + 5y = 34 \\\\ 5x - 6y = -15 \\end{cases}$.", "$x = 3, y = 5$", None, None, None),
    (28, 88, "Level 2", "short_answer", "Solve $\\begin{cases} -3x + 4y = -17 \\\\ \\frac{1}{2}x = -3y + 1 \\end{cases}$.", "$x = 5, y = -\\frac{1}{2}$", None, None, None),
    (29, 88, "Level 2", "short_answer", "Solve $\\begin{cases} 9x + 2y - 7 = 0 \\\\ 6x - 0.2y - 1.6 = 0 \\end{cases}$.", "$x = \\frac{1}{3}, y = 2$", None, None, None),
    (30, 88, "Level 2", "short_answer", "Solve $\\begin{cases} 3(2x - 3) + 5y = -24 \\\\ -7(x + 2y) + 11 = y + 1 \\end{cases}$.", "$x = -5, y = 3$", None, None, None),
    (31, 88, "Level 2", "short_answer", "Solve $\\begin{cases} 3(2x - y) + 2 = -10 \\\\ 2y - \\frac{1}{3}(4x - 1) = 3 \\end{cases}$.", "$x = -2, y = 0$", None, None, None),
    (32, 88, "Level 2", "short_answer", "Solve $\\frac{2x + 3y + 5}{4} = \\frac{3x - y + 3}{10} = \\frac{-x - 5y + 2}{3}$.", "$x = 8, y = -3$", None, None, None),
    (33, 88, "Level 2", "short_answer", "Solve $\\frac{3x + 5y + 2}{4} = \\frac{-2x + 3y - 1}{2} = \\frac{5x - 4y + 1}{-2}$.", "$x = -1, y = -3$", None, None, None),
    (34, 88, "Level 2", "short_answer", "Find the number of solutions of $\\begin{cases} y = -\\frac{3}{2}x - 2 \\\\ 3x + 2y = 13 \\end{cases}$.", "No solutions", None, None, None),
    (35, 88, "Level 2", "short_answer", "Find the number of solutions of $\\begin{cases} \\frac{2}{3}x + \\frac{1}{4}y = -\\frac{1}{2} \\\\ 8x + 3y = -6 \\end{cases}$.", "Infinitely many solutions", None, None, None),
    (36, 88, "Level 2", "short_answer", "(a) Solve the simultaneous equations $\\begin{cases} -3x + 5y + 6 = 0 \\\\ 2x - 4y - 3 = 0 \\end{cases}$.\n(b) Hence, solve the simultaneous equations $\\begin{cases} 3(3a + 2b) - 5\\left(\\frac{9a - b}{2}\\right) = 6 \\\\ 2(3a + 2b) - 4\\left(\\frac{9a - b}{2}\\right) = 3 \\end{cases}$.", "(a) $x = \\frac{9}{2}, y = \\frac{3}{2}$\n(b) $a = \\frac{1}{2}, b = \\frac{3}{2}$", None, None, None),
    (37, 89, "Level 2", "short_answer", "The graphs of the equations $ax + by = -19$ and $bx - ay = -9$ intersect at a point $(3, -5)$, where $a$ and $b$ are constants.\n(a) Find the values of $a$ and $b$.\n(b) Three lines are said to be concurrent if they intersect at the same point. Are the graphs of the equations $ax + by = -19$, $bx - ay = -9$ and $a^2x + b^2y = 7$ concurrent? Explain your answer.", "(a) $a = -3, b = 2$\n(b) Yes", None, None, None),
    (38, 89, "Level 2", "short_answer", "The figure shows a cube.\n(a) Find the values of $x$ and $y$.\n(b) Find the volume of the cube.", "(a) $x = \\frac{5}{2}, y = \\frac{3}{2}$\n(b) $1331\\text{ cm}^3$", None, None, "rev2_q38.png"),
    (39, 89, "Level 2", "short_answer", "Someone claims that the following equation must not be an identity: $3px(x + 2) + 2q(x^2 - 10) = (x + 4q + 12p)(x + 5)$. Do you agree? Explain your answer.", "Yes", None, None, None),
    (40, 89, "Level 2", "short_answer", "The production rates of machine $A$ and machine $B$ are $x$ products per hour and $y$ products per minute respectively. $1$ machine $A$ and $1$ machine $B$ can produce a total of $660$ products in $2$ hours. $2$ machines $A$ and $3$ machines $B$ can produce a total of $1680$ products in $2$ hours.\n(a) Find the values of $x$ and $y$.\n(b) Which machine is more productive? Explain your answer.", "(a) $x = 150, y = 3$\n(b) $B$", None, None, None),
    (41, 89, "Level 2", "short_answer", "The prices of phone $A$ and phone $B$ are $\\$5000$ and $\\$4000$ respectively. If the price of phone $A$ is increased by $x\\%$ while that of phone $B$ is decreased by $y\\%$, the total price of the two phones will be increased by $8\\%$. If the price of phone $A$ is decreased by $2x\\%$ while that of phone $B$ is increased by $3y\\%$, the total price of the two phones will be decreased by $\\$760$. Find the values of $x$ and $y$.", "$x = 28, y = 17$", None, None, None),
    (42, 89, "Challenging", "short_answer", "(a) Solve the simultaneous equations $\\begin{cases} x + y = 0.045 \\\\ \\frac{1}{2}x + 2y = 0.0525 \\end{cases}$.\n(b) The distance between city $P$ and city $Q$ is $100\\text{ km}$. In the first journey, Peter drives from city $P$ to city $Q$ at a constant speed of $a\\text{ km/h}$ and then drives back to city $P$ at a constant speed of $b\\text{ km/h}$ in $4.5$ hours. In the second journey, Peter drives from city $P$ to city $Q$ at a constant speed of $2a\\text{ km/h}$ and then drives back to city $P$ at a constant speed of $0.5b\\text{ km/h}$ in $5.25$ hours.\n(i) Set up the simultaneous equations in $a$ and $b$.\n(ii) Using the results of (a) and (b)(i), find the values of $a$ and $b$.", "(a) $x = 0.025, y = 0.02$ (or $x = \\frac{1}{40}, y = \\frac{1}{50}$)\n(b) (i) $\\begin{cases} \\frac{100}{a} + \\frac{100}{b} = 4.5 \\\\ \\frac{50}{a} + \\frac{200}{b} = 5.25 \\end{cases}$\n(ii) $a = 40, b = 50$", None, None, None),
    (43, 90, "Multiple-choice", "single_choice", "Referring to the figure, the solution of the simultaneous equations $\\begin{cases} x + y = 4 \\\\ 4x - y = 6 \\end{cases}$ is", "B", ["$(2, 1)$.", "$(2, 2)$.", "$(2, 4)$.", "$(4, 2)$."], 2, "rev2_q43.png"),
    (44, 90, "Multiple-choice", "single_choice", "Which of the following points does NOT lie on the graph of the equation $4x - 3y = 12$?", "C", ["$(0, -4)$", "$(3, 0)$", "$(4, 1.5)$", "$(4.5, 2)$"], 3, None),
    (45, 90, "Multiple-choice", "single_choice", "If $(p, 3)$ is a solution of the equation $4x - py = 7$, then $p =$", "D", ["$-7$.", "$-1$.", "$1$.", "$7$."], 4, None),
    (46, 90, "Multiple-choice", "single_choice", "Solve the simultaneous equations $\\begin{cases} 2x + 3y = -17 \\\\ 5x + 4y = 3 \\end{cases}$.", "A", ["$x = 11, y = -13$", "$x = -11, y = 13$", "$x = 13, y = -11$", "$x = -13, y = 11$"], 1, None),
    (47, 90, "Multiple-choice", "single_choice", "If $5a - 3b = -1$ and $3a + b = -9$, then $a =$", "B", ["$-3$.", "$-2$.", "$2$.", "$3$."], 2, None),
    (48, 90, "Multiple-choice", "single_choice", "Which of the following simultaneous equations has infinitely many solutions?", "D", ["$\\begin{cases} x = y \\\\ 2y = x + 3 \\end{cases}$", "$\\begin{cases} 4x + y = 15 \\\\ 3y = 20 - 12x \\end{cases}$", "$\\begin{cases} y = 5x + 3 \\\\ 3y + 4x = 47 \\end{cases}$", "$\\begin{cases} 4x + 6y = 10 \\\\ 2x = 5 - 3y \\end{cases}$"], 4, None),
    (49, 90, "Multiple-choice", "single_choice", "If $(x + 3m)(x - 4) \\equiv (x + 2n)(x - 3) - 4m + 4$, where $m$ and $n$ are constants, then $m =$", "C", ["$-1$.", "$-\\frac{1}{2}$.", "$7$.", "$10$."], 3, None),
    (50, 90, "Multiple-choice", "single_choice", "A sum of money is shared between Sam and Tina. Sam receives $40\\%$ of the money and Tina receives the rest. The amount Sam receives is $\\$1600$ less than what Tina receives. If Sam receives $\\$x$ and Tina receives $\\$y$, which of the following pairs of simultaneous equations shows the relation between $x$ and $y$?", "A", ["$\\begin{cases} 3x = 2y \\\\ y - x = 1600 \\end{cases}$", "$\\begin{cases} 2x = 3y \\\\ y - x = 1600 \\end{cases}$", "$\\begin{cases} 3x = 2y \\\\ x - y = 1600 \\end{cases}$", "$\\begin{cases} 2x = 3y \\\\ x - y = 1600 \\end{cases}$"], 1, None),
    (51, 90, "Multiple-choice", "single_choice", "The price of $1$ jacket and $2$ shirts is $\\$440$. If the price of $2$ jackets and $3$ shirts is $\\$720$, then the price of a shirt is", "D", ["$\\$120$.", "$\\$140$.", "$\\$150$.", "$\\$160$."], 4, None),
    (52, 90, "Multiple-choice", "single_choice", "Amy and Billy have some money. If Amy gives $\\$9$ to Billy, they will have the same amount. If Billy gives $\\$4$ to Amy, the amount Billy has will become $48\\%$ of the amount Amy has. How much do they have altogether?", "D", ["$\\$41$", "$\\$46$", "$\\$50$", "$\\$74$"], 4, None),
    (53, 91, "Exam Practice", "short_answer", "A bookstore sells only two kinds of books: Chinese books and English books. The prices of each Chinese book and each English book are $\\$58$ and $\\$84$ respectively. On a certain day, the number of Chinese books sold is $80$ more than the number of English books sold and the income from selling the books is $\\$27\\,360$. Find the total number of books sold that day.", "$400$", None, None, None),
    (54, 91, "Exam Practice", "short_answer", "There are a total of $68$ milk candies and chocolate candies in a box and the candies are distributed evenly to $4$ children. Each child receives the same number of candies. For each child, there are $3$ more milk candies than chocolate candies. Find the original number of chocolate candies in the box.", "$28$", None, None, None),
    (55, 91, "Exam Practice", "single_choice", "If $3\\alpha + \\beta = 5 = 7\\alpha + 4\\beta$, then $\\alpha =$", "C", ["$-4$.", "$-3$.", "$3$.", "$4$."], 3, None),
    (56, 91, "Exam Practice", "single_choice", "If $(x, y) = (1, 3)$ is the solution of the simultaneous equations $\\begin{cases} ax + by = 7 \\\\ bx + ay = -3 \\end{cases}$, then $a =$", "B", ["$-3$.", "$-2$.", "$2$.", "$3$."], 2, None),
    (57, 91, "Exam Practice", "single_choice", "The price of $2$ basketballs and $5$ footballs is $\\$820$ while the price of $3$ basketballs and $2$ footballs is $\\$570$. Find the price of $4$ basketballs and $3$ footballs.", "B", ["$\\$770$", "$\\$800$", "$\\$810$", "$\\$840$"], 2, None),
]
for qn, pg, lv, qt, st, an, opts, corr, fig in rev2_items:
    cb.add(K, N, qn, pg, lv, qt, st, an, options=opts, correct=corr, figure=fig)

# ==================== 02.15 Investigation Task (1 - 5) ====================
N = "02.15 Investigation Task"
K = "investigation_task"
inv_items = [
    (1, 92, "Let $c, s$ and $p$ be the prices (in dollars) of a cow, a sheep, and a pig respectively. Represent the problem from *The Nine Chapters on the Mathematical Art* by simultaneous equations. Fill in the blanks:\n(1) $2c +$ ___ $s -$ ___ $p =$ ___\n(2) ___ $c - 9s +$ ___ $p =$ ___\n(3) $-$ ___ $c +$ ___ $s + 8p =$ ___", "$5, 13, 1000$; $3, 3, 0$; $5, 6, -600$"),
    (2, 92, "(a) Make $c$ the subject of (2) to obtain an equation (4).\n(b) (i) Substitute (4) into (1) to obtain an equation (5).\n(ii) Substitute (4) into (3) to obtain an equation (6).", "(a) $c = 3s - p$\n(b) (i) $11s - 15p = 1000$\n(ii) $-9s + 13p = -600$"),
    (3, 92, "(a) Are equations (5) and (6) linear equations in two unknowns?\n(b) Hence, find the values of $s$ and $p$.", "(a) Yes\n(b) $s = 500, p = 300$"),
    (4, 92, "Find the value of $c$.", "$1200$"),
    (5, 92, "We (can / cannot) solve linear equations in three unknowns by the method of substitution.", "can"),
]
for qn, pg, st, an in inv_items:
    cb.add(K, N, qn, pg, "Investigation Task", "short_answer", st, an)

if __name__ == "__main__":
    cb.save("Ch 2 Simultaneous Equations", update_manifest=False)
