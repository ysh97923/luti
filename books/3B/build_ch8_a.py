import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3B", "ch8", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3B", "verify_sheets")
OUT_JSON = os.path.join(ROOT, "workspaces", "3B", "ch8", "part_a_items.json")

os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # 08.01 Review Quiz (p38)
    ("fig_rq_1a.png", 38, [737, 701, 888, 765]),
    ("fig_rq_1b.png", 38, [737, 764, 886, 828]),
    # 08.02 Exercise 8.0 (p39)
    ("fig_ex80_3.png", 39, [767, 260, 918, 336]),
    ("fig_ex80_5a.png", 39, [150, 488, 272, 550]),
    ("fig_ex80_5b.png", 39, [401, 488, 520, 556]),
    ("fig_ex80_6.png", 39, [773, 571, 918, 646]),
    # 08.03 Quick Drill 1 & 08.04 Test Yourself 1 (p40)
    ("fig_qd8_1.png", 40, [304, 789, 486, 845]),
    ("fig_ty8_1.png", 40, [733, 830, 913, 875]),
    # 08.06 Concept Check 1 (p42)
    ("fig_cc8_1_3.png", 42, [151, 281, 308, 326]),
    ("fig_cc8_1_4.png", 42, [431, 281, 558, 326]),
    ("fig_cc8_1_5.png", 42, [507, 338, 672, 392]),
    # 08.05 Classwork 8.3 (p43)
    ("fig_cw8_3.png", 43, [693, 198, 906, 283]),
    # 08.06 Concept Check 2 & 08.05 Classwork 8.4 (p45)
    ("fig_cc8_2.png", 45, [708, 107, 903, 268]),
    ("fig_cw8_4.png", 45, [690, 412, 906, 556]),
    # 08.07 Consolidation 1 (p46)
    ("fig_c8_1_1.png", 46, [308, 177, 513, 252]),
    ("fig_c8_1_4.png", 46, [303, 425, 520, 588]),
    # 08.08 Exercise 8.1 (p47-49)
    ("fig_ex81_3.png", 47, [762, 307, 920, 360]),
    ("fig_ex81_4.png", 47, [739, 417, 918, 492]),
    ("fig_ex81_8.png", 47, [781, 766, 918, 858]),
    ("fig_ex81_9.png", 48, [790, 74, 943, 146]),
    ("fig_ex81_10.png", 48, [738, 163, 943, 308]),
    ("fig_ex81_11.png", 48, [757, 322, 943, 469]),
    ("fig_ex81_14.png", 48, [708, 725, 944, 813]),
    ("fig_ex81_15.png", 49, [730, 75, 921, 166]),
    ("fig_ex81_17.png", 49, [684, 336, 916, 449]),
    ("fig_ex81_18.png", 49, [727, 465, 919, 610]),
    ("fig_ex81_19.png", 49, [712, 661, 919, 762]),
    # 08.06 Concept Check 3 & 08.05 Classwork 8.5 (p51)
    ("fig_cc8_3.png", 51, [688, 108, 900, 249]),
    ("fig_cw8_5.png", 51, [696, 611, 906, 709]),
    # 08.05 Classwork 8.6-8.9 (p52-54)
    ("fig_cw8_6.png", 52, [721, 211, 923, 291]),
    ("fig_cw8_7.png", 52, [718, 709, 922, 821]),
    ("fig_cw8_8.png", 53, [697, 202, 907, 297]),
    ("fig_cw8_9.png", 54, [716, 218, 916, 325]),
    # 08.07 Consolidation 2 (p55)
    ("fig_c8_2_1.png", 55, [737, 120, 900, 199]),
    ("fig_c8_2_2.png", 55, [702, 224, 919, 348]),
    ("fig_c8_2_3.png", 55, [684, 355, 918, 458]),
    ("fig_c8_2_4.png", 55, [263, 536, 513, 616]),
    # 08.09 Exercise 8.2 (p56-58)
    ("fig_ex82_1.png", 56, [721, 218, 942, 278]),
    ("fig_ex82_2.png", 56, [754, 299, 943, 396]),
    ("fig_ex82_3.png", 56, [753, 419, 941, 529]),
    ("fig_ex82_4.png", 56, [714, 558, 942, 654]),
    ("fig_ex82_5.png", 56, [724, 673, 942, 772]),
    ("fig_ex82_6.png", 56, [790, 787, 943, 919]),
    ("fig_ex82_7.png", 57, [694, 72, 917, 198]),
    ("fig_ex82_8.png", 57, [688, 219, 915, 333]),
    ("fig_ex82_9.png", 57, [703, 349, 919, 469]),
    ("fig_ex82_10.png", 57, [751, 482, 919, 581]),
    ("fig_ex82_11.png", 57, [697, 597, 919, 717]),
    ("fig_ex82_12.png", 57, [736, 767, 915, 882]),
    ("fig_ex82_13.png", 58, [757, 74, 942, 196]),
    ("fig_ex82_14.png", 58, [735, 227, 941, 334]),
    ("fig_ex82_15.png", 58, [746, 350, 942, 458]),
    ("fig_ex82_16.png", 58, [771, 495, 942, 613]),
    ("fig_ex82_17.png", 58, [741, 631, 942, 738]),
    ("fig_ex82_18.png", 58, [763, 781, 942, 922]),
    # 08.06 Concept Check 4 & 5 (p60)
    ("fig_cc8_4.png", 60, [750, 107, 922, 232]),
    ("fig_cc8_5.png", 60, [741, 712, 912, 838]),
    # 08.03 Quick Drill 2 & 08.04 Test Yourself 2 (p61)
    ("fig_qd8_2a.png", 61, [114, 148, 269, 272]),
    ("fig_qd8_2b.png", 61, [393, 148, 540, 272]),
    ("fig_ty8_2.png", 61, [735, 156, 864, 253]),
    # 08.05 Classwork 8.11-8.15 (p62-65)
    ("fig_cw8_11.png", 62, [773, 184, 875, 293]),
    ("fig_cw8_12.png", 63, [716, 333, 882, 422]),
    ("fig_cw8_13.png", 63, [696, 804, 904, 916]),
    ("fig_cw8_14.png", 64, [718, 502, 929, 672]),
    ("fig_cw8_15.png", 65, [710, 256, 885, 408]),
    # 08.07 Consolidation 3 (p66)
    ("fig_c8_3_1a.png", 66, [170, 150, 368, 268]),
    ("fig_c8_3_1b.png", 66, [421, 153, 602, 253]),
    ("fig_c8_3_2.png", 66, [831, 282, 943, 431]),
    ("fig_c8_3_3.png", 66, [716, 446, 942, 546]),
    ("fig_c8_3_4.png", 66, [763, 558, 942, 668]),
    # 08.10 Exercise 8.3 (p67-70)
    ("fig_ex83_3.png", 67, [761, 363, 919, 485]),
    ("fig_ex83_4.png", 67, [752, 506, 917, 594]),
    ("fig_ex83_7.png", 67, [787, 712, 914, 822]),
    ("fig_ex83_8.png", 67, [722, 843, 918, 913]),
    ("fig_ex83_9.png", 68, [777, 74, 942, 148]),
    ("fig_ex83_10.png", 68, [806, 166, 936, 274]),
    ("fig_ex83_11.png", 68, [796, 290, 942, 419]),
    ("fig_ex83_12.png", 68, [727, 424, 940, 544]),
    ("fig_ex83_13.png", 68, [737, 559, 942, 648]),
    ("fig_ex83_14.png", 68, [699, 663, 943, 790]),
    ("fig_ex83_15.png", 68, [748, 807, 943, 922]),
    ("fig_ex83_16.png", 69, [757, 100, 920, 212]),
    ("fig_ex83_17.png", 69, [782, 229, 917, 323]),
    ("fig_ex83_18.png", 69, [743, 342, 918, 452]),
    ("fig_ex83_19.png", 69, [748, 467, 918, 581]),
    ("fig_ex83_20.png", 69, [731, 598, 918, 709]),
    ("fig_ex83_21.png", 69, [722, 728, 920, 853]),
    ("fig_ex83_22.png", 70, [745, 73, 944, 171]),
    ("fig_ex83_23.png", 70, [769, 206, 943, 328]),
    ("fig_ex83_24.png", 70, [739, 347, 915, 490]),
    ("fig_ex83_25.png", 70, [751, 521, 944, 620]),
    # 08.05 Classwork 8.16 & 8.18 (p71, p73)
    ("fig_cw8_16.png", 71, [702, 331, 895, 434]),
    ("fig_cw8_18.png", 73, [713, 198, 882, 275]),
    # 08.07 Consolidation 4 (p73)
    ("fig_c8_4_1.png", 73, [723, 713, 916, 800]),
    ("fig_c8_4_2.png", 73, [736, 830, 916, 932]),
    # 08.11 Exercise 8.4 (p74-75)
    ("fig_ex84_1.png", 74, [773, 212, 943, 314]),
    ("fig_ex84_2.png", 74, [736, 333, 943, 437]),
    ("fig_ex84_3.png", 74, [762, 452, 942, 526]),
    ("fig_ex84_5.png", 74, [769, 593, 941, 686]),
    ("fig_ex84_6.png", 74, [748, 700, 941, 795]),
    ("fig_ex84_7.png", 75, [704, 79, 918, 162]),
    ("fig_ex84_10.png", 75, [784, 353, 922, 463]),
    ("fig_ex84_11.png", 75, [752, 482, 920, 558]),
    ("fig_ex84_12.png", 75, [752, 570, 919, 649]),
]

cb = ChapterBuilder(
    8,
    "02 Chapter 8 Trigonometry (2)",
    "ch8",
    book_prefix="3B",
    book_name="教图 创新数学【教材 英文版】 3B",
    source_pdf=PDF_PATH,
)

# ==================== 08.01 Review Quiz (1) ====================
N = "08.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 38, "Review Quiz 1", "short_answer",
       "Find the unknown in each of the following figures. Give the answers correct to 3 significant figures.\n(a) $k$\n(b) $\\theta$",
       "(a) $15.7$  (b) $27.3^\\circ$",
       figure=["fig_rq_1a.png", "fig_rq_1b.png"])

# ==================== 08.02 Exercise 8.0 (1 - 8) ====================
N = "08.02 Exercise 8.0"
K = "ex8_0"
cb.add(K, N, 1, 39, "Ex 8.0 Q1", "short_answer",
       "Simplify the following ratios.\n(a) $5 : 40$\n(b) $24\\text{ m} : 0.24\\text{ km}$",
       "(a) $1 : 8$  (b) $1 : 10$")
cb.add(K, N, 2, 39, "Ex 8.0 Q2", "short_answer",
       "The base and the height of a parallelogram are $20\\text{ cm}$ and $15\\text{ cm}$ respectively. Find the ratio of the base to the height of the parallelogram.",
       "$4 : 3$")
cb.add(K, N, 3, 39, "Ex 8.0 Q3", "short_answer",
       "In the figure, $PR \\perp QR$, $PQ = 7$ and $PR = 5$. Find $QR$, correct to 3 significant figures.",
       "$4.90$",
       figure="fig_ex80_3.png")
cb.add(K, N, 4, 39, "Ex 8.0 Q4", "short_answer",
       "In $\\triangle ABC$, $AB = AC = 29$ and $BC = 40$. $H$ is a point on $BC$ such that $AH \\perp BC$.\n(a) Write down the length of $BH$.\n(b) Find $AH$.",
       "(a) $20$  (b) $21$")
cb.add(K, N, 5, 39, "Ex 8.0 Q5", "short_answer",
       "Find the unknown in each of the following figures. (Give the answers correct to 3 significant figures.)\n(a) $k$\n(b) $\\theta$",
       "(a) $16.5$  (b) $37.9^\\circ$",
       figure=["fig_ex80_5a.png", "fig_ex80_5b.png"])
cb.add(K, N, 6, 39, "Ex 8.0 Q6", "short_answer",
       "In the figure, $\\triangle ABC$ is an obtuse-angled triangle, where $\\angle ABC = 142^\\circ$. $AB$ is produced to $H$ such that $CH \\perp AH$.\n(a) Write down the size of $\\angle CBH$.\n(b) Find $CH$, correct to 3 significant figures.",
       "(a) $38^\\circ$  (b) $6.77$",
       figure="fig_ex80_6.png")
cb.add(K, N, 7, 39, "Ex 8.0 Q7", "short_answer",
       "In $\\triangle ABC$, $\\angle ABC = 90^\\circ$ and $AB : BC = 3 : 4$.\n(a) If $AB = 12\\text{ cm}$, find $BC$.\n(b) Find $AB : AC$.",
       "(a) $16\\text{ cm}$  (b) $3 : 5$")
cb.add(K, N, 8, 39, "Ex 8.0 Q8", "short_answer",
       "$ABCD$ is a right-angled trapezium, where $AB \\perp BC$, $BC \\perp CD$, $AB = 8$, $BC = 9$ and $CD = 20$.\n(a) Find $AD$.\n(b) Find $\\angle ADC$, correct to 3 significant figures.",
       "(a) $15$  (b) $36.9^\\circ$")

# ==================== 08.03 Quick Drill (1 - 2) ====================
N = "08.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 40, "Quick Drill 1", "short_answer",
       "In the figure, the horizontal distance and the vertical distance of an inclined road are $240\\text{ m}$ and $40\\text{ m}$ respectively. Find the gradient of the road in fraction form.",
       "$\\frac{1}{6}$",
       figure="fig_qd8_1.png")
cb.add(K, N, 2, 61, "Quick Drill 2", "short_answer",
       "In each of the following cases, find the compass bearing and true bearing of $P$ from $O$.\n(a) Refer to figure (a).\n(b) Refer to figure (b).",
       "(a) $\\text{N}63^\\circ\\text{W}$, $297^\\circ$  (b) $\\text{S}61^\\circ\\text{E}$, $119^\\circ$",
       figure=["fig_qd8_2a.png", "fig_qd8_2b.png"])

# ==================== 08.04 Test Yourself (1 - 2) ====================
N = "08.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 40, "Test Yourself 1", "short_answer",
       "In the figure, the horizontal distance and the vertical distance of an inclined road are $280\\text{ m}$ and $28\\text{ m}$ respectively. Find the gradient of the road in fraction form.",
       "$\\frac{1}{10}$",
       figure="fig_ty8_1.png")
cb.add(K, N, 2, 61, "Test Yourself 2", "short_answer",
       "In the figure, find the compass bearing and true bearing of\n(a) $P$ from $O$,\n(b) $Q$ from $O$.",
       "(a) $\\text{N}52^\\circ\\text{E}$, $052^\\circ$  (b) $\\text{S}43^\\circ\\text{W}$, $223^\\circ$",
       figure="fig_ty8_2.png")

# ==================== 08.05 Classwork (8.1 - 8.18) ====================
N = "08.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 41, "Classwork 8.1", "short_answer",
       "A cable car travels up a straight cable with a gradient of $1 : 4$. If the vertical distance travelled by the cable car is $150\\text{ m}$, find\n(a) the horizontal distance travelled by the cable car,\n(b) the actual distance travelled by the cable car, correct to 3 significant figures.",
       "(a) $600\\text{ m}$  (b) $618\\text{ m}$")
cb.add(K, N, 2, 42, "Classwork 8.2", "short_answer",
       "A car travels down a straight road. The gradient of the road is $1 : 8$.\n(a) Find the angle of inclination of the road, correct to the nearest $0.1^\\circ$.\n(b) If the vertical distance travelled by the car is $13\\text{ m}$, find the actual distance travelled by the car, correct to the nearest m.",
       "(a) $7.1^\\circ$  (b) $105\\text{ m}$")
cb.add(K, N, 3, 43, "Classwork 8.3", "short_answer",
       "In the figure, $A$, $D$ and $C$ lie on a horizontal line. $AB$ and $BC$ are two straight roads. The angle of inclination of road $AB$ is $5^\\circ$. $BD \\perp AC$, $BD = 3\\text{ m}$ and $AC = 70\\text{ m}$.\n(a) Find the distance between $C$ and $D$, correct to 3 significant figures.\n(b) Which road is steeper? Explain your answer.",
       "(a) $35.7\\text{ m}$  (b) road $AB$",
       figure="fig_cw8_3.png")
cb.add(K, N, 4, 45, "Classwork 8.4", "short_answer",
       "In the figure, the scale of the contour map is $1 : 60\\,000$. $PQ$ is a straight road and is measured as $2.5\\text{ cm}$ on the map.\n(a) Find the gradient of road $PQ$ in the form $1 : n$.\n(b) Find the angle of inclination of road $PQ$, correct to the nearest $0.1^\\circ$.",
       "(a) $1 : 5$  (b) $11.3^\\circ$",
       figure="fig_cw8_4.png")
cb.add(K, N, 5, 51, "Classwork 8.5", "short_answer",
       "In the figure, the height of a building $ST$ is $30\\text{ m}$. A bird is at a point $R$ which is at the same horizontal level as the top $S$ of the building. The angle of depression of $T$ from $R$ is $43^\\circ$. Find $RS$, correct to 3 significant figures.",
       "$32.2\\text{ m}$",
       figure="fig_cw8_5.png")
cb.add(K, N, 6, 52, "Classwork 8.6", "short_answer",
       "In the figure, the height of a tree $AB$ is $5\\text{ m}$. $C$ is a point on the horizontal ground which is $12\\text{ m}$ away from the tree. Find the angle of depression of $C$ from $A$, correct to the nearest degree.",
       "$23^\\circ$",
       figure="fig_cw8_6.png")
cb.add(K, N, 7, 52, "Classwork 8.7", "short_answer",
       "In the figure, the heights of a tower and a lamppost are $10\\text{ m}$ and $6\\text{ m}$ respectively and they are $15\\text{ m}$ apart. Find the angle of depression of the top of the lamppost from the top of the tower, correct to the nearest $0.1^\\circ$.",
       "$14.9^\\circ$",
       figure="fig_cw8_7.png")
cb.add(K, N, 8, 53, "Classwork 8.8", "short_answer",
       "In the figure, $PQ$ and $RS$ are two vertical flagpoles. The height of $RS$ is $3.4\\text{ m}$. The angle of elevation of $P$ from $R$ is $18^\\circ$. The angle of depression of $Q$ from $R$ is $26^\\circ$.\n(a) Find the horizontal distance between the two flagpoles.\n(b) Find the height of the flagpole $PQ$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $6.97\\text{ m}$  (b) $5.66\\text{ m}$",
       figure="fig_cw8_8.png")
cb.add(K, N, 9, 54, "Classwork 8.9", "short_answer",
       "In the figure, the angles of elevation of the top $S$ of a tree $ST$ from two points $P$ and $Q$ are $48^\\circ$ and $54^\\circ$ respectively, where $P$, $T$ and $Q$ lie on a horizontal line. It is given that $PQ = 35\\text{ m}$.\n(a) Find the height of the tree.\n(b) Find the distance between $Q$ and $S$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $21.5\\text{ m}$  (b) $26.6\\text{ m}$",
       figure="fig_cw8_9.png")
cb.add(K, N, 10, 61, "Classwork 8.10", "short_answer",
       "If the true bearing of $P$ from $Q$ is $158^\\circ$, find the compass bearing of $Q$ from $P$.",
       "$\\text{N}22^\\circ\\text{W}$")
cb.add(K, N, 11, 62, "Classwork 8.11", "short_answer",
       "In the figure, the compass bearing of $C$ from $O$ is $\\text{N}58^\\circ\\text{W}$ and the compass bearing of $D$ from $O$ is $\\text{S}20^\\circ\\text{W}$. If $C$ and $D$ are equidistant from $O$, find\n(a) the compass bearing of $D$ from $C$,\n(b) the true bearing of $C$ from $D$.",
       "(a) $\\text{S}19^\\circ\\text{E}$  (b) $341^\\circ$",
       figure="fig_cw8_11.png")
cb.add(K, N, 12, 63, "Classwork 8.12", "short_answer",
       "In the figure, Paul cycles $850\\text{ m}$ in the direction $\\text{N}55^\\circ\\text{E}$ from his home $H$ to a park $P$. Then he cycles due south to a market $M$, which is due east of his home $H$. Find the distance between $H$ and $M$, correct to 3 significant figures.",
       "$696\\text{ m}$",
       figure="fig_cw8_12.png")
cb.add(K, N, 13, 63, "Classwork 8.13", "short_answer",
       "In the figure, $P$, $Q$ and $R$ are three buildings on the horizontal ground. The compass bearing of $P$ from $Q$ is $\\text{S}36^\\circ\\text{W}$. The compass bearing of $Q$ from $R$ is $\\text{N}54^\\circ\\text{W}$. $P$ and $R$ are $40\\text{ m}$ and $96\\text{ m}$ away from $Q$ respectively. Find the distance between $P$ and $R$.",
       "$104\\text{ m}$",
       figure="fig_cw8_13.png")
cb.add(K, N, 14, 64, "Classwork 8.14", "short_answer",
       "In the figure, a car first travelled from a building $B$ to a market $M$ in the direction $240^\\circ$ and then travelled $24\\text{ km}$ in the direction $150^\\circ$ to a restaurant $R$. Finally, the car travelled $45\\text{ km}$ directly back to $B$. Find the true bearing of $R$ from $B$, correct to the nearest degree.",
       "$208^\\circ$",
       figure="fig_cw8_14.png")
cb.add(K, N, 15, 65, "Classwork 8.15", "short_answer",
       "In the figure, a ship sails from $P$ to $Q$ in the direction $120^\\circ$ at a constant speed of $36\\text{ km/h}$ for $45$ minutes. The true bearings of $P$ and $Q$ from a tower $T$ are $343^\\circ$ and $058^\\circ$ respectively. Find the shortest distance between the tower $T$ and the ship during the journey, correct to 3 significant figures.",
       "$11.1\\text{ km}$",
       figure="fig_cw8_15.png")
cb.add(K, N, 16, 71, "Classwork 8.16", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$, $AD = 7\\text{ cm}$, $\\angle ABC = \\angle BCD = 77^\\circ$ and $BC = 11\\text{ cm}$. Find the area of $ABCD$, correct to 3 significant figures.",
       "$78.0\\text{ cm}^2$",
       figure="fig_cw8_16.png")
cb.add(K, N, 17, 72, "Classwork 8.17", "short_answer",
       "Find the area of a regular octagon (8-sided polygon) with side $10\\text{ cm}$, correct to 3 significant figures.",
       "$483\\text{ cm}^2$")
cb.add(K, N, 18, 73, "Classwork 8.18", "short_answer",
       "In the figure, the diameter of the semicircle $ABCD$ is $10\\text{ cm}$. If $CD = 7\\text{ cm}$, find the area of the shaded region, correct to 3 significant figures.",
       "$7.26\\text{ cm}^2$",
       figure="fig_cw8_18.png")

# ==================== 08.06 Concept Check (1 - 18) ====================
N = "08.06 Concept Check"
K = "concept_check"
# CC1 (p42): 1-5 -> qnum 1-5
cb.add(K, N, 1, 42, "Concept Check 1 Q1", "short_answer",
       "Complete the missing value for an inclined road. (Give the answer correct to the nearest m.)\nAngle of inclination $= 4^\\circ$, Horizontal distance $= 100\\text{ m}$, Vertical distance $= ?$",
       "$7\\text{ m}$")
cb.add(K, N, 2, 42, "Concept Check 1 Q2", "short_answer",
       "Complete the missing value for an inclined road. (Give the answer correct to the nearest m.)\nAngle of inclination $= 11.2^\\circ$, Horizontal distance $= ?$, Vertical distance $= 73.3\\text{ m}$",
       "$370\\text{ m}$")
cb.add(K, N, 3, 42, "Concept Check 1 Q3", "short_answer",
       "Find the angle of inclination of the inclined road in the figure, correct to the nearest $0.1^\\circ$.",
       "$4.6^\\circ$",
       figure="fig_cc8_1_3.png")
cb.add(K, N, 4, 42, "Concept Check 1 Q4", "short_answer",
       "Find the angle of inclination of the inclined road in the figure, correct to the nearest $0.1^\\circ$.",
       "$5.7^\\circ$",
       figure="fig_cc8_1_4.png")
cb.add(K, N, 5, 42, "Concept Check 1 Q5", "short_answer",
       "Referring to the figure, fill in the blanks:\n$\\tan(\\text{___}) = \\frac{1}{n}$, $n = \\frac{1}{\\tan(\\text{___})} \\approx \\text{___} = \\text{___}$ (cor. to the nearest integer)",
       "$9.5^\\circ$, $9.5^\\circ$, $5.97577$, $6$",
       figure="fig_cc8_1_5.png")

# CC2 (p45): 1-3 -> qnum 6-8
cb.add(K, N, 6, 45, "Concept Check 2 Q1", "short_answer",
       "In the figure, the scale of the contour map is $1 : 20\\,000$. $AB$, $CD$ and $DE$ are three straight paths on a hill. Which two points have the same vertical distance from sea level?",
       "$C$ and $E$",
       figure="fig_cc8_2.png")
cb.add(K, N, 7, 45, "Concept Check 2 Q2", "short_answer",
       "In the figure, the scale of the contour map is $1 : 20\\,000$. $AB$, $CD$ and $DE$ are three straight paths on a hill. Which path is the longest by observation?",
       "path $AB$",
       figure="fig_cc8_2.png")
cb.add(K, N, 8, 45, "Concept Check 2 Q3", "short_answer",
       "In the figure, the scale of the contour map is $1 : 20\\,000$. $AB$, $CD$ and $DE$ are three straight paths on a hill. Using a ruler, find the horizontal distance of the longest path.",
       "$400\\text{ m}$",
       figure="fig_cc8_2.png")

# CC3 (p51): 1-4 -> qnum 9-12
cb.add(K, N, 9, 51, "Concept Check 3 Q1", "short_answer",
       "In the figure, $AB$ and $CD$ are two buildings. What is the angle of elevation of $C$ from $A$?",
       "$36^\\circ$",
       figure="fig_cc8_3.png")
cb.add(K, N, 10, 51, "Concept Check 3 Q2", "short_answer",
       "In the figure, $AB$ and $CD$ are two buildings. What is the angle of depression of $D$ from $A$?",
       "$20^\\circ$",
       figure="fig_cc8_3.png")
cb.add(K, N, 11, 51, "Concept Check 3 Q3", "short_answer",
       "In the figure, $AB$ and $CD$ are two buildings. $\\angle ADB$ is the angle of (elevation / depression) of ______ from ______.",
       "elevation, $A$, $D$",
       figure="fig_cc8_3.png")
cb.add(K, N, 12, 51, "Concept Check 3 Q4", "short_answer",
       "In the figure, $AB$ and $CD$ are two buildings. The angle of depression of $A$ from $C$ is the same as the angle of elevation of ______ from ______.",
       "$C$, $A$",
       figure="fig_cc8_3.png")

# CC4 (p60): 1-3 -> qnum 13-15
cb.add(K, N, 13, 60, "Concept Check 4 Q1", "single_choice",
       "In the figure, $O$, $A$ and $B$ are three points lying on a plane. The compass bearing of $A$ from $O$ is",
       "B",
       options=["$\\text{N}72^\\circ\\text{W}$.", "$\\text{N}72^\\circ\\text{E}$.", "$\\text{E}72^\\circ\\text{N}$.", "$\\text{W}72^\\circ\\text{N}$."],
       correct=2,
       figure="fig_cc8_4.png")
cb.add(K, N, 14, 60, "Concept Check 4 Q2", "short_answer",
       "In the figure, $O$, $A$ and $B$ are three points lying on a plane. What is the size of $\\theta$?",
       "$66^\\circ$",
       figure="fig_cc8_4.png")
cb.add(K, N, 15, 60, "Concept Check 4 Q3", "short_answer",
       "In the figure, $O$, $A$ and $B$ are three points lying on a plane. Write down the compass bearing of $B$ from $O$.",
       "$\\text{S}66^\\circ\\text{W}$",
       figure="fig_cc8_4.png")

# CC5 (p60): 1-3 -> qnum 16-18
cb.add(K, N, 16, 60, "Concept Check 5 Q1", "single_choice",
       "In the figure, $O$, $A$ and $B$ are three points lying on a plane. The true bearing of $A$ from $O$ is",
       "D",
       options=["$18^\\circ$.", "$72^\\circ$.", "$018^\\circ$.", "$072^\\circ$."],
       correct=4,
       figure="fig_cc8_5.png")
cb.add(K, N, 17, 60, "Concept Check 5 Q2", "single_choice",
       "In the figure, $O$, $A$ and $B$ are three points lying on a plane. The true bearing of $B$ from $O$ lies between",
       "C",
       options=["$000^\\circ$ and $090^\\circ$.", "$090^\\circ$ and $180^\\circ$.", "$180^\\circ$ and $270^\\circ$.", "$270^\\circ$ and $360^\\circ$."],
       correct=3,
       figure="fig_cc8_5.png")
cb.add(K, N, 18, 60, "Concept Check 5 Q3", "short_answer",
       "In the figure, $O$, $A$ and $B$ are three points lying on a plane. Write down the true bearing of $B$ from $O$.",
       "$246^\\circ$",
       figure="fig_cc8_5.png")

# ==================== 08.07 Consolidation (1 - 15) ====================
N = "08.07 Consolidation"
K = "consolidation"
# Cons1 (p46): 1-5 -> qnum 1-5
cb.add(K, N, 1, 46, "Consolidation 1 Q1", "short_answer",
       "The figure shows a straight path. Its vertical distance and horizontal distance are $37\\text{ m}$ and $297\\text{ m}$ respectively. Find the gradient of the path in the form $1 : n$, where $n$ is correct to the nearest integer.",
       "$1 : 8$",
       figure="fig_c8_1_1.png")
cb.add(K, N, 2, 46, "Consolidation 1 Q2", "short_answer",
       "The gradient of a ramp for wheelchairs must not be greater than $1 : 12$. If the height covered by the ramp is $0.8\\text{ m}$, what is the least possible horizontal distance of the ramp?",
       "$9.6\\text{ m}$")
cb.add(K, N, 3, 46, "Consolidation 1 Q3", "short_answer",
       "The gradient of a straight railway is $1 : 40$. Find the angle of inclination of the railway, correct to the nearest $0.01^\\circ$.",
       "$1.43^\\circ$")
cb.add(K, N, 4, 46, "Consolidation 1 Q4", "short_answer",
       "In the figure, the scale of the contour map is $1 : 50\\,000$. $AB$ is a straight path and is measured as $1\\text{ cm}$ on the map.\n(a) Find the horizontal distance between $A$ and $B$.\n(b) Find the angle of inclination of path $AB$, correct to 3 significant figures.",
       "(a) $500\\text{ m}$  (b) $31.0^\\circ$",
       figure="fig_c8_1_4.png")
cb.add(K, N, 5, 46, "Consolidation 1 Q5", "short_answer",
       "A highway consists of two straight roads $AB$ and $BC$. It is given that the gradient of road $AB$ is $1 : 4$ and the angle of inclination of road $BC$ is $10^\\circ$. Which road is steeper? Explain your answer.",
       "road $AB$")

# Cons2 (p55): 1-4 -> qnum 6-9
cb.add(K, N, 6, 55, "Consolidation 2 Q1", "short_answer",
       "In the figure, a Closed Circuit Television (CCTV) is mounted at a point $T$ of the ceiling and it is $3.8\\text{ m}$ above the horizontal ground. The Automated Teller Machine (ATM) is $1.2\\text{ m}$ above the ground. If the angle of depression of the ATM from the CCTV is $30^\\circ$, find the horizontal distance between the ATM and the CCTV, correct to 3 significant figures.",
       "$4.50\\text{ m}$",
       figure="fig_c8_2_1.png")
cb.add(K, N, 7, 55, "Consolidation 2 Q2", "short_answer",
       "In the figure, a man is flying a kite. His hands are $1\\text{ m}$ above the horizontal ground. The string is $25\\text{ m}$ long. The angle of elevation of the kite from the man's hands is $37^\\circ$. Find the distance between the kite and the ground, correct to the nearest m. (Assume that the string of the kite is a straight line.)",
       "$16\\text{ m}$",
       figure="fig_c8_2_2.png")
cb.add(K, N, 8, 55, "Consolidation 2 Q3", "short_answer",
       "In the figure, the heights of two buildings $AB$ and $CD$ are $25\\text{ m}$ and $15\\text{ m}$ respectively. The angle of depression of $B$ from $C$ is $20^\\circ$.\n(a) Find $BD$.\n(b) Find the angle of elevation of $A$ from $C$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $41.2\\text{ m}$  (b) $13.6^\\circ$",
       figure="fig_c8_2_3.png")
cb.add(K, N, 9, 55, "Consolidation 2 Q4", "short_answer",
       "In the figure, Alan walks $280\\text{ m}$ from $A$ to $B$ towards a tower $ST$. $A$, $B$ and $S$ lie on a horizontal line. The angle of elevation of the top $T$ of the tower from Alan increases from $20^\\circ$ to $38^\\circ$. (Alan's height can be ignored.)\n(a) Let $BS = x\\text{ m}$ and $ST = h\\text{ m}$. (i) By considering $\\triangle AST$, express $h$ in terms of $x$. (ii) By considering $\\triangle BST$, express $h$ in terms of $x$.\n(b) Find $BS$, correct to the nearest m.\n(c) Find the height of the tower, correct to the nearest m.",
       "(a) (i) $h = (x + 280)\\tan 20^\\circ$, (ii) $h = x\\tan 38^\\circ$  (b) $244\\text{ m}$  (c) $191\\text{ m}$",
       figure="fig_c8_2_4.png")

# Cons3 (p66): 1-4 -> qnum 10-13
cb.add(K, N, 10, 66, "Consolidation 3 Q1", "short_answer",
       "In each of the following figures, find the compass bearing of $B$ from $C$.\n(a) Refer to figure (a).\n(b) Refer to figure (b).",
       "(a) $\\text{S}72^\\circ\\text{E}$  (b) $\\text{S}31^\\circ\\text{W}$",
       figure=["fig_c8_3_1a.png", "fig_c8_3_1b.png"])
cb.add(K, N, 11, 66, "Consolidation 3 Q2", "short_answer",
       "In the figure, $OA$ and $OB$ are two perpendicular straight roads.\n(a) Find $AB$.\n(b) Find $\\theta$.\n(c) Find the true bearing of $B$ from $A$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $575\\text{ m}$  (b) $13.1^\\circ$  (c) $347^\\circ$",
       figure="fig_c8_3_2.png")
cb.add(K, N, 12, 66, "Consolidation 3 Q3", "short_answer",
       "In the figure, Mr. Lee walks $300\\text{ m}$ from $X$ to $Y$ in the direction $\\text{S}35^\\circ\\text{E}$ and then walks $500\\text{ m}$ to $Z$ in the direction $\\text{N}55^\\circ\\text{E}$.\n(a) Find $\\angle YXZ$.\n(b) Find the true bearing of $Z$ from $X$.\n(Give the answers correct to the nearest degree.)",
       "(a) $59^\\circ$  (b) $086^\\circ$",
       figure="fig_c8_3_3.png")
cb.add(K, N, 13, 66, "Consolidation 3 Q4", "short_answer",
       "The figure shows a river that runs from west to east. Alan stands at $A$ on one side of the river. $B$ and $C$ are two trees on the other side of the river. The compass bearings of $A$ from $B$ and $C$ are $\\text{S}37^\\circ\\text{E}$ and $\\text{S}50^\\circ\\text{W}$ respectively. If $BC = 300\\text{ m}$, find the width of the river, correct to 3 significant figures.",
       "$154\\text{ m}$",
       figure="fig_c8_3_4.png")

# Cons4 (p73): 1-2 -> qnum 14-15
cb.add(K, N, 14, 73, "Consolidation 4 Q1", "short_answer",
       "In the figure, $ABCD$ is a trapezium. $AD // BC$, $AB \\perp BC$, $AB = 7\\text{ cm}$, $AD = 6\\text{ cm}$ and $\\angle BCD = 55^\\circ$.\n(a) Find $CD$.\n(b) Find $BC$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $8.55\\text{ cm}$  (b) $10.9\\text{ cm}$",
       figure="fig_c8_4_1.png")
cb.add(K, N, 15, 73, "Consolidation 4 Q2", "short_answer",
       "In the figure, $HK = KL = 5\\text{ cm}$ and $HL = 9\\text{ cm}$. Find $\\angle HKL$, correct to the nearest $0.1^\\circ$.",
       "$128.3^\\circ$",
       figure="fig_c8_4_2.png")

# ==================== 08.08 Exercise 8.1 (1 - 19) ====================
N = "08.08 Exercise 8.1"
K = "ex8_1"
cb.add(K, N, 1, 47, "Ex 8.1 Q1", "short_answer",
       "Find the gradient of each of the following inclined roads in the form $1 : n$.\n(a) Horizontal distance $= 54\\text{ m}$, vertical distance $= 6\\text{ m}$\n(b) Horizontal distance $= 260\\text{ m}$, vertical distance $= 13\\text{ m}$",
       "(a) $1 : 9$  (b) $1 : 20$")
cb.add(K, N, 2, 47, "Ex 8.1 Q2", "short_answer",
       "Find the gradient of each of the following inclined roads in fraction form.\n(a) Horizontal distance $= 720\\text{ m}$, vertical distance $= 18\\text{ m}$\n(b) Horizontal distance $= 85\\text{ m}$, vertical distance $= 17\\text{ m}$",
       "(a) $\\frac{1}{40}$  (b) $\\frac{1}{5}$")
cb.add(K, N, 3, 47, "Ex 8.1 Q3", "short_answer",
       "In the figure, a taxi travels up an inclined road with a gradient of $1 : 7$. If the horizontal distance travelled by the taxi is $28\\text{ m}$, find\n(a) the vertical distance travelled by the taxi,\n(b) the actual distance travelled by the taxi, correct to 3 significant figures.",
       "(a) $4\\text{ m}$  (b) $28.3\\text{ m}$",
       figure="fig_ex81_3.png")
cb.add(K, N, 4, 47, "Ex 8.1 Q4", "short_answer",
       "In the figure, Peter walks down a straight road with a gradient of $\\frac{1}{5}$. It is given that the vertical distance he walks is $20\\text{ m}$.\n(a) Find the horizontal distance he walks.\n(b) Peter claims that the actual distance he walks is more than $105\\text{ m}$. Do you agree? Explain your answer.",
       "(a) $100\\text{ m}$  (b) no",
       figure="fig_ex81_4.png")
cb.add(K, N, 5, 47, "Ex 8.1 Q5", "short_answer",
       "The angle of inclination of a straight road is $5.2^\\circ$. Find the gradient of the road, correct to 3 decimal places.",
       "$0.091$")
cb.add(K, N, 6, 47, "Ex 8.1 Q6", "short_answer",
       "The angle of inclination of a straight road is $7.4^\\circ$. If the vertical distance between the two end points of the road is $10\\text{ m}$, find the horizontal distance between the two end points, correct to the nearest m.",
       "$77\\text{ m}$")
cb.add(K, N, 7, 47, "Ex 8.1 Q7", "short_answer",
       "Ann walks up a hill along a straight path with a gradient of $1 : 9$.\n(a) Find the angle of inclination of the path, correct to the nearest $0.1^\\circ$.\n(b) If the actual distance she walks is $200\\text{ m}$, find the vertical distance she walks, correct to the nearest m.",
       "(a) $6.3^\\circ$  (b) $22\\text{ m}$")
cb.add(K, N, 8, 47, "Ex 8.1 Q8", "short_answer",
       "In the figure, a warning sign indicates the gradient of an inclined road.\n(a) Find the angle of inclination of the road, correct to the nearest $0.01^\\circ$.\n(b) A car travels up the road. If the actual distance travelled by the car is $65\\text{ m}$, find the vertical distance travelled by the car, correct to 3 significant figures.",
       "(a) $4.76^\\circ$  (b) $5.40\\text{ m}$",
       figure="fig_ex81_8.png")
cb.add(K, N, 9, 48, "Ex 8.1 Q9", "short_answer",
       "In the figure, a stick leans against a vertical wall. An ant crawls $29\\text{ cm}$ up the stick and the horizontal distance travelled by the ant is $24\\text{ cm}$. Find the gradient of the stick, correct to 3 decimal places.",
       "$0.678$",
       figure="fig_ex81_9.png")
cb.add(K, N, 10, 48, "Ex 8.1 Q10", "short_answer",
       "In the figure, the scale of the contour map is $1 : 80\\,000$. $AB$ is a straight path and is measured as $1.5\\text{ cm}$ on the map.\n(a) Find the gradient of path $AB$ in the form $1 : n$.\n(b) Find the angle of inclination of path $AB$, correct to the nearest $0.1^\\circ$.",
       "(a) $1 : 4$  (b) $14.0^\\circ$",
       figure="fig_ex81_10.png")
cb.add(K, N, 11, 48, "Ex 8.1 Q11", "short_answer",
       "In the figure, the scale of the contour map is $1 : 15\\,000$. $ST$ is a straight path and is measured as $2.3\\text{ cm}$ on the map. Find the angle of inclination of path $ST$, correct to the nearest $0.1^\\circ$.",
       "$23.5^\\circ$",
       figure="fig_ex81_11.png")
cb.add(K, N, 12, 48, "Ex 8.1 Q12", "short_answer",
       "A boy runs $200\\text{ m}$ down a straight road with a gradient of $\\frac{1}{10}$.\n(a) Find the angle of inclination of the road, correct to the nearest $0.01^\\circ$.\n(b) Find the horizontal distance and the vertical distance the boy runs, correct to the nearest $0.1\\text{ m}$.",
       "(a) $5.71^\\circ$  (b) horizontal distance: $199.0\\text{ m}$, vertical distance: $19.9\\text{ m}$")
cb.add(K, N, 13, 48, "Ex 8.1 Q13", "short_answer",
       "Tina takes $12$ seconds to ski down a straight path with a gradient of $0.15$. The horizontal distance that Tina skis is $210\\text{ m}$.\n(a) Find the actual distance Tina skis, correct to the nearest $0.1\\text{ m}$.\n(b) Find the average speed of Tina, correct to 3 significant figures.",
       "(a) $212.3\\text{ m}$  (b) $17.7\\text{ m/s}$")
cb.add(K, N, 14, 48, "Ex 8.1 Q14", "short_answer",
       "In the figure, $B$, $C$ and $E$ lie on a horizontal line. $AC$ and $CD$ are two straight roads on a hill. It is given that $AB \\perp BE$, $DE \\perp BE$, $AB = 60\\text{ m}$, $DE = 80\\text{ m}$, $BE = 900\\text{ m}$ and the angle of inclination of road $AC$ is $8^\\circ$.\n(a) Find the distance between $C$ and $E$, correct to 3 significant figures.\n(b) Which road is steeper? Explain your answer.",
       "(a) $473\\text{ m}$  (b) road $CD$",
       figure="fig_ex81_14.png")
cb.add(K, N, 15, 49, "Ex 8.1 Q15", "short_answer",
       "In the figure, $AD$ is the horizontal ground. $AB$ and $BC$ are two inclined roads. It is given that $CD \\perp AD$, $AB = 130\\text{ m}$, $BC = 150\\text{ m}$, $AD = 260\\text{ m}$ and the angle of inclination of road $AB$ is $15^\\circ$.\n(a) Find the angle of inclination of road $BC$.\n(b) Find the distance between $C$ and $D$.\n(c) A cable is connected between $A$ and $C$ directly. Find the angle of inclination of $AC$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $26.3^\\circ$  (b) $100\\text{ m}$  (c) $21.1^\\circ$",
       figure="fig_ex81_15.png")
cb.add(K, N, 16, 49, "Ex 8.1 Q16", "short_answer",
       "On a contour map of scale $1 : 16\\,000$, $CD$ is a straight path and is measured as $5\\text{ cm}$ on the map. If the actual length of path $CD$ is $811\\text{ m}$, find the gradient of path $CD$ in the form $1 : n$, where $n$ is correct to the nearest integer.",
       "$1 : 6$")
cb.add(K, N, 17, 49, "Ex 8.1 Q17", "short_answer",
       "In the figure, the scale of the contour map is $1 : n$, where $n$ is correct to 2 significant figures. $AB$ is a straight path and is measured as $3.2\\text{ cm}$ on the map. If the angle of inclination of path $AB$ is $12^\\circ$, find the value of $n$.",
       "$22\\,000$",
       figure="fig_ex81_17.png")
cb.add(K, N, 18, 49, "Ex 8.1 Q18", "short_answer",
       "In the figure, the scale of the contour map is $1 : 40\\,000$. $PQ$ and $QR$ are straight paths and they are measured as $3\\text{ cm}$ and $2\\text{ cm}$ on the map respectively. The difference in heights between any two adjacent contour lines is the same. The gradient of $PQ$ is $1 : 12$.\n(a) Find the difference in heights between two adjacent contour lines.\n(b) Which path is steeper? Explain your answer.",
       "(a) $25\\text{ m}$  (b) path $PQ$",
       figure="fig_ex81_18.png")
cb.add(K, N, 19, 49, "Ex 8.1 Q19", "short_answer",
       "In the figure, a cable car travels $220\\text{ m}$ from station $A$ to station $B$. Then, it travels $180\\text{ m}$ from station $B$ to station $C$. Station $D$ is at the same horizontal level as station $A$. The distance between station $C$ and station $D$ is $390\\text{ m}$. It is given that the angles of inclination of $AB$ and $BC$ are $60^\\circ$ and $33^\\circ$ respectively.\n(a) Find the vertical distance between $A$ and $C$.\n(b) Find the angle of inclination of $CD$.\n(c) Due to signal failure, the cable car stops at a point on $CD$ such that the vertical distance between the cable car and station $D$ is $150\\text{ m}$. Find the horizontal distance between the cable car and station $D$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $289\\text{ m}$  (b) $47.7^\\circ$  (c) $137\\text{ m}$",
       figure="fig_ex81_19.png")

# ==================== 08.09 Exercise 8.2 (1 - 18) ====================
N = "08.09 Exercise 8.2"
K = "ex8_2"
cb.add(K, N, 1, 56, "Ex 8.2 Q1", "short_answer",
       "According to the figure, fill in the blanks.\n(a) The angle of ______ of $P$ from $Q$ is ______.\n(b) The angle of ______ of $R$ from $P$ is ______.",
       "(a) elevation, $50^\\circ$  (b) depression, $25^\\circ$",
       figure="fig_ex82_1.png")
cb.add(K, N, 2, 56, "Ex 8.2 Q2", "short_answer",
       "In the figure, $\\angle ABC = 48^\\circ$ and $\\angle BCD = 33^\\circ$. Find\n(a) the angle of depression of $C$ from $B$,\n(b) the angle of elevation of $A$ from $B$.",
       "(a) $33^\\circ$  (b) $15^\\circ$",
       figure="fig_ex82_2.png")
cb.add(K, N, 3, 56, "Ex 8.2 Q3", "short_answer",
       "In the figure, the height of a lamppost $DE$ is $8\\text{ m}$. If the angle of elevation of the top $E$ of the lamppost from a car $C$ is $55^\\circ$, find $CD$. (The height of the car can be ignored.)",
       "$5.60\\text{ m}$",
       figure="fig_ex82_3.png")
cb.add(K, N, 4, 56, "Ex 8.2 Q4", "short_answer",
       "In the figure, $AB$ is a vertical flagpole. A drone is at a point $D$ which is at the same horizontal level as the top $A$ of the flagpole and $AD = 50\\text{ m}$. If the angle of depression of $B$ from $D$ is $32^\\circ$, find $AB$.",
       "$31.2\\text{ m}$",
       figure="fig_ex82_4.png")
cb.add(K, N, 5, 56, "Ex 8.2 Q5", "short_answer",
       "In the figure, the height of a building $AB$ is $145\\text{ m}$. $C$ is a point on the horizontal ground and is $180\\text{ m}$ away from $B$. Find the angle of depression of $C$ from the top $A$ of the building.",
       "$38.9^\\circ$",
       figure="fig_ex82_5.png")
cb.add(K, N, 6, 56, "Ex 8.2 Q6", "short_answer",
       "In the figure, a hot air balloon $B$ is connected to a fixed location $A$ on the horizontal ground by a taut rope of length $52\\text{ m}$. The hot air balloon is $45\\text{ m}$ vertically above $C$ on the ground. Find the angle of depression of $A$ from $B$.",
       "$59.9^\\circ$",
       figure="fig_ex82_6.png")
cb.add(K, N, 7, 57, "Ex 8.2 Q7", "short_answer",
       "In the figure, Ann's eye level is $36\\text{ m}$ above the horizontal ground. She observes a cat on the ground. The angle of depression of the cat from her eyes is $42^\\circ$. Ann claims that the horizontal distance between her and the cat is greater than $40\\text{ m}$. Do you agree? Explain your answer.",
       "no",
       figure="fig_ex82_7.png")
cb.add(K, N, 8, 57, "Ex 8.2 Q8", "short_answer",
       "In the figure, Harry is $16\\text{ m}$ away from a vertical flagpole. The height of the flagpole is $12\\text{ m}$. Harry's eye level is $1.6\\text{ m}$ above the horizontal ground. Find the angle of elevation of the top of the flagpole from Harry's eyes.",
       "$33.0^\\circ$",
       figure="fig_ex82_8.png")
cb.add(K, N, 9, 57, "Ex 8.2 Q9", "short_answer",
       "In the figure, $AB$ and $CD$ are two buildings of heights $80\\text{ m}$ and $120\\text{ m}$ respectively. If the two buildings are $100\\text{ m}$ apart, find the angle of depression of $A$ from $C$.",
       "$21.8^\\circ$",
       figure="fig_ex82_9.png")
cb.add(K, N, 10, 57, "Ex 8.2 Q10", "short_answer",
       "In the figure, the distance between a security camera $C$ and the ceiling is $0.3\\text{ m}$. The ceiling is $4\\text{ m}$ above the horizontal ground. A boy stands at a point $A$ on the ground. If the angle of depression of $A$ from $C$ is $50^\\circ$, find the horizontal distance between the security camera and the boy.",
       "$3.10\\text{ m}$",
       figure="fig_ex82_10.png")
cb.add(K, N, 11, 57, "Ex 8.2 Q11", "short_answer",
       "In the figure, the heights of a tree $AB$ and a building $CD$ are $13\\text{ m}$ and $17\\text{ m}$ respectively. The angle of elevation of $C$ from $A$ is $15^\\circ$.\n(a) Find the horizontal distance between the tree and the building.\n(b) Find the angle of depression of $B$ from $C$.",
       "(a) $14.9\\text{ m}$  (b) $48.7^\\circ$",
       figure="fig_ex82_11.png")
cb.add(K, N, 12, 57, "Ex 8.2 Q12", "short_answer",
       "In the figure, $A$, $B$ and $T$ lie on a horizontal line. Two boys stand at points $A$ and $B$ observing the top $S$ of a hill. $ST \\perp AT$ and $ST = 300\\text{ m}$. The angles of elevation of $S$ from $A$ and $B$ are $63^\\circ$ and $75^\\circ$ respectively. Find $AB$. (The heights of the boys can be ignored.)",
       "$72.5\\text{ m}$",
       figure="fig_ex82_12.png")
cb.add(K, N, 13, 58, "Ex 8.2 Q13", "short_answer",
       "In the figure, $CD$ is a tower on the horizontal ground. A man stands at a point $B$ on the ground. His eye level is $1.7\\text{ m}$ above the ground. The angle of elevation of the top $C$ of the tower and the angle of depression of the bottom $D$ of the tower from the man's eyes $E$ are $80^\\circ$ and $5^\\circ$ respectively.\n(a) Find the horizontal distance between the man and the tower.\n(b) Find the height of the tower.",
       "(a) $19.4\\text{ m}$  (b) $112\\text{ m}$",
       figure="fig_ex82_13.png")
cb.add(K, N, 14, 58, "Ex 8.2 Q14", "short_answer",
       "In the figure, $PQ$ and $RS$ are two buildings on the horizontal ground. The height of the building $PQ$ is $350\\text{ m}$. The angle of depression of $R$ from $P$ is $26^\\circ$. The angle of elevation of $P$ from $S$ is $48^\\circ$.\n(a) Find $RS$.\n(b) Find the angle of elevation of $R$ from $Q$.",
       "(a) $196\\text{ m}$  (b) $32.0^\\circ$",
       figure="fig_ex82_14.png")
cb.add(K, N, 15, 58, "Ex 8.2 Q15", "short_answer",
       "In the figure, the angles of elevation of the top $P$ of a lighthouse $PQ$ from two boats $A$ and $B$ are $52^\\circ$ and $32^\\circ$ respectively. The two boats are $320\\text{ m}$ apart. $A$, $Q$ and $B$ lie on a horizontal line. (The heights of the two boats can be ignored.)\n(a) Find $PQ$.\n(b) Find $BQ$.",
       "(a) $134\\text{ m}$  (b) $215\\text{ m}$",
       figure="fig_ex82_15.png")
cb.add(K, N, 16, 58, "Ex 8.2 Q16", "short_answer",
       "In the figure, towers $AB$ and $CD$ stand vertically on the same horizontal ground. The angles of depression of $C$ and $D$ from $A$ are $33^\\circ$ and $67^\\circ$ respectively. The height of the tower $CD$ is $22\\text{ m}$.\n(a) Find the horizontal distance between the two towers.\n(b) Find the height of the tower $AB$.",
       "(a) $12.9\\text{ m}$  (b) $30.4\\text{ m}$",
       figure="fig_ex82_16.png")
cb.add(K, N, 17, 58, "Ex 8.2 Q17", "short_answer",
       "In the figure, $AB$ is a tower standing vertically on the horizontal ground. $C$ and $D$ are two points on the ground and they are $200\\text{ m}$ apart. $B$, $D$ and $C$ lie on a horizontal line. The angle of depression of $C$ from $A$ is $25^\\circ$ and the angle of elevation of $A$ from $D$ is $50^\\circ$. Find $BD$.",
       "$129\\text{ m}$",
       figure="fig_ex82_17.png")
cb.add(K, N, 18, 58, "Ex 8.2 Q18", "short_answer",
       "In the figure, a bird $B$ is $7\\text{ m}$ above the surface of a lake. $C$ is a cloud in the sky vertically above a point $A$ on the water level. When the surface of the lake acts as a mirror, $C'$ is the image of $C$ such that $AC = AC'$ and $CAC'$ is a straight line. The angle of elevation of $C$ from $B$ is $20^\\circ$ and the angle of depression of $C'$ from $B$ is $60^\\circ$. Find $AC$.",
       "$10.7\\text{ m}$",
       figure="fig_ex82_18.png")

# ==================== 08.10 Exercise 8.3 (1 - 26) ====================
N = "08.10 Exercise 8.3"
K = "ex8_3"
cb.add(K, N, 1, 67, "Ex 8.3 Q1", "short_answer",
       "Convert the following compass bearings to the true bearings.\n(a) $\\text{N}10^\\circ\\text{E}$\n(b) $\\text{S}5^\\circ\\text{W}$",
       "(a) $010^\\circ$  (b) $185^\\circ$")
cb.add(K, N, 2, 67, "Ex 8.3 Q2", "short_answer",
       "Convert the following true bearings to the compass bearings.\n(a) $150^\\circ$\n(b) $345^\\circ$",
       "(a) $\\text{S}30^\\circ\\text{E}$  (b) $\\text{N}15^\\circ\\text{W}$")
cb.add(K, N, 3, 67, "Ex 8.3 Q3", "short_answer",
       "In the figure, find the compass bearings and true bearings of\n(a) $A$ from $O$,\n(b) $B$ from $O$,\n(c) $C$ from $O$,\n(d) $D$ from $O$.",
       "(a) $\\text{N}42^\\circ\\text{E}$, $042^\\circ$  (b) $\\text{S}70^\\circ\\text{E}$, $110^\\circ$  (c) $\\text{S}60^\\circ\\text{W}$, $240^\\circ$  (d) $\\text{N}40^\\circ\\text{W}$, $320^\\circ$",
       figure="fig_ex83_3.png")
cb.add(K, N, 4, 67, "Ex 8.3 Q4", "short_answer",
       "Refer to the figure.\n(a) Find the compass bearing of $D$ from $C$.\n(b) Find the true bearing of $C$ from $D$.",
       "(a) $\\text{S}62^\\circ\\text{W}$  (b) $062^\\circ$",
       figure="fig_ex83_4.png")
cb.add(K, N, 5, 67, "Ex 8.3 Q5", "short_answer",
       "If the compass bearing of $B$ from $A$ is $\\text{S}75^\\circ\\text{E}$, find the true bearing of $A$ from $B$.",
       "$285^\\circ$")
cb.add(K, N, 6, 67, "Ex 8.3 Q6", "short_answer",
       "If the true bearing of $Q$ from $P$ is $233^\\circ$, find the compass bearing of $P$ from $Q$.",
       "$\\text{N}53^\\circ\\text{E}$")
cb.add(K, N, 7, 67, "Ex 8.3 Q7", "short_answer",
       "Refer to the figure.\n(a) Find the true bearing of $B$ from $A$.\n(b) Find the compass bearing of $A$ from $B$.",
       "(a) $210^\\circ$  (b) $\\text{N}30^\\circ\\text{E}$",
       figure="fig_ex83_7.png")
cb.add(K, N, 8, 67, "Ex 8.3 Q8", "short_answer",
       "In the figure, a park $P$ is due east of a library $L$. Alan walks in the direction $050^\\circ$ from the library $L$. When Alan is closest to the park $P$, find the true bearing of Alan from the park $P$.",
       "$320^\\circ$",
       figure="fig_ex83_8.png")
cb.add(K, N, 9, 68, "Ex 8.3 Q9", "short_answer",
       "In the figure, $A$ is $30\\text{ m}$ due south of $O$ and $B$ is due west of $O$. The true bearing of $B$ from $A$ is $289^\\circ$. Find the distance between $A$ and $B$.",
       "$92.1\\text{ m}$",
       figure="fig_ex83_9.png")
cb.add(K, N, 10, 68, "Ex 8.3 Q10", "short_answer",
       "In the figure, a man walks $120\\text{ m}$ due east from $A$ to $B$ and then walks due north to $C$. If the compass bearing of $C$ from $A$ is $\\text{N}46^\\circ\\text{E}$, find the distance between $B$ and $C$.",
       "$116\\text{ m}$",
       figure="fig_ex83_10.png")
cb.add(K, N, 11, 68, "Ex 8.3 Q11", "short_answer",
       "In the figure, Tina walks $368\\text{ m}$ from her home $H$ to a park $P$ in the direction $\\text{S}62^\\circ\\text{E}$ and then walks $460\\text{ m}$ to a cinema $C$. If the compass bearing of $C$ from $H$ is $\\text{N}28^\\circ\\text{E}$, find the distance between $C$ and $H$.",
       "$276\\text{ m}$",
       figure="fig_ex83_11.png")
cb.add(K, N, 12, 68, "Ex 8.3 Q12", "short_answer",
       "In the figure, Helen travels $600\\text{ m}$ from meeting point $P$ to the tourist attraction $Q$ in the direction $\\text{S}41^\\circ\\text{E}$ and then travels $750\\text{ m}$ to the tourist attraction $R$. If the compass bearing of $Q$ from $R$ is $\\text{S}49^\\circ\\text{W}$, find the distance between $P$ and $R$.",
       "$960\\text{ m}$",
       figure="fig_ex83_12.png")
cb.add(K, N, 13, 68, "Ex 8.3 Q13", "short_answer",
       "In the figure, Kitty walks in the direction $\\text{S}65^\\circ\\text{E}$ from her home $H$. A bookstore $B$ is $350\\text{ m}$ due east of her home $H$. Find the shortest distance between Kitty and the bookstore $B$.",
       "$148\\text{ m}$",
       figure="fig_ex83_13.png")
cb.add(K, N, 14, 68, "Ex 8.3 Q14", "short_answer",
       "In the figure, the true bearings of Cherry's home $C$ from Ann's home $A$ and Billy's home $B$ are $050^\\circ$ and $320^\\circ$ respectively. $B$ and $C$ are $750\\text{ m}$ and $400\\text{ m}$ away from $A$ respectively. Find the true bearing of $B$ from $A$.",
       "$108^\\circ$",
       figure="fig_ex83_14.png")
cb.add(K, N, 15, 68, "Ex 8.3 Q15", "short_answer",
       "In the figure, a ship first sails $35\\text{ km}$ from pier $P$ to pier $Q$ in the direction $234^\\circ$ and then sails $52\\text{ km}$ to pier $R$ in the direction $324^\\circ$. Finally, the ship returns from $R$ to $P$ directly. In which direction should the ship sail from $R$ to $P$?",
       "$110^\\circ$",
       figure="fig_ex83_15.png")
cb.add(K, N, 16, 69, "Ex 8.3 Q16", "short_answer",
       "In the figure, the compass bearing of $R$ from $P$ is $\\text{S}35^\\circ\\text{E}$. $\\angle PQR = 55^\\circ$ and $\\angle PRQ = 40^\\circ$.\n(a) Find the compass bearing of $Q$ from $R$.\n(b) Find the true bearing of $P$ from $Q$.",
       "(a) $\\text{N}75^\\circ\\text{W}$  (b) $050^\\circ$",
       figure="fig_ex83_16.png")
cb.add(K, N, 17, 69, "Ex 8.3 Q17", "short_answer",
       "In the figure, $ABC$ is an equilateral triangle. The compass bearing of $B$ from $A$ is $\\text{N}42^\\circ\\text{E}$.\n(a) Find the compass bearing of $C$ from $B$.\n(b) Find the true bearing of $A$ from $C$.",
       "(a) $\\text{S}18^\\circ\\text{E}$  (b) $282^\\circ$",
       figure="fig_ex83_17.png")
cb.add(K, N, 18, 69, "Ex 8.3 Q18", "short_answer",
       "In the figure, the compass bearings of $B$ and $C$ from $A$ are $\\text{N}39^\\circ\\text{E}$ and $\\text{S}65^\\circ\\text{W}$ respectively. It is given that $AB = AC$.\n(a) Find the compass bearing of $B$ from $C$.\n(b) Find the true bearing of $C$ from $B$.",
       "(a) $\\text{N}52^\\circ\\text{E}$  (b) $232^\\circ$",
       figure="fig_ex83_18.png")
cb.add(K, N, 19, 69, "Ex 8.3 Q19", "short_answer",
       "In the figure, the compass bearings of $Q$ and $R$ from $P$ are $\\text{S}60^\\circ\\text{E}$ and $\\text{N}71^\\circ\\text{E}$ respectively. The true bearing of $Q$ from $R$ is $202^\\circ$. If $PQ = 10\\text{ m}$, find $QR$.",
       "$11.5\\text{ m}$",
       figure="fig_ex83_19.png")
cb.add(K, N, 20, 69, "Ex 8.3 Q20", "short_answer",
       "In the figure, $A$, $B$ and $C$ are three buildings on the horizontal ground. $B$ is due east of $C$. The true bearing of $B$ from $A$ is $140^\\circ$. The true bearing of $A$ from $C$ is $035^\\circ$. If $A$ and $B$ are $800\\text{ m}$ apart, find the distance between $B$ and $C$.",
       "$944\\text{ m}$",
       figure="fig_ex83_20.png")
cb.add(K, N, 21, 69, "Ex 8.3 Q21", "short_answer",
       "In the figure, a restaurant $R$ is due west of a garden $G$. The compass bearing of a church $C$ from the restaurant $R$ is $\\text{S}58^\\circ\\text{E}$. The compass bearing of the garden $G$ from the church $C$ is $\\text{N}34^\\circ\\text{W}$. If $C$ and $R$ are $100\\text{ m}$ apart, find the distance between $G$ and $R$.",
       "$48.9\\text{ m}$",
       figure="fig_ex83_21.png")
cb.add(K, N, 22, 70, "Ex 8.3 Q22", "short_answer",
       "In the figure, Mike walks from a bus stop $B$ to his home $H$ via a park $P$ at a constant speed of $3\\text{ km/h}$. The true bearing of $P$ from $B$ is $215^\\circ$. $H$ is due west of $P$. Mike takes $20$ minutes to walk from $B$ to $P$ and $36$ minutes to walk from $P$ to $H$.\n(a) Find the compass bearing of $H$ from $B$.\n(b) Find the distance between $B$ and $H$.",
       "(a) $\\text{S}71.1^\\circ\\text{W}$  (b) $2.52\\text{ km}$",
       figure="fig_ex83_22.png")
cb.add(K, N, 23, 70, "Ex 8.3 Q23", "short_answer",
       "In the figure, the compass bearing of city $X$ from city $Y$ is $\\text{S}58^\\circ\\text{W}$. A typhoon $T$ moves steadily in the direction $\\text{N}70^\\circ\\text{W}$ at a constant speed of $30\\text{ km/h}$. At 9 a.m., the compass bearing of the typhoon $T$ from city $Y$ is $\\text{S}36^\\circ\\text{E}$. The typhoon $T$ makes landfall over city $X$ at 4 p.m. Find the shortest distance between the typhoon $T$ and city $Y$.",
       "$116\\text{ km}$",
       figure="fig_ex83_23.png")
cb.add(K, N, 24, 70, "Ex 8.3 Q24", "short_answer",
       "In the figure, $A$ and $B$ are two points on a beach. $B$ is $550\\text{ m}$ due south of $A$. $P$ is a floating platform on the sea. It is given that the true bearings of $P$ from $A$ and $B$ are $224^\\circ$ and $308^\\circ$ respectively.\n(a) Find the shortest distance between the floating platform $P$ and the beach. (Assume that the coastline is a straight line.)\n(b) Ann swims from $P$ to $A$ at a constant speed of $1.3\\text{ m/s}$ and Ben swims from $P$ to $B$ at a constant speed of $1.1\\text{ m/s}$. If they start swimming at the same time, who will reach the beach first? Explain your answer.",
       "(a) $303\\text{ m}$  (b) Ben",
       figure="fig_ex83_24.png")
cb.add(K, N, 25, 70, "Ex 8.3 Q25", "short_answer",
       "In the figure, David and Kelly leave $O$ at the same time. David runs in the direction $228^\\circ$ at a constant speed of $4\\text{ m/s}$ while Kelly runs in the direction $102^\\circ$ at the same speed. After $12$ minutes, David and Kelly reach $P$ and $Q$ respectively.\n(a) Find the distance between $P$ and $Q$, correct to the nearest m.\n(b) Find the compass bearing of $Q$ from $P$.\n(c) $R$ is a point on $PQ$ and is due south of $O$. Find $PR$ and $QR$ correct to the nearest m.",
       "(a) $5132\\text{ m}$  (b) $\\text{N}75^\\circ\\text{E}$  (c) $PR = 2219\\text{ m}$, $QR = 2913\\text{ m}$",
       figure="fig_ex83_25.png")
cb.add(K, N, 26, 70, "Ex 8.3 Q26", "short_answer",
       "A ship sails $20\\text{ km}$ from pier $P$ to pier $R$ in the direction $205^\\circ$, and then sails $32\\text{ km}$ in the direction $240^\\circ$ to pier $Q$.\n(a) Find the distance between $P$ and $Q$.\n(b) At 6 p.m., the ship leaves pier $Q$ and then sails directly towards $P$ at a constant speed of $6\\text{ km/h}$. Meanwhile, a cruiser leaves pier $P$ and then sails directly towards $Q$ at a constant speed of $10\\text{ km/h}$. Is it possible that they meet before 9 p.m.? Explain your answer.",
       "(a) $49.7\\text{ km}$  (b) no")

# ==================== 08.11 Exercise 8.4 (1 - 16) ====================
N = "08.11 Exercise 8.4"
K = "ex8_4"
cb.add(K, N, 1, 74, "Ex 8.4 Q1", "short_answer",
       "In the figure, $AB = AC = 7\\text{ cm}$ and $\\angle BAC = 32^\\circ$. Find $BC$.",
       "$3.86\\text{ cm}$",
       figure="fig_ex84_1.png")
cb.add(K, N, 2, 74, "Ex 8.4 Q2", "short_answer",
       "In the figure, $STUV$ is a trapezium. $H$ and $K$ are two points lying on $TU$ such that $SH \\perp TU$ and $VK \\perp TU$. $SV // TU$, $ST = UV = 6\\text{ cm}$, $SV = 5\\text{ cm}$ and $\\angle STU = \\angle TUV = 69^\\circ$. Find $TU$.",
       "$9.30\\text{ cm}$",
       figure="fig_ex84_2.png")
cb.add(K, N, 3, 74, "Ex 8.4 Q3", "short_answer",
       "In the figure, $AB \\perp BC$, $AB = 4\\text{ cm}$ and $\\angle ACB = 27^\\circ$. Find the area of $\\triangle ABC$.",
       "$15.7\\text{ cm}^2$",
       figure="fig_ex84_3.png")
cb.add(K, N, 4, 74, "Ex 8.4 Q4", "short_answer",
       "$PQRS$ is a parallelogram. $PQ = 8\\text{ cm}$, $QR = 12\\text{ cm}$ and $\\angle PQR = 75^\\circ$. Find the area of $PQRS$.",
       "$92.7\\text{ cm}^2$")
cb.add(K, N, 5, 74, "Ex 8.4 Q5", "short_answer",
       "In the figure, $EFGH$ is a rectangle. $EG = 9\\text{ cm}$ and $\\angle EGH = 64^\\circ$.\n(a) Find $GH$.\n(b) Find the area of $EFGH$.",
       "(a) $3.95\\text{ cm}$  (b) $31.9\\text{ cm}^2$",
       figure="fig_ex84_5.png")
cb.add(K, N, 6, 74, "Ex 8.4 Q6", "short_answer",
       "In the figure, $PQRS$ is a rhombus. $PQ = 12\\text{ cm}$ and $\\angle QRS = 138^\\circ$.\n(a) Find $PR$.\n(b) Find the area of $PQRS$.",
       "(a) $8.60\\text{ cm}$  (b) $96.4\\text{ cm}^2$",
       figure="fig_ex84_6.png")
cb.add(K, N, 7, 75, "Ex 8.4 Q7", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AB = 5\\text{ cm}$ and $BC = 9\\text{ cm}$. If the area of $ABCD$ is $40\\text{ cm}^2$, find\n(a) $\\angle ABC$,\n(b) $AC$.",
       "(a) $62.7^\\circ$  (b) $8.07\\text{ cm}$",
       figure="fig_ex84_7.png")
cb.add(K, N, 8, 75, "Ex 8.4 Q8", "short_answer",
       "$EFGH$ is a trapezium, where $EF \\perp FG$ and $FG \\perp GH$. $EH = 8\\text{ cm}$. If $EF : FG : GH = 3 : 2 : 2$, find\n(a) $\\angle EHG$,\n(b) $FG$.",
       "(a) $117^\\circ$  (b) $7.16\\text{ cm}$")
cb.add(K, N, 9, 75, "Ex 8.4 Q9", "short_answer",
       "Find the area of a regular heptagon (7-sided polygon) with side $6\\text{ cm}$.",
       "$131\\text{ cm}^2$")
cb.add(K, N, 10, 75, "Ex 8.4 Q10", "short_answer",
       "In the figure, the vertices of a regular 15-sided polygon lie on the circle of radius $5\\text{ cm}$. Find the area of the 15-sided polygon.",
       "$76.3\\text{ cm}^2$",
       figure="fig_ex84_10.png")
cb.add(K, N, 11, 75, "Ex 8.4 Q11", "short_answer",
       "In the figure, the diameter of the semicircle $ABC$ is $12\\text{ cm}$. $\\angle BAC = 34^\\circ$. Find the area of the shaded region.",
       "$46.2\\text{ cm}^2$",
       figure="fig_ex84_11.png")
cb.add(K, N, 12, 75, "Ex 8.4 Q12", "short_answer",
       "In the figure, $ADFB$ is a diameter of the semicircle. $C$ and $E$ are two points lying on the semicircle such that $CD \\perp AB$ and $EF \\perp AB$. If $AB = 16\\text{ cm}$, $CD = 6\\text{ cm}$ and $EF = 7\\text{ cm}$, find the area of the shaded region.",
       "$61.0\\text{ cm}^2$",
       figure="fig_ex84_12.png")
cb.add(K, N, 13, 75, "Ex 8.4 Q13", "short_answer",
       "$\\triangle ABC$ is an obtuse-angled triangle with $\\angle ABC = 128^\\circ$, $AB = 9\\text{ cm}$ and $BC = 7\\text{ cm}$. Find the area of $\\triangle ABC$.",
       "$24.8\\text{ cm}^2$")
cb.add(K, N, 14, 75, "Ex 8.4 Q14", "short_answer",
       "$PQRS$ is a trapezium, where $PS // QR$. $PS = 12.5\\text{ cm}$, $QR = 8\\text{ cm}$, $\\angle PQR = 114^\\circ$ and $\\angle QRS = 130^\\circ$. Find the area of $PQRS$.",
       "$36.0\\text{ cm}^2$")
cb.add(K, N, 15, 75, "Ex 8.4 Q15", "short_answer",
       "The area of an isosceles triangle is $52.2\\text{ cm}^2$. The size of the largest angle of the triangle is $112^\\circ$. Find the length of the longest side of the triangle.",
       "$17.6\\text{ cm}$")
cb.add(K, N, 16, 75, "Ex 8.4 Q16", "short_answer",
       "The area of a regular pentagon (5-sided polygon) is $216\\text{ cm}^2$. Find the side length of the pentagon.",
       "$11.2\\text{ cm}$")


if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        if info.get("warning"):
            print(f"WARN {fname}: {info['warning']} margins={info.get('ink_margins')}")
        specs_with_info.append({"id": fname, "info": info, "stem": fname})

    sheets = make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch8a"))
    print(f"Generated {len(CROPS)} crops and {len(sheets)} verification sheets: {sheets}")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cb.items, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(cb.items)} items to {OUT_JSON}")
