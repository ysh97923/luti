import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import make_verification_sheets, set_source
from crop_figure_clean import crop_figure_clean
from weixue_builder import ChapterBuilder

PDF_PATH = r"D:\work\agent\录题\docs\教图 创新数学【教材 英文版】\教图 创新数学【教材 英文版】 1B.pdf"
PAGES_3X = r"D:\work\agent\录题\workspaces\1B\pages_3x"
set_source(PDF_PATH, PAGES_3X)

FIG_DIR = r"D:\work\agent\录题\workspaces\1B\ch9\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Each tuple: (qid, page_3x, [x1, y1, x2, y2] in 0..1000, filename, desc, pad)
CROP_SPECS = [
    ("ch9_cc2_table", 117, [110, 720, 900, 860], "cc2_table.png", "CC2 fill-in-the-blanks table", 14),
    ("ch9_cw9_2_table", 118, [720, 172, 940, 230], "cw9_2_table.png", "Classwork 9.2 glasses table", 12),
    ("ch9_cw9_9_table", 130, [725, 165, 940, 230], "cw9_9_table.png", "Classwork 9.9 companies table", 12),
    ("ch9_cc3_table", 119, [130, 174, 660, 245], "cc3_table.png", "CC3 workers table to complete", 12),
    ("ch9_cc4_q1", 120, [569, 735, 750, 800], "cc4_q1.png", "CC4 #1 boys/girls bar", 12),
    ("ch9_cc4_q2", 120, [569, 800, 750, 865], "cc4_q2.png", "CC4 #2 juice bar", 12),
    ("ch9_cons1_q4", 124, [150, 712, 590, 782], "cons1_q4.png", "Consolidation 1 Q4 table and comments", 16),
    ("ch9_ex9_1_q21", 126, [163, 750, 708, 935], "ex9_1_q21.png", "Ex 9.1 Q21 whole/part table", 14),
    ("ch9_ex9_1_q22", 127, [109, 150, 605, 240], "ex9_1_q22.png", "Ex 9.1 Q22 sports club table", 12),
    ("ch9_ex9_2_q03", 140, [127, 315, 647, 480], "ex9_2_q03.png", "Ex 9.2 Q3 increase table", 14),
    ("ch9_ex9_2_q04", 140, [127, 500, 647, 660], "ex9_2_q04.png", "Ex 9.2 Q4 decrease table", 14),
    ("ch9_ex9_2_q19", 141, [97, 670, 623, 875], "ex9_2_q19.png", "Ex 9.2 Q19 percentage change table", 14),
    ("ch9_cw9_16_table", 136, [720, 620, 940, 680], "cw9_16_table.png", "Classwork 9.16 choir table", 12),
    ("ch9_cons3_q1", 139, [103, 590, 678, 670], "cons3_q1.png", "Consolidation 3 Q1 temperature table", 12),
    ("ch9_cons3_q2", 139, [103, 770, 678, 835], "cons3_q2.png", "Consolidation 3 Q2 population table", 12),
    ("ch9_ex9_1_q31", 143, [647, 555, 950, 770], "ex9_1_q31.png", "Ex 9.1 Q31 pocket money pie chart", 16),
    ("ch9_cc8_q1", 145, [130, 700, 700, 762], "cc8_q1.png", "CC8 #1 matching quantities diagram", 14),
    ("ch9_cc8_q2", 145, [130, 800, 890, 890], "cc8_q2.png", "CC8 #2 profit/loss flow charts", 14),
    ("ch9_cc10_q1", 155, [236, 705, 926, 805], "cc10_q1.png", "CC10 #1 discount flow chart", 14),
    ("ch9_cons5_q1", 159, [188, 585, 659, 750], "cons5_q1.png", "Consolidation 5 Q1 sale price tags", 14),
    ("ch9_rev9_q27", 168, [127, 580, 720, 705], "rev9_q27.png", "Revision 9 Q27 shop discount table", 14),
    ("ch9_inv_q01", 173, [73, 240, 950, 395], "inv_q01.png", "Investigation Task promotion 1 and 2", 16),
    ("ch9_inv_q02", 173, [653, 445, 950, 680], "inv_q02.png", "Investigation Task ice-cream price image", 16),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = crop_figure_clean(pg, box, os.path.join(FIG_DIR, fname), margin=pad)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1B\verify_sheets\verify_ch9",
    per_sheet=6,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(9, "09 Percentages (1)", "ch9", "1B",
                    "教图 创新数学【教材 英文版】 1B", PDF_PATH)


def sa(K, N, qn, pg, lv, st, an, fig=None, title_num=None):
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig, title_num=title_num)


def mc(K, N, qn, pg, lv, st, an, opts, corr, fig=None, multi=False):
    cb.add(K, N, qn, pg, lv, "multiple_choice" if multi else "single_choice",
           st, an, options=opts, correct=corr, figure=fig)


# ==================== 09.01 Review Quiz (1 - 7) ====================
N = "09.01 Review Quiz"
K = "review_quiz"
sa(K, N, 1, 112, "Review Quiz", "How many types of fractions have you learnt?", "3")
mc(K, N, 2, 112, "Review Quiz", "$32\\% =$", "C",
   ["$\\frac{1}{3200}$.", "$\\frac{25}{8}$.", "$\\frac{8}{25}$.", "$3\\frac{1}{8}$."], 3)
mc(K, N, 3, 112, "Review Quiz", "$\\frac{1}{3}\\% =$", "A",
   ["$\\frac{1}{300}$.", "$\\frac{3}{100}$.", "$\\frac{1}{3}$.", "$33\\frac{1}{3}$."], 1)
mc(K, N, 4, 113, "Review Quiz", "$0.75\\% =$", "D",
   ["0.75.", "7.5.", "0.075.", "0.0075."], 4)
mc(K, N, 5, 113, "Review Quiz", "$\\frac{13}{4} =$", "D",
   ["0.0325\\%.", "3.25\\%.", "28\\%.", "325\\%."], 4)
mc(K, N, 6, 114, "Review Quiz", "$0.064 =$", "B",
   ["64\\%.", "6.4\\%.", "0.064\\%.", "0.000\\ 64\\%."], 2)
mc(K, N, 7, 114, "Review Quiz", "$1 - 1.2\\% =$", "C",
   ["$-0.2\\%$.", "89.8\\%.", "98.8\\%.", "101.2\\%."], 3)

# ==================== 09.02 Exercise 9.0 (1 - 7) ====================
N = "09.02 Exercise 9.0"
K = "ex9_0"
sa(K, N, 1, 115, "Level 1",
   "Convert each of the following into a fraction. (Give your answers in improper fractions if necessary.)\n"
   "(a) $3\\%$\n(b) $45\\%$\n(c) $132\\%$\n(d) $305\\%$\n(e) $6.4\\%$\n(f) $\\frac{13}{25}\\%$\n(g) $\\frac{48}{5}\\%$\n(h) $4\\frac{17}{20}\\%$",
   "(a) $\\frac{3}{100}$\n(b) $\\frac{9}{20}$\n(c) $\\frac{33}{25}$\n(d) $\\frac{61}{20}$\n(e) $\\frac{8}{125}$\n(f) $\\frac{13}{2500}$\n(g) $\\frac{12}{125}$\n(h) $\\frac{97}{2000}$")
sa(K, N, 2, 115, "Level 1",
   "Convert each of the following into an integer or a decimal.\n"
   "(a) $8\\%$\n(b) $14\\%$\n(c) $228\\%$\n(d) $4000\\%$\n(e) $36.3\\%$\n(f) $4.5\\%$\n(g) $3.02\\%$\n(h) $0.0046\\%$",
   "(a) 0.08\n(b) 0.14\n(c) 2.28\n(d) 40\n(e) 0.363\n(f) 0.045\n(g) 0.0302\n(h) 0.000\\ 046")
sa(K, N, 3, 115, "Level 1",
   "Convert each of the following into a percentage.\n"
   "(a) $5$\n(b) $\\frac{1}{4}$\n(c) $\\frac{14}{25}$\n(d) $\\frac{23}{20}$\n(e) $\\frac{4}{4}$\n(f) $2\\frac{4}{5}$\n(g) $4\\frac{1}{8}$\n(h) $\\frac{16}{3}$",
   "(a) 500\\%\n(b) 25\\%\n(c) 56\\%\n(d) 115\\%\n(e) 100\\%\n(f) 280\\%\n(g) 412.5\\%\n(h) $\\frac{1600}{3}\\%$")
sa(K, N, 4, 115, "Level 1",
   "Convert each of the following into a percentage.\n"
   "(a) 0.6\n(b) 0.72\n(c) 0.08\n(d) 0.003\\ 14\n(e) 1.5\n(f) 1.55\n(g) 1.055\n(h) 10.005",
   "(a) 60\\%\n(b) 72\\%\n(c) 8\\%\n(d) 0.314\\%\n(e) 150\\%\n(f) 155\\%\n(g) 105.5\\%\n(h) 1000.5\\%")
sa(K, N, 5, 115, "Level 1",
   "Evaluate each of the following. (Express your answers in percentages.)\n"
   "(a) $30\\% + 25\\%$\n(b) $3.2\\% + 32\\%$\n(c) $65\\% - 24\\%$\n(d) $12.3\\% - 9\\%$\n(e) $1 + 65\\%$\n(f) $1 - 39\\%$\n(g) $1 + 0.2\\%$\n(h) $1 - 0.9\\%$",
   "(a) 55\\%\n(b) 35.2\\%\n(c) 41\\%\n(d) 3.3\\%\n(e) 165\\%\n(f) 61\\%\n(g) 100.2\\%\n(h) 99.1\\%")
sa(K, N, 6, 115, "Level 2",
   "Evaluate each of the following. (Express your answers in percentages.)\n"
   "(a) $1 + 35\\% + 42\\%$\n(b) $1 + 4\\% + 10.5\\%$\n(c) $1 - 40\\% - 27\\%$\n(d) $1 - 32\\% - 5.8\\%$",
   "(a) 177\\%\n(b) 114.5\\%\n(c) 33\\%\n(d) 62.2\\%")
sa(K, N, 7, 115, "Level 2",
   "Evaluate each of the following. (Express your answers in integers or decimals.)\n"
   "(a) $300 \\times (1 + 20\\%)$\n(b) $45 \\times (1 - 20\\%)$\n(c) $120 \\times (1 + 10\\%) \\times (1 + 25\\%)$\n(d) $80 \\times (1 + 20\\%) \\times (1 - 20\\%)$",
   "(a) 360\n(b) 36\n(c) 165\n(d) 76.8")

# ==================== 09.03 Quick Drill (1 - 3) ====================
N = "09.03 Quick Drill"
K = "quick_drill"
sa(K, N, 1, 117, "Quick Drill",
   "In a class of 80 students, 48 students go to school by bus. What percentage of the students go to school by bus?", "60\\%")
sa(K, N, 2, 119, "Quick Drill",
   "Cindy has $\\$250$. She spends $30\\%$ of the money to buy a book. Find the amount she spends to buy the book.", "$\\$75$")
sa(K, N, 3, 156, "Quick Drill",
   "The marked price of a ticket is $\\$400$ and a discount of $15\\%$ is given. Find its selling price.", "$\\$340$")

# ==================== 09.04 Test Yourself (1 - 3) ====================
N = "09.04 Test Yourself"
K = "test_yourself"
sa(K, N, 1, 117, "Test Yourself",
   "In a choir of 90 students, there are 63 girls. What percentage of the students are girls?", "70\\%")
sa(K, N, 2, 119, "Test Yourself",
   "There is 2000 mL of juice in a bottle. Kent drinks $8\\%$ of the juice. Find the volume of juice drunk by Kent.", "160 mL")
sa(K, N, 3, 156, "Test Yourself",
   "The marked price of a SIM card is $\\$500$ and a $5\\%$ discount is given. Find its selling price.", "$\\$475$")

# ==================== 09.05 Classwork (1 - 30) ====================
N = "09.05 Classwork"
K = "classwork"
cw_rows = [
    (1, 117, "A box of chocolate contains 180 pieces of white chocolate and dark chocolate. If 99 pieces are dark chocolate, find the percentage of white chocolate in the box.", "45\\%"),
    (2, 118, "The table shows the numbers of boys and girls wearing glasses and not wearing glasses in a group of students.\nWearing glasses: Boys 18, Girls 16. Not wearing glasses: Boys 32, Girls 14.\n(a) What percentage of the boys wear glasses?\n(b) What percentage of the students wear glasses?\n(c) What percentage of the students are girls who do not wear glasses?",
     "(a) 36\\%\n(b) 42.5\\%\n(c) 17.5\\%", "cw9_2_table.png"),
    (3, 120, "In a party, there are 312 guests. $25\\%$ of them drink coffee. How many guests do not drink coffee?", "234"),
    (4, 121, "There are 2096 people in a concert. $75\\%$ of the people are adults and $25\\%$ of the adults are male. Find the number of male adults in the concert.", "393"),
    (5, 122, "Gigi spent $64\\%$ of her pocket money for lunch. The price of the lunch was $\\$48$. How much pocket money did she have originally?", "$\\$75$"),
    (6, 122, "In a company, $22\\%$ of the staff members are Chinese, $35\\%$ are Europeans and the rest are Americans. If the company has 86 Americans, find the number of staff members in the company.", "200"),
    (7, 123, "Peter repays a loan. If he repays $5\\%$ of the loan which is $\\$320$, find the remaining amount he needs to pay.", "$\\$6080$"),
    (8, 129, "A mobile phone has 16 GB memory originally. If its memory is increased to 64 GB, find the percentage increase in its memory.", "300\\%"),
    (9, 130, "The numbers of workers in companies A and B are listed below. Company A: 50 in Year 2020, 52 in Year 2022. Company B: 120 in Year 2020, 123 in Year 2022.\n(a) Find the percentage increase in the number of workers in company A.\n(b) Which company has a higher percentage increase in the number of workers?",
     "(a) 4\\%\n(b) Company A", "cw9_9_table.png"),
    (10, 131, "John takes 20 minutes to go to school by bus. It will take $60\\%$ longer in time if he walks.\n(a) Find the extra time required if he walks.\n(b) How long does he take to walk to school?",
     "(a) 12 minutes\n(b) 32 minutes"),
    (11, 131, "Charlotte's pocket money increases by $15\\%$ such that she has $\\$45$ more. Find the original amount of her pocket money and the new amount after the increase.",
     "Original pocket money = $\\$300$, new pocket money = $\\$345$"),
    (12, 132, "A $10\\%$ service charge is included in a bill of $\\$605$. Find the amount of the bill without the service charge.", "$\\$550$"),
    (13, 134, "After moving house, the floor area of Peter's flat has decreased from 60 m$^2$ to 51 m$^2$. Find the percentage decrease in the area.", "15\\%"),
    (14, 134, "This year, the number of members in a basketball club is $20\\%$ less than that of last year. There were 40 members last year.\n(a) Find the decrease in the number of members this year.\n(b) Find the number of members this year.",
     "(a) 8\n(b) 32"),
    (15, 135, "Mr. Wong moves from one flat to another and the rent drops by $10\\%$. If the rent of his new flat is $\\$13\\ 500$, find the rent of his old flat.", "$\\$15\\ 000$"),
    (16, 136, "The numbers of students in a choir in 2020, 2021 and 2022 are 40, 70 and 56 respectively. Find the percentage change in the number of students in the choir\n(a) from 2020 to 2021,\n(b) from 2021 to 2022.",
     "(a) $+75\\%$\n(b) $-20\\%$", "cw9_16_table.png"),
    (17, 137, "Last week, Jenny worked 4 days with the same working hours each day. This week, she worked 5 days with the working hours each day increased by $50\\%$.\n(a) Find the percentage change in the number of working days from last week to this week.\n(b) Let $h$ be the number of hours she worked each day last week.\n(i) Express the total number of hours worked this week in terms of $h$.\n(ii) Find the percentage change in the total number of hours worked from last week to this week.",
     "(a) $+25\\%$\n(b) (i) $7.5h$\n(ii) $+87.5\\%$"),
    (18, 138, "The expense of a household in May is $20\\%$ less than the expense in April while the expense in June is $60\\%$ higher than that in May. The expense in May is $\\$4000$.\n(a) Find the expenses in April and in June.\n(b) Find the overall percentage change in the expense from April to June.",
     "(a) April: $\\$5000$, June: $\\$6400$\n(b) $+28\\%$"),
    (19, 146, "The cost of a box of oranges is $\\$600$.\n(a) If it is sold at $\\$720$, find the percentage profit.\n(b) If it is sold at $\\$450$, find the percentage loss.",
     "(a) 20\\%\n(b) 25\\%"),
    (20, 146, "Tom buys a twin pack of phone covers at a price of $\\$150$. If the phone covers are sold at $\\$180$ each, find the percentage profit of selling each cover.", "140\\%"),
    (21, 147, "The cost of a pair of shoes is $\\$150$.\n(a) What is the selling price if it is sold at a profit of $80\\%$?\n(b) What is the selling price if it is sold at a loss of $80\\%$?",
     "(a) $\\$270$\n(b) $\\$30$"),
    (22, 147, "For each of the following, find the cost and the selling price of a T-shirt.\n(a) A T-shirt is sold to earn $\\$260$. A profit of $130\\%$ is made.\n(b) A T-shirt is sold to lose $\\$260$. A loss of $40\\%$ is made.",
     "(a) Cost = $\\$200$, selling price = $\\$460$\n(b) Cost = $\\$650$, selling price = $\\$390$"),
    (23, 148, "Mary sells her watch for $\\$700$ with a profit of $40\\%$. Find the cost of her watch and the profit.", "Cost = $\\$500$, Profit = $\\$200$"),
    (24, 148, "A hawker bought a carton of 75 oranges. 15 oranges are rotten and cannot be sold, while the others are sold at a price of $\\$6$ each. If a profit of $140\\%$ is made from the carton of oranges, find the cost of each orange.", "$\\$2$"),
    (25, 149, "Mary sells two handbags for $\\$495$ each. She gains $10\\%$ on one and loses $10\\%$ on the other. How much does she gain or lose overall after the two transactions?", "Loss $\\$10$"),
    (26, 156, "The marked price of a pen is $\\$30$. If Jayden buys 5 pens and saves $\\$15$, find the percentage discount on the pens.", "10\\%"),
    (27, 156, "In a sale, a discount of $15\\%$ is offered by the shop. If Sally pays $\\$272$ for buying a book, find the marked price of the book and its discount.", "Marked price = $\\$320$, discount = $\\$48$"),
    (28, 157, "The cost of a smart phone is $\\$4600$. If it is sold at a discount of $30\\%$ on its marked price, the profit is $\\$300$. Find its marked price.", "$\\$7000$"),
    (29, 157, "The cost of a tablet computer in a shop is $\\$800$. The shop wants to make a profit of $30\\%$ after giving a discount of $60\\%$ on the marked price.\n(a) What should be the marked price?\n(b) Find the profit of the shop if no discount is given.",
     "(a) $\\$2600$\n(b) $\\$1800$"),
    (30, 158, "The marked price of a phone is $\\$6900$, which is $130\\%$ higher than the cost.\n(a) Find the cost of the phone.\n(b) The phone is sold at a discount of $50\\%$ on its marked price.\n(i) Will a profit or a loss be made? Explain your answer.\n(ii) Find the percentage profit or percentage loss.",
     "(a) $\\$3000$\n(b) (i) Profit\n(ii) Percentage profit = 15\\%"),
]
for row in cw_rows:
    qn, pg, st, an = row[:4]
    fig = row[4] if len(row) > 4 else None
    sa(K, N, qn, pg, "Classwork", st, an, fig=fig, title_num=f"#9.{qn}")

# ==================== 09.06 Concept Check (1 - 16) ====================
N = "09.06 Concept Check"
K = "concept_check"
cc_idx = 0


def add_cc(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cc_idx
    cc_idx += 1
    cb.add(K, N, cc_idx, pg, "Concept Check", qtype, st, an,
           options=options, correct=correct, figure=figure)


add_cc(116, "single_choice", "[CC1 #1] Referring to the above situation, the percentage of the students who are girls is $40\\%$. The corresponding expression is",
       "B", ["$\\frac{30}{12} \\times 100\\%$", "$\\frac{12}{30} \\times 100\\%$", "$\\frac{30}{12} \\times 40\\%$", "$\\frac{12}{30} \\times 40\\%$"], 2)
add_cc(117, "short_answer", "[CC2 #1] Fill in the blanks. Expression: $\\frac{30}{120} \\times 100\\% = 25\\%$; meaning: $25\\%$ of 120 is 30. Complete the part-whole relation and the question.",
       "Part = 30, whole = 120; What percentage of 120 is 30?", figure="cc2_table.png")
add_cc(117, "short_answer", "[CC2 #2] Fill in the blanks. Expression: $\\frac{32}{80} \\times 100\\% = 40\\%$. Complete the meaning, the part-whole relation and the question.",
       "40\\% of 80 is 32. Part = 32, whole = 80. What percentage of 80 is 32?", figure="cc2_table.png")
add_cc(117, "short_answer", "[CC2 #3] Fill in the blanks. Meaning: $75\\%$ of 40 is 30. Complete the expression, the part-whole relation and the question.",
       "$\\frac{30}{40} \\times 100\\% = 75\\%$; Part = 30, whole = 40. What percentage of 40 is 30?", figure="cc2_table.png")
add_cc(119, "short_answer", "[CC3 #1] A group of workers is divided into groups A and B. Group A has 18 men and 42 women while group B has 8 men and 32 women. Fill in the information in the following table.",
       "Group A: Men 18, Women 42; Group B: Men 8, Women 32", figure="cc3_table.png")
add_cc(120, "short_answer", "[CC4 #1] In a school, $60\\%$ of the students are boys. What percentage of the students are girls?", "40\\%", figure="cc4_q1.png")
add_cc(120, "short_answer", "[CC4 #2] Paul drank $30\\%$ of the bottle of juice. What percentage of the bottle of juice is left?", "70\\%", figure="cc4_q2.png")
add_cc(130, "single_choice", "[CC5 #1] Determine whether the following statement is true or false. 'For a fixed original value, the higher the increase, the higher is the percentage increase.'",
       "True", ["True", "False"], 1)
add_cc(130, "single_choice", "[CC5 #2] The formula on p.9.24 can be rewritten as which of the following expressions?",
       "B", ["Original value = $\\frac{\\text{Original value} - \\text{New value}}{\\text{Percentage increase}} \\times 100\\%$",
             "Original value = $\\frac{\\text{New value} - \\text{Original value}}{\\text{Percentage increase}} \\times 100\\%$",
             "None of the above"], 2)
add_cc(132, "single_choice", "[CC6 #1] John gets a salary increase of $40\\%$ while Peter gets a salary increase of $45\\%$. Who has a larger salary increase?",
       "C", ["John", "Peter", "Cannot be determined"], 3)
add_cc(133, "single_choice", "[CC7 #1] Which of the following are true?\nI. Original value = $\\frac{\\text{Decrease}}{\\text{Percentage decrease}}$\nII. Percentage decrease = $\\frac{\\text{Original value} - \\text{New value}}{\\text{Original value}} \\times 100\\%$\nIII. New value = Original value $-$ Decrease\nIV. Decrease = Original value $\\times$ Percentage decrease",
       "D", ["I and III only", "I, II and IV only", "II, III and IV only", "I, II, III and IV"], 4)
add_cc(145, "short_answer", "[CC8 #1] The percentage loss is an example of percentage decrease. Match the corresponding quantities: Cost, Loss, Percentage loss, Selling price with Original value, Decrease, Percentage decrease, New value.",
       "Cost $\\to$ Original value; Loss $\\to$ Decrease; Percentage loss $\\to$ Percentage decrease; Selling price $\\to$ New value", figure="cc8_q1.png")
add_cc(145, "short_answer", "[CC8 #2] Complete the flow charts by matching the corresponding quantities.\n(a) the loss flow chart\n(b) the profit flow chart",
       "(a) Cost $-$ Loss = Selling price; $\\times$ Percentage loss; $\\times (1 - \\text{Percentage loss})$\n(b) Cost $+$ Profit = Selling price; $\\times$ Percentage profit; $\\times (1 + \\text{Percentage profit})$", figure="cc8_q2.png")
add_cc(149, "single_choice", "[CC9 #1] Determine whether each of the following statements is true or false.\n(a) A percentage loss must not be greater than $100\\%$.\n(b) A percentage profit can be smaller than $0\\%$.\n(c) A percentage profit can be greater than $100\\%$.",
       "A", ["True, False, True", "False, True, False", "True, True, False", "False, False, True"], 1)
add_cc(155, "short_answer", "[CC10 #1] Complete the flow chart by matching the corresponding quantities.",
       "$\\times$ Percentage discount; Marked price $-$ Discount = Selling price; $\\times (1 - \\text{Percentage discount})$", figure="cc10_q1.png")
add_cc(155, "short_answer", "[CC10 #2] If the selling price is $25\\%$ less than the marked price, determine whether each of the following is true or false.\n(a) A discount of $75\\%$ is given.\n(b) The percentage discount is $25\\%$.\n(c) The discount is $25\\%$ off.\n(d) The marked price is $75\\%$ more than the selling price.",
       "(a) False\n(b) True\n(c) True\n(d) False")

# ==================== 09.07 Discussion Corner (1 - 9) ====================
N = "09.07 Discussion Corner"
K = "discussion_corner"
dc_rows = [
    (1, 124, "short_answer", "[DC1 #1] In a group of 50 students, $20\\%$ of them only borrowed English books, $50\\%$ of them only borrowed Chinese books and a certain number of students borrowed both English and Chinese books.\n(a) Find the number of students who only borrowed English books.\n(b) Find the number of students who only borrowed Chinese books.",
     "(a) 10\n(b) 25"),
    (2, 124, "short_answer", "[DC1 #2] Find all possible numbers of students who borrowed both English books and Chinese books.", "Any integer between 1 and 15"),
    (3, 124, "short_answer", "[DC1 #3] According to the above discussion, what is the maximum possible number of students who borrowed both English books and Chinese books?", "15"),
    (4, 135, "short_answer", "[DC2 #1] The salaries of Mr. Chan and Mr. Wong are $\\$20\\ 000$ and $\\$40\\ 000$ respectively. Their bosses want to give them a pay rise: Plan A: increase by $\\$3000$; Plan B: increase by $10\\%$. Which plan does Mr. Chan choose to have a greater increase in his salary?", "Plan A"),
    (5, 135, "short_answer", "[DC2 #2] Does Mr. Wong choose the same plan as Mr. Chan? Explain your answer.", "No"),
    (6, 139, "short_answer", "[DC3 #4] In a school of 880 students, the number of students using smart phones is $20\\%$ more than the number of students not using smart phones. How many students use and how many students do not use smart phones?",
     "Number of students using smart phones = 480; Number of students not using smart phones = 400"),
    (7, 159, "short_answer", "[DC4 #1] In a 'buy 3 get 1 free' promotion, John pays for 3 shirts at $\\$100$ each and gets one extra shirt free. How much money does John save? Find the percentage discount he gets.", "$\\$100$; 25\\%"),
    (8, 159, "short_answer", "[DC4 #2] Peter pays for 6 ties at $\\$70$ each and gets 2 extra ties free. How much money does Peter save? Find the percentage discount he gets.", "$\\$140$; 25\\%"),
    (9, 159, "short_answer", "[DC4 #3] Mary pays for 4 dresses at $\\$220$ each and gets one extra dress free. How much money does Mary save? Find the percentage discount she gets.", "$\\$220$; 20\\%"),
]
for qn, pg, qt, st, an in dc_rows:
    cb.add(K, N, qn, pg, "Discussion Corner", qt, st, an)

# ==================== 09.08 Consolidation (1 - 16) ====================
N = "09.08 Consolidation"
K = "consolidation"
cs_idx = 0


def add_cs(pg, st, an, figure=None):
    global cs_idx
    cs_idx += 1
    cb.add(K, N, cs_idx, pg, "Consolidation", "short_answer", st, an, figure=figure)


add_cs(124, "[C1 #1] A box contained 120 cupcakes. Ken ate 36 cupcakes. What percentage of the cupcakes were left?", "70\\%")
add_cs(124, "[C1 #2] In a group of 96 students, $75\\%$ of the students are in a swimming team. For those in the swimming team, $25\\%$ of them are boys. How many girls in the group are in the swimming team?", "54")
add_cs(124, "[C1 #3] A college has $30\\%$ overseas students. Of the overseas students, $20\\%$ are female. There are 132 male overseas students. How many students are there in the college?", "550")
add_cs(124, "[C1 #4] The following table shows the numbers of students who like and do not like playing table tennis. Boys: Like 125, Do not like 75. Girls: Like 100, Do not like 60. Tina says there are more boys who like playing table tennis than girls. Mike says the percentage of boys who like playing table tennis is the same as that of girls who like playing table tennis. Do you agree? Explain your answer.",
       "Yes", figure="cons1_q4.png")
add_cs(135, "[C2 #1] A metal rod is heated to expand. If the length of the rod increases by 3 cm to 123 cm, find the percentage increase in the length of the rod.", "2.5\\%")
add_cs(135, "[C2 #2] Tom and Jack both break their swimming records. Tom's record improves from 3 minutes to 2.5 minutes. Jack's record improves from 5 minutes to 4 minutes and 12 seconds. In terms of percentage, who has a better improvement?", "Tom")
add_cs(139, "[C3 #1] The temperatures during a day in Melbourne are given below: 8 a.m. $20^\\circ$C, noon $24^\\circ$C, 4 p.m. $20^\\circ$C, 8 p.m. ?, midnight $16^\\circ$C.\n(a) Find the percentage increase in the temperature from 8 a.m. to noon.\n(b) If the percentage decrease in temperature from noon to 4 p.m. is the same as the percentage decrease in temperature from 8 p.m. to midnight, find the temperature at 8 p.m.",
       "(a) 20\\%\n(b) 19.2^\\circ\\text{C}", figure="cons3_q1.png")
add_cs(139, "[C3 #2] The following table shows the populations of a city in different years: 2012 300 000, 2013 400 000, 2014 350 000, 2015 ?, 2016 281 750.\n(a) Find the percentage change in the population from 2013 to 2014.\n(b) If the percentage change in the population from 2015 to 2016 is the same as the percentage change in the population from 2013 to 2014, find the population in 2015.",
       "(a) $-12.5\\%$\n(b) 322 000", figure="cons3_q2.png")
add_cs(139, "[C3 #3] Overall percentage profit = 5\\%.", "Overall percentage profit = 5\\%")
add_cs(150, "[C4 #1] Mr. Chan buys a painting for $\\$2000$. He then sells the painting to Mr. Lee at a profit of $25\\%$. At what price should Mr. Lee sell the painting if he wants to make a profit of $25\\%$?", "$\\$3125$")
add_cs(150, "[C4 #2] Susan buys a vase for $\\$4000$. She sells it to Mary at a loss of $20\\%$. At what price should Mary sell the vase if she wants to make a profit of $20\\%$?", "$\\$3840$")
add_cs(150, "[C4 #3] John buys two cars at the prices of $\\$450\\ 000$ and $\\$250\\ 000$ respectively. He sells the first car at a profit of $\\$60\\ 000$ and the second car at a loss of $10\\%$. Find his overall percentage of profit or loss.", "Overall percentage profit = 5\\%")
add_cs(150, "[C4 #4] Both shop A and shop B are selling dresses and each dress costs $\\$50$. Day 1: Shop A sells 5 dresses at $\\$100$ each; Shop B sells 3 dresses at $\\$180$ each. Day 2: Shop A sells 5 dresses at $\\$80$ each; Shop B sells 3 dresses at a profit of $20\\%$. Day 3: Shop A sells 5 dresses at $\\$50$ each; Shop B sells 3 dresses at a loss of $20\\%$.\n(a) Complete the table of profit/loss.\n(b) Which shop is doing better? Explain your answer.",
       "(a) Day 1: Shop A gain $\\$250$, Shop B gain $\\$390$; Day 2: Shop A gain $\\$150$, Shop B gain $\\$30$; Day 3: Shop A $\$0$, Shop B loss $\\$30$; Overall: Shop A gain $\\$400$, Shop B gain $\\$390$\n(b) Shop A")
add_cs(159, "[C5 #1] Both department stores A and B offer a sale. Department store A: a watch marked $\\$40$ sold at $\\$30$. Department store B: shoes marked $\\$300$ sold at $\\$170$. Which department store offers a greater discount?", "Department store B", figure="cons5_q1.png")
add_cs(159, "[C5 #2] Peter buys 2 economy class plane tickets of the same selling price at a discount of $30\\%$ and he pays $\\$8400$. Find the marked price of one ticket.", "$\\$6000$")
add_cs(159, "[C5 #3] The cost of a printer is $\\$880$. If its marked price is $40\\%$ higher than its cost and it is sold at a discount of $20\\%$, find the profit.", "$\\$105.6$")

# ==================== 09.09 Exercise 9.1 (1 - 32) ====================
N = "09.09 Exercise 9.1"
K = "ex9_1"
ex91 = [
    (1, 125, "Warm-up", "Fill in the blank for each of the following.\n(a) ____\\% of 100 is 25.\n(b) ____\\% of 250 is 100.\n(c) ____\\% of 475 is 304.\n(d) ____\\% of 1350 is 972.", "(a) 25\n(b) 40\n(c) 64\n(d) 72", None),
    (2, 125, "Warm-up", "Fill in the blank for each of the following.\n(a) $30\\%$ of 200 is ____.\n(b) $45\\%$ of 420 is ____.\n(c) $36\\%$ of 550 is ____.\n(d) $68\\%$ of 1320 is ____.", "(a) 60\n(b) 189\n(c) 198\n(d) 897.6", None),
    (3, 125, "Warm-up", "Fill in the blank for each of the following.\n(a) $15\\%$ of ____ is 75.\n(b) $42\\%$ of ____ is 273.\n(c) $38\\%$ of ____ is 250.8.\n(d) $25.5\\%$ of ____ is 321.3.", "(a) 500\n(b) 650\n(c) 660\n(d) 1260", None),
    (4, 125, "Level 1", "What percentage of 75 is 15?", "20\\%", None),
    (5, 125, "Level 1", "What percentage of 96 is 12?", "12.5\\%", None),
    (6, 125, "Level 1", "360 students voted in a student union election. If there is a total of 600 students, find the percentage of students who voted.", "60\\%", None),
    (7, 125, "Level 1", "A car park has a total of 350 red taxis and blue taxis. If there are 105 red taxis, find the percentage of the taxis that are red.", "30\\%", None),
    (8, 125, "Level 1", "In a plane that carries 120 passengers, 84 passengers are local residents and the rest are foreigners. Find the percentage of foreigners.", "30\\%", None),
    (9, 125, "Level 1", "In a youth club of 150 members, 90 of them are short-sighted. Find the percentage of members that are not short-sighted.", "40\\%", None),
    (10, 125, "Level 1", "Mrs. Li has 105 eggs. $20\\%$ of the eggs are rotten. Find the number of rotten eggs.", "21", None),
    (11, 126, "Level 1", "There is 750 mL of orange juice. John drinks $40\\%$ of the juice. Find the volume of orange juice that John drinks.", "300 mL", None),
    (12, 126, "Level 1", "In a cargo, there are 525 mobile phones. If $32\\%$ of them were made in Korea, find the number of mobile phones that were not made in Korea.", "357", None),
    (13, 126, "Level 1", "Mandy has $\\$50$. She used $16\\%$ of her money to buy a glass of milk. Find the amount remaining.", "$\\$42$", None),
    (14, 126, "Level 1", "Gloria downloaded 1230 files from a website, which was $82\\%$ of the total number of files. Find the total number of files.", "1500", None),
    (15, 126, "Level 1", "It is given that $5\\%$ of the mobile phones produced by a manufacturer are defective. If 180 mobile phones are defective, find the number of mobile phones produced by the manufacturer.", "3600", None),
    (16, 126, "Level 1", "In a university, $25\\%$ of the students live in Kowloon and the rest live in Hong Kong Island and the New Territories. If 8400 students from the university live in Hong Kong Island and the New Territories, find the total number of students in the university.", "11 200", None),
    (17, 126, "Level 1", "The monthly salary of Joe is $\\$15\\ 000$. The monthly salary of Ken is $240\\%$ of that of Joe. Find the monthly salary of Ken.", "$\\$36\\ 000$", None),
    (18, 126, "Level 1", "When a number is added to 12, the original number is $70\\%$ of the new number. Find the original number.", "28", None),
    (19, 126, "Level 1", "In a society of 40 members, 6 of the members are left-handed.\n(a) Find the percentage of left-handed members.\n(b) If 10 more members join the club and 4 of them are left-handed, find the percentage of left-handed members.", "(a) 15\\%\n(b) 20\\%", None),
    (20, 126, "Level 1", "In a group of 525 workers, $76\\%$ of them are men. How many more men are there than women?", "273", None),
    (21, 126, "Level 1", "Complete the following table.\nWhole / Part / Percentage of a part:\n(a) 2 km / 300 m / ____\n(b) 4 kg / ____ g / 12\\%\n(c) ____ cm / 8 mm / 2\\%\n(d) 0.2 m$^2$ / 300 cm$^2$ / ____\n(e) 4 cm$^3$ / 960 mm$^3$ / 24\\%\n(f) 3.2 minutes / 48 seconds / 25\\%",
     "(a) 15\\%\n(b) 480\n(c) 40\n(d) 15\\%\n(e) 24\\%\n(f) 25\\%", "ex9_1_q21.png"),
    (22, 127, "Level 2", "The table below shows the numbers of teenager members and adult members playing football and badminton in a sports club. Teenager: Football 24, Badminton 16. Adult: Football 20, Badminton 20. Suppose that each person can play one activity only.\n(a) What percentage of the teenagers play football?\n(b) What percentage of the members in the sports club play badminton?\n(c) What percentage of the members in the sports club are teenagers who do not play football?",
     "(a) 60\\%\n(b) 20\\%\n(c) 20\\%", "ex9_1_q22.png"),
    (23, 127, "Level 2", "In a hospital of 300 patients, $60\\%$ are male and $30\\%$ of the male patients are teenagers. Find the number of teenage male patients in the hospital.", "54", None),
    (24, 127, "Level 2", "In a company, $30\\%$ of the employees live in Hong Kong Island, $40\\%$ of them live in the New Territories and the rest live in Kowloon. If 81 employees live in Kowloon, find the number of employees in the company.", "270", None),
    (25, 127, "Level 2", "Katy has typed $15\\%$ of a document. If she has typed 90 words, find the number of words she has not typed.", "510", None),
    (26, 127, "Level 2", "There are 60 books on a bookshelf. $40\\%$ of them are novels and the rest are comics.\n(a) Find the number of comics on the bookshelf.\n(b) If $75\\%$ of the comics are written in Chinese, find the number of comics that are not written in Chinese.", "(a) 36\n(b) 9", None),
    (27, 127, "Level 2", "There are some red marbles and blue marbles in a bag. The number of red marbles is 3 times that of the blue marbles. What percentage of the marbles are blue marbles?", "25\\%", None),
    (28, 127, "Level 2", "A building has 550 flats. Of the flats, $60\\%$ are designed for offices and the rest are designed for warehouses. Now, $20\\%$ of the offices are empty.\n(a) Find the number of offices in the building that are empty.\n(b) If $30\\%$ of the flats are empty, find the percentage of the warehouses that are empty.", "(a) 66\n(b) 45\\%", None),
    (29, 127, "Level 2", "A restaurant offers 3 set meals, A, B and C. On a certain day, $45\\%$ of customers ordered meal A, $25\\%$ of customers ordered meal B, and the rest ordered meal C. Among the customers who ordered meal C, $25\\%$ are male. If 54 female customers ordered meal C, find the number of customers on that day.", "240", None),
    (30, 128, "Level 1", "In a car park, $32\\%$ of the cars are made in Europe, $37\\%$ of the cars are made in Japan, and the rest are made in China. The number of cars made in Japan is greater than that made in China by 12. Find the number of cars made in Europe in the car park.", "64", None),
    (31, 128, "Level 1", "A theatre is divided into two zones, X and Y. $48\\%$ of the seats are in zone X and zone X has 24 VIP seats. If $4\\%$ of the seats in zone X are VIP seats, find the number of seats in each of the following.\n(a) Zone X of the theatre\n(b) Zone Y of the theatre", "(a) 600\n(b) 650", None),
    (32, 128, "Level 2", "A bag contains 85 marbles. $40\\%$ of them are yellow and the rest are red.\n(a) Find the numbers of yellow marbles and red marbles.\n(b) If more yellow marbles are put into the bag, the percentage of red marbles in the bag becomes $34\\%$. Find the number of yellow marbles that are put into the bag.", "(a) Yellow marbles: 34, red marbles: 51\n(b) 65", None),
]
for qn, pg, lv, st, an, fig in ex91:
    sa(K, N, qn, pg, lv, st, an, fig=fig)

# ==================== 09.10 Exercise 9.2 (1 - 31) ====================
N = "09.10 Exercise 9.2"
K = "ex9_2"
ex92 = [
    (1, 140, "Warm-up", "Find the percentage increase in each of the following.\n(a) Increase 100 by 170\n(b) Increase from 100 to 170\n(c) Increase 500 by 700\n(d) Increase from 500 to 700", "(a) 170\\%\n(b) 70\\%\n(c) 140\\%\n(d) 40\\%", None),
    (2, 140, "Warm-up", "Find the percentage decrease in each of the following.\n(a) Decrease 100 by 70\n(b) Decrease from 100 to 70\n(c) Decrease 500 by 25\n(d) Decrease from 500 to 25", "(a) 70\\%\n(b) 30\\%\n(c) 5\\%\n(d) 95\\%", None),
    (3, 140, "Warm-up", "Complete the following table.\nOriginal value / New value / Increase / Percentage increase:\n(a) 150 / ____ / 3 / ____\n(b) 240 / 288 / ____ / ____\n(c) ____ / 750 / 150 / ____\n(d) 460 / ____ / ____ / 70\\%",
     "(a) 153; 2\\%\n(b) 48; 20\\%\n(c) 600; 25\\%\n(d) 782; 322", "ex9_2_q03.png"),
    (4, 140, "Warm-up", "Complete the following table.\nOriginal value / New value / Decrease / Percentage decrease:\n(a) 300 / ____ / 75 / ____\n(b) 400 / 340 / ____ / ____\n(c) 1000 / 750 / 250 / ____\n(d) 450 / 378 / 72 / 16\\%",
     "(a) 225; 25\\%\n(b) 60; 15\\%\n(c) 25\\%\n(d) 378; 72", "ex9_2_q04.png"),
    (5, 140, "Level 1", "If 20 is added to 500, find the percentage increase.", "4\\%", None),
    (6, 140, "Level 1", "If 15 is subtracted from 300, find the percentage decrease.", "5\\%", None),
    (7, 140, "Level 1", "A bottle contains 350 mL of juice originally. 49 mL of juice is added into the bottle. Find the percentage increase in the amount of juice.", "14\\%", None),
    (8, 140, "Level 1", "There is 520 cm$^3$ of water in a tank. If 234 cm$^3$ of the water leaks out, find the percentage decrease in the volume of the water.", "45\\%", None),
    (9, 140, "Level 1", "The number of juvenile crimes has increased from 650 to 793. Find the percentage increase in the number of juvenile crimes.", "22\\%", None),
    (10, 141, "Level 1", "Country X had 720 hill fires last year. This year, it has 612 hill fires. Find the percentage decrease in the number of hill fires.", "15\\%", None),
    (11, 141, "Level 1", "The price of a pair of shoes increases by $\\$120$ to $\\$920$. Find the percentage increase in the price of the pair of shoes.", "15\\%", None),
    (12, 141, "Level 1", "The respective electricity bills of the Chan family in September and October are $\\$850$ and $\\$578$. Find the percentage decrease in the electricity bills of the Chan family from September to October.", "32\\%", None),
    (13, 141, "Level 1", "This month, an officer receives an $8\\%$ bonus on his monthly salary. If his monthly salary is $\\$25\\ 600$, how much does the officer receive this month?", "$\\$27\\ 648$", None),
    (14, 141, "Level 1", "Jacky breaks his 100 m running record. His new record is $8\\%$ less than his original record. If Jacky's original record was 12.5 s, find his new record.", "11.5 s", None),
    (15, 141, "Level 1", "Oscar got a promotion with an increase of $\\$2197$ in his salary. If the percentage increase in Oscar's salary was $13\\%$, find his salaries before and after the promotion.", "Before: $\\$16\\ 000$, after: $\\$19\\ 907$", None),
    (16, 141, "Level 1", "Susan is trying to eat less sugar in her diet. Her sugar intake is reduced by 16 290 mg a day. If Susan has a $45\\%$ decrease in sugar intake, find her sugar intake before and after the change in diet.", "Before: 36 200 mg, after: 19 910 mg", None),
    (17, 141, "Level 1", "The value of a fund increases by $12\\%$ to $\\$84$. Find the value of the fund before the increase.", "$\\$75$", None),
    (18, 141, "Level 1", "The number of influenza-like illnesses is $93\\%$ less after winter influenza season. If the number of influenza-like illnesses after winter influenza season is 14, find the number of influenza-like illnesses before winter influenza season.", "200", None),
    (19, 141, "Level 1", "Complete the following table.\nOriginal value / New value / Change / Percentage change:\n(a) 3.5 m / ____ / 7 cm / +2\\%\n(b) 3000 mL / 0.27 L / ____ / -91\\%\n(c) ____ / 0.57 g / -30 mg / -5\\%\n(d) $\\$450$ / ____ / +$\\$72$ / +16\\%\n(e) ____ / ____ / $-6^\\circ$C / -24\\%\n(f) ____ / 360 lb / 110 lb / +44\\%",
     "(a) 357 cm\n(b) $-2730$ mL\n(c) 600 mg\n(d) $\\$522$\n(e) $25^\\circ$C, $19^\\circ$C\n(f) 250 lb", "ex9_2_q19.png"),
    (20, 142, "Level 1", "The numbers of underemployed persons in 2014, 2015 and 2016 are 580 000, 522 000 and 542 880 respectively. Find the percentage change in the number of underemployed persons\n(a) from 2014 to 2015,\n(b) from 2015 to 2016.", "(a) $-10\\%$\n(b) $+4\\%$", None),
    (21, 142, "Level 1", "The storage of a reservoir in April is 150 000 m$^3$. Its storage has a decrease of 27 000 m$^3$ in May while its storage has an increase of 18 450 m$^3$ in June. Find the percentage change in the storage\n(a) from April to May,\n(b) from May to June.", "(a) $-18\\%$\n(b) $+15\\%$", None),
    (22, 142, "Level 2", "Spring A was stretched from 45 mm to 61.2 mm while spring B was stretched from 55 mm to 71.5 mm.\n(a) Find the percentage increase in the length of spring A.\n(b) Which spring had a higher percentage increase in length?", "(a) 36\\%\n(b) Spring A", None),
    (23, 142, "Level 2", "The length of metal rod A was reduced from 60 cm to 55.5 cm while the length of metal rod B was reduced from 1 m to 95 cm. Which metal rod had a larger percentage decrease in length?", "Metal rod A", None),
    (24, 142, "Level 2", "Helen is $10\\%$ taller than Rachel. It is given that Helen is 165 cm tall.\n(a) Find the height of Rachel.\n(b) If Mandy is $10\\%$ shorter than Helen, are Mandy and Rachel of the same height? Explain your answer.", "(a) 150 cm\n(b) No", None),
    (25, 142, "Level 2", "In July, a theme park sold 1250 annual passes at $\\$3300$ each.\n(a) Find the income from selling annual passes in July.\n(b) On 1st August, the theme park increased the price of an annual pass by $\\$330$. The number of annual passes sold was 1000 in August. Find the percentage change in the income from selling annual passes from July to August.", "(a) $\\$4\\ 125\\ 000$\n(b) $-12\\%$", None),
    (26, 142, "Level 2", "John's hourly wage has increased by $40\\%$ and the number of his daily working hours has decreased from 8 hours to 6 hours.\n(a) Find the percentage change in the number of his daily working hours.\n(b) Let $\\$x$ be the original hourly wage.\n(i) Express the new hourly wage in terms of $x$.\n(ii) Find the percentage change in his daily income.", "(a) $-25\\%$\n(b) (i) $1.4x$\n(ii) $+5\\%$", None),
    (27, 143, "Level 2", "The salary of Mr. Chan increased by $20\\%$ from 2014 to 2015 and decreased by $15\\%$ from 2015 to 2016. The salary of Mr. Chan in 2015 was $\\$9000$.\n(a) Find Mr. Chan's salaries in 2014 and 2016.\n(b) Find the overall percentage change in his salary from 2014 to 2016.", "(a) 2014: $\\$7500$, 2016: $\\$7650$\n(b) $+2\\%$", None),
    (28, 143, "Level 2", "In a school of 630 students, the number of girls is $10\\%$ more than the number of boys. Find the number of boys.", "300", None),
    (29, 143, "Level 2", "Consider a triangle of height 20 cm and base 30 cm. For each of the following, find the percentage increase in the area of the triangle.\n(a) Its base increases by $10\\%$.\n(b) Its height increases by $10\\%$.\n(c) Both its base and height increase by $10\\%$.", "(a) 10\\%\n(b) 10\\%\n(c) 21\\%", None),
    (30, 143, "Level 2", "In a club, there are 40 gold members and $x$ silver members. The club has enrolled more members such that it now has $20\\%$ more gold members and $60\\%$ more silver members.\n(a) Find the new number of gold members.\n(b) (i) Express the new number of silver members in terms of $x$.\n(ii) Now, the number of gold members is equal to the number of silver members. Find $x$.", "(a) 48\n(b) (i) $1.6x$\n(ii) 30", None),
    (31, 143, "Challenging", "The pie chart shows how Jason spent pocket money last month: Meals $50\\%$, Savings $20\\%$, Entertainment $20\\%$, Transportation $10\\%$. This month, the amount of money spent on meals increased by $10\\%$. Suppose Jason's pocket money is $\\$1200$ each month.\n(a) (i) Find the amount of money spent on meals this month.\n(ii) Find the percentage of Jason's pocket money spent on meals this month.\n(b) It is known that this month, Jason spent the same amount of money on transportation and entertainment as last month. Find the percentage change in the amount of savings from last month to this month.",
     "(a) (i) $\\$660$\n(ii) 55\\%\n(b) $-25\\%$", "ex9_1_q31.png"),
]
for qn, pg, lv, st, an, fig in ex92:
    sa(K, N, qn, pg, lv, st, an, fig=fig)

# ==================== 09.11 Exercise 9.3 (1 - 30) ====================
N = "09.11 Exercise 9.3"
K = "ex9_3"
ex93 = [
    (1, 151, "Warm-up", "For each of the following, find the percentage profit.\n(a) Cost = $\\$20$, profit = $\\$5$\n(b) Cost = $\\$25$, selling price = $\\$40$\n(c) Profit = $\\$4$, selling price = $\\$24$", "(a) 25\\%\n(b) 60\\%\n(c) 20\\%"),
    (2, 151, "Warm-up", "For each of the following, find the percentage loss.\n(a) Cost = $\\$30$, loss = $\\$9$\n(b) Cost = $\\$35$, selling price = $\\$7$\n(c) Loss = $\\$8$, selling price = $\\$24$", "(a) 30\\%\n(b) 80\\%\n(c) 25\\%"),
    (3, 151, "Warm-up", "Suppose the percentage profit is $25\\%$.\n(a) If the cost is $\\$20$, find the selling price.\n(b) If the profit is $\\$2$, find the cost.\n(c) If the selling price is $\\$15$, find the cost.", "(a) $\\$25$\n(b) $\\$8$\n(c) $\\$12$"),
    (4, 151, "Warm-up", "Suppose the percentage loss is $40\\%$.\n(a) If the cost is $\\$40$, find the selling price.\n(b) If the loss is $\\$8$, find the cost.\n(c) If the selling price is $\\$30$, find the cost.", "(a) $\\$24$\n(b) $\\$20$\n(c) $\\$50$"),
    (5, 151, "Level 1", "A toy costs $\\$70$. If $\\$21$ is gained from selling it, find the percentage profit.", "30\\%"),
    (6, 151, "Level 1", "A knife costs $\\$90$. If $\\$63$ is lost from selling it, find the percentage loss.", "70\\%"),
    (7, 151, "Level 1", "The cost of a hair dryer is $\\$110$. If it is sold for $\\$121$, find the percentage profit.", "10\\%"),
    (8, 151, "Level 1", "The cost of a blender is $\\$245$. If it is sold for $\\$147$, find the percentage loss.", "40\\%"),
    (9, 151, "Level 1", "Lily sells a blouse for $\\$232$ and a profit of $\\$72$ is made. Find the cost and the percentage profit of selling the blouse.", "Cost = $\\$160$, percentage profit = 45\\%"),
    (10, 151, "Level 1", "Ken sells an LED lamp for $\\$364$ and a loss of $\\$91$ is made. Find the cost and the percentage loss of selling the LED lamp.", "Cost = $\\$455$, percentage loss = 20\\%"),
    (11, 152, "Level 1", "The cost of a graphing calculator is $\\$575$. If a profit of $36\\%$ is made, what is the selling price of the graphing calculator?", "$\\$782$"),
    (12, 152, "Level 1", "The cost of a heater is $\\$775$. Find the selling price of the heater if a loss of $28\\%$ is made.", "$\\$558$"),
    (13, 152, "Level 1", "A smart watch is sold to make a profit of $155\\%$. If the profit is $\\$2790$, find the cost and the selling price of the smart watch.", "Cost = $\\$1800$, selling price = $\\$4590$"),
    (14, 152, "Level 1", "A visualizer is sold at a loss of $12\\%$. If the loss is $\\$576$, find the cost and the selling price of the visualizer.", "Cost = $\\$4800$, selling price = $\\$4224$"),
    (15, 152, "Level 1", "Philip sells his laptop computer for $\\$7560$ at a $44\\%$ profit. Find the cost of the laptop computer and the profit.", "Cost = $\\$5250$, profit = $\\$2310$"),
    (16, 152, "Level 1", "Cathy sells her backpack for $\\$1173$ with an $8\\%$ loss. Find the cost of her backpack and the loss.", "Cost = $\\$1275$, loss = $\\$102$"),
    (17, 152, "Level 1", "Joey buys a vase for $\\$15\\ 200$ and sells it to Smith at a profit of $20\\%$.\n(a) How much does Smith pay for the vase?\n(b) If Smith sells it for $\\$23\\ 712$, find the percentage profit.", "(a) $\\$18\\ 240$\n(b) 30\\%"),
    (18, 152, "Level 1", "A shop sells an LED television for $\\$6532$ at a percentage profit of $15\\%$.\n(a) Find the profit of selling the LED television.\n(b) If Ronnie buys it from the shop and sells it to Daisy at the same profit gained by the shop, how much does Daisy pay?", "(a) $\\$852$\n(b) $\\$7384$"),
    (19, 152, "Level 1", "Sarah sold an antique car to Betty for $\\$88\\ 500$ at a loss of $37.5\\%$.\n(a) Find the price that Sarah paid for the antique car.\n(b) If Betty sold the antique car to Tracy at a profit of $60\\%$, how much did Tracy pay?", "(a) $\\$141\\ 600$\n(b) $\\$141\\ 600$"),
    (20, 152, "Level 2", "The cost of a wireless keyboard is $\\$370$. If the selling price of 4 keyboards is $\\$1258$, find the percentage loss of selling each keyboard.", "15\\%"),
    (21, 152, "Level 1", "The price of each share of a stock is now $\\$48.5$. Henry buys 5000 shares of the stock at this price and all shares are sold at a certain preset price, expecting to earn $\\$97\\ 000$. (Stock handling fee is not considered.)\n(a) What is the preset price of each share?\n(b) Henry claims that the percentage profit of selling half of the shares equals the percentage profit of selling all shares. Do you agree? Explain your answer.", "(a) $\\$67.9$\n(b) Yes"),
    (22, 153, "Level 1", "Mr. Lee makes 40 umbrellas. 15 broken umbrellas cannot be sold and the rest are sold at a price of $\\$38.4$ each. If a profit of $20\\%$ is made from selling all the umbrellas, find the cost of making an umbrella.", "$\\$20$"),
    (23, 153, "Level 1", "Joseph sells two mobile phones for $\\$4860$ each. He gains $80\\%$ on one and loses $80\\%$ on the other. How much does he gain or lose after the two transactions?", "Lose $\\$17\\ 280$"),
    (24, 153, "Level 1", "Ivy sells two bags for $\\$960$ each. She gains $20\\%$ on one but loses $20\\%$ overall. Find the percentage loss of selling the other bag.", "40\\%"),
    (25, 153, "Level 1", "If a recorder is sold at $\\$1190$, then the percentage loss is $15\\%$. Find the selling price of the recorder if the percentage loss is reduced to $5\\%$.", "$\\$1330$"),
    (26, 153, "Level 1", "The costs of motor X and motor Y are $\\$8000$ and $\\$7000$ respectively. Motor X is sold at a percentage profit of $20\\%$ while motor Y is sold at a percentage loss of $25\\%$.\n(a) Find the profit of selling motor X.\n(b) Find the overall percentage profit or percentage loss of selling the motors.", "(a) $\\$1600$\n(b) Overall percentage loss = 1\\%"),
    (27, 153, "Level 1", "In a cosmetic store, the cost of a perfume consists of two parts, production fee and sales commission fee. The production fee is $\\$144$. A saleswoman sells the perfume to a customer for $\\$560$. If $10\\%$ of the selling price will be considered as the commission fee to the saleswoman, find\n(a) the amount of the sales commission fee,\n(b) the percentage profit of selling the perfume.", "(a) $\\$56$\n(b) 180\\%"),
    (28, 153, "Level 1", "A newspaper stall has 600 newspapers. It is given that each newspaper is sold at $\\$7$ with a profit of $75\\%$.\n(a) Find the cost of 600 newspapers.\n(b) If 440 newspapers are sold at $\\$7$ each and the rest are sold at $\\$4$ each, find the overall percentage profit of selling all the newspapers.", "(a) $\\$2400$\n(b) 55\\%"),
    (29, 153, "Challenging", "Jimmy buys 10 portable chargers at $\\$1500$ each. After that, 3 of the portable chargers are scratched and sold at a loss of $20\\%$.\n(a) Find the loss of selling the 3 scratched portable chargers.\n(b) Overall, Jimmy makes a profit of $\\$7500$ in selling all the scratched and unscatched portable chargers. Find the percentage profit of selling the unscatched portable chargers.", "(a) $\\$900$\n(b) 80\\%"),
]
for qn, pg, lv, st, an in ex93:
    sa(K, N, qn, pg, lv, st, an)

# ==================== 09.12 Exercise 9.4 (1 - 26) ====================
N = "09.12 Exercise 9.4"
K = "ex9_4"
ex94 = [
    (1, 160, "Warm-up", "For each of the following, find the percentage discount.\n(a) Marked price = $\\$20$, discount = $\\$5$\n(b) Marked price = $\\$25$, selling price = $\\$15$\n(c) Discount = $\\$6$, selling price = $\\$24$", "(a) 25\\%\n(b) 40\\%\n(c) 20\\%"),
    (2, 160, "Warm-up", "Suppose the percentage discount is $25\\%$.\n(a) If the marked price is $\\$20$, find the selling price.\n(b) If the discount is $\\$2$, find the marked price.\n(c) If the selling price is $\\$15$, find the marked price.", "(a) $\\$15$\n(b) $\\$8$\n(c) $\\$20$"),
    (3, 160, "Level 1", "Marvin buys a T-shirt of marked price $\\$80$ at a discount of $15\\%$. Find the selling price of the T-shirt.", "$\\$68$"),
    (4, 160, "Level 1", "All items in a sports shop are $18\\%$ off. If the marked price of a jacket is $\\$200$, what is the selling price of the jacket?", "$\\$164$"),
    (5, 160, "Level 1", "The marked price of a stapler is $\\$60$. If Tim buys 5 staplers and saves $\\$27$, find the percentage discount on the staplers.", "9\\%"),
    (6, 160, "Level 1", "The marked price of a correction pen is $\\$25$. Patrick buys a dozen correction pens. If he has a free coupon to save $\\$60$, what is the percentage discount?", "20\\%"),
    (7, 160, "Level 1", "A book store is offering a discount of $12\\%$ on all textbooks. If the selling price of a history textbook is $\\$176$, find its discount.", "$\\$24$"),
    (8, 160, "Level 1", "A guitar is sold at a discount of $24\\%$. If the selling price of the guitar is $\\$570$, what is the discount on the guitar?", "$\\$180$"),
    (9, 160, "Level 1", "Ken has $\\$600$. If a suitcase of marked price $\\$700$ is sold at $15\\%$ off, does Ken have enough money to buy it? Explain your answer.", "Yes"),
    (10, 160, "Level 1", "A camera shop is offering a $20\\%$ discount. If the marked price of a camera is $\\$1850$, its selling price is less than $\\$1470$. Do you agree? Explain your answer.", "No"),
    (11, 160, "Level 1", "The cost of a wardrobe is $\\$1200$. If it is sold at a discount of $15\\%$ on its marked price, the profit is $\\$330$. Find its marked price.", "$\\$1800$"),
    (12, 160, "Level 1", "The cost of a vacuum cleaner is $\\$1950$. If it is sold at a discount of $41\\%$ on its marked price, the loss is $\\$180$. Find its marked price.", "$\\$3000$"),
    (13, 161, "Level 1", "The cost and marked price of a bag are $\\$120$ and $\\$600$ respectively. If the bag is sold at $10\\%$ off, find\n(a) the selling price of the bag,\n(b) the percentage profit of selling the bag.", "(a) $\\$540$\n(b) 350\\%"),
    (14, 161, "Level 1", "The cost of a bracelet is $\\$800$ and a profit of $15\\%$ is made.\n(a) Find the selling price of the bracelet.\n(b) If the bracelet is sold at $20\\%$ off, find its marked price.", "(a) $\\$920$\n(b) $\\$1150$"),
    (15, 161, "Level 1", "A 3D printer of marked price $\\$4800$ is sold at $15\\%$ off.\n(a) Find the selling price of the 3D printer.\n(b) If the percentage profit of selling the 3D printer is $25\\%$, find its cost.", "(a) $\\$4080$\n(b) $\\$3264$"),
    (16, 161, "Level 1", "Consider a product with a marked price of $\\$200$. In a 'buy 2 get 1 free' promotion, find the percentage discount if 4 products are obtained.", "25\\%"),
    (17, 161, "Level 2", "The marked price of a model X guitar in both stores A and B is $\\$740$. Now, store A offers a $20\\%$ discount while store B offers a $\\$150$ discount. In which store is the selling price of a model X guitar lower? Explain your answer.", "Store B"),
    (18, 161, "Level 2", "The cost of a table is $\\$240$. A shop marks the price of the table twice its cost. If the shop offers a $10\\%$ discount on the marked price, find\n(a) the marked price of the table,\n(b) the percentage profit of selling the table.", "(a) $\\$480$\n(b) 80\\%"),
    (19, 161, "Level 2", "The cost of a skateboard is $\\$250$. Martin will suffer a loss of $20\\%$ if he sells the skateboard at a discount of $60\\%$ on the marked price.\n(a) Find the marked price of the skateboard.\n(b) Find the profit or loss if it is sold at the marked price.", "(a) $\\$500$\n(b) Profit = $\\$250$"),
    (20, 161, "Level 2", "The marked price of a lamp is $\\$1200$. If the lamp is sold at a discount of $10\\%$ on its marked price, a profit of $80\\%$ is made.\n(a) Find the cost of the lamp.\n(b) Find the percentage profit or percentage loss if the lamp is sold at a discount of $60\\%$ on its marked price.", "(a) $\\$600$\n(b) Percentage loss = 20\\%"),
    (21, 161, "Level 2", "In a sports store, the marked prices of a basketball and a football are $\\$250$ and $\\$150$ respectively. Mr. Wong buys a basketball and a football at discounts of $6\\%$ and $14\\%$ respectively.\n(a) Find the selling price of the football.\n(b) Find the overall percentage discount Mr. Wong gets.", "(a) $\\$129$\n(b) 9\\%"),
    (22, 162, "Level 2", "A raincoat of marked price $\\$800$ is sold at a discount of $10\\%$.\n(a) Find the selling price of the raincoat.\n(b) If customers can have a further discount of $20\\%$ after having the original discount, find the overall discount, and the overall percentage discount.", "(a) $\\$720$\n(b) Overall discount = $\\$360$, overall percentage discount = 45\\%"),
    (23, 162, "Level 2", "The marked price of a product is $\\$320$. If the product is sold at its marked price, a profit of $60\\%$ is made.\n(a) Find the cost of the product.\n(b) If the product is sold at a discount of $30\\%$ on its marked price, find the percentage profit or percentage loss in selling the product.", "(a) $\\$200$\n(b) Percentage profit = 12\\%"),
    (24, 162, "Level 2", "The cost of a cap is $\\$72$, which is $40\\%$ lower than the marked price.\n(a) Find the marked price of the cap.\n(b) The cap is sold at a discount of $34\\%$ on its marked price.\n(i) Will a profit or a loss be made? Explain your answer.\n(ii) Find the percentage profit or percentage loss.", "(a) $\\$120$\n(b) (i) Profit\n(ii) 10\\%"),
    (25, 162, "Level 2", "The marked price of a boat is $50\\%$ higher than its cost.\n(a) Let $\\$x$ be the cost of the boat. Express the marked price of the boat in terms of $x$.\n(b) If the boat is sold at a discount of $25\\%$, find its percentage profit.", "(a) $1.5x$\n(b) 12.5\\%"),
    (26, 162, "Challenging", "A shop offers a 'buy 4 get 1 free' promotion. It is given that Mr. Lee wants 5 or 8 items and the marked price of each item is $\\$120$.\n(a) If the percentage discount is $12.5\\%$, find the number of items.\n(b) Can Mr. Lee buy a certain number of items such that the percentage discount is $15\\%$? Explain your answer.", "(a) 8\n(b) No"),
]
for qn, pg, lv, st, an in ex94:
    sa(K, N, qn, pg, lv, st, an)

# ==================== 09.13 Chapter Quiz 9 (1 - 12) ====================
N = "09.13 Chapter Quiz 9"
K = "ch9_quiz"
for qn, st, an, corr in [
    (1, "When a value is doubled, its percentage increase is $200\\%$.", "False", 2),
    (2, "A percentage profit can be greater than $100\\%$ while a percentage loss cannot.", "True", 1),
    (3, "If a discount is given on an item, its marked price is always greater than its selling price.", "True", 1),
    (4, "Terry is 12 years old. If Terry's age is $50\\%$ of Janice's age, then Janice's age is $150\\%$ of Terry's age.", "False", 2),
]:
    cb.add(K, N, qn, 163, "True-or-false", "single_choice",
           "Determine whether the following is true or false.\n" + st, an,
           options=["True", "False"], correct=corr)

mc(K, N, 5, 163, "Multiple-choice", "If the price of phone X is $60\\%$ higher than the price of phone Y, then the price of phone Y is", "D",
   ["37.5\\% of the price of phone X.", "40\\% of the price of phone X.", "60\\% of the price of phone X.", "62.5\\% of the price of phone X."], 4)
mc(K, N, 6, 163, "Multiple-choice", "Consider a square with side length 10 cm. If each side of the square increases by $20\\%$, then the perimeter of the square", "B",
   ["increases by 5\\%.", "increases by 20\\%.", "increases by 80\\%.", "cannot be determined."], 2)
mc(K, N, 7, 163, "Multiple-choice", "The marked price of a pen is $30\\%$ above its cost. If the pen is sold at a $30\\%$ discount on the marked price of $\\$13$, which of the following are NOT true?\nI. The cost of the pen is $30\\%$ less than its marked price.\nII. The selling price of the pen is equal to its cost.\nIII. The loss after selling the pen is $\\$0.9$.", "A",
   ["I and II only", "I and III only", "II and III only", "I, II and III"], 1)
sa(K, N, 8, 164, "Conventional", "John sold a car to Ken at a loss of $\\$15\\ 000$. Ken then sold it to Larry for $\\$65\\ 000$ at a profit of $30\\%$.\n(a) At what price did John sell the car to Ken?\n(b) If John sold the car directly to Larry for $\\$65\\ 000$, would John have a gain or loss? Explain your answer.",
   "(a) $\\$50\\ 000$\n(b) No gain or loss")
sa(K, N, 9, 164, "Conventional", "There are 640 boys and girls in a school. The number of boys is $60\\%$ of the number of girls.\n(a) Find the number of boys in the school.\n(b) Find the difference between the numbers of boys and girls in the school.", "(a) 240\n(b) 160")
sa(K, N, 10, 164, "Conventional", "Suki has 120 story books. The number of story books owned by Alfred is $70\\%$ less than that owned by Suki.\n(a) Find the number of story books owned by Alfred.\n(b) If Suki and Alfred gather all their story books together to re-distribute, is it possible that they share the story books equally? Explain your answer.", "(a) 36\n(b) No")
sa(K, N, 11, 164, "Conventional", "A diamond is sold at $30\\%$ off on its marked price at a profit of $40\\%$. If the marked price of the diamond is $\\$280\\ 000$, find\n(a) its selling price,\n(b) its cost.", "(a) $\\$196\\ 000$\n(b) $\\$140\\ 000$")
sa(K, N, 12, 164, "Conventional", "In an English test, the score of Amy is $25\\%$ higher than that of Bill while the score of Bill is $15\\%$ lower than that of Candy. It is given that the score of Bill in the English test is 68 marks.\n(a) Find the score of Candy in the English test.\n(b) Who has the highest score in the English test? Explain your answer.", "(a) 80 marks\n(b) Amy")

# ==================== 09.14 Revision Exercise 9 (1 - 27) ====================
N = "09.14 Revision Exercise 9"
K = "rev9"
rev9 = [
    (1, 165, "Level 1", "There are 14 dozen eggs in a supermarket. 21 eggs are found to be broken. Find the percentage of the eggs that are broken.", "12.5\\%"),
    (2, 165, "Level 1", "Sarah spent 4 hours on reading and writing. If $20\\%$ of the time was spent on reading, how many minutes did Sarah spend on reading?", "48 minutes"),
    (3, 165, "Level 1", "A bottle of juice is fully filled into 4 glasses of 275 mL each. If $20\\%$ of the juice is left in the bottle, find the original volume of the juice.", "1375 mL"),
    (4, 165, "Level 1", "There are 70 pieces of white chocolate and 50 pieces of dark chocolate in a box. Simon eats $36\\%$ of the dark chocolate.\n(a) How many pieces of chocolate are left?\n(b) Find the percentage of chocolate that is still in the box.", "(a) 102\n(b) 85\\%"),
    (5, 165, "Level 1", "Peter's weight was decreased by $20\\%$ and his new weight was 64 kg.\n(a) Find his original weight.\n(b) Find the decrease in Peter's weight.", "(a) 80 kg\n(b) 16 kg"),
    (6, 165, "Level 1", "In a factory of 180 workers, the number of male workers is $80\\%$ of the number of female workers.\n(a) Find the number of female workers in the factory.\n(b) If more male workers are recruited such that the numbers of male workers and female workers are the same, find the percentage increase in the number of male workers.", "(a) 100\n(b) 25\\%"),
    (7, 165, "Level 1", "The maximum load of a lift is 400 kg. The total weight of the passengers in the lift is $113\\%$ of the maximum load.\n(a) Find the total weight of the passengers.\n(b) If two passengers of weights 51 kg and 62 kg exit the lift, find the percentage change in the total weight of the passengers.", "(a) 452 kg\n(b) $-25\\%$"),
    (8, 165, "Level 1", "The original speed of car X was 70 km/h. When car X reached a highway, its speed was increased by $30\\%$.\n(a) Find the increase in the speed of car X.\n(b) A car is said to be speeding if the speed of the car is over 90 km/h on the highway. Was car X speeding on the highway? Explain your answer.", "(a) 21 km/h\n(b) Yes"),
    (9, 166, "Level 1", "A company sells 4 computers at a profit of $19\\%$. If it gains $\\$247$ in selling each computer, find the cost and the selling price of each computer.", "Cost = $\\$1300$, selling price = $\\$1547$"),
    (10, 166, "Level 1", "Timothy bought 50 stamps at $\\$3$ each. After 10 years, 10 stamps were lost and the rest were sold for $\\$4.5$ each.\n(a) How much did Timothy earn by selling all the stamps?\n(b) Find the percentage profit.", "(a) $\\$30$\n(b) 20\\%"),
    (11, 166, "Level 1", "The costs of watch A and watch B are $\\$540$ and $\\$460$ respectively. It is given that watch A is sold at a profit of $10\\%$ and watch B is sold at a loss of $20\\%$.\n(a) Find the selling prices of watches A and B.\n(b) Mr. Lee overall profit or percentage loss.", "(a) Watch A = $\\$594$, watch B = $\\$368$\n(b) Percentage loss = 3.8\\%"),
    (12, 166, "Level 1", "Mr. Lee sells a flat to a property agent at a profit. The property agent then sold it to Mrs. Wong for $\\$4\\ 900\\ 000$ at a profit of $25\\%$.\n(a) For how much did Mr. Lee sell his flat?\n(b) If Mr. Lee sold the flat directly to Mrs. Wong for $\\$4\\ 900\\ 000$, how much more profit could he make?", "(a) $\\$3\\ 920\\ 000$\n(b) $\\$980\\ 000$"),
    (13, 166, "Level 1", "In a supermarket, a customer can pay an extra $\\$1$ for the second item after buying the first item. The marked price of a bottle of milk is $\\$5$. If Patrick bought two bottles of milk, find the overall percentage discount.", "40\\%"),
    (14, 166, "Level 1", "The marked price of a tablet is $\\$4800$. If it is sold at a discount of $15\\%$, the profit is $\\$80$.\n(a) Find the cost of the tablet.\n(b) If customers can have a further discount of $25\\%$ after having the original discount, find the percentage profit or percentage loss in selling the tablet.", "(a) $\\$4000$\n(b) Percentage loss = 23.5\\%"),
    (15, 166, "Level 1", "The cost of making a wardrobe is $\\$500$.\n(a) If the wardrobe is sold at a profit of $80\\%$, find its selling price.\n(b) Its marked price is $\\$800$. If the wardrobe is sold at a percentage discount with no loss, find the maximum percentage discount that can be given.", "(a) $\\$900$\n(b) 37.5\\%"),
    (16, 166, "Level 1", "The cost of a bicycle is $\\$850$ and the marked price of the bicycle is $120\\%$ of the cost.\n(a) Find the marked price of the bicycle.\n(b) If the bicycle is sold at a discount of $20\\%$ on the marked price, find the percentage profit or percentage loss.", "(a) $\\$1020$\n(b) Percentage loss = 4\\%"),
    (17, 167, "Level 2", "The price of a newspaper is $20\\%$ lower than the price of a magazine. By what percentage is the price of the magazine higher than the price of the newspaper?", "25\\%"),
    (18, 167, "Level 2", "In a school of 800 students, $45\\%$ of them are boys. It is known that $30\\%$ of the boys wear glasses and $40\\%$ of the girls wear glasses.\n(a) Find the number of the boys who wear glasses.\n(b) Find the percentage of the students who wear glasses.", "(a) 108\n(b) 35.5\\%"),
    (19, 167, "Level 2", "There are 1125 men in a group. The number of men is $80\\%$ higher than that of women.\n(a) Find the number of women in the group.\n(b) There are 600 foreigners in the group. If $20\\%$ of the men are foreigners, find the percentage of the women that are foreigners.", "(a) 625\n(b) 60\\%"),
    (20, 167, "Level 2", "In a box of 300 red marbles and green marbles, $40\\%$ are red marbles. If 15 red marbles and $25\\%$ of the green marbles are added into the box, find\n(a) the total number of marbles in the box,\n(b) the percentage of the red marbles in the box.", "(a) 360\n(b) 37.5\\%"),
    (21, 167, "Level 2", "In 2019, the cost of making an air-conditioner and its selling price were $\\$2500$ and $\\$4000$ respectively.\n(a) Find the percentage profit in selling the air-conditioner.\n(b) In 2020, the cost of making the air-conditioner was increased by $20\\%$. In order to keep the profit percentage unchanged, find the new selling price of the air-conditioner.", "(a) 60\\%\n(b) $\\$4800$"),
    (22, 167, "Level 2", "The costs of a brand A computer and a brand B computer are $\\$4500$ and $\\$5000$ respectively. After selling 10 brand A computers at $\\$3600$ each, the shop then sold 30 brand B computers.\n(a) Find the loss in selling the 10 brand A computers.\n(b) If there was no gain and no loss on the whole, find the percentage profit in selling a brand B computer.", "(a) $\\$9000$\n(b) 6\\%"),
    (23, 167, "Level 2", "Mr. Lee bought 5 dozen pears at $\\$600$.\n(a) If all the pears were sold at $\\$15$ each, find the percentage profit.\n(b) Suppose that the marked price of a pear was $\\$15$. If $40\\%$ of the pears were sold at the marked price, $45\\%$ of the pears were sold at a discount of $20\\%$ on its marked price and the rest were rotten, find the percentage profit or percentage loss.", "(a) 50\\%\n(b) Percentage profit = 14\\%"),
    (24, 168, "Level 2", "The selling price of 15 vacuum flasks is the same as the cost of 18 vacuum flasks.\n(a) Let $\\$x$ be the cost of a vacuum flask. Express the selling price of a vacuum flask in terms of $x$.\n(b) Using the result in (a) or otherwise, find the percentage profit in selling a vacuum flask.", "(a) $\\frac{6}{5}x$\n(b) 20\\%"),
    (25, 168, "Challenging", "The number of coins owned by Ann was 3 times that owned by Ben. When Ann gave 8 coins to Ben, the number of coins owned by Ann was 4 less than 2 times that owned by Ben.\n(a) (i) Let $x$ be the original number of coins owned by Ben. Write an equation for $x$.\n(ii) Hence, find the final number of coins owned by Ann.\n(b) Find the percentage increase in the number of coins owned by Ben.", "(a) (i) $3x - 8 = 2(x + 8) - 4$\n(ii) 52\n(b) 40\\%"),
    (26, 168, "Challenging", "For the same model of smart phone, shop A sells it at a $20\\%$ profit while shop B sells it at a $25\\%$ profit. The cost $\\$C$ of the smart phone is the same for both shops.\n(a) (i) Write down the selling price, in terms of $C$, in shop A.\n(ii) By what percentage is the selling price in shop A less than the selling price in shop B?\n(b) If shop A earns $\\$200$ less than shop B on selling a smart phone, find $C$.", "(a) (i) $1.2C$\n(ii) 4\\%\n(b) 4000"),
    (27, 168, "Challenging", "Shops X, Y and Z are selling a T-shirt of marked price $\\$100$ and a blouse of marked price $\\$150$ at different discounts as shown in the table. Shop X: 20\\% off all items. Shop Y: Save $\\$50$ for any purchase over $\\$200$. Shop Z: Buy one get one free (must be of equal or lesser value).\n(a) If a T-shirt and a blouse are bought at shop Y, find the percentage discount.\n(b) Jack claims that he can pay the least if a T-shirt and a blouse are bought at shop Z. Do you agree? Explain your answer.", "(a) 20\\%\n(b) Yes", "rev9_q27.png"),
]
for row in rev9:
    qn, pg, lv, st, an = row[:5]
    fig = row[5] if len(row) > 5 else None
    sa(K, N, qn, pg, lv, st, an, fig=fig)

# ==================== 09.15 Multiple-choice Questions (1 - 15) ====================
N = "09.15 Multiple-choice Questions"
K = "multiple_choice"
mc_rows = [
    (1, 169, "[Q28] If $x$ is $50\\%$ of $y$, then $y$ is", "D", ["50\\% of $x$.", "100\\% of $x$.", "150\\% of $x$.", "200\\% of $x$."], 4),
    (2, 169, "[Q29] There are 180 farmers in a village. If the number of female farmers is $140\\%$ of that of male farmers, then the number of male farmers in the village is", "B", ["72.", "75.", "105.", "252."], 2),
    (3, 169, "[Q30] If the postal fee is changed from $\\$40$ to $\\$50$, then the percentage change in the postal fee is", "D", ["$-35\\%$.", "$-20\\%$.", "$+20\\%$.", "$+25\\%$."], 4),
    (4, 169, "[Q31] The length of a rectangle is 90 cm. If its length is $80\\%$ greater than its width, then its perimeter is", "C", ["162 cm.", "252 cm.", "280 cm.", "504 cm."], 3),
    (5, 169, "[Q32] If A is $10\\%$ greater than B and B is $20\\%$ less than C, which of the following is/are true?\nI. $A < C$\nII. $B > A$\nIII. $B > C$", "A", ["I only", "II only", "I and III only", "I, II and III"], 1),
    (6, 169, "[Q33] Which of the following statements is true?", "B",
     ["If P is $x\\%$ of Q, then P must be smaller than Q.", "Percentage discount must not be more than $100\\%$.", "If the volume of water in a cup decreases from $4V$ to $V$, then the percentage decrease is $300\\%$.", "None of the above."], 2),
    (7, 169, "[Q34] The costs of two briefcases are $\\$650$. One is sold at a profit of $40\\%$ while another one is sold at a loss of $40\\%$. On the whole, there is", "D", ["a loss of $\\$130$.", "a gain of $\\$520$.", "a gain of $\\$650$.", "no gain and no loss."], 4),
    (8, 169, "[Q35] Samuel sells chairs A and B for $\\$9100$ each. He gains $30\\%$ on chair A and loses $30\\%$ on chair B. After the two transactions, there is", "A", ["a loss of $\\$1800$.", "a loss of $\\$630$.", "a gain of $\\$1800$.", "no gain and no loss."], 1),
    (9, 169, "[Q36] Paul sold a bike to Rick at a profit of $20\\%$ and then Rick sold it to Tom at a loss of $5\\%$. If Paul bought the bike for $\\$1000$ then,", "B",
     ["the amount Tom paid is $15\\%$ more than the amount Paul paid.", "the amount Tom paid is $14\\%$ more than the amount Paul paid.", "the amount Tom paid is $15\\%$ less than the amount Paul paid.", "the amount Tom paid is $14\\%$ less than the amount Paul paid."], 2),
    (10, 169, "[Q37] The marked price of a refrigerator is $160\\%$ higher than the cost. If the refrigerator is sold at $60\\%$ off on the marked price of $\\$2600$, then the percentage profit is", "A", ["4\\%.", "56\\%.", "64\\%.", "104\\%."], 1),
]
for row in mc_rows:
    qn, pg, st, an, opts, corr = row[:6]
    mc(K, N, qn, pg, "Multiple-choice", st, an, opts, corr)

# ==================== 09.16 Exam Practice (1 - 5) ====================
N = "09.16 Exam Practice"
K = "exam_practice"
sa(K, N, 1, 170, "Exam Practice", "[Q38] In a farm, the number of pigs is $20\\%$ less than the number of cows. If the total number of pigs and cows is 369, find the difference of the number of cows and the number of pigs.", "41")
sa(K, N, 2, 170, "Exam Practice", "[Q39] In an English test, the score of Amy is $25\\%$ higher than that of Bill while the score of Bill is $15\\%$ lower than that of Candy. It is given that the score of Bill in the English test is 68 marks.\n(a) Find the score of Candy in the English test.\n(b) Who has the highest score in the English test? Explain your answer.", "(a) 80 marks\n(b) Amy")
sa(K, N, 3, 170, "Exam Practice", "[Q40] Mandy has 50 stickers. The number of stickers owned by Charles is $30\\%$ greater than that owned by Mandy.\n(a) How many stickers does Charles have?\n(b) If all of their stickers are put together, is it possible for the stickers to be distributed evenly to Mandy and Charles? Explain your answer.", "(a) 65\n(b) No")
mc(K, N, 4, 170, "Exam Practice", "[Q41] There are 782 members in a company. If the number of male members is $30\\%$ more than that of female members, then the number of male members is", "C", ["322.", "340.", "442.", "460."], 3)
mc(K, N, 5, 170, "Exam Practice", "[Q42] The monthly pocket money of Annie is $20\\%$ lower than that of Bonnie while the monthly pocket money of Connie is $20\\%$ higher than that of Annie. It is given that the monthly pocket money of Connie is $\\$1200$. The monthly pocket money of Bonnie is", "C", ["$\\$1152$.", "$\\$1200$.", "$\\$1250$.", "$\\$1875$."], 3)

# ==================== 09.17 Skill-up Zone (1 - 7) ====================
N = "09.17 Skill-up Zone"
K = "skill_up_zone"
sa(K, N, 1, 171, "Skill-up Zone", "The cost of a watch is $\\$300$. The watch is now sold and the percentage profit is $20\\%$. Find the selling price of the watch.", "$\\$360$")
sa(K, N, 2, 171, "Skill-up Zone", "A bag is sold at a discount of $20\\%$ on its marked price. If the selling price of the bag is $\\$400$, find the marked price of the bag.", "$\\$500$")
sa(K, N, 3, 171, "Skill-up Zone", "The marked price of a toy is $\\$255$. The toy is now sold at $60\\%$ of its marked price.\n(a) Find the selling price of the toy.\n(b) If the profit percentage is $2\\%$, find the cost of the toy.", "(a) $\\$153$\n(b) $\\$150$")
sa(K, N, 4, 171, "Skill-up Zone", "The cost of a jacket is $\\$400$. The jacket is now sold and the percentage profit is $50\\%$.\n(a) Find the selling price of the jacket.\n(b) If the jacket is sold at a discount of $20\\%$ on its marked price, find the marked price of the jacket.", "(a) $\\$600$\n(b) $\\$750$")
sa(K, N, 5, 171, "Skill-up Zone", "The marked price of an USB disk is $20\\%$ above its cost. A loss of $\\$24$ is made by selling the USB disk at a discount of $30\\%$ on its marked price. Find the marked price of the USB disk.", "$\\$180$")
sa(K, N, 6, 172, "Skill-up Zone", "The marked price of a bike is $40\\%$ higher than the cost. It is sold at a $20\\%$ discount on its marked price. Let $\\$x$ be the cost of the bike.\n(a) Express the marked price and the selling price in terms of $x$.\n(b) Find the percentage profit.", "(a) Marked price = $1.4x$, selling price = $1.12x$\n(b) 12\\%")
mc(K, N, 7, 172, "Skill-up Zone", "The marked price of a car is $50\\%$ higher than the cost. If the car is sold at a $20\\%$ discount on the marked price, then the percentage profit is", "B", ["10\\%.", "20\\%.", "30\\%.", "40\\%."], 2)

# ==================== 09.18 Investigation Task (1 - 2) ====================
N = "09.18 Investigation Task"
K = "investigation_task"
sa(K, N, 1, 173, "Investigation Task",
   "The following shows two kinds of promotions commonly seen in our daily life. Promotion 1: 25\\% off for all items. Promotion 2: Buy 3 Get 1 Free. For promotion 2, find the greatest percentage discount.",
   "25\\%", fig="inv_q01.png")
sa(K, N, 2, 173, "Investigation Task",
   "Suppose that you are the owner of an ice-cream shop. The cost of each ice-cream cup is $\\$40$. All the ice-cream cups are marked up by $50\\%$ from the cost. Now, you want to offer either promotion 1 or 2 to customers. At most 4 ice-cream cups can be bought in each purchase.\n(a) Your shop assistant Ann claims that a slogan 'Up to 25\\% off' can be used no matter which kind of promotion is chosen. Do you agree? Explain your answer.\n(b) For each kind of promotion, is it possible to have a percentage profit of at least 20\\% in a transaction? Explain your answer.",
   "(a) Yes\n(b) Promotion 1: no, promotion 2: yes", fig="inv_q02.png")

cb.save("教图 创新数学 1B · Chapter 9 (Percentages (1))", update_manifest=False)
