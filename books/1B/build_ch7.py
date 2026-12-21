import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_figure_clean import crop_figure_clean
from crop_3x_tool import make_verification_sheets
from weixue_builder import ChapterBuilder

PDF_PATH = r"D:\work\agent\录题\docs\教图 创新数学【教材 英文版】\教图 创新数学【教材 英文版】 1B.pdf"
PAGES_3X = r"D:\work\agent\录题\workspaces\1B\pages_3x"
from crop_3x_tool import set_source
set_source(PDF_PATH, PAGES_3X)

FIG_DIR = r"D:\work\agent\录题\workspaces\1B\ch7\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Each tuple: (qid, page_3x, [x1, y1, x2, y2] in 0..1000, filename, desc, pad)
CROP_SPECS = [
    ("ch7_ex7_1_q04", 8, [150, 483, 735, 570], "ex7_1_q04.png", "Ex 7.1 Q4 rounding-down table", 16),
    ("ch7_ex7_1_q05", 8, [150, 610, 735, 705], "ex7_1_q05.png", "Ex 7.1 Q5 rounding-up table", 16),
    ("ch7_ex7_1_q09", 9, [148, 100, 848, 176], "ex7_1_q09.png", "Ex 7.1 Q9 round-down decimals table", 16),
    ("ch7_ex7_1_q10", 9, [148, 205, 848, 290], "ex7_1_q10.png", "Ex 7.1 Q10 round-up decimals table", 16),
    ("ch7_ex7_2_q01", 16, [150, 170, 670, 325], "ex7_2_q01.png", "Ex 7.2 Q1 significant figures table", 16),
    ("ch7_ex7_2_q06", 16, [145, 707, 868, 802], "ex7_2_q06.png", "Ex 7.2 Q6 significant figures table", 16),
    ("ch7_cons3_q01", 24, [145, 148, 668, 205], "cons3_q01.png", "Consolidation 3 Q1 visitors table", 16),
    ("ch7_cons3_q04", 24, [145, 495, 618, 552], "cons3_q04.png", "Consolidation 3 Q4 box weights table", 16),
    ("ch7_ex7_3_q05", 25, [100, 520, 622, 572], "ex7_3_q05.png", "Ex 7.3 Q5 car accidents table", 16),
    ("ch7_ex7_3_q08", 25, [100, 855, 598, 915], "ex7_3_q08.png", "Ex 7.3 Q8 shopping prices table", 16),
    ("ch7_ex7_3_q21", 27, [100, 605, 598, 700], "ex7_3_q21.png", "Ex 7.3 Q21 stationery prices table", 16),
    ("ch7_quiz_q06", 28, [215, 476, 560, 510], "ch7_quiz_q06.png", "Chapter Quiz 7 Q6 number line", 12),
    ("ch7_rev7_q25", 31, [565, 500, 850, 525], "rev7_q25.png", "Revision Exercise 7 Q25 number line", 12),
    ("ch7_inv_q01", 33, [100, 235, 478, 295], "inv_q01.png", "Investigation Task Q1 rice packing table", 16),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = crop_figure_clean(pg, box, os.path.join(FIG_DIR, fname), margin=pad)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1B\verify_sheets\verify_ch7",
    per_sheet=6,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(7, "07 Numerical Estimation", "ch7", "1B",
                    "教图 创新数学【教材 英文版】 1B", PDF_PATH)

# ==================== 07.01 Classwork (1 - 10) ====================
N = "07.01 Classwork"
K = "classwork"
cw_rows = [
    (1, 6, "(a) Round down 3607 to the nearest tens.\n(b) Round up 32 768.7 to the nearest thousands.\n(c) Round off 1987.64 to the nearest hundreds.",
     "(a) 3600  (b) 33 000  (c) 2000"),
    (2, 6, "(a) Round up 14.26 to 1 decimal place.\n(b) Round down 62.62 to the nearest integer.\n(c) Round off 1.038 46 to the nearest 0.001.",
     "(a) 14.3  (b) 62  (c) 1.038"),
    (3, 7, "(a) Express $\\frac{4}{11}$ as a decimal, correct to 2 decimal places.\n(b) Express $\\frac{2 \\times 1.5691 + 4.6725}{3}$ as a decimal, correct to 2 decimal places.",
     "(a) 4.73  (b) 2.60"),
    (4, 13, "(a) Round off 23 617 to 4 significant figures.\n(b) Round up 4016.68 to 2 significant figures.\n(c) Round down 508 805 to 3 significant figures.",
     "(a) 23 620  (b) 4100  (c) 508 000"),
    (5, 13, "(a) Express $\\frac{7}{17}$ as a decimal, correct to 3 significant figures.\n(b) Round up 0.002 386 to 2 significant figures.\n(c) Round down 640.8971 to 4 significant figures.",
     "(a) 0.412  (b) 0.0024  (c) 640.8"),
    (6, 14, "The total weight of 11 apples is 1.8 kg. Find the average weight of an apple, correct to 3 significant figures.", "0.164 kg"),
    (7, 21, "The numbers of citizens who donated blood over the past 5 weeks are 674, 414, 386, 435 and 242. Estimate the total number of citizens by rounding off each number to the nearest hundreds.", "2100"),
    (8, 22, "In a hall, all children are divided into 4 groups. There are 57 children in each group.\n(a) By rounding down the number of children in each group to the nearest tens, estimate the total number of children in the hall.\n(b) If there are 198 seats in the hall, do all children have a seat? Explain your answer.",
     "(a) 200  (b) No"),
    (9, 22, "The price of a pen is $\\$7.9$.\n(a) By rounding up the price of each pen to the nearest dollar, estimate the total price of 6 pens.\n(b) If Monica has $\\$50$, does she have enough money to buy 6 pens? Explain your answer.",
     "(a) $\\$48$  (b) Yes"),
    (10, 23, "The prices of a pack of lemon tea and a pack of soya milk are $\\$12.9$ and $\\$19.9$ respectively.\n(a) Cindy has $\\$30$. Using an appropriate estimation strategy, judge whether Cindy has enough money to buy 1 pack of lemon tea and 1 pack of soya milk.\n(b) Mr. Chan wants to buy 6 packs of lemon tea and 2 packs of soya milk. Suppose that Mr. Chan has $\\$120$. Using an appropriate estimation strategy, judge whether Mr. Chan has enough money to buy the required items.",
     "(a) No  (b) Yes"),
]
for qn, pg, st, an in cw_rows:
    cb.add(K, N, qn, pg, "Classwork", "short_answer", st, an, title_num=f"#7.{qn}")

# ==================== 07.02 Concept Check (1 - 38) ====================
N = "07.02 Concept Check"
K = "concept_check"
cc_idx = 0
def add_cc(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cc_idx
    cc_idx += 1
    cb.add(K, N, cc_idx, pg, "Concept Check", qtype, st, an,
           options=options, correct=correct, figure=figure)

# CC 1 (p.4)
add_cc(4, "short_answer", "[CC1 #1] In the number 3657, write down the digit with the place value ten.", "5")
add_cc(4, "short_answer", "[CC1 #2] In the number 48 925, write down the digit with the place value thousand.", "8")
add_cc(4, "short_answer", "[CC1 #3] In the number 1.098, write down the digit with the place value tenth.", "0")
add_cc(4, "short_answer", "[CC1 #4] In the number 209.0876, write down the digit with the place value thousandth.", "7")
add_cc(4, "short_answer", "[CC1 #5] In the number 962, write down the place value represented by the digit '9'.", "Hundred (or 100)")
add_cc(4, "short_answer", "[CC1 #6] In the number 89.013, write down the place value represented by the digit '9'.", "One (or 1)")
add_cc(4, "short_answer", "[CC1 #7] In the number 7685.19, write down the place value represented by the digit '9'.", "Hundredth (or 0.01)")
add_cc(4, "short_answer", "[CC1 #8] In the number 362.0009, write down the place value represented by the digit '9'.", "Ten-thousandth (or 0.0001)")
# CC 2 (p.5)
add_cc(5, "single_choice", "[CC2 #1] Round off 613 to the nearest hundreds. The result is", "A",
       options=["600.", "610.", "620.", "700."], correct=1)
add_cc(5, "single_choice", "[CC2 #2] Round up 120 to the nearest tens. The result is", "B",
       options=["110.", "120.", "130.", "200."], correct=2)
add_cc(5, "single_choice", "[CC2 #3] Round down 4307 to the nearest hundreds. The result is", "B",
       options=["4200.", "4300.", "4307.", "4400."], correct=2)
# CC 3 (p.10)
add_cc(10, "short_answer", "[CC3 #1] Write down the most significant figure in 237.", "2")
add_cc(10, "short_answer", "[CC3 #2] Write down the most significant figure in 5903.", "5")
add_cc(10, "short_answer", "[CC3 #3] Write down the most significant figure in 76 005.", "7")
add_cc(10, "short_answer", "[CC3 #4] Write down the number of significant figures in 4321.", "4")
add_cc(10, "short_answer", "[CC3 #5] Write down the number of significant figures in 20 034.", "5")
add_cc(10, "short_answer", "[CC3 #6] Write down the number of significant figures in 91.", "2")
# CC 4 (p.11)
add_cc(11, "short_answer", "[CC4 #1] Write down the most significant figure in 0.716.", "7")
add_cc(11, "short_answer", "[CC4 #2] Write down the most significant figure in 0.000 902.", "9")
add_cc(11, "short_answer", "[CC4 #3] Write down the most significant figure in 432.08.", "4")
add_cc(11, "short_answer", "[CC4 #4] Write down the number of significant figures in 0.002 22.", "3")
add_cc(11, "short_answer", "[CC4 #5] Write down the number of significant figures in 7.406.", "4")
add_cc(11, "short_answer", "[CC4 #6] Write down the number of significant figures in 0.010 509.", "5")
# CC 5 (p.12)
add_cc(12, "single_choice", "[CC5 #1] Suppose that 19 123 is rounded off to the nearest hundreds. The result is 19 100. It is", "B",
       options=["cor. to 2 sig. fig.", "cor. to 3 sig. fig.", "cor. to 4 sig. fig.", "cor. to 5 sig. fig."], correct=2)
add_cc(12, "single_choice", "[CC5 #2] Suppose that 40.252 is rounded down to 40.25. It is", "C",
       options=["cor. to 2 sig. fig.", "cor. to 3 sig. fig.", "cor. to 4 sig. fig.", "cor. to 5 sig. fig."], correct=3)
add_cc(12, "single_choice", "[CC5 #3] Round up 5813 to 1 significant figure. The result is", "D",
       options=["5000.", "5800.", "5900.", "6000."], correct=4)
# CC 6 (p.20)
cc6_ctx = "In a sports day, over 300 athletes participated in 15 events. An athlete won 4 gold medals and broke the 400 m race record by finishing the race in 48.78 s.\nDetermine whether each of the following underlined numbers is an estimated value or an exact value."
add_cc(20, "short_answer", "[CC6 #1] " + cc6_ctx + "\n300 athletes", "Estimated value")
add_cc(20, "short_answer", "[CC6 #2] 15 events", "Exact value")
add_cc(20, "short_answer", "[CC6 #3] 4 gold medals", "Exact value")
add_cc(20, "short_answer", "[CC6 #4] 48.78 s", "Estimated value")
add_cc(20, "short_answer", "[CC6 #5] Determine whether it is appropriate to perform estimation: Find the number of plastic bottles consumed in Hong Kong in a year.", "Yes")
add_cc(20, "short_answer", "[CC6 #6] Determine whether it is appropriate to perform estimation: Find the number of bacteria in a room.", "Yes")
add_cc(20, "short_answer", "[CC6 #7] Determine whether it is appropriate to perform estimation: Find the numbers of votes of every candidate in an election.", "No")
add_cc(20, "short_answer", "[CC6 #8] Determine whether it is appropriate to perform estimation: Find the thickness of a book.", "Yes")
add_cc(20, "short_answer", "[CC6 #9] Determine whether it is appropriate to perform estimation: Find the capacity of a cup.", "Yes")
add_cc(20, "short_answer", "[CC6 #10] Determine whether it is appropriate to perform estimation: Find the distance between Hong Kong and Singapore.", "Yes")
# CC 7 (p.34)
add_cc(34, "short_answer", "[CC7 #1] The weights (in kg) of 6 children are 29, 32, 28, 33, 33 and 27. Estimate the total weight of these children.", "180 kg")
add_cc(34, "short_answer", "[CC7 #2] The monthly salaries (in $\$) of 7 staff members in a department of a company are 17 600, 18 400, 18 700, 17 100, 18 500, 29 800 and 39 800. Estimate the total monthly salary of these staff members.", "$\\$160\\,000$")

# ==================== 07.03 Discussion Corner (1 - 5) ====================
N = "07.03 Discussion Corner"
K = "discussion_corner"
cb.add(K, N, 1, 14, "Discussion Corner", "short_answer",
       "[DC1 #1] Round off each of the following numbers to 2 significant figures.\n(a) 1.23\n(b) 1.206\n(c) 1.15\n(d) 1.249\n(e) 1.1555\n(f) 1.1958",
       "(a) 1.2\n(b) 1.2\n(c) 1.2\n(d) 1.2\n(e) 1.2\n(f) 1.2")
cb.add(K, N, 2, 14, "Discussion Corner", "short_answer",
       "[DC1 #2] Round off each of the following numbers to 3 significant figures.\n(a) 1.203\n(b) 1.2006\n(c) 1.1999\n(d) 1.2049\n(e) 1.195\n(f) 1.1958",
       "(a) 1.20\n(b) 1.20\n(c) 1.20\n(d) 1.20\n(e) 1.20\n(f) 1.20")
cb.add(K, N, 3, 14, "Discussion Corner", "short_answer",
       "[DC1 #3] When a number $x$ is rounded off to 2 significant figures, the result is 1.2.\n(a) Using the results of Q1, write down the least possible value of $x$.\n(b) What is the difference between 1.2 and the value in Q3(a)?",
       "(a) 1.15\n(b) 0.05")
cb.add(K, N, 4, 14, "Discussion Corner", "short_answer",
       "[DC1 #4] When a number $y$ is rounded off to 3 significant figures, the result is 1.20.\n(a) Using the results of Q2, write down the least possible value of $y$.\n(b) What is the difference between 1.20 and the value in Q4(a)?",
       "(a) 1.195\n(b) 0.005")
cb.add(K, N, 5, 14, "Discussion Corner", "short_answer",
       "[DC1 #5] Consider decimals with different numbers of zeros at the last digits, such as 1.2, 1.20, 1.200 and 1.2000.\n(a) Write down the corresponding numbers of significant figures of 1.2, 1.20, 1.200 and 1.2000.\n(b) According to the results of Q3 and Q4, what can you conclude about the numbers of significant figures and the accuracy of the numbers?",
       "(a) 2, 3, 4, 5\n(b) The more significant figures a number has, the more accurate the number is.")

# ==================== 07.04 Consolidation (1 - 15) ====================
N = "07.04 Consolidation"
K = "consolidation"
cs_idx = 0
def add_cs(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cs_idx
    cs_idx += 1
    cb.add(K, N, cs_idx, pg, "Consolidation", qtype, st, an,
           options=options, correct=correct, figure=figure)

# C1 (p.7)
add_cs(7, "short_answer", "[C1 #1] Round off 9098.825 to\n(a) the nearest hundreds,\n(b) the nearest tenths,\n(c) 2 decimal places.",
       "(a) 9100\n(b) 9098.8\n(c) 9098.83")
add_cs(7, "short_answer", "[C1 #2] (a) Round off 38 555 to the nearest thousands.\n(b) Round up 38 555 to the nearest tens.\n(c) Round down 38 555 to the nearest hundreds.",
       "(a) 39 000\n(b) 38 560\n(c) 38 500")
add_cs(7, "short_answer", "[C1 #3] (a) Round off 38 000 to the nearest thousands.\n(b) Round up 38 000 to the nearest tens.\n(c) Round down 38 000 to the nearest hundreds.",
       "(a) 38 000\n(b) 38 000\n(c) 38 000")
add_cs(7, "short_answer", "[C1 #4] (a) Round down 2.007 to the nearest hundredths.\n(b) Round up 2.007 to 1 decimal place.",
       "(a) 2.00\n(b) 2.1")
add_cs(7, "short_answer", "[C1 #5] The population of Hong Kong in mid-2016 was about 7 336 600.\n(a) Round up the figure to the nearest ten thousands.\n(b) Round off the figure to the nearest hundred thousands.",
       "(a) 7 340 000\n(b) 7 300 000")
# C2 (p.15)
add_cs(15, "short_answer", "[C2 #1] Write down the number of significant figures in each of the following numbers.\n(a) 2000 (cor. to the nearest integer)\n(b) 2000 (cor. to the nearest tens)\n(c) 2000 (cor. to the nearest hundreds)",
       "(a) 4\n(b) 3\n(c) 2")
add_cs(15, "short_answer", "[C2 #2] Write down the number of significant figures in each of the following numbers.\n(a) 0.3455\n(b) 0.034 55\n(c) 0.034 550",
       "(a) 4\n(b) 4\n(c) 5")
add_cs(15, "short_answer", "[C2 #3] Round off 23 456 to\n(a) 2 significant figures,\n(b) 3 significant figures,\n(c) 4 significant figures.",
       "(a) 23 000\n(b) 23 500\n(c) 23 460")
add_cs(15, "short_answer", "[C2 #4] Round off 0.008 901 to\n(a) 1 significant figure,\n(b) 2 significant figures,\n(c) 3 significant figures.",
       "(a) 0.009\n(b) 0.0089\n(c) 0.008 90")
add_cs(15, "short_answer", "[C2 #5] (a) Round off 7689.95 to 3 significant figures.\n(b) Round down 7689.95 to 2 significant figures.\n(c) Round up 7689.95 to 5 significant figures.",
       "(a) 7690\n(b) 7600\n(c) 7690.0")
add_cs(15, "short_answer", "[C2 #6] The thickness of a piece of paper is 0.000 116 m.\n(a) Round off the figure to 2 significant figures in the unit m.\n(b) Rewrite the answer in (a) in the unit mm. How many significant figures does it have?",
       "(a) 0.000 12 m\n(b) 0.12 mm, 2")
# C3 (p.24)
add_cs(24, "short_answer", "[C3 #1] The following shows the numbers of visitors to a theme park in 2019: 1st quarter 136.8 thousand, 2nd quarter 113.2 thousand, 3rd quarter 156.7 thousand, 4th quarter 142.4 thousand. Estimate the total number of visitors to the theme park in 2019 by rounding off the number of visitors in each quarter to 2 significant figures.",
       "550 thousand", figure="cons3_q01.png")
add_cs(24, "short_answer", "[C3 #2] The price of a chair is $\\$188$. By rounding up the figure to the nearest $\\$10$, the estimated total price of 5 chairs is $\\$190 \\times 5 = \\$950$. Mr. Cheung has $\\$1000$. Does he have enough money to buy 5 chairs?",
       "Yes")
add_cs(24, "short_answer", "[C3 #3] The prices of three gifts are $\\$168$, $\\$225$ and $\\$153$.\n(a) By rounding down the price of each gift to the nearest $\\$10$, estimate the total price of the three gifts.\n(b) Miss Chan has $\\$500$. Does she have enough money to buy all gifts? Explain your answer.",
       "(a) $\\$530$\n(b) No")
add_cs(24, "short_answer", "[C3 #4] Mr. Cheung has 4 small boxes, 4 medium boxes and 8 large boxes. The weight of each kind of box is: small 39.8 kg, medium 57.2 kg, large 73.5 kg. Using an appropriate estimation strategy, judge whether the total weight of the boxes exceeds 1000 kg.",
       "No", figure="cons3_q04.png")

# ==================== 07.05 Exercise 7.1 (1 - 18) ====================
N = "07.05 Exercise 7.1"
K = "ex7_1"
ex7_1_items = [
    (1, 8, "Warm-up", "short_answer",
     "Write down the place value of '9' in each of the following numbers.\n(a) 7900\n(b) 290 381 564\n(c) 15.0298\n(d) 0.008 98",
     "(a) Hundred (or 100)\n(b) Ten million (or 10 000 000)\n(c) Thousandth (or 0.001)\n(d) Ten-thousandth (or 0.0001)", None),
    (2, 8, "Warm-up", "short_answer",
     "Determine whether each of the following numbers is rounded up or rounded down.\n(a) 2512 to the nearest hundreds $\\to$ 2600\n(b) 308 to the nearest tens $\\to$ 300\n(c) 86.7255 to the nearest thousandths $\\to$ 86.725\n(d) 0.4023 to the nearest tenths $\\to$ 0.5",
     "(a) Rounded up\n(b) Rounded down\n(c) Rounded down\n(d) Rounded up", None),
    (3, 8, "Warm-up", "short_answer",
     "Determine whether each of the following numbers is rounded off correctly.\n(a) $3824 = 3820$ (cor. to the nearest 10)\n(b) $93\\,652 = 94\\,000$ (cor. to the nearest 100)\n(c) $2.0088 = 2.01$ (cor. to the nearest 0.1)\n(d) $0.3888 = 0.39$ (cor. to the nearest 0.01)",
     "(a) Yes\n(b) No\n(c) No\n(d) Yes", None),
    (4, 8, "Level 1", "short_answer",
     "Round down each of the following numbers to the nearest indicated places. (Tens, Hundreds, Thousands)\n(a) 12 803\n(b) 5200\n(c) 2895.45",
     "(a) 12 800, 12 800, 12 000\n(b) 5200, 5200, 5000\n(c) 2890, 2800, 2000", "ex7_1_q04.png"),
    (5, 8, "Level 1", "short_answer",
     "Round up each of the following numbers to the nearest indicated places. (Tens, Hundreds, Thousands)\n(a) 10 925\n(b) 7010\n(c) 4135.79",
     "(a) 10 930, 11 000, 11 000\n(b) 7010, 7100, 8000\n(c) 4140, 4200, 5000", "ex7_1_q05.png"),
    (6, 8, "Level 1", "short_answer",
     "(a) Round off 349 992.25 to the nearest tens.\n(b) Round off 349 992.25 to the nearest ten thousands.\n(c) Round off 349 992.25 to the nearest thousands.",
     "(a) 349 990\n(b) 350 000\n(c) 350 000", None),
    (7, 8, "Level 1", "short_answer",
     "(a) Round down 9215 to the nearest tens.\n(b) Round down 9215 to the nearest hundreds.\n(c) Round down 9215 to the nearest thousands.",
     "(a) 9210\n(b) 9200\n(c) 9000", None),
    (8, 8, "Level 1", "short_answer",
     "(a) Round down 19 053.78 to the nearest hundreds.\n(b) Round up 19 053.78 to the nearest ten thousands.\n(c) Round off 19 053.78 to the nearest integer.",
     "(a) 19 000\n(b) 20 000\n(c) 19 054", None),
    (9, 9, "Level 1", "short_answer",
     "Round down each of the following numbers to the nearest indicated places. (Ones / Integer, Tenths, Hundredths, Thousandths)\n(a) 2.305 68\n(b) 308.9825",
     "(a) 2, 2.3, 2.30, 2.305\n(b) 308, 308.9, 308.98, 308.982", "ex7_1_q09.png"),
    (10, 9, "Level 1", "short_answer",
     "Round up each of the following numbers to the nearest indicated places. (Ones / Integer, Tenths, Hundredths, Thousandths)\n(a) 10.0702\n(b) 419.2938",
     "(a) 11, 10.1, 10.08, 10.071\n(b) 420, 419.3, 419.30, 419.294", "ex7_1_q10.png"),
    (11, 9, "Level 1", "short_answer",
     "(a) Round up 1058.405 to the nearest integer.\n(b) Round down 5.8588 to 2 decimal places.\n(c) Round off 4.095 96 to the nearest 0.0001.",
     "(a) 1059\n(b) 5.85\n(c) 4.0960", None),
    (12, 9, "Level 1", "short_answer",
     "(a) Round down 2.812 to the nearest integer.\n(b) Round up 0.000 829 75 to 5 decimal places.\n(c) Round off 15.5998 to the nearest 0.001.",
     "(a) 2\n(b) 0.000 83\n(c) 15.600", None),
    (13, 9, "Level 1", "short_answer",
     "Sara cycles 200 m in 10.939 s.\n(a) Round off the time to 2 decimal places.\n(b) Round down the time to the nearest 0.1 s.",
     "(a) 10.94 s\n(b) 10.9 s", None),
    (14, 9, "Level 1", "short_answer",
     "The storage of water in Plover Cove Reservoir on 1 September 2018 was 214.703 million cubic metres.\n(a) Round up the figure to the nearest million cubic metres.\n(b) Round off the figure to the nearest 0.01 million cubic metres.",
     "(a) 215 million cubic metres\n(b) 214.70 million cubic metres", None),
    (15, 9, "Level 2", "short_answer",
     "Round down 4985.6800 to\n(a) the nearest thousands,\n(b) 3 decimal places.",
     "(a) 4000\n(b) 4985.680", None),
    (16, 9, "Level 2", "short_answer",
     "Round up 29 985.9948 to\n(a) the nearest hundreds,\n(b) 2 decimal places.",
     "(a) 30 000\n(b) 29 986.00", None),
    (17, 9, "Level 2", "short_answer",
     "Express each of the following as a decimal, correct to 3 decimal places.\n(a) $\\frac{4}{13}$\n(b) $\\frac{2.75 + 3.94}{9}$",
     "(a) 0.308\n(b) 0.743", None),
    (18, 9, "Level 2", "short_answer",
     "Express each of the following as a decimal, correct to 4 decimal places.\n(a) $\\frac{2}{7} + \\frac{5}{6}$\n(b) $\\frac{5}{8} \\times \\frac{9}{11}$",
     "(a) 1.1190\n(b) 0.5114", None),
]
for qn, pg, lv, qt, st, an, fig in ex7_1_items:
    cb.add(K, N, qn, pg, lv, qt, st, an, figure=fig)

# ==================== 07.06 Exercise 7.2 (1 - 28) ====================
N = "07.06 Exercise 7.2"
K = "ex7_2"
ex7_2_items = [
    (1, 16, "Warm-up", "short_answer",
     "Complete the following table. (Most significant figure, Number of significant figures)\n(a) 3725\n(b) 623\n(c) 51 008\n(d) 0.19\n(e) 0.4313\n(f) 0.762",
     "(a) 3, 4\n(b) 6, 3\n(c) 5, 5\n(d) 1, 2\n(e) 4, 4\n(f) 7, 3", "ex7_2_q01.png"),
    (2, 16, "Warm-up", "short_answer",
     "Consider the decimals 0.70, 0.700 and 0.7000. Which number has 3 significant figures?", "0.700", None),
    (3, 16, "Level 1", "short_answer",
     "Write down the most significant figure in each of the following numbers.\n(a) 201\n(b) 75.2\n(c) 800.03\n(d) 0.3207\n(e) 0.0095\n(f) 0.048 75",
     "(a) 2\n(b) 7\n(c) 8\n(d) 3\n(e) 9\n(f) 4", None),
    (4, 16, "Level 1", "short_answer",
     "Write down the number of significant figures in each of the following numbers.\n(a) 7027\n(b) 444.44\n(c) 30.06\n(d) 0.005 06\n(e) 0.0215\n(f) 0.000 93",
     "(a) 4\n(b) 5\n(c) 4\n(d) 3\n(e) 3\n(f) 2", None),
    (5, 16, "Level 1", "short_answer",
     "Write down the number of significant figures in each of the following numbers.\n(a) 0.470\n(b) 0.004 500\n(c) 150.150\n(d) 20 000\n(e) 4600 (cor. to the nearest hundreds)\n(f) 81 000 (cor. to the nearest thousands)\n(g) 5920 (cor. to the nearest integer)\n(h) 120 000 (cor. to the nearest tens)",
     "(a) 3\n(b) 4\n(c) 6\n(d) 1\n(e) 2\n(f) 2\n(g) 4\n(h) 5", None),
    (6, 16, "Level 1", "short_answer",
     "Round off each of the following numbers to the indicated numbers of significant figures. (2, 3 and 4 significant figures)\n(a) 51 476\n(b) 4100.02\n(c) 3.029 825",
     "(a) 51 000, 51 500, 51 480\n(b) 4100, 4100, 4100\n(c) 3.0, 3.03, 3.030", "ex7_2_q06.png"),
    (7, 16, "Level 1", "short_answer",
     "(a) Round off 992 803 to 3 significant figures.\n(b) Round up 1023.274 to 4 significant figures.\n(c) Round down 23 023 523 to 5 significant figures.",
     "(a) 993 000\n(b) 1024\n(c) 23 023 000", None),
    (8, 17, "Level 1", "short_answer",
     "(a) Round off 4909.586 to 4 significant figures.\n(b) Round up 4909.586 to 2 significant figures.\n(c) Round down 4909.586 to 6 significant figures.",
     "(a) 4910\n(b) 5000\n(c) 4909.58", None),
    (9, 17, "Level 1", "short_answer",
     "Round off 40 031 to\n(a) 1 significant figure,\n(b) 3 significant figures,\n(c) 4 significant figures.",
     "(a) 40 000\n(b) 40 000\n(c) 40 030", None),
    (10, 17, "Level 1", "short_answer",
     "Round off 712 999 to\n(a) 2 significant figures,\n(b) 4 significant figures,\n(c) 5 significant figures.",
     "(a) 710 000\n(b) 713 000\n(c) 713 000", None),
    (11, 17, "Level 1", "short_answer",
     "(a) Express $\\frac{4}{15}$ as a decimal, correct to 3 significant figures.\n(b) Round up 0.000 061 825 to 3 significant figures.\n(c) Round down 1.0388 to 2 significant figures.",
     "(a) 0.267\n(b) 0.000 061 9\n(c) 1.0", None),
    (12, 17, "Level 1", "short_answer",
     "(a) Express $\\frac{2}{31}$ as a decimal, correct to 4 significant figures.\n(b) Round up 62.931 525 to 3 significant figures.\n(c) Round down 0.070 768 46 to 5 significant figures.",
     "(a) 0.064 52\n(b) 63.0\n(c) 0.070 768", None),
    (13, 17, "Level 2", "short_answer",
     "Round off 509 090 909 to\n(a) 2 significant figures,\n(b) 5 significant figures,\n(c) 6 significant figures.",
     "(a) 510 000 000 (510 million)\n(b) 509 090 000 (509.09 million)\n(c) 509 091 000 (509.091 million)", None),
    (14, 17, "Level 2", "short_answer",
     "Round off 19.9985 to\n(a) 1 significant figure,\n(b) 3 significant figures,\n(c) 4 significant figures.",
     "(a) 20\n(b) 20.0\n(c) 20.00", None),
    (15, 17, "Level 2", "short_answer",
     "The browsing count of a website last year was 523 890 072. Round off the figure to\n(a) 5 significant figures,\n(b) 3 significant figures.",
     "(a) 523 890 000\n(b) 524 000 000", None),
    (16, 17, "Level 2", "short_answer",
     "A rocket travels 10 950 m in a second. Round off the figure to\n(a) 2 significant figures,\n(b) 3 significant figures.",
     "(a) 11 000 m\n(b) 11 000 m", None),
    (17, 17, "Level 2", "short_answer",
     "The weight of a green bean is 0.027 85 g. Round down the figure to\n(a) 1 significant figure,\n(b) 2 significant figures.",
     "(a) 0.02 g\n(b) 0.027 g", None),
    (18, 17, "Level 2", "short_answer",
     "The percentage of people in a town suffering from a certain disease is 0.001 562 5%. Round up the figure to\n(a) 4 significant figures,\n(b) 2 significant figures.",
     "(a) 0.001 563%\n(b) 0.0016%", None),
    (19, 18, "Level 1", "short_answer",
     "The side length of an equilateral triangle is 23.85 cm. Find the perimeter of the triangle, correct to 3 significant figures.", "71.6 cm", None),
    (20, 18, "Level 1", "short_answer",
     "The Earth takes 23.9345 hours to rotate once. Express the time in the unit day, correct to 4 significant figures.", "0.9973 day", None),
    (21, 18, "Level 2", "short_answer",
     "An approximate value of $\\pi$ is 3.141 592 65. Round off $12\\pi$ to\n(a) 3 significant figures,\n(b) 4 significant figures.",
     "(a) 37.7\n(b) 37.70", None),
    (22, 18, "Level 2", "short_answer",
     "Consider $2371 \\times 0.2235$.\n(a) Round down the result to 6 significant figures.\n(b) Round up the result to 4 significant figures.",
     "(a) 529.918\n(b) 530.0", None),
    (23, 18, "Level 2", "short_answer",
     "The total weight of 24 tennis balls is 1384 g.\n(a) Round off the average weight of a tennis ball to 4 significant figures.\n(b) Round off the total weight of 20 tennis balls to 3 significant figures in the unit kg.",
     "(a) 57.67 g\n(b) 1.15 kg", None),
    (24, 18, "Level 2", "short_answer",
     "Matthew completes half marathon in 1 h 24 min 25 s.\n(a) Round down the figure to 3 significant figures in the unit min.\n(b) Round up the figure to 4 significant figures in the unit h.",
     "(a) 84.4 min\n(b) 1.407 h", None),
    (25, 18, "Level 2", "short_answer",
     "The side length of a square is 132.2 cm. Express the area of the square in the unit m$^2$, correct to 3 significant figures.", "1.75 m$^2$", None),
    (26, 18, "Level 2", "short_answer",
     "Among 763 students in a school, 13 students play *cello*. Find the percentage of students who play cello, correct to 4 significant figures.", "1.704%", None),
    (27, 18, "Challenging", "short_answer",
     "When a number $N$ is rounded off to 4 significant figures, the result is 287 900.\n(a) Is it possible that the value of $N$ is\n(i) 287 949,\n(ii) 287 950,\n(iii) 288 000?\n(b) What is the least possible value of $N$?",
     "(a) (i) Yes\n(ii) No\n(iii) No\n(b) 287 850", None),
    (28, 18, "Challenging", "short_answer",
     "When a number is rounded up to 4 significant figures, the result is 0.068 00.\n(a) Round off the number to\n(i) 2 significant figures,\n(ii) 3 significant figures.\n(b) Write down all possible results when the decimal is rounded off to 4 significant figures.",
     "(a) (i) 0.068\n(ii) 0.0680\n(b) 0.067 99, 0.068 00", None),
]
for qn, pg, lv, qt, st, an, fig in ex7_2_items:
    cb.add(K, N, qn, pg, lv, qt, st, an, figure=fig)

# ==================== 07.07 Exercise 7.3 (1 - 22) ====================
N = "07.07 Exercise 7.3"
K = "ex7_3"
ex7_3_items = [
    (1, 25, "Warm-up", "short_answer",
     "Estimate the result of $521 + 199 + 287$ by rounding off each number to the nearest hundreds.", "1000", None),
    (2, 25, "Warm-up", "short_answer",
     "Estimate the result of $29.78 \\times 40.25$ by rounding off each number to 2 significant figures.", "1200", None),
    (3, 25, "Warm-up", "short_answer",
     "There are 42 chocolate coins in a bag. By rounding down the figure to the nearest ten, the estimated total number of chocolate coins in 2 bags is $40 \\times 2 = 80$. If each child takes away one chocolate coin, are there enough chocolate coins in 2 bags for 79 children?", "Yes", None),
    (4, 25, "Warm-up", "short_answer",
     "The volume of a carton of milk is 236 mL. By rounding up the figure to the nearest 10 mL, the estimated total volume of 4 cartons of milk is $240 \\text{ mL} \\times 4 = 960 \\text{ mL}$. Can the 4 cartons of milk fully fill up a bottle of capacity 1 L?", "No", None),
    (5, 25, "Level 1", "short_answer",
     "The following shows the numbers of car accidents in a district over the past four months: March 1257, April 1211, May 1412, June 1387. Estimate the total number of car accidents in the district over these four months by rounding off the number of accidents in each month to the nearest hundreds.",
     "5300", "ex7_3_q05.png"),
    (6, 25, "Level 1", "short_answer",
     "The volumes of 5 drinks are 246 mL, 375 mL, 591 mL, 750 mL and 946 mL. Estimate the total volume of these drinks by rounding off the volume of each drink to the nearest 10 mL.",
     "2920 mL", None),
    (7, 25, "Level 1", "short_answer",
     "The monthly salaries of 4 workers in a production line are $\\$8780$, $\\$9650$, $\\$9420$ and $\\$12\\,430$. Estimate the total annual salary of these workers by rounding off the monthly salary of each worker to the nearest $\\$1000$.",
     "$\\$480\\,000$", None),
    (8, 25, "Level 1", "short_answer",
     "Susan wants to buy the following items in a shop: washing powder $\\$28.9$ per box (2 boxes needed) and rice $\\$82.8$ per 5 kg (5 kg needed). Estimate the total amount that Susan should pay by rounding off the unit price of each item to the nearest ten dollars.",
     "$\\$140$", "ex7_3_q08.png"),
    (9, 26, "Level 1", "short_answer",
     "A box can hold 72 oranges.\n(a) By rounding down the number of oranges that a box can hold to the nearest tens, estimate the total number of oranges that 8 boxes can hold.\n(b) If there are 550 oranges, can all oranges be held by 8 boxes? Explain your answer.",
     "(a) 560\n(b) Yes", None),
    (10, 26, "Level 1", "short_answer",
     "The weight of a desk is 32 kg.\n(a) By rounding down the weight of a desk to the nearest 10 kg, estimate the total weight of 7 desks.\n(b) The maximum loading of a lifting machine is 200 kg. Can 7 desks be lifted by the machine at the same time? Explain your answer.",
     "(a) 210 kg\n(b) No", None),
    (11, 26, "Level 1", "short_answer",
     "The capacities of 4 cups are 208 mL, 243 mL, 275 mL and 305 mL. Estimate whether these cups can contain 1 L of water in total by rounding down the capacity of each cup to 2 significant figures.",
     "Yes", None),
    (12, 26, "Level 1", "short_answer",
     "The prices of 3 desks are $\\$880$, $\\$1068$ and $\\$1235$. Mr. Lee has $\\$3000$. Estimate whether Mr. Lee has enough money to buy these desks by rounding down the price of each desk to the nearest $\\$100$.",
     "No", None),
    (13, 26, "Level 1", "short_answer",
     "In a candy shop, 39 sweets are packed in a bag for sale.\n(a) By rounding up the number of sweets in a bag to the nearest tens, estimate the total number of sweets in 13 bags.\n(b) There are 525 sweets in the candy shop. Are there enough sweets for packing 13 bags for sale? Explain your answer.",
     "(a) 520\n(b) Yes", None),
    (14, 26, "Level 1", "short_answer",
     "The volume of a carton of drink is 946 mL.\n(a) By rounding up the volume of drink to the nearest 100 mL, estimate the total volume of 5 cartons of drink.\n(b) Miss Chan needs 5.5 L of drink for a party. Are 5 cartons of drink enough for the party? Explain your answer.",
     "(a) 5000 mL\n(b) No", None),
    (15, 26, "Level 1", "short_answer",
     "A train travels from the terminus to three stations. The time spent by the train between each two successive stations are 4 min 40 s, 2 min 50 s and 5 min 35 s respectively. Estimate whether the train can arrive at the third station within 15 min by rounding up the time spent by the train between each two successive stations to the nearest min.",
     "Yes", None),
    (16, 26, "Level 1", "short_answer",
     "The prices of a Chinese book, an English book and a History book are $\\$88$, $\\$75$ and $\\$96$ respectively. Estimate whether the total price of these books exceeds $\\$280$ by rounding up the price of each book to the nearest $\\$10$.",
     "No", None),
    (17, 27, "Level 2", "short_answer",
     "The test marks of 5 students are 86, 92, 93, 96 and 98.\n(a) Estimate the average test mark of these students by rounding off each mark to the nearest 10.\n(b) Find the average test mark of these students.",
     "(a) 94\n(b) 93", None),
    (18, 27, "Level 2", "short_answer",
     "The dimensions of a rectangle are 3.59 m by 2.53 m.\n(a) Estimate the area of the rectangle by\n(i) rounding off each dimension to 1 significant figure,\n(ii) rounding off each dimension to 2 significant figures.\n(b) Without actual calculation, judge whether the result in (a)(i) is larger than or smaller than the actual area of the rectangle. Explain your answer.",
     "(a) (i) 12 m$^2$\n(ii) 9 m$^2$\n(b) Larger", None),
    (19, 27, "Level 2", "short_answer",
     "Jason takes in 223 kcal, 748 kcal and 675 kcal of energy in breakfast, lunch and dinner respectively. His doctor advises that the minimum energy intake in a day is 1600 kcal. Using an appropriate estimation strategy, judge whether Jason has enough energy intake.",
     "Yes", None),
    (20, 27, "Level 2", "short_answer",
     "Mr. Cheung buys 28 m$^2$ of carpet for the master room and the two bedrooms of his flat. It is given that the floor areas of the master room and each bedroom are 13.78 m$^2$ and 7.65 m$^2$ respectively. Using an appropriate estimation strategy, judge whether Mr. Cheung buys enough carpet for the three rooms.",
     "No", None),
    (21, 27, "Level 2", "short_answer",
     "Amy wants to buy the following items in a stationery shop: pen $\\$8.5$ (quantity 4), correction tape $\\$23.8$ (quantity 2), steel ruler $\\$14.8$ (quantity 1). Amy has $\\$100$. Using an appropriate estimation strategy, judge whether Amy has enough money to buy all items.",
     "Yes", "ex7_3_q21.png"),
    (22, 27, "Challenging", "short_answer",
     "The ticket prices of a concert are $\\$298$, $\\$388$ and $\\$588$. The actual numbers of tickets sold are 277, 316 and 479 respectively. Using an appropriate estimation strategy, judge whether the total income of the concert exceed $\\$500\\,000$.",
     "No", None),
]
for qn, pg, lv, qt, st, an, fig in ex7_3_items:
    cb.add(K, N, qn, pg, lv, qt, st, an, figure=fig)

# ==================== 07.08 Chapter Quiz 7 (1 - 10) ====================
N = "07.08 Chapter Quiz 7"
K = "ch7_quiz"
quiz_tf = [
    (1, "In the decimal 2070.52, the place value of '7' is hundred.", "False", 2),
    (2, "The integer 500 874 has 6 significant figures.", "True", 1),
    (3, "The decimal 0.020 300 has 6 significant figures.", "False", 2),
    (4, "The number of children in a family is an exact value.", "True", 1),
]
for qn, stmt, an, corr in quiz_tf:
    cb.add(K, N, qn, 28, "True-or-false", "single_choice",
           "Determine whether the following is true or false.\n" + stmt,
           an, options=["True", "False"], correct=corr)

quiz_mc = [
    (5, "$3 - 38 \\div 13 =$", "C",
     ["0.07. (cor. to 1 sig. fig.)", "0.076. (cor. to 2 d.p.)", "0.0769. (cor. to 3 sig. fig.)", "0.076 92. (cor. to 4 d.p.)"], 3),
    (6, "The figure shows the positions of three numbers $p$, $q$ and $r$ on the number line. Which of the following values is the closest to the actual value of $r(p-q)$?", "D",
     ["10", "12", "15", "18"], 4, "ch7_quiz_q06.png"),
    (7, "By rounding up each number to the nearest hundreds, the estimated value of $1234 + 456 + 678$ is", "D",
     ["2200.", "2300.", "2400.", "2500."], 4),
]
for row in quiz_mc:
    qn, st, an, opts, corr = row[:5]
    fig = row[5] if len(row) > 5 else None
    cb.add(K, N, qn, 28, "Multiple-choice", "single_choice", st, an,
           options=opts, correct=corr, figure=fig)

cb.add(K, N, 8, 28, "Conventional", "short_answer",
       "(a) Round down 23.0088 to the nearest hundredths.\n(b) Round up 0.009 987 to 3 significant figures.\n(c) Round off 40 958 278 to the nearest millions.",
       "(a) 23.00\n(b) 0.009 99\n(c) 41 000 000")
cb.add(K, N, 9, 28, "Conventional", "short_answer",
       "A bus can carry 123 passengers.\n(a) Round down the figure to the nearest tens.\n(b) Can 5 buses carry 600 passengers? Explain your answer.",
       "(a) 120\n(b) Yes")
cb.add(K, N, 10, 28, "Conventional", "short_answer",
       "Mary needs 19 L of drink for a party. She buys 20 cartons of drink, each of volume 946 mL. Using an appropriate estimation strategy, judge whether Mary has bought enough drink for the party.",
       "No")

# ==================== 07.09 Revision Exercise 7 (1 - 33) ====================
N = "07.09 Revision Exercise 7"
K = "rev7"
rev7_open = [
    (1, 29, "Level 1", "short_answer",
     "(a) What is the place value of '0' in 129 580 674?\n(b) Round off 129 580 674 to the nearest ten millions.\n(c) Is the result of rounding off 129 580 674 to the nearest millions the same as that in (b)?",
     "(a) Thousand (or 1000)\n(b) 130 000 000\n(c) Yes"),
    (2, 29, "Level 1", "short_answer",
     "(a) Round down 0.015 625 to the nearest hundredths.\n(b) Round up 0.015 625 to 5 decimal places.\n(c) Round off 0.015 625 to the nearest 0.0001.",
     "(a) 0.01\n(b) 0.015 63\n(c) 0.0156"),
    (3, 29, "Level 1", "short_answer",
     "The height of a chair is 568 mm.\n(a) What is the height of the chair in cm?\n(b) Round down the figure to the nearest cm.\n(c) Round up the figure to the nearest cm.",
     "(a) 56.8 cm\n(b) 56 cm\n(c) 57 cm"),
    (4, 29, "Level 1", "short_answer",
     "(a) Write down the number of significant figures of 2007.1980.\n(b) What is the place value of the 5th significant figure of 2007.1980?\n(c) Round off 2007.1980 to 6 significant figures.",
     "(a) 8\n(b) Tenth (or 0.1)\n(c) 2007.20"),
    (5, 29, "Level 1", "short_answer",
     "(a) Round off 0.008 299 55 to 4 significant figures.\n(b) Round up 0.008 299 55 to 3 significant figures.\n(c) Round down 0.008 299 55 to 1 significant figure.",
     "(a) 0.008 300\n(b) 0.008 30\n(c) 0.008"),
    (6, 29, "Level 1", "short_answer",
     "(a) Round up 283.5746 to the nearest integer.\n(b) Round down 283.5746 to 5 significant figures.\n(c) Round off 283.5746 to 3 decimal places.",
     "(a) 284\n(b) 283.57\n(c) 283.575"),
    (7, 29, "Level 1", "short_answer",
     "The fraction $\\frac{355}{113}$ is sometimes taken as the value of $\\pi$. Express the fraction as a decimal,\n(a) correct to 2 decimal places,\n(b) correct to 6 significant figures.",
     "(a) 3.14\n(b) 3.141 59"),
    (8, 29, "Level 1", "short_answer",
     "The Moon revolves around the Earth once every 27.3217 days. Round off the revolution period to 5 significant figures in the unit hour.",
     "655.72 hours"),
    (9, 29, "Level 1", "short_answer",
     "Tom's Mathematics test marks are 88, 80, 73, 79 and 79 in 5 tests. Estimate Tom's average test mark by rounding off each mark to the nearest 10.",
     "80"),
    (10, 29, "Level 1", "short_answer",
     "The dimensions of a rectangular table are 308 cm by 154 cm. Estimate the area of the table by rounding off each dimension to the nearest 0.1 m.",
     "4.65 m$^2$"),
    (11, 30, "Level 1", "short_answer",
     "Martin wants to paint the walls of his flat. Each can of paint covers an area of 32 m$^2$.\n(a) By rounding down the area to the nearest 10 m$^2$, estimate the total area that 7 cans of paint cover.\n(b) The total area of all walls in Martin's flat is 198.6 m$^2$. Do 7 cans of paint cover all walls? Explain your answer.",
     "(a) 210 m$^2$\n(b) Yes"),
    (12, 30, "Level 1", "short_answer",
     "Mr. Lee wants to buy the following items: air-conditioner $\\$2680$ (quantity 2), sofa $\\$768$ (quantity 3).\n(a) By rounding up the unit price of each item correct to the nearest $\\$100$, estimate the total amount that Mr. Lee should pay.\n(b) Mr. Lee has $\\$8000$. Does he have enough money to buy all the items needed? Use the result of (a) to explain your answer.",
     "(a) $\\$7800$\n(b) Yes"),
    (13, 30, "Level 2", "short_answer",
     "When an integer is rounded off to the nearest thousands, the result is 12 000.\n(a) Is it possible that the integer is\n(i) 12 345,\n(ii) 11 888,\n(iii) 11 335?\n(b) When the integer is rounded down to 3 significant figures, the result is 12 300. Which number in (a) may be the integer?",
     "(a) (i) Yes\n(ii) Yes\n(iii) No\n(b) 12 345"),
    (14, 30, "Level 2", "short_answer",
     "When a decimal is rounded up to 4 significant figures, the result is 0.068 00.\n(a) Round off the number to\n(i) 2 significant figures,\n(ii) 3 significant figures.\n(b) Write down all possible results when the decimal is rounded off to 4 significant figures.",
     "(a) (i) 0.068\n(ii) 0.0680\n(b) 0.067 99, 0.068 00"),
    (15, 30, "Level 2", "short_answer",
     "Light travels 299 792 458 m in every second.\n(a) Express the speed in the unit km, correct to 3 significant figures.\n(b) The light from the Sun takes 499.0 s to reach the Earth. Using an appropriate estimation strategy, estimate the distance between the Sun and the Earth in the unit km.",
     "(a) 300 000 km/s\n(b) 150 000 000 km (or other reasonable answers)"),
    (16, 30, "Level 2", "short_answer",
     "Patrick wants to buy the following items in a supermarket: fruit juice $\\$27.5$ (6 cartons), shampoo $\\$68.8$ (3 bottles), rice $\\$104.9$ (1 packet). A coupon will be given for every purchase of $\\$500$ or above. Using an appropriate estimation strategy, judge whether Patrick can get the coupon.",
     "No"),
    (17, 31, "Challenging", "short_answer",
     "When an integer $N$ is rounded off to 3 significant figures, the result is 590 000; when $N$ is rounded up to 3 significant figures, the result is 591 000.\n(a) If $N$ is rounded down to 4 significant figures, write down all possible results.\n(b) Suppose that $N$ is divided by 7. If the number obtained is then rounded off to 3 significant figures, write down all possible results.",
     "(a) 590 000, 590 100, 590 200, 590 300, 590 400\n(b) 84 300, 84 400"),
    (18, 31, "Challenging", "short_answer",
     "Miss Lee has $\\$5000$. She wants to buy 6 items with prices $\\$968$, $\\$982.8$, $\\$1058$, $\\$1074.8$, $\\$x$ and $\\$y$. By rounding up the unit price of each item correct to the nearest $\\$100$, the estimated total amount of the 6 items are $\\$4800$ and $\\$5400$ respectively. Determine whether she has enough money to buy all the items needed.",
     "No"),
]
rev7_tail = [
    (29, 32, "Exam Practice", "short_answer",
     "(a) Round off 8067.531 to the nearest integer.\n(b) Round up 8067.531 to 2 decimal places.\n(c) Round down 8067.531 to 3 significant figures.",
     "(a) 8068\n(b) 8067.54\n(c) 8060"),
    (30, 32, "Exam Practice", "short_answer",
     "(a) Round up 738.46 to the nearest integer.\n(b) Round off 738.46 to 1 decimal place.\n(c) Round down 738.46 to 1 significant figure.",
     "(a) 739\n(b) 738.5\n(c) 700"),
    (31, 32, "Exam Practice", "short_answer",
     "Three students, Alan, Bobby and Calvin have $\\$78.5$, $\\$82.3$ and $\\$97.8$ respectively.\n(a) By rounding down the amount owned by each student to the nearest $\\$10$, estimate the total amount they have.\n(b) They want to buy a computer game which costs $\\$238$. Do they have enough money to buy the game? Use the result of (a) to explain your answer.",
     "(a) $\\$240$\n(b) Yes"),
    (32, 32, "Exam Practice", "short_answer",
     "The weights of three books $A$, $B$ and $C$ are 753 g, 569 g and 391 g respectively. Mr. Lee orders 2, 3 and 4 items of books $A$, $B$ and $C$ respectively through an online bookstore.\n(a) By rounding up the weight of each book to the nearest 100 g, estimate the total weight of the items that Mr. Lee orders.\n(b) All items that Mr. Lee orders are packed in boxes. The weight of all items inside a box should not exceed 5 kg for safety reasons. Can all items that Mr. Lee orders be packed in one single box? Use the result of (a) to explain your answer.",
     "(a) 5000 g\n(b) Yes"),
    (33, 32, "Exam Practice", "short_answer",
     "If $0.079\\,577 < x < 0.079\\,642$, which of the following is true?\nA. $x = 0.079$ (correct to 2 decimal places)\nB. $x = 0.0796$ (correct to 3 decimal places)\nC. $x = 0.079$ (correct to 2 significant figures)\nD. $x = 0.0796$ (correct to 3 significant figures)",
     "D"),
]
rev7_mc = [
    (19, 31, "The place value of '0' in the decimal 382.530 is\nA. zero.\nB. tenth.\nC. hundredth.\nD. thousandth.", "D", ["zero.", "tenth.", "hundredth.", "thousandth."], 4),
    (20, 31, "When taking an approximation of the integer 576 258 to the nearest thousands, the result is 576 000. The possible approximation(s) is/are\nA. rounding down.\nB. rounding down and rounding off.\nC. rounding up.\nD. rounding up and rounding off.",
     "D", ["rounding down.", "rounding down and rounding off.", "rounding up.", "rounding up and rounding off."], 4),
    (21, 31, "What are the possible numbers of significant figures of the integer 200 500?\nA. 2, 4\nB. 2, 3, 4\nC. 4, 6\nD. 4, 5, 6",
     "B", ["2, 4", "2, 3, 4", "4, 6", "4, 5, 6"], 2),
    (22, 31, "$2047.0357 =$", "C",
     ["205. (cor. to 3 sig. fig.)", "2050. (cor. to 3 sig. fig.)", "2047.00. (cor. to 6 sig. fig.)", "2047.03. (cor. to 6 sig. fig.)"], 3),
    (23, 31, "Round up 0.079 999 97 to 4 significant figures.", "C",
     ["0.080", "0.0800", "0.080 00", "0.080 000"], 3),
    (24, 31, "$0.009 876 543 =$", "D",
     ["0.009 8. (cor. to 2 d.p.)", "0.009 87. (cor. to 3 sig. fig.)", "0.009 876. (cor. to 4 d.p.)", "0.009 876 5. (cor. to 5 sig. fig.)"], 4),
    (25, 31, "The figure shows the positions of three numbers $a$, $b$ and $c$ on the number line. Which of the following values is the closest to the actual value of $c(a+b)$?",
     "D", ["15", "16", "18", "20"], 4),
    (26, 31, "The numbers of passengers in 4 buses are 109, 122, 113 and 123. By rounding off each figure to the nearest 10, the estimated total number of passengers in these 4 buses is",
     "D", ["400.", "420.", "440.", "460."], 4),
    (27, 31, "By rounding down each number to 2 decimal places, the estimated value of $0.0723 + 0.0559 + 0.1742$ is",
     "A", ["0.29", "0.30", "0.31", "0.32"], 1),
    (28, 31, "The price of a cup is $\\$14.9$. Amy wants to buy 12 cups. By rounding up the price of a cup to the nearest $\\$1$, the estimated total price is",
     "C", ["$\\$120$.", "$\\$168$.", "$\\$180$.", "$\\$240$."], 3),
]
for qn, pg, lv, qt, st, an in rev7_open:
    cb.add(K, N, qn, pg, lv, qt, st, an)
for qn, pg, st, an, opts, corr in rev7_mc:
    fig = "rev7_q25.png" if qn == 25 else None
    cb.add(K, N, qn, pg, "Multiple-choice", "single_choice", st, an,
           options=opts, correct=corr, figure=fig)
for qn, pg, lv, qt, st, an in rev7_tail:
    cb.add(K, N, qn, pg, lv, qt, st, an)

# ==================== 07.10 Investigation Task (1 - 5) ====================
N = "07.10 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 33, "Investigation Task", "short_answer",
       "The table shows two packings of a certain brand of rice: packing A is 6.1 kg at $\\$65.2$, packing B is 8 kg at $\\$78.5$. By rounding off each quantity to the nearest integer, estimate the price of 1 kg of rice for each packing. (Give the answers correct to 1 decimal place.)",
       "A: $\\$10.8$; B: $\\$9.9$", figure="inv_q01.png")
cb.add(K, N, 2, 33, "Investigation Task", "short_answer",
       "From the results of Q1, which packing is more economical?", "B")
cb.add(K, N, 3, 33, "Investigation Task", "short_answer",
       "Use the estimation method of taking approximations of a pair of numbers to estimate each of the following expressions.\n(a) $65.2 \\div 6.1$\n(b) $78.5 \\div 8$",
       "(a) 11\n(b) 10")
cb.add(K, N, 4, 33, "Investigation Task", "short_answer",
       "From the results of Q3, which packing is more economical?", "B")
cb.add(K, N, 5, 33, "Investigation Task", "short_answer",
       "Are the answers in Q2 and Q4 the same?", "Yes")

cb.save("教图 创新数学 1B · Chapter 7 (Numerical Estimation)", update_manifest=False)
