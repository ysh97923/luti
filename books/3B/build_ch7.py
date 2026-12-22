import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3B", "ch7", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Concept Check 2 Q1 (p008 = 7.7): number line -1..1
    ("fig_cc2_1.png", 8, [195, 513, 628, 544]),
    # Concept Check 2 Q2 (p008 = 7.7): number line with point P
    ("fig_cc2_2.png", 8, [242, 603, 582, 642]),
    # Exercise 7.1 Q5 (p009 = 7.8): number line with A, B, C, D
    ("fig_ex71_5.png", 9, [299, 434, 732, 473]),
    # Exercise 7.3 Q21 (p024 = 7.23): square ABGH with square CFED cut away
    ("fig_ex73_21.png", 24, [784, 594, 946, 710]),
    # Chapter Quiz Q8 (p025 = 7.24): pentagon ABCDE
    ("fig_quiz_8.png", 25, [800, 847, 916, 952]),
    # Revision Exercise 7 Q2 (p026 = 7.25): number line with A, B, C, D
    ("fig_rev7_2.png", 26, [140, 344, 574, 381]),
    # Revision Exercise 7 Q44 (p028 = 7.27): squares ABCD, CEFG, HIJK, LMNO
    ("fig_rev7_44.png", 28, [709, 73, 950, 203]),
    # Revision Exercise 7 Q45 (p028 = 7.27): right-angled triangle PQR
    ("fig_rev7_45.png", 28, [814, 212, 944, 305]),
    # Revision Exercise 7 Q46 (p028 = 7.27): right-angled triangle ABC
    ("fig_rev7_46.png", 28, [728, 319, 962, 392]),
    # Revision Exercise 7 Q47 (p028 = 7.27): solid right cylinder
    ("fig_rev7_47.png", 28, [739, 456, 944, 558]),
    # Revision Exercise 7 Q52 (p029 = 7.28): number line with point P
    ("fig_rev7_52.png", 29, [128, 114, 472, 154]),
    # Revision Exercise 7 Q57 (p029 = 7.28): path/polygon A-B-C-D-E-F-G-H
    ("fig_rev7_57.png", 29, [692, 224, 914, 353]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18, auto_expand=False)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch7"))

cb = ChapterBuilder(
    7,
    "01 Chapter 7 Irrational Numbers and Surds",
    "ch7",
    book_prefix="3B",
    book_name="教图 创新数学【教材 英文版】 3B",
    source_pdf=PDF_PATH,
)

# ==================== 01.01 Quick Drill (1) ====================
N = "01.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 18, "Quick Drill 1", "short_answer",
       "Simplify $3\\sqrt{6} - 2\\sqrt{3} + 10\\sqrt{6}$.",
       "$13\\sqrt{6} - 2\\sqrt{3}$")

# ==================== 01.02 Test Yourself (1) ====================
N = "01.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 18, "Test Yourself 1", "short_answer",
       "Simplify $-4\\sqrt{7} - 2\\sqrt{5} + 8\\sqrt{7}$.",
       "$4\\sqrt{7} - 2\\sqrt{5}$")

# ==================== 01.03 Classwork (7.1 - 7.13) ====================
N = "01.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 5, "Classwork 7.1", "short_answer",
       "Express the following numbers in the form $\\dfrac{x}{y}$, where $\\dfrac{x}{y}$ is a fraction in its lowest terms.\n(a) $-20$\n(b) $3.2$\n(c) $4\\dfrac{2}{5}$",
       "(a) $-\\dfrac{20}{1}$  (b) $\\dfrac{16}{5}$  (c) $\\dfrac{22}{5}$")
cb.add(K, N, 2, 11, "Classwork 7.2", "short_answer",
       "Evaluate the following expressions without using a calculator.\n(a) $\\sqrt{576}$\n(b) $\\sqrt{\\dfrac{81}{49}}$\n(c) $\\sqrt{2.56}$",
       "(a) $24$  (b) $\\dfrac{9}{7}$  (c) $1.6$")
cb.add(K, N, 3, 12, "Classwork 7.3", "short_answer",
       "Express the following surds in their simplest form.\n(a) $\\sqrt{288}$\n(b) $\\sqrt{\\dfrac{45}{16}}$",
       "(a) $12\\sqrt{2}$  (b) $\\dfrac{3\\sqrt{5}}{4}$")
cb.add(K, N, 4, 13, "Classwork 7.4", "short_answer",
       "(a) Express $450$ as the product of its prime factors in index notation.\n(b) If $x = \\sqrt{2}$, express $\\sqrt{450}$ in terms of $x$.",
       "(a) $2 \\times 3^2 \\times 5^2$  (b) $15x$")
cb.add(K, N, 5, 13, "Classwork 7.5", "short_answer",
       "Let $x > 0$. Simplify the following expressions.\n(a) $\\sqrt{25x^2}$\n(b) $\\sqrt{18x^3}$\n(c) $\\sqrt{\\dfrac{98}{x^4}}$",
       "(a) $5x$  (b) $3x\\sqrt{2x}$  (c) $\\dfrac{7\\sqrt{2}}{x^2}$")
cb.add(K, N, 6, 14, "Classwork 7.6", "short_answer",
       "Rationalize the denominators of the following expressions.\n(a) $\\dfrac{10}{\\sqrt{5}}$\n(b) $\\dfrac{1}{3\\sqrt{10}}$",
       "(a) $2\\sqrt{5}$  (b) $\\dfrac{\\sqrt{10}}{30}$")
cb.add(K, N, 7, 15, "Classwork 7.7", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results.\n(a) $\\sqrt{\\dfrac{81}{10}}$\n(b) $\\sqrt{\\dfrac{63}{35}}$",
       "(a) $\\dfrac{9\\sqrt{10}}{10}$  (b) $\\dfrac{3\\sqrt{5}}{5}$")
cb.add(K, N, 8, 19, "Classwork 7.8", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{75} + \\sqrt{27} - \\sqrt{32}$\n(b) $\\sqrt{20} + \\sqrt{36} - \\sqrt{180}$",
       "(a) $8\\sqrt{3} - 4\\sqrt{2}$  (b) $-4\\sqrt{5} + 6$")
cb.add(K, N, 9, 19, "Classwork 7.9", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{60} \\times \\sqrt{120}$\n(b) $\\dfrac{5\\sqrt{21}}{10\\sqrt{7}}$",
       "(a) $60\\sqrt{2}$  (b) $\\dfrac{\\sqrt{3}}{2}$")
cb.add(K, N, 10, 20, "Classwork 7.10", "short_answer",
       "Simplify $\\dfrac{-4\\sqrt{7} \\times \\sqrt{15}}{\\sqrt{6}}$ and rationalize the denominator of the result.",
       "$-2\\sqrt{70}$")
cb.add(K, N, 11, 21, "Classwork 7.11", "short_answer",
       "Simplify $\\dfrac{10}{\\sqrt{15}} - \\dfrac{\\sqrt{15}}{3}$ and rationalize the denominator of the result.",
       "$\\dfrac{\\sqrt{15}}{3}$")
cb.add(K, N, 12, 21, "Classwork 7.12", "short_answer",
       "Simplify the following expressions.\n(a) $(\\sqrt{3} - 2\\sqrt{7})^2$\n(b) $(2\\sqrt{2} - \\sqrt{3})(\\sqrt{2} + 2\\sqrt{3})$",
       "(a) $31 - 4\\sqrt{21}$  (b) $3\\sqrt{6} - 2$")
cb.add(K, N, 13, 22, "Classwork 7.13", "short_answer",
       "Let $x > 0$. Simplify the following expressions.\n(a) $-\\sqrt{36x} + \\sqrt{100x} - \\sqrt{16x}$\n(b) $\\sqrt{27x^2} + \\sqrt{75x^2} - \\sqrt{108x^2}$",
       "(a) $0$  (b) $2\\sqrt{3}x$")

# ==================== 01.04 Concept Check (CC1: 1-6, CC2: 7-8, CC3: 9-12, CC4: 13-15) ====================
N = "01.04 Concept Check"
K = "concept_check"
# Concept Check 1 (p007 = 7.6)
cb.add(K, N, 1, 7, "Concept Check 1 Q1", "short_answer",
       "Determine whether $0.4$ is a rational number or an irrational number.",
       "Rational number")
cb.add(K, N, 2, 7, "Concept Check 1 Q2", "short_answer",
       "Determine whether $\\sqrt{7}$ is a rational number or an irrational number.",
       "Irrational number")
cb.add(K, N, 3, 7, "Concept Check 1 Q3", "short_answer",
       "Determine whether $\\sqrt{81}$ is a rational number or an irrational number.",
       "Rational number")
cb.add(K, N, 4, 7, "Concept Check 1 Q4", "short_answer",
       "Determine whether $\\dfrac{\\sqrt{2}}{2}$ is a rational number or an irrational number.",
       "Irrational number")
cb.add(K, N, 5, 7, "Concept Check 1 Q5", "short_answer",
       "Determine whether $0.\\dot{4}5\\dot{4}$ is a rational number or an irrational number.",
       "Rational number")
cb.add(K, N, 6, 7, "Concept Check 1 Q6", "short_answer",
       "Determine whether $4\\pi$ is a rational number or an irrational number.",
       "Irrational number")
# Concept Check 2 (p008 = 7.7)
cb.add(K, N, 7, 8, "Concept Check 2 Q1", "short_answer",
       "With the help of a calculator, use '$\\times$' to mark and label each of the following numbers on the number line provided.\n(a) $\\dfrac{2}{3}$\n(b) $-\\dfrac{\\sqrt{2}}{2}$",
       "(a) Mark at $\\approx 0.67$ (between $0.5$ and $1$).  (b) Mark at $\\approx -0.71$ (between $-1$ and $-0.5$).",
       figure="fig_cc2_1.png")
cb.add(K, N, 8, 8, "Concept Check 2 Q2", "single_choice",
       "Which of the following numbers is closest to the value represented by point $P$ on the number line?",
       "D",
       figure="fig_cc2_2.png",
       options=["$\\sqrt{2}$", "$\\sqrt{2.5}$", "$\\sqrt{3}$", "$\\sqrt{5}$"],
       correct=4)
# Concept Check 3 (p012 = 7.11)
cb.add(K, N, 9, 12, "Concept Check 3 Q1", "short_answer",
       "Determine whether $\\sqrt{5}$ is in its simplest form.",
       "Yes")
cb.add(K, N, 10, 12, "Concept Check 3 Q2", "short_answer",
       "Determine whether $\\sqrt{8}$ is in its simplest form.",
       "No")
cb.add(K, N, 11, 12, "Concept Check 3 Q3", "short_answer",
       "Determine whether $3\\sqrt{6}$ is in its simplest form.",
       "Yes")
cb.add(K, N, 12, 12, "Concept Check 3 Q4", "short_answer",
       "Determine whether $5\\sqrt{20}$ is in its simplest form.",
       "No")
# Concept Check 4 (p018 = 7.17)
cb.add(K, N, 13, 18, "Concept Check 4 Q1", "short_answer",
       "Determine whether $\\sqrt{3}, -4\\sqrt{3}$ are like surds or unlike surds.",
       "Like surds")
cb.add(K, N, 14, 18, "Concept Check 4 Q2", "short_answer",
       "Determine whether $3\\sqrt{7}, \\sqrt{21}$ are like surds or unlike surds.",
       "Unlike surds")
cb.add(K, N, 15, 18, "Concept Check 4 Q3", "short_answer",
       "Determine whether $\\sqrt{72}, \\sqrt{90}$ are like surds or unlike surds.",
       "Unlike surds")

# ==================== 01.05 Consolidation (C1: 1-2, C2: 3-5, C3: 6-10) ====================
N = "01.05 Consolidation"
K = "consolidation"
# Consolidation 1 (p008 = 7.7)
cb.add(K, N, 1, 8, "Consolidation 1 Q1", "short_answer",
       "Express the following numbers in the form $\\dfrac{x}{y}$, where $\\dfrac{x}{y}$ is a fraction in its lowest terms.\n(a) $27\\%$\n(b) $156.5\\%$",
       "(a) $\\dfrac{27}{100}$  (b) $\\dfrac{313}{200}$")
cb.add(K, N, 2, 8, "Consolidation 1 Q2", "short_answer",
       "Determine whether the value of each of the following is a rational number or an irrational number.\n(a) $\\sqrt[5]{32}$\n(b) $0.123\\,123$\n(c) $\\dfrac{1.\\dot{2}0\\dot{5}}{3}$\n(d) $\\pi + 1$",
       "(a) Rational number  (b) Rational number  (c) Rational number  (d) Irrational number")
# Consolidation 2 (p015 = 7.14)
cb.add(K, N, 3, 15, "Consolidation 2 Q1", "short_answer",
       "Express the following surds in their simplest form.\n(a) $\\dfrac{\\sqrt{147}}{35}$\n(b) $6\\sqrt{\\dfrac{150}{135}}$",
       "(a) $\\dfrac{\\sqrt{3}}{5}$  (b) $2\\sqrt{10}$")
cb.add(K, N, 4, 15, "Consolidation 2 Q2", "short_answer",
       "Rationalize the denominators of the following expressions.\n(a) $-\\sqrt{\\dfrac{196}{3}}$\n(b) $\\dfrac{1}{2}\\sqrt{\\dfrac{32}{56}}$",
       "(a) $-\\dfrac{14\\sqrt{3}}{3}$  (b) $\\dfrac{\\sqrt{7}}{7}$")
cb.add(K, N, 5, 15, "Consolidation 2 Q3", "short_answer",
       "Let $x > 0$. Simplify $\\dfrac{5x^3}{\\sqrt{10x^4}}$ and rationalize the denominator of the result.",
       "$\\dfrac{\\sqrt{10}x}{2}$")
# Consolidation 3 (p022 = 7.21)
cb.add(K, N, 6, 22, "Consolidation 3 Q1", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{48} + \\sqrt{27}$\n(b) $\\sqrt{112} - \\sqrt{63}$\n(c) $\\sqrt{24} + \\sqrt{54} - \\sqrt{150}$\n(d) $\\sqrt{75} - 2\\sqrt{48} + \\dfrac{5\\sqrt{3}}{3}$",
       "(a) $7\\sqrt{3}$  (b) $\\sqrt{7}$  (c) $0$  (d) $-\\dfrac{4\\sqrt{3}}{3}$")
cb.add(K, N, 7, 22, "Consolidation 3 Q2", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{10} \\times \\sqrt{45}$\n(b) $\\sqrt{90} \\div \\sqrt{12}$\n(c) $\\dfrac{3\\sqrt{18} \\times \\sqrt{50}}{\\sqrt{45}}$\n(d) $\\dfrac{4\\sqrt{3}}{\\sqrt{18}} \\times \\sqrt{108}$",
       "(a) $15\\sqrt{2}$  (b) $\\dfrac{\\sqrt{30}}{2}$  (c) $6\\sqrt{5}$  (d) $12\\sqrt{2}$")
cb.add(K, N, 8, 22, "Consolidation 3 Q3", "short_answer",
       "Simplify $(3\\sqrt{2} + \\sqrt{3})(3\\sqrt{2} - \\sqrt{3})$.",
       "$15$")
cb.add(K, N, 9, 22, "Consolidation 3 Q4", "short_answer",
       "Simplify $\\dfrac{2}{\\sqrt{5}} - \\dfrac{3}{\\sqrt{20}}$ and rationalize the denominator of the result.",
       "$\\dfrac{\\sqrt{5}}{10}$")
cb.add(K, N, 10, 22, "Consolidation 3 Q5", "short_answer",
       "Let $x > 0$.\n(a) Prove that $\\dfrac{x}{\\sqrt{16x}} = \\dfrac{\\sqrt{x}}{4}$.\n(b) Hence, simplify $\\dfrac{x}{\\sqrt{16x}} - \\sqrt{x}$.",
       "(a) Proof: $\\dfrac{x}{\\sqrt{16x}} = \\dfrac{x}{4\\sqrt{x}} = \\dfrac{\\sqrt{x}}{4}$.  (b) $-\\dfrac{3\\sqrt{x}}{4}$")

# ==================== 01.06 Exercise 7.1 (1 - 10) ====================
N = "01.06 Exercise 7.1"
K = "ex7_1"
cb.add(K, N, 1, 9, "Ex 7.1 Q1", "short_answer",
       "Determine whether each of the following numbers is a rational number or an irrational number.\n(a) $\\sqrt{13}$\n(b) $3.1\\dot{4}$\n(c) $4.7878$\n(d) $\\dfrac{\\pi}{3}$",
       "(a) Irrational number  (b) Rational number  (c) Rational number  (d) Irrational number")
cb.add(K, N, 2, 9, "Ex 7.1 Q2", "short_answer",
       "Express the following numbers in the form $\\dfrac{x}{y}$, where $\\dfrac{x}{y}$ is a fraction in its lowest terms.\n(a) $7$\n(b) $-5$\n(c) $\\sqrt{3^2}$\n(d) $\\sqrt{36}$",
       "(a) $\\dfrac{7}{1}$  (b) $-\\dfrac{5}{1}$  (c) $\\dfrac{3}{1}$  (d) $\\dfrac{6}{1}$")
cb.add(K, N, 3, 9, "Ex 7.1 Q3", "short_answer",
       "Express the following numbers in the form $\\dfrac{x}{y}$, where $\\dfrac{x}{y}$ is a fraction in its lowest terms.\n(a) $12.3$\n(b) $-0.06$\n(c) $1.234$\n(d) $-\\sqrt{1.44}$",
       "(a) $\\dfrac{123}{10}$  (b) $-\\dfrac{3}{50}$  (c) $\\dfrac{617}{500}$  (d) $-\\dfrac{6}{5}$")
cb.add(K, N, 4, 9, "Ex 7.1 Q4", "short_answer",
       "Express the following numbers in the form $\\dfrac{x}{y}$, where $\\dfrac{x}{y}$ is a fraction in its lowest terms.\n(a) $3\\dfrac{7}{9}$\n(b) $\\dfrac{2.1}{0.35}$\n(c) $3.2\\%$\n(d) $-0.5\\%$",
       "(a) $\\dfrac{34}{9}$  (b) $\\dfrac{6}{1}$  (c) $\\dfrac{4}{125}$  (d) $-\\dfrac{1}{200}$")
cb.add(K, N, 5, 9, "Ex 7.1 Q5", "short_answer",
       "Match $-\\dfrac{18}{5}$, $\\dfrac{10}{3}$, $-\\sqrt{7}$ and $\\dfrac{\\sqrt{5}}{3}$ with the letters on the given number line.",
       "$A = -\\dfrac{18}{5}$, $B = -\\sqrt{7}$, $C = \\dfrac{\\sqrt{5}}{3}$, $D = \\dfrac{10}{3}$",
       figure="fig_ex71_5.png")
cb.add(K, N, 6, 9, "Ex 7.1 Q6", "short_answer",
       "Determine whether the value of each of the following is a rational number or an irrational number.\n(a) $\\sqrt{(-6)^2}$\n(b) $\\sqrt{440\\%}$\n(c) $-\\sqrt{\\dfrac{50}{5}}$\n(d) $\\sqrt{17 + 19}$",
       "(a) Rational number  (b) Irrational number  (c) Irrational number  (d) Rational number")
cb.add(K, N, 7, 9, "Ex 7.1 Q7", "short_answer",
       "Determine whether the value of each of the following is a rational number or an irrational number.\n(a) $\\dfrac{2}{\\sqrt{9}} + 0.\\dot{1}$\n(b) $\\sqrt{2} - 2$\n(c) $\\sqrt{10} \\times 0.\\dot{5}$\n(d) $\\dfrac{12}{\\sqrt{49}}$",
       "(a) Rational number  (b) Irrational number  (c) Irrational number  (d) Rational number")
cb.add(K, N, 8, 9, "Ex 7.1 Q8", "short_answer",
       "Determine whether the value of each of the following is a rational number or an irrational number.\n(a) $0.4444 + \\dfrac{1}{2}$\n(b) $\\dfrac{1}{3.\\dot{7}}$\n(c) $\\dfrac{0.\\dot{7}1\\dot{7}}{7}$\n(d) $\\pi - 4$",
       "(a) Rational number  (b) Rational number  (c) Rational number  (d) Irrational number")
cb.add(K, N, 9, 9, "Ex 7.1 Q9", "short_answer",
       "Determine whether the value of each of the following is a rational number or an irrational number.\n(a) $0.2\\dot{5} + \\dfrac{1}{\\sqrt{16}}$\n(b) $\\dfrac{\\sqrt{13} + \\sqrt{9}}{2}$\n(c) $\\sqrt{8.2^2 - 8^2}$\n(d) $\\pi - \\dfrac{5\\pi}{2}$",
       "(a) Rational number  (b) Irrational number  (c) Rational number  (d) Irrational number")
cb.add(K, N, 10, 9, "Ex 7.1 Q10", "short_answer",
       "Let $n$ be a positive integer larger than $1$. Find a possible value of $n$ such that the value of $\\sqrt{1 + 2 + 3 + \\cdots + n}$ is a rational number.",
       "$8$ (or other reasonable answers)")

# ==================== 01.07 Exercise 7.2 (1 - 22) ====================
N = "01.07 Exercise 7.2"
K = "ex7_2"
cb.add(K, N, 1, 16, "Ex 7.2 Q1", "short_answer",
       "Determine whether the following surds are in their simplest form.\n(a) $\\sqrt{7}$\n(b) $\\sqrt{18}$\n(c) $3\\sqrt{40}$\n(d) $\\dfrac{\\sqrt{15}}{3}$",
       "(a) Yes  (b) No  (c) No  (d) Yes")
cb.add(K, N, 2, 16, "Ex 7.2 Q2", "short_answer",
       "Rationalize the denominators of the following expressions.\n(a) $\\dfrac{1}{\\sqrt{6}}$\n(b) $-\\dfrac{1}{\\sqrt{11}}$",
       "(a) $\\dfrac{\\sqrt{6}}{6}$  (b) $-\\dfrac{\\sqrt{11}}{11}$")
cb.add(K, N, 3, 16, "Ex 7.2 Q3", "short_answer",
       "Evaluate the following expressions without using a calculator.\n(a) $\\sqrt{225}$\n(b) $\\sqrt{441}$",
       "(a) $15$  (b) $21$")
cb.add(K, N, 4, 16, "Ex 7.2 Q4", "short_answer",
       "Evaluate the following expressions without using a calculator.\n(a) $\\sqrt{\\dfrac{32}{162}}$\n(b) $\\sqrt{\\dfrac{108}{75}}$",
       "(a) $\\dfrac{4}{9}$  (b) $\\dfrac{6}{5}$")
cb.add(K, N, 5, 16, "Ex 7.2 Q5", "short_answer",
       "Evaluate the following expressions without using a calculator.\n(a) $\\sqrt{1.96}$\n(b) $\\sqrt{6.25}$",
       "(a) $1.4$  (b) $2.5$")
cb.add(K, N, 6, 16, "Ex 7.2 Q6", "short_answer",
       "Express the following surds in their simplest form.\n(a) $\\sqrt{20}$\n(b) $\\sqrt{44}$\n(c) $-\\sqrt{50}$",
       "(a) $2\\sqrt{5}$  (b) $2\\sqrt{11}$  (c) $-5\\sqrt{2}$")
cb.add(K, N, 7, 16, "Ex 7.2 Q7", "short_answer",
       "Express the following surds in their simplest form.\n(a) $\\sqrt{126}$\n(b) $\\sqrt{160}$\n(c) $-\\sqrt{375}$",
       "(a) $3\\sqrt{14}$  (b) $4\\sqrt{10}$  (c) $-5\\sqrt{15}$")
cb.add(K, N, 8, 16, "Ex 7.2 Q8", "short_answer",
       "Express the following surds in their simplest form.\n(a) $\\sqrt{\\dfrac{8}{25}}$\n(b) $\\sqrt{\\dfrac{147}{4}}$\n(c) $-\\sqrt{\\dfrac{90}{121}}$",
       "(a) $\\dfrac{2\\sqrt{2}}{5}$  (b) $\\dfrac{7\\sqrt{3}}{2}$  (c) $-\\dfrac{3\\sqrt{10}}{11}$")
cb.add(K, N, 9, 16, "Ex 7.2 Q9", "short_answer",
       "Express the following surds in their simplest form.\n(a) $\\sqrt{1\\dfrac{23}{49}}$\n(b) $\\sqrt{1\\dfrac{23}{25}}$\n(c) $-\\sqrt{3\\dfrac{15}{16}}$",
       "(a) $\\dfrac{6\\sqrt{2}}{7}$  (b) $\\dfrac{4\\sqrt{3}}{5}$  (c) $-\\dfrac{3\\sqrt{7}}{4}$")
cb.add(K, N, 10, 16, "Ex 7.2 Q10", "short_answer",
       "Rationalize the denominators of the following expressions.\n(a) $\\dfrac{30}{\\sqrt{6}}$\n(b) $\\dfrac{-55}{\\sqrt{10}}$",
       "(a) $5\\sqrt{6}$  (b) $-\\dfrac{11\\sqrt{10}}{2}$")
cb.add(K, N, 11, 16, "Ex 7.2 Q11", "short_answer",
       "Rationalize the denominators of the following expressions.\n(a) $\\dfrac{1}{7\\sqrt{5}}$\n(b) $\\dfrac{1}{-4\\sqrt{2}}$",
       "(a) $\\dfrac{\\sqrt{5}}{35}$  (b) $-\\dfrac{\\sqrt{2}}{8}$")
cb.add(K, N, 12, 16, "Ex 7.2 Q12", "short_answer",
       "(a) Rationalize the denominator of $\\dfrac{1}{\\sqrt{7}}$.\n(b) It is given that $\\sqrt{7} \\approx 2.6458$. Without using a calculator, estimate the value of $\\dfrac{1}{\\sqrt{7}}$. (Give the answer correct to 3 significant figures.)",
       "(a) $\\dfrac{\\sqrt{7}}{7}$  (b) $0.378$")
cb.add(K, N, 13, 17, "Ex 7.2 Q13", "short_answer",
       "(a) Rationalize the denominator of $\\dfrac{6}{\\sqrt{3}}$.\n(b) It is given that $\\sqrt{3} \\approx 1.7321$. Without using a calculator, estimate the value of $\\dfrac{6}{\\sqrt{3}}$. (Give the answer correct to 3 significant figures.)",
       "(a) $2\\sqrt{3}$  (b) $3.46$")
cb.add(K, N, 14, 17, "Ex 7.2 Q14", "short_answer",
       "Evaluate the following expressions without using a calculator.\n(a) $\\sqrt{1225}$\n(b) $\\sqrt{0.0625}$",
       "(a) $35$  (b) $0.25$")
cb.add(K, N, 15, 17, "Ex 7.2 Q15", "short_answer",
       "Evaluate the following expressions without using a calculator.\n(a) $\\sqrt{\\dfrac{2.5}{25.6}}$\n(b) $-\\sqrt{\\dfrac{1.96}{0.16}}$",
       "(a) $\\dfrac{5}{16}$  (b) $-\\dfrac{7}{2}$")
cb.add(K, N, 16, 17, "Ex 7.2 Q16", "short_answer",
       "Express the following surds in their simplest form.\n(a) $\\sqrt{1200}$\n(b) $\\sqrt{\\dfrac{8.8}{4.9}}$\n(c) $\\sqrt{15\\dfrac{3}{16}}$",
       "(a) $20\\sqrt{3}$  (b) $\\dfrac{2\\sqrt{22}}{7}$  (c) $\\dfrac{9\\sqrt{3}}{4}$")
cb.add(K, N, 17, 17, "Ex 7.2 Q17", "short_answer",
       "(a) Express $720$ as the product of its prime factors in index notation.\n(b) If $x = \\sqrt{5}$, express $\\sqrt{720}$ in terms of $x$.",
       "(a) $2^4 \\times 3^2 \\times 5$  (b) $12x$")
cb.add(K, N, 18, 17, "Ex 7.2 Q18", "short_answer",
       "Let $x > 0$. Simplify the following expressions.\n(a) $\\sqrt{49x^2}$\n(b) $\\sqrt{48x^5}$",
       "(a) $7x$  (b) $4x^2\\sqrt{3x}$")
cb.add(K, N, 19, 17, "Ex 7.2 Q19", "short_answer",
       "Let $x > 0$. Simplify the following expressions.\n(a) $\\sqrt{\\dfrac{90}{x^6}}$\n(b) $\\sqrt{\\dfrac{120}{5x^6}}$",
       "(a) $\\dfrac{3\\sqrt{10}}{x^3}$  (b) $\\dfrac{2\\sqrt{6}}{x^3}$")
cb.add(K, N, 20, 17, "Ex 7.2 Q20", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results.\n(a) $\\sqrt{\\dfrac{49}{10}}$\n(b) $\\sqrt{5\\dfrac{1}{7}}$",
       "(a) $\\dfrac{7\\sqrt{10}}{10}$  (b) $\\dfrac{6\\sqrt{7}}{7}$")
cb.add(K, N, 21, 17, "Ex 7.2 Q21", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results.\n(a) $\\sqrt{\\dfrac{36}{52}}$\n(b) $6\\sqrt{\\dfrac{99}{110}}$",
       "(a) $\\dfrac{3\\sqrt{13}}{13}$  (b) $\\dfrac{9\\sqrt{10}}{5}$")
cb.add(K, N, 22, 17, "Ex 7.2 Q22", "short_answer",
       "(a) Express $5040$ as the product of its prime factors in index notation.\n(b) If $x = \\sqrt{5}$ and $y = \\sqrt{7}$, express $\\dfrac{9}{\\sqrt{5040}}$ in terms of $x$ and $y$.",
       "(a) $2^4 \\times 3^2 \\times 5 \\times 7$  (b) $\\dfrac{3}{4xy}$ (or $\\dfrac{3xy}{140}$)")

# ==================== 01.08 Exercise 7.3 (1 - 23) ====================
N = "01.08 Exercise 7.3"
K = "ex7_3"
cb.add(K, N, 1, 23, "Ex 7.3 Q1", "short_answer",
       "Determine whether each of the following pairs of surds are like surds or unlike surds.\n(a) $4\\sqrt{5}, \\dfrac{\\sqrt{5}}{3}$\n(b) $\\sqrt{3}, \\sqrt{15}$\n(c) $\\sqrt{27}, -\\sqrt{147}$\n(d) $\\sqrt{200}, \\sqrt{1000}$",
       "(a) Like surds  (b) Unlike surds  (c) Like surds  (d) Unlike surds")
cb.add(K, N, 2, 23, "Ex 7.3 Q2", "short_answer",
       "Determine whether each of the following is true or false.\n(a) $\\sqrt{12} + \\sqrt{13} = \\sqrt{25}$\n(b) $\\sqrt{8} \\times \\sqrt{9} = 2\\sqrt{18}$",
       "(a) False  (b) True")
cb.add(K, N, 3, 23, "Ex 7.3 Q3", "short_answer",
       "Simplify the following expressions.\n(a) $2\\sqrt{2} + 5\\sqrt{2}$\n(b) $11\\sqrt{3} - 7\\sqrt{3}$",
       "(a) $7\\sqrt{2}$  (b) $4\\sqrt{3}$")
cb.add(K, N, 4, 23, "Ex 7.3 Q4", "short_answer",
       "Simplify the following expressions.\n(a) $-\\sqrt{15} - 2\\sqrt{7} + 4\\sqrt{15}$\n(b) $-3\\sqrt{10} + 4\\sqrt{5} - 8\\sqrt{10}$",
       "(a) $3\\sqrt{15} - 2\\sqrt{7}$  (b) $4\\sqrt{5} - 11\\sqrt{10}$")
cb.add(K, N, 5, 23, "Ex 7.3 Q5", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{12} + 5\\sqrt{3}$\n(b) $11\\sqrt{2} - \\sqrt{200}$",
       "(a) $7\\sqrt{3}$  (b) $\\sqrt{2}$")
cb.add(K, N, 6, 23, "Ex 7.3 Q6", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{147} + \\sqrt{48}$\n(b) $\\sqrt{32} - \\sqrt{72}$",
       "(a) $11\\sqrt{3}$  (b) $-2\\sqrt{2}$")
cb.add(K, N, 7, 23, "Ex 7.3 Q7", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{6} \\times \\sqrt{4}$\n(b) $3\\sqrt{3} \\times \\sqrt{32}$",
       "(a) $2\\sqrt{6}$  (b) $12\\sqrt{6}$")
cb.add(K, N, 8, 23, "Ex 7.3 Q8", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{27} \\times \\sqrt{42}$\n(b) $(-7\\sqrt{20}) \\times 3\\sqrt{35}$",
       "(a) $9\\sqrt{14}$  (b) $-210\\sqrt{7}$")
cb.add(K, N, 9, 23, "Ex 7.3 Q9", "short_answer",
       "Simplify the following expressions.\n(a) $\\dfrac{\\sqrt{6}}{\\sqrt{50}}$\n(b) $\\dfrac{\\sqrt{60}}{6\\sqrt{5}}$",
       "(a) $\\dfrac{\\sqrt{3}}{5}$  (b) $\\dfrac{\\sqrt{3}}{3}$")
cb.add(K, N, 10, 23, "Ex 7.3 Q10", "short_answer",
       "Simplify the following expressions.\n(a) $\\dfrac{\\sqrt{200}}{2\\sqrt{10}}$\n(b) $\\dfrac{7\\sqrt{48}}{6\\sqrt{147}}$",
       "(a) $\\sqrt{5}$  (b) $\\dfrac{2}{3}$")
cb.add(K, N, 11, 23, "Ex 7.3 Q11", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{28} + \\sqrt{112} + \\sqrt{7}$\n(b) $\\sqrt{5} - 2\\sqrt{45} - 3\\sqrt{20}$",
       "(a) $7\\sqrt{7}$  (b) $-11\\sqrt{5}$")
cb.add(K, N, 12, 23, "Ex 7.3 Q12", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{8} - \\sqrt{40} + \\sqrt{98}$\n(b) $2\\sqrt{243} + 3\\sqrt{27} - 5\\sqrt{45}$",
       "(a) $9\\sqrt{2} - 2\\sqrt{10}$  (b) $27\\sqrt{3} - 15\\sqrt{5}$")
cb.add(K, N, 13, 24, "Ex 7.3 Q13", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{10} \\times \\sqrt{30} \\times \\sqrt{75}$\n(b) $-\\sqrt{0.8} \\times \\sqrt{4} \\times \\sqrt{50}$",
       "(a) $150$  (b) $-4\\sqrt{10}$")
cb.add(K, N, 14, 24, "Ex 7.3 Q14", "short_answer",
       "Simplify the following expressions.\n(a) $\\dfrac{\\sqrt{27} \\times 3\\sqrt{15}}{9\\sqrt{48}}$\n(b) $\\dfrac{2\\sqrt{28} \\times 5\\sqrt{12}}{4\\sqrt{75}}$",
       "(a) $\\dfrac{\\sqrt{15}}{4}$  (b) $2\\sqrt{7}$")
cb.add(K, N, 15, 24, "Ex 7.3 Q15", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results if necessary.\n(a) $\\dfrac{3\\sqrt{14} \\times 2\\sqrt{15}}{\\sqrt{42}}$\n(b) $\\dfrac{-\\sqrt{8} \\times 2\\sqrt{162}}{6\\sqrt{24}}$",
       "(a) $6\\sqrt{5}$  (b) $-\\sqrt{6}$")
cb.add(K, N, 16, 24, "Ex 7.3 Q16", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results if necessary.\n(a) $\\sqrt{5} + \\dfrac{3}{\\sqrt{20}}$\n(b) $\\dfrac{20}{\\sqrt{150}} - \\sqrt{24}$",
       "(a) $\\dfrac{13\\sqrt{5}}{10}$  (b) $-\\dfrac{4\\sqrt{6}}{3}$")
cb.add(K, N, 17, 24, "Ex 7.3 Q17", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results if necessary.\n(a) $\\dfrac{2}{\\sqrt{3}} + \\dfrac{\\sqrt{3}}{7}$\n(b) $\\dfrac{1}{2\\sqrt{20}} + \\dfrac{\\sqrt{45}}{3}$",
       "(a) $\\dfrac{17\\sqrt{3}}{21}$  (b) $\\dfrac{21\\sqrt{5}}{20}$")
cb.add(K, N, 18, 24, "Ex 7.3 Q18", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results if necessary.\n(a) $(3\\sqrt{6} - \\sqrt{10})^2$\n(b) $(\\sqrt{3} - 5\\sqrt{2})(5\\sqrt{2} + \\sqrt{3})$",
       "(a) $64 - 12\\sqrt{15}$  (b) $-47$")
cb.add(K, N, 19, 24, "Ex 7.3 Q19", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results if necessary.\n(a) $\\sqrt{3}(\\sqrt{3} - \\sqrt{6} + \\sqrt{24})$\n(b) $(\\sqrt{8} + 3\\sqrt{5})(2\\sqrt{8} + \\sqrt{5})$",
       "(a) $3 + 3\\sqrt{2}$  (b) $31 + 14\\sqrt{10}$")
cb.add(K, N, 20, 24, "Ex 7.3 Q20", "short_answer",
       "Let $x > 0$. Simplify the following expressions.\n(a) $\\sqrt{64x} + \\sqrt{144x} - 4\\sqrt{9x}$\n(b) $2\\sqrt{54x^2} - 3\\sqrt{150x^2} + \\sqrt{96x^2}$",
       "(a) $8\\sqrt{x}$  (b) $-5\\sqrt{6}x$")
cb.add(K, N, 21, 24, "Ex 7.3 Q21", "short_answer",
       "In the figure, square $CFED$ is cut away from the square paper $ABGH$. If the areas of $ABGH$ and $CFED$ are $50\\text{ cm}^2$ and $18\\text{ cm}^2$ respectively, find the perimeter of the paper left. (Leave the answer in surd form.)",
       "$26\\sqrt{2}\\text{ cm}$",
       figure="fig_ex73_21.png")
cb.add(K, N, 22, 24, "Ex 7.3 Q22", "short_answer",
       "(a) Expand $\\left(a + \\dfrac{6}{b}\\right)^2$.\n(b) Hence, simplify $\\left(\\sqrt{2} + \\dfrac{6}{\\sqrt{3}}\\right)^2$ and rationalize the denominator of the result.",
       "(a) $a^2 + \\dfrac{12a}{b} + \\dfrac{36}{b^2}$  (b) $14 + 4\\sqrt{6}$")
cb.add(K, N, 23, 24, "Ex 7.3 Q23", "short_answer",
       "(a) Simplify $(2 + \\sqrt{3})(2 - \\sqrt{3})$.\n(b) If $x = 2 + \\sqrt{3}$, find the value of $x - \\dfrac{1}{x}$. (Leave the answer in surd form.)",
       "(a) $1$  (b) $2\\sqrt{3}$")

# ==================== 01.09 Chapter Quiz (1 - 8) ====================
N = "01.09 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 25, "Chapter Quiz Q1", "single_choice",
       "Determine whether the following is true or false.\nLike surds must be in their simplest forms.",
       "False",
       options=["True", "False"],
       correct=2)
cb.add(K, N, 2, 25, "Chapter Quiz Q2", "single_choice",
       "Determine whether the following is true or false.\n$\\sqrt{4\\dfrac{1}{9}} = \\sqrt{4} \\times \\sqrt{\\dfrac{1}{9}}$",
       "False",
       options=["True", "False"],
       correct=2)
cb.add(K, N, 3, 25, "Chapter Quiz Q3", "single_choice",
       "Which of the following are true?\nI. $\\sqrt{0.004}$ is a surd.\nII. $\\sqrt{3^2 + 4^2}$ is a rational number.\nIII. $3.\\dot{1}41\\,5\\dot{9}$ is an irrational number.",
       "A",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=1)
cb.add(K, N, 4, 25, "Chapter Quiz Q4", "single_choice",
       "$\\dfrac{2}{\\sqrt{3}} =$",
       "D",
       options=["$\\dfrac{2}{3}$.", "$\\dfrac{\\sqrt{2}}{3}$.", "$\\dfrac{\\sqrt{6}}{3}$.", "$\\dfrac{2\\sqrt{3}}{3}$."],
       correct=4)
cb.add(K, N, 5, 25, "Chapter Quiz Q5", "single_choice",
       "Let $x > 0$. Which of the following must be true?",
       "B",
       options=[
           "$\\sqrt{x} + 2\\sqrt{4x} = 3\\sqrt{5x}$",
           "$\\sqrt{169x} - \\sqrt{144x} = \\sqrt{x}$",
           "$\\sqrt{4x} \\times \\sqrt{9x} = 6\\sqrt{x}$",
           "$\\dfrac{\\sqrt{x}}{3} \\div \\dfrac{x}{\\sqrt{6}} = \\dfrac{1}{\\sqrt{2x}}$",
       ],
       correct=2)
cb.add(K, N, 6, 25, "Chapter Quiz Q6", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{90} \\times \\sqrt{400}$\n(b) $\\dfrac{\\sqrt{4320}}{\\sqrt{45}}$",
       "(a) $60\\sqrt{10}$  (b) $4\\sqrt{6}$")
cb.add(K, N, 7, 25, "Chapter Quiz Q7", "short_answer",
       "Simplify the following expressions and rationalize the denominators of the results if necessary.\n(a) $\\sqrt{5}(\\sqrt{7} + \\sqrt{5}) - \\sqrt{140}$\n(b) $\\dfrac{12}{\\sqrt{3}} - \\sqrt{243}$",
       "(a) $5 - \\sqrt{35}$  (b) $-5\\sqrt{3}$")
cb.add(K, N, 8, 25, "Chapter Quiz Q8", "short_answer",
       "In the figure, pentagon $ABCDE$ is formed by cutting $\\triangle CDE$ from square $ABCE$. It is given that $CD = DE$, $\\angle CDE = 90^\\circ$ and the area of $ABCE$ is $80\\text{ cm}^2$.\n(a) Find $CD$.\n(b) Find the perimeter of $ABCDE$.\n(Leave the answers in the simplest surd form.)",
       "(a) $2\\sqrt{10}\\text{ cm}$  (b) $(12\\sqrt{5} + 4\\sqrt{10})\\text{ cm}$",
       figure="fig_quiz_8.png")

# ==================== 01.10 Revision Exercise 7 (1 - 61) ====================
N = "01.10 Revision Exercise 7"
K = "rev7"
cb.add(K, N, 1, 26, "Rev 7 Q1", "short_answer",
       "Consider the following numbers: $\\sqrt{32}$, $4\\dfrac{8}{11}$, $5.\\dot{6}0\\dot{7}$, $-\\sqrt{\\dfrac{147}{3}}$, $\\sqrt{\\pi^2}$.\n(a) Which of the above numbers are rational numbers?\n(b) Which of the above numbers are irrational numbers?",
       "(a) $4\\dfrac{8}{11}, 5.\\dot{6}0\\dot{7}, -\\sqrt{\\dfrac{147}{3}}$  (b) $\\sqrt{32}, \\sqrt{\\pi^2}$")
cb.add(K, N, 2, 26, "Rev 7 Q2", "short_answer",
       "Match $-\\dfrac{\\sqrt{2}}{2}$, $-\\dfrac{10}{7}$, $-\\dfrac{5}{12}$ and $-\\sqrt{3}$ with the letters on the given number line.",
       "$A = -\\sqrt{3}$, $B = -\\dfrac{10}{7}$, $C = -\\dfrac{\\sqrt{2}}{2}$, $D = -\\dfrac{5}{12}$",
       figure="fig_rev7_2.png")
cb.add(K, N, 3, 26, "Rev 7 Q3", "short_answer",
       "Evaluate the following expressions without using a calculator.\n(a) $\\sqrt{576}$\n(b) $\\sqrt{0.0144}$\n(c) $\\sqrt{\\dfrac{3.6}{16.9}}$\n(d) $\\sqrt{3\\dfrac{46}{81}}$",
       "(a) $24$  (b) $0.12$  (c) $\\dfrac{6}{13}$  (d) $\\dfrac{17}{9}$")
cb.add(K, N, 4, 26, "Rev 7 Q4", "short_answer",
       "Express $\\sqrt{96}$ in its simplest form.",
       "$4\\sqrt{6}$")
cb.add(K, N, 5, 26, "Rev 7 Q5", "short_answer",
       "Express $-\\sqrt{288}$ in its simplest form.",
       "$-12\\sqrt{2}$")
cb.add(K, N, 6, 26, "Rev 7 Q6", "short_answer",
       "Express $\\sqrt{512}$ in its simplest form.",
       "$16\\sqrt{2}$")
cb.add(K, N, 7, 26, "Rev 7 Q7", "short_answer",
       "Express $\\dfrac{\\sqrt{20}}{\\sqrt{9}}$ in its simplest form.",
       "$\\dfrac{2\\sqrt{5}}{3}$")
cb.add(K, N, 8, 26, "Rev 7 Q8", "short_answer",
       "Express $-\\sqrt{\\dfrac{63}{121}}$ in its simplest form.",
       "$-\\dfrac{3\\sqrt{7}}{11}$")
cb.add(K, N, 9, 26, "Rev 7 Q9", "short_answer",
       "Express $\\sqrt{1.71}$ in its simplest form.",
       "$\\dfrac{3\\sqrt{19}}{10}$")
cb.add(K, N, 10, 26, "Rev 7 Q10", "short_answer",
       "Express $\\sqrt{\\dfrac{5.2}{8.1}}$ in its simplest form.",
       "$\\dfrac{2\\sqrt{13}}{9}$")
cb.add(K, N, 11, 26, "Rev 7 Q11", "short_answer",
       "Express $\\sqrt{15\\dfrac{21}{25}}$ in its simplest form.",
       "$\\dfrac{6\\sqrt{11}}{5}$")
cb.add(K, N, 12, 26, "Rev 7 Q12", "short_answer",
       "Rationalize the denominators of the following expressions.\n(a) $-\\dfrac{8}{\\sqrt{3}}$\n(b) $\\dfrac{12}{\\sqrt{15}}$\n(c) $\\sqrt{\\dfrac{36}{99}}$\n(d) $\\sqrt{1\\dfrac{1}{48}}$",
       "(a) $-\\dfrac{8\\sqrt{3}}{3}$  (b) $\\dfrac{4\\sqrt{15}}{5}$  (c) $\\dfrac{2\\sqrt{11}}{11}$  (d) $\\dfrac{7\\sqrt{3}}{12}$")
cb.add(K, N, 13, 26, "Rev 7 Q13", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{175} - 2\\sqrt{7}$\n(b) $\\sqrt{75} - \\sqrt{12}$\n(c) $5\\sqrt{2} - \\sqrt{20} + 5\\sqrt{5}$\n(d) $3\\sqrt{98} + 2\\sqrt{6} - 4\\sqrt{32}$",
       "(a) $3\\sqrt{7}$  (b) $3\\sqrt{3}$  (c) $5\\sqrt{2} + 3\\sqrt{5}$  (d) $5\\sqrt{2} + 2\\sqrt{6}$")
cb.add(K, N, 14, 26, "Rev 7 Q14", "short_answer",
       "Simplify the following expressions.\n(a) $2\\sqrt{2} + \\dfrac{\\sqrt{50}}{15}$\n(b) $\\dfrac{\\sqrt{63}}{6} - \\dfrac{2\\sqrt{175}}{15}$\n(c) $\\dfrac{2\\sqrt{125}}{3} + \\dfrac{5\\sqrt{80}}{12}$\n(d) $\\dfrac{3\\sqrt{2}}{2} + \\dfrac{\\sqrt{75}}{5} - \\dfrac{\\sqrt{50}}{10}$",
       "(a) $\\dfrac{7\\sqrt{2}}{3}$  (b) $-\\dfrac{\\sqrt{7}}{6}$  (c) $5\\sqrt{5}$  (d) $\\sqrt{2} + \\sqrt{3}$")
cb.add(K, N, 15, 26, "Rev 7 Q15", "short_answer",
       "Simplify the following expressions.\n(a) $\\sqrt{12} \\times \\sqrt{27}$\n(b) $4\\sqrt{5} \\times \\sqrt{10}$\n(c) $-\\sqrt{20} \\times \\sqrt{30}$\n(d) $(-2\\sqrt{24}) \\times (-5\\sqrt{75})$",
       "(a) $18$  (b) $20\\sqrt{2}$  (c) $-10\\sqrt{6}$  (d) $300\\sqrt{2}$")
cb.add(K, N, 16, 26, "Rev 7 Q16", "short_answer",
       "Simplify the following expressions.\n(a) $-\\dfrac{\\sqrt{91}}{\\sqrt{13}}$\n(b) $\\dfrac{-\\sqrt{126}}{2\\sqrt{7}}$\n(c) $\\dfrac{1}{\\sqrt{8}} \\div \\dfrac{1}{\\sqrt{32}}$\n(d) $\\sqrt{2\\dfrac{2}{5}} \\div \\sqrt{1\\dfrac{1}{15}}$",
       "(a) $-\\sqrt{7}$  (b) $-\\dfrac{3\\sqrt{2}}{2}$  (c) $2$  (d) $\\dfrac{3}{2}$")
cb.add(K, N, 17, 27, "Rev 7 Q17", "short_answer",
       "Determine whether the value of each of the following is a rational number or an irrational number.\n(a) $\\sqrt{4^3}$\n(b) $3.\\dot{1}41\\,5\\dot{9} - \\pi$\n(c) $2 - \\sqrt{\\dfrac{9}{16}}$\n(d) $\\dfrac{\\sqrt{7} + 4}{3}$",
       "(a) Rational number  (b) Irrational number  (c) Rational number  (d) Irrational number")
cb.add(K, N, 18, 27, "Rev 7 Q18", "short_answer",
       "Rationalize the denominators of the following expressions.\n(a) $\\sqrt{\\dfrac{5}{6}}$\n(b) $-\\dfrac{\\sqrt{108}}{\\sqrt{28}}$\n(c) $\\dfrac{6\\sqrt{2}}{-\\sqrt{3}}$\n(d) $\\dfrac{25\\sqrt{60}}{12\\sqrt{5}}$",
       "(a) $\\dfrac{\\sqrt{30}}{6}$  (b) $-\\dfrac{3\\sqrt{21}}{7}$  (c) $-2\\sqrt{6}$  (d) $\\dfrac{25\\sqrt{3}}{6}$")
cb.add(K, N, 19, 27, "Rev 7 Q19", "short_answer",
       "Let $a = \\sqrt{2}$, $b = \\sqrt{3}$ and $c = \\sqrt{5}$. Express the following surds in terms of $a$, $b$ and $c$.\n(a) $\\sqrt{330}$\n(b) $\\sqrt{294} - \\sqrt{735}$\n(c) $\\dfrac{\\sqrt{490}}{\\sqrt{24}} \\times \\sqrt{72}$",
       "(a) $\\sqrt{11}abc$  (b) $7ab - 7bc$  (c) $7abc$")
cb.add(K, N, 20, 27, "Rev 7 Q20", "short_answer",
       "Simplify $5\\sqrt{8} + 3\\sqrt{32} - \\sqrt{200}$ and rationalize the denominator of the result if necessary.",
       "$12\\sqrt{2}$")
cb.add(K, N, 21, 27, "Rev 7 Q21", "short_answer",
       "Simplify $\\sqrt{180} + \\sqrt{45} - 2\\sqrt{125}$ and rationalize the denominator of the result if necessary.",
       "$-\\sqrt{5}$")
cb.add(K, N, 22, 27, "Rev 7 Q22", "short_answer",
       "Simplify $-2\\sqrt{28} + 2\\sqrt{343} - \\sqrt{112}$ and rationalize the denominator of the result if necessary.",
       "$6\\sqrt{7}$")
cb.add(K, N, 23, 27, "Rev 7 Q23", "short_answer",
       "Simplify $3\\sqrt{396} + \\sqrt{175} - 4\\sqrt{275}$ and rationalize the denominator of the result if necessary.",
       "$5\\sqrt{7} - 2\\sqrt{11}$")
cb.add(K, N, 24, 27, "Rev 7 Q24", "short_answer",
       "Simplify $7\\sqrt{5} - \\sqrt{20} - 5\\sqrt{6} + \\sqrt{45}$ and rationalize the denominator of the result if necessary.",
       "$8\\sqrt{5} - 5\\sqrt{6}$")
cb.add(K, N, 25, 27, "Rev 7 Q25", "short_answer",
       "Simplify $\\sqrt{28} + \\sqrt{243} - \\sqrt{63} + \\sqrt{48}$ and rationalize the denominator of the result if necessary.",
       "$13\\sqrt{3} - \\sqrt{7}$")
cb.add(K, N, 26, 27, "Rev 7 Q26", "short_answer",
       "Simplify $\\dfrac{\\sqrt{525}}{\\sqrt{24} \\times (-\\sqrt{14})}$ and rationalize the denominator of the result if necessary.",
       "$-\\dfrac{5}{4}$")
cb.add(K, N, 27, 27, "Rev 7 Q27", "short_answer",
       "Simplify $\\dfrac{3\\sqrt{54} \\times (-5\\sqrt{2})}{\\sqrt{150}}$ and rationalize the denominator of the result if necessary.",
       "$-9\\sqrt{2}$")
cb.add(K, N, 28, 27, "Rev 7 Q28", "short_answer",
       "Simplify $-\\dfrac{35\\sqrt{40}}{\\sqrt{70} \\times \\sqrt{56}}$ and rationalize the denominator of the result if necessary.",
       "$-\\dfrac{5\\sqrt{2}}{2}$")
cb.add(K, N, 29, 27, "Rev 7 Q29", "short_answer",
       "Simplify $(\\sqrt{180} - \\sqrt{40} + \\sqrt{80})3\\sqrt{5}$ and rationalize the denominator of the result if necessary.",
       "$150 - 30\\sqrt{2}$")
cb.add(K, N, 30, 27, "Rev 7 Q30", "short_answer",
       "Simplify $(5\\sqrt{2} + \\sqrt{10})^2$ and rationalize the denominator of the result if necessary.",
       "$60 + 20\\sqrt{5}$")
cb.add(K, N, 31, 27, "Rev 7 Q31", "short_answer",
       "Simplify $(3\\sqrt{7} - 2\\sqrt{5})(4\\sqrt{5} + \\sqrt{7})$ and rationalize the denominator of the result if necessary.",
       "$-19 + 10\\sqrt{35}$")
cb.add(K, N, 32, 27, "Rev 7 Q32", "short_answer",
       "Simplify $\\dfrac{\\sqrt{98} - 5\\sqrt{18}}{\\sqrt{2}}$ and rationalize the denominator of the result if necessary.",
       "$-8$")
cb.add(K, N, 33, 27, "Rev 7 Q33", "short_answer",
       "Simplify $\\dfrac{5\\sqrt{6}}{6} - \\dfrac{4}{\\sqrt{6}}$ and rationalize the denominator of the result if necessary.",
       "$\\dfrac{\\sqrt{6}}{6}$")
cb.add(K, N, 34, 27, "Rev 7 Q34", "short_answer",
       "Simplify $3\\sqrt{2}\\left(\\dfrac{5\\sqrt{7}}{14} - \\sqrt{\\dfrac{4}{7}}\\right)$ and rationalize the denominator of the result if necessary.",
       "$\\dfrac{3\\sqrt{14}}{14}$")
cb.add(K, N, 35, 27, "Rev 7 Q35", "short_answer",
       "Simplify $\\dfrac{\\sqrt{15} - \\sqrt{40} + 3\\sqrt{10}}{5\\sqrt{6}}$ and rationalize the denominator of the result if necessary.",
       "$\\dfrac{3\\sqrt{10} + 2\\sqrt{15}}{30}$")
cb.add(K, N, 36, 27, "Rev 7 Q36", "short_answer",
       "Simplify $\\sqrt{\\dfrac{1}{5}} - \\sqrt{\\dfrac{1}{45}} + \\sqrt{\\dfrac{1}{125}}$ and rationalize the denominator of the result if necessary.",
       "$\\dfrac{13\\sqrt{5}}{75}$")
cb.add(K, N, 37, 27, "Rev 7 Q37", "short_answer",
       "Simplify $2\\sqrt{\\dfrac{1}{96}} - 4\\sqrt{\\dfrac{1}{54}} + 3\\sqrt{\\dfrac{49}{216}}$ and rationalize the denominator of the result if necessary.",
       "$\\dfrac{4\\sqrt{6}}{9}$")
cb.add(K, N, 38, 27, "Rev 7 Q38", "short_answer",
       "Let $x > 0$. Simplify $\\sqrt{242x} - \\sqrt{98x} + 5\\sqrt{2x}$ and rationalize the denominator of the result if necessary.",
       "$9\\sqrt{2x}$")
cb.add(K, N, 39, 27, "Rev 7 Q39", "short_answer",
       "Let $x > 0$. Simplify $\\dfrac{\\sqrt{6x} \\times \\sqrt{10x^2}}{4\\sqrt{15x}}$ and rationalize the denominator of the result if necessary.",
       "$\\dfrac{x}{2}$")
cb.add(K, N, 40, 27, "Rev 7 Q40", "short_answer",
       "Let $x > 0$. Simplify $\\dfrac{x^3}{\\sqrt{18x^2}} - \\dfrac{\\sqrt{2x^4}}{3}$ and rationalize the denominator of the result if necessary.",
       "$-\\dfrac{\\sqrt{2}x^2}{6}$")
cb.add(K, N, 41, 27, "Rev 7 Q41", "short_answer",
       "Solve the following equations and leave the answers in the simplest surd form.\n(a) $x + \\sqrt{2} = \\dfrac{\\sqrt{12} - 2}{\\sqrt{6}}$\n(b) $-\\sqrt{2}(\\sqrt{5} - 4x) = \\sqrt{40} + \\sqrt{90}$",
       "(a) $-\\dfrac{\\sqrt{6}}{3}$  (b) $\\dfrac{3\\sqrt{5}}{2}$")
cb.add(K, N, 42, 27, "Rev 7 Q42", "short_answer",
       "(a) Expand $(a - b + c)(a + b - c)$.\n(b) Hence, find $(\\sqrt{3} - \\sqrt{5} + \\sqrt{7})(\\sqrt{3} + \\sqrt{5} - \\sqrt{7})$.",
       "(a) $a^2 - b^2 + 2bc - c^2$  (b) $-9 + 2\\sqrt{35}$")
cb.add(K, N, 43, 27, "Rev 7 Q43", "short_answer",
       "If $x$ and $y$ are positive integers such that $(3 - \\sqrt{x})^2 = y - 6\\sqrt{5}$, find the values of $x$ and $y$.",
       "$x = 5, y = 14$")
cb.add(K, N, 44, 28, "Rev 7 Q44", "short_answer",
       "In the figure, $AHIB$, $BCE$, $CGD$ and $JMLK$ are straight lines. The areas of squares $ABCD$, $CEFG$, $HIJK$ and $LMNO$ are $32\\text{ cm}^2$, $8\\text{ cm}^2$, $4\\text{ cm}^2$ and $1\\text{ cm}^2$ respectively. Find the perimeter of the shaded region.\n(Leave the answer in the simplest surd form.)",
       "$(6 + 20\\sqrt{2})\\text{ cm}$",
       figure="fig_rev7_44.png")
cb.add(K, N, 45, 28, "Rev 7 Q45", "short_answer",
       "In the figure, $\\triangle PQR$ is a right-angled triangle with $\\angle PQR = 90^\\circ$. Find $PQ$ in the simplest surd form.",
       "$3\\sqrt{3}$",
       figure="fig_rev7_45.png")
cb.add(K, N, 46, 28, "Rev 7 Q46", "short_answer",
       "In the figure, $\\triangle ABC$ is a right-angled triangle with $\\angle ABC = 90^\\circ$.\n(a) Find $AC$.\n(b) Find $\\cos \\angle ACB$ and rationalize the denominator of the result.\n(Leave the answers in the simplest surd form.)",
       "(a) $4\\sqrt{2}$  (b) $\\dfrac{\\sqrt{6} + \\sqrt{2}}{4}$",
       figure="fig_rev7_46.png")
cb.add(K, N, 47, 28, "Rev 7 Q47", "short_answer",
       "The figure shows a solid right cylinder with base radius of $2\\sqrt{5}\\text{ cm}$ and height of $h\\text{ cm}$.\n(a) Express the total surface area of the cylinder in terms of $\\pi$ and $h$.\n(b) If the total surface area of the cylinder is $14\\sqrt{10}\\pi\\text{ cm}^2$, find $h$.\n(Leave the answers in the simplest surd form.)",
       "(a) $(4\\sqrt{5}\\pi h + 40\\pi)\\text{ cm}^2$  (b) $\\dfrac{7\\sqrt{2}}{2} - 2\\sqrt{5}$",
       figure="fig_rev7_47.png")
cb.add(K, N, 48, 28, "Rev 7 Q48", "short_answer",
       "If $x + \\dfrac{1}{x} = \\sqrt{2} + 1$, find $x^2 + \\dfrac{1}{x^2}$.",
       "$1 + 2\\sqrt{2}$")
cb.add(K, N, 49, 28, "Rev 7 Q49", "short_answer",
       "Find $\\sqrt{1 + \\dfrac{1}{2}} \\times \\sqrt{1 + \\dfrac{1}{3}} \\times \\sqrt{1 + \\dfrac{1}{4}} \\times \\cdots \\times \\sqrt{1 + \\dfrac{1}{49}}$.",
       "$5$")
cb.add(K, N, 50, 28, "Rev 7 Q50", "single_choice",
       "Which of the following must be an irrational number?",
       "D",
       options=[
           "a non-recurring decimal",
           "a non-terminating decimal",
           "the positive square root of a fraction",
           "the $n$th root of a prime number",
       ],
       correct=4)
cb.add(K, N, 51, 28, "Rev 7 Q51", "single_choice",
       "If $x$ and $y$ are surds, which of the following must be true?\nI. $x$ and $y$ are irrational numbers.\nII. $\\dfrac{x}{y}$ is a surd.\nIII. $x^2 + y^2$ is a rational number.",
       "A",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=1)
cb.add(K, N, 52, 29, "Rev 7 Q52", "single_choice",
       "Which of the following numbers is closest to the value represented by point $P$ on the number line?",
       "C",
       figure="fig_rev7_52.png",
       options=["$\\dfrac{15}{4}$", "$\\dfrac{26}{5}$", "$\\sqrt{20}$", "$\\sqrt{28}$"],
       correct=3)
cb.add(K, N, 53, 29, "Rev 7 Q53", "single_choice",
       "Which of the following surds is in its simplest form?",
       "D",
       options=["$\\sqrt{140}$", "$\\sqrt{153}$", "$\\sqrt{168}$", "$\\sqrt{185}$"],
       correct=4)
cb.add(K, N, 54, 29, "Rev 7 Q54", "single_choice",
       "$\\sqrt{\\dfrac{18}{5}} =$",
       "C",
       options=["$\\dfrac{3\\sqrt{2}}{5}$.", "$\\dfrac{2\\sqrt{15}}{5}$.", "$\\dfrac{3\\sqrt{10}}{5}$.", "$15\\sqrt{10}$."],
       correct=3)
cb.add(K, N, 55, 29, "Rev 7 Q55", "single_choice",
       "Which of the following is/are true?\nI. $3\\sqrt{2} = \\sqrt{2^3}$\nII. $\\sqrt{32} + \\sqrt{8} = \\sqrt{72}$\nIII. $\\sqrt{\\dfrac{21}{3}} = 7$",
       "B",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=2)
cb.add(K, N, 56, 29, "Rev 7 Q56", "single_choice",
       "$\\sqrt{80} - 2\\sqrt{45} + 4\\sqrt{20} =$",
       "B",
       options=["$2\\sqrt{5}$.", "$6\\sqrt{5}$.", "$14\\sqrt{5}$.", "$3\\sqrt{55}$."],
       correct=2)
cb.add(K, N, 57, 29, "Rev 7 Q57", "single_choice",
       "In the figure, the length of the line segment joining $A$ and $H$ is",
       "B",
       figure="fig_rev7_57.png",
       options=["$12$.", "$6\\sqrt{2}$.", "$36\\sqrt{2}$.", "$\\sqrt{85}$."],
       correct=2)
cb.add(K, N, 58, 29, "Rev 7 Q58", "single_choice",
       "$(\\sqrt{2} + \\sqrt{5})(\\sqrt{5} - \\sqrt{2}) =$",
       "A",
       options=["$3$.", "$7 - 2\\sqrt{10}$.", "$7\\sqrt{10}$.", "$7 + 2\\sqrt{10}$."],
       correct=1)
cb.add(K, N, 59, 29, "Rev 7 Q59", "single_choice",
       "If $x > 0$, then $\\dfrac{4x}{\\sqrt{9x}} + \\dfrac{\\sqrt{x}}{6} =$",
       "C",
       options=["$\\dfrac{2}{9}x$.", "$\\dfrac{\\sqrt{x}}{6} + \\dfrac{4}{3}$.", "$\\dfrac{3\\sqrt{x}}{2}$.", "$\\dfrac{7\\sqrt{x}}{6}$."],
       correct=3)
cb.add(K, N, 60, 29, "Rev 7 Q60", "single_choice",
       "If $x > 0$, then $\\sqrt{25x} + \\sqrt{144x} =$\n(Refer to HKCEE 2008 Paper 2 Q39)",
       "B",
       options=["$13\\sqrt{x}$.", "$17\\sqrt{x}$.", "$13x$.", "$17x$."],
       correct=2)
cb.add(K, N, 61, 29, "Rev 7 Q61", "single_choice",
       "If $a$ and $b$ are positive numbers, then $\\sqrt{\\dfrac{a}{b}} \\div \\dfrac{a}{\\sqrt{b^3}} =$\n(Refer to HKCEE 2010 Paper 2 Q39)",
       "D",
       options=["$\\dfrac{\\sqrt{ab}}{a}$.", "$\\dfrac{a\\sqrt{a}}{b^2}$.", "$\\dfrac{a\\sqrt{ab}}{b^3}$.", "$\\dfrac{b\\sqrt{a}}{a}$."],
       correct=4)

# ==================== 01.11 Investigation Task (1 - 4) ====================
N = "01.11 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 30, "Investigation Task 1", "short_answer",
       "Convert $0.\\dot{7}$ into a fraction.\nLet $a = 0.\\dot{7} = 0.7777\\ldots$ (1)\n$(1) \\times 10$: $10a = 7.7777\\ldots$ (2)\n$(2) - (1)$: $10a - a = 7.7777\\ldots - 0.7777\\ldots$, $9a =$ ____, $a =$ ____.",
       "$\\dfrac{7}{9}$")
cb.add(K, N, 2, 30, "Investigation Task 2", "short_answer",
       "Convert $0.\\dot{3}\\dot{4}$ into a fraction.\nLet $a = 0.\\dot{3}\\dot{4} = 0.343434\\ldots$ (1)\n$(1) \\times$ ____ : ____ $a = 34.343434\\ldots$ (2)\n$(2) - (1)$:",
       "$\\dfrac{34}{99}$")
cb.add(K, N, 3, 30, "Investigation Task 3", "short_answer",
       "Convert $0.\\dot{5}7\\dot{5}$ into a fraction.\nLet $a = 0.\\dot{5}7\\dot{5} = 0.575575575\\ldots$ (1)",
       "$\\dfrac{575}{999}$")
cb.add(K, N, 4, 30, "Investigation Task 4", "single_choice",
       "Intuitively, do you think the above trick can apply to all recurring decimals?",
       "Yes",
       options=["Yes", "No"],
       correct=1)

if __name__ == "__main__":
    cb.save("3B Ch7 Irrational Numbers and Surds", update_manifest=False)
