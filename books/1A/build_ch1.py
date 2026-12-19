import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

FIG_DIR = r"D:\work\agent\录题\workspaces\1A\ch1\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Each tuple: (qid, page_3x, [x1, y1, x2, y2], filename, desc, pad)
CROP_SPECS = [
    ("ch1_ex1_1_29", 13, [108, 780, 435, 845], "ex1_1_q29.png", "Ex 1.1 Q29 number cards 1, 2, 3, 7", 18),
    ("ch1_ex1_3_01a", 28, [170, 190, 275, 265], "ex1_3_q01a.png", "Ex 1.3 Q1(a) short division 20 24", 12),
    ("ch1_ex1_3_01b", 28, [434, 190, 542, 265], "ex1_3_q01b.png", "Ex 1.3 Q1(b) short division 15 25", 12),
    ("ch1_ex1_3_03a", 28, [170, 412, 275, 488], "ex1_3_q03a.png", "Ex 1.3 Q3(a) short division 8 12", 12),
    ("ch1_ex1_3_03b", 28, [434, 412, 542, 488], "ex1_3_q03b.png", "Ex 1.3 Q3(b) short division 14 21", 12),
    ("ch1_ex1_3_25", 30, [172, 788, 595, 922], "ex1_3_q25.png", "Ex 1.3 Q25 stadium running track", 18),
    ("ch1_cons_19", 34, [142, 608, 568, 749], "cons4_q2.png", "Consolidation 4 #2 Sam and Jenny work", 14),
    ("ch1_cc_32", 37, [115, 645, 246, 748], "cc9_q1.png", "Concept Check 9 #1 circle in 4 parts", 16),
    ("ch1_cc_33", 37, [348, 645, 478, 748], "cc9_q2.png", "Concept Check 9 #2 circle in 3 parts", 16),
    ("ch1_cc_34", 37, [580, 642, 732, 749], "cc9_q3.png", "Concept Check 9 #3 triangle in 16 parts", 16),
    ("ch1_ex1_5_01", 45, [108, 168, 502, 256], "ex1_5_q01.png", "Ex 1.5 Q1 shaded circle and pentagon", 18),
    ("ch1_ex1_5_28", 47, [770, 825, 922, 952], "ex1_5_q28.png", "Ex 1.5 Q28 pyramid framework", 18),
    ("ch1_ex1_6_23", 54, [702, 828, 954, 953], "ex1_6_q23.png", "Ex 1.6 Q23 rectangle 3.8 cm x 2.4 cm", 18),
    ("ch1_rev1_23", 57, [704, 830, 900, 962], "rev1_q23.png", "Rev 1 Q23 cat 3.54 kg", 18),
    ("ch1_rev1_26", 58, [290, 286, 545, 366], "rev1_q26.png", "Rev 1 Q26 cuboid 250x175x75 cm", 18),
    ("ch1_rev1_37", 59, [155, 702, 578, 772], "rev1_q37.png", "Rev 1 Q37 rectangle and trapezium", 18),
    ("ch1_inv_01", 61, [75, 206, 975, 542], "inv1_q01.png", "Investigation Task Q1 divisibility test of 7", 18),
    ("ch1_inv_02", 61, [94, 614, 850, 712], "inv1_q02.png", "Investigation Task Q2 exploration hint", 18),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=pad, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1A\verify_sheets\verify_ch1",
    per_sheet=6,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(1, "01 Basic Computation", "ch1", "1A")

# ==================== 01.01 Quick Drill (1 - 3) ====================
N = "01.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 38, "Quick Drill", "short_answer",
       "(a) Convert $\\frac{64}{11}$ into a mixed number.\n(b) Convert $4\\frac{5}{13}$ into an improper fraction.",
       "(a) $5\\frac{9}{11}$  (b) $\\frac{57}{13}$")
cb.add(K, N, 2, 39, "Quick Drill", "short_answer",
       "(a) If $\\frac{3}{4} = \\frac{\\triangle}{28}$, find the value of $\\triangle$.\n(b) Simplify $\\frac{30}{36}$ to lowest terms.",
       "(a) $21$  (b) $\\frac{5}{6}$")
cb.add(K, N, 3, 49, "Quick Drill", "short_answer",
       "(a) Convert $3.24$ into a fraction.\n(b) Convert $2\\frac{3}{8}$ into a decimal.",
       "(a) $3\\frac{6}{25}$  (b) $2.375$")

# ==================== 01.02 Test Yourself (1 - 3) ====================
N = "01.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 38, "Test Yourself", "short_answer",
       "(a) Convert the following improper fractions into mixed numbers.\n(i) $\\frac{7}{2}$  (ii) $\\frac{47}{12}$  (iii) $\\frac{98}{15}$\n(b) Convert the following mixed numbers into improper fractions.\n(i) $1\\frac{3}{7}$  (ii) $7\\frac{6}{11}$  (iii) $9\\frac{11}{14}$",
       "(a) (i) $3\\frac{1}{2}$  (ii) $3\\frac{11}{12}$  (iii) $6\\frac{8}{15}$\n(b) (i) $\\frac{10}{7}$  (ii) $\\frac{83}{11}$  (iii) $\\frac{137}{14}$")
cb.add(K, N, 2, 39, "Test Yourself", "short_answer",
       "(a) Find the value of $\\triangle$ in each of the following fractions.\n(i) $\\frac{5}{7} = \\frac{\\triangle}{63}$  (ii) $\\frac{4}{15} = \\frac{48}{\\triangle}$\n(b) Simplify each of the following fractions to lowest terms.\n(i) $\\frac{27}{45}$  (ii) $\\frac{40}{72}$",
       "(a) (i) $45$  (ii) $180$\n(b) (i) $\\frac{3}{5}$  (ii) $\\frac{5}{9}$")
cb.add(K, N, 3, 49, "Test Yourself", "short_answer",
       "(a) Convert the following decimals into fractions.\n(i) $2.8$  (ii) $5.07$  (iii) $6.112$\n(b) Convert the following fractions into decimals.\n(i) $1\\frac{9}{10}$  (ii) $3\\frac{3}{5}$  (iii) $7\\frac{4}{25}$",
       "(a) (i) $2\\frac{4}{5}$ (or $\\frac{14}{5}$)  (ii) $5\\frac{7}{100}$ (or $\\frac{507}{100}$)  (iii) $6\\frac{14}{125}$ (or $\\frac{764}{125}$)\n(b) (i) $1.9$  (ii) $3.6$  (iii) $7.16$")

# ==================== 01.03 Classwork (1.1 - 1.32) ====================
N = "01.03 Classwork"
K = "classwork"
cw_rows = [
    (1, 9, "[Classwork 1.1] Determine whether each of the following numbers is divisible by 3.\n(a) 546  (b) 4091", "(a) Yes  (b) No"),
    (2, 9, "[Classwork 1.2] Determine whether each of the following numbers is divisible by 9.\n(a) 729  (b) 3897", "(a) Yes  (b) Yes"),
    (3, 10, "[Classwork 1.3] Determine whether each of the following numbers is divisible by 6.\n(a) 186  (b) 2071", "(a) Yes  (b) No"),
    (4, 10, "[Classwork 1.4] If 265♦ is a four-digit number which is divisible by 6, find all the possible value(s) of ♦.", "2, 8"),
    (5, 16, "[Classwork 1.5] Find the value of $5^2 \\times 2^4$.", "400"),
    (6, 16, "[Classwork 1.6] Express $2 \\times 2 \\times 2 \\times 7 \\times 7 \\times 11 \\times 11$ in index notation.", "$2^3 \\times 7^2 \\times 11^2$"),
    (7, 19, "[Classwork 1.7] Express 700 as a product of prime factors. (Give your answer in index notation.)", "$2^2 \\times 5^2 \\times 7$"),
    (8, 22, "[Classwork 1.8] Find the H.C.F. of 84 and 144 by short division.", "12"),
    (9, 23, "[Classwork 1.9] Find the H.C.F. of 120, 168 and 240 by short division.", "24"),
    (10, 24, "[Classwork 1.10] Find the H.C.F. of 112 and 280 by prime factorization.", "56"),
    (11, 24, "[Classwork 1.11] Find the H.C.F. of 84, 168 and 196 by prime factorization.", "28"),
    (12, 25, "[Classwork 1.12] Find the L.C.M. of 48 and 120 by short division.", "240"),
    (13, 25, "[Classwork 1.13] Find the L.C.M. of 70, 100 and 120 by short division.", "4200"),
    (14, 26, "[Classwork 1.14] Find the L.C.M. of 45 and 189 by prime factorization.", "945"),
    (15, 26, "[Classwork 1.15] Find the L.C.M. of 12, 56 and 108 by prime factorization.", "1512"),
    (16, 32, "[Classwork 1.16] Calculate the following expressions.\n(a) $629 + 338 \\div 26$\n(b) $774 - 13 \\times 25$", "(a) 642  (b) 449"),
    (17, 32, "[Classwork 1.17] Calculate the following expressions.\n(a) $1398 - 1463 + 642 \\div 6$\n(b) $15 \\div 24 \\times 32 \\div 5$", "(a) 42  (b) 4"),
    (18, 33, "[Classwork 1.18] Calculate the following expressions.\n(a) $245 - (135 + 42)$\n(b) $(37 + 20) \\div 19$", "(a) 68  (b) 3"),
    (19, 33, "[Classwork 1.19] Calculate $(473 - 59) \\div (7 + 16)$.", "18"),
    (20, 34, "[Classwork 1.20] Calculate the following expressions.\n(a) $[156 - (37 + 15)] \\times 6 \\div 13$\n(b) $\\{66 - [(95 + 49) \\div 36 + 17]\\} \\times 12$", "(a) 48  (b) 540"),
    (21, 39, "[Classwork 1.21] Arrange $\\frac{3}{4}, \\frac{7}{18}$ and $\\frac{11}{18}$ in descending order using the symbol '$>$'.", "$\\frac{3}{4} > \\frac{11}{18} > \\frac{7}{18}$"),
    (22, 41, "[Classwork 1.22] Calculate $\\frac{6}{7} - \\frac{5}{6} + \\frac{9}{14}$.", "$\\frac{2}{3}$"),
    (23, 41, "[Classwork 1.23] Calculate $4\\frac{4}{7} - 2\\frac{2}{3} - \\frac{1}{7}$.", "$1\\frac{16}{21}$ (or $\\frac{37}{21}$)"),
    (24, 42, "[Classwork 1.24] Calculate $4\\frac{7}{12} - 5\\frac{3}{4} + 3\\frac{1}{4}$.", "$2\\frac{1}{12}$ (or $\\frac{25}{12}$)"),
    (25, 42, "[Classwork 1.25] Calculate $6\\frac{7}{8} \\times 7\\frac{1}{5}$.", "$\\frac{99}{2}$ (or $49\\frac{1}{2}$)"),
    (26, 43, "[Classwork 1.26] Calculate $3\\frac{3}{4} \\div 4\\frac{3}{8}$.", "$\\frac{6}{7}$"),
    (27, 43, "[Classwork 1.27] Calculate $3\\frac{1}{5} \\times 2\\frac{7}{10} \\div \\frac{8}{15}$.", "$\\frac{81}{5}$ (or $16\\frac{1}{5}$)"),
    (28, 44, "[Classwork 1.28] Calculate the following expressions.\n(a) $6\\frac{3}{5} - 2\\frac{7}{10} \\times \\frac{2}{3}$\n(b) $\\left(4\\frac{5}{6} - 2\\frac{3}{4}\\right) \\div \\left(\\frac{5}{8} + \\frac{1}{4}\\right)$", "(a) $\\frac{24}{5}$ (or $4\\frac{4}{5}$)  (b) $\\frac{50}{21}$ (or $2\\frac{8}{21}$)"),
    (29, 49, "[Classwork 1.29] Calculate the following expressions.\n(a) $5.8 - 2.9$\n(b) $6 + 5.6 - 7.41$", "(a) 2.9  (b) 4.19"),
    (30, 50, "[Classwork 1.30] Calculate the following expressions.\n(a) $3.4 \\times 4.25$\n(b) $0.2 \\times 3.7$", "(a) 14.45  (b) 0.74"),
    (31, 51, "[Classwork 1.31] Calculate the following expressions.\n(a) $68.85 \\div 17$\n(b) $2.58 \\div 4.3$", "(a) 4.05  (b) 0.6"),
    (32, 52, "[Classwork 1.32] Calculate the following expressions.\n(a) $13.01 - 3.29 \\div 0.7$\n(b) $2.61 \\times (0.24 + 9.78)$\n(c) $\\left(5\\frac{1}{4} - 3\\frac{1}{2}\\right) \\times 2.2$", "(a) 8.31  (b) 26.1522  (c) 3.85"),
]
for qn, pg, st, an in cw_rows:
    cb.add(K, N, qn, pg, "Classwork", "short_answer", st, an, title_num=f"#1.{qn}")

# ==================== 01.04 Concept Check (1 - 48) ====================
N = "01.04 Concept Check"
K = "concept_check"
cc_idx = 0
def add_cc(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cc_idx
    cc_idx += 1
    cb.add(K, N, cc_idx, pg, "Concept Check", qtype, st, an, options=options, correct=correct, figure=figure)

# CC 1 (p.5)
add_cc(5, "multiple_choice", "[CC1 #1] Which of the following is/are divisible by 10?\n(You may select more than 1 answer.)", "C, D, E",
       options=["11 403", "613", "5960", "25 940", "700 980", "734 006"], correct=[3, 4, 5])
add_cc(5, "multiple_choice", "[CC1 #2] Which of the following is/are divisible by 5?\n(You may select more than 1 answer.)", "B, C, F",
       options=["7351", "380", "10 005", "5744", "8127", "64 420"], correct=[2, 3, 6])
add_cc(5, "multiple_choice", "[CC1 #3] Which of the following is/are divisible by 2?\n(You may select more than 1 answer.)", "A, D, E, F",
       options=["342", "613", "42 509", "71 320", "3346", "13 578"], correct=[1, 4, 5, 6])
# CC 2 (p.7)
add_cc(7, "multiple_choice", "[CC2 #1] Which of the following is/are divisible by 4?\n(You may select more than 1 answer.)", "A, C, D",
       options=["104", "538", "716", "1244"], correct=[1, 3, 4])
add_cc(7, "multiple_choice", "[CC2 #2] Which of the following is/are divisible by 4?\n(You may select more than 1 answer.)", "A, B, C",
       options=["3908", "5496", "49 320", "59 174"], correct=[1, 2, 3])
add_cc(7, "short_answer", "[CC2 #3] 123♥ is a four-digit number which is divisible by 4. Write down all the possible value(s) of ♥.", "2, 6")
add_cc(7, "short_answer", "[CC2 #4] 34 5♦4 is a five-digit number which is divisible by 4. Write down all the possible value(s) of ♦.", "0, 2, 4, 6, 8")
# CC 3 (p.8)
add_cc(8, "multiple_choice", "[CC3 #1] Which of the following is/are divisible by 8?\n(You may select more than 1 answer.)", "C",
       options=["316", "4038", "7344", "9524"], correct=[3])
add_cc(8, "multiple_choice", "[CC3 #2] Which of the following is/are divisible by 8?\n(You may select more than 1 answer.)", "A, B, C",
       options=["26 088", "35 920", "97 296", "234 458"], correct=[1, 2, 3])
add_cc(8, "short_answer", "[CC3 #3] 13 23♥ is a five-digit number which is divisible by 8. Write down all the possible value(s) of ♥.", "2")
add_cc(8, "short_answer", "[CC3 #4] 42♦6 is a four-digit number which is divisible by 8. Write down all the possible value(s) of ♦.", "1, 5, 9")
# CC 4 (p.15)
add_cc(15, "short_answer", "[CC4 #1] Write down the first five multiples of each of the following numbers.\n(a) 8  (b) 12  (c) 17",
       "(a) 8, 16, 24, 32, 40\n(b) 12, 24, 36, 48, 60\n(c) 17, 34, 51, 68, 85")
add_cc(15, "short_answer", "[CC4 #2] Write down all the factors of each of the following numbers.\n(a) 15  (b) 20  (c) 36",
       "(a) 1, 3, 5, 15\n(b) 1, 2, 4, 5, 10, 20\n(c) 1, 2, 3, 4, 6, 9, 12, 18, 36")
# CC 5 (p.15)
add_cc(15, "single_choice", "[CC5 #1] Determine whether the following is true or false.\nThe 6th power of 4 is $6^4$.", "False", options=["True", "False"], correct=2)
add_cc(15, "single_choice", "[CC5 #2] Determine whether the following is true or false.\n$n^4$ is read as '$n$ to the power 4'.", "True", options=["True", "False"], correct=1)
add_cc(15, "single_choice", "[CC5 #3] Determine whether the following is true or false.\n$6^3 = 3 \\times 3 \\times 3 \\times 3 \\times 3 \\times 3$", "False", options=["True", "False"], correct=2)
add_cc(15, "short_answer", "[CC5 #4] Express in index notation: The 9th power of 7.", "$7^9$")
add_cc(15, "short_answer", "[CC5 #5] Express in index notation: The cube of 13.", "$13^3$")
# CC 6 (p.18)
add_cc(18, "short_answer", "[CC6 #1] Determine whether 123 is a prime number.", "No")
add_cc(18, "short_answer", "[CC6 #2] Determine whether 269 is a prime number.", "Yes")
add_cc(18, "short_answer", "[CC6 #3] Determine whether 467 is a prime number.", "Yes")
add_cc(18, "short_answer", "[CC6 #4] Determine whether 491 is a prime number.", "Yes")
# CC 7 (p.19)
add_cc(19, "short_answer", "[CC7 #1] Express 42 as a product of prime factors.", "$2 \\times 3 \\times 7$")
add_cc(19, "short_answer", "[CC7 #2] Express 110 as a product of prime factors.", "$2 \\times 5 \\times 11$")
add_cc(19, "short_answer", "[CC7 #3] Express 195 as a product of prime factors.", "$3 \\times 5 \\times 13$")
add_cc(19, "short_answer", "[CC7 #4] Express 357 as a product of prime factors.", "$3 \\times 7 \\times 17$")
# CC 8 (p.31)
add_cc(31, "single_choice", "[CC8 #1] Which of the following represents 'subtract 4 from 8'?", "C",
       options=["$4 + 8$", "$4 - 8$", "$8 - 4$", "$4 \\times 8$"], correct=3)
add_cc(31, "single_choice", "[CC8 #2] Which of the following is the sum of 6 and 2?", "C",
       options=["3", "4", "8", "12"], correct=3)
add_cc(31, "short_answer", "[CC8 #3] When 32 is divided by 3, the quotient is ____ and the remainder is ____.", "10; 2")
add_cc(31, "short_answer", "[CC8 #4] Write down the arithmetic expression and calculate the result: 9 times 6.", "$9 \\times 6$, 54")
add_cc(31, "short_answer", "[CC8 #5] Write down the arithmetic expression and calculate the result: Add 12 to 7.", "$7 + 12$, 19")
# CC 9 (p.37) — split #1-3 into 3 individual questions
add_cc(37, "short_answer", "[CC9 #1] The whole figure represents 1. Shade the region represented by $\\frac{1}{4}$.",
       "Shade 1 out of 4 equal parts of the circle. (作图涂色题，答案页略)", figure="cc9_q1.png")
add_cc(37, "short_answer", "[CC9 #2] The whole figure represents 1. Shade the region represented by $\\frac{2}{3}$.",
       "Shade 2 out of 3 equal parts of the circle. (作图涂色题，答案页略)", figure="cc9_q2.png")
add_cc(37, "short_answer", "[CC9 #3] The whole figure represents 1. Shade the region represented by $\\frac{5}{16}$.",
       "Shade 5 out of 16 equal small triangles. (作图涂色题，答案页略)", figure="cc9_q3.png")
add_cc(37, "single_choice", "[CC9 #4] Determine whether the following is true or false.\n$\\frac{7}{7}$ is a proper fraction.", "False", options=["True", "False"], correct=2)
add_cc(37, "single_choice", "[CC9 #5] Determine whether the following is true or false.\nIn $\\frac{4}{13}$, $13$ is the denominator.", "True", options=["True", "False"], correct=1)
add_cc(37, "single_choice", "[CC9 #6] Determine whether the following is true or false.\nImproper fractions are less than $1$.", "False", options=["True", "False"], correct=2)
# CC 10 (p.40)
add_cc(40, "short_answer", "[CC10 #1] Calculate $\\frac{4}{11} + \\frac{5}{11}$.", "$\\frac{9}{11}$")
add_cc(40, "short_answer", "[CC10 #2] Calculate $\\frac{7}{8} - \\frac{3}{8}$.", "$\\frac{1}{2}$")
add_cc(40, "short_answer", "[CC10 #3] Calculate $\\frac{3}{14} + \\frac{7}{14} + \\frac{5}{14}$.", "$\\frac{15}{14}$ (or $1\\frac{1}{14}$)")
add_cc(40, "short_answer", "[CC10 #4] Calculate $\\frac{12}{13} - \\frac{7}{13} - \\frac{2}{13}$.", "$\\frac{3}{13}$")
add_cc(40, "short_answer", "[CC10 #5] Calculate $\\frac{3}{5} + \\frac{4}{15}$.", "$\\frac{13}{15}$")
add_cc(40, "short_answer", "[CC10 #6] Calculate $\\frac{8}{9} + \\frac{11}{12}$.", "$\\frac{65}{36}$ (or $1\\frac{29}{36}$)")
add_cc(40, "short_answer", "[CC10 #7] Calculate $\\frac{3}{7} - \\frac{1}{4}$.", "$\\frac{5}{28}$")
add_cc(40, "short_answer", "[CC10 #8] Calculate $3\\frac{3}{4} - 2\\frac{2}{3}$.", "$1\\frac{1}{12}$ (or $\\frac{13}{12}$)")
# CC 11 (p.48)
add_cc(48, "short_answer", "[CC11 #1] Arrange the decimals in descending order using '$>$': $5.72, 3.14, 7.56$.", "$7.56 > 5.72 > 3.14$")
add_cc(48, "short_answer", "[CC11 #2] Arrange the decimals in descending order using '$>$': $4.5, 4.55, 4.15, 4.05$.", "$4.55 > 4.5 > 4.15 > 4.05$")
add_cc(48, "short_answer", "[CC11 #3] Arrange the decimals in descending order using '$>$': $0.1, 0.0001, 0.001, 0.01$.", "$0.1 > 0.01 > 0.001 > 0.0001$")

# ==================== 01.05 Discussion Corner (1 - 4) ====================
N = "01.05 Discussion Corner"
K = "discussion_corner"
cb.add(K, N, 1, 27, "Discussion Corner", "single_choice",
       "[DC1 #1] Consider the Open Problem on p. 1.2:\n*There are two consecutive even numbers. The sum of their H.C.F. and L.C.M. is 146. Find the two numbers.*\nIs 2 the common factor of all even numbers?",
       "Yes", options=["Yes", "No"], correct=1)
cb.add(K, N, 2, 27, "Discussion Corner", "short_answer",
       "[DC1 #2] Consider the following pairs of consecutive even numbers:\n4 and 6, 18 and 20, 124 and 126, 256 and 258.\n(a) Find the H.C.F. of each pair of consecutive even numbers.\n(b) Can you suggest any two consecutive even numbers such that their H.C.F. is different from the results in (a)?",
       "(a) 4 and 6: 2; 18 and 20: 2; 124 and 126: 2; 256 and 258: 2\n(b) No")
cb.add(K, N, 3, 27, "Discussion Corner", "short_answer",
       "[DC1 #3] Write down the H.C.F. of any two consecutive even numbers.", "2")
cb.add(K, N, 4, 27, "Discussion Corner", "short_answer",
       "[DC1 #4] Consider the two consecutive even numbers in the Open Problem (*There are two consecutive even numbers. The sum of their H.C.F. and L.C.M. is 146. Find the two numbers.*).\n(a) Write down the H.C.F. of the numbers. Hence, find the L.C.M. of the numbers.\n(b) Express the L.C.M. as a product of prime factors. (Give your answer in index notation.)\n(c) Find the numbers by considering the prime factors.",
       "(a) 2; 144\n(b) $2^4 \\times 3^2$\n(c) 16 and 18")

# ==================== 01.06 Consolidation (1 - 41) ====================
N = "01.06 Consolidation"
K = "consolidation"
cs_idx = 0
def add_cs(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cs_idx
    cs_idx += 1
    cb.add(K, N, cs_idx, pg, "Consolidation", qtype, st, an, options=options, correct=correct, figure=figure)

# C1 (p.11)
add_cs(11, "short_answer", "[C1 #1] Write down the smallest three-digit number which is divisible by 3.", "102")
add_cs(11, "short_answer", "[C1 #2] Write down all numbers from 214 to 296 which are divisible by 5.", "215, 220, 225, 230, 235, 240, 245, 250, 255, 260, 265, 270, 275, 280, 285, 290, 295")
add_cs(11, "short_answer", "[C1 #3] A number is greater than 3025. If the number is divisible by 8, find the smallest value of the number.", "3032")
add_cs(11, "single_choice", "[C1 #4] Which of the following numbers is divisible by both 9 and 10?", "B", options=["1809", "7560", "6102", "4350"], correct=2)
add_cs(11, "short_answer", "[C1 #5] Consider the numbers 2, 6, 0, 1. Use the above numbers to form a four-digit number which is divisible by 4.", "1260 / 2160 / 6012 / 2016 / 6120 / 1620")
add_cs(11, "short_answer", "[C1 #6] Consider the numbers 1, 3, 4, 5. Use three of the above numbers to form the largest three-digit number which is divisible by 6.", "534")
# C2 (p.19)
add_cs(19, "short_answer", "[C2 #1] Find the sum of the smallest factor and the largest factor of 234.", "235")
add_cs(19, "short_answer", "[C2 #2] If ♥ is a multiple of 12, write down two factors of ♥.", "1 / 2 / 3 / 4 / 6 / 12 (any two)")
add_cs(19, "short_answer", "[C2 #3] It is given that $432 = 2^m \\times 3^n$. Find the values of $m$ and $n$.", "$m = 4, n = 3$")
add_cs(19, "short_answer", "[C2 #4] Express $2 \\times 6 \\times 15$ as a product of prime factors. (Give your answer in index notation.)", "$2^2 \\times 3^2 \\times 5$")
# C3 (p.27)
add_cs(27, "short_answer", "[C3 #1] If the H.C.F. of ♠ and ♦ is 9, find all the common factors of ♠ and ♦.", "1, 3, 9")
add_cs(27, "short_answer", "[C3 #2] If the 5th common multiple of ♥ and ♣ is 145, find the L.C.M. of ♥ and ♣.", "29")
add_cs(27, "short_answer", "[C3 #3] (a) Find the L.C.M. of 16 and 24 by short division.\n(b) Find the first three common multiples of 16 and 24.", "(a) 48\n(b) 48, 96, 144")
add_cs(27, "short_answer", "[C3 #4] Find the H.C.F. and the L.C.M. of the following numbers.\n(a) $2^4 \\times 3^2$ and $2^2 \\times 3^2$\n(b) $2 \\times 3^2 \\times 5$ and $2^2 \\times 3^3 \\times 7$\n(c) $2^3 \\times 9$ and $3^2 \\times 10$", "(a) H.C.F. = 36, L.C.M. = 144\n(b) H.C.F. = 18, L.C.M. = 3780\n(c) H.C.F. = 18, L.C.M. = 360")
add_cs(27, "short_answer", "[C3 #5] Find the H.C.F. of 18 and 35.", "1")
add_cs(27, "short_answer", "[C3 #6] Find the L.C.M. of 1 and 24.", "24")
add_cs(27, "short_answer", "[C3 #7] (a) Find the product of the H.C.F. and the L.C.M. of 27 and 48.\n(b) Find the product of 27 and 48.\n(c) Are the results in (a) and (b) the same?", "(a) 1296\n(b) 1296\n(c) Yes")
# C4 (p.34)
add_cs(34, "short_answer", "[C4 #1] (a) Find the sum of 77 and 89.\n(b) Find the result of 83 minus 48.\n(c) Find the product of 16 and 11.\n(d) Find the quotient when 125 is divided by 25.", "(a) 166  (b) 35  (c) 176  (d) 5")
add_cs(34, "short_answer", "[C4 #2] Sam and Jenny calculate the same expression $[100 - (16 + 9)] \\times 3$. Whose work is correct?", "Jenny", figure="cons4_q2.png")
add_cs(34, "short_answer", "[C4 #3] Calculate $400 - 22 \\times 15$.", "70")
add_cs(34, "short_answer", "[C4 #4] Calculate $132 \\div 11 - 240 + 456$.", "228")
add_cs(34, "short_answer", "[C4 #5] Calculate $(247 - 97) \\div 15$.", "10")
add_cs(34, "short_answer", "[C4 #6] Calculate $(50 - 12) \\times (23 + 16 + 8)$.", "1786")
add_cs(34, "short_answer", "[C4 #7] Calculate $780 \\div \\{[43 - (28 + 12)] \\times 13\\} - 10$.", "10")
# C5 (p.44)
add_cs(44, "short_answer", "[C5 #1] Which of the following fractions is different from the others?\n$\\frac{4}{5}, \\frac{80}{100}, \\frac{25}{30}, \\frac{16}{20}$", "$\\frac{25}{30}$")
add_cs(44, "short_answer", "[C5 #2] Arrange $\\frac{3}{7}, \\frac{9}{13}$ and $\\frac{9}{17}$ in ascending order using the symbol '$<$'.", "$\\frac{3}{7} < \\frac{9}{17} < \\frac{9}{13}$")
add_cs(44, "short_answer", "[C5 #3] Calculate $4\\frac{3}{5} - 3\\frac{1}{2} + 1\\frac{1}{5}$.", "$2\\frac{3}{10}$ (or $\\frac{23}{10}$)")
add_cs(44, "short_answer", "[C5 #4] Calculate $3\\frac{5}{12} - \\left(\\frac{1}{6} + \\frac{3}{4}\\right)$.", "$2\\frac{1}{2}$ (or $\\frac{5}{2}$)")
add_cs(44, "short_answer", "[C5 #5] Calculate $\\frac{1}{2} - \\frac{3}{5} + \\frac{1}{4}$.", "$\\frac{3}{20}$")
add_cs(44, "short_answer", "[C5 #6] Calculate $\\frac{7}{8} \\times \\frac{48}{35} \\times 10$.", "12")
add_cs(44, "short_answer", "[C5 #7] Calculate $2\\frac{2}{15} \\div \\frac{4}{5} \\div \\frac{8}{9}$.", "3")
add_cs(44, "short_answer", "[C5 #8] Calculate $\\left(1\\frac{3}{8} - \\frac{3}{4}\\right) \\div \\frac{25}{16}$.", "$\\frac{2}{5}$")
# C6 (p.52)
add_cs(52, "single_choice", "[C6 #1] Determine whether the following is true or false.\n$0.047$ is a decimal in 2 decimal places.", "False", options=["True", "False"], correct=2)
add_cs(52, "single_choice", "[C6 #2] Determine whether the following is true or false.\n$5.06 = 5\\frac{3}{5}$", "False", options=["True", "False"], correct=2)
add_cs(52, "single_choice", "[C6 #3] Determine whether the following is true or false.\n$0.12 \\times 1.43 = 0.516$", "False", options=["True", "False"], correct=2)
add_cs(52, "short_answer", "[C6 #4] Calculate $3.1 + 2.7 + 6.25$.", "12.05")
add_cs(52, "short_answer", "[C6 #5] Calculate $9.3 - 6.07 - 3.14$.", "0.09")
add_cs(52, "short_answer", "[C6 #6] Calculate $5.2 - 7.83 + 4$.", "1.37")
add_cs(52, "short_answer", "[C6 #7] Calculate $6 \\div 2.5 \\times 4.2$.", "10.08")
add_cs(52, "short_answer", "[C6 #8] Calculate $19.965 \\div [2.75 \\times (2.8 + 3.8)]$.", "1.1")
add_cs(52, "short_answer", "[C6 #9] Calculate $\\left[8 - \\left(2.5 + 3\\frac{1}{4}\\right)\\right] \\div \\frac{2}{3}$.", "3.375")

# ==================== 01.07 Exercise 1.1 (1 - 29) ====================
N = "01.07 Exercise 1.1"
K = "ex1_1"
ex1_1_items = [
    (1, 11, "Warm-up", "short_answer",
     "Consider the following numbers.\n116, 373, 420, 1024, 4235, 8000, 56 265, 96 160\n(a) Write down all the numbers which are divisible by 2.\n(b) Write down all the numbers which are divisible by 5.\n(c) Write down all the numbers which are divisible by 10.",
     "(a) 116, 420, 1024, 8000, 96 160\n(b) 420, 4235, 8000, 56 265, 96 160\n(c) 420, 8000, 96 160", None, None, None),
    (2, 11, "Level 1", "short_answer",
     "Determine whether the following numbers are divisible by 4.\n(a) 328\n(b) 730\n(c) 4876\n(d) 5250",
     "(a) Yes  (b) No  (c) Yes  (d) No", None, None, None),
    (3, 11, "Level 1", "short_answer",
     "Determine whether the following numbers are divisible by 8.\n(a) 1262\n(b) 3480\n(c) 17 092\n(d) 34 568",
     "(a) No  (b) Yes  (c) No  (d) Yes", None, None, None),
    (4, 11, "Level 1", "short_answer",
     "Determine whether the following numbers are divisible by 3.\n(a) 924\n(b) 1731\n(c) 3658\n(d) 12 345",
     "(a) Yes  (b) Yes  (c) No  (d) Yes", None, None, None),
    (5, 12, "Level 1", "short_answer",
     "Determine whether the following numbers are divisible by 9.\n(a) 509\n(b) 3387\n(c) 6543\n(d) 42 456",
     "(a) No  (b) No  (c) Yes  (d) No", None, None, None),
    (6, 12, "Level 1", "short_answer",
     "Determine whether the following numbers are divisible by 6.\n(a) 333\n(b) 1128\n(c) 5042\n(d) 29 880",
     "(a) No  (b) Yes  (c) No  (d) Yes", None, None, None),
    (7, 12, "Level 1", "short_answer",
     "Write down the greatest three-digit number which is divisible by 5.", "995", None, None, None),
    (8, 12, "Level 1", "short_answer",
     "Write down the smallest five-digit number which is divisible by 9.", "10 008", None, None, None),
    (9, 12, "Level 1", "short_answer",
     "Write down all numbers from 407 to 433 which are divisible by 2.",
     "408, 410, 412, 414, 416, 418, 420, 422, 424, 426, 428, 430, 432", None, None, None),
    (10, 12, "Level 1", "short_answer",
     "How many numbers from 538 to 556 are divisible by 3?", "6", None, None, None),
    (11, 12, "Level 1", "short_answer",
     "△ is a number smaller than 694. If △ is divisible by 4, find the greatest value of △.", "692", None, None, None),
    (12, 12, "Level 1", "short_answer",
     "Find the number which is closest to 3126 and is divisible by 8.", "3128", None, None, None),
    (13, 12, "Level 1", "short_answer",
     "74 1♠6 is a five-digit number which is divisible by 4. Write down all the possible value(s) of ♠.",
     "1, 3, 5, 7, 9", None, None, None),
    (14, 12, "Level 1", "short_answer",
     "5♣64 is a four-digit number which is divisible by 8. Write down all the possible value(s) of ♣.",
     "0, 2, 4, 6, 8", None, None, None),
    (15, 12, "Level 1", "short_answer",
     "♥207 is a four-digit number which is divisible by 3. Write down all the possible value(s) of ♥.",
     "3, 6, 9", None, None, None),
    (16, 12, "Level 1", "short_answer",
     "9♦ 281 is a five-digit number which is divisible by 9. Write down all the possible value(s) of ♦.",
     "7", None, None, None),
    (17, 12, "Level 2", "multiple_choice",
     "Which of the following is/are divisible by both 5 and 8?\n(You may select more than 1 answer.)",
     "B, C", ["405", "960", "2280", "8752"], [2, 3], None),
    (18, 12, "Level 2", "multiple_choice",
     "Which of the following is/are divisible by both 4 and 3?\n(You may select more than 1 answer.)",
     "B, C, D", ["244", "840", "5328", "7572"], [2, 3, 4], None),
    (19, 12, "Level 2", "multiple_choice",
     "Which of the following is/are divisible by 9 but not divisible by 10?\n(You may select more than 1 answer.)",
     "C, D", ["450", "6972", "5328", "32 004"], [3, 4], None),
    (20, 12, "Level 2", "multiple_choice",
     "Which of the following is/are divisible by 3 but not divisible by 2?\n(You may select more than 1 answer.)",
     "A, D", ["5463", "7081", "23 562", "46 527"], [1, 4], None),
    (21, 13, "Level 2", "short_answer",
     "Determine whether each of the following is true or false.\n(a) If a number is divisible by 4, then the number must be divisible by 2.\n(b) If a number is divisible by 2, then the number must be divisible by 4.\n(c) If an even number is divisible by 3, then the number must be divisible by 6.\n(d) If the sum of all digits of a number is divisible by 6, then the number must be divisible by 6.",
     "(a) True  (b) False  (c) True  (d) False", None, None, None),
    (22, 13, "Level 2", "short_answer",
     "If 545● is a four-digit number which is divisible by 6, find all the possible value(s) of ●.", "4", None, None, None),
    (23, 13, "Level 2", "short_answer",
     "If 27 16▽ is a five-digit number which is divisible by 6, find all the possible value(s) of ▽.", "2, 8", None, None, None),
    (24, 13, "Level 2", "short_answer",
     "If 86 4♠♥ is a five-digit number which is divisible by both 4 and 5, find all the possible values of ♠ and ♥.",
     "♠ = 0, 2, 4, 6, 8; ♥ = 0", None, None, None),
    (25, 13, "Level 2", "short_answer",
     "If 4△6☆ is a four-digit number which is divisible by both 5 and 8, find all the possible values of △ and ☆.",
     "△ = 1, 3, 5, 7, 9; ☆ = 0", None, None, None),
    (26, 13, "Level 2", "short_answer",
     "5◇●3 is a four-digit number which is divisible by 9, and the values of ◇ and ● are smaller than 3. Find all the possible value(s) of the four-digit number.",
     "5013, 5103", None, None, None),
    (27, 13, "Level 2", "short_answer",
     "Consider the following numbers.\n4, 5, 8, 9\nUse the above numbers to form\n(a) the largest four-digit number which is divisible by 5,\n(b) the smallest four-digit number which is divisible by 8.",
     "(a) 9845  (b) 5984", None, None, None),
    (28, 13, "Level 2", "short_answer",
     "Consider the following numbers.\n2, 3, 4, 5\nUse three of the above numbers to form a three-digit number which is\n(a) divisible by 4,\n(b) divisible by 6.",
     "(a) 324 / 352 / 432 / 452 / 524 / 532\n(b) 234 / 324 / 342 / 354 / 432 / 534", None, None, None),
    (29, 13, "Challenging", "short_answer",
     "Consider the following cards.\nUse the above cards to form all three-digit numbers which are divisible by 3.",
     "123, 132, 213, 231, 312, 321, 237, 273, 327, 372, 723, 732", None, None, "ex1_1_q29.png"),
]
for qn, pg, lv, qt, st, an, opts, corr, fig in ex1_1_items:
    cb.add(K, N, qn, pg, lv, qt, st, an, options=opts, correct=corr, figure=fig)

# ==================== 01.08 Exercise 1.2 (1 - 23) ====================
N = "01.08 Exercise 1.2"
K = "ex1_2"
ex1_2_items = [
    (1, 20, "Warm-up",
     "Write down the first five multiples of each of the following numbers.\n(a) 21  (b) 30  (c) 42",
     "(a) 21, 42, 63, 84, 105\n(b) 30, 60, 90, 120, 150\n(c) 42, 84, 126, 168, 210"),
    (2, 20, "Warm-up",
     "Write down all the factors of each of the following numbers.\n(a) 34  (b) 44  (c) 53",
     "(a) 1, 2, 17, 34\n(b) 1, 2, 4, 11, 22, 44\n(c) 1, 53"),
    (3, 20, "Warm-up",
     "Express each of the following in index notation.\n(a) 9 to the power 7\n(b) The 13th power of 2",
     "(a) $9^7$\n(b) $2^{13}$"),
    (4, 20, "Warm-up",
     "Write down the first 10 prime numbers.", "2, 3, 5, 7, 11, 13, 17, 19, 23, 29"),
    (5, 20, "Warm-up",
     "Write down all the composite numbers which are less than 25.",
     "4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 22, 24"),
    (6, 20, "Level 1",
     "If 148 is the fourth multiple of ♦, find ♦.", "37"),
    (7, 20, "Level 1",
     "If 213 is the third multiple of △, find △.", "71"),
    (8, 20, "Level 1",
     "Write down the largest multiple of 91 which is smaller than 500.", "455"),
    (9, 20, "Level 1",
     "Write down the smallest multiple of 38 which is greater than 350.", "380"),
    (10, 20, "Level 1",
     "Find the value of each of the following expressions.\n(a) $2^3 \\times 3^2$\n(b) $2^2 \\times 3^4$\n(c) $7^3 \\times 5$\n(d) $3^3 \\times 11^2$",
     "(a) 72  (b) 324  (c) 1715  (d) 3267"),
    (11, 20, "Level 1",
     "Find the value of each of the following expressions.\n(a) $2^2 \\times 3^3 \\times 5$\n(b) $3^3 \\times 5^2 \\times 7$\n(c) $2^2 \\times 3^2 \\times 7^2$\n(d) $2^4 \\times 5^2 \\times 11$",
     "(a) 540  (b) 4725  (c) 1764  (d) 4400"),
    (12, 20, "Level 1",
     "Express the following expressions in index notation.\n(a) $3 \\times 3 \\times 7 \\times 7$\n(b) $3 \\times 3 \\times 3 \\times 3 \\times 5 \\times 5$\n(c) $2 \\times 2 \\times 2 \\times 5 \\times 5 \\times 13$\n(d) $5 \\times 5 \\times 7 \\times 11 \\times 11$",
     "(a) $3^2 \\times 7^2$\n(b) $3^4 \\times 5^2$\n(c) $2^3 \\times 5^2 \\times 13$\n(d) $5^2 \\times 7 \\times 11^2$"),
    (13, 20, "Level 1",
     "Determine whether each of the following is a prime number.\n(a) 108  (b) 117  (c) 241  (d) 397",
     "(a) No  (b) No  (c) Yes  (d) Yes"),
    (14, 20, "Level 1",
     "Determine whether each of the following is a prime number.\n(a) 447  (b) 509  (c) 583  (d) 619",
     "(a) No  (b) Yes  (c) No  (d) Yes"),
    (15, 21, "Level 1",
     "Express each of the following as a product of prime factors.\n(a) 30  (b) 154  (c) $10 \\times 11$  (d) $6 \\times 35$",
     "(a) $2 \\times 3 \\times 5$\n(b) $2 \\times 7 \\times 11$\n(c) $2 \\times 5 \\times 11$\n(d) $2 \\times 3 \\times 5 \\times 7$"),
    (16, 21, "Level 1",
     "Express each of the following numbers as a product of prime factors. (Give your answer in index notation.)\n(a) 45  (b) 108  (c) 168  (d) 363  (e) 432  (f) 729",
     "(a) $3^2 \\times 5$\n(b) $2^2 \\times 3^3$\n(c) $2^3 \\times 3 \\times 7$\n(d) $3 \\times 11^2$\n(e) $2^4 \\times 3^3$\n(f) $3^6$"),
    (17, 21, "Level 2",
     "Find the *difference* between the 3rd multiple and the 8th multiple of 14.", "70"),
    (18, 21, "Level 2",
     "Find the *sum* of all the factors of 104.", "210"),
    (19, 21, "Level 2",
     "If 6 is a factor of ♠, which of the following must NOT be a multiple of ♠?\n60, 86, 102, 144", "86"),
    (20, 21, "Level 2",
     "☆ and ◇ are two prime numbers. If ☆ $-$ ◇ $= 41$, find the values of ☆ and ◇.",
     "☆ = 43, ◇ = 2"),
    (21, 21, "Level 2",
     "Express each of the following numbers as a product of prime factors. (Give your answers in index notation.)\n(a) 1100  (b) 1323  (c) 2250  (d) 4312",
     "(a) $2^2 \\times 5^2 \\times 11$\n(b) $3^3 \\times 7^2$\n(c) $2 \\times 3^2 \\times 5^3$\n(d) $2^3 \\times 7^2 \\times 11$"),
    (22, 21, "Challenging",
     "Find the largest prime number that is less than 600.", "599"),
    (23, 21, "Challenging",
     "(a) How many factors does 30 have?\n(b) If ♠ is greater than 30, then ♠ must have more factors than 30. Do you agree? Explain your answer.",
     "(a) 8\n(b) No"),
]
for qn, pg, lv, st, an in ex1_2_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 01.09 Exercise 1.3 (1 - 25) ====================
N = "01.09 Exercise 1.3"
K = "ex1_3"
ex1_3_items = [
    (1, 28, "Warm-up",
     "Find the H.C.F. of the following numbers by short division.\n(a) 20 and 24\n(b) 15 and 25",
     "(a) 4  (b) 5", ["ex1_3_q01a.png", "ex1_3_q01b.png"]),
    (2, 28, "Warm-up",
     "Find the H.C.F. of the following numbers.\n(a) $2^3 \\times 3^4$ and $2^5 \\times 3$\n(b) $5^2 \\times 7^3$ and $2 \\times 5^4$\n(c) $3^3 \\times 7^3 \\times 11$ and $3^2 \\times 5 \\times 11^2$",
     "(a) 24  (b) 25  (c) 99", None),
    (3, 28, "Warm-up",
     "Find the L.C.M. of the following numbers by short division.\n(a) 8 and 12\n(b) 14 and 21",
     "(a) 24  (b) 42", ["ex1_3_q03a.png", "ex1_3_q03b.png"]),
    (4, 28, "Warm-up",
     "Find the L.C.M. of the following numbers. (Express the answer as a product of prime factors in index notation.)\n(a) $2^4 \\times 7^3$ and $2 \\times 7^5$\n(b) $3^2 \\times 5^3 \\times 7$ and $3^6 \\times 5^3 \\times 7^4$\n(c) $2 \\times 3^3 \\times 5^3$ and $2^2 \\times 3^2 \\times 11^2$",
     "(a) $2^4 \\times 7^5$\n(b) $3^6 \\times 5^3 \\times 7^4$\n(c) $2^2 \\times 3^3 \\times 5^3 \\times 11^2$", None),
    (5, 28, "Level 1",
     "Find the H.C.F. of the following numbers by short division.\n(a) 78 and 84\n(b) 90 and 420\n(c) 154 and 378\n(d) 350 and 875",
     "(a) 6  (b) 30  (c) 14  (d) 175", None),
    (6, 28, "Level 1",
     "(a) Find the H.C.F. of 24 and 36 by short division.\n(b) Find all the common factors of 24 and 36.",
     "(a) 12\n(b) 1, 2, 3, 4, 6, 12", None),
    (7, 28, "Level 1",
     "(a) Find the H.C.F. of 72 and 630 by short division.\n(b) How many common factors do 72 and 630 have?",
     "(a) 18  (b) 6", None),
    (8, 28, "Level 1",
     "Find the H.C.F. of the following numbers.\n(a) $5^2 \\times 6$ and $3 \\times 5$\n(b) $5^3 \\times 7^3 \\times 12$ and $2^3 \\times 7 \\times 25$",
     "(a) 15  (b) 700", None),
    (9, 29, "Level 1",
     "Find the H.C.F. of the following numbers by prime factorization.\n(a) 40 and 50\n(b) 90 and 135\n(c) 216 and 360\n(d) 338 and 520",
     "(a) 10  (b) 45  (c) 72  (d) 26", None),
    (10, 29, "Level 1",
     "Find the L.C.M. of each of the following numbers by short division.\n(a) 54 and 72\n(b) 28 and 126\n(c) 24 and 168\n(d) 140 and 196",
     "(a) 216  (b) 252  (c) 168  (d) 980", None),
    (11, 29, "Level 1",
     "(a) Find the L.C.M. of 28 and 42 by short division.\n(b) Find the largest common multiple of 28 and 42 which is less than 400.",
     "(a) 84  (b) 336", None),
    (12, 29, "Level 1",
     "(a) Find the L.C.M. of 12 and 56 by short division.\n(b) Find all the common multiples of 12 and 56 which lie between 200 and 700.",
     "(a) 168\n(b) 336, 504, 672", None),
    (13, 29, "Level 1",
     "Find the L.C.M. of the following numbers. (Express the answer as a product of prime factors in index notation.)\n(a) $2 \\times 3^4$ and $2^3 \\times 27$\n(b) $3^2 \\times 11 \\times 77$ and $3^2 \\times 5^2 \\times 49$",
     "(a) $2^3 \\times 3^4$\n(b) $3^2 \\times 5^2 \\times 7^2 \\times 11^2$", None),
    (14, 29, "Level 1",
     "Find the L.C.M. of the following numbers by prime factorization.\n(a) 56 and 70\n(b) 44 and 594\n(c) 75 and 450\n(d) 132 and 168",
     "(a) 280  (b) 1188  (c) 450  (d) 1848", None),
    (15, 29, "Level 2",
     "Find the H.C.F. of the following numbers by short division.\n(a) 12, 18 and 30\n(b) 24, 84 and 108\n(c) 98, 140 and 350\n(d) 385, 440 and 550",
     "(a) 6  (b) 12  (c) 14  (d) 55", None),
    (16, 29, "Level 2",
     "Find the H.C.F. of the following numbers by prime factorization.\n(a) 16, 72 and 96\n(b) 45, 75 and 150\n(c) 90, 270 and 315\n(d) 120, 300 and 480",
     "(a) 8  (b) 15  (c) 45  (d) 60", None),
    (17, 30, "Level 2",
     "Find the L.C.M. of the following numbers by short division.\n(a) 20, 30 and 50\n(b) 35, 63 and 147\n(c) 48, 81 and 135\n(d) 27, 180 and 200",
     "(a) 300  (b) 2205  (c) 6480  (d) 5400", None),
    (18, 30, "Level 2",
     "Find the L.C.M. of the following numbers by prime factorization.\n(a) 28, 36 and 45\n(b) 40, 50 and 80\n(c) 56, 84 and 196\n(d) 54, 126 and 162",
     "(a) 1260  (b) 400  (c) 1176  (d) 1134", None),
    (19, 30, "Level 2",
     "(a) Express 30 and 60 as products of prime factors.\n(b) If the L.C.M. of ◇ and 30 is 60, find all the possible value(s) of ◇.",
     "(a) $30 = 2 \\times 3 \\times 5$, $60 = 2^2 \\times 3 \\times 5$\n(b) 4, 12, 20, 60", None),
    (20, 30, "Level 2",
     "The H.C.F. of ♥ and 12 is 2. If ♥ is smaller than 12, find all the possible value(s) of ♥.",
     "2, 10", None),
    (21, 30, "Level 2",
     "Mary has 21 red balls and 56 blue balls. Each kind of balls are divided into some groups. If the numbers of balls in all the groups are the same, how many balls are there in each group at most?",
     "7", None),
    (22, 30, "Level 2",
     "Peter and John go to the library together today. Peter goes to the library every 9 days. John goes to the library every 12 days. At least how many days later they will go to the library on the same day?",
     "36 days", None),
    (23, 30, "Challenging",
     "The H.C.F. of 36 and ● is 12. The L.C.M. of 36 and ● is 504. Find ●.", "168", None),
    (24, 30, "Challenging",
     "The lengths of 3 *rods* are 315 mm, 450 mm and 540 mm respectively. David has cut all of them into some shorter rods and all the shorter rods have the same length. Find the maximum possible length of these shorter rods.",
     "45 mm", None),
    (25, 30, "Challenging",
     "Ken, Tom and Mat start at the same time in the same direction to run around a *stadium*. Ken completes a round in 60 seconds, Tom in 80 seconds and Mat in 72 seconds. If they start at the same position, after how many seconds will they meet again?",
     "720 seconds", "ex1_3_q25.png"),
]
for qn, pg, lv, st, an, fig in ex1_3_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 01.10 Exercise 1.4 (1 - 19) ====================
N = "01.10 Exercise 1.4"
K = "ex1_4"
ex1_4_items = [
    (1, 35, "Warm-up",
     "Write down the arithmetic expression of each of the following.\n(a) 20 minus 8\n(b) 13 plus 25\n(c) Dividing 98 by 2\n(d) 29 times 17",
     "(a) $20 - 8$\n(b) $13 + 25$\n(c) $98 \\div 2$\n(d) $29 \\times 17$"),
    (2, 35, "Warm-up",
     "Calculate the following expressions.\n(a) $58 + 64$\n(b) $92 - 75$\n(c) $14 \\times 15$\n(d) $96 \\div 12$",
     "(a) 122  (b) 17  (c) 210  (d) 8"),
    (3, 35, "Warm-up",
     "Calculate the following expressions.\n(a) $(123 + 456) \\times 0$\n(b) $0 + 789 \\times 1$",
     "(a) 0  (b) 789"),
    (4, 35, "Level 1",
     "Write down the arithmetic expression of each of the following and calculate the result.\n(a) The product of 15 and 12\n(b) The result of adding 49 to 53\n(c) The difference of 63 and 39\n(d) The quotient when 98 is divided by 14\n(e) The difference when 21 is subtracted from 80",
     "(a) $15 \\times 12$, 180\n(b) $53 + 49$, 102\n(c) $63 - 39$, 24\n(d) $98 \\div 14$, 7\n(e) $80 - 21$, 59"),
    (5, 35, "Level 1",
     "Calculate the following expressions.\n(a) $48 + 65 + 24$\n(b) $325 - 149 - 38$\n(c) $222 + 150 - 99$\n(d) $420 - 364 + 123$\n(e) $12 \\times 10 \\div 20$\n(f) $225 \\div 25 \\times 18$",
     "(a) 137  (b) 138  (c) 273  (d) 179  (e) 6  (f) 162"),
    (6, 35, "Level 1",
     "Calculate the following expressions.\n(a) $21 \\times 10 + 234$\n(b) $729 - 50 \\times 13$\n(c) $728 \\div 14 + 48$\n(d) $53 - 814 \\div 22$",
     "(a) 444  (b) 79  (c) 100  (d) 16"),
    (7, 35, "Level 1",
     "Calculate the following expressions.\n(a) $309 - 377 + 89$\n(b) $568 - 638 + 294$",
     "(a) 21  (b) 224"),
    (8, 35, "Level 1",
     "Calculate the following expressions.\n(a) $21 \\div 5 \\times 20$\n(b) $3 \\div 14 \\times 84$",
     "(a) 84  (b) 18"),
    (9, 35, "Level 1",
     "Calculate the following expressions.\n(a) $266 - (583 - 418)$\n(b) $11 \\times (867 - 778)$\n(c) $(900 - 133) \\div 59$\n(d) $720 \\div (127 + 113)$\n(e) $624 \\div (12 \\times 26)$\n(f) $486 \\div (117 \\div 13)$",
     "(a) 101  (b) 979  (c) 13  (d) 3  (e) 2  (f) 54"),
    (10, 36, "Level 2",
     "Calculate the following expressions.\n(a) $84 \\div 12 + 10 \\times 11$\n(b) $112 \\div 14 \\times 25 - 163$\n(c) $369 - 18 \\times 20 + 256$\n(d) $110 - 342 \\div 19 + 290$",
     "(a) 117  (b) 37  (c) 265  (d) 382"),
    (11, 36, "Level 2",
     "Calculate the following expressions.\n(a) $1200 \\div 6 - 385 + 201$\n(b) $278 - 305 + 630 \\div 21$\n(c) $758 - 18 \\times 60 + 400$\n(d) $35 \\times 30 - 1120 + 483$",
     "(a) 16  (b) 3  (c) 78  (d) 413"),
    (12, 36, "Level 2",
     "Calculate the following expressions.\n(a) $18 \\times 4 \\div 22 \\times 11$\n(b) $135 \\div 36 \\times 8 \\div 15$",
     "(a) 36  (b) 2"),
    (13, 36, "Level 2",
     "Calculate the following expressions.\n(a) $(18 + 17) \\times 8 - 179$\n(b) $206 + 350 \\div (123 - 98)$\n(c) $13 \\times (231 + 170 - 380)$\n(d) $95 - (700 - 78 \\times 8)$",
     "(a) 101  (b) 220  (c) 273  (d) 19"),
    (14, 36, "Level 2",
     "Calculate the following expressions.\n(a) $(72 + 10) - (108 - 72)$\n(b) $(136 - 94) \\times (64 - 44)$\n(c) $(624 - 174) \\div (15 \\times 10)$\n(d) $(248 + 152) \\div (480 \\div 24)$",
     "(a) 46  (b) 840  (c) 3  (d) 20"),
    (15, 36, "Level 2",
     "Calculate the following expressions.\n(a) $132 \\div [(72 - 61) \\times 3]$\n(b) $[357 - (372 - 255)] \\times 4$\n(c) $12 \\times [102 - (53 + 34)] - 99$\n(d) $[250 \\div (200 \\div 20) + 15] \\times 11$",
     "(a) 4  (b) 960  (c) 81  (d) 440"),
    (16, 36, "Level 2",
     "Calculate the following expressions.\n(a) $\\{102 - [100 - (126 - 48)]\\} \\div 8$\n(b) $11 \\times \\{200 - [60 + 5 \\times (14 + 10)]\\}$\n(c) $\\{[89 - (47 + 26)] \\div 4 + 3\\} \\times 14$\n(d) $144 \\div \\{240 \\div [4 \\times (38 - 18)]\\}$",
     "(a) 10  (b) 220  (c) 98  (d) 48"),
    (17, 36, "Level 2",
     "Write down the arithmetic expression of each of the following word sentences and calculate the result.\n(a) The product of 12 and the sum of 17 and 8.\n(b) Subtract the difference of 100 and 63 from the sum of 56 and 78.\n(c) Divide the sum of 20 and 24 by the difference of 18 and 7.\n(d) First divide 78 by 13, and then divide 120 by the quotient.",
     "(a) $12 \\times (17 + 8)$, 300\n(b) $(56 + 78) - (100 - 63)$, 97\n(c) $(20 + 24) \\div (18 - 7)$, 4\n(d) $120 \\div (78 \\div 13)$, 20"),
    (18, 36, "Challenging",
     "The price of an apple is \\$9. Mary paid \\$100 to buy 7 apples and an orange. If the change is \\$27, find the price of an orange.",
     "\\$10"),
    (19, 36, "Challenging",
     "A *craftsman* has 500 kg of wood. He uses 372 kg of wood to make 6 cupboards and uses the remaining wood to make chairs. If he needs 4 kg of wood to make a chair, find the total number of pieces of furniture he makes.",
     "38"),
]
for qn, pg, lv, st, an in ex1_4_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 01.11 Exercise 1.5 (1 - 28) ====================
N = "01.11 Exercise 1.5"
K = "ex1_5"
ex1_5_items = [
    (1, 45, "Warm-up",
     "In each of the following figures, what fraction of it is shaded?\n(a) Figure (a)\n(b) Figure (b)",
     "(a) $\\frac{3}{8}$  (b) $\\frac{2}{5}$", "ex1_5_q01.png"),
    (2, 45, "Warm-up",
     "Convert the following improper fractions into mixed numbers.\n(a) $\\frac{11}{3}$\n(b) $\\frac{21}{4}$\n(c) $\\frac{150}{11}$",
     "(a) $3\\frac{2}{3}$  (b) $5\\frac{1}{4}$  (c) $13\\frac{7}{11}$", None),
    (3, 45, "Warm-up",
     "Convert the following mixed numbers into improper fractions.\n(a) $2\\frac{1}{5}$\n(b) $3\\frac{2}{7}$\n(c) $5\\frac{9}{13}$",
     "(a) $\\frac{11}{5}$  (b) $\\frac{23}{7}$  (c) $\\frac{74}{13}$", None),
    (4, 45, "Warm-up",
     "Fill in the blanks.\n(a) $\\frac{5}{6} = \\frac{\\square}{54}$\n(b) $\\frac{1}{4} = \\frac{\\square}{120}$\n(c) $\\frac{9}{14} = \\frac{72}{\\square}$",
     "(a) 45  (b) 30  (c) 112", None),
    (5, 45, "Warm-up",
     "Simplify the following fractions to lowest terms.\n(a) $\\frac{8}{12}$\n(b) $\\frac{12}{30}$\n(c) $\\frac{75}{100}$",
     "(a) $\\frac{2}{3}$  (b) $\\frac{2}{5}$  (c) $\\frac{3}{4}$", None),
    (6, 45, "Level 1",
     "Arrange the following fractions in ascending order using the symbol '$<$'.\n$\\frac{1}{2}, \\frac{3}{5}, \\frac{11}{20}$",
     "$\\frac{1}{2} < \\frac{11}{20} < \\frac{3}{5}$", None),
    (7, 45, "Level 1",
     "Arrange the following fractions in descending order using the symbol '$>$'.\n$\\frac{2}{5}, \\frac{1}{3}, \\frac{3}{10}, \\frac{7}{20}$",
     "$\\frac{2}{5} > \\frac{7}{20} > \\frac{1}{3} > \\frac{3}{10}$", None),
    (8, 45, "Level 1",
     "Calculate the following expressions.\n(a) $\\frac{3}{11} + \\frac{7}{11}$\n(b) $\\frac{5}{6} - \\frac{1}{6}$\n(c) $2\\frac{7}{8} - \\frac{5}{8}$\n(d) $3\\frac{4}{7} - 1\\frac{2}{7}$",
     "(a) $\\frac{10}{11}$  (b) $\\frac{2}{3}$  (c) $2\\frac{1}{4}$ (or $\\frac{9}{4}$)  (d) $2\\frac{2}{7}$ (or $\\frac{16}{7}$)", None),
    (9, 45, "Level 1",
     "Calculate the following expressions.\n(a) $\\frac{1}{7} + \\frac{2}{7} + \\frac{4}{7}$\n(b) $\\frac{9}{11} - \\frac{3}{11} - \\frac{5}{11}$\n(c) $2\\frac{2}{5} + 1\\frac{4}{5} - 3\\frac{3}{5}$\n(d) $2\\frac{7}{8} - 2\\frac{5}{8} + \\frac{1}{8}$",
     "(a) 1  (b) $\\frac{1}{11}$  (c) $\\frac{3}{5}$  (d) $\\frac{3}{8}$", None),
    (10, 46, "Level 1",
     "Calculate the following expressions.\n(a) $\\frac{1}{2} + \\frac{1}{6}$\n(b) $\\frac{2}{3} - \\frac{2}{5}$\n(c) $5 - 2\\frac{2}{3}$\n(d) $2\\frac{1}{3} + 3\\frac{3}{4}$",
     "(a) $\\frac{2}{3}$  (b) $\\frac{4}{15}$  (c) $2\\frac{1}{3}$ (or $\\frac{7}{3}$)  (d) $6\\frac{1}{12}$ (or $\\frac{73}{12}$)", None),
    (11, 46, "Level 1",
     "Calculate the following expressions.\n(a) $\\frac{2}{5} + \\frac{4}{15} - \\frac{3}{5}$\n(b) $\\frac{3}{4} + 2\\frac{1}{2} + \\frac{5}{8}$\n(c) $4\\frac{7}{9} - \\frac{2}{3} + \\frac{5}{6}$\n(d) $3\\frac{3}{4} + 2\\frac{1}{5} - \\frac{13}{20}$\n(e) $9\\frac{4}{5} - 5\\frac{1}{4} - \\frac{1}{3}$\n(f) $6\\frac{1}{2} - 4\\frac{3}{7} + 5\\frac{2}{3}$",
     "(a) $\\frac{1}{15}$\n(b) $3\\frac{7}{8}$ (or $\\frac{31}{8}$)\n(c) $4\\frac{17}{18}$ (or $\\frac{89}{18}$)\n(d) $5\\frac{3}{10}$ (or $\\frac{53}{10}$)\n(e) $4\\frac{13}{60}$ (or $\\frac{253}{60}$)\n(f) $7\\frac{31}{42}$ (or $\\frac{325}{42}$)", None),
    (12, 46, "Level 1",
     "Calculate the following expressions.\n(a) $\\frac{3}{4} - \\left(\\frac{1}{12} + \\frac{3}{10}\\right)$\n(b) $4\\frac{5}{9} - \\left(3\\frac{2}{3} - \\frac{1}{2}\\right)$",
     "(a) $\\frac{11}{30}$  (b) $1\\frac{7}{18}$ (or $\\frac{25}{18}$)", None),
    (13, 46, "Level 1",
     "Calculate the following expressions.\n(a) $2\\frac{1}{15} - 1\\frac{2}{3}$\n(b) $9\\frac{1}{4} - 7\\frac{9}{10}$",
     "(a) $\\frac{2}{5}$  (b) $1\\frac{7}{20}$ (or $\\frac{27}{20}$)", None),
    (14, 46, "Level 1",
     "Calculate the following expressions.\n(a) $\\frac{5}{12} \\times \\frac{3}{10}$\n(b) $\\frac{3}{2} \\times \\frac{17}{6}$\n(c) $2\\frac{2}{3} \\times 1\\frac{3}{8}$\n(d) $4\\frac{1}{3} \\times \\frac{6}{13}$",
     "(a) $\\frac{1}{8}$  (b) $\\frac{17}{4}$ (or $4\\frac{1}{4}$)  (c) $\\frac{11}{3}$ (or $3\\frac{2}{3}$)  (d) 2", None),
    (15, 46, "Level 1",
     "Calculate the following expressions.\n(a) $\\frac{33}{14} \\div \\frac{11}{7}$\n(b) $14\\frac{7}{11} \\div 7$\n(c) $2\\frac{1}{3} \\div 3\\frac{1}{2}$\n(d) $4\\frac{3}{5} \\div 3\\frac{9}{20}$",
     "(a) $\\frac{3}{2}$ (or $1\\frac{1}{2}$)  (b) $\\frac{23}{11}$ (or $2\\frac{1}{11}$)  (c) $\\frac{2}{3}$  (d) $\\frac{4}{3}$ (or $1\\frac{1}{3}$)", None),
    (16, 46, "Level 2",
     "Calculate the following expressions.\n(a) $7\\frac{4}{9} - 3\\frac{5}{6} + 1\\frac{11}{18}$\n(b) $5\\frac{1}{5} - 3\\frac{1}{2} - \\frac{9}{10}$\n(c) $7\\frac{9}{10} - 5\\frac{13}{15} - 1\\frac{7}{20}$\n(d) $10\\frac{1}{2} - 8\\frac{3}{5} + 2\\frac{4}{7}$",
     "(a) $5\\frac{2}{9}$ (or $\\frac{47}{9}$)  (b) $\\frac{4}{5}$  (c) $\\frac{41}{60}$  (d) $4\\frac{33}{70}$ (or $\\frac{313}{70}$)", None),
    (17, 46, "Level 2",
     "Calculate the following expressions.\n(a) $\\frac{4}{9} - \\frac{7}{9} + \\frac{3}{8}$\n(b) $\\frac{7}{10} - 1\\frac{11}{30} + \\frac{11}{15}$\n(c) $3\\frac{5}{18} - 5\\frac{7}{12} + 2\\frac{7}{18}$\n(d) $1\\frac{1}{2} - 5\\frac{2}{3} + 4\\frac{2}{7}$",
     "(a) $\\frac{1}{24}$  (b) $\\frac{1}{15}$  (c) $\\frac{1}{12}$  (d) $\\frac{5}{42}$", None),
    (18, 46, "Level 2",
     "Calculate the following expressions.\n(a) $\\frac{24}{11} \\times \\frac{55}{36} \\times 2\\frac{1}{4}$\n(b) $2\\frac{5}{14} \\times 3\\frac{3}{22} \\times 1\\frac{7}{9}$\n(c) $\\frac{5}{9} \\div \\frac{7}{3} \\div 1\\frac{3}{7}$\n(d) $2\\frac{1}{12} \\div 5\\frac{5}{6} \\div 1\\frac{2}{7}$",
     "(a) $\\frac{15}{2}$ (or $7\\frac{1}{2}$)  (b) $\\frac{92}{7}$ (or $13\\frac{1}{7}$)  (c) $\\frac{1}{6}$  (d) $\\frac{5}{18}$", None),
    (19, 47, "Level 2",
     "Calculate the following expressions.\n(a) $\\frac{11}{12} \\times \\frac{64}{55} \\div 4$\n(b) $\\frac{15}{7} \\div \\frac{48}{35} \\times 4\\frac{4}{15}$\n(c) $1\\frac{8}{25} \\div \\frac{22}{7} \\times 6\\frac{2}{3}$\n(d) $3\\frac{1}{3} \\times 4\\frac{4}{5} \\div 6\\frac{6}{7}$",
     "(a) $\\frac{4}{15}$  (b) $\\frac{20}{3}$ (or $6\\frac{2}{3}$)  (c) $\\frac{14}{5}$ (or $2\\frac{4}{5}$)  (d) $\\frac{7}{3}$ (or $2\\frac{1}{3}$)", None),
    (20, 47, "Level 2",
     "Calculate the following expressions.\n(a) $\\frac{4}{3} \\times \\frac{9}{8} - 1\\frac{3}{10}$\n(b) $\\frac{7}{5} + 5\\frac{1}{10} \\times 2\\frac{11}{17}$\n(c) $2\\frac{5}{8} - 3\\frac{5}{21} \\div \\frac{17}{7}$\n(d) $3\\frac{5}{9} \\div 1\\frac{19}{21} + \\frac{3}{10}$",
     "(a) $\\frac{1}{5}$  (b) $\\frac{149}{10}$ (or $14\\frac{9}{10}$)  (c) $\\frac{31}{24}$ (or $1\\frac{7}{24}$)  (d) $\\frac{13}{6}$ (or $2\\frac{1}{6}$)", None),
    (21, 47, "Level 2",
     "Calculate the following expressions.\n(a) $3\\frac{3}{5} \\times \\left(6\\frac{2}{3} - \\frac{15}{4}\\right)$\n(b) $\\left(\\frac{9}{7} + \\frac{4}{3}\\right) \\div 4\\frac{5}{7}$",
     "(a) $\\frac{21}{2}$ (or $10\\frac{1}{2}$)  (b) $\\frac{5}{9}$", None),
    (22, 47, "Level 2",
     "Calculate the following expressions.\n(a) $2\\frac{2}{3} + \\frac{25}{12} \\div 2\\frac{1}{2} - 3\\frac{4}{9}$\n(b) $4\\frac{1}{2} - 3\\frac{1}{5} \\times \\frac{5}{8} \\div 3\\frac{1}{7}$",
     "(a) $\\frac{1}{18}$  (b) $\\frac{85}{22}$ (or $3\\frac{19}{22}$)", None),
    (23, 47, "Level 2",
     "Calculate the following expressions.\n(a) $\\left(3\\frac{5}{8} - \\frac{1}{6} \\times 4\\frac{1}{5}\\right) \\div \\frac{13}{20}$\n(b) $\\left(5\\frac{1}{6} - 2\\frac{3}{4}\\right) \\div \\left(\\frac{11}{14} + \\frac{5}{7}\\right)$\n(c) $\\frac{8}{13} \\times \\left[24\\frac{2}{15} - \\left(\\frac{26}{3} + \\frac{34}{5}\\right)\\right]$",
     "(a) $\\frac{9}{2}$ (or $4\\frac{1}{2}$)  (b) $\\frac{29}{18}$ (or $1\\frac{11}{18}$)  (c) $\\frac{16}{3}$ (or $5\\frac{1}{3}$)", None),
    (24, 47, "Level 2",
     "John paid \\$40 to buy a book and a pen. If the prices of the book and the pen are $\\$30\\frac{2}{5}$ and $\\$6\\frac{7}{10}$ respectively, find the change.",
     "$\\$2\\frac{9}{10}$ (or $\\$\\frac{29}{10}$)", None),
    (25, 47, "Level 2",
     "Peter bought 2 L orange juice yesterday. He drank $\\frac{3}{8}$ of the orange juice yesterday and drank 300 mL today. How much orange juice was left? (Express the answer in mL.)",
     "950 mL", None),
    (26, 47, "Challenging",
     "It is given that $\\frac{1}{11} > \\frac{1}{13} > \\frac{1}{15} > \\frac{1}{17}$. Arrange $\\frac{12}{13}, \\frac{16}{17}, \\frac{14}{15}$ and $\\frac{10}{11}$ in ascending order using the symbol '$<$'.",
     "$\\frac{10}{11} < \\frac{12}{13} < \\frac{14}{15} < \\frac{16}{17}$", None),
    (27, 47, "Challenging",
     "Calculate $6\\frac{3}{7} - 4\\frac{2}{5} \\times \\left[3\\frac{1}{3} \\div \\left(\\frac{1}{2} + \\frac{13}{6}\\right)\\right]$.",
     "$\\frac{13}{14}$", None),
    (28, 47, "Challenging",
     "Michael uses sticks and plastic balls to make a *framework* of a solid as shown in the figure. If a stick costs $\\$1\\frac{4}{5}$ and a plastic ball costs $\\$\\frac{9}{10}$, find the cost for making the framework.",
     "$\\$18\\frac{9}{10}$ (or $\\$\\frac{189}{10}$)", "ex1_5_q28.png"),
]
for qn, pg, lv, st, an, fig in ex1_5_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 01.12 Exercise 1.6 (1 - 23) ====================
N = "01.12 Exercise 1.6"
K = "ex1_6"
ex1_6_items = [
    (1, 53, "Warm-up",
     "Arrange the following decimals in ascending order using the symbol '$<$'.\n5.1, 5.13, 6.17, 6.13",
     "$5.1 < 5.13 < 6.13 < 6.17$", None),
    (2, 53, "Warm-up",
     "Arrange the following decimals in descending order using the symbol '$>$'.\n2.755, 2.75, 3.74, 3.56",
     "$3.74 > 3.56 > 2.755 > 2.75$", None),
    (3, 53, "Warm-up",
     "Convert the following decimals into fractions.\n(a) 4.8  (b) 10.02  (c) 9.375",
     "(a) $\\frac{24}{5}$ (or $4\\frac{4}{5}$)  (b) $\\frac{501}{50}$ (or $10\\frac{1}{50}$)  (c) $\\frac{75}{8}$ (or $9\\frac{3}{8}$)", None),
    (4, 53, "Warm-up",
     "Convert the following fractions into decimals.\n(a) $2\\frac{13}{20}$\n(b) $5\\frac{9}{250}$\n(c) $1\\frac{5}{16}$",
     "(a) 2.65  (b) 5.036  (c) 1.3125", None),
    (5, 53, "Level 1",
     "Calculate the following expressions.\n(a) $3.5 + 6.2$\n(b) $8.9 + 3.8$\n(c) $5.4 - 1.2$\n(d) $7.4 - 2.8$",
     "(a) 9.7  (b) 12.7  (c) 4.2  (d) 4.6", None),
    (6, 53, "Level 1",
     "Calculate the following expressions.\n(a) $5.5 + 4 + 3.22$\n(b) $2 - 0.51 - 1.48$\n(c) $8.7 + 1.3 - 7.63$\n(d) $4.03 - 2.85 + 3.93$",
     "(a) 12.72  (b) 0.01  (c) 2.37  (d) 5.11", None),
    (7, 53, "Level 1",
     "Calculate the following expressions.\n(a) $6.3 - 8.72 + 3.05$\n(b) $9 - 13.55 + 6.1$",
     "(a) 0.63  (b) 1.55", None),
    (8, 53, "Level 1",
     "Calculate the following expressions.\n(a) $7 - (1.23 + 4.56)$\n(b) $(2.3 - 1.9) + 5.04$\n(c) $(6.7 + 3.3) - 8.29$\n(d) $1.7 - (8 - 7.23)$",
     "(a) 1.21  (b) 5.44  (c) 1.71  (d) 0.93", None),
    (9, 53, "Level 1",
     "Calculate the following expressions.\n(a) $1.2 \\times 1.5$\n(b) $0.4 \\times 1.7$\n(c) $1.05 \\times 6.2$\n(d) $0.12 \\times 0.45$",
     "(a) 1.8  (b) 0.68  (c) 6.51  (d) 0.054", None),
    (10, 53, "Level 1",
     "Calculate the following expressions.\n(a) $81.28 \\div 32$\n(b) $3.5 \\div 17.5$\n(c) $0.3 \\div 3.75$\n(d) $10.2 \\div 2.125$",
     "(a) 2.54  (b) 0.2  (c) 0.08  (d) 4.8", None),
    (11, 53, "Level 1",
     "Calculate the following expressions.\n(a) $1.69 \\times 0.5 \\div 1.3$\n(b) $88.55 \\div 3.5 \\times 2.4$\n(c) $3.97 \\times (5 \\div 1.25)$\n(d) $9.4 \\div (3.2 \\times 4.7)$",
     "(a) 0.65  (b) 60.72  (c) 15.88  (d) 0.625", None),
    (12, 53, "Level 1",
     "Calculate the following expressions.\n(a) $10 + 3.1 - 2\\frac{1}{2}$\n(b) $2.9 - \\frac{3}{25} + 1.13$\n(c) $\\frac{1}{5} \\times 3.8$\n(d) $4.2 \\times \\frac{3}{7}$\n(e) $9.6 \\div \\frac{16}{25}$\n(f) $2\\frac{4}{9} \\div 5.5$",
     "(a) 10.6  (b) 3.91  (c) 0.76  (d) 1.8  (e) 15  (f) $\\frac{4}{9}$", None),
    (13, 54, "Level 2",
     "Calculate the following expressions.\n(a) $5.4 \\times 4.2 + 2.95$\n(b) $30 - 4.2 \\times 6.45$\n(c) $1.35 \\div 4.5 + 2.87$\n(d) $7.44 \\div 1.488 - 3.69$",
     "(a) 25.63  (b) 2.91  (c) 3.17  (d) 1.31", None),
    (14, 54, "Level 2",
     "Calculate the following expressions.\n(a) $(8.47 + 2.68) \\times 1.24$\n(b) $3.05 \\times (6.02 - 4.78)$\n(c) $(0.56 + 0.64) \\div 6.25$\n(d) $17.319 \\div (8.1 - 4.65)$",
     "(a) 13.826  (b) 3.782  (c) 0.192  (d) 5.02", None),
    (15, 54, "Level 2",
     "Calculate the following expressions.\n(a) $8.28 \\div \\frac{9}{4} + 7.32$\n(b) $6.8 - 3\\frac{1}{2} \\times \\frac{2}{5}$\n(c) $8\\frac{1}{3} \\times (7 - 4.9)$\n(d) $2.45 \\div \\left(6\\frac{1}{3} - 2\\frac{1}{4}\\right)$",
     "(a) 11  (b) 5.4  (c) 17.5  (d) 0.6", None),
    (16, 54, "Level 2",
     "Calculate the following expressions.\n(a) $6.72 \\times 3.5 + 5.3 - 27.9$\n(b) $3.7 - 2.52 + 5.32 \\div 13.3$\n(c) $6.34 - 2.55 \\times 3.7 + 4.1$\n(d) $4.89 - 21.25 \\div 3.4 + 2.31$\n(e) $4.3 \\times 1.5 + 2.6 \\div \\frac{4}{5}$\n(f) $4.2 \\times 3\\frac{5}{8} \\div 5.25 - 1.31$",
     "(a) 0.92  (b) 1.58  (c) 1.005  (d) 0.95  (e) 9.7  (f) 1.59", None),
    (17, 54, "Level 2",
     "Calculate the following expressions.\n(a) $(2.6 + 3.44) \\times 2.5 - 13.24$\n(b) $3.1 - 11.73 \\div (3.4 \\times 1.5)$\n(c) $(3.696 \\div 12.32 + 2.51) \\times 1.1$\n(d) $7.38 \\div \\left(\\frac{29}{4} \\times \\frac{78}{15} - 2.12\\right)$",
     "(a) 1.86  (b) 0.8  (c) 3.091  (d) 0.36", None),
    (18, 54, "Level 2",
     "Calculate the following expressions.\n(a) $(3.74 + 2.6) \\times (1.1 + 1.25)$\n(b) $(6 - 5.31) \\times (0.05 + 0.8)$\n(c) $(12.48 + 6.42) \\div (8.1 - 3.78)$\n(d) $(4.44 - 1.94) \\div \\left(20 - 4\\frac{3}{8}\\right)$",
     "(a) 14.899  (b) 0.5865  (c) 4.375  (d) 0.16", None),
    (19, 54, "Level 2",
     "Calculate the following expressions.\n(a) $3.21 \\div [0.6 \\times (3.72 + 1.28)]$\n(b) $[5.35 - (1.92 + 2.69)] \\times 10.05$\n(c) $2.67 \\div [3.2 \\times (2 - 1.625) \\div 4.8]$\n(d) $3.02 - \\left[\\frac{3}{2} \\div (17.54 + 13.71) + 2.06\\right]$",
     "(a) 1.07  (b) 7.437  (c) 10.68  (d) 0.912", None),
    (20, 54, "Level 2",
     "Mary buys a roll of *wrapping paper* for \\$50 and 4 pieces of blue *ribbon*. The total is \\$83.6. Find the price of each blue ribbon.",
     "\\$8.4", None),
    (21, 54, "Level 2",
     "A *copper wire* is 147.5 cm long. Steve cuts the copper wire into 7 pieces. If the length of each of the first 6 pieces is 22.6 cm, find the length of the remaining piece.",
     "11.9 cm", None),
    (22, 54, "Challenging",
     "A T-shirt costs \\$95.3. The price of the T-shirt is \\$14.9 higher than the total price of 6 *towels*. How much does Tom pay if he buys 2 towels?",
     "\\$26.8", None),
    (23, 54, "Challenging",
     "The length and the width of a rectangle are 3.8 cm and 2.4 cm respectively. If the length is increased by 2.7 cm and the width is decreased by 0.82 cm, find the new area of the rectangle.",
     "$10.27\\text{ cm}^2$", "ex1_6_q23.png"),
]
for qn, pg, lv, st, an, fig in ex1_6_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 01.13 Chapter Quiz (1 - 11) ====================
N = "01.13 Chapter Quiz"
K = "ch1_quiz"
quiz_tf = [
    (1, "If a number is divisible by 8, then it must be divisible by 4.", "True", 1),
    (2, "If ☆ is a factor of ◇, then ☆ is divisible by ◇.", "False", 2),
    (3, "If the H.C.F. of two numbers $A$ and $B$ is 1, then the L.C.M. of $A$ and $B$ must be $A \\times B$.", "True", 1),
    (4, "The sum of two proper fractions must be a proper fraction.", "False", 2),
]
for qn, stmt, an, corr in quiz_tf:
    cb.add(K, N, qn, 55, "True-or-false", "single_choice",
           f"Determine whether the following is true or false.\n{stmt}",
           an, options=["True", "False"], correct=corr)

quiz_mc = [
    (5, "The L.C.M. of $2^3 \\times 3$ and $2^2 \\times 3^4 \\times 5$ is", "D",
     ["$2^2 \\times 3$.", "$2^3 \\times 3^4$.", "$2^2 \\times 3 \\times 5$.", "$2^3 \\times 3^4 \\times 5$."], 4),
    (6, "241♥ and 6♥34 are four-digit numbers. If 241♥ is divisible by 6, then 6♥34 is divisible by", "A",
     ["3.", "4.", "8.", "9."], 1),
    (7, "Mrs. Li buys 2 L of milk. Her son drinks $\\frac{5}{8}$ of the milk and her daughter drinks $\\frac{1}{4}$ of the milk. Which of the following expressions can be used to find the amount of milk drunk?", "D",
     ["$\\frac{5}{8} + \\frac{1}{4}$", "$2 - \\frac{5}{8} - \\frac{1}{4}$", "$2 \\times \\frac{5}{8} \\times \\frac{1}{4}$", "$2 \\times \\frac{5}{8} + 2 \\times \\frac{1}{4}$"], 4),
]
for qn, st, an, opts, corr in quiz_mc:
    cb.add(K, N, qn, 55, "Multiple-choice", "single_choice", st, an, options=opts, correct=corr)

quiz_conv = [
    (8, "Find the H.C.F. and the L.C.M. of 28, 70 and 98. (5 marks)", "H.C.F. = 14, L.C.M. = 980"),
    (9, "Calculate the following expressions. (7 marks)\n(a) $290 - 137 \\times 4 + 716$\n(b) $[143 + 448 \\div (95 - 79)] \\times 13$", "(a) 458  (b) 2223"),
    (10, "Calculate the following expressions. (7 marks)\n(a) $2\\frac{5}{12} - 1\\frac{9}{16}$\n(b) $2\\frac{13}{18} \\div \\left(3\\frac{11}{15} \\times \\frac{35}{24}\\right)$", "(a) $\\frac{41}{48}$  (b) $\\frac{1}{2}$"),
    (11, "Calculate the following expressions. (5 marks)\n(a) $55.85 \\times (4.51 + 3.69)$\n(b) $3.66 - (6.12 \\div 8.5 + 1.17)$", "(a) 457.97  (b) 1.77"),
]
for qn, st, an in quiz_conv:
    cb.add(K, N, qn, 55, "Conventional", "short_answer", st, an)

# ==================== 01.14 Revision Exercise 1 (1 - 48) ====================
N = "01.14 Revision Exercise 1"
K = "rev1"
rev1_open = [
    (1, 56, "Level 1",
     "Consider the following numbers.\n123, 556, 3716, 5874, 76 764, 83 010\n(a) Write down all the numbers which are divisible by 4.\n(b) Write down all the numbers which are divisible by 3.",
     "(a) 556, 3716, 76 764\n(b) 123, 5874, 76 764, 83 010", None),
    (2, 56, "Level 1",
     "Consider the following numbers.\n296, 576, 5472, 5912, 43 668, 54 792\n(a) Write down all the numbers which are divisible by 8.\n(b) Write down all the numbers which are divisible by 9.",
     "(a) 296, 576, 5472, 5912, 54 792\n(b) 576, 5472, 43 668, 54 792", None),
    (3, 56, "Level 1",
     "72 ♥68 is a five-digit number. When 72 ♥68 is divided by 6, the remainder is 2. Find all possible value(s) of ♥.",
     "0, 3, 6, 9", None),
    (4, 56, "Level 1",
     "Find the first 4 multiples of the following numbers.\n(a) 13  (b) 34",
     "(a) 13, 26, 39, 52  (b) 34, 68, 102, 136", None),
    (5, 56, "Level 1",
     "Write down all the factors of the following numbers.\n(a) 56  (b) 108",
     "(a) 1, 2, 4, 7, 8, 14, 28, 56\n(b) 1, 2, 3, 4, 6, 9, 12, 18, 27, 36, 54, 108", None),
    (6, 56, "Level 1",
     "Determine whether each of the following is a prime number.\n(a) 161  (b) 283",
     "(a) No  (b) Yes", None),
    (7, 56, "Level 1",
     "Express each of the following numbers as a product of prime factors. (Give your answer in index notation.)\n(a) 270  (b) 392",
     "(a) $2 \\times 3^3 \\times 5$  (b) $2^3 \\times 7^2$", None),
    (8, 56, "Level 1",
     "Find the H.C.F. of the following numbers by short division.\n(a) 48 and 84  (b) 72 and 96",
     "(a) 12  (b) 24", None),
    (9, 56, "Level 1",
     "Find the L.C.M. of the following numbers by short division.\n(a) 26 and 65  (b) 18 and 189",
     "(a) 130  (b) 378", None),
    (10, 56, "Level 1",
     "Find the H.C.F. of the following numbers by prime factorization.\n(a) 24 and 156  (b) 100 and 150",
     "(a) 12  (b) 50", None),
    (11, 57, "Level 1",
     "Find the L.C.M. of the following numbers by prime factorization.\n(a) 30 and 130  (b) 216 and 324",
     "(a) 390  (b) 648", None),
    (12, 57, "Level 1",
     "Write down the arithmetic expression of each of the following word sentences and calculate the result.\n(a) Add 19 to 45, then multiply the sum by 4.\n(b) Subtract 25 from 37, then divide the difference by 3.",
     "(a) $(45 + 19) \\times 4$, 256\n(b) $(37 - 25) \\div 3$, 4", None),
    (13, 57, "Level 1",
     "Calculate the following expressions.\n(a) $388 - 124 - 79$\n(b) $48 - 132 + 210$\n(c) $56 \\times 25 \\div 70$\n(d) $180 - 116 \\div 4$",
     "(a) 185  (b) 126  (c) 20  (d) 151", None),
    (14, 57, "Level 1",
     "Calculate the following expressions.\n(a) $23 \\times (25 + 5)$\n(b) $240 \\div (120 \\div 24)$",
     "(a) 690  (b) 48", None),
    (15, 57, "Level 1",
     "Betty has \\$120. She needs \\$18 more to buy 6 pens. How much does each pen cost?",
     "\\$23", None),
    (16, 57, "Level 1",
     "Arrange the following fractions in descending order using the symbol '$>$'.\n$\\frac{10}{3}, \\frac{13}{4}, \\frac{7}{2}, \\frac{16}{5}$",
     "$\\frac{7}{2} > \\frac{10}{3} > \\frac{13}{4} > \\frac{16}{5}$", None),
    (17, 57, "Level 1",
     "Calculate the following expressions.\n(a) $\\frac{3}{8} + \\frac{7}{12}$\n(b) $3\\frac{1}{6} - 2\\frac{5}{9}$\n(c) $2\\frac{8}{15} - 3\\frac{4}{5} + 2\\frac{3}{10}$",
     "(a) $\\frac{23}{24}$  (b) $\\frac{11}{18}$  (c) $1\\frac{1}{30}$ (or $\\frac{31}{30}$)", None),
    (18, 57, "Level 1",
     "Calculate the following expressions.\n(a) $6\\frac{1}{4} \\times \\frac{12}{5}$\n(b) $\\frac{5}{12} \\div \\frac{7}{3} \\times 5\\frac{1}{4}$\n(c) $2\\frac{1}{4} \\times \\frac{5}{21} \\div 3\\frac{1}{3}$",
     "(a) 15  (b) $\\frac{15}{16}$  (c) $\\frac{9}{56}$", None),
    (19, 57, "Level 1",
     "Peter bought 15 rulers and gave $\\frac{1}{5}$ of them to a friend. How many rulers did his friend get?",
     "3", None),
    (20, 57, "Level 1",
     "Calculate the following expressions.\n(a) $2.1 + 6.3 - 4.8$\n(b) $4.3 - 7.89 + 5.12$",
     "(a) 3.6  (b) 1.53", None),
    (21, 57, "Level 1",
     "Calculate the following expressions.\n(a) $2.4 \\times 3.3 \\div 9.9$\n(b) $4.2 \\div 13.44 \\times 0.8$",
     "(a) 0.8  (b) 0.25", None),
    (22, 57, "Level 1",
     "Calculate the following expressions.\n(a) $0.35 \\times 8.2 - 1.56$\n(b) $(4.8 + 2.4) \\div 0.18$",
     "(a) 1.31  (b) 40", None),
    (23, 57, "Level 1",
     "The weight of a cat is 3.54 kg. The weight of a dog is 2.5 times that of the cat. Find the weight of the dog.",
     "8.85 kg", "rev1_q23.png"),
    (24, 58, "Level 2",
     "Find the H.C.F. of the following numbers by prime factorization.\n(a) 128, 144 and 192\n(b) 360, 450 and 855",
     "(a) 16  (b) 45", None),
    (25, 58, "Level 2",
     "Find the L.C.M. of the following numbers by prime factorization.\n(a) 108, 126 and 270\n(b) 105, 315 and 245",
     "(a) 3780  (b) 2205", None),
    (26, 58, "Level 2",
     "A cuboid with dimensions 250 cm by 175 cm by 75 cm is cut into several identical cubes such that no pieces of the cuboid are left.\n(a) Find the maximum possible volume of each cube.\n(b) From the result of (a), how many cubes can be cut?",
     "(a) $15\\,625\\text{ cm}^3$  (b) 210", "rev1_q26.png"),
    (27, 58, "Level 2",
     "Peter arranges some marbles in rows such that each row has the same number of marbles. If the marbles can be lined up in 12 rows, 16 rows or 18 rows, find the least possible number of the marbles.",
     "144", None),
    (28, 58, "Level 2",
     "Calculate the following expressions.\n(a) $163 \\times 132 - 163 \\times 32$\n(b) $(16 + 27) \\times 23 + 638$\n(c) $[169 + 12 \\times (67 - 28)] \\div 13$\n(d) $(43 + 27) \\times [131 - (108 - 49)]$\n(e) $[30 \\times 3 - (14 + 18) \\div 4] \\times 2 \\div 4$\n(f) $2 \\times \\{112 - [32 + 3 \\times (24 - 12)]\\} \\div 11$",
     "(a) 16 300  (b) 1627  (c) 49  (d) 5040  (e) 41  (f) 8", None),
    (29, 58, "Level 2",
     "There are 24 packs of cards. Each of the first 18 packs contains 30 cards and each of the remaining packs contains 39 cards. If all the cards are gathered and evenly distributed to 9 teenagers, find the number of cards that each teenager gets.",
     "86", None),
    (30, 58, "Level 2",
     "Calculate the following expressions.\n(a) $4\\frac{4}{5} \\times \\left(4\\frac{1}{12} \\div \\frac{14}{3}\\right)$\n(b) $\\left(1\\frac{1}{4} + 1\\frac{2}{3}\\right) \\div \\frac{5}{6}$",
     "(a) $\\frac{21}{5}$ (or $4\\frac{1}{5}$)  (b) $\\frac{7}{2}$ (or $3\\frac{1}{2}$)", None),
    (31, 59, "Level 2",
     "Calculate the following expressions.\n(a) $\\frac{1}{3} \\times \\frac{3}{5} + 1\\frac{1}{2} \\times \\frac{1}{3}$\n(b) $\\frac{3}{7} \\times \\left(\\frac{43}{10} - 4\\frac{1}{6}\\right) \\div \\frac{1}{5}$",
     "(a) $\\frac{7}{10}$  (b) $\\frac{2}{7}$", None),
    (32, 59, "Level 2",
     "Calculate the following expressions.\n(a) $\\left(7\\frac{1}{6} - 6\\frac{7}{8}\\right) \\div \\left(1\\frac{1}{6} \\times \\frac{7}{6} + \\frac{7}{12}\\right)$\n(b) $\\left[2\\frac{1}{6} - \\left(3\\frac{5}{16} - \\frac{35}{12}\\right)\\right] \\div \\left(\\frac{51}{20} \\times 1\\frac{2}{3}\\right)$",
     "(a) $\\frac{3}{20}$  (b) $\\frac{5}{12}$", None),
    (33, 59, "Level 2",
     "In a theme park, $\\frac{11}{20}$ of the visitors are adults, and the rest are children and elderly. It is given that the number of adults is 242.\n(a) Find the number of visitors in the theme park.\n(b) If $\\frac{19}{88}$ of the visitors are elderly, find the number of children.",
     "(a) 440  (b) 103", None),
    (34, 59, "Level 2",
     "Calculate the following expressions.\n(a) $1.63 - 0.84 \\div 0.4 + 1.89$\n(b) $5.5 \\times (2.04 + 1.95 \\div 6.5)$\n(c) $21 - \\left(7.3 + 8\\frac{2}{3}\\right) \\div \\frac{5}{6}$",
     "(a) 1.42  (b) 12.87  (c) 1.84", None),
    (35, 59, "Level 2",
     "Calculate the following expressions.\n(a) $(8.5 \\times 0.75 + 1.54 \\times 2.25) \\div 1.23$\n(b) $(4 - 2.28) \\times (5.1 - 7.8 + 3.15)$\n(c) $\\left(18.25 - 5\\frac{1}{2}\\right) \\div 3 \\times \\left(0.9 + \\frac{3}{2}\\right)$",
     "(a) 8  (b) 0.774  (c) 10.2", None),
    (36, 59, "Level 2",
     "Calculate the following expressions.\n(a) $(9.41 + 10.37) \\div [2.5 \\times (5.34 - 1.9)]$\n(b) $\\{2.35 + [12.6 - (3.5 - 0.62)] \\div 2.7\\} \\times 2.2$",
     "(a) 2.3  (b) 13.09", None),
    (37, 59, "Level 2",
     "The figure shows a rectangle and a trapezium.\n(a) (i) Find the areas of the rectangle and the trapezium.\n(ii) Which one has a greater area?\n(b) Find the difference between the areas of the rectangle and the trapezium.",
     "(a) (i) Rectangle: $4.71\\text{ cm}^2$, trapezium: $4.47\\text{ cm}^2$\n(ii) Rectangle\n(b) $0.24\\text{ cm}^2$", "rev1_q37.png"),
    (38, 59, "Challenging",
     "Calculate $\\left[5.76 - \\left(3.24 - 2\\frac{3}{5}\\right)\\right] \\div \\frac{8}{45} - 27.92$.",
     "0.88 (or $\\frac{22}{25}$)", None),
]
for qn, pg, lv, st, an, fig in rev1_open:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

rev1_mc = [
    (39, 60, "Which of the following is divisible by both 4 and 9?", "D", ["198", "408", "1746", "2916"], 4),
    (40, 60, "Which of the following is a prime factor of 98?", "B", ["1", "2", "14", "196"], 2),
    (41, 60, "Which of the following is a prime number?", "D", ["111", "161", "221", "389"], 4),
    (42, 60, "Which of the following pairs are of the same H.C.F.?\nI. 120 and 132\nII. 360 and 432\nIII. 204 and 228", "B",
     ["I and II only", "I and III only", "II and III only", "I, II and III"], 2),
    (43, 60, "The L.C.M. of 216, 252 and 450 is", "D",
     ["$2 \\times 3^2$.", "$2^3 \\times 3^3$.", "$2 \\times 3^2 \\times 5^2 \\times 7$.", "$2^3 \\times 3^3 \\times 5^2 \\times 7$."], 4),
    (44, 60, "The numbers of boys and girls are 64 and 80 respectively. The teacher arranges them to sit in several rows such that each row has the same number of students. Only boys or girls will be in each row. What is the largest number of students that could be in each row?", "D",
     ["4", "8", "12", "16"], 4),
    (45, 60, "$12 \\times [90 - (32 + 48) \\div 2] =$", "B", ["60.", "600.", "984.", "1072."], 2),
    (46, 60, "$\\frac{5}{8} \\div \\left(\\frac{1}{2} + \\frac{1}{3}\\right) =$", "B",
     ["$\\frac{1}{4}$.", "$\\frac{3}{4}$.", "$\\frac{25}{16}$.", "$\\frac{25}{48}$."], 2),
    (47, 60, "Which of the following is correct?", "B",
     [
         "$\\frac{9}{20} < 0.47 < 0.407 < \\frac{12}{25}$",
         "$0.407 < \\frac{9}{20} < 0.47 < \\frac{12}{25}$",
         "$\\frac{12}{25} < \\frac{9}{20} < 0.407 < 0.47$",
         "$0.47 < \\frac{12}{25} < 0.407 < \\frac{9}{20}$",
     ], 2),
    (48, 60, "$0.52 \\times 0.3 \\div 0.1 =$", "C", ["0.0156.", "0.156.", "1.56.", "15.6."], 3),
]
for qn, pg, st, an, opts, corr in rev1_mc:
    cb.add(K, N, qn, pg, "Multiple-choice", "single_choice", st, an, options=opts, correct=corr)

# ==================== 01.15 Investigation Task (1 - 3) ====================
N = "01.15 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 61, "Investigation Task", "short_answer",
       "Determine whether each of the following numbers is divisible by 7.\n(a) 671  (b) 896  (c) 2891  (d) 5964",
       "(a) No  (b) Yes  (c) Yes  (d) Yes", figure="inv1_q01.png")
cb.add(K, N, 2, 61, "Investigation Task", "short_answer",
       "(a) Verify that the following numbers are divisible by 7 by the divisibility test of 7.\n(i) 9506  (ii) 5761\n(b) Hence, write down an 8-digit number which is divisible by 7.",
       "(a) (i) $950 - 2 \\times 6 = 938$; $93 - 2 \\times 8 = 77$, which is divisible by $7$. $\\therefore 9506$ is divisible by $7$.\n(ii) $576 - 2 \\times 1 = 574$; $57 - 2 \\times 4 = 49$, which is divisible by $7$. $\\therefore 5761$ is divisible by $7$.\n(b) 95 065 761 (or other reasonable answers)",
       figure="inv1_q02.png")
cb.add(K, N, 3, 61, "Investigation Task", "short_answer",
       "Give a 17-digit number which is divisible by 7. (All digits from 1 to 9 inclusive must be included in the number.)",
       "21 896 406 357 777 777 (or other reasonable answers)")

cb.save("教图 创新数学 1A · Chapter 1 (Basic Computation)", update_manifest=False)
