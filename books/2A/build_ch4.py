import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2A", "ch4", "figures")
VERIFY_PREFIX = os.path.join(ROOT, "workspaces", "2A", "verify_sheets", "verify_ch4")

set_source(PDF_PATH, PAGES_3X)

os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# (qid, page_3x, [x1, y1, x2, y2], filename, desc, pad)
CROP_SPECS = [
    ("ch4_cw_06", 141, [694, 260, 910, 412], "cw4_6.png", "CW 4.6 travel graph", 10),
    ("ch4_cons_02a", 142, [170, 792, 474, 950], "cons1_q2a.png", "Cons 1 Q2(a) travel graph", 10),
    ("ch4_cons_02b", 142, [544, 792, 790, 950], "cons1_q2b.png", "Cons 1 Q2(b) travel graph", 10),
    ("ch4_ex4_1_15", 144, [690, 166, 948, 344], "ex4_1_q15.png", "Ex 4.1 Q15 travel graph", 10),
    ("ch4_ex4_1_20", 145, [212, 142, 560, 332], "ex4_1_q20.png", "Ex 4.1 Q20 travel graph", 10),
    ("ch4_cw_20", 161, [692, 452, 906, 574], "cw4_20.png", "CW 4.20 city map", 10),
    ("ch4_cw_21", 162, [718, 180, 938, 298], "cw4_21.png", "CW 4.21 theatre floor plan", 10),
    ("ch4_ex4_3_13", 164, [710, 178, 948, 326], "ex4_3_q13.png", "Ex 4.3 Q13 city map", 10),
    ("ch4_ex4_3_14", 164, [710, 344, 948, 456], "ex4_3_q14.png", "Ex 4.3 Q14 Eastern Harbour Tunnel map", 10),
    ("ch4_ex4_3_25", 165, [696, 382, 922, 522], "ex4_3_q25.png", "Ex 4.3 Q25 flat floor plan", 10),
    ("ch4_ex4_4_14", 172, [418, 90, 676, 134], "ex4_4_q14.png", "Ex 4.4 Q14 line segment AB", 10),
    ("ch4_cw_29", 176, [750, 224, 906, 308], "cw4_29.png", "CW 4.29 triangle PQR", 10),
    ("ch4_cons_16", 180, [766, 128, 922, 212], "cons6_q1.png", "Cons 6 Q1 parallelogram", 10),
    ("ch4_ex4_5_13", 182, [332, 428, 496, 490], "ex4_5_q13.png", "Ex 4.5 Q13 parallelogram ABCD", 10),
    ("ch4_cq_12", 184, [708, 708, 956, 758], "cq4_q12.png", "Chapter Quiz Q12 polyline PQRS", 10),
    ("ch4_rev4_04", 185, [224, 480, 548, 622], "rev4_q04.png", "Rev 4 Q4 travel graph", 10),
    ("ch4_rev4_11", 186, [782, 256, 946, 366], "rev4_q11.png", "Rev 4 Q11 tree scale drawing", 10),
    ("ch4_rev4_15", 186, [776, 558, 948, 706], "rev4_q15.png", "Rev 4 Q15 pie chart", 10),
    ("ch4_rev4_32", 189, [758, 70, 922, 156], "rev4_q32.png", "Rev 4 Q32 triangle ABC", 10),
    ("ch4_rev4_33", 189, [196, 276, 578, 456], "rev4_q33.png", "Rev 4 Q33 travel graph", 10),
    ("ch4_rev4_35", 189, [668, 744, 922, 830], "rev4_q35.png", "Rev 4 Q35 rectangles ABCD & PQRS", 10),
    ("ch4_rev4_38", 190, [324, 424, 514, 526], "rev4_q38.png", "Rev 4 Q38 triangle PQR", 10),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=pad, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(crop_results, VERIFY_PREFIX, per_sheet=6)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(
    4,
    "04 Rates, Ratios and Proportions",
    "ch4",
    "2A",
    book_name="教图 创新数学【教材 英文版】 2A",
    source_pdf=PDF_PATH,
)

# ==================== 04.01 Quick Drill (1) ====================
K, N = "quick_drill", "04.01 Quick Drill"
cb.add(K, N, 1, 135, "Quick Drill 1", "short_answer",
       "(a) Chris scored 10 goals in the last 5 football matches. Find the average number of goals in goals/match.\n"
       "(b) 8 kg of rice is sold at $104. Find the price of rice in $/kg.",
       "(a) 2 goals/match  (b) $13/kg", title_num="#1")

# ==================== 04.02 Test Yourself (1) ====================
K, N = "test_yourself", "04.02 Test Yourself"
cb.add(K, N, 1, 135, "Test Yourself 1", "short_answer",
       "(a) David shot 20 soldiers in 5 rounds of a computer game. Find the average number of soldiers shot in soldiers/round.\n"
       "(b) The rent of a flat for 12 months is $102 000. Find the rent in $/month.",
       "(a) 4 soldiers/round  (b) $8500/month", title_num="#1")

# ==================== 04.03 Classwork (4.1 - 4.32) ====================
K, N = "classwork", "04.03 Classwork"
cw = [
    (1, 136, "(a) The wage of the workers in a restaurant is $35/hour. Find the income of the workers after working for 6 hours.\n(b) Mary types at a speed of 45 words/minute. Find the time required (in minutes) to type 720 words.", "(a) $210  (b) 16 minutes", None),
    (2, 137, "A machine produces 273 cartons of milk in 42 minutes. Express the production rate in each of the following units.\n(a) cartons/minute\n(b) cartons/hour", "(a) 6.5 cartons/minute  (b) 390 cartons/hour", None),
    (3, 137, "Car $P$ travels 90 km in 2 hours.\n(a) Express the speed of car $P$ in each of the following units.\n(i) km/h  (ii) m/s\n(b) If car $Q$ travels 195 m in 15 seconds, which car travels faster? Explain your answer.", "(a) (i) 45 km/h  (ii) 12.5 m/s  (b) Car $Q$", None),
    (4, 138, "A factory can make 500 dolls in 40 minutes.\n(a) Find the rate of making dolls in dolls/minute.\n(b) Can the factory make 10 000 dolls in 16 hours? Explain your answer.", "(a) 12.5 dolls/minute  (b) Yes", None),
    (5, 138, "Suppose that 30 Euros (EUR) can be exchanged for 45 Canadian Dollars (CAD).\n(a) Find the exchange rate in CAD/EUR.\n(b) How many Canadian Dollars can be exchanged for EUR 400?\n(c) How many Euros can be exchanged for CAD 7500?", "(a) 1.5 CAD/EUR  (b) CAD 600  (c) EUR 5000", None),
    (6, 141, "City $A$ and city $B$ are 50 km apart. At 10:00 in the morning, a car travelled from city $A$ at a constant speed of 54 km/h for 20 minutes and then stopped at a post office on the way before reaching city $B$. The figure shows the graph for the car travelling between city $A$ and city $B$ during the period 10:00 to 11:00 in the morning.\n(a) Find the distance between city $A$ and the post office.\n(b) Find the average speed of the car during the whole journey.\n(c) After leaving the post office, the car travelled at a constant speed of 76.8 km/h towards city $B$. Find the time (in minutes) that the car stayed at the post office.", "(a) 18 km  (b) 50 km/h  (c) 15 minutes", ["cw4_6.png"]),
    (7, 147, "Simplify the following ratios.\n(a) $18 : 24$\n(b) $\\frac{2}{3} : \\frac{5}{9}$\n(c) $0.9 : 1.5$", "(a) $3 : 4$  (b) $6 : 5$  (c) $3 : 5$", None),
    (8, 148, "Simplify the following ratios.\n(a) $560\\text{ mL} : 200\\text{ mL}$\n(b) $2.8\\text{ h} : 24\\text{ min}$", "(a) $14 : 5$  (b) $7 : 1$", None),
    (9, 149, "There are 30 yellow T-shirts and 48 blue T-shirts in a shop. Find the ratios of\n(a) the number of yellow T-shirts to the number of blue T-shirts,\n(b) the number of blue T-shirts to the total number of T-shirts.", "(a) $5 : 8$  (b) $8 : 13$", None),
    (10, 149, "A drawer contains a total of 36 pairs of white socks and grey socks. The ratio of the number of pairs of white socks to the number of pairs of grey socks is $4 : 5$. Find the number of pairs of white socks and the number of pairs of grey socks.", "White socks: 16, grey socks: 20", None),
    (11, 151, "Albert's height is 0.8 times Billy's height. The ratio of Billy's height to Calvin's height is $4 : 3$. Who is the shortest? Explain your answer.", "Calvin", None),
    (12, 155, "Find the unknown in each of the following.\n(a) $12 : a = 8 : 6$\n(b) $15 : 9 = (b + 14) : 21$", "(a) 9  (b) 21", None),
    (13, 155, "Let $x$ and $y$ be non-zero numbers. Find $x : y$ in each of the following.\n(a) $\\frac{y}{12} = \\frac{x}{8}$\n(b) $6x - 15y = 0$", "(a) $2 : 3$  (b) $5 : 2$", None),
    (14, 156, "Let $x$ and $y$ be non-zero numbers.\n(a) If $\\frac{2x - y}{x + y} = \\frac{3}{4}$, find $x : y$.\n(b) If $x : y = 2 : 3$, find $(5x + 4y) : (3x + 2y)$.", "(a) $7 : 5$  (b) $11 : 6$", None),
    (15, 157, "In a seminar, the ratio of the number of men to the number of women is $3 : 5$. If 180 women are in the seminar, find the number of men.", "108", None),
    (16, 157, "Brass is made by mixing 4 portions of copper and 5 portions of zinc. If 24 kg of copper is used to make the brass, find the weight of the brass.", "54 kg", None),
    (17, 158, "The volumes of liquid $A$ and liquid $B$ are 90 mL and 150 mL respectively.\n(a) Find the ratio of the volume of liquid $A$ to the volume of liquid $B$.\n(b) Suppose that some liquid $A$ and liquid $B$ are mixed according to the ratio in (a) to form a drink. If the volume of liquid $B$ is 128 mL more than that of liquid $A$ in the drink, find the volume of liquid $B$ in the drink.", "(a) $3 : 5$  (b) 320 mL", None),
    (18, 159, "In a supermarket, each package $P$ contains 8 eggs and each package $Q$ contains 12 eggs. The ratio of the number of packages $P$ sold to the number of packages $Q$ sold is $4 : 3$. If 816 eggs are sold by the supermarket, find the number of packages $Q$ sold.", "36", None),
    (19, 161, "On a map, a distance of 4 cm represents an actual distance of 1200 m. Find the scale of the map in the form $1 : n$.", "$1 : 30\\,000$", None),
    (20, 161, "The figure shows the map of a city with a scale of $1 : 45\\,000$. The distance between two buildings on the map is 3.2 cm.\n(a) Find the actual distance between the two buildings in km.\n(b) There is another map of the city with a scale of $1 : 48\\,000$. Find the distance between the two buildings on this map in cm.", "(a) 1.44 km  (b) 3 cm", ["cw4_20.png"]),
    (21, 162, "The figure shows the floor plan of a rectangular theatre. The width of the theatre on the floor plan is 12 cm and its actual width is 60 m.\n(a) Find the scale of the floor plan in the form $1 : n$.\n(b) Find the actual area of the rectangular stage in $\\text{m}^2$.", "(a) $1 : 500$  (b) $704\\text{ m}^2$", ["cw4_21.png"]),
    (22, 167, "Simplify the following ratios.\n(a) $24 : 32 : 28$\n(b) $\\frac{5}{6} : \\frac{3}{8} : \\frac{7}{12}$", "(a) $6 : 8 : 7$  (b) $20 : 9 : 14$", None),
    (23, 167, "A carton of fruit juice of 350 mL is shared by three people in the ratio $6 : 5 : 3$ by volume. Find the volume of the largest portion.", "150 mL", None),
    (24, 168, "Let $a, b, c, x, y$ and $z$ be non-zero numbers.\n(a) If $a : b = 4 : 5$ and $b : c = 6 : 7$, find $a : b : c$.\n(b) If $x : z = 3 : 4$ and $y : z = 8 : 9$, find $x : y : z$.", "(a) $24 : 30 : 35$  (b) $27 : 32 : 36$", None),
    (25, 169, "The ratio of the price of a smart phone to the price of a desktop computer to the price of a notebook computer is $7 : 11 : 6$. If the price of the notebook computer is $7200, find the price of the smart phone and the total price of the three electronic devices.", "Price of smart phone = $8400, total price = $28 800", None),
    (26, 170, "A box contains some blue balls, green balls and red balls. The ratio of the number of blue balls to the number of red balls is $6 : 5$ and the ratio of the number of green balls to the number of red balls is $3 : 4$.\n(a) Find the ratio of the number of blue balls to the number of green balls to the number of red balls.\n(b) If the sum of the number of blue balls and the number of green balls is 78, find the total number of balls in the box.", "(a) $24 : 15 : 20$  (b) 118", None),
    (27, 174, "It is given that $y$ is directly proportional to $x$. When $x = 4$, $y = 14$.\n(a) Find the value of $y$ when $x = 2$.\n(b) Find the value of $x$ when $y = 147$.", "(a) 7  (b) 42", None),
    (28, 175, "Mangoes are sold at a constant price. 7 mangoes are sold for $90.\n(a) Find the selling price of 21 mangoes.\n(b) Find the number of mangoes that can be bought with $1080.", "(a) $270  (b) 84", None),
    (29, 176, "In the figure, $S$ is a point lying on $PR$ such that $QS \\perp PR$. The length of $QS$ is fixed. Let $PR = x\\text{ cm}$ and let $A\\text{ cm}^2$ be the area of $\\triangle PQR$. When $PR = 9\\text{ cm}$, the area of $\\triangle PQR$ is $24\\text{ cm}^2$. When $PR = 15\\text{ cm}$, find the area of $\\triangle PQR$.", "$40\\text{ cm}^2$", ["cw4_29.png"]),
    (30, 178, "It is given that $y$ is inversely proportional to $x$. When $x = 6$, $y = 16$. Find the value of $y$ when $x = 3$.", "32", None),
    (31, 179, "A carton of milk is evenly poured into $x$ cups and each cup contains $y$ mL of milk. If there are 12 cups, then each cup contains 150 mL of milk. If there are 5 cups, find the volume of milk in each cup.", "360 mL", None),
    (32, 179, "12 workers paint a wall in 10 days. It is given that all the workers have the same work efficiency. If the number of workers is decreased to 4, how many more days are required to paint the wall?", "20", None),
]
for idx, pg, stem, ans, imgs in cw:
    cb.add(K, N, idx, pg, f"Classwork 4.{idx}", "short_answer", stem, ans, figure=imgs, title_num=f"4.{idx}")

# ==================== 04.04 Concept Check (Boxes 1-6: 16 items) ====================
K, N = "concept_check", "04.04 Concept Check"
cc = [
    (1, 148, "Concept Check 1", "Determine whether the following is true or false:\n$0.5 : 20 = 1 : 40$", "True", "1 #1"),
    (2, 148, "Concept Check 1", "Determine whether the following is true or false:\n$0.5\\text{ m} : 20\\text{ cm} = 0.5 : 20 = 1 : 40$", "False", "1 #2"),
    (3, 150, "Concept Check 2", "In a chess club, the ratio of the number of boys to the number of girls is $5 : 2$. The number of boys is", "D", "2 #1"),
    (4, 150, "Concept Check 2", "In a school, the number of teachers is 0.05 times the number of students. Find the ratio of the number of teachers to the number of students.", "$1 : 20$", "2 #2"),
    (5, 154, "Concept Check 3", "Determine whether the following pair of ratios forms a proportion:\n$1 : 2$ and $5 : 10$", "Yes", "3 #1"),
    (6, 154, "Concept Check 3", "Determine whether the following pair of ratios forms a proportion:\n$10 : 6$ and $3 : 5$", "No", "3 #2"),
    (7, 154, "Concept Check 3", "Determine whether the following pair of ratios forms a proportion:\n$0.4 : 5$ and $2 : 25$", "Yes", "3 #3"),
    (8, 154, "Concept Check 3", "Determine whether the following pair of ratios forms a proportion:\n$24 : 30$ and $20 : 25$", "Yes", "3 #4"),
    (9, 156, "Concept Check 4", "Let $x$ and $y$ be non-zero numbers. Determine whether the following is true or false:\nIf $x : y = 5 : 4$, then $x = 5k$ and $y = 4k$, where $k \\ne 0$.", "True", "4 #1"),
    (10, 156, "Concept Check 4", "Let $x$ and $y$ be non-zero numbers. Determine whether the following is true or false:\nIf $x : y = 7 : 3$, then $x = 3k$ and $y = 7k$, where $k \\ne 0$.", "False", "4 #2"),
    (11, 166, "Concept Check 5", "Find $a : b : c$ if $a : b = 4 : 5$ and $b : c = 5 : 7$.", "$4 : 5 : 7$", "5 #1"),
    (12, 166, "Concept Check 5", "Find $a : b : c$ if $a : b = 3 : 7$ and $c : b = 9 : 7$.", "$3 : 7 : 9$", "5 #2"),
    (13, 166, "Concept Check 5", "Find $a : b : c$ if $b : a = 6 : 11$ and $c : b = 7 : 6$.", "$11 : 6 : 7$", "5 #3"),
    (14, 168, "Concept Check 6", "In the following, $k, x, y$ and $z$ are non-zero numbers. Fill in the blank:\nIf $\\frac{x}{5} = \\frac{y}{2} = \\frac{z}{3}$, then $x : y : z =$ _____.", "$5 : 2 : 3$", "6 #1"),
    (15, 168, "Concept Check 6", "In the following, $k, x, y$ and $z$ are non-zero numbers. Fill in the blank:\nIf $\\frac{2}{x} = \\frac{9}{y} = \\frac{4}{z}$, then $x : y : z =$ _____.", "$2 : 9 : 4$", "6 #2"),
    (16, 168, "Concept Check 6", "In the following, $k, x, y$ and $z$ are non-zero numbers. Fill in the blanks:\nIf $x : y : z = 3 : 1 : 4$, then $x = 3k, y =$ _____ and $z =$ _____.", "$y = k, z = 4k$", "6 #3"),
]
for idx, pg, sec, stem, ans, tnum in cc:
    if idx == 3:
        cb.add(K, N, idx, pg, sec, "single_choice", stem, "D",
               options=["0.4 times the number of girls.", "1.4 times the number of girls.", "1.5 times the number of girls.", "2.5 times the number of girls."],
               correct=4, title_num=tnum)
    else:
        cb.add(K, N, idx, pg, sec, "short_answer", stem, ans, title_num=tnum)

# ==================== 04.05 Discussion Corner (Box 1: 4 items) ====================
K, N = "discussion_corner", "04.05 Discussion Corner"
cb.add(K, N, 1, 142, "Discussion Corner 1", "short_answer",
       "Refer to Pack $A$ (20 batteries for $40) and Pack $B$ (4 batteries for $10). For each pack, express the rate as the price per battery (in $/battery) or batteries per dollar (in batteries/$):\n"
       "Pack $A$: (a) $_____/battery, (b) _____ battery/$\n"
       "Pack $B$: (c) $_____/battery, (d) _____ battery/$",
       "(a) $2/battery  (b) 0.5 battery/$  (c) $2.5/battery  (d) 0.4 battery/$", title_num="1 #1")
cb.add(K, N, 2, 142, "Discussion Corner 1", "short_answer",
       "Comparing the rates of packs $A$ and $B$ in $/battery, which pack is a better bargain? Explain your answer.",
       "$A$", title_num="1 #2")
cb.add(K, N, 3, 142, "Discussion Corner 1", "short_answer",
       "Comparing the rates of packs $A$ and $B$ in batteries/$, which pack is a better bargain? Explain your answer.",
       "$A$", title_num="1 #3")
cb.add(K, N, 4, 142, "Discussion Corner 1", "short_answer",
       "(a) For $/battery, the greater / smaller the value, customers get a better bargain.\n"
       "(b) For batteries/$, the greater / smaller the value, customers get a better bargain.",
       "(a) smaller  (b) greater", title_num="1 #4")

# ==================== 04.06 Consolidation (Boxes 1-6: 20 items) ====================
K, N = "consolidation", "04.06 Consolidation"
cons = [
    (1, 142, "Consolidation 1", "David is going to visit London. He wants to exchange Hong Kong Dollars (HKD) for Great British Pounds (GBP). Money exchange shop $A$ offers 10.2 HKD/GBP.\n(a) How many GBP can David exchange for HKD 1530 in exchange shop $A$?\n(b) Money exchange shop $B$ offers 0.0987 GBP/HKD. Which shop should David choose in order to exchange more GBP? Explain your answer.", "(a) GBP 150  (b) Shop $B$", None, "1 #1"),
    (2, 142, "Consolidation 1", "For each of the following, car $A$ and car $B$ travel at constant speeds. Arrange the constant speeds of the cars in ascending order.\n(a) Speed of car _____ < Speed of car _____\n(b) Speed of car _____ < Speed of car _____", "(a) Speed of car $B$ < Speed of car $A$  (b) Speed of car $A$ < Speed of car $B$", ["cons1_q2a.png", "cons1_q2b.png"], "1 #2"),
    (3, 151, "Consolidation 2", "Peter buys 6 pens for $30 while Mary buys 4 pens for $18.\n(a) Find the ratio of the number of pens bought by Peter to the number of pens bought by Mary.\n(b) Find the ratio of the amount spent by Peter to the amount spent by Mary.\n(c) Find the ratio of the price of a pen bought by Peter to the price of a pen bought by Mary.", "(a) $3 : 2$  (b) $5 : 3$  (c) $10 : 9$", None, "2 #1"),
    (4, 151, "Consolidation 2", "120 g of salt is mixed with 1 kg of water to form a saline solution.\n(a) Find the ratio of the weight of the salt to the weight of the water.\n(b) In addition, 130 g of salt is further added to the solution. Find the ratio of the weight of the salt to the weight of the new solution.", "(a) $3 : 25$  (b) $1 : 5$", None, "2 #2"),
    (5, 151, "Consolidation 2", "The ratio of Tom's age to Steven's age is $1.2 : 1$ while the ratio of Steven's age to Raymond's age is $0.8 : 1$. Who is the eldest?", "Raymond", None, "2 #3"),
    (6, 162, "Consolidation 3", "(a) If $3a : 5b = 3 : 7$, find $a : b$.\n(b) If $(a - b) : (a + b) = 3 : 7$, find $a : b$.", "(a) $5 : 7$  (b) $5 : 2$", None, "3 #1"),
    (7, 162, "Consolidation 3", "The costs of brand $X$ tea and brand $Y$ tea are in the ratio $5 : 7$. If the cost of Brand $X$ tea is $80/kg, find the cost of Brand $Y$ tea.", "$112/kg", None, "3 #2"),
    (8, 162, "Consolidation 3", "The scale of a map is $1 : 200$. If the actual perimeter of a square field is 4 m, find its area on the map in $\\text{mm}^2$.", "$25\\text{ mm}^2$", None, "3 #3"),
    (9, 170, "Consolidation 4", "Let $a, b$ and $c$ be non-zero numbers. If $a : c = 5 : 2$ and $b : c = 7 : 3$, find $a : b : c$.", "$15 : 14 : 6$", None, "4 #1"),
    (10, 170, "Consolidation 4", "It is given that $a : b : c = 6 : 5 : 2$. Let $a = 6k$, where $k \\ne 0$.\n(a) (i) Express $b$ in terms of $k$.  (ii) Express $c$ in terms of $k$.\n(b) Find $(a + 2b) : (5c - a)$.", "(a) (i) $5k$  (ii) $2k$  (b) $4 : 1$", None, "4 #2"),
    (11, 170, "Consolidation 4", "Let $a, b$ and $c$ be non-zero numbers. If $a : 2b : 3c = 3 : 8 : 21$, find $a : b : c$. [Hint: Let $a = 3k, 2b = 8k$ and $3c = 21k$.]", "$3 : 4 : 7$", None, "4 #3"),
    (12, 170, "Consolidation 4", "The ratio of the age of Eric to the age of Frankie to the age of Gary is $16 : 5 : 9$. The age of Gary is 36.\n(a) Find the age of Eric.\n(b) Find the sum of the ages of Eric, Frankie and Gary.", "(a) 64  (b) 120", None, "4 #4"),
    (13, 176, "Consolidation 5", "It is given that $x$ and $y$ are in direct proportion. Find the unknowns in each of the following.\n(a) $(x, y) = (4, 12), (8, a), (16, b), (32, c)$\n(b) $(x, y) = (2, 12), (4, e), (f, 72), (15, g)$", "(a) $a = 24, b = 48, c = 96$  (b) $e = 24, f = 12, g = 90$", None, "5 #1"),
    (14, 176, "Consolidation 5", "In a shop, the price of a water bottle is directly proportional to its capacity $y$ L. If a water bottle of capacity 9 L is sold at $54, find the selling price of a water bottle of capacity 2.5 L.", "$15", None, "5 #2"),
    (15, 176, "Consolidation 5", "The entrance fee for each visitor is fixed. If the number of visitors is increased by 5, the total entrance fee is increased by $700. Find the total entrance fee for 25 visitors.", "$3500", None, "5 #3"),
    (16, 180, "Consolidation 6", "The figure shows a parallelogram. Let $b$ cm, $h$ cm and $S\\text{ cm}^2$ be the base, the height and the area of the parallelogram respectively. Determine whether each of the following is true or false.\n(a) If $h$ is fixed, then $b$ and $S$ are in direct proportion.\n(b) If $b$ is fixed, then $h$ and $S$ are in inverse proportion.\n(c) If $S$ is fixed, then $b$ and $h$ are in direct proportion.", "(a) True  (b) False  (c) False", ["cons6_q1.png"], "6 #1"),
    (17, 180, "Consolidation 6", "It is given that $x$ and $y$ are in inverse proportion. Find the unknowns in each of the following.\n(a) $(x, y) = (2, 24), (3, a), (4, b), (6, c)$\n(b) $(x, y) = (2, 60), (3, p), (q, 30), (6, r)$", "(a) $a = 16, b = 12, c = 8$  (b) $p = 40, q = 4, r = 20$", None, "6 #2"),
    (18, 180, "Consolidation 6", "The number of hours $N$ to finish the decoration of a house is inversely proportional to the number of workers $n$. It is given that 8 workers take 245 hours to finish the decoration. If there are 14 workers, find the time required to finish the decoration.", "140 hours", None, "6 #3"),
    (19, 180, "Consolidation 6", "A straight road $AB$ is 1000 m long. A man walks along the road. The distances from him to $A$ and $B$ are $x$ m and $y$ m respectively. Hugo says: 'I think that $x$ and $y$ are in inverse proportion because $x$ increases when $y$ decreases and vice versa.' Amy says: 'I don't agree with you. The product of $x$ and $y$ is not a constant. Thus $x$ and $y$ are not in inverse proportion.' Who is correct? Explain your answer.", "Amy", None, "6 #4"),
    (20, 180, "Consolidation 6", "Some sweets are equally shared by 6 students and each of them gets 8 sweets. If there are 12 students, can the sweets be equally shared? Explain your answer.", "Yes", None, "6 #5"),
]
for idx, pg, sec, stem, ans, imgs, tnum in cons:
    cb.add(K, N, idx, pg, sec, "short_answer", stem, ans, figure=imgs, title_num=tnum)

# ==================== 04.07 Exercise 4.1 (1 - 24) ====================
K, N = "ex4_1", "04.07 Exercise 4.1"
ex4_1 = [
    (1, 143, "Find the following rate in the given unit:\nThere are 200 customers in a shop in 5 hours. (customers/hour)", "40 customers/hour", None),
    (2, 143, "Find the following rate in the given unit:\n7 boxes contain 420 cans of soup. (cans/box)", "60 cans/box", None),
    (3, 143, "Find the following rate in the given unit:\nTom types 128 words in 4 minutes. (words/minute)", "32 words/minute", None),
    (4, 143, "Find the following rate in the given unit:\nThe monthly rainfall in June is 270 mm. (mm/day)", "9 mm/day", None),
    (5, 143, "Ada's hourly wage is $35/hour. If she works for 8 hours, find her income.", "$280", None),
    (6, 143, "A truck travels at a constant speed of 43 km/h. Find the distance that the truck travels in 6 hours.", "258 km", None),
    (7, 143, "Water is poured into a container at a rate of 750 mL/min. Find the time required (in minutes) for pouring 8250 mL of water.", "11 minutes", None),
    (8, 143, "A factory produces toys at a rate of 1200 toys/day. How many days are required to produce 7200 toys?", "6 days", None),
    (9, 143, "A machine produces 70 copies of leaflets in 7 minutes. Express the rate in each of the following units.\n(a) copies/minute\n(b) copies/hour", "(a) 10 copies/minute  (b) 600 copies/hour", None),
    (10, 143, "A piece of cardboard is sold at 12 dollars for $150\\text{ cm}^2$. Express the rate in each of the following units.\n(a) dollar/$\\text{cm}^2$\n(b) $\\text{cm}^2$/dollar", "(a) $0.08\\text{ dollar/cm}^2$  (b) $12.5\\text{ cm}^2/\\text{dollar}$", None),
    (11, 143, "A car travels 54 km in 1 hour. Find its speed in m/s.", "15 m/s", None),
    (12, 143, "Tony finishes a 400-m race in 1 minute 20 seconds. Find his running speed in km/h.", "18 km/h", None),
    (13, 143, "Tom and John do a part-time job. Tom earns $200 in 4 hours and John earns $165 in 3 hours.\n(a) Find the wage of Tom in $/hour.\n(b) Who has a higher hourly wage? Explain your answer.", "(a) $50/hour  (b) John", None),
    (14, 144, "The railway system in a city carries 20 000 passengers in 4 hours. Suppose that the railway system operates 18 hours a day. Find\n(a) the hourly number of passengers that the railway system carries,\n(b) the daily number of passengers that the railway system carries.", "(a) 5000  (b) 90 000", None),
    (15, 144, "The figure shows the graph for a car travelling from a city during the period 10:00 to 10:40 in the morning.\n(a) In each of the following periods, find the speed of the car in km/h.\n(i) 10:00 to 10:15 in the morning\n(ii) 10:15 to 10:40 in the morning\n(b) Find the average speed of the car during the whole journey in km/h.", "(a) (i) 60 km/h  (ii) 48 km/h  (b) 52.5 km/h", ["ex4_1_q15.png"]),
    (16, 144, "Ken drives 50 km in 1 hour.\n(a) Find his driving speed in m/s correct to 2 decimal places.\n(b) If Frank drives 5780 m in 7 minutes, who drives faster? Explain your answer.", "(a) 13.89 m/s  (b) Ken", None),
    (17, 144, "In a supermarket, the price of 6 cans of coffee is $25.2.\n(a) Find the price of coffee in $/can.\n(b) Mr. Chan has $100. Can he buy 25 cans of coffee? Explain your answer.", "(a) $4.2/can  (b) No", None),
    (18, 144, "Suppose that 100 Renminbi (RMB) can be exchanged for 120 Hong Kong Dollars (HKD).\n(a) Find the exchange rate in HKD/RMB.\n(b) How many Hong Kong Dollars can be exchanged for RMB 500?\n(c) How much Renminbi can be exchanged for HKD 312?", "(a) 1.2 HKD/RMB  (b) HKD 600  (c) RMB 260", None),
    (19, 144, "Suppose that 200 New Zealand Dollars (NZD) can be exchanged for 1056 Hong Kong Dollars (HKD).\n(a) Find the exchange rate in HKD/NZD.\n(b) Fanny wants to order a mobile phone from the Internet. The price of the mobile phone on website $A$ is NZD 500 and that on website $B$ is HKD 2600. On which website can she buy the mobile phone at a lower price? Explain your answer.", "(a) 5.28 HKD/NZD  (b) Website $B$", None),
    (20, 145, "Town $P$ and town $Q$ are 56 km apart. Albert drove from town $P$ at a constant speed of 60 km/h for 32 minutes and stopped at Billy's home on the way before reaching town $Q$. The figure shows the graph for Albert travelling between town $P$ and town $Q$ during the period 12:00 to 13:24.\n(a) Find the distance between town $P$ and Billy's home.\n(b) Find the average speed of Albert during the whole journey in km/h.\n(c) Albert left Billy's home and drove towards town $Q$ at a constant speed, which was 20% higher than 60 km/h. How long did Albert stay at Billy's home?", "(a) 32 km  (b) 40 km/h  (c) 32 minutes", ["ex4_1_q20.png"]),
    (21, 145, "Tom types a document with a typing speed of 60 words/min in 10 minutes. Then he types another document with 800 words in 15 minutes. Find his average typing speed in words/min.", "56 words/min", None),
    (22, 145, "In a 10-km race, Peter first runs at an average speed of 12 km/h for 30 minutes. Then he runs at an average speed of 15 km/h for the rest of the race. Does he finish the race in 45 minutes? Explain your answer.", "No", None),
    (23, 145, "A brand of coffee has two types of packaging, can and carton. The volumes of each can and each carton are 500 mL and 900 mL respectively. It is given that 9 cans of coffee are sold at $63 and 4 cartons of coffee are sold at $54.\n(a) Find the price of canned coffee in $/L.\n(b) Which type of packaging is more economical? Explain your answer.", "(a) $14/L  (b) Can", None),
    (24, 145, "There are three packages for a brand of milk.\nPackage $A$: $20 for one carton of 1 L\nPackage $B$: $6.5 for one carton of 300 mL\nPackage $C$: $11 for one carton of 500 mL\n(a) Considering the price of each package in $/L, which package is the most economical? Explain your answer.\n(b) If David wants to buy 2.4 L of milk, find the least amount that he needs to pay.", "(a) Package $A$  (b) $50.5", None),
]
for idx, pg, stem, ans, imgs in ex4_1:
    cb.add(K, N, idx, pg, "Exercise 4.1", "short_answer", stem, ans, figure=imgs, title_num=f"#{idx}")

# ==================== 04.08 Exercise 4.2 (1 - 18) ====================
K, N = "ex4_2", "04.08 Exercise 4.2"
ex4_2 = [
    (1, 152, "Fill in the blanks:\n$18 : 30 = \\frac{18}{6} : \\frac{30}{(\\text{   })} = (\\text{   }) : (\\text{   })$", "$3 : 5$", None),
    (2, 152, "Fill in the blanks:\n$2 : 3 = 2 \\times 4 : 3 \\times (\\text{   }) = (\\text{   }) : (\\text{   })$", "$8 : 12$", None),
    (3, 152, "Simplify the following ratios.\n(a) $36 : 12$  (b) $51 : 85$  (c) $\\frac{7}{15} : \\frac{3}{5}$\n(d) $\\frac{1}{2} : \\frac{1}{9}$  (e) $0.78 : 0.36$  (f) $1.25 : 0.8$", "(a) $3 : 1$  (b) $3 : 5$  (c) $7 : 9$  (d) $9 : 2$  (e) $13 : 6$  (f) $25 : 16$", None),
    (4, 152, "Simplify the following ratios.\n(a) $78\\text{ m} : 143\\text{ m}$  (b) $1.6\\text{ km} : 320\\text{ m}$  (c) $1.68\\text{ kg} : 700\\text{ g}$\n(d) $200\\text{ mL} : 1.2\\text{ L}$  (e) $3.5\\text{ hours} : 90\\text{ minutes}$  (f) $630\\text{ seconds} : 30\\text{ minutes}$", "(a) $6 : 11$  (b) $5 : 1$  (c) $12 : 5$  (d) $1 : 6$  (e) $7 : 3$  (f) $7 : 20$", None),
    (5, 152, "A box contains 18 basketballs and 12 footballs. Find the ratios of\n(a) the number of basketballs to the number of footballs,\n(b) the number of basketballs to the total number of balls.", "(a) $3 : 2$  (b) $3 : 5$", None),
    (6, 152, "There are 28 men and 36 women in a factory. Find the ratios of\n(a) the number of men to the number of women,\n(b) the number of women to the total number of people.", "(a) $7 : 9$  (b) $9 : 16$", None),
    (7, 152, "A factory produces AA batteries and AAA batteries in the ratio $3 : 2$ by number. If there is a total of 120 batteries produced, find the number of AA batteries produced and the number of AAA batteries produced.", "AA batteries: 72, AAA batteries: 48", None),
    (8, 152, "In a canteen, customers order lunch set $A$ and lunch set $B$ in the ratio $7 : 8$. If 60 lunch sets are ordered in total, find the number of lunch set $A$ and the number of lunch set $B$ ordered by customers.", "Lunch set $A$: 28, lunch set $B$: 32", None),
    (9, 152, "This year, Tony is 7 years old while his father is 35 years old. Find the ratio of Tony's age to his father's age 21 years later.", "$1 : 2$", None),
    (10, 152, "In a farm, the number of pigs is larger than the number of cows by 16. If there are 28 pigs in the farm, find the ratio of the number of pigs to the total number of pigs and cows.", "$7 : 10$", None),
    (11, 153, "Tom's running speed is 8 m/s and John's running speed is 18 km/h. Find the ratio of Tom's running speed to John's running speed.", "$8 : 5$", None),
    (12, 153, "The height of a tree is 3.5 m. A lamp post is 50% taller than the tree. Find the ratio of the height of the tree to the height of the lamp post.", "$2 : 3$", None),
    (13, 153, "In a class, there are 16 boys and 20 girls originally. If 4 more girls are transferred to this class, find the ratio of the number of boys to the total number of students.", "$2 : 5$", None),
    (14, 153, "The volume of bottle $B$ is 0.8 times the volume of bottle $A$. The ratio of the volume of bottle $A$ to the volume of bottle $C$ is $8 : 7$. Which bottle has the smallest volume? Explain your answer.", "Bottle $B$", None),
    (15, 153, "The price of tea $A$ is $24/kg and the price of tea $B$ is $30/kg. A package contains tea $A$ and tea $B$ in the ratio $3 : 2$ by weight. If the package of tea weighs 3 kg, find\n(a) the weight (in kg) of tea $A$ in the package,\n(b) the price of the package per kilogram.", "(a) 1.8 kg  (b) $26.4", None),
    (16, 153, "There is a total of 140 apples and oranges. The number of apples is less than the number of oranges by 20.\n(a) Find the ratio of the number of oranges to the number of apples.\n(b) Each apple costs $4 and each orange costs $3.\n(i) Find the ratio of the income from selling all the apples to the income from selling all the oranges.\n(ii) Someone claims that if the prices of an apple and an orange are doubled, the ratio of the income from selling all the apples to the income from selling all the oranges is the same as that in (b)(i). Do you agree? Explain your answer.", "(a) $4 : 3$  (b) (i) $1 : 1$  (ii) Yes", None),
    (17, 153, "It is given that $-3a + (bx + 3)x \\equiv 5c(x^2 - 4) + 3x$, where $a, b$ and $c$ are non-zero constants. Find $a : b$.", "$4 : 3$", None),
    (18, 153, "The number of toys owned by Betty is 1.2 times that owned by Abby.\n(a) Find the ratio of the number of toys owned by Abby to the number of toys owned by Betty.\n(b) The number of toys owned by Abby is increased to $x$ times the original number and the number of toys owned by Betty is increased to $y$ times the original number. If they have the same number of toys, find $x : y$.", "(a) $5 : 6$  (b) $6 : 5$", None),
]
for idx, pg, stem, ans, imgs in ex4_2:
    cb.add(K, N, idx, pg, "Exercise 4.2", "short_answer", stem, ans, figure=imgs, title_num=f"#{idx}")

# ==================== 04.09 Exercise 4.3 (1 - 27) ====================
K, N = "ex4_3", "04.09 Exercise 4.3"
ex4_3 = [
    (1, 163, "Determine whether each of the following pairs of ratios form a proportion.\n(a) $2 : 3$ and $8 : 12$  (b) $10 : 12$ and $15 : 18$\n(c) $0.5 : 1.5$ and $0.8 : 2.6$  (d) $3k : 6k$ and $5k : 10k$, where $k \\ne 0$", "(a) Yes  (b) Yes  (c) No  (d) Yes", None),
    (2, 163, "Fill in the blanks.\n(a) $3 : 4 = 15 : (\\text{   })$\n(b) $5 : 9 = (\\text{   }) : 36$\n(c) $2 : 7 = 2k : 7(\\text{   })$\n(d) $3 : 8 = (\\text{   }) : 8k$", "(a) 20  (b) 20  (c) $k$  (d) $3k$", None),
    (3, 163, "Find the unknown in each of the following.\n(a) $x : 21 = 2 : 7$\n(b) $16 : y = 8 : 18$\n(c) $3 : 8 = z : 24$", "(a) 6  (b) 36  (c) 9", None),
    (4, 163, "Find the unknown in each of the following.\n(a) $(a + 3) : 8 = 9 : 4$\n(b) $15 : (b - 4) = 5 : 4$\n(c) $6 : 11 = 24 : (c + 5)$", "(a) 15  (b) 16  (c) 39", None),
    (5, 163, "Let $x$ and $y$ be non-zero numbers. Find $x : y$ in each of the following.\n(a) $\\frac{x}{18} = \\frac{y}{30}$\n(b) $\\frac{24}{y} = \\frac{15}{x}$\n(c) $\\frac{y}{28} = \\frac{x}{32}$", "(a) $3 : 5$  (b) $5 : 8$  (c) $8 : 7$", None),
    (6, 163, "Let $x$ and $y$ be non-zero numbers. Find $x : y$ in each of the following.\n(a) $12x - 28y = 0$\n(b) $0 = 44x - 4y$\n(c) $51y - 12x = 0$", "(a) $7 : 3$  (b) $1 : 11$  (c) $17 : 4$", None),
    (7, 163, "The ratio of the number of candies to the number of drinks is $7 : 4$. If the number of candies is 28, find the number of drinks.", "16", None),
    (8, 163, "The ratio of the number of pencils to the number of erasers is $5 : 7$. If the number of pencils is 20, find the number of erasers.", "28", None),
    (9, 163, "A cup of iced tea is made by mixing 3 portions of syrup and 7 portions of tea. If 120 mL of syrup is used, find the volume of the cup of iced tea.", "400 mL", None),
    (10, 163, "A quiz consisted of part I and part II. Peter spent the time on part I and part II in the ratio $3 : 5$. If he spent 45 minutes on part I, find the time that he spent on the quiz.", "120 minutes (or 2 hours)", None),
    (11, 164, "On a map, a distance of 5 mm represents an actual distance of 100 m. Find the scale of the map in the form $1 : n$.", "$1 : 20\\,000$", None),
    (12, 164, "The actual length of a straight road is 3 km and its length on a map is 2 cm. Find the scale of the map in the form $1 : n$.", "$1 : 150\\,000$", None),
    (13, 164, "The figure shows the map of a city with a scale of $1 : 500\\,000$. The distance between two buildings on the map is 3.6 cm.\n(a) Find the actual distance between the two buildings in km.\n(b) There is another map of the city with a scale of $1 : 400\\,000$. Find the distance between the two buildings on this map in cm.", "(a) 18 km  (b) 4.5 cm", ["ex4_3_q13.png"]),
    (14, 164, "The figure shows a map with a scale of $1 : 150\\,000$. The length of the Eastern Harbour Tunnel on this map is 1.5 cm.\n(a) Find the actual length of the Eastern Harbour Tunnel in km.\n(b) If the length of the Eastern Harbour Tunnel is 0.9 cm on another map, find the scale of this map in the form $1 : n$.", "(a) 2.25 km  (b) $1 : 250\\,000$", ["ex4_3_q14.png"]),
    (15, 164, "In a room, there are 48 chairs and 12 tables. How many more tables are needed such that the ratio of the number of tables to the number of chairs in the room is $1 : 3$?", "4", None),
    (16, 164, "There are 180 workers in a factory and 60 of them are men. After some women have left the factory, the ratio of the number of women to the number of men in the factory becomes $1 : 2$. Find the number of women who have left the factory.", "90", None),
    (17, 164, "Find the unknown in each of the following.\n(a) $(q - 3) : 3q = 1 : 6$\n(b) $(r + 3) : (r + 7) = 3 : 4$", "(a) 6  (b) 9", None),
    (18, 164, "Let $x$ and $y$ be non-zero numbers. Find $x : y$ in each of the following.\n(a) $\\frac{x + y}{x - y} = 5$\n(b) $\\frac{x - 3y}{x + 2y} = \\frac{2}{7}$", "(a) $3 : 2$  (b) $5 : 1$", None),
    (19, 164, "Let $x$ and $y$ be non-zero numbers. If $x : y = 2 : 3$, find $(3x - y) : (3x + 4y)$.", "$1 : 6$", None),
    (20, 164, "Let $a$ and $b$ be non-zero numbers. If $7a = 4b$, find $(b - a) : (b + a)$.", "$3 : 11$", None),
    (21, 164, "It is given that $x(5x + 6a) - 8b \\equiv (5x + 4b)(x - 2) + 10x$, where $a$ and $b$ are constants. Find $a : b$.", "$2 : 3$", None),
    (22, 165, "A club has 45 members and 30 of them are female members.\n(a) Find the ratio of the number of male members to the number of female members.\n(b) After recruiting some members, there are 28 more female members than male members in the club. If the ratio in (a) remains unchanged, find the number of male members in the club.", "(a) $1 : 2$  (b) 28", None),
    (23, 165, "This year, the ratio of Tony's age to his father's age is $1 : 5$. Twenty-one years later, the ratio of their ages will be $1 : 2$.\n(a) Find Tony's age this year.\n(b) Will the ratio of their ages be $2 : 3$ in the future? Explain your answer.", "(a) 7  (b) Yes", None),
    (24, 165, "In a bakery, the ratio of the weight of biscuits to the weight of cookies is $2 : 5$. The price of 100 g of biscuits is $8 and the price of 100 g of cookies is $9. If the income from selling all the biscuits and cookies is $915, find the weight of all the biscuits sold.", "3000 g (or 3 kg)", None),
    (25, 165, "The figure shows the floor plan of a flat. The length of the kitchen on the floor plan is 3 cm and its actual length is 5.4 m.\n(a) Find the scale of the floor plan in the form $1 : n$.\n(b) Find the actual area of room $A$ and the actual area of room $B$ in $\\text{m}^2$.", "(a) $1 : 180$  (b) Room $A$: $19.44\\text{ m}^2$, room $B$: $24.3\\text{ m}^2$", ["ex4_3_q25.png"]),
    (26, 165, "The numbers of stamps owned by Billy and Cathy are in the ratio $8 : 5$. Now, Cathy collects 42 more stamps such that the ratio of the numbers of stamps owned by Billy and Cathy becomes $4 : 3$. Let $x$ be the original number of stamps owned by Billy.\n(a) Express the original number of stamps owned by Cathy in terms of $x$.\n(b) Find $x$.", "(a) $\\frac{5x}{8}$  (b) 336", None),
    (27, 165, "An alloy is formed by mixing metal $A$ and metal $B$ in the ratio $a : b$ by weight. The costs of metal $A$ and metal $B$ are $100/kg and $200/kg respectively. The cost of the alloy is $140/kg.\n(a) Find $a : b$.\n(b) For each kilogram of the alloy, the weight of metal $A$ is increased by 10% while the weight of metal $B$ is decreased by $x\\%$.\n(i) Find the new weight of metal $B$ in each kg of the alloy.\n(ii) Find the value of $x$.", "(a) $3 : 2$  (b) (i) 0.34 kg  (ii) 15", None),
]
for idx, pg, stem, ans, imgs in ex4_3:
    cb.add(K, N, idx, pg, "Exercise 4.3", "short_answer", stem, ans, figure=imgs, title_num=f"#{idx}")

# ==================== 04.10 Exercise 4.4 (1 - 25) ====================
K, N = "ex4_4", "04.10 Exercise 4.4"
ex4_4 = [
    (1, 171, "Find $a : b : c$ in each of the following.\n(a) $a : b = 2 : 3$ and $b : c = 3 : 5$  (b) $a : b = 4 : 7$ and $a : c = 4 : 9$\n(c) $b : a = 5 : 6$ and $c : b = 8 : 5$  (d) $a : c = 7 : 2$ and $b : c = 5 : 2$", "(a) $2 : 3 : 5$  (b) $4 : 7 : 9$  (c) $6 : 5 : 8$  (d) $7 : 5 : 2$", None),
    (2, 171, "There are 20 apples, 15 oranges and 30 pears in a basket. Find the ratio of the number of apples to the number of oranges to the number of pears.", "$4 : 3 : 6$", None),
    (3, 171, "Let $a, b$ and $c$ be non-zero numbers such that $a : b : c = 18 : 12 : 8$. Express the following ratios in the simplest form.\n(a) $a : b$  (b) $c : a$  (c) $b : c$", "(a) $3 : 2$  (b) $4 : 9$  (c) $3 : 2$", None),
    (4, 171, "Simplify the following ratios.\n(a) $25 : 30 : 10$  (b) $24 : 32 : 56$  (c) $34 : 136 : 51$", "(a) $5 : 6 : 2$  (b) $3 : 4 : 7$  (c) $2 : 8 : 3$", None),
    (5, 171, "Simplify the following ratios.\n(a) $3 : \\frac{1}{2} : \\frac{3}{4}$  (b) $\\frac{1}{2} : \\frac{11}{12} : \\frac{2}{3}$  (c) $\\frac{2}{3} : \\frac{5}{4} : \\frac{7}{2}$", "(a) $12 : 2 : 3$  (b) $6 : 11 : 8$  (c) $8 : 15 : 42$", None),
    (6, 171, "Simplify the following ratios.\n(a) $4 : 1.2 : 0.8$  (b) $0.09 : 0.45 : 0.3$  (c) $2.5 : 1 : 0.05$", "(a) $10 : 3 : 2$  (b) $3 : 15 : 10$  (c) $50 : 20 : 1$", None),
    (7, 171, "Simplify the following ratios.\n(a) $135\\text{ g} : 0.72\\text{ kg} : 216\\text{ g}$  (b) $4.5\\text{ m}^2 : 375\\text{ cm}^2 : 6000\\text{ mm}^2$  (c) $1\\text{ m/s} : 12\\text{ km/h} : 525\\text{ m/min}$", "(a) $15 : 80 : 24$  (b) $3000 : 25 : 4$  (c) $12 : 40 : 105$", None),
    (8, 171, "In a box of 80 balls, half of them are blue, 16 of them are yellow and the rest are red. Find the ratio of the number of blue balls to the number of yellow balls to the number of red balls.", "$5 : 2 : 3$", None),
    (9, 171, "Ann, Betty and Cindy share 84 candies equally. Later, Ann gives 4 candies to Betty and then Betty gives 5 candies to Cindy. Find the ratio of the numbers of candies of Ann to Betty to Cindy.", "$8 : 9 : 11$", None),
    (10, 171, "A wire of length 2 m is cut into three parts in the ratio $3 : 6 : 7$ by length. Find the length of the longest part in cm.", "87.5 cm", None),
    (11, 171, "The numbers of books owned by Peter, Sam and Tina are in the ratio $7 : 6 : 8$. If the total number of books owned by them is 63, find the number of books owned by Sam.", "18", None),
    (12, 171, "Let $x, y$ and $z$ be non-zero numbers. If $x : y : z = 2 : 4 : 5$ and $x + y + z = 220$, find the values of $x, y$ and $z$.", "$x = 40, y = 80, z = 100$", None),
    (13, 171, "Find $x : y : z$ in each of the following.\n(a) $x : y = 2 : 5$ and $y : z = 15 : 4$  (b) $x : y = 12 : 7$ and $x : z = 8 : 1$\n(c) $x : z = 6 : 5$ and $y : z = 2 : 3$  (d) $x : y = 3 : 2$ and $z : y = 2 : 3$", "(a) $6 : 15 : 4$  (b) $24 : 14 : 3$  (c) $18 : 10 : 15$  (d) $9 : 6 : 4$", None),
    (14, 172, "$X$ and $Y$ are two points lying on $AB$. $AX : XY = 1 : 3$ and $XY : YB = 4 : 5$. If $AB = 93\\text{ cm}$, find $YB$.", "45 cm", ["ex4_4_q14.png"]),
    (15, 172, "In $\\triangle ABC$, if $\\angle A : \\angle B = 4 : 5$ and $\\angle C : \\angle A = 3 : 2$, find $\\angle A, \\angle B$ and $\\angle C$.", "$\\angle A = 48^\\circ, \\angle B = 60^\\circ, \\angle C = 72^\\circ$", None),
    (16, 172, "Find $a : b : c$ in each of the following.\n(a) $4a = 5c$ and $a : b = 4 : 7$  (b) $2a = 3c$ and $3b = 4c$  (c) $2a = 3b = 4c$\n(d) $\\frac{1}{2a} = \\frac{1}{3b} = \\frac{2}{5c}$  (e) $\\frac{1}{a} : \\frac{1}{b} = 2 : 3$ and $8c = 9b$  (f) $a = \\frac{4}{5}b$ and $\\frac{1}{a} : \\frac{1}{c} = 3 : 2$", "(a) $20 : 35 : 16$  (b) $9 : 8 : 6$  (c) $6 : 4 : 3$  (d) $15 : 10 : 12$  (e) $12 : 8 : 9$  (f) $4 : 5 : 6$", None),
    (17, 172, "It is given that $a : b : c = 4 : 7 : 6$. Let $a = 4k$, where $k \\ne 0$.\n(a) (i) Express $b$ in terms of $k$.  (ii) Express $c$ in terms of $k$.\n(b) Find $(2a + b) : (4c - a)$.", "(a) (i) $7k$  (ii) $6k$  (b) $3 : 4$", None),
    (18, 172, "Let $x, y$ and $z$ be non-zero numbers. If $x : y = 7 : 9$ and $5y = 6z$, find $(3x - z) : (y + 2z)$.", "$9 : 16$", None),
    (19, 172, "A bottle of juice is shared among Daisy, Emily and Fanny in the ratio $5 : 7 : 8$ by volume. Daisy gets 350 mL of juice. Find the volume of juice that Emily gets and the total volume of juice in the bottle originally.", "Emily: 490 mL, total volume: 1400 mL (or 1.4 L)", None),
    (20, 172, "Let $a, b$ and $c$ be non-zero numbers. If $a : b : c = 3 : 8 : 6$ and $a + c = 126$, find the values of $a, b$ and $c$.", "$a = 42, b = 112, c = 84$", None),
    (21, 172, "The ratio of the three interior angles $\\angle A, \\angle B$ and $\\angle C$ of $\\triangle ABC$ is $3 : 5 : x$. It is given that the difference between $\\angle B$ and $\\angle A$ is $24^\\circ$. Find the value of $x$.", "7", None),
    (22, 172, "The ratio of the interior angles of a quadrilateral is $3 : 4 : 5 : 6$. It is given that the sum of the interior angles of a quadrilateral is $360^\\circ$. Find the size of the largest angle.", "$120^\\circ$", None),
    (23, 172, "An alloy is made up of copper, zinc and iron. Copper and zinc are in the ratio $3 : 5$ by weight while copper and iron are in the ratio $1 : 2$ by weight.\n(a) Find the ratio of copper to zinc to iron by weight in the alloy.\n(b) If the weight of zinc is 40 g greater than that of copper in the alloy, find the weight of the alloy.", "(a) $3 : 5 : 6$  (b) 280 g", None),
    (24, 172, "In a fruit store, the numbers of mangoes, pears and melons are the same. Now, half of the mangoes, one-third of the pears and one-fourth of the melons have been sold.\n(a) Find the ratio of the numbers of mangoes to pears to melons in the fruit store now.\n(b) Mangoes, pears and melons are sold at $15, $18 and $40 each respectively. If the total income from selling all the remaining mangoes, pears and melons is $59 400, find the original number of pears.", "(a) $6 : 8 : 9$  (b) 1200", None),
    (25, 172, "Let $a, b, c$ and $d$ be non-zero numbers. If $2a = 3b = 4c = 5d$ and $a + b + c + d = 231$, find the values of $a, b, c$ and $d$.", "$a = 90, b = 60, c = 45, d = 36$", None),
]
for idx, pg, stem, ans, imgs in ex4_4:
    cb.add(K, N, idx, pg, "Exercise 4.4", "short_answer", stem, ans, figure=imgs, title_num=f"#{idx}")

# ==================== 04.11 Exercise 4.5 (1 - 18) ====================
K, N = "ex4_5", "04.11 Exercise 4.5"
ex4_5 = [
    (1, 181, "It is given that $x$ and $y$ are in direct proportion. Find the unknowns from the table:\n$(x, y) = (3, 24), (5, e), (f, 144), (25, g), (h, 264)$", "$e = 40, f = 18, g = 200, h = 33$", None),
    (2, 181, "It is given that $y$ is inversely proportional to $x$. Find the unknowns from the table:\n$(x, y) = (4, 12), (6, i), (j, 6), (12, k), (l, 1)$", "$i = 8, j = 8, k = 4, l = 48$", None),
    (3, 181, "It is given that $x$ and $y$ are in direct proportion. When $x = 18, y = 24$.\n(a) Find the value of $y$ when $x = 21$.\n(b) Find the value of $x$ when $y = 16$.", "(a) 28  (b) 12", None),
    (4, 181, "It is given that $x$ is directly proportional to $y$. When $x = 32, y = 12$.\n(a) Find the value of $x$ when $y = 27$.\n(b) Find the value of $y$ when $x = 40$.", "(a) 72  (b) 15", None),
    (5, 181, "It is given that $x$ and $y$ are in inverse proportion. When $x = 24, y = 7$.\n(a) Find the value of $x$ when $y = 12$.\n(b) Find the value of $y$ when $x = 21$.", "(a) 14  (b) 8", None),
    (6, 181, "It is given that $x$ is inversely proportional to $y$. When $x = 9, y = 40$.\n(a) Find the value of $y$ when $x = 48$.\n(b) Find the value of $x$ when $y = 14.4$.", "(a) 7.5  (b) 25", None),
    (7, 181, "The extension $x$ cm of a spring is directly proportional to its tension $T$ newtons. When the tension is 15 newtons, the extension is 3 cm.\n(a) Find the extension of the spring if the tension is 25 newtons.\n(b) Find the tension of the spring if the extension is 7 cm.", "(a) 5 cm  (b) 35 newtons", None),
    (8, 181, "The number of working days $D$ is inversely proportional to the number of workers $N$. Suppose each worker has the same work efficiency. 8 workers can finish a job in 15 days.\n(a) If the job is finished in 8 days, find the number of workers needed.\n(b) If there are 12 workers, find the number of working days needed.", "(a) 15  (b) 10", None),
    (9, 181, "It is given that the travelling speed $s$ km/h is inversely proportional to the time travelled $t$ h. A car travels at a constant speed of 50 km/h and finishes a journey in 1.5 hours. If the car travels at a constant speed of 60 km/h, find the time that the car travels for the same journey.", "1.25 hours (or 75 minutes)", None),
    (10, 182, "Water consumption $V$ L is directly proportional to the number of days $D$. A group of students consumes 20 L of water at a 4-day camp. If the camp lasts for 2 more days, find the total water consumption of the group of students.", "30 L", None),
    (11, 182, "Each 100 g of beef is sold at a constant price. 500 g of beef is sold for $140.\n(a) Find the selling price of 800 g of beef.\n(b) Find the weight of beef that can be bought with $700.", "(a) $224  (b) 2500 g (or 2.5 kg)", None),
    (12, 182, "Some bottles of water are evenly distributed to $x$ people and each of them gets $y$ bottles. If there are 9 people, then each of them gets 10 bottles of water. If each person gets 15 bottles of water, find the number of people.", "6", None),
    (13, 182, "The figure shows a parallelogram $ABCD$. The length of $BC$ is fixed. $E$ is a point lying on $BC$ such that $AE \\perp BC$. Let $AE = h\\text{ cm}$ and let $S\\text{ cm}^2$ be the area of $ABCD$. When $AE = 8\\text{ cm}$, the area of $ABCD$ is $144\\text{ cm}^2$. When the area of $ABCD$ is $90\\text{ cm}^2$, find $AE$.", "5 cm", ["ex4_5_q13.png"]),
    (14, 182, "A swimming pool is filled up with water in 30 minutes by using 4 pipes. Suppose the rate of water flow of each pipe is the same. If one more pipe is used, find the time needed to fill up the swimming pool with water.", "24 minutes", None),
    (15, 182, "A machine produces toys at a constant speed. Usually, it operates 8 hours to produce 240 toys. Due to an electricity outage, the machine operates 2 hours less than usual. Find the number of toys produced.", "180", None),
    (16, 182, "Mandy types 600 words in 15 minutes. If she types for 5 more minutes at the same typing speed, find the extra number of words typed.", "200", None),
    (17, 182, "There are some identical cubic blocks of side 3 cm. Alan uses all the blocks to construct a cuboid. Its base area and height are $90\\text{ cm}^2$ and 12 cm respectively.\n(a) If Alan uses all the blocks to construct a new cuboid of height 15 cm, find the base area of the new cuboid.\n(b) Let $x$ cm and $y$ cm be the width and the length of the base area found in (a) and $x < y$. Find all the possible ratios of $x$ to $y$.", "(a) $72\\text{ cm}^2$  (b) $1 : 2$ or $1 : 8$", None),
    (18, 182, "A truck travels from city $A$ to city $B$ at a constant speed in certain time. If the speed of the truck is increased by 25%, it will save $t$ minutes for travelling from city $A$ to city $B$. Find the percentage change in travelling time.", "$-20\\%$", None),
]
for idx, pg, stem, ans, imgs in ex4_5:
    cb.add(K, N, idx, pg, "Exercise 4.5", "short_answer", stem, ans, figure=imgs, title_num=f"#{idx}")

# ==================== 04.12 Chapter Quiz (1 - 12) ====================
K, N = "chapter_quiz", "04.12 Chapter Quiz"
cb.add(K, N, 1, 183, "Chapter Quiz", "short_answer", "Determine whether the following is true or false:\nThe following speeds are arranged in descending order: $18\\text{ m/s} > 1500\\text{ cm/s} > 700\\text{ m/min} > 8000\\text{ m/h}$", "True", title_num="#1")
cb.add(K, N, 2, 183, "Chapter Quiz", "short_answer", "Determine whether the following is true or false:\nThe perimeter and the side length of an equilateral triangle are in direct proportion.", "True", title_num="#2")
cb.add(K, N, 3, 183, "Chapter Quiz", "short_answer", "Determine whether the following is true or false:\nIn a book, the number of read pages and the number of unread pages are in inverse proportion.", "False", title_num="#3")
cb.add(K, N, 4, 183, "Chapter Quiz", "single_choice",
       "Determine whether a rate or a ratio should be used to relate the quantities in each of the following.\n(i) The length and width of a poster are 140 cm and 100 cm respectively.\n(ii) A copier can copy 10 000 pages in 2.5 hours.",
       "B", options=["(i) Rate, (ii) Ratio", "(i) Ratio, (ii) Rate", "(i) Ratio, (ii) Ratio", "(i) Rate, (ii) Rate"], correct=2, title_num="#4")
cb.add(K, N, 5, 183, "Chapter Quiz", "single_choice",
       "If $a : 15 : 27 = 8 : 5 : b$, find the values of $a$ and $b$.",
       "D", options=["$a = 8, b = 27$", "$a = 9, b = 24$", "$a = 18, b = 17$", "$a = 24, b = 9$"], correct=4, title_num="#5")
cb.add(K, N, 6, 183, "Chapter Quiz", "single_choice",
       "The scale of a map is $1 : 500$. If the length of a square field is 6 cm on the map, find the actual area of the square field.",
       "C", options=["$36\\text{ m}^2$", "$180\\text{ m}^2$", "$900\\text{ m}^2$", "$18\\,000\\text{ m}^2$"], correct=3, title_num="#6")
cb.add(K, N, 7, 183, "Chapter Quiz", "single_choice",
       "Let $x, y$ and $z$ be non-zero numbers. If $x : y = 2 : 5$ and $z : y = 7 : 3$, find $(x + y) : (y + z)$.",
       "C", options=["$7 : 10$", "$17 : 22$", "$21 : 50$", "$49 : 50$"], correct=3, title_num="#7")
cb.add(K, N, 8, 184, "Chapter Quiz", "short_answer", "Simplify the following ratios.\n(a) $900\\text{ cm} : 0.75\\text{ km}$\n(b) $28\\text{ m/s} : 126\\text{ km/h}$", "(a) $3 : 250$  (b) $4 : 5$", title_num="#8")
cb.add(K, N, 9, 184, "Chapter Quiz", "short_answer", "Let $a$ and $b$ be non-zero numbers. If $(a + 3b) : (2a - b) = 9 : 13$, find $a : b$.", "$48 : 5$", title_num="#9")
cb.add(K, N, 10, 184, "Chapter Quiz", "short_answer", "Let $x, y$ and $z$ be non-zero numbers. If $2(x + y) = 5y$ and $y : z = 3 : 5$, find $x : y : z$.", "$9 : 6 : 10$", title_num="#10")
cb.add(K, N, 11, 184, "Chapter Quiz", "short_answer", "There are two rectangular containers $A$ and $B$. Some water is poured into container $A$ and the water level is $x$ cm. Then all the water in container $A$ is poured into container $B$ and the water level is $y$ cm. Betty claims that if the base area of container $B$ is 0.8 times that of container $A$, then $y$ is 0.8 times of $x$. Do you agree? Explain your answer.", "No", title_num="#11")
cb.add(K, N, 12, 184, "Chapter Quiz", "short_answer", "In the figure, $PQ : RS = 5 : 2$ and $QR : PQ = 5 : 4$. It is given that $PQ + QR = 225\\text{ cm}$.\n(a) Find $PQ : QR : RS$.\n(b) Find $RS$.", "(a) $20 : 25 : 8$  (b) 40 cm", figure=["cq4_q12.png"], title_num="#12")

# ==================== 04.13 Revision Exercise 4 (1 - 51) ====================
K, N = "rev4", "04.13 Revision Exercise 4"
rev4_sa = [
    (1, 185, "A printer prints 1782 pages in 22 minutes. Find the time (in seconds) needed to print 567 pages.", "420 seconds", None),
    (2, 185, "Martin scored 6 goals in 4 matches and played 70 minutes in each match. Express the rate in the following units.\n(a) goals/match\n(b) seconds/goal", "(a) 1.5 goals/match  (b) 2800 seconds/goal", None),
    (3, 185, "Cathy earns $7540 working for 20 days while Daisy earns $7560 working for 15 days. It is given that Cathy and Daisy work 6.5 hours and 8 hours each day respectively.\n(a) Find the hourly wage of Cathy.\n(b) Who has a higher hourly wage? Explain your answer.", "(a) $58  (b) Daisy", None),
    (4, 185, "City $X$ and city $Y$ are 60 km apart. The figure shows the graphs for car $A$ and car $B$ travelling on the same straight road between city $X$ and city $Y$. Which car has a higher average speed during the whole journey? Explain your answer.", "Car $B$", ["rev4_q04.png"]),
    (5, 185, "Simplify the following ratios.\n(a) $750\\text{ mm}^2 : 1\\text{ cm}^2$\n(b) $72\\,000\\,000\\text{ cm}^2 : 0.04\\text{ km}^2$", "(a) $15 : 2$  (b) $9 : 50$", None),
    (6, 185, "Let $x$ and $y$ be non-zero numbers. If $x : y = 6 : 13$ and $x + y = 285$, find $x$ and $y$.", "$x = 90, y = 195$", None),
    (7, 185, "In a group of 805 students, 385 of them are boys. Find the ratio of the number of girls to the total number of students.", "$12 : 23$", None),
    (8, 185, "240 stamps are shared equally by Mary and Tom. If Mary gives 12 stamps to Tom, find the ratio of the number of stamps owned by Tom to the number of stamps owned by Mary.", "$11 : 9$", None),
    (9, 186, "Let $x$ and $y$ be non-zero numbers. Find the ratio $x : y$ in each of the following.\n(a) $0 = \\frac{x}{12} - \\frac{y}{84}$\n(b) $\\frac{15y}{8} = \\frac{25x}{6}$", "(a) $1 : 7$  (b) $9 : 20$", None),
    (10, 186, "In a theatre, the number of adults is 15 more than the number of children. If the ratio of the numbers of adults to children is $13 : 8$, find the number of children.", "24", None),
    (11, 186, "The figure shows a scale drawing of a tree with scale $1 : 250$. If the height of the tree in the figure is 5.8 cm, find the actual height of the tree in m.", "14.5 m", ["rev4_q11.png"]),
    (12, 186, "The ratio of the length of a garden to its width is $16 : 9$. If the width of the garden is 42 m, find the area of the garden.", "$3136\\text{ m}^2$", None),
    (13, 186, "Let $a$ and $b$ be non-zero numbers. If $5 : 3a : (b + 4) = 20 : 84 : 40$, find the values of $a$ and $b$.", "$a = 7, b = 6$", None),
    (14, 186, "Let $x, y$ and $z$ be non-zero numbers. If $x : y : z = 8 : 10 : 17$ and $z - y = 84$, find the value of $x + z$.", "300", None),
    (15, 186, "The pie chart shows the survey result of some people's opinions for a new policy. If $a : b : c = 4 : 3 : 5$, find $a$.", "120", ["rev4_q15.png"]),
    (16, 186, "In a triangle $ABC$, $\\angle A : \\angle B : \\angle C = 23 : 12 : 10$. Find the smallest interior angle of $\\triangle ABC$.", "$40^\\circ$", None),
    (17, 186, "It is given that $x$ and $y$ are in direct proportion. When $x = 60, y = 9$. Find the value of $x$ when $y = 15$.", "100", None),
    (18, 186, "It is given that $x$ and $y$ are in inverse proportion. When $x = 35, y = 12$. Find the value of $y$ when $x = 21$.", "20", None),
    (19, 187, "It is given that the perimeter and the area of a square are $p$ cm and $S\\text{ cm}^2$ respectively.\n(a) Complete the table: $(p, S) = (8, \\_\\_), (12, 9), (\\_\\_, 256)$.\n(b) Peter claims that the perimeter and the area of the square are in direct proportion. Do you agree? Explain your answer.", "(a) $S = 4, p = 64$  (b) No", None),
    (20, 187, "Consider triangles of the same area but different bases and heights.\n(a) Complete the table: $(\\text{Base (cm)}, \\text{Height (cm)}) = (15, \\_\\_), (21, 190), (\\_\\_, 114)$.\n(b) Are the base and the height in inverse proportion? Explain your answer.\n(c) If the base is increased by 25%, find the percentage change in the height.", "(a) Height = 266, Base = 35  (b) Yes  (c) $-20\\%$", None),
    (21, 187, "Machine $A$ produces 480 boxes in 8 hours and 10% of them are defective. Machine $B$ produces 750 boxes in 6 hours and 4% of them are defective. Which machine has a higher rate in producing defective boxes? Explain your answer.", "Machine $A$", None),
    (22, 187, "Orange juice and apple juice are mixed in the ratio $m : n$ by volume to form a mixture. If the cost of orange juice is $15/L and the cost of apple juice is $12/L, find the cost (in $/L) of the mixture in terms of $m$ and $n$.", "$\\$\\frac{15m + 12n}{m + n}/\\text{L}$", None),
    (23, 187, "5 kg of red beans and 4 kg of green beans are mixed so that the cost of the mixture is $10/kg. If the cost of red beans is $12/kg, find the cost of green beans in $/kg.", "$7.5/kg", None),
    (24, 187, "Danny exchanges 420 Great British Pounds (GBP) for 4305 Hong Kong Dollars (HKD) and exchanges 3580 Hong Kong Dollars for 400 Euros (EUR).\n(a) Find the following exchange rates.\n(i) HKD/EUR  (ii) HKD/GBP\n(b) If Danny has GBP 1000, can he exchange it for EUR 1150? Explain your answer.", "(a) (i) 8.95 HKD/EUR  (ii) 10.25 HKD/GBP  (b) No", None),
    (25, 187, "The numbers of $1 coins, $2 coins and $5 coins owned by Jason are 30, 15 and 24 respectively.\n(a) Find the ratio of the numbers of $1 coins to $2 coins to $5 coins.\n(b) Find the ratio of the values of all the $1 coins to all the $2 coins to all the $5 coins.\n(c) Jason exchanges half of his $1 coins for $5 coins. Find the new ratio of the numbers of $1 coins to $2 coins to $5 coins.", "(a) $10 : 5 : 8$  (b) $1 : 1 : 4$  (c) $5 : 5 : 9$", None),
    (26, 188, "Ivan's car travelled 24 km in 12 minutes, Jack's car travelled 2000 m in 90 seconds and Ken's car travelled 70 km in 0.7 hour.\n(a) Find the ratio of the speeds of Ivan's car to Jack's car to Ken's car.\n(b) Ivan, Jack and Ken travelled the same distance in $x, y$ and $z$ minutes respectively. If their speeds remained unchanged, find $x : y : z$.", "(a) $6 : 4 : 5$  (b) $10 : 15 : 12$", None),
    (27, 188, "Last weekend, 900 people visited park $A$ and 400 people visited park $B$. This weekend, 600 more people visited both parks. It is given that the ratio of males to females visiting park $A$ is $3 : 2$ and the ratio of males to females visiting park $B$ is $7 : 3$ this weekend.\n(a) Find the ratio of the numbers of people visiting park $A$ to park $B$ this weekend.\n(b) Find the total number of males visiting parks $A$ and $B$ this weekend.", "(a) $3 : 2$  (b) 1600", None),
    (28, 188, "John took a photo of the scenery of a mountain. A length of 4 cm on the photo represents an actual distance of 1 km. Susan uses the photo to sketch a drawing of the mountain with scale $1 : n$. It is given that the width of the drawing is twice the width of the photo.\n(a) Find the value of $n$.\n(b) If the actual height of the mountain is 2500 m, find the height (in cm) of the mountain in the drawing.", "(a) 12 500  (b) 20 cm", None),
    (29, 188, "In a football league, every team has to play 48 matches in a season. Each team gets 3 marks for a win, 2 marks for a draw and 0 mark for a loss. It is given that the numbers of wins, draws and losses of a team now in this season are in the ratio $6 : 2 : 3$. If the team has 66 marks now, find the remaining number of matches of the team in this season.", "15", None),
    (30, 188, "Solution $A$ is made by mixing alcohol and water in the ratio $16 : 9$ by volume while solution $B$ is made by mixing alcohol and water in the ratio $2 : 3$ by volume. If solution $A$ and solution $B$ are mixed in the ratio $1 : 1$ by volume to form solution $C$, find the ratio of the volumes of alcohol to water in solution $C$.", "$13 : 12$", None),
    (31, 188, "Ann, Betty and Cathy start walking around a circular field at the same time. Ann, Betty and Cathy take 10 minutes, 12 minutes and 15 minutes to complete each lap on average respectively. After a certain period of time, they return to the starting point at the same time and have just completed a total of 30 laps.\n(a) Find the numbers of laps completed by Ann, Betty and Cathy respectively.\n(b) How many minutes did they walk?\n(c) Find the ratio of the average walking speeds of Ann to Betty to Cathy.", "(a) Ann: 12, Betty: 10, Cathy: 8  (b) 120 minutes  (c) $6 : 5 : 4$", None),
    (32, 189, "In the figure, $AEC$ and $BDC$ are straight lines. $DE \\perp AC$, $AE : CE = 1 : 1$ and $BD : CD = 1 : 2$.\n(a) Find the ratio of the area of $\\triangle ADE$ to the area of $\\triangle CDE$.\n(b) Find the ratio of the area of $\\triangle ABD$ to the area of $\\triangle ACD$.\n(c) Find the ratio of the area of $\\triangle ABD$ to the area of $\\triangle CDE$.", "(a) $1 : 1$  (b) $1 : 2$  (c) $1 : 1$", ["rev4_q32.png"]),
    (33, 189, "City $X$ and city $Y$ are 37 km apart. The figure shows the graphs for Carmen and Denise cycling on the same straight road between city $X$ and city $Y$ during the period 2:00 to 5:00 in the afternoon. Carmen cycles at a constant speed. Denise stops cycling during the period 3:56 to 4:32 in the afternoon.\n(a) How long does Denise cycle during the period 2:00 to 5:00 in the afternoon?\n(b) How far from city $Y$ do Carmen and Denise meet?\n(c) Who has a higher average speed during the period 2:00 to 5:00 in the afternoon? Explain your answer.", "(a) 144 minutes  (b) 22.5 km  (c) Denise", ["rev4_q33.png"]),
    (34, 189, "Mr. Chan uses a sum of money to hire a housekeeper to work 8 hours a day. The sum of money can be used to hire Nancy for $x$ days or hire Rachel for $y$ days.\n(a) Find the ratio of the hourly wages of Nancy to Rachel in terms of $x$ and $y$.\n(b) Now, Mr. Chan uses the sum of money to hire both Nancy and Rachel to work together for $t$ days. Express $t$ in terms of $x$ and $y$.", "(a) $y : x$  (b) $\\frac{xy}{x + y}$", None),
    (35, 189, "In the figure, $ABCD$ and $PQRS$ are two rectangles. The ratio of the perimeters of $ABCD$ to $PQRS$ is $8 : 9$. If $AB : BC = 1 : 2$ and $PQ : QR = 4 : 5$, find the ratio of the areas of $ABCD$ to $PQRS$.", "$32 : 45$", ["rev4_q35.png"]),
]
for idx, pg, stem, ans, imgs in rev4_sa:
    cb.add(K, N, idx, pg, "Revision Exercise 4", "short_answer", stem, ans, figure=imgs, title_num=f"#{idx}")

rev4_mc = [
    (36, 190, "Mrs. Yeung bought 0.2 kg of candies with $10. Find the price of candies per kg.", ["$50", "$9.8", "$2", "$0.02"], 1, None),
    (37, 190, "Vincent runs at a speed of 4 m/s for 45 minutes and then at 2.5 m/s for 30 minutes. His average speed during the whole journey is", ["3.1 m/s.", "3.25 m/s.", "3.4 m/s.", "3.92 m/s."], 3, None),
    (38, 190, "The figure shows a triangle $PQR$. $S$ is a point lying on $PR$ such that $PS : RS = a : b$. Find the ratio of the area of $\\triangle PQS$ to the area of $\\triangle QRS$.", ["$a^2 : b^2$", "$a : b$", "$b : a$", "$1 : 1$"], 2, ["rev4_q38.png"]),
    (39, 190, "If $a$ is 25% less than 250 and $b$ is 25% greater than 250, then $a : b =$", ["$5 : 3$.", "$3 : 5$.", "$3 : 4$.", "$1 : 1$."], 2, None),
    (40, 190, "Let $a$ and $b$ be non-zero numbers. If $a : b = 8 : 9$, find $\\left(\\frac{1}{a} + b\\right) : \\left(\\frac{1}{b} + a\\right)$.", ["$1 : 1$", "$8 : 9$", "$9 : 8$", "$64 : 81$"], 3, None),
    (41, 190, "The scale of a map is $1 : 9000$. If the actual side length of a square field is 180 m, its area on the map is", ["$2\\text{ cm}^2$.", "$4\\text{ cm}^2$.", "$50\\text{ cm}^2$.", "$2500\\text{ cm}^2$."], 2, None),
    (42, 190, "If Ken, John and Peter finish running 1200 m in 5 minutes, 6 minutes and 8 minutes respectively, then the ratio of Ken's running speed to John's to Peter's is", ["$5 : 6 : 8$.", "$8 : 6 : 5$.", "$24 : 20 : 15$.", "$64 : 36 : 25$."], 3, None),
    (43, 190, "Let $x, y$ and $z$ be non-zero numbers. If $x : y : z = 8 : 21 : 16$ and $x - y + z = 51$, then $y =$", ["17.", "136.", "272.", "357."], 4, None),
    (44, 190, "Let $a, b, c$ and $d$ be non-zero numbers. If $\\frac{a}{b} = \\frac{c}{d}$, which of the following must be true?\nI. $a : c = b : d$\nII. $a : b = c : d$\nIII. $\\frac{1}{a} : \\frac{1}{b} = \\frac{1}{c} : \\frac{1}{d}$", ["I and II only", "I and III only", "II and III only", "I, II and III"], 4, None),
    (45, 190, "Which of the following are true?\nI. The speed and the time needed for travelling a fixed distance are in inverse proportion.\nII. The side length and the area of a square are in direct proportion.\nIII. The perimeter and the side length of a rhombus are in direct proportion.", ["I and II only", "I and III only", "II and III only", "I, II and III"], 2, None),
]
for idx, pg, stem, choices, corr, imgs in rev4_mc:
    cb.add(K, N, idx, pg, "Revision Exercise 4", "single_choice", stem, "ABCD"[corr - 1],
           options=choices, correct=corr, figure=imgs, title_num=f"#{idx}")

cb.add(K, N, 46, 191, "Revision Exercise 4", "short_answer",
       "The ratio of the weight of an apple to that of an orange is $4 : 5$. The total weight of 15 apples and 10 oranges is 6.6 kg. Find the weight of an orange.",
       "0.3 kg", title_num="#46")
cb.add(K, N, 47, 191, "Revision Exercise 4", "short_answer",
       "In a box, the ratio of the number of red balls to the number of blue balls is $3 : 8$. If 36 more red balls and 11 more blue balls are put into the box, then the number of red balls and the number of blue balls are the same. Find the original number of red balls in the box.",
       "15", title_num="#47")
cb.add(K, N, 48, 191, "Revision Exercise 4", "short_answer",
       "A plane flies from airport $R$ to airport $S$ at an average speed of 750 km/h and then the plane flies from airport $S$ to airport $T$ at an average speed of 900 km/h. It is given that the plane flies 2010 km in 150 minutes for the whole journey. How long does the plane take to fly from airport $S$ to airport $T$?",
       "54 minutes", title_num="#48")
cb.add(K, N, 49, 191, "Revision Exercise 4", "single_choice",
       "If $x$ and $y$ are non-zero numbers such that $(2x + 3y) : (5y - 6x) = 4 : 5$, then $x : y =$",
       "B", options=["$4 : 5$.", "$5 : 34$.", "$10 : 39$.", "$13 : 38$."], correct=2, title_num="#49")
cb.add(K, N, 50, 191, "Revision Exercise 4", "single_choice",
       "Exam Practice (Refer to HKDSE 2018 Paper 2 Q10).",
       "B", options=["A", "B", "C", "D"], correct=2, title_num="#50")
cb.add(K, N, 51, 191, "Revision Exercise 4", "single_choice",
       "Exam Practice (Refer to HKDSE 2014 Paper 2 Q12).",
       "D", options=["A", "B", "C", "D"], correct=4, title_num="#51")

# ==================== 04.14 Investigation Task (1 - 4) ====================
K, N = "investigation_task", "04.14 Investigation Task"
cb.add(K, N, 1, 192, "Investigation Task", "short_answer",
       "When the distance from the Sun increases, the orbital period of a planet (increases / decreases).",
       "Increases", title_num="#1")
cb.add(K, N, 2, 192, "Investigation Task", "short_answer",
       "Complete the table for $R^2, R^3, R^4, T^2, T^3, T^4$ of Venus ($R=0.72, T=0.615$), Earth ($R=1.00, T=1.00$), Mars ($R=1.52, T=1.88$) and Jupiter ($R=5.20, T=11.86$), correct to 2 decimal places.",
       "Venus: (0.52, 0.37, 0.27, 0.38, 0.23, 0.14); Earth: (1.00, 1.00, 1.00, 1.00, 1.00, 1.00); Mars: (2.31, 3.51, 5.34, 3.53, 6.64, 12.49); Jupiter: (27.04, 140.61, 731.16, 140.66, 1668.22, 19 785.12)",
       title_num="#2")
cb.add(K, N, 3, 192, "Investigation Task", "short_answer",
       "Fill in the blanks:\nThe values in the column of $R^\\square$ and the values in the column of $T^\\square$ are nearly equal. That is, $R^\\square : T^\\square \\approx 1 : 1$.",
       "3, 2, 3, 2", title_num="#3")
cb.add(K, N, 4, 192, "Investigation Task", "short_answer",
       "Verify the result in Q3 is applicable to other planets in the solar system by completing the table for $R^3 : T^2$ (correct to 3 decimal places): Mercury ($R=0.387, T=0.241$), Saturn ($R=9.54, T=29.46$), Uranus ($R=19.22, T=84.01$), Neptune ($R=30.06, T=164.79$).",
       "Mercury: $0.998 : 1$; Saturn: $1.000 : 1$; Uranus: $1.006 : 1$; Neptune: $1.000 : 1$",
       title_num="#4")

cb.save("2A Ch4 Rates, Ratios and Proportions", update_manifest=False)
