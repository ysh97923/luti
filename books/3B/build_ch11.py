import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3B", "ch11", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000 on full physical 2-up spread)
CROPS = [
    # Review Quiz 1 (p246 = 11.3 right): cumulative frequency polygon "Weights of some students"
    ("fig_rq_1.png", 246, [576, 586, 704, 722]),
    # Exercise 11.0 Q2 (p247 = 11.4 left): cumulative frequency polygon "Time spent on reading a piece of news"
    ("fig_ex11_0_2.png", 247, [198, 500, 336, 602]),
    # Exercise 11.2 Q6 (p251 = 11.12 left): stem-and-leaf diagram (heights of boys)
    ("fig_ex11_2_6.png", 251, [192, 550, 304, 628]),
    # Exercise 11.2 Q24 (p252 = 11.14 left): bar chart "Numbers of grade A obtained by S.3C students"
    ("fig_ex11_2_24.png", 252, [398, 468, 474, 582]),
    # Exercise 11.2 Q26 (p252 = 11.14 left): histogram "Time spent by some students on browsing news"
    ("fig_ex11_2_26.png", 252, [365, 680, 472, 795]),
    # Classwork 11.8 (p253 = 11.17 right): cumulative frequency polygon "Numbers of working hours of some waiters"
    ("fig_cw_11_8.png", 253, [732, 520, 822, 636]),
    # Consolidation 3 Q5 (p254 = 11.18 left): cumulative frequency curve "IQ scores of some students"
    ("fig_cons3_5.png", 254, [360, 535, 472, 662]),
    # Exercise 11.3 Q5 (p254 = 11.19 right): stem-and-leaf diagram (heights of students)
    ("fig_ex11_3_5.png", 254, [706, 472, 828, 530]),
    # Exercise 11.3 Q11 (p255 = 11.20 left): cumulative frequency polygon "Weights of schoolbags of some students"
    ("fig_ex11_3_11.png", 255, [376, 274, 474, 394]),
    # Exercise 11.3 Q12 (p255 = 11.20 left): cumulative frequency curve "Heights of some students"
    ("fig_ex11_3_12.png", 255, [374, 405, 474, 532]),
    # Exercise 11.3 Q18 (p255 = 11.21 right): bar chart "Numbers of children in some families"
    ("fig_ex11_3_18.png", 255, [744, 336, 834, 434]),
    # Exercise 11.3 Q20 (p255 = 11.21 right): histogram "pH values of some drinks"
    ("fig_ex11_3_20.png", 255, [734, 578, 834, 672]),
    # Exercise 11.4 Q6 (p257 = 11.25 right): stem-and-leaf diagram (minimum temperatures)
    ("fig_ex11_4_6.png", 257, [712, 524, 830, 578]),
    # Exercise 11.4 Q8 (p257 = 11.25 right): pie chart "Numbers of pets in some families"
    ("fig_ex11_4_8.png", 257, [776, 666, 834, 772]),
    # Exercise 11.4 Q12 (p258 = 11.26 left): bar chart "Numbers of times that some people apply for an examination"
    ("fig_ex11_4_12.png", 258, [393, 353, 474, 459]),
    # Exercise 11.4 Q14 (p258 = 11.26 left): histogram "Time spent on transportation"
    ("fig_ex11_4_14.png", 258, [374, 546, 472, 642]),
    # Exercise 11.5 Q8 (p262 = 11.35 right): histogram "Time spent on replying e-mails"
    ("fig_ex11_5_8.png", 262, [728, 674, 830, 766]),
    # Revision Exercise 11 Q6 (p270 = 11.51 right): cumulative frequency curve "Lifetimes of some light bulbs"
    ("fig_rev11_6.png", 270, [698, 714, 836, 856]),
    # Revision Exercise 11 Q19 (p272 = 11.54 left): cumulative frequency polygon "English test scores of 40 students"
    ("fig_rev11_19.png", 272, [342, 272, 474, 412]),
    # Revision Exercise 11 Q30 & Q31 (p273 = 11.56 left): cumulative frequency polygon "Lengths of some wires"
    ("fig_rev11_30.png", 273, [194, 316, 310, 428]),
    # Revision Exercise 11 Q37 (p273 = 11.57 right): stem-and-leaf diagram (heights of basketball club students)
    ("fig_rev11_37.png", 273, [714, 444, 818, 502]),
    # Skill-up Zone Q1 (p274 = 11.58 left): pie chart "Distribution of the numbers of watches that some students have"
    ("fig_su_1.png", 274, [398, 342, 472, 438]),
    # Investigation Task Q2 (p275 = 11.60 left): line graph "Closing prices and 10-day SMA of a certain stock"
    ("fig_it_2.png", 275, [345, 598, 472, 750]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch11"))

cb = ChapterBuilder(
    11,
    "05 Chapter 11 Measures of Central Tendency",
    "ch11",
    book_prefix="3B",
    book_name="教图 创新数学【教材 英文版】 3B",
    source_pdf=PDF_PATH,
)

# ==================== 11.01 Review Quiz (1) ====================
N = "11.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 246, "Review Quiz 1", "short_answer",
       "According to the statistical chart on the left, answer the following questions.\n"
       "(a) What is the total frequency?\n"
       "(b) The weights of exactly half of the students are less than $W$ kg. What is the value of $W$?",
       "(a) 20  (b) 53.5",
       figure="fig_rq_1.png", answer_page=275)

# ==================== 11.02 Exercise 11.0 (1 - 3) ====================
N = "11.02 Exercise 11.0"
K = "ex11_0"
cb.add(K, N, 1, 247, "Ex 11.0 Q1", "short_answer",
       "The tables show the distribution of the heights (in cm) of some people. Complete the tables.\n\n"
       "| Height (cm) | Class mark (cm) | Frequency |\n"
       "| :---: | :---: | :---: |\n"
       "| 141 – 150 | | |\n"
       "| 151 – 160 | | |\n"
       "| 161 – 170 | | 20 |\n"
       "| | | |\n\n"
       "| Height less than (cm) | Cumulative frequency |\n"
       "| :---: | :---: |\n"
       "| 140.5 | |\n"
       "| | 3 |\n"
       "| | 14 |\n"
       "| | |\n"
       "| 180.5 | 40 |",
       "Frequency table: (141–150, 145.5, 3); (151–160, 155.5, 11); (161–170, 165.5, 20); (171–180, 175.5, 6).  "
       "Cumulative frequency table: (140.5, 0); (150.5, 3); (160.5, 14); (170.5, 34); (180.5, 40).",
       answer_page=275)
cb.add(K, N, 2, 247, "Ex 11.0 Q2", "short_answer",
       "The cumulative frequency polygon shows the time (in seconds) spent by some people on reading a piece of news.\n"
       "(a) What is the total frequency?\n"
       "(b) The time spent by exactly half of the people is less than $T$ seconds. Find the value of $T$.",
       "(a) 22  (b) 39.5",
       figure="fig_ex11_0_2.png", answer_page=275)
cb.add(K, N, 3, 247, "Ex 11.0 Q3", "short_answer",
       "The table shows the distribution of the weights (in kg) of some schoolbags.\n\n"
       "| Weight (kg) | Frequency |\n"
       "| :---: | :---: |\n"
       "| 0.5 – 0.9 | 8 |\n"
       "| 1.0 – 1.4 | 18 |\n"
       "| 1.5 – 1.9 | 20 |\n"
       "| 2.0 – 2.4 | 4 |\n\n"
       "(a) Construct the corresponding cumulative frequency table.\n"
       "(b) Construct the corresponding cumulative frequency polygon.\n"
       "(c) The weights of exactly half of the schoolbags are less than $W$ kg. Find the value of $W$, correct to the nearest 0.1.",
       "(a) Cumulative frequency table: (0.45, 0); (0.95, 8); (1.45, 26); (1.95, 46); (2.45, 50).  "
       "(b) Plot the points (0.45, 0), (0.95, 8), (1.45, 26), (1.95, 46) and (2.45, 50) and join them with line segments.  "
       "(c) 1.4",
       answer_page=275)

# ==================== 11.03 Quick Drill (1 - 3) ====================
N = "11.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 247, "Quick Drill 1", "short_answer",
       "Find the mean of a set of numbers $\\{5, 0, 3, 11, 8, 8, 7\\}$.",
       "6", answer_page=275)
cb.add(K, N, 2, 252, "Quick Drill 2", "short_answer",
       "Find the median of each of the following sets of numbers.\n"
       "(a) $\\{6, 0, 1, 5, 2\\}$\n"
       "(b) $\\{1, 1, -3, 9, 5, 8\\}$",
       "(a) 2  (b) 3", answer_page=275)
cb.add(K, N, 3, 265, "Quick Drill 3", "short_answer",
       "Suppose that the mean, the median and the mode of a set of numbers are 9, 10 and 8 respectively. In each of the following cases, find the new mean, the new median and the new mode.\n"
       "(a) 4 is added to each item of the set of numbers.\n"
       "(b) Each item of the set of numbers is multiplied by 3.",
       "(a) Mean = 13, median = 14, mode = 12  (b) Mean = 27, median = 30, mode = 24", answer_page=275)

# ==================== 11.04 Test Yourself (1 - 3) ====================
N = "11.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 247, "Test Yourself 1", "short_answer",
       "Find the mean of a set of numbers $\\{0, 0, 5, 9, 5, 5\\}$.",
       "4", answer_page=275)
cb.add(K, N, 2, 252, "Test Yourself 2", "short_answer",
       "Find the median of each of the following sets of numbers.\n"
       "(a) $\\{-2, -3, 7, 0, 3, 1, -9\\}$\n"
       "(b) $\\{4, -1, -5, 4, 8, 7\\}$",
       "(a) 0  (b) 4", answer_page=275)
cb.add(K, N, 3, 265, "Test Yourself 3", "short_answer",
       "Suppose that the mean, the median and the mode of a set of numbers are 16, 15 and 18 respectively. In each of the following cases, find the new mean, the new median and the new mode.\n"
       "(a) 5 is subtracted from each item of the set of numbers.\n"
       "(b) Each item of the set of numbers is divided by 2.",
       "(a) Mean = 11, median = 10, mode = 13  (b) Mean = 8, median = 7.5, mode = 9", answer_page=275)

# ==================== 11.05 Classwork (11.1 - 11.20) ====================
N = "11.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 248, "Classwork 11.1", "short_answer",
       "The mean of the five numbers $13, 17, 25, -2$ and $x$ is 12. Find the value of $x$.",
       "7", answer_page=275)
cb.add(K, N, 2, 248, "Classwork 11.2", "short_answer",
       "There are 22 male staff members and 28 female staff members in a company. If the mean monthly salaries of the male and female staff members are \\$12 000 and \\$14 000 respectively, find the mean monthly salary of all staff members in the company.",
       "\\$13 120", answer_page=275)
cb.add(K, N, 3, 249, "Classwork 11.3", "short_answer",
       "The mean weight of the 9 members of a basketball team is 71.2 kg. A player of weight 75.2 kg joins the team. Find the mean weight of all members of the basketball team.",
       "71.6 kg", answer_page=275)
cb.add(K, N, 4, 249, "Classwork 11.4", "short_answer",
       "The table shows the numbers of family members of some students.\n\n"
       "| Number of family members | Frequency |\n"
       "| :---: | :---: |\n"
       "| 3 | 27 |\n"
       "| 4 | 16 |\n"
       "| 5 | 4 |\n"
       "| 6 | 3 |\n\n"
       "Find the mean number of family members of these students.",
       "3.66", answer_page=275)
cb.add(K, N, 5, 250, "Classwork 11.5", "short_answer",
       "The table shows the weights (in kg) of some dogs.\n\n"
       "| Weight (kg) | Frequency |\n"
       "| :---: | :---: |\n"
       "| 2.0 – 2.9 | 2 |\n"
       "| 3.0 – 3.9 | 8 |\n"
       "| 4.0 – 4.9 | 14 |\n"
       "| 5.0 – 5.9 | 6 |\n\n"
       "Find the mean weight of these dogs.",
       "4.25 kg", answer_page=275)
cb.add(K, N, 6, 253, "Classwork 11.6", "short_answer",
       "The table shows the numbers of articles that some students write in a week.\n\n"
       "| Number of articles | Frequency |\n"
       "| :---: | :---: |\n"
       "| 2 | 13 |\n"
       "| 3 | 32 |\n"
       "| 4 | 11 |\n"
       "| 5 | 4 |\n\n"
       "Find the median number of articles that these students write.",
       "3", answer_page=275)
cb.add(K, N, 7, 253, "Classwork 11.7", "short_answer",
       "Consider the set of numbers $\\{1, 1, 3, 4, x, y, 8, 9\\}$, where $4 \\le x \\le y \\le 8$. It is given that the median of the set of numbers is 5.\n"
       "(a) Find the value of $x$.\n"
       "(b) Is it possible that the mean of the set of numbers is 4.5? Explain your answer.",
       "(a) 6  (b) No", answer_page=275)
cb.add(K, N, 8, 253, "Classwork 11.8", "short_answer",
       "The cumulative frequency polygon shows the distribution of the numbers of working hours of some waiters in a week. Find the median number of working hours.",
       "51", figure="fig_cw_11_8.png", answer_page=275)
cb.add(K, N, 9, 256, "Classwork 11.9", "short_answer",
       "The table shows the ages of the students participating in a competition.\n\n"
       "| Age | Frequency |\n"
       "| :---: | :---: |\n"
       "| 14 | 4 |\n"
       "| 15 | 21 |\n"
       "| 16 | 18 |\n"
       "| 17 | 7 |\n\n"
       "Find the mean, the median and the mode of the ages of these students.",
       "Mean = 15.56, median = 15.5, mode = 15", answer_page=275)
cb.add(K, N, 10, 256, "Classwork 11.10", "short_answer",
       "Consider the following data:\n"
       "$36\\quad 29\\quad 14\\quad 36\\quad x\\quad y\\quad z$\n"
       "If the mean and the mode of the above data are 28 and 29 respectively, find the median of the above data.",
       "29", answer_page=275)
cb.add(K, N, 11, 257, "Classwork 11.11", "short_answer",
       "The table shows the daily maximum temperatures of a city this month.\n\n"
       "| Maximum temperature (°C) | Frequency |\n"
       "| :---: | :---: |\n"
       "| 24.0 – 25.9 | 5 |\n"
       "| 26.0 – 27.9 | 11 |\n"
       "| 28.0 – 29.9 | 13 |\n"
       "| 30.0 – 31.9 | 1 |\n\n"
       "Find the modal class(es) of the daily maximum temperatures of the city this month.",
       "28.0°C – 29.9°C", answer_page=275)
cb.add(K, N, 12, 259, "Classwork 11.12", "short_answer",
       "Consider the set of numbers $\\{10, 10, 75, 77, 79, 80, 72, 73\\}$.\n"
       "(a) Find the mean, the median and the mode(s) of the set of numbers.\n"
       "(b) Which measure(s) of central tendency is/are appropriate to represent the set of numbers? Explain your answer.",
       "(a) Mean = 59.5, median = 74, mode = 10  (b) Median", answer_page=275)
cb.add(K, N, 13, 260, "Classwork 11.13", "short_answer",
       "The following data show the monthly profits (in \\$10 000) of two companies in a year.\n"
       "Company $A$: $92, 47, 69, 23, 38, 13, 89, 83, 77, 53, 69, 97$\n"
       "Company $B$: $94, 52, 71, 29, 14, 35, 52, 87, 82, 52, 67, 91$\n"
       "(a) Find the mean, the median and the mode(s) of the monthly profits of company $A$.\n"
       "(b) Which company has higher monthly profits in general? Explain your answer.",
       "(a) Mean = \\$625 000, median = \\$690 000, mode = \\$690 000  (b) Company A", answer_page=275)
cb.add(K, N, 14, 261, "Classwork 11.14", "short_answer",
       "The following data show the scores that Patrick obtained in 5 basketball competitions.\n"
       "$8\\quad 9\\quad 7\\quad 8\\quad 19$\n"
       "Patrick finds that the mean score is 10.2. He claims:\n"
       "'My score is higher than 10 in more than half of the competitions.'\n"
       "Is the claim misleading? Explain your answer.",
       "Yes", answer_page=275)
cb.add(K, N, 15, 261, "Classwork 11.15", "short_answer",
       "The table shows the numbers of working hours of the staff members of a company.\n\n"
       "| Number of working hours | 8 | 9 | 10 | 11 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 23 | 15 | 21 | 21 |\n\n"
       "The manager of the company claims:\n"
       "'Since the mode of the numbers of working hours of the staff members is 8, the number of working hours of more than half of the staff members is 8.'\n"
       "Is the claim misleading? Explain your answer.",
       "Yes", answer_page=275)
cb.add(K, N, 16, 261, "Classwork 11.16", "short_answer",
       "The table shows the old prices and the new prices of four brands of rice in a supermarket.\n\n"
       "| Brand | P | Q | R | S |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Old price (\\$) | 77 | 82 | 110 | 127 |\n"
       "| New price (\\$) | 80 | 86 | 108 | 118 |\n\n"
       "(a) Find the mean old price of the four brands of rice.\n"
       "(b) Find the mean new price of the four brands of rice.\n"
       "(c) Suppose that the numbers of packets of rice of the four brands $P, Q, R$ and $S$ sold each day are 120, 88, 50 and 36 respectively.\n"
       "(i) The manager of the supermarket claims that since the mean price decreases, the total amount of sales each day decreases. Is the claim misleading? Explain your answer.\n"
       "(ii) Find the percentage change in the total amount of sales, correct to the nearest 0.1%.",
       "(a) \\$99  (b) \\$98  (c) (i) Yes  (ii) +1.1%", answer_page=275)
cb.add(K, N, 17, 266, "Classwork 11.17", "short_answer",
       "Suppose that the mean, the median and the mode of a set of numbers $\\{x_1, x_2, x_3, x_4, x_5, x_6\\}$ are 9, 10 and 13 respectively. Find the mean, the median and the mode of each of the following sets of numbers.\n"
       "(a) $\\{x_1 + 3, x_2 + 3, x_3 + 3, x_4 + 3, x_5 + 3, x_6 + 3\\}$\n"
       "(b) $\\{4(x_1 + 3), 4(x_2 + 3), 4(x_3 + 3), 4(x_4 + 3), 4(x_5 + 3), 4(x_6 + 3)\\}$",
       "(a) Mean = 12, median = 13, mode = 16  (b) Mean = 48, median = 52, mode = 64", answer_page=275)
cb.add(K, N, 18, 266, "Classwork 11.18", "short_answer",
       "The mean and the median of the monthly rents of apartments in July in Kowloon are \\$37.5/sq. ft and \\$40/sq. ft respectively. The monthly rents decrease by 5% in August. An additional fee of \\$1/sq. ft is charged on the monthly rents. Find the new mean and the new median of the monthly rents.",
       "Mean = \\$36.625/sq. ft, median = \\$39/sq. ft", answer_page=275)
cb.add(K, N, 19, 268, "Classwork 11.19", "short_answer",
       "The table shows Tina's performance in English.\n\n"
       "| | Quiz | Test | Exam |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Mark | 80 | 75 | 65 |\n"
       "| Weight | 0.1 | 0.2 | 0.7 |\n\n"
       "Find Tina's weighted mean mark in English.",
       "68.5", answer_page=275)
cb.add(K, N, 20, 268, "Classwork 11.20", "short_answer",
       "The table shows the price indices of four types of meat in a city in June and July of a certain year.\n\n"
       "| | Pork | Beef | Chicken | Fish |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| June | 102 | 104 | 100 | 99 |\n"
       "| July | 101 | 120 | 97 | 95 |\n"
       "| Weight | 4 | 3 | 3 | 2 |\n\n"
       "Suppose that the price index of meat is calculated as a weighted mean of the price indices of four types of meat. In which month is the price index of meat higher? Explain your answer.",
       "July", answer_page=275)

# ==================== 11.06 Concept Check (1 - 23 across CC1 - CC7) ====================
N = "11.06 Concept Check"
K = "concept_check"
# CC1 (p248 = 11.7)
cb.add(K, N, 1, 248, "Concept Check 1 Q1", "short_answer",
       "Find the mean of a set of numbers $\\{0.1, 0.5, 0.8, 3.4\\}$.",
       "1.2", answer_page=275)
cb.add(K, N, 2, 248, "Concept Check 1 Q2", "single_choice",
       "Which of the following sets of numbers has the largest mean?",
       "D",
       options=["$\\{0, 1, 2, 4, 5, 6\\}$", "$\\{0, 2, 4, 4, 5, 6\\}$", "$\\{0, 0, 0, 4, 5, 6\\}$", "$\\{4, 4, 4, 4, 5, 6\\}$"],
       correct=4, answer_page=275)
# CC2 (p256 = 11.22)
cb.add(K, N, 3, 256, "Concept Check 2 Q1", "short_answer",
       "Find the mode of the set of numbers $\\{0, 4, 4, 5, 7\\}$.",
       "4", answer_page=275)
cb.add(K, N, 4, 256, "Concept Check 2 Q2", "short_answer",
       "Find the mode of the set of numbers $\\{1, 1, 4, 5, 5, 5, 6, 8\\}$.",
       "5", answer_page=275)
cb.add(K, N, 5, 256, "Concept Check 2 Q3", "short_answer",
       "Find the mode of the set of numbers $\\{-1, 2, 8, -5, 8, 3\\}$.",
       "8", answer_page=275)
cb.add(K, N, 6, 256, "Concept Check 2 Q4", "short_answer",
       "Find the mode of the set of numbers $\\{5, -2, -2, 4, -2, 5, -2\\}$.",
       "$-2$", answer_page=275)
# CC3 (p256 = 11.23)
cb.add(K, N, 7, 256, "Concept Check 3 Q1", "short_answer",
       "Determine whether the set of numbers $\\{1, 6, 6, 5, 3\\}$ has one mode, more than one mode or no mode.",
       "One mode", answer_page=275)
cb.add(K, N, 8, 256, "Concept Check 3 Q2", "short_answer",
       "Determine whether the set of numbers $\\{0, 7, 0, 5, 7, 4, 2\\}$ has one mode, more than one mode or no mode.",
       "More than one mode", answer_page=275)
cb.add(K, N, 9, 256, "Concept Check 3 Q3", "short_answer",
       "Determine whether the set of numbers $\\{4, 5, 5, 8, 4, 8\\}$ has one mode, more than one mode or no mode.",
       "No mode", answer_page=275)
cb.add(K, N, 10, 256, "Concept Check 3 Q4", "short_answer",
       "Determine whether the set of numbers $\\{7, 0, 2, 10, 3\\}$ has one mode, more than one mode or no mode.",
       "No mode", answer_page=275)
# CC4 (p259 = 11.29)
cb.add(K, N, 11, 259, "Concept Check 4 Q1", "short_answer",
       "Identify any extreme data in the set of numbers $\\{0, 4, 5, 7, 7, 10, 99\\}$.",
       "99", answer_page=275)
cb.add(K, N, 12, 259, "Concept Check 4 Q2", "short_answer",
       "Identify any extreme data in the set of numbers $\\{1, 3, 3, 4, 5, 7, 8\\}$.",
       "No extreme datum", answer_page=275)
cb.add(K, N, 13, 259, "Concept Check 4 Q3", "short_answer",
       "Identify any extreme data in the set of numbers $\\{52, 47, 49, 13, 54, 50\\}$.",
       "13", answer_page=275)
cb.add(K, N, 14, 259, "Concept Check 4 Q4", "short_answer",
       "Identify any extreme data in the set of numbers $\\{2.4, 9.8, 2.1, 2.8, 2.4, 3.0\\}$.",
       "9.8", answer_page=275)
cb.add(K, N, 15, 259, "Concept Check 4 Q5", "short_answer",
       "Determine whether most of the data in $\\{5, 6, 7, 8, 49\\}$ are greater than or less than the mean.",
       "less than", answer_page=275)
cb.add(K, N, 16, 259, "Concept Check 4 Q6", "short_answer",
       "Determine whether most of the data in $\\{1, 23, 25, 26, 26, 28\\}$ are greater than or less than the mean.",
       "greater than", answer_page=275)
# CC5 (p260 = 11.30)
cb.add(K, N, 17, 260, "Concept Check 5 Q1", "short_answer",
       "The following shows two sets of numbers and their corresponding measures of central tendency.\n"
       "Set $A$: $\\{2, 2, 5, 7, 9\\}$, mean = 5, median = 5, mode = 2\n"
       "Set $B$: $\\{2, 4, 4, 4, 6\\}$, mean = 4, median = 4, mode = 4\n"
       "Determine which set of numbers is larger in general.",
       "Set A", answer_page=275)
# CC6 (p260 = 11.31)
cb.add(K, N, 18, 260, "Concept Check 6 Q1", "short_answer",
       "Consider the set of numbers $\\{3, 3, 6, 8, 9, 10\\}$. Does the number '3' appropriately represent the set of numbers?",
       "No", answer_page=275)
cb.add(K, N, 19, 260, "Concept Check 6 Q2", "short_answer",
       "Consider the set of numbers $\\{2, 3, 5, 6, 39\\}$. Does the number '11' appropriately represent the set of numbers?",
       "No", answer_page=275)
# CC7 (p266 = 11.41)
cb.add(K, N, 20, 266, "Concept Check 7 Q1", "short_answer",
       "When $C$ is added to each item of the set of numbers $\\{2, 2, 5, 7, 8\\}$, it becomes $\\{7, 7, 10, 12, 13\\}$. Find the value of $C$.",
       "5", answer_page=275)
cb.add(K, N, 21, 266, "Concept Check 7 Q2", "short_answer",
       "When each item of the set of numbers $\\{12, 20, 24, 24, 32\\}$ is multiplied by $k$, it becomes $\\{3, 5, 6, 6, 8\\}$. Find the value of $k$.",
       "$\\frac{1}{4}$", answer_page=275)
cb.add(K, N, 22, 266, "Concept Check 7 Q3", "short_answer",
       "When $x$ is added to each item of the set of numbers $\\{a, b, c, d\\}$, it becomes $\\{a + 7, b + 7, c + 7, d + 7\\}$. Find the value of $x$.",
       "7", answer_page=275)
cb.add(K, N, 23, 266, "Concept Check 7 Q4", "short_answer",
       "When each item of the set of numbers $\\{p, q, r, s, t\\}$ is multiplied by $m$, it becomes $\\{-3t, -3s, -3r, -3q, -3p\\}$. Find the value of $m$.",
       "$-3$", answer_page=275)

# ==================== 11.07 Consolidation (1 - 25 across C1 - C7) ====================
N = "11.07 Consolidation"
K = "consolidation"
# C1 (p249 = 11.9)
cb.add(K, N, 1, 249, "Consolidation 1 Q1", "short_answer",
       "Find the mean of each of the following sets of numbers.\n"
       "(a) $\\{-4, -1, 0, 2, 2\\}$\n"
       "(b) $\\{-1.2, 2.6, -2.5, 6, 0.9\\}$\n"
       "(c) $\\{\\frac{1}{5}, \\frac{1}{5}, \\frac{1}{5}, \\frac{1}{4}, \\frac{1}{4}, \\frac{1}{2}, 1, 1\\}$",
       "(a) $-0.2$  (b) $1.16$  (c) $\\frac{9}{20}$", answer_page=275)
cb.add(K, N, 2, 249, "Consolidation 1 Q2", "short_answer",
       "The mean of the five numbers $-2, x, x, 7$ and $8$ is $5$. Find the value of $x$.",
       "6", answer_page=275)
cb.add(K, N, 3, 249, "Consolidation 1 Q3", "short_answer",
       "Suppose that the mean price of a watermelon is \\$68.2 and the total price of all watermelons is \\$1023. Find the number of watermelons.",
       "15", answer_page=275)
cb.add(K, N, 4, 249, "Consolidation 1 Q4", "short_answer",
       "The mean weight of 17 boys and 20 girls is 48.2 kg. If the mean weight of the girls is 44.8 kg, find the mean weight of the boys.",
       "52.2 kg", answer_page=275)
cb.add(K, N, 5, 249, "Consolidation 1 Q5", "short_answer",
       "In a group of 10 students, Peter's height is 171 cm, while the mean height of the other 9 students is 161 cm.\n"
       "(a) Find the mean height of the group of students.\n"
       "(b) Is Peter's height greater than or smaller than the mean height of the group of students? By how much?",
       "(a) 162 cm  (b) Greater than; 9 cm", answer_page=275)
cb.add(K, N, 6, 249, "Consolidation 1 Q6", "short_answer",
       "The table shows the ages of 25 children.\n\n"
       "| Age | 6 | 7 | 8 | 9 | 10 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 3 | 11 | 6 | ? | 2 |\n\n"
       "Find the mean age of these children.",
       "7.6", answer_page=275)
# C2 (p250 = 11.11)
cb.add(K, N, 7, 250, "Consolidation 2 Q1", "short_answer",
       "The table shows the lengths (in mm) of some pens.\n\n"
       "| Length (mm) | Class mark (mm) | Frequency |\n"
       "| :---: | :---: | :---: |\n"
       "| 130 – 134 | 132 | 3 |\n"
       "| 135 – 139 | 137 | 8 |\n"
       "| 140 – 144 | 142 | 7 |\n"
       "| 145 – 149 | 147 | 2 |\n\n"
       "Find the mean length of these pens.",
       "139 mm", answer_page=275)
cb.add(K, N, 8, 250, "Consolidation 2 Q2", "short_answer",
       "The table shows the maximum temperatures (in °C) of a city in the past 14 days.\n\n"
       "| Temperature (°C) | 28.0 – 29.9 | 30.0 – 31.9 | 32.0 – 33.9 | 34.0 – 35.9 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Class mark (°C) | 28.95 | ? | ? | ? |\n"
       "| Frequency | ? | 4 | 8 | 1 |\n\n"
       "Find the mean maximum temperature of the city, correct to the nearest 0.1°C.",
       "32.2°C", answer_page=275)
# C3 (p254 = 11.18)
cb.add(K, N, 9, 254, "Consolidation 3 Q1", "short_answer",
       "Find the median of each of the following sets of numbers.\n"
       "(a) $\\{11, 21, 14, 24, 17\\}$\n"
       "(b) $\\{0.2, -0.1, 0.6, -0.2, 0.6, 0.9\\}$\n"
       "(c) $\\{\\frac{1}{10}, \\frac{1}{4}, \\frac{1}{2}, 1\\}$",
       "(a) 17  (b) 0.4  (c) $\\frac{3}{8}$", answer_page=275)
cb.add(K, N, 10, 254, "Consolidation 3 Q2", "short_answer",
       "The median of the four numbers $2x, 3x, 5x$ and $8x$ is 12. Find the value of $x$.",
       "3", answer_page=275)
cb.add(K, N, 11, 254, "Consolidation 3 Q3", "short_answer",
       "The median of the six numbers $7, 9, 4, 1, 3$ and $k$ is 5.\n"
       "(a) Find the value of $k$.\n"
       "(b) Find the mean of these six numbers.",
       "(a) 6  (b) 5", answer_page=275)
cb.add(K, N, 12, 254, "Consolidation 3 Q4", "short_answer",
       "The table shows the numbers of visits to the Science Museum by some people last year.\n\n"
       "| Number of visits | 0 | 1 | 2 | 3 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 25 | 19 | 5 | 1 |\n\n"
       "Find the median number of visits to the Science Museum.",
       "0.5", answer_page=275)
cb.add(K, N, 13, 254, "Consolidation 3 Q5", "short_answer",
       "The cumulative frequency curve shows the distribution of the IQ scores of some students. Find the median IQ score of these students.",
       "109", figure="fig_cons3_5.png", answer_page=275)
# C4 (p257 = 11.24)
cb.add(K, N, 14, 257, "Consolidation 4 Q1", "short_answer",
       "Find the mode(s) of each of the following sets of numbers.\n"
       "(a) $\\{-1, -5, -4, -4, -2\\}$\n"
       "(b) $\\{0.6, 0.5, -0.3, -0.3, 0.5, 0.3\\}$\n"
       "(c) $\\{\\frac{3}{5}, \\frac{2}{3}, \\frac{1}{2}, 1\\}$",
       "(a) $-4$  (b) $-0.3$ and $0.5$  (c) No mode", answer_page=275)
cb.add(K, N, 15, 257, "Consolidation 4 Q2", "short_answer",
       "The mode of the six numbers $2, x, 5, 7, 9$ and $8$ is $8$. Find the median of the six numbers.",
       "7.5", answer_page=275)
cb.add(K, N, 16, 257, "Consolidation 4 Q3", "short_answer",
       "The table shows the outcomes of throwing a dice.\n\n"
       "| Outcome | 1 | 2 | 3 | 4 | 5 | 6 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 8 | 11 | 9 | 5 | 11 | 6 |\n\n"
       "Find the mode(s) of the outcomes of throwing the dice.",
       "2 and 5", answer_page=275)
cb.add(K, N, 17, 257, "Consolidation 4 Q4", "short_answer",
       "The table shows the heights (in cm) of some seedlings.\n\n"
       "| Height (cm) | 11 – 20 | 21 – 30 | 31 – 40 | 41 – 50 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 4 | 13 | 13 | 10 |\n\n"
       "Find the modal class(es) of the heights of these seedlings.",
       "21 cm – 30 cm and 31 cm – 40 cm", answer_page=275)
# C5 (p262 = 11.34)
cb.add(K, N, 18, 262, "Consolidation 5 Q1", "short_answer",
       "Consider the set of numbers $\\{1, 20, 21, 21, 22, 23\\}$.\n"
       "(a) Find the mean, the median and the mode(s) of the set of numbers.\n"
       "(b) Which datum is an extreme datum?\n"
       "(c) Which measure(s) of central tendency is/are appropriate to represent the set of numbers? Explain your answer.",
       "(a) Mean = 18, median = 21, mode = 21  (b) 1  (c) Median and mode", answer_page=275)
cb.add(K, N, 19, 262, "Consolidation 5 Q2", "short_answer",
       "The following data show the prices (in \\$) of 6 cars.\n"
       "$798\\,000\\quad 558\\,000\\quad 549\\,000\\quad 528\\,000\\quad 518\\,000\\quad 499\\,000$\n"
       "(a) Find the mean, the median and the mode(s) of the prices of these cars.\n"
       "(b) Which measure(s) of central tendency is/are appropriate to represent the prices of these cars? Explain your answer.",
       "(a) Mean = \\$575 000, median = \\$538 500, no mode  (b) Median", answer_page=275)
cb.add(K, N, 20, 262, "Consolidation 5 Q3", "short_answer",
       "The table shows the measures of central tendency of the test scores of S.3A and S.3B students.\n\n"
       "| | Mean | Median | Mode |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| S.3A | 70 | 66 | 70 |\n"
       "| S.3B | 75 | 72 | 66 |\n\n"
       "Which class performed better in general? Explain your answer.",
       "S.3B", answer_page=275)
cb.add(K, N, 21, 262, "Consolidation 5 Q4", "short_answer",
       "The following data show the weight loss (in kg) of 10 customers after joining a fitness course.\n"
       "$4\\quad 3\\quad 3\\quad 3\\quad 4\\quad 1\\quad 24\\quad 2\\quad 3\\quad 3$\n"
       "(a) Find the mean, the median and the mode(s) of the weight loss of these customers.\n"
       "(b) The manager of the course claims that customers lose 5 kg of weight on average after joining the course. Does the claim reflect the effect of the course appropriately? Explain your answer.",
       "(a) Mean = 5 kg, median = 3 kg, mode = 3 kg  (b) No", answer_page=275)
# C6 (p266 = 11.42) -- answers on p276!
cb.add(K, N, 22, 266, "Consolidation 6 Q1", "short_answer",
       "The mode of the set of numbers $\\{3, p, q, r, s, 11\\}$ is 8. When the same constant $k$ is added to each item of the set of numbers, it becomes $\\{-1, p - 4, q - 4, r - 4, s - 4, 7\\}$.\n"
       "(a) Find the value of $k$.\n"
       "(b) Find the new mode.",
       "(a) $-4$  (b) 4", answer_page=276)
cb.add(K, N, 23, 266, "Consolidation 6 Q2", "short_answer",
       "The mean of the set of numbers $\\{a, b, c, 9, 10\\}$ is 6. Find the mean of the set of numbers $\\{5a, 5b, 5c, 45, 50\\}$.",
       "30", answer_page=276)
cb.add(K, N, 24, 266, "Consolidation 6 Q3", "short_answer",
       "The mean, the median and the mode of a set of numbers are 8, 9 and 11 respectively. Suppose that the same constant $C$ is added to each item of the set of numbers. If the new mode is 8, find\n"
       "(a) the value of $C$,\n"
       "(b) the new mean and the new median.",
       "(a) $-3$  (b) Mean = 5, median = 6", answer_page=276)
# C7 (p268 = 11.46) -- answer on p276!
cb.add(K, N, 25, 268, "Consolidation 7 Q1", "short_answer",
       "The table shows the scores (in marks) given to Susan in a Christmas card design competition. Find Susan's weighted mean score.\n\n"
       "| | Design | Creativity | Material |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Score (marks) | 75 | 90 | 80 |\n"
       "| Weight | $\\frac{1}{2}$ | $\\frac{1}{5}$ | $\\frac{3}{10}$ |",
       "79.5 marks", answer_page=276)

# ==================== 11.08 Exercise 11.2 (1 - 26) ====================
N = "11.08 Exercise 11.2"
K = "ex11_2"
cb.add(K, N, 1, 251, "Ex 11.2 Q1", "short_answer",
       "Find the mean of each of the following sets of numbers.\n"
       "(a) $\\{1, 2, 3, 4, 5\\}$\n"
       "(b) $\\{0, 5, 5, 2\\}$",
       "(a) 3  (b) 3", answer_page=276)
cb.add(K, N, 2, 251, "Ex 11.2 Q2", "short_answer",
       "Find the mean of each of the following sets of numbers.\n"
       "(a) $\\{50, 80, 10, 60, 60\\}$\n"
       "(b) $\\{0, 0, 15, 28, 9, 14\\}$",
       "(a) 52  (b) 11", answer_page=276)
cb.add(K, N, 3, 251, "Ex 11.2 Q3", "short_answer",
       "Find the mean of each of the following sets of numbers.\n"
       "(a) $\\{-4, 1, 9, -2, 2, 0\\}$\n"
       "(b) $\\{5, 2.3, -4.7, -6, -8.9\\}$",
       "(a) 1  (b) $-2.46$", answer_page=276)
cb.add(K, N, 4, 251, "Ex 11.2 Q4", "short_answer",
       "Find the mean of each of the following sets of numbers.\n"
       "(a) $\\{0, k, 7k, 7k, 10k\\}$\n"
       "(b) $\\{n - 1, n, n + 2, n + 3\\}$",
       "(a) $5k$  (b) $n + 1$", answer_page=276)
cb.add(K, N, 5, 251, "Ex 11.2 Q5", "short_answer",
       "There are 8 part-time clerks in a company. The following data show the hourly salaries (in \\$) of these clerks.\n"
       "$45\\quad 54\\quad 47\\quad 54\\quad 65\\quad 52\\quad 61\\quad 54$\n"
       "Find the mean hourly salary of these clerks.",
       "\\$54", answer_page=276)
cb.add(K, N, 6, 251, "Ex 11.2 Q6", "short_answer",
       "The stem-and-leaf diagram shows the distribution of the heights (in cm) of some boys. Find the mean height of these boys.",
       "136.5 cm", figure="fig_ex11_2_6.png", answer_page=276)
cb.add(K, N, 7, 251, "Ex 11.2 Q7", "short_answer",
       "The mean of the four numbers $4, -5, 7$ and $x$ is $-1$. Find the value of $x$.",
       "$-10$", answer_page=276)
cb.add(K, N, 8, 251, "Ex 11.2 Q8", "short_answer",
       "The mean of the six numbers $6, 4, 8, n, 0$ and $n$ is $5$. Find the value of $n$.",
       "6", answer_page=276)
cb.add(K, N, 9, 251, "Ex 11.2 Q9", "short_answer",
       "The mean of the five numbers $p, q, r, s$ and $t$ is 7.\n"
       "(a) Find the value of $p + q + r + s + t$.\n"
       "(b) A student claims that the mean of the set of numbers $\\{p, q, r, s, t, 7\\}$ is 7. Do you agree? Explain your answer.",
       "(a) 35  (b) Yes", answer_page=276)
cb.add(K, N, 10, 251, "Ex 11.2 Q10", "short_answer",
       "The mean duration of the 8 songs in a music album is 4 minutes 10 seconds. Find the total time required to play all these 8 songs in the music album once.",
       "33 minutes 20 seconds", answer_page=276)
cb.add(K, N, 11, 251, "Ex 11.2 Q11", "short_answer",
       "The table shows the ages of the children in an interest class.\n\n"
       "| Age | 7 | 8 | 9 | 10 | 11 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 2 | 5 | 5 | 3 | 1 |\n\n"
       "Find the mean age of these children.",
       "8.75", answer_page=276)
cb.add(K, N, 12, 251, "Ex 11.2 Q12", "short_answer",
       "The table shows the numbers of passengers carried by some taxis.\n\n"
       "| Number of passengers | 0 | 1 | 2 | 3 | 4 | 5 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 2 | 9 | 10 | 0 | 3 | 1 |\n\n"
       "Find the mean number of passengers carried by these taxis.",
       "1.84", answer_page=276)
cb.add(K, N, 13, 251, "Ex 11.2 Q13", "short_answer",
       "The table shows the amounts (in \\$) spent on lunch by some people.\n\n"
       "| Amount (\\$) | 30 – 34 | 35 – 39 | 40 – 44 | 45 – 49 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 2 | 14 | 38 | 6 |\n\n"
       "Find the mean amount spent by these people.",
       "\\$41", answer_page=276)
cb.add(K, N, 14, 251, "Ex 11.2 Q14", "short_answer",
       "The table shows the long jump results (in m) of some athletes.\n\n"
       "| Result (m) | 4.50 – 4.99 | 5.00 – 5.49 | 5.50 – 5.99 | 6.00 – 6.49 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 2 | 9 | 3 | 1 |\n\n"
       "Find the mean long jump result of these athletes.",
       "5.345 m", answer_page=276)
cb.add(K, N, 15, 251, "Ex 11.2 Q15", "short_answer",
       "The mean of the set of numbers $\\{k - 7, k - 5, k - 4, 2k + 1\\}$ is $k$. Find the value of $k$.",
       "15", answer_page=276)
cb.add(K, N, 16, 251, "Ex 11.2 Q16", "short_answer",
       "Peter gets 73 marks, 65 marks and $x$ marks in 3 mathematics tests. The mean score of these 3 tests is greater than 70 marks. If each test mark is an integer, find the least possible value of $x$.",
       "73", answer_page=276)
cb.add(K, N, 17, 251, "Ex 11.2 Q17", "short_answer",
       "The mean weight of 23 bricks is 21.5 kg. If the mean weight of another 17 bricks is 25.1 kg, find the mean weight of these 40 bricks.",
       "23.03 kg", answer_page=276)
cb.add(K, N, 18, 251, "Ex 11.2 Q18", "short_answer",
       "The mean height of 30 girls and 5 boys is 162 cm. If the mean height of the girls is 160.5 cm, find the mean height of the boys.",
       "171 cm", answer_page=276)
cb.add(K, N, 19, 251, "Ex 11.2 Q19", "short_answer",
       "Emily has 5 large bottles and 7 small bottles. The ratio of the capacities of each large bottle to each small bottle is $7 : 4$. If the mean capacity of these bottles is 525 mL, find the capacity of each large bottle.",
       "700 mL", answer_page=276)
cb.add(K, N, 20, 251, "Ex 11.2 Q20", "short_answer",
       "The mean of the set of numbers $\\{a, b, c, d, e\\}$ is 12.\n"
       "(a) Find the mean of the set of numbers $\\{a, a, b, b, c, c, d, d, e, e\\}$.\n"
       "(b) If the mean of the set of numbers $\\{a, b, c, d, e, f, g, h\\}$ is 15, find the mean of the set of numbers $\\{f, g, h\\}$.",
       "(a) 12  (b) 20", answer_page=276)
cb.add(K, N, 21, 252, "Ex 11.2 Q21", "short_answer",
       "Joyce takes 5 tests. The mean score of the 5 tests is 74 marks. If Joyce takes one more test and the score is 89 marks, find the mean score of all tests taken by Joyce.",
       "76.5 marks", answer_page=276)
cb.add(K, N, 22, 252, "Ex 11.2 Q22", "short_answer",
       "In a tour group, the mean weight of 16 pieces of luggage is 18.4 kg. However, one of the pieces of luggage exceeds the weight limit by 2.4 kg.\n"
       "(a) Suppose that the mean weight of the other 15 pieces of luggage is 17.8 kg. Find the weight limit.\n"
       "(b) When 2.4 kg of weight is removed from that piece of overweight luggage, find the mean weight of the 16 pieces of luggage.",
       "(a) 25 kg  (b) 18.25 kg", answer_page=276)
cb.add(K, N, 23, 252, "Ex 11.2 Q23", "short_answer",
       "There are 10 workers in a factory. One of the workers is now retired. A new worker is also employed by the factory. Suppose that the ages of the retired worker and the new worker are 60 and 28 respectively. Find the change in the mean age of the workers in the factory.",
       "$-3.2$", answer_page=276)
cb.add(K, N, 24, 252, "Ex 11.2 Q24", "short_answer",
       "The bar chart shows the distribution of the numbers of grade A obtained by S.3C students in the mid-term test.\n"
       "(a) Find the mean number of grade A obtained by S.3C students.\n"
       "(b) Among the students who obtain at least one grade A, find the mean number of grade A obtained.",
       "(a) 1.6  (b) 1.75", figure="fig_ex11_2_24.png", answer_page=276)
cb.add(K, N, 25, 252, "Ex 11.2 Q25", "short_answer",
       "The table shows the numbers of calculators that some students have.\n\n"
       "| Number of calculators | 1 | 2 | 3 | 4 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 83 | 25 | $x$ | 2 |\n\n"
       "If the mean number of calculators that these students have is 1.425, find the value of $x$.",
       "10", answer_page=276)
cb.add(K, N, 26, 252, "Ex 11.2 Q26", "short_answer",
       "The histogram shows the distribution of the time (in min) spent by some students on browsing news in a day. Find the mean time spent by these students.",
       "16 min", figure="fig_ex11_2_26.png", answer_page=276)

# ==================== 11.09 Exercise 11.3 (1 - 21) ====================
N = "11.09 Exercise 11.3"
K = "ex11_3"
cb.add(K, N, 1, 254, "Ex 11.3 Q1", "short_answer",
       "Find the median of each of the following sets of numbers.\n"
       "(a) $\\{1, 3, 5, 7, 9\\}$\n"
       "(b) $\\{0, 0, 6, 8\\}$",
       "(a) 5  (b) 3", answer_page=276)
cb.add(K, N, 2, 254, "Ex 11.3 Q2", "short_answer",
       "Find the median of each of the following sets of numbers.\n"
       "(a) $\\{20, 30, 30, 40, 60\\}$\n"
       "(b) $\\{1, 1, 1, 2, 2, 3\\}$",
       "(a) 30  (b) 1.5", answer_page=276)
cb.add(K, N, 3, 254, "Ex 11.3 Q3", "short_answer",
       "Find the median of each of the following sets of numbers.\n"
       "(a) $\\{7, 2, -3, 4, 0\\}$\n"
       "(b) $\\{0.3, 1.3, -4, -0.2, 2.5, 8\\}$",
       "(a) 2  (b) 0.8", answer_page=276)
cb.add(K, N, 4, 254, "Ex 11.3 Q4", "short_answer",
       "Find the median of each of the following sets of numbers.\n"
       "(a) $\\{3x, 6x, x, 2x, 2x\\}$\n"
       "(b) $\\{a, a + 2, a - 2, a - 5\\}$",
       "(a) $2x$  (b) $a - 1$", answer_page=276)
cb.add(K, N, 5, 254, "Ex 11.3 Q5", "short_answer",
       "The stem-and-leaf diagram shows the distribution of the heights (in cm) of some students. Find the median height of these students.",
       "165 cm", figure="fig_ex11_3_5.png", answer_page=276)
cb.add(K, N, 6, 254, "Ex 11.3 Q6", "short_answer",
       "The following data show the shoe sizes of some teenagers.\n"
       "$43\\quad 38\\quad 44\\quad 42\\quad 42\\quad 40\\quad 39\\quad 41$\n"
       "Find the median shoe size of these teenagers.",
       "41.5", answer_page=276)
cb.add(K, N, 7, 254, "Ex 11.3 Q7", "short_answer",
       "The median of the five numbers $p, q, r, s$ and $t$ is 6.\n"
       "(a) Suppose that $p < q < r < s < t$. Write down the value of $r$.\n"
       "(b) A student claims that the median of the set of numbers $\\{p, q, r, s, t, 6\\}$ is 6. Do you agree? Explain your answer.",
       "(a) 6  (b) Yes", answer_page=276)
cb.add(K, N, 8, 254, "Ex 11.3 Q8", "short_answer",
       "Four students $A, B, C$ and $D$ buy 25 books in total. Suppose that students $A, B$ and $C$ buy 3 books, 5 books and 8 books respectively. Find the median number of books bought by the four students.",
       "6.5", answer_page=276)
cb.add(K, N, 9, 254, "Ex 11.3 Q9", "short_answer",
       "The table shows the numbers of spelling mistakes found in an English composition written by some students.\n\n"
       "| Number of spelling mistakes | 0 | 1 | 2 | 3 | 4 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 4 | 7 | 8 | 5 | 1 |\n\n"
       "Find the median number of spelling mistakes.",
       "2", answer_page=276)
cb.add(K, N, 10, 254, "Ex 11.3 Q10", "short_answer",
       "The table shows the numbers of smart phones owned by some people.\n\n"
       "| Number of smart phones | 1 | 2 | 3 | 4 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 38 | 23 | 13 | 2 |\n\n"
       "Find the median number of smart phones owned by these people.",
       "1.5", answer_page=276)
cb.add(K, N, 11, 255, "Ex 11.3 Q11", "short_answer",
       "The cumulative frequency polygon shows the distribution of the weights (in kg) of schoolbags of some students. Find the median weight of the schoolbags.",
       "3.6 kg", figure="fig_ex11_3_11.png", answer_page=276)
cb.add(K, N, 12, 255, "Ex 11.3 Q12", "short_answer",
       "The cumulative frequency curve shows the distribution of the heights (in cm) of some students. Find the median height of these students.",
       "156.5 cm", figure="fig_ex11_3_12.png", answer_page=276)
cb.add(K, N, 13, 255, "Ex 11.3 Q13", "short_answer",
       "The median of the set of numbers $\\{3, -4, 5, -6, 7, 9, m, m\\}$ is 1. Find the mean of the set of numbers.",
       "1.5", answer_page=276)
cb.add(K, N, 14, 255, "Ex 11.3 Q14", "short_answer",
       "The mean and the median of the set of numbers $\\{-1, 2, 7, 10, a, b\\}$ are 3 and 4 respectively. If $a > b$, find the value of $b$.",
       "$-6$", answer_page=276)
cb.add(K, N, 15, 255, "Ex 11.3 Q15", "short_answer",
       "The following data show the long jump distances (in m) of 12 athletes.\n"
       "Male: $5.37\\quad 5.84\\quad 4.83\\quad 5.65\\quad 4.95\\quad 5.13$\n"
       "Female: $4.76\\quad 4.18\\quad 3.96\\quad 4.97\\quad 4.88\\quad 4.52$\n"
       "(a) Find the median long jump distance of the male athletes.\n"
       "(b) Find the median long jump distance of the 12 athletes.",
       "(a) 5.25 m  (b) 4.915 m", answer_page=276)
cb.add(K, N, 16, 255, "Ex 11.3 Q16", "short_answer",
       "Consider the set of numbers $\\{1, x, y, z, 9\\}$, where $1 \\le x \\le y \\le z \\le 9$. It is given that the median of the set of numbers is 4.\n"
       "(a) Find the value of $y$.\n"
       "(b) Is it possible that the mean of the set of numbers is 5.5? Explain your answer.",
       "(a) 4  (b) No", answer_page=276)
cb.add(K, N, 17, 255, "Ex 11.3 Q17", "short_answer",
       "Consider the set of numbers $\\{1, 2, a, a + 3, 9, 11, 11, 11\\}$, where $2 \\le a \\le 6$. Let $x$ and $y$ be the mean and the median of the set of numbers respectively.\n"
       "(a) Find the range of values of $y$.\n"
       "(b) Someone claims that $x < y$. Do you agree? Explain your answer.",
       "(a) $7 \\le y \\le 9$  (b) Yes", answer_page=276)
cb.add(K, N, 18, 255, "Ex 11.3 Q18", "short_answer",
       "The bar chart shows the distribution of the numbers of children in some families. The median number of children in these families is 1.5.\n"
       "(a) Express $a$ in terms of $b$.\n"
       "(b) It is given that $a > 8$ and $3 < b < 8$. Find all possible values of $a$ and $b$.",
       "(a) $a = b + 4$  (b) $(a, b) = (9, 5), (10, 6), (11, 7)$",
       figure="fig_ex11_3_18.png", answer_page=276)
cb.add(K, N, 19, 255, "Ex 11.3 Q19", "short_answer",
       "The table shows the numbers of books borrowed by some students.\n\n"
       "| Number of books | 1 | 2 | 3 | 4 | 5 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 3 | $k$ | 13 | 11 | 7 |\n\n"
       "It is given that $k$ is a non-negative integer.\n"
       "(a) What is the greatest possible median number of books borrowed?\n"
       "(b) If the median number of books borrowed is 3, find\n"
       "(i) the least possible value of $k$,\n"
       "(ii) the greatest possible value of $k$.",
       "(a) 4  (b) (i) 3  (ii) 27", answer_page=276)
cb.add(K, N, 20, 255, "Ex 11.3 Q20", "short_answer",
       "The histogram shows the distribution of the pH values of some drinks.\n"
       "(a) Construct the corresponding cumulative frequency polygon.\n"
       "(b) Find the median pH value of the drinks.",
       "(a) Plot the points (2.55, 0), (3.55, 15), (4.55, 45), (5.55, 70), (6.55, 90) and (7.55, 100) and join them with line segments.  (b) 4.75",
       figure="fig_ex11_3_20.png", answer_page=276)
cb.add(K, N, 21, 255, "Ex 11.3 Q21", "short_answer",
       "Consider the set of numbers $\\{x - 1, x, x + 3, x + 5, 2x + 3, 2x + 7\\}$, where $x = 1, 2, 3, \\dots$.\n"
       "(a) Solve $x + 5 \\le 2x + 3$.\n"
       "(b) In each of the following cases, find the median of the set of numbers.\n"
       "(i) $x = 1$\n"
       "(ii) $x \\ge 2$",
       "(a) $x \\ge 2$  (b) (i) 4.5  (ii) $x + 4$", answer_page=276)

# ==================== 11.10 Exercise 11.4 (1 - 23) ====================
N = "11.10 Exercise 11.4"
K = "ex11_4"
cb.add(K, N, 1, 257, "Ex 11.4 Q1", "short_answer",
       "Find the mode(s) of each of the following sets of numbers.\n"
       "(a) $\\{2, 4, 5, 5, 9\\}$\n"
       "(b) $\\{0, 6, 6, 6, 7, 10\\}$",
       "(a) 5  (b) 6", answer_page=276)
cb.add(K, N, 2, 257, "Ex 11.4 Q2", "short_answer",
       "Find the mode(s) of each of the following sets of numbers.\n"
       "(a) $\\{10, 10, 10, 10, 20\\}$\n"
       "(b) $\\{3, 3, 4, 5, 6, 7, 7\\}$",
       "(a) 10  (b) 3 and 7", answer_page=276)
cb.add(K, N, 3, 257, "Ex 11.4 Q3", "short_answer",
       "Find the mode(s) of each of the following sets of numbers.\n"
       "(a) $\\{3, 8, 2, 3, 5\\}$\n"
       "(b) $\\{0.8, 0.1, -0.1, 0.1, -1, 0.8\\}$",
       "(a) 3  (b) 0.1 and 0.8", answer_page=276)
cb.add(K, N, 4, 257, "Ex 11.4 Q4", "short_answer",
       "Find the mode(s) of each of the following sets of numbers.\n"
       "(a) $\\{k, k + 3, k - 2, k - 1\\}$\n"
       "(b) $\\{a, 5a, 2a, 2a, 4a, a\\}$, where $a \\ne 0$",
       "(a) No mode  (b) $a$ and $2a$", answer_page=276)
cb.add(K, N, 5, 257, "Ex 11.4 Q5", "short_answer",
       "The following data show the ages of the members of a basketball team.\n"
       "$23\\quad 18\\quad 22\\quad 19\\quad 19\\quad 21\\quad 18\\quad 20\\quad 19\\quad 21\\quad 20\\quad 19$\n"
       "Find the mode(s) of the ages of these members.",
       "19", answer_page=276)
cb.add(K, N, 6, 257, "Ex 11.4 Q6", "short_answer",
       "The stem-and-leaf diagram shows the distribution of the minimum temperatures (in °C) of a city in 15 days. Find the mode(s) of the minimum temperatures of the city.",
       "21°C and 26°C", figure="fig_ex11_4_6.png", answer_page=276)
cb.add(K, N, 7, 257, "Ex 11.4 Q7", "short_answer",
       "The table shows the numbers of books borrowed by some students last month.\n\n"
       "| Number of books | 2 | 3 | 4 | 5 | 6 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 6 | 11 | 4 | 2 | 1 |\n\n"
       "Find the mode(s) of the numbers of books borrowed by these students.",
       "3", answer_page=276)
cb.add(K, N, 8, 257, "Ex 11.4 Q8", "short_answer",
       "The pie chart shows the numbers of pets in some families. Find the mode(s) of the numbers of pets.",
       "0", figure="fig_ex11_4_8.png", answer_page=276)
cb.add(K, N, 9, 257, "Ex 11.4 Q9", "short_answer",
       "Find the mean, the median and the mode(s) of each of the following sets of numbers.\n"
       "(a) $\\{1, 2, 2, 4, 6\\}$\n"
       "(b) $\\{2, 5, 6, 10, 12, 16\\}$",
       "(a) Mean = 3, median = 2, mode = 2  (b) Mean = 8.5, median = 8, no mode", answer_page=276)
cb.add(K, N, 10, 257, "Ex 11.4 Q10", "short_answer",
       "Find the mean, the median and the mode(s) of each of the following sets of numbers.\n"
       "(a) $\\{u, u + 1, u - 3, u, u - 3\\}$\n"
       "(b) $\\{0, 3x, 4x, 2x, 0, 0\\}$, where $x \\ne 0$",
       "(a) Mean = $u - 1$, median = $u$, modes = $u$ and $u - 3$  (b) Mean = $1.5x$, median = $x$, mode = 0",
       answer_page=276)
cb.add(K, N, 11, 258, "Ex 11.4 Q11", "short_answer",
       "The table shows the numbers of merits obtained by some students in this academic year.\n\n"
       "| Number of merits | 2 | 3 | 4 | 5 | 6 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 20 | 10 | 5 | 4 | 1 |\n\n"
       "Find the mean, the median and the mode of the numbers of merits.",
       "Mean = 2.9, median = 2.5, mode = 2", answer_page=276)
cb.add(K, N, 12, 258, "Ex 11.4 Q12", "short_answer",
       "The bar chart shows the distribution of the numbers of times that some people apply for an examination. Find the mean, the median and the mode of the numbers of times.",
       "Mean = 2.7, median = 3, mode = 3", figure="fig_ex11_4_12.png", answer_page=276)
cb.add(K, N, 13, 258, "Ex 11.4 Q13", "short_answer",
       "The table shows the amounts (in \\$) of pocket money that some students have in a week.\n\n"
       "| Amount (\\$) | 1 – 100 | 101 – 200 | 201 – 300 | 301 – 400 | 401 – 500 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 3 | 7 | 19 | 13 | 4 |\n\n"
       "Find the modal class(es) of the amounts of pocket money.",
       "\\$201 – \\$300", answer_page=276)
cb.add(K, N, 14, 258, "Ex 11.4 Q14", "short_answer",
       "The histogram shows the time (in min) spent by some students on transportation every morning. The class interval of the first class is '5 min – 9 min'. Find the modal class(es) of the time spent by these students.",
       "10 min – 14 min and 15 min – 19 min", figure="fig_ex11_4_14.png", answer_page=276)
cb.add(K, N, 15, 258, "Ex 11.4 Q15", "short_answer",
       "Consider the following positive integers:\n"
       "$3\\quad 8\\quad 5\\quad 9\\quad 6\\quad 5\\quad a\\quad b$\n"
       "Suppose that the mode of the above positive integers is 8. Find the mean and the median of the above positive integers.",
       "Mean = 6.5, median = 7", answer_page=276)
cb.add(K, N, 16, 258, "Ex 11.4 Q16", "short_answer",
       "Consider the following positive integers:\n"
       "$4\\quad 4\\quad 4\\quad 6\\quad 8\\quad 9\\quad 9\\quad x\\quad y$\n"
       "It is given that the median of the above positive integers is 7 and $x \\le y$.\n"
       "(a) Write down the value of $x$.\n"
       "(b) If the above positive integers have two modes, find the mean.",
       "(a) 7  (b) $6\\frac{2}{3}$", answer_page=276)
cb.add(K, N, 17, 258, "Ex 11.4 Q17", "short_answer",
       "Consider the following data:\n"
       "$13\\quad 56\\quad 48\\quad 75\\quad 48\\quad 66\\quad 72\\quad a\\quad b\\quad c$\n"
       "If the mean and the mode of the above data are 57 and 66 respectively, find the median of the above data.",
       "63", answer_page=276)
cb.add(K, N, 18, 258, "Ex 11.4 Q18", "short_answer",
       "Consider the following data:\n"
       "$5\\quad 14\\quad 8\\quad 25\\quad 17\\quad x\\quad y\\quad z$\n"
       "If the median and the mode of the above data are 16 and 20 respectively, find the mean of the above data.",
       "15.5", answer_page=276)
cb.add(K, N, 19, 258, "Ex 11.4 Q19", "short_answer",
       "Let $x_1, x_2, x_3$ and $x_4$ be four positive integers, where $x_1 \\le x_2 \\le x_3 \\le x_4$. The median and the mode of the four numbers are 8 and 7 respectively.\n"
       "(a) Find the values of $x_1, x_2$ and $x_3$.\n"
       "(b) If the mean of the four integers is 9, find the value of $x_4$.",
       "(a) $x_1 = 7, x_2 = 7, x_3 = 9$  (b) 13", answer_page=276)
cb.add(K, N, 20, 258, "Ex 11.4 Q20", "short_answer",
       "Let $x_1, x_2, x_3, x_4$ and $x_5$ be five positive integers, where $x_1 \\le x_2 \\le x_3 \\le x_4 \\le x_5$. The median and the mode of the five numbers are 8 and 12 respectively.\n"
       "(a) Find the values of $x_3, x_4$ and $x_5$.\n"
       "(b) If the mean of the five integers is 7, find the values of $x_1$ and $x_2$.",
       "(a) $x_3 = 8, x_4 = 12, x_5 = 12$  (b) $x_1 = 1, x_2 = 2$", answer_page=276)
cb.add(K, N, 21, 258, "Ex 11.4 Q21", "short_answer",
       "The table shows the ages of some teenagers participating in a competition.\n\n"
       "| Age | 13 | 14 | 15 | 16 | 17 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Number of teenagers | $k$ | 13 | 15 | 11 | 4 |\n\n"
       "It is given that $k$ is a positive integer. Suppose that the median of the ages of these teenagers is 15.\n"
       "(a) Write down the least possible value and the greatest possible value of $k$.\n"
       "(b) For each possible value of $k$, write down the mode(s) of the ages of these teenagers.",
       "(a) Least possible value = 1, greatest possible value = 16  "
       "(b) When $k = 1, 2, \\dots, 14$, mode = 15; When $k = 15$, modes = 13 and 15; When $k = 16$, mode = 13",
       answer_page=276)
cb.add(K, N, 22, 258, "Ex 11.4 Q22", "short_answer",
       "The following data show the sound intensity levels (in dB) of the noise recorded at 28 road junctions.\n"
       "$85.6\\quad 82.9\\quad 105.2\\quad 95.4\\quad 90.5\\quad 113.7\\quad 75.9\\quad 102.7\\quad 83.8\\quad 96.2$\n"
       "$91.1\\quad 103.1\\quad 87.2\\quad 79.4\\quad 82.6\\quad 74.2\\quad 91.8\\quad 80.7\\quad 98.1\\quad 108.6$\n"
       "$83.4\\quad 78.6\\quad 97.2\\quad 89.1\\quad 85.1\\quad 109.4\\quad 94.7\\quad 78.3$\n"
       "(a) Construct a frequency distribution table for the data, where the first two class intervals are 70.0 dB – 79.9 dB and 80.0 dB – 89.9 dB.\n"
       "(b) Find the modal class(es) of the sound intensity levels of the noise.",
       "(a) (70.0–79.9, 5); (80.0–89.9, 9); (90.0–99.9, 8); (100.0–109.9, 5); (110.0–119.9, 1)  "
       "(b) 80.0 dB – 89.9 dB",
       answer_page=276)
cb.add(K, N, 23, 258, "Ex 11.4 Q23", "short_answer",
       "The mean, the median and the mode of six positive integers $1, a, b, c, d$ and $e$ are 5, 6 and 8 respectively, where $a \\le b \\le c \\le d \\le e$. Find the values of $a, b, c, d$ and $e$.",
       "$a = 1, b = 4, c = 8, d = 8, e = 8$", answer_page=276)

# ==================== 11.11 Exercise 11.5 (1 - 20) ====================
N = "11.11 Exercise 11.5"
K = "ex11_5"
cb.add(K, N, 1, 262, "Ex 11.5 Q1", "short_answer",
       "Determine which measure(s) of central tendency is/are appropriate to represent the set of numbers $\\{5, 8, 8, 9, 10, 50\\}$, mean = 15, median = 8.5, mode = 8.",
       "Median and mode", answer_page=276)
cb.add(K, N, 2, 262, "Ex 11.5 Q2", "short_answer",
       "Determine which measure(s) of central tendency is/are appropriate to represent the set of numbers $\\{31, 32, 33, 34, 35, 36, 37\\}$, mean = 34, median = 34, no mode.",
       "Mean and median", answer_page=276)
cb.add(K, N, 3, 262, "Ex 11.5 Q3", "short_answer",
       "Determine which measure(s) of central tendency is/are appropriate to represent the set of numbers $\\{11, 11, 15, 17, 19\\}$, mean = 14.6, median = 15, mode = 11.",
       "Mean and median", answer_page=276)
cb.add(K, N, 4, 262, "Ex 11.5 Q4", "short_answer",
       "Determine which measure(s) of central tendency is/are appropriate to represent the set of numbers $\\{18, 18, 75, 76, 78, 79, 79, 80, 82\\}$, mean = 65, median = 78, modes = 18 and 79.",
       "Median", answer_page=276)
cb.add(K, N, 5, 262, "Ex 11.5 Q5", "short_answer",
       "Consider the set of numbers $\\{43, 47, 45, 7, 43\\}$.\n"
       "(a) Find the mean, the median and the mode(s) of the set of numbers.\n"
       "(b) Which measure(s) of central tendency is/are appropriate to represent the set of numbers? Explain your answer.",
       "(a) Mean = 37, median = 43, mode = 43  (b) Median and mode", answer_page=276)
cb.add(K, N, 6, 262, "Ex 11.5 Q6", "short_answer",
       "Consider the set of numbers $\\{2, 4, 4, 5, 5, 6, 7, 10, 10, 10\\}$.\n"
       "(a) Find the mean, the median and the mode(s) of the set of numbers.\n"
       "(b) Which measure(s) of central tendency is/are appropriate to represent the set of numbers? Explain your answer.",
       "(a) Mean = 6.3, median = 5.5, mode = 10  (b) Mean and median", answer_page=276)
cb.add(K, N, 7, 262, "Ex 11.5 Q7", "short_answer",
       "The following data show the weights (in kg) of 7 boys.\n"
       "$57\\quad 60\\quad 55\\quad 53\\quad 67\\quad 61\\quad 67$\n"
       "(a) Find the mean, the median and the mode(s) of the weights of these boys.\n"
       "(b) Which measure(s) of central tendency is/are appropriate to represent the weights of these boys? Explain your answer.",
       "(a) Mean = 60 kg, median = 60 kg, mode = 67 kg  (b) Mean and median", answer_page=276)
cb.add(K, N, 8, 262, "Ex 11.5 Q8", "short_answer",
       "The histogram shows the distribution of the time (in min) spent by some clerks on replying e-mails.\n"
       "(a) Find the mean of the time spent on replying e-mails.\n"
       "(b) The modal class is 6 min – 10 min. Is the mean or the modal class more appropriate to represent the time spent by these clerks on replying e-mails? Explain your answer.",
       "(a) 11.75 min  (b) Modal class", figure="fig_ex11_5_8.png", answer_page=276)
cb.add(K, N, 9, 263, "Ex 11.5 Q9", "short_answer",
       "The table shows the measures of central tendency of the prices of set lunches in two restaurants.\n\n"
       "| | Mean | Median | Mode |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Restaurant A | \\$48 | \\$54 | \\$55 |\n"
       "| Restaurant B | \\$48 | \\$49 | \\$49 |\n\n"
       "Which restaurant offers set lunches at lower prices in general? Explain your answer.",
       "Restaurant B", answer_page=276)
cb.add(K, N, 10, 263, "Ex 11.5 Q10", "short_answer",
       "The table shows the measures of central tendency of the monthly salaries of employees in two companies.\n\n"
       "| | Mean | Median | Modal class |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Company A | \\$15 000 | \\$15 800 | \\$13 000 – \\$13 999 |\n"
       "| Company B | \\$14 500 | \\$15 500 | \\$15 000 – \\$15 999 |\n\n"
       "In which company are the monthly salaries of the employees higher in general? Explain your answer.",
       "Company A", answer_page=276)
cb.add(K, N, 11, 263, "Ex 11.5 Q11", "short_answer",
       "The following data show Ben's numbers of spelling mistakes in 5 English compositions.\n"
       "$1\\quad 9\\quad 8\\quad 7\\quad 9$\n"
       "Ben finds that the mean number of spelling mistakes is 6.8. He claims:\n"
       "'I make less than 7 spelling mistakes in more than half of these compositions.'\n"
       "Is the claim misleading? Explain your answer.",
       "Yes", answer_page=276)
cb.add(K, N, 12, 263, "Ex 11.5 Q12", "short_answer",
       "The table shows the monthly fees (in \\$) paid by the members of a fitness club to join different plans.\n\n"
       "| Monthly fee (\\$) | 199 | 299 | 1299 |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Number of members | 25 | 14 | 3 |\n\n"
       "The coach of the fitness club finds that the mean monthly fee paid by these members is \\$310, correct to the nearest \\$10. He claims:\n"
       "'I have received more than \\$300 from more than half of these members.'\n"
       "Is the claim misleading? Explain your answer.",
       "Yes", answer_page=276)
cb.add(K, N, 13, 263, "Ex 11.5 Q13", "short_answer",
       "The table shows the prices (in \\$) of some chairs in a furniture shop.\n\n"
       "| Price (\\$) | 50 | 80 | 120 | 200 | 800 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 4 | 2 | 2 | 1 | 1 |\n\n"
       "The salesman of the shop claims:\n"
       "'Since the mode price of the chairs is \\$50, more than half of the prices of the chairs are \\$50.'\n"
       "Is the claim misleading? Explain your answer.",
       "Yes", answer_page=276)
cb.add(K, N, 14, 263, "Ex 11.5 Q14", "short_answer",
       "The following data show the test scores (in marks) of 10 students.\n"
       "$78\\quad 52\\quad 78\\quad 58\\quad 71\\quad 63\\quad 49\\quad 54\\quad 67\\quad 59$\n"
       "(a) Find the mean, the median and the mode(s) of the test scores of these students.\n"
       "(b) Joyce claims that '78 marks' can reflect the overall performance of the students in the test appropriately. Which measure of central tendency does Joyce refer to? Do you agree with her claim? Explain your answer.",
       "(a) Mean = 62.9 marks, median = 61 marks, mode = 78 marks  (b) Mode, no", answer_page=276)
cb.add(K, N, 15, 263, "Ex 11.5 Q15", "short_answer",
       "The following data show the daily numbers of canned food sold in a supermarket last week.\n"
       "$1010\\quad 1063\\quad 1102\\quad 1159\\quad 1208\\quad 1247\\quad 4985$\n"
       "(a) Find the mean, the median and the mode(s) of the daily numbers of canned food sold.\n"
       "(b) The manager of the supermarket claims that the average daily number of canned food sold last week exceeds 1600. Does the claim reflect the daily numbers of canned food sold last week appropriately? Explain your answer.",
       "(a) Mean = 1682, median = 1159, no mode  (b) No", answer_page=276)
cb.add(K, N, 16, 263, "Ex 11.5 Q16", "short_answer",
       "The table shows the numbers of children of couples in a city in 2000 and 2020.\n\n"
       "| Number of children | 0 | 1 | 2 | 3 | 4 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Proportion in 2000 | 20% | 34% | 32% | 12% | 2% |\n"
       "| Proportion in 2020 | 22% | 38% | 30% | 8% | 2% |\n\n"
       "(a) Find the mean and the median of the numbers of children in 2000 and 2020 respectively.\n"
       "(b) Which measure(s) of central tendency is/are appropriate to represent the trend of the numbers of children of couples? Explain your answer.",
       "(a) 2000: Mean = 1.42, median = 1; 2020: Mean = 1.3, median = 1  (b) Mean", answer_page=276)
cb.add(K, N, 17, 263, "Ex 11.5 Q17", "short_answer",
       "The following data show the prices (in \\$) of six kinds of jeans in two boutiques.\n"
       "Boutique $A$: $68\\quad 88\\quad 98\\quad 128\\quad 128\\quad 228$\n"
       "Boutique $B$: $75\\quad 95\\quad 95\\quad 138\\quad 148\\quad 199$\n"
       "(a) Find the mean, the median and the mode(s) of the prices of jeans in boutique $A$.\n"
       "(b) Which boutique sells the six kinds of jeans at lower prices in general? Explain your answer.",
       "(a) Mean = \\$123, median = \\$113, mode = \\$128  (b) Boutique A", answer_page=276)
cb.add(K, N, 18, 264, "Ex 11.5 Q18", "short_answer",
       "The following data show the results (in m) of six javelin throws of two athletes.\n"
       "Athlete $X$: $30.12\\quad 40.86\\quad 42.19\\quad 39.87\\quad 43.74\\quad 41.36$\n"
       "Athlete $Y$: $39.12\\quad 41.07\\quad 38.95\\quad 40.43\\quad 39.67\\quad 38.51$\n"
       "(a) Find the mean, the median and the mode(s) of the results of athlete $X$.\n"
       "(b) Whose performance is better in general? Explain your answer.",
       "(a) Mean = 39.69 m, median = 41.11 m, no mode  (b) Athlete X", answer_page=276)
cb.add(K, N, 19, 264, "Ex 11.5 Q19", "short_answer",
       "The table shows the original fares and the new fares (in \\$) of four bus routes.\n\n"
       "| Bus route | A | B | C | D |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Original fare (\\$) | 10 | 10 | 10 | 10 |\n"
       "| New fare (\\$) | 10.2 | 10.3 | 9.6 | 9.9 |\n\n"
       "(a) Find the mean new fare of the four bus routes.\n"
       "(b) Suppose that the numbers of passengers of the bus routes $A, B, C$ and $D$ during peak hours are 2000, 5000, 1200 and 1800 respectively.\n"
       "(i) The manager of the bus company claims that since the mean price of the four bus routes remains unchanged, the income during peak hours remains unchanged. Is the claim misleading? Explain your answer.\n"
       "(ii) Find the percentage change in the income during peak hours.",
       "(a) \\$10  (b) (i) Yes  (ii) +1.24%", answer_page=276)
cb.add(K, N, 20, 264, "Ex 11.5 Q20", "short_answer",
       "The table shows the original prices and the new prices (in \\$) of some drinks in a shop.\n\n"
       "| Drink | A | B | C | D | E |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Original price (\\$) | 25 | 28 | 30 | 38 | 39 |\n"
       "| New price (\\$) | 28 | 28 | 30 | Production stopped | 42 |\n\n"
       "(a) Find the mean original price of the drinks.\n"
       "(b) Find the mean new price of the drinks.\n"
       "(c) The shopkeeper claims that the mean price of the drinks remains unchanged. Is the claim misleading? Explain your answer.\n"
       "(d) Find the percentage change in the mean price of the four drinks available, correct to 3 significant figures.",
       "(a) \\$32  (b) \\$32  (c) Yes  (d) +4.92%", answer_page=276)

# ==================== 11.12 Exercise 11.6 (1 - 13) ====================
N = "11.12 Exercise 11.6"
K = "ex11_6"
cb.add(K, N, 1, 266, "Ex 11.6 Q1", "short_answer",
       "Suppose that the mean, the median and the mode of a set of numbers are 17, 16 and 15 respectively. In each of the following cases, find the new mean, the new median and the new mode.\n"
       "(a) 3 is added to each item of the set of numbers.\n"
       "(b) 10 is subtracted from each item of the set of numbers.",
       "(a) Mean = 20, median = 19, mode = 18  (b) Mean = 7, median = 6, mode = 5", answer_page=276)
cb.add(K, N, 2, 266, "Ex 11.6 Q2", "short_answer",
       "Suppose that the mean, the median and the mode of a set of numbers are 18, 20 and 14 respectively. In each of the following cases, find the new mean, the new median and the new mode.\n"
       "(a) Each item of the set of numbers is multiplied by 2.\n"
       "(b) Each item of the set of numbers is multiplied by $-\\frac{1}{2}$.",
       "(a) Mean = 36, median = 40, mode = 28  (b) Mean = $-9$, median = $-10$, mode = $-7$", answer_page=276)
cb.add(K, N, 3, 266, "Ex 11.6 Q3", "short_answer",
       "The mean and the median of the test scores of some students are 55 marks and 57 marks respectively. The teacher then adds 3 marks to each test score. Find the new mean and the new median of the test scores.",
       "Mean = 58 marks, median = 60 marks", answer_page=276)
cb.add(K, N, 4, 266, "Ex 11.6 Q4", "short_answer",
       "The mean, the median and the mode of the annual salaries of the employees of a company are \\$204 000, \\$199 200 and \\$194 400 respectively. Suppose that the monthly salary of each employee is $\\frac{1}{12}$ of the annual salary. Find the mean, the median and the mode of the monthly salaries of the employees of the company.",
       "Mean = \\$17 000, median = \\$16 600, mode = \\$16 200", answer_page=276)
cb.add(K, N, 5, 266, "Ex 11.6 Q5", "short_answer",
       "Suppose that the median and the mode of a set of numbers $\\{x_1, x_2, x_3, x_4\\}$ are 13 and 12 respectively. Find the median and the mode of each of the following sets of numbers.\n"
       "(a) $\\{4x_1, 4x_2, 4x_3, 4x_4\\}$\n"
       "(b) $\\{4x_1 + 1, 4x_2 + 1, 4x_3 + 1, 4x_4 + 1\\}$",
       "(a) Median = 52, mode = 48  (b) Median = 53, mode = 49", answer_page=276)
cb.add(K, N, 6, 266, "Ex 11.6 Q6", "short_answer",
       "Suppose that the mean and the median of a set of numbers $\\{x_1, x_2, x_3, x_4, x_5, x_6\\}$ are 12 and 17 respectively. Find the mean and the median of each of the following sets of numbers.\n"
       "(a) $\\{x_1 - 2, x_2 - 2, x_3 - 2, x_4 - 2, x_5 - 2, x_6 - 2\\}$\n"
       "(b) $\\{\\frac{x_1 - 2}{5}, \\frac{x_2 - 2}{5}, \\frac{x_3 - 2}{5}, \\frac{x_4 - 2}{5}, \\frac{x_5 - 2}{5}, \\frac{x_6 - 2}{5}\\}$",
       "(a) Mean = 10, median = 15  (b) Mean = 2, median = 3", answer_page=276)
cb.add(K, N, 7, 267, "Ex 11.6 Q7", "short_answer",
       "The mean, the median and the mode of a set of numbers are 10, 7 and 9 respectively. Suppose that the same constant is subtracted from each item of the set of numbers. If the new mode is 1, find the new mean and the new median.",
       "Mean = 2, median = $-1$", answer_page=276)
cb.add(K, N, 8, 267, "Ex 11.6 Q8", "short_answer",
       "The mean, the median and the mode of a set of numbers are 2, 0 and $-3$ respectively. Suppose that each item of the set of numbers is multiplied by the same constant. If the new mean is 6, find the new median and the new mode.",
       "Median = 0, mode = $-9$", answer_page=276)
cb.add(K, N, 9, 267, "Ex 11.6 Q9", "short_answer",
       "The mean and the median of the ages of a group of people are 20 and 25 respectively. After some years, the mean of the ages of the group of people becomes 40. Find the median of the ages of the group of people at that time.",
       "45", answer_page=276)
cb.add(K, N, 10, 267, "Ex 11.6 Q10", "short_answer",
       "In a company, the mean and the median of the monthly salaries of all employees are \\$16 000 and \\$15 000 respectively. This month, the company raises the monthly salaries of all employees by 4% and a \\$500 bonus is given to every employee. Find the mean and the median of the monthly incomes of these employees this month.",
       "Mean = \\$17 140, median = \\$16 100", answer_page=276)
cb.add(K, N, 11, 267, "Ex 11.6 Q11", "short_answer",
       "The mean, the median and the mode of the scores obtained by a group of students in a quiz are 69 marks, $k$ marks and 67 marks respectively. Suppose that $h$ marks are deducted from each score, and the resulting score is divided by 5. If the mean, the median and the mode of the new scores are 13.2 marks, 12 marks and $m$ marks respectively, find $h, k$ and $m$.",
       "$h = 3, k = 63, m = 12.8$", answer_page=276)
cb.add(K, N, 12, 267, "Ex 11.6 Q12", "short_answer",
       "Consider a set of numbers $\\{x_1, x_2, x_3, \\dots, x_n\\}$. When each number of the set is multiplied by 3 and then 1 is added to each resulting number to form a new set of numbers, the mean of the new set of numbers is $m$. Express the mean of the set of numbers $\\{x_1, x_2, x_3, \\dots, x_n\\}$ in terms of $m$.",
       "$\\frac{m - 1}{3}$", answer_page=276)
cb.add(K, N, 13, 267, "Ex 11.6 Q13", "short_answer",
       "In a test, the original mean score and the original minimum score of the students are 60 marks and 0 marks respectively. Miss Chan adjusts the scores of all students by the same way such that the new mean score and the new minimum score are 75 marks and 0 marks respectively. Describe how Miss Chan adjusts the scores.",
       "Multiply each score by 1.25.", answer_page=276)

# ==================== 11.13 Exercise 11.7 (1 - 10) ====================
N = "11.13 Exercise 11.7"
K = "ex11_7"
cb.add(K, N, 1, 268, "Ex 11.7 Q1", "short_answer",
       "The table shows Helen's marks in a test and an examination.\n\n"
       "| | Test | Examination |\n"
       "| :---: | :---: | :---: |\n"
       "| Mark | 83 | 75 |\n"
       "| Weight | 25% | 75% |\n\n"
       "Find Helen's weighted mean mark.",
       "77", answer_page=276)
cb.add(K, N, 2, 268, "Ex 11.7 Q2", "short_answer",
       "The table shows Peter's assessment results.\n\n"
       "| | Homework | Quiz | Test | Examination |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Mark | 78 | 87 | 83 | 79 |\n"
       "| Weight | 1 | 2 | 3 | 4 |\n\n"
       "Find Peter's weighted mean mark.",
       "81.7", answer_page=276)
cb.add(K, N, 3, 268, "Ex 11.7 Q3", "short_answer",
       "The table shows the stock prices of 5 stocks.\n\n"
       "| | A | B | C | D | E |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Price (\\$) | 55 | 42.5 | 32.8 | 15 | 11.8 |\n"
       "| Weight | 0.33 | 0.3 | 0.15 | 0.12 | 0.1 |\n\n"
       "Find the weighted mean stock price of these stocks.",
       "\\$38.8", answer_page=276)
cb.add(K, N, 4, 268, "Ex 11.7 Q4", "short_answer",
       "The table shows Susan's results in a singing contest.\n\n"
       "| | Singing skills | Dance | Dressing |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Score | 82 | 75 | 80 |\n"
       "| Weight | $\\frac{1}{2}$ | $\\frac{2}{5}$ | $\\frac{1}{10}$ |\n\n"
       "Find Susan's weighted mean score.",
       "79", answer_page=276)
cb.add(K, N, 5, 268, "Ex 11.7 Q5", "short_answer",
       "The costs of 4 types of coffee beans $P, Q, R$ and $S$ are \\$4/g, \\$5/g, \\$6/g and \\$7/g respectively.\n"
       "(a) Mr. Lee equally mixes the 4 types of coffee beans by weight. Find the cost of the mixed beans.\n"
       "(b) Mr. Chan mixes the 4 types of coffee beans according to the ratio $3 : 5 : 2 : 2$ by weight. Find the cost of the mixed beans.",
       "(a) \\$5.5/g  (b) \\$5.25/g", answer_page=276)
cb.add(K, N, 6, 268, "Ex 11.7 Q6", "short_answer",
       "A company is employing some new staff members. The table shows the scores of an applicant.\n\n"
       "| | Qualification | Experience | Written test | Interview |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Score | 70 | 80 | 75 | 65 |\n"
       "| Weight | 15% | 25% | 30% | 30% |\n\n"
       "If the weighted mean score of the applicant is higher than or equal to 70, the applicant will be employed. Will the applicant be employed? Explain your answer.",
       "Yes", answer_page=276)
cb.add(K, N, 7, 269, "Ex 11.7 Q7", "short_answer",
       "The table shows Emily's assessment results in a subject. The total weight is 100%.\n\n"
       "| | Quiz | Test | Examination |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Mark | 82 | ? | 73 |\n"
       "| Weight | 15% | ? | 60% |\n\n"
       "If Emily's weighted mean mark is 75.1, find Emily's mark in the test.",
       "76", answer_page=276)
cb.add(K, N, 8, 269, "Ex 11.7 Q8", "short_answer",
       "The table shows Raymond's scores (in marks) in 3 rounds of a game.\n\n"
       "| | Round 1 | Round 2 | Round 3 |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Score (marks) | 57 | 65 | 72 |\n"
       "| Weight | 3 | $x$ | 5 |\n\n"
       "If Raymond's weighted mean score is 66 marks, find the value of $x$.",
       "3", answer_page=276)
cb.add(K, N, 9, 269, "Ex 11.7 Q9", "short_answer",
       "The table shows the grade points obtained by two students in a public examination and the weights of each subject in the place allocation of the Science faculty of a university.\n\n"
       "| | Chinese | English | Mathematics | Best Science subject |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Susan | 3 | 3 | 4 | 5 |\n"
       "| Tommy | 3 | 4 | 5 | 4 |\n"
       "| Weight | 2 | 2 | 5 | 10 |\n\n"
       "Who has a higher priority in the place allocation of the Science faculty? Explain your answer.",
       "Susan", answer_page=276)
cb.add(K, N, 10, 269, "Ex 11.7 Q10", "short_answer",
       "The consumer price index of a certain country is calculated as a weighted mean of the price indices of 4 items:\n\n"
       "| | Housing | Clothes | Food | Transportation |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Price index in 2018 | 53 | 43 | 47 | 52 |\n"
       "| Price index in 2019 | 56 | 45 | 49 | 55 |\n"
       "| Weight | 4 | 1 | 3 | 2 |\n\n"
       "(a) In which year is the consumer price index higher? Explain your answer.\n"
       "(b) Find the percentage change in the consumer price index.",
       "(a) 2019  (b) +5.2%", answer_page=276)

# ==================== 11.14 Chapter Quiz (1 - 12) ====================
N = "11.14 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 269, "Chapter Quiz Q1", "single_choice",
       "Determine whether the following is true or false:\nIf the mean of the set of numbers $\\{p, p, p, 3q\\}$ is $q$, then $q = 3p$.",
       "True", options=["True", "False"], correct=1, answer_page=276)
cb.add(K, N, 2, 269, "Chapter Quiz Q2", "single_choice",
       "Determine whether the following is true or false:\nConsider the set of numbers $\\{a, b, b, c, d\\}$, where $a < b < c < d$. The median is the same as the mode.",
       "True", options=["True", "False"], correct=1, answer_page=276)
cb.add(K, N, 3, 269, "Chapter Quiz Q3", "single_choice",
       "Determine whether the following is true or false:\nIf $x$ and $y$ are different numbers, where $x \\ne 1$ and $y \\ne 1$, then the set of numbers $\\{1, 1, x, x, y, y\\}$ has 3 modes.",
       "False", options=["True", "False"], correct=2, answer_page=276)
cb.add(K, N, 4, 269, "Chapter Quiz Q4", "single_choice",
       "Determine whether the following is true or false:\nThe mean of a set of numbers is $x$. When $-3$ is added to each number to form a new set of numbers, the mean of the new set of numbers is $x - 3$.",
       "True", options=["True", "False"], correct=1, answer_page=276)
cb.add(K, N, 5, 269, "Chapter Quiz Q5", "single_choice",
       "The mean of $\\{2, 3, 5, x, x\\}$ is 6. The median of $\\{2, 3, 5, x, x, x\\}$ is",
       "C", options=["5.", "6.", "7.5.", "10."], correct=3, answer_page=276)
cb.add(K, N, 6, 269, "Chapter Quiz Q6", "single_choice",
       "The table shows the weights (in kg) of some children.\n\n"
       "| Weight (kg) | 31 – 35 | 36 – 40 | 41 – 45 | 46 – 50 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 4 | 19 | 12 | 5 |\n\n"
       "Which of the following are true?\n"
       "I. The mean is 40.25 kg.\n"
       "II. The median lies between 35.5 kg and 40.5 kg.\n"
       "III. The modal class is 36 kg – 40 kg.",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4, answer_page=276)
cb.add(K, N, 7, 269, "Chapter Quiz Q7", "single_choice",
       "The marks that Ann obtains in a test and an examination are 56 and $x$ respectively. The weights of the test and the examination are 20% and 80% respectively. If Ann's weighted mean mark is 64, then $x =$",
       "A", options=["66.", "72.", "88.", "96."], correct=1, answer_page=276)
cb.add(K, N, 8, 269, "Chapter Quiz Q8", "single_choice",
       "If the mode of $\\{w, x, y, z\\}$ is $-6$, then the mode of $\\{-2z, -2y, -2x, -2w\\}$ is",
       "C", options=["3.", "$-3$.", "12.", "$-12$."], correct=3, answer_page=276)
cb.add(K, N, 9, 270, "Chapter Quiz Q9", "short_answer",
       "The table shows the weights (in kg) of some cats.\n\n"
       "| Weight (kg) | 1.1 – 2.0 | 2.1 – 3.0 | 3.1 – 4.0 | 4.1 – 5.0 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 2 | 10 | 5 | 3 |\n\n"
       "(a) Find the mean weight of these cats.\n"
       "(b) Find the modal class(es) of the weights of these cats.",
       "(a) 3 kg  (b) 2.1 kg – 3.0 kg", answer_page=276)
cb.add(K, N, 10, 270, "Chapter Quiz Q10", "short_answer",
       "The table shows Tom's mark in a test and an examination.\n\n"
       "| | Test | Examination |\n"
       "| :---: | :---: | :---: |\n"
       "| Mark | 56 | 72 |\n"
       "| Weight | 20% | 80% |\n\n"
       "Find Tom's weighted mean mark.",
       "68.8", answer_page=276)
cb.add(K, N, 11, 270, "Chapter Quiz Q11", "short_answer",
       "The median of the set of numbers $\\{a, a + 6, 8, 16, 25, 25\\}$ is 20.\n"
       "(a) Find the value of $a$.\n"
       "(b) Find the mean of the set of numbers.\n"
       "(c) Which measure(s) of central tendency is/are appropriate to represent the set of numbers? Explain your answer.",
       "(a) 17  (b) 19  (c) Mean and median", answer_page=276)
cb.add(K, N, 12, 270, "Chapter Quiz Q12", "short_answer",
       "The following data show the prices (in \\$) of 8 watches.\n"
       "$128\\quad 128\\quad 138\\quad 146\\quad 148\\quad 150\\quad 152\\quad 298$\n"
       "(a) Find the mean, the median and the mode(s) of the prices of these watches.\n"
       "(b) A salesman claims that '\\$128' can reflect the overall price of these watches appropriately. Which measure of central tendency does the salesman refer to? Do you agree with his/her claim? Explain your answer.",
       "(a) Mean = \\$161, median = \\$147, mode = \\$128  (b) Mode, no", answer_page=276)

# ==================== 11.15 Revision Exercise 11 (1 - 39) ====================
N = "11.15 Revision Exercise 11"
K = "rev11"
cb.add(K, N, 1, 270, "Rev 11 Q1", "short_answer",
       "Find the mean, the median and the mode(s) of each of the following sets of numbers.\n"
       "(a) $\\{1, 2, 3, 3, 4, 5, 6, 6\\}$\n"
       "(b) $\\{0.1, 1.3, 0.2, -0.5, 1.2\\}$\n"
       "(c) $\\{x, x, x, x + 1, x + 1, x + 2, x + 4\\}$",
       "(a) Mean = 3.75, median = 3.5, modes = 3 and 6  "
       "(b) Mean = 0.46, median = 0.2, no mode  "
       "(c) Mean = $x + 1$, median = $x + 0.5$, mode = $x$",
       answer_page=276)
cb.add(K, N, 2, 270, "Rev 11 Q2", "short_answer",
       "The volumes of each small bottle and each large bottle of drink are 280 mL and 500 mL respectively. Find the mean volume of 5 small bottles and 3 large bottles of drink.",
       "362.5 mL", answer_page=276)
cb.add(K, N, 3, 270, "Rev 11 Q3", "short_answer",
       "The mean of the set of numbers $\\{a, a, a + 1, a + 3, a + 6\\}$ is 9.\n"
       "(a) Find the value of $a$.\n"
       "(b) Find the median and the mode(s) of the set of numbers.",
       "(a) 7  (b) Median = 8, mode = 7", answer_page=276)
cb.add(K, N, 4, 270, "Rev 11 Q4", "short_answer",
       "The table shows the numbers of air-conditioners installed in some flats.\n\n"
       "| Number of air-conditioners | 1 | 2 | 3 | 4 | 5 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 7 | 22 | $k$ | 10 | 1 |\n\n"
       "Suppose that the median number of air-conditioners is 2.5.\n"
       "(a) Find the value of $k$.\n"
       "(b) Find the mode(s) of the numbers of air-conditioners.",
       "(a) 18  (b) 2", answer_page=276)
cb.add(K, N, 5, 270, "Rev 11 Q5", "short_answer",
       "The table shows the amounts (in \\$) of red packet money received by some children during a Lunar New Year.\n\n"
       "| Amount (\\$) | 200 – 390 | 400 – 590 | 600 – 790 | 800 – 990 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 8 | 19 | 19 | 4 |\n\n"
       "(a) Find the mean amount of red packet money received by these children.\n"
       "(b) Find the modal class(es) of the amounts of red packet money received by these children.",
       "(a) \\$571  (b) \\$400 – \\$590 and \\$600 – \\$790", answer_page=276)
cb.add(K, N, 6, 270, "Rev 11 Q6", "short_answer",
       "The cumulative frequency curve shows the distribution of the lifetimes (in hours) of some light bulbs. Find the median lifetime of these light bulbs.",
       "228 hours", figure="fig_rev11_6.png", answer_page=276)
cb.add(K, N, 7, 271, "Rev 11 Q7", "short_answer",
       "Consider the set of numbers $\\{21, 24, 24, 27, 28, 80\\}$.\n"
       "(a) Find the mean, the median and the mode(s) of the set of numbers.\n"
       "(b) Which measure(s) of central tendency is/are appropriate to represent the set of numbers? Explain your answer.",
       "(a) Mean = 34, median = 25.5, mode = 24  (b) Median and mode", answer_page=276)
cb.add(K, N, 8, 271, "Rev 11 Q8", "short_answer",
       "The table shows the numbers of movies watched by some people in a month.\n\n"
       "| Number of movies | 0 | 1 | 2 | 3 | 4 or more |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 3 | 15 | 20 | 8 | 4 |\n\n"
       "Which measure(s) of central tendency is/are appropriate to represent the numbers of movies? Explain your answer.",
       "Median and mode", answer_page=276)
cb.add(K, N, 9, 271, "Rev 11 Q9", "short_answer",
       "The following data show the increases in the wages (in \\$) of some workers in a company after taking a certificate course.\n"
       "$520\\quad 800\\quad 650\\quad 1200\\quad 400\\quad 750$\n"
       "$850\\quad 550\\quad 880\\quad 480\\quad 720\\quad 1200$\n"
       "(a) Find the mean, the median and the mode(s) of the increases in the wages of these workers.\n"
       "(b) The manager of the company claims that '\\$1200' can reflect the overall increase in the wages of these workers appropriately. Which measure of central tendency does the manager refer to? Do you agree with his/her claim? Explain your answer.",
       "(a) Mean = \\$750, median = \\$735, mode = \\$1200  (b) Mode, no", answer_page=276)
cb.add(K, N, 10, 271, "Rev 11 Q10", "short_answer",
       "The mean of a set of numbers $\\{x_1, x_2, x_3, \\dots, x_n\\}$ is 10, where $x_1 < x_2 < x_3 < \\dots < x_n$.\n"
       "(a) Find the mean of $\\{\\frac{x_1}{2}, \\frac{x_2}{2}, \\frac{x_3}{2}, \\dots, \\frac{x_n}{2}\\}$.\n"
       "(b) Find the mean of $\\{x_1 - 5, x_2 - 5, x_3 - 5, \\dots, x_n - 5\\}$.\n"
       "(c) Are the two sets of numbers in (a) and (b) the same?",
       "(a) 5  (b) 5  (c) No", answer_page=276)
cb.add(K, N, 11, 271, "Rev 11 Q11", "short_answer",
       "The mean age and the median age of the waiters of a restaurant are 29 and 30 respectively. Find the mean age and the median age of these waiters after 2 years.",
       "Mean = 31, median = 32", answer_page=276)
cb.add(K, N, 12, 271, "Rev 11 Q12", "short_answer",
       "The table shows Karen's examination results in a subject.\n\n"
       "| | Paper I | Paper II | Paper III |\n"
       "| :---: | :---: | :---: | :---: |\n"
       "| Mark | 68 | 70 | 80 |\n"
       "| Weight | 5 | 4 | 1 |\n\n"
       "Find Karen's weighted mean mark.",
       "70", answer_page=276)
cb.add(K, N, 13, 271, "Rev 11 Q13", "short_answer",
       "Let $a, b$ and $c$ be the mean, the median and the mode of a set of numbers $\\{x, x, x, 2x, 6x, 7x\\}$, where $x > 0$. Arrange $a, b$ and $c$ in ascending order using the symbol '$<$'.",
       "$c < b < a$", answer_page=276)
cb.add(K, N, 14, 271, "Rev 11 Q14", "short_answer",
       "Consider the following positive integers:\n"
       "$3\\quad 5\\quad 5\\quad 7\\quad 8\\quad 9\\quad 9\\quad x\\quad y$\n"
       "It is given that the median of the above positive integers is 6.\n"
       "(a) Suppose that $x \\le y$. Write down the value of $y$.\n"
       "(b) If the above positive integers have only one mode, find the mean.",
       "(a) 6  (b) $6\\frac{1}{3}$", answer_page=276)
cb.add(K, N, 15, 271, "Rev 11 Q15", "short_answer",
       "The mean height of 12 girls and 8 boys is 168 cm. If the mean height of the girls is 163 cm, by how much is the mean height of the boys larger than the mean height of the girls?",
       "12.5 cm", answer_page=276)
cb.add(K, N, 16, 271, "Rev 11 Q16", "short_answer",
       "The following data show the weights (in kg) of the members in a fitness course.\n"
       "$58\\quad 58\\quad 63\\quad 64\\quad 65\\quad 65\\quad 65\\quad 72\\quad 75$\n"
       "Suppose that two members withdraw from the course such that the mode of the weights of the members in the course decreases by 7 kg.\n"
       "(a) Find the decrease in the median weight of the members in the course.\n"
       "(b) Someone claims that the mean weight of the members remains unchanged. Do you agree? Explain your answer.",
       "(a) 1 kg  (b) Yes", answer_page=276)
cb.add(K, N, 17, 271, "Rev 11 Q17", "short_answer",
       "The table shows the numbers of passengers in some taxis.\n\n"
       "| Number of passengers | 1 | 2 | 3 | 4 | 5 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 5 | $k$ | 3 | 7 | 6 |\n\n"
       "Suppose that the mean number of passengers is 3.2.\n"
       "(a) Find the value of $k$.\n"
       "(b) Find the median and the mode(s) of the numbers of passengers.",
       "(a) 4  (b) Median = 4, mode = 4", answer_page=276)
cb.add(K, N, 18, 271, "Rev 11 Q18", "short_answer",
       "The table shows the numbers of working hours of the staff members in a company.\n\n"
       "| Number of working hours | 8 | 9 | 10 | 11 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | $h$ | 14 | 18 | $k$ |\n\n"
       "It is given that $h$ and $k$ are positive integers. If the mode of the numbers of working hours is 10,\n"
       "(a) write down all possible medians of the numbers of working hours,\n"
       "(b) find the least possible mean of the numbers of working hours.",
       "(a) 9, 9.5, 10  (b) 9.06", answer_page=276)
cb.add(K, N, 19, 272, "Rev 11 Q19", "short_answer",
       "The cumulative frequency polygon shows the distribution of the English test scores (in marks) of 40 students.\n"
       "(a) Find the median test score of these students.\n"
       "(b) The class width of each class interval is 10 marks. Find the mean test score of these students.",
       "(a) 70.5 marks  (b) 69.25 marks", figure="fig_rev11_19.png", answer_page=276)
cb.add(K, N, 20, 272, "Rev 11 Q20", "short_answer",
       "The table shows the numbers of children in all households in a housing estate.\n\n"
       "| Number of children | 0 | 1 | 2 | 3 | 4 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Number of households | 59 | 157 | 165 | 34 | 5 |\n\n"
       "(a) Find the mean, the median and the mode(s) of the numbers of children in these households.\n"
       "(b) Suppose that the housing estate distributes the same number of gifts to all households. But the gifts are for children. Among all households with at least one child, if all of its children can receive the gifts, then the household will be *happy*. To make at least half of the households to be *happy*, the property manager claims that the number of gifts for each household should be at least equal to the median found in (a). Do you agree? Explain your answer.",
       "(a) Mean = 1.45, median = 1, mode = 2  (b) No", answer_page=276)
cb.add(K, N, 21, 272, "Rev 11 Q21", "short_answer",
       "The table shows the percentage increases in the fares of 4 minibus routes.\n\n"
       "| Minibus route | A | B | C | D |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Percentage increase | 1% | 4% | 2% | 8% |\n\n"
       "(a) Find the mean of these 4 percentage increases.\n"
       "(b) Suppose that the original fares of the four routes are the same and the ratio of the numbers of passengers of the four routes is $1 : 3 : 2 : 4$. The manager of the minibus company claims that the percentage increase in the total income of the four routes is less than 4%. Is the claim misleading? Explain your answer.",
       "(a) 3.75%  (b) Yes", answer_page=276)
cb.add(K, N, 22, 272, "Rev 11 Q22", "short_answer",
       "Mr. Lee has 5 bank accounts. The mean balance in these accounts is \\$680 000. Today, after he withdraws \\$4000 from each of these accounts, the remaining balances of these accounts are positive. The remaining balances in these accounts will receive simple interest after 1 year at an interest rate of 1.2% p.a. Find the mean balance in these accounts after 1 year.",
       "\\$684 112", answer_page=276)
cb.add(K, N, 23, 272, "Rev 11 Q23", "short_answer",
       "The table shows Peter's Chinese examination results. The total weight is 100%.\n\n"
       "| Paper | I | II | III | IV |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Mark | 70 | 74 | 57 | 62 |\n"
       "| Weight | 25% | 20% | ? | ? |\n\n"
       "If Peter's weighted mean mark is 64.9, find the weight of Paper III.",
       "30%", answer_page=276)
cb.add(K, N, 24, 272, "Rev 11 Q24", "short_answer",
       "The median and the mode of five positive integers $a, b, c, d$ and $e$ are 8 and 6 respectively, where $a \\le b \\le c \\le d \\le e$.\n"
       "(a) Find the minimum possible mean of the above positive integers.\n"
       "(b) If the mean of the above positive integers is 9, find all possible values of $d$ and $e$.",
       "(a) 7.8  (b) $(d, e) = (12, 13), (11, 14), (10, 15), (9, 16)$", answer_page=276)
cb.add(K, N, 25, 272, "Rev 11 Q25", "short_answer",
       "The table shows the numbers of private cars that some families have.\n\n"
       "| Number of private cars | 0 | 1 | 2 | 3 | 4 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Frequency | 6 | $a$ | 8 | $b$ | 1 |\n\n"
       "It is given that the mean and the median numbers of private cars that these families have are both 1.5.\n"
       "(a) Find the values of $a$ and $b$.\n"
       "(b) Find the mode(s) of the numbers of private cars that these families have.",
       "(a) $a = 7, b = 4$  (b) 2", answer_page=276)
cb.add(K, N, 26, 272, "Rev 11 Q26", "single_choice",
       "The mean of the set of numbers $\\{0, x, 2x, x, -x\\}$ is",
       "A", options=["$0.6x$.", "$0.75x$.", "$0.8x$.", "$x$."], correct=1, answer_page=276)
cb.add(K, N, 27, 272, "Rev 11 Q27", "single_choice",
       "The following data show the weights (in kg) of 7 students.\n"
       "$40\\quad 45\\quad 50\\quad 40\\quad 45\\quad 55\\quad 60$\n"
       "Which of the following is correct?",
       "B",
       options=["The median is 40 kg.", "The median is 45 kg.", "The mode is 40 kg only.", "The mode is 45 kg only."],
       correct=2, answer_page=276)
cb.add(K, N, 28, 272, "Rev 11 Q28", "single_choice",
       "If the mean of the six numbers $1, 3, 4, 6, k$ and $k$ is 4, then",
       "D",
       options=["the median is 4.", "the median is 5.", "the mode is 4.", "the mode is 5."],
       correct=4, answer_page=276)
cb.add(K, N, 29, 272, "Rev 11 Q29", "single_choice",
       "Let $m$ and $n$ be positive integers. If the mean and the median of the seven integers $10, 2, 3, 4, 5, m$ and $n$ are 6 and 5 respectively, which of the following CANNOT be the mode of these integers?",
       "A", options=["2", "5", "9", "10"], correct=1, answer_page=276)
cb.add(K, N, 30, 273, "Rev 11 Q30", "single_choice",
       "The cumulative frequency polygon below shows the distribution of the lengths (in cm) of some wires.\nThe median length of these wires is",
       "C",
       options=["6.55 cm.", "6.7 cm.", "6.85 cm.", "7 cm."],
       correct=3, figure="fig_rev11_30.png", answer_page=276)
cb.add(K, N, 31, 273, "Rev 11 Q31", "single_choice",
       "The cumulative frequency polygon below shows the distribution of the lengths (in cm) of some wires.\nIf the 1st class interval is 4.6 cm – 5.5 cm, the modal class(es) of the lengths of these wires is/are",
       "C",
       options=["4.6 cm – 5.5 cm.", "4.6 cm – 5.5 cm and 7.6 cm – 8.5 cm.", "6.6 cm – 7.5 cm.", "7.6 cm – 8.5 cm."],
       correct=3, figure="fig_rev11_30.png", answer_page=276)
cb.add(K, N, 32, 273, "Rev 11 Q32", "single_choice",
       "Consider the following data:\n"
       "$12, 20, 18, 20, 16, 29, p, q, r$\n"
       "If the mean and the mode of the above data are 19 and 16 respectively, then the median of the above data is",
       "B", options=["16.", "18.", "19.", "24."], correct=2, answer_page=276)
cb.add(K, N, 33, 273, "Rev 11 Q33", "single_choice",
       "The following data show the amounts (in \\$) of red packet money that Susan received.\n"
       "$20\\quad 10\\quad 50\\quad 20\\quad 20\\quad 10\\quad 500$\n"
       "Susan finds that the mean amount is \\$90. She claims: 'I received at least \\$90 from half of these red packets.' Which of the following best explains why the claim is misleading?",
       "D",
       options=[
           "The mode is not equal to the mean.",
           "The amounts were not arranged in order.",
           "Susan did not find the correct mean.",
           "The extreme amount \\$500 greatly affected the mean.",
       ],
       correct=4, answer_page=276)
cb.add(K, N, 34, 273, "Rev 11 Q34", "single_choice",
       "The mean of a set of numbers is $k$. When 3 is added to each number of the set and each resulting number is multiplied by 4 to form a new set of numbers, the mean of the new set of numbers is",
       "D", options=["$3k + 4$.", "$4k + 3$.", "$3(k + 4)$.", "$4(k + 3)$."], correct=4, answer_page=276)
cb.add(K, N, 35, 273, "Rev 11 Q35", "single_choice",
       "The table shows Raymond's assessment results.\n\n"
       "| | Mark | Weight |\n"
       "| :---: | :---: | :---: |\n"
       "| Homework | 95 | 1 |\n"
       "| Quiz | 90 | 1 |\n"
       "| Test | 75 | $x$ |\n"
       "| Examination | 80 | 6 |\n\n"
       "If Raymond's weighted mean mark is 81.5, $x =$",
       "B", options=["1.", "2.", "3.", "4."], correct=2, answer_page=276)
cb.add(K, N, 36, 273, "Rev 11 Q36", "short_answer",
       "The table shows the distribution of the numbers of rubbers that some students have.\n\n"
       "| Number of rubbers | 0 | 1 | 2 | 3 |\n"
       "| :---: | :---: | :---: | :---: | :---: |\n"
       "| Number of students | 4 | 19 | 10 | 7 |\n\n"
       "Find the mean, the median and the mode of the above distribution.\n"
       "(Refer to HKDSE 2014 Paper 1 Q4)",
       "Mean = 1.5, median = 1, mode = 1", answer_page=276)
cb.add(K, N, 37, 273, "Rev 11 Q37", "short_answer",
       "The stem-and-leaf diagram shows the distribution of the heights (in cm) of the students in a basketball club.\n"
       "(a) Find the mean and the median of the above distribution.\n"
       "(b) One more student now joins the club. It is found that the mean of the distribution is increased by 1 cm. Find the height of this student.\n"
       "(Refer to HKDSE 2015 Paper 1 Q12)",
       "(a) Mean = 175 cm, median = 175 cm  (b) 188 cm", figure="fig_rev11_37.png", answer_page=276)
cb.add(K, N, 38, 273, "Rev 11 Q38", "single_choice",
       "The mean of the numbers of pages of 12 books is 272. If the mean of the numbers of pages of 8 of these 12 books is 256, then the mean of the numbers of pages of the remaining 4 books is\n"
       "(Refer to HKDSE 2018 Paper 2 Q29)",
       "D", options=["280.", "288.", "296.", "304."], correct=4, answer_page=276)
cb.add(K, N, 39, 273, "Rev 11 Q39", "single_choice",
       "Let $a, b$ and $c$ be the mean, the median and the mode of the set of numbers $\\{x, x, x, x, x + 1, x + 1, x + 5\\}$ respectively. Which of the following must be true?\n"
       "I. $a > b$\n"
       "II. $b > c$\n"
       "III. $a > c$\n"
       "(Refer to HKCEE 2010 Paper 2 Q34)",
       "C",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=3, answer_page=276)

# ==================== 11.16 Skill-up Zone (1 - 5) ====================
N = "11.16 Skill-up Zone"
K = "skill_up_zone"
cb.add(K, N, 1, 274, "Skill-up Zone Q1", "short_answer",
       "The pie chart on the right shows the distribution of the numbers of watches that some students have.\n"
       "(a) Write down the mode of the distribution.\n"
       "(b) Find the mean of the distribution.\n"
       "(Refer to HKDSE 2019 Paper 1 Q8)",
       "(a) 1  (b) 1.05", figure="fig_su_1.png", answer_page=276)
cb.add(K, N, 2, 274, "Skill-up Zone Q2", "single_choice",
       "If the mean and the mode of the seven numbers $11, 5, 5, 9, p, q$ and $r$ are 8 and 9 respectively, the median of these seven numbers is\n"
       "(Refer to HKDSE 2013 Paper 2 Q27)",
       "D", options=["6.5.", "8.", "8.5.", "9."], correct=4, answer_page=276)
cb.add(K, N, 3, 274, "Skill-up Zone Q3", "short_answer",
       "The table shows the ages of some children.\n\n"
       "| Age | 6 | 7 | 8 | 9 | 10 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Number of children | 11 | 12 | 15 | 4 | $k$ |\n\n"
       "It is given that $k$ is a positive integer. If the median age of these children is 8, write down\n"
       "(a) the least possible value of $k$,\n"
       "(b) the greatest possible value of $k$.\n"
       "(Refer to HKDSE 2018 Paper 1 Q11)",
       "(a) 5  (b) 33", answer_page=276)
cb.add(K, N, 4, 274, "Skill-up Zone Q4", "single_choice",
       "Consider the following positive integers:\n"
       "$1\\quad 4\\quad 5\\quad 7\\quad 8\\quad m\\quad n$\n"
       "Let $a$ and $b$ be the median and the mode of the above positive integers respectively. If the mean of the above positive integers is 5, which of the following must be true?\n"
       "I. $m + n = 10$\n"
       "II. $a = 5$\n"
       "III. $b = 5$\n"
       "(Refer to HKDSE 2017 Paper 2 Q30)",
       "C",
       options=["I only", "III only", "I and II only", "II and III only"],
       correct=3, answer_page=276)
cb.add(K, N, 5, 274, "Skill-up Zone Q5", "single_choice",
       "Consider the following integers:\n"
       "$2\\quad 2\\quad 4\\quad 5\\quad 8\\quad 8\\quad 8\\quad 9\\quad m$\n"
       "Let $a, b$ and $c$ be the mean, the median and the mode of the above integers respectively. If $5 \\le m \\le 8$, which of the following must be true?\n"
       "I. $a < b$\n"
       "II. $a < c$\n"
       "III. $b < c$\n"
       "(Refer to HKDSE 2015 Paper 2 Q30)",
       "B",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=2, answer_page=276)

# ==================== 11.17 Investigation Task (1 - 3) ====================
N = "11.17 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 275, "Investigation Task Q1", "short_answer",
       "Mathematically, the $n$-day simple moving average (SMA) of the closing prices of a stock on a certain day is given by:\n"
       "$n\\text{-day SMA} = \\frac{\\text{Sum of closing prices on the lastest } n \\text{ days}}{n}$\n"
       "For $n = 10$, it becomes ____-day simple moving average.",
       "10", answer_page=276)
cb.add(K, N, 2, 275, "Investigation Task Q2", "short_answer",
       "The table shows the closing prices of a certain stock from day 1 to day 15.\n\n"
       "| Day | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |\n"
       "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n"
       "| Closing price | \\$11 | \\$10 | \\$8 | \\$8.5 | \\$9 | \\$10 | \\$13 | \\$11 | \\$12 | \\$11.5 | \\$9 | \\$12 | \\$8 | \\$9.5 | \\$9 |\n\n"
       "Complete the following 10-day SMA table and plot the data on the graph.\n\n"
       "| Day | 10-day SMA |\n"
       "| :---: | :---: |\n"
       "| 10 | \\$10.4 |\n"
       "| 11 | \\$10.2 |\n"
       "| 12 | \\$10.4 |\n"
       "| 13 | |\n"
       "| 14 | |\n"
       "| 15 | |",
       "Day 10: \\$10.4; Day 11: \\$10.2; Day 12: \\$10.4; Day 13: \\$10.4; Day 14: \\$10.5; Day 15: \\$10.5",
       figure="fig_it_2.png", answer_page=276)
cb.add(K, N, 3, 275, "Investigation Task Q3", "short_answer",
       "Although the closing prices of the stock is *fluctuating / stable*, the 10-day SMA of the closing prices is relatively *fluctuating / stable*, which reflects the trend of the prices clearly. Using a simple moving average in analysis can quickly identify whether a stock is in an uptrend or a downtrend.",
       "fluctuating, stable", answer_page=276)

if __name__ == "__main__":
    cb.save("3B Ch11 Measures of Central Tendency", update_manifest=False)
