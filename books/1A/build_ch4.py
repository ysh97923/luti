import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

FIG_DIR = r"D:\work\agent\录题\workspaces\1A\ch4\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

CROP_SPECS = [
    ("ch4_cc4_01", 192, [180, 594, 632, 658], "cc4_4_q1.png", "Concept Check 4 #1 postcard flow diagram"),
    ("ch4_dc_01", 185, [92, 166, 515, 286], "dc4_1_q1.png", "Discussion Corner 1 #1 Method 1 & Method 2"),
    ("ch4_cons_07", 180, [142, 585, 565, 802], "cons4_1_q7.png", "Consolidation 1 #7 Sam and Amy work"),
    ("ch4_cons_17", 189, [110, 354, 576, 540], "cons4_3_q5.png", "Consolidation 3 #5 Sam and Amy work"),
    ("ch4_cons_18", 189, [228, 634, 536, 910], "cons4_3_q6.png", "Consolidation 3 #6 Betty work"),
    ("ch4_cons_19", 197, [192, 194, 570, 252], "cons4_4_q1.png", "Consolidation 4 #1 bat and baseball = $1.10"),
    ("ch4_ex4_4_01", 198, [706, 148, 912, 224], "ex4_4_q01.png", "Ex 4.4 Q1 rectangle 24 cm x w cm"),
    ("ch4_ex4_4_17", 199, [675, 452, 836, 546], "ex4_4_q17.png", "Ex 4.4 Q17 trapezium"),
    ("ch4_ex4_4_19", 199, [262, 686, 505, 745], "ex4_4_q19.png", "Ex 4.4 Q19 Car C and Car D 900 km"),
    ("ch4_rev4_58", 207, [158, 772, 568, 896], "rev4_q58.png", "Rev Ex 4 Q58 equilateral triangle cut into 9", [[120, 892, 370, 912]]),
    ("ch4_inv_01", 208, [148, 262, 895, 394], "inv4_q1.png", "Investigation Task #1 Tarsia match the edges example"),
    ("ch4_inv_02", 208, [596, 704, 952, 956], "inv4_q2.png", "Investigation Task #2 Tarsia make it diagram", [[592, 704, 608, 810]]),
]

crop_results = []
tight_warnings = []
for spec in CROP_SPECS:
    qid, pg, box, fname, desc = spec[:5]
    er = spec[5] if len(spec) > 5 else None
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=24, color_thresh=18, erase_rects=er)
    crop_results.append({"id": qid, "stem": desc, "info": info})
    if min(info["ink_margins"]) < 4:
        tight_warnings.append((qid, fname, pg, box, info["ink_margins"]))

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1A\verify_sheets\verify_ch4",
    per_sheet=6,
)
print(f"Generated {len(crop_results)} Ch4 crops and {len(sheets)} sheets.")
if tight_warnings:
    print("EDGE_CLIP_RISK:", tight_warnings)
else:
    print("ZERO EDGE_CLIP_RISK in Ch4!")

cb = ChapterBuilder(4, "04 Chapter 4 Linear Equations in One Unknown", "ch4", "1A")

# ==================== 04.01 Quick Drill (1 - 3) ====================
N = "04.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 177, "Quick Drill", "short_answer",
       "[Quick Drill 1] Solve the following equations.\n(a) $6 = x - 4$\n(b) $5x = -20$",
       "(a) $10$\n(b) $-4$")
cb.add(K, N, 2, 178, "Quick Drill", "short_answer",
       "[Quick Drill 2] Solve the following equations.\n(a) $x - 5 = -2$\n(b) $-18 = 6x$",
       "(a) $3$\n(b) $-3$")
cb.add(K, N, 3, 182, "Quick Drill", "short_answer",
       "[Quick Drill 3] Solve the following equations.\n(a) $-x + 6x = 15$\n(b) $3x - 9x = -24$",
       "(a) $3$\n(b) $4$")

# ==================== 04.02 Test Yourself (1 - 3) ====================
N = "04.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 177, "Test Yourself", "short_answer",
       "[Test Yourself 1] Solve the following equations.\n(a) $10 = 8 + x$\n(b) $\\frac{x}{3} = -6$",
       "(a) $2$\n(b) $-18$")
cb.add(K, N, 2, 178, "Test Yourself", "short_answer",
       "[Test Yourself 2] Solve the following equations.\n(a) $3 + x = 19$\n(b) $-3 = -\\frac{x}{5}$",
       "(a) $16$\n(b) $15$")
cb.add(K, N, 3, 182, "Test Yourself", "short_answer",
       "[Test Yourself 3] Solve the following equations.\n(a) $8x - 4x = -12$\n(b) $-2x - 3x = 30$",
       "(a) $-3$\n(b) $-6$")

# ==================== 04.03 Classwork (4.1 - 4.14) ====================
N = "04.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 177, "Classwork", "short_answer",
       "[Classwork 4.1] Solve the following equations.\n(a) $5 - 4x = 13$\n(b) $\\frac{3(y + 2)}{4} = -3$",
       "(a) $-2$\n(b) $-6$", title_num="#4.1")
cb.add(K, N, 2, 179, "Classwork", "short_answer",
       "[Classwork 4.2] Solve the following equations.\n(a) $2 - 5x = 17$\n(b) $4(x - 5) = -8$",
       "(a) $-3$\n(b) $3$", title_num="#4.2")
cb.add(K, N, 3, 179, "Classwork", "short_answer",
       "[Classwork 4.3] Solve the following equations.\n(a) $\\frac{3}{5}(1 - 7x) = -12$\n(b) $-9 = 9 - 3(x - 2)$",
       "(a) $3$\n(b) $8$", title_num="#4.3")
cb.add(K, N, 4, 183, "Classwork", "short_answer",
       "[Classwork 4.4] Solve the following equations.\n(a) $-2x = 30 + 3x$\n(b) $13h + 5 = 2h + 16$",
       "(a) $-6$\n(b) $1$", title_num="#4.4")
cb.add(K, N, 5, 184, "Classwork", "short_answer",
       "[Classwork 4.5] Solve the following equations.\n(a) $6(5 - x) = 4x$\n(b) $y - 4(y + 2) = -20$",
       "(a) $3$\n(b) $4$", title_num="#4.5")
cb.add(K, N, 6, 184, "Classwork", "short_answer",
       "[Classwork 4.6] Solve the following equations.\n(a) $2(5 + 2x) + x = -3(x + 2)$\n(b) $5 - [2x - (6x + 7)] = 8$",
       "(a) $-2$\n(b) $-1$", title_num="#4.6")
cb.add(K, N, 7, 187, "Classwork", "short_answer",
       "[Classwork 4.7] Solve the following equations.\n(a) $\\frac{x}{7} - \\frac{x}{5} = 4$\n(b) $\\frac{2x}{5} = \\frac{1}{2} - x$",
       "(a) $-70$\n(b) $\\frac{5}{14}$", title_num="#4.7")
cb.add(K, N, 8, 188, "Classwork", "short_answer",
       "[Classwork 4.8] Solve the equation $\\frac{5x + 3}{3} + \\frac{2 - 3x}{5} = 2$.",
       "$\\frac{9}{16}$", title_num="#4.8")
cb.add(K, N, 9, 188, "Classwork", "short_answer",
       "[Classwork 4.9] Solve the equation $\\frac{6 - 5x}{9} = \\frac{8 - 2x}{6}$.",
       "$-3$", title_num="#4.9")
cb.add(K, N, 10, 193, "Classwork", "short_answer",
       "[Classwork 4.10] A pack of chocolate weighs $50\\text{ g}$ and a pack of sweets weighs $80\\text{ g}$. The total weight of several packs of chocolate and $7$ packs of sweets is $860\\text{ g}$. Find the number of packs of chocolate.",
       "$6$", title_num="#4.10")
cb.add(K, N, 11, 193, "Classwork", "short_answer",
       "[Classwork 4.11] The sum of two consecutive odd numbers is $72$. Find the two numbers.",
       "$35, 37$", title_num="#4.11")
cb.add(K, N, 12, 194, "Classwork", "short_answer",
       "[Classwork 4.12] In a concert, the prices for each ticket in zone $A$ and zone $B$ are $\\$500$ and $\\$800$ respectively. There are totally $600$ seats in the two zones. The total income from selling all tickets in the two zones is $\\$366\\,000$. Find the numbers of seats in zone $A$ and zone $B$.",
       "Zone $A$: $380$, zone $B$: $220$", title_num="#4.12")
cb.add(K, N, 13, 195, "Classwork", "short_answer",
       "[Classwork 4.13] Mary's age is double Jenny's age now. $6$ years ago, Mary's age was $5$ times Jenny's age. What is Jenny's age now?",
       "$8$", title_num="#4.13")
cb.add(K, N, 14, 196, "Classwork", "short_answer",
       "[Classwork 4.14] Richard rode a bike from a post office to a supermarket at a speed of $5\\text{ m/s}$. Then he rode from the supermarket to his home at a speed of $6\\text{ m/s}$. It is known that the distance from the supermarket to his home is $80\\text{ m}$ longer than that from the post office to the supermarket. If the times taken for the two journeys are the same, find\n(a) the distance between the post office and the supermarket,\n(b) the total distance travelled by Richard.",
       "(a) $400\\text{ m}$\n(b) $880\\text{ m}$", title_num="#4.14")

# ==================== 04.04 Concept Check (1 - 21) ====================
N = "04.04 Concept Check"
K = "concept_check"
# CC1 (p.175)
cb.add(K, N, 1, 175, "Concept Check", "short_answer",
       "[CC1 #1] Determine whether each of the following is an equation.\n(a) $5x - 3 = 0$\n(b) $2x - 3$\n(c) $3 + 4 = x + 5$\n(d) $x + y = 4$",
       "(a) Yes\n(b) No\n(c) Yes\n(d) Yes")
cb.add(K, N, 2, 175, "Concept Check", "single_choice",
       "[CC1 #2] Which of the following is a solution of $3x + 4 = 4$?", "D",
       options=["$3$", "$2$", "$1$", "$0$"], correct=4)
cb.add(K, N, 3, 175, "Concept Check", "single_choice",
       "[CC1 #3] Which of the following is a solution of $3 + x = 8$?", "C",
       options=["$0$", "$3$", "$5$", "$7$"], correct=3)
cb.add(K, N, 4, 175, "Concept Check", "single_choice",
       "[CC1 #4] Which of the following is a solution of $5x + 6 = 1$?", "B",
       options=["$-2$", "$-1$", "$2$", "$3$"], correct=2)

# CC2 (p.183)
cb.add(K, N, 5, 183, "Concept Check", "short_answer", "[CC2 #1] Expand the expression $3(1 + 4x)$.", "$3 + 12x$")
cb.add(K, N, 6, 183, "Concept Check", "short_answer", "[CC2 #2] Expand the expression $8(3x + 2)$.", "$24x + 16$")
cb.add(K, N, 7, 183, "Concept Check", "short_answer", "[CC2 #3] Expand the expression $5(4x - 3)$.", "$20x - 15$")
cb.add(K, N, 8, 183, "Concept Check", "short_answer", "[CC2 #4] Expand the expression $-(x - 3)$.", "$-x + 3$")
cb.add(K, N, 9, 183, "Concept Check", "short_answer", "[CC2 #5] Expand the expression $-4(2x - 1)$.", "$-8x + 4$")
cb.add(K, N, 10, 183, "Concept Check", "short_answer", "[CC2 #6] Expand the expression $-3(-2x - 5)$.", "$6x + 15$")

# CC3 (p.187)
cb.add(K, N, 11, 187, "Concept Check", "short_answer", "[CC3 #1] Find the L.C.M. of $3$ and $7$.", "$21$")
cb.add(K, N, 12, 187, "Concept Check", "short_answer", "[CC3 #2] Find the L.C.M. of $9$ and $14$.", "$126$")
cb.add(K, N, 13, 187, "Concept Check", "short_answer", "[CC3 #3] Find the L.C.M. of $10$ and $15$.", "$30$")
cb.add(K, N, 14, 187, "Concept Check", "short_answer", "[CC3 #4] Find the L.C.M. of $18$ and $8$.", "$72$")

# CC4 (p.192)
CC4_INTRO = "Andy had some postcards. After he mailed $8$ postcards, $15$ postcards were left. Find the original number of postcards that he had."
cb.add(K, N, 15, 192, "Concept Check", "short_answer",
       f"[CC4 #1] {CC4_INTRO}\nThe number of postcards *increased / decreased* by ____.",
       "decreased, $8$", figure="cc4_4_q1.png")
cb.add(K, N, 16, 192, "Concept Check", "short_answer",
       f"[CC4 #2] {CC4_INTRO}\nLet $x$ be the ____.",
       "original number of postcards")
cb.add(K, N, 17, 192, "Concept Check", "short_answer",
       f"[CC4 #3] {CC4_INTRO}\nSet up an equation: ____.",
       "$x - 8 = 15$")
cb.add(K, N, 18, 192, "Concept Check", "short_answer",
       f"[CC4 #4] {CC4_INTRO}\nSolve the equation and check the solution:\nChecking: L.H.S. $= \\text{{____}} = \\text{{____}} =$ R.H.S.",
       "$x - 8 = 15, x = 23$; $23 - 8, 15$")
cb.add(K, N, 19, 192, "Concept Check", "short_answer",
       f"[CC4 #5] {CC4_INTRO}\n$\\therefore$ The original number of postcards was ____.",
       "$23$")

# CC5 (p.194)
cb.add(K, N, 20, 194, "Concept Check", "short_answer",
       "[CC5 #1] Referring to Example 4.11 (the sum of two consecutive integers is $95$), let $x$ be the larger integer.\nThen the smaller integer is ____.\nThe equation becomes: ____ = ____.",
       "$x - 1, (x - 1) + x, 95$")
cb.add(K, N, 21, 194, "Concept Check", "short_answer",
       "[CC5 #2] Referring to Example 4.12 (adult ticket $\\$30$, child ticket $\\$20$, $20$ tickets cost $\\$530$), let $x$ be the number of child tickets.\nThen the number of adult tickets is ____.\nThe equation becomes: ____ = ____.",
       "$20 - x, 30(20 - x) + 20x, 530$")

# ==================== 04.05 Discussion Corner (1 - 3) ====================
N = "04.05 Discussion Corner"
K = "discussion_corner"
cb.add(K, N, 1, 185, "Discussion Corner", "short_answer",
       "[DC1 #1] The equation $6x = 3(x + 3)$ is solved by two methods (Method 1: Divide both sides by $3$ first; Method 2: Use the distributive law first). Complete the solution for each of the above methods.",
       "Method 1: $\\frac{6x}{3} = x + 3 \\Rightarrow 2x = x + 3 \\Rightarrow x = 3$\nMethod 2: $6x = 3x + 9 \\Rightarrow 3x = 9 \\Rightarrow x = 3$",
       figure="dc4_1_q1.png")
cb.add(K, N, 2, 185, "Discussion Corner", "short_answer",
       "[DC1 #2] Referring to DC1 #1, solve the following equations by the above two methods.\n(a) $6x + 1 = 3(x + 3)$\n(b) $5x + 1 = 3(x + 3)$",
       "(a) $\\frac{8}{3}$\n(b) $4$")
cb.add(K, N, 3, 185, "Discussion Corner", "short_answer",
       "[DC1 #3] Which method do you prefer in solving the equations in Q2? Discuss with your classmates.",
       "Method 2 (开放题，使用分配律去括号可避免出现分数，答案页略)")

# ==================== 04.06 Consolidation (1 - 23) ====================
N = "04.06 Consolidation"
K = "consolidation"
# C1 (p.180, #1-7)
cb.add(K, N, 1, 180, "Consolidation", "short_answer",
       "[C1 #1] Determine whether each of the following is an equation.\n(a) $6y - 5$\n(b) $\\frac{7}{2} = 2x + 3$\n(c) $\\frac{3x}{4} - 8 = 19$\n(d) $\\frac{9x + 5}{12}$",
       "(a) No\n(b) Yes\n(c) Yes\n(d) No")
cb.add(K, N, 2, 180, "Consolidation", "single_choice",
       "[C1 #2] Which of the following is an equation with the solution $10$?", "C",
       options=["$10 - x = 1$", "$9 - x = 1$", "$\\frac{x - 8}{2} = 1$", "$\\frac{x - 7}{2} = 1$"], correct=3)
cb.add(K, N, 3, 180, "Consolidation", "short_answer", "[C1 #3] Solve the equation $-x + 4 = 3$.", "$1$")
cb.add(K, N, 4, 180, "Consolidation", "short_answer", "[C1 #4] Solve the equation $-(x + 8) = 13$.", "$-21$")
cb.add(K, N, 5, 180, "Consolidation", "short_answer", "[C1 #5] Solve the equation $5 = \\frac{2x}{3} + 9$.", "$-6$")
cb.add(K, N, 6, 180, "Consolidation", "short_answer", "[C1 #6] Solve the equation $\\frac{x - 5}{2} + 3 = -2$.", "$-5$")
cb.add(K, N, 7, 180, "Consolidation", "short_answer",
       "[C1 #7] Sam and Amy solve different equations as shown in the figure. Do Sam and Amy solve the equations correctly? If Sam/Amy does not, correct his/her work.",
       "No (Sam: $3x - 2 + 2 = 10 + 2 \\Rightarrow x = 4$; Amy: $5x = 8 - 2 \\Rightarrow x = \\frac{6}{5}$)",
       figure="cons4_1_q7.png")

# C2 (p.185, #1-5)
cb.add(K, N, 8, 185, "Consolidation", "short_answer", "[C2 #1] Solve the equation $3(x - 8) = -x$.", "$6$")
cb.add(K, N, 9, 185, "Consolidation", "short_answer", "[C2 #2] Solve the equation $2x - 9 = 5(x - 3)$.", "$2$")
cb.add(K, N, 10, 185, "Consolidation", "short_answer", "[C2 #3] Solve the equation $3(x + 4) - (x - 3) = 5$.", "$-5$")
cb.add(K, N, 11, 185, "Consolidation", "short_answer", "[C2 #4] Solve the equation $1 - [7x + 2(4 + x)] = 5x$.", "$-\\frac{1}{2}$")
cb.add(K, N, 12, 185, "Consolidation", "short_answer",
       "[C2 #5] (a) Solve the equation in the Open Problem: $x + 2(40 - x) = 65$.\n(b) Hence, write down the number of chickens and the number of rabbits in the farm.",
       "(a) $15$\n(b) Chickens: $15$, rabbits: $25$")

# C3 (p.189, #1-6)
cb.add(K, N, 13, 189, "Consolidation", "short_answer", "[C3 #1] Solve the equation $\\frac{2x}{3} + \\frac{4x}{5} + 44 = 0$.", "$-30$")
cb.add(K, N, 14, 189, "Consolidation", "short_answer", "[C3 #2] Solve the equation $\\frac{5(x - 4)}{9} - \\frac{x}{6} = -3$.", "$-2$")
cb.add(K, N, 15, 189, "Consolidation", "short_answer", "[C3 #3] Solve the equation $\\frac{5x - 7}{4} + 3x = \\frac{10x + 3}{3}$.", "$3$")
cb.add(K, N, 16, 189, "Consolidation", "short_answer", "[C3 #4] Solve the equation $\\frac{2}{3}x = \\frac{3}{2}(x - 5)$.", "$9$")
cb.add(K, N, 17, 189, "Consolidation", "short_answer",
       "[C3 #5] Sam and Amy solve different equations as follows. Do Sam and Amy solve the equations correctly? If Sam/Amy does not, correct his/her work.",
       "No (Sam: $6 \\times 6 = 36 \\Rightarrow x = 36$; Amy: $2x - 3x + 3 = 4 \\Rightarrow x = -1$)",
       figure="cons4_3_q5.png")
cb.add(K, N, 18, 189, "Consolidation", "short_answer",
       "[C3 #6] By using the method of making the denominators the same, Betty solves an equation as follows. Does Betty solve the equation correctly?",
       "Yes", figure="cons4_3_q6.png")

# C4 (p.197, #1-5)
cb.add(K, N, 19, 197, "Consolidation", "short_answer",
       "[C4 #1] A simple riddle was posted on the Internet:\nA baseball bat and a baseball are sold at $\\$1.10$ in total. The price of the baseball bat is $\\$1$ higher than the price of the baseball. What is the price of the baseball?\n$50\\%$ of the students in Harvard University gave the wrong answer $\\$0.1$. Use an equation to find the correct answer.",
       "$\\$0.05$", figure="cons4_4_q1.png")
cb.add(K, N, 20, 197, "Consolidation", "short_answer",
       "[C4 #2] Mr. Wong takes $3$ hours to drive from town $A$ to town $B$. If he reduces his speed by $20\\text{ km/h}$, he needs $1$ more hour to complete the journey. Find the original speed of Mr. Wong.",
       "$80\\text{ km/h}$")
cb.add(K, N, 21, 197, "Consolidation", "short_answer",
       "[C4 #3] The prices of an ice-cream cup and an ice-cream cone are $\\$10$ and $\\$15$ respectively. On a certain day, the number of ice-cream cups sold is $3$ times that of the ice-cream cones and the total income obtained is $\\$2475$. Find the total number of ice-cream cups and ice-cream cones sold on that day.",
       "$220$")
cb.add(K, N, 22, 197, "Consolidation", "short_answer",
       "[C4 #4] (a) Fill in the blanks.\n(i) $23 = 2 \\times 10 + \\text{____}$\n(ii) $58 = \\text{____} \\times 10 + 8$\n(b) The tens digit of a two-digit number is $2$. If the two digits of the number are reversed, the new number is greater than the original number by $36$. Let $x$ be the units digit of the original number.\n(i) Express the value of the original number in terms of $x$.\n(ii) Express the value of the new number in terms of $x$.\n(iii) Find $x$.\n(iv) Find the original number.",
       "(a) (i) $3$  (ii) $5$\n(b) (i) $20 + x$  (ii) $10x + 2$  (iii) $6$  (iv) $26$")
cb.add(K, N, 23, 197, "Consolidation", "short_answer",
       "[C4 #5] Tom buys several cans of soft drink $A$ and $5$ cans of soft drink $B$. The prices of each can of soft drink $A$ and soft drink $B$ are $\\$6$ and $\\$8$ respectively. Tom pays with a $\\$100$ banknote. Is it possible for Tom to get exactly $\\$10$ as the change? Explain your answer.",
       "No")

# ==================== 04.07 Exercise 4.1 (1 - 11) ====================
N = "04.07 Exercise 4.1"
K = "ex4_1"
cb.add(K, N, 1, 181, "Warm-up", "short_answer",
       "Solve the following equations by the balance method.\n(a) $8 + y = 12$\n(b) $x - 7 = 5$\n(c) $7a = -77$\n(d) $\\frac{1}{3}h = -4$",
       "(a) $4$\n(b) $12$\n(c) $-11$\n(d) $-12$")
cb.add(K, N, 2, 181, "Warm-up", "short_answer",
       "Solve the following equations.\n(a) $-6 = m + 9$\n(b) $14 = 6 + n$\n(c) $\\frac{b}{-6} = -13$\n(d) $\\frac{5k}{8} = 35$",
       "(a) $-15$\n(b) $8$\n(c) $78$\n(d) $56$")
cb.add(K, N, 3, 181, "Level 1", "short_answer",
       "Solve the following equations by the balance method.\n(a) $5x + 1 = -9$\n(b) $-8x + 7 = -1$\n(c) $1 = -4 + \\frac{x}{2}$\n(d) $\\frac{x}{3} - 1 = 2$",
       "(a) $-2$\n(b) $1$\n(c) $10$\n(d) $9$")
cb.add(K, N, 4, 181, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $9(x - 2) = -54$\n(b) $\\frac{x - 9}{4} = -1$\n(c) $20 = -\\frac{5}{8}(3 + x)$\n(d) $\\frac{3(x + 5)}{14} = 0$",
       "(a) $-4$\n(b) $5$\n(c) $-35$\n(d) $-5$")
cb.add(K, N, 5, 181, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $-3x - 4 = 11$\n(b) $-39 = -5x - 4$\n(c) $-\\frac{x}{3} + 4 = 9$\n(d) $\\frac{5x}{7} + 1 = -14$",
       "(a) $-5$\n(b) $7$\n(c) $-15$\n(d) $-21$")
cb.add(K, N, 6, 181, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $-5(6 + x) = -100$\n(b) $\\frac{4}{3}(x - 5) = -24$\n(c) $\\frac{7 + x}{5} = -2$\n(d) $-\\frac{x - 4}{2} = 11$",
       "(a) $14$\n(b) $-13$\n(c) $-17$\n(d) $-18$")
cb.add(K, N, 7, 181, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $2.4x - 1.6 = 3.2$\n(b) $0.6 - 0.2x = -2.8$\n(c) $\\frac{5x}{4} - 1 = \\frac{3}{2}$\n(d) $-2 = \\frac{x}{4} - \\frac{5}{2}$",
       "(a) $2$\n(b) $17$\n(c) $2$\n(d) $2$")
cb.add(K, N, 8, 181, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $4(3x - 5) = 16$\n(b) $38 = 2(7 - 4x)$\n(c) $\\frac{2x + 5}{3} = 17$\n(d) $2 = \\frac{2a - 6}{-9}$",
       "(a) $3$\n(b) $-3$\n(c) $23$\n(d) $-6$")
cb.add(K, N, 9, 181, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{4}{9}(5x - 3) = 12$\n(b) $8 = \\frac{8}{7}(2x + 1)$\n(c) $\\frac{3(4 - 11x)}{2} = -27$",
       "(a) $6$\n(b) $3$\n(c) $2$")
cb.add(K, N, 10, 181, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $5(x + 3) + 6 = -19$\n(b) $-3 - (x - 8) = 15$\n(c) $\\frac{x - 5}{2} + 3 = 5$",
       "(a) $-8$\n(b) $-10$\n(c) $9$")
cb.add(K, N, 11, 181, "Challenging", "short_answer",
       "Solve the following equations.\n(a) $5 + \\frac{4x - 1}{7} = 10$\n(b) $\\frac{3 + 2x}{5} - 9 = -8$\n(c) $\\frac{7}{3}(5 - 2x) + 16 = -5$",
       "(a) $9$\n(b) $1$\n(c) $7$")

# ==================== 04.08 Exercise 4.2 (1 - 14) ====================
N = "04.08 Exercise 4.2"
K = "ex4_2"
cb.add(K, N, 1, 186, "Warm-up", "short_answer",
       "Solve the following equations.\n(a) $3x + x = 8$\n(b) $5x - 2x = -9$\n(c) $14 = 3x - 10x$\n(d) $-33 = -7x - 4x$",
       "(a) $2$\n(b) $-3$\n(c) $-2$\n(d) $3$")
cb.add(K, N, 2, 186, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $7x = 2x + 5$\n(b) $21 + 8x = x$\n(c) $-5x = 12 - 3x$",
       "(a) $1$\n(b) $-3$\n(c) $-6$")
cb.add(K, N, 3, 186, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $3 + 5x - 7x = 1$\n(b) $-6x + 9 + 2x = -5$\n(c) $-7 = 8x - 2x + 17$",
       "(a) $1$\n(b) $\\frac{7}{2}$\n(c) $-4$")
cb.add(K, N, 4, 186, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $2x + 1 = -x - 5$\n(b) $-2x + 3 = -5x - 9$\n(c) $-4x + 11 = 29 + 2x$",
       "(a) $-2$\n(b) $-4$\n(c) $-3$")
cb.add(K, N, 5, 186, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $6x - 11x - 2 = 22 + x$\n(b) $-2x + 15 = 2x + 9 - 5x$\n(c) $7x - 13 + 2x = 4x + 2$",
       "(a) $-4$\n(b) $-6$\n(c) $3$")
cb.add(K, N, 6, 186, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $5(x + 4) = 7x$\n(b) $-4(3 - x) = x$\n(c) $8x = 6(2x - 5)$",
       "(a) $10$\n(b) $4$\n(c) $\\frac{15}{2}$")
cb.add(K, N, 7, 186, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $2x - (3x + 3) = 6$\n(b) $13x = 26 - 6(2 - x)$\n(c) $14x - 5(4x - 7) = 17$",
       "(a) $-9$\n(b) $2$\n(c) $3$")
cb.add(K, N, 8, 186, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $-(7x - 4) = 2x + 31$\n(b) $9 - 3x = 2(2x + 1)$\n(c) $-3(9 + x) = 5x + 13$",
       "(a) $-3$\n(b) $1$\n(c) $-5$")
cb.add(K, N, 9, 186, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $3(x - 2) = 4(3 + x)$\n(b) $2(x - 1) = -7(2x - 7)$\n(c) $9(3x + 7) + 2(4x - 9) = 0$\n(d) $-8(3 - 2x) = 5(4x + 8)$",
       "(a) $-18$\n(b) $\\frac{51}{16}$\n(c) $-\\frac{9}{7}$\n(d) $-16$")
cb.add(K, N, 10, 186, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $5(x - 3) + 2(x - 1) = 11$\n(b) $3(1 - x) - (2x - 5) = 3$\n(c) $9(x - 3) - 4(2x - 3) = 2$\n(d) $-4 = 6(4x + 9) + 7(5 - 3x)$",
       "(a) $4$\n(b) $1$\n(c) $17$\n(d) $-31$")
cb.add(K, N, 11, 186, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $6(x - 3) + 2(x + 1) - 3 = 5$\n(b) $22 - (x - 9) = 6x - (13 - 4x)$\n(c) $3(3x + 8) - 13x = -8(2x + 3)$\n(d) $5(3x + 1) - 3(x - 2) = 17 + 9x$",
       "(a) $3$\n(b) $4$\n(c) $-4$\n(d) $2$")
cb.add(K, N, 12, 186, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $5 = 4 - [5x - (4 + 2x)]$\n(b) $7x - [3 + 4(x - 2)] = 62$",
       "(a) $1$\n(b) $19$")
cb.add(K, N, 13, 186, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $9(2x - 5) + 2(x - 1) = -5(x + 1)$\n(b) $3(x + 1) = 4(x - 3) - 2(x + 2)$",
       "(a) $\\frac{42}{25}$\n(b) $-19$")
cb.add(K, N, 14, 186, "Challenging", "short_answer",
       "Solve the following equations.\n(a) $2(x + 3) - 3[2 + (3 - x)] = -4$\n(b) $5[-7(x - 2) + 9x] - 8(4 - 5x) = 0$",
       "(a) $1$\n(b) $-\\frac{19}{25}$")

# ==================== 04.09 Exercise 4.3 (1 - 24) ====================
N = "04.09 Exercise 4.3"
K = "ex4_3"
cb.add(K, N, 1, 190, "Warm-up", "short_answer",
       "Solve the following equations.\n(a) $\\frac{7x}{6} + \\frac{x}{6} = 4$\n(b) $2 = \\frac{2x}{5} - \\frac{3x}{5}$",
       "(a) $3$\n(b) $-10$")
cb.add(K, N, 2, 190, "Warm-up", "short_answer",
       "(a) Find the L.C.M. of $3$ and $9$.\n(b) Hence, solve the equation $\\frac{x}{3} + \\frac{x}{9} = 8$.",
       "(a) $9$\n(b) $18$")
cb.add(K, N, 3, 190, "Warm-up", "short_answer",
       "(a) Find the L.C.M. of $6$ and $8$.\n(b) Hence, solve the equation $x - \\frac{x}{6} = \\frac{5}{8}$.",
       "(a) $24$\n(b) $\\frac{3}{4}$")
cb.add(K, N, 4, 190, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $\\frac{x}{2} + \\frac{x}{6} = 8$\n(b) $\\frac{3x}{8} - \\frac{x}{4} = 3$",
       "(a) $12$\n(b) $24$")
cb.add(K, N, 5, 190, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $\\frac{x}{3} + 2x = \\frac{1}{6}$\n(b) $\\frac{5x}{12} + \\frac{4}{3}x = 14$",
       "(a) $\\frac{1}{14}$\n(b) $8$")
cb.add(K, N, 6, 190, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $\\frac{x}{5} - \\frac{x}{3} = 6$\n(b) $\\frac{x}{4} - \\frac{2x}{7} = 1$",
       "(a) $-45$\n(b) $-28$")
cb.add(K, N, 7, 190, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $\\frac{3x}{2} - \\frac{4x}{5} = 35$\n(b) $\\frac{2x}{3} + x = \\frac{3}{4}$",
       "(a) $50$\n(b) $\\frac{9}{20}$")
cb.add(K, N, 8, 190, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $22 = \\frac{3x}{10} + \\frac{x}{4}$\n(b) $\\frac{5x}{6} - \\frac{7x}{8} = 7$",
       "(a) $40$\n(b) $-168$")
cb.add(K, N, 9, 190, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $\\frac{x}{7} + 10 = \\frac{3x}{7}$\n(b) $\\frac{5x}{9} = 14 - \\frac{2x}{9}$",
       "(a) $35$\n(b) $18$")
cb.add(K, N, 10, 190, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $\\frac{3x}{5} = \\frac{x}{10} - 2$\n(b) $\\frac{x}{2} = 22 - \\frac{7x}{8}$",
       "(a) $-4$\n(b) $16$")
cb.add(K, N, 11, 190, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $\\frac{x}{7} - 2 = \\frac{x}{5}$\n(b) $\\frac{2y}{3} = 1 - \\frac{4y}{7}$",
       "(a) $-35$\n(b) $\\frac{21}{26}$")
cb.add(K, N, 12, 191, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $21 - \\frac{y}{4} = -\\frac{5y}{6}$\n(b) $\\frac{5x}{9} - \\frac{1}{2} = 2x$",
       "(a) $-36$\n(b) $-\\frac{9}{26}$")
cb.add(K, N, 13, 191, "Level 1", "short_answer",
       "Solve the following equations.\n(a) $\\frac{7x}{12} + \\frac{2x}{9} - 1 = 0$\n(b) $5 = 3 - \\frac{4y}{9} - \\frac{2y}{5}$",
       "(a) $\\frac{36}{29}$\n(b) $-\\frac{45}{19}$")
cb.add(K, N, 14, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{x}{3} - \\frac{x}{4} = -\\frac{7}{6}$\n(b) $\\frac{x}{4} = \\frac{1}{12} + \\frac{x}{6}$",
       "(a) $-14$\n(b) $1$")
cb.add(K, N, 15, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{2x}{3} = \\frac{3x + 1}{5}$\n(b) $\\frac{8 - x}{6} = -\\frac{x}{2}$",
       "(a) $3$\n(b) $-4$")
cb.add(K, N, 16, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{5x - 1}{8} = \\frac{2x - 1}{3}$\n(b) $-\\frac{3x - 8}{4} = \\frac{7 - x}{5}$",
       "(a) $5$\n(b) $\\frac{12}{11}$")
cb.add(K, N, 17, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{5x}{8} + 6 = \\frac{x}{2} + 3$\n(b) $1 - \\frac{2x}{5} = \\frac{7x}{4} - 2$",
       "(a) $-24$\n(b) $\\frac{60}{43}$")
cb.add(K, N, 18, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{9x}{28} - \\frac{x + 3}{7} = 1$\n(b) $\\frac{y}{6} - 8 = \\frac{3 - y}{3}$",
       "(a) $8$\n(b) $18$")
cb.add(K, N, 19, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{5x - 1}{6} + \\frac{5 - x}{4} = 4$\n(b) $\\frac{3x - 2}{10} - \\frac{2x + 1}{4} = 3$",
       "(a) $5$\n(b) $-\\frac{69}{4}$")
cb.add(K, N, 20, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $2 + \\frac{3 - x}{7} = \\frac{38 - x}{14}$\n(b) $\\frac{3}{2} - \\frac{x + 4}{4} = \\frac{2x + 7}{3}$",
       "(a) $-4$\n(b) $-2$")
cb.add(K, N, 21, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{2x}{3} + \\frac{1 - x}{2} = x - 7$\n(b) $\\frac{1 - 2x}{7} + \\frac{x}{2} = x - 3$",
       "(a) $9$\n(b) $4$")
cb.add(K, N, 22, 191, "Level 2", "short_answer",
       "Solve the following equations.\n(a) $\\frac{x - 2}{9} + \\frac{x + 3}{6} = \\frac{x + 5}{4}$\n(b) $\\frac{5x + 3}{3} - \\frac{4x - 1}{2} = \\frac{4 - 3x}{8}$",
       "(a) $35$\n(b) $-24$")
cb.add(K, N, 23, 191, "Challenging", "short_answer",
       "Solve the equation $\\frac{3x - 5}{4} - 2\\left(x + \\frac{3}{7}\\right) = x - 2$.", "$-\\frac{1}{21}$")
cb.add(K, N, 24, 191, "Challenging", "short_answer",
       "Solve the equation $\\frac{4(2x + 1)}{3} - (7 - x) = \\frac{x - 6}{5} + 5 + 4x$.", "$-\\frac{71}{4}$")

# ==================== 04.10 Exercise 4.4 (1 - 29) ====================
N = "04.10 Exercise 4.4"
K = "ex4_4"
cb.add(K, N, 1, 198, "Warm-up", "short_answer", "In the figure, the area of the rectangle is $72\\text{ cm}^2$. Find $w$.", "$3$", figure="ex4_4_q01.png")
cb.add(K, N, 2, 198, "Warm-up", "short_answer", "Connie distributes $y$ candies to $5$ children. If each child gets $12$ candies, find $y$.", "$60$")
cb.add(K, N, 3, 198, "Warm-up", "short_answer", "Ricky has $x$ books. After lending $5$ books to Gary, he has $37$ books left. Find $x$.", "$42$")
cb.add(K, N, 4, 198, "Warm-up", "short_answer", "Joey has some pens. After her mother gives her $7$ more pens, she now has $24$ pens. Find the original number of pens that she had.", "$17$")
cb.add(K, N, 5, 198, "Level 1", "short_answer", "There are $150$ boys and girls in $5$ classes. Each class has the same number of boys. If each class has $14$ girls, find the number of boys in each class.", "$16$")
cb.add(K, N, 6, 198, "Level 1", "short_answer", "David pays $\\$100$ to buy $5\\text{ kg}$ of oranges and receives change of $\\$35$. What is the price of one kg of oranges?", "$\\$13$")
cb.add(K, N, 7, 198, "Level 1", "short_answer", "Tom and Ben have $\\$500$ altogether. The amount that Tom has is $9$ times the amount that Ben has. Find the amount that each of them has.", "Ben: $\\$50$, Tom: $\\$450$")
cb.add(K, N, 8, 198, "Level 1", "short_answer", "The age of a father is $3$ times that of his son. The difference of their ages is $38$. What is the age of the son?", "$19$")
cb.add(K, N, 9, 198, "Level 1", "short_answer", "Andy has some stamps. He gives $9$ stamps to his friend and then divides the rest of the stamps equally in $4$ groups. If each group has $35$ stamps, find the original number of stamps that Andy has.", "$149$")
cb.add(K, N, 10, 198, "Level 1", "short_answer", "A rectangle of length $14\\text{ m}$ has the same perimeter as a square of side length $12\\text{ m}$. What is the width of the rectangle?", "$10\\text{ m}$")
cb.add(K, N, 11, 198, "Level 1", "short_answer", "The sum of two consecutive even numbers is $62$. Find the two numbers.", "$30, 32$")
cb.add(K, N, 12, 198, "Level 1", "short_answer", "A wire of $70\\text{ cm}$ long is cut into two parts. One part is $16\\text{ cm}$ longer than the other part. Find the length of the longer part and the length of the shorter part.", "$43\\text{ cm}, 27\\text{ cm}$")
cb.add(K, N, 13, 199, "Level 1", "short_answer", "The perimeter of a rectangular garden is $92\\text{ m}$. The width is $10\\text{ m}$ less than the length. Find the length and the width of the garden.", "Length: $28\\text{ m}$, width: $18\\text{ m}$")
cb.add(K, N, 14, 199, "Level 1", "short_answer", "Mary, John and Peter buy a $\\$288$ gift for their father. Peter pays the least for he is the youngest. John pays $6$ times the amount that Peter pays, while Mary pays $5$ times the amount that Peter pays. How much does each of them pay?", "Peter: $\\$24$, Mary: $\\$120$, John: $\\$144$")
cb.add(K, N, 15, 199, "Level 1", "short_answer", "Boat $A$ and boat $B$ are $930\\text{ m}$ apart. They start travelling towards each other at the same time. If the speeds of boat $A$ and boat $B$ are $15\\text{ m/s}$ and $16\\text{ m/s}$ respectively, after how many seconds will they meet?", "$30\\text{ seconds}$")
cb.add(K, N, 16, 199, "Level 1", "short_answer", "Johnny cycles at a speed of $10\\text{ km/h}$ along a path. Two hours later, Tommy starts cycling from the same starting point at a speed of $18\\text{ km/h}$ along the same path. How many hours has Tommy cycled when he overtakes Johnny?", "$2.5\\text{ hours}$")
cb.add(K, N, 17, 199, "Level 2", "short_answer", "The upper base and the lower base of a trapezium are $x\\text{ cm}$ and $(x + 2)\\text{ cm}$ respectively. If the height of the trapezium is $8\\text{ cm}$ and its area is $48\\text{ cm}^2$, find $x$.", "$5$", figure="ex4_4_q17.png")
cb.add(K, N, 18, 199, "Level 2", "short_answer", "Find two consecutive even integers such that three times the larger number is $30$ more than the smaller one.", "$12, 14$")
cb.add(K, N, 19, 199, "Level 2", "short_answer", "Car $C$ and car $D$ are $900\\text{ km}$ apart and travel towards each other at the same time. They meet $10$ hours later. If car $C$ travels $6\\text{ km/h}$ faster than car $D$, find the speed of car $D$.", "$42\\text{ km/h}$", figure="ex4_4_q19.png")
cb.add(K, N, 20, 199, "Level 2", "short_answer", "Mary has some $\\$2$ and $\\$5$ coins. It is known that the total number of coins is $50$ and the total value of the coins is $\\$217$. Find the number of $\\$2$ coins.", "$11$")
cb.add(K, N, 21, 199, "Level 2", "short_answer", "Alice has $4$ dozen marbles. Some of them are red and the rest of them are green. The weights of a red marble and a green marble are $20\\text{ g}$ and $15\\text{ g}$ respectively. If the total weight of the marbles is $825\\text{ g}$, find the numbers of red marbles and green marbles.", "Red: $21$, green: $27$")
cb.add(K, N, 22, 199, "Level 2", "short_answer", "David is $5$ years younger than his brother. $5$ years ago, his age was half his brother's age. What is David's age now?", "$10$")
cb.add(K, N, 23, 200, "Level 2", "short_answer", "Ryan has $4$ stamp albums. Each album contains the same number of stamps. Ryan takes out $72$ stamps from one of the albums and then distributes these $72$ stamps equally into the other $3$ albums. If the number of stamps in each of these $3$ albums become $1.25$ times of the original, find the total number of stamps that Ryan has.", "$384$")
cb.add(K, N, 24, 200, "Level 2", "short_answer", "Wendy has $8$ boxes. Each box contains the same number of balls. If she distributes all her balls equally into only $6$ boxes, each of these $6$ boxes contains $25$ more balls. Find the number of balls that Wendy has.", "$600$")
cb.add(K, N, 25, 200, "Level 2", "short_answer", "Paul and Amy drove from city $A$ to city $B$ along the same road and started at the same time. The driving speeds of Paul and Amy were $80\\text{ km/h}$ and $45\\text{ km/h}$ respectively. When Paul arrived at city $B$, the distance of Amy from city $B$ was $56\\text{ km}$. Find the total distance travelled by Paul and Amy when Paul arrived at city $B$.", "$200\\text{ km}$")
cb.add(K, N, 26, 200, "Level 2", "short_answer", "The length of one side of a triangle is one-third of its perimeter, while the length of the second side is one-fifth of its perimeter. If the length of the third side is $21\\text{ cm}$, what is the perimeter of the triangle?", "$45\\text{ cm}$")
cb.add(K, N, 27, 200, "Level 2", "short_answer", "For a two-digit number, the sum of the units digit and the tens digit is $7$. If the digits are reversed, the new number is $9$ larger than the original number. Find the original number.", "$34$")
cb.add(K, N, 28, 200, "Challenging", "short_answer",
       "There are $20$ multiple-choice questions in a test, $5$ marks will be given for each correct answer and $2$ marks will be deducted for each wrong answer or unanswered question.\n(a) David answers all questions and gets $65$ marks. How many correct answers has he got?\n(b) An negative mark is allowed in the test. Peter claims that he must not exactly get a zero mark. Do you agree? Explain your answer.",
       "(a) $15$\n(b) Yes")
cb.add(K, N, 29, 200, "Challenging", "short_answer",
       "It is given that two sides of an *isosceles triangle* are $(2x + 1)\\text{ cm}$ and $(3x - 1)\\text{ cm}$ respectively. If the perimeter of the triangle is $17\\text{ cm}$, find all the possible values of $x$.",
       "$\\frac{16}{7}, \\frac{9}{4}, 2$")

# ==================== 04.11 Chapter Quiz (1 - 13) ====================
N = "04.11 Chapter Quiz"
K = "ch4_quiz"
cb.add(K, N, 1, 201, "True-or-false", "single_choice", "$5x + 9 = 0$ is an equation.", "True", options=["True", "False"], correct=1)
cb.add(K, N, 2, 201, "True-or-false", "single_choice", "$-2$ is the solution of the equation $3x - 2 = x + 4$.", "False", options=["True", "False"], correct=2)
cb.add(K, N, 3, 201, "True-or-false", "single_choice", "Working step: $4x - 3 = 5 \\Rightarrow 4x = 5 - 3$", "False", options=["True", "False"], correct=2)
cb.add(K, N, 4, 201, "True-or-false", "single_choice", "Working step: $2(x + 1) - x = 7 \\Rightarrow 2x + 2 - x = 7$", "True", options=["True", "False"], correct=1)
cb.add(K, N, 5, 201, "Multiple-choice", "single_choice",
       "Which of the following equations has $100$ as the solution?", "C",
       options=["$\\frac{y + 50}{5} = \\frac{y}{10}$", "$\\frac{y + 50}{-5} = \\frac{y}{10}$", "$\\frac{y - 50}{5} = \\frac{y}{10}$", "$\\frac{y - 50}{-5} = \\frac{y}{10}$"], correct=3)
cb.add(K, N, 6, 201, "Multiple-choice", "single_choice",
       "Solve the equation $\\frac{k + 4}{4} + \\frac{2k - 3}{6} = k$.", "D",
       options=["$k = -\\frac{6}{5}$", "$k = -1$", "$k = \\frac{1}{2}$", "$k = \\frac{6}{5}$"], correct=4)
cb.add(K, N, 7, 201, "Multiple-choice", "single_choice",
       "The units digit of a two-digit number is $2$ times the tens digit. If the digits are reversed, the new number is $18$ larger than the original number. Let $x$ be the tens digit of the original number. Which of the following equations can be used to find $x$?", "D",
       options=["$x + 2x + 18 = 2x + x$", "$10x + 2x = 2x \\times 10 + x + 18$", "$20x + x + 18 = x \\times 10 + 2x$", "$10x + 2x + 18 = 2x \\times 10 + x$"], correct=4)
cb.add(K, N, 8, 202, "Conventional", "short_answer", "Solve $\\frac{6x + 7}{3} = 9$. (3 marks)", "$\\frac{10}{3}$")
cb.add(K, N, 9, 202, "Conventional", "short_answer", "Solve $3(1 - 5x) + 2x = -2(3x + 2)$. (4 marks)", "$1$")
cb.add(K, N, 10, 202, "Conventional", "short_answer", "Solve $\\frac{m}{6} - 1 = \\frac{m}{8} + 1$. (4 marks)", "$48$")
cb.add(K, N, 11, 202, "Conventional", "short_answer", "Solve $\\frac{6 - x}{5} = \\frac{3x + 2}{10}$. (4 marks)", "$2$")
cb.add(K, N, 12, 202, "Conventional", "short_answer", "Andy and Ben run towards each other at the same time. The running speed of Ben is two-thirds that of Andy. If they are $6\\text{ km}$ apart originally and they meet each other after $36$ minutes, find, in km/h, their running speeds. (4 marks)", "Andy: $6\\text{ km/h}$, Ben: $4\\text{ km/h}$")
cb.add(K, N, 13, 202, "Conventional", "short_answer", "A mathematics test consisted of two sections, $A$ and $B$. In section $A$, $3$ marks were given for answering each question correctly. In section $B$, $1$ mark was given for answering each question correctly. Tom got $20$ questions correct and he obtained a total of $50$ marks. How many questions did he get correct for each section? (5 marks)", "Section $A$: $15$, section $B$: $5$")

# ==================== 04.12 Revision Exercise 4 (1 - 58) ====================
N = "04.12 Revision Exercise 4"
K = "rev4"
cb.add(K, N, 1, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $2x - 3 = 9$\n(b) $20 = -15 - 7x$", "(a) $6$\n(b) $-5$")
cb.add(K, N, 2, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $-2 - \\frac{x}{5} = 4$\n(b) $\\frac{2}{5}x - 3 = -7$", "(a) $-30$\n(b) $-10$")
cb.add(K, N, 3, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $-\\frac{x + 3}{8} = 1$\n(b) $\\frac{-2x - 3}{5} = 3$", "(a) $-11$\n(b) $-9$")
cb.add(K, N, 4, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $-56 = 8(x + 3)$\n(b) $5 - (8 - x) = 17$", "(a) $-10$\n(b) $20$")
cb.add(K, N, 5, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $3(2x + 1) + 7 = 22$\n(b) $1 - 2(2x + 4) = 9$", "(a) $2$\n(b) $-4$")
cb.add(K, N, 6, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $9x - 17 = 12x - 32$\n(b) $4x - 8 - 7x = x + 4$", "(a) $5$\n(b) $-3$")
cb.add(K, N, 7, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $x + 2(x + 3) = 15$\n(b) $8x - 7(x + 1) = 0$", "(a) $3$\n(b) $7$")
cb.add(K, N, 8, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $3(3x - 8) - 13x = -16$\n(b) $3(5 - x) = 2(2 - x)$", "(a) $-2$\n(b) $11$")
cb.add(K, N, 9, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $-9(2x + 15) = 4(x + 3)$\n(b) $5(6x + 7) - 7(2x - 11) = 0$", "(a) $-\\frac{147}{22}$\n(b) $-7$")
cb.add(K, N, 10, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $\\frac{x}{3} - \\frac{x}{4} = -2$\n(b) $\\frac{x}{5} + \\frac{3x}{2} = 17$", "(a) $-24$\n(b) $10$")
cb.add(K, N, 11, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $\\frac{4}{3}x = -\\frac{1}{8} - \\frac{1}{6}x$\n(b) $14 + \\frac{2x}{3} = \\frac{5x}{7}$", "(a) $-\\frac{1}{12}$\n(b) $294$")
cb.add(K, N, 12, 203, "Level 1", "short_answer", "Solve the following equations.\n(a) $\\frac{7x}{6} = \\frac{1}{4} - \\frac{13x}{12}$\n(b) $\\frac{7x}{4} + \\frac{3}{10} = \\frac{3x}{2} - \\frac{6}{5}$", "(a) $\\frac{1}{9}$\n(b) $-6$")
cb.add(K, N, 13, 203, "Level 1", "short_answer", "Marco buys $5$ T-shirts and a belt. If he spends $\\$650$ and the price of the belt is $\\$280$, find the price of a T-shirt.", "$\\$74$")
cb.add(K, N, 14, 203, "Level 1", "short_answer", "John's age is $\\frac{1}{3}$ of his mother's age now. When John was born, his mother was $24$ years old. How old is John now?", "$12$")
cb.add(K, N, 15, 203, "Level 1", "short_answer", "The difference between two numbers is $15$ and their sum is $45$. Find the smaller number.", "$15$")
cb.add(K, N, 16, 204, "Level 1", "short_answer", "Edward and Gary have $36$ stamps altogether. If Edward gives $4$ stamps to Gary, then they will have the same number of stamps. How many stamps does Gary have originally?", "$14$")
cb.add(K, N, 17, 204, "Level 1", "short_answer", "There are two tests, $A$ and $B$. The number of questions in test $B$ is $2$ less than twice that in test $A$. There are totally $37$ questions in the two tests. How many questions are there in each test?", "$A: 13, B: 24$")
cb.add(K, N, 18, 204, "Level 1", "short_answer", "Ronny has $23$ sweets and Samuel has $43$ sweets. After Ronny and Samuel purchase $4$ packs and $2$ packs of sweets respectively, they now have the same number of sweets. Find the number of sweets in each pack.", "$10$")
cb.add(K, N, 19, 204, "Level 1", "short_answer", "The weight of Ann is $w\\text{ kg}$. The weight of Ann's younger sister is half of that of Ann.\n(a) Express the weight of Ann's younger sister in terms of $w$.\n(b) If Ann is heavier than her younger sister by $20\\text{ kg}$, find the weights of Ann and her younger sister.", "(a) $\\frac{w}{2}\\text{ kg}$\n(b) Ann: $40\\text{ kg}$, younger sister: $20\\text{ kg}$")
cb.add(K, N, 20, 204, "Level 1", "short_answer", "The weight of a cat is two-fifths that of a dog. The total weight of the dog and the cat is $42\\text{ kg}$. What are the weights of the dog and the cat?", "Dog: $30\\text{ kg}$, cat: $12\\text{ kg}$")
cb.add(K, N, 21, 204, "Level 2", "short_answer", "Solve $3.3 - 0.4x + 3.2x + 14.9 - 5.4x = 0$.", "$7$")
cb.add(K, N, 22, 204, "Level 2", "short_answer", "Solve $2[3(x + 5) - 2] = 41$.", "$\\frac{5}{2}$")
cb.add(K, N, 23, 204, "Level 2", "short_answer", "Solve $11x - [2x - 5(3 - 2x)] = 4$.", "$11$")
cb.add(K, N, 24, 204, "Level 2", "short_answer", "Solve $11x = 3(2x + 1) - 2(2x - 3)$.", "$1$")
cb.add(K, N, 25, 204, "Level 2", "short_answer", "Solve $2(3x + 1) + 4(x - 5) = 9(x + 1)$.", "$27$")
cb.add(K, N, 26, 204, "Level 2", "short_answer", "Solve $\\frac{-5x + 2}{4} = \\frac{-x - 8}{2}$.", "$6$")
cb.add(K, N, 27, 204, "Level 2", "short_answer", "Solve $7 - \\frac{5x + 1}{4} = x - 1$.", "$\\frac{31}{9}$")
cb.add(K, N, 28, 204, "Level 2", "short_answer", "Solve $\\frac{3x + 1}{2} + \\frac{2x + 1}{3} = 4 - \\frac{5x - 1}{4}$.", "$1$")
cb.add(K, N, 29, 204, "Level 2", "short_answer", "Solve $10\\left(x + \\frac{3}{2}\\right) = \\frac{2x}{3} + 7$.", "$-\\frac{6}{7}$")
cb.add(K, N, 30, 204, "Level 2", "short_answer", "Solve $\\frac{1}{2}\\left[4x - \\frac{3(x + 6)}{8}\\right] = \\frac{7 - x}{6}$.", "$\\frac{22}{19}$")
cb.add(K, N, 31, 204, "Level 2", "short_answer", "The sum of three consecutive odd numbers is $243$. Find the three numbers.", "$79, 81, 83$")
cb.add(K, N, 32, 204, "Level 2", "short_answer",
       "Miss Lee shares some candies with a group of students. If each student gets $3$ candies, $12$ candies are left. If each student wants to get $5$ candies, $18$ more candies are needed.\n(a) How many students are there in the group?\n(b) How many candies does Miss Lee have?",
       "(a) $15$\n(b) $57$")
cb.add(K, N, 33, 204, "Level 2", "short_answer",
       "The length of a rectangle is $2\\text{ cm}$ longer than the width. The perimeter of the rectangle is $72\\text{ cm}$.\n(a) Find the length of the rectangle.\n(b) Find the area of the rectangle.",
       "(a) $19\\text{ cm}$\n(b) $323\\text{ cm}^2$")
cb.add(K, N, 34, 205, "Level 2", "short_answer", "David has some $10$-cent and $20$-cent coins. The total value of the coins is $\\$9$. There are $3$ more $20$-cent coins than $10$-cent coins. How many coins does David have?", "$59$")
cb.add(K, N, 35, 205, "Level 2", "short_answer", "Amy, Betty and Cathy paid $\\$420$ for a meal together. Amy paid half as much as Cathy and $3$ times as much as Betty. How much did Amy pay?", "$\\$126$")
cb.add(K, N, 36, 205, "Level 2", "short_answer", "In an exhibition, there are two types of tickets, adult tickets and student tickets. The prices of an adult ticket and a student ticket are $\\$150$ and $\\$100$ respectively. $5000$ tickets were sold and the total income was $\\$600\\,000$. Find the income of selling the student tickets.", "$\\$300\\,000$")
cb.add(K, N, 37, 205, "Level 2", "short_answer", "In a box, there are $17$ more white buttons than black buttons. Mrs. Wong takes out $21$ white buttons from the box and puts $21$ black buttons in the box. The latest number of black buttons is twice that of the white buttons in the box. How many black buttons and how many white buttons were there in the box originally?", "Black buttons: $29$, white buttons: $46$")
cb.add(K, N, 38, 205, "Level 2", "short_answer",
       "John had $x$ cards. In a game, John lost $\\frac{1}{4}$ of his cards to Peter. It is given that John and Peter had $360$ cards in total.\n(a) Express, in terms of $x$, the number of cards that Peter had after the game.\n(b) Tom had no cards originally. If John gave half of his remaining cards to Tom, then Tom and Peter had the same number of cards. How many cards did John have originally?",
       "(a) $360 - \\frac{3}{4}x$\n(b) $320$")
cb.add(K, N, 39, 205, "Level 2", "short_answer",
       "City $X$ and city $Y$ are connected by a road of length $180\\text{ km}$. At 12 noon, car $A$ leaves city $X$ and travels to city $Y$ along the road while car $B$ leaves city $Y$ and travels to city $X$ along the same road. The speeds of car $A$ and car $B$ are $50\\text{ km/h}$ and $70\\text{ km/h}$ respectively.\n(a) Find the distance of car $A$ from city $X$ when the two cars meet.\n(b) Do car $A$ and car $B$ meet before 1:15 p.m.? Explain your answer.",
       "(a) $75\\text{ km}$\n(b) No")
cb.add(K, N, 40, 205, "Level 2", "short_answer", "Timmy uses tap $A$ or tap $B$ to pour water into a vessel. If tap $A$ is used only, it takes $9$ seconds to fill up the vessel; if tap $B$ is used only, it takes $6$ seconds to fill up the vessel. It is known that tap $A$ and tap $B$ together pour $300\\text{ cm}^3$ of water each second. Find the capacity of the vessel.", "$1080\\text{ cm}^3$")
cb.add(K, N, 41, 205, "Challenging", "short_answer", "Solve the equation $2016(x - 2016) + 1997(x - 2016) = 2073(x - 2016)$.", "$2016$")
cb.add(K, N, 42, 205, "Challenging", "short_answer", "Betty had $\\$400$ and Robert had no money originally. Betty gave some of her money to Robert. Then Betty spent $\\frac{1}{4}$ of the remaining amount to buy a book and Robert spent $\\frac{3}{5}$ of the money received from Betty. After that, Robert had $\\$47$ less than that Betty had. Did Betty give more than half of her original amount to Robert? Explain your answer.", "Yes")
cb.add(K, N, 43, 206, "Multiple-choice", "single_choice", "Which of the following equations has the greatest solution?", "B",
       options=["$3 - x = 6$", "$-4(x - 7) = 8$", "$\\frac{2x}{3} - 4 = -2$", "$\\frac{x - 3}{2} + 1 = 0$"], correct=2)
cb.add(K, N, 44, 206, "Multiple-choice", "single_choice", "If $7\\left(6 - \\frac{x}{3}\\right) = 42$, then $x =$", "C",
       options=["$-36$.", "$-3$.", "$0$.", "$18$."], correct=3)
cb.add(K, N, 45, 206, "Multiple-choice", "single_choice", "Solve the equation $\\frac{-4x - (6 - 3x)}{2} = 4$.", "A",
       options=["$x = -14$", "$x = -2$", "$x = 2$", "$x = 14$"], correct=1)
cb.add(K, N, 46, 206, "Multiple-choice", "single_choice", "Find the solution of the equation $5(a - 8) = -3a$.", "D",
       options=["$a = -5$", "$a = -1$", "$a = 1$", "$a = 5$"], correct=4)
cb.add(K, N, 47, 206, "Multiple-choice", "single_choice",
       "Which of the following are true?\nI. $3$ is the solution of $\\frac{x - 3}{2} = \\frac{3x - 9}{5}$.\nII. The solution of $\\frac{3x + 1}{3} = \\frac{3 - x}{2}$ is negative.\nIII. The solution of $\\frac{4}{3}(2 - x) = 7x + 1$ is NOT an integer.", "B",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"], correct=2)
cb.add(K, N, 48, 206, "Multiple-choice", "single_choice", "If the solution of the equation $\\frac{x - h}{2} - \\frac{x}{3} = \\frac{h + 1}{6}$ is $x = 17$, find $h$.", "A",
       options=["$4$", "$4.5$", "$8$", "$67$"], correct=1)
cb.add(K, N, 49, 206, "Multiple-choice", "single_choice",
       "Tommy has $\\$x$. He buys a pencil box for $\\$26$ and $3$ model cars for $\\$27$ each. If Tommy has $\\$14$ left, which of the following equations can be used to find $x$?", "C",
       options=["$x - 26 - 27 = 14$", "$x - 26 - \\frac{27}{3} = 14$", "$x - 26 - 3 \\times 27 = 14$", "$26 + 3 \\times 27 - x = 14$"], correct=3)
cb.add(K, N, 50, 206, "Multiple-choice", "single_choice",
       "If the lengths of a pair of opposite sides of a square are decreased by $3\\text{ cm}$ while the length of the other pair of opposite sides are increased by $5\\text{ cm}$, a rectangle with perimeter $30\\text{ cm}$ will be formed. Find the side length of the square.", "A",
       options=["$6.5\\text{ cm}$", "$9.5\\text{ cm}$", "$11.5\\text{ cm}$", "$14\\text{ cm}$"], correct=1)
cb.add(K, N, 51, 206, "Multiple-choice", "single_choice",
       "The selling price of an orange is $\\$3$ above that of an apple. If the total selling price of $5$ apples and $8$ oranges is $\\$76$, find the total selling price of $1$ apple and $2$ oranges.", "C",
       options=["$\\$11$", "$\\$15$", "$\\$18$", "$\\$22$"], correct=3)
cb.add(K, N, 52, 206, "Multiple-choice", "single_choice",
       "Mary's age is twice her sister's age now. $6$ years ago, Mary's age was $5$ times her sister's age. What is Mary's age now?", "C",
       options=["$8$", "$10$", "$16$", "$32$"], correct=3)
cb.add(K, N, 53, 207, "Exam Practice", "short_answer",
       "There are totally $136$ students in $8$ rooms. Each room has the same number of students. In each room, there are $3$ more female students than male students. Find the total number of male students. (4 marks, Refer to HKDSE 2012 Paper 1 Q5)",
       "$56$")
cb.add(K, N, 54, 207, "Exam Practice", "short_answer",
       "In a game, each player gains $5$ points for a win, $3$ points for a draw and $0$ point for a loss. Andy plays $28$ games and gains a total of $116$ points. Given that he does not lose any games, find the number of games that he wins. (4 marks, Refer to HKDSE Sample Paper Paper 1 Q5)",
       "$16$")
cb.add(K, N, 55, 207, "Exam Practice", "short_answer",
       "The number of marbles owned by Sam is $7$ times that owned by Tina. If Sam gives $72$ of his marbles to Tina, they will have the same number of marbles. Find the total number of marbles owned by Sam and Tina. (4 marks, Refer to HKDSE 2015 Paper 1 Q7)",
       "$192$")
cb.add(K, N, 56, 207, "Exam Practice", "short_answer",
       "A shop sells two brands of rice: brand $A$ and brand $B$. The prices of a bag of rice of brand $A$ and a bag of rice of brand $B$ are $\\$90$ and $\\$65$ respectively. On a certain week, the number of bags of rice brand $A$ sold is $\\frac{1}{3}$ that of brand $B$ sold, and the income from selling the two brands of rice is $\\$45\\,600$. Find the total number of bags of rice of the two brands sold that week. (4 marks, Refer to HKDSE 2017 Paper 1 Q4)",
       "$640$")
cb.add(K, N, 57, 207, "Exam Practice", "short_answer",
       "【原书版权遮挡：HKDSE 2018 Paper 1 Q9】",
       "$105\\text{ minutes}$", flags=["COPYRIGHT_REDACTED"])
cb.add(K, N, 58, 207, "Exam Practice", "single_choice",
       "In the figure, an equilateral triangle of side $y\\text{ cm}$ is cut into $9$ identical equilateral triangles. If the total perimeter of the $9$ small triangles is $108\\text{ cm}$ more than that of the original triangle, find $y$. (Refer to HKCEE 2000 Paper 2 Q7)",
       "C", options=["$4.5$", "$12$", "$18$", "$36$"], correct=3, figure="rev4_q58.png")

# ==================== 04.13 Investigation Task (1 - 2) ====================
N = "04.13 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 208, "Investigation Task", "short_answer",
       "[Investigation Task #1] Tarsia puzzle is a puzzle game. Players solve the puzzle by matching the equations and the solutions on the edges of the pieces. Cut out the pieces of the puzzle downloaded from the link of the QR code below.\n"
       "(a) Solve the following equations.\n"
       "(i) $4 + 5x = 29$  (ii) $6y + 11 = -7$  (iii) $-2x + 1 = 7$  (iv) $4 = 16 - 3a$  (v) $9y + 5 = 2y - 9$  (vi) $12k + 1 = -5$\n"
       "(b) Complete the puzzle and paste it in the box provided on the right.\n"
       "(c) How many sides does the completed puzzle have?",
       "(a) (i) $5$  (ii) $-3$  (iii) $-3$  (iv) $4$  (v) $-2$  (vi) $-0.5$\n"
       "(b) （拼图粘贴题，答案页略）\n"
       "(c) $6$",
       figure="inv4_q1.png")
cb.add(K, N, 2, 208, "Investigation Task", "short_answer",
       "[Investigation Task #2] Cut out the larger triangle downloaded from the link of the QR code below.\n"
       "(a) Write down $9$ equations in any $9$ spaces.\n"
       "(b) Write down the solutions of the equations in the corresponding spaces.\n"
       "(c) Cut the puzzle into $9$ small pieces.\n"
       "(d) Exchange the puzzle with your classmates. Try to finish your classmates' puzzles.",
       "(a) （自主出题实践，答案页略）\n"
       "(b) （填写对应方程的解，答案页略）\n"
       "(c) （裁剪拼图实践，答案页略）\n"
       "(d) （互相交换求解，答案页略）",
       figure="inv4_q2.png")

cb.save("教图 创新数学 1A · Chapter 4", update_manifest=False)
