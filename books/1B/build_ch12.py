import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import make_verification_sheets, set_source
from crop_figure_clean import crop_figure_clean
from weixue_builder import ChapterBuilder

PDF_PATH = r"D:\work\agent\录题\docs\教图 创新数学【教材 英文版】\教图 创新数学【教材 英文版】 1B.pdf"
PAGES_3X = r"D:\work\agent\录题\workspaces\1B\pages_3x"
set_source(PDF_PATH, PAGES_3X)

FIG_DIR = r"D:\work\agent\录题\workspaces\1B\ch12\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# (qid, physical page, [x1,y1,x2,y2] in 0..1000, filename, description, pad)
CROP_SPECS = [
    ("ch12_rq_01", 287, [680, 550, 920, 810], "rq01.png", "Review Quiz 1 blood types pie chart", 16),
    ("ch12_rq_02", 288, [715, 95, 945, 480], "rq02.png", "Review Quiz 2 favourite activities pie chart", 16),

    ("ch12_ex120_01", 289, [110, 175, 660, 245], "ex120_q01.png", "Ex 12.0 Q1 favourite sports table", 14),
    ("ch12_ex120_02", 289, [110, 310, 835, 390], "ex120_q02.png", "Ex 12.0 Q2 colour data and table", 14),
    ("ch12_ex120_03", 289, [670, 420, 915, 585], "ex120_q03.png", "Ex 12.0 Q3 favourite pets bar chart", 14),
    ("ch12_ex120_04", 289, [655, 600, 915, 755], "ex120_q04.png", "Ex 12.0 Q4 boutique income line graph", 14),
    ("ch12_ex120_05", 289, [670, 790, 915, 980], "ex120_q05.png", "Ex 12.0 Q5 residential districts pie chart", 14),
    ("ch12_ex120_06", 290, [595, 95, 940, 290], "ex120_q06.png", "Ex 12.0 Q6 compound bar chart heights", 14),
    ("ch12_ex120_07", 290, [700, 315, 940, 490], "ex120_q07.png", "Ex 12.0 Q7 workers in two factories", 14),
    ("ch12_ex120_08", 290, [725, 545, 930, 720], "ex120_q08.png", "Ex 12.0 Q8 family income pie chart", 14),

    ("ch12_cw_01", 293, [685, 255, 915, 455], "cw12_1.png", "Classwork 12.1 books read data", 14),
    ("ch12_cw_02", 294, [710, 95, 935, 255], "cw12_2.png", "Classwork 12.2 ages of retired people", 14),
    ("ch12_cw_03", 303, [700, 200, 895, 325], "cw12_3.png", "Classwork 12.3 passengers stem-and-leaf", 14),
    ("ch12_cw_04", 303, [700, 610, 900, 720], "cw12_4.png", "Classwork 12.4 daily incomes stem-and-leaf", 14),
    ("ch12_cw_05", 305, [680, 265, 915, 400], "cw12_5.png", "Classwork 12.5 back-to-back stem-and-leaf", 14),
    ("ch12_cw_06", 312, [720, 485, 910, 570], "cw12_6.png", "Classwork 12.6 time frequency table", 14),
    ("ch12_cw_07", 314, [680, 155, 925, 435], "cw12_7.png", "Classwork 12.7 incomplete table and grid", 14),
    ("ch12_cw_08", 316, [670, 165, 915, 280], "cw12_8.png", "Classwork 12.8 average temperatures histogram", 14),
    ("ch12_cw_09", 324, [670, 300, 930, 450], "cw12_9.png", "Classwork 12.9 GMV and daily orders chart", 14),
    ("ch12_cw_10", 325, [635, 240, 900, 395], "cw12_10.png", "Classwork 12.10 IQ and heights chart", 14),

    ("ch12_cc_02", 301, [650, 795, 895, 895], "cc2.png", "Concept Check 2 stem-and-leaf diagram", 14),
    ("ch12_cc_03a", 302, [100, 700, 915, 800], "cc3_q1.png", "Concept Check 3 Q1 vehicles data", 14),
    ("ch12_cc_03b", 302, [100, 815, 915, 930], "cc3_q2.png", "Concept Check 3 Q2 sit-ups data", 14),
    ("ch12_cc_04", 304, [150, 585, 675, 875], "cc4.png", "Concept Check 4 cooking classes data", 14),
    ("ch12_cc_05", 312, [130, 220, 680, 340], "cc5_q3.png", "Concept Check 5 Q3 weight table", 14),
    ("ch12_cc_06", 313, [110, 800, 900, 935], "cc6.png", "Concept Check 6 table and blank histogram", 14),
    ("ch12_cc_07", 323, [105, 140, 660, 460], "cc7.png", "Concept Check 7 orders table and blank chart", 14),

    ("ch12_c1_01", 296, [145, 125, 600, 350], "c1_q1.png", "Consolidation 1 Q1 UV index data", 14),
    ("ch12_c1_02", 296, [145, 410, 600, 625], "c1_q2.png", "Consolidation 1 Q2 test scores data", 14),
    ("ch12_c2_01", 306, [150, 145, 600, 235], "c2_q1.png", "Consolidation 2 Q1 incorrect answers data", 14),
    ("ch12_c2_02", 306, [700, 270, 950, 360], "c2_q2.png", "Consolidation 2 Q2 blank stem-and-leaf", 14),
    ("ch12_c2_04", 306, [200, 510, 600, 600], "c2_q4.png", "Consolidation 2 Q4 sleep hours stem-and-leaf", 14),
    ("ch12_c2_05", 306, [155, 770, 660, 870], "c2_q5.png", "Consolidation 2 Q5 wages back-to-back diagram", 14),
    ("ch12_c3_01", 317, [95, 145, 915, 320], "c3_q1.png", "Consolidation 3 Q1 time table and histogram", 14),
    ("ch12_c3_02", 317, [330, 395, 690, 525], "c3_q2.png", "Consolidation 3 Q2 teenagers heights histogram", 14),
    ("ch12_c3_03", 317, [95, 725, 600, 815], "c3_q3.png", "Consolidation 3 Q3 dog weights table", 14),
    ("ch12_c4_01", 326, [315, 190, 690, 345], "c4_q1.png", "Consolidation 4 Q1 temperature and rainfall chart", 14),
    ("ch12_c4_02", 326, [255, 535, 735, 725], "c4_q2.png", "Consolidation 4 Q2 fish production chart", 14),

    ("ch12_ex121_04", 297, [110, 500, 535, 610], "ex121_q04.png", "Ex 12.1 Q4 book types table", 14),
    ("ch12_ex121_05", 297, [110, 670, 885, 775], "ex121_q05.png", "Ex 12.1 Q5 toys data and table", 14),
    ("ch12_ex121_06", 297, [110, 810, 690, 910], "ex121_q06.png", "Ex 12.1 Q6 fruits data", 14),
    ("ch12_ex121_07", 298, [150, 90, 660, 135], "ex121_q07.png", "Ex 12.1 Q7 late students data", 14),
    ("ch12_ex121_08", 298, [150, 205, 660, 265], "ex121_q08.png", "Ex 12.1 Q8 books borrowed data", 14),
    ("ch12_ex121_09", 298, [150, 340, 660, 395], "ex121_q09.png", "Ex 12.1 Q9 football team ages data", 14),
    ("ch12_ex121_10", 298, [150, 465, 660, 515], "ex121_q10.png", "Ex 12.1 Q10 Chinese exam scores", 14),
    ("ch12_ex121_11", 298, [150, 565, 660, 660], "ex121_q11.png", "Ex 12.1 Q11 words typed data", 14),
    ("ch12_ex121_12", 298, [150, 710, 600, 900], "ex121_q12.png", "Ex 12.1 Q12 pocket money data and table", 14),
    ("ch12_ex121_13", 299, [145, 110, 560, 175], "ex121_q13.png", "Ex 12.1 Q13 options data", 14),
    ("ch12_ex121_14", 299, [135, 280, 860, 360], "ex121_q14.png", "Ex 12.1 Q14 two stores computer sales", 14),
    ("ch12_ex121_15", 299, [145, 450, 770, 515], "ex121_q15.png", "Ex 12.1 Q15 two districts children data", 14),
    ("ch12_ex121_16", 299, [145, 575, 600, 640], "ex121_q16.png", "Ex 12.1 Q16 bus drivers ages data", 14),
    ("ch12_ex121_17", 299, [145, 765, 650, 830], "ex121_q17.png", "Ex 12.1 Q17 transportation expenses data", 14),
    ("ch12_ex121_18", 300, [145, 90, 820, 310], "ex121_q18.png", "Ex 12.1 Q18 test scores and tables", 14),
    ("ch12_ex121_19", 300, [145, 350, 640, 405], "ex121_q19.png", "Ex 12.1 Q19 students weights data", 14),
    ("ch12_ex121_20", 300, [270, 560, 735, 720], "ex121_q20.png", "Ex 12.1 Q20 shooting target results", 14),

    ("ch12_ex122_01a", 307, [125, 175, 400, 255], "ex122_q01a.png", "Ex 12.2 Q1(a) stem-and-leaf", 12),
    ("ch12_ex122_01b", 307, [520, 175, 850, 255], "ex122_q01b.png", "Ex 12.2 Q1(b) stem-and-leaf", 12),
    ("ch12_ex122_02a", 307, [125, 310, 400, 370], "ex122_q02a.png", "Ex 12.2 Q2(a) stem-and-leaf", 12),
    ("ch12_ex122_02b", 307, [520, 310, 850, 370], "ex122_q02b.png", "Ex 12.2 Q2(b) stem-and-leaf", 12),
    ("ch12_ex122_03", 307, [145, 425, 550, 630], "ex122_q03.png", "Ex 12.2 Q3 club members ages", 14),
    ("ch12_ex122_04", 307, [145, 660, 650, 720], "ex122_q04.png", "Ex 12.2 Q4 pocket money data", 14),
    ("ch12_ex122_05", 307, [290, 775, 690, 885], "ex122_q05.png", "Ex 12.2 Q5 weights stem-and-leaf", 14),
    ("ch12_ex122_06", 308, [285, 110, 670, 230], "ex122_q06.png", "Ex 12.2 Q6 gift prices stem-and-leaf", 14),
    ("ch12_ex122_07", 308, [280, 360, 665, 460], "ex122_q07.png", "Ex 12.2 Q7 heights stem-and-leaf", 14),
    ("ch12_ex122_08", 308, [510, 565, 800, 680], "ex122_q08.png", "Ex 12.2 Q8 sit-up times stem-and-leaf", 14),
    ("ch12_ex122_09", 308, [235, 770, 810, 860], "ex122_q09.png", "Ex 12.2 Q9 back-to-back scores", 14),
    ("ch12_ex122_10", 309, [210, 120, 770, 215], "ex122_q10.png", "Ex 12.2 Q10 candidates ages back-to-back", 14),
    ("ch12_ex122_11", 309, [145, 335, 570, 400], "ex122_q11.png", "Ex 12.2 Q11 insect lengths data", 14),
    ("ch12_ex122_12", 309, [265, 565, 610, 650], "ex122_q12.png", "Ex 12.2 Q12 bottle capacities stem-and-leaf", 14),
    ("ch12_ex122_13", 310, [135, 125, 885, 265], "ex122_q13.png", "Ex 12.2 Q13 two groups of candidates", 14),
    ("ch12_ex122_14", 310, [145, 420, 775, 485], "ex122_q14.png", "Ex 12.2 Q14 basketball teams data", 14),
    ("ch12_ex122_15", 310, [255, 655, 780, 790], "ex122_q15.png", "Ex 12.2 Q15 departments back-to-back", 14),

    ("ch12_ex123_01", 318, [120, 170, 710, 260], "ex123_q01.png", "Ex 12.3 Q1 ferry speeds table", 14),
    ("ch12_ex123_02", 318, [120, 325, 710, 415], "ex123_q02.png", "Ex 12.3 Q2 temperatures table", 14),
    ("ch12_ex123_03", 318, [120, 460, 720, 500], "ex123_q03.png", "Ex 12.3 Q3 seedling heights table", 14),
    ("ch12_ex123_04", 318, [120, 635, 710, 675], "ex123_q04.png", "Ex 12.3 Q4 floor areas table", 14),
    ("ch12_ex123_05", 318, [120, 815, 660, 860], "ex123_q05.png", "Ex 12.3 Q5 waiting times table", 14),
    ("ch12_ex123_06", 319, [100, 100, 665, 150], "ex123_q06.png", "Ex 12.3 Q6 weights table", 14),
    ("ch12_ex123_07", 319, [95, 275, 375, 390], "ex123_q07.png", "Ex 12.3 Q7 marble volumes table", 14),
    ("ch12_ex123_08", 319, [95, 495, 375, 610], "ex123_q08.png", "Ex 12.3 Q8 wage table", 14),
    ("ch12_ex123_09", 319, [275, 720, 565, 875], "ex123_q09.png", "Ex 12.3 Q9 children heights histogram", 14),
    ("ch12_ex123_10", 320, [280, 115, 590, 320], "ex123_q10.png", "Ex 12.3 Q10 expenditures histogram", 14),
    ("ch12_ex123_11", 320, [145, 475, 620, 525], "ex123_q11.png", "Ex 12.3 Q11 revision time data", 14),
    ("ch12_ex123_12", 320, [275, 680, 590, 790], "ex123_q12.png", "Ex 12.3 Q12 luggage stem-and-leaf", 14),
    ("ch12_ex123_13", 321, [95, 115, 810, 235], "ex123_q13.png", "Ex 12.3 Q13 printing costs histogram and table", 14),
    ("ch12_ex123_14", 321, [275, 365, 565, 515], "ex123_q14.png", "Ex 12.3 Q14 apple weights histogram", 14),
    ("ch12_ex123_15", 321, [265, 710, 565, 870], "ex123_q15.png", "Ex 12.3 Q15 metal wire lengths histogram", 14),

    ("ch12_ex124_01", 327, [100, 190, 735, 500], "ex124_q01.png", "Ex 12.4 Q1 TV sales table and blank chart", 14),
    ("ch12_ex124_02", 327, [310, 590, 625, 780], "ex124_q02.png", "Ex 12.4 Q2 theme park combination chart", 14),
    ("ch12_ex124_03", 328, [330, 120, 660, 295], "ex124_q03.png", "Ex 12.4 Q3 transactions and products chart", 14),
    ("ch12_ex124_04", 328, [330, 500, 660, 680], "ex124_q04.png", "Ex 12.4 Q4 race time and heights chart", 14),
    ("ch12_ex124_05", 329, [240, 155, 745, 300], "ex124_q05.png", "Ex 12.4 Q5 workers and salaries chart", 14),
    ("ch12_ex124_06", 329, [280, 520, 600, 705], "ex124_q06.png", "Ex 12.4 Q6 temperatures and rainfall chart", 14),

    ("ch12_quiz_08", 330, [120, 740, 600, 950], "quiz_q08.png", "Chapter Quiz 12 Q8 pencils data and table", 14),
    ("ch12_quiz_09", 331, [560, 85, 810, 195], "quiz_q09.png", "Chapter Quiz 12 Q9 test scores stem-and-leaf", 14),
    ("ch12_quiz_10", 331, [100, 280, 690, 400], "quiz_q10.png", "Chapter Quiz 12 Q10 drivers back-to-back", 14),
    ("ch12_quiz_11", 331, [495, 570, 750, 720], "quiz_q11.png", "Chapter Quiz 12 Q11 heights histogram", 14),
    ("ch12_quiz_12", 331, [505, 770, 750, 930], "quiz_q12.png", "Chapter Quiz 12 Q12 temperature and rainfall chart", 14),

    ("ch12_rev_02", 332, [145, 330, 670, 395], "rev_q02.png", "Revision 12 Q2 spelling mistakes data", 14),
    ("ch12_rev_03", 332, [145, 470, 670, 690], "rev_q03.png", "Revision 12 Q3 IQ scores data and table", 14),
    ("ch12_rev_04", 332, [145, 720, 830, 800], "rev_q04.png", "Revision 12 Q4 plant heights data", 14),
    ("ch12_rev_05", 332, [145, 865, 670, 915], "rev_q05.png", "Revision 12 Q5 dog weights data", 14),
    ("ch12_rev_06", 333, [250, 110, 600, 205], "rev_q06.png", "Revision 12 Q6 teachers ages stem-and-leaf", 14),
    ("ch12_rev_07", 333, [120, 350, 790, 470], "rev_q07.png", "Revision 12 Q7 girls heights back-to-back", 14),
    ("ch12_rev_08", 333, [95, 620, 640, 705], "rev_q08.png", "Revision 12 Q8 fish weights table", 14),
    ("ch12_rev_09", 333, [95, 815, 415, 930], "rev_q09.png", "Revision 12 Q9 transportation fees table", 14),
    ("ch12_rev_10", 334, [305, 105, 580, 270], "rev_q10.png", "Revision 12 Q10 candidates ages histogram", 14),
    ("ch12_rev_11", 334, [555, 410, 805, 585], "rev_q11.png", "Revision 12 Q11 working hours chart", 14),
    ("ch12_rev_12", 334, [555, 630, 805, 805], "rev_q12.png", "Revision 12 Q12 retirement age chart", 14),
    ("ch12_rev_13", 335, [120, 110, 800, 340], "rev_q13.png", "Revision 12 Q13 data and two tables", 14),
    ("ch12_rev_14", 335, [245, 450, 590, 545], "rev_q14.png", "Revision 12 Q14 tortoise weights stem-and-leaf", 14),
    ("ch12_rev_15", 335, [180, 735, 710, 870], "rev_q15.png", "Revision 12 Q15 daily wages back-to-back", 14),
    ("ch12_rev_16", 336, [120, 100, 660, 150], "rev_q16.png", "Revision 12 Q16 distances table", 14),
    ("ch12_rev_17", 336, [145, 265, 650, 330], "rev_q17.png", "Revision 12 Q17 long jump data", 14),
    ("ch12_rev_18a", 336, [280, 460, 590, 615], "rev_q18a.png", "Revision 12 Q18 weights histogram", 14),
    ("ch12_rev_18b", 336, [150, 685, 530, 805], "rev_q18b.png", "Revision 12 Q18 frequency table", 14),
    ("ch12_rev_19", 337, [255, 155, 590, 345], "rev_q19.png", "Revision 12 Q19 vegetable chart", 14),
    ("ch12_rev_20", 337, [260, 515, 610, 865], "rev_q20.png", "Revision 12 Q20 pie chart and table", 14),
    ("ch12_rev_23", 338, [125, 480, 405, 600], "rev_q23.png", "Revision 12 Q23 bus fares table", 14),
    ("ch12_rev_25", 338, [480, 140, 840, 290], "rev_q25.png", "Revision 12 Q25 ages stem-and-leaf", 14),
    ("ch12_rev_26", 338, [495, 485, 735, 600], "rev_q26.png", "Revision 12 Q26 bird weights table", 14),
    ("ch12_rev_28", 339, [105, 150, 380, 360], "rev_q28.png", "Revision 12 Q28 drink volumes histogram", 14),
    ("ch12_rev_29", 339, [105, 150, 380, 360], "rev_q29.png", "Revision 12 Q29 drink volumes histogram", 14),
    ("ch12_rev_30", 339, [510, 150, 745, 340], "rev_q30.png", "Revision 12 Q30 Martin weight and height chart", 14),
    ("ch12_rev_31", 340, [295, 150, 595, 255], "rev_q31.png", "Revision 12 Q31 cardboard thickness stem-and-leaf", 14),
    ("ch12_rev_32", 340, [260, 410, 710, 845], "rev_q32.png", "Revision 12 Q32 heights stem-and-leaf and options", 14),

    ("ch12_inv_01", 341, [110, 400, 300, 555], "inv_q01.png", "Investigation Task Q1 scatter diagram", 14),
    ("ch12_inv_02", 341, [100, 675, 800, 865], "inv_q02.png", "Investigation Task Q2 table and blank grid", 14),
]

def crop_clean(pg, box, out_path, pad):
    """Deterministic exact crop with clean white margin."""
    return crop_figure_clean(pg, box, out_path, margin=pad)


crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = crop_clean(pg, box, os.path.join(FIG_DIR, fname), pad)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1B\verify_sheets\verify_ch12",
    per_sheet=6,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(12, "12 Statistical Charts (1)", "ch12", "1B",
                    "教图 创新数学【教材 英文版】 1B", PDF_PATH)

# ==================== 12.01 Review Quiz (1 - 2) ====================
N = "12.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 287, "Review Quiz", "short_answer",
       "The pie chart shows the blood types of 600 patients. Find the difference in the numbers of patients with blood types O and AB.",
       "240", figure="rq01.png")
cb.add(K, N, 2, 288, "Review Quiz", "short_answer",
       "The pie chart shows the favourite activities of some teenagers.\n(a) Find $x$.\n(b) Find the percentage of teenagers whose favourite activity is watching movies.\n(c) Someone claims that more than one-third of the teenagers like karaoke most. Do you agree? Explain your answer.",
       "(a) $30^\circ$\n(b) $40\%$\n(c) Yes", figure="rq02.png")

# ==================== 12.02 Exercise 12.0 (1 - 8) ====================
N = "12.02 Exercise 12.0"
K = "ex12_0"
ex120 = [
    (1, 289, "The following table shows the favourite sports of some children. Complete the above table.",
     "Swimming: 8 (tally $5+3$); Running: 11 (tally $5+5+1$); Cycling: 13 (tally $5+5+3$).", "ex120_q01.png"),
    (2, 289, "The following data show the favourite colours of some people. Complete the table on the right.",
     "Red: 5; Blue: 7; Grey: 4.", "ex120_q02.png"),
    (3, 289, "The bar chart shows the favourite pets of some students.\n(a) Find the total number of students.\n(b) Which kind of pets do most students like?\n(c) What fraction of students like cats?",
     "(a) 25\n(b) Dog\n(c) $\\frac{1}{5}$", "ex120_q03.png"),
    (4, 289, "The broken line graph shows the daily average income of a boutique in the past five years.\n(a) Find the daily average income of the boutique in 2016.\n(b) How many times the daily average income of the boutique in 2016 is that in 2020?\n(c) Would the daily average income of the boutique in 2021 be likely more than or less than $\\$500\\,000$?",
     "(a) $\\$300\\,000$\n(b) 2 times\n(c) More than", "ex120_q04.png"),
    (5, 289, "The pie chart shows the residential districts of 250 employees in a company.\n(a) Find the number of employees living in Kowloon.\n(b) Find the difference in the numbers of employees living in Hong Kong Island and the New Territories.",
     "(a) 150\n(b) 50", "ex120_q05.png"),
    (6, 290, "The compound bar chart shows the average heights of S.1 students in a school. Boys and girls are in brown and white respectively.\n(a) Find the average height of the girls from class S.1B.\n(b) Is it possible that the average height of all students from class S.1A is 163 cm?\n(c) In which class are the students the tallest in general?\n(d) A student claims that the shortest S.1 student is a girl from class S.1D. Do you agree? Explain your answer.",
     "(a) 159.5 cm\n(b) No\n(c) S.1C\n(d) No", "ex120_q06.png"),
    (7, 290, "The broken line graph shows the numbers of workers in two factories.\n(a) In which year was the number of workers in factory $A$ the greatest?\n(b) By what percentage was the number of workers in factory $B$ less than that in factory $A$ in 2016?\n(c) Was the number of workers in factory $B$ from 2016 to 2020 increasing, decreasing or almost a constant?\n(d) Would the number of workers in factory $B$ be likely more than that of factory $A$ in 2021? Explain your answer.",
     "(a) 2017\n(b) $40\%$\n(c) Increasing\n(d) Yes", "ex120_q07.png"),
    (8, 290, "The pie chart shows the contribution to the total family monthly income by each member of Peter's family.\n(a) Find the percentage of the contribution by Peter's sister to the total family income.\n(b) Find the angle at the centre of the part representing the contribution by Peter's father.\n(c) Someone claims that the total contribution by Peter's father and sister is the same as the total contribution by Peter's mother and brother. Do you agree? Explain your answer.",
     "(a) $15\%$\n(b) $108^\circ$\n(c) Yes", "ex120_q08.png"),
]
for qn, pg, st, an, fig in ex120:
    cb.add(K, N, qn, pg, "Level 1" if qn <= 5 else "Level 2", "short_answer", st, an, figure=fig)

# ==================== 12.03 Classwork (1 - 10) ====================
N = "12.03 Classwork"
K = "classwork"
cw = [
    (1, 293, "[Classwork 12.1] The following data show the numbers of books that 30 people read in the past six months.\n(a) Construct a frequency distribution table for the data.\n(b) How many people read 2 or more books?",
     "(a) Number of books 0: 8, 1: 5, 2: 7, 3: 3, 4: 5, 5: 2.\n(b) 17", "cw12_1.png"),
    (2, 294, "[Classwork 12.2] The following data show the ages of 30 retired people. Construct a frequency distribution table for the data, where the first two groups are 61 – 70 and 71 – 80.",
     "61 – 70: 3; 71 – 80: 14; 81 – 90: 8; 91 – 100: 5.", "cw12_2.png"),
    (3, 303, "[Classwork 12.3] The stem-and-leaf diagram shows the distribution of the numbers of passengers in 25 trips of a bus route.\n(a) In how many trips did a bus carry 60 passengers or more?\n(b) Find the number of trips with exactly 77 passengers.\n(c) A bus is crowded when the number of passengers exceeds 80. Find the percentage of trips in which a bus is crowded.",
     "(a) 18\n(b) 3\n(c) $16\\%$", "cw12_3.png"),
    (4, 303, "[Classwork 12.4] The stem-and-leaf diagram shows the distribution of the daily incomes (in $\$) of selling rubbers in a stationery shop in three weeks.\n(a) What is the greatest daily income of selling rubbers?\n(b) Find the number of days in which the daily income is greater than $\\$400$ and less than $\\$500$.\n(c) Suppose that the stationery shop suffers a loss when the daily income is less than $\\$500$. In how many days does the stationery shop suffer a loss?",
     "(a) $\\$680$\n(b) 6\n(c) 9", "cw12_4.png"),
    (5, 305, "[Classwork 12.5] The back-to-back stem-and-leaf diagram shows the distribution of English test scores of the students in two groups.\n(a) Write down all possible values of $h$ and $k$.\n(b) Find the percentage of students scoring more than 75.\n(i) in group $A$\n(ii) in group $B$\n(c) Which group performed better in general? Explain your answer.",
     "(a) $h: 8, 9$; $k: 1, 2, 3, 4, 5$\n(b) (i) $50\\%$\n(ii) $20\\%$\n(c) Group $A$", "cw12_5.png"),
    (6, 312, "[Classwork 12.6] The following table shows the time (in min) required for 40 students to complete a task.\n(a) Write down the upper class limit of the 2nd class interval.\n(b) Find the class mark of the 3rd class interval.\n(c) Find the lower class boundary of the 3rd class interval.\n(d) Find the class width.",
     "(a) 35 min\n(b) 40.5 min\n(c) 35.5 min\n(d) 10 min", "cw12_6.png"),
    (7, 314, "[Classwork 12.7] The following incomplete table shows the heights (in cm) of 25 plants.\n(a) Construct a frequency distribution table, showing the class interval, the class mark and the frequency of each class.\n(b) Construct the corresponding histogram.",
     "(a) 81 – 100: class mark 90.5 cm, frequency 2; 101 – 120: class mark 110.5 cm, frequency 5; 121 – 140: class mark 130.5 cm, frequency 10; 141 – 160: class mark 150.5 cm, frequency 8.\n(b) Draw four adjacent bars with boundaries 80.5, 100.5, 120.5, 140.5, 160.5 cm and heights 2, 5, 10, 8.", "cw12_7.png"),
    (8, 316, "[Classwork 12.8] The histogram shows the average temperatures (in ${}^\\circ$C) of a city in some days.\n(a) Find the class width.\n(b) What is the class mark of the class interval with the highest frequency?\n(c) Find the percentage of days with average temperatures not less than 23.55${}^\\circ$C.\n(d) Someone claims that the average temperatures of the city are greater than 24${}^\\circ$C in at least 60% of the days. Do you agree? Explain your answer.",
     "(a) $1{}^\\circ$C\n(b) $24.05{}^\\circ$C\n(c) $58\\%$\n(d) No", "cw12_8.png"),
    (9, 324, "[Classwork 12.9] The statistical chart shows the gross merchandise values (GMV) and the average daily orders of a company in 2019. The broken line represents the average daily orders and the bars represent the GMV.\n(a) In which quarter of 2019 did the average daily orders first exceed 400?\n(b) What was the GMV of the company in the 2nd quarter of 2019?\n(c) Find the percentage increase in the GMV of the company from the 2nd quarter to the 4th quarter of 2019.",
     "(a) 3rd quarter\n(b) $\\$7\\,000\\,000$\n(c) $20\\%$", "cw12_9.png"),
    (10, 325, "[Classwork 12.10] The statistical chart shows the average IQ scores and the average heights of S.1 students in a school. The broken line represents the average IQ scores and the bars represent the average heights of boys (in brown) and girls (in white).\n(a) Was the average IQ score of S.1 students in the school increasing, decreasing or almost a constant from 1988 to 2018?\n(b) In which year were the boys in S.1 of this school shorter than the girls in general?\n(c) Describe the trend of the average heights of boys and girls.",
     "(a) Almost a constant\n(b) 1988\n(c) Increasing", "cw12_10.png"),
]
for qn, pg, st, an, fig in cw:
    cb.add(K, N, qn, pg, "Classwork", "short_answer", st, an, figure=fig, title_num=f"#12.{qn}")

# ==================== 12.04 Concept Check (1 - 16) ====================
N = "12.04 Concept Check"
K = "concept_check"
cc_idx = 0
def add_cc(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cc_idx
    cc_idx += 1
    cb.add(K, N, cc_idx, pg, "Concept Check", qtype, st, an,
           options=options, correct=correct, figure=figure)

# CC 1 (p.292)
add_cc(292, "short_answer", "[CC1 #1] Determine whether the following data are discrete data or continuous data: The heights of all students in class S.1A", "Continuous data")
add_cc(292, "short_answer", "[CC1 #2] Determine whether the following data are discrete data or continuous data: The numbers of students scoring over 80 marks in different classes in a test", "Discrete data")
add_cc(292, "short_answer", "[CC1 #3] Determine whether the following data are discrete data or continuous data: A sugar test for the amounts of sugar in some soft drinks", "Continuous data")
add_cc(292, "short_answer", "[CC1 #4] Determine whether the following data are discrete data or continuous data: The numbers of times that 50 people dined out in a week", "Discrete data")
# CC 2 (p.301)
add_cc(301, "short_answer", "[CC2 #1] Referring to the stem-and-leaf diagram, how many data are there?", "13", figure="cc2.png")
add_cc(301, "short_answer", "[CC2 #2] Referring to the stem-and-leaf diagram, which datum is the largest?", "110", figure="cc2.png")
add_cc(301, "short_answer", "[CC2 #3] Referring to the stem-and-leaf diagram, which value appears twice?", "103", figure="cc2.png")
add_cc(301, "short_answer", "[CC2 #4] Referring to the stem-and-leaf diagram, among the data greater than 100, what is the least value?", "102", figure="cc2.png")
# CC 3 (p.302)
add_cc(302, "short_answer", "[CC3 #1] The following data show the numbers of vehicles passing through a road junction between 3 p.m. and 4 p.m. in the past 20 days. Complete the stem-and-leaf diagram.",
       "Stem 38: 3, 7, 7, 7, 9; Stem 39: 0, 2, 3, 3, 6, 6, 9; Stem 40: 1, 4, 8, 8, 9; Stem 41: 1, 2, 7.", figure="cc3_q1.png")
add_cc(302, "short_answer", "[CC3 #2] The following data show the numbers of sit-ups completed by 20 people in a minute. Complete the stem-and-leaf diagram.",
       "Stem 3: 5; Stem 4: 0, 0, 3, 5, 5, 8, 9; Stem 5: 1, 2, 3, 4, 4, 4, 5, 5, 6, 8, 9; Stem 6: 0.", figure="cc3_q2.png")
# CC 4 (p.304)
add_cc(304, "short_answer", "[CC4 #1] The following data show the ages of students in two cooking classes. Complete the back-to-back stem-and-leaf diagram.",
       "Class A leaves: stem 2: 7, 5, 5, 5; stem 3: 9, 8, 5, 5, 5, 5, 0; stem 4: 6, 4, 4, 1, 0; stem 5: 7, 4, 3, 3; stem 6: 3, 2. Class B leaves: stem 2: 3, 4, 8, 8, 8; stem 3: 1, 1, 2, 5, 5, 5; stem 4: 0, 3, 4, 7, 8; stem 5: 2, 2, 6.", figure="cc4.png")
# CC 5 (p.312)
add_cc(312, "short_answer", "[CC5 #1] What is the class mark of the class interval 171 cm – 175 cm?", "173 cm")
add_cc(312, "short_answer", "[CC5 #2] It is given that the first two class intervals of a distribution are 421 mL – 425 mL and 426 mL – 430 mL. Find the lower class boundary of the 1st class interval.", "420.5 mL")
add_cc(312, "short_answer", "[CC5 #3] Complete the following table.",
       "50 – 54: class mark 52 kg, boundaries 49.5 – 54.5 kg, frequency 2; 55 – 59: class mark 57 kg, boundaries 54.5 – 59.5 kg, frequency 8; 60 – 64: class mark 62 kg, boundaries 59.5 – 64.5 kg, frequency 13; 65 – 69: class mark 67 kg, boundaries 64.5 – 69.5 kg, frequency 7.", figure="cc5_q3.png")
# CC 6 (p.313)
add_cc(313, "short_answer", "[CC6 #1] The following table shows the test scores of some students. Complete the histogram.",
       "Draw four adjacent bars with boundaries 50.5, 60.5, 70.5, 80.5, 90.5 marks and heights (frequencies) 7, 13, 6, 4.", figure="cc6.png")
# CC 7 (p.323)
add_cc(323, "short_answer", "[CC7 #1] The following table shows the numbers of orders and the average amounts of orders of an online shop last year. Complete the statistical chart.",
       "Bars (number of orders, million): 1st 4.25, 2nd 4.30, 3rd 4.20, 4th 4.50. Broken line (average amount, $\\times \\$100$): 1st 5.3, 2nd 5.5, 3rd 5.4, 4th 5.6.", figure="cc7.png")

# ==================== 12.05 Consolidation (1 - 12) ====================
N = "12.05 Consolidation"
K = "consolidation"
cs_idx = 0
def add_cs(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cs_idx
    cs_idx += 1
    cb.add(K, N, cs_idx, pg, "Consolidation", qtype, st, an,
           options=options, correct=correct, figure=figure)

add_cs(296, "short_answer", "[C1 #1] The following data show the maximum UV indices recorded in the past 20 days.\n(a) Complete the following frequency distribution table for the data.\n(b) For how many days were the maximum UV indices higher than 5?",
       "(a) UV index 4: 2; 5: 4; 6: 6; 7: 5; 8: 3.\n(b) 14", figure="c1_q1.png")
add_cs(296, "short_answer", "[C1 #2] The following data show the test scores of 22 students.\n(a) Complete the following frequency distribution table for the data.\n(b) Each student with a score not less than 90 receives a prize. How many students receive a prize?",
       "(a) 50 – 59: 1; 60 – 69: 6; 70 – 79: 9; 80 – 89: 4; 90 – 99: 2.\n(b) 2", figure="c1_q2.png")
add_cs(306, "short_answer", "[C2 #1] The following data show the numbers of incorrect answers chosen by S.1C students in a test.\n(a) Complete the stem-and-leaf diagram.\n(b) Find the percentage of students with 20 or more incorrect answers.",
       "(a) Stem 0: 1, 5, 6, 7, 7, 8, 8, 8, 9; stem 1: 0, 2, 2, 4, 6, 8, 9; stem 2: 0, 0, 0, 4.\n(b) $20\\%$", figure="c2_q1.png")
add_cs(306, "short_answer", "[C2 #2] In a survey, all data collected are integers. The least and the greatest data are 373 and 427 respectively. Is it appropriate to present the data in the stem-and-leaf diagram on the right?",
       "No", figure="c2_q2.png")
add_cs(306, "short_answer", "[C2 #3] The following data show the numbers of passengers in some taxis. Is it appropriate to present the above data in a stem-and-leaf diagram? Explain your answer.",
       "No")
add_cs(306, "short_answer", "[C2 #4] The stem-and-leaf diagram shows the distribution of the numbers of hours that some people sleep in a week.\n(a) Write down all possible values of $x$.\n(b) What is the least number of hours that these people sleep in a week?\n(c) Find the percentage of people who sleep more than 6.5 hours on average in a day.",
       "(a) 4, 5, 6, 7\n(b) 43 hours\n(c) $80\\%$", figure="c2_q4.png")
add_cs(306, "short_answer", "[C2 #5] The back-to-back stem-and-leaf diagram shows the distribution of the hourly wages (in dollars) of the workers in two factories.\n(a) How many workers are there in the two factories in total?\n(b) Find the number of workers whose hourly wages are 52 dollars.\n(c) In which factory are the hourly wages of the workers higher in general?",
       "(a) 32\n(b) 4\n(c) Factory $A$", figure="c2_q5.png")
add_cs(317, "short_answer", "[C3 #1] The following incomplete table shows the time (in s) spent by 25 children on answering a question.\n(a) Complete the above table.\n(b) Complete the histogram.\n(c) Write down the class width.\n(d) What is the least possible time spent by these children on answering the question?",
       "(a) 10 – 29: class mark 19.5 s, frequency 4; 30 – 49: class mark 39.5 s, frequency 13; 50 – 69: class mark 59.5 s, frequency 8.\n(b) Draw three adjacent bars with boundaries 9.5, 29.5, 49.5, 69.5 s and heights 4, 13, 8.\n(c) 20 s\n(d) 9.5 s", figure="c3_q1.png")
add_cs(317, "short_answer", "[C3 #2] The histogram shows the heights (in cm) of a group of teenagers. The first class interval is 150 cm – 154 cm.\n(a) How many teenagers are there?\n(b) What is the class mark of the 2nd class interval?\n(c) Find the class interval with the highest frequency.\n(d) What is the least possible height of the teenagers?\n(e) Find the percentage of teenagers who are shorter than 169.5 cm but not shorter than 159.5 cm.\n(f) Someone claims that the height of the tallest teenager is 175 cm. Do you agree? Explain your answer.",
       "(a) 50\n(b) 157 cm\n(c) 160 cm – 164 cm\n(d) 149.5 cm\n(e) $56\\%$\n(f) No", figure="c3_q2.png")
add_cs(317, "short_answer", "[C3 #3] The following table shows the weights (in kg) of some dogs. Peter claims that the weights of 9 dogs lie between 4.45 kg – 4.95 kg, while the weights of another 9 dogs lie between 4.95 kg – 5.45 kg. Comment on Peter's claim.",
       "Cannot be determined", figure="c3_q3.png")
add_cs(326, "short_answer", "[C4 #1] The statistical chart shows the monthly mean temperatures (in ${}^\\circ$C) and rainfall (in mm) of a city in the second half of 2017.\n(a) What was the difference between the highest and the lowest monthly mean temperatures of the city in the second half of 2017?\n(b) In how many months in the second half of 2017 did the rainfall lie between 400 mm and 600 mm?\n(c) In which month in the second half of 2017 was the rainfall twice that of October? Was the mean temperature of this month also twice that of October? Explain your answer.",
       "(a) $25{}^\\circ$C\n(b) 2\n(c) August, no", figure="c4_q1.png")
add_cs(326, "short_answer", "[C4 #2] The statistical chart shows two kinds of fish production (in million tonnes) and the contribution of fish production to total seafood production (in %) in a city from 2010 to 2015.\n(a) Find the difference in the fish production between 2010 and 2015.\n(b) Describe the trend of the fish production from fish farming in the city.\n(c) Describe the trend of the contribution of fish production to total seafood production in the city.",
       "(a) 38 million tonnes\n(b) Increasing\n(c) Decreasing", figure="c4_q2.png")

# ==================== 12.06 Exercise 12.1 (1 - 20) ====================
N = "12.06 Exercise 12.1"
K = "ex12_1"
ex121 = [
    (1, 297, "Warm-up", "Determine whether each of the following data are non-numerical data or numerical data.\n(a) The types of meals offered in a restaurant\n(b) The prices of meals offered in a restaurant", "(a) Non-numerical data\n(b) Numerical data", None),
    (2, 297, "Warm-up", "Determine whether each of the following data are discrete data or continuous data.\n(a) The heights of all S.1 students in a school\n(b) The numbers of classrooms in some schools", "(a) Continuous data\n(b) Discrete data", None),
    (3, 297, "Level 1", "Determine whether each of the following data are numerical data or non-numerical data. In the case of numerical data, further determine whether the data are discrete data or continuous data.\n(a) The countries visited by S.1A students\n(b) The amounts of energy of different packs of chocolates\n(c) The types of public transport in a city\n(d) The daily numbers of books sold at a bookstore last month",
     "(a) Non-numerical data\n(b) Numerical data, continuous data\n(c) Non-numerical data\n(d) Numerical data, discrete data", None),
    (4, 297, "Level 1", "The following table shows the favourite types of books of 25 students in class S.1A. Complete the table.",
     "Biography: 4; Fantasy novel: 7; Mystery: 11; Realistic fiction: 3.", "ex121_q04.png"),
    (5, 297, "Level 1", "The following data show the favourite toys of some children. Complete the frequency distribution table on the right.",
     "Car: 6; Doll: 8; Robot: 4; Kitchen: 2.", "ex121_q05.png"),
    (6, 297, "Level 1", "The following data show the favourite fruits of some people. Construct a frequency distribution table for the data.",
     "Apple: 7; Mango: 4; Orange: 4; Strawberry: 5; Watermelon: 5.", "ex121_q06.png"),
    (7, 298, "Level 1", "The following data show the numbers of S.1A students late for school in each school day last month.\n(a) Construct a frequency distribution table for the data.\n(b) For how many days were 2 or more students late for school?",
     "(a) 0: 4; 1: 5; 2: 5; 3: 4; 4: 2.\n(b) 11", "ex121_q07.png"),
    (8, 298, "Level 1", "The following data show the numbers of books borrowed by some students last month.\n(a) Construct a frequency distribution table for the data.\n(b) Find the percentage of students who borrowed at most 3 books.",
     "(a) 1: 7; 2: 9; 3: 4; 4: 3; 5: 2.\n(b) $80\\%$", "ex121_q08.png"),
    (9, 298, "Level 1", "The following data show the ages of the 20 members of the football team in a school.\n(a) Construct a frequency distribution table for the data.\n(b) Find the percentage of members who were aged not less than 16.",
     "(a) 13: 3; 14: 4; 15: 7; 16: 4; 17: 2.\n(b) $30\\%$", "ex121_q09.png"),
    (10, 298, "Level 1", "The following data show the scores of 20 students in a Chinese examination. Construct a frequency distribution table for the data, where the first two groups are 30 – 39 and 40 – 49.",
     "30 – 39: 2; 40 – 49: 2; 50 – 59: 4; 60 – 69: 6; 70 – 79: 3; 80 – 89: 3.", "ex121_q10.png"),
    (11, 298, "Level 1", "The following data show the numbers of words typed by 25 clerks in one minute. Construct a frequency distribution table for the data, where the first two groups are 26 – 30 and 31 – 35.",
     "26 – 30: 2; 31 – 35: 6; 36 – 40: 7; 41 – 45: 6; 46 – 50: 2; 51 – 55: 1; 56 – 60: 1.", "ex121_q11.png"),
    (12, 298, "Level 1", "The following data show the amounts (in dollars) of pocket money that 30 students have received in a week.\n(a) Complete the following frequency distribution table.\n(b) Find the percentage of students who have received at least 301 dollars and at most 400 dollars of pocket money.",
     "(a) 1 – 100: 2; 101 – 200: 9; 201 – 300: 11; 301 – 400: 6; 401 – 500: 2.\n(b) $20\\%$", "ex121_q12.png"),
    (13, 299, "Level 2", "The following data show the options chosen by some students in answering a multiple-choice question.\n(a) Construct a frequency distribution table for the data.\n(b) It is given that the correct answer is C. A teacher claims that over $60\\%$ of the students did not choose the correct answer. Do you agree? Explain your answer.",
     "(a) A: 5; B: 3; C: 11; D: 6.\n(b) No", "ex121_q13.png"),
    (14, 299, "Level 2", "The following data show the numbers of computers sold in two stores in the past 20 days.\n(a) Construct two frequency distribution tables for the data.\n(b) Which store has a greater maximum daily sale of computers?",
     "(a) Store X: 12: 3, 13: 3, 14: 5, 15: 6, 16: 2, 17: 1. Store Y: 14: 3, 15: 7, 16: 5, 17: 3, 18: 2.\n(b) Store $Y$", "ex121_q14.png"),
    (15, 299, "Level 2", "The following data show the numbers of children in some families living in two districts. Construct two frequency distribution tables for the data.",
     "District A: 0: 5, 1: 7, 2: 6, 3: 1, 4: 1. District B: 0: 3, 1: 6, 2: 7, 3: 3, 4: 1.", "ex121_q15.png"),
    (16, 299, "Level 2", "The following data show the ages of the bus drivers in a company.\n(a) Construct a frequency distribution table for the data, where the first two groups are 25 – 34 and 35 – 44.\n(b) Bus drivers must retire at 65 years old. The manager of the company claims that only $10\\%$ of the drivers are going to retire in the coming 10 years. Do you agree? Explain your answer.",
     "(a) 25 – 34: 6; 35 – 44: 9; 45 – 54: 10; 55 – 64: 5.\n(b) No", "ex121_q16.png"),
    (17, 299, "Level 2", "The following data show the daily transportation expenses (in $\$) of the workers in a factory.\n(a) Construct a frequency distribution table for the data, where the first two groups are $\\$10.0-\\$14.9$ and $\\$15.0-\\$19.9$.\n(b) A worker claims that three quarters of the workers spend less than $\\$30$ in transportation in a day. Do you agree? Explain your answer.",
     "(a) 10.0 – 14.9: 1; 15.0 – 19.9: 4; 20.0 – 24.9: 7; 25.0 – 29.9: 6; 30.0 – 34.9: 4; 35.0 – 39.9: 2.\n(b) Yes", "ex121_q17.png"),
    (18, 300, "Level 2", "The following data show the scores of 24 students in a test. Complete the two frequency distribution tables.",
     "Table 1: 31 – 40: 1; 41 – 50: 3; 51 – 60: 6; 61 – 70: 8; 71 – 80: 4; 81 – 90: 2. Table 2: 21 – 40: 1; 41 – 60: 9; 61 – 80: 12.", "ex121_q18.png"),
    (19, 300, "Level 2", "The following data show the weights (in kg) of some students.\n(a) Construct a frequency distribution table for the data, where the first two groups are 35.1 kg – 40.0 kg and 40.1 kg – 45.0 kg.\n(b) Construct another frequency distribution table for the data with different groupings.",
     "(a) 35.1 – 40.0: 3; 40.1 – 45.0: 9; 45.1 – 50.0: 12; 50.1 – 55.0: 4.\n(b) 35.0 – 39.9: 2; 40.0 – 44.9: 10; 45.0 – 49.9: 11; 50.0 – 54.9: 5 (or other reasonable answers)", "ex121_q19.png"),
    (20, 300, "Challenging", "Ann and Sam participate in a shooting competition. Each participant fires 20 shots at a target. The target consists of five circular regions, $A,B,C,D$ and $E$. The following shows Ann's and Sam's results.\n(a) Construct two frequency distribution tables for the numbers of shots in each region for Ann and Sam respectively.\n(b) The following table shows the scores of a participant for shooting the different regions. Who has a higher score in the competition? Explain your answer.",
     "(a) Ann: A: 2, B: 3, C: 3, D: 6, E: 6. Sam: A: 3, B: 1, C: 4, D: 5, E: 7.\n(b) Ann", "ex121_q20.png"),
]
for qn, pg, lv, st, an, fig in ex121:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 12.07 Exercise 12.2 (1 - 15) ====================
N = "12.07 Exercise 12.2"
K = "ex12_2"
ex122 = [
    (1, 307, "Warm-up", "In each of the following stem-and-leaf diagrams, write down the smallest and the largest data.\n(a) diagram (a)\n(b) diagram (b)", "(a) Smallest: 94; Largest: 112\n(b) Smallest: 451; Largest: 638", ["ex122_q01a.png", "ex122_q01b.png"]),
    (2, 307, "Warm-up", "In each of the following stem-and-leaf diagrams, list all data in ascending order.\n(a) diagram (a)\n(b) diagram (b)",
     "(a) 76, 77, 77, 79, 80, 83, 84, 86, 87\n(b) 145, 163, 180, 183, 198, 208, 222, 222", ["ex122_q02a.png", "ex122_q02b.png"]),
    (3, 307, "Level 1", "The following data show the ages of a group of members in a club. Complete the stem-and-leaf diagram.",
     "Stem 2: 2, 3, 4, 7; stem 3: 2, 4, 5, 6, 6, 7, 7; stem 4: 0, 4, 5, 6; stem 5: 1, 5, 7; stem 6: 2.", "ex122_q03.png"),
    (4, 307, "Level 1", "The following data show the amounts (in dollars) of pocket money of 20 students in a week. Construct a stem-and-leaf diagram to present the data.",
     "Stem 13: 0; 16: 0; 18: 0, 3; 19: 0; 20: 0; 22: 5; 23: 0, 0, 0; 25: 0; 27: 0; 30: 0; 32: 0; 35: 0; 37: 5; 38: 0; 42: 5; 50: 0.", "ex122_q04.png"),
    (5, 307, "Level 1", "The stem-and-leaf diagram shows the distribution of the weights (in kg) of some students.\n(a) How many students are there?\n(b) What is the difference in the weights between the heaviest student and the lightest student?\n(c) Find the number of students whose weights are less than 55 kg.",
     "(a) 20\n(b) 30 kg\n(c) 7", "ex122_q05.png"),
    (6, 308, "Level 1", "The stem-and-leaf diagram shows the distribution of the prices (in dollars) of 20 gifts in a shop.\n(a) Find the lowest price of these gifts.\n(b) Find the number of gifts with the price $\\$348$.\n(c) Find the percentage of gifts with prices between $\\$400$ and $\\$600$.",
     "(a) $\\$250$\n(b) 3\n(c) $50\\%$", "ex122_q06.png"),
    (7, 308, "Level 1", "The stem-and-leaf diagram shows the distribution of the heights (in cm) of all members in a swimming team of a school.\n(a) How many members are shorter than 165 cm?\n(b) Find the percentage of members who are not shorter than 178 cm.\n(c) Suppose that the heights of the four shortest members increase by 3 cm. Find the number of members whose height is 161 cm.",
     "(a) 6\n(b) $20\\%$\n(c) 2", "ex122_q07.png"),
    (8, 308, "Level 1", "The stem-and-leaf diagram shows the distribution of the time taken (in seconds) by 20 students to complete 50 sit-ups.\n(a) Write down all possible values of $a$.\n(b) Find the percentage of students who cannot complete 50 sit-ups within 95 seconds.\n(c) Suppose that the greatest difference in the time taken by two students to complete 50 sit-ups is 44 seconds. Find the value of $a$.",
     "(a) 0, 1, 2, 3\n(b) $25\\%$\n(c) 1", "ex122_q08.png"),
    (9, 308, "Level 2", "The back-to-back stem-and-leaf diagram shows the distribution of the test scores of two groups of students.\n(a) Find the total number of students in these two groups.\n(b) From which group does a student obtain the highest test score?\n(c) Which test score do most students obtain?",
     "(a) 25\n(b) Group $A$\n(c) 77 marks", "ex122_q09.png"),
    (10, 309, "Level 2", "The back-to-back stem-and-leaf diagram shows the distribution of the ages of all candidates in an election.\n(a) Find the total number of candidates who are aged 40 or above.\n(b) Find the greatest difference among the ages of all candidates in district $B$.\n(c) In which district are the candidates younger in general?",
     "(a) 19\n(b) 24\n(c) District $A$", "ex122_q10.png"),
    (11, 309, "Level 2", "The following data show the lengths (in cm) of some insects.\n(a) Construct a stem-and-leaf diagram to present the data.\n(b) Suppose that the lengths of these insects are organized into groups, where the first two groups are 0.1 cm – 1.0 cm and 1.1 cm – 2.0 cm. Which group has the highest frequency?\n(c) Insects with lengths less than 3.0 cm are classified as small insects. Find the percentage of insects that are small insects.",
     "(a) Stem 0: 4, 5, 7, 8; stem 1: 2, 4, 4, 5, 6, 7; stem 2: 4, 5; stem 3: 1, 1, 2, 3, 3, 5, 5, 6, 6; stem 4: 1, 2, 6.\n(b) 3.1 cm – 4.0 cm\n(c) $50\\%$", "ex122_q11.png"),
    (12, 309, "Level 2", "The stem-and-leaf diagram shows the distribution of the capacities (in mL) of 11 small bottles. It is given that the capacities of 5 large bottles are 585 mL, 608 mL, 628 mL, 660 mL and 728 mL.\n(a) Complete the stem-and-leaf diagram.\n(b) Find the percentage of bottles with capacities not less than 600 mL.\n(c) Suppose that the maximum volume of drink that is filled up each bottle is 10 mL less than the capacity of the bottle. What are the possible numbers of bottles that can contain not less than 500 mL of drink?",
     "(a) Stem 3: 58, 80; stem 4: 12, 25, 28, 40, 50; stem 5: $x$, 08, $y$, 65, 85; stem 6: 08, 28, 60; stem 7: 28.\n(b) $25\\%$\n(c) 6, 7", "ex122_q12.png"),
    (13, 310, "Level 2", "The incomplete back-to-back stem-and-leaf diagram shows the distribution of the test scores of 18 candidates in group $A$. The data beside the diagram show the test scores of 18 candidates in group $B$.\n(a) Write down all possible values of $a$ and $b$.\n(b) Find the percentage of candidates in group $A$ scoring 60 or above.\n(c) Complete the back-to-back stem-and-leaf diagram.\n(d) Which group performed better in general? Explain your answer.",
     "(a) $a: 5, 6$; $b: 4, 5, 6, 7$\n(b) $50\\%$\n(c) Group B leaves: stem 4: 7; stem 5: 8, 8, 9, 9; stem 6: 0, 2, 3, 4, 4, 8; stem 7: 1, 2, 5, 6, 8; stem 8: 5, 9.\n(d) Group $B$", "ex122_q13.png"),
    (14, 310, "Level 2", "The following data show the heights (in cm) of all players of two basketball teams.\n(a) Construct a back-to-back stem-and-leaf diagram to present the data.\n(b) How many players are taller than 175 cm in team $A$?\n(c) In which team are the players taller in general? Explain your answer.",
     "(a) Team A leaves: stem 15: 2, 5, 8; stem 16: 2, 5, 5, 7, 9; stem 17: 0, 4, 6, 8; stem 18: 0, 2, 5. Team B leaves: stem 15: 0, 3, 4, 4, 6, 7, 8, 9; stem 16: 0, 2, 3, 6, 6, 8, 9; stem 17: 0, 3, 5, 7, 7, 8, 9, 1.\n(b) 4\n(c) Team $A$", "ex122_q14.png"),
    (15, 310, "Challenging", "The back-to-back stem-and-leaf diagram shows the distribution of the ages of all employees in two departments of a company.\n(a) Write down all possible values of $x$ and $y$.\n(b) Find the percentage of employees who are aged 40 or above.\n(c) How many employees in department $A$ are younger than 30 years old?\n(d) From each department, an employee is selected as the representative of that department. The two representatives can form a group when the difference in their ages exceeds 30. How many different groups can be formed?",
     "(a) $x: 0, 1, 2, 3$; $y: 2, 3, 4, 5, 6, 7$\n(b) $50\\%$\n(c) 4\n(d) 12", "ex122_q15.png"),
]
for qn, pg, lv, st, an, fig in ex122:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 12.08 Exercise 12.3 (1 - 15) ====================
N = "12.08 Exercise 12.3"
K = "ex12_3"
ex123 = [
    (1, 318, "Level 1", "The following incomplete table shows the speeds (in km/h) of some ferries. Complete the table.",
     "65 – 69: class mark 67 km/h, boundaries 64.5 – 69.5 km/h, frequency 5; 70 – 74: class mark 72 km/h, boundaries 69.5 – 74.5 km/h, frequency 13; 75 – 79: class mark 77 km/h, boundaries 74.5 – 79.5 km/h, frequency 12.", "ex123_q01.png"),
    (2, 318, "Level 1", "The following incomplete table shows the daily minimum temperatures (in ${}^\\circ$C) of a city in June 2020. Complete the table.",
     "23.1 – 24.0: class mark 23.55${}^\\circ$C, boundaries 23.05 – 24.05${}^\\circ$C, frequency 7; 24.1 – 25.0: class mark 24.55${}^\\circ$C, boundaries 24.05 – 25.05${}^\\circ$C, frequency 14; 25.1 – 26.0: class mark 25.55${}^\\circ$C, boundaries 25.05 – 26.05${}^\\circ$C, frequency 9.", "ex123_q02.png"),
    (3, 318, "Level 1", "The following table shows the heights (in cm) of some seedlings.\n(a) Write down the upper class limit of the 3rd class interval.\n(b) Find the class mark of the 2nd class interval.\n(c) Find the lower class boundary of the 1st class interval.\n(d) Find the class width.",
     "(a) 20.0 cm\n(b) 19.3 cm\n(c) 18.55 cm\n(d) 0.5 cm", "ex123_q03.png"),
    (4, 318, "Level 1", "The following table shows the floor areas (in square feet) of 228 flats in a building.\n(a) Write down the lower class limit of the 2nd class interval.\n(b) Find the class mark of the class interval with the highest frequency.\n(c) Find the upper class boundary of the 4th class interval.\n(d) Find the class width.",
     "(a) 400 square feet\n(b) 349.5 square feet\n(c) 599.5 square feet\n(d) 100 square feet", "ex123_q04.png"),
    (5, 318, "Level 1", "The following table shows the waiting time (in min) of some customers in a shop.\n(a) How many customers are there?\n(b) Find the class width.\n(c) Find the least possible waiting time of a customer.\n(d) Find the number of customers who need to wait for at least 12.5 minutes.",
     "(a) 35\n(b) 5 min\n(c) 2.5 min\n(d) 21", "ex123_q05.png"),
    (6, 319, "Level 1", "The following table shows the weights (in kg) of 120 students.\n(a) Which class interval does the weight 51.8 kg belong to?\n(b) Find the class mark of the class interval with the highest frequency.\n(c) Find the least possible weight of the 8 heaviest students.\n(d) Find the percentage of students whose weights are less than 54.95 kg.",
     "(a) 45.0 kg – 54.9 kg\n(b) 59.95 kg\n(c) 64.95 kg\n(d) $45\\%$", "ex123_q06.png"),
    (7, 319, "Level 1", "The following incomplete table shows the volumes (in cm$^3$) of 40 marbles.\n(a) Construct a frequency distribution table, showing the class interval, the class mark and the frequency of each class.\n(b) Construct the corresponding histogram.",
     "(a) 12.0 – 12.4: class mark 12.2, frequency 4; 12.5 – 12.9: class mark 12.7, frequency 12; 13.0 – 13.4: class mark 13.2, frequency 16; 13.5 – 13.9: class mark 13.7, frequency 8.\n(b) Draw four adjacent bars with boundaries 11.95, 12.45, 12.95, 13.45, 13.95 cm$^3$ and heights 4, 12, 16, 8.", "ex123_q07.png"),
    (8, 319, "Level 1", "The following incomplete table shows the average hourly wages (in $\$) of 50 workers.\n(a) Construct a frequency distribution table, showing the class interval, the class boundaries and the frequency of each class.\n(b) Construct the corresponding histogram.",
     "(a) 40.1 – 50.0: boundaries 40.05 – 50.05, frequency 11; 50.1 – 60.0: boundaries 50.05 – 60.05, frequency 19; 60.1 – 70.0: boundaries 60.05 – 70.05, frequency 13; 70.1 – 80.0: boundaries 70.05 – 80.05, frequency 7.\n(b) Draw four adjacent bars with the above boundaries and heights 11, 19, 13, 7.", "ex123_q08.png"),
    (9, 319, "Level 1", "The histogram shows the heights (in cm) of a group of children.\n(a) How many children are there?\n(b) Find the class mark of the class interval with the lowest frequency.\n(c) Find the lower class boundary of the 4th class interval.\n(d) Find the percentage of children who are at least 140.5 cm tall.",
     "(a) 50\n(b) 128 cm\n(c) 140.5 cm\n(d) $34\\%$", "ex123_q09.png"),
    (10, 320, "Level 1", "The histogram shows the monthly expenditures (in $\$) on transportation of 125 employees of a company. The first class interval is $\\$200-\\$299$.\n(a) Write down the upper class boundary of the 2nd class interval.\n(b) Find the class interval with the highest frequency.\n(c) Find the class width.\n(d) Find the least possible monthly expenditure on transportation of an employee.",
     "(a) $\\$399.5$\n(b) $\\$500-\\$599$\n(c) $\\$100$\n(d) $\\$199.5$", "ex123_q10.png"),
    (11, 320, "Level 2", "The following data show the time (in h) spent by 20 students on revision last week.\n(a) Construct a frequency distribution table for the data, showing the class interval, the class marks and the frequency, where the first two groups are 1 h – 3 h and 4 h – 6 h.\n(b) Construct the corresponding histogram.\n(c) Find the percentage of students who spent at least 9.5 hours on revision last week.",
     "(a) 1 – 3: class mark 2, frequency 4; 4 – 6: class mark 5, frequency 6; 7 – 9: class mark 8, frequency 5; 10 – 12: class mark 11, frequency 2; 13 – 15: class mark 14, frequency 3.\n(b) Draw five adjacent bars with boundaries 0.5, 3.5, 6.5, 9.5, 12.5, 15.5 h and heights 4, 6, 5, 2, 3.\n(c) $25\\%$", "ex123_q11.png"),
    (12, 320, "Level 2", "The stem-and-leaf diagram shows the distribution of the weights (in kg) of 25 pieces of luggage.\n(a) Construct a frequency distribution table for the data, showing the class interval, the class boundaries and the frequency, where the first two groups are 16.0 kg – 16.9 kg and 17.0 kg – 17.9 kg.\n(b) Construct the corresponding histogram.\n(c) Find the percentage of luggage with weights less than 17.95 kg.",
     "(a) 16.0 – 16.9: boundaries 15.95 – 16.95, frequency 2; 17.0 – 17.9: boundaries 16.95 – 17.95, frequency 4; 18.0 – 18.9: boundaries 17.95 – 18.95, frequency 5; 19.0 – 19.9: boundaries 18.95 – 19.95, frequency 8; 20.0 – 20.9: boundaries 19.95 – 20.95, frequency 6.\n(b) Draw five adjacent bars with the above boundaries and heights 2, 4, 5, 8, 6.\n(c) $24\\%$", "ex123_q12.png"),
    (13, 321, "Level 2", "The histogram shows the printing costs (in $\$) of some books.\n(a) Complete the above table.\n(b) What is the least possible printing cost of a book?\n(c) Find the percentage of books with printing costs less than $\\$40.5$ but not less than $\\$20.5$.",
     "(a) 11 – 20: class mark 15.5, frequency 12; 21 – 30: class mark 25.5, frequency 20; 31 – 40: class mark 35.5, frequency 19; 41 – 50: class mark 45.5, frequency 10; 51 – 60: class mark 55.5, frequency 5.\n(b) $\\$10.5$\n(c) $60\\%$", "ex123_q13.png"),
    (14, 321, "Level 2", "The histogram shows the weights (in g) of some apples.\n(a) Find the class mark of the class interval with the highest frequency.\n(b) Find the least possible weight of an apple.\n(c) Find the percentage of apples weighing at least 129.5 g.\n(d) A hawker claims that 'A quarter of the apples are heavier than 130 g.' Do you agree with the hawker's claim? Explain your answer.",
     "(a) 99.5 g\n(b) 69.5 g\n(c) $20\\%$\n(d) No", "ex123_q14.png"),
    (15, 321, "Level 2", "The histogram shows the lengths (in mm) of some metal wires.\n(a) Find the upper class boundary of the 2nd class interval.\n(b) Find the least possible length of the longest 25% metal wires.\n(c) Suppose that the shortest 15% metal wires are discarded. Will a metal wire with length 205.0 mm be discarded? Explain your answer.",
     "(a) 204.95 mm\n(b) 206.95 mm\n(c) No", "ex123_q15.png"),
]
for qn, pg, lv, st, an, fig in ex123:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 12.09 Exercise 12.4 (1 - 6) ====================
N = "12.09 Exercise 12.4"
K = "ex12_4"
ex124 = [
    (1, 327, "Level 1", "The following table shows the monthly numbers of TVs sold and the monthly incomes (in $\\$100\\,000$) of an electrical shop in the first half of 2017. Complete the statistical chart.",
     "Plot the broken line for the numbers of TVs sold: Jan 155, Feb 135, Mar 140, Apr 105, May 110, Jun 130; draw bars for the monthly incomes (in $\\$100\\,000$): Jan 7.0, Feb 5.8, Mar 6.5, Apr 4.2, May 4.5, Jun 5.5.", "ex124_q01.png"),
    (2, 327, "Level 1", "The statistical chart shows the incomes (in billion dollars) and the numbers of visitors (in 1 000 000) of a theme park from 2014 to 2018. The broken line represents the income and the bars represent the number of visitors.\n(a) What was the number of visitors of the theme park in 2014?\n(b) Find the decrease in the income of the theme park from 2016 to 2017.\n(c) Were the numbers of visitors of the theme park between 2014 and 2018 increasing or decreasing?",
     "(a) 6 600 000\n(b) 2 billion dollars\n(c) Increasing", "ex124_q02.png"),
    (3, 328, "Level 1", "The statistical chart shows the transactions (in $\\$1 000 000$) and the numbers of products sold (in 1000) in a shop in 2019. The broken line represents the transactions and the bars represent the number of products.\n(a) In which quarter was the number of products sold in the shop the least?\n(b) Find the percentage increase in the number of products sold in the shop from the 3rd quarter to the 4th quarter.\n(c) By what percentage are the transactions in the 4th quarter higher than those of the 1st quarter?",
     "(a) 2nd quarter\n(b) $25\\%$\n(c) $25\\%$", "ex124_q03.png"),
    (4, 328, "Level 1", "The statistical chart shows the average time (in s) to finish a 100 m race and the average heights (in cm) of four groups of children. The broken line represents the time and the bars represent the heights of boys (in brown) and girls (in white).\n(a) What is the average height of boys from Group $B$?\n(b) Are the boys or the girls from Group $C$ taller in general?\n(c) Which group of children is the shortest in general?\n(d) Which group of children is the fastest in running 100 m in general?",
     "(a) 142 cm\n(b) Girls\n(c) Group $A$\n(d) Group $D$", "ex124_q04.png"),
    (5, 329, "Level 2", "The statistical chart shows the numbers of workers in a factory and their average annual salaries (in $\\$1000$) from 2000 to 2020.\n(a) In which year was there the greatest total number of workers in the factory?\n(b) Find the percentage change in the average annual salary of the workers from 2000 to 2020.\n(c) Describe the trend of the number of female workers from 2000 to 2020.\n(d) The numbers of male workers and female workers are the same in 2010. Describe the trend of the proportion of male workers from 2000 to 2020.",
     "(a) 2015\n(b) $+25\\%$\n(c) Increasing\n(d) Decreasing", "ex124_q05.png"),
    (6, 329, "Level 2", "The statistical chart shows the mean daily maximum and minimum temperatures (in ${}^\\circ$C) and monthly rainfall (in mm) of a city in 2017. The solid and the dotted broken lines represent the maximum and the minimum temperatures respectively, while the bars represent the rainfall.\n(a) In which month was the city the hottest in 2017?\n(b) In which month was the difference in the mean daily maximum and minimum temperatures of the city the greatest in 2017?\n(c) About how many times the monthly average rainfall of the city in the 4th quarter of 2017 was the rainfall of the city in June 2017?\n(d) Describe the trend of the monthly rainfall of the city.",
     "(a) July\n(b) January\n(c) 4 times\n(d) Increasing in the first half of 2017, decreasing in the second half of 2017", "ex124_q06.png"),
]
for qn, pg, lv, st, an, fig in ex124:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 12.10 Chapter Quiz 12 (1 - 12) ====================
N = "12.10 Chapter Quiz 12"
K = "ch12_quiz"
quiz_tf = [
    (1, "'The favourite flowers of some people' are numerical data.", "False", 2),
    (2, "Only numerical data can be presented in stem-and-leaf diagrams.", "True", 1),
    (3, "In the class interval 145 cm – 154 cm, the lower class limit is 154.5 cm.", "False", 2),
    (4, "The class width is equal to the difference between the class marks of two neighbouring class intervals.", "True", 1),
]
for qn, stmt, an, corr in quiz_tf:
    cb.add(K, N, qn, 330, "True-or-false", "single_choice",
           "Determine whether the following is true or false.\n" + stmt,
           an, options=["True", "False"], correct=corr)

quiz_mc = [
    (5, "Which of the following are continuous data?\nA. The numbers of votes of 5 candidates\nB. The P.E. grades of 40 students\nC. The finishing times of 8 athletes in a 10 km run\nD. The numbers of pages of 50 books", "C", 3),
    (6, "In a frequency distribution table, the first two class intervals are 35 g – 44 g and 45 g – 54 g. Suppose that the largest datum is 92 g. The total number of class intervals in the table is\nA. 6.    B. 7.    C. 9.    D. 10.", "A", 1),
    (7, "In a survey, the numbers of passengers in 40 buses are collected. The least and the greatest data are 27 and 101 respectively. Which of the following is not a suitable stem value for the construction of a stem-and-leaf diagram?\nA. 1    B. 2    C. 7    D. 10", "C", 3),
]
for qn, st, an, corr in quiz_mc:
    cb.add(K, N, qn, 330, "Multiple-choice", "single_choice", st, an, options=["A", "B", "C", "D"], correct=corr)

cb.add(K, N, 8, 330, "Conventional", "short_answer",
       "The following data show the numbers of pencils that 24 students have. Complete the following frequency distribution table.",
       "0: 3; 1: 6; 2: 5; 3: 7; 4: 3.", figure="quiz_q08.png")
cb.add(K, N, 9, 331, "Conventional", "short_answer",
       "The stem-and-leaf diagram shows the distribution of the test scores of 12 students.\n(a) What is the highest test score?\n(b) How many students get at least 80 marks?\n(c) Find the percentage of students getting less than 70 marks.",
       "(a) 92 marks\n(b) 4\n(c) $25\\%$", figure="quiz_q09.png")
cb.add(K, N, 10, 331, "Conventional", "short_answer",
       "The back-to-back stem-and-leaf diagram shows the distribution of the scores of some drivers in a written test. It is given that most drivers obtain a score of 38.\n(a) Write down all possible values of $a$ and $b$.\n(b) The passing score of the written test is 30. Find the percentage of female drivers who pass the test.\n(c) Do male drivers or female drivers perform better in the written test? Explain your answer.",
       "(a) $a: 5, 6, 7$; $b: 8$\n(b) $50\\%$\n(c) Male drivers", figure="quiz_q10.png")
cb.add(K, N, 11, 331, "Conventional", "short_answer",
       "The histogram shows the heights (in cm) of some children.\n(a) Find the total number of children.\n(b) Find the class mark of the class interval with the highest frequency.\n(c) Find the percentage of children with heights not less than 149.5 cm.",
       "(a) 140\n(b) 134.5 cm\n(c) $10\\%$", figure="quiz_q11.png")
cb.add(K, N, 12, 331, "Conventional", "short_answer",
       "The statistical chart shows the average temperatures and the annual rainfall of a city in 4 years. The broken line represents the temperature and the bars represent the rainfall.\n(a) In which year did the annual rainfall of the city exceed 3000 mm?\n(b) Find the difference in the average temperatures of the city between 2016 and 2017.\n(c) Describe the trend of the average temperature of the city.",
       "(a) 2015\n(b) $0.3{}^\\circ$C\n(c) Increasing", figure="quiz_q12.png")

# ==================== 12.11 Revision Exercise 12 (1 - 32) ====================
N = "12.11 Revision Exercise 12"
K = "rev12"
rev = [
    (1, 332, "Level 1", "Determine whether each of the following data are numerical data or non-numerical data. In the case of numerical data, further determine whether the data are discrete data or continuous data.\n(a) The numbers of books that some students read in a year\n(b) The elective subjects taken by S.6 students\n(c) The speeds of vehicles in a highway\n(d) The face values of banknotes in Hong Kong",
     "(a) Numerical data, discrete data\n(b) Non-numerical data\n(c) Numerical data, continuous data\n(d) Numerical data, discrete data", None),
    (2, 332, "Level 1", "The following data show the numbers of spelling mistakes in English composition of S.1B students.\n(a) Construct a frequency distribution table for the data.\n(b) How many students made at least 3 spelling mistakes?",
     "(a) 1: 6; 2: 7; 3: 10; 4: 7.\n(b) 17", "rev_q02.png"),
    (3, 332, "Level 1", "The following data show the IQ scores of some people.\n(a) Complete the following frequency distribution table.\n(b) An IQ score is termed 'high' if it is 121 or above. Find the percentage of people with 'high' IQ scores.",
     "(a) 81 – 100: 3; 101 – 120: 11; 121 – 140: 5; 141 – 160: 1.\n(b) $30\\%$", "rev_q03.png"),
    (4, 332, "Level 1", "The following data show the heights (in cm) of 15 plants. Complete the stem-and-leaf diagram.",
     "Stem 3: 5, 6, 8, 9; stem 4: 2, 2, 7; stem 5: 1, 2, 3, 6, 8; stem 6: 0.", "rev_q04.png"),
    (5, 332, "Level 1", "The following data show the weights (in kg) of some dogs.\n(a) Construct a stem-and-leaf diagram to present the data.\n(b) Find the percentage of dogs with weights less than 4.0 kg.",
     "(a) Stem 2: 7, 9, 9; stem 3: 2, 2, 3, 3, 5, 6, 7, 7, 8, 8; stem 4: 1, 1, 3, 4, 4, 8; stem 5: 0.\n(b) $60\\%$", "rev_q05.png"),
    (6, 333, "Level 1", "The stem-and-leaf diagram shows the distribution of the ages of the teachers in a kindergarten.\n(a) How many teachers are there?\n(b) How many teachers are aged 25?\n(c) Write down all possible values of $x$.\n(d) Find the percentage of teachers aged over 40.",
     "(a) 20\n(b) 4\n(c) 5, 6\n(d) $10\\%$", "rev_q06.png"),
    (7, 333, "Level 1", "The incomplete back-to-back stem-and-leaf diagram shows the distribution of the heights (in cm) of 15 girls in S.1A. The data beside the diagram show the heights of 15 girls in S.1B.\n(a) Complete the back-to-back stem-and-leaf diagram.\n(b) Is the tallest girl in S.1A or S.1B?\n(c) How many girls are 154 cm tall in total in S.1A and S.1B?\n(d) In which class are the girls taller in general?",
     "(a) S.1B leaves: stem 14: 8; stem 15: 4, 7, 9; stem 16: 2, 4, 5, 8, 8; stem 17: 0, 1, 2, 6.\n(b) S.1B\n(c) 3\n(d) S.1B", "rev_q07.png"),
    (8, 333, "Level 1", "The following incomplete table shows the weights (in g) of 40 fish.\n(a) Complete the above table.\n(b) Find the class width.\n(c) What is the least possible weight of these fish?",
     "(a) 121 – 140: class mark 130.5 g, boundaries 120.5 – 140.5 g, frequency 12; 141 – 160: class mark 150.5 g, boundaries 140.5 – 160.5 g, frequency 19; 161 – 180: class mark 170.5 g, boundaries 160.5 – 180.5 g, frequency 9.\n(b) 20 g\n(c) 120.5 g", "rev_q08.png"),
    (9, 333, "Level 1", "The following incomplete table shows the monthly transportation fees (in $\$) of 40 people.\n(a) Construct a frequency distribution table, showing the class interval, the class boundaries and the frequency of each class.\n(b) Construct the corresponding histogram.",
     "(a) 300.1 – 500.0: boundaries 300.05 – 500.05, frequency 3; 500.1 – 700.0: boundaries 500.05 – 700.05, frequency 16; 700.1 – 900.0: boundaries 700.05 – 900.05, frequency 19; 900.1 – 1100.0: boundaries 900.05 – 1100.05, frequency 2.\n(b) Draw four adjacent bars with the above boundaries and heights 3, 16, 19, 2.", "rev_q09.png"),
    (10, 334, "Level 1", "The histogram shows the ages of the candidates in a Japanese course.\n(a) What is the least possible age of a candidate?\n(b) Find the upper class boundary of the class interval with the highest frequency.\n(c) Find the number of candidates aged not less than 39.5.\n(d) Find the percentage of candidates aged less than 44.5 but not less than 29.5.",
     "(a) 24.5\n(b) 34.5\n(c) 35\n(d) $50\\%$", "rev_q10.png"),
    (11, 334, "Level 1", "The statistical chart shows the average numbers of working hours and the unemployment rates of a city in 2019. The broken line represents the number of working hours and the bars represent the unemployment rate.\n(a) Find the average number of working hours of the city in the 4th quarter of 2019.\n(b) Find the unemployment rate of the city in the 2nd quarter of 2019.\n(c) In which quarter of 2019 was the unemployment rate of the city the lowest?",
     "(a) 11\n(b) $4.6\\%$\n(c) 1st quarter", "rev_q11.png"),
    (12, 334, "Level 1", "The statistical chart shows the average ages of retirement and the life expectancy (in years) in a city in the past. The broken line represents the average age of retirement and the bars represent the life expectancy of men (in brown) and women (in white).\n(a) Describe the trend of the average age of retirement of the city.\n(b) In which year was the life expectancy of both men and women less than 80 years?\n(c) Find the difference in the life expectancy between men and women in 2007.",
     "(a) Increasing\n(b) 1987\n(c) 7 years", "rev_q12.png"),
    (13, 335, "Level 2", "The following data show the scores of 20 students in a test.\n(a) Complete the following frequency distribution tables.\n(b) Find the percentage of students scoring over 75.\n(c) Which of the above frequency distribution tables shows the distribution of the scores more clearly?",
     "(a) Table 1: 36 – 45: 2; 46 – 55: 5; 56 – 65: 6; 66 – 75: 4; 76 – 85: 3. Table 2: 20 – 39: 1; 40 – 59: 8; 60 – 79: 8; 80 – 99: 3.\n(b) $15\\%$\n(c) Table 1", "rev_q13.png"),
    (14, 335, "Level 2", "The stem-and-leaf diagram shows the distribution of the weights (in g) of some tortoises owned by some families. It is given that the difference in the weights between the heaviest and the lightest tortoises is 296 g.\n(a) Find the value of $a$.\n(b) Write down all possible values of $b$.\n(c) Suppose that all tortoises grow up in such a way that their weights will increase by 10 g in the coming year. Find the percentage of tortoises with weights greater than 400 g next year.",
     "(a) 19\n(b) 11, 12, 13, 14\n(c) $50\\%$", "rev_q14.png"),
    (15, 335, "Level 2", "The back-to-back stem-and-leaf diagram shows the distribution of the daily wages (in $\$) of the workers in a company.\n(a) Write down all possible values of $a$, $b$ and $c$.\n(b) Find the percentage of female workers with daily wages not less than $\\$680$.\n(c) Are the daily wages of male workers or female workers higher in general? Explain your answer.",
     "(a) $a: 0, 1$; $b: 7$; $c: 8, 9$\n(b) $24\\%$\n(c) Male workers", "rev_q15.png"),
    (16, 336, "Level 2", "The following table shows the distances travelled (in km) by 80 boy scouts in two hours.\n(a) Find the class mark of the first class interval.\n(b) Find the class width.\n(c) What is the least possible distance that the 8 fastest boy scouts travel?\n(d) Exactly $45\\%$ of the boy scouts cannot complete a certain distance. What is that distance?",
     "(a) 8.95 km\n(b) 4 km\n(c) 18.95 km\n(d) 18.95 km", "rev_q16.png"),
    (17, 336, "Level 2", "The following data show the long jump results (in m) of 24 athletes.\n(a) Construct a frequency distribution table for the data, showing the class interval, the class marks and the frequency, where the first two groups are 4.50 m – 5.49 m and 5.50 m – 6.49 m.\n(b) Construct the corresponding histogram.\n(c) Find the percentage of athletes whose long jump results are at least 7.495 m.",
     "(a) 4.50 – 5.49: class mark 4.995, frequency 4; 5.50 – 6.49: class mark 5.995, frequency 11; 6.50 – 7.49: class mark 6.995, frequency 6; 7.50 – 8.49: class mark 7.995, frequency 3.\n(b) Draw four adjacent bars with boundaries 4.495, 5.495, 6.495, 7.495, 8.495 m and heights 4, 11, 6, 3.\n(c) $12.5\\%$", "rev_q17.png"),
    (18, 336, "Level 2", "The histogram shows the weights (in kg) of some students.\n(a) Find the class mark of the class interval with the highest frequency.\n(b) Complete the corresponding frequency distribution table.\n(c) Find the percentage of students whose weights are less than 60.5 kg but not less than 50.5 kg.\n(d) Suppose that $10\\%$ of the students are classified as overweight. Peter weighs 65 kg. Is Peter overweight? Explain your answer.",
     "(a) 57.5 kg\n(b) 46 – 50: boundaries 45.5 – 50.5, frequency 12; 51 – 55: boundaries 50.5 – 55.5, frequency 44; 56 – 60: boundaries 55.5 – 60.5, frequency 52; 61 – 65: boundaries 60.5 – 65.5, frequency 24; 66 – 70: boundaries 65.5 – 70.5, frequency 18.\n(c) $64\\%$\n(d) No", ["rev_q18a.png", "rev_q18b.png"]),
    (19, 337, "Level 2", "The statistical chart shows the cultivated areas (in hectares), the amounts of local vegetable production (in 1000 tonnes) and the total amounts of vegetable consumption (in 1000 tonnes) of a city in the past 30 years. The broken line represents the cultivated area and the bars represent the amount of production (in grey) and total amount of consumption (in white).\n(a) In which year was the cultivated area the least?\n(b) Find the percentage change in the amount of local vegetable production from 1990 to 2005.\n(c) Describe the trend of the total amount of vegetable consumption.",
     "(a) 2010\n(b) $-75\\%$\n(c) Increasing", "rev_q19.png"),
    (20, 337, "Challenging", "The pie chart shows the scores obtained by 180 students in a test.\n(a) Complete the following frequency distribution table.\n(b) Construct the corresponding histogram.",
     "(a) 1 – 20: class mark 10.5, frequency 10; 21 – 40: class mark 30.5, frequency 45; 41 – 60: class mark 50.5, frequency 30; 61 – 80: class mark 70.5, frequency 75; 81 – 100: class mark 90.5, frequency 20.\n(b) Draw five adjacent bars with boundaries 0.5, 20.5, 40.5, 60.5, 80.5, 100.5 marks and heights 10, 45, 30, 75, 20.", "rev_q20.png"),
]
for qn, pg, lv, st, an, fig in rev:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

rev_mc = [
    (21, 338, "A student is doing a survey on the residential districts of all students in class S.1A. Which of the following is the second stage in statistics?\nA. Analyze the residential districts of all students in class S.1A.\nB. Record the residential districts of all students in class S.1A using a questionnaire.\nC. Present the residential districts of all students in class S.1A using a statistical chart.\nD. Organize the residential districts of all students in class S.1A in a table.", "D", 4, None),
    (22, 338, "Which of the following data are discrete data?\nA. The daily maximum temperatures last month\nB. The numbers of people in 10 minibuses\nC. The daily time spent on the internet by 100 people\nD. The lengths of fish in a fish pond", "B", 2, None),
    (23, 338, "The following incomplete frequency distribution table shows the fares (in $\$) of 50 bus routes. Which class interval has the highest frequency?\nA. $\\$10.0-\\$13.9$\nB. $\\$12.0-\\$15.9$\nC. $\\$14.0-\\$17.9$\nD. $\\$16.0-\\$19.9$", "D", 4, "rev_q23.png"),
    (24, 338, "In a survey, the typing speeds (in words/min) of some clerks are collected. The least and the greatest data are 53 words/min and 103 words/min respectively. In the construction of a stem-and-leaf diagram, how many stem values are there?\nA. 5    B. 6    C. 7    D. 10", "B", 2, None),
    (25, 338, "The stem-and-leaf diagram shows the ages of the candidates in a swimming course. Find the percentage of candidates who are aged 20 or above.\nA. $64\\%$    B. $68\\%$    C. $72\\%$    D. $76\\%$", "C", 3, "rev_q25.png"),
    (26, 338, "The following frequency distribution table shows the weights (in g) of some birds. Find the class mark of the 3rd class interval.\nA. 1099.5 g    B. 1099.75 g    C. 1100 g    D. 1100.5 g", "B", 2, "rev_q26.png"),
    (27, 338, "The following frequency distribution table shows the weights (in g) of some birds. Find the percentage of birds with weights less than 1199.5 g.\nA. $20\\%$    B. $36\\%$    C. $64\\%$    D. $80\\%$", "D", 4, "rev_q26.png"),
    (28, 339, "The histogram shows the volumes (in mL) of drinks in some cups. The number of cups containing at least 207.5 mL of drinks is\nA. 8.    B. 18.    C. 38.    D. 46.", "C", 3, "rev_q28.png"),
    (29, 339, "The histogram shows the volumes (in mL) of drinks in some cups. Which of the following must not be a volume of drink in a cup?\nA. 197.5 mL    B. 198 mL    C. 222 mL    D. 222.5 mL", "D", 4, "rev_q29.png"),
    (30, 339, "The statistical chart shows Martin's weights (in kg) and heights (in m) when he was aged 12 to 15. The broken line represents the weight and the bars represent the height. What are Martin's maximum weight and his corresponding height at that age?\nA. 56.0 kg, 1.73 m\nB. 56.5 kg, 1.72 m\nC. 57.5 kg, 1.67 m\nD. 57.5 kg, 1.73 m", "D", 4, "rev_q30.png"),
    (31, 340, "The stem-and-leaf diagram below shows the distribution of the thicknesses (in mm) of some pieces of cardboard. Find the percentage of cardboard with thicknesses not less than 3.8 mm.\nA. $20\\%$    B. $25\\%$    C. $75\\%$    D. $80\\%$", "B", 2, "rev_q31.png"),
    (32, 340, "The stem-and-leaf diagram below shows the distribution of the heights (in cm) of some students. Which of the following histograms may represent the distribution of their heights?", "B", 2, "rev_q32.png"),
]
for qn, pg, st, an, corr, fig in rev_mc:
    cb.add(K, N, qn, pg, "Multiple-choice", "single_choice", st, an,
           options=["A", "B", "C", "D"], correct=corr, figure=fig)

# ==================== 12.12 Investigation Task (1 - 4) ====================
N = "12.12 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 341, "Investigation Task", "single_choice",
       "[Investigation Task #1] The time spent on revision and the scores in the Science test have",
       "a positive relation", options=["a positive relation", "a negative relation", "no obvious relation"],
       correct=1, figure="inv_q01.png")
cb.add(K, N, 2, 341, "Investigation Task", "short_answer",
       "[Investigation Task #2] Record the weights and heights of 10 classmates and construct a scatter diagram to present the data.",
       "Record 10 ordered pairs (weight, height) of classmates, label the horizontal axis 'Weight (kg)' and the vertical axis 'Height (cm)', then plot each pair as one point on the grid.",
       figure="inv_q02.png")
cb.add(K, N, 3, 341, "Investigation Task", "single_choice",
       "[Investigation Task #3] The weights and the heights have",
       "a positive relation", options=["a positive relation", "a negative relation", "no obvious relation"],
       correct=1)
cb.add(K, N, 4, 341, "Investigation Task", "short_answer",
       "[Investigation Task #4] Using a scatter diagram, we can observe the relation between the data represented by the ________ axis and the ________ axis.",
       "horizontal, vertical")

cb.save("教图 创新数学 1B · Chapter 12 (Statistical Charts (1))", update_manifest=False)
