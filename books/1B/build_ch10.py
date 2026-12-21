import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import set_source, make_verification_sheets
from crop_figure_clean import crop_figure_clean
from weixue_builder import ChapterBuilder

PDF_PATH = r"D:\work\agent\录题\docs\教图 创新数学【教材 英文版】\教图 创新数学【教材 英文版】 1B.pdf"
PAGES_3X = r"D:\work\agent\录题\workspaces\1B\pages_3x"
set_source(PDF_PATH, PAGES_3X)

FIG_DIR = r"D:\work\agent\录题\workspaces\1B\ch10\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# (qid, page, bbox_norm, filename, desc, pad, erase_rects)
CROP_SPECS = [
    ("ch10_inv_03", 208, [470, 260, 690, 400], "ch10_inv_q03.png",
     "Investigation Task Q3 operations steps box", 18,
     [[470, 260, 690, 292], [470, 376, 690, 400], [470, 292, 500, 376], [644, 292, 690, 376]]),
]

crop_results = []
for qid, pg, box, fname, desc, pad, erase in CROP_SPECS:
    info = crop_figure_clean(pg, box, os.path.join(FIG_DIR, fname), margin=pad, erase_rects=erase)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1B\verify_sheets\verify_ch10",
    per_sheet=6,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(10, "10 Identities", "ch10", "1B", "教图 创新数学【教材 英文版】 1B", source_pdf=PDF_PATH)

# ==================== 10.01 Review Quiz (1 - 7) ====================
N = "10.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 182, "Review Quiz", "short_answer",
       "Find the value of the expression $2(y - 3) + y^2$ when $y = -1$.", "$-7$")
cb.add(K, N, 2, 182, "Review Quiz", "short_answer",
       "Solve $4x + 3 = -9$.", "$x = -3$")
cb.add(K, N, 3, 182, "Review Quiz", "short_answer",
       "Solve $3x + 22 = 8x + 2$.", "$x = 4$")
cb.add(K, N, 4, 183, "Review Quiz", "single_choice",
       "$(2x - 5x^2) + (2x^2 + 3x - 6) =$", "B",
       options=["$-3x^2 - 5x - 6$", "$-3x^2 + 5x - 6$", "$3x^2 + 5x - 6$", "$4x^2 - 2x - 6$"], correct=2)
cb.add(K, N, 5, 183, "Review Quiz", "single_choice",
       "$(-8x^2 - x + 1) - (9 - 4x^2) =$", "A",
       options=["$-4x^2 - x - 8$", "$-12x^2 - x - 8$", "$-17x^2 - x - 8$", "$-17x^2 - 5x - 8$"], correct=1)
cb.add(K, N, 6, 183, "Review Quiz", "single_choice",
       "$(5 - 2x) \\times 3x =$", "D",
       options=["$15 - 6x$", "$15 - 3x$", "$15 - 3x^2$", "$15x - 6x^2$"], correct=4)
cb.add(K, N, 7, 184, "Review Quiz", "single_choice",
       "$(4 - 3x)(5x + 1) =$", "B",
       options=["$-15x^2 - 17x + 4$", "$-15x^2 + 17x + 4$", "$-15x^2 + 20x + 1$", "$15x^2 + 23x + 4$"], correct=2)

# ==================== 10.02 Exercise 10.0 (1 - 7) ====================
N = "10.02 Exercise 10.0"
K = "ex10_0"
ex10_0 = [
    (1, 184, "Level 1",
     "Find the value of the expression $-2x^2 - 7x + 8$ when\n(a) $x = 3$,\n(b) $x = -1$.",
     "(a) $-31$  (b) $13$"),
    (2, 184, "Level 1",
     "Find the value of the expression $(x - 3)(2x - 1) + 5$ when\n(a) $x = 0$,\n(b) $x = -2$.",
     "(a) $8$  (b) $30$"),
    (3, 184, "Level 1",
     "Solve the following equations.\n(a) $3x - 4 = 14$\n(b) $-6x + 1 = 7$\n(c) $11 = 5x - 9$",
     "(a) $6$  (b) $-1$  (c) $4$"),
    (4, 184, "Level 1",
     "Simplify the following expressions.\n(a) $(5x^2 - 2x + 3) + (6 + 4x^2 + x)$\n(b) $(7x^2 - 3x - 5) - (2x^2 + 1)$\n(c) $(12x^2 - 2xy + y) - (-xy + 8x^2 - 6y)$\n(d) $(x^2 - 2 + xy) + (4x^2 - x^2 - 2) - (3x + 6)$",
     "(a) $9x^2 - x + 9$\n(b) $5x^2 - 3x - 6$\n(c) $4x^2 - xy + 7y$\n(d) $4x^2 + xy - 3x - 10$"),
    (5, 184, "Level 1",
     "Expand the following expressions.\n(a) $3(5x + 6)$\n(b) $-2x(3x - 2)$\n(c) $x^2(4 - x)$\n(d) $5(9x + 2y)$",
     "(a) $15x + 18$\n(b) $-6x^2 + 4x$\n(c) $4x^2 - x^3$\n(d) $45x + 10y$"),
    (6, 184, "Level 2",
     "Solve the following equations.\n(a) $5x + 12 = x$\n(b) $9x - 13 = 2x + 15$",
     "(a) $-3$  (b) $4$"),
    (7, 184, "Level 2",
     "Simplify the following expressions.\n(a) $3x(2x - 7) + 4x$\n(b) $5(x - 6) - 4(2x + 3)$\n(c) $(x + 4)(2x - 3)$\n(d) $(5x - 4y)(6x - 7y)$",
     "(a) $6x^2 - 17x$\n(b) $-3x - 42$\n(c) $2x^2 + 5x - 12$\n(d) $30x^2 - 59xy + 28y^2$"),
]
for qn, pg, lv, st, an in ex10_0:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 10.03 Quick Drill (1 - 2) ====================
N = "10.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 194, "Quick Drill", "short_answer",
       "Expand the following expressions.\n(a) $(x + 2)(x - 2)$\n(b) $(3 - y)(3 + y)$",
       "(a) $x^2 - 4$  (b) $9 - y^2$")
cb.add(K, N, 2, 201, "Quick Drill", "short_answer",
       "Expand the following expressions.\n(a) $(x + 3)^2$\n(b) $(y - 6)^2$",
       "(a) $x^2 + 6x + 9$  (b) $y^2 - 12y + 36$")

# ==================== 10.04 Test Yourself (1 - 2) ====================
N = "10.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 194, "Test Yourself", "short_answer",
       "Expand the following expressions.\n(a) $(1 + p)(1 - p)$\n(b) $(z - 5)(z + 5)$",
       "(a) $1 - p^2$  (b) $z^2 - 25$")
cb.add(K, N, 2, 201, "Test Yourself", "short_answer",
       "Expand the following expressions.\n(a) $(2 + m)^2$\n(b) $(1 - p)^2$",
       "(a) $4 + 4m + m^2$  (b) $1 - 2p + p^2$")

# ==================== 10.05 Classwork (1 - 10 = Classwork 10.5 - 10.14) ====================
N = "10.05 Classwork"
K = "classwork"
cw = [
    (1, 189, "[Classwork 10.5] If $2x(5x - 3) - 5x + 3 \\equiv Ax^2 + Bx + C$, where $A$, $B$ and $C$ are constants, find the values of $A$, $B$ and $C$.",
     "$A = 10$, $B = -11$, $C = 3$"),
    (2, 189, "[Classwork 10.6] Let $A$, $B$ and $C$ be constants. If $6x^2 + 5x + B \\equiv Ax^2 + (x - 2)(Cx + 3)$, find the values of $A$, $B$ and $C$.",
     "$A = 7$, $B = -6$, $C = -1$"),
    (3, 194, "[Classwork 10.7] Expand the following expressions.\n(a) $(7x - 3)(7x + 3)$\n(b) $(8x + 3y)(3y - 8x)$",
     "(a) $49x^2 - 9$  (b) $9y^2 - 64x^2$"),
    (4, 195, "[Classwork 10.8] Expand $3(-6 + x)(-6 - x)$.", "$108 - 3x^2$"),
    (5, 195, "[Classwork 10.9] Expand the following expressions.\n(a) $(-1 - 2x)(1 - 2x)$\n(b) $\\left(x - \\frac{3y}{5}\\right)(5x + 3y)$",
     "(a) $4x^2 - 1$  (b) $5x^2 - \\frac{9y^2}{5}$"),
    (6, 196, "[Classwork 10.10] Evaluate the following without using a calculator.\n(a) $184^2 - 16^2$\n(b) $205 \\times 195$",
     "(a) $33\\,600$  (b) $39\\,975$"),
    (7, 201, "[Classwork 10.11] Expand the following expressions.\n(a) $(4x - 3)^2$\n(b) $(7x + 4y)^2$",
     "(a) $16x^2 - 24x + 9$  (b) $49x^2 + 56xy + 16y^2$"),
    (8, 201, "[Classwork 10.12] Expand the following expressions.\n(a) $(-5x - 7y)^2$\n(b) $3(3y - 4x)^2$",
     "(a) $25x^2 + 70xy + 49y^2$  (b) $27y^2 - 72xy + 48x^2$"),
    (9, 202, "[Classwork 10.13] Expand $\\left(2x + \\frac{1}{2}y\\right)^2$.",
     "$4x^2 + 2xy + \\frac{1}{4}y^2$"),
    (10, 202, "[Classwork 10.14] Evaluate the following without using a calculator.\n(a) $802^2$\n(b) $97^2$",
     "(a) $643\\,204$  (b) $9409$"),
]
for qn, pg, st, an in cw:
    cb.add(K, N, qn, pg, "Classwork", "short_answer", st, an)

# ==================== 10.06 Consolidation (1 - 22) ====================
N = "10.06 Consolidation"
K = "consolidation"
cs_idx = 0
def add_cs(pg, st, an, lv="Consolidation"):
    global cs_idx
    cs_idx += 1
    cb.add(K, N, cs_idx, pg, lv, "short_answer", st, an)

# Consolidation 1 (book p.10.11)
add_cs(190, "[C1 #1] Prove that $-2x - 11 = -(11 + 2x)$ is an identity.",
       "Identity: R.H.S. $= -11 - 2x = -2x - 11 =$ L.H.S.")
add_cs(190, "[C1 #2] Prove that $\\frac{6x + 8}{2} = 3x + 4$ is an identity.",
       "Identity: L.H.S. $= 3x + 4 =$ R.H.S.")
add_cs(190, "[C1 #3] Prove that $3x^2 + 10 = 4 + 3x + 7$ is not an identity.",
       "Not an identity: L.H.S. $= 3x^2 + 10$, R.H.S. $= 3x + 11$.")
add_cs(190, "[C1 #4] Determine whether $6x - 9 = 3(2x - 1) - 6$ is an identity.", "Yes")
add_cs(190, "[C1 #5] Determine whether $(x - 4)^2 = x^2 - 8x + 16$ is an identity.", "Yes")
add_cs(190, "[C1 #6] Determine whether $(x + 5)(5x - 1) = x(x - 24) - 5$ is an identity.", "No")
add_cs(190, "[C1 #7] If $Px^2 + Qx + R \\equiv x^2 - 5$, where $P$, $Q$ and $R$ are constants, find the values of $P$, $Q$ and $R$.",
       "$P = 1$, $Q = 0$, $R = -5$")
add_cs(190, "[C1 #8] If $A(Bx + 3) - 5 \\equiv 13 - 6x$, where $A$ and $B$ are constants, find the values of $A$ and $B$.",
       "$A = 6$, $B = -1$")
# Consolidation 2 (book p.10.17)
add_cs(196, "[C2 #1] Expand $(xy + 7)(xy - 7)$.", "$x^2y^2 - 49$")
add_cs(196, "[C2 #2] Expand $\\left(\\frac{m}{2} - n\\right)\\left(\\frac{m}{2} + n\\right)$.",
       "$\\frac{m^2}{4} - n^2$")
add_cs(196, "[C2 #3] Expand $\\frac{1}{4}(x - 6)(x + 6)$.", "$\\frac{x^2}{4} - 9$")
add_cs(196, "[C2 #4] Expand $-(-3x + 5y)(-5y - 3x)$.", "$-9x^2 + 25y^2$")
add_cs(196, "[C2 #5] Expand $2(4h - 9k)(-4h - 9k)$.", "$162k^2 - 32h^2$")
add_cs(196, "[C2 #6] Expand $(8p + 3q)\\left(\\frac{2p}{3} - \\frac{q}{4}\\right)$.",
       "$\\frac{16p^2}{3} - \\frac{3q^2}{4}$")
add_cs(196, "[C2 #7] Evaluate $0.51^2 - 0.49^2$ without using a calculator.", "$0.02$")
add_cs(196, "[C2 #8] Evaluate $5.04 \\times 4.96$ without using a calculator.", "$24.9984$")
# Consolidation 3 (book p.10.23)
add_cs(202, "[C3 #1] Expand $(xy + 6)^2$.", "$x^2y^2 + 12xy + 36$")
add_cs(202, "[C3 #2] Expand $(-7x - 2y)^2$.", "$49x^2 + 28xy + 4y^2$")
add_cs(202, "[C3 #3] Expand $9\\left(3y - \\frac{1}{3}\\right)^2$.", "$81y^2 - 18y + 1$")
add_cs(202, "[C3 #4] Evaluate $95^2$ without using a calculator.", "$9025$")
add_cs(202, "[C3 #5] Evaluate $0.19^2$ without using a calculator.", "$0.0361$")
add_cs(202, "[C3 #6] (a) Prove that $(-a - b)^2 = (a + b)^2$.\n(b) By using the result of (a) and Example 10.11(a), write down the answer of: 'Expand $(-4 - 5x)^2$.'",
       "(a) Identity: $(-a-b)^2 = [-(a+b)]^2 = (a+b)^2$.\n(b) $16 + 40x + 25x^2$")

# ==================== 10.07 Exercise 10.1 (1 - 53) ====================
N = "10.07 Exercise 10.1"
K = "ex10_1"
ex10_1 = [
    (1, 191, "Warm-up", "Prove that $-3x = -7x + 4x$ is an identity.", "Identity: R.H.S. $= -3x =$ L.H.S."),
    (2, 191, "Warm-up", "Prove that $4x - 7x = -7x + 4x$ is an identity.", "Identity: both sides $= -3x$."),
    (3, 191, "Warm-up", "Let $A$ and $B$ be constants. Find the values of $A$ and $B$ in the identity $Ax - Bx^2 \\equiv 5x^2 - 7x$.", "$A = -7$, $B = -5$"),
    (4, 191, "Warm-up", "Let $A$ and $B$ be constants. Find the values of $A$ and $B$ in the identity $3x + 8x \\equiv Ax^2 + Bx$.", "$A = 0$, $B = 11$"),
    (5, 191, "Level 1", "Prove that $2x + 6 = 2(x + 3)$ is an identity.", "Identity: R.H.S. $= 2x + 6 =$ L.H.S."),
    (6, 191, "Level 1", "Prove that $-(1 - 4x) = 4x - 1$ is an identity.", "Identity: L.H.S. $= 4x - 1 =$ R.H.S."),
    (7, 191, "Level 1", "Prove that $2(4x - 3) + 1 = 8x - 5$ is an identity.", "Identity: L.H.S. $= 8x - 5 =$ R.H.S."),
    (8, 191, "Level 1", "Prove that $8x - x^2 = x(6 - x) + 2x$ is an identity.", "Identity: R.H.S. $= 8x - x^2 =$ L.H.S."),
    (9, 191, "Level 1", "Prove that $2x - 4 + 3x = 5x + 3 - 7$ is an identity.", "Identity: both sides $= 5x - 7$."),
    (10, 191, "Level 1", "Prove that $6(x + 3) = -2(-3x - 9)$ is an identity.", "Identity: both sides $= 6x + 18$."),
    (11, 191, "Level 1", "Prove that $2x(6x + 5) - 7x = 3(4x^2 + x)$ is an identity.", "Identity: both sides $= 12x^2 + 3x$."),
    (12, 191, "Level 1", "Prove that $7 + 4(3x - 5) = 2(5x + 1) - 15 + 2x$ is an identity.", "Identity: both sides $= 12x - 13$."),
    (13, 191, "Level 1", "Prove that $7x^2 - 5x - 7x = 2x^2 - 7x - 4x^2$ is not an identity.", "Not an identity: L.H.S. $= 3x^2 - 12x$, R.H.S. $= -2x^2 - 7x$."),
    (14, 191, "Level 1", "Prove that $-6(x + 2) - 2 = -3(2x - 5)$ is not an identity.", "Not an identity: L.H.S. $= -6x - 14$, R.H.S. $= -6x + 15$."),
    (15, 191, "Level 1", "Prove that $(x - 11) - 3(2x - 7) = 5(x + 2)$ is not an identity.", "Not an identity: L.H.S. $= -5x + 10$, R.H.S. $= 5x + 10$."),
    (16, 191, "Level 1", "Prove that $(x + 1)x - 3 = x^2 + 3x - 3$ is not an identity.", "Not an identity: L.H.S. $= x^2 + x - 3$, R.H.S. $= x^2 + 3x - 3$."),
    (17, 191, "Level 1", "Determine whether $2x(x - 3) = -6x + 2x^2$ is an identity.", "Yes"),
    (18, 191, "Level 1", "Determine whether $-7x - 8 - 3x = 28 - 4(3x - 5)$ is an identity.", "No"),
    (19, 191, "Level 1", "Determine whether $-9(2x - 3) = 3(9 - 6x)$ is an identity.", "Yes"),
    (20, 191, "Level 1", "Determine whether $4(x - 2) - 5(2x + 3) = -(6x + 7)$ is an identity.", "No"),
    (21, 191, "Level 1", "Let $A$ and $B$ be constants. Find $A$ and $B$ in the identity $3(3 + x) = Ax - B$.", "$A = 3$, $B = -9$"),
    (22, 191, "Level 1", "Let $A$ and $B$ be constants. Find $A$ and $B$ in the identity $Ax^2 - 14x = -2x(x + B)$.", "$A = -2$, $B = 7$"),
    (23, 191, "Level 1", "Let $A$ and $B$ be constants. Find $A$ and $B$ in the identity $3(Ax + 2) + B = 9x - 5$.", "$A = 3$, $B = -11$"),
    (24, 191, "Level 1", "Let $A$ and $B$ be constants. Find $A$ and $B$ in the identity $A(2x - 4) \\equiv 10x + B$.", "$A = 5$, $B = -20$"),
    (25, 191, "Level 1", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in the identity $-5x^2 + 6x - 9 \\equiv Ax^2 + B + Cx$.", "$A = -5$, $B = -9$, $C = 6$"),
    (26, 191, "Level 1", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in the identity $Ax^2 - C \\equiv 2x^2 + Bx + 7$.", "$A = 2$, $B = 0$, $C = -7$"),
    (27, 191, "Level 1", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in the identity $Ax^2 + Bx + C \\equiv 3x(3 - 2x) + 1 - 14x$.", "$A = -6$, $B = -5$, $C = 1$"),
    (28, 191, "Level 1", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in the identity $x(Ax - 3) \\equiv 3(2x^2 - Bx) - 3x - 6 + C$.", "$A = 6$, $B = 0$, $C = 6$"),
    (29, 192, "Level 2", "Prove that $x^2 - 12x + 35 = (x - 7)(x - 5)$ is an identity.", "Identity: both sides $= x^2 - 12x + 35$."),
    (30, 192, "Level 2", "Prove that $(5x - 1)^2 = 25x^2 - 10x + 1$ is an identity.", "Identity: L.H.S. $= 25x^2 - 10x + 1 =$ R.H.S."),
    (31, 192, "Level 2", "Prove that $(x - 3)(2x + 5) = 2x^2 - (x + 15)$ is an identity.", "Identity: both sides $= 2x^2 - x - 15$."),
    (32, 192, "Level 2", "Prove that $5x^2 - 3x - 4x^2 - 18 = (x - 9)(x + 2) + 4x$ is an identity.", "Identity: both sides $= x^2 - 3x - 18$."),
    (33, 192, "Level 2", "Prove that $\\frac{8x - 16}{4} = 2(-2 + x)$ is an identity.", "Identity: both sides $= 2x - 4$."),
    (34, 192, "Level 2", "Prove that $\\frac{2x + 24}{6} = 4\\left(\\frac{x}{12} + 1\\right)$ is an identity.", "Identity: both sides $= \\frac{x}{3} + 4$."),
    (35, 192, "Level 2", "Prove that $\\frac{1}{2}(14x - 8) = \\frac{21x - 12}{3}$ is an identity.", "Identity: both sides $= 7x - 4$."),
    (36, 192, "Level 2", "Prove that $4(x + 3) - 9 = \\frac{20x + 15}{5}$ is an identity.", "Identity: both sides $= 4x + 3$."),
    (37, 192, "Level 2", "Prove that $(x + 5)^2 = x^2 + 25$ is not an identity.", "Not an identity: L.H.S. $= x^2 + 10x + 25$, R.H.S. $= x^2 + 25$."),
    (38, 192, "Level 2", "Prove that $-2x(x + 4) + 15 = (3 - 2x)(x + 5) + x$ is not an identity.", "Not an identity: L.H.S. $= -2x^2 - 8x + 15$, R.H.S. $= -2x^2 - 6x + 15$."),
    (39, 192, "Level 2", "Prove that $2(x - 4)(x + 2) = (2x + 3)(x - 5) - 1$ is not an identity.", "Not an identity: L.H.S. $= 2x^2 - 4x - 16$, R.H.S. $= 2x^2 - 7x - 16$."),
    (40, 192, "Level 2", "Prove that $\\frac{6x + 3}{3} + x = 3(x - 1) + 2$ is not an identity.", "Not an identity: L.H.S. $= 3x + 1$, R.H.S. $= 3x - 1$."),
    (41, 192, "Level 2", "Determine whether $(5x + 3)^2 = (5x - 3)^2 + 60x$ is an identity.", "Yes"),
    (42, 192, "Level 2", "Determine whether $\\frac{3x - 4}{6} + \\frac{x}{2} = \\frac{1}{3}(3x + 2)$ is an identity.", "No"),
    (43, 192, "Level 2", "Determine whether $4(x - 3)y + 2(x + 2y) = 7(x - y) - (3y - x)$ is an identity.", "No"),
    (44, 192, "Level 2", "Determine whether $2(x + 6y)(3x - 4y) = 3(2x^2 + 5xy - 16y^2) + 13xy$ is an identity.", "Yes"),
    (45, 192, "Level 2", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in $(3x + 7)(2x - 3) \\equiv Ax^2 + Bx + C$.", "$A = 6$, $B = 5$, $C = -21$"),
    (46, 192, "Level 2", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in $Ax^2 - Bx - 8 \\equiv (2x - 1)(x + 3) + C$.", "$A = 2$, $B = -5$, $C = -5$"),
    (47, 192, "Level 2", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in $(3x - 2)(x + A) \\equiv Bx^2 + 4x + C$.", "$A = 2$, $B = 3$, $C = -4$"),
    (48, 192, "Level 2", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in $28x^2 + Ax \\equiv (7x + B)(Cx - 5) + 20$.", "$A = -19$, $B = 4$, $C = 4$"),
    (49, 192, "Level 2", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in $Ax(x - 6) + C \\equiv -x^2 + 2B(x + 1)$.", "$A = -1$, $B = 3$, $C = 6$"),
    (50, 192, "Level 2", "Let $A$, $B$ and $C$ be constants. Find $A$, $B$ and $C$ in $(x - 6)(x + A) + B \\equiv Cx^2 - Ax - 14$.", "$A = 3$, $B = 4$, $C = 1$"),
    (51, 192, "Challenging", "If $P$, $Q$ and $R$ are constants such that $(2x - 1)(x + 3) + (x - 2)(Px + 2) = x(Qx + 1) - 4(2 - x) + R$, find the values of $P$, $Q$ and $R$.",
     "$P = 1$, $Q = 3$, $R = 1$"),
    (52, 192, "Challenging", "Let $A$, $B$ and $C$ be constants such that $(Ax + 1)(Bx + 1) \\equiv Cx^2 + 5x + 1$. Find two sets of possible values of $A$, $B$ and $C$.",
     "$A = 1$, $B = 4$, $C = 4$ or $A = 2$, $B = 3$, $C = 6$ (or other reasonable answers)"),
    (53, 192, "Challenging", "If $Rx(x + 1) + Sx(x + 2) + T(x + 1)(x + 2) \\equiv 4x^2 + 14x + 3$, where $R$, $S$ and $T$ are constants, find the values of $R$, $S$ and $T$.",
     "$R = -\\frac{9}{2}$, $S = 7$, $T = \\frac{3}{2}$"),
]
for qn, pg, lv, st, an in ex10_1:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 10.08 Exercise 10.2 (1 - 49) ====================
N = "10.08 Exercise 10.2"
K = "ex10_2"
ex10_2 = [
    (1, 197, "Warm-up", "Determine whether $(x + 4)(x - 4) = x^2 - 4$ is an identity.", "False"),
    (2, 197, "Warm-up", "Determine whether $(3 - y)(3 + y) = 9 + y^2$ is an identity.", "False"),
    (3, 197, "Level 1", "Expand $(d + 8)(d - 8)$.", "$d^2 - 64$"),
    (4, 197, "Level 1", "Expand $(10 - y)(10 + y)$.", "$100 - y^2$"),
    (5, 197, "Level 1", "Expand $(3x + 1)(3x - 1)$.", "$9x^2 - 1$"),
    (6, 197, "Level 1", "Expand $(x + 7y)(x - 7y)$.", "$x^2 - 49y^2$"),
    (7, 197, "Level 1", "Expand $(4 - 9x)(4 + 9x)$.", "$16 - 81x^2$"),
    (8, 197, "Level 1", "Expand $(8x - 5)(8x + 5)$.", "$64x^2 - 25$"),
    (9, 197, "Level 1", "Expand $(6x + 5y)(6x - 5y)$.", "$36x^2 - 25y^2$"),
    (10, 197, "Level 1", "Expand $(xy - 4)(xy + 4)$.", "$x^2y^2 - 16$"),
    (11, 197, "Level 1", "Expand $(-10x + 1)(-10x - 1)$.", "$100x^2 - 1$"),
    (12, 197, "Level 1", "Expand $(-7x + 3y)(-7x - 3y)$.", "$49x^2 - 9y^2$"),
    (13, 197, "Level 1", "Expand $(3 - 2x)(2x + 3)$.", "$9 - 4x^2$"),
    (14, 197, "Level 1", "Expand $(4x + 5)(-5 + 4x)$.", "$16x^2 - 25$"),
    (15, 197, "Level 1", "Expand $(4x + 3y)(3y - 4x)$.", "$9y^2 - 16x^2$"),
    (16, 197, "Level 1", "Expand $(-9x - 8y)(8y - 9x)$.", "$81x^2 - 64y^2$"),
    (17, 197, "Level 1", "Expand $5(y - 6)(y + 6)$.", "$5y^2 - 180$"),
    (18, 197, "Level 1", "Expand $7(1 + 4x)(1 - 4x)$.", "$7 - 112x^2$"),
    (19, 197, "Level 1", "Expand $4(3x - 5y)(3x + 5y)$.", "$36x^2 - 100y^2$"),
    (20, 197, "Level 1", "Expand $-(9x + 5)(9x - 5)$.", "$25 - 81x^2$"),
    (21, 197, "Level 1", "Expand $6(-4 - 7x)(-4 + 7x)$.", "$96 - 294x^2$"),
    (22, 197, "Level 1", "Expand $-3(-3x + 8y)(-3x - 8y)$.", "$-27x^2 + 192y^2$"),
    (23, 197, "Level 1", "Evaluate $98^2 - 2^2$ without using a calculator.", "$9600$"),
    (24, 197, "Level 1", "Evaluate $125^2 - 75^2$ without using a calculator.", "$10\\,000$"),
    (25, 197, "Level 1", "Evaluate $894^2 - 106^2$ without using a calculator.", "$788\\,000$"),
    (26, 197, "Level 1", "Evaluate $97 \\times 103$ without using a calculator.", "$9991$"),
    (27, 197, "Level 1", "Evaluate $492 \\times 508$ without using a calculator.", "$249\\,936$"),
    (28, 197, "Level 1", "Evaluate $3003 \\times 2997$ without using a calculator.", "$8\\,999\\,991$"),
    (29, 198, "Level 2", "Expand $(2 + x^2)(2 - x^2)$.", "$4 - x^4$"),
    (30, 198, "Level 2", "Expand $(7h^2 - k)(7h^2 + k)$.", "$49h^4 - k^2$"),
    (31, 198, "Level 2", "Expand $2(7y - 3)(3 + 7y)$.", "$98y^2 - 18$"),
    (32, 198, "Level 2", "Expand $-4(2y + 9x)(9x - 2y)$.", "$16y^2 - 324x^2$"),
    (33, 198, "Level 2", "Expand $\\left(2x + \\frac{1}{5}\\right)\\left(2x - \\frac{1}{5}\\right)$.", "$4x^2 - \\frac{1}{25}$"),
    (34, 198, "Level 2", "Expand $\\frac{1}{3}(3 - 4x)(4x + 3)$.", "$3 - \\frac{16x^2}{3}$"),
    (35, 198, "Level 2", "Expand $(-9 - x)(9 - x)$.", "$x^2 - 81$"),
    (36, 198, "Level 2", "Expand $(-6x + 7y)(6x + 7y)$.", "$49y^2 - 36x^2$"),
    (37, 198, "Level 2", "Expand $(-hk - 10)(hk - 10)$.", "$100 - h^2k^2$"),
    (38, 198, "Level 2", "Expand $3(2x - 5y)(-2x - 5y)$.", "$75y^2 - 12x^2$"),
    (39, 198, "Level 2", "Expand $(x - 2)\\left(\\frac{x}{8} + \\frac{1}{4}\\right)$.", "$\\frac{x^2}{8} - \\frac{1}{2}$"),
    (40, 198, "Level 2", "Expand $\\left(\\frac{x}{2} - \\frac{3y}{4}\\right)\\left(\\frac{6y}{5} + \\frac{4}{5}x\\right)$.",
     "$\\frac{2x^2}{5} - \\frac{9y^2}{10}$"),
    (41, 198, "Level 2", "Expand $24\\left(\\frac{x}{4} + \\frac{y}{8}\\right)(2x - y)$.", "$12x^2 - 3y^2$"),
    (42, 198, "Level 2", "Expand $-6\\left(x - \\frac{2y}{3}\\right)\\left(\\frac{3x}{8} + \\frac{y}{4}\\right)$.",
     "$-\\frac{9x^2}{4} + y^2$"),
    (43, 198, "Level 2", "(a) Expand $(m + 3)(m - 3)$.\n(b) Hence, expand $(xy^2 + 3)(xy^2 - 3)$.",
     "(a) $m^2 - 9$\n(b) $x^2y^4 - 9$"),
    (44, 198, "Level 2", "Expand $(y^4 - 2)(y^4 + 2)$.", "$y^8 - 4$"),
    (45, 198, "Level 2", "Expand $3(xy^3 + 2z)(2z - xy^3)$.", "$12z^2 - 3x^2y^6$"),
    (46, 198, "Level 2", "Evaluate $12.5^2 - 37.5^2$ without using a calculator.", "$-1250$"),
    (47, 198, "Level 2", "Evaluate $3.97 \\times 4.03$ without using a calculator.", "$15.9991$"),
    (48, 198, "Challenging", "(a) Expand $10(x + 3y)(x - 3y)$.\n(b) Hence, evaluate $43 \\times 3.7$.",
     "(a) $10x^2 - 90y^2$\n(b) $159.1$"),
    (49, 198, "Challenging", "Expand $(x - 1)(x + 1)(x^2 + 1)(x^4 + 1)(x^8 + 1)(x^{16} + 1)(x^{32} + 1)(x^{64} + 1)$.",
     "$x^{128} - 1$"),
]
for qn, pg, lv, st, an in ex10_2:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 10.09 Exercise 10.3 (1 - 41) ====================
N = "10.09 Exercise 10.3"
K = "ex10_3"
ex10_3 = [
    (1, 203, "Level 1", "Expand $(x + 5)^2$.", "$x^2 + 10x + 25$"),
    (2, 203, "Level 1", "Expand $(x - 9)^2$.", "$x^2 - 18x + 81$"),
    (3, 203, "Level 1", "Expand $(7 - x)^2$.", "$49 - 14x + x^2$"),
    (4, 203, "Level 1", "Expand $(4 + x)^2$.", "$16 + 8x + x^2$"),
    (5, 203, "Level 1", "Expand $(3x - 1)^2$.", "$9x^2 - 6x + 1$"),
    (6, 203, "Level 1", "Expand $(2x + 5)^2$.", "$4x^2 + 20x + 25$"),
    (7, 203, "Level 1", "Expand $(4 + 7x)^2$.", "$16 + 56x + 49x^2$"),
    (8, 203, "Level 1", "Expand $(5 - 3x)^2$.", "$25 - 30x + 9x^2$"),
    (9, 203, "Level 1", "Expand $(x + 7y)^2$.", "$x^2 + 14xy + 49y^2$"),
    (10, 203, "Level 1", "Expand $(9x - y)^2$.", "$81x^2 - 18xy + y^2$"),
    (11, 203, "Level 1", "Expand $(3x + 8y)^2$.", "$9x^2 + 48xy + 64y^2$"),
    (12, 203, "Level 1", "Expand $(xy - 4)^2$.", "$x^2y^2 - 8xy + 16$"),
    (13, 203, "Level 1", "Expand $(-x - 4)^2$.", "$x^2 + 8x + 16$"),
    (14, 203, "Level 1", "Expand $(-4x - 3)^2$.", "$16x^2 + 24x + 9$"),
    (15, 203, "Level 1", "Expand $(-y + 5x)^2$.", "$y^2 - 10xy + 25x^2$"),
    (16, 203, "Level 1", "Expand $(-8x + 3y)^2$.", "$64x^2 - 48xy + 9y^2$"),
    (17, 203, "Level 1", "Expand $4(6 - x)^2$.", "$144 - 48x + 4x^2$"),
    (18, 203, "Level 1", "Expand $3(4x + 1)^2$.", "$48x^2 + 24x + 3$"),
    (19, 203, "Level 1", "Expand $2(x - 8y)^2$.", "$2x^2 - 32xy + 128y^2$"),
    (20, 203, "Level 1", "Expand $-4(-2x + 5y)^2$.", "$-16x^2 + 80xy - 100y^2$"),
    (21, 203, "Level 1", "Evaluate $51^2$ without using a calculator.", "$2601$"),
    (22, 203, "Level 1", "Evaluate $99^2$ without using a calculator.", "$9801$"),
    (23, 203, "Level 1", "Evaluate $128^2$ without using a calculator.", "$16\\,384$"),
    (24, 203, "Level 1", "Evaluate $260^2$ without using a calculator.", "$67\\,600$"),
    (25, 203, "Level 2", "(a) Expand $(x + 4)^2$.\n(b) Hence, expand $(m^2n + 4)^2$.",
     "(a) $x^2 + 8x + 16$\n(b) $m^4n^2 + 8m^2n + 16$"),
    (26, 203, "Level 2", "Expand $(x^2 - 2)^2$.", "$x^4 - 4x^2 + 4$"),
    (27, 203, "Level 2", "Expand $(3x + 5y^2)^2$.", "$9x^2 + 30xy^2 + 25y^4$"),
    (28, 203, "Level 2", "Expand $(2xy + 3)^2$.", "$4x^2y^2 + 12xy + 9$"),
    (29, 203, "Level 2", "Expand $(x - 6yz)^2$.", "$x^2 - 12xyz + 36y^2z^2$"),
    (30, 203, "Level 2", "Expand $\\frac{1}{5}(10x - y)^2$.", "$20x^2 - 4xy + \\frac{y^2}{5}$"),
    (31, 203, "Level 2", "Expand $\\frac{1}{2}(6x + 8y)^2$.", "$18x^2 + 48xy + 32y^2$"),
    (32, 203, "Level 2", "Expand $\\left(\\frac{x}{2} + 3y\\right)^2$.", "$\\frac{x^2}{4} + 3xy + 9y^2$"),
    (33, 203, "Level 2", "Expand $\\left(\\frac{7x}{3} - 6\\right)^2$.", "$\\frac{49x^2}{9} - 28x + 36$"),
    (34, 203, "Level 2", "Expand $\\left(-\\frac{8}{5}x - \\frac{5}{2}y\\right)^2$.", "$\\frac{64x^2}{25} + 8xy + \\frac{25y^2}{4}$"),
    (35, 203, "Level 2", "Expand $6\\left(x - \\frac{3}{4}y\\right)^2$.", "$6x^2 - 9xy + \\frac{27y^2}{8}$"),
    (36, 203, "Level 2", "Expand $[-2(2x + 7y)]^2$.", "$16x^2 + 112xy + 196y^2$"),
    (37, 203, "Level 2", "Expand $[3(-3x + y)]^2$.", "$81x^2 - 54xy + 9y^2$"),
    (38, 203, "Level 2", "Evaluate $9.99^2$ without using a calculator.", "$99.8001$"),
    (39, 203, "Level 2", "Evaluate $50.5^2$ without using a calculator.", "$2550.25$"),
    (40, 203, "Challenging", "(a) Expand $(x - 11)^2$.\n(b) Hence, expand $(a + 2b - 11)^2$.",
     "(a) $x^2 - 22x + 121$\n(b) $a^2 + 4ab + 4b^2 - 22a - 44b + 121$"),
    (41, 203, "Challenging", "(a) Expand $(2x - 5y)^2$.\n(b) Hence, expand $(4a - 10b + 1)^2$.",
     "(a) $4x^2 - 20xy + 25y^2$\n(b) $16a^2 - 80ab + 100b^2 + 8a - 20b + 1$"),
]
for qn, pg, lv, st, an in ex10_3:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 10.10 Chapter Quiz 10 (1 - 10) ====================
N = "10.10 Chapter Quiz 10"
K = "ch10_quiz"
cb.add(K, N, 1, 204, "True-or-false", "single_choice",
       "Determine whether the following is true or false.\n$4xy = 4yx$ is an identity.",
       "True", options=["True", "False"], correct=1)
cb.add(K, N, 2, 204, "True-or-false", "single_choice",
       "Determine whether the following is true or false.\n$(5x - 4y)^2 = 25x^2 - 40xy + 4y^2$ is an identity.",
       "False", options=["True", "False"], correct=2)
cb.add(K, N, 3, 204, "True-or-false", "single_choice",
       "Determine whether the following is true or false.\n$\\frac{1}{4}(x - y)^2 = \\left(\\frac{x}{4} - \\frac{y}{4}\\right)^2$ is an identity.",
       "False", options=["True", "False"], correct=2)
cb.add(K, N, 4, 204, "Multiple-choice", "single_choice",
       "Which of the following is an identity?", "D",
       options=["$2(x + 3) = 2x + 3$.", "$4x - 3 = \\frac{12x - 3}{3}$.", "$x^2 + 3x + 9 = (x + 3)^2$.", "$x^2 - 9 = (x - 3)(3 + x)$."], correct=4)
cb.add(K, N, 5, 204, "Multiple-choice", "single_choice",
       "Let $A$ and $B$ be constants. If $Ax^2 + B(x - 3)^2 \\equiv -x(x + 2) + 8Ax - 45$, then $B =$", "A",
       options=["$-5$.", "$-4$.", "$4$.", "$5$."], correct=1)
cb.add(K, N, 6, 204, "Multiple-choice", "single_choice",
       "$(x + 2)(x - 2)(x^2 + 4) =$", "B",
       options=["$x^4 - 4$.", "$x^4 - 16$.", "$x^4 - 8x^2 + 16$.", "$x^4 + 8x^2 + 16$."], correct=2)
cb.add(K, N, 7, 204, "Conventional", "short_answer",
       "(a) $2(2x - 1) = 3x - (4 - x)$\n(b) $(s + t)^2 - 4st = (s - t)^2$\nDetermine whether each of the above equations is an identity.",
       "(a) No\n(b) Yes")
cb.add(K, N, 8, 204, "Conventional", "short_answer",
       "If $A$, $B$ and $C$ are constants such that $(x - 3)(x + A) + Bx \\equiv (x + 3)(Cx - 6) + 9$, find the values of $A$, $B$ and $C$.",
       "$A = 3$, $B = -3$, $C = 1$")
cb.add(K, N, 9, 204, "Conventional", "short_answer",
       "(a) $4(9x - 2y)(2y + 9x)$\n(b) $(-7m - 4n)(7m - 4n)$\nExpand the above expressions by using the identity of the difference of two squares.",
       "(a) $324x^2 - 16y^2$\n(b) $16n^2 - 49m^2$")
cb.add(K, N, 10, 204, "Conventional", "short_answer",
       "(a) $(x^2 + 4y)^2$\n(b) $2(-ab + 7c)^2$\nExpand the above expressions by using the identities of the perfect square.",
       "(a) $x^4 + 8x^2y + 16y^2$\n(b) $2a^2b^2 - 28abc + 98c^2$")

# ==================== 10.11 Revision Exercise 10 (1 - 41) ====================
N = "10.11 Revision Exercise 10"
K = "rev10"
rev10 = [
    (1, 205, "Level 1", "Determine whether $-15 + 5x = 5(x - 3)$ is an identity.", "Yes"),
    (2, 205, "Level 1", "Determine whether $-(-3x + 7)^2 = (3x - 7)^2$ is an identity.", "No"),
    (3, 205, "Level 1", "Determine whether $x(2x - 1) + 5x - 3 = 2x^2 - 3(2x + 1)$ is an identity.", "No"),
    (4, 205, "Level 1", "Determine whether $2(3x + 1)(x - 4) = -(22x + 8 - 6x^2)$ is an identity.", "Yes"),
    (5, 205, "Level 1", "Determine whether $16 - (x - 5)^2 = (1 - x)(x - 9)$ is an identity.", "Yes"),
    (6, 205, "Level 1", "Determine whether $2x^2 + 5yx - 3y^2 = (x + 3y)(2x - y)$ is an identity.", "Yes"),
    (7, 205, "Level 1", "Let $A$ and $B$ be constants. If $14x + A \\equiv 2(Bx - 6) + 5$, find $A$ and $B$.", "$A = -7$, $B = 7$"),
    (8, 205, "Level 1", "Let $A$ and $B$ be constants. If $5x(x - A) + 2(x^2 - 2) \\equiv Bx^2 + 20x - 4$, find $A$ and $B$.", "$A = -4$, $B = 7$"),
    (9, 205, "Level 1", "Let $A$ and $B$ be constants. If $(3x + 4)(x - 3) \\equiv 3x^2 - Ax + 6B$, find $A$ and $B$.", "$A = 5$, $B = -2$"),
    (10, 205, "Level 1", "Let $A$ and $B$ be constants. If $9 - 8x^2 \\equiv Ax^2 + (A - B)$, find $A$ and $B$.", "$A = -8$, $B = -17$"),
    (11, 205, "Level 1", "Expand $(9x - 7y)(9x + 7y)$.", "$81x^2 - 49y^2$"),
    (12, 205, "Level 1", "Expand $(11m - 2n)(-2n - 11m)$.", "$4n^2 - 121m^2$"),
    (13, 205, "Level 1", "Expand $-r(-12pq + 1)(-12pq - 1)$.", "$-144p^2q^2r + r$"),
    (14, 205, "Level 1", "Expand $\\frac{1}{5}(5c - 3d)(3d + 5c)$.", "$5c^2 - \\frac{9d^2}{5}$"),
    (15, 205, "Level 1", "Evaluate $2008^2 - 1992^2$ without using a calculator.", "$64\\,000$"),
    (16, 205, "Level 1", "Evaluate $0.49 \\times 0.51$ without using a calculator.", "$0.2499$"),
    (17, 205, "Level 1", "Expand $(5 + 8y)^2$.", "$25 + 80y + 64y^2$"),
    (18, 205, "Level 1", "Expand $(-3m - 10n)^2$.", "$9m^2 + 60mn + 100n^2$"),
    (19, 205, "Level 1", "Expand $-6(x^2 - 7)^2$.", "$-6x^4 + 84x^2 - 294$"),
    (20, 205, "Level 1", "Expand $\\left(x - \\frac{y}{2}\\right)^2$.", "$x^2 - xy + \\frac{y^2}{4}$"),
    (21, 205, "Level 1", "Evaluate $799^2$ without using a calculator.", "$638\\,401$"),
    (22, 205, "Level 1", "Evaluate $2.05^2$ without using a calculator.", "$4.2025$"),
    (23, 205, "Level 2", "Determine whether $\\frac{6x + 2}{3} + x = 3(x + 1) - \\frac{1}{3}$ is an identity.", "No"),
    (24, 205, "Level 2", "Determine whether $\\frac{2}{3}(1 - 5x) - \\frac{2x - 3}{4} = \\frac{3}{2} - 4x + \\frac{2x - 1}{12}$ is an identity.", "Yes"),
    (25, 205, "Level 2", "Determine whether $11x^2 - 4xy + (x - 4y)(x + y) = 6y^2 - (3x + 2y)(5y - 4x)$ is an identity.", "Yes"),
    (26, 206, "Level 2", "Let $A$, $B$ and $C$ be constants. If $3x^2 + Ax - 18 \\equiv (Bx - 4)(x + C) + 2$, find $A$, $B$ and $C$.", "$A = 11$, $B = 3$, $C = 5$"),
    (27, 206, "Level 2", "Let $A$, $B$ and $C$ be constants. If $(x - 3)(4x + A) + x + 2 \\equiv 2x(Bx + C) + 11$, find $A$, $B$ and $C$.", "$A = -3$, $B = 2$, $C = -7$"),
    (28, 206, "Level 2", "Let $A$, $B$ and $C$ be constants. If $Ax(1 - x) + (x - 2)(x + 5) \\equiv (x + 1)(x + B) + 2(3 - x)(x - 1)$, find $A$, $B$ and $C$.", "$A = 2$, $B = -4$, $C = 1$"),
    (29, 206, "Level 2", "Expand $4(x^2y - 5x)(-5x - x^2y)$.", "$-4x^4y^2 + 100x^2$"),
    (30, 206, "Level 2", "Expand $(-14a - 10b)(7a - 5b)$.", "$-98a^2 + 50b^2$"),
    (31, 206, "Level 2", "Expand $(3cd - 2)\\left(\\frac{3cd}{4} + \\frac{1}{2}\\right)$.", "$\\frac{9c^2d^2}{4} - 1$"),
    (32, 206, "Level 2", "Expand $12\\left(\\frac{x}{2} + \\frac{y}{4}\\right)\\left(\\frac{2x}{3} - \\frac{y}{3}\\right)$.", "$4x^2 - y^2$"),
    (33, 206, "Level 2", "Expand $3(5m^2n - 6r)^2$.", "$75m^4n^2 - 180m^2nr + 108r^2$"),
    (34, 206, "Level 2", "Expand $-2\\left(\\frac{7}{6}pq - \\frac{9}{8}\\right)^2$.",
     "$-\\frac{49}{18}p^2q^2 + \\frac{21}{4}pq - \\frac{81}{32}$"),
    (35, 206, "Level 2", "Expand $[-5a(a^3 + 4b)]^2$.", "$25a^8 + 200a^5b + 400a^2b^2$"),
    (36, 206, "Level 2", "Expand $[(3h - 2k)(3h + 2k)]^2$.", "$81h^4 - 72h^2k^2 + 16k^4$"),
    (37, 206, "Level 2", "(a) $(x + y)^2$\n(b) $(x - y)^2$\nIt is given that $x^2 + y^2 = 5$ and $xy = 3$. Find the values of the following.",
     "(a) $11$\n(b) $-1$"),
    (38, 206, "Level 2", "(a) Expand $(3x + 5)^2$.\n(b) Hence, expand $(3x + 5 - 4y)^2$.",
     "(a) $9x^2 + 30x + 25$\n(b) $9x^2 + 16y^2 - 24xy + 30x - 40y + 25$"),
    (39, 206, "Level 2", "It is given that $2020^2 = 2000^2 + A$, where $A$ is a constant. Find the value of $A$ without using a calculator.", "$80\\,400$"),
    (40, 206, "Level 2", "(a) Prove that $(n + 1)^2 - n^2 = 2n + 1$ is an identity.\n(b) If $n$ is a positive integer, describe the meaning of the identity in (a).\n(c) Without using a calculator, find the values of (i) $50^2 - 49^2$, (ii) $1000^2 - 999^2$.",
     "(a) Identity: L.H.S. $= n^2 + 2n + 1 - n^2 = 2n + 1 =$ R.H.S.\n(b) The difference between the squares of two consecutive numbers equals two times the smaller number plus 1.\n(c) (i) $99$\n(ii) $1999$"),
    (41, 206, "Challenging", "(a) Prove that $100x + 10y + z = x + y + z + 9(11x + y)$ is an identity.\n(b) In Book 1A Chapter 1, we learnt that 873 is divisible by 9 as the sum of all digits $(8 + 7 + 3 = 18)$ is divisible by 9. Use the identity in (a) to explain the divisibility of 9 for 3-digit numbers.",
     "(a) Identity: R.H.S. $= x + y + z + 99x + 9y = 100x + 10y + z =$ L.H.S.\n(b) For a 3-digit number $100x + 10y + z$, we have $100x + 10y + z = (x + y + z) + 9(11x + y)$. Since $9(11x + y)$ is divisible by 9, the number is divisible by 9 exactly when the digit sum $x + y + z$ is divisible by 9."),
]
for qn, pg, lv, st, an in rev10:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 10.12 Multiple-choice Questions (book Q42 - Q51) ====================
N = "10.12 Multiple-choice Questions"
K = "mcq"
mcq = [
    (1, 207, "[Q42] Which of the following is an identity?", "D",
     ["$5x + 10y = 15xy$.", "$x^2 - 9 = 0$.", "$2y - 4y = 8y - 6y$.", "$4(x + 3) = 12 + 4x$."], 4),
    (2, 207, "[Q43] Let $M$ and $N$ be constants. If $(Mx + 3)(x - 2) + 4x^2 \\equiv -2x^2 + Nx - 6$, then $N =$", "D",
     ["$-9$.", "$-6$.", "$7$.", "$15$."], 4),
    (3, 207, "[Q44] If $P$, $Q$ and $R$ are constants such that $Px(x - 1) + 4(x + R) \\equiv 3x^2 + Qx + 8$, then $PR + Q =$", "B",
     ["$5$.", "$7$.", "$13$.", "$25$."], 2),
    (4, 207, "[Q45] Which of the following are NOT identities?\nI. $(m + n)(n - m) = m^2 - n^2$\nII. $-p^2 - 2pq - q^2 = -(p - q)^2$\nIII. $[-(h + k)]^2 = [-(h - k)]^2$", "D",
     ["I and II only", "I and III only", "II and III only", "I, II and III"], 4),
    (5, 207, "[Q46] $497^2 - 3^2 =$", "B",
     ["$(497 - 3)^2$.", "$500 \\times 494$.", "$500^2 - 2 \\times 500 \\times 3 + 3^2$.", "$(5000 + 3)(5000 - 3)$."], 2),
    (6, 207, "[Q47] $(3m - 7n)^2 =$", "D",
     ["$9m^2 - 49n^2$.", "$3m^2 - 21mn + 7n^2$.", "$9m^2 - 21mn + 49n^2$.", "$9m^2 - 42mn + 49n^2$."], 4),
    (7, 207, "[Q48] Expand $-2(p - 2q)(-p - 2q)$.", "B",
     ["$-2p^2 - 8q^2$", "$2p^2 - 8q^2$", "$2p^2 + 8q^2$", "$-2p^2 + 8pq - 8q^2$"], 2),
    (8, 207, "[Q49] Expand $\\frac{1}{8}(-8x + 4y)^2$.", "C",
     ["$x^2 - 4xy + \\frac{y^2}{4}$", "$x^2 + 4xy + \\frac{y^2}{4}$", "$8x^2 - 8xy + 2y^2$", "$8x^2 + 8xy + 2y^2$"], 3),
    (9, 207, "[Q50] $\\left(\\frac{5}{3}x + 2y\\right)\\left(\\frac{6}{5}y - x\\right) =$", "A",
     ["$\\frac{1}{15}(36y^2 - 25x^2)$.", "$\\frac{1}{15}(36y^2 - 25x^2)$.", "$\\frac{1}{15}(25x^2 + 60xy + 36y^2)$.", "$\\frac{1}{15}(25x^2 + 60xy + 36y^2)$."], 1),
    (10, 207, "[Q51] If $(h - k)^2 = 9$ and $hk = 54$, then $(h + k)^2 =$", "D",
     ["$45$.", "$63$.", "$117$.", "$225$."], 4),
]
for qn, pg, st, an, opts, corr in mcq:
    cb.add(K, N, qn, pg, "Multiple-choice", "single_choice", st, an, options=opts, correct=corr)

# ==================== 10.13 Exam Practice (book Q52 - Q54) ====================
N = "10.13 Exam Practice"
K = "exam_practice"
cb.add(K, N, 1, 207, "Exam Practice", "short_answer",
       "[Q52] (a) Write down all positive integers $p$ such that $p + 3q = 7$, where $q$ is a positive integer.\n(b) Write down all values of $h$ such that $3x^2 + 7x + h = (3x + p)(x + q)$, where $p$ and $q$ are positive integers.",
       "(a) $p = 1$, $q = 2$ or $p = 4$, $q = 1$\n(b) $2$, $4$")
cb.add(K, N, 2, 207, "Exam Practice", "single_choice",
       "[Q53] $(6m + n)^2 - (6m - n)^2 =$", "D",
       options=["$0$.", "$2n^2$.", "$12mn$.", "$24mn$."], correct=4)
cb.add(K, N, 3, 207, "Exam Practice", "single_choice",
       "[Q54] If $p$ and $q$ are constants such that $3x^2 + p(x - 1) - 42 \\equiv px(x - 2) + q(x - 5)$, then $q =$", "D",
       options=["$-9$.", "$-3$.", "$3$.", "$9$."], correct=4)

# ==================== 10.14 Investigation Task (book Q3 - Q6) ====================
N = "10.14 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 208, "Investigation Task", "short_answer",
       "[Q3] Let $x$ be the number you choose.\n(a) Without simplifying the result, express in terms of $x$ the values of (i) $\\spadesuit$, (ii) $\\heartsuit$, (iii) $\\clubsuit$, (iv) $\\diamondsuit$, (v) $\\bullet$.\n(b) Using the results of Q2 and Q3(a)(v), show that the result obtained by the host is $\\frac{5(2x + 6) - 20}{10} - 1$.",
       "(a) (i) $2x$\n(ii) $2x + 6$\n(iii) $5(2x + 6)$\n(iv) $5(2x + 6) - 20$\n(v) $\\frac{5(2x + 6) - 20}{10}$\n(b) The host subtracts 1 from the reported value $\\bullet = \\frac{5(2x + 6) - 20}{10}$, giving $\\frac{5(2x + 6) - 20}{10} - 1$.",
       figure="ch10_inv_q03.png")
cb.add(K, N, 2, 208, "Investigation Task", "short_answer",
       "[Q4] Simplify your result in Q3(b). Does the result equal $x$? Can you obtain the same result when $x$ is not from 1 to 9 inclusive?",
       "Yes. $\\frac{5(2x + 6) - 20}{10} - 1 = x$. Yes, the same result is obtained for all values of $x$.")
cb.add(K, N, 3, 208, "Investigation Task", "single_choice",
       "[Q5] From Q4, is $\\frac{5(2x + 6) - 20}{10} - 1 = x$ an identity?",
       "Yes", options=["Yes", "No"], correct=1)
cb.add(K, N, 4, 208, "Investigation Task", "short_answer",
       "[Q6] Design a new number guessing game with several steps of arithmetic operations. State the steps required by the player, the last step required by the host and the corresponding identity.",
       "Sample design: The player thinks of $x$, multiplies by 2, adds 8, divides by 2 and reports the result. The host subtracts 4 from the reported number. Corresponding identity: $\\frac{2x + 8}{2} - 4 \\equiv x$.")

cb.save("教图 创新数学 1B · Chapter 10 (Identities)", update_manifest=False)
