import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import make_verification_sheets, set_source
from crop_figure_clean import crop_figure_clean
from weixue_builder import ChapterBuilder

PDF_PATH = r"D:\work\agent\录题\docs\教图 创新数学【教材 英文版】\教图 创新数学【教材 英文版】 1B.pdf"
PAGES_3X = r"D:\work\agent\录题\workspaces\1B\pages_3x"
set_source(PDF_PATH, PAGES_3X)

FIG_DIR = r"D:\work\agent\录题\workspaces\1B\bonus\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# (id, page, [x1,y1,x2,y2] in 0..1000, filename, description)
CROP_SPECS = [
    ("bonus_st3_q04", 351, [175, 625, 415, 805], "st3_q04.png", "ST3 Q4 coordinate grid with P Q R S"),
    ("bonus_st3_q08", 351, [515, 555, 850, 700], "st3_q08.png", "ST3 Q8 triangle PQR on axes"),
    ("bonus_st3_q19", 353, [680, 68, 905, 196], "st3_q19.png", "ST3 Q19 polygon ABCDEFGH"),
    ("bonus_st3_q20", 353, [700, 240, 885, 350], "st3_q20.png", "ST3 Q20 polygon ABCDE"),
    ("bonus_st3_q26", 354, [140, 200, 680, 285], "st3_q26.png", "ST3 Q26 supermarket price table"),
    ("bonus_st3_q31", 355, [675, 320, 855, 485], "st3_q31.png", "ST3 Q31 rotated square ABCD"),
    ("bonus_st4_q06", 356, [655, 180, 890, 270], "st4_q06.png", "ST4 Q6 angles on straight line AOE"),
    ("bonus_st4_q07_A", 356, [600, 420, 755, 510], "st4_q07_A.png", "ST4 Q7 option A"),
    ("bonus_st4_q07_B", 356, [785, 420, 935, 510], "st4_q07_B.png", "ST4 Q7 option B"),
    ("bonus_st4_q07_C", 356, [600, 515, 755, 605], "st4_q07_C.png", "ST4 Q7 option C"),
    ("bonus_st4_q07_D", 356, [785, 515, 935, 605], "st4_q07_D.png", "ST4 Q7 option D"),
    ("bonus_st4_q08", 356, [682, 650, 855, 802], "st4_q08.png", "ST4 Q8 parallel lines reflex angle BCD"),
    ("bonus_st4_q09", 357, [140, 100, 400, 185], "st4_q09.png", "ST4 Q9 triangle PQR"),
    ("bonus_st4_q10", 357, [185, 335, 390, 400], "st4_q10.png", "ST4 Q10 two lines cut by transversal"),
    ("bonus_st4_q12", 357, [550, 360, 895, 480], "st4_q12.png", "ST4 Q12 stem-and-leaf diagram"),
    ("bonus_st4_q13", 357, [550, 655, 900, 745], "st4_q13.png", "ST4 Q13 weight-frequency table"),
    ("bonus_st4_q14", 358, [140, 115, 500, 305], "st4_q14.png", "ST4 Q14 heights histogram"),
    ("bonus_st4_q15", 358, [590, 156, 890, 320], "st4_q15.png", "ST4 Q15 temperature and rainfall chart"),
    ("bonus_st4_q19", 359, [258, 90, 502, 200], "st4_q19.png", "ST4 Q19 intersecting straight lines"),
    ("bonus_st4_q20", 359, [262, 288, 505, 392], "st4_q20.png", "ST4 Q20 parallel lines zigzag"),
    ("bonus_st4_q21", 359, [272, 505, 500, 595], "st4_q21.png", "ST4 Q21 triangle BCD on straight line"),
    ("bonus_st4_q22", 359, [295, 688, 472, 780], "st4_q22.png", "ST4 Q22 parallel-line angle proof diagram"),
    ("bonus_st4_q23", 360, [205, 115, 595, 250], "st4_q23.png", "ST4 Q23 stem-and-leaf diagram"),
    ("bonus_st4_q24", 360, [235, 405, 590, 480], "st4_q24.png", "ST4 Q24 two groups of test scores"),
    ("bonus_st4_q25", 360, [250, 610, 600, 790], "st4_q25.png", "ST4 Q25 book weights histogram"),
    ("bonus_st4_q28", 361, [245, 365, 515, 475], "st4_q28.png", "ST4 Q28 angle diagram with AB and EF"),
    ("bonus_st4_q29", 361, [90, 570, 655, 675], "st4_q29.png", "ST4 Q29 incomplete capacity table"),
    ("bonus_st4_q30", 362, [140, 115, 685, 300], "st4_q30.png", "ST4 Q30 candidates and subjects chart"),
    ("bonus_st4_q32", 362, [325, 640, 525, 785], "st4_q32.png", "ST4 Q32 pentagon ABCDE"),
    ("bonus_stem_q01", 364, [300, 240, 765, 360], "stem_q01.png", "STEM Q1 paper net 24x20 and folded box"),
    ("bonus_stem_q02", 364, [635, 675, 885, 835], "stem_q02.png", "STEM Q2 cubic box and plastic cube"),
    ("bonus_stem_q03", 365, [155, 235, 805, 360], "stem_q03.png", "STEM Q3 paper 24x15 net and box"),
    ("bonus_stem_q04", 365, [125, 645, 840, 835], "stem_q04.png", "STEM Q4 blank capacity table"),
    ("bonus_stem_q14", 368, [382, 165, 628, 288], "stem_q14.png", "STEM Q14 paper net 24x15"),
    ("bonus_stem_q17", 369, [105, 350, 755, 475], "stem_q17.png", "STEM Q17-18 mission net and box"),
]

# Exact-crop mode: bbox is the figure boundary; crop_exact_3x adds its own margin.
GROW = 0
GROW_OVERRIDE = {}
ERASE = {
    "bonus_st3_q08": [[100, 660, 220, 726]],
    "bonus_st3_q20": [[575, 285, 665, 320]],
    "bonus_st3_q26": [[135, 286, 690, 302]],
    "bonus_st4_q06": [[655, 145, 895, 165]],
    "bonus_st4_q07_A": [[680, 405, 715, 445], [680, 480, 940, 505]],
    "bonus_st4_q07_B": [[760, 405, 800, 445], [760, 480, 940, 505]],
    "bonus_st4_q07_C": [[680, 490, 715, 525], [680, 585, 940, 610]],
    "bonus_st4_q07_D": [[760, 490, 800, 525], [760, 585, 940, 610]],
    "bonus_st4_q08": [[690, 595, 860, 620]],
    "bonus_st4_q09": [[100, 662, 200, 700]],
    "bonus_st4_q10": [[100, 398, 390, 425]],
    "bonus_st4_q12": [[530, 465, 900, 492]],
    "bonus_st4_q13": [[525, 715, 910, 742]],
    "bonus_st4_q14": [[135, 292, 505, 312]],
    "bonus_st4_q15": [[585, 90, 895, 135], [585, 308, 895, 332]],
    "bonus_st4_q23": [[205, 243, 595, 264]],
    "bonus_st4_q24": [[225, 462, 580, 486]],
    "bonus_st4_q30": [[140, 95, 685, 120], [140, 292, 685, 316]],
    "bonus_stem_q04": [[125, 600, 845, 628]],
    "bonus_stem_q14": [[320, 285, 565, 308]],
}

crop_results = []
NO_TRIM = {
    "bonus_st4_q06", "bonus_st4_q07_A", "bonus_st4_q07_B", "bonus_st4_q07_C",
    "bonus_st4_q07_D", "bonus_st4_q08", "bonus_st4_q09", "bonus_st4_q10",
    "bonus_st4_q19", "bonus_st4_q20", "bonus_st4_q21", "bonus_st4_q22",
    "bonus_st4_q28", "bonus_st4_q32", "bonus_st3_q04", "bonus_st3_q08",
    "bonus_st3_q19", "bonus_st3_q20", "bonus_st3_q31",
    "bonus_stem_q01", "bonus_stem_q02", "bonus_stem_q03", "bonus_stem_q14",
    "bonus_stem_q17",
}

for qid, pg, box, fname, desc in CROP_SPECS:
    gx1, gy1, gx2, gy2 = GROW_OVERRIDE.get(qid, (GROW, GROW, GROW, GROW))
    grown = [max(0, box[0] - gx1), max(0, box[1] - gy1),
             min(1000, box[2] + gx2), min(1000, box[3] + gy2)]
    info = crop_figure_clean(pg, grown, os.path.join(FIG_DIR, fname), margin=22,
                         erase_rects=ERASE.get(qid), trim=(qid not in NO_TRIM))
    arr = np.array(Image.open(info["out_path"]).convert("RGB"), dtype=np.int16)
    border = np.concatenate([
        arr[:3, :, :].reshape(-1, 3), arr[-3:, :, :].reshape(-1, 3),
        arr[:, :3, :].reshape(-1, 3), arr[:, -3:, :].reshape(-1, 3),
    ], axis=0)
    bg_crop = np.median(border, axis=0)
    diff = np.max(np.abs(arr - bg_crop), axis=2)
    ys, xs = np.where(diff > 18)
    if len(xs) > 20:
        info["ink_margins"] = (int(xs.min()), int(ys.min()),
                               int(arr.shape[1] - 1 - xs.max()), int(arr.shape[0] - 1 - ys.max()))
    crop_results.append({"id": qid, "stem": desc, "info": info})

risky = [(r["id"], r["info"]["ink_margins"]) for r in crop_results if min(r["info"]["ink_margins"]) < 4]
print("EDGE_CLIP_RISK ids:", risky)

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1B\verify_sheets\verify_bonus",
    per_sheet=6,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(7, "13 Bonus Resources", "bonus", "1B",
                    book_name="教图 创新数学【教材 英文版】 1B", source_pdf=PDF_PATH)

# ==================== 13.01 Stage Test 3 (Chapters 7-9, Q1-32) ====================
N = "13.01 Stage Test 3 (Chapters 7-9)"
K = "st3"
L = "Stage Test 3"

st3_mc = [
    (1, 351, "It is given that the value of $\\pi$ is approximately $3.1415926$. $\\frac{\\pi}{12} =$",
     ["$0.261$ (correct to 3 significant figures).", "$0.2617$ (correct to 4 significant figures).",
      "$0.26179$ (correct to 5 decimal places).", "$0.261799$ (correct to 6 decimal places)."], 4, None, None),
    (2, 351, "When a number is rounded up to 3 significant figures, the result is $53.0$. Which of the following must NOT be the number?",
     ["$52.996$", "$52.91$", "$52.905$", "$52.24$"], 4, None, None),
    (3, 351, "In a shop, the selling prices of two kinds of gifts are $\$52$ and $\$98$ respectively. Miss Cheung has $\$4200$. Which of the following numbers CANNOT be the total number of gifts that Miss Cheung buys?",
     ["$70$", "$75$", "$80$", "$85$"], 4, None, None),
    (4, 351, "In the figure, which point can be represented by $(-3,5)$?",
     ["$P$", "$Q$", "$R$", "$S$"], 2, "st3_q04.png", None),
    (5, 351, "$EFGH$ is a parallelogram, where the coordinates of $F$, $G$ and $H$ are $(1,-1)$, $(6,-1)$ and $(5,6)$ respectively. Which of the following is true?",
     ["$EF$ is a horizontal line segment.", "$GH$ is a vertical line segment.",
      "$E$ lies on the $y$-axis.", "$E$ lies on the $x$-axis."], 3, None, None),
    (6, 351, "The distance between $P(2,-5)$ and $Q(-8,-5)$ is",
     ["$5$ units.", "$6$ units.", "$8$ units.", "$10$ units."], 4, None, None),
    (7, 351, "$STUV$ is a square, where the coordinates of $S$ and $U$ are $(-4,7)$ and $(5,-2)$ respectively. The perimeter of $STUV$ is",
     ["$10$ units.", "$18$ units.", "$20$ units.", "$36$ units."], 4, None, None),
    (8, 351, "Find the area of $\\triangle PQR$ in the figure.",
     ["$15$ sq. units", "$18$ sq. units", "$30$ sq. units", "$36$ sq. units"], 1, "st3_q08.png", None),
    (9, 351, "The point $H(-4,-7)$ is reflected with respect to the $x$-axis to $K$. Find the coordinates of $K$.",
     ["$(4,-7)$", "$(-4,7)$", "$(-7,4)$", "$(7,-4)$"], 2, None, None),
    (10, 352, "The point $P(-2,-7)$ is first translated to the left by $7$ units to $Q$. $Q$ is then rotated anticlockwise about the origin through $90^\\circ$ to $R$. Find the coordinates of $R$.",
     ["$(0,-2)$", "$(7,-9)$", "$(7,5)$", "$(14,-2)$"], 2, None, None),
    (11, 352, "There are $1564$ employees in a company. If the number of male employees is $30\\%$ more than that of female employees, then the number of male employees is",
     ["$644$.", "$680$.", "$884$.", "$920$."], 3, None, None),
    (12, 352, "If the height of a plant increases from $20\\text{ cm}$ to $32\\text{ cm}$, then the percentage increase of the height of the plant is",
     ["$37.5\\%$.", "$60\\%$.", "$62.5\\%$.", "$160\\%$."], 2, None, None),
    (13, 352, "Miss Chan sells two flats for $\$1\\,948\\,800$ each. She gains $16\\%$ on one and loses $16\\%$ on the other. After the two transactions, she",
     ["loses $\$102\\,400$.", "loses $\$43\\,008$.", "has no gain or no loss.", "gains $\$59\\,392$."], 4, None, None),
    (14, 352, "The cost and the marked price of a vase are $\$800$ and $\$960$ respectively. If the vase is sold at a discount of $25\\%$ on its marked price, the percentage loss is",
     ["$2\\%$.", "$4\\%$.", "$8\\%$.", "$10\\%$."], 4, None, None),
    (15, 352, "The marked price of a doll is $35\\%$ above its cost. The doll is sold at a discount of $20\\%$ on its marked price. Find the percentage profit.",
     ["$8\\%$.", "$10\\%$.", "$12.5\\%$.", "$15\\%$."], 1, None, None),
]
for qn, pg, st, opts, corr, fig, ofigs in st3_mc:
    cb.add(K, N, qn, pg, L, "single_choice", st, "", options=opts, correct=corr, figure=fig, option_figures=ofigs)

st3_open = [
    (16, 352, "(a) Round off $3088.695$ to the nearest integer.\n(b) Round up $3088.695$ to $2$ decimal places.\n(c) Round down $3088.695$ to $3$ significant figures. (3 marks)",
     "(a) $3089$\n(b) $3088.70$\n(c) $3080$", None),
    (17, 352, "Mr. Lee hires a lorry to carry some boxes weighing $78.9\\text{ kg}$ each. Several boxes are placed on the tail lift of the lorry each time. The maximum loading of the tail lift is $1600\\text{ kg}$. Estimate the maximum possible number of boxes that can be placed on the tail lift each time. (3 marks)",
     "$20$ boxes", None),
    (18, 352, "Four students, Andy, Betty, Calvin and Daisy have $\$58.5$, $\$62.8$, $\$84.2$ and $\$106.7$ respectively.\n(a) By rounding down the amount owned by each student to the nearest dollar, estimate the total amount they have.\n(b) If the four students want to buy a gift of price $\$308$, will they have enough money to buy the gift? Use the result of (a) to explain your answer. (4 marks)",
     "(a) $\$310$\n(b) Yes", None),
    (19, 353, "In the figure, $ABCDEFGH$ is a polygon formed by horizontal and vertical line segments only.\n(a) Write down the coordinates of $E$.\n(b) Find the perimeter of $ABCDEFGH$. (4 marks)",
     "(a) $(11,-7)$\n(b) $64$ units", "st3_q19.png"),
    (20, 353, "In the figure, $ABCDE$ is a polygon.\n(a) Find the distance from $A$ to $CD$.\n(b) Find the area of $ABCDE$. (6 marks)",
     "(a) $15$ units\n(b) $129.5$ sq. units", "st3_q20.png"),
    (21, 353, "The coordinates of $R$ and $S$ are $(-5,3)$ and $(-8,5)$ respectively. $R$ is rotated clockwise about the origin through $90^\\circ$ to $T$. $U$ is the reflection image of $S$ with respect to the $x$-axis.\n(a) Write down the coordinates of $T$ and $U$.\n(b) Mary claims that $ST$ is perpendicular to $SU$. Do you agree? Explain your answer. (4 marks)",
     "(a) $T(3,5)$, $U(-8,-5)$\n(b) Yes", None),
    (22, 353, "Betty has $145$ coins. The number of coins owned by Henry is $40\\%$ less than that owned by Betty.\n(a) How many coins does Henry have?\n(b) If Betty gives a certain number of her coins to Henry, will both of them have more than $120$ coins? Explain your answer. (5 marks)",
     "(a) $87$\n(b) No", None),
    (23, 353, "The daily wage of Amy is $20\\%$ lower than that of Ben while the daily wage of Ben is $25\\%$ higher than that of Cindy. It is given that the daily wage of Ben is $\$900$.\n(a) Find the daily wage of Amy.\n(b) Who has/have the lowest daily wage? Explain your answer. (5 marks)",
     "(a) $\$720$\n(b) Amy and Cindy", None),
    (24, 353, "The cost of a desk is $\$2500$. The desk is now sold and the percentage profit is $14\\%$.\n(a) Find the selling price of the desk.\n(b) If the desk is sold at a discount of $25\\%$ on its marked price, find the marked price of the desk. (4 marks)",
     "(a) $\$2850$\n(b) $\$3800$", None),
    (25, 354, "The marked price of a piece of luggage is $25\\%$ above its cost. A loss of $\$720$ is made by selling the piece of luggage at a discount of $32\\%$ on its marked price. Find the marked price of the piece of luggage. (5 marks)",
     "$\\$6000$", None),
    (26, 354, "Mrs. Lee wants to buy the following items in a supermarket:\nItem | Unit price | Quantity needed\nRice | $\$68.9$ per pack | $3$ packs\nWashing powder | $\$34.5$ per box | $5$ boxes\nToilet paper | $\$36.8$ per $10$ rolls | $10$ rolls\n(a) By rounding off the unit price of each item to the nearest $\$10$, estimate the total amount that Mrs. Lee should pay.\n(b) By rounding down the unit price of each item to the nearest $\$1$, estimate the total amount that Mrs. Lee should pay.\n(c) If Mrs. Lee has $\$400$, does she have enough money to buy all the items needed? Explain your answer. (6 marks)",
     "(a) $\$400$\n(b) $\$410$\n(c) No", "st3_q26.png"),
    (27, 354, "$ABCD$ is a right-angled trapezium, where the coordinates of $B$, $C$ and $D$ are $(-5,-2)$, $(6,-2)$ and $(8,9)$ respectively. It is given that $AD \\parallel BC$.\n(a) Write down\n(i) the coordinates of the point $A$,\n(ii) the coordinates of the point of intersection of $AD$ and the $y$-axis.\n(b) Find the distance between $A$ and $B$.\n(c) Name the type of $\\triangle ABC$ according to its sides and angles. (6 marks)",
     "(a) (i) $(-5,9)$ (ii) $(0,9)$\n(b) $11$ units\n(c) Right-angled isosceles triangle", None),
    (28, 354, "The coordinates of $P$ are $(-10,-5)$. $P$ is translated to the right by $17$ units to $Q$. $Q$ is translated upwards by $7$ units to $R$.\n(a) Write down the coordinates of $Q$ and $R$.\n(b) $R$ is rotated clockwise about the origin through $270^\\circ$ to $S$.\n(i) Write down the coordinates of $S$.\n(ii) Find the area of $PQRS$. (6 marks)",
     "(a) $Q(7,-5)$, $R(7,2)$\n(b) (i) $(-2,7)$ (ii) $133.5$ sq. units", None),
    (29, 354, "There are $6800$ local students in a university. The number of non-local students is $40\\%$ less than that of local students.\n(a) Find the number of non-local students in the university.\n(b) Among the non-local students, $3264$ students are from the mainland China.\n(i) Find the percentage of students from the mainland China in the university.\n(ii) Find the percentage of students who are non-local students not from the mainland China in the university. (6 marks)",
     "(a) $4080$\n(b) (i) $30\\%$ (ii) $7.5\\%$", None),
    (30, 355, "The traffic flow of a tunnel decreases by $18\\%$ after the tunnel toll was raised.\n(a) Suppose that the new traffic flow is $40\\,180$ in a day. Find the decrease in the traffic flow.\n(b) Suppose that the tunnel toll was increased by $25\\%$.\n(i) Let $\$x$ be the original tunnel toll. Express the new tunnel toll in terms of $x$.\n(ii) Is the income of the tunnel company increased or decreased? Explain your answer. (6 marks)",
     "(a) $8820$\n(b) (i) $\$1.25x$ (ii) Increased", None),
    (31, 355, "In the figure, the coordinates of $A$ are $(7,1)$. $A$ is rotated anticlockwise about the origin through $90^\\circ$ three times to $B$, $C$ and $D$ respectively.\n(a) Write down the coordinates of $B$, $C$ and $D$.\n(b) It is given that $F$ is a point lying inside $ABCD$, where $BF$ is a vertical line and $CF$ is a horizontal line.\n(i) Write down the coordinates of $F$.\n(ii) Suppose that $E$ is a point on $BF$ such that $AE \\perp BF$. Find the area of $\\triangle ABE$.\n(c) Find the area of $ABCD$.\n(d) Hence, write down the length of $AB$. (9 marks)",
     "(a) $B(-1,7)$, $C(-7,-1)$, $D(1,-7)$\n(b) (i) $(-1,-1)$ (ii) $24$ sq. units\n(c) $100$ sq. units\n(d) $10$ units", "st3_q31.png"),
    (32, 355, "There is a 'buy $4$ get $1$ free' promotion in a boutique.\n(a) What is the maximum percentage discount that a customer can enjoy?\n(b) The marked price of a T-shirt is $40\\%$ above its cost.\n(i) Suppose that each T-shirt is sold at a discount of $10\\%$ on its marked price. A customer buys $4$ T-shirts and gets a T-shirt for free. Find the percentage profit of the boutique in $5$ T-shirts.\n(ii) Suppose that the boutique revises the promotion as a 'buy $3$ get $1$ free' promotion. If each T-shirt is sold at a discount of $10\\%$ on its marked price, will the boutique make a profit or suffer a loss in selling $4$ T-shirts? Explain your answer. (9 marks)",
     "(a) $20\\%$\n(b) (i) $0.8\\%$ (ii) Suffer a loss", None),
]
for qn, pg, st, an, fig in st3_open:
    cb.add(K, N, qn, pg, L, "short_answer", st, an, figure=fig)

# ==================== 13.02 Stage Test 4 (Chapters 10-12, Q1-32) ====================
N = "13.02 Stage Test 4 (Chapters 10-12)"
K = "st4"
L = "Stage Test 4"

st4_mc = [
    (1, 356, "Which of the following is an identity?",
     ["$12x-9=3$", "$\\frac{12x-9}{3}=4x-9$", "$12x-9=4x-3$", "$\\frac{12x-9}{-3}=3-4x$"], 4, None, None),
    (2, 356, "If $A$ and $B$ are constants such that $3(2x+3)\\equiv Ax-B$, then $2A-3B=$",
     ["$-15$.", "$3$.", "$21$.", "$39$."], 4, None, None),
    (3, 356, "$(5x-9y)(-9y-5x)=$",
     ["$-5x^2+9y^2$.", "$-5x^2-9y^2$.", "$-25x^2-81y^2$.", "$-25x^2+81y^2$."], 4, None, None),
    (4, 356, "$-\\frac{1}{2}(3+8u)^2=$",
     ["$-\\frac{9}{4}-12u-16u^2$.", "$\\frac{9}{4}+12u+16u^2$.", "$-\\frac{9}{2}-24u-32u^2$.", "$\\frac{9}{2}+24u+32u^2$."], 3, None, None),
    (5, 356, "If $m$ and $n$ are constants such that $(mx+n)^2\\equiv 25x^2+Ax+9$, where $A$ is a constant, then $A=$",
     ["$15$.", "$-15$ or $15$.", "$30$.", "$-30$ or $30$."], 4, None, None),
    (6, 356, "In the figure, $AOE$ is a straight line. $x=$",
     ["$31^\\circ$.", "$36^\\circ$.", "$62^\\circ$.", "$76^\\circ$."], 1, "st4_q06.png", None),
    (7, 356, "In each of the following figures, $AB \\parallel CD$ and $EFGH$ is a straight line. Which figure shows that $a$ and $b$ are a pair of interior angles on the same side of a transversal?",
     ["", "", "", ""], 2, None,
     ["st4_q07_A.png", "st4_q07_B.png", "st4_q07_C.png", "st4_q07_D.png"]),
    (8, 356, "In the figure, $AB \\parallel ED$. Reflex $\\angle BCD=$",
     ["$211^\\circ$.", "$215^\\circ$.", "$235^\\circ$.", "$239^\\circ$."], 3, "st4_q08.png", None),
    (9, 357, "In the figure, $\\angle P=22^\\circ$. $x=$",
     ["$39^\\circ$.", "$41^\\circ$.", "$59^\\circ$.", "$61^\\circ$."], 3, "st4_q09.png", None),
    (10, 357, "In the figure, $AGB$, $CFD$ and $EFGH$ are straight lines. Which of the following proofs is INCORRECT?",
     ["$\\angle CFG=142^\\circ$ (vert. opp. $\\angle s$); $\\angle AGH=\\angle CFG$; $AB \\parallel CD$ (corr. $\\angle s$ equal).",
      "$\\angle BGF=142^\\circ$ (vert. opp. $\\angle s$), $\\angle CFG=142^\\circ$ (vert. opp. $\\angle s$); $\\angle BGF=\\angle CFG$; $AB \\parallel CD$ (alt. $\\angle s$ equal).",
      "$\\angle BGF=142^\\circ$ (vert. opp. $\\angle s$); $\\angle BGF=\\angle DFE$; $AB \\parallel CD$ (corr. $\\angle s$ equal).",
      "$\\angle AGF+142^\\circ=180^\\circ$ (adj. $\\angle s$ on st. line); $\\angle AGF=38^\\circ$; $\\angle AGF+\\angle DFE=180^\\circ$; $AB \\parallel CD$ (int. $\\angle s$ supp.)."],
     4, "st4_q10.png", None),
    (11, 357, "The following data show the time (in min) spent by some students in completing a task.\n$42$, $29$, $32$, $45$, $24$, $19$\n$38$, $22$, $45$, $38$, $20$, $53$\n$30$, $51$, $28$, $46$, $47$, $38$\nMatthew constructs a frequency distribution table for the above data, where the first two groups are $15$ min $-$ $24$ min and $25$ min $-$ $34$ min. How many groups are there in the table?",
     ["$3$", "$4$", "$5$", "$6$"], 4, None, None),
    (12, 357, "The following stem-and-leaf diagram shows the test scores of some students.\nStem (tens) | Leaf (units)\n$5$ | $0\\;0\\;0\\;9$\n$6$ | $1\\;2\\;3\\;3\\;5\\;8\\;9$\n$7$ | $0\\;4\\;6\\;7\\;7$\n$8$ | $3\\;5\\;8\\;8$\n$9$ | $0\\;2\\;3$\nFind the number of students whose scores are more than $70$.",
     ["$5$", "$7$", "$11$", "$12$"], 3, "st4_q12.png", None),
    (13, 357, "The following table shows the weights (in kg) of $30$ children.\nWeight (kg) | Frequency\n$21-25$ | $5$\n$26-30$ | $?$\n$?$ | $13$\n$?$ | $2$\nThe lower class boundary of the class interval with the highest frequency is",
     ["$25.5\\text{ kg}$.", "$26\\text{ kg}$.", "$30.5\\text{ kg}$.", "$31\\text{ kg}$."], 3, "st4_q13.png", None),
    (14, 358, "The histogram below shows the heights (in cm) of some students. What is the class mark of the class interval with the highest frequency?",
     ["$169.5\\text{ cm}$", "$170\\text{ cm}$", "$174.5\\text{ cm}$", "$179\\text{ cm}$"], 3, "st4_q14.png", None),
    (15, 358, "The following statistical chart shows the average temperatures (in $^\\circ\\text{C}$) and the amounts of rainfall (in mm) of a city in each quarter of 2019. The broken line represents the average temperature and the bars represent the amounts of rainfall. Find the average temperature of the city in the quarter with the highest amount of rainfall.",
     ["$26.5^\\circ\\text{C}$", "$28.0^\\circ\\text{C}$", "$29.0^\\circ\\text{C}$", "$31.5^\\circ\\text{C}$"], 3, "st4_q15.png", None),
]
for qn, pg, st, opts, corr, fig, ofigs in st4_mc:
    cb.add(K, N, qn, pg, L, "single_choice", st, "", options=opts, correct=corr, figure=fig, option_figures=ofigs)

st4_open = [
    (16, 358, "Prove that the following equations are identities.\n(a) $3x(x+1)-2x^2=x^2+3x$\n(b) $\\frac{2-3x}{10}-\\frac{x}{2}=\\frac{1-4x}{5}$ (5 marks)",
     "(a) Left side $=3x^2+3x-2x^2=x^2+3x=$ right side, so the equality holds for all $x$.\n(b) Left side $=\\frac{2-3x}{10}-\\frac{5x}{10}=\\frac{2-8x}{10}=\\frac{1-4x}{5}=$ right side, so the equality holds for all $x$.", None),
    (17, 358, "Let $A$ and $B$ be constants. Find the values of $A$ and $B$ in each of the following identities.\n(a) $3(4x+B)\\equiv 2(Ax+1)-5$\n(b) $\\frac{Ax+1}{2}+B=\\frac{3-5x}{2}$ (6 marks)",
     "(a) $A=6$, $B=-1$\n(b) $A=-5$, $B=1$", None),
    (18, 358, "Expand\n(a) $(a-1)^2$,\n(b) $(x+3y-1)^2$. (5 marks)",
     "(a) $a^2-2a+1$\n(b) $x^2+6xy+9y^2-2x-6y+1$", None),
    (19, 359, "In the figure, $AOB$ and $EOF$ are straight lines.\n(a) Find $\\angle BOE$.\n(b) Is $COD$ a straight line? Explain your answer. (5 marks)",
     "(a) $112^\\circ$\n(b) No", "st4_q19.png"),
    (20, 359, "In the figure, $AB \\parallel DG$ and $CD \\parallel EF$.\n(a) Find $\\angle BDG$.\n(b) Find $\\angle CDG$.\n(c) Find $\\angle DEF$. (5 marks)",
     "(a) $153^\\circ$\n(b) $145^\\circ$\n(c) $141^\\circ$", "st4_q20.png"),
    (21, 359, "In the figure, $ABC$ is a straight line.\n(a) Find $x$.\n(b) Is $\\triangle BCD$ an acute-angled triangle, a right-angled triangle or an obtuse-angled triangle? Explain your answer. (5 marks)",
     "(a) $54^\\circ$\n(b) Obtuse-angled triangle", "st4_q21.png"),
    (22, 359, "In the figure, $CDE$ and $DFG$ are straight lines. $AF \\parallel CE$.\n(a) Express $\\angle AFG$ and $\\angle EDF$ in terms of $b$.\n(b) It is given that $a+b=180^\\circ$. Prove that $AB \\parallel DG$. (5 marks)",
     "(a) $\\angle AFG=b$, $\\angle EDF=180^\\circ-b$\n(b) Since $AF \\parallel CE$, $\\angle AFG=\\angle CDF=b$ (corresponding angles). With $a+b=180^\\circ$, $\\angle BAF+\\angle AFG=180^\\circ$. These are interior angles on the same side of transversal $AF$, hence $AB \\parallel DG$.", "st4_q22.png"),
    (23, 360, "The following stem-and-leaf diagram shows the numbers of cars passing through a road in $10$-minute intervals from $5$ p.m. to $9$ p.m. yesterday.\nStem (tens) | Leaf (units)\n$84$ | $4\\;7\\;9\\;9$\n$85$ | $1\\;4\\;4\\;5\\;7\\;8$\n$86$ | $0\\;0\\;1\\;2\\;3\\;7\\;7\\;9$\n$87$ | $4\\;6\\;a\\;8$\n$88$ | $2\\;3$\n(a) Write down all possible values of $a$.\n(b) Find the greatest number of cars passing through the road in a $10$-minute interval.\n(c) Find the percentage of time intervals with at least $870$ cars passing through the road. (5 marks)",
     "(a) $6$, $7$, $8$\n(b) $883$\n(c) $25\\%$", "st4_q23.png"),
    (24, 360, "The following data show the test scores of two groups of students.\nGroup A: $42$, $58$, $69$, $47$, $59$, $73$, $57$, $58$, $53$, $45$, $46$, $60$\nGroup B: $49$, $75$, $53$, $71$, $62$, $76$, $66$, $70$, $58$, $50$, $71$, $65$\n(a) Construct a back-to-back stem-and-leaf diagram to present the data.\n(b) Which group of students performed better in general? Explain your answer. (6 marks)",
     "(a) Back-to-back stem-and-leaf diagram (stem = tens, leaf = units): $7\\,5\\,2\\,|\\,4\\,|\\,9$; $9\\,8\\,8\\,7\\,3\\,|\\,5\\,|\\,0\\,3\\,8$; $9\\,0\\,|\\,6\\,|\\,2\\,5\\,6$; $3\\,|\\,7\\,|\\,1\\,1\\,5\\,6$ (Group A leaves on the left, Group B leaves on the right).\n(b) Group B", "st4_q24.png"),
    (25, 360, "The histogram below shows the weights (in g) of some books.\n(a) Find the least possible weight of these books.\n(b) Is there a book weighing $376\\text{ g}$?\n(c) Find the percentage of books with weights belonging to the $2$nd class interval. (5 marks)",
     "(a) $124.5\\text{ g}$\n(b) No\n(c) $30\\%$", "st4_q25.png"),
    (26, 361, "Let $A$, $B$ and $C$ be constants.\n(a) Simplify $(x+5)(Bx-1)-A(x+5)$ and arrange the terms in descending powers of $x$.\n(b) If $(x+5)(Bx-1)-A(x+5)\\equiv Cx^2+13x+15$, find the values of $A$, $B$ and $C$. (7 marks)",
     "(a) $Bx^2+(5B-A-1)x-(5A+5)$\n(b) $A=-4$, $B=2$, $C=2$", None),
    (27, 361, "(a) Expand $(a^2x^2-b^2)^2$.\n(b) (i) Expand $(ax+b)(ax-b)$.\n(ii) Hence, or otherwise, expand $(ax+b)^2(ax-b)^2$.\n(c) Expand $-5(3x+1)^2(3x-2)^2$. (7 marks)",
     "(a) $a^4x^4-2a^2b^2x^2+b^4$\n(b) (i) $a^2x^2-b^2$ (ii) $a^4x^4-2a^2b^2x^2+b^4$\n(c) $-405x^4+360x^2-80$", None),
    (28, 361, "In the figure, $BCD$ is a straight line. $AB \\parallel EF$.\n(a) Find $x$.\n(b) Is $AB$ parallel to $CG$? Explain your answer. (7 marks)",
     "(a) $42^\\circ$\n(b) Yes", "st4_q28.png"),
    (29, 361, "The following incomplete table shows the capacities (in L) of $40$ bottles.\n(a) Complete the above table.\n(b) Construct the corresponding histogram.\n(c) Suppose that Tommy needs to bring $3.6\\text{ L}$ of water in a bottle for a day trip. He claims that more than half of the bottles can be chosen to bring enough water for the trip. Do you agree? Explain your answer. (8 marks)",
     "(a) $2.0-2.9$: class boundaries $1.95-2.95$, frequency $6$; $3.0-3.9$: class boundaries $2.95-3.95$, frequency $12$; $4.0-4.9$: class boundaries $3.95-4.95$, frequency $14$; $5.0-5.9$: class boundaries $4.95-5.95$, frequency $8$.\n(b) Draw the histogram with class boundaries $1.95-2.95$, $2.95-3.95$, $3.95-4.95$, $4.95-5.95$ and bar heights (frequencies) $6$, $12$, $14$, $8$; the tallest bar is the class $3.95-4.95$.\n(c) Yes", "st4_q29.png"),
    (30, 362, "The following statistical chart shows the numbers of candidates and the average numbers of subjects applied in a public examination from 2015 to 2019.\n(a) In which year was the total number of candidates the greatest?\n(b) In which year was the number of female candidates less than the number of male candidates?\n(c) Describe the trend of the average number of subjects applied by the candidates from 2015 to 2019.\n(d) Susan claims that the number of male candidates in 2020 would likely be less than $30\\,000$. Do you agree? Explain your answer. (7 marks)",
     "(a) 2015\n(b) 2018\n(c) Decreasing\n(d) Yes", "st4_q30.png"),
    (31, 362, "(a) Prove that $8x^3-y^3=(2x-y)(4x^2+2xy+y^2)$ is an identity.\n(b) Expand $(2x-y)^2(4x^2+2xy+y^2)$.\n(c) It is given that $(2x-3)^2(4x^2+6x+9)\\equiv Ax^4+Bx^3-54x+C$, where $A$, $B$ and $C$ are constants. Find the values of $A$, $B$ and $C$. (9 marks)",
     "(a) Right side $=(2x-y)(4x^2+2xy+y^2)=8x^3+4x^2y+2xy^2-4x^2y-2xy^2-y^3=8x^3-y^3=$ left side, so the equality is an identity.\n(b) $16x^4-8x^3y-2xy^3+y^4$\n(c) $A=16$, $B=-24$, $C=81$", None),
    (32, 362, "$ABCDE$ is a pentagon. It can be split into $3$ triangles as shown in the figure.\n(a) Find the sum of the interior angles of $ABCDE$.\n(b) Suppose that the sizes of the $5$ interior angles of $ABCDE$ are equal.\n(i) Write down the size of $\\angle E$.\n(ii) It is given that $\\angle ADE=\\angle DAE$. Is $BC$ parallel to $AD$? Explain your answer. (9 marks)",
     "(a) $540^\\circ$\n(b) (i) $108^\\circ$ (ii) Yes", "st4_q32.png"),
]
for qn, pg, st, an, fig in st4_open:
    cb.add(K, N, qn, pg, L, "short_answer", st, an, figure=fig)

# ==================== 13.03 STEM Project (Q1-18) ====================
N = "13.03 STEM Project"
K = "stem_project"
L = "STEM Project"

stem_open = [
    (1, 364, "A piece of rectangular paper of dimensions $24\\text{ cm} \\times 20\\text{ cm}$ has a square of side $3\\text{ cm}$ removed from each corner. If the paper is folded up, a box of height $3\\text{ cm}$ is formed.\n(a) Find the dimensions of the box.\n(b) Find the capacity of the box.",
     "(a) $18\\text{ cm} \\times 14\\text{ cm} \\times 3\\text{ cm}$\n(b) $756\\text{ cm}^3$", "stem_q01.png"),
    (2, 364, "If the capacity of a cubic box is $1\\text{ L}$, how many plastic cubes of $1\\text{ cm}^3$ are needed to just fill up the box?",
     "$1000$", "stem_q02.png"),
    (3, 365, "Refer to the above figure. A box with height $x\\text{ cm}$ is made from a paper of $24\\text{ cm} \\times 15\\text{ cm}$.\n(a) Express the length of the box in terms of $x$.\n(b) Express the width of the box in terms of $x$.\n(c) Write down a formula for the capacity $C\\text{ cm}^3$ of the box in terms of $x$.",
     "(a) $(24-2x)\\text{ cm}$\n(b) $(15-2x)\\text{ cm}$\n(c) $C=x(24-2x)(15-2x)$", "stem_q03.png"),
    (4, 365, "Referring to Q3, complete the following table.",
     "Completed table: $x=1$: length $22\\text{ cm}$, width $13\\text{ cm}$, height $1\\text{ cm}$, capacity $286\\text{ cm}^3$; $x=2$: $20\\text{ cm}$, $11\\text{ cm}$, $2\\text{ cm}$, $440\\text{ cm}^3$; $x=3$: $18\\text{ cm}$, $9\\text{ cm}$, $3\\text{ cm}$, $486\\text{ cm}^3$; $x=4$: $16\\text{ cm}$, $7\\text{ cm}$, $4\\text{ cm}$, $448\\text{ cm}^3$; $x=5$: $14\\text{ cm}$, $5\\text{ cm}$, $5\\text{ cm}$, $350\\text{ cm}^3$; $x=6$: $12\\text{ cm}$, $3\\text{ cm}$, $6\\text{ cm}$, $216\\text{ cm}^3$; $x=7$: $10\\text{ cm}$, $1\\text{ cm}$, $7\\text{ cm}$, $70\\text{ cm}^3$.", "stem_q04.png"),
    (5, 365, "Describe the change in the capacity of the box when $x$ increases.",
     "The capacity increases from $286\\text{ cm}^3$ at $x=1$ to a maximum of $486\\text{ cm}^3$ at $x=3$, and then decreases to $70\\text{ cm}^3$ at $x=7$.", None),
    (6, 366, "Consider a paper of $24\\text{ cm} \\times 15\\text{ cm}$. It is given that a box with height $3\\text{ cm}$ is formed from the paper and some blocks of $3\\text{ cm} \\times 3\\text{ cm} \\times 3\\text{ cm}$ are filled inside the box. Find the dimensions of the box.",
     "$18\\text{ cm} \\times 9\\text{ cm} \\times 3\\text{ cm}$", None),
    (7, 366, "Consider a paper of $24\\text{ cm} \\times 15\\text{ cm}$. A box with height $3\\text{ cm}$ is formed from the paper and some blocks of $3\\text{ cm} \\times 3\\text{ cm} \\times 3\\text{ cm}$ are filled inside the box. Find the maximum number of blocks that can be lined up inside the box along\n(a) its length,\n(b) its width,\n(c) its height.",
     "(a) $6$\n(b) $3$\n(c) $1$", None),
    (8, 366, "At most how many blocks of $3\\text{ cm} \\times 3\\text{ cm} \\times 3\\text{ cm}$ can be filled inside the box formed from a $24\\text{ cm} \\times 15\\text{ cm}$ paper with height $3\\text{ cm}$?",
     "$18$", None),
    (9, 366, "Refer to Q8. Can the box be just filled up?",
     "Yes", None),
    (10, 367, "Consider a paper of $24\\text{ cm} \\times 15\\text{ cm}$. It is given that a box with height $3\\text{ cm}$ is formed from the paper and some blocks of $2\\text{ cm} \\times 2\\text{ cm} \\times 2\\text{ cm}$ are filled inside the box. Find the dimensions of the box.",
     "$18\\text{ cm} \\times 9\\text{ cm} \\times 3\\text{ cm}$", None),
    (11, 367, "Consider a paper of $24\\text{ cm} \\times 15\\text{ cm}$. A box with height $3\\text{ cm}$ is formed from the paper and some blocks of $2\\text{ cm} \\times 2\\text{ cm} \\times 2\\text{ cm}$ are filled inside the box. By rounding down, estimate the maximum number of blocks that can be lined up inside the box along\n(a) its length,\n(b) its width,\n(c) its height.",
     "(a) $9$\n(b) $4$\n(c) $1$", None),
    (12, 367, "At most how many blocks of $2\\text{ cm} \\times 2\\text{ cm} \\times 2\\text{ cm}$ can be filled inside the box formed from a $24\\text{ cm} \\times 15\\text{ cm}$ paper with height $3\\text{ cm}$?",
     "$36$", None),
    (13, 367, "Refer to Q12. Find the volume of the space left in the box.",
     "$198\\text{ cm}^3$", None),
    (14, 368, "For the boxes made from a paper of $24\\text{ cm} \\times 15\\text{ cm}$, if the height of the box is an integer, what is the maximum capacity of the box and what is its height?",
     "Maximum capacity $=486\\text{ cm}^3$; height $=3\\text{ cm}$", "stem_q14.png"),
    (15, 368, "What does 'making full use of the capacity of the box' mean? Choose from 'just filled up', 'filled up with space left' and 'overfilled'.",
     "just filled up", None),
    (16, 368, "'Maximum capacity' against 'making full use of the capacity of the box': we may just fill up the box made with maximum capacity or fill it up with space left. What does this depend on?",
     "It depends on the shape and size of the items used to fill the box.", None),
    (17, 369, "Refer to the mission figures. When the length, the width and the height of the box are multiples of $2$, no space will be wasted. Can you find a value of $x$ satisfying this condition? (Yes, $x=$ ____ / No)",
     "No", "stem_q17.png"),
    (18, 369, "Refer to Q17. A box is made from a paper of $24\\text{ cm} \\times 15\\text{ cm}$ with height $x\\text{ cm}$.\n(a) If your answer is 'No' in Q17, can you find a value of $x$ such that TWO values among the length, the width and the height are multiples of $2$? Write down the possible values of $x$.\n(b) Determine the value of $x$ which can be used to make a box to hold as many blocks of $2\\text{ cm} \\times 2\\text{ cm} \\times 2\\text{ cm}$ as possible.",
     "(a) Yes; $2$, $4$, $6$\n(b) $2$", "stem_q17.png"),
]
for qn, pg, st, an, fig in stem_open:
    cb.add(K, N, qn, pg, L, "short_answer", st, an, figure=fig)

cb.save("教图 创新数学 1B · Bonus Resources (Stage Tests 3-4 & STEM Project)", update_manifest=False)
