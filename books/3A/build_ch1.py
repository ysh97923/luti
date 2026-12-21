import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3A", "ch1", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3A", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Exercise 1.0 (p005)
    ("fig_ex10_2.png", 5, [140, 244, 602, 274]),
    # Concept Check 3 (p010)
    ("fig_cc3_1.png", 10, [178, 136, 392, 199]),
    ("fig_cc3_2.png", 10, [178, 302, 392, 366]),
    # Quick Drill 2 (p011)
    ("fig_qd2_a.png", 11, [112, 128, 322, 188]),
    ("fig_qd2_b.png", 11, [400, 128, 600, 188]),
    ("fig_qd2_c.png", 11, [112, 188, 322, 254]),
    ("fig_qd2_d.png", 11, [402, 188, 600, 254]),
    # Test Yourself 2 (p011)
    ("fig_ty2_a.png", 11, [714, 171, 898, 225]),
    ("fig_ty2_b.png", 11, [715, 229, 898, 286]),
    ("fig_ty2_c.png", 11, [714, 288, 898, 340]),
    ("fig_ty2_d.png", 11, [715, 345, 898, 400]),
    # Consolidation 1 Q3 (p011)
    ("fig_con1_3a.png", 11, [144, 722, 352, 804]),
    ("fig_con1_3b.png", 11, [391, 722, 598, 790]),
    # Exercise 1.1 (p012)
    ("fig_ex11_1.png", 12, [736, 150, 946, 217]),
    ("fig_ex11_2.png", 12, [736, 232, 946, 298]),
    ("fig_ex11_11.png", 12, [736, 838, 946, 904]),
    ("fig_ex11_12.png", 12, [736, 919, 946, 985]),
    # Exercise 1.1 (p013)
    ("fig_ex11_15a.png", 13, [142, 248, 354, 314]),
    ("fig_ex11_15b.png", 13, [408, 248, 620, 314]),
    ("fig_ex11_15c.png", 13, [142, 316, 354, 376]),
    ("fig_ex11_15d.png", 13, [408, 316, 620, 376]),
    ("fig_ex11_16a.png", 13, [142, 386, 354, 469]),
    ("fig_ex11_16b.png", 13, [408, 386, 620, 454]),
    # Revision Exercise 1 (p032, p034, p035)
    ("fig_rev1_5a.png", 32, [170, 596, 380, 658]),
    ("fig_rev1_5b.png", 32, [424, 596, 626, 658]),
    ("fig_rev1_34.png", 34, [742, 708, 948, 810]),
    ("fig_rev1_38.png", 35, [116, 366, 358, 604]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch1"))

cb = ChapterBuilder(
    1,
    "01 Chapter 1 Inequalities",
    "ch1",
    book_prefix="3A",
    book_name="教图 创新数学【教材 英文版】 3A",
    source_pdf=PDF_PATH,
)

# ==================== 01.01 Review Quiz (1) ====================
N = "01.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 4, "Review Quiz 1", "short_answer",
       "Solve the following equations.\n(a) $5a - 2 = 3a + 8$\n(b) $2(x - 4) = 7x - 3$\n(c) $\\frac{k}{2} + \\frac{3k}{4} = 15$",
       "(a) $5$  (b) $-1$  (c) $12$")

# ==================== 01.02 Exercise 1.0 (1 - 12) ====================
N = "01.02 Exercise 1.0"
K = "ex1_0"
cb.add(K, N, 1, 5, "Ex 1.0 Q1", "short_answer",
       "Fill in the blanks with signs '$>$', '$=$' or '$<$'.\n(a) $-7 \\square 0$\n(b) $5 \\square -8$\n(c) $2.3 \\square \\frac{23}{10}$",
       "(a) $<$  (b) $>$  (c) $=$")
cb.add(K, N, 2, 5, "Ex 1.0 Q2", "short_answer",
       "Write down the numbers represented by $A$, $B$ and $C$ on the number line below.",
       "$A = 2, B = -8, C = 8$",
       figure="fig_ex10_2.png")
cb.add(K, N, 3, 5, "Ex 1.0 Q3", "short_answer",
       "Represent the following sentences or phrases by algebraic expressions.\n(a) Divide $t$ by $5$.\n(b) The product of $4$ and $y$.",
       "(a) $\\frac{t}{5}$  (b) $4y$")
cb.add(K, N, 4, 5, "Ex 1.0 Q4", "short_answer",
       "Represent the following sentences or phrases by algebraic expressions.\n(a) The difference when $10$ is subtracted from the sum of $h$ and $k$.\n(b) Add $3$ to the quotient when $x$ is divided by $2$.",
       "(a) $h + k - 10$  (b) $\\frac{x}{2} + 3$")
cb.add(K, N, 5, 5, "Ex 1.0 Q5", "short_answer",
       "Solve each of the following equations.\n(a) $3x - 1 = 17$\n(b) $\\frac{k}{4} + 3 = -8$",
       "(a) $6$  (b) $-44$")
cb.add(K, N, 6, 5, "Ex 1.0 Q6", "short_answer",
       "Solve each of the following equations.\n(a) $5u - 18 = 2u$\n(b) $13 - m = 4m - 2$",
       "(a) $6$  (b) $3$")
cb.add(K, N, 7, 5, "Ex 1.0 Q7", "short_answer",
       "Solve each of the following equations.\n(a) $7(a - 2) = a + 10$\n(b) $4h + 11 = -3(h + 1)$",
       "(a) $4$  (b) $-2$")
cb.add(K, N, 8, 5, "Ex 1.0 Q8", "short_answer",
       "Solve each of the following equations.\n(a) $\\frac{2u}{3} + 15 = \\frac{7u}{3}$\n(b) $\\frac{r}{2} + \\frac{5r}{6} = 32$",
       "(a) $9$  (b) $24$")
cb.add(K, N, 9, 5, "Ex 1.0 Q9", "short_answer",
       "Arrange $3, -3.2, \\frac{9}{4}, 2.7, 0$ and $-\\frac{11}{3}$ in ascending order using the symbol '$<$'.",
       "$-\\frac{11}{3} < -3.2 < 0 < \\frac{9}{4} < 2.7 < 3$")
cb.add(K, N, 10, 5, "Ex 1.0 Q10", "short_answer",
       "Arrange $-0.75, \\frac{2}{5}, 0.25, -\\frac{4}{7}, \\frac{5}{9}$ and $-0.45$ in descending order using the symbol '$>$'.",
       "$\\frac{5}{9} > \\frac{2}{5} > 0.25 > -0.45 > -\\frac{4}{7} > -0.75$")
cb.add(K, N, 11, 5, "Ex 1.0 Q11", "short_answer",
       "Solve each of the following equations.\n(a) $3(2b + 1) = -2(1 - 2b) + 1$\n(b) $3[2 - 3(t - 2)] = -5t$",
       "(a) $-2$  (b) $6$")
cb.add(K, N, 12, 5, "Ex 1.0 Q12", "short_answer",
       "Solve each of the following equations.\n(a) $\\frac{5n}{12} + \\frac{2n + 1}{4} = -8$\n(b) $\\frac{8n + 1}{10} - \\frac{3}{2} = \\frac{n + 2}{5}$",
       "(a) $-9$  (b) $3$")

# ==================== 01.03 Quick Drill (1 - 2) ====================
N = "01.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 10, "Quick Drill 1", "short_answer",
       "Represent the solutions of each of the following inequalities graphically.\n(a) $x > -4$\n(b) $x \\ge 8$\n(c) $x \\le 6.5$\n(d) $x < -1$",
       "(a) Hollow dot at $-4$, arrow to the right  (b) Solid dot at $8$, arrow to the right  (c) Solid dot at $6.5$, arrow to the left  (d) Hollow dot at $-1$, arrow to the left")
cb.add(K, N, 2, 11, "Quick Drill 2", "short_answer",
       "Write down the inequality in $x$ represented by each of the following diagrams.\n(a) See diagram (a).\n(b) See diagram (b).\n(c) See diagram (c).\n(d) See diagram (d).",
       "(a) $x < 2$  (b) $x > 4.5$  (c) $x \\le -1.7$  (d) $x \\ge -0.4$",
       figure=["fig_qd2_a.png", "fig_qd2_b.png", "fig_qd2_c.png", "fig_qd2_d.png"])

# ==================== 01.04 Test Yourself (1 - 2) ====================
N = "01.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 10, "Test Yourself 1", "short_answer",
       "Represent the solutions of each of the following inequalities graphically.\n(a) $x < -5$\n(b) $x \\le 3.5$\n(c) $x \\ge 2$\n(d) $x > -9.8$",
       "(a) Hollow dot at $-5$, arrow to the left  (b) Solid dot at $3.5$, arrow to the left  (c) Solid dot at $2$, arrow to the right  (d) Hollow dot at $-9.8$, arrow to the right")
cb.add(K, N, 2, 11, "Test Yourself 2", "short_answer",
       "Write down the inequality in $x$ represented by each of the following diagrams.\n(a) See diagram (a).\n(b) See diagram (b).\n(c) See diagram (c).\n(d) See diagram (d).",
       "(a) $x > -6$  (b) $x < -5.7$  (c) $x \\ge 3.8$  (d) $x \\le 12.5$",
       figure=["fig_ty2_a.png", "fig_ty2_b.png", "fig_ty2_c.png", "fig_ty2_d.png"])

# ==================== 01.05 Classwork (1.1 - 1.11) ====================
N = "01.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 7, "CW 1.1", "short_answer",
       "Represent the following sentences by inequalities.\n(a) The difference of subtracting $k$ from $5$ is greater than $30$.\n(b) The sum of $2$ and $b$ is not greater than the product of $c$ and $5$.",
       "(a) $5 - k > 30$  (b) $2 + b \\le 5c$")
cb.add(K, N, 2, 8, "CW 1.2", "short_answer",
       "(a) Is $m = 4$ a solution of the inequality $20 - 4m \\le 5$?\n(b) Is $u = -1$ a solution of the inequality $\\frac{u + 9}{2} > 4$?",
       "(a) Yes  (b) No")
cb.add(K, N, 3, 18, "CW 1.3", "short_answer",
       "Suppose that $y = \\frac{x - 5}{8}$. If $x \\le -3$, find the range of values of $y$.",
       "$y \\le -1$")
cb.add(K, N, 4, 18, "CW 1.4", "short_answer",
       "Suppose that $P = 8 - \\frac{k}{3}$. If $k \\ge -6$, find the range of values of $P$.",
       "$P \\le 10$")
cb.add(K, N, 5, 19, "CW 1.5", "short_answer",
       "Suppose that $u > v$. Determine whether $-\\frac{u}{3} + 4 > -\\frac{v}{3} + 4$ is true or false.",
       "False")
cb.add(K, N, 6, 23, "CW 1.6", "short_answer",
       "Solve the inequality $-2x + 5 < 11$ and represent the solutions graphically.",
       "$x > -3$")
cb.add(K, N, 7, 23, "CW 1.7", "short_answer",
       "Solve the inequality $5x - 1 < -3(x - 5)$ and represent the solutions graphically.",
       "$x < 2$")
cb.add(K, N, 8, 24, "CW 1.8", "short_answer",
       "Consider the inequality $-\\frac{3x}{2} \\ge \\frac{-x + 22}{8}$.\n(a) Solve the inequality and represent the solutions graphically.\n(b) Write down the greatest negative integer satisfying the inequality.",
       "(a) $x \\le -2$  (b) $-2$")
cb.add(K, N, 9, 25, "CW 1.9", "short_answer",
       "The prices of an apple and an orange are \\$3 and \\$4 respectively. Andy spends less than \\$50 to buy $8$ apples and some oranges. Find the maximum possible number of oranges that Andy buys.",
       "$6$")
cb.add(K, N, 10, 25, "CW 1.10", "short_answer",
       "The sum of three consecutive odd numbers exceeds $250$. Find the least possible value of the largest number.",
       "$87$")
cb.add(K, N, 11, 26, "CW 1.11", "short_answer",
       "Pens and pencils are sold in a store. The prices of a pen and a pencil are \\$4 and \\$2 respectively. It is given that the total number of pens and pencils in the store is $60$, and the total price of them is less than \\$205. Find the minimum possible number of pencils in the store.",
       "$18$")

# ==================== 01.06 Concept Check (1 - 9, individual items) ====================
N = "01.06 Concept Check"
K = "concept_check"
# Concept Check 1 (p. 1.6 -> p007)
cb.add(K, N, 1, 7, "CC1 #1", "short_answer",
       "Represent the following sentence by an inequality: The length ($x\\text{ cm}$) of a wire is greater than $88\\text{ cm}$.",
       "$x > 88$")
cb.add(K, N, 2, 7, "CC1 #2", "short_answer",
       "Represent the following sentence by an inequality: Mr. Lee's hourly wage (\\$$W$) is at least \\$50.",
       "$W \\ge 50$")
cb.add(K, N, 3, 7, "CC1 #3", "short_answer",
       "Represent the following sentence by an inequality: The height ($h\\text{ m}$) of a car entering a car park must not exceed the height limit of $2.2\\text{ m}$.",
       "$h \\le 2.2$")
cb.add(K, N, 4, 7, "CC1 #4", "short_answer",
       "Fill in the blank: For the inequality $k + 1 < 4$, the sum of $k$ and $1$ is ________ $4$.",
       "less than")
cb.add(K, N, 5, 7, "CC1 #5", "short_answer",
       "Fill in the blank: For the inequality $9a > 5$, the product of $9$ and $a$ is ________ $5$.",
       "greater than")
# Concept Check 2 (p. 1.7 -> p008)
cb.add(K, N, 6, 8, "CC2 #1", "short_answer",
       "Choose 'is' or 'is not': $a = 5$ (is / is not) a solution of the inequality $a > 5$.",
       "is not")
cb.add(K, N, 7, 8, "CC2 #2", "short_answer",
       "Choose 'is' or 'is not': $m = 1$ (is / is not) a solution of the inequality $m \\le 1$.",
       "is")
# Concept Check 3 (p. 1.9 -> p010)
cb.add(K, N, 8, 10, "CC3 #1", "short_answer",
       "The diagram shows the solutions of an inequality. Which of the following numbers satisfy the inequality?\n$8, 0, -2, 5, -5, 1, -1, -7, 10$",
       "$-2, -1, 0, 1, 5, 8, 10$",
       figure="fig_cc3_1.png")
cb.add(K, N, 9, 10, "CC3 #2", "short_answer",
       "The diagram shows the solutions of an inequality. Write down the greatest integer that satisfies the inequality.",
       "$9$",
       figure="fig_cc3_2.png")
# Concept Check 4 (p. 1.13 -> p014)
cb.add(K, N, 10, 14, "CC4 #1", "short_answer",
       "Determine whether the following must be true: If $h \\ge k$ and $k \\ge 8$, then $h \\ge 8$.",
       "Yes")
cb.add(K, N, 11, 14, "CC4 #2", "short_answer",
       "Determine whether the following must be true: If $m < n$ and $n < -7$, then $m > -7$.",
       "No")
cb.add(K, N, 12, 14, "CC4 #3", "short_answer",
       "Determine whether the following must be true: If $u \\le 3$ and $v \\ge 3$, then $u \\le v$.",
       "Yes")
# Concept Check 5 (p. 1.14 -> p015)
cb.add(K, N, 13, 15, "CC5 #1", "short_answer",
       "Determine whether the following must be true: If $h \\ge k$, then $h + 3 \\ge k + 3$.",
       "Yes")
cb.add(K, N, 14, 15, "CC5 #2", "short_answer",
       "Determine whether the following must be true: If $m < 10$, then $m - c < 10 - c$.",
       "Yes")
cb.add(K, N, 15, 15, "CC5 #3", "short_answer",
       "Determine whether the following must be true: If $n \\le 8$, then $t + n \\le t + 8$.",
       "Yes")
cb.add(K, N, 16, 15, "CC5 #4", "short_answer",
       "Determine whether the following must be true: If $r > s$, then $4 + s < 4 + r$.",
       "Yes")
cb.add(K, N, 17, 15, "CC5 #5", "short_answer",
       "Fill in the blank with signs '$>$', '$<$', '$\\ge$' or '$\\le$': If $a < b$, then $a + 3 \\square b + 3$.",
       "$<$")
cb.add(K, N, 18, 15, "CC5 #6", "short_answer",
       "Fill in the blank with signs '$>$', '$<$', '$\\ge$' or '$\\le$': If $u \\ge -5$, then $u - v \\square -5 - v$.",
       "$\\ge$")
# Concept Check 6 (p. 1.16 -> p017)
cb.add(K, N, 19, 17, "CC6 #1", "short_answer",
       "Determine whether the following must be true: If $p \\ge q$, then $3p \\ge 3q$.",
       "Yes")
cb.add(K, N, 20, 17, "CC6 #2", "short_answer",
       "Determine whether the following must be true: If $m < 4$ and $v > 0$, then $mv < 4v$.",
       "Yes")
cb.add(K, N, 21, 17, "CC6 #3", "short_answer",
       "Determine whether the following must be true: If $r > s$, then $\\frac{r}{5} < \\frac{s}{5}$.",
       "No")
cb.add(K, N, 22, 17, "CC6 #4", "short_answer",
       "Determine whether the following must be true: If $x \\le y$, then $-\\frac{x}{3} \\ge -\\frac{y}{3}$.",
       "Yes")
cb.add(K, N, 23, 17, "CC6 #5", "short_answer",
       "Fill in the blank with signs '$>$', '$<$', '$\\ge$' or '$\\le$': If $b \\ge 8$ and $c < 0$, then $bc \\square 8c$.",
       "$\\le$")
cb.add(K, N, 24, 17, "CC6 #6", "short_answer",
       "Fill in the blank with signs '$>$', '$<$', '$\\ge$' or '$\\le$': If $k < 2$, then $-6k \\square -12$.",
       "$>$")
# Concept Check 7 (p. 1.21 -> p022)
cb.add(K, N, 25, 22, "CC7 #1", "short_answer",
       "Determine whether the following is a linear inequality in one unknown: $x - 5 \\ge 2(x - 1)$.",
       "Yes")
cb.add(K, N, 26, 22, "CC7 #2", "short_answer",
       "Determine whether the following is a linear inequality in one unknown: $m - 3n < 8$.",
       "No")
cb.add(K, N, 27, 22, "CC7 #3", "short_answer",
       "Determine whether the following is a linear inequality in one unknown: $u^2 + 3u \\le 4$.",
       "No")
cb.add(K, N, 28, 22, "CC7 #4", "short_answer",
       "Determine whether the following is a linear inequality in one unknown: $\\frac{a - 2}{5} + \\frac{a}{3} > -2$.",
       "Yes")
# Concept Check 8 (p. 1.21 -> p022)
cb.add(K, N, 29, 22, "CC8 #1", "short_answer",
       "Solve the inequality: $2k - 1 \\ge 5$.",
       "$k \\ge 3$")
cb.add(K, N, 30, 22, "CC8 #2", "short_answer",
       "Solve the inequality: $5n + 3 < -7$.",
       "$n < -2$")
cb.add(K, N, 31, 22, "CC8 #3", "short_answer",
       "Solve the inequality: $6 + \\frac{a}{3} \\le 10$.",
       "$a \\le 12$")
cb.add(K, N, 32, 22, "CC8 #4", "short_answer",
       "Solve the inequality: $\\frac{b - 9}{2} > -4$.",
       "$b > 1$")
# Concept Check 9 (p. 1.23 -> p024)
cb.add(K, N, 33, 24, "CC9 #1", "short_answer",
       "Fill in the blank: The least positive integer satisfying $n \\ge 5$ is ________.",
       "$5$")
cb.add(K, N, 34, 24, "CC9 #2", "short_answer",
       "Fill in the blank: The greatest non-negative integer satisfying $k < 3$ is ________.",
       "$2$")
cb.add(K, N, 35, 24, "CC9 #3", "short_answer",
       "Fill in the blank: The least negative integer satisfying $x > -6$ is ________.",
       "$-5$")
cb.add(K, N, 36, 24, "CC9 #4", "short_answer",
       "Fill in the blank: If $y$ is a non-negative integer satisfying $y \\le 8.5$, then the least value of $y$ is ________.",
       "$0$")
cb.add(K, N, 37, 24, "CC9 #5", "short_answer",
       "Fill in the blank: If $a$ is a negative integer satisfying $a < 7$, then the greatest value of $a$ is ________.",
       "$-1$")

# ==================== 01.07 Consolidation (1 - 3, individual items) ====================
N = "01.07 Consolidation"
K = "consolidation"
# Consolidation 1 (p. 1.10 -> p011)
cb.add(K, N, 1, 11, "Con1 #1", "short_answer",
       "Represent the following sentences by inequalities.\n(a) $a$ is at most $30$.\n(b) The sum of $x$ and $y$ is not less than $7$.\n(c) $5$ times $k$ exceeds the quotient when $h$ is divided by $3$.",
       "(a) $a \\le 30$  (b) $x + y \\ge 7$  (c) $5k > \\frac{h}{3}$")
cb.add(K, N, 2, 11, "Con1 #2", "short_answer",
       "(a) Is $t = 20$ a solution of the inequality $t - 15 \\ge -13$?\n(b) Is $b = -6$ a solution of the inequality $4 - \\frac{2b}{3} < -5$?",
       "(a) Yes  (b) No")
cb.add(K, N, 3, 11, "Con1 #3", "short_answer",
       "Write down the inequality in $x$ represented by each of the following diagrams.\n(a) See diagram (a).\n(b) See diagram (b).",
       "(a) $x \\le -\\frac{3}{2}$  (b) $x > 0$",
       figure=["fig_con1_3a.png", "fig_con1_3b.png"])
cb.add(K, N, 4, 11, "Con1 #4", "short_answer",
       "(a) Represent the solutions of $k \\ge 3.2$ graphically.\n(b) Write down the least integer that satisfies $k \\ge 3.2$.",
       "(a) Solid dot at $3.2$, arrow to the right  (b) $4$")
# Consolidation 2 (p. 1.18 -> p019)
cb.add(K, N, 5, 19, "Con2 #1", "short_answer",
       "Fill in the blanks with signs '$>$', '$<$', '$\\ge$' or '$\\le$'.\n(a) If $a \\ge b$, then $a + 7 \\square b + 7$.\n(b) If $m > n$, then $-3m \\square -3n$.\n(c) If $p < -8$ and $q > -8$, then $p \\square q$.",
       "(a) $\\ge$  (b) $<$  (c) $<$")
cb.add(K, N, 6, 19, "Con2 #2", "short_answer",
       "Determine whether each of the following must be true.\n(a) If $r \\ge 0$ and $s \\le 0$, then $s \\le r$.\n(b) If $c > -6$, then $c + d < d - 6$.\n(c) If $h \\le 1$, then $-\\frac{h}{5} \\ge -\\frac{1}{5}$.",
       "(a) Yes  (b) No  (c) Yes")
cb.add(K, N, 7, 19, "Con2 #3", "short_answer",
       "Consider $y = -3 + 5x$. If $x \\le 4$, find the range of values of $y$.",
       "$y \\le 17$")
cb.add(K, N, 8, 19, "Con2 #4", "short_answer",
       "Suppose that $x \\ge y$. Determine whether each of the following must be true.\n(a) $\\frac{x + 2}{3} \\ge \\frac{y + 2}{3}$\n(b) $5y - 4 \\le -4 + 5x$",
       "(a) Yes  (b) Yes")
# Consolidation 3 (p. 1.25 -> p026)
cb.add(K, N, 9, 26, "Con3 #1", "short_answer",
       "Solve each of the following inequalities.\n(a) $4 - n < -3$\n(b) $8k + 1 \\ge -11$",
       "(a) $n > 7$  (b) $k \\ge -\\frac{3}{2}$")
cb.add(K, N, 10, 26, "Con3 #2", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $\\frac{-5x + 1}{6} > -\\frac{3}{2}$\n(b) $3(y - 2) \\le -5 + 7y$",
       "(a) $x < 2$  (b) $y \\ge -\\frac{1}{4}$")
cb.add(K, N, 11, 26, "Con3 #3", "short_answer",
       "Consider the inequality $\\frac{n + 5}{4} - \\frac{n}{6} \\ge 1$.\n(a) Solve the inequality and represent the solutions graphically.\n(b) Write down the greatest negative integer satisfying the inequality.",
       "(a) $n \\ge -3$  (b) $-1$")
cb.add(K, N, 12, 26, "Con3 #4", "short_answer",
       "Miss Chan wants to buy $3$ pencil cases and some colour pens with \\$300. The prices of a pencil case and a colour pen are \\$40 and \\$8 respectively. At most how many colour pens can Miss Chan buy?",
       "$22$")
cb.add(K, N, 13, 26, "Con3 #5", "short_answer",
       "The price of a bottle of oil $A$ is half of the price of a bottle of oil $B$. Mrs. Cheung spends more than \\$560 to buy $7$ bottles of oil $A$ and $5$ bottles of oil $B$. Find the least possible prices of the two kinds of oil, correct to the nearest dollar.",
       "Oil $A$: \\$33, oil $B$: \\$66")

# ==================== 01.08 Exercise 1.1 (1 - 22) ====================
N = "01.08 Exercise 1.1"
K = "ex1_1"
cb.add(K, N, 1, 12, "Ex 1.1 Q1", "short_answer",
       "The diagram represents the solutions of an inequality. Which of the following numbers satisfy the inequality?\n$2, 3, 4, 5, 6$",
       "$3, 4, 5, 6$",
       figure="fig_ex11_1.png")
cb.add(K, N, 2, 12, "Ex 1.1 Q2", "short_answer",
       "The diagram represents the solutions of an inequality. Which of the following numbers satisfy the inequality?\n$-7, -2, 0, 3, 4$",
       "$-7, -2$",
       figure="fig_ex11_2.png")
cb.add(K, N, 3, 12, "Ex 1.1 Q3", "short_answer",
       "Represent the following sentences by inequalities.\n(a) $p$ is less than $-3$.\n(b) $R$ is greater than or equal to $7$.\n(c) $u$ is greater than $2.5$.\n(d) $S$ is less than or equal to $-2x$.",
       "(a) $p < -3$  (b) $R \\ge 7$  (c) $u > 2.5$  (d) $S \\le -2x$")
cb.add(K, N, 4, 12, "Ex 1.1 Q4", "short_answer",
       "Represent the following sentences by inequalities.\n(a) $t$ is not greater than $3$.\n(b) $M$ exceeds $12$.\n(c) $C$ is at least $7$.\n(d) $N$ does not exceed $3y$.",
       "(a) $t \\le 3$  (b) $M > 12$  (c) $C \\ge 7$  (d) $N \\le 3y$")
cb.add(K, N, 5, 12, "Ex 1.1 Q5", "short_answer",
       "Represent the following sentence by an inequality: The volume ($V\\text{ mL}$) of milk is not less than $300\\text{ mL}$.",
       "$V \\ge 300$")
cb.add(K, N, 6, 12, "Ex 1.1 Q6", "short_answer",
       "Represent the following sentence by an inequality: The temperature ($T^\\circ\\text{C}$) of a district is at most $-18^\\circ\\text{C}$.",
       "$T \\le -18$")
cb.add(K, N, 7, 12, "Ex 1.1 Q7", "short_answer",
       "Represent the following sentences by inequalities.\n(a) The result of subtracting $4$ from $b$ is less than $23$.\n(b) The product of $x$ and $7$ is not greater than $y$.",
       "(a) $b - 4 < 23$  (b) $7x \\le y$")
cb.add(K, N, 8, 12, "Ex 1.1 Q8", "short_answer",
       "Represent the following sentences by inequalities.\n(a) The sum of $2$ and $a$ exceeds $100$.\n(b) The result of dividing $5$ by $m$ is greater than or equal to $k$.",
       "(a) $2 + a > 100$  (b) $\\frac{5}{m} \\ge k$")
cb.add(K, N, 9, 12, "Ex 1.1 Q9", "short_answer",
       "(a) Is $x = -1$ a solution of the inequality $x + 5 > 6$?\n(b) Is $c = 3$ a solution of the inequality $1 - 3c \\le -7$?\n(c) Is $m = 80$ a solution of the inequality $-3 + \\frac{m}{5} < 8$?",
       "(a) No  (b) Yes  (c) No")
cb.add(K, N, 10, 12, "Ex 1.1 Q10", "short_answer",
       "Determine whether each of the following is a solution of $40 - 7y \\ge 13$.\n(a) $y = 7$\n(b) $y = 2$\n(c) $y = -4$",
       "(a) No  (b) Yes  (c) Yes")
cb.add(K, N, 11, 12, "Ex 1.1 Q11", "short_answer",
       "Write down the least integer that satisfies the inequality represented by the diagram.",
       "$1$",
       figure="fig_ex11_11.png")
cb.add(K, N, 12, 12, "Ex 1.1 Q12", "short_answer",
       "Write down the greatest integer that satisfies the inequality represented by the diagram.",
       "$-7$",
       figure="fig_ex11_12.png")
cb.add(K, N, 13, 13, "Ex 1.1 Q13", "short_answer",
       "Represent the solutions of each of the following inequalities graphically.\n(a) $x > 5$\n(b) $x < 1.8$\n(c) $x \\ge -4$\n(d) $x \\le 8.2$",
       "(a) Hollow dot at $5$, arrow to the right  (b) Hollow dot at $1.8$, arrow to the left  (c) Solid dot at $-4$, arrow to the right  (d) Solid dot at $8.2$, arrow to the left")
cb.add(K, N, 14, 13, "Ex 1.1 Q14", "short_answer",
       "Represent the solutions of each of the following inequalities graphically.\n(a) $x \\ge 0$\n(b) $x > -5.5$\n(c) $x \\le -\\frac{4}{5}$\n(d) $x < -\\frac{8}{3}$",
       "(a) Solid dot at $0$, arrow to the right  (b) Hollow dot at $-5.5$, arrow to the right  (c) Solid dot at $-\\frac{4}{5}$, arrow to the left  (d) Hollow dot at $-\\frac{8}{3}$, arrow to the left")
cb.add(K, N, 15, 13, "Ex 1.1 Q15", "short_answer",
       "Write down the inequality in $x$ represented by each of the following diagrams.\n(a) See diagram (a).\n(b) See diagram (b).\n(c) See diagram (c).\n(d) See diagram (d).",
       "(a) $x > 4$  (b) $x \\ge -2$  (c) $x \\le -3.6$  (d) $x < 12.8$",
       figure=["fig_ex11_15a.png", "fig_ex11_15b.png", "fig_ex11_15c.png", "fig_ex11_15d.png"])
cb.add(K, N, 16, 13, "Ex 1.1 Q16", "short_answer",
       "Write down the inequality in $x$ represented by each of the following diagrams.\n(a) See diagram (a).\n(b) See diagram (b).",
       "(a) $x > -\\frac{1}{2}$  (b) $x \\le 0$",
       figure=["fig_ex11_16a.png", "fig_ex11_16b.png"])
cb.add(K, N, 17, 13, "Ex 1.1 Q17", "short_answer",
       "The weight ($W\\text{ kg}$) of a dog is not less than $3.4\\text{ kg}$.\n(a) Use an inequality to represent the above situation.\n(b) Represent the solutions of the inequality in (a) graphically.",
       "(a) $W \\ge 3.4$  (b) Solid dot at $3.4$, arrow to the right")
cb.add(K, N, 18, 13, "Ex 1.1 Q18", "short_answer",
       "Tom has $N$ bottles of apple juice. David has $4$ bottles of apple juice. Tom and David have more than $10$ bottles of apple juice in total.\n(a) Use an inequality to represent the above situation.\n(b) Is $N = 6$ a solution of the inequality in (a)? Explain your answer.",
       "(a) $N + 4 > 10$  (b) No")
cb.add(K, N, 19, 13, "Ex 1.1 Q19", "short_answer",
       "(a) Represent the solutions of the inequality $x \\le 4.3$ graphically.\n(b) Write down all positive integers satisfying the inequality $x \\le 4.3$.",
       "(a) Solid dot at $4.3$, arrow to the left  (b) $1, 2, 3, 4$")
cb.add(K, N, 20, 13, "Ex 1.1 Q20", "short_answer",
       "(a) Represent the solutions of the inequality $k > -6.8$ graphically.\n(b) Write down all negative integers satisfying the inequality $k > -6.8$.",
       "(a) Hollow dot at $-6.8$, arrow to the right  (b) $-6, -5, -4, -3, -2, -1$")
cb.add(K, N, 21, 13, "Ex 1.1 Q21", "short_answer",
       "(a) Represent the solutions of the inequality $m < 5$ graphically.\n(b) Write down the greatest positive integer satisfying the inequality $m < 5$.",
       "(a) Hollow dot at $5$, arrow to the left  (b) $4$")
cb.add(K, N, 22, 13, "Ex 1.1 Q22", "short_answer",
       "(a) Represent the solutions of the inequality $a \\ge -8.3$ graphically.\n(b) Write down the least negative integer satisfying the inequality $a \\ge -8.3$.",
       "(a) Solid dot at $-8.3$, arrow to the right  (b) $-8$")

# ==================== 01.09 Exercise 1.2 (1 - 18) ====================
N = "01.09 Exercise 1.2"
K = "ex1_2"
cb.add(K, N, 1, 20, "Ex 1.2 Q1", "short_answer",
       "Fill in the blanks.\n(a) If $h \\le k$, then $h + 1 \\le k + \\text{________}$.\n(b) If $\\frac{u}{2} > \\frac{v}{2}$, then $\\text{________} > v$.",
       "(a) $1$  (b) $u$")
cb.add(K, N, 2, 20, "Ex 1.2 Q2", "short_answer",
       "Fill in the blanks.\n(a) If $a \\ge b$ and $\\text{________} \\ge c$, then $a \\ge c$.\n(b) If $m < \\text{________}$ and $x < 0$, then $mx > nx$.",
       "(a) $b$  (b) $n$")
cb.add(K, N, 3, 20, "Ex 1.2 Q3", "short_answer",
       "Fill in the blanks with signs '$>$', '$<$', '$\\ge$' or '$\\le$'.\n(a) If $m > n$, then $m - 4 \\square n - 4$.\n(b) If $r \\ge s$, then $-\\frac{r}{7} \\square -\\frac{s}{7}$.",
       "(a) $>$  (b) $\\le$")
cb.add(K, N, 4, 20, "Ex 1.2 Q4", "short_answer",
       "Fill in the blanks with signs '$>$', '$<$', '$\\ge$' or '$\\le$'.\n(a) If $c > d$ and $c < 3$, then $d \\square 3$.\n(b) If $w \\le -6$, then $w + 6 \\square 0$.",
       "(a) $<$  (b) $\\le$")
cb.add(K, N, 5, 20, "Ex 1.2 Q5", "short_answer",
       "Suppose that $a > 0$. Fill in the blanks with signs '$>$', '$<$', '$\\ge$' or '$\\le$'.\n(a) $2 + a \\square -5 + a$\n(b) $-4a \\square -3a$",
       "(a) $>$  (b) $<$")
cb.add(K, N, 6, 20, "Ex 1.2 Q6", "short_answer",
       "Suppose that $b < 0$. Fill in the blanks with signs '$>$', '$<$', '$\\ge$' or '$\\le$'.\n(a) $b - 1 \\square b - 10$\n(b) $-\\frac{b}{5} \\square -\\frac{b}{8}$",
       "(a) $>$  (b) $>$")
cb.add(K, N, 7, 20, "Ex 1.2 Q7", "short_answer",
       "Suppose that $y = 2x - 5$. If $x < 7$, find the range of values of $y$.",
       "$y < 9$")
cb.add(K, N, 8, 20, "Ex 1.2 Q8", "short_answer",
       "Suppose that $F = 3(u - 2)$. If $u \\le 5$, find the range of values of $F$.",
       "$F \\le 9$")
cb.add(K, N, 9, 20, "Ex 1.2 Q9", "short_answer",
       "Suppose that $x = -5t + 1$. If $t > -2$, find the range of values of $x$.",
       "$x < 11$")
cb.add(K, N, 10, 20, "Ex 1.2 Q10", "short_answer",
       "Suppose that $R = -4 - \\frac{c}{5}$. If $c \\ge 10$, find the range of values of $R$.",
       "$R \\le -6$")
cb.add(K, N, 11, 21, "Ex 1.2 Q11", "short_answer",
       "Suppose that $a \\le b$. Determine whether $-9 + 2a \\ge -9 + 2b$ is true or false.",
       "False")
cb.add(K, N, 12, 21, "Ex 1.2 Q12", "short_answer",
       "Suppose that $s < t$. Determine whether $-4s + 4t < 0$ is true or false.",
       "False")
cb.add(K, N, 13, 21, "Ex 1.2 Q13", "short_answer",
       "Suppose that $u \\ge v$. Determine whether $\\frac{u}{5} + v \\ge \\frac{6v}{5}$ is true or false.",
       "True")
cb.add(K, N, 14, 21, "Ex 1.2 Q14", "short_answer",
       "Suppose that $y = -\\frac{5k}{2} - 35$.\n(a) If $k > -8$, find the range of values of $y$.\n(b) (i) Make $k$ the subject of $y = -\\frac{5k}{2} - 35$. (ii) If $y \\le 20$, find the least value of $k$.",
       "(a) $y < -15$  (b) (i) $k = -\\frac{2}{5}(y + 35)$  (ii) $-22$")
cb.add(K, N, 15, 21, "Ex 1.2 Q15", "short_answer",
       "The cost \\$$C$ of making $n$ cupcakes in a bakery can be expressed as $C = 0.3n + 500$.\n(a) If the bakery makes at least $150$ cupcakes, find the range of values of $C$.\n(b) If the cost does not exceed \\$1000, find the greatest possible number of cupcakes that can be made by the bakery.",
       "(a) $C \\ge 545$  (b) $1666$")
cb.add(K, N, 16, 21, "Ex 1.2 Q16", "short_answer",
       "There are $7$ passengers in an elevator and its maximum capacity is $720\\text{ kg}$. Peter carries a cargo that weighs $90\\text{ kg}$ to wait for the elevator, while his weight is $70\\text{ kg}$. Suppose that the average weight of the passengers is $y\\text{ kg}$, and the total weight of the $7$ passengers, Peter and the cargo is $W\\text{ kg}$.\n(a) Express $W$ in terms of $y$.\n(b) Peter gets in the elevator with the cargo. If $y \\le 80$, will the elevator be overloaded? Explain your answer.",
       "(a) $W = 7y + 160$  (b) No")
cb.add(K, N, 17, 21, "Ex 1.2 Q17", "short_answer",
       "Consider $y = \\frac{5(-3x + 4)}{4}$, where $x \\ge -3$.\n(a) Find the range of values of $y$.\n(b) If $y$ is an integer, write down the greatest value of $y$.",
       "(a) $y \\le \\frac{65}{4}$  (b) $16$")
cb.add(K, N, 18, 21, "Ex 1.2 Q18", "short_answer",
       "Suppose that $h \\le k < 0$. Determine whether each of the following must be true.\n(a) $2h^2 \\le 2k^2$\n(b) $-\\frac{3}{h} \\le -\\frac{3}{k}$",
       "(a) No  (b) Yes")

# ==================== 01.10 Exercise 1.3 (1 - 36) ====================
N = "01.10 Exercise 1.3"
K = "ex1_3"
cb.add(K, N, 1, 27, "Ex 1.3 Q1", "short_answer",
       "Determine whether each of the following is a linear inequality in one unknown.\n(a) $a + 1 \\ge 6b$\n(b) $7k - 2 < 3$\n(c) $4 + m^2 > 5m$",
       "(a) No  (b) Yes  (c) No")
cb.add(K, N, 2, 27, "Ex 1.3 Q2", "short_answer",
       "Solve each of the following inequalities.\n(a) $h - 3 \\le 1$\n(b) $5n > -20$\n(c) $\\frac{c}{8} < 2$",
       "(a) $h \\le 4$  (b) $n > -4$  (c) $c < 16$")
cb.add(K, N, 3, 27, "Ex 1.3 Q3", "short_answer",
       "Solve each of the following inequalities.\n(a) $-1 \\le a - 3$\n(b) $18 > -6s$\n(c) $9 \\ge 2 - t$",
       "(a) $a \\ge 2$  (b) $s > -3$  (c) $t \\ge -7$")
cb.add(K, N, 4, 27, "Ex 1.3 Q4", "short_answer",
       "Solve each of the following inequalities.\n(a) $1 + 5k < 0$\n(b) $15m - 3 \\ge 0$\n(c) $4 - 11u \\ge 4$",
       "(a) $k < -\\frac{1}{5}$  (b) $m \\ge \\frac{1}{5}$  (c) $u \\le 0$")
cb.add(K, N, 5, 27, "Ex 1.3 Q5", "short_answer",
       "Solve each of the following inequalities.\n(a) $-3x + 2 > 14$\n(b) $5(b - 7) \\le -35$",
       "(a) $x < -4$  (b) $b \\le 0$")
cb.add(K, N, 6, 27, "Ex 1.3 Q6", "short_answer",
       "Solve each of the following inequalities.\n(a) $8 + \\frac{r}{3} \\ge 5$\n(b) $\\frac{u - 4}{9} < 2$",
       "(a) $r \\ge -9$  (b) $u < 22$")
cb.add(K, N, 7, 27, "Ex 1.3 Q7", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $13 - 2b < 7$\n(b) $-4(h + 1) \\ge 12$",
       "(a) $b > 3$  (b) $h \\le -4$")
cb.add(K, N, 8, 27, "Ex 1.3 Q8", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $\\frac{r + 5}{2} \\le -11$\n(b) $4 - \\frac{s}{5} > 6$",
       "(a) $r \\le -27$  (b) $s < -10$")
cb.add(K, N, 9, 27, "Ex 1.3 Q9", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $5m - 3 > 13 - 3m$\n(b) $-7 - 2c < 23 + 3c$",
       "(a) $m > 2$  (b) $c > -6$")
cb.add(K, N, 10, 27, "Ex 1.3 Q10", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $-x + 4 \\le 8x - 23$\n(b) $2 - 7u \\ge -u + 3 + 2u$",
       "(a) $x \\ge 3$  (b) $u \\le -\\frac{1}{8}$")
cb.add(K, N, 11, 27, "Ex 1.3 Q11", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $x \\ge 2(x + 7)$\n(b) $-(1 + 2a) < 7a + 5$",
       "(a) $x \\le -14$  (b) $a > -\\frac{2}{3}$")
cb.add(K, N, 12, 27, "Ex 1.3 Q12", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $2(r - 3) > r + 5$\n(b) $5(2 - k) + 3k - 8 \\le 0$",
       "(a) $r > 11$  (b) $k \\ge 1$")
cb.add(K, N, 13, 27, "Ex 1.3 Q13", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $2c - 3 \\ge \\frac{1}{3}(1 + 5c)$\n(b) $\\frac{7y - 2}{5} < 3y$",
       "(a) $c \\ge 10$  (b) $y > -\\frac{1}{4}$")
cb.add(K, N, 14, 27, "Ex 1.3 Q14", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $\\frac{h}{2} - \\frac{h}{6} \\le 3$\n(b) $\\frac{n}{2} + 4 > 3n - 21$",
       "(a) $h \\le 9$  (b) $n < 10$")
cb.add(K, N, 15, 27, "Ex 1.3 Q15", "short_answer",
       "Consider the inequality $2(x + 1) - 5x < 11$.\n(a) Solve the inequality and represent the solutions graphically.\n(b) Find all negative integers satisfying the inequality.",
       "(a) $x > -3$  (b) $-2, -1$")
cb.add(K, N, 16, 28, "Ex 1.3 Q16", "short_answer",
       "When the product of $5$ and $n$ is subtracted from $23$, the result is greater than $13$.\n(a) Represent the above sentence by an inequality.\n(b) Find the range of values of $n$.",
       "(a) $23 - 5n > 13$  (b) $n < 2$")
cb.add(K, N, 17, 28, "Ex 1.3 Q17", "short_answer",
       "The perimeter of a square is at most $60\\text{ cm}$. Find the largest possible side length of the square.",
       "$15\\text{ cm}$")
cb.add(K, N, 18, 28, "Ex 1.3 Q18", "short_answer",
       "When the average score of a student in $5$ mathematics tests is at least $85$, he/she receives a prize. Peter's scores in the first four tests are $79, 82, 88$ and $93$. If Peter receives a prize, what is the minimum possible score of him in the 5th test?",
       "$83$")
cb.add(K, N, 19, 28, "Ex 1.3 Q19", "short_answer",
       "A bar of chocolate costs \\$9. A packet of potato chips costs \\$8. Tom buys $4$ bars of chocolate and a number of packets of potato chips with less than \\$100. At most how many packets of potato chips does Tom buy?",
       "$7$")
cb.add(K, N, 20, 28, "Ex 1.3 Q20", "short_answer",
       "In a fundraising event, $11$ people donate \\$50 each and other people donate \\$80 each. If the total amount received is more than \\$2000, find the minimum possible number of people who donate money.",
       "$30$")
cb.add(K, N, 21, 28, "Ex 1.3 Q21", "short_answer",
       "The sum of two consecutive numbers is greater than or equal to $100$. Find the least possible values of these numbers.",
       "$50, 51$")
cb.add(K, N, 22, 28, "Ex 1.3 Q22", "short_answer",
       "The weights of two balls are in the ratio $3 : 5$. If the two balls are not heavier than $900\\text{ g}$ in total, find the largest possible weight of the lighter ball.",
       "$337.5\\text{ g}$")
cb.add(K, N, 23, 28, "Ex 1.3 Q23", "short_answer",
       "Solve each of the following inequalities.\n(a) $-2(a + 8) - (5a - 9) \\ge 0$\n(b) $4(x - 2) \\le 5(2x + 3)$",
       "(a) $a \\le -1$  (b) $x \\ge -\\frac{23}{6}$")
cb.add(K, N, 24, 28, "Ex 1.3 Q24", "short_answer",
       "Solve each of the following inequalities.\n(a) $4(7 - 2n) < \\frac{9 + n}{3}$\n(b) $-\\frac{4s + 1}{5} > 3(5 + s)$",
       "(a) $n > 3$  (b) $s < -4$")
cb.add(K, N, 25, 28, "Ex 1.3 Q25", "short_answer",
       "Solve each of the following inequalities.\n(a) $11(1 - k) < 3(2k + 5) - 7k$\n(b) $6(1 - 2u) + 5(u + 2) \\ge 14 + u$",
       "(a) $k > -\\frac{2}{5}$  (b) $u \\le \\frac{1}{4}$")
cb.add(K, N, 26, 28, "Ex 1.3 Q26", "short_answer",
       "Solve each of the following inequalities.\n(a) $0.9(5 - 2s) \\le 1.6s + 13$\n(b) $2(p - 0.6) > 3.8 - \\frac{4}{5}(p - 6)$",
       "(a) $s \\ge -2.5$  (b) $p > 3.5$")
cb.add(K, N, 27, 29, "Ex 1.3 Q27", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $-2\\left(7 + \\frac{k}{5}\\right) < -\\frac{9}{5}k$\n(b) $4\\left(s + \\frac{1}{2}\\right) - 5(1 - 3s) \\ge -60$",
       "(a) $k < 10$  (b) $s \\ge -3$")
cb.add(K, N, 28, 29, "Ex 1.3 Q28", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $7 - [2(4m + 3) - m] \\ge 3 - 5m$\n(b) $4(7b - 6) > 3[6b - (13 - 5b)]$",
       "(a) $m \\le -1$  (b) $b < 3$")
cb.add(K, N, 29, 29, "Ex 1.3 Q29", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $\\frac{n - 7}{4} + \\frac{n + 3}{5} < 2$\n(b) $-\\frac{2r}{7} \\ge 1 - \\frac{1 + r}{3}$",
       "(a) $n < 7$  (b) $r \\ge 14$")
cb.add(K, N, 30, 29, "Ex 1.3 Q30", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $\\frac{5t + 1}{3} - \\frac{t - 2}{5} \\le -11$\n(b) $\\frac{3}{4}(y + 1) - 2 > \\frac{2}{5}(y - 4)$",
       "(a) $t \\le -8$  (b) $y > -1$")
cb.add(K, N, 31, 29, "Ex 1.3 Q31", "short_answer",
       "Consider the inequality $\\frac{2 - 5k}{9} - \\frac{k}{6} \\ge -7$.\n(a) Solve the inequality and represent the solutions graphically.\n(b) How many non-negative integers satisfy the inequality?",
       "(a) $k \\le 10$  (b) $11$")
cb.add(K, N, 32, 29, "Ex 1.3 Q32", "short_answer",
       "Consider the inequality $1 - \\frac{2(4 - x)}{3} < \\frac{5 - 2x}{4}$.\n(a) Solve the inequality and represent the solutions graphically.\n(b) Write down the greatest negative integer satisfying the inequality.",
       "(a) $x < 2.5$  (b) $-1$")
cb.add(K, N, 33, 29, "Ex 1.3 Q33", "short_answer",
       "Sandy has $40$ stamps. All of them are either \\$2 stamps or \\$5 stamps. If the total value of these stamps is more than \\$120, find the greatest possible number of \\$2 stamps that Sandy has.",
       "$26$")
cb.add(K, N, 34, 29, "Ex 1.3 Q34", "short_answer",
       "There are $20$ multiple-choice questions in a test. $2$ marks are given for each correct answer, while $1$ mark is deducted for each incorrect answer. No mark is given for each unanswered question. Steven did not answer $3$ questions and he scored at least $20$ marks. Find the least possible number of questions that Steven answered correctly.",
       "$13$")
cb.add(K, N, 35, 29, "Ex 1.3 Q35", "short_answer",
       "Drink $A$ and drink $B$ contain $20\\%$ and $10\\%$ of alcohol respectively. Find the least possible volume of drink $A$ that should be added to $1\\text{ L}$ of drink $B$ such that the mixture contains at least $18\\%$ of alcohol by volume.",
       "$4\\text{ L}$")
cb.add(K, N, 36, 29, "Ex 1.3 Q36", "short_answer",
       "$\\triangle ABC$ is an isosceles triangle. Suppose that a certain side of $\\triangle ABC$ is longer than the other side by $6$ units. If the perimeter of $\\triangle ABC$ is at least $45$ units, find the least possible length of the shortest side of $\\triangle ABC$.",
       "$11$ units")

# ==================== 01.11 Chapter Quiz (1 - 12) ====================
N = "01.11 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 30, "CQ Q1", "short_answer",
       "Determine whether the following is true or false: $x = 5$ is a solution of the inequality $x > -5$.",
       "True")
cb.add(K, N, 2, 30, "CQ Q2", "short_answer",
       "Determine whether the following is true or false: All solutions of $m \\le 3$ satisfy the inequality $m < 4$.",
       "True")
cb.add(K, N, 3, 30, "CQ Q3", "short_answer",
       "Determine whether the following is true or false: If the value of $k$ does not exceed $8$, then $2k \\le 16$.",
       "True")
cb.add(K, N, 4, 30, "CQ Q4", "short_answer",
       "Determine whether the following is true or false: All non-zero numbers satisfy the inequality $7n > 2n$.",
       "False")
cb.add(K, N, 5, 30, "CQ Q5", "short_answer",
       "Determine whether the following is true or false: The least positive integer satisfying the inequality $n < 4$ is $3$.",
       "False")
cb.add(K, N, 6, 30, "CQ Q6", "single_choice",
       "Which of the following inequalities represents the word sentence 'The product of $9$ and $u$ is at least $v$.'?",
       "C",
       options=["$9u > v$", "$9u < v$", "$9u \\ge v$", "$9u \\le v$"],
       correct=3)
cb.add(K, N, 7, 30, "CQ Q7", "single_choice",
       "If $x > y$, which of the following inequalities must be correct?",
       "B",
       options=["$-3x > -3y$", "$x - 4 > y - 4$", "$\\frac{y}{2} > \\frac{x}{2}$", "$\\frac{1}{y} > \\frac{1}{x}$"],
       correct=2)
cb.add(K, N, 8, 30, "CQ Q8", "single_choice",
       "Tom is $N$ years old now. Mary's age is $2$ times Tom's age. After $7$ years, Mary's age is greater than $30$. Which of the following inequalities can be used to find the range of values of $N$?",
       "B",
       options=["$2N - 7 > 30$", "$2N + 7 > 30$", "$2(N - 7) > 30$", "$2(N + 7) > 30$"],
       correct=2)
cb.add(K, N, 9, 31, "CQ Q9", "short_answer",
       "Consider $y = -\\frac{x}{2} + 7$. If $x \\ge 6$, find the greatest value of $y$.",
       "$4$")
cb.add(K, N, 10, 31, "CQ Q10", "short_answer",
       "Solve each of the following inequalities.\n(a) $9(m - 5) \\le -45$\n(b) $\\frac{a}{3} - 3a > 24$",
       "(a) $m \\le 0$  (b) $a < -9$")
cb.add(K, N, 11, 31, "CQ Q11", "short_answer",
       "Solve the inequality $\\frac{2}{5}(2x - 1) < \\frac{5x + 4}{3}$ and represent the solutions graphically.",
       "$x > -2$")
cb.add(K, N, 12, 31, "CQ Q12", "short_answer",
       "The child fare of a bus route is half of the adult fare. The total fare of $3$ adults and $4$ children is at most \\$60.\n(a) By setting up an inequality, find the greatest possible adult fare.\n(b) What is the greatest possible child fare?",
       "(a) \\$12  (b) \\$6")

# ==================== 01.12 Revision Exercise 1 (1 - 48) ====================
N = "01.12 Revision Exercise 1"
K = "rev_ex1"
cb.add(K, N, 1, 32, "Rev 1 Q1", "short_answer",
       "Represent the following sentences by inequalities.\n(a) $x$ is not less than $-\\frac{2}{3}$.\n(b) $k$ is at most $4$.\n(c) $m$ is less than the product of $n$ and $\\frac{1}{2}$.\n(d) The sum of $a$ and $b$ exceeds the quotient of dividing $c$ by $5$.",
       "(a) $x \\ge -\\frac{2}{3}$  (b) $k \\le 4$  (c) $m < \\frac{n}{2}$  (d) $a + b > \\frac{c}{5}$")
cb.add(K, N, 2, 32, "Rev 1 Q2", "short_answer",
       "(a) Is $n = -\\frac{1}{2}$ a solution of the inequality $n + 3 > 2$?\n(b) Is $y = 5$ a solution of the inequality $7 - \\frac{3y}{4} \\le y - 2$?",
       "(a) Yes  (b) No")
cb.add(K, N, 3, 32, "Rev 1 Q3", "short_answer",
       "Consider the inequality $r < 10$.\n(a) How many positive integers satisfy the inequality?\n(b) Write down the largest integer that satisfies the inequality.",
       "(a) $9$  (b) $9$")
cb.add(K, N, 4, 32, "Rev 1 Q4", "short_answer",
       "Represent the solutions of each of the following inequalities graphically.\n(a) $s \\le -9$\n(b) $k > -3.5$",
       "(a) Solid dot at $-9$, arrow to the left  (b) Hollow dot at $-3.5$, arrow to the right")
cb.add(K, N, 5, 32, "Rev 1 Q5", "short_answer",
       "Write down the inequality in $x$ represented by each of the following diagrams.\n(a) See diagram (a).\n(b) See diagram (b).",
       "(a) $x \\ge 0$  (b) $x < 3.3$",
       figure=["fig_rev1_5a.png", "fig_rev1_5b.png"])
cb.add(K, N, 6, 32, "Rev 1 Q6", "short_answer",
       "Determine whether each of the following must be true.\n(a) If $a \\ge b$ and $a \\ge c$, then $b \\ge c$.\n(b) If $x + 3 \\le y + 3$, then $x \\le y$.\n(c) If $-5u > -5v$, then $v > u$.",
       "(a) No  (b) Yes  (c) Yes")
cb.add(K, N, 7, 32, "Rev 1 Q7", "short_answer",
       "Suppose that $x \\ge -1$. If $y = 4 - 3x$, find the range of values of $y$.",
       "$y \\le 7$")
cb.add(K, N, 8, 32, "Rev 1 Q8", "short_answer",
       "Suppose that $m < 5$. Determine whether $mx - 3 > 5x - 3$ is true or false, where $x < 0$.",
       "True")
cb.add(K, N, 9, 32, "Rev 1 Q9", "short_answer",
       "Suppose that $h > k$. Determine whether $\\frac{1 - 7h}{2} > \\frac{1 - 7k}{2}$ is true or false.",
       "False")
cb.add(K, N, 10, 32, "Rev 1 Q10", "short_answer",
       "Determine whether $-\\frac{u}{3} > -\\frac{u}{5}$ is true or false, where $u < 0$.",
       "True")
cb.add(K, N, 11, 33, "Rev 1 Q11", "short_answer",
       "Solve each of the following inequalities.\n(a) $0 \\ge 5 - u$\n(b) $-7 < -21k$",
       "(a) $u \\ge 5$  (b) $k < \\frac{1}{3}$")
cb.add(K, N, 12, 33, "Rev 1 Q12", "short_answer",
       "Solve each of the following inequalities.\n(a) $-a > 4a$\n(b) $\\frac{x}{3} \\le 8 + \\frac{x}{9}$",
       "(a) $a < 0$  (b) $x \\le 36$")
cb.add(K, N, 13, 33, "Rev 1 Q13", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $-\\frac{1}{2} \\le 1 - 2y$\n(b) $11 < 3(4s + 1)$",
       "(a) $y \\le \\frac{3}{4}$  (b) $s > \\frac{2}{3}$")
cb.add(K, N, 14, 33, "Rev 1 Q14", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $h + 8 \\ge 20 - 3h$\n(b) $3 - 2b + 9b > 5b - 7$",
       "(a) $h \\ge 3$  (b) $b > -5$")
cb.add(K, N, 15, 33, "Rev 1 Q15", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $-3(c + 1) \\le -4c + 5$\n(b) $-7n < 11 - 4(n + 5)$",
       "(a) $c \\le 8$  (b) $n > 3$")
cb.add(K, N, 16, 33, "Rev 1 Q16", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $3 + 5p > -\\frac{p - 2}{5}$\n(b) $\\frac{3m - 7}{4} + \\frac{m}{2} > -3$",
       "(a) $p > -\\frac{1}{2}$  (b) $m > -1$")
cb.add(K, N, 17, 33, "Rev 1 Q17", "short_answer",
       "Consider the inequality $2x + 5(8 - x) > 19$.\n(a) Solve the inequality and represent the solutions graphically.\n(b) Find all positive integers satisfying the inequality.",
       "(a) $x < 7$  (b) $1, 2, 3, 4, 5, 6$")
cb.add(K, N, 18, 33, "Rev 1 Q18", "short_answer",
       "Mr. Chan buys $4$ movie tickets and some cans of soft drink. The prices of a movie ticket and a can of soft drink are \\$78 and \\$12 respectively. If the total amount that Mr. Chan spends exceeds \\$400, find the least possible number of cans of soft drink that Mr. Chan buys.",
       "$8$")
cb.add(K, N, 19, 33, "Rev 1 Q19", "short_answer",
       "The length of a rectangle is $2\\text{ cm}$ longer than its width. If the perimeter of the rectangle is less than or equal to $76\\text{ cm}$, find the greatest possible width of the rectangle.",
       "$18\\text{ cm}$")
cb.add(K, N, 20, 33, "Rev 1 Q20", "short_answer",
       "The sum of three consecutive odd numbers is not greater than $234$. Find the greatest possible value of the largest number.",
       "$79$")
cb.add(K, N, 21, 33, "Rev 1 Q21", "short_answer",
       "Determine whether each of the following must be true.\n(a) If $a \\ge b$, $c < b$ and $d \\le c$, then $d < a$.\n(b) If $x + 2 \\le y + 3$, then $x < y$.\n(c) If $m^2 \\ge n^2 > 0$, then $m \\ge n$.",
       "(a) Yes  (b) No  (c) No")
cb.add(K, N, 22, 33, "Rev 1 Q22", "short_answer",
       "Suppose that $y = x - 2(x - 5)$. If $x \\le -5$, find the least value of $y$.",
       "$15$")
cb.add(K, N, 23, 33, "Rev 1 Q23", "short_answer",
       "Suppose that $R = \\frac{k}{6} + \\frac{13 - k}{4}$. If $R \\ge 3$, find the greatest value of $k$.",
       "$3$")
cb.add(K, N, 24, 34, "Rev 1 Q24", "short_answer",
       "Suppose that $h \\le k$. Determine whether $\\frac{12 - 5h}{4} > \\frac{8 - 5k}{4}$ is true or false.",
       "True")
cb.add(K, N, 25, 34, "Rev 1 Q25", "short_answer",
       "Suppose that $a > b + 2$. Determine whether $-5(a - 2) < -5b$ is true or false.",
       "True")
cb.add(K, N, 26, 34, "Rev 1 Q26", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $-2(5h - 4) + 5(-2 + 3h) \\le 8$\n(b) $3(4x + 3) + 13 > -5(1 - 6x)$",
       "(a) $h \\le 2$  (b) $x < \\frac{3}{2}$")
cb.add(K, N, 27, 34, "Rev 1 Q27", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $\\frac{3y - 4}{5} < -\\frac{4 - 7y}{10}$\n(b) $\\frac{3k + 4}{2} \\ge \\frac{k - 5}{7}$",
       "(a) $y > -4$  (b) $k \\ge -2$")
cb.add(K, N, 28, 34, "Rev 1 Q28", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $\\frac{5 + 3s}{4} < \\frac{2}{5}(2s - 3)$\n(b) $\\frac{6 - 7q}{5} - \\frac{3}{2}(q + 4) \\ge 1$",
       "(a) $s > 49$  (b) $q \\le -2$")
cb.add(K, N, 29, 34, "Rev 1 Q29", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $\\frac{7}{6}x + \\frac{1}{3}(5 - 3x) \\ge 4$\n(b) $\\frac{7c - 5}{3} + \\frac{-c + 7}{6} \\le 6$",
       "(a) $x \\ge 14$  (b) $c \\le 3$")
cb.add(K, N, 30, 34, "Rev 1 Q30", "short_answer",
       "Solve each of the following inequalities and represent the solutions graphically.\n(a) $z + \\frac{z - 5}{4} \\le 3z + 4$\n(b) $\\frac{5d - 4}{3} - \\frac{7d - 3}{5} > d$",
       "(a) $z \\ge -3$  (b) $d < -1$")
cb.add(K, N, 31, 34, "Rev 1 Q31", "short_answer",
       "The sum of three consecutive multiples of $3$ exceeds $69$. Find the least possible value of the largest number.",
       "$27$")
cb.add(K, N, 32, 34, "Rev 1 Q32", "short_answer",
       "Blue wallets and silver wallets are on sale in a store. The prices of a blue wallet and a silver wallet are \\$250 and \\$400 respectively. The total number of blue wallets and silver wallets in the store is $50$. If the total price of these wallets is less than \\$15 500, find the greatest possible total price of silver wallets in the store.",
       "\\$7600")
cb.add(K, N, 33, 34, "Rev 1 Q33", "short_answer",
       "Mary travels from town $A$ to town $B$ at a constant speed of $60\\text{ km/h}$. She then travels from town $B$ to town $C$ at a constant speed of $80\\text{ km/h}$. The distance between town $A$ and town $B$ is $40\\text{ km}$ less than that between town $B$ and town $C$. If Mary spends at most $4$ hours travelling from town $A$ to town $C$, find the maximum possible distance between town $A$ and town $B$.",
       "$120\\text{ km}$")
cb.add(K, N, 34, 34, "Rev 1 Q34", "short_answer",
       "In the figure, the length and the width of the water tank are $25\\text{ cm}$ and $10\\text{ cm}$ respectively. The tank contains some water. Let $x\\text{ cm}$ be the water level and $A\\text{ cm}^2$ be the area of the wet surface of the tank.\n(a) Express $A$ in terms of $x$.\n(b) If the area of the wet surface of the tank is at least $740\\text{ cm}^2$, find the least possible value of $x$.",
       "(a) $A = 250 + 70x$  (b) $7$",
       figure="fig_rev1_34.png")
cb.add(K, N, 35, 34, "Rev 1 Q35", "short_answer",
       "There are some identical boxes. The total weight of $3$ of the boxes is measured as $104\\text{ g}$, while the total weight of $11$ of the boxes is measured as $380\\text{ g}$. All measurements are correct to the nearest g. List all possible values of the measured total weight of $19$ of the boxes.",
       "$656\\text{ g}, 657\\text{ g}$")
cb.add(K, N, 36, 35, "Rev 1 Q36", "single_choice",
       "Which of the following inequalities represents the word sentence 'When $10$ is subtracted from the product of $k$ and $3$, the result does not exceed $5$'?",
       "D",
       options=["$10 - 3k \\ge 5$", "$10 - 3k \\le 5$", "$3k - 10 \\ge 5$", "$3k - 10 \\le 5$"],
       correct=4)
cb.add(K, N, 37, 35, "Rev 1 Q37", "single_choice",
       "Which of the following is NOT a solution of the inequality $5 - m \\ge 2m - 7$?",
       "D",
       options=["$-8$", "$-4$", "$4$", "$8$"],
       correct=4)
cb.add(K, N, 38, 35, "Rev 1 Q38", "single_choice",
       "Which of the following diagrams represents the solutions of the inequality $x > -9$?",
       "B",
       options=["A", "B", "C", "D"],
       correct=2,
       figure="fig_rev1_38.png")
cb.add(K, N, 39, 35, "Rev 1 Q39", "single_choice",
       "If $-4h < -4k$, then",
       "A",
       options=["$2h > 2k$.", "$-\\frac{1}{4}h > -\\frac{1}{4}k$.", "$h < k$.", "$8h < 8k$."],
       correct=1)
cb.add(K, N, 40, 35, "Rev 1 Q40", "single_choice",
       "If $a + 5 \\ge b + 4$ and $c \\le b - 1$, then",
       "C",
       options=["$a \\le c$.", "$a \\le c - 2$.", "$a \\ge c$.", "$a \\ge c + 1$."],
       correct=3)
cb.add(K, N, 41, 35, "Rev 1 Q41", "single_choice",
       "Suppose that $y = \\frac{7 - 2x}{5}$. If $x \\le -4$, then the least value of $y$ is",
       "D",
       options=["$-4$.", "$-\\frac{1}{5}$.", "$\\frac{7}{5}$.", "$3$."],
       correct=4)
cb.add(K, N, 42, 35, "Rev 1 Q42", "single_choice",
       "Which of the following is NOT a linear inequality in one unknown?",
       "B",
       options=["$5 - 3x \\ge x + 8$", "$4a - 7 < \\frac{b}{5} + 2$", "$2(k + 3) \\le 5 - 6k$", "$\\frac{7 - 3m}{4} + 3 > 8m$"],
       correct=2)
cb.add(K, N, 43, 35, "Rev 1 Q43", "single_choice",
       "The greatest integer satisfying the inequality $x + 5 \\le 6\\left(\\frac{1 - 3x}{4}\\right)$ is",
       "B",
       options=["$-2$.", "$-1$.", "$0$.", "$1$."],
       correct=2)
cb.add(K, N, 44, 35, "Rev 1 Q44", "single_choice",
       "Helen's weight is $x\\text{ kg}$. Her father's weight is less than $3$ times Helen's weight by $5\\text{ kg}$. Suppose that their total weight is at least $106\\text{ kg}$. Which of the following inequalities can be used to find the range of values of $x$?",
       "A",
       options=["$x + (3x - 5) \\ge 106$", "$x + 3(x - 5) \\ge 106$", "$x + (3x - 5) \\le 106$", "$x + 3(x - 5) \\le 106$"],
       correct=1)
cb.add(K, N, 45, 35, "Rev 1 Q45", "single_choice",
       "Mr. Lee has $18$ banknotes. All of them are either \\$20 banknotes or \\$50 banknotes. If the total value of these banknotes is less than \\$600, the least possible number of \\$20 banknotes that Mr. Lee has is",
       "C",
       options=["$9$.", "$10$.", "$11$.", "$12$."],
       correct=3)
cb.add(K, N, 46, 36, "Rev 1 Q46", "short_answer",
       "(a) Solve the inequality $\\frac{25 + 16x}{3} > 5(2x - 3)$.\n(b) Find the number of positive integers satisfying the inequality $\\frac{25 + 16x}{3} > 5(2x - 3)$.",
       "(a) $x < 5$  (b) $4$")
cb.add(K, N, 47, 36, "Rev 1 Q47", "single_choice",
       "If $x < y$ and $k < 0$, which of the following must be true?\nI. $2k + x < 2k + y$\nII. $x^2 < y^2$\nIII. $\\frac{x}{k^2} < \\frac{y}{k^2}$",
       "C",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=3)
cb.add(K, N, 48, 36, "Rev 1 Q48", "single_choice",
       "If $x$ is a positive integer satisfying $2x - 7 \\le 3 - x$, then the least value of $x$ is",
       "B",
       options=["$0$.", "$1$.", "$2$.", "$3$."],
       correct=2)

# ==================== 01.13 Investigation Task (1 - 4) ====================
N = "01.13 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 37, "IT Q1", "short_answer",
       "100 coins are evenly shared to $h$ boys and the other 100 coins are evenly shared to $k$ girls. There are more boys than girls ($h$ and $k$ are non-zero numbers).\nEach boy receives (fewer / more) coins than each girl. That means $\\frac{100}{h} \\square \\frac{100}{k}$.",
       "fewer, $<$")
cb.add(K, N, 2, 37, "IT Q2", "short_answer",
       "Consider any non-zero numbers $x$ and $y$. Fill in the blanks with signs '$>$' or '$<$'.\nCase 1: $x > y > 0$. Since $x > y > 0$, we have $xy > 0$. From $x > y$, we get $\\frac{1}{y} > \\frac{1}{x}$, so $\\frac{1}{x} \\square \\frac{1}{y}$.\nCase 2: $x < y < 0$. Since $x < y < 0$, we have $xy \\square 0$, $x \\square y$, $x \\times \\frac{1}{xy} \\square y \\times \\frac{1}{xy}$, $\\frac{1}{y} \\square \\frac{1}{x}$, and $\\frac{1}{x} \\square \\frac{1}{y}$.",
       "Case 1: $<$; Case 2: $>, <, <, <, >$")
cb.add(K, N, 3, 37, "IT Q3", "short_answer",
       "From the exploration, fill in the blanks with signs '$>$' or '$<$' (reciprocal property of inequalities).\n(a) If $x > y > 0$, then $\\frac{1}{x} \\square \\frac{1}{y}$.\n(b) If $x < y < 0$, then $\\frac{1}{x} \\square \\frac{1}{y}$.",
       "(a) $<$  (b) $>$")
cb.add(K, N, 4, 37, "IT Q4", "short_answer",
       "By using the reciprocal property, verify your answer in Q1.",
       "Since $h > k > 0$, by the reciprocal property $\\frac{1}{h} < \\frac{1}{k}$. Multiplying both sides by $100$ gives $\\frac{100}{h} < \\frac{100}{k}$.")

if __name__ == "__main__":
    cb.save("3A Ch1 Inequalities", update_manifest=False)
