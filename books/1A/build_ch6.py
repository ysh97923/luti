import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

FIG_DIR = r"D:\work\agent\录题\workspaces\1A\ch6\figures"
os.makedirs(FIG_DIR, exist_ok=True)
# Remove stale crops first so no old files remain
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

CROP_SPECS = [
    # 06.01 Review Quiz
    ("ch6_review_quiz_02", 275, [686, 155, 908, 250], "rq_q02.png", "Review Quiz 2 polygon ABCDE"),

    # 06.02 Exercise 6.0
    ("ch6_ex6_0_01", 276, [134, 182, 232, 256], "ex6_0_q01.png", "Ex 6.0 Q1 square 2 cm"),
    ("ch6_ex6_0_02", 276, [414, 166, 526, 258], "ex6_0_q02.png", "Ex 6.0 Q2 rectangle 9x6 cm"),
    ("ch6_ex6_0_03", 276, [690, 168, 862, 260], "ex6_0_q03.png", "Ex 6.0 Q3 parallelogram"),
    ("ch6_ex6_0_04", 276, [136, 274, 310, 346], "ex6_0_q04.png", "Ex 6.0 Q4 triangle 5,12,13"),
    ("ch6_ex6_0_05", 276, [408, 264, 552, 346], "ex6_0_q05.png", "Ex 6.0 Q5 trapezium"),
    ("ch6_ex6_0_06", 276, [690, 264, 880, 346], "ex6_0_q06.png", "Ex 6.0 Q6 trapezium 14,6,6,10"),
    ("ch6_ex6_0_08", 276, [134, 434, 355, 544], "ex6_0_q08.png", "Ex 6.0 Q8 ABCDE"),
    ("ch6_ex6_0_09", 276, [418, 438, 590, 542], "ex6_0_q09.png", "Ex 6.0 Q9 ABCDE"),
    ("ch6_ex6_0_10", 276, [138, 545, 342, 656], "ex6_0_q10.png", "Ex 6.0 Q10 ABCDEFGH", [[110, 544, 140, 568]]),
    ("ch6_ex6_0_11", 276, [430, 544, 632, 656], "ex6_0_q11.png", "Ex 6.0 Q11 ABCDE"),
    ("ch6_ex6_0_17", 277, [108, 188, 298, 322], "ex6_0_q17.png", "Ex 6.0 Q17 ABCDEFGH"),
    ("ch6_ex6_0_18", 277, [405, 190, 712, 322], "ex6_0_q18.png", "Ex 6.0 Q18 ABCDEFGH"),
    ("ch6_ex6_0_19", 277, [109, 336, 366, 442], "ex6_0_q19.png", "Ex 6.0 Q19 ABCDEF"),
    ("ch6_ex6_0_20", 277, [395, 324, 582, 446], "ex6_0_q20.png", "Ex 6.0 Q20 ABCDEF"),
    ("ch6_ex6_0_21", 277, [712, 435, 926, 542], "ex6_0_q21.png", "Ex 6.0 Q21 4 stacked cubes"),
    ("ch6_ex6_0_22", 277, [695, 544, 924, 666], "ex6_0_q22.png", "Ex 6.0 Q22 3 stacked cuboids"),

    # 06.03 Quick Drill
    ("ch6_quick_drill_01", 298, [320, 618, 476, 722], "qd_q01.png", "Quick Drill 1 cuboid 4x3x5 m"),

    # 06.05 Classwork
    ("ch6_classwork_01", 294, [718, 740, 938, 832], "cw6_1.png", "Classwork 6.1 prism"),
    ("ch6_classwork_02", 295, [686, 152, 896, 256], "cw6_2.png", "Classwork 6.2 L prism"),
    ("ch6_classwork_03", 295, [690, 708, 904, 824], "cw6_3.png", "Classwork 6.3 trapezoidal prism", [[685, 698, 735, 714]]),
    ("ch6_classwork_04", 296, [752, 218, 896, 329], "cw6_4.png", "Classwork 6.4 water tank"),
    ("ch6_classwork_05", 299, [692, 150, 896, 256], "cw6_5.png", "Classwork 6.5 triangular prism"),
    ("ch6_classwork_06", 299, [680, 637, 892, 777], "cw6_6.png", "Classwork 6.6 ABCDEFGH"),
    ("ch6_classwork_07", 300, [728, 145, 924, 243], "cw6_7.png", "Classwork 6.7 hexagonal prism", [[720, 138, 815, 148], [815, 138, 880, 146]]),

    # 06.06 Concept Check (CC1-CC8)
    ("ch6_concept_check_01", 280, [140, 558, 262, 648], "cc1_q01.png", "CC1 #1 pyramid"),
    ("ch6_concept_check_02", 280, [418, 558, 590, 648], "cc1_q02.png", "CC1 #2 prism"),
    ("ch6_concept_check_03", 280, [142, 790, 288, 878], "cc1_q03.png", "CC1 #3 rectangular pyramid"),
    ("ch6_concept_check_04", 280, [348, 790, 492, 878], "cc1_q04.png", "CC1 #4 cuboid"),
    ("ch6_concept_check_05", 280, [552, 788, 672, 876], "cc1_q05.png", "CC1 #5 pentagonal prism"),
    ("ch6_concept_check_06", 280, [762, 790, 912, 878], "cc1_q06.png", "CC1 #6 triangular prism"),
    ("ch6_concept_check_08", 281, [115, 812, 646, 884], "cc2_q02.png", "CC2 #2 polyhedron table"),
    ("ch6_concept_check_09", 283, [118, 660, 266, 738], "cc3_q01.png", "CC3 #1 cuboid ABCD"),
    ("ch6_concept_check_10", 283, [112, 814, 222, 892], "cc3_q02.png", "CC3 #2 pyramid"),
    ("ch6_concept_check_11", 283, [388, 808, 558, 893], "cc3_q03.png", "CC3 #3 trapezoidal prism"),
    ("ch6_concept_check_12", 284, [145, 792, 294, 874], "cc4_q01.png", "CC4 #1 triangular prism"),
    ("ch6_concept_check_13", 284, [425, 786, 515, 874], "cc4_q02.png", "CC4 #2 cylinder"),
    ("ch6_concept_check_14", 284, [695, 786, 768, 874], "cc4_q03.png", "CC4 #3 cone"),
    ("ch6_concept_check_15a", 286, [142, 128, 314, 242], "cc5_q01_solid.png", "CC5 #1 solid"),
    ("ch6_concept_check_15b", 286, [150, 246, 396, 414], "cc5_q01_grid.png", "CC5 #1 isometric grid"),
    ("ch6_concept_check_16a", 286, [422, 132, 604, 242], "cc5_q02_solid.png", "CC5 #2 solid"),
    ("ch6_concept_check_16b", 286, [430, 246, 676, 414], "cc5_q02_grid.png", "CC5 #2 isometric grid"),
    ("ch6_concept_check_17a", 287, [112, 632, 288, 752], "cc6_q01_solid.png", "CC6 #1 pyramid"),
    ("ch6_concept_check_17b", 287, [118, 770, 362, 952], "cc6_q01_grid.png", "CC6 #1 oblique grid"),
    ("ch6_concept_check_18a", 287, [385, 632, 538, 738], "cc6_q02_solid.png", "CC6 #2 prism"),
    ("ch6_concept_check_18b", 287, [398, 770, 642, 952], "cc6_q02_grid.png", "CC6 #2 oblique grid"),
    ("ch6_concept_check_19", 291, [112, 616, 272, 720], "cc7_q01.png", "CC7 #1 right prism"),
    ("ch6_concept_check_20", 291, [386, 622, 518, 725], "cc7_q02.png", "CC7 #2 oblique prism"),
    ("ch6_concept_check_21", 291, [430, 726, 642, 854], "cc7_q03.png", "CC7 #3 cuboid ABCDEFGH"),
    ("ch6_concept_check_23", 294, [544, 434, 785, 534], "cc8_q01.png", "CC8 #1 prism volume"),
    ("ch6_concept_check_24", 294, [544, 536, 785, 626], "cc8_q02.png", "CC8 #2 prism xyz"),

    # 06.07 Consolidation
    ("ch6_consolidation_02a", 296, [158, 592, 362, 734], "c1_q02_a.png", "C1 #2 (a)", [[145, 592, 170, 614]]),
    ("ch6_consolidation_02b", 296, [425, 622, 632, 734], "c1_q02_b.png", "C1 #2 (b)"),
    ("ch6_consolidation_02c", 296, [682, 610, 932, 732], "c1_q02_c.png", "C1 #2 (c)"),
    ("ch6_consolidation_05", 301, [698, 112, 922, 278], "c2_q01.png", "C2 #1 net of prism"),
    ("ch6_consolidation_06a", 301, [136, 310, 326, 454], "c2_q02_a.png", "C2 #2 (a)"),
    ("ch6_consolidation_06b", 301, [382, 336, 602, 452], "c2_q02_b.png", "C2 #2 (b)"),
    ("ch6_consolidation_08", 301, [228, 586, 535, 678], "c2_q04.png", "C2 #4 flipped tank"),
    ("ch6_consolidation_09", 301, [272, 788, 495, 870], "c2_q05.png", "C2 #5 prism and cube"),

    # 06.08 Exercise 6.1
    ("ch6_ex6_1_01a", 288, [160, 174, 304, 276], "ex6_1_q01_a.png", "Ex 6.1 Q1 (a)", [[145, 166, 172, 188]]),
    ("ch6_ex6_1_01b", 288, [428, 166, 595, 276], "ex6_1_q01_b.png", "Ex 6.1 Q1 (b)", [[405, 166, 434, 186]]),
    ("ch6_ex6_1_01c", 288, [688, 172, 822, 276], "ex6_1_q01_c.png", "Ex 6.1 Q1 (c)", [[666, 166, 696, 186]]),
    ("ch6_ex6_1_02a", 288, [166, 308, 278, 378], "ex6_1_q02_a.png", "Ex 6.1 Q2 (a)", [[145, 302, 172, 326]]),
    ("ch6_ex6_1_02b", 288, [428, 314, 520, 378], "ex6_1_q02_b.png", "Ex 6.1 Q2 (b)", [[405, 302, 434, 326]]),
    ("ch6_ex6_1_02c", 288, [690, 308, 812, 378], "ex6_1_q02_c.png", "Ex 6.1 Q2 (c)", [[666, 302, 696, 326]]),
    ("ch6_ex6_1_03", 288, [160, 424, 358, 534], "ex6_1_q03.png", "Ex 6.1 Q3 cut prism AB"),
    ("ch6_ex6_1_04", 288, [162, 568, 302, 682], "ex6_1_q04.png", "Ex 6.1 Q4 cut cone HK"),
    ("ch6_ex6_1_05a", 288, [162, 712, 326, 826], "ex6_1_q05_a.png", "Ex 6.1 Q5 (a)", [[145, 708, 172, 732]]),
    ("ch6_ex6_1_05b", 288, [430, 714, 588, 826], "ex6_1_q05_b.png", "Ex 6.1 Q5 (b)", [[405, 708, 434, 732]]),
    ("ch6_ex6_1_05c", 288, [688, 712, 812, 826], "ex6_1_q05_c.png", "Ex 6.1 Q5 (c)", [[666, 708, 696, 732]]),
    ("ch6_ex6_1_06a", 288, [166, 876, 294, 945], "ex6_1_q06_a.png", "Ex 6.1 Q6 (a)", [[145, 868, 172, 892]]),
    ("ch6_ex6_1_06b", 288, [430, 868, 576, 945], "ex6_1_q06_b.png", "Ex 6.1 Q6 (b)", [[405, 868, 434, 892]]),
    ("ch6_ex6_1_06c", 288, [692, 872, 818, 945], "ex6_1_q06_c.png", "Ex 6.1 Q6 (c)", [[666, 868, 696, 892]]),
    ("ch6_ex6_1_07", 289, [98, 108, 285, 224], "ex6_1_q07.png", "Ex 6.1 Q7 incomplete pyramid"),
    ("ch6_ex6_1_08", 289, [465, 108, 688, 224], "ex6_1_q08.png", "Ex 6.1 Q8 incomplete pentagonal prism"),
    ("ch6_ex6_1_09", 289, [98, 268, 285, 378], "ex6_1_q09.png", "Ex 6.1 Q9 trapezium prism"),
    ("ch6_ex6_1_10", 289, [474, 272, 646, 378], "ex6_1_q10.png", "Ex 6.1 Q10 square pyramid"),
    ("ch6_ex6_1_11", 289, [105, 382, 225, 502], "ex6_1_q11.png", "Ex 6.1 Q11 cone"),
    ("ch6_ex6_1_12", 289, [474, 396, 632, 502], "ex6_1_q12.png", "Ex 6.1 Q12 cylinder"),
    ("ch6_ex6_1_13", 289, [108, 545, 345, 672], "ex6_1_q13.png", "Ex 6.1 Q13 purple prism"),
    ("ch6_ex6_1_14", 289, [476, 542, 615, 695], "ex6_1_q14.png", "Ex 6.1 Q14 orange pyramid"),
    ("ch6_ex6_1_15", 289, [104, 728, 256, 855], "ex6_1_q15.png", "Ex 6.1 Q15 green cuboid"),
    ("ch6_ex6_1_16", 289, [384, 725, 542, 830], "ex6_1_q16.png", "Ex 6.1 Q16 triangular prism"),
    ("ch6_ex6_1_17", 289, [660, 728, 822, 848], "ex6_1_q17.png", "Ex 6.1 Q17 yellow pyramid"),
    ("ch6_ex6_1_18", 290, [138, 92, 252, 188], "ex6_1_q18.png", "Ex 6.1 Q18 blue cuboid"),
    ("ch6_ex6_1_19", 290, [416, 92, 608, 206], "ex6_1_q19.png", "Ex 6.1 Q19 orange cuboid"),
    ("ch6_ex6_1_20", 290, [694, 92, 852, 228], "ex6_1_q20.png", "Ex 6.1 Q20 purple pyramid"),
    ("ch6_ex6_1_21", 290, [760, 265, 902, 400], "ex6_1_q21.png", "Ex 6.1 Q21 ABCDEF"),
    ("ch6_ex6_1_22", 290, [722, 412, 938, 588], "ex6_1_q22.png", "Ex 6.1 Q22 KLSR"),
    ("ch6_ex6_1_23", 290, [142, 632, 305, 735], "ex6_1_q23.png", "Ex 6.1 Q23 triangular prism"),
    ("ch6_ex6_1_24", 290, [512, 632, 748, 735], "ex6_1_q24.png", "Ex 6.1 Q24 prism"),
    ("ch6_ex6_1_25", 290, [142, 738, 305, 846], "ex6_1_q25.png", "Ex 6.1 Q25 L prism"),

    # 06.09 Exercise 6.2
    ("ch6_ex6_2_01", 302, [780, 145, 955, 252], "ex6_2_q01.png", "Ex 6.2 Q1 cuboid ABCDEFGH"),
    ("ch6_ex6_2_02", 302, [742, 252, 955, 360], "ex6_2_q02.png", "Ex 6.2 Q2 pyramid VABCD"),
    ("ch6_ex6_2_03", 302, [135, 390, 418, 495], "ex6_2_q03.png", "Ex 6.2 Q3 pentagonal prism"),
    ("ch6_ex6_2_04", 302, [546, 378, 782, 495], "ex6_2_q04.png", "Ex 6.2 Q4 L prism"),
    ("ch6_ex6_2_05", 302, [135, 556, 305, 672], "ex6_2_q05.png", "Ex 6.2 Q5 cube 5cm"),
    ("ch6_ex6_2_06", 302, [400, 578, 650, 672], "ex6_2_q06.png", "Ex 6.2 Q6 cuboid 8x5x2 m"),
    ("ch6_ex6_2_07", 302, [688, 562, 865, 662], "ex6_2_q07.png", "Ex 6.2 Q7 triangular prism", [[844, 535, 948, 574]]),
    ("ch6_ex6_2_08", 302, [135, 686, 365, 796], "ex6_2_q08.png", "Ex 6.2 Q8 triangular prism"),
    ("ch6_ex6_2_09", 302, [416, 670, 605, 798], "ex6_2_q09.png", "Ex 6.2 Q9 trapezoidal prism"),
    ("ch6_ex6_2_10", 302, [696, 676, 905, 798], "ex6_2_q10.png", "Ex 6.2 Q10 trapezoidal prism"),
    ("ch6_ex6_2_11", 302, [138, 858, 322, 956], "ex6_2_q11.png", "Ex 6.2 Q11 cuboid xm"),
    ("ch6_ex6_2_12", 302, [410, 855, 652, 956], "ex6_2_q12.png", "Ex 6.2 Q12 triangular prism k mm"),
    ("ch6_ex6_2_13", 302, [688, 849, 875, 956], "ex6_2_q13.png", "Ex 6.2 Q13 trapezoidal prism u cm", [[685, 830, 855, 850]]),
    ("ch6_ex6_2_14", 303, [698, 62, 922, 160], "ex6_2_q14.png", "Ex 6.2 Q14 road ramp"),
    ("ch6_ex6_2_15", 303, [755, 168, 922, 268], "ex6_2_q15.png", "Ex 6.2 Q15 triangular water tank"),
    ("ch6_ex6_2_16", 303, [738, 274, 922, 378], "ex6_2_q16.png", "Ex 6.2 Q16 4 identical cuboids"),
    ("ch6_ex6_2_19", 303, [102, 472, 338, 586], "ex6_2_q19.png", "Ex 6.2 Q19 triangular prism"),
    ("ch6_ex6_2_20", 303, [388, 472, 610, 598], "ex6_2_q20.png", "Ex 6.2 Q20 trapezoidal prism"),
    ("ch6_ex6_2_21", 303, [655, 478, 875, 598], "ex6_2_q21.png", "Ex 6.2 Q21 trapezoidal prism", [[810, 465, 875, 488]]),
    ("ch6_ex6_2_22", 303, [664, 602, 945, 700], "ex6_2_q22.png", "Ex 6.2 Q22 tofu cube cut"),
    ("ch6_ex6_2_23", 303, [705, 710, 928, 816], "ex6_2_q23.png", "Ex 6.2 Q23 triangular prism k cm"),
    ("ch6_ex6_2_24", 303, [720, 825, 925, 916], "ex6_2_q24.png", "Ex 6.2 Q24 hexagonal prism"),
    ("ch6_ex6_2_25", 304, [139, 114, 392, 232], "ex6_2_q25.png", "Ex 6.2 Q25 chevron prism"),
    ("ch6_ex6_2_26", 304, [415, 114, 628, 232], "ex6_2_q26.png", "Ex 6.2 Q26 hollow cuboid"),
    ("ch6_ex6_2_27", 304, [690, 122, 955, 232], "ex6_2_q27.png", "Ex 6.2 Q27 composite prism"),
    ("ch6_ex6_2_28", 304, [198, 278, 635, 375], "ex6_2_q28.png", "Ex 6.2 Q28 melted cuboid"),
    ("ch6_ex6_2_29", 304, [738, 378, 955, 525], "ex6_2_q29.png", "Ex 6.2 Q29 triangular prism container"),
    ("ch6_ex6_2_30", 304, [712, 526, 955, 692], "ex6_2_q30.png", "Ex 6.2 Q30 tank with 3 balls"),
    ("ch6_ex6_2_31", 304, [738, 698, 940, 855], "ex6_2_q31.png", "Ex 6.2 Q31 triangular water tank"),
    ("ch6_ex6_2_32", 305, [95, 112, 315, 222], "ex6_2_q32.png", "Ex 6.2 Q32 L prism"),
    ("ch6_ex6_2_33", 305, [520, 88, 765, 222], "ex6_2_q33.png", "Ex 6.2 Q33 house prism"),
    ("ch6_ex6_2_34", 305, [600, 226, 925, 386], "ex6_2_q34.png", "Ex 6.2 Q34 trapezoidal net"),
    ("ch6_ex6_2_35", 305, [722, 392, 925, 490], "ex6_2_q35.png", "Ex 6.2 Q35 cuboid 10xhx4"),
    ("ch6_ex6_2_36", 305, [688, 496, 925, 622], "ex6_2_q36.png", "Ex 6.2 Q36 house prism x cm"),
    ("ch6_ex6_2_37", 305, [698, 630, 925, 742], "ex6_2_q37.png", "Ex 6.2 Q37 arch prism"),
    ("ch6_ex6_2_38", 305, [650, 750, 925, 918], "ex6_2_q38.png", "Ex 6.2 Q38 T-shaped bar", [[640, 750, 680, 780]]),
    ("ch6_ex6_2_39", 306, [738, 65, 955, 185], "ex6_2_q39.png", "Ex 6.2 Q39 chocolate bar"),
    ("ch6_ex6_2_40", 306, [320, 238, 745, 344], "ex6_2_q40.png", "Ex 6.2 Q40 metal bar Fig(a)-(b)"),
    ("ch6_ex6_2_41", 306, [575, 468, 955, 636], "ex6_2_q41.png", "Ex 6.2 Q41 triangular water tank"),
    ("ch6_ex6_2_42", 306, [225, 682, 705, 838], "ex6_2_q42.png", "Ex 6.2 Q42 container Fig(a)-(b)"),

    # 06.10 Chapter Quiz
    ("ch6_ch6_quiz_04A", 307, [132, 336, 246, 409], "quiz6_q04_A.png", "Quiz Q4 opt A", [[110, 334, 134, 352]]),
    ("ch6_ch6_quiz_04B", 307, [380, 338, 512, 410], "quiz6_q04_B.png", "Quiz Q4 opt B"),
    ("ch6_ch6_quiz_04C", 307, [132, 412, 246, 494], "quiz6_q04_C.png", "Quiz Q4 opt C"),
    ("ch6_ch6_quiz_04D", 307, [380, 412, 492, 495], "quiz6_q04_D.png", "Quiz Q4 opt D"),
    ("ch6_ch6_quiz_05", 307, [762, 494, 928, 594], "quiz6_q05.png", "Quiz Q5 cuboid PQRSTUVW"),
    ("ch6_ch6_quiz_06", 307, [740, 598, 925, 688], "quiz6_q06.png", "Quiz Q6 right prism"),
    ("ch6_ch6_quiz_07", 307, [752, 698, 925, 804], "quiz6_q07.png", "Quiz Q7 prism r cm"),
    ("ch6_ch6_quiz_08", 307, [692, 818, 925, 928], "quiz6_q08.png", "Quiz Q8 trapezoidal prism"),
    ("ch6_ch6_quiz_09", 308, [762, 90, 935, 200], "quiz6_q09.png", "Quiz Q9 prism"),
    ("ch6_ch6_quiz_10a", 308, [782, 212, 938, 355], "quiz6_q10_solid.png", "Quiz Q10 solid"),
    ("ch6_ch6_quiz_10b", 308, [135, 272, 665, 465], "quiz6_q10_grid.png", "Quiz Q10 grid papers", [[608, 250, 688, 272]]),
    ("ch6_ch6_quiz_11", 308, [716, 474, 955, 582], "quiz6_q11.png", "Quiz Q11 wooden tray"),
    ("ch6_ch6_quiz_12", 308, [700, 590, 955, 718], "quiz6_q12.png", "Quiz Q12 house prism"),
    ("ch6_ch6_quiz_14", 308, [758, 822, 965, 922], "quiz6_q14.png", "Quiz Q14 cuboid a cm"),

    # 06.11 Revision Exercise 6
    ("ch6_rev6_01", 309, [102, 224, 928, 340], "rev6_q01.png", "Rev Ex 6 Q1 solids P..U"),
    ("ch6_rev6_02a", 309, [132, 448, 325, 572], "rev6_q02_a.png", "Rev Ex 6 Q2 (a)", [[108, 444, 140, 468]]),
    ("ch6_rev6_02b", 309, [475, 444, 615, 572], "rev6_q02_b.png", "Rev Ex 6 Q2 (b)"),
    ("ch6_rev6_03a", 309, [132, 594, 348, 692], "rev6_q03_a.png", "Rev Ex 6 Q3 (a)", [[108, 588, 145, 614]]),
    ("ch6_rev6_03b", 309, [472, 590, 652, 692], "rev6_q03_b.png", "Rev Ex 6 Q3 (b)", [[445, 590, 476, 612]]),
    ("ch6_rev6_04a", 309, [132, 714, 225, 804], "rev6_q04_a.png", "Rev Ex 6 Q4 (a)", [[108, 714, 140, 734]]),
    ("ch6_rev6_04b", 309, [380, 714, 492, 796], "rev6_q04_b.png", "Rev Ex 6 Q4 (b)", [[352, 714, 382, 734]]),
    ("ch6_rev6_04c", 309, [652, 714, 860, 812], "rev6_q04_c.png", "Rev Ex 6 Q4 (c)", [[628, 714, 656, 734]]),
    ("ch6_rev6_05", 309, [710, 836, 882, 962], "rev6_q05.png", "Rev Ex 6 Q5 prism JKLMNPQRST"),
    ("ch6_rev6_06", 310, [132, 128, 345, 225], "rev6_q06.png", "Rev Ex 6 Q6 cuboid"),
    ("ch6_rev6_07", 310, [410, 90, 600, 228], "rev6_q07.png", "Rev Ex 6 Q7 triangular prism", [[388, 90, 412, 118]]),
    ("ch6_rev6_08", 310, [688, 96, 918, 228], "rev6_q08.png", "Rev Ex 6 Q8 trapezoidal prism"),
    ("ch6_rev6_09", 310, [132, 282, 412, 392], "rev6_q09.png", "Rev Ex 6 Q9 L prism"),
    ("ch6_rev6_10", 310, [486, 256, 795, 396], "rev6_q10.png", "Rev Ex 6 Q10 house prism", [[486, 265, 514, 305]]),
    ("ch6_rev6_12", 310, [290, 512, 795, 635], "rev6_q12.png", "Rev Ex 6 Q12 cardboard box"),
    ("ch6_rev6_13", 310, [645, 690, 955, 832], "rev6_q13.png", "Rev Ex 6 Q13 net"),
    ("ch6_rev6_15", 311, [710, 88, 928, 178], "rev6_q15.png", "Rev Ex 6 Q15 cylinder AB"),
    ("ch6_rev6_16", 311, [770, 236, 922, 358], "rev6_q16.png", "Rev Ex 6 Q16 incomplete hexagonal prism"),
    ("ch6_rev6_17a", 311, [128, 416, 330, 512], "rev6_q17_a.png", "Rev Ex 6 Q17 (a)", [[105, 395, 148, 434]]),
    ("ch6_rev6_17b", 311, [418, 416, 622, 512], "rev6_q17_b.png", "Rev Ex 6 Q17 (b)", [[398, 395, 436, 434]]),
    ("ch6_rev6_18a", 311, [128, 558, 325, 672], "rev6_q18_a.png", "Rev Ex 6 Q18 (a)"),
    ("ch6_rev6_18b", 311, [412, 538, 555, 666], "rev6_q18_b.png", "Rev Ex 6 Q18 (b)", [[400, 534, 428, 566]]),
    ("ch6_rev6_19", 311, [102, 698, 326, 816], "rev6_q19.png", "Rev Ex 6 Q19 V-cut prism", [[95, 690, 118, 712]]),
    ("ch6_rev6_20", 311, [422, 696, 678, 822], "rev6_q20.png", "Rev Ex 6 Q20 stepped prism", [[415, 690, 438, 712]]),
    ("ch6_rev6_21", 311, [106, 814, 326, 982], "rev6_q21.png", "Rev Ex 6 Q21 Y-shaped prism"),
    ("ch6_rev6_22", 311, [422, 850, 704, 980], "rev6_q22.png", "Rev Ex 6 Q22 pentagonal prism"),
    ("ch6_rev6_23", 312, [698, 62, 955, 182], "rev6_q23.png", "Rev Ex 6 Q23 trapezium BCDE"),
    ("ch6_rev6_24", 312, [646, 194, 956, 356], "rev6_q24.png", "Rev Ex 6 Q24 wooden block", [[642, 190, 698, 240]]),
    ("ch6_rev6_25", 312, [748, 412, 942, 494], "rev6_q25.png", "Rev Ex 6 Q25 container"),
    ("ch6_rev6_26", 312, [695, 494, 955, 622], "rev6_q26.png", "Rev Ex 6 Q26 plastic tank"),
    ("ch6_rev6_27", 312, [710, 634, 955, 738], "rev6_q27.png", "Rev Ex 6 Q27 inclined fish tank"),
    ("ch6_rev6_28", 312, [705, 748, 955, 856], "rev6_q28.png", "Rev Ex 6 Q28 8 small cubes"),
    ("ch6_rev6_29", 313, [668, 60, 922, 218], "rev6_q29.png", "Rev Ex 6 Q29 flower pot"),
    ("ch6_rev6_30", 313, [565, 222, 932, 426], "rev6_q30.png", "Rev Ex 6 Q30 closed container"),
    ("ch6_rev6_31", 313, [235, 490, 756, 629], "rev6_q31.png", "Rev Ex 6 Q31 chocolate bar"),
    ("ch6_rev6_32", 313, [680, 748, 925, 855], "rev6_q32.png", "Rev Ex 6 Q32 tent prism"),
    ("ch6_rev6_34", 314, [255, 206, 405, 278], "rev6_q34.png", "Rev Ex 6 Q34 pyramid V"),
    ("ch6_rev6_34A", 314, [168, 334, 244, 378], "rev6_q34_A.png", "Rev Ex 6 Q34 opt A"),
    ("ch6_rev6_34B", 314, [356, 334, 446, 378], "rev6_q34_B.png", "Rev Ex 6 Q34 opt B"),
    ("ch6_rev6_34C", 314, [168, 382, 282, 430], "rev6_q34_C.png", "Rev Ex 6 Q34 opt C"),
    ("ch6_rev6_34D", 314, [356, 382, 458, 430], "rev6_q34_D.png", "Rev Ex 6 Q34 opt D"),
    ("ch6_rev6_36A", 314, [165, 555, 306, 630], "rev6_q36_A.png", "Rev Ex 6 Q36 opt A", [[145, 540, 220, 557], [145, 550, 168, 568]]),
    ("ch6_rev6_36B", 314, [356, 566, 504, 636], "rev6_q36_B.png", "Rev Ex 6 Q36 opt B"),
    ("ch6_rev6_36C", 314, [168, 636, 316, 694], "rev6_q36_C.png", "Rev Ex 6 Q36 opt C"),
    ("ch6_rev6_36D", 314, [352, 628, 480, 692], "rev6_q36_D.png", "Rev Ex 6 Q36 opt D"),
    ("ch6_rev6_37", 314, [205, 714, 456, 836], "rev6_q37.png", "Rev Ex 6 Q37 L prism"),
    ("ch6_rev6_38", 314, [642, 188, 882, 294], "rev6_q38.png", "Rev Ex 6 Q38 water container"),
    ("ch6_rev6_39", 314, [586, 381, 938, 439], "rev6_q39.png", "Rev Ex 6 Q39 recast prism"),
    ("ch6_rev6_40", 314, [648, 527, 892, 625], "rev6_q40.png", "Rev Ex 6 Q40 pentagonal prism", [[595, 514, 650, 532], [650, 622, 680, 632], [790, 622, 818, 632]]),
    ("ch6_rev6_43", 315, [712, 78, 922, 224], "rev6_q43.png", "Rev Ex 6 Q43 triangular prism"),
    ("ch6_rev6_44", 315, [696, 230, 932, 388], "rev6_q44.png", "Rev Ex 6 Q44 ABCDEFGH"),
    ("ch6_rev6_45", 315, [662, 532, 922, 648], "rev6_q45.png", "Rev Ex 6 Q45 trapezoidal prism"),
    ("ch6_rev6_46", 315, [652, 680, 920, 822], "rev6_q46.png", "Rev Ex 6 Q46 L prism"),

    # 06.12 Investigation Task
    ("ch6_investigation_task_01", 316, [728, 274, 916, 380], "inv6_q01.png", "Investigation Task #1 cube 1 mm"),
    ("ch6_investigation_task_02", 316, [170, 486, 950, 672], "inv6_q02.png", "Investigation Task #2 table"),
]

crop_results = []
tight_warnings = []
for spec in CROP_SPECS:
    qid, pg, box, fname, desc = spec[:5]
    er = spec[5] if len(spec) > 5 else None
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=28, color_thresh=18, erase_rects=er)
    crop_results.append({"id": qid, "stem": desc, "info": info})
    if min(info["ink_margins"]) < 4:
        tight_warnings.append((qid, fname, pg, box, info["ink_margins"]))

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1A\verify_sheets\verify_ch6",
    per_sheet=12,
)
print(f"Generated {len(crop_results)} crops and {len(sheets)} verification sheets.")
if tight_warnings:
    print(f"EDGE_CLIP_RISK ({len(tight_warnings)}):")
    for w in tight_warnings:
        print(" ", w)
else:
    print("ZERO EDGE_CLIP_RISK! ALL 201 CROPS CLEAN!")

cb = ChapterBuilder(6, "06 Chapter 6 Area and Volume (1)", "ch6", "1A")

# ==================== 06.01 Review Quiz (1 - 3) ====================
N = "06.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 274, "Review Quiz", "short_answer",
       "[Review Quiz 1] $PQRS$ is a parallelogram, where $PQ = 7\\text{ cm}$. Taking $PQ$ as the base, the height of $PQRS$ is $9\\text{ cm}$. Find the area of $PQRS$.",
       "$63\\text{ cm}^2$")
cb.add(K, N, 2, 275, "Review Quiz", "short_answer",
       "[Review Quiz 2] In the figure, find the area of the polygon $ABCDE$.",
       "$15\\text{ cm}^2$", figure="rq_q02.png")
cb.add(K, N, 3, 275, "Review Quiz", "short_answer",
       "[Review Quiz 3] Find the volume of each of the following solids.\n(a) A cube of side length $4\\text{ cm}$\n(b) A cuboid of dimensions $10\\text{ cm}$ by $6\\text{ cm}$ by $5\\text{ cm}$",
       "(a) $64\\text{ cm}^3$\n(b) $300\\text{ cm}^3$")

# ==================== 06.02 Exercise 6.0 (1 - 24) ====================
N = "06.02 Exercise 6.0"
K = "ex6_0"
ex60 = [
    (1, 276, "Level 1", "Find the area of each of the following plane figures.", "$4\\text{ cm}^2$", "ex6_0_q01.png"),
    (2, 276, "Level 1", "Find the area of each of the following plane figures.", "$54\\text{ cm}^2$", "ex6_0_q02.png"),
    (3, 276, "Level 1", "Find the area of each of the following plane figures.", "$60\\text{ cm}^2$", "ex6_0_q03.png"),
    (4, 276, "Level 1", "Find the area of each of the following plane figures.", "$30\\text{ cm}^2$", "ex6_0_q04.png"),
    (5, 276, "Level 1", "Find the area of each of the following plane figures.", "$48\\text{ cm}^2$", "ex6_0_q05.png"),
    (6, 276, "Level 1", "Find the area of each of the following plane figures.", "$60\\text{ cm}^2$", "ex6_0_q06.png"),
    (7, 276, "Level 1", "The length and the width of a rectangle are $x\\text{ cm}$ and $8\\text{ cm}$ respectively. If the area of the rectangle is $96\\text{ cm}^2$, find $x$.", "$12$", None),
    (8, 276, "Level 1", "Find the area of each of the following plane figures.", "$126\\text{ cm}^2$", "ex6_0_q08.png"),
    (9, 276, "Level 1", "Find the area of each of the following plane figures.", "$51\\text{ cm}^2$", "ex6_0_q09.png"),
    (10, 276, "Level 1", "Find the area of each of the following plane figures.", "$51\\text{ cm}^2$", "ex6_0_q10.png"),
    (11, 276, "Level 1", "Find the area of each of the following plane figures.", "$110\\text{ cm}^2$", "ex6_0_q11.png"),
    (12, 276, "Level 1", "Find the volume of a cube of side length $8\\text{ cm}$.", "$512\\text{ cm}^3$", None),
    (13, 276, "Level 1", "Find the volume of a cuboid of dimensions $10\\text{ cm}$ by $7\\text{ cm}$ by $6\\text{ cm}$.", "$420\\text{ cm}^3$", None),
    (14, 276, "Level 1", "Express each of the following quantities by the given unit in the brackets.\n(a) $4\\text{ m}^2$ (unit: $\\text{cm}^2$)\n(b) $0.05\\text{ cm}^2$ (unit: $\\text{mm}^2$)\n(c) $5000\\text{ cm}^2$ (unit: $\\text{m}^2$)", "(a) $40\\,000\\text{ cm}^2$\n(b) $5\\text{ mm}^2$\n(c) $0.5\\text{ m}^2$", None),
    (15, 276, "Level 1", "Express each of the following quantities by the given unit in the brackets.\n(a) $0.001\\text{ m}^3$ (unit: $\\text{cm}^3$)\n(b) $600\\,000\\text{ cm}^3$ (unit: $\\text{m}^3$)\n(c) $2\\text{ cm}^3$ (unit: $\\text{mm}^3$)", "(a) $1000\\text{ cm}^3$\n(b) $0.6\\text{ m}^3$\n(c) $2000\\text{ mm}^3$", None),
    (16, 277, "Level 2", "The upper base and the lower base of a trapezium are $11\\text{ cm}$ and $b\\text{ cm}$ respectively. If the area and the height of the trapezium are $108\\text{ cm}^2$ and $6\\text{ cm}$ respectively, find $b$.", "$25$", None),
    (17, 277, "Level 2", "Find the area of each of the following plane figures.", "$450\\text{ cm}^2$", "ex6_0_q17.png"),
    (18, 277, "Level 2", "Find the area of each of the following plane figures.", "$414\\text{ cm}^2$", "ex6_0_q18.png"),
    (19, 277, "Level 2", "Find the area of each of the following plane figures.", "$420\\text{ cm}^2$", "ex6_0_q19.png"),
    (20, 277, "Level 2", "Find the area of each of the following plane figures.", "$116\\text{ cm}^2$", "ex6_0_q20.png"),
    (21, 277, "Level 2", "In the figure, $4$ identical cubes are stacked up as a solid. Find the volume of the solid.", "$108\\text{ cm}^3$", "ex6_0_q21.png"),
    (22, 277, "Level 2", "In the figure, $3$ identical cuboids are stacked up as a solid. Find the volume of the solid.", "$288\\text{ cm}^3$", "ex6_0_q22.png"),
    (23, 277, "Level 2", "The side length of a cube is $2\\text{ cm}$. Find the volume of the cube in $\\text{mm}^3$.", "$8000\\text{ mm}^3$", None),
    (24, 277, "Level 2", "The volume of a cuboid is $0.001\\,28\\text{ m}^3$. The dimensions of the cuboid are $8\\text{ cm}$ by $8\\text{ cm}$ by $h\\text{ cm}$. Find $h$.", "$20$", None),
]
for qn, pg, lv, st, an, fig in ex60:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 06.03 Quick Drill & 06.04 Test Yourself ====================
cb.add("quick_drill", "06.03 Quick Drill", 1, 298, "Quick Drill", "short_answer",
       "[Quick Drill 1] Find the total surface area of a cuboid of dimensions $4\\text{ m}$ by $3\\text{ m}$ by $5\\text{ m}$.",
       "$94\\text{ m}^2$", figure="qd_q01.png")
cb.add("test_yourself", "06.04 Test Yourself", 1, 298, "Test Yourself", "short_answer",
       "[Test Yourself 1] Find the total surface area of a cube of side $6\\text{ cm}$.",
       "$216\\text{ cm}^2$")

# ==================== 06.05 Classwork (6.1 - 6.7) ====================
N = "06.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 294, "Classwork", "short_answer",
       "[Classwork 6.1] In the figure, find the volume of the prism.",
       "$420\\text{ cm}^3$", figure="cw6_1.png", title_num="#6.1")
cb.add(K, N, 2, 295, "Classwork", "short_answer",
       "[Classwork 6.2] In the figure, find the volume of the prism.",
       "$264\\text{ cm}^3$", figure="cw6_2.png", title_num="#6.2")
cb.add(K, N, 3, 295, "Classwork", "short_answer",
       "[Classwork 6.3] In the figure, the volume of the prism is $1260\\text{ cm}^3$. Find the value of $x$.",
       "$5$", figure="cw6_3.png", title_num="#6.3")
cb.add(K, N, 4, 296, "Classwork", "short_answer",
       "[Classwork 6.4] The figure shows a container in the shape of a triangular prism. Originally, the water level is $8\\text{ cm}$. Four identical metal balls are now totally immersed in the water such that the water level becomes $10\\text{ cm}$. Find the volume of each metal ball.",
       "$6\\text{ cm}^3$", figure="cw6_4.png", title_num="#6.4")
cb.add(K, N, 5, 299, "Classwork", "short_answer",
       "[Classwork 6.5] In the figure, find the volume and the total surface area of the prism.",
       "Volume $= 288\\text{ cm}^3$, total surface area $= 336\\text{ cm}^2$", figure="cw6_5.png", title_num="#6.5")
cb.add(K, N, 6, 299, "Classwork", "short_answer",
       "[Classwork 6.6] In the figure, $ABCDEFGH$ is a trapezoidal prism with volume $1824\\text{ cm}^3$. $EFGH$ is a base of the prism, where $EH // FG$.\n(a) Find the length of $EH$.\n(b) Find the total surface area of the prism $ABCDEFGH$.",
       "(a) $12\\text{ cm}$\n(b) $932\\text{ cm}^2$", figure="cw6_6.png", title_num="#6.6")
cb.add(K, N, 7, 300, "Classwork", "short_answer",
       "[Classwork 6.7] Sandy wants to paint some identical right prisms as shown.\n(a) Find the total surface area of each prism.\n(b) The cost of painting is $\\$0.8$ for each $\\text{m}^2$ of surface. Sandy has $\\$100$. Does Sandy have enough money to paint $100$ right prisms? Explain your answer.",
       "(a) $11\\,160\\text{ cm}^2$\n(b) Yes", figure="cw6_7.png", title_num="#6.7")

# ==================== 06.06 Concept Check (1 - 24) ====================
N = "06.06 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 280, "Concept Check", "short_answer",
       "[CC1 #1] Determine whether each of the following solids is a prism or a pyramid.",
       "Pyramid", figure="cc1_q01.png")
cb.add(K, N, 2, 280, "Concept Check", "short_answer",
       "[CC1 #2] Determine whether each of the following solids is a prism or a pyramid.",
       "Prism", figure="cc1_q02.png")
MATCH_NAMES = "Choices: triangular prism, cuboid, pentagonal prism, hexagonal prism, triangular pyramid, rectangular pyramid, pentagonal pyramid, hexagonal pyramid."
cb.add(K, N, 3, 280, "Concept Check", "short_answer",
       f"[CC1 #3] Prisms and pyramids are named according to the base. Match each of the following prisms and pyramids with the correct name.\n{MATCH_NAMES}",
       "rectangular pyramid", figure="cc1_q03.png")
cb.add(K, N, 4, 280, "Concept Check", "short_answer",
       f"[CC1 #4] Prisms and pyramids are named according to the base. Match each of the following prisms and pyramids with the correct name.\n{MATCH_NAMES}",
       "cuboid", figure="cc1_q04.png")
cb.add(K, N, 5, 280, "Concept Check", "short_answer",
       f"[CC1 #5] Prisms and pyramids are named according to the base. Match each of the following prisms and pyramids with the correct name.\n{MATCH_NAMES}",
       "pentagonal prism", figure="cc1_q05.png")
cb.add(K, N, 6, 280, "Concept Check", "short_answer",
       f"[CC1 #6] Prisms and pyramids are named according to the base. Match each of the following prisms and pyramids with the correct name.\n{MATCH_NAMES}",
       "triangular prism", figure="cc1_q06.png")
cb.add(K, N, 7, 281, "Concept Check", "short_answer",
       "[CC2 #1] Which convex regular polyhedron is a prism? Which convex regular polyhedron is a pyramid?",
       "Regular hexahedron (cube), regular tetrahedron")
cb.add(K, N, 8, 281, "Concept Check", "short_answer",
       "[CC2 #2] Complete the following table.",
       "regular tetrahedron: Triangle, $4$; regular hexahedron: Square, $6$", figure="cc2_q02.png")
cb.add(K, N, 9, 283, "Concept Check", "short_answer",
       "[CC3 #1] Sketch the cross-section $ABCD$ of the cuboid below.",
       "（作图题，答案页略）", figure="cc3_q01.png")
cb.add(K, N, 10, 283, "Concept Check", "short_answer",
       "[CC3 #2] Determine whether each of the following solids has uniform cross-sections. If it has, name the shape of the cross-section.",
       "No", figure="cc3_q02.png")
cb.add(K, N, 11, 283, "Concept Check", "short_answer",
       "[CC3 #3] Determine whether each of the following solids has uniform cross-sections. If it has, name the shape of the cross-section.",
       "Yes, trapezium (right-angled trapezium)", figure="cc3_q03.png")
cb.add(K, N, 12, 284, "Concept Check", "short_answer",
       "[CC4 #1] Sketch each of the following solids on the space provided.",
       "（作图题，答案页略）", figure="cc4_q01.png")
cb.add(K, N, 13, 284, "Concept Check", "short_answer",
       "[CC4 #2] Sketch each of the following solids on the space provided.",
       "（作图题，答案页略）", figure="cc4_q02.png")
cb.add(K, N, 14, 284, "Concept Check", "short_answer",
       "[CC4 #3] Sketch each of the following solids on the space provided.",
       "（作图题，答案页略）", figure="cc4_q03.png")
cb.add(K, N, 15, 286, "Concept Check", "short_answer",
       "[CC5 #1] Sketch each of the following solids.",
       "（作图题，答案页略）", figure=["cc5_q01_solid.png", "cc5_q01_grid.png"])
cb.add(K, N, 16, 286, "Concept Check", "short_answer",
       "[CC5 #2] Sketch each of the following solids.",
       "（作图题，答案页略）", figure=["cc5_q02_solid.png", "cc5_q02_grid.png"])
cb.add(K, N, 17, 287, "Concept Check", "short_answer",
       "[CC6 #1] Sketch each of the following solids. (The base is a rectangle.)",
       "（作图题，答案页略）", figure=["cc6_q01_solid.png", "cc6_q01_grid.png"])
cb.add(K, N, 18, 287, "Concept Check", "short_answer",
       "[CC6 #2] Sketch each of the following solids.",
       "（作图题，答案页略）", figure=["cc6_q02_solid.png", "cc6_q02_grid.png"])
cb.add(K, N, 19, 291, "Concept Check", "short_answer",
       "[CC7 #1] Determine whether each of the following prisms is a right prism.",
       "Yes", figure="cc7_q01.png")
cb.add(K, N, 20, 291, "Concept Check", "short_answer",
       "[CC7 #2] Determine whether each of the following prisms is a right prism.",
       "No", figure="cc7_q02.png")
cb.add(K, N, 21, 291, "Concept Check", "short_answer",
       "[CC7 #3] In the figure, $ABCDEFGH$ is a cuboid. Write down the height of the cuboid\n(a) with respect to the base $EFGH$,\n(b) with respect to the base $ABGF$.",
       "(a) $2\\text{ cm}$\n(b) $4\\text{ cm}$", figure="cc7_q03.png")
cb.add(K, N, 22, 291, "Concept Check", "short_answer",
       "[CC7 #4] Is a cuboid with dimensions $4\\text{ cm}$ by $4\\text{ cm}$ by $6\\text{ cm}$ a regular prism?",
       "Yes")
cb.add(K, N, 23, 294, "Concept Check", "single_choice",
       "[CC8 #1] In the figure, the volume of the prism is",
       "B", options=["$10 \\times 7\\text{ cm}^3$.", "$24 \\times 7\\text{ cm}^3$.", "$6 \\times 24 \\times 7\\text{ cm}^3$.", "$10 \\times 24 \\times 7\\text{ cm}^3$."], correct=2, figure="cc8_q01.png")
cb.add(K, N, 24, 294, "Concept Check", "single_choice",
       "[CC8 #2] In the figure, the volume of the prism is",
       "B", options=["$xyz\\text{ cm}^3$.", "$18x\\text{ cm}^3$.", "$15y\\text{ cm}^3$.", "$12z\\text{ cm}^3$."], correct=2, figure="cc8_q02.png")

# ==================== 06.07 Consolidation (1 - 9) ====================
N = "06.07 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 296, "Consolidation", "short_answer",
       "[C1 #1] Find the volume of a prism with base area $10\\text{ cm}^2$ and height $4\\text{ cm}$.",
       "$40\\text{ cm}^3$")
cb.add(K, N, 2, 296, "Consolidation", "short_answer",
       "[C1 #2] Find the volume of each of the following prisms.",
       "(a) $1140\\text{ cm}^3$  (b) $72\\text{ mm}^3$  (c) $7560\\text{ cm}^3$",
       figure=["c1_q02_a.png", "c1_q02_b.png", "c1_q02_c.png"])
cb.add(K, N, 3, 296, "Consolidation", "short_answer",
       "[C1 #3] The volume of a prism is $210\\text{ cm}^3$. If the height of the prism is $7\\text{ cm}$, what is the base area of the prism?",
       "$30\\text{ cm}^2$")
cb.add(K, N, 4, 296, "Consolidation", "short_answer",
       "[C1 #4] A rectangular fish tank contains some water and $200$ beads of the same size are totally immersed in the water. The water level is $25\\text{ cm}$. When $80$ beads are taken out, the water level decreases to $23\\text{ cm}$.\n(a) Suppose that the dimensions of the base of the tank are $60\\text{ cm}$ by $30\\text{ cm}$. Find the volume of each bead.\n(b) If all $200$ beads are taken out from the tank, find the new water level.",
       "(a) $45\\text{ cm}^3$\n(b) $20\\text{ cm}$")
cb.add(K, N, 5, 301, "Consolidation", "short_answer",
       "[C2 #1] The figure shows the net of a right prism. Determine whether each of the following statements is true or false.\n(a) The net can be folded into a cuboid.\n(b) $AJ$ is a height of the prism.\n(c) $CEHJ$ is a lateral face of the prism.",
       "(a) False\n(b) False\n(c) True", figure="c2_q01.png")
cb.add(K, N, 6, 301, "Consolidation", "short_answer",
       "[C2 #2] Find the total surface area of each of the following prisms.",
       "(a) $668\\text{ cm}^2$  (b) $120\\text{ mm}^2$", figure=["c2_q02_a.png", "c2_q02_b.png"])
cb.add(K, N, 7, 301, "Consolidation", "short_answer",
       "[C2 #3] The dimensions of a cuboid are $5\\text{ cm}$ by $5\\text{ cm}$ by $h\\text{ cm}$. The total surface area of the cuboid is $210\\text{ cm}^2$.\n(a) Find the value of $h$.\n(b) Find the volume of the cuboid.",
       "(a) $8$\n(b) $200\\text{ cm}^3$")
cb.add(K, N, 8, 301, "Consolidation", "short_answer",
       "[C2 #4] A closed rectangular tank contains some water. The tank is then flipped to a new orientation as shown in the figure.\n(a) Find the new depth of the water in the tank.\n(b) Find the increase or decrease in the total surface area of the tank that is in contact with water.",
       "(a) $9\\text{ cm}$\n(b) Increase by $12\\text{ cm}^2$", figure="c2_q04.png")
cb.add(K, N, 9, 301, "Consolidation", "short_answer",
       "[C2 #5] The figure shows a triangular prism and a cube. The two solids have the same total surface area.\n(a) Find the height of the triangular prism.\n(b) Which solid has a larger volume? Explain your answer.",
       "(a) $2\\text{ cm}$\n(b) Cube", figure="c2_q05.png")

# ==================== 06.08 Exercise 6.1 (1 - 25) ====================
N = "06.08 Exercise 6.1"
K = "ex6_1"
ex61 = [
    (1, 288, "Level 1", "Determine whether each of the following solids is a polyhedron.",
     "(a) Yes  (b) Yes  (c) No", ["ex6_1_q01_a.png", "ex6_1_q01_b.png", "ex6_1_q01_c.png"]),
    (2, 288, "Level 1", "Determine whether each of the following solids is a prism or a pyramid.",
     "(a) Pyramid  (b) Prism  (c) Prism", ["ex6_1_q02_a.png", "ex6_1_q02_b.png", "ex6_1_q02_c.png"]),
    (3, 288, "Level 1", "A prism is placed as shown. It is cut horizontally along the line $AB$. Sketch the cross-section obtained.",
     "（作图题，答案页略）", "ex6_1_q03.png"),
    (4, 288, "Level 1", "A cone is placed as shown. It is cut vertically along the line $HK$. Sketch the cross-section obtained.",
     "（作图题，答案页略）", "ex6_1_q04.png"),
    (5, 288, "Level 1", "Sketch the uniform cross-section of each of the following solids.\n(a) triangular prism\n(b) cylinder\n(c) pentagonal prism",
     "(a) （作图题，答案页略）\n(b) （作图题，答案页略）\n(c) （作图题，答案页略）", ["ex6_1_q05_a.png", "ex6_1_q05_b.png", "ex6_1_q05_c.png"]),
    (6, 288, "Level 1", "Determine whether each of the following solids has uniform cross-sections. If it has, name the shape of the cross-section.",
     "(a) No  (b) Yes, trapezium  (c) No", ["ex6_1_q06_a.png", "ex6_1_q06_b.png", "ex6_1_q06_c.png"]),
    (7, 289, "Level 1", "Each of the figures below is an incomplete diagram. Add solid line(s) and dotted line(s) in the figure so as to form a diagram of the specified solid: inverted rectangular pyramid.",
     "（作图题，答案页略）", "ex6_1_q07.png"),
    (8, 289, "Level 1", "Each of the figures below is an incomplete diagram. Add solid line(s) and dotted line(s) in the figure so as to form a diagram of the specified solid: pentagonal prism.",
     "（作图题，答案页略）", "ex6_1_q08.png"),
    (9, 289, "Level 1", "Sketch each of the following solids on a piece of paper. Use dotted lines to represent hidden edges or curves: prism with trapezium bases.",
     "（作图题，答案页略）", "ex6_1_q09.png"),
    (10, 289, "Level 1", "Sketch each of the following solids on a piece of paper. Use dotted lines to represent hidden edges or curves: pyramid with square base.",
     "（作图题，答案页略）", "ex6_1_q10.png"),
    (11, 289, "Level 1", "Sketch each of the following solids on a piece of paper. Use dotted lines to represent hidden edges or curves: cone.",
     "（作图题，答案页略）", "ex6_1_q11.png"),
    (12, 289, "Level 1", "Sketch each of the following solids on a piece of paper. Use dotted lines to represent hidden edges or curves: cylinder.",
     "（作图题，答案页略）", "ex6_1_q12.png"),
    (13, 289, "Level 1", "Sketch each of the following solids on a piece of paper. Use dotted lines to represent hidden edges or curves.",
     "（作图题，答案页略）", "ex6_1_q13.png"),
    (14, 289, "Level 1", "Sketch each of the following solids on a piece of paper. Use dotted lines to represent hidden edges or curves.",
     "（作图题，答案页略）", "ex6_1_q14.png"),
    (15, 289, "Level 1", "Sketch each of the following solids on a piece of isometric grid paper.",
     "（作图题，答案页略）", "ex6_1_q15.png"),
    (16, 289, "Level 1", "Sketch each of the following solids on a piece of isometric grid paper.",
     "（作图题，答案页略）", "ex6_1_q16.png"),
    (17, 289, "Level 1", "Sketch each of the following solids on a piece of isometric grid paper. (The base is a rectangle.)",
     "（作图题，答案页略）", "ex6_1_q17.png"),
    (18, 290, "Level 1", "Sketch each of the following solids on a piece of oblique grid paper.",
     "（作图题，答案页略）", "ex6_1_q18.png"),
    (19, 290, "Level 1", "Sketch each of the following solids on a piece of oblique grid paper.",
     "（作图题，答案页略）", "ex6_1_q19.png"),
    (20, 290, "Level 1", "Sketch each of the following solids on a piece of oblique grid paper. (The base is a rectangle.)",
     "（作图题，答案页略）", "ex6_1_q20.png"),
    (21, 290, "Level 2", "The figure shows a solid. $ABCDEF$ is a horizontal plane.\n(a) Is it a polyhedron?\n(b) In each of the following cases, sketch the cross-section of the solid.\n(i) The solid is cut horizontally.\n(ii) The solid is cut vertically through $A$ and $D$.\n(c) Does the solid have uniform cross-sections?",
     "(a) Yes\n(b) （作图题，答案页略）\n(c) No", "ex6_1_q21.png"),
    (22, 290, "Level 2", "The figure shows a solid. $KLSR$ is a horizontal plane.\n(a) Is it a polyhedron?\n(b) In each of the following cases, sketch the cross-section of the solid.\n(i) The solid is cut horizontally through $M$ and $T$.\n(ii) The solid is cut vertically through $J$ and $T$.\n(c) Does the solid have uniform cross-sections?",
     "(a) Yes\n(b) （作图题，答案页略）\n(c) Yes", "ex6_1_q22.png"),
    (23, 290, "Level 2", "Sketch each of the following solids on a piece of isometric grid paper and a piece of oblique grid paper.",
     "（作图题，答案页略）", "ex6_1_q23.png"),
    (24, 290, "Level 2", "Sketch each of the following solids on a piece of isometric grid paper and a piece of oblique grid paper.",
     "（作图题，答案页略）", "ex6_1_q24.png"),
    (25, 290, "Level 2", "Sketch each of the following solids on a piece of isometric grid paper and a piece of oblique grid paper.",
     "（作图题，答案页略）", "ex6_1_q25.png"),
]
for qn, pg, lv, st, an, fig in ex61:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 06.09 Exercise 6.2 (1 - 42) ====================
N = "06.09 Exercise 6.2"
K = "ex6_2"
ex62 = [
    (1, 302, "Warm-up", "In the figure, $ABCDEFGH$ is a cuboid. Determine whether each of the following statements is true or false.\n(a) The projection of $B$ on the plane $EFGH$ is $G$.\n(b) $CH$ is one of the heights of the cuboid.", "(a) True\n(b) True", "ex6_2_q01.png"),
    (2, 302, "Warm-up", "In the figure, $VABCD$ is a pyramid. $VE$ is the height of the pyramid. Determine whether each of the following statements is true or false.\n(a) The projection of $V$ on the plane $ABCD$ is $E$.\n(b) The base of the pyramid is $ABCD$.", "(a) True\n(b) True", "ex6_2_q02.png"),
    (3, 302, "Warm-up", "Find the volume of each of the following prisms.", "$800\\text{ cm}^3$", "ex6_2_q03.png"),
    (4, 302, "Warm-up", "Find the volume of each of the following prisms.", "$250\\text{ cm}^3$", "ex6_2_q04.png"),
    (5, 302, "Level 1", "Find the volume of each of the following prisms.", "$125\\text{ cm}^3$", "ex6_2_q05.png"),
    (6, 302, "Level 1", "Find the volume of each of the following prisms.", "$80\\text{ m}^3$", "ex6_2_q06.png"),
    (7, 302, "Level 1", "Find the volume of each of the following prisms.", "$600\\text{ cm}^3$", "ex6_2_q07.png"),
    (8, 302, "Level 1", "Find the volume of each of the following prisms.", "$560\\text{ mm}^3$", "ex6_2_q08.png"),
    (9, 302, "Level 1", "Find the volume of each of the following prisms.", "$576\\text{ cm}^3$", "ex6_2_q09.png"),
    (10, 302, "Level 1", "Find the volume of each of the following prisms.", "$1728\\text{ cm}^3$", "ex6_2_q10.png"),
    (11, 302, "Level 1", "Find the unknown in each of the following prisms.\nVolume $= 175\\text{ m}^3$", "$7$", "ex6_2_q11.png"),
    (12, 302, "Level 1", "Find the unknown in each of the following prisms.\nVolume $= 1200\\text{ mm}^3$", "$8$", "ex6_2_q12.png"),
    (13, 302, "Level 1", "Find the unknown in each of the following prisms.\nVolume $= 612\\text{ cm}^3$", "$7$", "ex6_2_q13.png"),
    (14, 303, "Level 1", "The figure shows a road ramp made of cement.\n(a) Find the volume of the road ramp.\n(b) It is given that each $\\text{m}^3$ of cement weighs $3500\\text{ kg}$. Find the weight of the road ramp.", "(a) $0.2\\text{ m}^3$\n(b) $700\\text{ kg}$", "ex6_2_q14.png"),
    (15, 303, "Level 1", "The figure shows a triangular water tank with base area $50\\text{ cm}^2$. After putting $4$ identical blocks into the water, the blocks are totally immersed in the water and no water overflows. If the water level rises by $10\\text{ cm}$, find the volume of one block.", "$125\\text{ cm}^3$", "ex6_2_q15.png"),
    (16, 303, "Level 1", "In the figure, the solid is formed by $4$ identical cuboids. If the volume of the solid is $240\\text{ cm}^3$, find the value of $x$.", "$8$", "ex6_2_q16.png"),
    (17, 303, "Level 1", "Find the total surface area of a cuboid of dimensions $8\\text{ mm}$ by $5\\text{ mm}$ by $4\\text{ mm}$.", "$184\\text{ mm}^2$", None),
    (18, 303, "Level 1", "Find the total surface area of a cuboid of dimensions $4\\text{ cm}$ by $4\\text{ cm}$ by $6\\text{ cm}$.", "$128\\text{ cm}^2$", None),
    (19, 303, "Level 1", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 840\\text{ cm}^3$, total surface area $= 680\\text{ cm}^2$", "ex6_2_q19.png"),
    (20, 303, "Level 1", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 1350\\text{ cm}^3$, total surface area $= 780\\text{ cm}^2$", "ex6_2_q20.png"),
    (21, 303, "Level 1", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 11\\,200\\text{ cm}^3$, total surface area $= 3308\\text{ cm}^2$", "ex6_2_q21.png"),
    (22, 303, "Level 1", "A piece of tofu is in the shape of a cube of side length $8\\text{ cm}$.\n(a) Find the volume and the total surface area of the piece of tofu.\n(b) The piece of tofu is cut into $8$ identical pieces which are in the shape of cubes. Find the increase in the total surface area.", "(a) Volume $= 512\\text{ cm}^3$, total surface area $= 384\\text{ cm}^2$\n(b) $384\\text{ cm}^2$", "ex6_2_q22.png"),
    (23, 303, "Level 1", "In the figure, the volume of the prism is $8400\\text{ cm}^3$.\n(a) Find the value of $k$.\n(b) Find the total surface area of the prism.", "(a) $21$\n(b) $3220\\text{ cm}^2$", "ex6_2_q23.png"),
    (24, 303, "Level 1", "In the figure, the total surface area of the prism is $430\\text{ cm}^2$. The base of the prism is a hexagon with side $5\\text{ cm}$ each.\n(a) Find the base area of the prism.\n(b) Find the volume of the prism.", "(a) $65\\text{ cm}^2$\n(b) $650\\text{ cm}^3$", "ex6_2_q24.png"),
    (25, 304, "Level 2", "Each of the following solids has uniform cross-section. Find the volume of the solid.", "$486\\text{ cm}^3$", "ex6_2_q25.png"),
    (26, 304, "Level 2", "Each of the following solids has uniform cross-section. Find the volume of the solid.", "$0.055\\text{ m}^3$", "ex6_2_q26.png"),
    (27, 304, "Level 2", "Each of the following solids has uniform cross-section. Find the volume of the solid.", "$780\\text{ mm}^3$", "ex6_2_q27.png"),
    (28, 304, "Level 2", "In the figure, a metal cuboid is melted and recast into a triangular prism. Find the value of $x$.", "$1.25$", "ex6_2_q28.png"),
    (29, 304, "Level 2", "The figure shows a container in the shape of a triangular prism. The depth of water in the container is $8\\text{ cm}$. Amy fills the container with water by using a cup. After the container is filled with exactly $6$ cups of water, the water level reaches the rim of the container. Find the capacity of the cup.", "$300\\text{ cm}^3$ (or $300\\text{ mL}$)", "ex6_2_q29.png"),
    (30, 304, "Level 2", "The figure shows a rectangular water tank containing $3$ identical balls and $8440\\text{ cm}^3$ of water.\n(a) Find the volume of each ball.\n(b) Suppose that the height of tank is $25\\text{ cm}$. Sally wants to put $12$ more identical balls into the tank such that the balls are totally immersed in the water. Will the water overflow? Explain your answer.", "(a) $120\\text{ cm}^3$\n(b) Yes", "ex6_2_q30.png"),
    (31, 304, "Level 2", "The figure shows a water tank in the shape of a triangular prism. When $3$ cubes with side length $5\\text{ cm}$ are totally immersed in the water, no water overflows.\n(a) Find the rise in water level.\n(b) Suppose that another $n$ cubes with side length $5\\text{ cm}$ are totally immersed in the water such that no water overflows. Find the greatest possible value of $n$.", "(a) $2\\text{ cm}$\n(b) $9$", "ex6_2_q31.png"),
    (32, 305, "Level 2", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 255\\text{ cm}^3$, total surface area $= 262\\text{ cm}^2$", "ex6_2_q32.png"),
    (33, 305, "Level 2", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 1480\\text{ m}^3$, total surface area $= 828\\text{ m}^2$", "ex6_2_q33.png"),
    (34, 305, "Level 2", "Peter makes a paper box in the shape of a trapezoidal prism. The figure shows the net of the box.\n(a) Find the area of the paper used to make a paper box.\n(b) Find the capacity of the paper box.", "(a) $1020\\text{ cm}^2$\n(b) $2100\\text{ cm}^3$ (or $2100\\text{ mL}$)", "ex6_2_q34.png"),
    (35, 305, "Level 2", "In the figure, the total surface area of the cuboid is $276\\text{ cm}^2$.\n(a) Find the value of $h$.\n(b) Find the volume of the cuboid.", "(a) $7$\n(b) $280\\text{ cm}^3$", "ex6_2_q35.png"),
    (36, 305, "Level 2", "In the figure, the total surface area of the prism is $312\\text{ cm}^2$.\n(a) Find the value of $x$.\n(b) Find the volume of the prism.", "(a) $6$\n(b) $360\\text{ cm}^3$", "ex6_2_q36.png"),
    (37, 305, "Level 2", "Benny wants to paint some identical right prisms as shown on the right.\n(a) Find the total surface area of each prism.\n(b) The cost of painting is $\\$0.6$ for each $\\text{m}^2$ of surface. Benny has $\\$25$. Does Benny have enough money to paint $1000$ right prisms? Explain your answer.", "(a) $424\\text{ cm}^2$\n(b) No", "ex6_2_q37.png"),
    (38, 305, "Level 2", "The figure on the right shows a metal bar which is in the shape of a prism. Its uniform cross-section is T-shaped.\n(a) Find the total surface area of the metal bar in $\\text{m}^2$.\n(b) All surfaces of the metal bar are to be coated with a thin layer of copper. If each $\\text{m}^2$ of copper coating costs $\\$200$, find the cost of coating the metal bar.", "(a) $3.045\\text{ m}^2$\n(b) $\\$609$", "ex6_2_q38.png"),
    (39, 306, "Level 2", "The figure on the right shows a piece of chocolate in the shape of a triangular prism. It is given that the total surface area of the piece of chocolate is $1392\\text{ mm}^2$.\n(a) Find the value of $x$.\n(b) If each $\\text{cm}^3$ of chocolate costs $\\$15$, find the total cost of $4$ pieces of chocolate.", "(a) $16$\n(b) $\\$144$", "ex6_2_q39.png"),
    (40, 306, "Level 2", "Figure (a) shows the uniform cross-section of a metal bar. It is in the shape of a pentagon with $4$ equal sides. The height of the metal bar is $50\\text{ cm}$.\n(a) Find the volume and the total surface area of the metal bar.\n(b) The metal bar is melted and recast into a cuboid as shown in Figure (b).\n(i) Find the value of $b$.\n(ii) Find the increase or decrease in the total surface area.", "(a) Volume $= 14\\,400\\text{ cm}^3$, total surface area $= 3876\\text{ cm}^2$\n(b) (i) $15$  (ii) Decrease by $36\\text{ cm}^2$", "ex6_2_q40.png"),
    (41, 306, "Challenging", "In the figure, the water tank is in the shape of a triangular prism. The water level is $45\\text{ cm}$.\n(a) Find the volume of water in the water tank.\n(b) Find the total area of wet surface of the water tank.\n(c) If a metal statue of volume $0.125\\text{ m}^3$ is totally immersed in the water, will the water overflow? Explain your answer.", "(a) $162\\,000\\text{ cm}^3$\n(b) $17\\,100\\text{ cm}^2$\n(c) No", "ex6_2_q41.png"),
    (42, 306, "Challenging", "The dimensions of a rectangular container are $40\\text{ cm}$ by $30\\text{ cm}$ by $50\\text{ cm}$. The container is filled with water of depth $20\\text{ cm}$ as shown in Figure (a).\n(a) Find the volume of water.\n(b) A metal block of dimensions $16\\text{ cm}$ by $15\\text{ cm}$ by $60\\text{ cm}$ is put into water as shown in Figure (b).\n(i) Find the rise in the water level.\n(ii) Find the total area of the wet surfaces of the metal block.", "(a) $24\\,000\\text{ cm}^3$\n(b) (i) $5\\text{ cm}$  (ii) $1790\\text{ cm}^2$", "ex6_2_q42.png"),
]
for qn, pg, lv, st, an, fig in ex62:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 06.10 Chapter Quiz (1 - 14) ====================
N = "06.10 Chapter Quiz"
K = "ch6_quiz"
cb.add(K, N, 1, 307, "True-or-false", "single_choice", "Determine whether each of the following is true or false.\nA pentagonal prism is a polyhedron.", "True", options=["True", "False"], correct=1)
cb.add(K, N, 2, 307, "True-or-false", "single_choice", "Determine whether each of the following is true or false.\nA rectangular pyramid has uniform cross-sections.", "False", options=["True", "False"], correct=2)
cb.add(K, N, 3, 307, "True-or-false", "single_choice", "Determine whether each of the following is true or false.\nA right triangular prism has three rectangular faces.", "True", options=["True", "False"], correct=1)
cb.add(K, N, 4, 307, "Multiple-choice", "single_choice", "Which of the following solids is a regular hexahedron?", "C",
       options=["", "", "", ""], correct=3,
       option_figures=["quiz6_q04_A.png", "quiz6_q04_B.png", "quiz6_q04_C.png", "quiz6_q04_D.png"])
cb.add(K, N, 5, 307, "Multiple-choice", "single_choice", "In the figure, $PQRSTUVW$ is a cuboid. The projection of $Q$ on the plane $TUVW$ is", "D", options=["$P$.", "$R$.", "$U$.", "$V$."], correct=4, figure="quiz6_q05.png")
cb.add(K, N, 6, 307, "Multiple-choice", "single_choice", "The figure shows a right prism. The volume of the prism is", "B", options=["$10.5\\text{ cm}^3$.", "$18\\text{ cm}^3$.", "$21\\text{ cm}^3$.", "$36\\text{ cm}^3$."], correct=2, figure="quiz6_q06.png")
cb.add(K, N, 7, 307, "Multiple-choice", "single_choice", "In the figure, the volume of the right prism is $420\\text{ cm}^3$. $r =$", "D", options=["$4$.", "$4.2$.", "$8$.", "$8.4$."], correct=4, figure="quiz6_q07.png")
cb.add(K, N, 8, 307, "Multiple-choice", "single_choice", "The figure shows a right prism. The total surface area of the prism is", "C", options=["$1358\\text{ cm}^2$.", "$1583\\text{ cm}^2$.", "$1908\\text{ cm}^2$.", "$2316\\text{ cm}^2$."], correct=3, figure="quiz6_q08.png")
cb.add(K, N, 9, 308, "Conventional", "short_answer",
       "The figure on the right shows a prism.\n(a) Is it a polyhedron?\n(b) Sketch the uniform cross-section of the solid.\n(c) Sketch the solid. Use dotted lines to represent hidden edges. (6 marks)",
       "(a) Yes\n(b) （作图题，答案页略）\n(c) （作图题，答案页略）", figure="quiz6_q09.png")
cb.add(K, N, 10, 308, "Conventional", "short_answer",
       "Sketch the solid on the right on the piece of isometric grid paper and the piece of oblique grid paper below. (6 marks)",
       "（作图题，答案页略）", figure=["quiz6_q10_solid.png", "quiz6_q10_grid.png"])
cb.add(K, N, 11, 308, "Conventional", "short_answer",
       "The figure shows a wooden tray without cover. The thickness of the tray is $1\\text{ cm}$.\n(a) Find the capacity of the tray.\n(b) Find the volume of the tray. (4 marks)",
       "(a) $3136\\text{ cm}^3$ (or $3136\\text{ mL}$)\n(b) $1364\\text{ cm}^3$", figure="quiz6_q11.png")
cb.add(K, N, 12, 308, "Conventional", "short_answer",
       "The figure shows a right prism.\n(a) Find the volume of the prism.\n(b) Find the total volume of $100$ identical prisms in $\\text{m}^3$. (5 marks)",
       "(a) $8500\\text{ cm}^3$\n(b) $0.85\\text{ m}^3$", figure="quiz6_q12.png")
cb.add(K, N, 13, 308, "Conventional", "short_answer",
       "The dimensions of the base of a rectangular water tank are $60\\text{ cm}$ by $90\\text{ cm}$. When $n$ cubes of side $3\\text{ cm}$ are totally immersed in the water, the water level rises by $1\\text{ mm}$. Find the value of $n$. (3 marks)",
       "$20$")
cb.add(K, N, 14, 308, "Conventional", "short_answer",
       "In the figure, the volume of the cuboid is $720\\text{ cm}^3$.\n(a) Find $a$.\n(b) Find the total surface area of the cuboid. (5 marks)",
       "(a) $15$\n(b) $516\\text{ cm}^2$", figure="quiz6_q14.png")

# ==================== 06.11 Revision Exercise 6 (1 - 46) ====================
N = "06.11 Revision Exercise 6"
K = "rev6"
rev6_items = [
    (1, 309, "Level 1", "Consider the following solids.\n(a) Which of the above solids are polyhedra?\n(b) Which of the above solids is a prism?\n(c) Which of the above solids is a pyramid?", "(a) $P, R, S, U$\n(b) $S$\n(c) $P$", "rev6_q01.png"),
    (2, 309, "Level 1", "Each of the figures below is an incomplete diagram. Add solid line(s) and dotted line(s) in the figure so as to form a diagram of the specified solid.\n(a) trapezoidal prism\n(b) pentagonal pyramid", "(a) （作图题，答案页略）\n(b) （作图题，答案页略）", ["rev6_q02_a.png", "rev6_q02_b.png"]),
    (3, 309, "Level 1", "Sketch each of the following solids on a piece of paper. Use dotted lines to represent hidden edges.\n(a) triangular prism\n(b) inverted hexagonal pyramid", "(a) （作图题，答案页略）\n(b) （作图题，答案页略）", ["rev6_q03_a.png", "rev6_q03_b.png"]),
    (4, 309, "Level 1", "Sketch each of the following solids on a piece of isometric grid paper and a piece of oblique grid paper. (In (c), the base is a rectangle.)", "（作图题，答案页略）", ["rev6_q04_a.png", "rev6_q04_b.png", "rev6_q04_c.png"]),
    (5, 309, "Level 1", "In the figure, $JKLMNPQRST$ is a right prism.\n(a) Is $K$ the projection of $N$ on the plane $KLSR$?\n(b) Name the projection of $Q$ on the plane $KLSR$.\n(c) Name the two bases and the height of the prism.", "(a) No\n(b) $R$\n(c) Bases: $JKLMN, PQRST$; Height: $NP$ (or other reasonable answers)", "rev6_q05.png"),
    (6, 310, "Level 1", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 3960\\text{ cm}^3$, total surface area $= 1548\\text{ cm}^2$", "rev6_q06.png"),
    (7, 310, "Level 1", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 48\\text{ cm}^3$, total surface area $= 108\\text{ cm}^2$", "rev6_q07.png"),
    (8, 310, "Level 1", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 1800\\text{ cm}^3$, total surface area $= 920\\text{ cm}^2$", "rev6_q08.png"),
    (9, 310, "Level 1", "Find the volume of each of the following prisms.", "$2000\\text{ cm}^3$", "rev6_q09.png"),
    (10, 310, "Level 1", "Find the volume of each of the following prisms.", "$70\\text{ cm}^3$", "rev6_q10.png"),
    (11, 310, "Level 1", "$1\\text{ L}$ of coke is poured into several identical glasses in the shape of a prism. The base area and the height of each glass are $25\\text{ cm}^2$ and $6\\text{ cm}$ respectively. At most how many identical glasses can be completely filled? ($1\\text{ L} = 1000\\text{ cm}^3$)", "$6$", None),
    (12, 310, "Level 1", "In the figure, a small square of side $2\\text{ cm}$ is cut away from each corner of a large rectangular cardboard of length $20\\text{ cm}$. It is then folded into an open box. The capacity of the box is $352\\text{ cm}^3$.\n(a) Find the length and the width of the bottom face of the box.\n(b) What is the width of the cardboard?", "(a) Length $= 16\\text{ cm}$, width $= 11\\text{ cm}$\n(b) $15\\text{ cm}$", "rev6_q12.png"),
    (13, 310, "Level 1", "Jason wants to make an open box in the shape of a prism. The capacity of the box is $10\\,400\\text{ cm}^3$. The figure shows the net of the box.\n(a) Find the value of $x$.\n(b) Jason has a rectangular cardboard of dimensions $65\\text{ cm}$ by $40\\text{ cm}$. Can Jason make the box using this cardboard? Explain your answer.", "(a) $8$\n(b) No", "rev6_q13.png"),
    (14, 310, "Level 1", "The base area and the volume of a right prism are $24\\text{ cm}^2$ and $360\\text{ cm}^3$ respectively.\n(a) Find the height of the prism.\n(b) The perimeter of the base of the prism is $34\\text{ cm}$. Find the total surface area of the prism.", "(a) $15\\text{ cm}$\n(b) $558\\text{ cm}^2$", None),
    (15, 311, "Level 2", "The figure on the right shows a solid.\n(a) Is it a polyhedron?\n(b) Does the solid have uniform cross-section?\n(c) Sketch the cross-section of the solid when\n(i) it is cut horizontally through $A$,\n(ii) it is cut vertically through $B$ such that the cross-section is parallel to the bases of the solid.", "(a) No\n(b) Yes\n(c) （作图题，答案页略）", "rev6_q15.png"),
    (16, 311, "Level 2", "The figure on the right is an incomplete diagram.\n(a) Add solid line(s) and dotted line(s) in the figure so as to form a diagram of an oblique regular hexagonal prism.\n(b) Sketch the cross-section of the solid when\n(i) it is cut horizontally through $R$,\n(ii) it is cut vertically through $R, S$ and $T$.", "(a) （作图题，答案页略）\n(b) （作图题，答案页略）", "rev6_q16.png"),
    (17, 311, "Level 2", "In each of the following solids, sketch all possible uniform cross-sections of the solid. Mark the lengths of all sides of these cross-sections.", "（作图题，答案页略）", ["rev6_q17_a.png", "rev6_q17_b.png"]),
    (18, 311, "Level 2", "Sketch each of the following solids on a piece of isometric grid paper and a piece of oblique grid paper.", "（作图题，答案页略）", ["rev6_q18_a.png", "rev6_q18_b.png"]),
    (19, 311, "Level 2", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 144\\text{ cm}^3$, total surface area $= 192\\text{ cm}^2$", "rev6_q19.png"),
    (20, 311, "Level 2", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 620\\text{ cm}^3$, total surface area $= 590\\text{ cm}^2$", "rev6_q20.png"),
    (21, 311, "Level 2", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 14\\,640\\text{ cm}^3$, total surface area $= 5236\\text{ cm}^2$", "rev6_q21.png"),
    (22, 311, "Level 2", "Find the volume and the total surface area of each of the following prisms.", "Volume $= 8400\\text{ cm}^3$, total surface area $= 2640\\text{ cm}^2$", "rev6_q22.png"),
    (23, 312, "Level 2", "In the figure, $BCDE$ is a trapezium.\n(a) Find the area of $\\triangle DEF$.\n(b) The height of a prism is $15\\text{ cm}$. Suppose that the uniform cross-section of the prism is identical to $\\triangle DEF$. Find the volume of the prism.", "(a) $88\\text{ cm}^2$\n(b) $1320\\text{ cm}^3$", "rev6_q23.png"),
    (24, 312, "Level 2", "In the figure, two triangular prisms are cut away from a cubical wooden block of side $15\\text{ cm}$. If the volume of the remaining part is $2115\\text{ cm}^3$, find the value of $a$.", "$8$", "rev6_q24.png"),
    (25, 312, "Level 2", "A large metal cuboid of dimensions $30\\text{ cm}$ by $18\\text{ cm}$ by $16\\text{ cm}$ is melted and recast into identical small cubes of side $6\\text{ cm}$.\n(a) How many small cubes are produced?\n(b) Can all cubes be put into the rectangular container shown on the right? Explain your answer.", "(a) $40$\n(b) No", "rev6_q25.png"),
    (26, 312, "Level 2", "The figure shows a rectangular tank of thickness $1\\text{ cm}$. It is made of plastic.\n(a) Suppose that the cost of $80\\text{ cm}^3$ of plastic is $\\$1$. Find the cost of making the tank.\n(b) Suppose that $30\\text{ L}$ of water is poured into the tank. Will the water overflow? Explain your answer.", "(a) $\\$62.4$\n(b) No", "rev6_q26.png"),
    (27, 312, "Level 2", "The base of a fish tank is a rectangle of dimensions $40\\text{ cm}$ by $30\\text{ cm}$. It is placed on an inclined plane and filled with some water as shown on the right.\n(a) Find the depth of the water in the tank when it is placed horizontally.\n(b) After placing the tank horizontally, Mary puts $10$ goldfish into the tank such that no water overflows. Suppose that the volume of each goldfish is $180\\text{ cm}^3$. Find the increase in the depth of water.", "(a) $30\\text{ cm}$\n(b) $1.5\\text{ cm}$", "rev6_q27.png"),
    (28, 312, "Level 2", "$8$ identical small metal cubes are stacked up in a certain way so as to form a large metal cube.\n(a) How many times the side length of each small cube is the side length of the large cube?\n(b) Let $x$ be the side length of each small cube. Express the total surface area of each small cube in terms of $x$.\n(c) What fraction of the total surface area of the $8$ small cubes is the total surface area of the large cube?", "(a) $2$\n(b) $6x^2$\n(c) $\\frac{1}{2}$", "rev6_q28.png"),
    (29, 313, "Level 2", "The figure on the right shows a thin flower pot, where its thickness can be ignored. The lower part and the upper part of the flower pot are in the shapes of a trapezoidal prism and a cuboid respectively.\n(a) Find the capacity of the lower part of the flower pot.\n(b) $20\\,000\\text{ cm}^3$ of water is poured into the flower pot.\n(i) Find the depth of water in the flower pot.\n(ii) Find the total area of the wet surfaces in the flower pot.", "(a) $14\\,400\\text{ cm}^3$\n(b) (i) $31\\text{ cm}$  (ii) $3720\\text{ cm}^2$", "rev6_q29.png"),
    (30, 313, "Level 2", "A closed container $ABCDEF$ in the shape of a triangular prism contains some water. The face $BCDF$ lies on the horizontal ground as shown in Figure (a).\n(a) Find the volume of the water in the container.\n(b) The container is flipped such that a triangular face lies on the horizontal ground as shown in Figure (b).\n(i) Find the depth of the water.\n(ii) Mabel claims that the total area of the wet surfaces decreases. Do you agree? Explain your answer.", "(a) $2160\\text{ cm}^3$\n(b) (i) $22.5\\text{ cm}$  (ii) No", "rev6_q30.png"),
    (31, 313, "Challenging", "Figure (a) shows a piece of Brand $X$ chocolate bar. It consists of $4$ identical triangular prisms and $1$ trapezoidal prism. Each $\\text{cm}^3$ of chocolate costs $\\$2.00$ last year.\n(a) Find the volume of a piece of chocolate bar in $\\text{cm}^3$.\n(b) Find the cost of a piece of chocolate bar.\n(c) The cost of chocolate increases to $\\$2.32$ for each $\\text{cm}^3$ now. The manager of Brand $X$ plans to reduce the thickness of each triangular part from $15\\text{ mm}$ to $k\\text{ mm}$ (but keeping the length of the bar at $72\\text{ mm}$) as shown in Figure (b). This is to ensure that the cost of each piece of chocolate bar remains unchanged. Find the value of $k$.", "(a) $15.66\\text{ cm}^3$\n(b) $\\$31.32$\n(c) $11$", "rev6_q31.png"),
    (32, 313, "Challenging", "A company manufactures tents which are in the shape of prisms with isosceles triangular bases as shown on the right. There are two models of tents with the following sizes:\nModel $A$: $b = 120, h = 80, x = 180, y = 100$\nModel $B$: $b = 160, h = 150, x = 200, y = 170$\nThe material cost of making tents is $\\$2$ for each $1000\\text{ cm}^2$, while the selling price of the tents is $\\$0.2$ for each $1000\\text{ cm}^3$ capacity in a tent. By selling which model of tents, the company makes a higher profit? Explain your answer.", "Model $B$", "rev6_q32.png"),
]
for qn, pg, lv, st, an, fig in rev6_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

rev6_mc = [
    (33, 314, "Multiple-choice", "Which of the following polygons cannot be the lateral face of a prism?", "C", ["Square", "Rectangle", "Triangle", "Parallelogram"], 3, None, None),
    (34, 314, "Multiple-choice", "A pyramid is placed horizontally as shown. It is cut vertically through point $V$ of the pyramid. Which of the following is the plane diagram of the cross-section?", "D", ["", "", "", ""], 4, "rev6_q34.png", ["rev6_q34_A.png", "rev6_q34_B.png", "rev6_q34_C.png", "rev6_q34_D.png"]),
    (35, 314, "Multiple-choice", "Which of the following solids has uniform cross-sections?", "C", ["Sphere", "Cone", "Cylinder", "Regular tetrahedron"], 3, None, None),
    (36, 314, "Multiple-choice", "Which of the following prisms has the least volume?", "D", ["", "", "", ""], 4, None, ["rev6_q36_A.png", "rev6_q36_B.png", "rev6_q36_C.png", "rev6_q36_D.png"]),
    (37, 314, "Multiple-choice", "In the figure, the volume of the prism is", "B", ["$30\\text{ cm}^3$.", "$60\\text{ cm}^3$.", "$80\\text{ cm}^3$.", "$90\\text{ cm}^3$."], 2, "rev6_q37.png", None),
    (38, 314, "Multiple-choice", "$4$ identical metal statues were totally immersed in the water in a rectangular container. When the $4$ statues are taken out, the water level decreases from $18\\text{ cm}$ to $10\\text{ cm}$ as shown in the figure. The volume of each metal statue is", "A", ["$360\\text{ cm}^3$.", "$450\\text{ cm}^3$.", "$810\\text{ cm}^3$.", "$1440\\text{ cm}^3$."], 1, "rev6_q38.png", None),
    (39, 314, "Multiple-choice", "In the figure, a solid triangular prism is melted and recast into a cuboid. Find the value of $x$.", "B", ["$0.75$", "$1$", "$1.25$", "$2$"], 2, "rev6_q39.png", None),
    (40, 314, "Multiple-choice", "In the figure, the total area of the lateral faces of the prism is", "B", ["$1500\\text{ cm}^2$.", "$1800\\text{ cm}^2$.", "$3640\\text{ cm}^2$.", "$13\\,800\\text{ cm}^2$."], 2, "rev6_q40.png", None),
    (41, 314, "Multiple-choice", "Find the total surface area of a cube of side $8\\text{ cm}$.", "C", ["$256\\text{ cm}^2$", "$320\\text{ cm}^2$", "$384\\text{ cm}^2$", "$512\\text{ cm}^2$"], 3, None, None),
    (42, 314, "Multiple-choice", "The total surface area of a cuboid is $208\\text{ cm}^2$. One of the faces of the cuboid is a rectangle of dimensions $4\\text{ cm}$ by $8\\text{ cm}$. Find the volume of the cuboid.", "C", ["$\\frac{1408}{3}\\text{ cm}^3$", "$220\\text{ cm}^3$", "$192\\text{ cm}^3$", "$104\\text{ cm}^3$"], 3, None, None),
]
for qn, pg, lv, st, an, opts, corr, fig, opt_figs in rev6_mc:
    cb.add(K, N, qn, pg, lv, "single_choice", st, an, options=opts, correct=corr, figure=fig, option_figures=opt_figs)

cb.add(K, N, 43, 315, "Exam Practice", "short_answer",
       "In the figure, the base of the triangular prism is a right-angled triangle. Find the volume of the prism. (3 marks)",
       "$3780\\text{ cm}^3$", figure="rev6_q43.png")
cb.add(K, N, 44, 315, "Exam Practice", "short_answer",
       "In the figure, the volume of the solid right prism $ABCDEFGH$ is $1920\\text{ cm}^3$. The base $EFGH$ is a trapezium, where $FE // GH$. It is given that $\\angle FEH = \\angle EHG = 90^\\circ$, $FE = 12\\text{ cm}$, $FG = 17\\text{ cm}$, $EH = 15\\text{ cm}$ and $DE = 8\\text{ cm}$.\n(a) Find the length of $GH$.\n(b) Find the total surface area of prism $ABCDEFGH$.\n(5 marks, Refer to HKDSE 2012 Paper 1 Q9)",
       "(a) $20\\text{ cm}$\n(b) $992\\text{ cm}^2$", figure="rev6_q44.png")
cb.add(K, N, 45, 315, "Exam Practice", "single_choice",
       "In the figure, the volume of the prism is\n(Refer to HKDSE 2016 Paper 2 Q18)",
       "D", options=["$736\\text{ cm}^3$.", "$750\\text{ cm}^3$.", "$840\\text{ cm}^3$.", "$1080\\text{ cm}^3$."], correct=4, figure="rev6_q45.png")
cb.add(K, N, 46, 315, "Exam Practice", "single_choice",
       "In the figure, the total surface area of the prism is\n(Refer to HKCEE 2010 Paper 2 Q19)",
       "B", options=["$1096\\text{ cm}^2$.", "$1192\\text{ cm}^2$.", "$1292\\text{ cm}^2$.", "$1300\\text{ cm}^2$."], correct=2, figure="rev6_q46.png")

# ==================== 06.12 Investigation Task (1 - 3) ====================
N = "06.12 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 316, "Investigation Task", "short_answer",
       "[Investigation Task #1] Consider a cube of side $1\\text{ mm}$.\n(a) Find the total surface area and the volume of the cube.\n(b) Find $\\frac{\\text{total surface area}}{\\text{volume}}$. (Ignore the unit.)",
       "(a) Total surface area $= 6\\text{ mm}^2$, volume $= 1\\text{ mm}^3$\n(b) $6$", figure="inv6_q01.png")
cb.add(K, N, 2, 316, "Investigation Task", "short_answer",
       "[Investigation Task #2] Each kind of animals has its own value of $\\frac{\\text{total surface area}}{\\text{volume}}$. For simplicity, we estimate the shape of an animal as a cube. For example, a human is estimated as a cube of side $1000\\text{ mm}$ ($= 1\\text{ m}$).\nComplete the following table.\n(a) Ant (side $10\\text{ mm}$)\n(b) Mouse (side $100\\text{ mm}$)\n(c) Human (side $1000\\text{ mm}$)\n(d) Whale (side $10\\,000\\text{ mm}$)",
       "(a) $600, 1000, 0.6$\n(b) $60\\,000, 1\\,000\\,000, 0.06$\n(c) $6\\,000\\,000, 1\\,000\\,000\\,000, 0.006$\n(d) $600\\,000\\,000, 1\\,000\\,000\\,000\\,000, 0.0006$",
       figure="inv6_q02.png")
cb.add(K, N, 3, 316, "Investigation Task", "short_answer",
       "[Investigation Task #3] From the table, we observe that when the size of an animal increases, the value of $\\frac{\\text{total surface area}}{\\text{volume}}$ of the animal *increases / decreases*.",
       "decreases")

cb.save("教图 创新数学 1A · Chapter 6 (Area and Volume (1))", update_manifest=False)
