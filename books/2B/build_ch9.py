import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2B", "ch9", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "2B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # 09.01 Review Quiz (p112-p113)
    ("fig_rq1a.png", 112, [740, 248, 898, 326]),
    ("fig_rq1b.png", 112, [742, 344, 902, 425]),
    ("fig_rq2.png", 112, [740, 738, 910, 815]),
    ("fig_rq3a.png", 113, [712, 375, 868, 428]),
    ("fig_rq3b.png", 113, [710, 442, 835, 518]),

    # 09.02 Exercise 9.0 (p113-p114)
    ("fig_ex90_1.png", 113, [112, 718, 315, 832]),
    ("fig_ex90_2.png", 113, [388, 708, 592, 838]),
    ("fig_ex90_3.png", 113, [662, 724, 850, 836]),
    ("fig_ex90_4.png", 114, [138, 108, 318, 202]),
    ("fig_ex90_5.png", 114, [415, 90, 608, 202]),
    ("fig_ex90_6.png", 114, [692, 112, 855, 202]),
    ("fig_ex90_7.png", 114, [138, 232, 296, 350]),
    ("fig_ex90_8.png", 114, [412, 245, 595, 350]),
    ("fig_ex90_9.png", 114, [690, 250, 862, 350]),
    ("fig_ex90_10.png", 114, [145, 450, 315, 558]),
    ("fig_ex90_11.png", 114, [412, 456, 606, 558]),
    ("fig_ex90_12.png", 114, [688, 452, 855, 558]),
    ("fig_ex90_13.png", 114, [765, 565, 942, 678]),
    ("fig_ex90_14.png", 114, [765, 690, 942, 812]),
    ("fig_ex90_15.png", 114, [792, 825, 945, 942]),

    # 09.05 Classwork (p118, p119, p122, p124, p125, p129, p130, p131, p138, p139, p145)
    ("fig_cw9_1a.png", 118, [732, 168, 898, 246]),
    ("fig_cw9_1b.png", 118, [734, 270, 902, 385]),
    ("fig_cw9_2.png", 119, [690, 168, 862, 296]),
    ("fig_cw9_3.png", 119, [705, 594, 895, 678]),
    ("fig_cw9_4.png", 122, [715, 160, 922, 266]),
    ("fig_cw9_5.png", 122, [742, 448, 905, 548]),
    ("fig_cw9_6.png", 124, [718, 448, 922, 540]),
    ("fig_cw9_7.png", 125, [718, 155, 865, 255]),
    ("fig_cw9_8.png", 129, [700, 442, 892, 542]),
    ("fig_cw9_9.png", 130, [748, 665, 895, 780]),
    ("fig_cw9_10.png", 131, [700, 180, 892, 258]),
    ("fig_cw9_11.png", 138, [725, 366, 918, 460]),
    ("fig_cw9_13.png", 139, [692, 160, 875, 250]),
    ("fig_cw9_14.png", 139, [712, 476, 882, 582]),
    ("fig_cw9_15.png", 145, [692, 178, 910, 276]),

    # 09.06 Concept Check (p117, p121, p124, p136, p143, p161)
    ("fig_cc1_1.png", 117, [120, 468, 312, 526]),
    ("fig_cc1_2.png", 117, [120, 560, 222, 636]),
    ("fig_cc2_1.png", 121, [122, 540, 325, 622]),
    ("fig_cc2_2.png", 121, [408, 528, 560, 638]),
    ("fig_cc3_1.png", 124, [148, 132, 330, 266]),
    ("fig_cc3_2.png", 124, [425, 132, 610, 275]),
    ("fig_cc3_3.png", 124, [708, 132, 890, 268]),
    ("fig_cc5_1.png", 136, [145, 138, 698, 190]),
    ("fig_cc5_2.png", 136, [145, 278, 542, 328]),
    ("fig_cc6_1.png", 143, [120, 408, 358, 548]),
    ("fig_cc6_2.png", 143, [535, 408, 750, 550]),
    ("fig_cc14_1.png", 161, [308, 454, 468, 570]),

    # 09.07 Consolidation (p123, p125, p132, p140, p146)
    ("fig_con1_1.png", 123, [692, 118, 922, 206]),
    ("fig_con1_2.png", 123, [748, 218, 922, 315]),
    ("fig_con1_3.png", 123, [762, 326, 920, 430]),
    ("fig_con2_3.png", 125, [115, 702, 302, 778]),
    ("fig_con2_4.png", 125, [392, 696, 512, 788]),
    ("fig_con2_5.png", 125, [675, 800, 855, 892]),
    ("fig_con3_1.png", 132, [818, 118, 940, 218]),
    ("fig_con3_2.png", 132, [708, 234, 945, 322]),
    ("fig_con3_3.png", 132, [742, 336, 942, 422]),
    ("fig_con4_1.png", 140, [138, 166, 338, 282]),
    ("fig_con4_2.png", 140, [415, 166, 610, 282]),
    ("fig_con4_3.png", 140, [688, 168, 862, 282]),
    ("fig_con5_1.png", 146, [152, 392, 385, 518]),
    ("fig_con5_2.png", 146, [415, 386, 646, 518]),
    ("fig_con5_3.png", 146, [688, 392, 912, 518]),
    ("fig_con5_6.png", 146, [752, 618, 942, 760]),

    # 09.08 Exercise 9.1 (p126-p128)
    ("fig_ex91_1.png", 126, [745, 148, 852, 224]),
    ("fig_ex91_2.png", 126, [140, 324, 275, 405]),
    ("fig_ex91_3.png", 126, [410, 322, 652, 402]),
    ("fig_ex91_4.png", 126, [692, 322, 835, 400]),
    ("fig_ex91_5.png", 126, [140, 412, 312, 510]),
    ("fig_ex91_6.png", 126, [408, 434, 580, 516]),
    ("fig_ex91_7.png", 126, [688, 444, 808, 516]),
    ("fig_ex91_8.png", 126, [140, 584, 322, 668]),
    ("fig_ex91_9.png", 126, [418, 584, 548, 668]),
    ("fig_ex91_10.png", 126, [688, 584, 855, 668]),
    ("fig_ex91_11.png", 126, [138, 722, 285, 815]),
    ("fig_ex91_12.png", 126, [412, 722, 578, 815]),
    ("fig_ex91_13.png", 126, [688, 722, 882, 815]),
    ("fig_ex91_14.png", 126, [142, 874, 296, 962]),
    ("fig_ex91_15.png", 126, [430, 880, 610, 962]),
    ("fig_ex91_16.png", 126, [692, 880, 845, 962]),

    ("fig_ex91_17.png", 127, [115, 102, 265, 195]),
    ("fig_ex91_18.png", 127, [388, 96, 530, 195]),
    ("fig_ex91_19.png", 127, [662, 120, 795, 195]),
    ("fig_ex91_20.png", 127, [112, 250, 226, 348]),
    ("fig_ex91_21.png", 127, [388, 266, 545, 348]),
    ("fig_ex91_22.png", 127, [665, 248, 808, 348]),
    ("fig_ex91_23.png", 127, [115, 386, 232, 480]),
    ("fig_ex91_24.png", 127, [412, 386, 582, 480]),
    ("fig_ex91_25.png", 127, [665, 386, 775, 480]),
    ("fig_ex91_26.png", 127, [765, 488, 922, 588]),
    ("fig_ex91_27.png", 127, [115, 650, 322, 742]),
    ("fig_ex91_28.png", 127, [395, 652, 608, 742]),
    ("fig_ex91_29.png", 127, [662, 650, 855, 742]),
    ("fig_ex91_30.png", 127, [775, 748, 920, 830]),
    ("fig_ex91_31.png", 127, [790, 845, 920, 945]),

    ("fig_ex91_32.png", 128, [725, 72, 955, 162]),
    ("fig_ex91_33.png", 128, [770, 182, 942, 302]),
    ("fig_ex91_34.png", 128, [788, 315, 948, 408]),
    ("fig_ex91_35.png", 128, [808, 418, 950, 515]),
    ("fig_ex91_36.png", 128, [782, 526, 942, 622]),
    ("fig_ex91_37.png", 128, [748, 636, 952, 730]),
    ("fig_ex91_38.png", 128, [770, 776, 948, 905]),

    # 09.09 Exercise 9.2 (p132-p134)
    ("fig_ex92_1.png", 132, [765, 560, 948, 646]),
    ("fig_ex92_2.png", 132, [732, 658, 948, 746]),
    ("fig_ex92_3.png", 132, [812, 754, 948, 842]),
    ("fig_ex92_4.png", 132, [790, 850, 948, 942]),
    ("fig_ex92_5.png", 133, [760, 68, 925, 170]),
    ("fig_ex92_6.png", 133, [770, 180, 925, 285]),
    ("fig_ex92_7.png", 133, [742, 294, 925, 398]),
    ("fig_ex92_8.png", 133, [742, 406, 925, 508]),
    ("fig_ex92_9.png", 133, [782, 516, 925, 625]),
    ("fig_ex92_10.png", 133, [768, 636, 925, 738]),
    ("fig_ex92_11.png", 133, [728, 746, 925, 868]),
    ("fig_ex92_12.png", 134, [820, 96, 955, 192]),
    ("fig_ex92_13.png", 134, [765, 200, 955, 302]),
    ("fig_ex92_14.png", 134, [740, 312, 955, 412]),
    ("fig_ex92_15.png", 134, [752, 422, 955, 540]),
    ("fig_ex92_16.png", 134, [712, 548, 955, 662]),
    ("fig_ex92_17a.png", 134, [802, 734, 948, 835]),
    ("fig_ex92_17b.png", 134, [780, 840, 955, 942]),

    # 09.10 Exercise 9.3 (p140-p142)
    ("fig_ex93_1.png", 140, [138, 672, 308, 768]),
    ("fig_ex93_2.png", 140, [415, 670, 588, 778]),
    ("fig_ex93_3.png", 140, [688, 670, 892, 782]),
    ("fig_ex93_4.png", 140, [138, 790, 330, 912]),
    ("fig_ex93_5.png", 140, [415, 792, 595, 922]),
    ("fig_ex93_6.png", 140, [688, 792, 868, 925]),
    ("fig_ex93_18.png", 141, [112, 466, 275, 560]),
    ("fig_ex93_19.png", 141, [395, 460, 608, 588]),
    ("fig_ex93_20.png", 141, [665, 456, 792, 592]),
    ("fig_ex93_21.png", 141, [120, 628, 282, 722]),
    ("fig_ex93_22.png", 141, [392, 636, 588, 742]),
    ("fig_ex93_23.png", 141, [662, 632, 812, 742]),
    ("fig_ex93_29.png", 142, [748, 165, 948, 268]),
    ("fig_ex93_30.png", 142, [755, 274, 948, 385]),
    ("fig_ex93_31.png", 142, [792, 392, 948, 498]),
    ("fig_ex93_32.png", 142, [748, 502, 948, 616]),
    ("fig_ex93_33.png", 142, [765, 658, 948, 772]),

    # 09.11 Exercise 9.4 (p147-p148)
    ("fig_ex94_1.png", 147, [115, 178, 285, 306]),
    ("fig_ex94_2.png", 147, [388, 174, 622, 310]),
    ("fig_ex94_3.png", 147, [668, 174, 862, 326]),
    ("fig_ex94_4.png", 147, [115, 344, 288, 480]),
    ("fig_ex94_5.png", 147, [392, 336, 575, 488]),
    ("fig_ex94_6.png", 147, [662, 332, 855, 476]),
    ("fig_ex94_16.png", 148, [142, 128, 325, 252]),
    ("fig_ex94_17.png", 148, [412, 122, 622, 256]),
    ("fig_ex94_18.png", 148, [692, 128, 922, 252]),
    ("fig_ex94_19.png", 148, [138, 268, 332, 392]),
    ("fig_ex94_20.png", 148, [415, 262, 608, 394]),
    ("fig_ex94_21.png", 148, [688, 258, 902, 394]),
    ("fig_ex94_26.png", 148, [692, 668, 945, 788]),
    ("fig_ex94_27.png", 148, [762, 796, 945, 935]),

    # 09.12 Exercise 9.6 (p165)
    ("fig_ex96_21.png", 165, [742, 466, 926, 566]),

    # 09.13 Chapter Quiz (p166-p167)
    ("fig_cq_5.png", 166, [788, 392, 948, 514]),
    ("fig_cq_6.png", 166, [775, 522, 948, 638]),
    ("fig_cq_7.png", 166, [688, 646, 948, 766]),
    ("fig_cq_9.png", 167, [115, 138, 315, 258]),
    ("fig_cq_10.png", 167, [525, 138, 750, 266]),
    ("fig_cq_11.png", 167, [115, 332, 302, 444]),
    ("fig_cq_12.png", 167, [535, 344, 738, 444]),
    ("fig_cq_13.png", 167, [692, 488, 902, 558]),
    ("fig_cq_14.png", 167, [778, 592, 922, 704]),
    ("fig_cq_15.png", 167, [725, 718, 918, 836]),

    # 09.14 Revision Exercise 9 (p168-p174)
    ("fig_rev_1.png", 168, [138, 192, 315, 296]),
    ("fig_rev_2.png", 168, [430, 206, 528, 300]),
    ("fig_rev_3.png", 168, [688, 192, 882, 300]),
    ("fig_rev_4.png", 168, [770, 306, 948, 408]),
    ("fig_rev_5.png", 168, [768, 434, 948, 502]),
    ("fig_rev_6.png", 168, [812, 514, 948, 614]),
    ("fig_rev_7.png", 168, [752, 622, 948, 725]),
    ("fig_rev_8.png", 168, [758, 752, 948, 855]),
    ("fig_rev_9.png", 169, [738, 70, 922, 180]),
    ("fig_rev_10.png", 169, [800, 190, 922, 292]),
    ("fig_rev_11.png", 169, [115, 355, 282, 480]),
    ("fig_rev_12.png", 169, [402, 368, 575, 480]),
    ("fig_rev_13.png", 169, [662, 358, 898, 480]),
    ("fig_rev_15.png", 169, [795, 560, 925, 672]),
    ("fig_rev_16.png", 169, [115, 718, 338, 830]),
    ("fig_rev_17.png", 169, [392, 718, 625, 830]),
    ("fig_rev_18.png", 169, [662, 716, 872, 832]),
    ("fig_rev_19.png", 169, [716, 836, 925, 945]),
    ("fig_rev_21.png", 170, [782, 168, 952, 268]),
    ("fig_rev_22.png", 170, [808, 276, 948, 382]),
    ("fig_rev_23.png", 170, [782, 442, 948, 535]),
    ("fig_rev_24.png", 170, [716, 542, 952, 646]),
    ("fig_rev_25.png", 170, [716, 654, 948, 746]),
    ("fig_rev_26.png", 170, [788, 756, 948, 868]),
    ("fig_rev_29.png", 171, [790, 140, 922, 248]),
    ("fig_rev_30.png", 171, [792, 258, 922, 362]),
    ("fig_rev_31.png", 171, [680, 380, 922, 480]),
    ("fig_rev_32.png", 171, [792, 492, 922, 598]),
    ("fig_rev_33.png", 171, [765, 608, 922, 702]),
    ("fig_rev_34.png", 171, [790, 712, 922, 816]),
    ("fig_rev_35.png", 171, [765, 824, 922, 925]),
    ("fig_rev_36.png", 172, [798, 68, 950, 180]),
    ("fig_rev_37.png", 172, [778, 190, 950, 298]),
    ("fig_rev_38.png", 172, [812, 326, 948, 428]),
    ("fig_rev_39.png", 172, [712, 442, 948, 524]),
    ("fig_rev_41.png", 172, [795, 642, 950, 764]),
    ("fig_rev_42a.png", 172, [675, 814, 818, 922]),
    ("fig_rev_42b.png", 172, [820, 772, 948, 922]),
    ("fig_rev_43.png", 173, [328, 148, 492, 238]),
    ("fig_rev_44.png", 173, [296, 282, 492, 366]),
    ("fig_rev_45.png", 173, [368, 434, 492, 554]),
    ("fig_rev_46.png", 173, [355, 588, 492, 686]),
    ("fig_rev_47.png", 173, [338, 760, 492, 876]),
    ("fig_rev_52.png", 173, [722, 660, 922, 796]),
    ("fig_rev_53.png", 174, [708, 102, 948, 178]),
    ("fig_rev_54.png", 174, [732, 262, 948, 346]),
    ("fig_rev_55.png", 174, [712, 368, 950, 432]),
    ("fig_rev_56.png", 174, [722, 502, 948, 636]),

    # 09.15 Investigation Task (p175)
    ("fig_inv_1a.png", 175, [626, 666, 752, 786]),
    ("fig_inv_1b.png", 175, [792, 666, 922, 786]),
]

if __name__ == "__main__" and "--skip-crops" not in sys.argv:
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch9"))

cb = ChapterBuilder(
    9,
    "09 Triangles and Polygons",
    "ch9",
    book_prefix="2B",
    book_name="教图 创新数学【教材 英文版】 2B",
    source_pdf=PDF_PATH,
)

# ==================== 09.01 Review Quiz (1 - 3) ====================
N = "09.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 112, "Review Quiz 1", "short_answer",
       "Find the unknown in each of the following figures.\n"
       "(a) $AOB$ is a straight line.\n"
       "(b) Angles around $O$ are $61^\\circ$, $2x$, $x$, $63^\\circ$, $x$.",
       "(a) $60^\\circ$  (b) $59^\\circ$",
       figure=["fig_rq1a.png", "fig_rq1b.png"])
cb.add(K, N, 2, 112, "Review Quiz 2", "short_answer",
       "In the figure, $ABC$ and $DBE$ are straight lines. $AC // EF$. Find $x$ and $y$.",
       "$x = 130^\\circ, y = 70^\\circ$",
       figure="fig_rq2.png")
cb.add(K, N, 3, 113, "Review Quiz 3", "short_answer",
       "Find the unknown in each of the following figures.\n"
       "(a) Find $x$ in $\\triangle ABC$.\n"
       "(b) $ABC$ is a straight line.",
       "(a) $25^\\circ$  (b) $35^\\circ$",
       figure=["fig_rq3a.png", "fig_rq3b.png"])

# ==================== 09.02 Exercise 9.0 (1 - 15) ====================
N = "09.02 Exercise 9.0"
K = "ex9_0"
cb.add(K, N, 1, 113, "Ex 9.0 Q1", "short_answer",
       "Find the unknown in the figure. $AOB$ is a straight line.",
       "$35^\\circ$", figure="fig_ex90_1.png")
cb.add(K, N, 2, 113, "Ex 9.0 Q2", "short_answer",
       "Find the unknown in the figure.",
       "$44^\\circ$", figure="fig_ex90_2.png")
cb.add(K, N, 3, 113, "Ex 9.0 Q3", "short_answer",
       "Find the unknown in the figure. $AB$ and $CD$ intersect at $O$.",
       "$25^\\circ$", figure="fig_ex90_3.png")
cb.add(K, N, 4, 114, "Ex 9.0 Q4", "short_answer",
       "Find the unknown in the figure. $BDF$ is a straight line.",
       "$65^\\circ$", figure="fig_ex90_4.png")
cb.add(K, N, 5, 114, "Ex 9.0 Q5", "short_answer",
       "Find the unknown in the figure.",
       "$24^\\circ$", figure="fig_ex90_5.png")
cb.add(K, N, 6, 114, "Ex 9.0 Q6", "short_answer",
       "Find the unknown in the figure. $ADE$ is a straight line.",
       "$40^\\circ$", figure="fig_ex90_6.png")
cb.add(K, N, 7, 114, "Ex 9.0 Q7", "short_answer",
       "Find the unknown in the figure.",
       "$24^\\circ$", figure="fig_ex90_7.png")
cb.add(K, N, 8, 114, "Ex 9.0 Q8", "short_answer",
       "Find the unknown in the figure. $ABC$ is a straight line.",
       "$35^\\circ$", figure="fig_ex90_8.png")
cb.add(K, N, 9, 114, "Ex 9.0 Q9", "short_answer",
       "Find the unknown in the figure. $ABCD$ is a straight line.",
       "$45^\\circ$", figure="fig_ex90_9.png")
cb.add(K, N, 10, 114, "Ex 9.0 Q10", "short_answer",
       "Find the unknown in the figure. $ABC$ and $BED$ are straight lines.",
       "$43^\\circ$", figure="fig_ex90_10.png")
cb.add(K, N, 11, 114, "Ex 9.0 Q11", "short_answer",
       "Find the unknown in the figure. $AEF$ and $ABCD$ are straight lines.",
       "$85^\\circ$", figure="fig_ex90_11.png")
cb.add(K, N, 12, 114, "Ex 9.0 Q12", "short_answer",
       "Find the unknown in the figure. $ABC$, $BFE$ and $CDE$ are straight lines.",
       "$80^\\circ$", figure="fig_ex90_12.png")
cb.add(K, N, 13, 114, "Ex 9.0 Q13", "short_answer",
       "In the figure, $EF$ and $BD$ intersect at $C$. $EF // BA$. Find $\\angle DEF$.",
       "$65^\\circ$", figure="fig_ex90_13.png")
cb.add(K, N, 14, 114, "Ex 9.0 Q14", "short_answer",
       "In the figure, $ABCD$ and $ECF$ are straight lines. $BE // FD$. Find $\\angle DFE$.",
       "$45^\\circ$", figure="fig_ex90_14.png")
cb.add(K, N, 15, 114, "Ex 9.0 Q15", "short_answer",
       "In the figure, $AB // CD$. $E$ is a point lying on $AD$ such that $\\angle DEB = \\angle DBE$.\n"
       "(a) Find $\\angle BAD$.\n"
       "(b) Find $\\angle ADB$.",
       "(a) $48^\\circ$  (b) $24^\\circ$", figure="fig_ex90_15.png")

# ==================== 09.03 Quick Drill (1) ====================
N = "09.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 138, "Quick Drill 1", "short_answer",
       "Find the sum of interior angles of a nonagon (9-sided polygon).",
       "$1260^\\circ$")

# ==================== 09.04 Test Yourself (1) ====================
N = "09.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 138, "Test Yourself 1", "short_answer",
       "Find the sum of interior angles of an 11-sided polygon.",
       "$1620^\\circ$")

# ==================== 09.05 Classwork (9.1 - 9.17) ====================
N = "09.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 118, "Classwork 9.1", "short_answer",
       "In each of the following figures, $PQ = PR$. Find the unknown.\n"
       "(a) Find $x$.\n"
       "(b) $TPRS$ is a straight line.",
       "(a) $40^\\circ$  (b) $65^\\circ$",
       figure=["fig_cw9_1a.png", "fig_cw9_1b.png"])
cb.add(K, N, 2, 119, "Classwork 9.2", "short_answer",
       "In the figure, $ADC$ is a straight line and $AD = BD$. Find $x$ and $y$.",
       "$x = 124^\\circ, y = 80^\\circ$", figure="fig_cw9_2.png")
cb.add(K, N, 3, 119, "Classwork 9.3", "short_answer",
       "In the figure, $BDE$ is a straight line. $AB = AD$, $AB // CD$ and $\\angle CAD = 90^\\circ$. Find $x$ and $y$.",
       "$x = 42^\\circ, y = 48^\\circ$", figure="fig_cw9_3.png")
cb.add(K, N, 4, 122, "Classwork 9.4", "short_answer",
       "In the figure, $GEF$ is a straight line. Find $x$ and $y$.",
       "$x = 31^\\circ, y = 5$", figure="fig_cw9_4.png")
cb.add(K, N, 5, 122, "Classwork 9.5", "short_answer",
       "In the figure, $ADC$ is a straight line and $AB = AC$.\n"
       "(a) Find $x$ and $y$.\n"
       "(b) Determine whether $\\triangle ABD$ is an isosceles triangle.",
       "(a) $x = 39^\\circ, y = 46^\\circ$  (b) No", figure="fig_cw9_5.png")
cb.add(K, N, 6, 124, "Classwork 9.6", "short_answer",
       "In the figure, $AB = BC = CA = CD$ and $\\angle BCD = 100^\\circ$. Find $m$ and $n$.",
       "$m = 40^\\circ, n = 130^\\circ$", figure="fig_cw9_6.png")
cb.add(K, N, 7, 125, "Classwork 9.7", "short_answer",
       "In the figure, $ADB$ and $BEC$ are straight lines.\n"
       "(a) Find $\\angle ABC$ and $\\angle BED$.\n"
       "(b) Determine whether $\\triangle ABC$ is an equilateral triangle. Hence, find $BD$.",
       "(a) $\\angle ABC = 60^\\circ, \\angle BED = 35^\\circ$  (b) Yes; $3\\text{ cm}$", figure="fig_cw9_7.png")
cb.add(K, N, 8, 129, "Classwork 9.8", "short_answer",
       "In the figure, $ABC$ is a straight line. $BC = BD$ and $\\angle ABD = 2\\angle CDE$. Prove that $AC // DE$.",
       "Proof: $AC // DE$", figure="fig_cw9_8.png")
cb.add(K, N, 9, 130, "Classwork 9.9", "short_answer",
       "In the figure, $AED$ and $BCD$ are straight lines. $\\angle BAD = \\angle BDA$. Prove that $\\triangle CDE \\sim \\triangle ADB$.",
       "Proof: $\\triangle CDE \\sim \\triangle ADB$", figure="fig_cw9_9.png")
cb.add(K, N, 10, 131, "Classwork 9.10", "short_answer",
       "In the figure, $AEC$ and $BED$ are straight lines. $BE = CE$ and $\\angle BAC = \\angle CDB$.\n"
       "(a) Prove that $\\triangle ABC \\cong \\triangle DCB$.\n"
       "(b) If $\\angle BAC = 30^\\circ$ and $\\angle ADB = 38^\\circ$, find $\\angle ABD$.",
       "(a) Proof: $\\triangle ABC \\cong \\triangle DCB$  (b) $74^\\circ$", figure="fig_cw9_10.png")
cb.add(K, N, 11, 138, "Classwork 9.11", "short_answer",
       "Find $x$ in the figure.",
       "$70^\\circ$", figure="fig_cw9_11.png")
cb.add(K, N, 12, 138, "Classwork 9.12", "short_answer",
       "The sum of interior angles of a polygon is $1080^\\circ$. Find the number of sides of the polygon.",
       "$8$")
cb.add(K, N, 13, 139, "Classwork 9.13", "short_answer",
       "Find the unknowns in the figure.",
       "$x = 105^\\circ, y = 130^\\circ$", figure="fig_cw9_13.png")
cb.add(K, N, 14, 139, "Classwork 9.14", "short_answer",
       "In the figure, $ABCDEF$ is a regular hexagon and $CDGH$ is a square. Find $\\angle HBC$.",
       "$75^\\circ$", figure="fig_cw9_14.png")
cb.add(K, N, 15, 145, "Classwork 9.15", "short_answer",
       "The figure shows a hexagon $ABCDEF$ with its sides produced. Find $x$.",
       "$40^\\circ$", figure="fig_cw9_15.png")
cb.add(K, N, 16, 145, "Classwork 9.16", "short_answer",
       "The size of each exterior angle of a regular $n$-sided polygon is $36^\\circ$.\n"
       "(a) Find the value of $n$.\n"
       "(b) Find the size of an interior angle.",
       "(a) $10$  (b) $144^\\circ$")
cb.add(K, N, 17, 145, "Classwork 9.17", "short_answer",
       "Each interior angle of a regular polygon is greater than each exterior angle by $90^\\circ$. Find the number of sides of the polygon.",
       "$8$")

# ==================== 09.06 Concept Check ====================
N = "09.06 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 117, "CC1 Q1", "short_answer",
       "In the figure, find the unknown $a$.",
       "$36^\\circ$", figure="fig_cc1_1.png")
cb.add(K, N, 2, 117, "CC1 Q2", "short_answer",
       "In the figure, find the unknown $b$.",
       "$63^\\circ$", figure="fig_cc1_2.png")
cb.add(K, N, 3, 121, "CC2 Q1", "short_answer",
       "In the figure, find the unknown $x$.",
       "$6$", figure="fig_cc2_1.png")
cb.add(K, N, 4, 121, "CC2 Q2", "short_answer",
       "In the figure, find the unknown $y$.",
       "$12$", figure="fig_cc2_2.png")
cb.add(K, N, 5, 121, "CC2 Q3", "short_answer",
       "Refer to the Open Problem (p. 9.2). Without measuring the side lengths, how to determine whether one face of the White Chapel is in the shape of an isosceles triangle?",
       "Measure the two base angles of the triangular face; if they are equal, it is an isosceles triangle.")
cb.add(K, N, 6, 124, "CC3 Q1", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.",
       "$x = 60^\\circ, y = 60^\\circ$", figure="fig_cc3_1.png")
cb.add(K, N, 7, 124, "CC3 Q2", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.",
       "$x = 60^\\circ, y = 9$", figure="fig_cc3_2.png")
cb.add(K, N, 8, 124, "CC3 Q3", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.",
       "$x = 60^\\circ, y = 8$", figure="fig_cc3_3.png")
cb.add(K, N, 9, 131, "CC4 Q1", "short_answer",
       "In Example 9.10, write down a pair of congruent triangles other than $\\triangle ABD$ and $\\triangle AEC$. Prove that the pair of triangles are congruent.",
       "$\\triangle ABC \\cong \\triangle AED$ (SAS)")
cb.add(K, N, 10, 136, "CC5 Q1", "short_answer",
       "Classify the following polygons.\n"
       "(a) Convex polygon:\n"
       "(b) Concave polygon:",
       "(a) $B, C, F$  (b) $A, D, E$", figure="fig_cc5_1.png")
cb.add(K, N, 11, 136, "CC5 Q2", "short_answer",
       "Classify the following polygons.\n"
       "(a) Equilateral polygon:\n"
       "(b) Equiangular polygon:\n"
       "(c) Regular polygon:",
       "(a) $A, C$  (b) $A, B, D$  (c) $A$", figure="fig_cc5_2.png")
cb.add(K, N, 12, 143, "CC6 Q1", "short_answer",
       "In the figure, write down the name of the marked angles that are exterior angles of the polygon $ABCDEF$.",
       "$c, e$", figure="fig_cc6_1.png")
cb.add(K, N, 13, 143, "CC6 Q2", "short_answer",
       "In the figure, write down the name of the marked angles that are exterior angles of the polygon $PQRSTUV$.",
       "$q, s, t$", figure="fig_cc6_2.png")
cb.add(K, N, 14, 157, "CC10 Q1", "short_answer",
       "Refer to the construction steps for an angle bisector on p. 9.48.\n"
       "(a) Can the radii in step 2 be less than $\\frac{1}{2}XY$?\n"
       "(b) What is the shape of $OXZY$?\n"
       "(c) Is $OXZY$ a symmetrical shape? Hence, explain why $OZ$ is the angle bisector of $\\angle AOB$.",
       "(a) No  (b) Kite  (c) Yes")
cb.add(K, N, 15, 158, "CC11 Q1", "short_answer",
       "Refer to the construction steps for a perpendicular bisector on p. 9.49.\n"
       "(a) Can the radii in step 1 be less than $\\frac{1}{2}AB$?\n"
       "(b) What kind of shape is $APBQ$?\n"
       "(c) Is $APBQ$ a symmetrical shape? Hence, explain why $PQ$ is the perpendicular bisector of the line segment $AB$.",
       "(a) No  (b) Rhombus  (c) Yes")
cb.add(K, N, 16, 159, "CC12 Q1", "short_answer",
       "Refer to the construction steps for a perpendicular line on p. 9.50. Is $PQ$ the perpendicular bisector of the line segment $XY$?",
       "Yes")
cb.add(K, N, 17, 161, "CC14 Q1", "short_answer",
       "Refer to the figure.\n"
       "(a) Write down all triangles which are congruent to $\\triangle AOC$.\n"
       "(b) Hence, explain why $ACBD$ is a square.",
       "(a) $\\triangle BOC, \\triangle AOD, \\triangle BOD$  (b) All 4 sides are equal and all 4 interior angles are $90^\\circ$.",
       figure="fig_cc14_1.png")

# ==================== 09.07 Consolidation ====================
N = "09.07 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 123, "Con 1 Q1", "short_answer",
       "In the figure, $BCD$ is a straight line. $AB = BD$, $\\angle ADB = 41^\\circ$ and $\\angle BAC = 32^\\circ$. Find $\\angle ACD$.",
       "$130^\\circ$", figure="fig_con1_1.png")
cb.add(K, N, 2, 123, "Con 1 Q2", "short_answer",
       "In the figure, $ABC$ is a straight line and $AD = BD = BC$. Find $x$.",
       "$37^\\circ$", figure="fig_con1_2.png")
cb.add(K, N, 3, 123, "Con 1 Q3", "short_answer",
       "In the figure, $ADC$ is a straight line. $AB = AD$, $BD = CD$ and $\\angle BCD = 39^\\circ$. Find $\\angle BAD$.",
       "$24^\\circ$", figure="fig_con1_3.png")
cb.add(K, N, 4, 125, "Con 2 Q1", "short_answer",
       "Determine whether the following is true or false: An isosceles triangle must be an equilateral triangle.",
       "False")
cb.add(K, N, 5, 125, "Con 2 Q2", "short_answer",
       "Determine whether the following is true or false: An equilateral triangle must be an isosceles triangle.",
       "True")
cb.add(K, N, 6, 125, "Con 2 Q3", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. Find the unknowns $x$ and $y$.",
       "$x = 60^\\circ, y = 141^\\circ$", figure="fig_con2_3.png")
cb.add(K, N, 7, 125, "Con 2 Q4", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. Find the unknown $x$.",
       "$32^\\circ$", figure="fig_con2_4.png")
cb.add(K, N, 8, 125, "Con 2 Q5", "short_answer",
       "In the figure, $B$ and $C$ are points lying on $AD$ and $AE$ respectively such that $AB = AC$.\n"
       "(a) Find $x$.\n"
       "(b) Determine whether $\\triangle ABC$ is an equilateral triangle.",
       "(a) $60^\\circ$  (b) Yes", figure="fig_con2_5.png")
cb.add(K, N, 9, 132, "Con 3 Q1", "short_answer",
       "In the figure, $ADC$ is a straight line. $\\angle ABD = \\angle CBD$ and $BD \\perp AC$.\n"
       "(a) Find $\\angle ACB$ and $\\angle ABC$.\n"
       "(b) Prove that $\\triangle ABC \\sim \\triangle BDC$.",
       "(a) $\\angle ACB = 45^\\circ, \\angle ABC = 90^\\circ$  (b) Proof: $\\triangle ABC \\sim \\triangle BDC$",
       figure="fig_con3_1.png")
cb.add(K, N, 10, 132, "Con 3 Q2", "short_answer",
       "In the figure, $ABCD$ is a straight line. $AB = BE$ and $BC = CE$. Let $\\angle EAD = x$.\n"
       "(a) Express $\\angle BEC$ in terms of $x$.\n"
       "(b) Prove that $\\angle ECD = 4\\angle EAD$.",
       "(a) $2x$  (b) Proof: $\\angle ECD = 4\\angle EAD$", figure="fig_con3_2.png")
cb.add(K, N, 11, 132, "Con 3 Q3", "short_answer",
       "In the figure, $BCDE$ is a straight line. $\\angle ACD = \\angle ADC$ and $\\angle BAC = \\angle EAD$.\n"
       "(a) Prove that $\\angle ABC = \\angle AED$.\n"
       "(b) Prove that $\\triangle ABC \\cong \\triangle AED$.",
       "(a) Proof: $\\angle ABC = \\angle AED$  (b) Proof: $\\triangle ABC \\cong \\triangle AED$",
       figure="fig_con3_3.png")
cb.add(K, N, 12, 140, "Con 4 Q1", "short_answer",
       "Find the unknown $x$ in the figure.",
       "$110^\\circ$", figure="fig_con4_1.png")
cb.add(K, N, 13, 140, "Con 4 Q2", "short_answer",
       "In the figure, $ABH$ is a straight line. Find the unknown $y$.",
       "$135^\\circ$", figure="fig_con4_2.png")
cb.add(K, N, 14, 140, "Con 4 Q3", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.",
       "$x = 35^\\circ, y = 45^\\circ$", figure="fig_con4_3.png")
cb.add(K, N, 15, 140, "Con 4 Q4", "short_answer",
       "A pentagon has 2 right angles and its other interior angles are equal. Find the sizes of all the interior angles.",
       "$90^\\circ, 90^\\circ, 120^\\circ, 120^\\circ, 120^\\circ$")
cb.add(K, N, 16, 140, "Con 4 Q5", "short_answer",
       "For a regular decagon (10-sided polygon), find\n"
       "(a) the sum of the interior angles,\n"
       "(b) the size of each interior angle.",
       "(a) $1440^\\circ$  (b) $144^\\circ$")
cb.add(K, N, 17, 140, "Con 4 Q6", "short_answer",
       "The size of each interior angle of a regular polygon is $160^\\circ$. Find the number of sides of the polygon.",
       "$18$")
cb.add(K, N, 18, 140, "Con 4 Q7", "short_answer",
       "Is it possible to draw a quadrilateral with 2 reflex angles? Explain your answer.",
       "No")
cb.add(K, N, 19, 146, "Con 5 Q1", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.",
       "$50^\\circ$", figure="fig_con5_1.png")
cb.add(K, N, 20, 146, "Con 5 Q2", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknowns $x$, $y$ and $z$.",
       "$x = 75^\\circ, y = 110^\\circ, z = 35^\\circ$", figure="fig_con5_2.png")
cb.add(K, N, 21, 146, "Con 5 Q3", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknowns $x$, $y$ and $z$.",
       "$x = 40^\\circ, y = 50^\\circ, z = 80^\\circ$", figure="fig_con5_3.png")
cb.add(K, N, 22, 146, "Con 5 Q4", "short_answer",
       "Find the size of an exterior angle of a regular pentagon.",
       "$72^\\circ$")
cb.add(K, N, 23, 146, "Con 5 Q5", "short_answer",
       "Each interior angle of a regular polygon is greater than an exterior angle by $140^\\circ$. Find the number of sides of the polygon.",
       "$18$")
cb.add(K, N, 24, 146, "Con 5 Q6", "short_answer",
       "In the figure, $RSTUVWXYZ$ is a regular 9-sided polygon. $YZ$ and $SR$ are produced to intersect at $A$. Find $\\angle RAZ$.",
       "$100^\\circ$", figure="fig_con5_6.png")

# ==================== 09.08 Exercise 9.1 (1 - 38) ====================
N = "09.08 Exercise 9.1"
K = "ex9_1"
cb.add(K, N, 1, 126, "Ex 9.1 Q1", "short_answer",
       "Refer to the figure. Determine whether each of the following is true or false.\n"
       "(a) If $a = b$, then $y = z$.\n"
       "(b) If $x = z$, then $a = c$.\n"
       "(c) If $x = y = z$, then $a = 60$.",
       "(a) False  (b) True  (c) False", figure="fig_ex91_1.png")
cb.add(K, N, 2, 126, "Ex 9.1 Q2", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.",
       "$x = 70^\\circ, y = 40^\\circ$", figure="fig_ex91_2.png")
cb.add(K, N, 3, 126, "Ex 9.1 Q3", "short_answer",
       "Find the unknown $x$ in the figure.",
       "$27^\\circ$", figure="fig_ex91_3.png")
cb.add(K, N, 4, 126, "Ex 9.1 Q4", "short_answer",
       "Find the unknown $x$ in the figure.",
       "$36^\\circ$", figure="fig_ex91_4.png")
cb.add(K, N, 5, 126, "Ex 9.1 Q5", "short_answer",
       "Find the unknown $x$ in the figure.",
       "$36^\\circ$", figure="fig_ex91_5.png")
cb.add(K, N, 6, 126, "Ex 9.1 Q6", "short_answer",
       "Find the unknown $y$ in the figure. $BAD$ is a straight line.",
       "$56^\\circ$", figure="fig_ex91_6.png")
cb.add(K, N, 7, 126, "Ex 9.1 Q7", "short_answer",
       "Find the unknown $k$ in the figure. $BAD$ and $CAE$ are straight lines.",
       "$41^\\circ$", figure="fig_ex91_7.png")
cb.add(K, N, 8, 126, "Ex 9.1 Q8", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $ABC$ is a straight line.",
       "$x = 30^\\circ, y = 55^\\circ$", figure="fig_ex91_8.png")
cb.add(K, N, 9, 126, "Ex 9.1 Q9", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $ABC$ is a straight line.",
       "$x = 40^\\circ, y = 20^\\circ$", figure="fig_ex91_9.png")
cb.add(K, N, 10, 126, "Ex 9.1 Q10", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $ABC$ and $ADE$ are straight lines.",
       "$x = 75^\\circ, y = 65^\\circ$", figure="fig_ex91_10.png")
cb.add(K, N, 11, 126, "Ex 9.1 Q11", "short_answer",
       "In the figure, determine whether $\\triangle ABC$ is an isosceles triangle.",
       "Yes", figure="fig_ex91_11.png")
cb.add(K, N, 12, 126, "Ex 9.1 Q12", "short_answer",
       "In the figure, $CBD$ is a straight line. Determine whether $\\triangle ABC$ is an isosceles triangle.",
       "Yes", figure="fig_ex91_12.png")
cb.add(K, N, 13, 126, "Ex 9.1 Q13", "short_answer",
       "In the figure, $DCE$ is a straight line. Determine whether $\\triangle ABC$ is an isosceles triangle.",
       "No", figure="fig_ex91_13.png")
cb.add(K, N, 14, 126, "Ex 9.1 Q14", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.",
       "$x = 35^\\circ, y = 7$", figure="fig_ex91_14.png")
cb.add(K, N, 15, 126, "Ex 9.1 Q15", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $ABC$ is a straight line.",
       "$x = 68^\\circ, y = 20$", figure="fig_ex91_15.png")
cb.add(K, N, 16, 126, "Ex 9.1 Q16", "short_answer",
       "Find the unknowns $x$, $y$ and $z$ in the figure. $ABC$ is a straight line.",
       "$x = 58^\\circ, y = 58^\\circ, z = 15$", figure="fig_ex91_16.png")
cb.add(K, N, 17, 127, "Ex 9.1 Q17", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.",
       "$x = 60^\\circ, y = 7$", figure="fig_ex91_17.png")
cb.add(K, N, 18, 127, "Ex 9.1 Q18", "short_answer",
       "Find the unknowns $x$, $y$ and $z$ in the figure.",
       "$x = 60^\\circ, y = 60^\\circ, z = 6$", figure="fig_ex91_18.png")
cb.add(K, N, 19, 127, "Ex 9.1 Q19", "short_answer",
       "Find the unknowns $x$, $y$ and $z$ in the figure. $ABC$ is a straight line.",
       "$x = 60^\\circ, y = 120^\\circ, z = 10$", figure="fig_ex91_19.png")
cb.add(K, N, 20, 127, "Ex 9.1 Q20", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. $AEC$ and $BDC$ are straight lines. Find $x$.",
       "$50^\\circ$", figure="fig_ex91_20.png")
cb.add(K, N, 21, 127, "Ex 9.1 Q21", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. $BCD$ is a straight line. Find $x$.",
       "$15^\\circ$", figure="fig_ex91_21.png")
cb.add(K, N, 22, 127, "Ex 9.1 Q22", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. Find $x$.",
       "$100^\\circ$", figure="fig_ex91_22.png")
cb.add(K, N, 23, 127, "Ex 9.1 Q23", "short_answer",
       "Find the unknown $x$ in the figure.",
       "$50^\\circ$", figure="fig_ex91_23.png")
cb.add(K, N, 24, 127, "Ex 9.1 Q24", "short_answer",
       "Find the unknown $x$ in the figure.",
       "$25^\\circ$", figure="fig_ex91_24.png")
cb.add(K, N, 25, 127, "Ex 9.1 Q25", "short_answer",
       "Find the unknown $x$ in the figure.",
       "$35^\\circ$", figure="fig_ex91_25.png")
cb.add(K, N, 26, 127, "Ex 9.1 Q26", "short_answer",
       "Refer to the figure.\n"
       "(a) Find $y$.\n"
       "(b) Determine whether $\\triangle ABC$ is an isosceles triangle.",
       "(a) $30^\\circ$  (b) Yes", figure="fig_ex91_26.png")
cb.add(K, N, 27, 127, "Ex 9.1 Q27", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $CDE$ is a straight line.",
       "$x = 65^\\circ, y = 115^\\circ$", figure="fig_ex91_27.png")
cb.add(K, N, 28, 127, "Ex 9.1 Q28", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $ABC$ and $DEF$ are straight lines.",
       "$x = 35^\\circ, y = 65^\\circ$", figure="fig_ex91_28.png")
cb.add(K, N, 29, 127, "Ex 9.1 Q29", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $ABC$ and $CDE$ are straight lines.",
       "$x = 30^\\circ, y = 35^\\circ$", figure="fig_ex91_29.png")
cb.add(K, N, 30, 127, "Ex 9.1 Q30", "short_answer",
       "In the figure, $ACE$ and $BCD$ are straight lines. $AB = AD = CD$ and $AE = DE$. Find $\\angle BDE$.",
       "$30^\\circ$", figure="fig_ex91_30.png")
cb.add(K, N, 31, 127, "Ex 9.1 Q31", "short_answer",
       "In the figure, $\\triangle ACD$ is an equilateral triangle and $\\triangle ABC$ is an isosceles triangle with $AC = BC$. Find $\\angle BAD$.",
       "$17^\\circ$", figure="fig_ex91_31.png")
cb.add(K, N, 32, 128, "Ex 9.1 Q32", "short_answer",
       "In the figure, $B$ is a point lying on $AC$ such that $BD = BC$.\n"
       "(a) Find $x$.\n"
       "(b) Determine whether $\\triangle ABD$ is an isosceles triangle.",
       "(a) $50^\\circ$  (b) Yes", figure="fig_ex91_32.png")
cb.add(K, N, 33, 128, "Ex 9.1 Q33", "short_answer",
       "In the figure, $AED$ and $BCD$ are straight lines. $AC \\perp BD$.\n"
       "(a) Find $x$.\n"
       "(b) Determine whether $\\triangle ABD$ is an equilateral triangle.",
       "(a) $30^\\circ$  (b) Yes", figure="fig_ex91_33.png")
cb.add(K, N, 34, 128, "Ex 9.1 Q34", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. $AC$ and $BE$ intersect at $D$.\n"
       "(a) Express $\\angle ABE$ and $\\angle BAE$ in terms of $x$.\n"
       "(b) Determine whether $\\triangle ABE$ is an isosceles triangle.",
       "(a) $\\angle ABE = 60^\\circ - x, \\angle BAE = 60^\\circ + 2x$  (b) Yes", figure="fig_ex91_34.png")
cb.add(K, N, 35, 128, "Ex 9.1 Q35", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. $ADB$, $AFE$, $BEC$ and $CFD$ are straight lines. If $AF = CF$, find $\\angle AFC$.",
       "$108^\\circ$", figure="fig_ex91_35.png")
cb.add(K, N, 36, 128, "Ex 9.1 Q36", "short_answer",
       "In the figure, $DA \\perp BA$, $AD = AB$ and $CD = CB$. Find $\\angle ADC$ and $\\angle ABC$.",
       "$\\angle ADC = 110^\\circ, \\angle ABC = 110^\\circ$", figure="fig_ex91_36.png")
cb.add(K, N, 37, 128, "Ex 9.1 Q37", "short_answer",
       "In the figure, $DA = DB$, $CA = CB$ and $\\angle ADB = 3\\angle ACB$. Kelvin claims that $\\angle DAC = \\angle ACB$. Do you agree? Explain your answer.",
       "Yes", figure="fig_ex91_37.png")
cb.add(K, N, 38, 128, "Ex 9.1 Q38", "short_answer",
       "In the figure, $\\triangle ABC$ and $\\triangle BCD$ are isosceles triangles with $AB = BC = CD$. $AC$ and $BD$ intersect at $E$. Suppose that $\\angle BAC = a$ and $\\angle BDC = b$.\n"
       "(a) Find $a$ and $b$.\n"
       "(b) Find $\\angle BEC$.",
       "(a) $a = 29^\\circ, b = 50^\\circ$  (b) $101^\\circ$", figure="fig_ex91_38.png")

# ==================== 09.09 Exercise 9.2 (1 - 17) ====================
N = "09.09 Exercise 9.2"
K = "ex9_2"
cb.add(K, N, 1, 132, "Ex 9.2 Q1", "short_answer",
       "Refer to the figure.\n"
       "(a) Find $x$.\n"
       "(b) Prove that $PQ = PR$.",
       "(a) $8^\\circ$  (b) Proof: $PQ = PR$", figure="fig_ex92_1.png")
cb.add(K, N, 2, 132, "Ex 9.2 Q2", "short_answer",
       "In the figure, $BCD$ is a straight line. $AC = BC = DC$ and $\\angle ABD = x$.\n"
       "(a) Express $\\angle CAD$ in terms of $x$.\n"
       "(b) Prove that $\\angle BAD = 90^\\circ$.",
       "(a) $90^\\circ - x$  (b) Proof: $\\angle BAD = 90^\\circ$", figure="fig_ex92_2.png")
cb.add(K, N, 3, 132, "Ex 9.2 Q3", "short_answer",
       "In the figure, $ABC$ and $BEF$ are straight lines and $BC = BE$. If $y = 2x$, prove that $AC // DE$.",
       "Proof: $AC // DE$", figure="fig_ex92_3.png")
cb.add(K, N, 4, 132, "Ex 9.2 Q4", "short_answer",
       "In the figure, $ABC$, $DEF$, $BEG$ and $AEH$ are straight lines. $BA = BE$ and $\\angle GEH = \\angle FEH$. Prove that $AC // DF$.",
       "Proof: $AC // DF$", figure="fig_ex92_4.png")
cb.add(K, N, 5, 133, "Ex 9.2 Q5", "short_answer",
       "In the figure, $B$ and $D$ are points lying on $AC$ and $AE$ respectively such that $BD // CE$ and $\\angle BAD = \\angle BDA$. Prove that $AC = CE$.",
       "Proof: $AC = CE$", figure="fig_ex92_5.png")
cb.add(K, N, 6, 133, "Ex 9.2 Q6", "short_answer",
       "In the figure, $ADE$ and $ABC$ are straight lines. $\\angle EDB = \\angle CBD$ and $\\angle AEC = \\angle ACE$.\n"
       "(a) Prove that $AD = AB$.\n"
       "(b) Prove that $DE = BC$.",
       "(a) Proof: $AD = AB$  (b) Proof: $DE = BC$", figure="fig_ex92_6.png")
cb.add(K, N, 7, 133, "Ex 9.2 Q7", "short_answer",
       "In the figure, $AC$ and $BD$ intersect at $E$. $EA = EB$ and $EC = ED$. Prove that $\\triangle ABD \\cong \\triangle BAC$.",
       "Proof: $\\triangle ABD \\cong \\triangle BAC$", figure="fig_ex92_7.png")
cb.add(K, N, 8, 133, "Ex 9.2 Q8", "short_answer",
       "In the figure, $AB = AC$ and $\\angle DBC = \\angle DCB$. Prove that $\\triangle ABD \\cong \\triangle ACD$.",
       "Proof: $\\triangle ABD \\cong \\triangle ACD$", figure="fig_ex92_8.png")
cb.add(K, N, 9, 133, "Ex 9.2 Q9", "short_answer",
       "In the figure, $D$ is a point lying on $AC$ such that $\\angle ABC = \\angle ACB = \\angle ADE = \\angle AED$. Prove that $\\triangle ABD \\cong \\triangle ACE$.",
       "Proof: $\\triangle ABD \\cong \\triangle ACE$", figure="fig_ex92_9.png")
cb.add(K, N, 10, 133, "Ex 9.2 Q10", "short_answer",
       "In the figure, $ADB$, $AEC$, $BFE$ and $CFD$ are straight lines. $\\angle ABE = \\angle ACD$ and $\\angle EBC = \\angle DCB$. Prove that $\\triangle ABE \\cong \\triangle ACD$.",
       "Proof: $\\triangle ABE \\cong \\triangle ACD$", figure="fig_ex92_10.png")
cb.add(K, N, 11, 133, "Ex 9.2 Q11", "short_answer",
       "In the figure, $AFED$ and $BCF$ are straight lines. $BC = CF = CE$ and $AF = 2DE$. Prove that $\\triangle CDE \\sim \\triangle BAF$.",
       "Proof: $\\triangle CDE \\sim \\triangle BAF$", figure="fig_ex92_11.png")
cb.add(K, N, 12, 134, "Ex 9.2 Q12", "short_answer",
       "In the figure, $\\angle ABO = \\angle ACO$ and $\\angle OBC = \\angle OCB$.\n"
       "(a) Prove that $\\triangle ABO \\cong \\triangle ACO$.\n"
       "(b) If $\\angle BAC = 66^\\circ$ and $\\angle ACO = 30^\\circ$, find $\\angle BOC$.",
       "(a) Proof: $\\triangle ABO \\cong \\triangle ACO$  (b) $126^\\circ$", figure="fig_ex92_12.png")
cb.add(K, N, 13, 134, "Ex 9.2 Q13", "short_answer",
       "In the figure, $ABC$, $DEF$, $AGF$, $BGE$ and $CGD$ are straight lines. $AG = BG$ and $EG = FG$.\n"
       "(a) Prove that $\\triangle BCG \\sim \\triangle EDG$.\n"
       "(b) If $\\angle AGC = 105^\\circ$ and $\\angle ACG = 30^\\circ$, find $\\angle EGF$.",
       "(a) Proof: $\\triangle BCG \\sim \\triangle EDG$  (b) $90^\\circ$", figure="fig_ex92_13.png")
cb.add(K, N, 14, 134, "Ex 9.2 Q14", "short_answer",
       "In the figure, $BC$ bisects $\\angle ABD$, $AB = AC$ and $ED // BA$. Suppose that $\\angle BAC = 110^\\circ$ and $\\angle CDE = 105^\\circ$.\n"
       "(a) Find $\\angle BCD$.\n"
       "(b) Prove that $\\triangle ABC \\sim \\triangle CBD$.",
       "(a) $110^\\circ$  (b) Proof: $\\triangle ABC \\sim \\triangle CBD$", figure="fig_ex92_14.png")
cb.add(K, N, 15, 134, "Ex 9.2 Q15", "short_answer",
       "In the figure, $BDC$ is a straight line. $AB = AD$, $\\angle BAD = \\angle EDC$ and $\\angle ACB = \\angle AED$.\n"
       "(a) Prove that $\\triangle ABC \\cong \\triangle ADE$.\n"
       "(b) If $BA // DE$, is $\\triangle ABD$ an equilateral triangle? Explain your answer.",
       "(a) Proof: $\\triangle ABC \\cong \\triangle ADE$  (b) Yes", figure="fig_ex92_15.png")
cb.add(K, N, 16, 134, "Ex 9.2 Q16", "short_answer",
       "In the figure, $ABC$ and $BDE$ are straight lines. $CB = BD = DA = DE$. Let $\\angle AEB = x$.\n"
       "(a) (i) Express $\\angle DAB$ in terms of $x$.\n"
       "(ii) Is $\\angle CAE$ a right angle? Explain your answer.\n"
       "(b) Suppose that $\\angle ACD = \\angle AEB$.\n"
       "(i) Find $x$.\n"
       "(ii) Prove that $\\triangle ADC \\cong \\triangle BAE$.",
       "(a) (i) $90^\\circ - x$  (ii) Yes  (b) (i) $30^\\circ$  (ii) Proof: $\\triangle ADC \\cong \\triangle BAE$",
       figure="fig_ex92_16.png")
cb.add(K, N, 17, 134, "Ex 9.2 Q17", "short_answer",
       "In Figure (a), $ABC$ and $AED$ are straight lines. $AE = BE = DE$ and $AD = DC$.\n"
       "(a) (i) Prove that $\\triangle AEB \\sim \\triangle ADC$.\n"
       "(ii) Prove that $DC = 2EB$.\n"
       "(b) $CD$ is produced to $F$ such that $BF$ and $AD$ intersect at $G$, where $EG = DG$ as shown in Figure (b). Prove that $FC = 3EB$.",
       "(a) (i) Proof: $\\triangle AEB \\sim \\triangle ADC$  (ii) Proof: $DC = 2EB$  (b) Proof: $FC = 3EB$",
       figure=["fig_ex92_17a.png", "fig_ex92_17b.png"])

# ==================== 09.10 Exercise 9.3 (1 - 33) ====================
N = "09.10 Exercise 9.3"
K = "ex9_3"
cb.add(K, N, 1, 140, "Ex 9.3 Q1", "short_answer",
       "Find the unknown $x$ in the figure.", "$105^\\circ$", figure="fig_ex93_1.png")
cb.add(K, N, 2, 140, "Ex 9.3 Q2", "short_answer",
       "Find the unknown $x$ in the figure.", "$100^\\circ$", figure="fig_ex93_2.png")
cb.add(K, N, 3, 140, "Ex 9.3 Q3", "short_answer",
       "Find the unknown $x$ in the figure.", "$125^\\circ$", figure="fig_ex93_3.png")
cb.add(K, N, 4, 140, "Ex 9.3 Q4", "short_answer",
       "Find the unknown $x$ in the figure.", "$250^\\circ$", figure="fig_ex93_4.png")
cb.add(K, N, 5, 140, "Ex 9.3 Q5", "short_answer",
       "Find the unknown $x$ in the figure.", "$100^\\circ$", figure="fig_ex93_5.png")
cb.add(K, N, 6, 140, "Ex 9.3 Q6", "short_answer",
       "Find the unknown $x$ in the figure.", "$54^\\circ$", figure="fig_ex93_6.png")
cb.add(K, N, 7, 141, "Ex 9.3 Q7", "short_answer",
       "Find the sum of interior angles of an octagon.", "$1080^\\circ$")
cb.add(K, N, 8, 141, "Ex 9.3 Q8", "short_answer",
       "Find the sum of interior angles of a 12-sided polygon.", "$1800^\\circ$")
cb.add(K, N, 9, 141, "Ex 9.3 Q9", "short_answer",
       "Find the sum of interior angles of a 16-sided polygon.", "$2520^\\circ$")
cb.add(K, N, 10, 141, "Ex 9.3 Q10", "short_answer",
       "Find the size of each interior angle of a regular 9-sided polygon.", "$140^\\circ$")
cb.add(K, N, 11, 141, "Ex 9.3 Q11", "short_answer",
       "Find the size of each interior angle of a regular 15-sided polygon.", "$156^\\circ$")
cb.add(K, N, 12, 141, "Ex 9.3 Q12", "short_answer",
       "Find the size of each interior angle of a regular 18-sided polygon.", "$160^\\circ$")
cb.add(K, N, 13, 141, "Ex 9.3 Q13", "short_answer",
       "The sum of interior angles of a polygon is $1440^\\circ$. Find the number of sides of the polygon.", "$10$")
cb.add(K, N, 14, 141, "Ex 9.3 Q14", "short_answer",
       "The sum of interior angles of a polygon is $3240^\\circ$. Find the number of sides of the polygon.", "$20$")
cb.add(K, N, 15, 141, "Ex 9.3 Q15", "short_answer",
       "The sum of interior angles of a polygon is $5040^\\circ$. Find the number of sides of the polygon.", "$30$")
cb.add(K, N, 16, 141, "Ex 9.3 Q16", "short_answer",
       "The sum of interior angles of a regular polygon is $3960^\\circ$.\n"
       "(a) Find the number of sides of the polygon.\n"
       "(b) Find the size of each interior angle of the polygon.",
       "(a) $24$  (b) $165^\\circ$")
cb.add(K, N, 17, 141, "Ex 9.3 Q17", "short_answer",
       "(a) Find the size of an interior angle of a regular pentagon.\n"
       "(b) Using a ruler and a protractor, draw a regular pentagon of side $3\\text{ cm}$.",
       "(a) $108^\\circ$  (b) Drawing exercise")
cb.add(K, N, 18, 141, "Ex 9.3 Q18", "short_answer",
       "Find the unknown $x$ in the figure. $ADE$ is a straight line.", "$75^\\circ$", figure="fig_ex93_18.png")
cb.add(K, N, 19, 141, "Ex 9.3 Q19", "short_answer",
       "Find the unknown $x$ in the figure. $BCF$ and $DCG$ are straight lines.", "$110^\\circ$", figure="fig_ex93_19.png")
cb.add(K, N, 20, 141, "Ex 9.3 Q20", "short_answer",
       "Find the unknown $x$ in the figure.", "$75^\\circ$", figure="fig_ex93_20.png")
cb.add(K, N, 21, 141, "Ex 9.3 Q21", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.", "$x = 70^\\circ, y = 240^\\circ$", figure="fig_ex93_21.png")
cb.add(K, N, 22, 141, "Ex 9.3 Q22", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.", "$x = 72^\\circ, y = 56^\\circ$", figure="fig_ex93_22.png")
cb.add(K, N, 23, 141, "Ex 9.3 Q23", "short_answer",
       "Find the unknown $x$ in the figure.", "$135^\\circ$", figure="fig_ex93_23.png")
cb.add(K, N, 24, 141, "Ex 9.3 Q24", "short_answer",
       "The size of an interior angle of a regular polygon is $156^\\circ$. Find the number of sides of the polygon.", "$15$")
cb.add(K, N, 25, 141, "Ex 9.3 Q25", "short_answer",
       "The size of an interior angle of a regular polygon is $171^\\circ$. Find the number of sides of the polygon.", "$40$")
cb.add(K, N, 26, 141, "Ex 9.3 Q26", "short_answer",
       "The size of an interior angle of a regular polygon is $165.6^\\circ$. Find the number of sides of the polygon.", "$25$")
cb.add(K, N, 27, 141, "Ex 9.3 Q27", "short_answer",
       "If an interior angle of a polygon is $164^\\circ$, can it be a regular polygon? Explain your answer.", "No")
cb.add(K, N, 28, 142, "Ex 9.3 Q28", "short_answer",
       "The interior angles of a hexagon are in the ratio of $1 : 2 : 2 : 3 : 3 : 5$.\n"
       "(a) Find the smallest interior angle of the hexagon.\n"
       "(b) Someone claims that more than 1 interior angle of the hexagon is a right angle. Do you agree? Explain your answer.",
       "(a) $45^\\circ$  (b) Yes")
cb.add(K, N, 29, 142, "Ex 9.3 Q29", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. Find $x$.", "$60^\\circ$", figure="fig_ex93_29.png")
cb.add(K, N, 30, 142, "Ex 9.3 Q30", "short_answer",
       "In the figure, $DEF$ is a straight line and $AF = AE$.\n"
       "(a) Find $x$, $y$ and $z$.\n"
       "(b) Is $AB$ parallel to $FD$? Explain your answer.",
       "(a) $x = 66^\\circ, y = 114^\\circ, z = 66^\\circ$  (b) Yes", figure="fig_ex93_30.png")
cb.add(K, N, 31, 142, "Ex 9.3 Q31", "short_answer",
       "In the figure, $ACDEF$ is a regular pentagon. $\\angle BCD = 145^\\circ$ and $BA = BC$. Find $\\angle ABC$.",
       "$106^\\circ$", figure="fig_ex93_31.png")
cb.add(K, N, 32, 142, "Ex 9.3 Q32", "short_answer",
       "In the figure, $ABCDEFGH$ is a regular octagon and $FEIJK$ is a regular pentagon. Find $\\angle FGK$.",
       "$31.5^\\circ$", figure="fig_ex93_32.png")
cb.add(K, N, 33, 142, "Ex 9.3 Q33", "short_answer",
       "In the figure, $AGI$ and $FGH$ are straight lines. Find $w + x + y + z$.",
       "$360^\\circ$", figure="fig_ex93_33.png")

# ==================== 09.11 Exercise 9.4 (1 - 27) ====================
N = "09.11 Exercise 9.4"
K = "ex9_4"
cb.add(K, N, 1, 147, "Ex 9.4 Q1", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$85^\\circ$", figure="fig_ex94_1.png")
cb.add(K, N, 2, 147, "Ex 9.4 Q2", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$60^\\circ$", figure="fig_ex94_2.png")
cb.add(K, N, 3, 147, "Ex 9.4 Q3", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$40^\\circ$", figure="fig_ex94_3.png")
cb.add(K, N, 4, 147, "Ex 9.4 Q4", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$55^\\circ$", figure="fig_ex94_4.png")
cb.add(K, N, 5, 147, "Ex 9.4 Q5", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknowns $x$ and $y$.", "$x = 110^\\circ, y = 105^\\circ$", figure="fig_ex94_5.png")
cb.add(K, N, 6, 147, "Ex 9.4 Q6", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknowns $x$ and $y$.", "$x = 60^\\circ, y = 120^\\circ$", figure="fig_ex94_6.png")
cb.add(K, N, 7, 147, "Ex 9.4 Q7", "short_answer",
       "Find the size of each exterior angle of a regular octagon.", "$45^\\circ$")
cb.add(K, N, 8, 147, "Ex 9.4 Q8", "short_answer",
       "Find the size of each exterior angle of a regular 15-sided polygon.", "$24^\\circ$")
cb.add(K, N, 9, 147, "Ex 9.4 Q9", "short_answer",
       "Find the size of each exterior angle of a regular 16-sided polygon.", "$22.5^\\circ$")
cb.add(K, N, 10, 147, "Ex 9.4 Q10", "short_answer",
       "The size of an exterior angle of a regular polygon is $30^\\circ$. Find the number of sides of the polygon.", "$12$")
cb.add(K, N, 11, 147, "Ex 9.4 Q11", "short_answer",
       "The size of an exterior angle of a regular polygon is $18^\\circ$. Find the number of sides of the polygon.", "$20$")
cb.add(K, N, 12, 147, "Ex 9.4 Q12", "short_answer",
       "The size of an exterior angle of a regular polygon is $7.5^\\circ$. Find the number of sides of the polygon.", "$48$")
cb.add(K, N, 13, 147, "Ex 9.4 Q13", "short_answer",
       "The size of each exterior angle of a regular $n$-sided polygon is $22.5^\\circ$.\n"
       "(a) Find the value of $n$.\n"
       "(b) Find the size of each interior angle.",
       "(a) $16$  (b) $157.5^\\circ$")
cb.add(K, N, 14, 147, "Ex 9.4 Q14", "short_answer",
       "The size of each interior angle of a regular polygon is $160^\\circ$.\n"
       "(a) Find the size of each exterior angle.\n"
       "(b) Find the number of sides of the polygon.",
       "(a) $20^\\circ$  (b) $18$")
cb.add(K, N, 15, 147, "Ex 9.4 Q15", "short_answer",
       "The size of each exterior angle of a regular $n$-sided polygon is $30^\\circ$.\n"
       "(a) Find the value of $n$.\n"
       "(b) Find the size of each exterior angle of a regular $2n$-sided polygon.",
       "(a) $12$  (b) $15^\\circ$")
cb.add(K, N, 16, 148, "Ex 9.4 Q16", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$25^\\circ$", figure="fig_ex94_16.png")
cb.add(K, N, 17, 148, "Ex 9.4 Q17", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$40^\\circ$", figure="fig_ex94_17.png")
cb.add(K, N, 18, 148, "Ex 9.4 Q18", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknowns $x$ and $y$.", "$x = 58^\\circ, y = 73^\\circ$", figure="fig_ex94_18.png")
cb.add(K, N, 19, 148, "Ex 9.4 Q19", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$45^\\circ$", figure="fig_ex94_19.png")
cb.add(K, N, 20, 148, "Ex 9.4 Q20", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknowns $x$ and $y$.", "$x = 60^\\circ, y = 35^\\circ$", figure="fig_ex94_20.png")
cb.add(K, N, 21, 148, "Ex 9.4 Q21", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$35^\\circ$", figure="fig_ex94_21.png")
cb.add(K, N, 22, 148, "Ex 9.4 Q22", "short_answer",
       "Each exterior angle of a regular polygon is one-third of an interior angle of the polygon. Find the number of sides of the polygon.", "$8$")
cb.add(K, N, 23, 148, "Ex 9.4 Q23", "short_answer",
       "Each exterior angle of a regular polygon is smaller than an interior angle by $150^\\circ$.\n"
       "(a) Find the size of an exterior angle of the polygon.\n"
       "(b) Find the sum of interior angles of the polygon.",
       "(a) $15^\\circ$  (b) $3960^\\circ$")
cb.add(K, N, 24, 148, "Ex 9.4 Q24", "short_answer",
       "The sum of exterior angles of a regular polygon is 4 times the size of an interior angle of the polygon. Find the number of sides of the polygon.", "$4$")
cb.add(K, N, 25, 148, "Ex 9.4 Q25", "short_answer",
       "The sizes of the exterior angles of a convex hexagon are in the ratio of $1 : 3 : 4 : 5 : 6 : 6$. Peter claims that at least one interior angle is an acute angle. Do you agree? Explain your answer.", "No")
cb.add(K, N, 26, 148, "Ex 9.4 Q26", "short_answer",
       "In the figure, $ABCDE$ and $EFGHIJ$ are regular pentagon and regular hexagon respectively. $CDFG$ is a straight line. Find $\\angle AEJ$.",
       "$84^\\circ$", figure="fig_ex94_26.png")
cb.add(K, N, 27, 148, "Ex 9.4 Q27", "short_answer",
       "In the figure, $ABC$, $DCH$ and $FGHI$ are straight lines. It is given that $\\angle ABG = \\angle CHG$. Prove that $h = k$.",
       "Proof: $h = k$", figure="fig_ex94_27.png")

# ==================== 09.12 Exercise 9.6 (Q21) ====================
N = "09.12 Exercise 9.6"
K = "ex9_6"
cb.add(K, N, 21, 165, "Ex 9.6 Q21", "short_answer",
       "Refer to the figure.\n"
       "(a) Construct a line which is perpendicular to $AB$ and passes through $P$. Denote the line by $L_1$.\n"
       "(b) Construct a line which is perpendicular to $L_1$ and passes through $P$. Denote the line by $L_2$.\n"
       "(c) Describe the geometric relationship between $AB$ and $L_2$.",
       "(a) Construction  (b) Construction  (c) $AB$ is parallel to $L_2$.",
       figure="fig_ex96_21.png")

# ==================== 09.13 Chapter Quiz (1 - 15) ====================
N = "09.13 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 166, "Ch Quiz Q1", "short_answer",
       "Determine whether the following is true or false: If an interior angle of isosceles triangle $ABC$ is $60^\\circ$, then $\\triangle ABC$ must be an equilateral triangle.",
       "True")
cb.add(K, N, 2, 166, "Ch Quiz Q2", "short_answer",
       "Determine whether the following is true or false: All isosceles triangles must be similar triangles.",
       "False")
cb.add(K, N, 3, 166, "Ch Quiz Q3", "short_answer",
       "Determine whether the following is true or false: Each exterior angle of a regular polygon must be larger than or equal to an interior angle.",
       "False")
cb.add(K, N, 4, 166, "Ch Quiz Q4", "short_answer",
       "Determine whether the following is true or false: Regular hexagon can tessellate a plane.",
       "True")
cb.add(K, N, 5, 166, "Ch Quiz Q5", "single_choice",
       "In the figure, $x$ and $y$ are",
       "A",
       options=["A. interior angles of the octagon.",
                "B. exterior angles of the octagon.",
                "C. vertically opposite angles.",
                "D. interior angles on the same side."],
       figure="fig_cq_5.png")
cb.add(K, N, 6, 166, "Ch Quiz Q6", "single_choice",
       "In the figure, $AC$ and $BD$ intersect at $E$ such that $\\angle DEC = 98^\\circ$. If $\\triangle ABC$ is an equilateral triangle and $AB = CD$, then $x =$",
       "C",
       options=["A. $38^\\circ$", "B. $41^\\circ$", "C. $44^\\circ$", "D. $52^\\circ$"],
       figure="fig_cq_6.png")
cb.add(K, N, 7, 166, "Ch Quiz Q7", "single_choice",
       "In the figure, if $AB = AE$ and $AE // BC$, then $x + y + z =$",
       "B",
       options=["A. $360^\\circ$", "B. $330^\\circ$", "C. $300^\\circ$", "D. $240^\\circ$"],
       figure="fig_cq_7.png")
cb.add(K, N, 8, 166, "Ch Quiz Q8", "single_choice",
       "Each interior angle of a regular polygon is 2 times an exterior angle of the polygon. Find the number of sides of the polygon.",
       "D",
       options=["A. $3$", "B. $4$", "C. $5$", "D. $6$"])
cb.add(K, N, 9, 167, "Ch Quiz Q9", "short_answer",
       "Find the unknown $x$ in the figure.", "$25^\\circ$", figure="fig_cq_9.png")
cb.add(K, N, 10, 167, "Ch Quiz Q10", "short_answer",
       "Find the unknown $x$ in the figure. $PAB$, $QBC$, $RCDS$, $DET$ and $AFU$ are straight lines.",
       "$45^\\circ$", figure="fig_cq_10.png")
cb.add(K, N, 11, 167, "Ch Quiz Q11", "short_answer",
       "In the figure, $\\triangle ABC$ is an isosceles triangle with $AB = AC$. Find the unknowns $x$ and $y$.",
       "$x = 38^\\circ, y = 64^\\circ$", figure="fig_cq_11.png")
cb.add(K, N, 12, 167, "Ch Quiz Q12", "short_answer",
       "In the figure, $\\triangle ABC$ is an isosceles triangle with $AB = AC$ and $ADB$ is a straight line. Find the unknowns $x$ and $y$.",
       "$x = 28^\\circ, y = 104^\\circ$", figure="fig_cq_12.png")
cb.add(K, N, 13, 167, "Ch Quiz Q13", "short_answer",
       "In the figure, construct the following with a straightedge and a pair of compasses only.\n"
       "(a) The angle bisector of $\\angle ABC$\n"
       "(b) The perpendicular bisector of $BC$",
       "(a) Construction  (b) Construction", figure="fig_cq_13.png")
cb.add(K, N, 14, 167, "Ch Quiz Q14", "short_answer",
       "In the figure, $ABCDE$ is a regular pentagon. $DE = EF = AE$.\n"
       "(a) Find $x$.\n"
       "(b) Find $y$.",
       "(a) $76^\\circ$  (b) $74^\\circ$", figure="fig_cq_14.png")
cb.add(K, N, 15, 167, "Ch Quiz Q15", "short_answer",
       "In the figure, $BCD$, $CEF$ and $AED$ are straight lines. $\\angle BAC = \\angle DAF$ and $\\angle ABC = \\angle ACB = \\angle ACF$.\n"
       "(a) Prove that $\\triangle ABD \\cong \\triangle ACF$.\n"
       "(b) Suppose that $\\angle ABC = 65^\\circ$ and $\\angle AFC = 30^\\circ$. Find $\\angle AEC$.",
       "(a) Proof: $\\triangle ABD \\cong \\triangle ACF$  (b) $80^\\circ$", figure="fig_cq_15.png")

# ==================== 09.14 Revision Exercise 9 (1 - 56, 58) ====================
N = "09.14 Revision Exercise 9"
K = "revision_ex9"
cb.add(K, N, 1, 168, "Rev Ex 9 Q1", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.", "$x = 36^\\circ, y = 12$", figure="fig_rev_1.png")
cb.add(K, N, 2, 168, "Rev Ex 9 Q2", "short_answer",
       "Find the unknown $x$ in the figure.", "$18^\\circ$", figure="fig_rev_2.png")
cb.add(K, N, 3, 168, "Rev Ex 9 Q3", "short_answer",
       "Find the unknown $x$ in the figure.", "$130^\\circ$", figure="fig_rev_3.png")
cb.add(K, N, 4, 168, "Rev Ex 9 Q4", "short_answer",
       "In the figure, the perimeter of $\\triangle ABC$ is $21\\text{ cm}$.\n"
       "(a) Find the value of $x$.\n"
       "(b) Find $\\angle ABC$.",
       "(a) $2$  (b) $60^\\circ$", figure="fig_rev_4.png")
cb.add(K, N, 5, 168, "Rev Ex 9 Q5", "short_answer",
       "Refer to the figure.\n"
       "(a) Find $x$.\n"
       "(b) Determine whether $\\triangle ABC$ is an isosceles triangle.",
       "(a) $25^\\circ$  (b) Yes", figure="fig_rev_5.png")
cb.add(K, N, 6, 168, "Rev Ex 9 Q6", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. $D$ is a point lying on $AB$ such that $\\angle BCD : \\angle ACD = 1 : 2$.\n"
       "(a) Find $\\angle BCD$.\n"
       "(b) Find $\\angle ADC$.",
       "(a) $20^\\circ$  (b) $80^\\circ$", figure="fig_rev_6.png")
cb.add(K, N, 7, 168, "Rev Ex 9 Q7", "short_answer",
       "In the figure, $ABC$ is a straight line. $AB = BD = CD$.\n"
       "(a) Find $\\angle ADC$.\n"
       "(b) Determine whether $\\triangle ACD$ is an isosceles triangle.",
       "(a) $75^\\circ$  (b) No", figure="fig_rev_7.png")
cb.add(K, N, 8, 168, "Rev Ex 9 Q8", "short_answer",
       "In the figure, $CDE$ is a straight line. $AC = AD$ and $AE = CE$.\n"
       "(a) Prove that $\\triangle ACD \\sim \\triangle ECA$.\n"
       "(b) Suppose that $AB // CE$. Prove that $\\angle CAD = \\angle BAE$.",
       "(a) Proof: $\\triangle ACD \\sim \\triangle ECA$  (b) Proof: $\\angle CAD = \\angle BAE$", figure="fig_rev_8.png")
cb.add(K, N, 9, 169, "Rev Ex 9 Q9", "short_answer",
       "In the figure, $B$ and $C$ are points lying on $AD$ and $AE$ respectively such that $BD = CE$.\n"
       "(a) Prove that $\\triangle ABC$ is an isosceles triangle.\n"
       "(b) Prove that $BC // DE$.",
       "(a) Proof: $\\triangle ABC$ is isosceles  (b) Proof: $BC // DE$", figure="fig_rev_9.png")
cb.add(K, N, 10, 169, "Rev Ex 9 Q10", "short_answer",
       "In the figure, $BE$ and $CD$ intersect at the point $A$. If $AB = AC$ and $DB = BC = CE$, prove that $\\triangle ABD \\cong \\triangle ACE$.",
       "Proof: $\\triangle ABD \\cong \\triangle ACE$", figure="fig_rev_10.png")
cb.add(K, N, 11, 169, "Rev Ex 9 Q11", "short_answer",
       "Find the unknown $x$ in the figure.", "$260^\\circ$", figure="fig_rev_11.png")
cb.add(K, N, 12, 169, "Rev Ex 9 Q12", "short_answer",
       "Find the unknown $x$ in the figure. $AEF$ is a straight line.", "$95^\\circ$", figure="fig_rev_12.png")
cb.add(K, N, 13, 169, "Rev Ex 9 Q13", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure.", "$x = 72^\\circ, y = 265^\\circ$", figure="fig_rev_13.png")
cb.add(K, N, 14, 169, "Rev Ex 9 Q14", "short_answer",
       "The sum of interior angles of a regular polygon is $6120^\\circ$.\n"
       "(a) Find the number of sides of the polygon.\n"
       "(b) Find the size of each interior angle of the polygon.",
       "(a) $36$  (b) $170^\\circ$")
cb.add(K, N, 15, 169, "Rev Ex 9 Q15", "short_answer",
       "In the figure, $ABCDEF$ is a regular hexagon. Find $y$.", "$30^\\circ$", figure="fig_rev_15.png")
cb.add(K, N, 16, 169, "Rev Ex 9 Q16", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$60^\\circ$", figure="fig_rev_16.png")
cb.add(K, N, 17, 169, "Rev Ex 9 Q17", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$45^\\circ$", figure="fig_rev_17.png")
cb.add(K, N, 18, 169, "Rev Ex 9 Q18", "short_answer",
       "The figure shows a polygon with its sides produced. Find the unknown $x$.", "$55^\\circ$", figure="fig_rev_18.png")
cb.add(K, N, 19, 169, "Rev Ex 9 Q19", "short_answer",
       "The figure shows a pentagon $ABCDE$ with its sides produced.\n"
       "(a) Find $x$.\n"
       "(b) Is $RB$ perpendicular to $PQ$? Explain your answer.",
       "(a) $45^\\circ$  (b) Yes", figure="fig_rev_19.png")
cb.add(K, N, 20, 170, "Rev Ex 9 Q20", "short_answer",
       "The size of each exterior angle of a regular $n$-sided polygon is $24^\\circ$.\n"
       "(a) Find the value of $n$.\n"
       "(b) Find the size of each exterior angle of a regular $3n$-sided polygon.",
       "(a) $15$  (b) $8^\\circ$")
cb.add(K, N, 21, 170, "Rev Ex 9 Q21", "short_answer",
       "In the figure, construct the following with a straightedge and a pair of compasses only.\n"
       "(a) A line which is parallel to $L$ and passes through the point $P$\n"
       "(b) A line which is perpendicular to $L$ and passes through the point $Q$",
       "(a) Construction  (b) Construction", figure="fig_rev_21.png")
cb.add(K, N, 22, 170, "Rev Ex 9 Q22", "short_answer",
       "In the figure, construct the following with a straightedge and a pair of compasses only.\n"
       "(a) The angle bisector of $\\angle AOB$\n"
       "(b) A line $OC$ such that $\\angle COB = \\frac{1}{4}\\angle AOB$",
       "(a) Construction  (b) Construction", figure="fig_rev_22.png")
cb.add(K, N, 23, 170, "Rev Ex 9 Q23", "short_answer",
       "In the figure, $\\triangle ABC$ is an isosceles triangle with $AC = BC$. $ACD$ is a straight line. $E$ is a point lying on $BC$ such that $\\angle BAE = \\angle EAC$.\n"
       "(a) Find $\\angle BAE$.\n"
       "(b) Find $\\angle BCD$.",
       "(a) $19^\\circ$  (b) $76^\\circ$", figure="fig_rev_23.png")
cb.add(K, N, 24, 170, "Rev Ex 9 Q24", "short_answer",
       "In the figure, $ABC$ is a straight line. $BD = CD$ and $AD // CE$.\n"
       "(a) Find $\\angle DBC$.\n"
       "(b) Find $\\angle ADB$.",
       "(a) $65^\\circ$  (b) $25^\\circ$", figure="fig_rev_24.png")
cb.add(K, N, 25, 170, "Rev Ex 9 Q25", "short_answer",
       "In the figure, $CDE$ is a straight line. $AB // CE$, $AD = CD$ and $AD \\perp BD$.\n"
       "(a) Find $\\angle BAD$.\n"
       "(b) Find $\\angle DCA$.",
       "(a) $30^\\circ$  (b) $75^\\circ$", figure="fig_rev_25.png")
cb.add(K, N, 26, 170, "Rev Ex 9 Q26", "short_answer",
       "The figure shows a pentagon $ABCDE$ with its sides produced. It is given that $\\angle ABQ = 75^\\circ$ and $\\angle BCR = \\angle EDS = \\angle DET = 70^\\circ$.\n"
       "(a) Find $x$.\n"
       "(b) If $AB = AE$, find $y$ and $z$.",
       "(a) $75^\\circ$  (b) $y = 37.5^\\circ, z = 67.5^\\circ$", figure="fig_rev_26.png")
cb.add(K, N, 27, 170, "Rev Ex 9 Q27", "short_answer",
       "If an exterior angle of a regular $n$-sided polygon is smaller than its interior angle by $108^\\circ$, find the value of $n$.",
       "$10$")
cb.add(K, N, 28, 171, "Rev Ex 9 Q28", "short_answer",
       "If the number of sides of a regular polygon is doubled, then the size of each interior angle will be increased by $10\\%$. Find the number of sides of the polygon.",
       "$12$")
cb.add(K, N, 29, 171, "Rev Ex 9 Q29", "short_answer",
       "In the figure, $ABCDEFGH$ is a regular octagon and $APQRH$ is a regular pentagon.\n"
       "(a) Find $\\angle PAB$.\n"
       "(b) Is $BPQ$ a straight line? Explain your answer.",
       "(a) $27^\\circ$  (b) No", figure="fig_rev_29.png")
cb.add(K, N, 30, 171, "Rev Ex 9 Q30", "short_answer",
       "In the figure, $ABCDE$ is a regular pentagon. $AD$ and $CE$ intersect at the point $F$.\n"
       "(a) Find $\\angle ABC$.\n"
       "(b) Find $\\angle ADE$.\n"
       "(c) Find $\\angle AFC$.",
       "(a) $108^\\circ$  (b) $36^\\circ$  (c) $108^\\circ$", figure="fig_rev_30.png")
cb.add(K, N, 31, 171, "Rev Ex 9 Q31", "short_answer",
       "In the figure, $ABCDE \\cong PQRST$. Find $w$, $x$, $y$ and $z$.",
       "$w = 85^\\circ, x = 100^\\circ, y = 110^\\circ, z = 125^\\circ$", figure="fig_rev_31.png")
cb.add(K, N, 32, 171, "Rev Ex 9 Q32", "short_answer",
       "In the figure, $ABCD$ is a square. $E$ and $F$ are points lying on $AD$ and $CD$ respectively such that $\\angle BFE = \\angle BEF$.\n"
       "(a) Prove that $\\triangle ABE \\cong \\triangle CBF$.\n"
       "(b) Find $\\angle EFD$.",
       "(a) Proof: $\\triangle ABE \\cong \\triangle CBF$  (b) $45^\\circ$", figure="fig_rev_32.png")
cb.add(K, N, 33, 171, "Rev Ex 9 Q33", "short_answer",
       "In the figure, $ABC$ and $CDE$ are straight lines. $AB = AD$ and $AC = AE$.\n"
       "(a) Find $\\angle CAD$.\n"
       "(b) Prove that $\\triangle ACD \\sim \\triangle ECA$.",
       "(a) $50^\\circ$  (b) Proof: $\\triangle ACD \\sim \\triangle ECA$", figure="fig_rev_33.png")
cb.add(K, N, 34, 171, "Rev Ex 9 Q34", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle. $D$ and $E$ are points lying on $BC$ and $AC$ respectively such that $\\angle ADE = 60^\\circ$.\n"
       "(a) Prove that $\\triangle ABD \\sim \\triangle DCE$.\n"
       "(b) If $BD = 4\\text{ cm}$ and $DC = 12\\text{ cm}$, find $AE$.",
       "(a) Proof: $\\triangle ABD \\sim \\triangle DCE$  (b) $13\\text{ cm}$", figure="fig_rev_34.png")
cb.add(K, N, 35, 171, "Rev Ex 9 Q35", "short_answer",
       "In the figure, $ABC$ and $ADE$ are straight lines. $AD = BD = BC$, $CD = CE$ and $AC = AE$.\n"
       "(a) Prove that $\\triangle ACE \\sim \\triangle CDE$.\n"
       "(b) Suppose that $\\angle DCB = x$.\n"
       "(i) Prove that $\\angle ACE = 3x$.\n"
       "(ii) Find $\\angle CAE$.",
       "(a) Proof: $\\triangle ACE \\sim \\triangle CDE$  (b) (i) Proof: $\\angle ACE = 3x$  (ii) $45^\\circ$",
       figure="fig_rev_35.png")
cb.add(K, N, 36, 172, "Rev Ex 9 Q36", "short_answer",
       "In the figure, $\\triangle ABC$ and $\\triangle ADE$ are equilateral triangles. $AC$ and $DE$ intersect at the point $F$.\n"
       "(a) Prove that $\\triangle ABD \\cong \\triangle ACE$.\n"
       "(b) If $\\angle BAD = 35^\\circ$ and $\\angle ADB = 100^\\circ$, find $\\angle BCE$.",
       "(a) Proof: $\\triangle ABD \\cong \\triangle ACE$  (b) $105^\\circ$", figure="fig_rev_36.png")
cb.add(K, N, 37, 172, "Rev Ex 9 Q37", "short_answer",
       "In the figure, $AFCD$ and $BFE$ are straight lines. It is given that $\\angle DBE = \\angle BDE = \\angle CAE = \\angle ACE$.\n"
       "(a) Prove that $\\triangle ABE \\cong \\triangle CDE$.\n"
       "(b) Suppose that $BA // DE$ and $\\angle BFD = 76^\\circ$.\n"
       "(i) Find $\\angle ABF$.\n"
       "(ii) Find $\\angle DBE$.",
       "(a) Proof: $\\triangle ABE \\cong \\triangle CDE$  (b) (i) $38^\\circ$  (ii) $71^\\circ$",
       figure="fig_rev_37.png")
cb.add(K, N, 38, 172, "Rev Ex 9 Q38", "short_answer",
       "In the figure, $ABCDE$ is a regular pentagon. $AC$ and $BE$ intersect at the point $F$.\n"
       "(a) Prove that $\\triangle ABC \\cong \\triangle BAE$.\n"
       "(b) Prove that $CF = EF$.",
       "(a) Proof: $\\triangle ABC \\cong \\triangle BAE$  (b) Proof: $CF = EF$", figure="fig_rev_38.png")
cb.add(K, N, 39, 172, "Rev Ex 9 Q39", "short_answer",
       "In the figure, $AB$, $BC$ and $CD$ are three sides of a regular 9-sided polygon. $P$ is a point inside the 9-sided polygon such that $BC = BP = DP$. $BP$ and $AC$ intersect at the point $Q$.\n"
       "(a) Prove that $\\triangle BCP \\cong \\triangle DCP$.\n"
       "(b) Find $\\angle PCQ$.",
       "(a) Proof: $\\triangle BCP \\cong \\triangle DCP$  (b) $50^\\circ$", figure="fig_rev_39.png")
cb.add(K, N, 40, 172, "Rev Ex 9 Q40", "short_answer",
       "Two interior angles, each from a regular polygon, are a pair of supplementary angles. Find the two possible pairs of regular polygons.",
       "Equilateral triangle and regular hexagon; square and square")
cb.add(K, N, 41, 172, "Rev Ex 9 Q41", "short_answer",
       "In the figure, $ABC$ and $DEF$ are straight lines. $BE$ and $CD$ intersect at the point $G$. $CF = DF$, $\\angle ACD = \\angle FCD$ and $\\angle CFG = \\angle DFG$.\n"
       "(a) Prove that $AC // DF$.\n"
       "(b) Prove that $\\triangle BCG \\cong \\triangle EDG$.\n"
       "(c) Prove that $CF = BC + EF$.",
       "(a) Proof: $AC // DF$  (b) Proof: $\\triangle BCG \\cong \\triangle EDG$  (c) Proof: $CF = BC + EF$",
       figure="fig_rev_41.png")
cb.add(K, N, 42, 172, "Rev Ex 9 Q42", "short_answer",
       "(a) In Figure (a), $ABCD$ is a quadrilateral with $AB = AD$.\n"
       "(i) Find $x$.\n"
       "(ii) Is $AD$ parallel to $BC$? Explain your answer.\n"
       "(b) It is given that $PQRS \\sim ABCD$ and $PQRS \\cong PSTU$ as shown in Figure (b).\n"
       "(i) Find $\\angle RPT$ and $\\angle PRT$.\n"
       "(ii) Prove that $\\triangle PRS \\sim \\triangle RTS$.",
       "(a) (i) $50^\\circ$  (ii) Yes  (b) (i) $\\angle RPT = 80^\\circ, \\angle PRT = 50^\\circ$  (ii) Proof: $\\triangle PRS \\sim \\triangle RTS$",
       figure=["fig_rev_42a.png", "fig_rev_42b.png"])
cb.add(K, N, 43, 173, "Rev Ex 9 Q43", "single_choice",
       "In the figure, $ABE$ and $ACD$ are straight lines. $AC = BC$, $BD = CD = DE$ and $AD = AE$. Find $\\angle BAC$.",
       "C",
       options=["A. $24^\\circ$", "B. $30^\\circ$", "C. $36^\\circ$", "D. $42^\\circ$"],
       figure="fig_rev_43.png")
cb.add(K, N, 44, 173, "Rev Ex 9 Q44", "single_choice",
       "In the figure, $AD // BC$, $AB = AD$, $BC = BD$ and $\\angle ABC = 68^\\circ$. Find $\\angle ADC$.",
       "B",
       options=["A. $102^\\circ$", "B. $107^\\circ$", "C. $112^\\circ$", "D. $146^\\circ$"],
       figure="fig_rev_44.png")
cb.add(K, N, 45, 173, "Rev Ex 9 Q45", "single_choice",
       "In the figure, $\\triangle BCD$ is an equilateral triangle. $AB = AC$ and $\\angle BAD = 16^\\circ$. Find $\\angle ACD$.",
       "B",
       options=["A. $8^\\circ$", "B. $14^\\circ$", "C. $16^\\circ$", "D. $74^\\circ$"],
       figure="fig_rev_45.png")
cb.add(K, N, 46, 173, "Rev Ex 9 Q46", "single_choice",
       "In the figure, $AB = AC = AD$, $\\angle BAD = 78^\\circ$ and $\\angle CBD = 23^\\circ$. Find $\\angle ACD$.",
       "C",
       options=["A. $46^\\circ$", "B. $51^\\circ$", "C. $67^\\circ$", "D. $74^\\circ$"],
       figure="fig_rev_46.png")
cb.add(K, N, 47, 173, "Rev Ex 9 Q47", "single_choice",
       "In the figure, $ABCDEFGH$ is a regular octagon. $\\triangle ABI$ and $\\triangle CDJ$ are equilateral triangles. Find $\\angle BIJ$.",
       "C",
       options=["A. $52.5^\\circ$", "B. $75^\\circ$", "C. $105^\\circ$", "D. $120^\\circ$"],
       figure="fig_rev_47.png")
cb.add(K, N, 48, 173, "Rev Ex 9 Q48", "single_choice",
       "Which of the following CANNOT be an interior angle of a regular polygon?",
       "A",
       options=["A. $167.5^\\circ$", "B. $171^\\circ$", "C. $172^\\circ$", "D. $172.5^\\circ$"])
cb.add(K, N, 49, 173, "Rev Ex 9 Q49", "single_choice",
       "A regular polygon has 15 sides. Find the difference between the sizes of an interior angle and an exterior angle.",
       "B",
       options=["A. $120^\\circ$", "B. $132^\\circ$", "C. $150^\\circ$", "D. $156^\\circ$"])
cb.add(K, N, 50, 173, "Rev Ex 9 Q50", "single_choice",
       "If each interior angle of a regular $n$-sided polygon is $\\frac{6}{5}$ times that of a regular decagon (10-sided polygon), then $n =$",
       "D",
       options=["A. $6$", "B. $12$", "C. $20$", "D. $50$"])
cb.add(K, N, 51, 173, "Rev Ex 9 Q51", "single_choice",
       "Which of the following statements about a regular 10-sided polygon are true?\n"
       "I. Each interior angle is $144^\\circ$.\n"
       "II. Each exterior angle is $36^\\circ$.\n"
       "III. The number of diagonals is 10.",
       "A",
       options=["A. I and II only", "B. I and III only", "C. II and III only", "D. I, II and III"])
cb.add(K, N, 52, 173, "Rev Ex 9 Q52", "single_choice",
       "The figure shows a heptagon $ABCDEFG$ and 7 of its diagonals. The sum of the 14 marked angles in the figure is",
       "B",
       options=["A. $180^\\circ$", "B. $360^\\circ$", "C. $540^\\circ$", "D. $720^\\circ$"],
       figure="fig_rev_52.png")
cb.add(K, N, 53, 174, "Rev Ex 9 Q53", "short_answer",
       "In the figure, $ABF$ is a triangle. $C$, $D$ and $E$ are points lying on $BF$ such that $BC = FE$, $AC = AE$ and $CD = ED$.\n"
       "(a) Prove that $\\triangle AEB \\cong \\triangle ACF$.\n"
       "(b) Suppose that $AD = 60\\text{ cm}$, $CE = 50\\text{ cm}$ and $EF = 119\\text{ cm}$.\n"
       "(i) Find $AE$.\n"
       "(ii) Is $\\triangle ABE$ a right-angled triangle? Explain your answer.",
       "(a) Proof: $\\triangle AEB \\cong \\triangle ACF$  (b) (i) $65\\text{ cm}$  (ii) Yes",
       figure="fig_rev_53.png")
cb.add(K, N, 54, 174, "Rev Ex 9 Q54", "short_answer",
       "In the figure, $AB // DC$. $E$ is a point lying on $AC$ such that $BC = CE$. Find $x$, $y$ and $z$.",
       "$x = 31^\\circ, y = 54^\\circ, z = 72^\\circ$", figure="fig_rev_54.png")
cb.add(K, N, 55, 174, "Rev Ex 9 Q55", "short_answer",
       "In the figure, $ABC$ is a triangle in which $\\angle BAC = 12^\\circ$ and $AB = AC$. $D$ and $F$ are points on $AB$. $E$ is a point on $AC$ such that $BC = CD = DE = EF$.\n"
       "(a) Find $\\angle CDE$.\n"
       "(b) Is $DF$ equal to $DC$? Explain your answer.\n"
       "(c) Find $\\angle DCF$.",
       "(a) $36^\\circ$  (b) Yes  (c) $42^\\circ$", figure="fig_rev_55.png")
cb.add(K, N, 56, 174, "Rev Ex 9 Q56", "short_answer",
       "In the figure, $AB = DE$ and $BC = EA$.\n"
       "(a) Find $w$.\n"
       "(b) Which two triangles are congruent?\n"
       "(c) Find $x$, $y$ and $z$.",
       "(a) $48^\\circ$  (b) $\\triangle ABC \\cong \\triangle DEA$  (c) $x = 42^\\circ, y = 17^\\circ, z = 31^\\circ$",
       figure="fig_rev_56.png")
cb.add(K, N, 57, 174, "Rev Ex 9 Q57", "single_choice",
       "Refer to HKDSE 2018 Paper 2 Q19 (question text redacted in source PDF copy due to publisher copyright).",
       "D",
       options=["A", "B", "C", "D"],
       correct=4)
cb.add(K, N, 58, 174, "Rev Ex 9 Q58", "single_choice",
       "If the sum of interior angles of a regular $n$-sided polygon is $5400^\\circ$, which of the following is true?",
       "C",
       options=["A. The value of $n$ is 28.",
                "B. The number of diagonals of the polygon is 32.",
                "C. Each exterior angle of the polygon is $11.25^\\circ$.",
                "D. Each interior angle of the polygon is $140^\\circ$."])

# ==================== 09.15 Investigation Task (1) ====================
N = "09.15 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 175, "Investigation Task 1", "short_answer",
       "Determine which method (translation or rotation) is used to form each of the figures to tessellate a plane.\n"
       "(a) Figure (a)\n"
       "(b) Figure (b)",
       "(a) Rotation  (b) Translation",
       figure=["fig_inv_1a.png", "fig_inv_1b.png"])

if __name__ == "__main__":
    cb.save("2B 第09章 Triangles and Polygons", update_manifest=False)
