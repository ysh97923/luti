import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2B", "ch12", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "2B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops: (filename, pdf_page, [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Review Quiz (p295)
    ("fig_rq2_tbl.png", 295, [628, 172, 904, 279]),
    ("fig_rq3.png", 295, [631, 706, 906, 871]),
    # Exercise 12.0 (p296)
    ("fig_ex120_1.png", 296, [145, 172, 688, 222]),
    ("fig_ex120_3.png", 296, [568, 524, 944, 686]),
    ("fig_ex120_4.png", 296, [568, 742, 944, 938]),
    # Concept Check 1-3 (p298, p300)
    ("fig_cc1_tbl.png", 298, [156, 150, 548, 259]),
    ("fig_cc1_graph.png", 298, [560, 110, 935, 306]),
    ("fig_cc2.png", 298, [514, 746, 936, 944]),
    ("fig_cc3.png", 300, [554, 455, 936, 600]),
    # Classwork 12.1 (p299)
    ("fig_cw12_1_graph.png", 299, [624, 154, 906, 306]),
    ("fig_cw12_1_tbl.png", 299, [646, 344, 902, 420]),
    # Classwork 12.2 (p301)
    ("fig_cw12_2.png", 301, [624, 155, 904, 300]),
    # Consolidation 1 (p301-p302)
    ("fig_con1_1_tbl.png", 301, [120, 709, 518, 816]),
    ("fig_con1_1_graph.png", 301, [542, 668, 916, 864]),
    ("fig_con1_2.png", 302, [584, 72, 942, 274]),
    ("fig_con1_3.png", 302, [584, 294, 922, 511]),
    ("fig_con1_4.png", 302, [584, 531, 942, 727]),
    ("fig_con1_5.png", 302, [584, 749, 892, 922]),
    # Exercise 12.1 (p303-p306)
    ("fig_ex121_1.png", 303, [542, 152, 916, 351]),
    ("fig_ex121_2.png", 303, [542, 362, 916, 558]),
    ("fig_ex121_3_tbl.png", 303, [120, 621, 516, 728]),
    ("fig_ex121_4_tbl.png", 303, [120, 811, 516, 940]),
    ("fig_ex121_5_tbl.png", 304, [145, 99, 545, 227]),
    ("fig_ex121_6_tbl.png", 304, [145, 314, 545, 443]),
    ("fig_ex121_7.png", 304, [558, 513, 942, 747]),
    ("fig_ex121_8.png", 304, [522, 767, 942, 926]),
    ("fig_ex121_10.png", 305, [524, 309, 888, 434], [[712, 392, 900, 440]]),
    ("fig_ex121_11.png", 305, [524, 490, 882, 686]),
    ("fig_ex121_12.png", 305, [514, 718, 888, 954]),
    ("fig_ex121_13.png", 306, [584, 72, 922, 281]),
    ("fig_ex121_14.png", 306, [584, 300, 918, 476]),
    ("fig_ex121_15_graph.png", 306, [584, 608, 942, 763]),
    ("fig_ex121_15_sl.png", 306, [595, 780, 914, 902]),
    # Concept Check 4-6 (p307, p309, p311)
    ("fig_cc4.png", 307, [130, 804, 906, 909]),
    ("fig_cc5_tbl.png", 309, [130, 152, 522, 299]),
    ("fig_cc5_graph.png", 309, [542, 102, 906, 332]),
    ("fig_cc6.png", 311, [196, 626, 578, 821]),
    # Classwork 12.3-12.5 (p310, p312, p314)
    ("fig_cw12_3.png", 310, [656, 168, 922, 340]),
    ("fig_cw12_4.png", 312, [656, 155, 932, 316]),
    ("fig_cw12_5.png", 314, [660, 155, 924, 341]),
    # Consolidation 2 (p315-p316)
    ("fig_con2_1.png", 315, [148, 157, 822, 306]),
    ("fig_con2_2.png", 315, [324, 389, 682, 587]),
    ("fig_con2_3.png", 315, [348, 670, 686, 856]),
    ("fig_con2_4.png", 316, [644, 72, 938, 282]),
    # Exercise 12.2 (p316-p320)
    ("fig_ex122_1.png", 316, [145, 435, 775, 565]),
    ("fig_ex122_2_tbl.png", 316, [145, 621, 500, 770]),
    ("fig_ex122_2_graph.png", 316, [602, 582, 942, 793]),
    ("fig_ex122_3.png", 316, [145, 862, 875, 912]),
    ("fig_ex122_4.png", 317, [120, 96, 628, 141]),
    ("fig_ex122_7.png", 317, [222, 598, 552, 811]),
    ("fig_ex122_8.png", 318, [604, 72, 942, 267]),
    ("fig_ex122_9.png", 318, [604, 285, 942, 481]),
    ("fig_ex122_10.png", 318, [604, 498, 902, 694]),
    ("fig_ex122_11.png", 318, [604, 748, 904, 908]),
    ("fig_ex122_12.png", 319, [184, 111, 560, 326]),
    ("fig_ex122_13.png", 319, [576, 441, 918, 650]),
    ("fig_ex122_14.png", 319, [222, 704, 522, 851]),
    ("fig_ex122_15.png", 320, [568, 72, 942, 260]),
    ("fig_ex122_16.png", 320, [602, 284, 932, 448]),
    ("fig_ex122_17.png", 320, [568, 472, 908, 666]),
    ("fig_ex122_18.png", 320, [578, 721, 908, 910]),
    # Concept Check 7 (p322)
    ("fig_cc7_1.png", 322, [218, 134, 838, 180]),
    ("fig_cc7_2.png", 322, [196, 258, 862, 306]),
    ("fig_cc7_3.png", 322, [218, 384, 838, 432]),
    ("fig_cc7_4.png", 322, [354, 514, 702, 624], [[675, 508, 710, 550]]),
    # Classwork 12.6-12.8 (p324-p326)
    ("fig_cw12_6.png", 324, [656, 297, 936, 448]),
    ("fig_cw12_7.png", 325, [652, 155, 882, 353]),
    ("fig_cw12_8.png", 326, [654, 170, 922, 292]),
    # Consolidation 3 (p327)
    ("fig_con3_2.png", 327, [542, 72, 918, 302]),
    ("fig_con3_3.png", 327, [130, 362, 642, 549]),
    ("fig_con3_4.png", 327, [202, 663, 574, 864]),
    # Exercise 12.3 (p328-p332)
    ("fig_ex123_2a.png", 328, [175, 326, 476, 466]),
    ("fig_ex123_2b.png", 328, [542, 326, 722, 464]),
    ("fig_ex123_3.png", 328, [145, 556, 765, 602]),
    ("fig_ex123_4.png", 328, [242, 686, 595, 835]),
    ("fig_ex123_5.png", 329, [542, 72, 918, 267]),
    ("fig_ex123_6.png", 329, [542, 285, 918, 531]),
    ("fig_ex123_7.png", 329, [542, 548, 918, 744]),
    ("fig_ex123_8.png", 329, [542, 763, 826, 956]),
    ("fig_ex123_9.png", 330, [632, 72, 912, 306]),
    ("fig_ex123_10.png", 330, [208, 382, 876, 546]),
    ("fig_ex123_11.png", 330, [390, 671, 702, 892]),
    ("fig_ex123_12.png", 331, [322, 98, 714, 278]),
    ("fig_ex123_13.png", 331, [175, 396, 862, 626]),
    ("fig_ex123_14.png", 331, [542, 726, 918, 956]),
    ("fig_ex123_15.png", 332, [568, 72, 944, 302]),
    ("fig_ex123_16.png", 332, [358, 360, 732, 590]),
    ("fig_ex123_17.png", 332, [173, 722, 582, 789]),
    # Chapter Quiz (p333-p334)
    ("fig_cq_1_4_tbl.png", 333, [172, 212, 480, 322]),
    ("fig_cq_1_4_graph.png", 333, [590, 155, 918, 366]),
    ("fig_cq5.png", 333, [586, 578, 886, 750]),
    ("fig_cq6.png", 333, [120, 792, 718, 839]),
    ("fig_cq7_stem.png", 334, [708, 72, 894, 172]),
    ("fig_cq7_a.png", 334, [168, 128, 372, 224]),
    ("fig_cq7_b.png", 334, [414, 124, 616, 224]),
    ("fig_cq7_c.png", 334, [168, 224, 372, 324]),
    ("fig_cq7_d.png", 334, [414, 224, 616, 324]),
    ("fig_cq8.png", 334, [172, 396, 565, 504]),
    ("fig_cq9.png", 334, [586, 622, 932, 786]),
    ("fig_cq10.png", 334, [602, 804, 922, 934]),
    # Revision Exercise 12 (p335-p342)
    ("fig_rev1.png", 335, [120, 198, 758, 269]),
    ("fig_rev2.png", 335, [332, 329, 704, 489]),
    ("fig_rev3.png", 335, [586, 572, 918, 706]),
    ("fig_rev4.png", 335, [120, 764, 734, 811]),
    ("fig_rev6.png", 336, [358, 264, 732, 424]),
    ("fig_rev7.png", 336, [616, 508, 944, 650]),
    ("fig_rev8a.png", 336, [172, 712, 812, 759]),
    ("fig_rev8b.png", 336, [172, 764, 944, 832]),
    ("fig_rev9.png", 337, [312, 94, 724, 260]),
    ("fig_rev10.png", 337, [634, 352, 918, 528]),
    ("fig_rev11.png", 337, [286, 604, 752, 818]),
    ("fig_rev12.png", 338, [334, 92, 754, 322]),
    ("fig_rev13_tbl.png", 338, [172, 469, 424, 636]),
    ("fig_rev13_graph.png", 338, [440, 462, 906, 675]),
    ("fig_rev14.png", 338, [145, 768, 788, 919]),
    ("fig_rev15.png", 339, [582, 72, 918, 238]),
    ("fig_rev16.png", 339, [582, 258, 878, 452]),
    ("fig_rev17.png", 339, [582, 472, 878, 667]),
    ("fig_rev18.png", 339, [582, 709, 898, 918]),
    ("fig_rev19_21.png", 340, [138, 162, 488, 302]),
    ("fig_rev22_24.png", 340, [126, 728, 502, 940]),
    ("fig_rev25.png", 340, [574, 506, 882, 621]),
    ("fig_rev26_stem.png", 341, [140, 114, 468, 282]),
    ("fig_rev26_a.png", 341, [148, 324, 290, 392]),
    ("fig_rev26_b.png", 341, [342, 318, 486, 392]),
    ("fig_rev26_c.png", 341, [148, 392, 290, 466]),
    ("fig_rev26_d.png", 341, [342, 392, 486, 456]),
    ("fig_rev27_stem.png", 341, [206, 518, 400, 649]),
    ("fig_rev27_a.png", 341, [146, 690, 290, 748]),
    ("fig_rev27_b.png", 341, [340, 684, 486, 748]),
    ("fig_rev27_c.png", 341, [146, 756, 290, 813]),
    ("fig_rev27_d.png", 341, [340, 756, 486, 813]),
    ("fig_rev28.png", 341, [532, 110, 904, 342]),
    ("fig_rev29.png", 342, [145, 146, 816, 296]),
    ("fig_rev30.png", 342, [652, 376, 944, 526]),
    ("fig_rev31.png", 342, [338, 636, 750, 814]),
    # Investigation Task (p343)
    ("fig_inv_swimmers.png", 343, [608, 534, 910, 748]),
]

if __name__ == "__main__":
    only_fixed = "--only" in sys.argv
    fixed_set = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if only_fixed else None
    specs_with_info = []
    for entry in CROPS:
        fname, page, bbox = entry[0], entry[1], entry[2]
        erase_rects = entry[3] if len(entry) > 3 else None
        if fixed_set and fname not in fixed_set:
            continue
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18, erase_rects=erase_rects)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    sheet_prefix = os.path.join(VERIFY_DIR, "verify_ch12_fixed" if only_fixed else "verify_ch12")
    if specs_with_info:
        make_verification_sheets(specs_with_info, sheet_prefix)

cb = ChapterBuilder(
    12,
    "12 Statistical Charts (2)",
    "ch12",
    book_prefix="2B",
    book_name="教图 创新数学【教材 英文版】 2B",
    source_pdf=PDF_PATH,
)

# ==================== 12.01 Review Quiz (1 - 3) ====================
N = "12.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 294, "Review Quiz 1", "short_answer",
       "The test scores of students in S.2A are organized into 3 class intervals $40-59$, $60-79$ and $80-99$. Determine whether each of the following is true or false.\n(a) The class mark of the 1st class interval is $50$.\n(b) The upper class boundary of the 2nd class interval is $79.5$.\n(c) The class width is $19$.",
       "(a) False  (b) True  (c) False", answer_page=344)
cb.add(K, N, 2, 295, "Review Quiz 2", "short_answer",
       "The following table shows the time (in min) spent on doing exercise by $40$ students on a certain day.\n(a) Complete the above table.\n(b) Construct a histogram for the data.",
       "(a) Class mark of $30-49$: $39.5$; Class boundaries of $10-29$: $9.5-29.5$; Time interval of row 3: $50-69$; Frequency of $70-89$: $5$  (b) Draw the histogram with bars of heights $2, 20, 13, 5$ at class marks $19.5, 39.5, 59.5, 79.5$.",
       figure="fig_rq2_tbl.png", answer_page=344)
cb.add(K, N, 3, 295, "Review Quiz 3", "short_answer",
       "The histogram shows the heights (in cm) of some plants.\n(a) How many plants are there?\n(b) Find the percentage of plants with heights less than $14.5\\text{ cm}$ but not less than $10.5\\text{ cm}$.",
       "(a) $80$  (b) $67.5\\%$", figure="fig_rq3.png", answer_page=344)

# ==================== 12.02 Exercise 12.0 (1 - 4) ====================
N = "12.02 Exercise 12.0"
K = "ex12_0"
cb.add(K, N, 1, 296, "Level 1", "short_answer",
       "The following table shows the lengths (in cm) of some metal wires.\n(a) Find the class mark of the class interval with the highest frequency.\n(b) Write down the lower class limit of the class interval with the lowest frequency.\n(c) Find the class width.",
       "(a) $93\\text{ cm}$  (b) $86\\text{ cm}$  (c) $5\\text{ cm}$", figure="fig_ex120_1.png", answer_page=344)
cb.add(K, N, 2, 296, "Level 1", "short_answer",
       "The following data show the weights (in kg) of $30$ puppies:\n$5.4, 3.3, 4.8, 8.4, 7.8, 5.1, 6.3, 7.0, 4.8, 5.2, 4.7, 3.9, 7.1, 5.5, 5.9, 8.2, 6.3, 4.1, 8.5, 5.1, 6.9, 4.7, 5.2, 8.0, 6.7, 4.2, 3.9, 5.7, 6.7, 8.5$.\n(a) Construct a frequency distribution table for the data with $3.1\\text{ kg}-4.0\\text{ kg}$ and $4.1\\text{ kg}-5.0\\text{ kg}$ as the first two class intervals, showing the class interval, the class mark, the class boundaries and the frequency of each class.\n(b) Construct the corresponding histogram. Label the class boundaries on the horizontal axis.",
       "(a) $3.1-4.0$ ($3.55$, $3.05-4.05$, $3$); $4.1-5.0$ ($4.55$, $4.05-5.05$, $6$); $5.1-6.0$ ($5.55$, $5.05-6.05$, $8$); $6.1-7.0$ ($6.55$, $6.05-7.05$, $6$); $7.1-8.0$ ($7.55$, $7.05-8.05$, $3$); $8.1-9.0$ ($8.55$, $8.05-9.05$, $4$)  (b) Draw the histogram with class boundaries $3.05, 4.05, 5.05, 6.05, 7.05, 8.05, 9.05$ and frequencies $3, 6, 8, 6, 3, 4$.", answer_page=344)
cb.add(K, N, 3, 296, "Level 1", "short_answer",
       "The histogram shows the daily expenditures (in $) of some students.\n(a) How many students are there?\n(b) Find the number of students whose daily expenditures are not less than $\\$50.5$.",
       "(a) $50$  (b) $16$", figure="fig_ex120_3.png", answer_page=344)
cb.add(K, N, 4, 296, "Level 2", "short_answer",
       "The histogram shows the scores of a class of students in a Mathematics test.\n(a) Find the number of students in the class.\n(b) It is given that students who score at least $39.5$ marks pass the test. Find the percentage of students who fail the test.\n(c) Someone claims that $25\\%$ of the students must have scored less than $47$ marks. Do you agree? Explain your answer.",
       "(a) $40$  (b) $5\\%$  (c) No", figure="fig_ex120_4.png", answer_page=344)

# ==================== 12.03 Classwork (12.1 - 12.8) ====================
N = "12.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 299, "Classwork 12.1", "short_answer",
       "The frequency polygon shows the weekly expenses (in $) of some students.\n(a) Complete the frequency distribution table below for the above frequency polygon.\n(b) Which class interval has the highest frequency?\n(c) Find the percentage of the students who spent less than $\\$55.5$.\n(d) Peter thinks that the minimum possible expense is $\\$20.5$. Do you agree? Explain your answer.",
       "(a) $26-35$ ($30.5$, $7$); $36-45$ ($40.5$, $12$); $46-55$ ($50.5$, $2$); $56-65$ ($60.5$, $9$)  (b) $\\$36-\\$45$  (c) $70\\%$  (d) No",
       figure=["fig_cw12_1_graph.png", "fig_cw12_1_tbl.png"], title_num="12.1", answer_page=344)
cb.add(K, N, 2, 301, "Classwork 12.2", "short_answer",
       "The two frequency curves show the heights (in cm) of the flowers in garden $A$ and garden $B$.\n(a) Which garden has more flowers taller than $110\\text{ cm}$?\n(b) Which garden has more flowers shorter than $90\\text{ cm}$?\n(c) In which garden are the flowers taller in general? Explain your answer.",
       "(a) Garden $A$  (b) Garden $B$  (c) Garden $A$",
       figure="fig_cw12_2.png", title_num="12.2", answer_page=344)
cb.add(K, N, 3, 310, "Classwork 12.3", "short_answer",
       "The cumulative frequency polygon shows the diameters (in cm) of the metal rings produced by a factory.\n(a) How many metal rings are produced?\n(b) How many metal rings have diameters not shorter than $18.5\\text{ cm}$?\n(c) It is found that the diameters of $36$ metal rings are below standard. Find the standard diameter.",
       "(a) $48$  (b) $6$  (c) $17.5\\text{ cm}$",
       figure="fig_cw12_3.png", title_num="12.3", answer_page=344)
cb.add(K, N, 4, 312, "Classwork 12.4", "short_answer",
       "The cumulative frequency curve shows the lengths (in cm) of $50$ strings.\n(a) Find the number of strings with lengths less than $41.5\\text{ cm}$ but not less than $26.5\\text{ cm}$.\n(b) The longest $40\\%$ of the strings are overlong. Find the minimum possible length of an overlong string.",
       "(a) $8$  (b) $46.5\\text{ cm}$",
       figure="fig_cw12_4.png", title_num="12.4", answer_page=344)
cb.add(K, N, 5, 314, "Classwork 12.5", "short_answer",
       "The cumulative frequency curve shows the lengths (in mm) of some leaves.\n(a) Find the $80$th percentile.\n(b) Find the lower quartile.\n(c) Find the median.",
       "(a) $24.5\\text{ mm}$  (b) $19.5\\text{ mm}$  (c) $22.5\\text{ mm}$",
       figure="fig_cw12_5.png", title_num="12.5", answer_page=344)
cb.add(K, N, 6, 324, "Classwork 12.6", "short_answer",
       "The bar chart shows the numbers of cars in $3$ cities.\n(a) What is the ratio of the heights of the $3$ bars?\n(b) What is the ratio of the numbers of cars in the $3$ cities?\n(c) Does the chart mislead readers? Explain your answer.",
       "(a) $1:2:3$  (b) $2:3:4$  (c) Yes",
       figure="fig_cw12_6.png", title_num="12.6", answer_page=344)
cb.add(K, N, 7, 325, "Classwork 12.7", "short_answer",
       "The statistical chart shows the numbers of laps completed by Mary and Tom in a race.\n(a) In what way does the chart mislead the readers?\n(b) Redraw the chart to present the data appropriately.",
       "(a) The ratio of the areas of the two shoe figures exaggerates the ratio of the actual numbers of laps completed (actual ratio $6:18 = 1:3$, while the figures scale in both width and height, so area ratio is $1:9$).  (b) Redraw the figures with the same width.",
       figure="fig_cw12_7.png", title_num="12.7", answer_page=344)
cb.add(K, N, 8, 326, "Classwork 12.8", "short_answer",
       "The pie charts show the distributions of the monthly expenditures of Mrs. Wong and Mrs. Chan.\n(a) Comment on the following statement: 'Mrs. Wong spent twice as much as Mrs. Chan on food in the monthly expenditure.'\n(b) Suppose that the ratio of the total expenditure of Mrs. Wong to the total expenditure of Mrs. Chan is $2:3$. Find the ratio of the actual expenditure on food of Mrs. Wong to the actual expenditure on food of Mrs. Chan.",
       "(a) Since the actual total monthly expenditures of Mrs. Wong and Mrs. Chan are not given, we cannot conclude that Mrs. Wong spent twice as much as Mrs. Chan on food.  (b) $4:3$",
       figure="fig_cw12_8.png", title_num="12.8", answer_page=344)

# ==================== 12.04 Concept Check (CC1 - CC8) ====================
N = "12.04 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 298, "Concept Check 1", "short_answer",
       "The following frequency distribution table shows the weights (in g) of $35$ different models of mobile phones.\n(a) Complete the table.\n(b) Complete the frequency polygon on the right.",
       "(a) Class marks: $125.5, 135.5, 145.5, 155.5$  (b) Plot $(115.5,0), (125.5,5), (135.5,14), (145.5,9), (155.5,7), (165.5,0)$ and join adjacent points with line segments.",
       figure=["fig_cc1_tbl.png", "fig_cc1_graph.png"], title_num="CC1 #1", answer_page=344)
cb.add(K, N, 2, 298, "Concept Check 2", "short_answer",
       "The histogram shows the hourly wages of some workers. Construct a frequency polygon on the same chart.",
       "Plot the mid-points of the tops of the bars $(37,25), (42,28), (47,22), (52,9), (57,3)$ and end points $(32,0), (62,0)$, and join adjacent points with line segments.",
       figure="fig_cc2.png", title_num="CC2 #1", answer_page=344)
cb.add(K, N, 3, 300, "Concept Check 3", "short_answer",
       "The frequency polygon shows the areas (in $\\text{m}^2$) of some *mini-storages*. Construct the frequency curve for the frequency polygon on the same chart.",
       "Draw a smooth curve passing near the vertices of the frequency polygon, starting at $(0.3,0)$ and ending at $(2.1,0)$.",
       figure="fig_cc3.png", title_num="CC3 #1", answer_page=344)
cb.add(K, N, 4, 307, "Concept Check 4", "short_answer",
       "Complete the following frequency distribution table and the corresponding cumulative frequency table.",
       "Class boundaries: $10.5-15.5$, $15.5-20.5$, $20.5-25.5$; Age less than: $10.5, 15.5, 20.5, 25.5$; Cumulative frequency: $0, 8, 30, 43$.",
       figure="fig_cc4.png", title_num="CC4 #1", answer_page=344)
cb.add(K, N, 5, 309, "Concept Check 5", "short_answer",
       "The following cumulative frequency table shows the capacities (in mL) of some water bottles. Complete the cumulative frequency polygon on the right.",
       "Plot $(299.5,0), (349.5,7), (399.5,12), (449.5,26), (499.5,38), (549.5,40)$ and join adjacent points with line segments.",
       figure=["fig_cc5_tbl.png", "fig_cc5_graph.png"], title_num="CC5 #1", answer_page=344)
cb.add(K, N, 6, 311, "Concept Check 6", "short_answer",
       "The following cumulative frequency polygon shows the weights (in g) of all kittens in a pet shop. Construct a cumulative frequency curve on the same chart.",
       "Draw a smooth curve following the points $(200.5,0), (250.5,9), (300.5,10), (350.5,12), (400.5,16), (450.5,19), (500.5,20)$.",
       figure="fig_cc6.png", title_num="CC6 #1", answer_page=344)
cb.add(K, N, 7, 322, "Concept Check 7", "short_answer",
       "The table below shows the monthly average relative humidity of a city in the first half of 2019. Choose the most suitable statistical chart from: Pie chart / Stem-and-leaf diagram / Broken line graph / Frequency polygon.",
       "Broken line graph", figure="fig_cc7_1.png", title_num="CC7 #1", answer_page=344)
cb.add(K, N, 8, 322, "Concept Check 7", "short_answer",
       "The table below shows the lifetimes of some light bulbs. Choose the most suitable statistical chart from: Bar chart / Broken line graph / Stem-and-leaf diagram / Cumulative frequency polygon.",
       "Cumulative frequency polygon", figure="fig_cc7_2.png", title_num="CC7 #2", answer_page=344)
cb.add(K, N, 9, 322, "Concept Check 7", "short_answer",
       "The table below shows the distribution of Wendy's expenditure in this month. Choose the most suitable statistical chart from: Broken line graph / Pie chart / Histogram / Cumulative frequency curve.",
       "Pie chart", figure="fig_cc7_3.png", title_num="CC7 #3", answer_page=344)
cb.add(K, N, 10, 322, "Concept Check 7", "short_answer",
       "Considering the information in the frequency polygon, suggest one example that matches the information.",
       "Heights (in cm) of S.2 students in a school (or other reasonable answers)",
       figure="fig_cc7_4.png", title_num="CC7 #4", answer_page=344)
cb.add(K, N, 11, 323, "Concept Check 8", "short_answer",
       "Choose an appropriate statistical chart for the situation (from: Bar chart, Broken line graph, Pie chart, Stem-and-leaf diagram, Histogram, Frequency polygon, Cumulative frequency polygon, Combination chart):\nTo observe the change in the price of a *stock* in the last two months.",
       "Broken line graph", title_num="CC8 #1", answer_page=344)
cb.add(K, N, 12, 323, "Concept Check 8", "short_answer",
       "Choose an appropriate statistical chart for the situation (from: Bar chart, Broken line graph, Pie chart, Stem-and-leaf diagram, Histogram, Frequency polygon, Cumulative frequency polygon, Combination chart):\nTo show the average global temperatures and the *carbon dioxide* levels in the air in the past $10$ years on the same statistical chart.",
       "Combination chart", title_num="CC8 #2", answer_page=344)
cb.add(K, N, 13, 323, "Concept Check 8", "short_answer",
       "Choose an appropriate statistical chart for the situation (from: Bar chart, Broken line graph, Pie chart, Stem-and-leaf diagram, Histogram, Frequency polygon, Cumulative frequency polygon, Combination chart):\nTo find the median of the incomes of $1000$ families.",
       "Cumulative frequency polygon", title_num="CC8 #3", answer_page=344)
cb.add(K, N, 14, 323, "Concept Check 8", "short_answer",
       "Choose an appropriate statistical chart for the situation (from: Bar chart, Broken line graph, Pie chart, Stem-and-leaf diagram, Histogram, Frequency polygon, Cumulative frequency polygon, Combination chart):\nTo compare the numbers of sales of different models of *dehumidifiers*.",
       "Bar chart", title_num="CC8 #4", answer_page=344)
cb.add(K, N, 15, 323, "Concept Check 8", "short_answer",
       "Choose an appropriate statistical chart for the situation (from: Bar chart, Broken line graph, Pie chart, Stem-and-leaf diagram, Histogram, Frequency polygon, Cumulative frequency polygon, Combination chart):\nTo find the distribution of the usage of mobile data of $30$ people in a certain month.",
       "Histogram / Frequency polygon", title_num="CC8 #5", answer_page=344)

# ==================== 12.05 Consolidation (1 - 13) ====================
N = "12.05 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 301, "Consolidation 1", "short_answer",
       "The following incomplete frequency distribution table shows the volumes (in mL) of $50$ cups of coffee.\n(a) Complete the table.\n(b) Complete the frequency polygon on the right.",
       "(a) $100-109$ ($104.5$, $15$); $110-119$ ($114.5$, $8$); $120-129$ ($124.5$, $13$); $130-139$ ($134.5$, $14$)  (b) Plot $(94.5,0), (104.5,15), (114.5,8), (124.5,13), (134.5,14), (144.5,0)$ and join adjacent points.",
       figure=["fig_con1_1_tbl.png", "fig_con1_1_graph.png"], title_num="Con1 #1", answer_page=344)
cb.add(K, N, 2, 302, "Consolidation 1", "short_answer",
       "The histogram shows the weights (in kg) of some students' schoolbags. Construct a frequency polygon on the same chart.",
       "Join the mid-points of the tops of the bars $(5.2,18), (5.7,28), (6.2,26), (6.7,34), (7.2,16), (7.7,8)$ and end points $(4.7,0), (8.2,0)$.",
       figure="fig_con1_2.png", title_num="Con1 #2", answer_page=344)
cb.add(K, N, 3, 302, "Consolidation 1", "short_answer",
       "The frequency polygon shows the ages of the teachers in a school.\n(a) What is the class mark of the class interval with the highest frequency?\n(b) Find the number of teachers in the school.\n(c) Construct a frequency curve on the same chart.",
       "(a) $35.5$  (b) $60$  (c) Draw a smooth curve following the frequency polygon from $(15.5,0)$ to $(75.5,0)$.",
       figure="fig_con1_3.png", title_num="Con1 #3", answer_page=344)
cb.add(K, N, 4, 302, "Consolidation 1", "short_answer",
       "The frequency polygon shows the capacities (in mL) of some bottles. It is given that the 2nd class interval is $356\\text{ mL}-455\\text{ mL}$.\n(a) Find the least possible capacity of a bottle.\n(b) A bottle with capacity less than $655.5\\text{ mL}$ but not less than $455.5\\text{ mL}$ is called a standard bottle. Find the percentage of standard bottles.",
       "(a) $255.5\\text{ mL}$  (b) $50\\%$",
       figure="fig_con1_4.png", title_num="Con1 #4", answer_page=344)
cb.add(K, N, 5, 302, "Consolidation 1", "short_answer",
       "The frequency polygons show the scores of two classes, S.2C and S.2D, of students in a Geography examination.\n(a) Find the total number of students in S.2C and S.2D whose scores are at least $74.5$ marks.\n(b) Which class generally performs better in the Geography examination? Explain your answer.",
       "(a) $56$  (b) S.2D",
       figure="fig_con1_5.png", title_num="Con1 #5", answer_page=344)
cb.add(K, N, 6, 315, "Consolidation 2", "short_answer",
       "The following frequency distribution table and cumulative frequency table show the amounts (in $) spent by tourists in a gift shop.\n(a) Complete the tables.\n(b) Construct the corresponding cumulative frequency polygon.",
       "(a) Frequency of $51-70$: $12$; Frequency of $71-90$: $9$. Amount less than: $10.5, 30.5, 50.5, 70.5, 90.5, 110.5$; Cumulative frequency: $0, 2, 9, 21, 30, 35$.  (b) Plot the points and join adjacent points with line segments.",
       figure="fig_con2_1.png", title_num="Con2 #1", answer_page=344)
cb.add(K, N, 7, 315, "Consolidation 2", "short_answer",
       "The cumulative frequency curve shows the selling prices (in $) of $40$ drinks in a store.\n(a) Find the number of drinks with selling prices of at least $\\$27.5$.\n(b) Find the percentage of drinks with selling prices less than $\\$25.5$ but not less than $\\$11.5$.",
       "(a) $14$  (b) $17.5\\%$",
       figure="fig_con2_2.png", title_num="Con2 #2", answer_page=344)
cb.add(K, N, 8, 315, "Consolidation 2", "short_answer",
       "The cumulative frequency polygon shows the scores of a class of students in a Science test. Find\n(a) the lower quartile,\n(b) the median,\n(c) the $70$th percentile,\n(d) the $95$th percentile.",
       "(a) $44.5$  (b) $58.5$  (c) $65.5$  (d) $86.5$",
       figure="fig_con2_3.png", title_num="Con2 #3", answer_page=344)
cb.add(K, N, 9, 316, "Consolidation 2", "short_answer",
       "The cumulative frequency polygons show the waiting times (in min) of passengers at bus stops $A$ and $B$.\n(a) Find the number of passengers whose waiting times are at least $20.5$ minutes at bus stop $B$.\n(b) Find the difference between the numbers of passengers at bus stops $A$ and $B$, whose waiting times are less than $15.5$ minutes.\n(c) Find the percentage of passengers who spent at least $24.5$ minutes to wait for a bus.",
       "(a) $10$  (b) $7$  (c) $10\\%$",
       figure="fig_con2_4.png", title_num="Con2 #4", answer_page=344)
cb.add(K, N, 10, 326, "Consolidation 3", "short_answer",
       "In each of the following situations, suggest a suitable statistical chart to present the data.\n(a) To show the scores of all $30$ students in a test\n(b) To show the sales of different brands of sports shoes\n(c) To show the distribution of the sizes of the documents in a computer\n(d) To show the hourly changes in the body temperature of a patient on a certain day\n(e) To show the proportion of the expenses of a household for rent, food, transport and others\n(f) To find the median of the distribution of the monthly salaries of $500$ staff members in a company",
       "(a) Stem-and-leaf diagram  (b) Bar chart  (c) Histogram / Frequency polygon  (d) Broken line graph  (e) Pie chart  (f) Cumulative frequency polygon",
       title_num="Con3 #1", answer_page=344)
cb.add(K, N, 11, 327, "Consolidation 3", "short_answer",
       "The histogram shows the selling prices (in $) of the books in a bookstore.\n(a) What is the ratio of the height of the leftmost bar to the height of the rightmost bar?\n(b) Find the ratio of the number of books whose selling prices are below $\\$60.5$ to the number of books whose selling prices are not below $\\$90.5$.\n(c) Does the histogram mislead the readers? Explain your answer.",
       "(a) $4:1$  (b) $2:1$  (c) Yes",
       figure="fig_con3_2.png", title_num="Con3 #2", answer_page=344)
cb.add(K, N, 12, 327, "Consolidation 3", "short_answer",
       "A manager of a coffee shop uses the statistical charts to show the sales of coffee and milk tea. The manager claims that the increase in the sales of coffee is higher than that of milk tea. Do you agree? Explain your answer.",
       "Yes",
       figure="fig_con3_3.png", title_num="Con3 #3", answer_page=344)
cb.add(K, N, 13, 327, "Consolidation 3", "short_answer",
       "Referring to the broken line graphs, the spokesperson of bus company $A$ claims that the average fare of the bus routes of bus company $A$ must be cheaper than that of bus company $B$. Do you agree? Explain your answer.",
       "No",
       figure="fig_con3_4.png", title_num="Con3 #4", answer_page=344)

# ==================== 12.06 Exercise 12.1 (1 - 15) ====================
N = "12.06 Exercise 12.1"
K = "ex12_1"
cb.add(K, N, 1, 303, "Warm-up", "short_answer",
       "The histogram shows the distance (in km) travelled by a taxi for the past $50$ routes. Construct a frequency polygon on the same chart.",
       "Join $(5.5,0), (15.5,15), (25.5,10), (35.5,12), (45.5,13), (55.5,0)$ with line segments.",
       figure="fig_ex121_1.png", answer_page=344)
cb.add(K, N, 2, 303, "Warm-up", "short_answer",
       "The frequency polygon shows the thicknesses (in cm) of some wooden boards. Construct a frequency curve on the same chart.",
       "Draw a smooth curve following the frequency polygon from $(2.55,0)$ to $(7.55,0)$.",
       figure="fig_ex121_2.png", answer_page=344)
cb.add(K, N, 3, 303, "Level 1", "short_answer",
       "The following table shows the weights (in g) of some gift packs. Construct a frequency polygon for the data.",
       "Plot $(250.5,0), (350.5,18), (450.5,27), (550.5,21), (650.5,14), (750.5,0)$ and join adjacent points with line segments.",
       figure="fig_ex121_3_tbl.png", answer_page=344)
cb.add(K, N, 4, 303, "Level 1", "short_answer",
       "The following table shows the time (in s) taken for a group of children to solve a riddle. Construct a frequency curve for the data.",
       "Draw a smooth curve through $(2,0), (7,2), (12,9), (17,17), (22,12), (27,5), (32,0)$.",
       figure="fig_ex121_4_tbl.png", answer_page=344)
cb.add(K, N, 5, 304, "Level 1", "short_answer",
       "The following table shows the scores of some students in a history test.\n(a) Complete the frequency distribution table.\n(b) Construct a frequency polygon for the data.",
       "(a) Class marks: $35.5, 45.5, 55.5, 65.5, 75.5$; Class intervals: $31-40, 41-50, 51-60, 61-70, 71-80$  (b) Plot $(25.5,0), (35.5,8), (45.5,4), (55.5,6), (65.5,7), (75.5,5), (85.5,0)$ and join adjacent points.",
       figure="fig_ex121_5_tbl.png", answer_page=344)
cb.add(K, N, 6, 304, "Level 1", "short_answer",
       "The following table shows the lengths (in mm) of $25$ pencils.\n(a) Complete the frequency distribution table.\n(b) Construct a frequency curve for the data.",
       "(a) Length intervals: $50-79, 80-109, 110-139, 140-169, 170-199$; Class marks: $64.5, 94.5, 124.5, 154.5, 184.5$; Frequency of $80-109$: $6$  (b) Draw a smooth curve following $(34.5,0), (64.5,2), (94.5,6), (124.5,5), (154.5,11), (184.5,1), (214.5,0)$.",
       figure="fig_ex121_6_tbl.png", answer_page=344)
cb.add(K, N, 7, 304, "Level 1", "short_answer",
       "The frequency polygon shows the average prices (in $) of the set dinners offered by some restaurants.\n(a) Find the total number of restaurants.\n(b) Find the number of restaurants with an average price of the set dinner that is less than $\\$60.5$.",
       "(a) $22$  (b) $11$", figure="fig_ex121_7.png", answer_page=344)
cb.add(K, N, 8, 304, "Level 1", "short_answer",
       "The frequency polygon shows the long jump records (in m) of a group of athletes. It is given that the first two class intervals are $3.0\\text{ m}-3.4\\text{ m}$ and $3.5\\text{ m}-3.9\\text{ m}$.\n(a) Which class interval has the highest frequency?\n(b) Which two class intervals have the same frequency?",
       "(a) $4.5\\text{ m}-4.9\\text{ m}$  (b) $4.0\\text{ m}-4.4\\text{ m}$ and $5.0\\text{ m}-5.4\\text{ m}$",
       figure="fig_ex121_8.png", answer_page=344)
cb.add(K, N, 9, 305, "Level 2", "short_answer",
       "The following data show the average daily electricity bill (in $) of $30$ families:\n$29, 16, 40, 47, 27, 44, 27, 50, 34, 17, 51, 33, 42, 25, 17, 32, 36, 22, 34, 19, 16, 28, 40, 39, 38, 24, 53, 30, 23, 35$.\n(a) Construct a frequency distribution table for the data with $\\$15-\\$24$ and $\\$25-\\$34$ as the first two class intervals, showing the class interval, the class mark and the frequency of each class.\n(b) Construct the corresponding frequency curve.",
       "(a) $15-24$ ($19.5$, $8$); $25-34$ ($29.5$, $10$); $35-44$ ($39.5$, $8$); $45-54$ ($49.5$, $4$)  (b) Draw a smooth curve through $(9.5,0), (19.5,8), (29.5,10), (39.5,8), (49.5,4), (59.5,0)$.", answer_page=345)
cb.add(K, N, 10, 305, "Level 2", "short_answer",
       "The stem-and-leaf diagram shows the selling prices (in $) of a certain book in different bookstores.\n(a) Construct a frequency distribution table for the data with $\\$30-\\$39$ as the 1st class interval, showing the class interval, the class mark and the frequency of each class.\n(b) Construct the corresponding frequency polygon.\n(c) Find the percentage of bookstores which sell the book at a price of at least $\\$69.5$.",
       "(a) $30-39$ ($34.5$, $4$); $40-49$ ($44.5$, $9$); $50-59$ ($54.5$, $7$); $60-69$ ($64.5$, $3$); $70-79$ ($74.5$, $2$)  (b) Plot the points and join adjacent points.  (c) $8\\%$",
       figure="fig_ex121_10.png", answer_page=345)
cb.add(K, N, 11, 305, "Level 2", "short_answer",
       "The frequency polygon shows the time (in s) taken by some teams to finish a $4\\times 100$-m relay race.\n(a) Find the upper class boundary of the class interval with the highest frequency.\n(b) Find the class width.\n(c) Find the percentage of teams who finish the $4\\times 100$-m relay race in less than $46.95\\text{ s}$ but not less than $40.95\\text{ s}$.",
       "(a) $48.95\\text{ s}$  (b) $2\\text{ s}$  (c) $62.5\\%$", figure="fig_ex121_11.png", answer_page=345)
cb.add(K, N, 12, 305, "Level 2", "short_answer",
       "The frequency polygon shows the pH values of $20$ kinds of drinks. It is given that the 1st class interval is $4.0-4.9$.\n(a) Construct a frequency distribution table for the frequency polygon, showing the class interval, the class mark and the frequency of each class.\n(b) Find the percentage of drinks with pH values not lower than $5.95$.\n(c) A drink is acidic if its pH value is lower than $6.95$. Mary claims that over $90\\%$ of the drinks are acidic. Do you agree? Explain your answer.",
       "(a) $4.0-4.9$ ($4.45$, $2$); $5.0-5.9$ ($5.45$, $7$); $6.0-6.9$ ($6.45$, $8$); $7.0-7.9$ ($7.45$, $3$)  (b) $55\\%$  (c) No",
       figure="fig_ex121_12.png", answer_page=345)
cb.add(K, N, 13, 306, "Level 2", "short_answer",
       "The frequency polygons show the weights (in kg) of students in S.3A. It is given that the 2nd class interval is $46\\text{ kg}-55\\text{ kg}$.\n(a) Find the total number of students weighing less than $65.5\\text{ kg}$.\n(b) Construct a frequency distribution table to present the weights of all students in S.3A, showing the class interval, the class mark and the frequency of each class.\n(c) Construct the frequency polygon for the data in (b) on the same chart.",
       "(a) $46$  (b) $36-45$ ($40.5$, $18$); $46-55$ ($50.5$, $18$); $56-65$ ($60.5$, $10$); $66-75$ ($70.5$, $2$)  (c) Plot $(30.5,0), (40.5,18), (50.5,18), (60.5,10), (70.5,2), (80.5,0)$ and join adjacent points.",
       figure="fig_ex121_13.png", answer_page=345)
cb.add(K, N, 14, 306, "Level 2", "short_answer",
       "The frequency curves show the scores of two groups of players in a competition. The players who score not less than $50$ marks will be promoted to the next stage.\n(a) In which group will all players be promoted to the next stage?\n(b) Which group has more players scoring over $70$ marks?\n(c) Which group of players performs better in the competition? Explain your answer.\n(d) The players who score over $90$ marks will receive gold badges. Peter claims that at least one player in group $Y$ must receive a gold badge. Do you agree? Explain your answer.",
       "(a) Group $Y$  (b) Group $Y$  (c) Group $Y$  (d) No",
       figure="fig_ex121_14.png", answer_page=345)
cb.add(K, N, 15, 306, "Challenging", "short_answer",
       "The frequency polygon shows the amounts (in $) spent by students in S.2A on lunch. It is given that the 1st class interval is $\\$20-\\$29$. The stem-and-leaf diagram shows the amounts (in $) spent by students in S.2B on lunch.\n(a) (i) Construct a frequency distribution table for the frequency polygon, showing the class interval, the class mark and the frequency of each class. (ii) Find the percentage of students in S.2A who spent at least $\\$59.5$ on their lunch.\n(b) (i) Construct a frequency polygon for the data in S.2B on the same chart in (a). (ii) Find the percentage of students in S.2B who spent at least $\\$49.5$ on their lunch.\n(c) Comparing these two classes, which class of students spent more money on their lunch in general? Explain your answer.",
       "(a) (i) $20-29$ ($24.5$, $2$); $30-39$ ($34.5$, $5$); $40-49$ ($44.5$, $6$); $50-59$ ($54.5$, $8$); $60-69$ ($64.5$, $4$)  (ii) $16\\%$  (b) (i) Plot $(14.5,0), (24.5,8), (34.5,6), (44.5,5), (54.5,4), (64.5,2), (74.5,0)$  (ii) $24\\%$  (c) S.2A",
       figure=["fig_ex121_15_graph.png", "fig_ex121_15_sl.png"], answer_page=345)

# ==================== 12.07 Exercise 12.2 (1 - 18) ====================
N = "12.07 Exercise 12.2"
K = "ex12_2"
cb.add(K, N, 1, 316, "Warm-up", "short_answer",
       "Fill in the blanks in the cumulative frequency table.",
       "Cumulative frequencies: $0, 11, 16, 25, 40$ (for data less than $40.5, 50.5, 60.5, 70.5, 80.5$); Data less than values: $60.5, 70.5, 80.5$.",
       figure="fig_ex122_1.png", answer_page=345)
cb.add(K, N, 2, 316, "Warm-up", "short_answer",
       "The cumulative frequency table shows the weights (in kg) of $40$ watermelons. Complete the cumulative frequency polygon on the right.",
       "Plot $(1.45,0), (1.95,8), (2.45,16), (2.95,29), (3.45,36), (3.95,40)$ and join adjacent points with line segments.",
       figure=["fig_ex122_2_tbl.png", "fig_ex122_2_graph.png"], answer_page=345)
cb.add(K, N, 3, 316, "Level 1", "short_answer",
       "The following table shows the capacities (in mL) of some bottles.\n(a) Construct the corresponding cumulative frequency table.\n(b) Construct a cumulative frequency polygon for the data.",
       "(a) Capacity less than (mL): $299.5, 349.5, 399.5, 449.5, 499.5, 549.5$; Cumulative frequency: $0, 7, 12, 26, 38, 40$  (b) Plot the points and join adjacent points with line segments.",
       figure="fig_ex122_3.png", answer_page=345)
cb.add(K, N, 4, 317, "Level 1", "short_answer",
       "The following table shows the scores obtained by some students in a quiz.\n(a) Construct the corresponding cumulative frequency table.\n(b) Construct a cumulative frequency curve for the data.",
       "(a) Score less than: $24.5, 39.5, 54.5, 69.5, 84.5$; Cumulative frequency: $0, 2, 14, 22, 25$  (b) Draw a smooth curve through the points.",
       figure="fig_ex122_4.png", answer_page=345)
cb.add(K, N, 5, 317, "Level 1", "short_answer",
       "The daily expenditures (in $) of $20$ students are shown below:\n$40, 40, 40, 42, 43, 44, 45, 45, 53, 54, 55, 57, 58, 60, 60, 65, 76, 78, 81, 88$.\n(a) Construct a frequency distribution table for the data with $\\$40-\\$49$ and $\\$50-\\$59$ as the first two class intervals, showing the class interval and the frequency of each class.\n(b) Construct the corresponding cumulative frequency table.\n(c) Construct a cumulative frequency polygon for the data.",
       "(a) $40-49$ ($8$); $50-59$ ($5$); $60-69$ ($3$); $70-79$ ($2$); $80-89$ ($2$)  (b) Less than: $39.5, 49.5, 59.5, 69.5, 79.5, 89.5$; CF: $0, 8, 13, 16, 18, 20$  (c) Plot and join adjacent points.", answer_page=345)
cb.add(K, N, 6, 317, "Level 1", "short_answer",
       "The weights (in g) of sugar in $24$ kinds of juice are shown below:\n$33, 58, 54, 36, 64, 59, 40, 38, 50, 61, 67, 55, 61, 63, 74, 46, 41, 63, 60, 58, 43, 39, 74, 62$.\n(a) Construct a frequency distribution table for the data with $30\\text{ g}-39\\text{ g}$ and $40\\text{ g}-49\\text{ g}$ as the first two class intervals, showing the class interval and the frequency of each class.\n(b) Construct the corresponding cumulative frequency table.\n(c) Construct a cumulative frequency curve for the data.",
       "(a) $30-39$ ($4$); $40-49$ ($4$); $50-59$ ($6$); $60-69$ ($8$); $70-79$ ($2$)  (b) Less than: $29.5, 39.5, 49.5, 59.5, 69.5, 79.5$; CF: $0, 4, 8, 14, 22, 24$  (c) Draw a smooth curve through the points.", answer_page=345)
cb.add(K, N, 7, 317, "Level 1", "short_answer",
       "The cumulative frequency polygon shows the weights (in kg) of a group of people.\n(a) Write down the total number of people in the group.\n(b) Find the number of people whose weights are less than $58.5\\text{ kg}$.\n(c) $24$ people weigh at least $y\\text{ kg}$. Find the value of $y$.",
       "(a) $40$  (b) $34$  (c) $45.5$", figure="fig_ex122_7.png", answer_page=345)
cb.add(K, N, 8, 318, "Level 1", "short_answer",
       "The cumulative frequency curve shows the average speeds (in km/h) of some cars on a road.\n(a) If $10$ cars are *charged for speeding*, find the speed limit of the road.\n(b) Find the percentage of cars with speeds lower than $70.5\\text{ km/h}$ but not lower than $60.5\\text{ km/h}$.",
       "(a) $90.5\\text{ km/h}$  (b) $20\\%$", figure="fig_ex122_8.png", answer_page=345)
cb.add(K, N, 9, 318, "Level 1", "short_answer",
       "The cumulative frequency polygon shows the results (in s) of some athletes in $50$-m freestyle swimming. Find\n(a) the $20$th percentile,\n(b) the $70$th percentile,\n(c) the upper quartile.",
       "(a) $40.45\\text{ s}$  (b) $49.45\\text{ s}$  (c) $49.95\\text{ s}$", figure="fig_ex122_9.png", answer_page=345)
cb.add(K, N, 10, 318, "Level 1", "short_answer",
       "The cumulative frequency curve shows the thicknesses (in mm) of some Mathematics books. Find\n(a) the lower quartile,\n(b) the median,\n(c) the $85$th percentile.",
       "(a) $40\\text{ mm}$  (b) $45\\text{ mm}$  (c) $55\\text{ mm}$", figure="fig_ex122_10.png", answer_page=345)
cb.add(K, N, 11, 318, "Level 2", "short_answer",
       "The cumulative frequency curve shows the Body Mass Indices (in $\\text{kg/m}^2$) of some patients.\n(a) Find the number of patients with Body Mass Indices below $24.5\\text{ kg/m}^2$.\n(b) The Body Mass Indices of $20\\%$ of the patients are below $24.5\\text{ kg/m}^2$ but not below $x\\text{ kg/m}^2$. Find the value of $x$.",
       "(a) $30$  (b) $16.5$", figure="fig_ex122_11.png", answer_page=345)
cb.add(K, N, 12, 319, "Level 2", "short_answer",
       "The cumulative frequency polygon shows the time (in min) of some students to complete a typing test.\n(a) The $12$ fastest students will receive a certification. If Mary could not receive the certification, find her minimum possible completion time for the typing test.\n(b) Peter completed the typing test in $6.95\\text{ min}$. Would he be one of the top $60\\%$ who typed most quickly? Explain your answer.",
       "(a) $6.45\\text{ min}$  (b) No", figure="fig_ex122_12.png", answer_page=345)
cb.add(K, N, 13, 319, "Level 2", "short_answer",
       "The cumulative frequency curve shows the distances (in km) that $400$ people run in $5$ minutes.\n(a) Find the $85$th percentile.\n(b) Jimmy runs $1.27\\text{ km}$ in $5$ minutes. He claims that his record lies between the $70$th and $85$th percentiles. Do you agree? Explain your answer.",
       "(a) $1.3\\text{ km}$  (b) Yes", figure="fig_ex122_13.png", answer_page=345)
cb.add(K, N, 14, 319, "Level 2", "short_answer",
       "The frequency polygon shows the monthly incomes (in $\\$1000$) of some families.\n(a) Construct the corresponding frequency distribution table with $\\$13\\,000-\\$17\\,000$ and $\\$18\\,000-\\$22\\,000$ as the first two class intervals, showing the class interval, the class boundaries and the frequency of each class.\n(b) Construct a cumulative frequency polygon for the data.",
       "(a) $13\\,000-17\\,000$ ($12\\,500-17\\,500$, $9$); $18\\,000-22\\,000$ ($17\\,500-22\\,500$, $6$); $23\\,000-27\\,000$ ($22\\,500-27\\,500$, $13$); $28\\,000-32\\,000$ ($27\\,500-32\\,500$, $15$)  (b) Plot $(12\\,500,0), (17\\,500,9), (22\\,500,15), (27\\,500,28), (32\\,500,43)$ and join adjacent points.",
       figure="fig_ex122_14.png", answer_page=345)
cb.add(K, N, 15, 320, "Level 2", "short_answer",
       "The cumulative frequency polygon shows the time (in min) spent by some students on revision yesterday.\n(a) Construct the corresponding cumulative frequency table.\n(b) Construct a frequency distribution table for the data with $46\\text{ min}-50\\text{ min}$ and $51\\text{ min}-55\\text{ min}$ as the first two class intervals, showing the class interval, the class mark and the frequency of each class.\n(c) Construct the corresponding frequency polygon.",
       "(a) Less than: $45.5, 50.5, 55.5, 60.5, 65.5, 70.5, 75.5, 80.5$; CF: $0, 5, 12, 28, 34, 37, 38, 40$  (b) $46-50$ ($48$, $5$); $51-55$ ($53$, $7$); $56-60$ ($58$, $16$); $61-65$ ($63$, $6$); $66-70$ ($68$, $3$); $71-75$ ($73$, $1$); $76-80$ ($78$, $2$)  (c) Plot and join adjacent points.",
       figure="fig_ex122_15.png", answer_page=345)
cb.add(K, N, 16, 320, "Level 2", "short_answer",
       "The stem-and-leaf diagram shows the amounts (in $) saved by a class of students on a certain day.\n(a) Construct a cumulative frequency polygon for the data with $\\$30-\\$39$ and $\\$40-\\$49$ as the first two class intervals.\n(b) Find the upper quartile from the cumulative frequency polygon in (a).",
       "(a) Plot $(29.5,0), (39.5,1), (49.5,3), (59.5,8), (69.5,13), (79.5,21), (89.5,26), (99.5,29)$ and join adjacent points.  (b) $\\$81.5$",
       figure="fig_ex122_16.png", answer_page=345)
cb.add(K, N, 17, 320, "Level 2", "short_answer",
       "The histogram shows the ages of the members in a committee.\n(a) Construct a cumulative frequency polygon for the data.\n(b) Refer to the cumulative frequency polygon in (a). (i) How many members are aged below $45.5$ but not below $28.5$? (ii) Find the $20$th percentile.",
       "(a) Plot $(10.5,0), (20.5,5), (30.5,15), (40.5,33), (50.5,47), (60.5,50)$ and join adjacent points.  (b) (i) $27$  (ii) $25.5$",
       figure="fig_ex122_17.png", answer_page=345)
cb.add(K, N, 18, 320, "Challenging", "short_answer",
       "The cumulative frequency curves show the scores of two teams of athletes, $A$ and $B$, in a diving competition.\n(a) How many times do the two teams dive in total?\n(b) A dive is 'satisfactory' if the score is not below $8$ marks. Find the percentage of 'satisfactory' dives of each team.\n(c) Find the upper quartile of each distribution.\n(d) Which team performed better in general? Explain your answer.",
       "(a) $76$  (b) Team $A$: $25\\%$, team $B$: $50\\%$  (c) Team $A$: $8$ marks, team $B$: $9$ marks  (d) Team $B$",
       figure="fig_ex122_18.png", answer_page=345)

# ==================== 12.08 Exercise 12.3 (1 - 17) ====================
N = "12.08 Exercise 12.3"
K = "ex12_3"
cb.add(K, N, 1, 328, "Warm-up", "short_answer",
       "Match the following data with the suitable statistical chart (Pie chart / Frequency polygon / Back-to-back stem-and-leaf diagram / Bar chart).\n(a) Distribution of the heights of $50$ trees\n(b) Distribution of the numbers of pets owned\n(c) Proportion of different nationalities of the citizens in a city\n(d) Distribution of the exam results of students in classes 2A and 2B",
       "(a) Frequency polygon  (b) Bar chart  (c) Pie chart  (d) Back-to-back stem-and-leaf diagram", answer_page=346)
cb.add(K, N, 2, 328, "Warm-up", "short_answer",
       "Determine whether each of the following statistical charts has misled the readers.\n(a) 'More foreigners like to visit theme park $A$.'\n(b) 'The number of girls is $3$ times that of boys.'",
       "(a) Yes  (b) No", figure=["fig_ex123_2a.png", "fig_ex123_2b.png"], answer_page=346)
cb.add(K, N, 3, 328, "Level 1", "short_answer",
       "The following table shows the annual income (in $\\$10\\,000$) of Mr. Chan from $2014$ to $2018$.\n(a) Suggest a suitable statistical chart to present the data.\n(b) Construct the statistical chart suggested in (a).",
       "(a) Broken line graph  (b) Construct a broken line graph with years $2014-2018$ on the horizontal axis and incomes $21, 24, 25, 28, 32$ (in $\\$10\\,000$) on the vertical axis.",
       figure="fig_ex123_3.png", answer_page=346)
cb.add(K, N, 4, 328, "Level 1", "short_answer",
       "The following table shows the time (in min) that Eric took to have dinner.\n(a) Suggest a suitable statistical chart to present the data.\n(b) Construct the statistical chart suggested in (a).",
       "(a) Cumulative frequency polygon  (b) Plot $(5.5,0), (15.5,2), (25.5,5), (35.5,11), (45.5,18), (55.5,25)$ and join adjacent points.",
       figure="fig_ex123_4.png", answer_page=346)
cb.add(K, N, 5, 329, "Level 1", "short_answer",
       "The bar chart shows the monthly sales (in thousand bottles) of different brands of apple juice.\n(a) Find the ratio of the heights of the three bars.\n(b) Find the ratio of the numbers of sales of these three brands.\n(c) Does the chart mislead the readers? Explain your answer.",
       "(a) $2:3:6$  (b) $4:5:8$  (c) Yes", figure="fig_ex123_5.png", answer_page=346)
cb.add(K, N, 6, 329, "Level 1", "short_answer",
       "The histogram shows the lengths (in cm) of fish in a supermarket.\n(a) Find the ratio of the height of the leftmost bar to the height of the rightmost bar.\n(b) Find the ratio of the number of fish whose lengths are less than $24.5\\text{ cm}$ to the number of fish whose lengths are not less than $54.5\\text{ cm}$.\n(c) Does the chart mislead the readers? Explain your answer.",
       "(a) $1:2$  (b) $17:19$  (c) Yes", figure="fig_ex123_6.png", answer_page=346)
cb.add(K, N, 7, 329, "Level 1", "short_answer",
       "The statistical chart shows the number of customers (in thousands) in a restaurant in $2016$ and $2017$.\n(a) Find the ratio of the number of customers in $2016$ to the number of customers in $2017$.\n(b) Find the ratio of the areas of the two figures.\n(c) Does the chart mislead the readers? If it does, redraw the chart to present the data appropriately.",
       "(a) $1:2$  (b) $1:6$  (c) Yes", figure="fig_ex123_7.png", answer_page=346)
cb.add(K, N, 8, 329, "Level 1", "short_answer",
       "The histogram shows the ages of patients in a clinic on a certain day.\n(a) In what way does the chart mislead the readers?\n(b) Find the percentage of patients who are aged below $30.5$.",
       "(a) The class widths are not equal ($20.5-30.5$ has width $10$, while $30.5-50.5$ has width $20$), so the areas of the bars do not represent the frequencies proportionally.  (b) $25\\%$",
       figure="fig_ex123_8.png", answer_page=346)
cb.add(K, N, 9, 330, "Level 1", "short_answer",
       "The broken line graph shows the profits (in thousand dollars) of a company from $2014$ to $2017$.\n(a) The manager of the company claims that the percentage increase in the profit of the company among these $4$ years is $300\\%$. Do you agree? Explain your answer.\n(b) State the misleading features in the chart.",
       "(a) No  (b) The vertical axis does not start from $0$ (it starts from $40$), which exaggerates the increase in profit.",
       figure="fig_ex123_9.png", answer_page=346)
cb.add(K, N, 10, 330, "Level 2", "short_answer",
       "The pie chart and the cumulative frequency polygon show the heights (in cm) of some plants in a garden. Choose a suitable statistical chart to find\n(a) the $80$th percentile,\n(b) the percentage of plants whose heights lie between $26\\text{ cm}$ and $40\\text{ cm}$ inclusively,\n(c) the percentage of plants with heights not less than $33\\text{ cm}$.",
       "(a) $35.5\\text{ cm}$  (b) $80\\%$  (c) $35\\%$", figure="fig_ex123_10.png", answer_page=346)
cb.add(K, N, 11, 330, "Level 2", "short_answer",
       "The following bar chart shows the monthly income (in million dollars) of a company.\n(a) Is the monthly income in April twice as much as in January? Explain your answer.\n(b) Someone claims that the monthly income has a sudden increase. Do you agree? Explain your answer.",
       "(a) Yes  (b) No", figure="fig_ex123_11.png", answer_page=346)
cb.add(K, N, 12, 331, "Level 2", "short_answer",
       "The pie charts show the distributions of the favourite sports of the students in town $A$ and town $B$.\n(a) Comment on the following statement: 'The number of students who like basketball in town $A$ is less than that in town $B$.'\n(b) It is given that the ratio of the number of students who like basketball in town $A$ to that in town $B$ is $3:1$. Find the ratio of the number of students in town $A$ to the number of students in town $B$.",
       "(a) Since the total numbers of students in towns $A$ and $B$ are unknown, the statement may not be true.  (b) $6:1$",
       figure="fig_ex123_12.png", answer_page=346)
cb.add(K, N, 13, 331, "Level 2", "short_answer",
       "The broken line graphs show the sales of two brands $X$ and $Y$.\n(a) Find the percentage increase in the sales of brand $X$ from $2014$ to $2018$.\n(b) Someone claims that during the period $2014$ to $2018$, the percentage increases in the sales of both brands are the same. Do you agree? Explain your answer.\n(c) Suggest a way to correct the misunderstanding caused by the above charts.",
       "(a) $400\\%$  (b) No  (c) Use the same scale and start both vertical axes at $0$ (or draw both line graphs on the same chart).",
       figure="fig_ex123_13.png", answer_page=346)
cb.add(K, N, 14, 331, "Level 2", "short_answer",
       "The statistical chart shows the number of visitors to a museum in the second half of a year.\n(a) Find the number of visitors in September.\n(b) The manager of the museum claims that the number of visitors in each month is increasing from July to December. Do you agree? Explain your answer.",
       "(a) $180\\,000$  (b) No", figure="fig_ex123_14.png", answer_page=346)
cb.add(K, N, 15, 332, "Level 2", "short_answer",
       "The statistical chart shows Susan's daily usage of mobile data in the past $6$ days. Someone claims that Susan used $400\\text{ MB}$ of mobile data every day. Do you agree? Explain your answer.",
       "No", figure="fig_ex123_15.png", answer_page=346)
cb.add(K, N, 16, 332, "Level 2", "short_answer",
       "The manager of a swimming club uses the following histogram to show that the training programme can help $150$ members to improve their performance in the $100$-m swim. The manager claims that more than half of the members' time reduction in the $100$-m swim are at least $2.95\\text{ s}$ after joining the training programme. Do you agree? Explain your answer.",
       "No", figure="fig_ex123_16.png", answer_page=346)
cb.add(K, N, 17, 332, "Challenging", "short_answer",
       "The following table shows the percentage increases in the annual expenditures of Alex and Betty from $2016$ to $2018$.\n(a) Suggest a suitable statistical chart to present the data.\n(b) Construct the statistical chart suggested in (a).\n(c) (i) Someone claims that the annual expenditure of Alex decreased from $2016$ to $2018$. Do you agree? Explain your answer. (ii) Someone claims that the increase in Betty's annual expenditure must be twice of Alex's in $2018$. Do you agree? Explain your answer.",
       "(a) Broken line graph  (b) Construct the broken line graphs for Alex and Betty from $2016$ to $2018$.  (c) (i) No  (ii) No",
       figure="fig_ex123_17.png", answer_page=346)

# ==================== 12.09 Chapter Quiz (1 - 10) ====================
N = "12.09 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 333, "True/False", "short_answer",
       "The frequency distribution table and the corresponding cumulative frequency polygon show the ages of members in a group. Determine whether the statement is true or false:\nThe class boundaries of the class interval with the highest frequency is $39.5-44.5$.",
       "True", figure=["fig_cq_1_4_tbl.png", "fig_cq_1_4_graph.png"], answer_page=346)
cb.add(K, N, 2, 333, "True/False", "short_answer",
       "The frequency distribution table and the corresponding cumulative frequency polygon show the ages of members in a group. Determine whether the statement is true or false:\nThere are $40$ members in the group.",
       "False", figure=["fig_cq_1_4_tbl.png", "fig_cq_1_4_graph.png"], answer_page=346)
cb.add(K, N, 3, 333, "True/False", "short_answer",
       "The frequency distribution table and the corresponding cumulative frequency polygon show the ages of members in a group. Determine whether the statement is true or false:\nThe $60$th percentile is $37$.",
       "False", figure=["fig_cq_1_4_tbl.png", "fig_cq_1_4_graph.png"], answer_page=346)
cb.add(K, N, 4, 333, "True/False", "short_answer",
       "The frequency distribution table and the corresponding cumulative frequency polygon show the ages of members in a group. Determine whether the statement is true or false:\nThere are $12$ members with ages less than $34.5$.",
       "True", figure=["fig_cq_1_4_tbl.png", "fig_cq_1_4_graph.png"], answer_page=346)
cb.add(K, N, 5, 333, "MC", "single_choice",
       "The frequency curves show the heights (in cm) of plants in two gardens $P$ and $Q$. Which of the following may NOT be true?",
       "D",
       options=[
           "The heights of all plants in the two gardens are less than $55.5\\text{ cm}$.",
           "The heights of all plants in garden $P$ are not less than $15.5\\text{ cm}$.",
           "The heights of all plants in garden $Q$ are not less than $25.5\\text{ cm}$.",
           "The numbers of plants in gardens $P$ and $Q$ are the same.",
       ],
       correct=[4], figure="fig_cq5.png", answer_page=346)
cb.add(K, N, 6, 333, "MC", "single_choice",
       "The following table shows the thicknesses (in cm) of $100$ books on a bookshelf. Which of the following is the most suitable to present the above data?",
       "A",
       options=["Histogram", "Stem-and-leaf diagram", "Broken line graph", "Combination chart"],
       correct=[1], figure="fig_cq6.png", answer_page=346)
cb.add(K, N, 7, 334, "MC", "single_choice",
       "The frequency polygon shows the durations (in min) of speeches given by some students. If the data are presented in a cumulative frequency curve, which of the following should be obtained?",
       "B",
       options=["", "", "", ""],
       correct=[2],
       figure="fig_cq7_stem.png",
       option_figures=["fig_cq7_a.png", "fig_cq7_b.png", "fig_cq7_c.png", "fig_cq7_d.png"],
       answer_page=346)
cb.add(K, N, 8, 334, "Conventional", "short_answer",
       "The following table shows the weights (in g) of $40$ potatoes.\n(a) Find the value of $x$.\n(b) Complete the table.\n(c) Construct the corresponding frequency polygon on the graph paper.",
       "(a) $6$  (b) Class marks: $225.5, 275.5, 325.5, 375.5$; Interval 3: $301-350$; Interval 4: $351-400$  (c) Plot $(175.5,0), (225.5,8), (275.5,6), (325.5,14), (375.5,12), (425.5,0)$ and join adjacent points.",
       figure="fig_cq8.png", answer_page=346)
cb.add(K, N, 9, 334, "Conventional", "short_answer",
       "The frequency polygon shows the amounts (in $) spent on a haircut by all teachers in a school.\n(a) Find the total number of teachers in the school.\n(b) Find the percentage of teachers who spent less than $\\$134.5$ but not less than $\\$94.5$ on a haircut.",
       "(a) $60$  (b) $50\\%$", figure="fig_cq9.png", answer_page=346)
cb.add(K, N, 10, 334, "Conventional", "short_answer",
       "The cumulative frequency curve shows the monthly salaries (in $\\$1000$) of the staff members in a company.\n(a) (i) Find the median. (ii) Find the $70$th percentile.\n(b) A bonus will be given to staff members with a monthly salary less than $\\$15\\,000$. The manager of the company claims that less than $70\\%$ of the staff members can receive bonuses. Do you agree? Explain your answer.",
       "(a) (i) $\\$14\\,000$  (ii) $\\$15\\,400$  (b) Yes", figure="fig_cq10.png", answer_page=346)

# ==================== 12.10 Revision Exercise 12 (1 - 31) ====================
N = "12.10 Revision Exercise 12"
K = "rev_ex12"
cb.add(K, N, 1, 335, "Level 1", "short_answer",
       "The following table shows the volumes (in $\\text{cm}^3$) of $48$ boxes. Complete the table and construct the corresponding frequency polygon.",
       "Class marks: $8, 13, 18, 23, 28, 33$; Intervals: $21-25, 26-30, 31-35$; Frequency of $26-30$: $7$. Plot $(3,0), (8,5), (13,6), (18,11), (23,16), (28,7), (33,3), (38,0)$ and join adjacent points.",
       figure="fig_rev1.png", answer_page=346)
cb.add(K, N, 2, 335, "Level 1", "short_answer",
       "The frequency polygon shows the time (in min) spent on training by some athletes.\n(a) How many athletes are there?\n(b) Find the class boundaries of the class interval with the highest frequency.\n(c) Find the number of athletes who spent less than $55.5$ minutes but not less than $45.5$ minutes on training.",
       "(a) $49$  (b) $40.5\\text{ min}-45.5\\text{ min}$  (c) $22$", figure="fig_rev2.png", answer_page=346)
cb.add(K, N, 3, 335, "Level 1", "short_answer",
       "The frequency curves show the daily average air temperatures (in $^\\circ\\text{C}$) of two cities, $A$ and $B$, in June. Which city has a higher air temperature in June in general? Explain your answer.",
       "City $B$", figure="fig_rev3.png", answer_page=346)
cb.add(K, N, 4, 335, "Level 1", "short_answer",
       "The following table shows the scores of a basketball team in the last $40$ games.\n(a) Construct the corresponding cumulative frequency table.\n(b) Construct the corresponding cumulative frequency polygon.",
       "(a) Score less than: $39.5, 44.5, 49.5, 54.5, 59.5, 64.5, 69.5$; CF: $0, 3, 10, 22, 32, 38, 40$  (b) Plot the points and join adjacent points.",
       figure="fig_rev4.png", answer_page=346)
cb.add(K, N, 5, 336, "Level 1", "short_answer",
       "The following data show the lifetimes (in h) of some light bulbs:\n$437, 503, 627, 489, 509, 369, 650, 530, 530, 354, 677, 356, 444, 455, 648, 528, 635, 530, 460, 517, 524, 528, 643, 440$.\n(a) Construct a frequency distribution table for the data with $300\\text{ h}-399\\text{ h}$ as the first class interval, showing the class interval, the class boundaries and the frequency of each class.\n(b) Construct the corresponding cumulative frequency table.\n(c) Construct the corresponding cumulative frequency curve.",
       "(a) $300-399$ ($299.5-399.5$, $3$); $400-499$ ($399.5-499.5$, $6$); $500-599$ ($499.5-599.5$, $9$); $600-699$ ($599.5-699.5$, $6$)  (b) Less than: $299.5, 399.5, 499.5, 599.5, 699.5$; CF: $0, 3, 9, 18, 24$  (c) Draw a smooth curve through the points.", answer_page=346)
cb.add(K, N, 6, 336, "Level 1", "short_answer",
       "The cumulative frequency curve shows the sleep durations (in h) of all patients in a *ward* last night.\n(a) Find the median.\n(b) If $10$ patients slept less than $k$ hours last night, find the value of $k$.\n(c) Find the number of patients who slept at least $9$ hours last night.",
       "(a) $7.8\\text{ h}$  (b) $7.4$  (c) $2$", figure="fig_rev6.png", answer_page=346)
cb.add(K, N, 7, 336, "Level 1", "short_answer",
       "The cumulative frequency polygon shows the diameters (in mm) of some marbles.\n(a) Find the $40$th percentile.\n(b) Find the minimum possible diameter of the largest $20$ marbles.\n(c) Find the percentage of marbles with diameters that are shorter than $15.5\\text{ mm}$.",
       "(a) $13.5\\text{ mm}$  (b) $16.5\\text{ mm}$  (c) $75\\%$", figure="fig_rev7.png", answer_page=346)
cb.add(K, N, 8, 336, "Level 1", "short_answer",
       "Suggest a suitable statistical chart for each of the following data or situations.\n(a) Favourite subject percentage table\n(b) Monthly average air temperature and average relative humidity table\n(c) To show the population of a certain city in the past $5$ years\n(d) To show the areas of $30$ paper cards",
       "(a) Pie chart  (b) Combination chart  (c) Broken line graph  (d) Histogram / Frequency polygon",
       figure=["fig_rev8a.png", "fig_rev8b.png"], answer_page=346)
cb.add(K, N, 9, 337, "Level 1", "short_answer",
       "The pie charts show the favourite outdoor activities among the teenagers in two regions.\n(a) Among the above five outdoor activities, is outdoor activity $C$ the most popular in both regions? Explain your answer.\n(b) A researcher claims that the number of teenagers who like outdoor activity $A$ in both regions must be the same. Do you agree? Explain your answer.",
       "(a) Yes  (b) No", figure="fig_rev9.png", answer_page=346)
cb.add(K, N, 10, 337, "Level 1", "short_answer",
       "The statistical chart shows the annual sales of product $X$ from $2015$ to $2018$.\n(a) Find the ratio of the heights of the four figures.\n(b) Find the ratio of the four annual sales of product $X$ from $2015$ to $2018$.\n(c) Does the chart mislead the readers? Explain your answer.",
       "(a) $1:3:4:6$  (b) $4:6:7:9$  (c) Yes", figure="fig_rev10.png", answer_page=346)
cb.add(K, N, 11, 337, "Level 2", "short_answer",
       "The frequency polygon shows the amounts (in $) spent by $25$ customers in a shop.\n(a) Find the percentage of customers who spent at least $\\$300.5$ but less than $\\$600.5$ in the shop.\n(b) The shopkeeper claims that among these $25$ customers, the amounts spent by some of them lie between $\\$800.5$ and $\\$850.5$ inclusively. Do you agree? Explain your answer.",
       "(a) $56\\%$  (b) No", figure="fig_rev11.png", answer_page=346)
cb.add(K, N, 12, 338, "Level 2", "short_answer",
       "The frequency polygons show the time (in min) taken by students in S.2A and S.2B to finish a test.\n(a) Sam takes $58$ minutes to finish the test. Which class is Sam from?\n(b) Find the number of students who take less than $35.5$ minutes to finish the test in each class.\n(c) Find the percentage of students who take less than $45.5$ minutes but not less than $35.5$ minutes to finish the test in the two classes.",
       "(a) S.2B  (b) S.2A: $21$, S.2B: $2$  (c) $25\\%$", figure="fig_rev12.png", answer_page=346)
cb.add(K, N, 13, 338, "Level 2", "short_answer",
       "The following frequency distribution table and the corresponding cumulative frequency polygon show the weights (in g) of some potatoes in a farm.\n(a) Complete the table.\n(b) Construct the corresponding frequency polygon.",
       "(a) $21-25$ ($2$), $26-30$ ($4$), $31-35$ ($8$), $36-40$ ($14$), $41-45$ ($6$), $46-50$ ($4$), $51-55$ ($2$)  (b) Plot $(18,0), (23,2), (28,4), (33,8), (38,14), (43,6), (48,4), (53,2), (58,0)$ and join adjacent points.",
       figure=["fig_rev13_tbl.png", "fig_rev13_graph.png"], answer_page=346)
cb.add(K, N, 14, 338, "Level 2", "short_answer",
       "The following tables show the results of a group of students in a Mathematics examination. The full mark of the Mathematics examination is $100$. Find the values of $a, b, c$ and $d$.",
       "$a = 9, b = 8, c = 33, d = 48$", figure="fig_rev14.png", answer_page=346)
cb.add(K, N, 15, 339, "Level 2", "short_answer",
       "The histogram shows the radii (in mm) of some metal rings.\n(a) Construct a cumulative frequency polygon for the data.\n(b) Refer to the cumulative frequency polygon in (a). (i) Find the $10$th percentile. (ii) The $p$th percentile of the radii of the metal rings is $9.45\\text{ mm}$. Find $p$.",
       "(a) Plot $(4.95,0), (5.95,8), (6.95,12), (7.95,28), (8.95,42), (9.95,54), (10.95,80)$ and join adjacent points.  (b) (i) $5.95\\text{ mm}$  (ii) $60$",
       figure="fig_rev15.png", answer_page=346)
cb.add(K, N, 16, 339, "Level 2", "short_answer",
       "The cumulative frequency polygon shows the areas (in $\\text{m}^2$) of the playgrounds in a district.\n(a) Find the number of playgrounds with areas smaller than $88\\text{ m}^2$ but not smaller than $78\\text{ m}^2$.\n(b) If $35\\%$ of the playgrounds are not smaller than the standard area, find the standard area.\n(c) If the area of playground $A$ is $89.5\\text{ m}^2$, is it one of the largest $10\\%$ playgrounds in the district? Explain your answer.",
       "(a) $36$  (b) $83\\text{ m}^2$  (c) Yes", figure="fig_rev16.png", answer_page=346)
cb.add(K, N, 17, 339, "Level 2", "short_answer",
       "The statistical chart shows the number of customers of a coffee shop from Monday to Friday.\n(a) Find the total number of customers of the coffee shop from Monday to Friday.\n(b) Find the increase in the number of customers from Thursday to Friday.\n(c) Someone claims that the increase in the number of customers from Monday to Tuesday is $10$ less than that from Thursday to Friday. Do you agree? Explain your answer.",
       "(a) $2660$  (b) $150$  (c) No", figure="fig_rev17.png", answer_page=346)
cb.add(K, N, 18, 339, "Challenging", "short_answer",
       "The cumulative frequency polygons show the amounts (in $) spent by two groups of customers in a shop.\n(a) Find the difference between the upper quartile and the lower quartile of the amounts spent by the customers from group $B$.\n(b) Customers who spend a certain amount or more can redeem a coupon. It is given that $40\\%$ of the customers from group $B$ can redeem a coupon. (i) Find the minimum amount of spending required in order to redeem a coupon. (ii) Find the percentage of customers who can redeem a coupon from group $A$.",
       "(a) $\\$150$  (b) (i) $\\$620.5$  (ii) $20\\%$", figure="fig_rev18.png", answer_page=346)
cb.add(K, N, 19, 340, "MC", "single_choice",
       "The frequency polygon shows the weights (in kg) of some pigs in a farm. Find the class boundaries of the class interval with the lowest frequency.",
       "C",
       options=["$50.6\\text{ kg}-60.5\\text{ kg}$", "$50.55\\text{ kg}-60.5\\text{ kg}$", "$50.55\\text{ kg}-60.55\\text{ kg}$", "$50.5\\text{ kg}-60.55\\text{ kg}$"],
       correct=[3], figure="fig_rev19_21.png", answer_page=346)
cb.add(K, N, 20, 340, "MC", "single_choice",
       "The frequency polygon shows the weights (in kg) of some pigs in a farm. Find the class width.",
       "C",
       options=["$9.9\\text{ kg}$", "$9.95\\text{ kg}$", "$10\\text{ kg}$", "$10.05\\text{ kg}$"],
       correct=[3], figure="fig_rev19_21.png", answer_page=346)
cb.add(K, N, 21, 340, "MC", "single_choice",
       "The frequency polygon shows the weights (in kg) of some pigs in a farm. The percentage of pigs whose weights are at least $60.55\\text{ kg}$ is",
       "D",
       options=["$10\\%$.", "$50\\%$.", "$70\\%$.", "$90\\%$."],
       correct=[4], figure="fig_rev19_21.png", answer_page=346)
cb.add(K, N, 22, 340, "MC", "single_choice",
       "The cumulative frequency polygon shows the daily wages (in $) of a group of workers in $2018$. How many workers earn a daily wage below $\\$600.5$?",
       "A",
       options=["$150$", "$156$", "$195$", "$200$"],
       correct=[1], figure="fig_rev22_24.png", answer_page=346)
cb.add(K, N, 23, 340, "MC", "single_choice",
       "The cumulative frequency polygon shows the daily wages (in $) of a group of workers in $2018$. The lower quartile is",
       "B",
       options=["$\\$400.5$.", "$\\$440.5$.", "$\\$480.5$.", "$\\$600.5$."],
       correct=[2], figure="fig_rev22_24.png", answer_page=346)
cb.add(K, N, 24, 340, "MC", "single_choice",
       "The cumulative frequency polygon shows the daily wages (in $) of a group of workers in $2018$. Find the number of workers who earn a daily wage of at least $\\$500.5$ but below $\\$800.5$.",
       "B",
       options=["$5$", "$70$", "$125$", "$195$"],
       correct=[2], figure="fig_rev22_24.png", answer_page=346)
cb.add(K, N, 25, 340, "MC", "single_choice",
       "The cumulative frequency curves $C_X$ and $C_Y$ show the distributions of two sets of data $X$ and $Y$ respectively. Which of the following is/are true?\nI. Median of $Y >$ Median of $X$\nII. Upper quartile of $Y >$ Upper quartile of $X$\nIII. Lower quartile of $Y >$ Lower quartile of $X$",
       "B",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=[2], figure="fig_rev25.png", answer_page=346)
cb.add(K, N, 26, 341, "MC", "single_choice",
       "The stem-and-leaf diagram shows the scores of a class of students in a test. Which of the following frequency curves can be used to present the distribution of the scores?",
       "A",
       options=["", "", "", ""],
       correct=[1],
       figure="fig_rev26_stem.png",
       option_figures=["fig_rev26_a.png", "fig_rev26_b.png", "fig_rev26_c.png", "fig_rev26_d.png"],
       answer_page=346)
cb.add(K, N, 27, 341, "MC", "single_choice",
       "The histogram shows the prices (in $) of some books. Which of the following is the corresponding cumulative frequency curve?",
       "B",
       options=["", "", "", ""],
       correct=[2],
       figure="fig_rev27_stem.png",
       option_figures=["fig_rev27_a.png", "fig_rev27_b.png", "fig_rev27_c.png", "fig_rev27_d.png"],
       answer_page=346)
cb.add(K, N, 28, 341, "MC", "single_choice",
       "The statistical chart shows the numbers of badges owned by Amy, Billy and Cindy. Which of the following must be true?\nI. They have $46$ badges altogether.\nII. The total number of badges owned by Amy and Billy is equal to the number of badges owned by Cindy.\nIII. The number of badges owned by Billy is three times that owned by Amy.",
       "A",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=[1], figure="fig_rev28.png", answer_page=346)
cb.add(K, N, 29, 342, "Exam Practice", "short_answer",
       "The frequency distribution table and the cumulative frequency distribution table below show the distribution of the thicknesses of some notebook computers. Find $x, y$ and $z$. (3 marks) (Refer to HKDSE 2016 Paper 1 Q9)",
       "$x = 15, y = 40, z = 59$", figure="fig_rev29.png", answer_page=346)
cb.add(K, N, 30, 342, "Exam Practice", "single_choice",
       "The bar chart on the right shows the numbers of mobile phones sold for brand $X$, brand $Y$ and brand $Z$ in a certain month. Which of the following is true? (Refer to HKCEE 2008 Paper 2 Q54)",
       "D",
       options=[
           "In that month, the number of mobile phones sold for brand $Y$ is twice that for brand $X$.",
           "In that month, the number of mobile phones sold for brand $Y$ is half that for brand $Z$.",
           "In that month, the number of mobile phones sold for brand $Z$ is four times that for brand $X$.",
           "In that month, the total number of mobile phones sold for brand $X$ and brand $Y$ are the same as that for brand $Z$.",
       ],
       correct=[4], figure="fig_rev30.png", answer_page=346)
cb.add(K, N, 31, 342, "Exam Practice", "single_choice",
       "The pie charts below show the distributions of the profits of fruit store $P$ and fruit store $Q$ from the sales of fruit in a certain week. Which of the following must be true? (Refer to HKDSE 2013 Paper 2 Q30)",
       "B",
       options=[
           "In that week, the profit from the sales of apples of fruit store $P$ is the same as that of fruit store $Q$.",
           "In that week, the profit from the sales of bananas of fruit store $Q$ is less than the total profit from the sales of oranges, apples and pears of the store.",
           "$x = 32^\\circ$",
           "$y = 11$",
       ],
       correct=[2], figure="fig_rev31.png", answer_page=346)

# ==================== 12.11 Investigation Task (1 - 4) ====================
N = "12.11 Investigation Task"
K = "investigation"
cb.add(K, N, 1, 343, "Exploration", "short_answer",
       "The polar-area diagram on the right shows the distribution of the number of swimmers at a swimming pool in $2018$.\nIn general, the number of swimmers at the swimming pool (increased / decreased) from January to August and (increased / decreased) from August to December.",
       "increased; decreased", figure="fig_inv_swimmers.png", answer_page=346)
cb.add(K, N, 2, 343, "Exploration", "short_answer",
       "The polar-area diagram on the right shows the distribution of the number of swimmers at a swimming pool in $2018$.\n(a) The number of female swimmers in September was (more than / less than) that in October.\n(b) The number of male swimmers in August was (more than / less than) that in July.\n(c) The total number of swimmers in May was (more than / less than) that in June.",
       "(a) more than  (b) less than  (c) more than", figure="fig_inv_swimmers.png", answer_page=346)
cb.add(K, N, 3, 343, "Exploration", "short_answer",
       "The polar-area diagram on the right shows the distribution of the number of swimmers at a swimming pool in $2018$.\nIn which month(s) was/were the number(s) of female swimmers less than that of male swimmers?",
       "March and April", figure="fig_inv_swimmers.png", answer_page=346)
cb.add(K, N, 4, 343, "Conclusion", "short_answer",
       "The polar-area diagram is used to present *cyclic phenomena*. The trend of periodic data can be easily compared by ________ (areas / sizes) of the portions.",
       "areas", answer_page=346)

if __name__ == "__main__":
    cb.save("2B Chapter 12")
