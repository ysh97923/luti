import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2B", "ch8", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "2B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    ("inv_q2_hex_rgb.png", 103, [700, 550, 898, 665]),
    ("inv_q3_letter_f.png", 103, [770, 670, 830, 725]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch8"))

cb = ChapterBuilder(
    8,
    "08 Laws of Integral Indices",
    "ch8",
    book_prefix="2B",
    book_name="教图 创新数学【教材 英文版】 2B",
    source_pdf=PDF_PATH,
)

# ==================== 08.01 Review Quiz (1) ====================
N = "08.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 63, "Review Quiz 1", "short_answer",
       "Simplify each of the following expressions.\n(a) $\\frac{(hk)^4}{h^3}$\n(b) $b^5\\left(\\frac{a^3}{b}\\right)^2$",
       "(a) $hk^4$  (b) $a^6b^3$")

# ==================== 08.02 Exercise 8.0 (1 - 8) ====================
N = "08.02 Exercise 8.0"
K = "exercise_8_0"
cb.add(K, N, 1, 63, "Ex 8.0 Q1", "short_answer",
       "Simplify each of the following expressions.\n(a) $a^5 \\times a^8$\n(b) $b^7 \\div b^3$",
       "(a) $a^{13}$  (b) $b^4$")
cb.add(K, N, 2, 63, "Ex 8.0 Q2", "short_answer",
       "Simplify each of the following expressions.\n(a) $h^3 \\div h^{10}$\n(b) $k^5 \\times k^4 \\div k$",
       "(a) $\\frac{1}{h^7}$  (b) $k^8$")
cb.add(K, N, 3, 63, "Ex 8.0 Q3", "short_answer",
       "Simplify each of the following expressions.\n(a) $r^5 \\times (r^2)^3$\n(b) $(s^3)^5 \\div s^2$",
       "(a) $r^{11}$  (b) $s^{13}$")
cb.add(K, N, 4, 63, "Ex 8.0 Q4", "short_answer",
       "Simplify each of the following expressions.\n(a) $(mn)^4 \\times n^6$\n(b) $u^7 \\div (-uv)^5$",
       "(a) $m^4n^{10}$  (b) $-\\frac{u^2}{v^5}$")
cb.add(K, N, 5, 63, "Ex 8.0 Q5", "short_answer",
       "Simplify each of the following expressions.\n(a) $(cx^4)^2$\n(b) $(g^3t^2)^4$",
       "(a) $c^2x^8$  (b) $g^{12}t^8$")
cb.add(K, N, 6, 63, "Ex 8.0 Q6", "short_answer",
       "Simplify each of the following expressions.\n(a) $\\left(\\frac{d^6}{y}\\right)^3$\n(b) $\\left(-\\frac{p^3}{w^5}\\right)^2$",
       "(a) $\\frac{d^{18}}{y^3}$  (b) $\\frac{p^6}{w^{10}}$")
cb.add(K, N, 7, 63, "Ex 8.0 Q7", "short_answer",
       "Simplify each of the following expressions.\n(a) $a^4b^7 \\times \\frac{a}{b^5}$\n(b) $\\frac{m^3n^9}{m^7n^8}$",
       "(a) $a^5b^2$  (b) $\\frac{n}{m^4}$")
cb.add(K, N, 8, 63, "Ex 8.0 Q8", "short_answer",
       "Simplify each of the following expressions.\n(a) $\\frac{(h^3k^5)^2}{h^{10}k}$\n(b) $r^3s^9\\left(\\frac{r^5}{s^2}\\right)^4$",
       "(a) $\\frac{k^9}{h^4}$  (b) $r^{23}s$")

# ==================== 08.03 Quick Drill (1) ====================
N = "08.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 67, "Quick Drill 1", "short_answer",
       "Simplify each of the following expressions and represent the answer in index notation.\n(a) $2^{-3} \\times 2^7$\n(b) $5 \\div 5^{-2}$\n(c) $k^5 \\times k^{-2}$\n(d) $\\frac{m^{-2}}{m^{-4}}$",
       "(a) $2^4$  (b) $5^3$  (c) $k^3$  (d) $m^2$")

# ==================== 08.04 Test Yourself (1) ====================
N = "08.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 67, "Test Yourself 1", "short_answer",
       "Simplify each of the following expressions and represent the answer in index notation.\n(a) $7^4 \\times 7^{-2}$\n(b) $3^{-5} \\div 3^{-8}$\n(c) $a^{-3}(a^7)$\n(d) $\\frac{x^2}{x^{-5}}$",
       "(a) $7^2$  (b) $3^3$  (c) $a^4$  (d) $x^7$")

# ==================== 08.05 Classwork (8.1 - 8.17) ====================
N = "08.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 67, "Classwork 8.1", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $-7^0 \\times (-5)^{-2}$\n(b) $4^{-3} \\div (-6)^{-3}$",
       "(a) $-\\frac{1}{25}$  (b) $-\\frac{27}{8}$")
cb.add(K, N, 2, 68, "Classwork 8.2", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $x^{-7}(x^5)$\n(b) $\\frac{a^{-8}}{a^{-2}}$\n(c) $(c^4)^{-3}$\n(d) $(uv)^{-5}$",
       "(a) $\\frac{1}{x^2}$  (b) $\\frac{1}{a^6}$  (c) $\\frac{1}{c^{12}}$  (d) $\\frac{1}{u^5v^5}$")
cb.add(K, N, 3, 69, "Classwork 8.3", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\frac{k^{-9}k^4}{k^{-7}}$\n(b) $m^{-8} \\div (-m^3)^{-1}$\n(c) $\\left(\\frac{3r}{s^{-2}}\\right)^4$",
       "(a) $k^2$  (b) $-\\frac{1}{m^5}$  (c) $81r^4s^8$")
cb.add(K, N, 4, 70, "Classwork 8.4", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $h^{-7}\\left(\\frac{h^{-2}}{k^3}\\right)^{-4}$\n(b) $\\left[\\frac{p^3q^{-4}}{(3pq^{-3})^0q}\\right]^{-3}$",
       "(a) $hk^{12}$  (b) $\\frac{q^{15}}{p^9}$")
cb.add(K, N, 5, 70, "Classwork 8.5", "short_answer",
       "Let $n$ be an integer. If $2^{3n} = \\frac{1}{64}$, find the value of $n$.",
       "$-2$")
cb.add(K, N, 6, 71, "Classwork 8.6", "short_answer",
       "Let $n$ be a positive integer.\n(a) Simplify $3(3^n) - 6(3^{n-2})$.\n(b) If $3(3^n) - 6(3^{n-2}) = 63$, find the value of $n$.",
       "(a) $\\frac{7}{3}(3^n)$ (or $7(3^{n-1})$)  (b) $3$")
cb.add(K, N, 7, 77, "Classwork 8.7", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $500\\,000$\n(b) $5\\,328\\,000$\n(c) $-73\\,000$",
       "(a) $5 \\times 10^5$  (b) $5.328 \\times 10^6$  (c) $-7.3 \\times 10^4$")
cb.add(K, N, 8, 77, "Classwork 8.8", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $0.005$\n(b) $0.000\\,002\\,47$\n(c) $-0.0035$",
       "(a) $5 \\times 10^{-3}$  (b) $2.47 \\times 10^{-6}$  (c) $-3.5 \\times 10^{-3}$")
cb.add(K, N, 9, 78, "Classwork 8.9", "short_answer",
       "Without using a calculator, convert each of the following numbers into an integer or a decimal.\n(a) $8.14 \\times 10^5$\n(b) $1.2 \\times 10^{-4}$",
       "(a) $814\\,000$  (b) $0.000\\,12$")
cb.add(K, N, 10, 78, "Classwork 8.10", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $2 \\times 10^6 + 3 \\times 10^7$\n(b) $7.4 \\times 10^{-8} - 3.1 \\times 10^{-9}$\n(c) $(5 \\times 10^7)(6 \\times 10^{-3})$\n(d) $(2 \\times 10^{-2}) \\div (8 \\times 10^{-5})$",
       "(a) $3.2 \\times 10^7$  (b) $7.09 \\times 10^{-8}$  (c) $3 \\times 10^5$  (d) $2.5 \\times 10^2$")
cb.add(K, N, 11, 79, "Classwork 8.11", "short_answer",
       "An animal cell is photographed under a microscope. The length of the cell in the photo is $3.2 \\times 10^{-3}\\text{ m}$, which is magnified to $2400$ times of the original size. What is the actual length of the cell? Express the answer in scientific notation. (Give the answer correct to 2 significant figures.)",
       "$1.3 \\times 10^{-6}\\text{ m}$")
cb.add(K, N, 12, 84, "Classwork 8.12", "short_answer",
       "Express $3059_{10}$ in expanded form with base 10.",
       "$3 \\times 10^3 + 0 \\times 10^2 + 5 \\times 10^1 + 9 \\times 10^0$")
cb.add(K, N, 13, 84, "Classwork 8.13", "short_answer",
       "Write $4 \\times 10^3 + 6$ as a denary number.",
       "$4006_{10}$")
cb.add(K, N, 14, 86, "Classwork 8.14", "short_answer",
       "Express $1100_2$ in expanded form with base 2.",
       "$1 \\times 2^3 + 1 \\times 2^2 + 0 \\times 2^1 + 0 \\times 2^0$")
cb.add(K, N, 15, 86, "Classwork 8.15", "short_answer",
       "Write $1 \\times 2^4 + 1 \\times 2^3 + 1$ as a binary number.",
       "$11001_2$")
cb.add(K, N, 16, 87, "Classwork 8.16", "short_answer",
       "Without using a calculator, convert $10111_2$ into a denary number.",
       "$23_{10}$")
cb.add(K, N, 17, 88, "Classwork 8.17", "short_answer",
       "Without using a calculator, convert $29_{10}$ into a binary number.",
       "$11101_2$")

# ==================== 08.06 Concept Check (CC1:1-9, CC2:1-8, CC3:1-5, CC4:1-4) ====================
N = "08.06 Concept Check"
K = "concept_check"
# Concept Check 1 (p66)
cb.add(K, N, 1, 66, "Concept Check 1 Q1", "short_answer",
       "Without using a calculator, find the value of $2^0$.", "$1$")
cb.add(K, N, 2, 66, "Concept Check 1 Q2", "short_answer",
       "Without using a calculator, find the value of $(-4)^0$.", "$1$")
cb.add(K, N, 3, 66, "Concept Check 1 Q3", "short_answer",
       "Without using a calculator, find the value of $(8 \\times 99)^0$.", "$1$")
cb.add(K, N, 4, 66, "Concept Check 1 Q4", "short_answer",
       "Without using a calculator, find the value of $5^{-1}$.", "$\\frac{1}{5}$")
cb.add(K, N, 5, 66, "Concept Check 1 Q5", "short_answer",
       "Without using a calculator, find the value of $2^{-2}$.", "$\\frac{1}{4}$")
cb.add(K, N, 6, 66, "Concept Check 1 Q6", "short_answer",
       "Without using a calculator, find the value of $-3^{-3}$.", "$-\\frac{1}{27}$")
cb.add(K, N, 7, 66, "Concept Check 1 Q7", "short_answer",
       "Without using a calculator, find the value of $\\frac{1}{10^{-1}}$.", "$10$")
cb.add(K, N, 8, 66, "Concept Check 1 Q8", "short_answer",
       "Without using a calculator, find the value of $\\left(\\frac{1}{5}\\right)^{-3}$.", "$125$")
cb.add(K, N, 9, 66, "Concept Check 1 Q9", "short_answer",
       "Without using a calculator, find the value of $\\left(\\frac{3}{4}\\right)^{-2}$.", "$\\frac{16}{9}$")
# Concept Check 2 (p76)
cb.add(K, N, 10, 76, "Concept Check 2 Q1", "short_answer",
       "Determine whether $5.24 \\times 10^{10}$ is expressed in scientific notation.", "Yes")
cb.add(K, N, 11, 76, "Concept Check 2 Q2", "short_answer",
       "Determine whether $52.4 \\times 10^9$ is expressed in scientific notation.", "No")
cb.add(K, N, 12, 76, "Concept Check 2 Q3", "short_answer",
       "Determine whether $0.0618 \\times 10^{-8}$ is expressed in scientific notation.", "No")
cb.add(K, N, 13, 76, "Concept Check 2 Q4", "short_answer",
       "Determine whether $6.18 \\times 10^{-10}$ is expressed in scientific notation.", "Yes")
cb.add(K, N, 14, 76, "Concept Check 2 Q5", "short_answer",
       "Determine whether the statement '$3.14 \\times 10^{-5}$ is less than $0$.' is correct.", "No")
cb.add(K, N, 15, 76, "Concept Check 2 Q6", "short_answer",
       "Determine whether the statement '$-3.14 \\times 10^5$ is less than $0$.' is correct.", "Yes")
cb.add(K, N, 16, 76, "Concept Check 2 Q7", "short_answer",
       "Determine whether the statement 'If $272\\,000 = 272 \\times 10^n$, then $n$ is a positive integer.' is correct.", "Yes")
cb.add(K, N, 17, 76, "Concept Check 2 Q8", "short_answer",
       "Determine whether the statement 'If $0.000\\,027\\,2 = 2.72 \\times 10^k$, then $k$ is a negative integer.' is correct.", "Yes")
# Concept Check 3 (p84)
cb.add(K, N, 18, 84, "Concept Check 3 Q1", "short_answer",
       "Consider the denary number $46897_{10}$. Complete the following table.\n| Digit | 4 | ___ | ___ | 9 | 7 |\n| Place value | ___ | $10^3$ | $10^2$ | ___ | ___ |",
       "Digits: $4, 6, 8, 9, 7$; Place values: $10^4, 10^3, 10^2, 10^1, 10^0$")
cb.add(K, N, 19, 84, "Concept Check 3 Q2", "short_answer",
       "In the denary number $2014_{10}$, write down the place value represented by the digit '4'.", "$1$")
cb.add(K, N, 20, 84, "Concept Check 3 Q3", "short_answer",
       "In the denary number $3412_{10}$, write down the place value represented by the digit '4'.", "$100$")
cb.add(K, N, 21, 84, "Concept Check 3 Q4", "short_answer",
       "In the denary number $53148_{10}$, write down the place value represented by the digit '4'.", "$10$")
cb.add(K, N, 22, 84, "Concept Check 3 Q5", "short_answer",
       "Is $345_{10}$ equal to $3 \\times 10^3 + 4 \\times 10^2 + 5 \\times 10^1$?", "No")
# Concept Check 4 (p85)
cb.add(K, N, 23, 85, "Concept Check 4 Q1", "short_answer",
       "In the binary number $1110_2$, write down the place value represented by the digit '0'.", "$1$")
cb.add(K, N, 24, 85, "Concept Check 4 Q2", "short_answer",
       "In the binary number $11101_2$, write down the place value represented by the digit '0'.", "$2$")
cb.add(K, N, 25, 85, "Concept Check 4 Q3", "short_answer",
       "In the binary number $1011111_2$, write down the place value represented by the digit '0'.", "$32$")
cb.add(K, N, 26, 85, "Concept Check 4 Q4", "short_answer",
       "Is $1111_2$ equal to $1 \\times 2^4 + 1 \\times 2^3 + 1 \\times 2^2 + 1 \\times 2^1$?", "No")

# ==================== 08.07 Consolidation (C1:1-5, C2:1-4, C3:1-6, C4:1-4) ====================
N = "08.07 Consolidation"
K = "consolidation"
# Consolidation 1 (p71)
cb.add(K, N, 1, 71, "Consolidation 1 Q1", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $5^0 \\times \\left(\\frac{1}{2}\\right)^{-3}$\n(b) $\\left(-\\frac{3}{4}\\right)^{-2} \\div \\left(-\\frac{5}{12}\\right)^0$\n(c) $\\left(\\frac{1}{3}\\right)^{-4} \\times \\frac{1}{9}$",
       "(a) $8$  (b) $\\frac{16}{9}$  (c) $9$")
cb.add(K, N, 2, 71, "Consolidation 1 Q2", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\left(\\frac{x^{-3}}{x^{-5}}\\right)^{-4}$\n(b) $(4m^0n^{-5})^{-2}$\n(c) $u^5v^{-9}\\left(\\frac{v^2}{u^{-4}}\\right)^3$",
       "(a) $\\frac{1}{x^8}$  (b) $\\frac{n^{10}}{16}$  (c) $\\frac{u^{17}}{v^3}$")
cb.add(K, N, 3, 71, "Consolidation 1 Q3", "short_answer",
       "Among $8^{333}$, $2^{666}$ and $7^{222}$, which number is the largest?",
       "$8^{333}$")
cb.add(K, N, 4, 71, "Consolidation 1 Q4", "short_answer",
       "Let $n$ be a positive integer. Simplify each of the following expressions.\n(a) $\\frac{9^n}{27^n}$ (Leave the answer in base 3.)\n(b) $(4 \\cdot 8^{n+1})^2$ (Leave the answer in base 2.)",
       "(a) $\\frac{1}{3^n}$  (b) $2^{6n+10}$")
cb.add(K, N, 5, 71, "Consolidation 1 Q5", "short_answer",
       "Suppose that $a^n = \\frac{1}{9}$. Find the value of each of the following expressions.\n(a) $a^{-n}$\n(b) $\\left(\\frac{1}{a^2}\\right)^{-n}$",
       "(a) $9$  (b) $\\frac{1}{81}$")
# Consolidation 2 (p79)
cb.add(K, N, 6, 79, "Consolidation 2 Q1", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $-23\\,859$\n(b) $0.16 \\times 10^{-3}$\n(c) $\\frac{3}{500}$",
       "(a) $-2.3859 \\times 10^4$  (b) $1.6 \\times 10^{-4}$  (c) $6 \\times 10^{-3}$")
cb.add(K, N, 7, 79, "Consolidation 2 Q2", "short_answer",
       "Without using a calculator, convert each of the following numbers into an integer or a decimal.\n(a) $9.5 \\times 10^{-3}$\n(b) $7.208 \\times 10^6$\n(c) $-231 \\times 10^{-8}$",
       "(a) $0.0095$  (b) $7\\,208\\,000$  (c) $-0.000\\,002\\,31$")
cb.add(K, N, 8, 79, "Consolidation 2 Q3", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $8 \\times 10^2 - 5 \\times 10^2$\n(b) $7 \\times 10^{-3} + 3 \\times 10^{-3}$\n(c) $(5 \\times 10^4)(4 \\times 10^{-2})$",
       "(a) $3 \\times 10^2$  (b) $1 \\times 10^{-2}$  (c) $2 \\times 10^3$")
cb.add(K, N, 9, 79, "Consolidation 2 Q4", "short_answer",
       "The thickness of hair is $2.4 \\times 10^{-5}\\text{ m}$. If the image of the cross-section of hair is magnified to $0.03\\text{ m}$ under a microscope, how many times is the image magnified to?",
       "$1250$ times")
# Consolidation 3 (p86)
cb.add(K, N, 10, 86, "Consolidation 3 Q1", "short_answer",
       "In each of the following denary numbers, write down the place value represented by the digit '7'.\n(a) $2073_{10}$\n(b) $37560_{10}$\n(c) $70055000_{10}$",
       "(a) $10$  (b) $1000$  (c) $10\\,000\\,000$")
cb.add(K, N, 11, 86, "Consolidation 3 Q2", "short_answer",
       "In each of the following binary numbers, write down the place value represented by the digit '0'.\n(a) $1101_2$\n(b) $1111011_2$\n(c) $1011111111_2$",
       "(a) $2$  (b) $4$  (c) $256$")
cb.add(K, N, 12, 86, "Consolidation 3 Q3", "short_answer",
       "Express $408000025_{10}$ in expanded form with base 10.",
       "$4 \\times 10^8 + 0 \\times 10^7 + 8 \\times 10^6 + 0 \\times 10^5 + 0 \\times 10^4 + 0 \\times 10^3 + 0 \\times 10^2 + 2 \\times 10^1 + 5 \\times 10^0$")
cb.add(K, N, 13, 86, "Consolidation 3 Q4", "short_answer",
       "Express $10001010_2$ in expanded form with base 2.",
       "$1 \\times 2^7 + 0 \\times 2^6 + 0 \\times 2^5 + 0 \\times 2^4 + 1 \\times 2^3 + 0 \\times 2^2 + 1 \\times 2^1 + 0 \\times 2^0$")
cb.add(K, N, 14, 86, "Consolidation 3 Q5", "short_answer",
       "Write $5(10^6) + 3(10^4) + 74$ as a denary number.",
       "$5030074_{10}$")
cb.add(K, N, 15, 86, "Consolidation 3 Q6", "short_answer",
       "Write $2^7 + 2 + 1$ as a binary number.",
       "$10000011_2$")
# Consolidation 4 (p90)
cb.add(K, N, 16, 90, "Consolidation 4 Q1", "short_answer",
       "Without using a calculator, convert each of the following numbers into a denary number.\n(a) $1010_2$\n(b) $10011_2$",
       "(a) $10_{10}$  (b) $19_{10}$")
cb.add(K, N, 17, 90, "Consolidation 4 Q2", "short_answer",
       "Without using a calculator, convert each of the following numbers into a binary number.\n(a) $15_{10}$\n(b) $54_{10}$",
       "(a) $1111_2$  (b) $110110_2$")
cb.add(K, N, 18, 90, "Consolidation 4 Q3", "short_answer",
       "(a) Express each of the following numbers in expanded form with base 2.\n(i) $5$\n(ii) $4^3$\n(b) Hence, convert $5 \\times 4^3$ into a binary number.",
       "(a) (i) $1 \\times 2^2 + 0 \\times 2^1 + 1 \\times 2^0$, (ii) $1 \\times 2^6 + 0 \\times 2^5 + 0 \\times 2^4 + 0 \\times 2^3 + 0 \\times 2^2 + 0 \\times 2^1 + 0 \\times 2^0$  (b) $101000000_2$")
cb.add(K, N, 19, 90, "Consolidation 4 Q4", "short_answer",
       "Using a calculator, convert each of the following numbers into a number with indicated base.\n(a) $1101110_2$ (base 10)\n(b) $149_{10}$ (base 2)",
       "(a) $110_{10}$  (b) $10010101_2$")

# ==================== 08.08 Exercise 8.1 (1 - 37) ====================
N = "08.08 Exercise 8.1"
K = "exercise_8_1"
cb.add(K, N, 1, 72, "Ex 8.1 Q1", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $6^0$\n(b) $-9^0$\n(c) $\\frac{1}{(-14)^0}$",
       "(a) $1$  (b) $-1$  (c) $1$")
cb.add(K, N, 2, 72, "Ex 8.1 Q2", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $3^{-1}$\n(b) $\\left(\\frac{1}{5}\\right)^{-2}$\n(c) $(-2)^{-4}$",
       "(a) $\\frac{1}{3}$  (b) $25$  (c) $\\frac{1}{16}$")
cb.add(K, N, 3, 72, "Ex 8.1 Q3", "short_answer",
       "Simplify each of the following expressions and represent the answer in index notation.\n(a) $7^{-2} \\times 7^5$\n(b) $11^2 \\div 11^{-1}$\n(c) $\\frac{2^{-3}}{2^{-7}}$",
       "(a) $7^3$  (b) $11^3$  (c) $2^4$")
cb.add(K, N, 4, 72, "Ex 8.1 Q4", "short_answer",
       "Simplify each of the following expressions and represent the answer in index notation.\n(a) $a^{-6} \\times a^7$\n(b) $\\frac{u^2}{u^{-3}}$\n(c) $y^{-3} \\div y^{-9}$",
       "(a) $a$  (b) $u^5$  (c) $y^6$")
cb.add(K, N, 5, 72, "Ex 8.1 Q5", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $5^{-2} \\times (-8)^0$\n(b) $\\left(\\frac{1}{7}\\right)^0 \\times 3^{-4}$\n(c) $(-2)^3 \\times 10^{-1}$",
       "(a) $\\frac{1}{25}$  (b) $\\frac{1}{81}$  (c) $-\\frac{4}{5}$")
cb.add(K, N, 6, 72, "Ex 8.1 Q6", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $(3 \\times 11)^0 \\times (-2)^{-3}$\n(b) $(-1)^{-3} \\times \\left(-\\frac{1}{5}\\right)^{-2}$\n(c) $(-3)^{-4} \\times \\frac{1}{6^{-4}}$",
       "(a) $-\\frac{1}{8}$  (b) $-25$  (c) $16$")
cb.add(K, N, 7, 72, "Ex 8.1 Q7", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $u^0$\n(b) $-7 \\times (-7t)^0$\n(c) $\\left(\\frac{c}{3b}\\right)^0 \\times c^3$",
       "(a) $1$  (b) $-7$  (c) $c^3$")
cb.add(K, N, 8, 72, "Ex 8.1 Q8", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $-x^{-2}$\n(b) $\\left(\\frac{1}{h}\\right)^{-3}$\n(c) $\\frac{2}{k^{-5}}$",
       "(a) $-\\frac{1}{x^2}$  (b) $h^3$  (c) $2k^5$")
cb.add(K, N, 9, 72, "Ex 8.1 Q9", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $a^{-2} \\times a^{-5}$\n(b) $\\frac{s^{-6}}{s^6}$\n(c) $n^{-2}(n^2)$",
       "(a) $\\frac{1}{a^7}$  (b) $\\frac{1}{s^{12}}$  (c) $1$")
cb.add(K, N, 10, 72, "Ex 8.1 Q10", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $(m^3)^{-2}$\n(b) $(xy)^{-3}$\n(c) $\\left(\\frac{q}{r}\\right)^{-4}$",
       "(a) $\\frac{1}{m^6}$  (b) $\\frac{1}{x^3y^3}$  (c) $\\frac{r^4}{q^4}$")
cb.add(K, N, 11, 72, "Ex 8.1 Q11", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\frac{h^{-7}}{h^4h^{-2}}$\n(b) $(u^{-2})^{-2} \\div (-u^{-6})$\n(c) $\\left(\\frac{d^0g}{w^{-2}}\\right)^{-3}$",
       "(a) $\\frac{1}{h^9}$  (b) $-u^{10}$  (c) $\\frac{1}{g^3w^6}$")
cb.add(K, N, 12, 72, "Ex 8.1 Q12", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $v^{-2}(v^3)^{-1} \\div v^4$\n(b) $\\left(\\frac{2s^{-2}}{t^3}\\right)^4$\n(c) $(-3ny^{-4})^{-2}$",
       "(a) $\\frac{1}{v^9}$  (b) $\\frac{16}{s^8t^{12}}$  (c) $\\frac{y^8}{9n^2}$")
cb.add(K, N, 13, 73, "Ex 8.1 Q13", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $hk^0 \\times \\frac{k^5}{h^{-2}}$\n(b) $\\frac{(x^0y)^{-1}}{x^4y^{-3}}$",
       "(a) $h^3k^5$  (b) $\\frac{y^2}{x^4}$")
cb.add(K, N, 14, 73, "Ex 8.1 Q14", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\left(\\frac{p^3}{q^{-4}}\\right)^0 \\times (p^3q)^{-2}$\n(b) $(u^2v^0)^{-3} \\times v^7$",
       "(a) $\\frac{1}{p^6q^2}$  (b) $\\frac{v^7}{u^6}$")
cb.add(K, N, 15, 73, "Ex 8.1 Q15", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $b^{-3} \\times \\left(\\frac{a^2}{b}\\right)^{-3}$\n(b) $\\frac{(c^{-8})^0}{x^4(cx)^{-4}}$",
       "(a) $\\frac{1}{a^6}$  (b) $c^4$")
cb.add(K, N, 16, 73, "Ex 8.1 Q16", "short_answer",
       "Let $k$ be an integer. In each of the following cases, find the value of $k$.\n(a) $5^k = 125$\n(b) $3^k = \\frac{1}{27}$",
       "(a) $3$  (b) $-3$")
cb.add(K, N, 17, 73, "Ex 8.1 Q17", "short_answer",
       "Let $k$ be an integer. In each of the following cases, find the value of $k$.\n(a) $7^k = 1$\n(b) $10^{3k} = 1000$",
       "(a) $0$  (b) $1$")
cb.add(K, N, 18, 73, "Ex 8.1 Q18", "short_answer",
       "Let $k$ be an integer. In each of the following cases, find the value of $k$.\n(a) $2^{2k} = \\frac{1}{64}$\n(b) $\\left(\\frac{1}{4}\\right)^{2k} = 256$",
       "(a) $-3$  (b) $-2$")
cb.add(K, N, 19, 73, "Ex 8.1 Q19", "short_answer",
       "A pocket calculator cannot display the correct values of extremely small numbers such as $5^{-678}$. It simply displays a zero. Furthermore, it cannot find the values of large numbers such as $5^{676}$. Without using a calculator, find the value of $5^{-678} \\times \\left(-\\frac{1}{5}\\right)^{-676}$.",
       "$\\frac{1}{25}$")
cb.add(K, N, 20, 73, "Ex 8.1 Q20", "short_answer",
       "Suppose that $x^n = \\frac{1}{8}$. Find the value of each of the following expressions.\n(a) $(x^{-1})^n$\n(b) $\\left(\\frac{1}{x^{-1}}\\right)^{-2n}$",
       "(a) $8$  (b) $64$")
cb.add(K, N, 21, 73, "Ex 8.1 Q21", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $(-25^{-2})^{-2} \\times 125^{-3}$\n(b) $4^{-1} \\times 2^3 \\div \\frac{1}{2^{-2}}$",
       "(a) $\\frac{1}{5}$  (b) $\\frac{1}{2}$")
cb.add(K, N, 22, 73, "Ex 8.1 Q22", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $(-0.5 \\times 9^0)^{-1} \\times \\left(\\frac{2}{3}\\right)^{-3}$\n(b) $1 \\div \\left(\\frac{4}{7}\\right)^{-2} \\times \\left(-\\frac{7}{2}\\right)^3$",
       "(a) $-\\frac{27}{4}$  (b) $-14$")
cb.add(K, N, 23, 73, "Ex 8.1 Q23", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\frac{(ab^{-3})^5}{a^4b^8}$\n(b) $\\frac{p^{-2}q}{(p^3q^{-2})^4}$\n(c) $\\frac{(r^{-2}s)^{-6}}{(r^5s^{-4})^3}$",
       "(a) $\\frac{a}{b^{23}}$  (b) $\\frac{q^9}{p^{14}}$  (c) $\\frac{s^6}{r^3}$")
cb.add(K, N, 24, 73, "Ex 8.1 Q24", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $m^3 \\times \\frac{(x^2)^{-3}}{(mx)^{-5}}$\n(b) $\\left(\\frac{n^{-3}}{t}\\right)^2 \\times n^{-8}t$\n(c) $\\left(\\frac{h^2}{k^{-3}}\\right)^{-4}\\left(\\frac{k^5}{h}\\right)^3$",
       "(a) $\\frac{m^8}{x}$  (b) $\\frac{1}{n^{14}t}$  (c) $\\frac{k^3}{h^{11}}$")
cb.add(K, N, 25, 74, "Ex 8.1 Q25", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $s^{-5}[r^5(r^3s)^{-2}]^3$\n(b) $[(u^4)^2 \\times u^0v]^{-3} \\times \\frac{u^2}{v^{-5}}$",
       "(a) $\\frac{1}{r^3s^{11}}$  (b) $\\frac{v^2}{u^{22}}$")
cb.add(K, N, 26, 74, "Ex 8.1 Q26", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $(4c^3)^{-2} \\times \\frac{(2w^{-4})^2}{c^{-5}w^3}$\n(b) $(9p^{-5}q^0)^4\\left(\\frac{27pq^{-2}}{q^3}\\right)^{-3}$",
       "(a) $\\frac{1}{4cw^{11}}$  (b) $\\frac{q^{15}}{3p^{23}}$")
cb.add(K, N, 27, 74, "Ex 8.1 Q27", "short_answer",
       "Let $n$ be a positive integer. Simplify each of the following expressions and express the answer with positive indices.\n(a) $2^n \\cdot 5^n$\n(b) $\\frac{2^{2n}}{12^n}$",
       "(a) $10^n$  (b) $\\frac{1}{3^n}$")
cb.add(K, N, 28, 74, "Ex 8.1 Q28", "short_answer",
       "Let $n$ be a positive integer. Simplify each of the following expressions and express the answer with positive indices.\n(a) $(9 \\cdot 27^n)^2$ (Leave the answer in base 3.)\n(b) $\\left(\\frac{4^{-n}}{16^{n+3}}\\right)^{-3}$ (Leave the answer in base 2.)",
       "(a) $3^{6n+4}$  (b) $2^{18n+36}$")
cb.add(K, N, 29, 74, "Ex 8.1 Q29", "short_answer",
       "Which of the following numbers is the smallest?\n$3^{-444}$, $9^{-333}$, $3^{-555}$, $2^{-555}$",
       "$9^{-333}$")
cb.add(K, N, 30, 74, "Ex 8.1 Q30", "short_answer",
       "Arrange $16^{222}$, $4^{777}$, $9^{222}$ and $2^{999}$ in ascending order using the symbol '$<$'.",
       "$9^{222} < 16^{222} < 2^{999} < 4^{777}$")
cb.add(K, N, 31, 74, "Ex 8.1 Q31", "short_answer",
       "Let $k$ be an integer. In each of the following cases, find the value of $k$.\n(a) $2^k \\cdot 3^k = 36$\n(b) $\\frac{20^k}{4^k} = \\frac{1}{25}$",
       "(a) $2$  (b) $-2$")
cb.add(K, N, 32, 74, "Ex 8.1 Q32", "short_answer",
       "Let $k$ be an integer. In each of the following cases, find the value of $k$.\n(a) $27^{k+1} = 3^{2k}$\n(b) $4^{k+2} = 8^k$",
       "(a) $-3$  (b) $4$")
cb.add(K, N, 33, 74, "Ex 8.1 Q33", "short_answer",
       "Let $n$ be a positive integer.\n(a) Simplify $3(2^n) - 2^{n+1}$.\n(b) If $3(2^n) - 2^{n+1} = 128$, find the value of $n$.",
       "(a) $2^n$  (b) $7$")
cb.add(K, N, 34, 74, "Ex 8.1 Q34", "short_answer",
       "Let $n$ be an integer.\n(a) Simplify $9^{n+1} + 3^{2n+1}$.\n(b) If $9^{n+1} + 3^{2n+1} = \\frac{4}{27}$, find the value of $n$.",
       "(a) $12(3^{2n})$  (b) $-2$")
cb.add(K, N, 35, 74, "Ex 8.1 Q35", "short_answer",
       "Let $x$ and $y$ be positive integers. Simplify $9^{3x} \\times 81^{2y} \\div 27^y$ and express the answer with positive indices.",
       "$3^{6x+5y}$")
cb.add(K, N, 36, 74, "Ex 8.1 Q36", "short_answer",
       "Let $n$ be a positive integer. Simplify $15^{n+1} \\div 3^n - 2(5^{n+1})$ and express the answer with positive indices.",
       "$5^{n+1}$")
cb.add(K, N, 37, 74, "Ex 8.1 Q37", "short_answer",
       "Let $a > 0$ and $n$ be a positive integer. Simplify $\\frac{a^n + a^{n-1}}{a^n}$ and express the answer with positive indices.",
       "$1 + \\frac{1}{a}$ (or $\\frac{a+1}{a}$)")

# ==================== 08.09 Exercise 8.2 (1 - 31) ====================
N = "08.09 Exercise 8.2"
K = "exercise_8_2"
cb.add(K, N, 1, 80, "Ex 8.2 Q1", "short_answer",
       "Determine whether each of the following numbers is expressed in scientific notation.\n(a) $3800$\n(b) $3.8 \\times 10^3$\n(c) $38 \\times 10^2$",
       "(a) No  (b) Yes  (c) No")
cb.add(K, N, 2, 80, "Ex 8.2 Q2", "short_answer",
       "Determine whether each of the following numbers is expressed in scientific notation.\n(a) $0.0758$\n(b) $0.758 \\times 10^{-1}$\n(c) $7.58 \\times 10^{-2}$",
       "(a) No  (b) No  (c) Yes")
cb.add(K, N, 3, 80, "Ex 8.2 Q3", "short_answer",
       "Determine whether each of the following numbers is expressed in scientific notation.\n(a) $47.5 \\times 10^6$\n(b) $0.008 \\times 10^{-3}$\n(c) $-8.125 \\times 10^{-9}$\n(d) $1.01 \\times 10^2$\n(e) $-5 \\times 10^{-5}$\n(f) $-10 \\times 10^{-10}$",
       "(a) No  (b) No  (c) Yes  (d) Yes  (e) Yes  (f) No")
cb.add(K, N, 4, 80, "Ex 8.2 Q4", "short_answer",
       "Arrange the following letters in ascending order of their values using the symbol '$<$'.\n$A = 5.24 \\times 10^{-1}$\n$B = -5.24 \\times 10^{-8}$\n$C = 5.24 \\times 10^3$\n$D = -5.24 \\times 10^{-3}$\n$E = 5.24 \\times 10^{-8}$",
       "$D < B < E < A < C$")
cb.add(K, N, 5, 80, "Ex 8.2 Q5", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $900$\n(b) $280\\,000$\n(c) $-12\\,345$",
       "(a) $9 \\times 10^2$  (b) $2.8 \\times 10^5$  (c) $-1.2345 \\times 10^4$")
cb.add(K, N, 6, 80, "Ex 8.2 Q6", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $520\\,581\\,070$\n(b) $43\\,065.78$\n(c) $-99.7755$",
       "(a) $5.205\\,810\\,7 \\times 10^8$  (b) $4.306\\,578 \\times 10^4$  (c) $-9.977\\,55 \\times 10^1$")
cb.add(K, N, 7, 80, "Ex 8.2 Q7", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $0.04$\n(b) $0.000\\,058\\,72$\n(c) $-0.008\\,182$",
       "(a) $4 \\times 10^{-2}$  (b) $5.872 \\times 10^{-5}$  (c) $-8.182 \\times 10^{-3}$")
cb.add(K, N, 8, 80, "Ex 8.2 Q8", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $0.002\\,002$\n(b) $-0.5432$\n(c) $\\frac{1}{1250}$",
       "(a) $2.002 \\times 10^{-3}$  (b) $-5.432 \\times 10^{-1}$  (c) $8 \\times 10^{-4}$")
cb.add(K, N, 9, 80, "Ex 8.2 Q9", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $324 \\times 10^2$\n(b) $-55 \\times 10^{-5}$\n(c) $0.0025 \\times 10^8$",
       "(a) $3.24 \\times 10^4$  (b) $-5.5 \\times 10^{-4}$  (c) $2.5 \\times 10^5$")
cb.add(K, N, 10, 80, "Ex 8.2 Q10", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $-0.0324 \\times 10^{-2}$\n(b) $0.987 \\times 10^6$\n(c) $6125 \\times 10^{-4}$",
       "(a) $-3.24 \\times 10^{-4}$  (b) $9.87 \\times 10^5$  (c) $6.125 \\times 10^{-1}$")
cb.add(K, N, 11, 80, "Ex 8.2 Q11", "short_answer",
       "Without using a calculator, convert each of the following numbers into an integer or a decimal.\n(a) $1 \\times 10^7$\n(b) $6.058 \\times 10^4$\n(c) $-2.6 \\times 10^5$",
       "(a) $10\\,000\\,000$  (b) $60\\,580$  (c) $-260\\,000$")
cb.add(K, N, 12, 80, "Ex 8.2 Q12", "short_answer",
       "Without using a calculator, convert each of the following numbers into an integer or a decimal.\n(a) $4 \\times 10^{-2}$\n(b) $8.7156 \\times 10^{-5}$\n(c) $-3.14 \\times 10^{-8}$",
       "(a) $0.04$  (b) $0.000\\,087\\,156$  (c) $-0.000\\,000\\,031\\,4$")
cb.add(K, N, 13, 81, "Ex 8.2 Q13", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $4 \\times 10^{-5} + 3 \\times 10^{-5}$\n(b) $8.5 \\times 10^3 - 2.1 \\times 10^3$",
       "(a) $7 \\times 10^{-5}$  (b) $6.4 \\times 10^3$")
cb.add(K, N, 14, 81, "Ex 8.2 Q14", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $2.2 \\times (3 \\times 10^6)$\n(b) $(7.5 \\times 10^{-4}) \\div 5$",
       "(a) $6.6 \\times 10^6$  (b) $1.5 \\times 10^{-4}$")
cb.add(K, N, 15, 81, "Ex 8.2 Q15", "short_answer",
       "Using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $2.36 \\times 10^{10} + 7.54 \\times 10^9$\n(b) $8.84 \\times 10^{-6} - 9.3 \\times 10^{-5} + 1.2 \\times 10^{-4}$",
       "(a) $3.114 \\times 10^{10}$  (b) $3.584 \\times 10^{-5}$")
cb.add(K, N, 16, 81, "Ex 8.2 Q16", "short_answer",
       "Using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $\\frac{3.15 \\times 10^{-4}}{9 \\times 10^3}$\n(b) $(7.2 \\times 10^{-2})(4 \\times 10^3) \\div (2 \\times 10^{-8})$",
       "(a) $3.5 \\times 10^{-8}$  (b) $1.44 \\times 10^{10}$")
cb.add(K, N, 17, 81, "Ex 8.2 Q17", "short_answer",
       "$2\\,857\\,363$ vehicles passed through a tunnel last month. Round off this figure to 3 significant figures and express the answer in scientific notation.",
       "$2.86 \\times 10^6$")
cb.add(K, N, 18, 81, "Ex 8.2 Q18", "short_answer",
       "The weight of an insect is $0.000\\,016\\,8\\text{ kg}$. Round off this figure to 2 significant figures and express the answer in scientific notation.",
       "$1.7 \\times 10^{-5}\\text{ kg}$")
cb.add(K, N, 19, 81, "Ex 8.2 Q19", "short_answer",
       "It is given that the daily consumption of water in Hong Kong is $2.7193 \\times 10^6\\text{ m}^3$. Assume that there are 365 days in a year. Find the annual consumption of water in Hong Kong. Express the answer in scientific notation. (Give the answer correct to 3 significant figures.)",
       "$9.93 \\times 10^8\\text{ m}^3$")
cb.add(K, N, 20, 81, "Ex 8.2 Q20", "short_answer",
       "The length of a molecule is $3.1 \\times 10^{-8}\\text{ m}$. Is it possible that the total length of 60 molecules is $2.0 \\times 10^{-6}\\text{ m}$? Explain your answer.",
       "No")
cb.add(K, N, 21, 81, "Ex 8.2 Q21", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $4.7 \\times 10^{-5} + 3.25 \\times 10^{-4}$\n(b) $1.9 \\times 10^4 - 4.3 \\times 10^3$",
       "(a) $3.72 \\times 10^{-4}$  (b) $1.47 \\times 10^4$")
cb.add(K, N, 22, 81, "Ex 8.2 Q22", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $(2.5 \\times 10^5) \\times (3.6 \\times 10^{-9})$\n(b) $\\frac{8.8 \\times 10^{-3}}{3.2 \\times 10^{-8}}$",
       "(a) $9 \\times 10^{-4}$  (b) $2.75 \\times 10^5$")
cb.add(K, N, 23, 81, "Ex 8.2 Q23", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $8.3 \\times 10^5 + 9.22 \\times 10^6$\n(b) $1.46 \\times 10^{-6} - 8.2 \\times 10^{-7}$",
       "(a) $1.005 \\times 10^7$  (b) $6.4 \\times 10^{-7}$")
cb.add(K, N, 24, 82, "Ex 8.2 Q24", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $(7.2 \\times 10^3) \\times (4.5 \\times 10^8)$\n(b) $\\frac{5.25 \\times 10^{-1}}{7.5 \\times 10^7}$",
       "(a) $3.24 \\times 10^{12}$  (b) $7 \\times 10^{-9}$")
cb.add(K, N, 25, 82, "Ex 8.2 Q25", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $\\frac{(3.5 \\times 10^8)^2}{5000}$\n(b) $(6.8 \\times 10^4)(4 \\times 10^{-10})^2$",
       "(a) $2.45 \\times 10^{13}$  (b) $1.088 \\times 10^{-14}$")
cb.add(K, N, 26, 82, "Ex 8.2 Q26", "short_answer",
       "The electric currents passing through 4 small devices are $2.5 \\times 10^{-9}\\text{ A}$, $8 \\times 10^{-10}\\text{ A}$, $3.2 \\times 10^{-9}\\text{ A}$ and $6 \\times 10^{-10}\\text{ A}$ respectively. Find the total electric currents passing through the 4 small devices. Express the answer in scientific notation.",
       "$7.1 \\times 10^{-9}\\text{ A}$")
cb.add(K, N, 27, 82, "Ex 8.2 Q27", "short_answer",
       "A computer performs a simple calculation in every $2 \\times 10^{-6}\\text{ s}$. Suppose that the computer takes $13.62\\text{ s}$ to complete a task. How many simple calculations are involved in the task? Express the answer in scientific notation.",
       "$6.81 \\times 10^6$")
cb.add(K, N, 28, 82, "Ex 8.2 Q28", "short_answer",
       "The mass of each particle in a substance is $4.3 \\times 10^{-25}\\text{ kg}$. If the mass of the substance is $1.95\\text{ kg}$, find the number of particles in the substance. Express the answer in scientific notation. (Give the answer correct to 3 significant figures.)",
       "$4.53 \\times 10^{24}$")
cb.add(K, N, 29, 82, "Ex 8.2 Q29", "short_answer",
       "The masses of a *hydrogen atom* and an *electron* are $1.673 \\times 10^{-27}\\text{ kg}$ and $9.11 \\times 10^{-31}\\text{ kg}$ respectively. How many times the mass of an electron is the mass of a hydrogen atom? (Give the answer correct to the nearest integer.)",
       "$1836$ times")
cb.add(K, N, 30, 82, "Ex 8.2 Q30", "short_answer",
       "The speed of light is $3 \\times 10^8\\text{ m/s}$. The distance between Jupiter and the Sun is $7.786 \\times 10^{11}\\text{ m}$. Find the time taken by the light from the Sun to reach Jupiter, correct to 3 significant figures.",
       "$2600\\text{ s}$")
cb.add(K, N, 31, 82, "Ex 8.2 Q31", "short_answer",
       "Suppose that $10^{-4} \\le p < 10^{-3}$ and $10^{-7} \\le q < 10^{-6}$.\n(a) If $p \\times q = 2.8 \\times 10^n$, where $n$ is an integer, write down all possible values of $n$.\n(b) If $p + 2q = a \\times 10^n$, where $1 \\le a < 10$ and $n$ is an integer, write down all possible values of $n$.",
       "(a) $-11, -10$  (b) $-4, -3$")

# ==================== 08.10 Exercise 8.3 (1 - 30) ====================
N = "08.10 Exercise 8.3"
K = "exercise_8_3"
cb.add(K, N, 1, 91, "Ex 8.3 Q1", "short_answer",
       "In each of the following denary numbers, write down the place value represented by the digit '3'.\n(a) $3122_{10}$\n(b) $30158_{10}$\n(c) $2588830_{10}$",
       "(a) $1000$  (b) $10\\,000$  (c) $10$")
cb.add(K, N, 2, 91, "Ex 8.3 Q2", "short_answer",
       "In each of the following binary numbers, write down the place value represented by the digit '1'.\n(a) $100_2$\n(b) $100000_2$\n(c) $100000000_2$",
       "(a) $4$  (b) $32$  (c) $256$")
cb.add(K, N, 3, 91, "Ex 8.3 Q3", "short_answer",
       "Express each of the following numbers in expanded form with base 10.\n(a) $73_{10}$\n(b) $8888_{10}$\n(c) $321_{10}$",
       "(a) $7 \\times 10^1 + 3 \\times 10^0$  (b) $8 \\times 10^3 + 8 \\times 10^2 + 8 \\times 10^1 + 8 \\times 10^0$  (c) $3 \\times 10^2 + 2 \\times 10^1 + 1 \\times 10^0$")
cb.add(K, N, 4, 91, "Ex 8.3 Q4", "short_answer",
       "Express each of the following numbers in expanded form with base 10.\n(a) $2009_{10}$\n(b) $40800_{10}$\n(c) $547002_{10}$",
       "(a) $2 \\times 10^3 + 0 \\times 10^2 + 0 \\times 10^1 + 9 \\times 10^0$  (b) $4 \\times 10^4 + 0 \\times 10^3 + 8 \\times 10^2 + 0 \\times 10^1 + 0 \\times 10^0$  (c) $5 \\times 10^5 + 4 \\times 10^4 + 7 \\times 10^3 + 0 \\times 10^2 + 0 \\times 10^1 + 2 \\times 10^0$")
cb.add(K, N, 5, 91, "Ex 8.3 Q5", "short_answer",
       "Write each of the following expressions as a denary number.\n(a) $4 \\times 10^1 + 9 \\times 10^0$\n(b) $7 \\times 10^2 + 5 \\times 10^1 + 2 \\times 10^0$",
       "(a) $49_{10}$  (b) $752_{10}$")
cb.add(K, N, 6, 91, "Ex 8.3 Q6", "short_answer",
       "Write each of the following expressions as a denary number.\n(a) $3 \\times 10^3 + 2 \\times 10^1 + 5 \\times 10^0$\n(b) $6 \\times 10^4 + 1 \\times 10^2 + 9 \\times 10^1$",
       "(a) $3025_{10}$  (b) $60190_{10}$")
cb.add(K, N, 7, 91, "Ex 8.3 Q7", "short_answer",
       "Express each of the following numbers in expanded form with base 2.\n(a) $111_2$\n(b) $10001_2$\n(c) $11000_2$",
       "(a) $1 \\times 2^2 + 1 \\times 2^1 + 1 \\times 2^0$  (b) $1 \\times 2^4 + 0 \\times 2^3 + 0 \\times 2^2 + 0 \\times 2^1 + 1 \\times 2^0$  (c) $1 \\times 2^4 + 1 \\times 2^3 + 0 \\times 2^2 + 0 \\times 2^1 + 0 \\times 2^0$")
cb.add(K, N, 8, 91, "Ex 8.3 Q8", "short_answer",
       "Express each of the following numbers in expanded form with base 2.\n(a) $1101_2$\n(b) $11110_2$\n(c) $101001_2$",
       "(a) $1 \\times 2^3 + 1 \\times 2^2 + 0 \\times 2^1 + 1 \\times 2^0$  (b) $1 \\times 2^4 + 1 \\times 2^3 + 1 \\times 2^2 + 1 \\times 2^1 + 0 \\times 2^0$  (c) $1 \\times 2^5 + 0 \\times 2^4 + 1 \\times 2^3 + 0 \\times 2^2 + 0 \\times 2^1 + 1 \\times 2^0$")
cb.add(K, N, 9, 91, "Ex 8.3 Q9", "short_answer",
       "Write each of the following expressions as a binary number.\n(a) $1 \\times 2^3 + 1 \\times 2^1 + 1 \\times 2^0$\n(b) $1 \\times 2^4 + 1 \\times 2^2 + 1 \\times 2^1$",
       "(a) $1011_2$  (b) $10110_2$")
cb.add(K, N, 10, 91, "Ex 8.3 Q10", "short_answer",
       "Write each of the following expressions as a binary number.\n(a) $1 \\times 2^5 + 1 \\times 2^4 + 1 \\times 2^1$\n(b) $1 \\times 2^4 + 1 \\times 2^3 + 1 \\times 2^2 + 1 \\times 2^0$",
       "(a) $110010_2$  (b) $11101_2$")
cb.add(K, N, 11, 91, "Ex 8.3 Q11", "short_answer",
       "Without using a calculator, convert each of the following numbers into a denary number.\n(a) $101_2$\n(b) $1111_2$\n(c) $10101_2$",
       "(a) $5_{10}$  (b) $15_{10}$  (c) $21_{10}$")
cb.add(K, N, 12, 91, "Ex 8.3 Q12", "short_answer",
       "Without using a calculator, convert each of the following numbers into a denary number.\n(a) $1000_2$\n(b) $10100_2$\n(c) $100110_2$",
       "(a) $8_{10}$  (b) $20_{10}$  (c) $38_{10}$")
cb.add(K, N, 13, 91, "Ex 8.3 Q13", "short_answer",
       "Without using a calculator, convert each of the following numbers into a binary number.\n(a) $14_{10}$\n(b) $27_{10}$\n(c) $37_{10}$",
       "(a) $1110_2$  (b) $11011_2$  (c) $100101_2$")
cb.add(K, N, 14, 91, "Ex 8.3 Q14", "short_answer",
       "Without using a calculator, convert each of the following numbers into a binary number.\n(a) $24_{10}$\n(b) $32_{10}$\n(c) $43_{10}$",
       "(a) $11000_2$  (b) $100000_2$  (c) $101011_2$")
cb.add(K, N, 15, 91, "Ex 8.3 Q15", "short_answer",
       "Using a calculator, convert each of the following numbers into a number with indicated base.\n(a) $111011_2$ (base 10)\n(b) $1101001_2$ (base 10)\n(c) $11011110_2$ (base 10)",
       "(a) $59_{10}$  (b) $105_{10}$  (c) $222_{10}$")
cb.add(K, N, 16, 91, "Ex 8.3 Q16", "short_answer",
       "Using a calculator, convert each of the following numbers into a number with indicated base.\n(a) $118_{10}$ (base 2)\n(b) $165_{10}$ (base 2)\n(c) $244_{10}$ (base 2)",
       "(a) $1110110_2$  (b) $10100101_2$  (c) $11110100_2$")
cb.add(K, N, 17, 92, "Ex 8.3 Q17", "short_answer",
       "Consider the denary number $2023_{10}$.\n(a) Express the number in expanded form with base 10.\n(b) Find the difference in the values of the two 2's.",
       "(a) $2 \\times 10^3 + 0 \\times 10^2 + 2 \\times 10^1 + 3 \\times 10^0$  (b) $1980$")
cb.add(K, N, 18, 92, "Ex 8.3 Q18", "short_answer",
       "Consider the binary number $101000_2$.\n(a) Express the number in expanded form with base 2.\n(b) Find the difference in the values of the two 1's.",
       "(a) $1 \\times 2^5 + 0 \\times 2^4 + 1 \\times 2^3 + 0 \\times 2^2 + 0 \\times 2^1 + 0 \\times 2^0$  (b) $24$")
cb.add(K, N, 19, 92, "Ex 8.3 Q19", "short_answer",
       "Write each of the following expressions as a denary number.\n(a) $3 + 10 + 2(10^4) + 7(10^5)$\n(b) $5 \\times 10^7 + 10^6 + 2 \\times 10^3 + 1$",
       "(a) $720013_{10}$  (b) $51002001_{10}$")
cb.add(K, N, 20, 92, "Ex 8.3 Q20", "short_answer",
       "Write each of the following expressions as a denary number.\n(a) $5 \\times 10^6 + 4 \\times 10^3 + 21$\n(b) $6 + 2(10^2) + 8(10^4) + 3(10^7)$",
       "(a) $5004021_{10}$  (b) $30080206_{10}$")
cb.add(K, N, 21, 92, "Ex 8.3 Q21", "short_answer",
       "Write each of the following expressions as a binary number.\n(a) $2^6 + 2^5 + 2 + 1$\n(b) $2 + 2(2^4) + 2^7$",
       "(a) $1100011_2$  (b) $10100010_2$")
cb.add(K, N, 22, 92, "Ex 8.3 Q22", "short_answer",
       "Write each of the following expressions as a binary number.\n(a) $1 + 2^3(2^2 + 2^3)$\n(b) $(2^4 + 1)^2$",
       "(a) $1100001_2$  (b) $100100001_2$")
cb.add(K, N, 23, 92, "Ex 8.3 Q23", "short_answer",
       "Without using a calculator, convert each of the following numbers into a denary number.\n(a) $1011101_2$\n(b) $11010110_2$",
       "(a) $93_{10}$  (b) $214_{10}$")
cb.add(K, N, 24, 92, "Ex 8.3 Q24", "short_answer",
       "Without using a calculator, convert each of the following numbers into a denary number.\n(a) $100011010_2$\n(b) $1001111111_2$",
       "(a) $282_{10}$  (b) $639_{10}$")
cb.add(K, N, 25, 92, "Ex 8.3 Q25", "short_answer",
       "Without using a calculator, convert each of the following numbers into a binary number.\n(a) $69_{10}$\n(b) $88_{10}$",
       "(a) $1000101_2$  (b) $1011000_2$")
cb.add(K, N, 26, 92, "Ex 8.3 Q26", "short_answer",
       "Without using a calculator, convert each of the following numbers into a binary number.\n(a) $110_{10}$\n(b) $149_{10}$",
       "(a) $1101110_2$  (b) $10010101_2$")
cb.add(K, N, 27, 92, "Ex 8.3 Q27", "short_answer",
       "(a) Convert the denary number $21$ into a binary number.\n(b) Hence, convert $2^{10} + 2^6 + 21$ into a binary number.",
       "(a) $10101_2$  (b) $10001010101_2$")
cb.add(K, N, 28, 92, "Ex 8.3 Q28", "short_answer",
       "Convert $9 + 2^5 + 2^8 + 2(2^{10})$ into a binary number.",
       "$100100101001_2$")
cb.add(K, N, 29, 92, "Ex 8.3 Q29", "short_answer",
       "(a) Without finding the values of $2^{10}$, $2^8$ and $4^4$, prove that $5 \\times 4^4 = 2^{10} + 2^8$.\n(b) Hence, convert $5 \\times 4^4 + 2^7 + 2^5$ into a binary number.",
       "(a) Proof: $5 \\times 4^4 = (4 + 1)(2^2)^4 = (2^2 + 1)2^8 = 2^{10} + 2^8$  (b) $10110100000_2$")
cb.add(K, N, 30, 92, "Ex 8.3 Q30", "short_answer",
       "(a) Without finding the values of $2^6$, $2^7$ and $8^2$, prove that $3 \\times 8^2 = 2^7 + 2^6$.\n(b) Hence, convert $3 \\times 8^2 + 2^3 + 2 + 1$ into a binary number.",
       "(a) Proof: $3 \\times 8^2 = (2 + 1)(2^3)^2 = (2 + 1)2^6 = 2^7 + 2^6$  (b) $11001011_2$")

# ==================== 08.11 Chapter Quiz (1 - 14) ====================
N = "08.11 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 93, "Chapter Quiz Q1", "short_answer",
       "Determine whether the following is true or false: After simplification, $a^0 \\times a^0$ is equal to $\\frac{a^{-5}}{a^{-5}}$.",
       "True")
cb.add(K, N, 2, 93, "Chapter Quiz Q2", "short_answer",
       "Determine whether the following is true or false: $1 \\div (x^{-2})^3$ is equal to $x^6$.",
       "True")
cb.add(K, N, 3, 93, "Chapter Quiz Q3", "short_answer",
       "Determine whether the following is true or false: The number $-10 \\times 10^{-10}$ is expressed in scientific notation.",
       "False")
cb.add(K, N, 4, 93, "Chapter Quiz Q4", "short_answer",
       "Determine whether the following is true or false: $3 \\times 10^3$ is equal to $300$.",
       "False")
cb.add(K, N, 5, 93, "Chapter Quiz Q5", "short_answer",
       "Determine whether the following is true or false: In the denary number $373_{10}$, the place value represented by the digit '7' is $10$.",
       "True")
cb.add(K, N, 6, 93, "Chapter Quiz Q6", "short_answer",
       "Determine whether the following is true or false: $10_{10}$ is equal to $10_2$.",
       "False")
cb.add(K, N, 7, 93, "Chapter Quiz Q7", "single_choice",
       "$3^{444} \\cdot 4^{222} =$", "A",
       options=["$6^{444}$.", "$6^{666}$.", "$12^{444}$.", "$12^{666}$."])
cb.add(K, N, 8, 93, "Chapter Quiz Q8", "single_choice",
       "$-3.2188 \\times 10^{-3} =$", "B",
       options=["$-0.000\\,321\\,88$.", "$-0.003\\,218\\,8$.", "$-32.188$.", "$-321.88$."])
cb.add(K, N, 9, 93, "Chapter Quiz Q9", "single_choice",
       "$10^1 + 2(10^3) + 5(10^4) =$", "D",
       options=["$1025$.", "$10250$.", "$5201$.", "$52010$."])
cb.add(K, N, 10, 93, "Chapter Quiz Q10", "single_choice",
       "$5(2^{11}) + 3(2^7) =$", "C",
       options=["$2^{14} + 2^{12} + 2^9 + 2^8$.", "$2^{13} + 2^{12} + 2^9 + 2^8$.", "$2^{13} + 2^{11} + 2^8 + 2^7$.", "$2^{12} + 2^{11} + 2^8 + 2^7$."])
cb.add(K, N, 11, 94, "Chapter Quiz Q11", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $a^7b^0\\left(\\frac{a}{b}\\right)^{-3}$\n(b) $mn^{-5} \\times (m^{-2}n^0)^{-4}$",
       "(a) $a^4b^3$  (b) $\\frac{m^9}{n^5}$")
cb.add(K, N, 12, 94, "Chapter Quiz Q12", "short_answer",
       "Let $n$ be a positive integer.\n(a) If $2(3^{n+2}) = k \\times 3^n$, where $k$ is a constant, find the value of $k$.\n(b) If $2(3^{n+2}) - 13(3^n) = 45$, find the value of $n$.",
       "(a) $18$  (b) $2$")
cb.add(K, N, 13, 94, "Chapter Quiz Q13", "short_answer",
       "Express each of the following numbers in scientific notation.\n(a) $0.000\\,010\\,06$\n(b) $-383\\,000\\,000$",
       "(a) $1.006 \\times 10^{-5}$  (b) $-3.83 \\times 10^8$")
cb.add(K, N, 14, 94, "Chapter Quiz Q14", "short_answer",
       "Without using a calculator, convert each of the following numbers into a number with indicated base.\n(a) $11100_2$ (base 10)\n(b) $53_{10}$ (base 2)",
       "(a) $28_{10}$  (b) $110101_2$")

# ==================== 08.12 Revision Exercise 8 (1 - 69) ====================
N = "08.12 Revision Exercise 8"
K = "revision_exercise"
cb.add(K, N, 1, 95, "Rev Ex 8 Q1", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $5^{-1} \\times \\left(\\frac{4}{3}\\right)^0$\n(b) $\\left(-\\frac{1}{8}\\right)^{-1} \\times (-1)^{-2047}$",
       "(a) $\\frac{1}{5}$  (b) $8$")
cb.add(K, N, 2, 95, "Rev Ex 8 Q2", "short_answer",
       "Without using a calculator, find the value of each of the following expressions.\n(a) $\\frac{25^{-1}}{5^{-3}} \\times 125^0$\n(b) $\\frac{(-5)^5}{(-6)^{-7}(-30)^5}$",
       "(a) $5$  (b) $-36$")
cb.add(K, N, 3, 95, "Rev Ex 8 Q3", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $(5p)^0$\n(b) $-a^{-6}$",
       "(a) $1$  (b) $-\\frac{1}{a^6}$")
cb.add(K, N, 4, 95, "Rev Ex 8 Q4", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\left(\\frac{1}{v}\\right)^{-4}$\n(b) $\\frac{1}{(2s)^{-5}}$",
       "(a) $v^4$  (b) $32s^5$")
cb.add(K, N, 5, 95, "Rev Ex 8 Q5", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $(bc)^0 \\times \\left(\\frac{c}{b}\\right)^{-1}$\n(b) $\\left(-\\frac{1}{k^3}\\right)^{-2}$",
       "(a) $\\frac{b}{c}$  (b) $k^6$")
cb.add(K, N, 6, 95, "Rev Ex 8 Q6", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $(hk^2)^{-3}$\n(b) $(2g^0r^3)^{-4}$",
       "(a) $\\frac{1}{h^3k^6}$  (b) $\\frac{1}{16r^{12}}$")
cb.add(K, N, 7, 95, "Rev Ex 8 Q7", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\frac{u^{-3}(v^{-4})^0}{u^5}$\n(b) $p\\left(\\frac{p^{-5}}{q}\\right)^4$",
       "(a) $\\frac{1}{u^8}$  (b) $\\frac{1}{p^{19}q^4}$")
cb.add(K, N, 8, 95, "Rev Ex 8 Q8", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $(-x^{-6}y)^2\\left(\\frac{5}{x^0}\\right)^{-2}$\n(b) $\\frac{(-3mn)^0}{(2m^{-4}n^{-1})^3}$",
       "(a) $\\frac{y^2}{25x^{12}}$  (b) $\\frac{m^{12}n^3}{8}$")
cb.add(K, N, 9, 95, "Rev Ex 8 Q9", "short_answer",
       "Let $k$ be an integer. In each of the following cases, find the value of $k$.\n(a) $7^{k+1} = 343$\n(b) $2(5^k) = 0.4$",
       "(a) $2$  (b) $-1$")
cb.add(K, N, 10, 95, "Rev Ex 8 Q10", "short_answer",
       "Let $n$ be a positive integer. Simplify each of the following expressions and express the answer with positive indices.\n(a) $7(5^n) - 4(5^n)$\n(b) $3^n + 7(3^n)$",
       "(a) $3(5^n)$  (b) $8(3^n)$")
cb.add(K, N, 11, 95, "Rev Ex 8 Q11", "short_answer",
       "Without using a calculator, find the value of $4^{310} \\div \\left(-\\frac{1}{2}\\right)^{-623}$.",
       "$-\\frac{1}{8}$")
cb.add(K, N, 12, 95, "Rev Ex 8 Q12", "short_answer",
       "Suppose that $x^{3n} = \\frac{1}{27}$. Find the value of each of the following expressions.\n(a) $x^n$\n(b) $\\left(\\frac{1}{x^{-2}}\\right)^{-n}$",
       "(a) $\\frac{1}{3}$  (b) $9$")
cb.add(K, N, 13, 96, "Rev Ex 8 Q13", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $23\\,080\\,000\\,000$\n(b) $-0.000\\,007\\,86$",
       "(a) $2.308 \\times 10^{10}$  (b) $-7.86 \\times 10^{-6}$")
cb.add(K, N, 14, 96, "Rev Ex 8 Q14", "short_answer",
       "Without using a calculator, express each of the following numbers in scientific notation.\n(a) $-8192 \\times 10^{-10}$\n(b) $0.005\\,088 \\times 10^5$",
       "(a) $-8.192 \\times 10^{-7}$  (b) $5.088 \\times 10^2$")
cb.add(K, N, 15, 96, "Rev Ex 8 Q15", "short_answer",
       "Without using a calculator, convert each of the following numbers into an integer or a decimal.\n(a) $8.5 \\times 10^6$\n(b) $-10 \\times 10^{-7}$",
       "(a) $8\\,500\\,000$  (b) $-0.000\\,001$")
cb.add(K, N, 16, 96, "Rev Ex 8 Q16", "short_answer",
       "Without using a calculator, convert each of the following numbers into an integer or a decimal.\n(a) $0.0622 \\times 10^3$\n(b) $-46\\,382 \\times 10^{-8}$",
       "(a) $62.2$  (b) $-0.000\\,463\\,82$")
cb.add(K, N, 17, 96, "Rev Ex 8 Q17", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $8 \\times 10^{-7} + 5 \\times 10^{-7} - 9 \\times 10^{-7}$\n(b) $12 \\times (-6 \\times 10^8) \\div 15$",
       "(a) $4 \\times 10^{-7}$  (b) $-4.8 \\times 10^8$")
cb.add(K, N, 18, 96, "Rev Ex 8 Q18", "short_answer",
       "Using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $7 \\times (4.2 \\times 10^6 + 1.1 \\times 10^7)$\n(b) $28 \\div (3.5 \\times 10^{-9}) - 6 \\times 10^8$",
       "(a) $1.064 \\times 10^8$  (b) $7.4 \\times 10^9$")
cb.add(K, N, 19, 96, "Rev Ex 8 Q19", "short_answer",
       "The total capacity of all reservoirs of Hong Kong is about $586\\,000\\,000\\text{ m}^3$. Suppose that the storage of water in a day is $70\\%$ of the total capacity of all reservoirs. Find the storage of water in that day. Express the answer in scientific notation.",
       "$4.102 \\times 10^8\\text{ m}^3$")
cb.add(K, N, 20, 96, "Rev Ex 8 Q20", "short_answer",
       "The speed of light is $299\\,792\\,458\\text{ m/s}$. Find the time required for light to travel $1\\text{ m}$. Express the answer in scientific notation. (Give the answer correct to 3 significant figures.)",
       "$3.34 \\times 10^{-9}\\text{ s}$")
cb.add(K, N, 21, 96, "Rev Ex 8 Q21", "short_answer",
       "In each of the following denary numbers, write down the place value represented by the digit '9'.\n(a) $89\\,078_{10}$\n(b) $90\\,374\\,216_{10}$",
       "(a) $1000$  (b) $10\\,000\\,000$")
cb.add(K, N, 22, 96, "Rev Ex 8 Q22", "short_answer",
       "In each of the following binary numbers, write down the place value represented by the digit '0'.\n(a) $10111111_2$\n(b) $1101111_2$",
       "(a) $64$  (b) $16$")
cb.add(K, N, 23, 96, "Rev Ex 8 Q23", "short_answer",
       "Express each of the following numbers in expanded form with base 10.\n(a) $7086_{10}$\n(b) $23008_{10}$",
       "(a) $7 \\times 10^3 + 0 \\times 10^2 + 8 \\times 10^1 + 6 \\times 10^0$  (b) $2 \\times 10^4 + 3 \\times 10^3 + 0 \\times 10^2 + 0 \\times 10^1 + 8 \\times 10^0$")
cb.add(K, N, 24, 96, "Rev Ex 8 Q24", "short_answer",
       "Write each of the following expressions as a denary number.\n(a) $3 \\times 10^5 + 5 \\times 10^3$\n(b) $2(10^4) + 10^3 + 5(10^2) + 7$",
       "(a) $305000_{10}$  (b) $21507_{10}$")
cb.add(K, N, 25, 96, "Rev Ex 8 Q25", "short_answer",
       "Express each of the following numbers in expanded form with base 2.\n(a) $11001_2$\n(b) $110010_2$",
       "(a) $1 \\times 2^4 + 1 \\times 2^3 + 0 \\times 2^2 + 0 \\times 2^1 + 1 \\times 2^0$  (b) $1 \\times 2^5 + 1 \\times 2^4 + 0 \\times 2^3 + 0 \\times 2^2 + 1 \\times 2^1 + 0 \\times 2^0$")
cb.add(K, N, 26, 96, "Rev Ex 8 Q26", "short_answer",
       "Write each of the following expressions as a binary number.\n(a) $1 \\times 2^6 + 1 \\times 2^5 + 1 \\times 2^2$\n(b) $2^4 + 2^3 + 2 + 1$",
       "(a) $1100100_2$  (b) $11011_2$")
cb.add(K, N, 27, 97, "Rev Ex 8 Q27", "short_answer",
       "Without using a calculator, convert each of the following numbers into a number with indicated base.\n(a) $11111_2$ (base 10)\n(b) $100101_2$ (base 10)",
       "(a) $31_{10}$  (b) $37_{10}$")
cb.add(K, N, 28, 97, "Rev Ex 8 Q28", "short_answer",
       "Without using a calculator, convert each of the following numbers into a number with indicated base.\n(a) $98_{10}$ (base 2)\n(b) $135_{10}$ (base 2)",
       "(a) $1100010_2$  (b) $10000111_2$")
cb.add(K, N, 29, 97, "Rev Ex 8 Q29", "short_answer",
       "Consider $105_{10}$ and $1110111_2$.\n(a) In which number is the place value represented by the digit '0' smaller?\n(b) Which number is smaller?",
       "(a) $1110111_2$  (b) $105_{10}$")
cb.add(K, N, 30, 97, "Rev Ex 8 Q30", "short_answer",
       "Consider $111111_2$ and $1000000_2$.\n(a) Without using a calculator, convert $111111_2$ and $1000000_2$ into denary numbers.\n(b) What is the relationship between these two numbers?",
       "(a) $111111_2 = 63_{10}, 1000000_2 = 64_{10}$  (b) Consecutive integers")
cb.add(K, N, 31, 97, "Rev Ex 8 Q31", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $b^{-3} \\times \\frac{a^{-7}b^6}{a^{-2}}$\n(b) $\\frac{(x^{-4}y^0)^{-5}}{y^{-3}}$",
       "(a) $\\frac{b^3}{a^5}$  (b) $x^{20}y^3$")
cb.add(K, N, 32, 97, "Rev Ex 8 Q32", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\frac{p^4q^{-2}}{(pq^{-1})^{-4}}$\n(b) $\\frac{(c^{-5}r^3)^{-2}}{(cr^{-3})^5}$",
       "(a) $\\frac{p^8}{q^6}$  (b) $c^5r^9$")
cb.add(K, N, 33, 97, "Rev Ex 8 Q33", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $\\left(\\frac{s}{t^3}\\right)^{-4}(-3s^{-5})^2$\n(b) $h^9k\\left(-\\frac{k^{-2}}{2h^4}\\right)^3$",
       "(a) $\\frac{9t^{12}}{s^{14}}$  (b) $-\\frac{1}{8h^3k^5}$")
cb.add(K, N, 34, 97, "Rev Ex 8 Q34", "short_answer",
       "Simplify each of the following expressions and express the answer with positive indices.\n(a) $(m^3)^{-2}n^5 \\times \\frac{n}{(mn^{-3})^4}$\n(b) $\\left(\\frac{uv^4}{w^{-5}}\\right)^{-2} \\times u^0vw^{-3}$",
       "(a) $\\frac{n^{18}}{m^{10}}$  (b) $\\frac{1}{u^2v^7w^{13}}$")
cb.add(K, N, 35, 97, "Rev Ex 8 Q35", "short_answer",
       "Let $k$ be a positive integer. Simplify each of the following expressions and express the answer with positive indices.\n(a) $(49 \\cdot 7^{3k})^3$ (Leave the answer in base 7.)\n(b) $\\left(\\frac{27^{-2k+1}}{3^{-k}}\\right)^{-2}$ (Leave the answer in base 3.)",
       "(a) $7^{9k+6}$  (b) $3^{10k-6}$")
cb.add(K, N, 36, 97, "Rev Ex 8 Q36", "short_answer",
       "Let $x$ and $y$ be positive integers. Simplify $4^{2x} \\times 8^{3y+1}$ and express the answer with positive indices. (Leave the answer in base 2.)",
       "$2^{4x+9y+3}$")
cb.add(K, N, 37, 97, "Rev Ex 8 Q37", "short_answer",
       "Let $n$ be a positive integer. If $5(3^n) + (3^{n+1}) = 216$, find the value of $n$.",
       "$3$")
cb.add(K, N, 38, 97, "Rev Ex 8 Q38", "short_answer",
       "Let $n$ be a positive integer. If $2^{n+1} \\times 5^n - 10^{n-1} = 19$, find the value of $n$.",
       "$1$")
cb.add(K, N, 39, 98, "Rev Ex 8 Q39", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $1.06 \\times 10^8 - 8.5 \\times 10^6$\n(b) $\\frac{6.125 \\times 10^{-5}}{7 \\times 10^3}$",
       "(a) $9.75 \\times 10^7$  (b) $8.75 \\times 10^{-9}$")
cb.add(K, N, 40, 98, "Rev Ex 8 Q40", "short_answer",
       "Without using a calculator, evaluate each of the following expressions. Express the answers in scientific notation.\n(a) $\\frac{6.7 \\times 10^7 + 1.43 \\times 10^8}{3 \\times 10^{-5}}$\n(b) $(2.8 \\times 10^7)(8.2 \\times 10^{-3} - 7 \\times 10^{-4})$",
       "(a) $7 \\times 10^{12}$  (b) $2.1 \\times 10^5$")
cb.add(K, N, 41, 98, "Rev Ex 8 Q41", "short_answer",
       "The volume of the Moon is about $21\\,900\\,000\\,000\\text{ km}^3$. The volume of the Earth is about $1.08 \\times 10^{12}\\text{ km}^3$. How many times the volume of the Moon is the volume of the Earth? (Give the answer correct to the nearest integer.)",
       "$49$ times")
cb.add(K, N, 42, 98, "Rev Ex 8 Q42", "short_answer",
       "It is given that the speed of light is $3 \\times 10^8\\text{ m/s}$. The time required by the light from Neptune to reach the Earth is $0.172$ days. Find the distance between Neptune and the Earth. Express the answer in scientific notation. (Give the answer correct to 3 significant figures.)",
       "$4.46 \\times 10^{12}\\text{ m}$")
cb.add(K, N, 43, 98, "Rev Ex 8 Q43", "short_answer",
       "How many times the place value represented by the digit '0' in $11011111_2$ is the place value represented by the digit '0' in $50123_{10}$?",
       "$31.25$ times")
cb.add(K, N, 44, 98, "Rev Ex 8 Q44", "short_answer",
       "Without using a calculator, convert each of the following numbers into a denary number.\n(a) $10111011_2$\n(b) $11110101_2$",
       "(a) $187_{10}$  (b) $245_{10}$")
cb.add(K, N, 45, 98, "Rev Ex 8 Q45", "short_answer",
       "Without using a calculator, convert each of the following numbers into a binary number.\n(a) $118_{10}$\n(b) $205_{10}$",
       "(a) $1110110_2$  (b) $11001101_2$")
cb.add(K, N, 46, 98, "Rev Ex 8 Q46", "short_answer",
       "Write each of the following expressions as a denary number.\n(a) $14(10^5) + 2(10^3) + 678$\n(b) $3 - 5(10) + 1000 + 6(10^4)$",
       "(a) $1402678_{10}$  (b) $60953_{10}$")
cb.add(K, N, 47, 98, "Rev Ex 8 Q47", "short_answer",
       "Write each of the following expressions as a binary number.\n(a) $7 \\times 2^6 + 13 \\times 2^2 - 2^2$\n(b) $9 + 2^6 + 3(2^9)$",
       "(a) $111110000_2$  (b) $11001001001_2$")
cb.add(K, N, 48, 98, "Rev Ex 8 Q48", "short_answer",
       "Simplify $\\frac{u^{-1}v^0}{8v^4} \\times \\left[-\\frac{(u^{-4})^2}{2v^{-5}} \\times u^{-3}\\right]^{-2}$ and express the answer with positive indices.",
       "$\\frac{u^{21}}{2v^{14}}$")
cb.add(K, N, 49, 98, "Rev Ex 8 Q49", "short_answer",
       "Let $n$ be a positive integer. Simplify $\\frac{27(3^n) - 3^{n+2}}{3^{n+1} - 3^n}$ and express the answer with positive indices.",
       "$9$")
cb.add(K, N, 50, 98, "Rev Ex 8 Q50", "short_answer",
       "Convert $6 \\times 4^5 + 8^3 + 3 \\times 2^5 - 2^4$ into a binary number.",
       "$1101001010000_2$")
cb.add(K, N, 51, 99, "Rev Ex 8 Q51", "single_choice",
       "$\\frac{1}{(-3)^{-3}} =$", "C",
       options=["$9$.", "$\\frac{1}{9}$.", "$-27$.", "$-\\frac{1}{27}$."])
cb.add(K, N, 52, 99, "Rev Ex 8 Q52", "single_choice",
       "$\\frac{a^{-6}}{a^2} \\times a^8 =$", "B",
       options=["$0$.", "$1$.", "$a$.", "$\\frac{1}{a^{24}}$."])
cb.add(K, N, 53, 99, "Rev Ex 8 Q53", "single_choice",
       "If $x^3 = \\left(-\\frac{8}{27}\\right)^{-1}$, then $x =$", "D",
       options=["$\\frac{2}{3}$.", "$-\\frac{2}{3}$.", "$\\frac{3}{2}$.", "$-\\frac{3}{2}$."])
cb.add(K, N, 54, 99, "Rev Ex 8 Q54", "single_choice",
       "If $0.5^n = 64$, then $n =$", "B",
       options=["$-128$.", "$-6$.", "$6$.", "$32$."])
cb.add(K, N, 55, 99, "Rev Ex 8 Q55", "single_choice",
       "$5^k \\times 45^k =$", "C",
       options=["$15^k$.", "$50^k$.", "$15^{2k}$.", "$225^{2k}$."])
cb.add(K, N, 56, 99, "Rev Ex 8 Q56", "single_choice",
       "The thickness of a piece of paper is $0.000\\,103\\text{ m}$. Use scientific notation to represent this number.", "C",
       options=["$103 \\times 10^{-6}\\text{ m}$", "$10.3 \\times 10^{-5}\\text{ m}$", "$1.03 \\times 10^{-4}\\text{ m}$", "$0.103 \\times 10^{-3}\\text{ m}$"])
cb.add(K, N, 57, 99, "Rev Ex 8 Q57", "single_choice",
       "Which of the following numbers is the least?", "D",
       options=["$-2.56 \\times 10^{-4}$", "$-0.000\\,025\\,6$", "$2.56 \\times 10^{-2}$", "$-2.56 \\times 10^2$"])
cb.add(K, N, 58, 99, "Rev Ex 8 Q58", "single_choice",
       "In each of the following numbers, only one digit is a '0'. Which of these 0's has the largest place value?", "D",
       options=["$110111111_2$", "$10111111_2$", "$43210_{10}$", "$3012_{10}$"])
cb.add(K, N, 59, 99, "Rev Ex 8 Q59", "single_choice",
       "$7103_{10} =$", "A",
       options=["$7(10^3) + 10^2 + 3$.", "$7(10^4) + 10^3 + 3$.", "$7(10^3) + 10^2 + 3(10)$.", "$7(10^4) + 10^3 + 3(10^1)$."])
cb.add(K, N, 60, 99, "Rev Ex 8 Q60", "single_choice",
       "$3(2^5) + 5 =$", "B",
       options=["$1101010_2$.", "$1100101_2$.", "$111010_2$.", "$110101_2$."])
cb.add(K, N, 61, 100, "Rev Ex 8 Q61", "short_answer",
       "Simplify $n^{13}\\left(\\frac{m^4}{n^3}\\right)^3$ and express your answer with positive indices.",
       "$m^{12}n^4$")
cb.add(K, N, 62, 100, "Rev Ex 8 Q62", "short_answer",
       "Simplify $\\frac{a^5b}{(a^6b^{-4})^2}$ and express your answer with positive indices.",
       "$\\frac{b^9}{a^7}$")
cb.add(K, N, 63, 100, "Rev Ex 8 Q63", "single_choice",
       "$\\left(\\frac{1}{4^{777}}\\right)2^{555} =$", "D",
       options=["$0$.", "$\\frac{1}{2^{222}}$.", "$\\frac{1}{2^{444}}$.", "$\\frac{1}{2^{999}}$."])
cb.add(K, N, 64, 100, "Rev Ex 8 Q64", "single_choice",
       "$\\frac{16^{3n+2}}{8^{4n+3}} =$", "B",
       options=["$1$.", "$\\frac{1}{2}$.", "$2^n$.", "$2^{-n}$."])
cb.add(K, N, 65, 100, "Rev Ex 8 Q65", "single_choice",
       "The scale of a map is $1 : 25\\,000$. If the area of a theme park on the map is $5\\text{ cm}^2$, then the actual area of the park is", "B",
       options=["$1.25 \\times 10^5\\text{ m}^2$.", "$3.125 \\times 10^5\\text{ m}^2$.", "$6.25 \\times 10^5\\text{ m}^2$.", "$1.25 \\times 10^6\\text{ m}^2$."])
cb.add(K, N, 66, 100, "Rev Ex 8 Q66", "single_choice",
       "$10010001010_2 =$", "A",
       options=["$10 + 2^7 + 2^{10}$.", "$10 + 2^8 + 2^{11}$.", "$20 + 2^7 + 2^{10}$.", "$20 + 2^8 + 2^{11}$."])
cb.add(K, N, 67, 100, "Rev Ex 8 Q67", "single_choice",
       "$7 + 2^7 + 2^{11} =$", "C",
       options=["$10001000111_2$.", "$11100010001_2$.", "$100010000111_2$.", "$111000100001_2$."])
cb.add(K, N, 68, 100, "Rev Ex 8 Q68", "single_choice",
       "$5 \\times 2^9 + 2^7 + 3 \\times 2^3 - 2^3 =$", "D",
       options=["$1011001000_2$.", "$10101001000_2$.", "$10110010000_2$.", "$101010010000_2$."])
cb.add(K, N, 69, 100, "Rev Ex 8 Q69", "single_choice",
       "$8^2 + 8^4 =$", "C",
       options=["$100000100000_2$.", "$200000200000_2$.", "$1000001000000_2$.", "$2000002000000_2$."])

# ==================== 08.13 Skill-up Zone (1 - 8) ====================
N = "08.13 Skill-up Zone"
K = "skill_up_zone"
cb.add(K, N, 1, 101, "Skill-up Zone Q1", "single_choice",
       "$1010011_2 =$", "C",
       options=["$2^7 + 2^5 + 2 + 1$.", "$2^7 + 2^5 + 2^2 + 1$.", "$2^6 + 2^4 + 2 + 1$.", "$2^6 + 2^4 + 2^2 + 1$."])
cb.add(K, N, 2, 101, "Skill-up Zone Q2", "single_choice",
       "$1101001101_2 =$", "B",
       options=["$1 + 2^1 + 2^3 + 2^6 + 2^7 + 2^9$.", "$1 + 2^2 + 2^3 + 2^6 + 2^8 + 2^9$.", "$1 + 2^2 + 2^4 + 2^7 + 2^8 + 2^{10}$.", "$1 + 2^3 + 2^4 + 2^7 + 2^9 + 2^{10}$."])
cb.add(K, N, 3, 101, "Skill-up Zone Q3", "single_choice",
       "$100101011000_2 =$", "A",
       options=["$2^{11} + 2^8 + 88$.", "$2^{11} + 2^8 + 176$.", "$2^{12} + 2^9 + 88$.", "$2^{12} + 2^9 + 176$."])
cb.add(K, N, 4, 101, "Skill-up Zone Q4", "single_choice",
       "$1000010010001_2 =$", "A",
       options=["$17 + 2^7 + 2^{12}$.", "$17 + 2^8 + 2^{13}$.", "$33 + 2^7 + 2^{12}$.", "$33 + 2^8 + 2^{13}$."])
cb.add(K, N, 5, 101, "Skill-up Zone Q5", "single_choice",
       "$10111000100010_2 =$", "A",
       options=["$23(2^9) + 34$.", "$23(2^{10}) + 34$.", "$23(2^9) + 68$.", "$23(2^{10}) + 68$."])
cb.add(K, N, 6, 102, "Skill-up Zone Q6", "single_choice",
       "$9 \\times 2^8 + 2^5 + 6 \\times 2^2 - 2^2 =$", "C",
       options=["$10010011010_2$.", "$10100110100_2$.", "$100100110100_2$.", "$101001101000_2$."])
cb.add(K, N, 7, 102, "Skill-up Zone Q7", "short_answer",
       "Refer to HKDSE 2014 Paper 2 Q34 (question text redacted in source PDF copy due to publisher copyright).",
       "C")
cb.add(K, N, 8, 102, "Skill-up Zone Q8", "single_choice",
       "$3 + 6 \\times 2^3 + 2^7 + 7 \\times 2^{10} - 2^{10} =$", "B",
       options=["$1100110100011_2$.", "$1100010110011_2$.", "$1100110100110_2$.", "$1100010110010_2$."])

# ==================== 08.14 Investigation Task (1 - 4) ====================
N = "08.14 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 103, "Investigation Task Q1", "short_answer",
       "There are 16 numerals in the hexadecimal system ($0$–$9$ represent $0$–$9$, and $\\text{A}$–$\\text{F}$ represent $10$–$15$). Without using a calculator, convert each of the following numbers into a number with indicated base.\n(a) $486_{16}$ (base 10)\n(b) $901_{10}$ (base 16)",
       "(a) $1158_{10}$  (b) $385_{16}$")
cb.add(K, N, 2, 103, "Investigation Task Q2", "short_answer",
       "In graphics software, hex code and RGB value are commonly used to represent colours. For example, the hex code and the RGB value of the colour of the rectangle on the right are `00A3AA` and $(0, 163, 170)$ respectively. We can break down the hex code `00A3AA` into 3 parts (`00`, `A3` and `AA`). Guess the relationship between hex code and RGB value. (You may verify your guess in Microsoft Word, Microsoft Paint, etc.)",
       "The inter-conversion between 2-digit hexadecimal numbers and denary numbers",
       figure="inv_q2_hex_rgb.png")
cb.add(K, N, 3, 103, "Investigation Task Q3", "short_answer",
       "It is given that the hex code of the colour of the letter 'f' on the right is `3F5CA0`. Find the RGB value of the colour of this letter.",
       "$(63, 92, 160)$",
       figure="inv_q3_letter_f.png")
cb.add(K, N, 4, 103, "Investigation Task Q4", "short_answer",
       "We can use either a hex code or an RGB value to represent a colour in graphics software. Write down\n(a) the procedure of converting a hex code into its RGB value,\n(b) the procedure of converting an RGB value into its hex code.",
       "(a) Expressing every 2 digits of a hex code in expanded form with base 16  (b) Performing short division of each RGB value")

if __name__ == "__main__":
    cb.save("2B Chapter 8")
