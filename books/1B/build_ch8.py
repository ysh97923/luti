import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import make_verification_sheets, set_source
from crop_figure_clean import crop_figure_clean
from weixue_builder import ChapterBuilder

PDF_PATH = r"D:\work\agent\录题\docs\教图 创新数学【教材 英文版】\教图 创新数学【教材 英文版】 1B.pdf"
PAGES_3X = r"D:\work\agent\录题\workspaces\1B\pages_3x"
set_source(PDF_PATH, PAGES_3X)

FIG_DIR = r"D:\work\agent\录题\workspaces\1B\ch8\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# (verification id, physical page, [x1,y1,x2,y2] in 0..1000, filename, description, pad)
CROP_SPECS = [
    # Concept Check 1 (p43)
    ("ch8_cc1_q14", 43, [665, 625, 870, 685], "cc1_q14.png", "CC1 #1-4 coordinate plane with A, B, C, D", 14),
    ("ch8_cc1_q5", 43, [650, 742, 852, 855], "cc1_q5.png", "CC1 #5 blank coordinate plane for plotting", 14),
    # Classwork figures
    ("ch8_cw8_1", 44, [655, 450, 915, 618], "cw8_1.png", "Classwork 8.1 coordinate plane A B C D", 14),
    ("ch8_cw8_2", 45, [650, 210, 860, 368], "cw8_2.png", "Classwork 8.2 blank coordinate plane", 14),
    ("ch8_cw8_3", 45, [625, 535, 890, 652], "cw8_3.png", "Classwork 8.3 lines L1 L2 L3", 14),
    ("ch8_cw8_4", 47, [650, 190, 872, 348], "cw8_4.png", "Classwork 8.4 blank graph paper", 14),
    ("ch8_cw8_5", 56, [700, 120, 855, 278], "cw8_5.png", "Classwork 8.5 rectangle EFGH", 14),
    ("ch8_cw8_6", 56, [680, 595, 872, 705], "cw8_6.png", "Classwork 8.6 rectangle PQRS", 14),
    ("ch8_cw8_8", 64, [670, 145, 880, 305], "cw8_8.png", "Classwork 8.8 parallelogram ABCD", 14),
    ("ch8_cw8_9", 65, [625, 230, 878, 390], "cw8_9.png", "Classwork 8.9 polygon ABCDEF", 14),
    ("ch8_cw8_10", 67, [620, 140, 880, 290], "cw8_10.png", "Classwork 8.10 triangle PQR", 14),
    ("ch8_cw8_11", 68, [670, 155, 892, 370], "cw8_11.png", "Classwork 8.11 polygon PQRSTUV", 14),
    ("ch8_cw8_13", 77, [645, 495, 895, 605], "cw8_13.png", "Classwork 8.13 points P Q R and images", 14),
    # Consolidation figures
    ("ch8_cons1_q1", 49, [595, 120, 912, 280], "cons1_q1.png", "Consolidation 1 #1 coordinate plane A B C D E", 14),
    ("ch8_cons1_q2", 49, [635, 308, 912, 480], "cons1_q2.png", "Consolidation 1 #2 blank coordinate plane", 14),
    ("ch8_cons1_q3", 49, [640, 530, 912, 692], "cons1_q3.png", "Consolidation 1 #3 blank coordinate plane", 14),
    ("ch8_cons1_q4", 49, [715, 715, 902, 852], "cons1_q4.png", "Consolidation 1 #4 treasure map B4", 14),
    ("ch8_cons2_q1", 57, [690, 605, 922, 668], "cons2_q1.png", "Consolidation 2 #1 segment AB", 14),
    ("ch8_cons2_q2", 57, [695, 705, 918, 828], "cons2_q2.png", "Consolidation 2 #2 vertical line L and P", 14),
    ("ch8_cons3_q1", 69, [705, 115, 885, 260], "cons3_q1.png", "Consolidation 3 #1 triangle ABC", 14),
    ("ch8_cons3_q2", 69, [615, 305, 860, 455], "cons3_q2.png", "Consolidation 3 #2 triangle ABC", 14),
    ("ch8_cons3_q3", 69, [630, 495, 885, 665], "cons3_q3.png", "Consolidation 3 #3 polygon FGHIC and shaded region", 14),
    ("ch8_cons4_q1", 87, [690, 115, 918, 285], "cons4_q1.png", "Consolidation 4 #1 translation of A and B", 14),
    ("ch8_cons4_q2", 87, [690, 310, 918, 480], "cons4_q2.png", "Consolidation 4 #2 reflections in y-axis and L", 14),
    # Concept Check 3 / 4 / 5 / 6 figures
    ("ch8_cc3_q1", 63, [115, 510, 305, 590], "cc3_q1.png", "CC3 #1 rectangle 8 cm by 5 cm", 14),
    ("ch8_cc3_q2", 63, [390, 510, 515, 592], "cc3_q2.png", "CC3 #2 parallelogram base 11 height 9", 14),
    ("ch8_cc3_q3", 63, [115, 632, 305, 700], "cc3_q3.png", "CC3 #3 triangle base 7 height 4", 14),
    ("ch8_cc3_q4", 63, [385, 625, 545, 720], "cc3_q4.png", "CC3 #4 trapezium parallel sides 8 and 4", 14),
    ("ch8_cc4_q1", 64, [160, 862, 300, 918], "cc4_q1.png", "CC4 #1 polygon for splitting method", 14),
    ("ch8_cc4_q2", 64, [590, 820, 690, 890], "cc4_q2.png", "CC4 #2 pentagon for splitting method", 14),
    ("ch8_cc5_q1", 66, [155, 380, 330, 460], "cc5_q1.png", "CC5 #1 polygon for filling method", 14),
    ("ch8_cc5_q2", 66, [145, 475, 295, 565], "cc5_q2.png", "CC5 #2 polygon for filling method", 14),
    ("ch8_cc5_q3", 66, [155, 595, 325, 665], "cc5_q3.png", "CC5 #3 polygon for filling method", 14),
    ("ch8_cc6_q1", 75, [115, 185, 320, 250], "cc6_q1.png", "CC6 #1 grid with point A", 14),
    ("ch8_cc6_q2", 75, [515, 185, 755, 250], "cc6_q2.png", "CC6 #2 grid with points B and B prime", 14),
    # Exercise 8.1 figures
    ("ch8_ex81_q03", 50, [160, 360, 690, 575], "ex81_q03.png", "Ex 8.1 Q3 four coordinate planes", 14),
    ("ch8_ex81_q04", 50, [710, 615, 942, 768], "ex81_q04.png", "Ex 8.1 Q4 coordinate plane A B C D", 14),
    ("ch8_ex81_q05", 50, [735, 775, 942, 928], "ex81_q05.png", "Ex 8.1 Q5 coordinate plane A B C D", 14),
    ("ch8_ex81_q06", 51, [675, 65, 918, 245], "ex81_q06.png", "Ex 8.1 Q6 coordinate plane", 14),
    ("ch8_ex81_q07", 51, [695, 280, 922, 458], "ex81_q07.png", "Ex 8.1 Q7 blank coordinate plane", 14),
    ("ch8_ex81_q08", 51, [605, 485, 918, 672], "ex81_q08.png", "Ex 8.1 Q8 fine grid coordinate plane", 14),
    ("ch8_ex81_q09", 51, [605, 700, 918, 872], "ex81_q09.png", "Ex 8.1 Q9 fine grid coordinate plane", 14),
    ("ch8_ex81_q10", 52, [650, 65, 942, 220], "ex81_q10.png", "Ex 8.1 Q10 blank coordinate plane", 14),
    ("ch8_ex81_q11", 52, [695, 245, 942, 420], "ex81_q11.png", "Ex 8.1 Q11 blank coordinate plane", 14),
    ("ch8_ex81_q12", 52, [145, 470, 700, 660], "ex81_q12.png", "Ex 8.1 Q12 two figures L1 and L2", 14),
    ("ch8_ex81_q13", 52, [665, 675, 938, 860], "ex81_q13.png", "Ex 8.1 Q13 lines L1 L2 L3", 14),
    ("ch8_ex81_q14", 53, [660, 70, 918, 225], "ex81_q14.png", "Ex 8.1 Q14 blank coordinate plane", 14),
    ("ch8_ex81_q15", 53, [625, 285, 918, 455], "ex81_q15.png", "Ex 8.1 Q15 coordinate plane A B C D", 14),
    ("ch8_ex81_q16", 53, [660, 490, 918, 625], "ex81_q16.png", "Ex 8.1 Q16 coordinate plane A B C", 14),
    ("ch8_ex81_q17", 53, [650, 640, 918, 808], "ex81_q17.png", "Ex 8.1 Q17 blank graph paper", 14),
    ("ch8_ex81_q18", 54, [655, 70, 952, 248], "ex81_q18.png", "Ex 8.1 Q18 blank graph paper", 14),
    # Exercise 8.2 figures
    ("ch8_ex82_q02", 58, [805, 280, 960, 385], "ex82_q02.png", "Ex 8.2 Q2 vertical segment AB", 14),
    ("ch8_ex82_q03", 58, [705, 420, 960, 495], "ex82_q03.png", "Ex 8.2 Q3 horizontal segment CD", 14),
    ("ch8_ex82_q04", 58, [670, 560, 918, 645], "ex82_q04.png", "Ex 8.2 Q4 segments AB and CD", 14),
    ("ch8_ex82_q10", 59, [805, 80, 895, 210], "ex82_q10.png", "Ex 8.2 Q10 vertical segment AB", 14),
    ("ch8_ex82_q11", 59, [700, 235, 920, 370], "ex82_q11.png", "Ex 8.2 Q11 rectangle PQRS", 14),
    ("ch8_ex82_q12", 59, [735, 395, 925, 510], "ex82_q12.png", "Ex 8.2 Q12 square ABCD", 14),
    ("ch8_ex82_q13", 59, [695, 540, 925, 675], "ex82_q13.png", "Ex 8.2 Q13 rectangle ABCD", 14),
    ("ch8_ex82_q14", 59, [725, 725, 902, 860], "ex82_q14.png", "Ex 8.2 Q14 rectangle CDEF", 14),
    ("ch8_ex82_q15", 60, [685, 80, 922, 210], "ex82_q15.png", "Ex 8.2 Q15 rectangle ABCD", 14),
    ("ch8_ex82_q16", 60, [640, 240, 940, 390], "ex82_q16.png", "Ex 8.2 Q16 points A B C", 14),
    ("ch8_ex82_q17", 60, [710, 410, 945, 490], "ex82_q17.png", "Ex 8.2 Q17 points M and N", 14),
    ("ch8_ex82_q21", 60, [690, 715, 940, 895], "ex82_q21.png", "Ex 8.2 Q21 polygon PQRSTU", 14),
    ("ch8_ex82_q22", 61, [740, 80, 918, 230], "ex82_q22.png", "Ex 8.2 Q22 two paths", 14),
    ("ch8_ex82_q23", 61, [665, 250, 920, 375], "ex82_q23.png", "Ex 8.2 Q23 path CDEFG", 14),
    ("ch8_ex82_q24", 61, [715, 415, 885, 550], "ex82_q24.png", "Ex 8.2 Q24 square PQRS", 14),
    ("ch8_ex82_q25", 61, [750, 575, 888, 750], "ex82_q25.png", "Ex 8.2 Q25 segment CD", 14),
    ("ch8_ex82_q27", 61, [625, 790, 935, 870], "ex82_q27.png", "Ex 8.2 Q27 horizontal segment AB", 14),
    ("ch8_ex82_q28", 62, [785, 80, 948, 195], "ex82_q28.png", "Ex 8.2 Q28 point P and line L", 14),
    ("ch8_ex82_q33", 62, [150, 552, 690, 648], "ex82_q33.png", "Ex 8.2 Q33 quadrilateral figures (a) and (b)", 14),
    # Exercise 8.3 figures
    ("ch8_ex83_q01", 70, [140, 185, 615, 295], "ex83_q01.png", "Ex 8.3 Q1 two plane figures", 14),
    ("ch8_ex83_q02", 70, [725, 330, 945, 430], "ex83_q02.png", "Ex 8.3 Q2 parallelogram ABCD", 14),
    ("ch8_ex83_q03", 70, [145, 545, 350, 655], "ex83_q03.png", "Ex 8.3 Q3 rectangle ABCD", 14),
    ("ch8_ex83_q04", 70, [435, 540, 700, 660], "ex83_q04.png", "Ex 8.3 Q4 triangle ABC", 14),
    ("ch8_ex83_q05", 70, [145, 720, 305, 845], "ex83_q05.png", "Ex 8.3 Q5 parallelogram ABCD", 14),
    ("ch8_ex83_q06", 70, [435, 720, 650, 850], "ex83_q06.png", "Ex 8.3 Q6 quadrilateral ABCD", 14),
    ("ch8_ex83_q07", 70, [140, 885, 345, 968], "ex83_q07.png", "Ex 8.3 Q7 triangle ABC", 14),
    ("ch8_ex83_q08", 70, [425, 875, 720, 968], "ex83_q08.png", "Ex 8.3 Q8 parallelogram PQRS", 14),
    ("ch8_ex83_q11", 71, [115, 215, 340, 350], "ex83_q11.png", "Ex 8.3 Q11 hexagon FGHKJI", 14),
    ("ch8_ex83_q12", 71, [415, 210, 610, 360], "ex83_q12.png", "Ex 8.3 Q12 arrow-shaped polygon", 14),
    ("ch8_ex83_q13", 71, [120, 370, 300, 505], "ex83_q13.png", "Ex 8.3 Q13 triangle ABCD", 14),
    ("ch8_ex83_q14", 71, [415, 370, 675, 495], "ex83_q14.png", "Ex 8.3 Q14 polygon ABCDE", 14),
    ("ch8_ex83_q15", 71, [155, 565, 365, 730], "ex83_q15.png", "Ex 8.3 Q15 polygon ABCDEF", 14),
    ("ch8_ex83_q16", 71, [420, 575, 660, 705], "ex83_q16.png", "Ex 8.3 Q16 polygon ABCDE", 14),
    ("ch8_ex83_q17", 71, [110, 740, 340, 865], "ex83_q17.png", "Ex 8.3 Q17 quadrilateral ABCD", 14),
    ("ch8_ex83_q18", 71, [385, 735, 690, 870], "ex83_q18.png", "Ex 8.3 Q18 polygon ABCDEFGH", 14),
    ("ch8_ex83_q19", 72, [715, 80, 945, 205], "ex83_q19.png", "Ex 8.3 Q19 trapezium ABCD", 14),
    ("ch8_ex83_q20", 72, [145, 290, 385, 440], "ex83_q20.png", "Ex 8.3 Q20 polygon ABCDE", 14),
    ("ch8_ex83_q21", 72, [595, 285, 780, 445], "ex83_q21.png", "Ex 8.3 Q21 polygon ABCDEF", 14),
    ("ch8_ex83_q22", 72, [145, 470, 415, 575], "ex83_q22.png", "Ex 8.3 Q22 polygon ABCDEF", 14),
    ("ch8_ex83_q23", 72, [585, 470, 820, 570], "ex83_q23.png", "Ex 8.3 Q23 polygon ABCDE", 14),
    ("ch8_ex83_q24", 72, [145, 600, 375, 725], "ex83_q24.png", "Ex 8.3 Q24 quadrilateral ABCD", 14),
    ("ch8_ex83_q25", 72, [575, 595, 825, 710], "ex83_q25.png", "Ex 8.3 Q25 triangle ABC", 14),
    ("ch8_ex83_q26", 72, [140, 785, 400, 905], "ex83_q26.png", "Ex 8.3 Q26 polygon ABCDEFG", 14),
    ("ch8_ex83_q27", 72, [595, 785, 835, 950], "ex83_q27.png", "Ex 8.3 Q27 polygon ABCDEFGH", 14),
    ("ch8_ex83_q28", 73, [640, 80, 950, 240], "ex83_q28.png", "Ex 8.3 Q28 garden layout", 14),
    ("ch8_ex83_q29", 73, [595, 280, 870, 490], "ex83_q29.png", "Ex 8.3 Q29 polygon ABCDE", 14),
    ("ch8_ex83_q30", 73, [670, 525, 900, 685], "ex83_q30.png", "Ex 8.3 Q30 triangle ABC", 14),
    ("ch8_ex83_q31", 73, [715, 730, 905, 830], "ex83_q31.png", "Ex 8.3 Q31 segment AB", 14),
    # Exercise 8.4 figures
    ("ch8_ex84_q01", 88, [695, 145, 948, 330], "ex84_q01.png", "Ex 8.4 Q1 coordinate plane A B C D E F", 14),
    ("ch8_ex84_q06", 88, [690, 710, 980, 885], "ex84_q06.png", "Ex 8.4 Q6 coordinate plane A and B", 14),
    ("ch8_ex84_q07", 89, [585, 70, 918, 240], "ex84_q07.png", "Ex 8.4 Q7 points C and D", 14),
    ("ch8_ex84_q08", 89, [635, 270, 918, 485], "ex84_q08.png", "Ex 8.4 Q8 fine grid with D prime and E prime", 14),
    ("ch8_ex84_q11", 89, [620, 680, 918, 850], "ex84_q11.png", "Ex 8.4 Q11 points P Q R", 14),
    ("ch8_ex84_q12", 90, [700, 70, 948, 220], "ex84_q12.png", "Ex 8.4 Q12 lines L1 and L2", 14),
    ("ch8_ex84_q17", 90, [685, 610, 948, 770], "ex84_q17.png", "Ex 8.4 Q17 points A B C D", 14),
    ("ch8_ex84_q19", 91, [645, 105, 835, 270], "ex84_q19.png", "Ex 8.4 Q19 points A B C and images", 14),
    ("ch8_ex84_q20", 91, [710, 290, 898, 430], "ex84_q20.png", "Ex 8.4 Q20 lines L1 and L2 with P", 14),
    ("ch8_ex84_q21", 91, [625, 455, 895, 605], "ex84_q21.png", "Ex 8.4 Q21 points E F G and line L", 14),
    ("ch8_ex84_q23", 91, [660, 730, 918, 920], "ex84_q23.png", "Ex 8.4 Q23 points X Y Z and images", 14),
    ("ch8_ex84_q24", 92, [725, 75, 948, 235], "ex84_q24.png", "Ex 8.4 Q24 point P", 14),
    ("ch8_ex84_q26", 92, [735, 330, 948, 505], "ex84_q26.png", "Ex 8.4 Q26 coordinate plane A B C", 14),
    ("ch8_ex84_q28", 92, [725, 635, 948, 800], "ex84_q28.png", "Ex 8.4 Q28 point A", 14),
    ("ch8_ex84_q29", 93, [670, 73, 918, 250], "ex84_q29.png", "Ex 8.4 Q29 points P Q and line L", 14),
    ("ch8_ex84_q31", 93, [655, 430, 950, 580], "ex84_q31.png", "Ex 8.4 Q31 points A and B", 14),
    ("ch8_ex84_q32", 93, [635, 640, 918, 850], "ex84_q32.png", "Ex 8.4 Q32 point K on grid", 14),
    # Chapter Quiz figures
    ("ch8_quiz_q04", 94, [725, 335, 945, 485], "quiz_q04.png", "Chapter Quiz 8 Q4 points A B C D", 14),
    ("ch8_quiz_q05", 94, [730, 520, 935, 635], "quiz_q05.png", "Chapter Quiz 8 Q5 horizontal segment PQ", 14),
    ("ch8_quiz_q08", 95, [695, 100, 945, 185], "quiz_q08.png", "Chapter Quiz 8 Q8 vertical segment AB", 14),
    ("ch8_quiz_q09", 95, [625, 330, 885, 480], "quiz_q09.png", "Chapter Quiz 8 Q9 polygon ABCDEFG", 14),
    ("ch8_quiz_q11", 95, [645, 725, 905, 860], "quiz_q11.png", "Chapter Quiz 8 Q11 quadrilateral P'Q'R'S'", 14),
    # Revision Exercise 8 figures
    ("ch8_rev8_q01", 96, [670, 175, 948, 305], "rev8_q01.png", "Revision 8 Q1 coordinate plane A B C D E", 14),
    ("ch8_rev8_q02", 96, [670, 345, 948, 510], "rev8_q02.png", "Revision 8 Q2 blank coordinate plane", 14),
    ("ch8_rev8_q03", 96, [605, 560, 948, 675], "rev8_q03.png", "Revision 8 Q3 blank fine grid", 14),
    ("ch8_rev8_q05", 96, [745, 825, 938, 985], "rev8_q05.png", "Revision 8 Q5 route of a car", 14),
    ("ch8_rev8_q06", 97, [670, 80, 905, 220], "rev8_q06.png", "Revision 8 Q6 polygon ABCDEF", 14),
    ("ch8_rev8_q07", 97, [115, 290, 300, 395], "rev8_q07.png", "Revision 8 Q7 triangle ABC", 14),
    ("ch8_rev8_q08", 97, [435, 280, 645, 395], "rev8_q08.png", "Revision 8 Q8 quadrilateral ABCD", 14),
    ("ch8_rev8_q10", 97, [130, 545, 300, 705], "rev8_q10.png", "Revision 8 Q10 pentagon ABCDE", 14),
    ("ch8_rev8_q11", 97, [485, 560, 760, 685], "rev8_q11.png", "Revision 8 Q11 polygon ABCDE", 14),
    ("ch8_rev8_q12", 97, [695, 730, 910, 825], "rev8_q12.png", "Revision 8 Q12 parallelogram ABCD", 14),
    ("ch8_rev8_q13", 97, [730, 850, 922, 945], "rev8_q13.png", "Revision 8 Q13 point A", 14),
    ("ch8_rev8_q17", 98, [715, 350, 950, 505], "rev8_q17.png", "Revision 8 Q17 polygon ABCDEFGHIJ", 14),
    ("ch8_rev8_q18", 98, [755, 565, 945, 670], "rev8_q18.png", "Revision 8 Q18 rectangle and square", 14),
    ("ch8_rev8_q19", 98, [740, 720, 940, 840], "rev8_q19.png", "Revision 8 Q19 rectangle ABCD", 14),
    ("ch8_rev8_q21", 99, [135, 110, 330, 215], "rev8_q21.png", "Revision 8 Q21 pentagon ABCDEF", 14),
    ("ch8_rev8_q22", 99, [485, 105, 710, 210], "rev8_q22.png", "Revision 8 Q22 quadrilateral ABDE", 14),
    ("ch8_rev8_q23", 99, [140, 265, 345, 365], "rev8_q23.png", "Revision 8 Q23 pentagon ABCDE", 14),
    ("ch8_rev8_q24", 99, [460, 240, 770, 365], "rev8_q24.png", "Revision 8 Q24 triangle ABC", 14),
    ("ch8_rev8_q25", 99, [665, 410, 920, 565], "rev8_q25.png", "Revision 8 Q25 quadrilateral ABCD", 14),
    ("ch8_rev8_q26", 99, [650, 590, 915, 765], "rev8_q26.png", "Revision 8 Q26 points A B and line L", 14),
    ("ch8_rev8_q31", 100, [735, 450, 950, 560], "rev8_q31.png", "Revision 8 Q31 point A", 14),
    ("ch8_rev8_q37", 101, [265, 605, 470, 715], "rev8_q37.png", "Revision 8 Q37 square ABCD", 14),
    ("ch8_rev8_q38", 101, [195, 770, 345, 855], "rev8_q38.png", "Revision 8 Q38 triangle ABC", 14),
    ("ch8_rev8_q39", 101, [605, 135, 850, 210], "rev8_q39.png", "Revision 8 Q39 pentagon ABCDE", 14),
    ("ch8_rev8_q44", 102, [760, 110, 948, 260], "rev8_q44.png", "Revision 8 Q44 points P and Q", 14),
    # Investigation Task
    ("ch8_inv_q01", 103, [195, 295, 710, 585], "inv_q01.png", "Investigation Task Q1 concert seating plan", 14),
]

from PIL import Image as _Image

CROP_WHITE_BORDER = 24


def _pad_crop_with_white(info, border=CROP_WHITE_BORDER):
    """Add a clean white margin to the saved crop and report true final margins."""
    path = info["out_path"]
    im = _Image.open(path).convert("RGB")
    canvas = _Image.new("RGB", (im.width + 2 * border, im.height + 2 * border), (255, 255, 255))
    canvas.paste(im, (border, border))
    canvas.save(path, "PNG", optimize=True)
    info["ink_margins"] = (border, border, border, border)
    return info


crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = crop_figure_clean(pg, box, os.path.join(FIG_DIR, fname), margin=pad)
    crop_results.append({"id": qid, "stem": desc, "info": _pad_crop_with_white(info)})

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1B\verify_sheets\verify_ch8",
    per_sheet=6,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(8, "08 Coordinate Geometry (1)", "ch8", "1B",
                    "教图 创新数学【教材 英文版】 1B", PDF_PATH)

# ==================== 08.01 Quick Drill (1 - 2) ====================
N = "08.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 76, "Quick Drill", "short_answer",
       "(a) If $P(-3, 2)$ is translated 4 units to the right to a point $P'$, find the coordinates of $P'$.\n(b) If $Q(-2, 1)$ is translated 5 units downwards to a point $Q'$, find the coordinates of $Q'$.",
       "(a) $(1, 2)$  (b) $(-2, -4)$")
cb.add(K, N, 2, 80, "Quick Drill", "short_answer",
       "If $P(-5, -8)$ is reflected with respect to the $x$-axis to a point $P'$, find the coordinates of $P'$.",
       "$(-5, 8)$")

# ==================== 08.02 Test Yourself (1 - 2) ====================
N = "08.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 76, "Test Yourself", "short_answer",
       "(a) If $A(-1, -7)$ is translated 3 units upwards to a point $A'$, find the coordinates of $A'$.\n(b) If $B(4, 4)$ is translated 7 units to the left to a point $B'$, find the coordinates of $B'$.",
       "(a) $(-1, -4)$  (b) $(-3, 4)$")
cb.add(K, N, 2, 80, "Test Yourself", "short_answer",
       "If $Q(-6, 2)$ is reflected with respect to the $y$-axis to a point $Q'$, find the coordinates of $Q'$.",
       "$(6, 2)$")

# ==================== 08.03 Classwork (1 - 16) ====================
N = "08.03 Classwork"
K = "classwork"
cw_rows = [
    (1, 44, "(a) Write down the coordinates of four points $A$, $B$, $C$ and $D$ in the figure.\n(b) In which quadrants do $A$, $B$, $C$ and $D$ lie?",
     "(a) $A(1, 4)$, $B(5, -3)$, $C(-3, 2)$, $D(-5, -1)$\n(b) $A$: I, $B$: IV, $C$: II, $D$: III", "cw8_1.png"),
    (2, 45, "(a) Plot the following points on the given rectangular coordinate plane.\n$P(4, 3)$, $Q(1, 3)$, $R(-3, 3)$, $S(-1, 5)$\n(b) Draw the line segment $PR$. Do $Q$ and $S$ lie on $PR$?",
     "(a) Plot $P(4, 3)$, $Q(1, 3)$, $R(-3, 3)$ and $S(-1, 5)$ on the coordinate plane.\n(b) $Q$: yes, $S$: no", "cw8_2.png"),
    (3, 45, "(a) Mark $M$ and $N$ on the rectangular coordinate plane and write down their coordinates.\n(b) Write down the coordinates of the point of intersection of (i) $L_3$ and the $x$-axis, (ii) $L_2$ and the $y$-axis.",
     "(a) $M(6, 4)$, $N(6, -3)$\n(b) (i) $(6, 0)$  (ii) $(0, 4)$", "cw8_3.png"),
    (4, 47, "(a) Plot the following points on the given graph paper.\n$A(-2, 0)$, $B(-6, -6)$, $C(2, 4)$, $D(2, -10)$, $E(8, -6)$\n(b) (i) Draw the line segment $BE$. Is $BE$ a horizontal line segment?\n(ii) Write down the $y$-coordinates of $B$ and $E$.\n(c) (i) Draw the line segment $CD$. Is $CD$ a vertical line segment?\n(ii) Write down the $x$-coordinates of $C$ and $D$.",
     "(a) Plot the five given points on the graph paper.\n(b) (i) Yes  (ii) $B$: $-6$, $E$: $-6$\n(c) (i) Yes  (ii) $C$: 2, $D$: 2", "cw8_4.png"),
    (5, 56, "(a) Find the lengths of $FG$ and $GH$.\n(b) Find the perimeter of the rectangle $EFGH$.",
     "(a) $FG = 5$ units, $GH = 2$ units\n(b) 14 units", "cw8_5.png"),
    (6, 56, "(a) Write down the coordinates of $Q$ and $S$.\n(b) Find the perimeter of the rectangle $PQRS$.",
     "(a) $Q(5, -4)$, $S(-4, 1)$\n(b) 28 units", "cw8_6.png"),
    (7, 57, "If the distance between $C(-1, -5)$ and $D(h, -5)$ is 4 units, find the possible values of $h$.",
     "$-5$, 3", None),
    (8, 64, "Find the area of the parallelogram $ABCD$ in the figure.",
     "35 sq. units", "cw8_8.png"),
    (9, 65, "Find the area of the polygon $ABCDEF$ in the figure.",
     "48.5 sq. units", "cw8_9.png"),
    (10, 67, "Find the area of $\\triangle PQR$ in the figure.",
     "24 sq. units", "cw8_10.png"),
    (11, 68, "Find the area of the polygon $PQRSTUV$ in the figure.",
     "92 sq. units", "cw8_11.png"),
    (12, 77, "$D(-3, 0)$ is translated 4 units to the left and then 5 units downwards to a point $D'$. Find the coordinates of $D'$.",
     "$(-7, -5)$", None),
    (13, 77, "(a) Describe the possible translation of $Q$.\n(b) Find the coordinates of $P'$ and $R'$.",
     "(a) Translate to the right by 7 units and then downwards by 4 units.\n(b) $P'(4, 0)$, $R'(5, -3)$", "cw8_13.png"),
    (14, 81, "$L$ is a horizontal line and it cuts the $y$-axis at $(0, -2)$. If $B(5, 3)$ is reflected with respect to $L$ to a point $B'$, find the coordinates of $B'$.",
     "$(5, -7)$", None),
    (15, 85, "(a) $C(-3, 5)$ is rotated anti-clockwise about the origin through $270^\\circ$ to a point $C'$. Find the coordinates of $C'$.\n(b) $D(3, -4)$ is rotated clockwise about the origin through $270^\\circ$ to a point $D'$. Find the coordinates of $D'$.",
     "(a) $(5, 3)$\n(b) $(4, 3)$", None),
    (16, 85, "$M(-4, 7)$ is translated to the right by 8 units and then downwards by 4 units to a point $M'$. $N(-2, 4)$ is rotated clockwise about the origin through $270^\\circ$ to a point $N'$.\n(a) Find the coordinates of $M'$ and $N'$.\n(b) Is $MN'$ perpendicular to $M'N$? Explain your answer.",
     "(a) $M'(4, 3)$, $N'(-4, -2)$\n(b) No", None),
]
for qn, pg, st, an, fig in cw_rows:
    cb.add(K, N, qn, pg, "Classwork", "short_answer", st, an, figure=fig, title_num=f"#8.{qn}")

# ==================== 08.04 Concept Check (1 - 19) ====================
N = "08.04 Concept Check"
K = "concept_check"
cc_idx = 0
def add_cc(pg, st, an, figure=None, qtype="short_answer", options=None, correct=None):
    global cc_idx
    cc_idx += 1
    cb.add(K, N, cc_idx, pg, "Concept Check", qtype, st, an,
           options=options, correct=correct, figure=figure)

# CC 1 (p43)
add_cc(43, "[CC1 #1] Write down the coordinates of $A$ in the figure.", "$(3, 2)$", "cc1_q14.png")
add_cc(43, "[CC1 #2] Write down the coordinates of $B$ in the figure.", "$(-4, 1)$", "cc1_q14.png")
add_cc(43, "[CC1 #3] Write down the coordinates of $C$ in the figure.", "$(2, 0)$", "cc1_q14.png")
add_cc(43, "[CC1 #4] Write down the coordinates of $D$ in the figure.", "$(-2, -1)$", "cc1_q14.png")
add_cc(43, "[CC1 #5] Plot the following points on the given rectangular coordinate plane.\n$A(3, 2)$, $B(2, 3)$, $C(-1, 3)$, $D(-2, -2)$, $E(4, 0)$",
       "Plot $A(3, 2)$, $B(2, 3)$, $C(-1, 3)$, $D(-2, -2)$ and $E(4, 0)$ on the coordinate plane.", "cc1_q5.png")
# CC 2 (p55)
add_cc(55, "[CC2 #1] Find the distance between $A(2, 3)$ and $B(2, -6)$.", "9 units")
add_cc(55, "[CC2 #2] Find the distance between $P(-8, -10)$ and $Q(5, -10)$.", "13 units")
add_cc(55, "[CC2 #3] Find the distance between $R(0, 12)$ and $S(0, 0)$.", "12 units")
# CC 3 (p63)
add_cc(63, "[CC3 #1] Find the area of the polygon in the figure.", "$40\\text{ cm}^2$", "cc3_q1.png")
add_cc(63, "[CC3 #2] Find the area of the polygon in the figure.", "$99\\text{ cm}^2$", "cc3_q2.png")
add_cc(63, "[CC3 #3] Find the area of the polygon in the figure.", "$14\\text{ cm}^2$", "cc3_q3.png")
add_cc(63, "[CC3 #4] Find the area of the polygon in the figure.", "$36\\text{ cm}^2$", "cc3_q4.png")
# CC 4 (p64)
add_cc(64, "[CC4 #1] Find the area of the polygon by the splitting method.", "$84\\text{ cm}^2$", "cc4_q1.png")
add_cc(64, "[CC4 #2] Find the area of the polygon by the splitting method.", "$141\\text{ cm}^2$", "cc4_q2.png")
# CC 5 (p66)
add_cc(66, "[CC5 #1] Find the area of the polygon by the filling method.", "$76\\text{ cm}^2$", "cc5_q1.png")
add_cc(66, "[CC5 #2] Find the area of the polygon by the filling method.", "$157\\text{ cm}^2$", "cc5_q2.png")
add_cc(66, "[CC5 #3] Find the area of the polygon by the filling method.", "$156\\text{ cm}^2$", "cc5_q3.png")
# CC 6 (p75)
add_cc(75, "[CC6 #1] Point $A$ is translated 7 units to the left and then 2 units downwards to a point $A'$. Plot the point $A'$ on the given graph paper.",
       "$A'$ is obtained by moving $A$ 7 units to the left and then 2 units downwards; plot it at that position.", "cc6_q1.png")
add_cc(75, "[CC6 #2] Point $B$ is translated ______ units to the right/left and then ______ units upwards/downwards to a point $B'$. Fill in the blanks.",
       "6, right, 4, downwards", "cc6_q2.png")

# ==================== 08.05 Consolidation (1 - 14) ====================
N = "08.05 Consolidation"
K = "consolidation"
cs_idx = 0
def add_cs(pg, st, an, figure=None):
    global cs_idx
    cs_idx += 1
    cb.add(K, N, cs_idx, pg, "Consolidation", "short_answer", st, an, figure=figure)

# C1 (p49)
add_cs(49, "[C1 #1] The figure shows a rectangular coordinate plane.\n(a) Write down the coordinates of five points $A$, $B$, $C$, $D$ and $E$.\n(b) In which quadrants do $A$, $B$, $C$, $D$ and $E$ lie?",
       "(a) $A(10, 20)$, $B(-20, -10)$, $C(-15, 10)$, $D(25, 15)$, $E(15, -5)$\n(b) $A$: I, $B$: III, $C$: II, $D$: I, $E$: IV", "cons1_q1.png")
add_cs(49, "[C1 #2] (a) Plot the following points on the given rectangular coordinate plane.\n$A(-5, 5)$, $B(-3, -6)$, $C(0, -2)$, $D(3, -6)$, $E(5, 5)$\n(b) Draw the line segments $AB$, $BC$, $CD$ and $DE$. Which letter is formed?",
       "(a) Plot the five given points on the coordinate plane.\n(b) W", "cons1_q2.png")
add_cs(49, "[C1 #3] (a) Plot the following points on the given rectangular coordinate plane.\n$A(3, 2)$, $B(-4, -5)$, $C(-5, 2)$\n(b) Draw the line segment $AC$. Is $AC$ parallel to the $x$-axis?\n(c) Draw the line segment $AB$. Write down the coordinates of the point of intersection of $AB$ and the $x$-axis.",
       "(a) Plot $A(3, 2)$, $B(-4, -5)$ and $C(-5, 2)$ on the coordinate plane.\n(b) Yes\n(c) $(1, 0)$", "cons1_q3.png")
add_cs(49, "[C1 #4] The figure shows the area B4 in the Open Problem. In order to describe the location of the treasure precisely, we add the rectangular coordinate system to the map. Write down the coordinates of the location of the treasure.",
       "$(-2, -3)$", "cons1_q4.png")
# C2 (p57)
add_cs(57, "[C2 #1] The figure shows two points $A(-5, 2)$ and $B(3, 2)$.\n(a) Find the length of $AB$.\n(b) If $M$ is a point on $AB$ such that $AM = MB$, find the coordinates of $M$.",
       "(a) 8 units\n(b) $(-1, 2)$", "cons2_q1.png")
add_cs(57, "[C2 #2] In the figure, $L$ is a vertical line which passes through $(-3, 0)$.\n(a) Draw a horizontal line segment from $P(2, 4)$ to $L$. Mark the point of intersection of the line segment and $L$ as $Q$.\n(b) Write down the coordinates of $Q$.\n(c) Find the shortest distance from $P$ to $L$.",
       "(a) Draw the horizontal segment from $P(2, 4)$ to $L$; the intersection is $Q$.\n(b) $(-3, 4)$\n(c) 5 units", "cons2_q2.png")
add_cs(57, "[C2 #3] $P$ is a moving point on a rectangular coordinate plane. $P$ first moves horizontally from $(1, 6)$ to $(-4, 6)$ and then moves vertically from $(-4, 6)$ to $(-4, 2)$. Find the total length of the paths that $P$ moves.",
       "9 units")
# C3 (p69)
add_cs(69, "[C3 #1] The figure shows a triangle $ABC$.\n(a) Take $AB$ as the base. Find the height of $\\triangle ABC$.\n(b) If the area of $\\triangle ABC$ is 40 sq. units, find the value of $k$.",
       "(a) 10 units\n(b) $-5$", "cons3_q1.png")
add_cs(69, "[C3 #2] Find the area of $\\triangle ABC$ in the figure.", "23.5 sq. units", "cons3_q2.png")
add_cs(69, "[C3 #3] According to the figure, find the area of (a) the polygon $FGHI$, (b) the shaded region.",
       "(a) 4 sq. units\n(b) 46 sq. units", "cons3_q3.png")
# C4 (p87)
add_cs(87, "[C4 #1] The figure shows two points $A$ and $B$ on a rectangular coordinate plane. Points $A$ and $B$ are transformed to points $A'$ and $B'$ respectively under the same translation. Suppose that the coordinates of $A'$ are $(0, 1)$.\n(a) Describe the possible translation of $A$.\n(b) Find the coordinates of $B'$.",
       "(a) Translate to the right by 3 units and then downwards by 4 units.\n(b) $(-1, -2)$", "cons4_q1.png")
add_cs(87, "[C4 #2] The figure shows two points $A$ and $B$ on a rectangular coordinate plane. $L$ is a vertical line. Point $A$ is reflected with respect to the $y$-axis to a point $A'$. Point $B$ is reflected with respect to $L$ to a point $B'$.\n(a) Find the coordinates of $A'$ and $B'$.\n(b) Consider the line segments $AA'$ and $BB'$. Which line segment is longer?",
       "(a) $A'(-4, 5)$, $B'(-1, 1)$\n(b) $AA'$", "cons4_q2.png")
add_cs(87, "[C4 #3] Points $A$ and $B$ are rotated clockwise about the origin through $270^\\circ$ to points $A'$ and $B'$ respectively.\n(a) If the coordinates of $A$ are $(2, 1)$, find the coordinates of $A'$.\n(b) If the coordinates of $B'$ are $(-4, -2)$, find the coordinates of $B$.",
       "(a) $(-1, 2)$\n(b) $(-2, 4)$")
add_cs(87, "[C4 #4] $A(-7, -2)$ is reflected with respect to the $y$-axis to $B$. $B$ is rotated clockwise about the origin through $90^\\circ$ to $C$. $C$ is translated 8 units upwards and then 5 units to the left to $D$. Find the coordinates of $D$.",
       "$(-7, 1)$")

# ==================== 08.06 Exercise 8.1 (1 - 23) ====================
N = "08.06 Exercise 8.1"
K = "ex8_1"
ex81_items = [
    (1, 50, "Warm-up", "Write down the $x$-coordinate of each of the following points.\n(a) $A(2, -3)$\n(b) $B(-5, 8)$", "(a) 2\n(b) $-5$", None),
    (2, 50, "Warm-up", "Write down the $y$-coordinate of each of the following points.\n(a) $X(-4, 0)$\n(b) $Y(0, -1)$", "(a) 0\n(b) $-1$", None),
    (3, 50, "Level 1", "Write down the coordinates of points $P$ and $Q$ in each of the following rectangular coordinate planes.",
     "(a) $P(0, 1)$, $Q(-3, -2)$\n(b) $P(7, 2)$, $Q(5, 0)$\n(c) $P(-5, 3)$, $Q(12, -9)$\n(d) $P(-15, -10)$, $Q(-26, -19)$", "ex81_q03.png"),
    (4, 50, "Level 1", "The figure shows a rectangular coordinate plane.\n(a) Write down the coordinates of four points $A$, $B$, $C$ and $D$.\n(b) In which quadrants do $A$, $B$, $C$ and $D$ lie?",
     "(a) $A(-4, 2)$, $B(-8, -3)$, $C(1, -5)$, $D(-5, -1)$\n(b) $A$: II, $B$: III, $C$: IV, $D$: III", "ex81_q04.png"),
    (5, 50, "Level 1", "The figure shows a rectangular coordinate plane.\n(a) Write down the coordinates of four points $A$, $B$, $C$ and $D$.\n(b) In which quadrants do $A$, $B$, $C$ and $D$ lie?",
     "(a) $A(-4, 8)$, $B(2, 6)$, $C(-8, -2)$, $D(6, -6)$\n(b) $A$: II, $B$: I, $C$: III, $D$: IV", "ex81_q05.png"),
    (6, 51, "Level 1", "Refer to the rectangular coordinate plane. Write down the coordinates of the point(s) which lie(s)\n(a) on the $x$-axis,\n(b) on the $y$-axis,\n(c) in quadrant III,\n(d) in quadrant IV.",
     "(a) $(5, 0)$\n(b) $(0, 2)$\n(c) $(-3, -2)$\n(d) $(1, -4)$", "ex81_q06.png"),
    (7, 51, "Level 1", "(a) Plot the following points on the given rectangular coordinate plane.\n$S(3, -7)$, $T(-3, -7)$, $U(1, -6)$, $V(8, -7)$\n(b) Draw the line segment $TV$. Do $S$ and $U$ lie on $TV$?",
     "(a) Plot the four given points on the coordinate plane.\n(b) $S$: yes, $U$: no", "ex81_q07.png"),
    (8, 51, "Level 1", "(a) Plot the following points on the given rectangular coordinate plane.\n$P(-3, -2)$, $Q(2, 4)$, $R(-1, -1)$, $S(0, 1)$\n(b) Draw the line segment $PQ$. Do $R$ and $S$ lie on $PQ$?",
     "(a) Plot the four given points on the coordinate plane.\n(b) $R$: no, $S$: no", "ex81_q08.png"),
    (9, 51, "Level 1", "(a) Plot the following points on the given rectangular coordinate plane.\n$A(8, -8)$, $B(8, 10)$, $C(0, -6)$, $D(15, -6)$, $E(-10, 7)$, $F(3, 7)$\n(b) Draw the line segments $AB$, $CD$ and $EF$.\n(i) Which line segment(s) is/are parallel to the $x$-axis?\n(ii) Which line segment(s) is/are parallel to the $y$-axis?",
     "(a) Plot the six given points on the coordinate plane.\n(b) (i) $CD$, $EF$\n(ii) $AB$", "ex81_q09.png"),
    (10, 52, "Level 1", "(a) Plot the following points on the given rectangular coordinate plane.\n$A(3, 2)$, $B(7, -6)$, $C(-5, -6)$, $D(-4, 2)$\n(b) Draw the line segments $AB$, $BC$, $CD$ and $DA$. What kind of quadrilateral is $ABCD$?",
     "(a) Plot the four given points on the coordinate plane.\n(b) Trapezium", "ex81_q10.png"),
    (11, 52, "Level 1", "(a) Plot two points $A(-1, 1.5)$ and $B(2, -1.5)$ on the given rectangular coordinate plane.\n(b) Draw the line segment $AB$. It is given that $C(a, 1)$ is a point on $AB$. Find the value of $a$.",
     "(a) Plot $A(-1, 1.5)$ and $B(2, -1.5)$ on the coordinate plane.\n(b) $-0.5$", "ex81_q11.png"),
    (12, 52, "Level 1", "In each of the following figures, write down the coordinates of the point of intersection of $L_1$ and $L_2$.",
     "(a) $(4, -2)$\n(b) $(2, 1)$", "ex81_q12.png"),
    (13, 52, "Level 1", "The figure shows a rectangular coordinate plane. Let $P$ be the point of intersection of $L_1$ and $L_3$. Let $Q$ be the point of intersection of $L_2$ and $L_3$.\n(a) Mark $P$ and $Q$ on the rectangular coordinate plane and write down their coordinates.\n(b) Write down the coordinates of the point of intersection of (i) $L_1$ and the $y$-axis, (ii) $L_2$ and the $x$-axis.",
     "(a) $P(8, -1)$, $Q(4, -2)$\n(b) (i) $(0, 6)$\n(ii) $(4, 0)$", "ex81_q13.png"),
    (14, 53, "Level 1", "(a) Plot the following points on the given rectangular coordinate plane.\n$A(2, -3)$, $B(2, 1)$, $C(-6, 5)$\n(b) Draw the line segment $AC$ and write down the $x$-coordinate of the point of intersection of $AC$ and the $x$-axis.\n(c) Draw the line segment $BC$ and write down the $y$-coordinate of the point of intersection of $BC$ and the $y$-axis.",
     "(a) Plot $A(2, -3)$, $B(2, 1)$ and $C(-6, 5)$ on the coordinate plane.\n(b) $-1$\n(c) 2", "ex81_q14.png"),
    (15, 53, "Level 2", "The figure shows a rectangular coordinate plane.\n(a) Write down the coordinates of four points $A$, $B$, $C$ and $D$.\n(b) Plot the following points on the given rectangular coordinate plane.\n$E(2.4, 1.8)$, $F(-2, -0.4)$, $G(-1.7, 0)$, $H(2.1, -1.5)$",
     "(a) $A(0.2, 1.2)$, $B(-1.3, 0.5)$, $C(0, -1.6)$, $D(1.6, -1.9)$\n(b) Plot the four given points on the coordinate plane.", "ex81_q15.png"),
    (16, 53, "Level 2", "The figure shows three points $A$, $B$ and $C$ on a rectangular coordinate plane. $D$ is a point on the same rectangular coordinate plane such that $ABCD$ is a rectangle.\n(a) Plot the point $D$ on the rectangular coordinate plane.\n(b) Write down the coordinates of $D$.",
     "(a) Plot $D$ so that $ABCD$ forms a rectangle.\n(b) $(-2, -1)$", "ex81_q16.png"),
    (17, 53, "Level 2", "(a) Plot the following points on the given graph paper.\n$A(-4, -1)$, $B(2, 5)$, $C(-4, 3)$, $D(1, -2)$, $E(-6, 5)$\n(b) (i) Join two points in (a) to draw a horizontal line segment.\n(ii) Write down the $y$-coordinates of the two points in (b)(i).\n(c) (i) Join two points in (a) to draw a vertical line segment.\n(ii) Write down the $x$-coordinates of the two points in (c)(i).",
     "(a) Plot the five given points on the graph paper.\n(b) (i) Join $B$ and $E$.\n(ii) 5\n(c) (i) Join $A$ and $C$.\n(ii) $-4$", "ex81_q17.png"),
    (18, 54, "Level 2", "(a) Plot the following points on the given graph paper.\n$A(10, 5)$, $B(10, -6)$, $C(2, -6)$, $D(-6, 8)$, $E(4, -3)$\n(b) Draw the line segments $AB$, $BC$, $BD$ and $BE$. Which of them is a (i) horizontal line segment? (ii) vertical line segment?\n(c) Find the coordinates of the point of intersection when $BC$ is extended to intersect with the $y$-axis.",
     "(a) Plot the five given points on the graph paper.\n(b) (i) $BC$\n(ii) $AB$\n(c) $(0, -6)$", "ex81_q18.png"),
    (19, 54, "Level 2", "(a) Plot the following points on a rectangular coordinate plane.\n$A(1, 2)$, $B(3, 6)$, $C(-2, 4)$, $D(-3, -6)$, $E(-1, -2)$\n(b) Which four points lie on the same straight line?\n(c) Does the straight line in (b) pass through the origin?",
     "(a) Plot the five given points on a rectangular coordinate plane.\n(b) $A$, $B$, $D$, $E$\n(c) Yes", None),
    (20, 54, "Level 2", "(a) Plot the following points on a rectangular coordinate plane.\n$A(5, 1)$, $B(0, 6)$, $C(-3, 5)$, $D(-4, -2)$\n(b) Does the origin lie inside the quadrilateral $ABCD$?\n(c) Write down the coordinates of the point of intersection of $AD$ and the $x$-axis.\n(d) Draw the line segments $AC$ and $BD$. Write down the coordinates of the point of intersection of $AC$ and $BD$.",
     "(a) Plot the four given points on a rectangular coordinate plane.\n(b) Yes\n(c) $(2, 0)$\n(d) $(-1, 4)$", None),
    (21, 54, "Level 2", "(a) Plot three points $P(0, 4)$, $Q(5, -6)$ and $R(7, -2)$ on a rectangular coordinate plane.\n(b) Let $S(h, k)$ be a point such that\nI. $RS$ is a horizontal line segment, and\nII. $RS$ and $PQ$ intersect at $S$.\nFind the values of $h$ and $k$.\n(c) In which quadrant does $S$ lie?",
     "(a) Plot $P(0, 4)$, $Q(5, -6)$ and $R(7, -2)$ on a rectangular coordinate plane.\n(b) $h = 3$, $k = -2$\n(c) IV", None),
    (22, 54, "Challenging", "$A(-4, 9)$, $B$ and $C(8, -5)$ are the vertices of $\\triangle ABC$. If $\\triangle ABC$ is a right-angled triangle, write down two possible coordinates of $B$.",
     "$(-4, -5)$, $(8, 9)$", None),
    (23, 54, "Challenging", "(a) Plot three points $A(-2, 1)$, $B(1, -3)$ and $C(5, -3)$ on a rectangular coordinate plane.\n(b) (i) Plot a point $D$ on the same coordinate plane such that $ABCD$ is a parallelogram.\n(ii) Hence, write down the coordinates of $D$.",
     "(a) Plot $A(-2, 1)$, $B(1, -3)$ and $C(5, -3)$ on a rectangular coordinate plane.\n(b) (i) Plot $D$ to complete the parallelogram $ABCD$.\n(ii) $(2, 1)$", None),
]
for qn, pg, lv, st, an, fig in ex81_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 08.07 Exercise 8.2 (1 - 33) ====================
N = "08.07 Exercise 8.2"
K = "ex8_2"
ex82_items = [
    (1, 58, "Warm-up", "In each of the following, determine whether line segment $PQ$ is horizontal or vertical.\n(a) $P(-1, -9)$ and $Q(1, -9)$\n(b) $P(3, -4)$ and $Q(-4, -4)$\n(c) $P(p, -8)$ and $Q(q, -8)$, where $p \\neq q$\n(d) $P(k, a)$ and $Q(k, b)$, where $a \\neq b$",
     "(a) Horizontal\n(b) Horizontal\n(c) Horizontal\n(d) Vertical", None),
    (2, 58, "Warm-up", "Refer to the figure. Fill in the blanks.\n(a) The ______-coordinates of $A$ and $B$ are the same.\n(b) $AB = [(\\_\\_\\_\\_) - (\\_\\_\\_\\_)]$ units = \\_\\_\\_\\_ units",
     "(a) $x$\n(b) $8$, $2$, $6$", "ex82_q02.png"),
    (3, 58, "Warm-up", "Refer to the figure. Fill in the blanks.\n(a) The ______-coordinates of $C$ and $D$ are the same.\n(b) $CD = [(\\_\\_\\_\\_) - (\\_\\_\\_\\_)]$ units = \\_\\_\\_\\_ units",
     "(a) $y$\n(b) $6$, $1$, $5$", "ex82_q03.png"),
    (4, 58, "Level 1", "Find the lengths of the line segments $AB$ and $CD$ in the figure.",
     "$AB = 10$ units, $CD = 4$ units", "ex82_q04.png"),
    (5, 58, "Level 1", "For each of the following pairs of points, determine whether the line passing through the two points is a horizontal line or a vertical line, and find the distance between the two points.\n$A(3, 7)$ and $B(3, 1)$",
     "Vertical line, 6 units", None),
    (6, 58, "Level 1", "For each of the following pairs of points, determine whether the line passing through the two points is a horizontal line or a vertical line, and find the distance between the two points.\n$C(0, -5)$ and $D(9, -5)$",
     "Horizontal line, 9 units", None),
    (7, 58, "Level 1", "For each of the following pairs of points, determine whether the line passing through the two points is a horizontal line or a vertical line, and find the distance between the two points.\n$E(-2, 4)$ and $F(-2, -3)$",
     "Vertical line, 7 units", None),
    (8, 58, "Level 1", "For each of the following pairs of points, determine whether the line passing through the two points is a horizontal line or a vertical line, and find the distance between the two points.\n$G(-6, -10)$ and $H(-5, -10)$",
     "Horizontal line, 1 unit", None),
    (9, 58, "Level 1", "$A(6, -3)$, $B(-3, -3)$ and $C(-6, -3)$ are three points on a rectangular coordinate plane.\n(a) Find the lengths of the line segments $AB$, $BC$ and $AC$.\n(b) Which line segment is the shortest?",
     "(a) $AB = 9$ units, $BC = 3$ units, $AC = 12$ units\n(b) $BC$", None),
    (10, 59, "Level 1", "The figure shows a vertical line segment $AB$.\n(a) Write down the value of $a$.\n(b) Find the distance between $A$ and $B$.",
     "(a) $-2$\n(b) 9 units", "ex82_q10.png"),
    (11, 59, "Level 1", "The figure shows a rectangle $PQRS$.\n(a) Find the lengths of $PS$ and $SR$.\n(b) Find the perimeter of the rectangle $PQRS$.",
     "(a) $PS = 14$ units, $SR = 18$ units\n(b) 64 units", "ex82_q11.png"),
    (12, 59, "Level 1", "In the figure, $ABCD$ is a square. Find its perimeter.",
     "24 units", "ex82_q12.png"),
    (13, 59, "Level 1", "The figure shows a rectangle $ABCD$, which is formed by horizontal and vertical line segments.\n(a) Write down the coordinates of $B$ and $D$.\n(b) Find the perimeter of the rectangle $ABCD$.",
     "(a) $B(1, 6)$, $D(7, 2)$\n(b) 20 units", "ex82_q13.png"),
    (14, 59, "Level 1", "The figure shows a rectangle $CDEF$, which is formed by horizontal and vertical line segments.\n(a) Write down the coordinates of $C$ and $E$.\n(b) Find the perimeter of the rectangle $CDEF$.",
     "(a) $C(-5, -3)$, $E(-8, -9)$\n(b) 18 units", "ex82_q14.png"),
    (15, 60, "Level 1", "The figure shows a rectangle $ABCD$. Find its perimeter.",
     "30 units", "ex82_q15.png"),
    (16, 60, "Level 1", "In the figure, the distance between $A$ and $B$ is 7 units while the distance between $A$ and $C$ is 11 units. Find the values of $b$ and $c$.",
     "$b = 4$, $c = 5$", "ex82_q16.png"),
    (17, 60, "Level 1", "In the figure, the coordinates of two points $M$ and $N$ are $(h, 2)$ and $(4 - 2h, 2)$ respectively. If the distance between $M$ and $N$ is 13 units, find the value of $h$.",
     "$-3$", "ex82_q17.png"),
    (18, 60, "Level 1", "$P(3, 5)$ is a point on a horizontal line segment $AB$ such that $AP = PB = 6$ units. If $A$ is on the left of $B$, find the coordinates of $A$ and $B$.",
     "$A(-3, 5)$, $B(9, 5)$", None),
    (19, 60, "Level 2", "Find the distance between each of the following pairs of points.\n$A(3.2, -4.6)$ and $B(3.2, 2.7)$",
     "7.3 units", None),
    (20, 60, "Level 2", "Find the distance between each of the following pairs of points.\n$C\\left(-\\frac{7}{5}, \\frac{11}{4}\\right)$ and $D\\left(\\frac{16}{5}, \\frac{11}{4}\\right)$",
     "$\\frac{23}{5}$ units (or $4\\frac{3}{5}$ units)", None),
    (21, 60, "Level 2", "The figure shows a polygon $PQRSTU$ where $ST$ is a vertical line segment and $UT$ is a horizontal line segment.\n(a) Find the coordinates of $T$.\n(b) Find the perimeter of the polygon $PQRSTU$.",
     "(a) $(5, -3)$\n(b) 28 units", "ex82_q21.png"),
    (22, 61, "Level 2", "The figure shows two paths which are formed by horizontal and vertical line segments.\nPath I: $H \\to G \\to F \\to E \\to D$\nPath II: $H \\to A \\to B \\to C \\to D$\n(a) Find the lengths of path I and path II.\n(b) Are the two paths equal in length?",
     "(a) Path I: 15 units, Path II: 15 units\n(b) Yes", "ex82_q22.png"),
    (23, 61, "Level 2", "In the figure, $CD$ and $EF$ are horizontal line segments while $DE$ and $FG$ are vertical line segments. Find the length of the path $CDEFG$.",
     "14 units", "ex82_q23.png"),
    (24, 61, "Level 2", "The figure shows a square $PQRS$, which is formed by horizontal and vertical line segments. The perimeter of $PQRS$ is 96 units.\n(a) Find the side length of $PQRS$.\n(b) Find the coordinates of $Q$, $R$ and $S$.",
     "(a) 24 units\n(b) $Q(8, -16)$, $R(8, 8)$, $S(-16, 8)$", "ex82_q24.png"),
    (25, 61, "Level 2", "The figure shows a line segment joining $C(6, 11)$ and $D(6, -3)$.\n(a) Find the length of $CD$.\n(b) If $N$ is a point on $CD$ such that $CN = ND$, find the coordinates of $N$.",
     "(a) 14 units\n(b) $(6, 4)$", "ex82_q25.png"),
    (26, 61, "Level 2", "$A(7, -9)$, $B(-4, -9)$ and $P$ are three points on a straight line. If $AB = BP$, find the coordinates of $P$.",
     "$(-15, -9)$", None),
    (27, 61, "Level 2", "In the figure, $AB$ is a horizontal line segment. If the distance between $A$ and $B$ is $b$ units, find the value of $a$.",
     "3", "ex82_q27.png"),
    (28, 62, "Level 2", "In the figure, $L$ is a horizontal line which passes through $(0, -4)$. Find the shortest distance from $P$ to $L$.",
     "6 units", "ex82_q28.png"),
    (29, 62, "Level 2", "If the distance between $M(b, -1)$ and $N(-2, -1)$ is 16 units, find the possible value(s) of $b$.",
     "$-18$, 14", None),
    (30, 62, "Level 2", "If the length of the line segment joining $M(-7, 2k + 3)$ and $N(-7, 12)$ is 27 units, find the possible value(s) of $k$.",
     "$-9$, 18", None),
    (31, 62, "Level 2", "The coordinates of four points $A$, $B$, $C$ and $D$ are $(6, 6)$, $(6, k)$, $(14, 8)$ and $(14, 18)$ respectively. If $AB = 3CD$, find the possible value(s) of $k$.",
     "$-24$, 36", None),
    (32, 62, "Level 2", "$C(-2, -7)$, $D(-8, -7)$ and $E(-8, 4)$ are three points on a rectangular coordinate plane. If an ant crawls from $C$ to $E$ via $D$, find the shortest distance that the ant crawls.",
     "17 units", None),
    (33, 62, "Challenging", "Figure (a) shows a quadrilateral $ABCD$. The perimeter of $ABCD$ is 68 units.\n(a) Find the value of $k$.\n(b) What kind of quadrilateral is $ABCD$? Explain your answer.\n(c) $ABCD$ is divided into 6 identical rectangles as shown in Figure (b). Find the coordinates of $P$.",
     "(a) 2\n(b) Rectangle\n(c) $(-6, 9)$", "ex82_q33.png"),
]
for qn, pg, lv, st, an, fig in ex82_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 08.08 Exercise 8.3 (1 - 31) ====================
N = "08.08 Exercise 8.3"
K = "ex8_3"
ex83_items = [
    (1, 70, "Warm-up", "Find the area of each of the following plane figures.",
     "(a) 21 sq. units\n(b) 35 sq. units", "ex83_q01.png"),
    (2, 70, "Warm-up", "The figure shows a parallelogram $ABCD$. $E$ is a point on $CD$ such that $BE \\perp CD$.\n(a) Find the coordinates of $E$.\n(b) Find the lengths of $AB$ and $BE$.\n(c) Find the area of the parallelogram $ABCD$.",
     "(a) $(8, 6)$\n(b) $AB = 6$ units, $BE = 4$ units\n(c) 24 sq. units", "ex83_q02.png"),
    (3, 70, "Level 1", "Find the area of the plane figure.", "48 sq. units", "ex83_q03.png"),
    (4, 70, "Level 1", "Find the area of the plane figure.", "28 sq. units", "ex83_q04.png"),
    (5, 70, "Level 1", "Find the area of the plane figure.", "75 sq. units", "ex83_q05.png"),
    (6, 70, "Level 1", "Find the area of the plane figure.", "10 sq. units", "ex83_q06.png"),
    (7, 70, "Level 1", "Find the area of the plane figure.", "20 sq. units", "ex83_q07.png"),
    (8, 70, "Level 1", "Find the area of the plane figure.", "10.5 sq. units", "ex83_q08.png"),
    (9, 71, "Level 1", "In the following, the given points are the vertices of a polygon. Draw the polygon on a rectangular coordinate plane and find its area.\n$(-1, 3)$, $(-1, 0)$, $(6, 1)$",
     "17.5 sq. units", None),
    (10, 71, "Level 1", "In the following, the given points are the vertices of a polygon. Draw the polygon on a rectangular coordinate plane and find its area.\n$(-4, 1)$, $(-4, -1)$, $(1, -1)$, $(1, 4)$",
     "64 sq. units", None),
    (11, 71, "Level 1", "Find the area of the plane figure by the splitting method.", "24 sq. units", "ex83_q11.png"),
    (12, 71, "Level 1", "Find the area of the plane figure by the splitting method.", "18 sq. units", "ex83_q12.png"),
    (13, 71, "Level 1", "Find the area of the plane figure by the splitting method.", "20 sq. units", "ex83_q13.png"),
    (14, 71, "Level 1", "Find the area of the plane figure by the splitting method.", "80 sq. units", "ex83_q14.png"),
    (15, 71, "Level 2", "Find the area of the plane figure by the filling method.", "32 sq. units", "ex83_q15.png"),
    (16, 71, "Level 2", "Find the area of the plane figure by the filling method.", "14 sq. units", "ex83_q16.png"),
    (17, 71, "Level 2", "Find the area of the plane figure by the filling method.", "60 sq. units", "ex83_q17.png"),
    (18, 71, "Level 2", "Find the area of the plane figure by the filling method.", "6 sq. units", "ex83_q18.png"),
    (19, 72, "Level 2", "The figure shows a trapezium $ABCD$.\n(a) Find the height of $ABCD$.\n(b) If the area of $ABCD$ is 48 sq. units, find the coordinates of $C$.",
     "(a) 6 units\n(b) $(12, -4)$", "ex83_q19.png"),
    (20, 72, "Level 2", "Find the area of the plane figure.", "51.5 sq. units", "ex83_q20.png"),
    (21, 72, "Level 2", "Find the area of the plane figure.", "18 sq. units", "ex83_q21.png"),
    (22, 72, "Level 2", "Find the area of the plane figure.", "40 sq. units", "ex83_q22.png"),
    (23, 72, "Level 2", "Find the area of the plane figure.", "10 sq. units", "ex83_q23.png"),
    (24, 72, "Level 2", "Find the area of the plane figure.", "26 sq. units", "ex83_q24.png"),
    (25, 72, "Level 2", "Find the area of the plane figure.", "9.5 sq. units", "ex83_q25.png"),
    (26, 72, "Level 2", "Find the area of the plane figure.", "18 sq. units", "ex83_q26.png"),
    (27, 72, "Level 2", "Find the area of the plane figure.", "33 sq. units", "ex83_q27.png"),
    (28, 73, "Level 2", "The figure shows the layout of a garden. A gardener wants to cover the shaded region by planting grass.\n(a) Find the area of the shaded region.\n(b) The cost of planting the grass for each sq. unit of land is $\\$80$. The gardener claims that the cost of covering the shaded region is less than $\\$2500$. Do you agree? Explain your answer.",
     "(a) 32 sq. units\n(b) No", "ex83_q28.png"),
    (29, 73, "Level 2", "In the figure, the area of the polygon $ABCDE$ is 19 sq. units. If $AE$ is a vertical line segment, find the coordinates of $A$.",
     "$(4, 6)$", "ex83_q29.png"),
    (30, 73, "Challenging", "The figure shows a triangle $ABC$.\n(a) Find the area of $\\triangle ABC$.\n(b) It is given that the length of $AC$ is 30 units. Find the length of $BC$.\n(c) Hence, find the perimeter of $\\triangle ABC$.",
     "(a) 600 sq. units\n(b) 40 units\n(c) 120 units", "ex83_q30.png"),
    (31, 73, "Challenging", "The figure shows the line segment joining $A(1, 2)$ and $B(5, 2)$. It is given that $C$ is a point in the first quadrant such that the area of $\\triangle ABC$ is 6 sq. units.\n(a) Write down 3 possible coordinates of $C$.\n(b) Describe the relationship among the 3 coordinates in (a).",
     "(a) $(1, 5)$, $(2, 5)$, $(3, 5)$ (or other reasonable answers)\n(b) They have the same $y$-coordinate.", "ex83_q31.png"),
]
for qn, pg, lv, st, an, fig in ex83_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 08.09 Exercise 8.4 (1 - 32) ====================
N = "08.09 Exercise 8.4"
K = "ex8_4"
ex84_items = [
    (1, 88, "Warm-up", "According to the figure, find the coordinates of the images after the following transformations.\n(a) $A$ is translated 5 units to the right.\n(b) $B$ is translated 6 units downwards.\n(c) $C$ is reflected with respect to the $y$-axis.\n(d) $D$ is reflected with respect to the $x$-axis.\n(e) $E$ is rotated anti-clockwise about the origin through $270^\\circ$.\n(f) $F$ is rotated about the origin through $180^\\circ$.",
     "(a) $(3, 3)$\n(b) $(2, -5)$\n(c) $(-3, 4)$\n(d) $(-3, 2)$\n(e) $(-1, -4)$\n(f) $(-1, 3)$", "ex84_q01.png"),
    (2, 88, "Level 1", "Find the coordinates of the images after the following translations.\n(a) $P(7, 4)$ is translated 6 units to the left.\n(b) $Q(-1, -5)$ is translated 4 units upwards.",
     "(a) $(1, 4)$\n(b) $(-1, -1)$", None),
    (3, 88, "Level 1", "Find the coordinates of the images after the following translations.\n(a) $R(3.5, -2.5)$ is translated 11 units to the right.\n(b) $S(8, 0)$ is translated 10 units downwards.",
     "(a) $(14.5, -2.5)$\n(b) $(8, -10)$", None),
    (4, 88, "Level 1", "Find the coordinates of the images after the following translations.\n(a) $A(-1, -8)$ is translated 5 units to the right and then 4 units upwards.\n(b) $B(2, 7)$ is translated 3 units downwards and then 2 units to the left.",
     "(a) $(4, -4)$\n(b) $(0, 4)$", None),
    (5, 88, "Level 1", "Find the coordinates of the images after the following translations.\n(a) $A(-4.5, 7.5)$ is translated 8 units downwards and then 6 units to the right.\n(b) $B(0, 3)$ is translated 9 units to the left and then 5 units upwards.",
     "(a) $(1.5, -0.5)$\n(b) $(-9, 8)$", None),
    (6, 88, "Level 1", "The figure shows two points $A$ and $B$ on a rectangular coordinate plane.\n(a) Write down the coordinates of $A$ and $B$.\n(b) If points $A$ and $B$ are translated 8 units to the left to points $A'$ and $B'$ respectively, find the coordinates of $A'$ and $B'$.",
     "(a) $A(2, 4)$, $B(-1, 2)$\n(b) $A'(-6, 4)$, $B'(-9, 2)$", "ex84_q06.png"),
    (7, 89, "Level 1", "The figure shows two points $C$ and $D$ on a rectangular coordinate plane. If points $C$ and $D$ are translated 7 units downwards to points $C'$ and $D'$ respectively, find the coordinates of $C'$ and $D'$.",
     "$C'(4, 1)$, $D'(7, -1)$", "ex84_q07.png"),
    (8, 89, "Level 1", "Refer to the figure.\n(a) A point $D$ is translated 5 units to the right to the point $D'$. Find the coordinates of $D$.\n(b) A point $E$ is translated 8 units to the right and then 9 units downwards to the point $E'$. Find the coordinates of $E$.",
     "(a) $(-1, 8)$\n(b) $(-11, 7)$", "ex84_q08.png"),
    (9, 89, "Level 1", "Find the coordinates of the images after the following reflections.\n(a) $A(8, 1)$ is reflected with respect to the $x$-axis.\n(b) $B(-4, 0)$ is reflected with respect to the $y$-axis.",
     "(a) $(8, -1)$\n(b) $(4, 0)$", None),
    (10, 89, "Level 1", "Find the coordinates of the images after the following reflections.\n(a) $C(7, -7)$ is reflected with respect to the $x$-axis.\n(b) $D(-1, -6)$ is reflected with respect to the $y$-axis.",
     "(a) $(7, 7)$\n(b) $(1, -6)$", None),
    (11, 89, "Level 1", "The figure shows three points $P$, $Q$ and $R$ on a rectangular coordinate plane. If points $P$, $Q$ and $R$ are reflected with respect to the $x$-axis to points $P'$, $Q'$ and $R'$ respectively, find the coordinates of $P'$, $Q'$ and $R'$.",
     "$P'(-2, -2)$, $Q'(-4, 1)$, $R'(5, 3)$", "ex84_q11.png"),
    (12, 90, "Level 1", "Refer to the figure. $A$ and $B$ are reflected with respect to the line $L_1$ to $A'$ and $B'$ respectively, while $C$ and $D$ are reflected with respect to the line $L_2$ to $C'$ and $D'$ respectively.\n(a) Write down the coordinates of the images.\n(b) Draw the images on the coordinate plane.",
     "(a) $A'(-4, 4)$, $B'(0, -1)$, $C'(3, 5)$, $D'(-3, 1)$\n(b) Draw the four images on the coordinate plane.", "ex84_q12.png"),
    (13, 90, "Level 1", "(a) $L_1$ is a line parallel to the $y$-axis. It passes through $(-2, 0)$. If $P(-4, 3)$ is reflected with respect to $L_1$ to a point $P'$, find the coordinates of $P'$.\n(b) $L_2$ is a line parallel to the $x$-axis. It cuts the $y$-axis at $(0, 4)$. If $Q(9, 6)$ is reflected with respect to $L_2$ to a point $Q'$, find the coordinates of $Q'$.",
     "(a) $(0, 3)$\n(b) $(9, 2)$", None),
    (14, 90, "Level 1", "(a) $L_3$ is a horizontal line which passes through $(5, -3)$. If $R(2, 1)$ is reflected with respect to $L_3$ to a point $R'$, find the coordinates of $R'$.\n(b) $L_4$ is a vertical line which passes through $(-2, 7)$. If $S(-8, -1)$ is reflected with respect to $L_4$ to a point $S'$, find the coordinates of $S'$.",
     "(a) $(2, -7)$\n(b) $(4, -1)$", None),
    (15, 90, "Level 1", "Find the coordinates of the images after the following rotations.\n(a) $F(-6, 1)$ is rotated clockwise about the origin through $90^\\circ$.\n(b) $G(7, -7)$ is rotated about the origin through $180^\\circ$.",
     "(a) $(1, 6)$\n(b) $(-7, 7)$", None),
    (16, 90, "Level 1", "Find the coordinates of the images after the following rotations.\n(a) $H(8, 9)$ is rotated anti-clockwise about the origin through $90^\\circ$.\n(b) $K(-10, -4)$ is rotated clockwise about the origin through $270^\\circ$.",
     "(a) $(-9, 8)$\n(b) $(4, -10)$", None),
    (17, 90, "Level 1", "Refer to the figure. Points $A$ and $B$ are rotated anti-clockwise about the origin through $270^\\circ$ to points $A'$ and $B'$ respectively. Points $C$ and $D$ are rotated about the origin through $180^\\circ$ to points $C'$ and $D'$ respectively.\n(a) Find the coordinates of $A'$, $B'$, $C'$ and $D'$.\n(b) Draw the line segments $A'B'$ and $C'D'$ on the coordinate plane.",
     "(a) $A'(4, 3)$, $B'(2, -3)$, $C'(2, 2)$, $D'(4, -2)$\n(b) Draw the two line segments on the coordinate plane.", "ex84_q17.png"),
    (18, 90, "Level 1", "A point $P$ is rotated anti-clockwise about the origin through $270^\\circ$ to $P'(3, -6)$. Find the coordinates of $P$.",
     "$(6, 3)$", None),
    (19, 91, "Level 2", "In the figure, points $A$, $B$ and $C$ are transformed to points $A'$, $B'$ and $C'$ respectively under the same translation.\n(a) Describe the possible translation of $B$.\n(b) Find the coordinates of $A'$ and $C'$.",
     "(a) Translate to the left by 6 units and then upwards by 7 units.\n(b) $A'(-2, 13)$, $C'(-7, 4)$", "ex84_q19.png"),
    (20, 91, "Level 2", "In the figure, $L_1$ is a vertical line and $L_2$ is a horizontal line.\n(a) Find the coordinates of the image when $P(-7, -6)$ is first reflected with respect to $L_1$, then reflected with respect to $L_2$.\n(b) Find the coordinates of the image when $P(-7, -6)$ is first reflected with respect to $L_2$, then reflected with respect to $L_1$.\n(c) Are the images in (a) and (b) the same?",
     "(a) $(1, 0)$\n(b) $(1, 0)$\n(c) Yes", "ex84_q20.png"),
    (21, 91, "Level 2", "In the figure, points $E$, $F$ and $G$ are reflected with respect to a vertical line $L$ to points $E'$, $F'$ and $G'$ respectively. $L$ cuts the $x$-axis at $Q$.\n(a) Find the distance between $E$ and $E'$.\n(b) Find the coordinates of $Q$.\n(c) Find the coordinates of $F'$ and $G'$.",
     "(a) 6 units\n(b) $(2, 0)$\n(c) $F'(6, -2)$, $G'(4, 1)$", "ex84_q21.png"),
    (22, 91, "Level 2", "(a) $L_1$ is a horizontal line passing through $(0, 6)$. $G(-4, 8)$ is reflected with respect to $L_1$ to a point $G'$. Find the coordinates of $G'$.\n(b) $L_2$ is a horizontal line passing through $(0, k)$ for $k < 5$. $H(3, 5)$ is reflected with respect to $L_2$ to a point $H'$. Find the coordinates of $H'$ in terms of $k$.",
     "(a) $(-4, 4)$\n(b) $(3, 2k - 5)$", None),
    (23, 91, "Level 2", "Refer to the figure.\n(a) $X$ is transformed to $X'$ after a single rotation. Describe the possible rotation.\n(b) $Y$ is transformed to $Y'$ after a single rotation. Describe the possible rotation.\n(c) Can $Z$ be transformed to $Z'$ under the same rotation in (b)? Explain your answer.",
     "(a) Rotate clockwise about the origin through $270^\\circ$ / anti-clockwise about the origin through $90^\\circ$.\n(b) Rotate clockwise about the origin through $90^\\circ$ / anti-clockwise about the origin through $270^\\circ$.\n(c) Yes", "ex84_q23.png"),
    (24, 92, "Level 2", "Refer to the figure.\n(a) If $P(-3, 5)$ is rotated clockwise about the origin $O$ through $90^\\circ$ to $Q$, find the coordinates of $Q$.\n(b) If $P(-3, 5)$ is rotated clockwise about the origin $O$ through $270^\\circ$ to $R$, find the coordinates of $R$.\n(c) Do the three points $Q$, $O$ and $R$ lie on the same straight line? Explain your answer.",
     "(a) $(5, 3)$\n(b) $(-5, -3)$\n(c) Yes", "ex84_q24.png"),
    (25, 92, "Level 2", "$P(6, -3)$ is translated to the left by 4 units and then upwards by 5 units to $Q$. $Q$ is then rotated anti-clockwise about the origin through $90^\\circ$ to $R$. Finally, $R$ is reflected with respect to the $y$-axis to $S$. Find the coordinates of $Q$, $R$ and $S$.",
     "$Q(2, 2)$, $R(-2, 2)$, $S(2, 2)$", None),
    (26, 92, "Level 2", "In the figure, $A(-3, -2)$ is reflected with respect to the $x$-axis to $A'$. $B(3, -1)$ is rotated clockwise about the origin through $90^\\circ$ to $B'$. $C(-1, 4)$ is translated to the right by 3 units and then downwards by 4 units to $C'$.\n(a) Find the coordinates of $A'$, $B'$ and $C'$.\n(b) Plot $A'$, $B'$ and $C'$ on the same coordinate plane.\n(c) By considering the lengths of the sides, state the type of triangle that $\\triangle A'B'C'$ belongs to.",
     "(a) $A'(-3, 2)$, $B'(-1, -3)$, $C'(2, 0)$\n(b) Plot the three images on the coordinate plane.\n(c) Isosceles triangle", "ex84_q26.png"),
    (27, 92, "Level 2", "$A(-4, 6)$ is reflected with respect to the $y$-axis to a point $A'$. $B(4, -2)$ is rotated about the origin through $180^\\circ$ to a point $B'$.\n(a) Find the coordinates of $A'$ and $B'$.\n(b) Is $AB'$ parallel to $A'B$? Explain your answer.",
     "(a) $A'(4, 6)$, $B'(-4, 2)$\n(b) Yes", None),
    (28, 92, "Level 2", "In the figure, the coordinates of the point $A$ are $(2, 5)$. $A$ is reflected with respect to the $x$-axis to $B$. $A$ is rotated clockwise about $O$ through $270^\\circ$ to $C$. $A$ is translated to the left by 8 units to $D$.\n(a) Find the coordinates of $B$, $C$ and $D$.\n(b) Is $ABCD$ a trapezium? Explain your answer.",
     "(a) $B(2, -5)$, $C(-5, 2)$, $D(-6, 5)$\n(b) No", "ex84_q28.png"),
    (29, 93, "Level 2", "Refer to the figure. Points $P$ and $Q$ undergo the following transformations.\n$T_1$: Translate downwards by 2 units.\n$T_2$: Reflect with respect to the line $L$.\n$T_3$: Rotate anti-clockwise about the origin through $90^\\circ$.\n(a) The transformations of $P$ and $Q$ have been performed in the order $T_1 \\to T_2 \\to T_3$. Find the coordinates of the images $P'$ and $Q'$.\n(b) The transformations of $P$ and $Q$ have been performed in the order $T_3 \\to T_1 \\to T_2$. Find the coordinates of the images $P''$ and $Q''$.\n(c) Are the line segments $P'Q'$ and $P''Q''$ completely overlapped?",
     "(a) $P'(2, -4)$, $Q'(1, 1)$\n(b) $P''(-2, 4)$, $Q''(-1, -1)$\n(c) No", "ex84_q29.png"),
    (30, 93, "Level 2", "$A(4, -7)$ is translated to the right by 9 units and then upwards by 3 units to $B$. $B$ is then reflected with respect to the $y$-axis to $C$. Finally, $C$ is rotated clockwise about the origin through $270^\\circ$ to $D$.\n(a) Find the coordinates of $D$.\n(b) $A$ is transformed to $D$ after a single transformation. Describe the possible transformation.",
     "(a) $(4, -13)$\n(b) Translate downwards by 6 units.", None),
    (31, 93, "Level 2", "In the figure, $A(3, 5)$ is transformed to $B(-1, -1)$ after 2 reflections with respect to different axes of reflection. Draw the two axes of reflection.\n(a) Find the midpoint of $AB$.\n(b) Write down the equations of the two axes of reflection.",
     "(a) $(-4, 3)$\n(b) $x = -7$ and $y = 5$, giving images $(-7, 5)$, $(7, 5)$ (or other reasonable answers)", "ex84_q31.png"),
    (32, 93, "Challenging", "Refer to the figure.\n(a) $K$ undergoes the following transformations to obtain the images $L$, $M$ and $N$.\nI. $K$ is rotated clockwise about the origin through $90^\\circ$ to $L$.\nII. $K$ is rotated about the origin through $180^\\circ$ to $M$.\nIII. $K$ is rotated anti-clockwise about the origin through $90^\\circ$ to $N$.\nPlot $L$, $M$ and $N$ on the coordinate plane and write down their coordinates.\n(b) Draw the line segments $KL$, $LM$, $MN$ and $NK$. What kind of quadrilateral does $KLMN$ belong to?\n(c) Find the area of the quadrilateral $KLMN$.",
     "(a) $L(-4, 3)$, $M(3, 4)$, $N(4, -3)$\n(b) Square\n(c) 50 sq. units", "ex84_q32.png"),
]
for qn, pg, lv, st, an, fig in ex84_items:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 08.10 Chapter Quiz 8 (1 - 11) ====================
N = "08.10 Chapter Quiz 8"
K = "ch8_quiz"
quiz_tf = [
    (1, "$( -4, 0)$ lies in quadrant III.", "False", 2),
    (2, "The line which passes through $(2, 5)$ and $(-3, 5)$ is a horizontal line.", "True", 1),
    (3, "If the image of $P(1, 3)$ is $P'(1, -3)$ after a single transformation, then the transformation must be a reflection.", "False", 2),
]
for qn, stmt, an, corr in quiz_tf:
    cb.add(K, N, qn, 94, "True-or-false", "single_choice",
           f"Determine whether the following is true or false.\n{stmt}", an,
           options=["True", "False"], correct=corr)

quiz_mc = [
    (4, 94, "Refer to the figure. Which of the following is/are correct?\nI. $AB = 12$ units\nII. $CD$ cuts the $y$-axis at $(2, 0)$\nIII. $AB$ is perpendicular to $CD$", "B",
     ["I only", "I and III only", "II and III only", "I, II and III"], 2, "quiz_q04.png"),
    (5, 94, "In the figure, $PQ$ is a horizontal line segment. If $R$ is a point on the rectangular coordinate plane and the area of $\\triangle PQR$ is 24 sq. units, which of the following may be the coordinates of $R$?", "C",
     ["$(5, -1)$", "$(-1, -9)$", "$(7, -4)$", "$(-4, 6)$"], 3, "quiz_q05.png"),
    (6, 94, "Which of the following transformations gives an image of $P(h, h)$ which is different from the others?\nA. $P$ is reflected with respect to the $x$-axis and then reflected with respect to the $y$-axis.\nB. $P$ is rotated about the origin through $180^\\circ$.\nC. $P$ is reflected with respect to the $x$-axis and then rotated anti-clockwise about the origin through $90^\\circ$.\nD. $P$ is reflected with respect to the $y$-axis and then rotated clockwise about the origin through $270^\\circ$.", "C",
     ["A", "B", "C", "D"], 3, None),
    (7, 94, "$L$ is a line parallel to the $y$-axis and cuts the $x$-axis at $(-4, 0)$. If $A(3, 5)$ is reflected with respect to $L$ to a point $A'$, then the distance between $A$ and $A'$ is", "C",
     ["7 units.", "9 units.", "14 units.", "18 units."], 3, None),
]
for qn, pg, st, an, opts, corr, fig in quiz_mc:
    cb.add(K, N, qn, pg, "Multiple-choice", "single_choice", st, an,
           options=opts, correct=corr, figure=fig)

cb.add(K, N, 8, 95, "Conventional", "short_answer",
       "In the figure, $AB$ is a vertical line segment. The coordinates of $A$ and $B$ are $(6, k)$ and $(2k, 3k)$ respectively.\n(a) Find the value of $k$.\n(b) Find the distance between $A$ and $B$.",
       "(a) 3\n(b) 6 units", figure="quiz_q08.png")
cb.add(K, N, 9, 95, "Conventional", "short_answer",
       "Find the area of the polygon $ABCDEFG$ in the figure.", "31 sq. units", figure="quiz_q09.png")
cb.add(K, N, 10, 95, "Conventional", "short_answer",
       "$A(a - 2, 7)$ is reflected with respect to the $x$-axis to $B(-1, b - 5)$.\n(a) Find the values of $a$ and $b$.\n(b) Write down the coordinates of $A$ and $B$.",
       "(a) $a = 1$, $b = -2$\n(b) $A(-1, 7)$, $B(-1, -7)$")
cb.add(K, N, 11, 95, "Conventional", "short_answer",
       "The figure shows a quadrilateral $P'Q'R'S'$.\n(a) Find the area of the quadrilateral $P'Q'R'S'$.\n(b) Points $P'$ and $Q'$ are obtained by translating the points $P$ and $Q$ respectively to the left by 7 units and then downwards by 4 units. Find the coordinates of $P$ and $Q$.",
       "(a) 31.5 sq. units\n(b) $P(9, 8)$, $Q(3, 2)$", figure="quiz_q11.png")

# ==================== 08.11 Revision Exercise 8 (1 - 47) ====================
N = "08.11 Revision Exercise 8"
K = "rev8"
rev_open = [
    (1, 96, "Level 1", "(a) Write down the coordinates of the marked points in the figure.\n(b) In which quadrants do $A$, $B$, $C$, $D$ and $E$ lie?",
     "(a) $A(1, 2)$, $B(-1.5, -1)$, $C(0.2, 0.4)$, $D(-1.3, 1.6)$, $E(2.6, -0.7)$\n(b) $A$: I, $B$: III, $C$: I, $D$: II, $E$: IV", "rev8_q01.png"),
    (2, 96, "Level 1", "(a) Plot three points $A(-7, 8)$, $B(11, 8)$ and $C(7, -5)$ on the given rectangular coordinate plane.\n(b) (i) Mark the point $D$ so that $ABCD$ is a parallelogram.\n(ii) Write down the coordinates of $D$.",
     "(a) Plot $A(-7, 8)$, $B(11, 8)$ and $C(7, -5)$ on the coordinate plane.\n(b) (i) Mark $D$ to complete the parallelogram.\n(ii) $(-11, -5)$", "rev8_q02.png"),
    (3, 96, "Level 1", "$A(0, -3)$, $B(-4, 3)$, $C(6, 0)$ and $D(8, -3)$ are four points on a rectangular coordinate plane.\n(a) Draw the line segments $AC$ and $BD$.\n(b) Write down the coordinates of the points of intersection of\n(i) $BD$ and the $x$-axis;\n(ii) $AC$ and $BD$.",
     "(a) Draw the two line segments on the coordinate plane.\n(b) (i) $(2, 0)$\n(ii) $(4, -1)$", "rev8_q03.png"),
    (4, 96, "Level 1", "Find the distance between each of the following pairs of points.\n(a) $A(-5, 3)$ and $B(-5, -6)$\n(b) $C(1, 2)$ and $D(7, 2)$\n(c) $E\\left(a, -\\frac{3}{2}\\right)$ and $F\\left(a, \\frac{5}{2}\\right)$\n(d) $G\\left(\\frac{5}{4}, q\\right)$ and $H\\left(-\\frac{7}{4}, q\\right)$",
     "(a) 9 units\n(b) 6 units\n(c) 4 units\n(d) 3 units", None),
    (5, 96, "Level 1", "The figure shows the route of a car in a town. The car starts moving at $A$ and stops at $F$.\n(a) Write down the coordinates of $B$ and $D$.\n(b) Hence, find the total distance the car travels.",
     "(a) $B(-2, -1)$, $D(1, 3)$\n(b) 19 units", "rev8_q05.png"),
    (6, 97, "Level 1", "The figure shows a polygon $ABCDEF$, which is formed by horizontal and vertical line segments. If the perimeter of $ABCDEF$ is 50 units, find the value of $h$.",
     "$-11$", "rev8_q06.png"),
    (7, 97, "Level 1", "Find the area of the plane figure in the figure.", "12.5 sq. units", "rev8_q07.png"),
    (8, 97, "Level 1", "Find the area of the plane figure in the figure.", "16 sq. units", "rev8_q08.png"),
    (9, 97, "Level 1", "Find the area of the quadrilateral with vertices $(-4, 1)$, $(-2, -3)$, $(3, -3)$ and $(1, 1)$.",
     "20 sq. units", None),
    (10, 97, "Level 1", "Find the area of the plane figure in the figure.", "95 sq. units", "rev8_q10.png"),
    (11, 97, "Level 1", "Find the area of the plane figure in the figure.", "33 sq. units", "rev8_q11.png"),
    (12, 97, "Level 1", "In the figure, the area of the parallelogram $ABCD$ is 40 sq. units. Find the coordinates of $D$.",
     "$(3, 5)$", "rev8_q12.png"),
    (13, 97, "Level 2", "In the figure, $A(-2, -2)$ is translated 9 units to the right and then 2 units upwards to $B$.\n(a) Find the coordinates of $B$.\n(b) Find the area of $\\triangle OAB$.",
     "(a) $(4, 0)$\n(b) 4 sq. units", "rev8_q13.png"),
    (14, 98, "Level 2", "If a point $A$ is reflected with respect to the $y$-axis to $B(-9, 2)$, find the coordinates of $A$.",
     "$(9, 2)$", None),
    (15, 98, "Level 2", "(a) $L_1$ is a vertical line passing through $(-3, 2)$. $P(7, -3)$ is reflected with respect to $L_1$ to $P'$. Find the coordinates of $P'$.\n(b) $L_2$ is a horizontal line passing through $(1, k)$ for $k > 1$. $Q(4, 1)$ is reflected with respect to $L_2$ to $Q'$. Find the coordinates of $Q'$ in terms of $k$.",
     "(a) $(1, -3)$\n(b) $(4, 2k - 1)$", None),
    (16, 98, "Level 2", "$P(3, -2)$ is rotated clockwise about the origin $O$ through $90^\\circ$ to $Q$.\n(a) Find the coordinates of $Q$.\n(b) Is $\\triangle OPQ$ an isosceles triangle? Explain your answer.",
     "(a) $(-2, -3)$\n(b) Yes", None),
    (17, 98, "Level 2", "In the figure, all the line segments are horizontal or vertical. Find the perimeter of the polygon $ABCDEFGHIJ$.",
     "32 units", "rev8_q17.png"),
    (18, 98, "Level 2", "In the figure, all the line segments are horizontal or vertical. If the perimeters of the rectangle $ABDE$ and the square $ABCF$ are 36 units and 28 units respectively, find the coordinates of $E$.",
     "$(6, 8)$", "rev8_q18.png"),
    (19, 98, "Level 2", "In the figure, $ABCD$ is a rectangle and $BC$ is a horizontal line segment.\n(a) Write down the coordinates of $A$ and $C$.\n(b) Find the perimeter of $ABCD$.\n(c) If $E$ is a point on $AD$ such that $AE = DE$, find\n(i) the coordinates of $E$;\n(ii) the area of the quadrilateral $ABCE$.",
     "(a) $A(-4, 1)$, $C(2, -3)$\n(b) 20 units\n(c) (i) $(-1, 1)$\n(ii) 18 sq. units", "rev8_q19.png"),
    (20, 98, "Level 2", "If the distance between $C(3t - 5, -6)$ and $D(t + 3, -6)$ is 12 units, find the possible value(s) of $t$.",
     "$-2$, 10", None),
    (21, 99, "Level 2", "Find the area of the plane figure in the figure.", "61 sq. units", "rev8_q21.png"),
    (22, 99, "Level 2", "Find the area of the plane figure in the figure.", "15 sq. units", "rev8_q22.png"),
    (23, 99, "Level 2", "Find the area of the plane figure in the figure.", "8 sq. units", "rev8_q23.png"),
    (24, 99, "Level 2", "Find the area of the plane figure in the figure.", "17 sq. units", "rev8_q24.png"),
    (25, 99, "Level 2", "In the figure, the area of the quadrilateral $ABCD$ is 20 sq. units. Find the coordinates of $D$.",
     "$(0, 2)$", "rev8_q25.png"),
    (26, 99, "Level 2", "The figure shows two points $A$ and $B$ and a vertical line $L$. $A$ and $B$ are translated to the left by 2 units to points $C$ and $D$ respectively. $C$ and $D$ are reflected with respect to the line $L$ to points $E$ and $F$ respectively. $E$ and $F$ are rotated clockwise about the origin through $270^\\circ$ to points $G$ and $H$ respectively. Find the coordinates of $G$ and $H$.",
     "$G(1, 0)$, $H(3, 5)$", "rev8_q26.png"),
    (27, 99, "Level 2", "A point $A$ is translated downwards by 13 units and to the right by 4 units to a point $B$. $B$ is reflected with respect to the $x$-axis to a point $C$. $C$ is rotated about the origin through $180^\\circ$ to $D(-5, 7)$. Find the coordinates of $A$.",
     "$(1, 20)$", None),
    (28, 100, "Level 2", "$A(1, 6)$ is reflected with respect to the $y$-axis and then reflected with respect to the $x$-axis to a point $A'$.\n(a) Find the coordinates of $A'$.\n(b) $A$ can be transformed to $A'$ after a single transformation. Describe the transformation.",
     "(a) $A'(-1, -6)$\n(b) Rotate about the origin through $180^\\circ$.", None),
    (29, 100, "Level 2", "$A(2, 3)$ is reflected with respect to the $y$-axis to $A'$. $B(-7, -6)$ is translated upwards by 4 units and then to the right by 3 units to $B'$. $C(-2, -3)$ is rotated clockwise about the origin through $270^\\circ$ to $C'$.\n(a) Find the coordinates of $A'$, $B'$ and $C'$.\n(b) A point $D(d, 3)$ is added on the same coordinate plane such that $A'$, $B'$, $C'$ and $D$ form a parallelogram. Find the two possible values of $d$.",
     "(a) $A'(-2, 3)$, $B'(-4, -2)$, $C'(3, -2)$\n(b) $-9$, 5", None),
    (30, 100, "Level 2", "When a point $P$ is rotated anti-clockwise about the origin through $270^\\circ$, or reflected with respect to the $y$-axis, or translated to the right by 10 units, it produces the same image. Find the coordinates of $P$.",
     "$(-5, 5)$", None),
    (31, 100, "Challenging", "In the figure, the coordinates of $A$ are $(9, 3)$. $A$ is translated upwards by 3 units and then to the left by 5 units to $B$.\n(a) Find the coordinates of $B$.\n(b) If $B$ is rotated anti-clockwise about the origin through $90^\\circ$ to $C$, find the coordinates of $C$.\n(c) Find the area of $\\triangle ABC$.",
     "(a) $(4, 6)$\n(b) $(-6, 4)$\n(c) 20 sq. units", "rev8_q31.png"),
    (32, 100, "Challenging", "The coordinates of two points $C$ and $D$ are $(-5, -4)$ and $(6, 0)$ respectively. $C$ is rotated clockwise about the origin through $90^\\circ$ to $C'$.\n(a) Find the coordinates of $C'$.\n(b) Find the area of $\\triangle C'OD$.\n(c) $D$ is translated horizontally by some units to $D'$. If the area of $\\triangle C'OD'$ is equal to the area of $\\triangle C'OD$, find the possible coordinates of $D'$.",
     "(a) $(-4, 5)$\n(b) 15 sq. units\n(c) $(-7.5, 0)$, $(7.5, 0)$", None),
    (33, 100, "Challenging", "$A(-10, 7)$, $B(-6, 7)$, $C(-5, 2)$ and $D(-13, 2)$ are vertices of the trapezium $ABCD$.\n(a) Find the area of the trapezium $ABCD$.\n(b) Points $A$, $B$, $C$ and $D$ are reflected with respect to the $y$-axis and then rotated about the origin through $180^\\circ$ to points $A'$, $B'$, $C'$ and $D'$ respectively.\n(i) Find the coordinates of $A'$, $B'$, $C'$ and $D'$.\n(ii) Find the area of the polygon $ABCC'B'A'D'D$.",
     "(a) 30 sq. units\n(b) (i) $A'(-10, -7)$, $B'(-6, -7)$, $C'(-5, -2)$, $D'(-13, -2)$\n(ii) 92 sq. units", None),
]
for qn, pg, lv, st, an, fig in rev_open:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

cb.add(K, N, 44, 102, "Exam Practice", "short_answer",
       "In the figure, the coordinates of the points $P$ and $Q$ are $(4, 4)$ and $(4, -5)$ respectively. $P'$ is the reflection image of $P$ with respect to the $y$-axis. $Q$ is rotated anti-clockwise about $O$ through $90^\\circ$ to $Q'$.\n(a) Write down the coordinates of $P'$ and $Q'$.\n(b) Are the lengths of $PQ$ and $P'Q'$ equal? Explain your answer.",
       "(a) $P'(-4, 4)$, $Q'(5, 4)$\n(b) Yes", figure="rev8_q44.png")

rev_mc = [
    (34, 101, "Which of the following points does NOT lie on the $y$-axis?", "D",
     ["$(0, -2)$", "$(0, 0)$", "$(0, 5)$", "$(5, 0)$"], 4, None),
    (35, 101, "Which of the following pairs of points lie on the same vertical line?", "C",
     ["$(3, 5)$ and $(5, 3)$", "$(1, -4)$ and $(-1, -4)$", "$(9, 5)$ and $(9, -3)$", "$(-2, 0)$ and $(0, -2)$"], 3, None),
    (36, 101, "Consider five points $C(2, -3)$, $D(2, -8)$, $E(-6, -8)$, $F(7, -3)$ and $G(7, -6)$. Which of the following line segments is the shortest?", "D",
     ["$CD$", "$DE$", "$CF$", "$FG$"], 4, None),
    (37, 101, "In the figure, $ABCD$ is a square. Which of the following is/are true?\nI. Coordinates of $D = (-4, 6)$\nII. Perimeter of $ABCD = 11$ units\nIII. Area of $ABCD = 121$ sq. units", "C",
     ["I only", "I and II only", "I and III only", "II and III only"], 3, "rev8_q37.png"),
    (38, 101, "In the figure, the area of $\\triangle ABC$ is", "C",
     ["20 sq. units.", "24.5 sq. units.", "28 sq. units.", "56 sq. units."], 3, "rev8_q38.png"),
    (39, 101, "In the figure, the area of $ABCDE$ is", "B",
     ["10 sq. units.", "12 sq. units.", "14 sq. units.", "22 sq. units."], 2, "rev8_q39.png"),
    (40, 101, "$M(9, -1)$ is rotated about the origin through $180^\\circ$ to $M'$. Find the coordinates of $M'$.", "A",
     ["$(-9, 1)$", "$(-1, -9)$", "$(1, 9)$", "$(9, 1)$"], 1, None),
    (41, 101, "Consider the point $A(-4, 3)$. Which of the following points CANNOT be the image of $A$ after a single translation?", "D",
     ["$(3, 3)$", "$(4, 3)$", "$(-4, -3)$", "$(4, -3)$"], 4, None),
    (42, 101, "$P(4, -7)$ is reflected with respect to a horizontal line $L$ to $Q(4, 1)$. Which of the following points lies on $L$?", "C",
     ["$(-3, 8)$", "$(6, 4)$", "$(1, -3)$", "$(4, -2)$"], 3, None),
    (43, 101, "$A(2a + 1, -2)$ is translated to the right by 6 units and $B(3a - 2, b + 3)$ is reflected with respect to the $x$-axis. It is given that the images of $A$ and $B$ are the same. Find the value of $a$.", "D",
     ["$-3$", "$-1$", "3", "9"], 4, None),
    (45, 102, "The coordinates of the point $A$ are $(5, -3)$. If $A$ is reflected with respect to the horizontal line $L$ passing through $(-1, 1)$ to the point $B$, then the distance between $A$ and $B$ is", "C",
     ["4.", "6.", "8.", "12."], 3, None),
    (46, 102, "The coordinates of the point $A$ are $(8, -9)$. If $A$ is translated upwards by 11 units to the point $B$, then the coordinates of the reflection image of $B$ with respect to the vertical line $L$ passing through $(2, -1)$ are", "B",
     ["$(-15, -9).$", "$(-4, 20).$", "$(-4, -2).$", "$(8, -4).$"], 2, None),
    (47, 102, "$A(0, 0)$, $B(3, 0)$ and $C(2, -4)$ are the vertices of a triangle. $P(5, 3)$, $Q(-2, -5)$ and $R(2, 4)$ are three points. Which of the following triangles has/have area(s) smaller than the area of $\\triangle ABC$?\nI. $\\triangle ABP$\nII. $\\triangle ABQ$\nIII. $\\triangle ABR$", "A",
     ["I only", "II only", "I and III only", "II and III only"], 1, None),
]
for qn, pg, st, an, opts, corr, fig in rev_mc:
    cb.add(K, N, qn, pg, "Multiple-choice", "single_choice", st, an,
           options=opts, correct=corr, figure=fig)

# ==================== 08.12 Investigation Task (1 - 3) ====================
N = "08.12 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 103, "Investigation Task", "short_answer",
       "(a) Write down the ordered triples that represent the locations of seats $P$, $Q$, $R$ and $S$ on the seating plan.\n(b) Mark the seats $D(1, 4, 6)$, $E(III, 2, 2)$, $F(II, 5, 10)$ and $G(III, 2, 12)$ on the seating plan.",
       "(a) $P(III, 5, 12)$, $Q(III, 2, 3)$, $R(II, 3, 20)$, $S(I, 2, 3)$\n(b) Mark the four given seats on the seating plan.", figure="inv_q01.png")
cb.add(K, N, 2, 103, "Investigation Task", "short_answer",
       "Suppose you sit at the seat $U(II, 2, 11)$. The seats $M$, $P$ and $R$ are at your back and on your right while the $S$ is at your front and on your left. Determine whether the following locations of seats are (a) at your front or your back; (b) on your left or your right.\n(a) (i) $(r, n, j - 4)$\n(ii) $(l, h, j)$\n(iii) $(ll, 6, i)$\n(iv) $(ll, 1, j)$\n(b) (i) $(l, p, 3)$\n(ii) $(ll, q, 18)$\n(iii) $(ll, r, 1)$\n(iv) $(lll, s, 9)$",
       "(a) (i) Front\n(ii) Back\n(iii) Back\n(iv) Front\n(b) (i) Left\n(ii) Right\n(iii) Left\n(iv) Right")
cb.add(K, N, 3, 103, "Investigation Task", "short_answer",
       "Refer to $U(II, 2, 11)$. We have discovered some features for seats in each zone:\nIf the seat $T(III, a, b)$ is at the front of $U$, the possible value of $a$ is 1 and that of $b$ are from 1 to 7. If $T$ is at the back of $U$, the possible values of $a$ are from 7 to 21 and that of $b$ are from 12 to 21.\n(a) If $T$ is at the back of $U$, find the possible values of $a$ and $b$.\n(b) If $T$ is on the left of $U$, find the possible values of $a$ and $b$.",
       "(a) $a$: from 3 to 7, $b$: from 1 to 21\n(b) $a$: from 1 to 7, $b$: from 1 to 10")

cb.save("教图 创新数学 1B · Chapter 8 (Coordinate Geometry (1))", update_manifest=False)
