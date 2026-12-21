import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2A", "ch3", "figures")
VERIFY_PREFIX = os.path.join(ROOT, "workspaces", "2A", "verify_sheets", "verify_ch3")

set_source(PDF_PATH, PAGES_3X)

os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# (qid, page_3x, [x1, y1, x2, y2], filename, desc, pad)
CROP_SPECS = [
    ("ch3_cc_01", 104, [150, 146, 542, 206], "cc1_q1.png", "CC1 #1 chalk on ruler", 12),
    ("ch3_cc_02", 104, [150, 342, 342, 492], "cc1_q2.png", "CC1 #2 measuring cup", 12),
    ("ch3_cc_03", 104, [424, 336, 586, 496], "cc1_q3.png", "CC1 #3 mechanical scale candies", 12),
    ("ch3_qd_01a", 106, [136, 650, 528, 686], "qd1_a.png", "QD1(a) ruler 0.1 cm", 10),
    ("ch3_qd_01b", 106, [136, 712, 528, 746], "qd1_b.png", "QD1(b) ruler 0.5 cm", 10),
    ("ch3_ty_01a", 106, [748, 672, 800, 764], "ty1_a.png", "TY1(a) cylinder", 10),
    ("ch3_ty_01b", 106, [856, 672, 906, 764], "ty1_b.png", "TY1(b) cylinder", 10),
    ("ch3_cw_01", 107, [728, 520, 868, 616], "cw3_1.png", "CW 3.1 thermometer", 12),
    ("ch3_ex3_1_03a", 110, [168, 358, 354, 514], "ex3_1_q03a.png", "Ex 3.1 Q3(a) measuring cup", 12),
    ("ch3_ex3_1_03b", 110, [436, 356, 596, 516], "ex3_1_q03b.png", "Ex 3.1 Q3(b) mechanical scale", 12),
    ("ch3_ex3_1_03c", 110, [724, 358, 806, 516], "ex3_1_q03c.png", "Ex 3.1 Q3(c) thermometer", 12),
    ("ch3_ex3_1_04a", 110, [266, 574, 506, 642], "ex3_1_q04a.png", "Ex 3.1 Q4 Figure (a)", 10),
    ("ch3_ex3_1_04b", 110, [578, 574, 818, 642], "ex3_1_q04b.png", "Ex 3.1 Q4 Figure (b)", 10),
    ("ch3_ex3_1_10", 111, [676, 372, 814, 518], "ex3_1_q10.png", "Ex 3.1 Q10 fish on scale", 12),
    ("ch3_ex3_1_15", 112, [702, 74, 930, 160], "ex3_1_q15.png", "Ex 3.1 Q15 triangle ABC", 12),
    ("ch3_ex3_1_18", 112, [702, 430, 916, 532], "ex3_1_q18.png", "Ex 3.1 Q18 triangle PQR", 12),
    ("ch3_cons_04", 115, [676, 586, 814, 716], "cons2_q1.png", "Cons 2 #1 mechanical scale", 12),
    ("ch3_ex3_2_03", 116, [690, 360, 946, 428], "ex3_2_q03.png", "Ex 3.2 Q3 paper clip ruler", 12),
    ("ch3_rev3_12", 120, [704, 566, 848, 650], "rev3_q12.png", "Rev 3 Q12 square 14 cm", 12),
    ("ch3_rev3_19", 121, [676, 456, 874, 566], "rev3_q19.png", "Rev 3 Q19 cuboid 12x10x8 cm", 12),
    ("ch3_rev3_21", 122, [176, 136, 474, 212], "rev3_q21.png", "Rev 3 Q21 thermometer", 12),
    ("ch3_rev3_27", 122, [624, 132, 884, 222], "rev3_q27.png", "Rev 3 Q27 eraser on ruler", 12),
    ("ch3_su_05", 125, [676, 658, 846, 754], "su3_q5.png", "Skill-up Zone Q5 ABCDEF", 12),
    ("ch3_inv_01", 126, [708, 248, 924, 358], "inv3_q1.png", "Investigation Task Q1 rect 15x10", 12),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=pad, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(crop_results, VERIFY_PREFIX, per_sheet=6)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(
    3,
    "03 Measurement and Error",
    "ch3",
    "2A",
    book_name="教图 创新数学【教材 英文版】 2A",
    source_pdf=PDF_PATH,
)

# ==================== 03.01 Review Quiz (1 - 2) ====================
K, N = "review_quiz", "03.01 Review Quiz"
cb.add(K, N, 1, 101, "Review Quiz", "short_answer",
       "(a) Round off $5086$ to 2 significant figures.\n(b) Round off $0.018\\,725$ to 3 significant figures.\n(c) Round off $79.992\\,65$ to 4 significant figures.",
       "(a) $5100$  (b) $0.0187$  (c) $79.99$",
       title_num="#1")
cb.add(K, N, 2, 101, "Review Quiz", "short_answer",
       "18 out of 45 students wear glasses. Find the percentage of students who wear glasses.",
       "$40\\%$",
       title_num="#2")

# ==================== 03.02 Exercise 3.0 (1 - 14) ====================
K, N = "ex3_0", "03.02 Exercise 3.0"
ex3_0 = [
    (1, 102, "Express each of the following quantities by the given unit in the brackets.\n(a) $2\\text{ kg}$ (unit: $\\text{g}$)\n(b) $750\\text{ g}$ (unit: $\\text{kg}$)",
     "(a) $2000\\text{ g}$  (b) $0.75\\text{ kg}$"),
    (2, 102, "Express each of the following quantities by the given unit in the brackets.\n(a) $0.8\\text{ km}$ (unit: $\\text{m}$)\n(b) $28\\text{ mm}$ (unit: $\\text{cm}$)",
     "(a) $800\\text{ m}$  (b) $2.8\\text{ cm}$"),
    (3, 102, "Express each of the following quantities by the given unit in the brackets.\n(a) $2.5\\text{ min}$ (unit: $\\text{s}$)\n(b) $42\\text{ min}$ (unit: $\\text{h}$)",
     "(a) $150\\text{ s}$  (b) $0.7\\text{ h}$"),
    (4, 102, "Express each of the following quantities by the given unit in the brackets.\n(a) $0.01\\text{ m}^3$ (unit: $\\text{cm}^3$)\n(b) $800\\text{ mm}^3$ (unit: $\\text{cm}^3$)",
     "(a) $10\\,000\\text{ cm}^3$  (b) $0.8\\text{ cm}^3$"),
    (5, 102, "Round off $393.896$ to\n(a) 2 significant figures,\n(b) 5 significant figures.",
     "(a) $390$  (b) $393.90$"),
    (6, 102, "Round off $0.072\\,961$ to\n(a) 4 significant figures,\n(b) 3 significant figures.",
     "(a) $0.072\\,96$  (b) $0.0730$"),
    (7, 102, "12 out of 50 students live in Kowloon. Find the percentage of students who live in Kowloon.",
     "$24\\%$"),
    (8, 102, "The volume of a bottle of water is $600\\text{ mL}$. Jenny drinks $270\\text{ mL}$ of water. What percentage of water in the bottle does Jenny drink?",
     "$45\\%$"),
    (9, 102, "In a survey of 80 children, $35\\%$ of them like watching cartoons. Find the number of children who like watching cartoons.",
     "$28$"),
    (10, 102, "Mr. Lee has $\\$200$. He spends $59\\%$ of his money to buy a cake. Find the price of the cake.",
     "$\\$118$"),
    (11, 102, "Express each of the following quantities by the given unit in the brackets.\n(a) $320\\text{ mg}$ (unit: $\\text{kg}$)\n(b) $2.18\\text{ km}$ (unit: $\\text{cm}$)",
     "(a) $0.000\\,32\\text{ kg}$  (b) $218\\,000\\text{ cm}$"),
    (12, 102, "Express each of the following quantities by the given unit in the brackets.\n(a) $2\\text{ days}$ (unit: $\\text{min}$)\n(b) $80\\,000\\text{ mm}^3$ (unit: $\\text{m}^3$)",
     "(a) $2880\\text{ min}$  (b) $0.000\\,08\\text{ m}^3$"),
    (13, 102, "5 eggs out of 7 dozen eggs are rotten. Find the percentage of eggs which are rotten, correct to 3 significant figures.",
     "$5.95\\%$"),
    (14, 102, "There are 13 blue balls, 28 green balls and 43 red balls in a bag. Find the percentage of balls in the bag which are blue, correct to 3 significant figures.",
     "$15.5\\%$"),
]
for qn, pg, st, an in ex3_0:
    cb.add(K, N, qn, pg, "Exercise 3.0", "short_answer", st, an)

# ==================== 03.03 Quick Drill (1) ====================
K, N = "quick_drill", "03.03 Quick Drill"
cb.add(K, N, 1, 106, "Quick Drill", "short_answer",
       "In each of the following cases, find the maximum absolute error.\n(a) Scale interval: $0.1\\text{ cm}$\n(b) Scale interval: $0.5\\text{ cm}$",
       "(a) $0.05\\text{ cm}$  (b) $0.25\\text{ cm}$",
       figure=["qd1_a.png", "qd1_b.png"])

# ==================== 03.04 Test Yourself (1) ====================
K, N = "test_yourself", "03.04 Test Yourself"
cb.add(K, N, 1, 106, "Test Yourself", "short_answer",
       "In each of the following cases, find the maximum absolute error.\n(a) Measuring cylinder (see figure (a))\n(b) Measuring cylinder (see figure (b))",
       "(a) $1\\text{ mL}$  (b) $0.5\\text{ mL}$",
       figure=["ty1_a.png", "ty1_b.png"])

# ==================== 03.05 Classwork (3.1 - 3.6) ====================
K, N = "classwork", "03.05 Classwork"
cw_rows = [
    (1, 107, "[Classwork 3.1] Andy uses the following thermometer to measure the room temperature.\n(a) Find the maximum absolute error of the measurement.\n(b) Find the upper limit of the room temperature.",
     "(a) $0.5^\\circ\\text{C}$  (b) $24.5^\\circ\\text{C}$", "cw3_1.png"),
    (2, 108, "[Classwork 3.2] The base and the height of a parallelogram are measured as $10\\text{ cm}$ and $7\\text{ cm}$ respectively, correct to the nearest cm.\n(a) Find the least possible base and the least possible height of the parallelogram.\n(b) Find the least possible area of the parallelogram.\n(c) Let $A\\text{ cm}^2$ be the actual area of the parallelogram. Find the range of values of $A$.",
     "(a) $9.5\\text{ cm}$, $6.5\\text{ cm}$  (b) $61.75\\text{ cm}^2$  (c) $61.75 \\le A < 78.75$", None),
    (3, 109, "[Classwork 3.3] The time required for a computer to solve a problem is measured as $3.2\\text{ s}$, correct to the nearest $0.1\\text{ s}$.\n(a) Find the least possible time for the computer to solve a problem.\n(b) The total time required for the computer to solve $n$ problems is measured as $176\\text{ s}$, correct to the nearest s. Find the greatest possible value of $n$.",
     "(a) $3.15\\text{ s}$  (b) $56$", None),
    (4, 114, "[Classwork 3.4] Andy's height is measured as $165\\text{ cm}$, correct to the nearest cm.\n(a) Find the maximum absolute error.\n(b) Find the relative error.",
     "(a) $0.5\\text{ cm}$  (b) $\\frac{1}{330}$", None),
    (5, 114, "[Classwork 3.5] The volume of water in a cup is measured as $140\\text{ cm}^3$ with a relative error of $\\frac{1}{56}$. Find the upper limit of the volume of water in the cup.",
     "$142.5\\text{ cm}^3$", None),
    (6, 115, "[Classwork 3.6] Tom's height is measured as $160\\text{ cm}$, correct to the nearest cm. Find the percentage error.",
     "$0.3125\\%$", None),
]
for qn, pg, st, an, fig in cw_rows:
    cb.add(K, N, qn, pg, "Classwork", "short_answer", st, an, title_num=f"#3.{qn}", figure=fig)

# ==================== 03.06 Concept Check (1 - 12) ====================
K, N = "concept_check", "03.06 Concept Check"
cc_idx = 0
def add_cc(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cc_idx
    cc_idx += 1
    cb.add(K, N, cc_idx, pg, "Concept Check", qtype, st, an, options=options, correct=correct, figure=figure)

# Concept Check 1 (p.104)
add_cc(104, "single_choice",
       "[Concept Check 1 #1] In the figure, a ruler is used to measure the length of a piece of chalk. Find the measured length and the degree of accuracy.",
       "D",
       options=["$6\\text{ cm}$ (cor. to the nearest cm)", "$5.5\\text{ cm}$ (cor. to the nearest $0.5\\text{ cm}$)", "$6.0\\text{ cm}$ (cor. to the nearest $0.1\\text{ cm}$)", "$5.7\\text{ cm}$ (cor. to the nearest $0.1\\text{ cm}$)"],
       correct=4, figure="cc1_q1.png")
add_cc(104, "short_answer",
       "[Concept Check 1 #2] Write down the degree of accuracy of the measurement shown in the figure.",
       "cor. to the nearest $50\\text{ mL}$", figure="cc1_q2.png")
add_cc(104, "short_answer",
       "[Concept Check 1 #3] Write down the degree of accuracy of the measurement shown in the figure.",
       "cor. to the nearest $20\\text{ g}$", figure="cc1_q3.png")

# Concept Check 2 (p.105)
add_cc(105, "short_answer",
       "[Concept Check 2 #1] Suppose that the actual weight of a piece of bread is $416\\text{ g}$. When it is measured by a mechanical scale, the reading is $420\\text{ g}$. What is the absolute error?",
       "$4\\text{ g}$")
add_cc(105, "short_answer",
       "[Concept Check 2 #2] Suppose that the actual volume of a carton of milk is $246\\text{ mL}$. When it is measured by a measuring cup, the reading is $245\\text{ mL}$. What is the absolute error?",
       "$1\\text{ mL}$")
add_cc(105, "short_answer",
       "[Concept Check 2 #3] Suppose that the actual length of a rubber is $4.43\\text{ cm}$. When the length of the rubber is measured by each of the following rulers on p. 3.6, find the absolute error.\n(a) Ruler $A$ (measured length $4\\text{ cm}$)\n(b) Ruler $B$ (measured length $4.5\\text{ cm}$)\n(c) Ruler $C$ (measured length $4.4\\text{ cm}$)",
       "(a) $0.43\\text{ cm}$  (b) $0.07\\text{ cm}$  (c) $0.03\\text{ cm}$")

# Concept Check 3 (p.107)
add_cc(107, "short_answer",
       "[Concept Check 3 #1] Find the lower limit and upper limit for a measurement with measured value $360\\text{ mL}$ and maximum absolute error $5\\text{ mL}$.",
       "$355\\text{ mL}$, $365\\text{ mL}$")
add_cc(107, "short_answer",
       "[Concept Check 3 #2] Find the lower limit and upper limit for a measurement with measured value $173\\text{ cm}$ and maximum absolute error $0.5\\text{ cm}$.",
       "$172.5\\text{ cm}$, $173.5\\text{ cm}$")
add_cc(107, "short_answer",
       "[Concept Check 3 #3] Find the lower limit and upper limit for a measurement with measured value $60\\text{ km/h}$ and maximum absolute error $2\\text{ km/h}$.",
       "$58\\text{ km/h}$, $62\\text{ km/h}$")

# Concept Check 4 (p.113)
add_cc(113, "short_answer",
       "[Concept Check 4 #1] Find the relative error for a measurement with measured value $20\\text{ kg}$ and maximum absolute error $0.5\\text{ kg}$. (Express in the form $\\frac{1}{(\\quad)}$.)",
       "$\\frac{1}{(40)}$")
add_cc(113, "short_answer",
       "[Concept Check 4 #2] Find the relative error for a measurement with measured value $750\\text{ cm}^3$ and maximum absolute error $5\\text{ cm}^3$. (Express in the form $\\frac{1}{(\\quad)}$.)",
       "$\\frac{1}{(150)}$")
add_cc(113, "short_answer",
       "[Concept Check 4 #3] Which measurement in the table above (Q1: relative error $\\frac{1}{40}$, or Q2: relative error $\\frac{1}{150}$) is more accurate?",
       "Q2")

# ==================== 03.07 Consolidation (1 - 6) ====================
K, N = "consolidation", "03.07 Consolidation"
cons_rows = [
    (1, 109, "[Consolidation 1 #1] John finishes a $400\\text{ m}$ run in $55.6\\text{ s}$, correct to the nearest $0.1\\text{ s}$.\n(a) Write down the maximum absolute error of the measurement.\n(b) Find the least possible time taken by John to run $400\\text{ m}$.",
     "(a) $0.05\\text{ s}$  (b) $55.55\\text{ s}$", None),
    (2, 109, "[Consolidation 1 #2] The side length of a cube is measured as $8\\text{ cm}$, correct to the nearest cm.\n(a) What is the least possible side length of the cube?\n(b) Find the least possible volume of the cube.",
     "(a) $7.5\\text{ cm}$  (b) $421.875\\text{ cm}^3$", None),
    (3, 109, "[Consolidation 1 #3] The volume of a carton of juice is measured as $660\\text{ mL}$, correct to the nearest $10\\text{ mL}$.\n(a) Find the upper limit of the volume of the carton of juice.\n(b) Suppose that the carton of juice is equally poured into 13 cups. Is it possible that the volume of juice in each cup is measured as $52\\text{ mL}$ correct to the nearest mL? Explain your answer.",
     "(a) $665\\text{ mL}$  (b) No", None),
    (4, 115, "[Consolidation 2 #1] Cindy uses the mechanical scale on the right to measure the weight of a pack of potato chips. Suppose that the reading is $65\\text{ g}$.\n(a) Find the maximum absolute error.\n(b) Find the relative error.\n(c) Find the percentage error, correct to the nearest $0.01\\%$.",
     "(a) $2.5\\text{ g}$  (b) $\\frac{1}{26}$  (c) $3.85\\%$", "cons2_q1.png"),
    (5, 115, "[Consolidation 2 #2] The height of a door is measured as $2.00\\text{ m}$ with a relative error of $\\frac{1}{400}$.\n(a) Find the maximum absolute error of the height of the door.\n(b) What is the scale interval of the measuring tool?",
     "(a) $0.005\\text{ m}$  (b) $0.01\\text{ m}$", None),
    (6, 115, "[Consolidation 2 #3] Ryan measures that the weight of a papaya is $3.2\\text{ kg}$, correct to the nearest $0.1\\text{ kg}$. Susan measures the weight of a watermelon with a percentage error of $2.5\\%$.\n(a) Find the percentage error of Ryan's measurement.\n(b) Which measurement is more accurate? Explain your answer.",
     "(a) $1.5625\\%$  (b) Ryan", None),
]
for qn, pg, st, an, fig in cons_rows:
    cb.add(K, N, qn, pg, "Consolidation", "short_answer", st, an, figure=fig)

# ==================== 03.08 Exercise 3.1 (1 - 21) ====================
K, N = "ex3_1", "03.08 Exercise 3.1"
ex3_1 = [
    (1, 110, "In each of the following cases, find the absolute error.\n(a) Actual value: $275$; Measured value: $280$\n(b) Actual value: $10.2\\text{ L}$; Measured value: $10\\text{ L}$",
     "(a) $5$  (b) $0.2\\text{ L}$", None),
    (2, 110, "The total weight of a bag of marbles is $836\\text{ g}$.\n(a) David estimates that the total weight of the marbles is $800\\text{ g}$. Find the absolute error.\n(b) Sandy estimates that the total weight of the marbles is $850\\text{ g}$. Find the absolute error.",
     "(a) $36\\text{ g}$  (b) $14\\text{ g}$", None),
    (3, 110, "Write down the measured value and the degree of accuracy of each of the following measurements.\n(a) Measuring cup (see figure (a))\n(b) Mechanical scale (see figure (b))\n(c) Thermometer (see figure (c))",
     "(a) $175\\text{ mL}$, cor. to the nearest $25\\text{ mL}$  (b) $740\\text{ g}$, cor. to the nearest $20\\text{ g}$  (c) $4^\\circ\\text{C}$, cor. to the nearest $0.5^\\circ\\text{C}$",
     ["ex3_1_q03a.png", "ex3_1_q03b.png", "ex3_1_q03c.png"]),
    (4, 110, "The time of running $200\\text{ m}$ is measured as $29.3\\text{ s}$, correct to the nearest $0.1\\text{ s}$. Which of the following figures represents the range of the actual time of running $200\\text{ m}$?",
     "Figure (a)", ["ex3_1_q04a.png", "ex3_1_q04b.png"]),
    (5, 110, "In each of the following cases, find the maximum absolute error.\n(a) Scale interval: $10\\text{ g}$\n(b) Scale interval: $1\\text{ km/h}$",
     "(a) $5\\text{ g}$  (b) $0.5\\text{ km/h}$", None),
    (6, 110, "Complete the following table by finding the maximum absolute error, lower limit and upper limit.\n(a) Measured value: $77\\text{ kg}$, Scale interval: $1\\text{ kg}$\n(b) Measured value: $23.6\\text{ km}$, Scale interval: $0.2\\text{ km}$\n(c) Measured value: $19.31\\text{ s}$, Scale interval: $0.01\\text{ s}$",
     "(a) $0.5\\text{ kg}$, $76.5\\text{ kg}$, $77.5\\text{ kg}$  (b) $0.1\\text{ km}$, $23.5\\text{ km}$, $23.7\\text{ km}$  (c) $0.005\\text{ s}$, $19.305\\text{ s}$, $19.315\\text{ s}$", None),
    (7, 111, "The scale interval of a ruler is $0.1\\text{ cm}$.\n(a) Write down the maximum absolute error.\n(b) Suppose that the measured length of a pencil is $12.8\\text{ cm}$. Which of the following CANNOT be the actual length of the pencil? ($12.76\\text{ cm}$, $12.77\\text{ cm}$, $12.83\\text{ cm}$, $12.85\\text{ cm}$)",
     "(a) $0.05\\text{ cm}$  (b) $12.85\\text{ cm}$", None),
    (8, 111, "The lower limit and the upper limit of the size of an angle are $36.5^\\circ$ and $37.5^\\circ$ respectively.\n(a) Write down the measured size of the angle.\n(b) What is the degree of accuracy of the measurement?",
     "(a) $37^\\circ$  (b) cor. to the nearest degree", None),
    (9, 111, "The length of a wire is measured as $16.0\\text{ cm}$, correct to the nearest $0.1\\text{ cm}$.\n(a) Find the maximum absolute error of the measurement.\n(b) Find the upper limit of the length of the wire.",
     "(a) $0.05\\text{ cm}$  (b) $16.05\\text{ cm}$", None),
    (10, 111, "In the figure, the weight of the fish is measured as $0.5\\text{ kg}$.\n(a) Find the maximum absolute error of the measurement.\n(b) Find the lower limit of the weight of the fish.",
     "(a) $0.125\\text{ kg}$  (b) $0.375\\text{ kg}$", "ex3_1_q10.png"),
    (11, 111, "The volume of water in a fish tank is measured as $72.4\\text{ L}$, correct to the nearest $0.1\\text{ L}$.\n(a) Find the least possible volume of water in the fish tank.\n(b) Let $V\\text{ L}$ be the actual volume of water in the fish tank. Find the range of values of $V$.",
     "(a) $72.35\\text{ L}$  (b) $72.35 \\le V < 72.45$", None),
    (12, 111, "The time required by an athlete to run $100\\text{ m}$ is measured as $11.39\\text{ s}$, correct to the nearest $0.01\\text{ s}$.\n(a) Find the least possible time required by the athlete to run $100\\text{ m}$.\n(b) Let $t\\text{ s}$ be the actual time required by the athlete to run $100\\text{ m}$. Find the range of values of $t$.",
     "(a) $11.385\\text{ s}$  (b) $11.385 \\le t < 11.395$", None),
    (13, 111, "The total thickness of 400 pieces of paper is measured as $50\\text{ mm}$, correct to the nearest mm.\n(a) Find the least possible thickness of 400 pieces of paper.\n(b) Find the least possible thickness of a piece of paper.",
     "(a) $49.5\\text{ mm}$  (b) $0.123\\,75\\text{ mm}$", None),
    (14, 111, "The weight of a chair is measured as $2.34\\text{ kg}$, correct to the nearest $0.01\\text{ kg}$. Find the upper limit of the total weight of a dozen such chairs.",
     "$28.14\\text{ kg}$", None),
    (15, 112, "In the figure, the three sides of the triangle are measured as $5\\text{ cm}$, $12\\text{ cm}$ and $13\\text{ cm}$, correct to the nearest cm.\n(a) Find the least possible lengths of $AB$, $BC$ and $AC$.\n(b) Find the least possible perimeter of the triangle.",
     "(a) $4.5\\text{ cm}$, $11.5\\text{ cm}$, $12.5\\text{ cm}$  (b) $28.5\\text{ cm}$", "ex3_1_q15.png"),
    (16, 112, "The scale intervals of two measuring cylinders $P$ and $Q$ are $0.2\\text{ cm}^3$ and $0.5\\text{ cm}^3$ respectively. Cylinder $P$ contains some liquid and the reading is $17.4\\text{ cm}^3$.\n(a) Find the least possible volume of the liquid.\n(b) The liquid in cylinder $P$ is now completely transferred to cylinder $Q$. What is the reading?",
     "(a) $17.3\\text{ cm}^3$  (b) $17.5\\text{ cm}^3$", None),
    (17, 112, "The length and the width of a rectangular photo are measured as $12.5\\text{ cm}$ and $10.0\\text{ cm}$ respectively, correct to the nearest $0.1\\text{ cm}$.\n(a) Find the least possible area of the photo.\n(b) Let $x\\text{ cm}^2$ be the actual area of the photo. Find the range of values of $x$.",
     "(a) $123.8775\\text{ cm}^2$  (b) $123.8775 \\le x < 126.1275$", None),
    (18, 112, "In the figure, $\\triangle PQR$ is a triangular cardboard, where all the measurements are correct to the nearest cm. Let $A\\text{ cm}^2$ be the actual area of the cardboard. Find the range of values of $A$.",
     "$30.875 \\le A < 39.375$", "ex3_1_q18.png"),
    (19, 112, "The length of a thin rope is measured as $18.2\\text{ m}$, correct to the nearest $0.1\\text{ m}$. It is cut into $n$ pieces such that the length of each piece is measured as $12\\text{ cm}$, correct to the nearest cm.\n(a) Find the least possible length of each piece.\n(b) Find the greatest possible value of $n$.",
     "(a) $11.5\\text{ cm}$  (b) $158$", None),
    (20, 112, "The volume of a bucket of water is measured as $14.5\\text{ L}$, correct to the nearest $0.5\\text{ L}$. It is poured into $n$ glasses such that the volume of water in each glass is measured as $274\\text{ mL}$, correct to the nearest mL. Find the greatest possible value of $n$.",
     "$53$", None),
    (21, 112, "A pipe is termed 'regular' if its length is measured as $1.5\\text{ m}$ correct to the nearest $0.1\\text{ m}$.\n(a) Find the least possible length of a 'regular' pipe.\n(b) Someone claims that the total length of 28 'regular' pipes can be measured as $40\\text{ m}$ correct to the nearest m. Do you agree? Explain your answer.",
     "(a) $1.45\\text{ m}$  (b) No", None),
]
for qn, pg, st, an, fig in ex3_1:
    cb.add(K, N, qn, pg, "Exercise 3.1", "short_answer", st, an, figure=fig)

# ==================== 03.09 Exercise 3.2 (1 - 18) ====================
K, N = "ex3_2", "03.09 Exercise 3.2"
ex3_2 = [
    (1, 116, "The length and the width of a rectangle are measured with relative errors $\\frac{1}{20}$ and $\\frac{1}{12}$ respectively. Which measurement is more accurate?",
     "Length", None),
    (2, 116, "Sandy measures the volumes of juice in three cups $P$, $Q$ and $R$. The percentage errors corresponding to the measurements in cups $P$, $Q$ and $R$ are about $0.63\\%$, $0.49\\%$ and $0.52\\%$ respectively.\n(a) Which measurement is the most accurate?\n(b) Which measurement is the least accurate?",
     "(a) $Q$  (b) $P$", None),
    (3, 116, "In the figure, the length of the paper clip is measured as $2.8\\text{ cm}$.\n(a) Find the maximum absolute error.\n(b) Find the relative error.",
     "(a) $0.05\\text{ cm}$  (b) $\\frac{1}{56}$", "ex3_2_q03.png"),
    (4, 116, "John's weight is measured as $56\\text{ kg}$, correct to the nearest $2\\text{ kg}$.\n(a) Find the maximum absolute error.\n(b) Find the relative error.",
     "(a) $1\\text{ kg}$  (b) $\\frac{1}{56}$", None),
    (5, 116, "The duration of a green traffic light is measured as $25\\text{ s}$ with a relative error of $\\frac{1}{50}$. Find the maximum absolute error.",
     "$0.5\\text{ s}$", None),
    (6, 116, "The volume of a bucket of water is measured as $11.5\\text{ L}$ with a relative error of $\\frac{1}{23}$. Find the maximum absolute error.",
     "$0.5\\text{ L}$", None),
    (7, 116, "In each of the following cases, find the percentage error, correct to the nearest $0.01\\%$.\n(a) Relative error $= \\frac{1}{75}$\n(b) Measured value $= 24\\text{ g}$, maximum absolute error $= 0.5\\text{ g}$",
     "(a) $1.33\\%$  (b) $2.08\\%$", None),
    (8, 116, "Complete the following table.\n(a) Measured value: $80\\text{ cm}^3$ (cor. to the nearest $10\\text{ cm}^3$). Find the maximum absolute error, relative error (in the form $\\frac{1}{(\\quad)}$) and percentage error.\n(b) Measured value: $5.0\\text{ s}$ (cor. to the nearest ___ s), maximum absolute error: $0.05\\text{ s}$. Find the degree of accuracy, relative error (in the form $\\frac{1}{(\\quad)}$) and percentage error.",
     "(a) $5\\text{ cm}^3$, $\\frac{1}{(16)}$, $6.25\\%$  (b) $0.1$, $\\frac{1}{(100)}$, $1\\%$", None),
    (9, 116, "The speed of a car is measured as $70\\text{ km/h}$, correct to the nearest $5\\text{ km/h}$. Find the percentage error, correct to the nearest $0.01\\%$.",
     "$3.57\\%$", None),
    (10, 117, "The height of a tower is measured as $38.4\\text{ m}$, correct to the nearest $0.1\\text{ m}$. Find the percentage error, correct to 3 significant figures.",
     "$0.130\\%$", None),
    (11, 117, "The speed of a private car is measured as $80\\text{ km/h}$ with a percentage error of $2.5\\%$.\n(a) Find the maximum absolute error.\n(b) Find the least possible speed of the private car.",
     "(a) $2\\text{ km/h}$  (b) $78\\text{ km/h}$", None),
    (12, 117, "The time for Francis to finish a $100\\text{ m}$ run is measured as $12.50\\text{ s}$ with a percentage error of $0.08\\%$.\n(a) Find the maximum absolute error.\n(b) Is it possible that the actual time for Francis to finish the $100\\text{ m}$ run is $12.48\\text{ s}$? Explain your answer.",
     "(a) $0.01\\text{ s}$  (b) No", None),
    (13, 117, "The scale interval of a measuring cylinder is $0.2\\text{ cm}^3$. It contains some liquid. The least possible volume of the liquid is $17.5\\text{ cm}^3$.\n(a) Find the relative error.\n(b) Find the percentage error, correct to 3 significant figures.",
     "(a) $\\frac{1}{176}$  (b) $0.568\\%$", None),
    (14, 117, "The lower limit and the upper limit of the weight of a can of cookies are $3.22\\text{ kg}$ and $3.26\\text{ kg}$ respectively.\n(a) Find the relative error.\n(b) Find the percentage error, correct to 3 significant figures.",
     "(a) $\\frac{1}{162}$  (b) $0.617\\%$", None),
    (15, 117, "The duration of a song is measured as $3\\text{ min }12\\text{ s}$ with a relative error of $\\frac{1}{96}$. Find the upper limit of the duration of the song.",
     "$3\\text{ min }14\\text{ s}$", None),
    (16, 117, "The diameter of a pipe is measured as $26.80\\text{ mm}$ with a relative error of $\\frac{1}{1072}$. Is it possible that the actual diameter of the pipe is $26.84\\text{ mm}$? Explain your answer.",
     "No", None),
    (17, 117, "The width of a swimming pool is measured as $25.0\\text{ m}$, correct to the nearest $0.1\\text{ m}$. The depth of water in the swimming pool is measured as $2.20\\text{ m}$, correct to the nearest $0.02\\text{ m}$.\n(a) Find the percentage error in the measurement of the width of the swimming pool.\n(b) Which measurement is more accurate? Explain your answer.",
     "(a) $0.2\\%$  (b) Width", None),
    (18, 117, "The capacity of a plastic bucket is measured as $7.20\\text{ L}$, correct to the nearest $0.05\\text{ L}$. The capacity of a fish tank is measured as $240\\text{ L}$, correct to the nearest L.\n(a) Find the percentage error in the capacity of the plastic bucket, correct to 3 significant figures.\n(b) Which measurement is more accurate? Explain your answer.",
     "(a) $0.347\\%$  (b) Fish tank", None),
]
for qn, pg, st, an, fig in ex3_2:
    cb.add(K, N, qn, pg, "Exercise 3.2", "short_answer", st, an, figure=fig)

# ==================== 03.10 Chapter Quiz (1 - 7) ====================
K, N = "chapter_quiz", "03.10 Chapter Quiz"
cb.add(K, N, 1, 118, "Chapter Quiz", "single_choice",
       "Determine whether the following statement is true or false: A measured value must be larger than the actual value.",
       "False", options=["True", "False"], correct=2)
cb.add(K, N, 2, 118, "Chapter Quiz", "single_choice",
       "Determine whether the following statement is true or false: If the degree of accuracy of a measurement is correct to the nearest $0.2\\text{ kg}$, then the maximum absolute error is $0.2\\text{ kg}$.",
       "False", options=["True", "False"], correct=2)
cb.add(K, N, 3, 118, "Chapter Quiz", "single_choice",
       "Mr. Chan measures the height of a plant. The reading is $260\\text{ cm}$, correct to the nearest $10\\text{ cm}$. Which of the following cannot be the actual height of the plant?",
       "D", options=["$255\\text{ cm}$", "$258\\text{ cm}$", "$263\\text{ cm}$", "$265\\text{ cm}$"], correct=4)
cb.add(K, N, 4, 118, "Chapter Quiz", "single_choice",
       "The speed of a car is measured as $40\\text{ km/h}$. The percentage error in measuring the speed of the car is $5\\%$. The maximum absolute error is",
       "C", options=["$0.5\\text{ km/h}$.", "$1\\text{ km/h}$.", "$2\\text{ km/h}$.", "$4\\text{ km/h}$."], correct=3)
cb.add(K, N, 5, 118, "Chapter Quiz", "short_answer",
       "The scale interval of a measuring cup is $20\\text{ mL}$. The measuring cup contains some water. It is given that the least possible volume of water in the measuring cup is $270\\text{ mL}$.\n(a) Write down the maximum absolute error of the measurement.\n(b) Write down the measured volume of water.\n(c) Find the relative error of the measurement.",
       "(a) $10\\text{ mL}$  (b) $280\\text{ mL}$  (c) $\\frac{1}{28}$")
cb.add(K, N, 6, 118, "Chapter Quiz", "short_answer",
       "The rainfall of a city in a day is measured as $12.8\\text{ mm}$, correct to the nearest $0.1\\text{ mm}$.\n(a) Find the lower limit and the upper limit of the rainfall.\n(b) Find the percentage error of the measurement, correct to 3 significant figures.",
       "(a) Lower limit: $12.75\\text{ mm}$, upper limit: $12.85\\text{ mm}$  (b) $0.391\\%$")
cb.add(K, N, 7, 118, "Chapter Quiz", "short_answer",
       "The percentage error of a measurement is $1.25\\%$.\n(a) Find the relative error of the measurement.\n(b) Suppose that the measured value is $2.00\\text{ s}$. Find the degree of accuracy of the measurement.",
       "(a) $\\frac{1}{80}$  (b) cor. to the nearest $0.05\\text{ s}$")

# ==================== 03.11 Revision Exercise 3 (1 - 33) ====================
K, N = "rev3", "03.11 Revision Exercise 3"
rev3_sa = [
    (1, 119, "The scale interval of an electronic balance is $0.01\\text{ g}$.\n(a) Write down the maximum absolute error.\n(b) The weight of some powder is measured as $2.73\\text{ g}$. Find the least possible weight of the powder.",
     "(a) $0.005\\text{ g}$  (b) $2.725\\text{ g}$", None),
    (2, 119, "The length of a ribbon is measured as $16.0\\text{ cm}$, correct to the nearest $0.1\\text{ cm}$.\n(a) Write down the maximum absolute error.\n(b) Find the lower limit and the upper limit of the length of the ribbon.",
     "(a) $0.05\\text{ cm}$  (b) Lower limit: $15.95\\text{ cm}$, upper limit: $16.05\\text{ cm}$", None),
    (3, 119, "Mr. Li's weight is measured as $75\\text{ kg}$, correct to the nearest kg. Let $W\\text{ kg}$ be Mr. Li's actual weight. Find the range of values of $W$.",
     "$74.5 \\le W < 75.5$", None),
    (4, 119, "The upper limit of the length of a wire is $4.85\\text{ m}$. When it is equally divided into $n$ pieces, the least possible length of each piece is $28.5\\text{ cm}$. Find the greatest possible value of $n$.",
     "$17$", None),
    (5, 119, "Complete the following table by finding the missing values.\n(a) Measured value: $400\\text{ mL}$, Maximum absolute error: $25\\text{ mL}$. Find the relative error (in the form $\\frac{1}{(\\quad)}$), percentage error, lower limit and upper limit.\n(b) Measured value: $75\\text{ s}$, Relative error: $\\frac{1}{250}$. Find the maximum absolute error, percentage error, lower limit and upper limit.",
     "(a) $\\frac{1}{(16)}$, $6.25\\%$, $375\\text{ mL}$, $425\\text{ mL}$  (b) $0.3\\text{ s}$, $0.4\\%$, $74.7\\text{ s}$, $75.3\\text{ s}$", None),
    (6, 119, "The systolic blood pressure of a patient is measured as $100\\text{ mm Hg}$, correct to the nearest $2\\text{ mm Hg}$.\n(a) Find the lower limit and the upper limit of the systolic blood pressure of the patient.\n(b) Find the percentage error of the measurement.",
     "(a) Lower limit: $99\\text{ mm Hg}$, upper limit: $101\\text{ mm Hg}$  (b) $1\\%$", None),
    (7, 119, "Let $x\\text{ g}$ be the actual weight of a dictionary. The range of values of $x$ is $765 \\le x < 775$.\n(a) Write down the measured weight of the dictionary.\n(b) Find the relative error.\n(c) Find the percentage error, correct to 3 significant figures.",
     "(a) $770\\text{ g}$  (b) $\\frac{1}{154}$  (c) $0.649\\%$", None),
    (8, 120, "The time required by a car to speed up from $0\\text{ km/h}$ to $100\\text{ km/h}$ is measured as $4.6\\text{ s}$ with a relative error of $\\frac{1}{92}$.\n(a) Find the maximum absolute error of the time required.\n(b) Is it possible that the car speeds up from $0\\text{ km/h}$ to $100\\text{ km/h}$ in $4.5\\text{ s}$? Explain your answer.",
     "(a) $0.05\\text{ s}$  (b) No", None),
    (9, 120, "The weight of a metal block is measured as $40\\text{ kg}$ with a percentage error of $0.125\\%$.\n(a) Find the maximum absolute error of the measurement.\n(b) Find the scale interval of the measuring tool.",
     "(a) $0.05\\text{ kg}$  (b) $0.1\\text{ kg}$", None),
    (10, 120, "Mary measures that her height is $160\\text{ cm}$, correct to the nearest cm. Mary also measures her weight with a percentage error of $0.125\\%$.\n(a) Find the percentage error of the measurement of Mary's height.\n(b) Which measurement is more accurate? Explain your answer.",
     "(a) $0.3125\\%$  (b) Mary's weight", None),
    (11, 120, "The scale interval of a measuring cup is $10\\text{ cm}^3$. It contains some water. The reading is $160\\text{ cm}^3$.\n(a) Find the least possible volume of water in the measuring cup.\n(b) Susan divides the water into four equal portions. She uses a measuring cylinder to measure the volume of one portion of water. Suppose that the scale interval of the measuring cylinder is $2\\text{ cm}^3$. What are the possible readings of the measuring cylinder?",
     "(a) $155\\text{ cm}^3$  (b) $38\\text{ cm}^3$, $40\\text{ cm}^3$, $42\\text{ cm}^3$", None),
    (12, 120, "The side length of a square is measured as $14\\text{ cm}$, correct to the nearest cm. It is cut into two identical right-angled isosceles triangles. Let $A\\text{ cm}^2$ be the actual area of each triangle. Find the range of values of $A$.",
     "$91.125 \\le A < 105.125$", "rev3_q12.png"),
    (13, 120, "The weight of a bag of rice is measured as $40.0\\text{ kg}$, correct to the nearest $0.1\\text{ kg}$. It is packed into $n$ packets such that the weight of rice in each packet is measured as $20\\text{ g}$, correct to the nearest g. Find the greatest possible value of $n$.",
     "$2053$", None),
    (14, 120, "In a factory, a machine is termed 'normal' if the time required for the machine to fill up a bottle of drink is measured as $5.2\\text{ s}$ correct to the nearest $0.1\\text{ s}$.\n(a) Find the least possible time required for a 'normal' machine.\n(b) Someone claims that the total time required by a 'normal' machine to fill up 975 bottles can be measured as $83\\text{ min}$ correct to the nearest min. Do you agree? Explain your answer.",
     "(a) $5.15\\text{ s}$  (b) No", None),
    (15, 121, "The weight of a box is measured as $12.5\\text{ kg}$ with a relative error of $\\frac{1}{250}$. Find the least possible weight of the box.",
     "$12.45\\text{ kg}$", None),
    (16, 121, "The least possible volume of a cup of drink is $365\\text{ mL}$. The relative error of the measurement is $\\frac{1}{74}$. Find the measured volume of the cup of drink.",
     "$370\\text{ mL}$", None),
    (17, 121, "The duration of a film is measured as $102\\text{ min}$, correct to the nearest min. The duration of a drama is $135\\text{ min}$, correct to the nearest $5\\text{ min}$.\n(a) Find the percentage error in the duration of the film, correct to 3 significant figures.\n(b) Which measurement is more accurate? Explain your answer.",
     "(a) $0.490\\%$  (b) Film", None),
    (18, 121, "The weight of a dog is measured as $3.84\\text{ kg}$, correct to the nearest $0.01\\text{ kg}$. The weight of a horse is measured as $491\\text{ kg}$, correct to the nearest kg.\n(a) Find the percentage error in the weight of the dog, correct to 3 significant figures.\n(b) Which measurement is more accurate? Explain your answer.",
     "(a) $0.130\\%$  (b) Horse", None),
    (19, 121, "The length, the width and the height of a cuboid are measured as $12\\text{ cm}$, $10\\text{ cm}$ and $8\\text{ cm}$ respectively correct to the nearest cm. Let $V\\text{ cm}^3$ be the actual volume of the cuboid. Find the range of values of $V$.",
     "$819.375 \\le V < 1115.625$", "rev3_q19.png"),
    (20, 121, "The weight of office paper is printed on the package: 80 gsm. It means that the weight of a piece of A0 size paper is $80\\text{ g}$. Suppose that the weight $80\\text{ g}$ is correct to the nearest $0.2\\text{ g}$.\n(a) Find the least possible weight of the piece of A0 size paper.\n(b) The weight of a piece of A4 size paper is $\\frac{1}{16}$ of the weight of a piece of A0 size paper.\n(i) Find the least possible weight of a piece of A4 size paper.\n(ii) Is it possible that the total weight of 1 ream (500 pieces) A4 size paper is measured as $2496\\text{ g}$, correct to the nearest g? Explain your answer.",
     "(a) $79.9\\text{ g}$  (b) (i) $4.993\\,75\\text{ g}$  (ii) No", None),
]
for qn, pg, st, an, fig in rev3_sa:
    cb.add(K, N, qn, pg, "Revision Exercise 3", "short_answer", st, an, figure=fig)

# Rev 3 MC Q21 - Q30
rev3_mc = [
    (21, 122, "In the figure, the scale interval of the thermometer is", "C",
     ["$10^\\circ\\text{C}$.", "$5^\\circ\\text{C}$.", "$1^\\circ\\text{C}$.", "$0.5^\\circ\\text{C}$."], 3, "rev3_q21.png"),
    (22, 122, "Three neighbouring markings on a ruler are $6.6\\text{ cm}$, $6.7\\text{ cm}$ and $6.8\\text{ cm}$. The maximum absolute error of a measurement is", "B",
     ["$0.1\\text{ mm}$.", "$0.5\\text{ mm}$.", "$1\\text{ mm}$.", "$2\\text{ mm}$."], 2, None),
    (23, 122, "The volume of water in a cup is measured as $250\\text{ mL}$, correct to the nearest $10\\text{ mL}$. The least possible volume of water is", "C",
     ["$5\\text{ mL}$.", "$240\\text{ mL}$.", "$245\\text{ mL}$.", "$249\\text{ mL}$."], 3, None),
    (24, 122, "The capacity of a container is measured as $2.3\\text{ m}^3$, correct to the nearest $0.1\\text{ m}^3$. Let $x\\text{ m}^3$ be the actual capacity of the container. Which of the following is the range of values of $x$?", "D",
     ["$2.2 < x \\le 2.3$", "$2.3 \\le x < 2.4$", "$2.25 < x \\le 2.35$", "$2.25 \\le x < 2.35$"], 4, None),
    (25, 122, "Mr. Lee uses a machine to pack some gifts. The time required for the machine to pack each gift is measured as $4.5\\text{ s}$, correct to the nearest $0.1\\text{ s}$. Which of the following cannot be the actual time required?", "D",
     ["$4.45\\text{ s}$", "$4.5\\text{ s}$", "$4.54\\text{ s}$", "$4.9\\text{ s}$"], 4, None),
    (26, 122, "If the side length of a square is measured as $5.3\\text{ cm}$ and the measurement is correct to the nearest $0.1\\text{ cm}$, then the least possible area of the square is", "B",
     ["$27.04\\text{ cm}^2$.", "$27.5625\\text{ cm}^2$.", "$28\\text{ cm}^2$.", "$28.05\\text{ cm}^2$."], 2, None),
    (27, 122, "In the figure, the length of the eraser is measured as $3.2\\text{ cm}$. The relative error of the measurement is", "C",
     ["$\\frac{1}{8}$.", "$\\frac{1}{16}$.", "$\\frac{1}{32}$.", "$\\frac{1}{64}$."], 3, "rev3_q27.png"),
    (28, 122, "The time that a student spent on answering a question is measured as $20\\text{ s}$ with a relative error of $\\frac{1}{40}$. Find the least possible time spent by the student.", "C",
     ["$18\\text{ s}$", "$19\\text{ s}$", "$19.5\\text{ s}$", "$19.8\\text{ s}$"], 3, None),
    (29, 122, "The speed of a bus is measured as $72\\text{ km/h}$, correct to the nearest $2\\text{ km/h}$. Find the percentage error, correct to 3 significant figures.", "A",
     ["$1.39\\%$", "$1.43\\%$", "$2.78\\%$", "$2.86\\%$"], 1, None),
    (30, 122, "The upper limit and the lower limit of the size of an angle are $74.5^\\circ$ and $73.5^\\circ$ respectively. Find the percentage error, correct to 3 significant figures.", "B",
     ["$0.671\\%$", "$0.676\\%$", "$0.680\\%$", "$0.685\\%$"], 2, None),
]
for qn, pg, st, an, opts, cor, fig in rev3_mc:
    cb.add(K, N, qn, pg, "Revision Exercise 3", "single_choice", st, an, options=opts, correct=cor, figure=fig)

# Rev 3 Exam Practice Q31 - Q33
cb.add(K, N, 31, 123, "Revision Exercise 3", "short_answer",
       "A pack of chocolate is termed 'standard' if its weight is measured as $230\\text{ g}$ correct to the nearest g.\n(a) Find the least possible weight of a 'standard' pack of chocolate.\n(b) Someone claims that the total weight of 43 'standard' packs of chocolate can be measured as $9.8\\text{ kg}$ correct to the nearest $0.1\\text{ kg}$. Do you agree? Explain your answer.",
       "(a) $229.5\\text{ g}$  (b) No")
cb.add(K, N, 32, 123, "Revision Exercise 3", "single_choice",
       "If the radius of a circle is measured as $13\\text{ cm}$ correct to the nearest cm, then the least possible area of the circle is",
       "B", options=["$144\\pi\\text{ cm}^2$.", "$156.25\\pi\\text{ cm}^2$.", "$166.41\\pi\\text{ cm}^2$.", "$169\\pi\\text{ cm}^2$."], correct=2)
cb.add(K, N, 33, 123, "Revision Exercise 3", "single_choice",
       "There is a bottle of coke. The volume of coke in the bottle is measured as $2\\text{ L}$ correct to the nearest $50\\text{ mL}$. If the bottle of coke is poured into $n$ small cups such that the volume of coke in each small cup is measured as $30\\text{ mL}$ correct to the nearest mL, find the greatest possible value of $n$.",
       "C", options=["$66$", "$67$", "$68$", "$69$"], correct=3)

# ==================== 03.12 Skill-up Zone (1 - 5) ====================
K, N = "skill_up", "03.12 Skill-up Zone"
cb.add(K, N, 1, 124, "Skill-up Zone", "short_answer",
       "The length of a table is measured as $2.28\\text{ m}$ correct to the nearest $0.01\\text{ m}$.\n(a) Write down the maximum absolute error of the measurement.\n(b) Let $x\\text{ m}$ be the actual length of the table. Find the range of values of $x$.",
       "(a) $0.005\\text{ m}$  (b) $2.275 \\le x < 2.285$")
cb.add(K, N, 2, 124, "Skill-up Zone", "single_choice",
       "The temperature of a glass of water is measured as $30^\\circ\\text{C}$ correct to the nearest $^\\circ\\text{C}$. Let $T^\\circ\\text{C}$ be the actual temperature of the glass of water. Find the range of values of $T$.",
       "C", options=["$29 \\le T < 31$", "$29 < T \\le 31$", "$29.5 \\le T < 30.5$", "$29.5 < T \\le 30.5$"], correct=3)
cb.add(K, N, 3, 124, "Skill-up Zone", "short_answer",
       "The length and the width of a rectangle are measured as $12\\text{ cm}$ and $9\\text{ cm}$ respectively correct to the nearest cm.\n(a) Write down the maximum absolute error of the measurements.\n(b) Find the least possible area of the rectangle.\n(c) Let $A\\text{ cm}^2$ be the actual area of the rectangle. Find the range of values of $A$.",
       "(a) $0.5\\text{ cm}$  (b) $97.75\\text{ cm}^2$  (c) $97.75 \\le A < 118.75$")
cb.add(K, N, 4, 124, "Skill-up Zone", "single_choice",
       "The base and the height of a parallelogram are measured as $10\\text{ cm}$ and $6\\text{ cm}$ respectively correct to the nearest cm. Let $A\\text{ cm}^2$ be the actual area of the parallelogram. Find the range of values of $A$.",
       "A", options=["$52.25 \\le A < 68.25$", "$52.25 < A \\le 68.25$", "$59.5 \\le A < 60.5$", "$59.5 < A \\le 60.5$"], correct=1)
cb.add(K, N, 5, 125, "Skill-up Zone", "short_answer",
       "In the figure, $ABCDEF$ can be divided into two rectangles, where all measurements are correct to the nearest cm.\n(a) Write down the maximum absolute error of the measurements.\n(b) Find the least possible area of $ABCDEF$.\n(c) Let $x\\text{ cm}^2$ be the actual area of $ABCDEF$. Find the range of values of $x$.",
       "(a) $0.5\\text{ cm}$  (b) $74.5\\text{ cm}^2$  (c) $74.5 \\le x < 102.5$",
       figure="su3_q5.png")

# ==================== 03.13 Investigation Task (1 - 5) ====================
K, N = "investigation", "03.13 Investigation Task"
cb.add(K, N, 1, 126, "Investigation Task", "short_answer",
       "The length and the width of a rectangle are measured as $15\\text{ cm}$ and $10\\text{ cm}$ respectively, correct to the nearest cm.\n(a) Write down the maximum absolute error of the measurements.\n(b) (i) Find the lower limits of the length and the width of the rectangle.\n(ii) Find the upper limits of the length and the width of the rectangle.",
       "(a) $0.5\\text{ cm}$  (b) (i) Length: $14.5\\text{ cm}$; Width: $9.5\\text{ cm}$  (ii) Length: $15.5\\text{ cm}$; Width: $10.5\\text{ cm}$",
       figure="inv3_q1.png")
cb.add(K, N, 2, 126, "Investigation Task", "short_answer",
       "According to the results in Q1:\n(a) Find the lower limit of the area of the rectangle in Q1.\n(b) Find 'measured area $-$ lower limit of the area' of the rectangle in Q1.",
       "(a) $137.75\\text{ cm}^2$  (b) $12.25\\text{ cm}^2$")
cb.add(K, N, 3, 126, "Investigation Task", "short_answer",
       "According to the results in Q1:\n(a) Find the upper limit of the area of the rectangle in Q1.\n(b) Find 'upper limit of the area $-$ measured area' of the rectangle in Q1.",
       "(a) $162.75\\text{ cm}^2$  (b) $12.75\\text{ cm}^2$")
cb.add(K, N, 4, 126, "Investigation Task", "short_answer",
       "Are the results in Q2(b) and Q3(b) the same? If they are not, which result is larger?",
       "No, Q3(b)")
cb.add(K, N, 5, 126, "Investigation Task", "short_answer",
       "Among the lower limit and the upper limit of the area of a plane figure, the error is larger by taking (the upper limit / the lower limit) in calculation. This error is an example of accumulated error.",
       "the upper limit")

cb.save("2A Ch3 Measurement and Error", update_manifest=False)
