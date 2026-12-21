import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3A", "ch2", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3A", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure/table crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Concept Check 2 Q4 table (p047)
    ("fig_cc2_4.png", 47, [126, 810, 628, 860]),
    # Exercise 2.1 Q1 table (p055)
    ("fig_ex21_1.png", 55, [118, 170, 648, 286]),
    # Consolidation 3 tables (p061)
    ("fig_con3_1_2.png", 61, [78, 655, 816, 728]),
    ("fig_con3_3_4.png", 61, [78, 734, 816, 810]),
    # Exercise 2.2 Q1 & Q2 tables (p062)
    ("fig_ex22_1.png", 62, [112, 172, 866, 246]),
    ("fig_ex22_2.png", 62, [112, 278, 866, 350]),
    # Consolidation 4 table (p068)
    ("fig_con4_1_4.png", 68, [108, 146, 886, 259]),
    # Concept Check 4 table (p072)
    ("fig_cc4_1_3.png", 72, [132, 794, 926, 898]),
    # Consolidation 5 table (p074)
    ("fig_con5_1_4.png", 74, [108, 638, 926, 842]),
    # Exercise 2.4 Q1 & Q2 tables (p075)
    ("fig_ex24_1.png", 75, [118, 232, 838, 326]),
    ("fig_ex24_2.png", 75, [118, 361, 838, 430]),
    # Exercise 2.4 Q20 Bank D/E/F boxes (p077)
    ("fig_ex24_20.png", 77, [116, 532, 812, 652]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch2"))

cb = ChapterBuilder(
    2,
    "02 Chapter 2 Percentages (2)",
    "ch2",
    book_prefix="3A",
    book_name="教图 创新数学【教材 英文版】 3A",
    source_pdf=PDF_PATH,
)

# ==================== 02.01 Quick Drill (1) ====================
N = "02.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 65, "Quick Drill 1", "short_answer",
       r"A sum of \$4000 is deposited in a bank at an interest rate of 3% p.a. for 2 years. Find the simple interest.",
       r"\$240")

# ==================== 02.02 Test Yourself (1) ====================
N = "02.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 65, "Test Yourself 1", "short_answer",
       r"A sum of \$25 000 is deposited in a bank at an interest rate of 6% p.a. for 5 years. Find the simple interest.",
       r"\$7500")

# ==================== 02.03 Classwork (2.1 - 2.21) ====================
N = "02.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 49, "CW 2.1", "short_answer",
       r"In January, Mrs. Wong's water bill was \$180. Her bill decreased by 25% in February, then increased by 20% in March, and finally decreased by 9% in April. Find Mrs. Wong's water bill in April.",
       r"\$147.42")
cb.add(K, N, 2, 49, "CW 2.2", "short_answer",
       r"The monthly sales of a tuck shop decreased by 25% from two months ago to last month and increased by 18% from last month to this month. If the monthly sales this month is \$7292.4, find the monthly sales two months ago.",
       r"\$8240")
cb.add(K, N, 3, 50, "CW 2.3", "short_answer",
       "The harvest of grapes last year was 10% heavier than that two years ago. This year, the harvest of grapes is 5% lighter than that last year. Find the percentage change in the harvest of grapes in the past two years.",
       "+4.5%")
cb.add(K, N, 4, 52, "CW 2.4", "short_answer",
       "In a school, the numbers of boys and girls are 550 and 450 respectively. If the number of boys decreases by 20% and the number of girls increases by 30%, find\n(a) the new total number of students,\n(b) the percentage change in the total number of students.",
       "(a) 1025  (b) +2.5%")
cb.add(K, N, 5, 53, "CW 2.5", "short_answer",
       "In a university, the percentages of foreign and local students are 8% and 92% respectively. If the number of foreign students increases by 2% and the number of local students decreases by 3%, find the percentage change in the total number of students in the university.",
       "-2.6%")
cb.add(K, N, 6, 54, "CW 2.6", "short_answer",
       "The monthly number of magazines sold increases by 6% after decreasing the price by $x\\%$. If the monthly income of selling the magazines increases by 3.35%, find $x$.",
       "2.5")
cb.add(K, N, 7, 59, "CW 2.7", "short_answer",
       r"The value of a model ship was \$300 three years ago. If the value of the model ship increased by 2% per year, find its present value. (Give the answer correct to the nearest \$0.1.)",
       r"\$318.4")
cb.add(K, N, 8, 59, "CW 2.8", "short_answer",
       "In the past week, the height of a plant increased by 2.5% per day. The plant is 40 cm tall now. Find\n(a) the height of the plant one week ago,\n(b) the change in the height of the plant in the past week.\n(Give the answers correct to the nearest 0.1 cm.)",
       "(a) 33.7 cm  (b) +6.3 cm")
cb.add(K, N, 9, 60, "CW 2.9", "short_answer",
       r"At the beginning of 2015, Sue bought a new car for \$150 000. Its value depreciated by 30% per year. Find its value at the beginning of 2018.",
       r"\$51 450")
cb.add(K, N, 10, 60, "CW 2.10", "short_answer",
       "An iceberg is 8000 cm tall now. Its height is expected to decrease by 5% each year for the first 3 years and then decrease by 8% in each subsequent year. Find its height after\n(a) 3 years,\n(b) 6 years.\n(Give the answers correct to the nearest cm if necessary.)",
       "(a) 6859 cm  (b) 5341 cm")
cb.add(K, N, 11, 61, "CW 2.11", "short_answer",
       r"The amount of funding remained of a school decreases by 20% per quarter. If the amount of funding remaining now is \$131 072, find"
       "\n(a) the amount of funding remained one and a half years ago,\n(b) the percentage change in the amount of funding remained in the past one and a half years.\n(Give the answers correct to 3 significant figures if necessary.)",
       r"(a) \$500 000  (b) -73.8%")
cb.add(K, N, 12, 66, "CW 2.12", "short_answer",
       r"Ben deposits \$50 700 in a bank at a simple interest rate of 3% p.a. Find the amount after"
       "\n(a) 4 years,\n(b) 2 years and 3 months.",
       r"(a) \$56 784  (b) \$54 122.25")
cb.add(K, N, 13, 66, "CW 2.13", "short_answer",
       r"Linda borrows some money from a bank at an interest rate of 2.4% p.a. If she has to pay a simple interest of \$44 160 after 8 years, find the sum of money borrowed.",
       r"\$230 000")
cb.add(K, N, 14, 67, "CW 2.14", "short_answer",
       "David borrows some money from a bank at a simple interest rate. If the amount he has to repay after 9 years is 1.54 times the principal, find the interest rate per annum.",
       "6%")
cb.add(K, N, 15, 67, "CW 2.15", "short_answer",
       r"Mrs. Chu deposits \$25 600 in bank $X$. The simple interest rate is 2% p.a."
       "\n(a) Find the amount that she receives after 30 months.\n(b) Bank $Y$ offers a simple interest rate of 2.5% p.a. If Mrs. Chu deposits the same principal in bank $Y$, how long will it take for her to receive the same amount as in bank $X$?",
       r"(a) \$26 880  (b) 2 years")
cb.add(K, N, 16, 72, "CW 2.16", "short_answer",
       r"Mary deposits \$4400 in a bank at an interest rate of 9% p.a., compounded yearly. Find the amount and the compound interest after 6 years. (Give the answers correct to 2 decimal places.)",
       r"amount: \$7379.24, compound interest: \$2979.24")
cb.add(K, N, 17, 73, "CW 2.17", "short_answer",
       r"A sum of \$19 000 is deposited in a bank at an interest rate of 10% p.a. for 3 years. Find the amount if the interest is compounded"
       "\n(a) quarterly,\n(b) monthly.\n(Give the answers correct to the nearest dollar.)",
       r"(a) \$25 553  (b) \$25 615")
cb.add(K, N, 18, 73, "CW 2.18", "short_answer",
       r"Grace deposits a sum of money in a bank at an interest rate of 4% p.a., compounded monthly. If the interest received after 10 months is \$778.27, find the principal, correct to the nearest dollar.",
       r"\$23 000")
cb.add(K, N, 19, 74, "CW 2.19", "short_answer",
       r"Vincent wants to borrow \$60 000 from one of the three banks $D$, $E$ and $F$ for 4 years. The plans offered by the three banks are as follows."
       "\nBank $D$: Interest rate of 6.5% p.a., simple interest\nBank $E$: Interest rate of 5% p.a., compounded quarterly\nBank $F$: Interest rate of 5.8% p.a., compounded half-yearly\nAssume that the loan and interest will be repaid after 4 years only. Which bank should Vincent choose in order to repay the least? Explain your answer.",
       "bank $E$")
cb.add(K, N, 20, 79, "CW 2.20", "short_answer",
       r"The net chargeable income of Mary is \$114 000. If her salaries tax is charged at progressive rates, find her salaries tax payable.",
       r"\$5400")
cb.add(K, N, 21, 80, "CW 2.21", "short_answer",
       r"Mr. and Mrs. Wong's annual incomes are \$120 000 and \$600 000 respectively. They have a daughter and live with a dependent grandparent who is aged over 60. If they are jointly assessed, find"
       "\n(a) their net chargeable income,\n(b) their salaries tax payable.",
       r"(a) \$236 000  (b) \$22 120")

# ==================== 02.04 Concept Check (CC1 - CC5) ====================
N = "02.04 Concept Check"
K = "concept_check"
# CC1 (p046)
cb.add(K, N, 1, 46, "CC1 #1", "single_choice",
       "Which of the following statements is true?",
       "B",
       options=[
           "If a number increases by 10% and then decreases by 10%, it remains unchanged.",
           "If a number increases by 10% and then decreases by 10%, it decreases.",
           "If a number increases by 10% and then decreases by 10%, it increases.",
           "It cannot be determined whether the number increases or decreases.",
       ], correct=2)
cb.add(K, N, 2, 46, "CC1 #2", "single_choice",
       "Which of the following statements is true?",
       "A",
       options=[
           "If a number increases by 10% and then decreases by 10%, the final result is the same as decreasing by 10% first and then increasing by 10%.",
           "If a number increases by 10% and then decreases by 10%, the final result is larger than decreasing by 10% first and then increasing by 10%.",
           "If a number increases by 10% and then decreases by 10%, the final result is smaller than decreasing by 10% first and then increasing by 10%.",
           "None of the above.",
       ], correct=1)
# CC2 (p047)
cb.add(K, N, 3, 47, "CC2 #1", "single_choice",
       "There are 14 000 visitors to a museum today. If the number of visitors decreases by 30% tomorrow,",
       "B",
       options=[
           "there will be 4200 visitors to the museum.",
           "there will be 9800 visitors to the museum.",
           "there will be 18 200 visitors to the museum.",
           "there will be 20 000 visitors to the museum.",
       ], correct=2)
cb.add(K, N, 4, 47, "CC2 #2", "single_choice",
       r"The price of a camera increases by 5% and becomes \$24 150. Find the original price of the camera.",
       "B",
       options=[r"\$22 942.5", r"\$23 000", r"\$25 357.5", r"\$25 421"], correct=2)
cb.add(K, N, 5, 47, "CC2 #3", "single_choice",
       "In a city, the number of serious traffic accidents is 960 this year, which is 20% less than last year. Find the number of serious traffic accidents in the city last year.",
       "D",
       options=["768", "800", "1152", "1200"], correct=4)
cb.add(K, N, 6, 47, "CC2 #4", "single_choice",
       "The following table shows the weights (in kg) of vegetables imported to a city from 2015 to 2019.\nIf the percentage change in the weight of imported vegetables from 2015 to 2016 was the same as that from 2018 to 2019, the weight of imported vegetables in 2018 was",
       "A",
       options=["242 000 kg.", "239 580 kg.", "198 000 kg.", "196 020 kg."],
       correct=1, figure="fig_cc2_4.png")
# CC3 (p048)
cb.add(K, N, 7, 48, "CC3 #1", "single_choice",
       "Find the overall percentage change if a number increases by 10% and then decreases by 10%.",
       "B",
       options=["-10%", "-1%", "0%", "+1%"], correct=2)
cb.add(K, N, 8, 48, "CC3 #2", "single_choice",
       "The weight of a baby increases by 10% in the first month and increases by 10% in the second month. Find the overall percentage change in the weight of the baby in these two months.",
       "B",
       options=["+20%", "+21%", "+120%", "+121%"], correct=2)
cb.add(K, N, 9, 48, "CC3 #3", "single_choice",
       "Tom buys a bicycle. Later, he sells the bicycle to Mary at a profit of 15%. Mary then sells the bicycle to Paul at a loss of 20%. Find the percentage change in the price of the bicycle.",
       "A",
       options=["-8%", "-5%", "+8%", "+15%"], correct=1)
# CC4 (p072)
cb.add(K, N, 10, 72, "CC4 #1", "short_answer",
       "Complete row 1 of the table: Interest rate = 8% p.a., compounded quarterly; Deposit time = 2 years. Find the number of periods per year, interest rate per period, and total number of periods.",
       "number of periods per year: 4, interest rate per period: 2%, total number of periods: 8",
       figure="fig_cc4_1_3.png")
cb.add(K, N, 11, 72, "CC4 #2", "short_answer",
       "Complete row 2 of the table: Interest rate = 10% p.a., compounded half-yearly; Deposit time = 3 years. Find the number of periods per year, interest rate per period, and total number of periods.",
       "number of periods per year: 2, interest rate per period: 5%, total number of periods: 6",
       figure="fig_cc4_1_3.png")
cb.add(K, N, 12, 72, "CC4 #3", "short_answer",
       "Complete row 3 of the table: Interest rate = 12% p.a., compounded monthly; Deposit time = 9 months. Find the number of periods per year, interest rate per period, and total number of periods.",
       "number of periods per year: 12, interest rate per period: 1%, total number of periods: 9",
       figure="fig_cc4_1_3.png")
# CC5 (p079)
cb.add(K, N, 13, 79, "CC5 #1", "short_answer",
       "Find the total allowance for the following case (refer to 2019/20 allowances on p. 2.35): Andy is single.",
       r"\$132 000")
cb.add(K, N, 14, 79, "CC5 #2", "short_answer",
       "Find the total allowance for the following case (refer to 2019/20 allowances on p. 2.35): Mary is single and lives with a dependent parent who is aged over 60.",
       r"\$232 000")
cb.add(K, N, 15, 79, "CC5 #3", "short_answer",
       "Find the total allowance for the following case (refer to 2019/20 allowances on p. 2.35): Mr. Li and his wife are jointly assessed.",
       r"\$264 000")
cb.add(K, N, 16, 79, "CC5 #4", "short_answer",
       r"Find the net chargeable income for the following case: Peter's annual income is \$240 000. He is single and lives with two dependent parents who are both aged over 60.",
       r"\$0")
cb.add(K, N, 17, 79, "CC5 #5", "short_answer",
       r"Find the net chargeable income for the following case: A married couple is jointly assessed. Their total annual income is \$450 000. They have one child.",
       r"\$66 000")

# ==================== 02.05 Discussion Corner (DC1 #1 - #6) ====================
N = "02.05 Discussion Corner"
K = "discussion_corner"
cb.add(K, N, 1, 81, "DC1 #1", "short_answer",
       r"Amy and Ben are a married couple. The annual incomes of Amy and Ben are \$167 200 and \$280 000 respectively. Assume that salaries tax is charged at progressive rates. Option 1: Their salaries tax is jointly assessed."
       "\n(a) Find their net chargeable income.\n(b) Find their salaries tax payable.",
       r"(a) \$183 200  (b) \$13 648")
cb.add(K, N, 2, 81, "DC1 #2", "short_answer",
       r"Continuing from Q1 (Amy: \$167 200, Ben: \$280 000), Option 2: Their salaries tax is separately assessed."
       "\n(a) (i) Find the net chargeable income of Amy. (ii) Find the salaries tax payable of Amy.\n(b) Find the salaries tax payable of Ben.\n(c) Find the sum of their salaries tax payable.",
       r"(a) (i) \$35 200 (ii) \$704  (b) \$8800  (c) \$9504")
cb.add(K, N, 3, 81, "DC1 #3", "short_answer",
       "Continuing from Q1–Q2, in order to pay less salaries tax, which option should Amy and Ben choose?",
       "option 2")
cb.add(K, N, 4, 81, "DC1 #4", "short_answer",
       r"Lily and Tom are a married couple. Their annual incomes are \$120 000 and \$280 000 respectively. Assume that salaries tax is charged at progressive rates."
       "\n(a) If their salaries tax is jointly assessed (option 1), find their salaries tax payable.\n(b) If their salaries tax is separately assessed (option 2), find the sum of their salaries tax payable.",
       r"(a) \$7600  (b) \$8800")
cb.add(K, N, 5, 81, "DC1 #5", "short_answer",
       "Continuing from Q4, in order to pay less, which option should Lily and Tom choose?",
       "option 1")
cb.add(K, N, 6, 81, "DC1 #6", "short_answer",
       "When a married couple chooses one of the two options above (joint assessment vs separate assessment), what should be considered in order to pay less salaries tax?",
       "Compare the total salaries tax payable under both options; when both spouses have annual income exceeding the basic allowance, separate assessment usually yields lower tax, whereas if one spouse's income is below the basic allowance, joint assessment makes use of the unused allowance.")

# ==================== 02.06 Consolidation (Con1 - Con6) ====================
N = "02.06 Consolidation"
K = "consolidation"
# Con1 (p050)
cb.add(K, N, 1, 50, "Con1 #1", "short_answer",
       r"The donation to a charity was \$800 000 in 2016. The donation to the charity decreased by 18% in 2017, and then increased by 20% in 2018. Sam claims that the donation to the charity in 2018 was higher as compared to 2016. Do you agree? Explain your answer.",
       "no")
cb.add(K, N, 2, 50, "Con1 #2", "short_answer",
       r"A dough became larger in volume after 2 hours of fermentation. In the first hour, its volume increased by 45%. If the original volume and the final volume were $300\text{ cm}^3$ and $609\text{ cm}^3$ respectively, find the percentage change in the volume of the dough in the second hour.",
       "+40%")
# Con2 (p054)
cb.add(K, N, 3, 54, "Con2 #1", "short_answer",
       "On a bookshelf, there are 50 comic books and 30 non-comic books. Now, the number of comic books increases by 20%. If the total number of books on the bookshelf is 78 now, find the percentage change in the number of non-comic books.",
       "-40%")
cb.add(K, N, 4, 54, "Con2 #2", "short_answer",
       "The length of a rectangle is 40 cm. If its length increases by 17% and its width decreases by 9%, its perimeter becomes 144.56 cm. Find its original width.",
       "28 cm")
# Con3 (p061)
cb.add(K, N, 5, 61, "Con3 #1", "short_answer",
       "Complete row 1 of the table: Original value = 720, Growth rate = 10% per year, Time elapsed = 3 years. Find the growth factor and the new value.",
       "growth factor: 1.1, new value: 958.32", figure="fig_con3_1_2.png")
cb.add(K, N, 6, 61, "Con3 #2", "short_answer",
       r"Complete row 2 of the table: Growth rate = 5% per quarter, Time elapsed = 1 year, New value = \$972 405. Find the original value and the growth factor.",
       r"original value: \$800 000, growth factor: 1.05", figure="fig_con3_1_2.png")
cb.add(K, N, 7, 61, "Con3 #3", "short_answer",
       "Complete row 3 of the table: Original value = 9000, Depreciation rate = 20% per month, Time elapsed = 1 quarter. Find the decay factor and the new value.",
       "decay factor: 0.8, new value: 4608", figure="fig_con3_3_4.png")
cb.add(K, N, 8, 61, "Con3 #4", "short_answer",
       "Complete row 4 of the table: Depreciation rate = 30% per year, Time elapsed = 2 years, New value = 169 050 kg. Find the original value and the decay factor.",
       "original value: 345 000 kg, decay factor: 0.7", figure="fig_con3_3_4.png")
cb.add(K, N, 9, 61, "Con3 #5", "short_answer",
       r"The value of some jewelry increased by 10% yearly starting with 2015. From 2017 onwards, the value of the jewelry decreased by 10% yearly. The value of the jewelry at the beginning of 2017 was \$242 000."
       "\n(a) Find the value of the jewelry at the beginning of (i) 2019, (ii) 2015.\n(b) (i) Find the change in the value of the jewelry from the beginning of 2015 to the beginning of 2019. (ii) Hence, find the percentage change in the value of the jewelry from the beginning of 2015 to the beginning of 2019.",
       r"(a) (i) \$196 020 (ii) \$200 000  (b) (i) -\$3980 (ii) -1.99%")
# Con4 (p068)
cb.add(K, N, 10, 68, "Con4 #1", "short_answer",
       r"Complete row 1 of the table: Interest rate p.a. = 6.6%, Deposit time = 2 years, Amount = \$135 840. Find the principal and the simple interest.",
       r"principal: \$120 000, simple interest: \$15 840", figure="fig_con4_1_4.png")
cb.add(K, N, 11, 68, "Con4 #2", "short_answer",
       r"Complete row 2 of the table: Principal = \$7500, Deposit time = 9 months, Simple interest = \$67.5. Find the interest rate p.a. and the amount.",
       r"interest rate p.a.: 1.2%, amount: \$7567.5", figure="fig_con4_1_4.png")
cb.add(K, N, 12, 68, "Con4 #3", "short_answer",
       r"Complete row 3 of the table: Principal = \$30 000, Interest rate p.a. = 0.8%, Simple interest = \$1080. Find the deposit time and the amount.",
       r"deposit time: 4.5 years, amount: \$31 080", figure="fig_con4_1_4.png")
cb.add(K, N, 13, 68, "Con4 #4", "short_answer",
       r"Complete row 4 of the table: Principal = \$78 000, Deposit time = 3 years and 4 months, Amount = \$87 880. Find the interest rate p.a. and the simple interest.",
       r"interest rate p.a.: 3.8%, simple interest: \$9880", figure="fig_con4_1_4.png")
# Con5 (p074)
cb.add(K, N, 14, 74, "Con5 #1", "short_answer",
       r"Complete row 1 of the table (correct to the nearest dollar): Principal = \$20 000, Interest rate = 10% p.a., compounded yearly, Deposit time = 7 years. Find the amount and compound interest.",
       r"amount: \$38 974, compound interest: \$18 974", figure="fig_con5_1_4.png")
cb.add(K, N, 15, 74, "Con5 #2", "short_answer",
       r"Complete row 2 of the table (correct to the nearest dollar): Interest rate = 6% p.a., compounded half-yearly, Deposit time = 3.5 years, Amount = \$92 631. Find the principal and compound interest.",
       r"principal: \$75 318, compound interest: \$17 313", figure="fig_con5_1_4.png")
cb.add(K, N, 16, 74, "Con5 #3", "short_answer",
       r"Complete row 3 of the table (correct to the nearest dollar): Interest rate = 3.2% p.a., compounded quarterly, Deposit time = 12 months, Compound interest = \$1208. Find the principal and amount.",
       r"principal: \$37 300, amount: \$38 508", figure="fig_con5_1_4.png")
cb.add(K, N, 17, 74, "Con5 #4", "short_answer",
       r"Complete row 4 of the table (correct to the nearest dollar): Principal = \$3240, Interest rate = 11% p.a., compounded monthly, Deposit time = 22 months. Find the amount and compound interest.",
       r"amount: \$3960, compound interest: \$720", figure="fig_con5_1_4.png")
# Con6 (p081)
cb.add(K, N, 18, 81, "Con6 #1", "short_answer",
       r"Alex is single. He lives with two dependent parents who are both aged over 60. His annual income is \$528 000. Find his net chargeable income.",
       r"\$196 000")
cb.add(K, N, 19, 81, "Con6 #2", "short_answer",
       r"William and his wife have 3 children. Their annual incomes are \$663 600 and \$120 000 respectively. Find their salaries tax payable if they are jointly assessed.",
       r"\$10 000")

# ==================== 02.07 Exercise 2.1 (1 - 28) ====================
N = "02.07 Exercise 2.1"
K = "ex2_1"
cb.add(K, N, 1, 55, "Ex 2.1 Q1", "short_answer",
       "Complete the following table.\n(a) Original value = 480, Change = 72.\n(b) New value = 154, Change = 44.\n(c) Original value = 950, Percentage change = -6%.\n(d) New value = 240, Percentage change = -25%.",
       "(a) new value: 552, percentage change: +15%  (b) original value: 110, percentage change: +40%  (c) new value: 893, change: -57  (d) original value: 320, change: -80",
       figure="fig_ex21_1.png")
cb.add(K, N, 2, 55, "Ex 2.1 Q2", "short_answer",
       "Find the new value in each of the following cases.\n(a) 200 first increases by 15% and then decreases by 10%.\n(b) 275 first decreases by 20% and then increases by 25%.",
       "(a) 207  (b) 275")
cb.add(K, N, 3, 55, "Ex 2.1 Q3", "short_answer",
       "There are 360 men and 640 women altogether in a building. Now, the number of men increases by 10% while the number of women decreases by 30%.\n(a) Find the number of men now.\n(b) Find the total number of men and women now.",
       "(a) 396  (b) 844")
cb.add(K, N, 4, 55, "Ex 2.1 Q4", "short_answer",
       r"The price of a stock was \$100. Its price first increased by 20% and then increased by 10%. Find the final price of the stock.",
       r"\$132")
cb.add(K, N, 5, 55, "Ex 2.1 Q5", "short_answer",
       r"The area of a desert was $750\text{ km}^2$ in 2016. Its area increased by 6% in 2017 and then decreased by 8% in 2018. Find the area of the desert in 2018.",
       r"$731.4\text{ km}^2$")
cb.add(K, N, 6, 55, "Ex 2.1 Q6", "short_answer",
       r"Initially, the volume of a balloon was $1500\text{ cm}^3$. Its volume first decreased by 60%, then decreased by 40%, and finally increased by 20%. Find the final volume of the balloon.",
       r"$432\text{ cm}^3$")
cb.add(K, N, 7, 55, "Ex 2.1 Q7", "short_answer",
       "The original width of a picture was 20 cm. Its width first decreased by 30%, then increased by 30%, and finally increased by 5%. Find the final width of the picture.",
       "19.11 cm")
cb.add(K, N, 8, 55, "Ex 2.1 Q8", "short_answer",
       "The quarterly number of visitors to a theme park increased by 25% from spring to summer, and then decreased by 16% from summer to autumn. If the quarterly number of visitors to the theme park in autumn was 509 250, find the quarterly number of visitors in spring.",
       "485 000")
cb.add(K, N, 9, 55, "Ex 2.1 Q9", "short_answer",
       "Steve's energy intake from lunch is 25% less than that from breakfast. His energy intake from dinner is 18% more than that from lunch. If Steve's energy intake from dinner is 708 kcal, find his energy intake from breakfast.",
       "800 kcal")
cb.add(K, N, 10, 55, "Ex 2.1 Q10", "short_answer",
       "In 2005, there were 25 serious oil spill incidents from tankers. The number of serious oil spill incidents decreased by 36% in 2006, and then decreased by 6.25% in 2007.\n(a) Find the number of serious oil spill incidents in 2007.\n(b) Find the percentage change in the number of serious oil spill incidents from 2005 to 2007.",
       "(a) 15  (b) -40%")
cb.add(K, N, 11, 56, "Ex 2.1 Q11", "short_answer",
       "In a district, there were 32 000 teachers two years ago. Last year, the number of teachers decreased by 2.5%. If there are 33 072 teachers this year, find the percentage change in the number of teachers from last year to this year.",
       "+6%")
cb.add(K, N, 12, 56, "Ex 2.1 Q12", "short_answer",
       r"The value of office $A$ is \$10 000 000 while the value of office $B$ is \$25 000 000. If the value of office $A$ decreases by 1% and the value of office $B$ increases by 3%, find the new total value of these two offices.",
       r"\$35 650 000")
cb.add(K, N, 13, 56, "Ex 2.1 Q13", "short_answer",
       "Today, the weights of flour used in making Swiss rolls, chocolate cakes and banana cakes are 2500 g, 3000 g and 2800 g respectively. The weight of flour used tomorrow will be 10% more for Swiss rolls, 25% less for chocolate cakes and 12% more for banana cakes. Find the total weight of flour used tomorrow.",
       "8136 g")
cb.add(K, N, 14, 56, "Ex 2.1 Q14", "short_answer",
       r"Last year, the expenditure on the open day of a school consisted of two parts, which were \$500 for buying souvenirs and \$250 for the meal fee of staff members. If this year the expenditure on souvenirs decreased by 7.5%, and the total expenditure became \$737.5, find"
       "\n(a) the new expenditure on souvenirs,\n(b) the percentage change in the expenditure on the meal fee.",
       r"(a) \$462.5  (b) +10%")
cb.add(K, N, 15, 56, "Ex 2.1 Q15", "short_answer",
       r"Lily sells 640 T-shirts at a loss of 20% and 3360 T-shirts at a profit of 15%. If the cost of each T-shirt is \$28, find"
       "\n(a) her income of selling all the T-shirts,\n(b) the percentage profit or percentage loss of selling all the T-shirts.",
       r"(a) \$122 528  (b) percentage profit: 9.4%")
cb.add(K, N, 16, 56, "Ex 2.1 Q16", "short_answer",
       r"The monthly income of a salesperson consists of two parts, which are \$10 000 of basic salary and \$2000 of bonus. If the basic salary increases by 8% and the bonus decreases by 13%, find the percentage change in the monthly income of the salesperson.",
       "+4.5%")
cb.add(K, N, 17, 56, "Ex 2.1 Q17", "short_answer",
       r"Last week, Mandy did a part-time job at an hourly wage of \$40 for 20 working hours. This week, her hourly wage increases by 25%."
       r"\n(a) Find her new hourly wage."
       r"\n(b) If Mandy wants to earn \$1300 this week, find the percentage change in her working hours.",
       r"(a) \$50  (b) +30%")
cb.add(K, N, 18, 56, "Ex 2.1 Q18", "short_answer",
       "In a city, the number of registered electors was 3 500 000 in 2017. From 2018 to 2019, the number of registered electors increased by 3%. If the number of registered electors in 2019 was 0.734% more than that in 2017, find\n(a) the number of registered electors in 2019,\n(b) the percentage change in the number of registered electors from 2017 to 2018.",
       "(a) 3 525 690  (b) -2.2%")
cb.add(K, N, 19, 56, "Ex 2.1 Q19", "short_answer",
       r"The total overdue fines collected by a library this year was \$9261, which was 5% more than that last year. The total overdue fines last year was 2% less than that two years ago."
       "\n(a) Find the total overdue fines collected by the library two years ago.\n(b) Find the overall percentage change in the total overdue fines in the past two years.",
       r"(a) \$9000  (b) +2.9%")
cb.add(K, N, 20, 56, "Ex 2.1 Q20", "short_answer",
       "The total carbon emissions of a country in 2012 was 4% higher than that in 2011. In 2013, the total carbon emissions was 5% lower than that in 2012. Find the percentage change in the total carbon emissions of the country from 2011 to 2013.",
       "-1.2%")
cb.add(K, N, 21, 57, "Ex 2.1 Q21", "short_answer",
       "In a hospital, the weekly number of seasonal influenza cases diagnosed increased by 25% from week 1 to week 2, and then decreased by 60% from week 2 to week 3 and further decreased by 50% from week 3 to week 4. If the weekly number of seasonal influenza cases diagnosed in week 4 was 14, find\n(a) the weekly number of seasonal influenza cases diagnosed in week 1,\n(b) the percentage change in the weekly number of seasonal influenza cases diagnosed from week 2 to week 4.",
       "(a) 56  (b) -80%")
cb.add(K, N, 22, 57, "Ex 2.1 Q22", "short_answer",
       r"In city $X$, there were 200 000 tourists last year. This year, the number of tourists decreased by 2%, and the average spending by each tourist increased by 8%. Given that the tourists spent a total of \$211 680 000 in city $X$ this year, find"
       "\n(a) the average spending by each tourist last year,\n(b) the percentage change in the total spending by the tourists.",
       r"(a) \$1000  (b) +5.84%")
cb.add(K, N, 23, 57, "Ex 2.1 Q23", "short_answer",
       "An examination can be answered in Chinese or English. Last year, 3600 candidates answered the exam in Chinese. This year, the number of candidates who answered the exam in Chinese increased by 6% and the number of candidates who answered the exam in English decreased by 5%. If a total of 7521 candidates took the exam this year, find\n(a) the number of candidates who answered the exam in English last year,\n(b) the percentage change in the total number of candidates who took the exam.",
       "(a) 3900  (b) +0.28%")
cb.add(K, N, 24, 57, "Ex 2.1 Q24", "short_answer",
       "Last year, a shoe shop bought 75% of its goods from Italy and 25% of its goods from other countries. This year, the quantity of goods bought from Italy increased by 18% and the quantity of goods bought from other countries decreased by 26%. Find the percentage change in the total quantity of goods bought.",
       "+7%")
cb.add(K, N, 25, 57, "Ex 2.1 Q25", "short_answer",
       "Jack mixes some pineapple juice and soda water in the ratio $1 : 4$ by volume to make a fruit punch. If the volume of pineapple juice increases by 15% and the volume of soda water decreases by 23%, find the percentage change in the volume of fruit punch.",
       "-15.4%")
cb.add(K, N, 26, 57, "Ex 2.1 Q26", "short_answer",
       "The base of a parallelogram increases by 60% but its height decreases by $k\\%$. If the area of the parallelogram remains unchanged, find $k$.",
       "37.5")
cb.add(K, N, 27, 57, "Ex 2.1 Q27", "short_answer",
       "If the length and the width of a cuboid both decrease by 15% but its height increases by $k\\%$, then the volume of the cuboid decreases by 13.3%. Find $k$.",
       "20")
cb.add(K, N, 28, 57, "Ex 2.1 Q28", "short_answer",
       r"The total cost \$C of building a fence is given by the formula $C = lwp$, where $l$ m is the length of the fence, $w$ kg is the weight of the wood needed for building 1 m of fence, and \$$p$ is the cost of the wood per kg. Simon plans to build a new fence which is 10% longer than the original one. It is given that the weight of the wood needed for building 1 m of fence decreases by 5% and the cost of the wood per kg decreases by 12%. Find the percentage change in the total cost of building the fence.",
       "-8.04%")

# ==================== 02.08 Exercise 2.2 (1 - 18) ====================
N = "02.08 Exercise 2.2"
K = "ex2_2"
cb.add(K, N, 1, 62, "Ex 2.2 Q1", "short_answer",
       "Complete the following table.\n(a) Original value = 7000, Growth rate = 10% per year, Time elapsed = 4 years.\n(b) Original value = 40 000, Growth rate = 40% per month, Time elapsed = 3 months.",
       "(a) growth factor: 1.1, new value: 10 248.7  (b) growth factor: 1.4, new value: 109 760",
       figure="fig_ex22_1.png")
cb.add(K, N, 2, 62, "Ex 2.2 Q2", "short_answer",
       "Complete the following table.\n(a) Original value = 500, Depreciation rate = 20% per hour, Time elapsed = 2 hours.\n(b) Original value = 60 000, Depreciation rate = 50% per day, Time elapsed = 1 week.",
       "(a) decay factor: 0.8, new value: 320  (b) decay factor: 0.5, new value: 468.75",
       figure="fig_ex22_2.png")
cb.add(K, N, 3, 62, "Ex 2.2 Q3", "short_answer",
       r"The value of a ring was \$4500 in 2015. It increased by 5% per year from 2015 to 2018. Find the value of the ring in 2018, correct to the nearest dollar.",
       r"\$5209")
cb.add(K, N, 4, 62, "Ex 2.2 Q4", "short_answer",
       r"5 years ago, Kay bought a piano for \$60 000. Its value decreased at a depreciation rate of 1% each year. Find the present value of the piano, correct to the nearest dollar.",
       r"\$57 059")
cb.add(K, N, 5, 62, "Ex 2.2 Q5", "short_answer",
       r"The monthly sales target of a company is \$640 000 in January. If it increases by 2% per month, find the monthly sales target in July, correct to the nearest \$100.",
       r"\$720 700")
cb.add(K, N, 6, 62, "Ex 2.2 Q6", "short_answer",
       r"The quarterly financial support Bob needed was \$50 000 when his overseas study started. It then decreased by 4% each quarter. What was the quarterly financial support Bob needed 2 years after the start of his overseas study? (Give the answer correct to the nearest \$0.01.)",
       r"\$36 069.51")
cb.add(K, N, 7, 62, "Ex 2.2 Q7", "short_answer",
       "The number of subscribers at a website is expected to increase at a growth rate of 40% every half year for the next 3 years. If the number of subscribers after 3 years is expected to be 11 294 304, find\n(a) the number of subscribers now,\n(b) the increase in the number of subscribers in the next 3 years.",
       "(a) 1 500 000  (b) 9 794 304")
cb.add(K, N, 8, 62, "Ex 2.2 Q8", "short_answer",
       r"4 years ago, the profit of a music store was \$50 000. Then it decreased by 10% each year. Find"
       "\n(a) the profit of the music store this year,\n(b) the decrease in the profit over the past 4 years.",
       r"(a) \$32 805  (b) \$17 195")
cb.add(K, N, 9, 62, "Ex 2.2 Q9", "short_answer",
       "In an experiment, the total volume of rainwater collected increased by 1% every half hour, and it became 500 mL at 5:00 p.m. Find the increase in the total volume of rainwater collected over the period from 1:00 p.m. to 5:00 p.m. (Give the answer correct to the nearest mL.)",
       "38 mL")
cb.add(K, N, 10, 63, "Ex 2.2 Q10", "short_answer",
       r"The present value of an antique is \$38 000. The value of the antique increases at a constant rate every 5 years, and it is expected to be \$42 940 after 5 years."
       "\n(a) Find the growth factor of the value of the antique.\n(b) Find the value of the antique 30 years later, correct to 3 significant figures.",
       r"(a) 1.13  (b) \$79 100")
cb.add(K, N, 11, 63, "Ex 2.2 Q11", "short_answer",
       "The available storage space of a memory card was 800 MB one month ago, and it is 700 MB now.\n(a) Find the percentage decrease in the available storage space.\n(b) If the available storage space continues to decrease at the same rate as in (a), find the available storage space 4 months from now. (Give the answer correct to the nearest MB.)",
       "(a) 12.5%  (b) 410 MB")
cb.add(K, N, 12, 63, "Ex 2.2 Q12", "short_answer",
       r"The present values of a set of stamp $X$ and a set of stamp $Y$ are \$4500 and \$6000 respectively. The values of stamp $X$ and stamp $Y$ increase by 13% and 4% each year respectively. Tom claims that the value of stamp $X$ will be higher than that of stamp $Y$ after 4 years. Do you agree? Explain your answer.",
       "yes")
cb.add(K, N, 13, 63, "Ex 2.2 Q13", "short_answer",
       r"The advertising expense of a company first increased by 10% per year from 2011 to 2013, and then decreased by 20% per year from 2013 to 2016. If the advertising expense of the company in 2011 was \$15 000, find the advertising expense of the company in"
       "\n(a) 2013,\n(b) 2016.",
       r"(a) \$18 150  (b) \$9292.8")
cb.add(K, N, 14, 63, "Ex 2.2 Q14", "short_answer",
       "The number of a species of endangered animals is 2888 now, and it decreased by 5% per year in the past.\n(a) Find the number of the animals two years ago.\n(b) Find the percentage change in the number of the animals over the past two years.",
       "(a) 3200  (b) -9.75%")
cb.add(K, N, 15, 63, "Ex 2.2 Q15", "short_answer",
       r"Mr. Chan's monthly salary increases by 10% every two years. His monthly salary is \$24 200 now."
       "\n(a) What was his monthly salary 4 years ago?\n(b) Find the percentage change in Mr. Chan's monthly salary from 4 years ago to 2 years later.",
       r"(a) \$20 000  (b) +33.1%")
cb.add(K, N, 16, 63, "Ex 2.2 Q16", "short_answer",
       "The enrollment quota of a faculty has decreased by 20% every 2 years since 2007.\n(a) Find the percentage change in the enrollment quota of the faculty over 6 years.\n(b) In 2015, the enrollment quota of the faculty was 256. Find the enrollment quota of the faculty in 2009.",
       "(a) -48.8%  (b) 500")
cb.add(K, N, 17, 63, "Ex 2.2 Q17", "short_answer",
       "Before 2010, the population of a country increased by $x\\%$ each year. It is given that the populations of the country in 2006 and 2008 were 12 500 000 and 15 125 000 respectively.\n(a) Find $x$.\n(b) Starting from 2010, the population of the country decreased by 5% each year. Find the population of the country in 2015, correct to the nearest 1000.",
       "(a) 10  (b) 14 166 000")
cb.add(K, N, 18, 63, "Ex 2.2 Q18", "short_answer",
       "The annual gold production of a country increased by 10% every year. The sum of the annual gold productions of the country from 2014 to 2016 was 14 895 kg. Find the sum of the annual gold productions from 2016 to 2019, correct to the nearest kg.",
       "23 094 kg")

# ==================== 02.09 Exercise 2.3 (1 - 20) ====================
N = "02.09 Exercise 2.3"
K = "ex2_3"
cb.add(K, N, 1, 68, "Ex 2.3 Q1", "short_answer",
       r"A sum of \$1000 is deposited in a bank. Find the simple interest in each of the following cases."
       "\n(a) Interest rate = 2% p.a., deposit time = 5 years\n(b) Interest rate = 3% p.a., deposit time = 4 years",
       r"(a) \$100  (b) \$120")
cb.add(K, N, 2, 68, "Ex 2.3 Q2", "short_answer",
       r"A sum of \$8000 is deposited in a bank. Find the simple interest in each of the following cases."
       "\n(a) Interest rate = 2% p.a., deposit time = 0.5 year\n(b) Interest rate = 4% p.a., deposit time = 9 months",
       r"(a) \$80  (b) \$240")
cb.add(K, N, 3, 68, "Ex 2.3 Q3", "short_answer",
       r"Gary deposits \$30 000 in a bank at a simple interest rate of 3.5% p.a. Find the amount after"
       "\n(a) 2 years,\n(b) 3 years.",
       r"(a) \$32 100  (b) \$33 150")
cb.add(K, N, 4, 68, "Ex 2.3 Q4", "short_answer",
       r"A sum of \$64 000 is deposited in a bank at a simple interest rate of 6% p.a. Find the amount after"
       "\n(a) two and a half years,\n(b) 3 years and 4 months.",
       r"(a) \$73 600  (b) \$76 800")
cb.add(K, N, 5, 68, "Ex 2.3 Q5", "short_answer",
       r"Mr. Wong borrows some money from a bank at an interest rate of 7.2% p.a. If he has to pay a simple interest of \$154 800 after 5 years, find the sum of money borrowed.",
       r"\$430 000")
cb.add(K, N, 6, 68, "Ex 2.3 Q6", "short_answer",
       r"Ms. Cheng deposits a sum of money in a bank at a simple interest rate of 5% p.a. If the amount received after 146 days is \$459 000, find the sum of money deposited. (Take 1 year = 365 days.)",
       r"\$450 000")
cb.add(K, N, 7, 68, "Ex 2.3 Q7", "short_answer",
       r"A sum of \$30 000 is deposited in a bank at an interest rate of 1.1% p.a. How long will it take to receive a simple interest of \$2970?",
       "9 years")
cb.add(K, N, 8, 68, "Ex 2.3 Q8", "short_answer",
       r"Vivian deposits \$79 000 in a bank at a simple interest rate of 2.4% p.a. How long will it take to receive an amount of \$80 106?",
       "7 months")
cb.add(K, N, 9, 68, "Ex 2.3 Q9", "short_answer",
       r"Titus borrows \$120 000 from a bank. If he has to pay a simple interest of \$75 000 after 5 years, find the interest rate per annum.",
       "12.5%")
cb.add(K, N, 10, 69, "Ex 2.3 Q10", "short_answer",
       r"Carmen deposits \$180 000 in a bank at a simple interest rate. The amount received after 2.5 years is \$220 500. Find the interest rate per annum.",
       "9%")
cb.add(K, N, 11, 69, "Ex 2.3 Q11", "short_answer",
       r"Andrew deposits a sum of money in a bank at an interest rate of 7% p.a. If the simple interest received after 6 years is \$1 522 500, find the amount.",
       r"\$5 147 500")
cb.add(K, N, 12, 69, "Ex 2.3 Q12", "short_answer",
       r"Lucy deposits a sum of money in a bank at an interest rate of 4.8% p.a. If the amount received after 12 years and 10 months is \$140 592, find the simple interest received.",
       r"\$53 592")
cb.add(K, N, 13, 69, "Ex 2.3 Q13", "short_answer",
       r"Mary has \$50 000. She deposits \$30 000 in bank $X$ at an interest rate of 3% p.a. and then deposits the rest in bank $Y$ at an interest rate of 2.5% p.a. Find the total simple interest received after 2 years.",
       r"\$2800")
cb.add(K, N, 14, 69, "Ex 2.3 Q14", "short_answer",
       "A sum of money is deposited in a bank at a simple interest rate for 10 years. If the amount received is 2 times the principal, find the interest rate per annum.",
       "10%")
cb.add(K, N, 15, 69, "Ex 2.3 Q15", "short_answer",
       "Betty borrows some money from a bank. If the simple interest she has to pay after 12 years and 6 months is half of the principal, find the interest rate per annum.",
       "4%")
cb.add(K, N, 16, 69, "Ex 2.3 Q16", "short_answer",
       r"Daisy has \$19 000. She deposits half of it in bank $P$ at a simple interest rate of 1.5% p.a. for 3 years and 4 months."
       "\n(a) Find the amount that she receives from bank $P$.\n(b) Daisy deposits the other half in bank $Q$ at a simple interest rate of 2% p.a. How long will it take for her to receive the same amount as in (a)?",
       r"(a) \$9975  (b) 2.5 years")
cb.add(K, N, 17, 69, "Ex 2.3 Q17", "short_answer",
       r"Eva deposited \$71 500 in a bank at a simple interest rate of 3.3% p.a. 2 years ago. Now the interest rate is increased to 3.5% p.a. Find the amount received 4 years from now.",
       r"\$86 229")
cb.add(K, N, 18, 69, "Ex 2.3 Q18", "short_answer",
       r"Alan bought a house using the money borrowed from a bank at the beginning of 2010. He will fully repay the loan at the beginning of 2040. If the simple interest rate decreases from 8% p.a. to 7.5% p.a., the interest he will have to pay at the beginning of 2040 decreases by \$375 000. How much did he borrow from the bank?",
       r"\$2 500 000")
cb.add(K, N, 19, 69, "Ex 2.3 Q19", "short_answer",
       r"Louis deposits \$420 000 in a bank at a simple interest rate. The amount received after 4 years and 3 months will be \$527 100. If the principal and the deposit time remain unchanged, what is the required increase in the interest rate per annum such that the amount received increases to \$562 800?",
       "2%")
cb.add(K, N, 20, 69, "Ex 2.3 Q20", "short_answer",
       r"Mr. Lau deposits \$$Y$ in Bank of Town at a simple interest rate of 3% p.a. for 8 years. Mr. Kwan deposits \$$Z$ in Bank of City at a simple interest rate of 4% p.a. for 6 years. Mr. Kwan's interest is 30% more than Mr. Lau's interest."
       "\n(a) Express $Z$ in terms of $Y$.\n(b) If the difference between the interest received by Mr. Lau and the interest received by Mr. Kwan is \\$864, find $Y$ and $Z$.",
       r"(a) $Z = 1.3Y$  (b) $Y = 12 000, Z = 15 600$")

# ==================== 02.10 Exercise 2.4 (1 - 21) ====================
N = "02.10 Exercise 2.4"
K = "ex2_4"
cb.add(K, N, 1, 75, "Ex 2.4 Q1", "short_answer",
       r"Complete the following table. (Assume the interest is compounded yearly. Give answers correct to 2 decimal places if necessary.)"
       r"\n(a) Principal = \$4200, Interest rate p.a. = 2%, Deposit time = 5 years."
       r"\n(b) Principal = \$31 000, Interest rate p.a. = 3.7%, Deposit time = 3 years."
       r"\n(c) Principal = \$18 000, Interest rate p.a. = 6%, Deposit time = 8 years.",
       r"(a) amount: \$4637.14, compound interest: \$437.14  (b) amount: \$34 569.63, compound interest: \$3569.63  (c) amount: \$28 689.27, compound interest: \$10 689.27",
       figure="fig_ex24_1.png")
cb.add(K, N, 2, 75, "Ex 2.4 Q2", "short_answer",
       r"Complete the following table. (Assume the interest is compounded half-yearly. Give answers correct to 2 decimal places if necessary.)"
       r"\n(a) Principal = \$5000, Interest rate p.a. = 10%, Deposit time = 24 months."
       r"\n(b) Principal = \$65 000, Interest rate p.a. = 7%, Deposit time = 6 years.",
       r"(a) amount: \$6077.53, compound interest: \$1077.53  (b) amount: \$98 219.46, compound interest: \$33 219.46",
       figure="fig_ex24_2.png")
cb.add(K, N, 3, 75, "Ex 2.4 Q3", "short_answer",
       r"Kenny deposits \$12 300 in a bank at an interest rate of 4% p.a., compounded yearly. Find the amount and the compound interest after 3 years.",
       r"amount: \$13 835.83, compound interest: \$1535.83")
cb.add(K, N, 4, 75, "Ex 2.4 Q4", "short_answer",
       r"A sum of \$100 000 is deposited in a bank at an interest rate of 5% p.a. for 48 months, compounded yearly. Find the compound interest.",
       r"\$21 550.63")
cb.add(K, N, 5, 75, "Ex 2.4 Q5", "short_answer",
       r"Peter borrows \$76 000 from a bank at an interest rate of 9% p.a. Assume that the loan and interest will be repaid after 3 years only. Find the compound interest he has to pay after 3 years if the interest is compounded"
       "\n(a) half-yearly,\n(b) monthly.",
       r"(a) \$22 971.76  (b) \$23 457.03")
cb.add(K, N, 6, 75, "Ex 2.4 Q6", "short_answer",
       r"A sum of \$80 000 is deposited in a bank at an interest rate of 6% p.a. for 1.5 years, compounded quarterly. Find the amount and the compound interest.",
       r"amount: \$87 475.46, compound interest: \$7475.46")
cb.add(K, N, 7, 75, "Ex 2.4 Q7", "short_answer",
       r"Lily borrows \$27 000 from a bank at an interest rate of 18% p.a. for 3.5 years, compounded monthly. Assume that the loan and interest will be repaid after 3.5 years only. Is the interest she has to pay more than \$23 000? Explain your answer.",
       "yes")
cb.add(K, N, 8, 75, "Ex 2.4 Q8", "short_answer",
       r"Zoe deposits a sum of money in a bank at an interest rate of 3.1% p.a., compounded yearly. She can receive an amount of \$54 751 after 5 years. How much does she deposit? (Give the answer correct to the nearest dollar.)",
       r"\$47 000")
cb.add(K, N, 9, 76, "Ex 2.4 Q9", "short_answer",
       r"Gary borrows a sum of money from a bank at an interest rate of 4% p.a., compounded half-yearly. After 2 years, he has to pay an interest of \$2886. Assume that the loan and interest will be repaid after 2 years only. Find the sum of money Gary borrowed, correct to the nearest dollar.",
       r"\$35 010")
cb.add(K, N, 10, 76, "Ex 2.4 Q10", "short_answer",
       r"Mr. Leung deposits \$30 000 in a bank at an interest rate of 7.3% p.a. for 45 days, compounded daily. Someone claims that the interest received is more than \$250. Do you agree? Explain your answer. (Take 1 year = 365 days.)",
       "yes")
cb.add(K, N, 11, 76, "Ex 2.4 Q11", "short_answer",
       r"Helen deposits \$29 500 in a bank at an interest rate of 3% p.a. for 24 months, compounded yearly. Keith deposits \$29 500 in a bank at an interest rate of 2.8% p.a. for 30 months, compounded quarterly."
       "\n(a) Who will receive more interest? Explain your answer.\n(b) Find the difference between the interest received by Helen and the interest received by Keith.",
       r"(a) Keith  (b) \$332.91")
cb.add(K, N, 12, 76, "Ex 2.4 Q12", "short_answer",
       r"Irene has \$3000. She deposits \$1800 in bank $A$ at an interest rate of 2.8% p.a., compounded yearly. Then she deposits the rest in bank $B$ at an interest rate of 2% p.a., compounded half-yearly. Find the total compound interest she will receive after 7 years.",
       r"\$564.35")
cb.add(K, N, 13, 76, "Ex 2.4 Q13", "short_answer",
       r"John deposits \$130 000 in a bank at an interest rate of 12% p.a. for 2 years, compounded monthly."
       "\n(a) Find the interest he will receive.\n(b) If the interest is calculated as simple interest, how much less will he receive?",
       r"(a) \$35 065.51  (b) \$3865.51")
cb.add(K, N, 14, 76, "Ex 2.4 Q14", "short_answer",
       r"Billy deposited a sum of money in bank $A$ at an interest rate of 3.6% p.a. for 1 year, compounded monthly. The compound interest received was \$274.5."
       "\n(a) Find the principal.\n(b) Billy withdrew the amount and transferred it to bank $B$ at an interest rate of 3% p.a. for 18 months, compounded half-yearly. Find the amount received from bank $B$.\n(Give the answers correct to the nearest dollar.)",
       r"(a) \$7500  (b) \$8130")
cb.add(K, N, 15, 76, "Ex 2.4 Q15", "short_answer",
       r"Mrs. Chan deposits \$16 000 in bank $X$ at a simple interest rate of 6% p.a. She also deposits a sum of money in bank $Y$ at an interest rate of 2.2% p.a., compounded quarterly. After 5 years, the interest received from bank $X$ is the same as the interest received from bank $Y$. Find the sum of money deposited in bank $Y$, correct to the nearest dollar.",
       r"\$41 407")
cb.add(K, N, 16, 77, "Ex 2.4 Q16", "short_answer",
       r"A sum of \$5000 is deposited in a bank for half a year. The interest is compounded quarterly. If the amount received is \$5408, find the interest rate per annum.",
       "16%")
cb.add(K, N, 17, 77, "Ex 2.4 Q17", "short_answer",
       r"Tom deposits \$17 500 in a bank for 3 years. The interest is compounded half-yearly. The interest rate is 3.8% p.a. for the first two years. The interest rate increases to 4% p.a. for the subsequent year. Find the amount Tom will receive.",
       r"\$19 653.50")
cb.add(K, N, 18, 77, "Ex 2.4 Q18", "short_answer",
       r"Carol is going to deposit \$30 000 in a bank for 15 years. The interest is compounded yearly at 7% p.a. At the beginning of the 9th year, she will deposit \$10 000 into the same account."
       "\n(a) Find the amount she will receive after 15 years.\n(b) If Carol expects to receive an amount of \\$150 000 after 15 years, how much does she need to deposit at the beginning?",
       r"(a) \$98 831.71  (b) \$48 532.73")
cb.add(K, N, 19, 77, "Ex 2.4 Q19", "short_answer",
       r"A bank offers the following three deposit plans."
       "\nPlan $X$: Interest rate of 3.5% p.a., compounded quarterly\nPlan $Y$: Interest rate of 3% p.a., compounded monthly\nPlan $Z$: Interest rate of 3.3% p.a., simple interest"
       r"\nEric wants to deposit \$43 000 in the bank for 2 years. Which plan should he choose in order to receive the most interest? Explain your answer.",
       "plan $X$")
cb.add(K, N, 20, 77, "Ex 2.4 Q20", "short_answer",
       r"Joe wants to borrow \$70 000 from one of the three banks $D$, $E$ and $F$ for 3 years. The plans offered by the banks are as shown in the figure. Assume that the loan and interest will be repaid after 3 years only. Which bank should Joe choose in order to repay the least? Explain your answer.",
       "bank $F$", figure="fig_ex24_20.png")
cb.add(K, N, 21, 77, "Ex 2.4 Q21", "short_answer",
       r"At the beginning of a month, Mr. Wong borrows \$54 000 from a bank at an interest rate of 36% p.a., compounded monthly."
       "\n(a) Find the amount that Mr. Wong owes the bank at the end of the 2nd month.\n(b) Starting from the 3rd month, Mr. Wong repays \\$5000 at the beginning of every month. Find the amount that he still owes the bank at the end of the 5th month.",
       r"(a) \$57 288.6  (b) \$47 167.85")

# ==================== 02.11 Exercise 2.5 (1 - 18) ====================
N = "02.11 Exercise 2.5"
K = "ex2_5"
cb.add(K, N, 1, 82, "Ex 2.5 Q1", "short_answer",
       "Mary is single and lives with two dependent parents who are aged over 60. Find her total allowance.",
       r"\$332 000")
cb.add(K, N, 2, 82, "Ex 2.5 Q2", "short_answer",
       "Mr. Wong and Mrs. Wong have two children. They are jointly assessed. Find their total allowance.",
       r"\$504 000")
cb.add(K, N, 3, 82, "Ex 2.5 Q3", "short_answer",
       r"The total annual income of Mr. Ho and Mrs. Ho is \$398 000. If they are jointly assessed, find their net chargeable income.",
       r"\$134 000")
cb.add(K, N, 4, 82, "Ex 2.5 Q4", "short_answer",
       r"Dora is single. She lives with two dependent grandparents who are both aged over 60. Her annual income is \$390 000. Find her net chargeable income.",
       r"\$58 000")
cb.add(K, N, 5, 82, "Ex 2.5 Q5", "short_answer",
       r"The net chargeable income of Peter is \$6100. Find his salaries tax payable if his salaries tax is charged at progressive rates.",
       r"\$122")
cb.add(K, N, 6, 82, "Ex 2.5 Q6", "short_answer",
       r"The net chargeable income of Daniel is \$127 000. Find his salaries tax payable if his salaries tax is charged at progressive rates.",
       r"\$6700")
cb.add(K, N, 7, 82, "Ex 2.5 Q7", "short_answer",
       r"The annual income of Nancy is \$192 000. If her total allowance is \$132 000 and her salaries tax is charged at progressive rates, find her salaries tax payable.",
       r"\$1600")
cb.add(K, N, 8, 82, "Ex 2.5 Q8", "short_answer",
       r"The annual income of Kelvin is \$392 000. If his total allowance is \$232 000 and his salaries tax is charged at progressive rates, find his salaries tax payable.",
       r"\$10 400")
cb.add(K, N, 9, 82, "Ex 2.5 Q9", "short_answer",
       r"Amy is single. Her annual income is \$128 000. Find her salaries tax payable if her salaries tax is charged at progressive rates.",
       r"\$0")
cb.add(K, N, 10, 83, "Ex 2.5 Q10", "short_answer",
       r"The annual incomes of Sandy and her husband are \$276 000 and \$114 000 respectively. Find their salaries tax payable if they are jointly assessed and their salaries tax is charged at progressive rates.",
       r"\$6600")
cb.add(K, N, 11, 83, "Ex 2.5 Q11", "short_answer",
       "Eric is single. He lives with two dependent parents who are both aged over 60. If he does not need to pay any salaries tax, find his highest possible annual income.",
       r"\$332 000")
cb.add(K, N, 12, 83, "Ex 2.5 Q12", "short_answer",
       r"Nick is single. He lives with two dependent parents who are both aged over 60. His annual income is \$576 000."
       "\n(a) Find his net chargeable income.\n(b) Find the salaries tax payable.",
       r"(a) \$244 000  (b) \$23 480")
cb.add(K, N, 13, 83, "Ex 2.5 Q13", "short_answer",
       r"Mr. and Mrs. Cheung's total annual income is \$660 000. They have 2 children and live with a dependent parent who is aged over 60. Find their salaries tax payable if they are jointly assessed.",
       r"\$1600")
cb.add(K, N, 14, 83, "Ex 2.5 Q14", "short_answer",
       r"Mr. and Mrs. Lam's annual incomes are \$552 000 and \$108 000 respectively. They have a son and live with a dependent grandparent who is aged over 60. Find their salaries tax payable if they are jointly assessed.",
       r"\$12 640")
cb.add(K, N, 15, 83, "Ex 2.5 Q15", "short_answer",
       r"Jack is single. His annual income is \$4 000 000. Find his salaries tax payable.",
       r"\$600 000")
cb.add(K, N, 16, 83, "Ex 2.5 Q16", "short_answer",
       r"Oscar's net chargeable income is \$50 000, which is half that of Roy. By what percentage is Oscar's salaries tax payable less than that of Roy?",
       "75%")
cb.add(K, N, 17, 83, "Ex 2.5 Q17", "short_answer",
       r"If Dickson's salaries tax is charged at progressive rates, his salaries tax payable is \$7680. Find his net chargeable income.",
       r"\$136 800")
cb.add(K, N, 18, 83, "Ex 2.5 Q18", "short_answer",
       "Emily is single. She lives with two dependent parents who are both aged over 60.\n(a) Find her total allowance.\n(b) (i) Let \\$$x$ be Emily's annual income. If she needs to pay salaries tax charged at standard rate, express the amount of salaries tax paid by Emily in terms of $x$. (ii) Find the minimum annual income of Emily such that she needs to pay the salaries tax charged at standard rate.",
       r"(a) \$332 000  (b) (i) \$0.15$x$ (ii) \$3 722 000")

# ==================== 02.12 Chapter Quiz 1 (1 - 9) ====================
N = "02.12 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 84, "CQ Q1", "single_choice",
       "Determine whether the following is true or false: 250 decreases by 10% and then increases by 50%. Its overall percentage change is +35%.",
       "A", options=["True", "False"], correct=1)
cb.add(K, N, 2, 84, "CQ Q2", "single_choice",
       "Determine whether the following is true or false: When a number decreases by 50% and then decreases by 50%, its value becomes zero.",
       "B", options=["True", "False"], correct=2)
cb.add(K, N, 3, 84, "CQ Q3", "single_choice",
       "Determine whether the following is true or false: A number first changes by -25%, and then changes by +20%. Its value remains unchanged.",
       "B", options=["True", "False"], correct=2)
cb.add(K, N, 4, 84, "CQ Q4", "single_choice",
       r"In 2013, Joyce bought a computer at \$8200. Its value depreciated at a constant rate per year. If the value of the computer was \$7954 in 2014, find the value of the computer in 2019, correct to the nearest dollar.",
       "C", options=[r"\$6625", r"\$6724", r"\$6830", r"\$7042"], correct=3)
cb.add(K, N, 5, 84, "CQ Q5", "single_choice",
       r"A sum of \$10 000 is deposited in a bank for 1 year. Which of the following conditions give the same interest?"
       "\nI. 4% p.a., compounded half-yearly\nII. 4% p.a., simple interest\nIII. 4.04% p.a., compounded yearly\nIV. 4.04% p.a., simple interest",
       "D", options=["I and II only", "II and III only", "I, II and III only", "I, III and IV only"], correct=4)
cb.add(K, N, 6, 84, "CQ Q6", "single_choice",
       "Consider the formula $z = x + 2y$. If $x$ and $y$ both increase by 20%, then the percentage increase in $z$ is",
       "A", options=["20%.", "40%.", "60%.", "120%."], correct=1)
cb.add(K, N, 7, 85, "CQ Q7", "short_answer",
       "The number of bacteria grows by 20% every 15 minutes. At 09:00, there are 240 000 bacteria.\n(a) Find the number of bacteria at 09:30.\n(b) At 10:00, an antibiotic is added to the bacteria. The number of bacteria decreases by 8% every 2 minutes. Someone claims that the number of bacteria after 10:18 will be less than the number of bacteria at 09:00. Do you agree? Explain your answer.",
       "(a) 345 600  (b) yes")
cb.add(K, N, 8, 85, "CQ Q8", "short_answer",
       r"Ken deposits \$950 000 in bank $B$ and bank $C$ in the ratio $14 : 5$."
       "\n(a) If the interest rate in bank $B$ is 2% p.a., compounded half-yearly, find the interest received from bank $B$ after 1.5 years.\n(b) Let $R\\%$ p.a. be the simple interest rate in bank $C$. If Ken will receive an amount of \\$262 375 from bank $C$ after 2 years and 3 months, find $R$.",
       r"(a) \$21 210.7  (b) 2.2")
cb.add(K, N, 9, 85, "CQ Q9", "short_answer",
       r"In the current financial year (2019/20 allowances and progressive rates), Chris and Bonnie are a married couple, and they have 1 child. Bonnie's annual income is \$120 000 and Chris' annual income is 245% more than Bonnie's. Assume that they are jointly assessed and the salaries tax is charged at progressive rates."
       "\n(a) Find their salaries tax payable.\n(b) If Chris and Bonnie's annual incomes increase by 40% and 10% respectively, how much more will they need to pay for the salaries tax?",
       r"(a) \$9000  (b) \$29 060")

# ==================== 02.13 Revision Exercise 2 (1 - 43) ====================
N = "02.13 Revision Exercise 2"
K = "rev_ex2"
cb.add(K, N, 1, 86, "Rev Ex 2 Q1", "short_answer",
       "A fitness centre had 400 members 2 months ago. The number of members increased by 20% last month and decreased by 5% this month. Find the change in the number of members over the last 2 months.",
       "+56")
cb.add(K, N, 2, 86, "Rev Ex 2 Q2", "short_answer",
       "The weight of a dog increased by 25% from September to October and decreased by 16% from October to November. If the weight of the dog in November was 13.02 kg, find the weight of the dog in September.",
       "12.4 kg")
cb.add(K, N, 3, 86, "Rev Ex 2 Q3", "short_answer",
       "The length and the width of a rectangle are 40 cm and 28 cm respectively. If the length increases by 17% but the width decreases by 9%, find\n(a) the new perimeter of the rectangle,\n(b) the new area of the rectangle.",
       r"(a) 144.56 cm  (b) $1192.464\text{ cm}^2$")
cb.add(K, N, 4, 86, "Rev Ex 2 Q4", "short_answer",
       "Compared to last week, the number of customers of a restaurant this week decreases by 16%, but the average amount spent by each customer increases by 15%. Find the percentage change in the revenue of the restaurant during these two weeks.",
       "-3.4%")
cb.add(K, N, 5, 86, "Rev Ex 2 Q5", "short_answer",
       r"The value of a famous painting is \$960 000 now. If the value of the painting increased by 8% per year over the last 4 years, and will continue to increase at the same rate in the next 3 years, find its value"
       r"\n(a) 3 years later,\n(b) 4 years ago.\n(Give the answers correct to the nearest \$1000.)",
       r"(a) \$1 209 000  (b) \$706 000")
cb.add(K, N, 6, 86, "Rev Ex 2 Q6", "short_answer",
       "The number of audiences of a TV channel decreases by 1.5% every quarter. If the present number of audiences is 1 800 000, find the decrease in the number of audiences in the past 2 years, correct to the nearest integer.",
       "231 247")
cb.add(K, N, 7, 86, "Rev Ex 2 Q7", "short_answer",
       "The value of a stamp increases by 20% each year. Will the value of the stamp after 4 years be less than twice its present value? Explain your answer.",
       "no")
cb.add(K, N, 8, 86, "Rev Ex 2 Q8", "short_answer",
       r"A sum of \$78 000 is deposited in a bank at a simple interest rate of 6% p.a. for 16 months. Find the amount.",
       r"\$84 240")
cb.add(K, N, 9, 87, "Rev Ex 2 Q9", "short_answer",
       "Tim deposits a sum of money in a bank for 2 years and 6 months. If the simple interest received is one-tenth of the principal, find the interest rate per annum.",
       "4%")
cb.add(K, N, 10, 87, "Rev Ex 2 Q10", "short_answer",
       r"Chris deposits \$30 000 in bank $X$ at a simple interest rate of 5% p.a. and \$$y$ in bank $Y$ at a simple interest rate of 4% p.a. If the amounts he will receive after 5 years from bank $X$ and from bank $Y$ are the same, find $y$.",
       "31 250")
cb.add(K, N, 11, 87, "Rev Ex 2 Q11", "short_answer",
       r"Andy deposits \$3800 in a bank at an interest rate of 2.5% p.a. for 6 years, compounded yearly. Find the compound interest, correct to the nearest \$0.1.",
       r"\$606.8")
cb.add(K, N, 12, 87, "Rev Ex 2 Q12", "short_answer",
       r"Doris plans to borrow \$400 000 from a bank for 3 years. Bank $X$ offers an interest rate of 5.2% p.a., compounded quarterly. Bank $Y$ offers an interest rate of 6% p.a., compounded every 4 months. Assume that the loan and interest will be repaid after 3 years only. Which bank should she choose in order to pay less interest? Explain your answer.",
       "bank $X$")
cb.add(K, N, 13, 87, "Rev Ex 2 Q13", "short_answer",
       r"A sum of money is deposited in a bank at an interest rate of 5.4% p.a. for 2 years and 8 months, compounded monthly. If the interest received is \$3000, find the principal, correct to the nearest dollar.",
       r"\$19 422")
cb.add(K, N, 14, 87, "Rev Ex 2 Q14", "short_answer",
       r"Benny and his wife have a child. They live with a dependent grandparent who is aged over 60. The total annual income of Benny and his wife is \$525 000. If they are jointly assessed, find their net chargeable income.",
       r"\$41 000")
cb.add(K, N, 15, 87, "Rev Ex 2 Q15", "short_answer",
       r"Bill is single and his annual income is \$278 800. If his salaries tax is charged at progressive rates, find his salaries tax payable.",
       r"\$8520")
cb.add(K, N, 16, 87, "Rev Ex 2 Q16", "short_answer",
       r"Mr. and Mrs. Wong's annual incomes are \$835 200 and \$120 000 respectively. They have two children and live with two dependent parents who are both aged over 60. If they are jointly assessed, find their salaries tax payable.",
       r"\$24 704")
cb.add(K, N, 17, 87, "Rev Ex 2 Q17", "short_answer",
       r"The area of arable land in a city first decreased by 6%, then further decreased by 12% and finally increased by 5% from 3 years ago to this year. If the decrease in the area of arable land was $3943.2\text{ m}^2$, find the area of arable land 3 years ago.",
       r"$30 000\text{ m}^2$")
cb.add(K, N, 18, 87, "Rev Ex 2 Q18", "short_answer",
       "The production cost of a product consists of the costs of materials, labour and maintenance. The costs of materials and labour are 45% and 25% of the production cost respectively. If the cost of labour increases by 20% and the costs of materials and maintenance decrease by 5% and 10% respectively, find the percentage change in the production cost.",
       "-0.25%")
cb.add(K, N, 19, 87, "Rev Ex 2 Q19", "short_answer",
       "If the base of a triangle decreases by 30%, find the percentage change in the height of the triangle such that its area increases by 40%.",
       "+100%")
cb.add(K, N, 20, 88, "Rev Ex 2 Q20", "short_answer",
       r"Amy and Betty both deposit some money in the same bank at a simple interest rate of 3% p.a. for the same deposit time. Amy deposits \$2000 more than Betty does. If the simple interest Amy will receive is \$240 more than that of Betty, find the deposit time.",
       "4 years")
cb.add(K, N, 21, 88, "Rev Ex 2 Q21", "short_answer",
       "Over the last 5 years, the population of a city decreased by 10% per year. Now the population of the city is expected to increase by 8% per year for the coming 8 years. Find the percentage change in the population of the city from 5 years ago to 8 years later. (Give the answer correct to 3 significant figures.)",
       "+9.26%")
cb.add(K, N, 22, 88, "Rev Ex 2 Q22", "short_answer",
       r"The electricity consumption of a factory increased at a constant rate per year from 2010 to 2017. The factory consumed 20 000 units and 22 000 units of electricity in 2010 and 2011 respectively."
       "\n(a) Find the growth factor of the electricity consumption.\n(b) It is given that the charge for 1 unit of electricity was \\$1.2 in 2014 and the charge increased by 2% per year. Find the electricity bill of the factory in 2017, correct to the nearest dollar.",
       r"(a) 1.1  (b) \$49 690")
cb.add(K, N, 23, 88, "Rev Ex 2 Q23", "short_answer",
       r"Carmen deposits a sum of money in a bank at an interest rate of 2% p.a. for 3.5 years, compounded half-yearly. The interest for the 2nd year will be \$984.2."
       "\n(a) Find the sum of money that Carmen deposits.\n(b) Find the interest Carmen will receive after 3.5 years.\n(Give the answers correct to the nearest dollar.)",
       r"(a) \$48 000  (b) \$3462")
cb.add(K, N, 24, 88, "Rev Ex 2 Q24", "short_answer",
       r"Wendy is single. She lives with two dependent parents and two dependent grandparents who are all aged over 60. She had an annual salary of \$588 000 last year, and received a bonus of \$20 000 at the end of last year."
       "\n(a) Find the net chargeable income of Wendy last year.\n(b) This year, Wendy's annual salary increases by 8%, but she does not receive any bonus. Find the percentage change in her salaries tax payable.",
       r"(a) \$76 000  (b) +83.9% (or +83.93%)")
cb.add(K, N, 25, 88, "Rev Ex 2 Q25", "short_answer",
       r"Tom deposits \$50 000 in a bank at an interest rate of 9% p.a., compounded monthly. Starting from the 2nd month, he withdraws \$3000 from the amount at the beginning of each month."
       "\n(a) How much does he have in the bank at the end of the 1st month?\n(b) How much does he still have in the bank immediately after withdrawing the money for the third time? (Give the answer correct to 2 decimal places.)",
       r"(a) \$50 375  (b) \$42 074.56")
cb.add(K, N, 26, 88, "Rev Ex 2 Q26", "short_answer",
       r"It is given that the values of necklaces $A$ and $B$ have depreciated by 3% and 2% every month respectively. Their values are now \$27 444 and \$33 205 respectively."
       "\n(a) Find the values of necklaces $A$ and $B$ 4 months ago.\n(b) 4 months ago, the owner of a jewelry shop bought these two necklaces with the prices calculated in (a). If the owner sells necklace $A$ at a profit of 12% and sells necklace $B$ at a loss of 8% now, find the overall percentage profit or percentage loss of selling the necklaces.\n(Give the answers correct to 3 significant figures.)",
       r"(a) A: \$31 000, B: \$36 000  (b) percentage profit: 1.25%")
cb.add(K, N, 27, 89, "Rev Ex 2 Q27", "short_answer",
       r"Peter divides \$$P$ into two parts in the ratio $2 : 1$. The larger part is deposited in bank $X$ at a simple interest rate of 7.6% p.a. The smaller part is deposited in bank $Y$ at an interest rate of 10% p.a., compounded quarterly. The deposit time for both parts is 1 year and 6 months."
       "\n(a) Express the interest received from bank $X$ in terms of $P$.\n(b) If the total interest received from the two banks is \\$5427.71, find the value of $P$, correct to the nearest hundreds.",
       r"(a) \$$0.076P$  (b) 42 000")
cb.add(K, N, 28, 89, "Rev Ex 2 Q28", "short_answer",
       r"Pauline is single. She lives with a dependent parent who is aged over 60. Her annual income is \$462 000."
       "\n(a) Find her salaries tax payable.\n(b) She joined a savings plan 6 months before the deadline of paying salaries tax. She deposited a sum of money in a bank at an interest rate of 2.4% p.a., compounded monthly. At least how much should she deposit in order to pay her salaries tax with the amount received? (Give the answer correct to the nearest dollar.)",
       r"(a) \$21 100  (b) \$20 849")
cb.add(K, N, 29, 89, "Rev Ex 2 Q29", "short_answer",
       r"The Government introduces the Public Transport Fare Subsidy Scheme. If the monthly public transport expenses exceed \$400, the Government will provide subsidy amounting to 25% of the actual public transport expenses in excess of \$400, subject to a maximum of \$300 per month. The total public transport expense of Paul consists of two parts: the MTR and the bus. His expenses on the MTR and bus were \$800 and \$560 respectively last month."
       "\n(a) Find Paul's subsidy amount last month.\n(b) Paul spends 11.5% more on the MTR and 10% less on the bus this month. (i) Find the total public transport expense of Paul this month. (ii) Find the percentage change in Paul's subsidy amount from last month to this month.\n(c) The total public transport expense of Karen consists of three parts: the MTR, the bus and the minibus. Her expenses on the MTR, bus and minibus were in the ratio $3 : 1 : 2$ last month. The expense on the MTR decreases by 5% and the expense on the minibus increases by 20% this month. Find the percentage change in the expense on the bus such that Karen's subsidy amount remains unchanged this month. (Assume that Karen receives subsidy in both months and the subsidy amounts in both months are less than \\$300.)",
       r"(a) \$240  (b) (i) \$1396 (ii) +3.75%  (c) -25%")
cb.add(K, N, 30, 90, "Rev Ex 2 Q30", "single_choice",
       "If $x$ increases by 20% and then decreases by 30% to become $y$, then",
       "A",
       options=["$y$ is 16% less than $x$.", "$y$ is 90% of $x$.", "$x$ is 110% of $y$.", "$x$ is 18% less than $y$."],
       correct=1)
cb.add(K, N, 31, 90, "Rev Ex 2 Q31", "single_choice",
       "If the side length of a square decreases by 12%, then the percentage change in its area is",
       "B", options=["-12%.", "-22.56%.", "-24%.", "-98.56%."], correct=2)
cb.add(K, N, 32, 90, "Rev Ex 2 Q32", "single_choice",
       "Cotton and wool are used in the ratio $7 : 3$ by weight to make a piece of cloth. If the weights of cotton and wool used are increased by 10% and 24% respectively, find the percentage increase in the weight of the cloth made.",
       "B", options=["14%", "14.2%", "19.8%", "34%"], correct=2)
cb.add(K, N, 33, 90, "Rev Ex 2 Q33", "single_choice",
       "From S.1 to S.3, the least number of words in a composition increases by 40% each year. If the least number of words in an S.3 composition is $w$, then the least number of words in an S.1 composition is",
       "D",
       options=[r"$w \times (1 - 40\% \times 2)$.", r"$w \times (1 + 40\%)^2$.", r"$w \div (1 - 40\%)^2$.", r"$w \div (1 + 40\%)^2$."],
       correct=4)
cb.add(K, N, 34, 90, "Rev Ex 2 Q34", "single_choice",
       "The rate of vibration of a piece of string is 3000 times per minute now, and it decreases by 6% every 2 minutes. Find the rate of vibration of the piece of string 12 minutes later, correct to the nearest integer.",
       "A",
       options=["2070 times per minute", "2115 times per minute", "4256 times per minute", "4349 times per minute"],
       correct=1)
cb.add(K, N, 35, 90, "Rev Ex 2 Q35", "single_choice",
       "Fanny deposits a sum of money in a bank at a simple interest rate of 6% p.a. How long will it take for the interest to be 2 times the principal?",
       "D", options=["2 months", "4 months", "16 years and 8 months", "33 years and 4 months"], correct=4)
cb.add(K, N, 36, 90, "Rev Ex 2 Q36", "single_choice",
       r"3 months ago, Wilson deposited \$20 000 in bank $B$ at a simple interest rate of 3.6% p.a. Now he withdraws the amount received and deposits it in bank $C$ at a simple interest rate of 4% p.a. for 6 months. Find the amount he will receive from bank $C$.",
       "D", options=[r"\$403.6", r"\$807.2", r"\$20 180", r"\$20 583.6"], correct=4)
cb.add(K, N, 37, 90, "Rev Ex 2 Q37", "single_choice",
       r"Nancy deposits \$$P$ in a bank at an interest rate of $r\%$ p.a. for $n$ years, compounded half-yearly. She will receive an interest of",
       "D",
       options=[
           r"\$$[P \times (1 + r\%)^n - P]$.",
           r"\$$(r\% \times n)$.",
           r"\$$[P \times (1 + r\%)^{2n} - P]$.",
           r"\$$[P \times (1 + \frac{r\%}{2})^{2n} - P]$.",
       ], correct=4)
cb.add(K, N, 38, 90, "Rev Ex 2 Q38", "single_choice",
       r"A sum of money is deposited in a bank at an interest rate of 3.2% p.a. for 1 year, compounded quarterly. If the amount received is \$6400.8, find the principal, correct to the nearest dollar.",
       "B", options=[r"\$5643", r"\$6200", r"\$6202", r"\$197 641"], correct=2)
cb.add(K, N, 39, 90, "Rev Ex 2 Q39", "single_choice",
       r"John is single and lives with one dependent parent who is aged over 60. His annual income is \$252 000. Find his salaries tax payable.",
       "C", options=[r"\$0", r"\$200", r"\$400", r"\$600"], correct=3)
cb.add(K, N, 40, 91, "Rev Ex 2 Q40", "single_choice",
       r"A sum of \$45 000 is deposited at an interest rate of 9% per annum for 8 years, compounded quarterly. Find the amount correct to the nearest dollar.",
       "D", options=[r"\$77 400", r"\$89 665", r"\$91 715", r"\$92 201"], correct=4)
cb.add(K, N, 41, 91, "Rev Ex 2 Q41", "single_choice",
       r"A sum of \$150 000 is deposited at an interest rate of 2% per annum for 4 years, compounded monthly. Find the interest correct to the nearest dollar.",
       "D", options=[r"\$12 000", r"\$12 365", r"\$12 429", r"\$12 482"], correct=4)
cb.add(K, N, 42, 91, "Rev Ex 2 Q42", "single_choice",
       r"A sum of \$4000 is deposited at an interest rate of 5% per annum for 3 years, compounded half-yearly. Find the interest correct to the nearest dollar.",
       "C", options=[r"\$600", r"\$631", r"\$639", r"\$643"], correct=3)
cb.add(K, N, 43, 91, "Rev Ex 2 Q43", "single_choice",
       "The simple interest on a sum of money at $r\\%$ p.a. for 4 years is equal to the compound interest on the same amount at 3% p.a. for 4 years compounded half-yearly. Find the value of $r$, correct to 2 significant figures.",
       "C", options=["1.6", "3.1", "3.2", "6.7"], correct=3)

# ==================== 02.14 Skill-up Zone (1 - 8) ====================
N = "02.14 Skill-up Zone"
K = "skill_up"
cb.add(K, N, 1, 92, "Skill-up Q1", "short_answer",
       r"The price of a pair of trousers increases from \$200 to \$280. Find the percentage change in the price of the pair of trousers.",
       "+40%")
cb.add(K, N, 2, 92, "Skill-up Q2", "short_answer",
       "A bottle contains 500 mL of milk originally. David drinks some milk, such that 370 mL of milk remains in the bottle. Find the percentage change in the volume of the milk in the bottle.",
       "-26%")
cb.add(K, N, 3, 92, "Skill-up Q3", "single_choice",
       "If the price of a car is decreased by 30% and then increased by 50%, find the percentage change in the price of the car.",
       "C", options=["-85%", "-55%", "5%", "20%"], correct=3)
cb.add(K, N, 4, 92, "Skill-up Q4", "single_choice",
       r"The price of a ticket is decreased from \$80 to \$70 but the number of tickets sold is increased by 12.5%. Find the percentage change in the income of selling the tickets.",
       "B", options=["A decrease of 8.5714%", "A decrease of 1.5625%", "0%", "An increase of 8.5714%"], correct=2)
cb.add(K, N, 5, 92, "Skill-up Q5", "single_choice",
       "If the circumference of a circle is decreased by 20%, then the area of the circle is decreased by",
       "C", options=["10%.", "20%.", "36%.", "64%."], correct=3)
cb.add(K, N, 6, 93, "Skill-up Q6", "single_choice",
       "If the length and the width of a rectangle are increased by $y\\%$ and 30% respectively so that its area is increased by 62.5%, then $y =$",
       "A", options=["25.", "32.5.", "40.", "47.5."], correct=1)
cb.add(K, N, 7, 93, "Skill-up Q7", "single_choice",
       "The length of a rectangle is decreased by 60% but its breadth is increased by $h\\%$. If the area of the rectangle remains unchanged, find the value of $h$.",
       "C", options=["40", "60", "150", "250"], correct=3)
cb.add(K, N, 8, 93, "Skill-up Q8", "short_answer",
       "[Original textbook PDF p. 2.50 / physical p093 masks the question text box for HKDSE 2014 Paper 2 Q10 due to copyright redaction; only the reference 'HKDSE 2014 Paper 2 Q10' and answer key 'C' appear in the source.]",
       "C (HKDSE 2014 Paper 2 Q10; stem redacted in source PDF)")

# ==================== 02.15 Investigation Task (1 - 6) ====================
N = "02.15 Investigation Task"
K = "investigation"
cb.add(K, N, 1, 94, "Inv Task Q1", "short_answer",
       r"Andy and Benny are brothers. They are single and live with two dependent parents who are both aged over 60. Last year, the annual incomes of Andy and Benny were \$362 000 and \$332 500 respectively. They have three plans for claiming the dependent parent allowances: Plan A (Andy claims both), Plan B (Benny claims both), Plan C (each claims one)."
       r"\n(a) Find the net chargeable incomes of Andy and Benny after claiming the basic allowance."
       r"\n(b) Divide the net chargeable incomes in (a) according to the progressive rates: (i) Net chargeable income of Andy = \$50 000 + \$50 000 + ___ (ii) Net chargeable income of Benny = \$50 000 + ___",
       r"(a) Andy: \$230 000, Benny: \$200 500  (b) (i) \$50 000 + \$50 000 + \$30 000 (ii) \$50 000 + \$50 000 + \$50 000 + \$500")
cb.add(K, N, 2, 94, "Inv Task Q2", "short_answer",
       "Continuing from Q1, guess which plan (Plan A / B / C) Andy and Benny will choose in order to reduce the total salaries tax payable.",
       "Open guess (verified in Q6: Plan C)")
cb.add(K, N, 3, 94, "Inv Task Q3", "short_answer",
       "Continuing from Q1, for plan A (Andy claims the allowance for two dependent parents), find\n(a) the net chargeable incomes of Andy and Benny,\n(b) their total salaries tax payable.",
       r"(a) Andy: \$30 000, Benny: \$200 500  (b) \$16 685")
cb.add(K, N, 4, 94, "Inv Task Q4", "short_answer",
       "Continuing from Q1, for plan B (Benny claims the allowance for two dependent parents), find\n(a) the net chargeable incomes of Andy and Benny,\n(b) their total salaries tax payable.",
       r"(a) Andy: \$230 000, Benny: \$500  (b) \$21 110")
cb.add(K, N, 5, 94, "Inv Task Q5", "short_answer",
       "Continuing from Q1, for plan C (each claims the allowance for one dependent parent), find\n(a) the net chargeable incomes of Andy and Benny,\n(b) their total salaries tax payable.",
       r"(a) Andy: \$130 000, Benny: \$100 500  (b) \$11 050")
cb.add(K, N, 6, 94, "Inv Task Q6", "short_answer",
       "From Q3 to Q5, which plan should Andy and Benny choose (Plan A / B / C)?",
       "plan C")

if __name__ == "__main__":
    cb.save("3A Ch2 Percentages (2)", update_manifest=False)
