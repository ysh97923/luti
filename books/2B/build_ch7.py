import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2B", "ch7", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "2B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Review Quiz (p004)
    ("fig_rq1a.png", 4, [728, 240, 932, 296]),
    ("fig_rq1b.png", 4, [732, 315, 922, 392]),
    # Exercise 7.0 (p005)
    ("fig_ex70_1.png", 5, [110, 192, 240, 282]),
    ("fig_ex70_2.png", 5, [388, 200, 560, 280]),
    ("fig_ex70_3.png", 5, [652, 198, 862, 280]),
    ("fig_ex70_4.png", 5, [132, 324, 298, 404]),
    ("fig_ex70_5.png", 5, [388, 326, 582, 402]),
    ("fig_ex70_6.png", 5, [658, 312, 876, 406]),
    ("fig_ex70_13.png", 5, [722, 616, 916, 700]),
    ("fig_ex70_14.png", 5, [726, 712, 916, 796]),
    ("fig_ex70_15.png", 5, [694, 814, 920, 914]),
    # Concept Check 1 (p009)
    ("fig_cc1_1.png", 9, [672, 110, 898, 200]),
    ("fig_cc1_2.png", 9, [680, 212, 882, 306]),
    # Classwork 7.1 (p009)
    ("fig_cw7_1.png", 9, [712, 552, 878, 678]),
    # Classwork 7.2 - 7.3 (p010)
    ("fig_cw7_2.png", 10, [732, 165, 906, 288]),
    ("fig_cw7_3.png", 10, [730, 560, 922, 668]),
    # Consolidation 1 (p011)
    ("fig_con1_1.png", 11, [110, 464, 336, 580]),
    ("fig_con1_2.png", 11, [408, 474, 788, 580]),
    ("fig_con1_3.png", 11, [702, 594, 918, 710]),
    ("fig_con1_4.png", 11, [718, 728, 920, 838]),
    # Exercise 7.1 (p012-p014)
    ("fig_ex71_1.png", 12, [730, 162, 944, 218]),
    ("fig_ex71_2.png", 12, [138, 290, 330, 392]),
    ("fig_ex71_3.png", 12, [420, 282, 694, 384]),
    ("fig_ex71_5.png", 12, [134, 604, 388, 690]),
    ("fig_ex71_6.png", 12, [552, 606, 760, 690]),
    ("fig_ex71_7.png", 12, [136, 732, 334, 824]),
    ("fig_ex71_8.png", 12, [548, 732, 850, 824]),
    ("fig_ex71_9.png", 13, [116, 90, 412, 190]),
    ("fig_ex71_10.png", 13, [518, 90, 846, 184]),
    ("fig_ex71_11.png", 13, [116, 250, 390, 350]),
    ("fig_ex71_12.png", 13, [516, 242, 740, 344]),
    ("fig_ex71_13.png", 13, [676, 354, 912, 464]),
    ("fig_ex71_14.png", 13, [696, 478, 912, 610]),
    ("fig_ex71_17.png", 13, [664, 706, 912, 804]),
    ("fig_ex71_18.png", 13, [742, 808, 922, 916]),
    ("fig_ex71_19.png", 14, [136, 134, 308, 224]),
    ("fig_ex71_20.png", 14, [548, 134, 766, 226]),
    ("fig_ex71_21.png", 14, [136, 296, 344, 392]),
    ("fig_ex71_22.png", 14, [548, 308, 760, 390]),
    ("fig_ex71_23.png", 14, [714, 398, 944, 496]),
    ("fig_ex71_24.png", 14, [752, 504, 938, 626]),
    ("fig_ex71_25.png", 14, [742, 636, 946, 744]),
    ("fig_ex71_26.png", 14, [722, 796, 946, 930]),
    # Concept Check 2 (p017)
    ("fig_cc2_1.png", 17, [118, 150, 588, 250]),
    ("fig_cc2_2.png", 17, [120, 292, 540, 378]),
    # Classwork 7.4 (p017)
    ("fig_cw7_4.png", 17, [706, 520, 892, 636]),
    # Classwork 7.5 (p018)
    ("fig_cw7_5.png", 18, [766, 166, 886, 280]),
    # Concept Check 3 (p019)
    ("fig_cc3_1.png", 19, [118, 736, 506, 822]),
    ("fig_cc3_2.png", 19, [120, 850, 626, 944]),
    # Classwork 7.6 - 7.7 (p020)
    ("fig_cw7_6.png", 20, [742, 152, 902, 306]),
    ("fig_cw7_7.png", 20, [732, 548, 920, 682]),
    # Concept Check 4 (p022)
    ("fig_cc4_1.png", 22, [148, 456, 608, 546]),
    ("fig_cc4_2.png", 22, [148, 586, 582, 682]),
    ("fig_cc4_3.png", 22, [144, 760, 566, 828]),
    # Classwork 7.8 - 7.9 (p023)
    ("fig_cw7_8.png", 23, [692, 152, 900, 300]),
    ("fig_cw7_9.png", 23, [704, 496, 896, 626]),
    # Consolidation 2 (p024)
    ("fig_con2_1.png", 24, [136, 466, 366, 554]),
    ("fig_con2_2.png", 24, [414, 466, 636, 566]),
    ("fig_con2_3.png", 24, [720, 576, 946, 654]),
    ("fig_con2_4.png", 24, [742, 662, 946, 738]),
    ("fig_con2_5.png", 24, [798, 750, 948, 864]),
    # Exercise 7.2 (p025-p027)
    ("fig_ex72_1.png", 25, [110, 168, 274, 276]),
    ("fig_ex72_2.png", 25, [522, 170, 770, 260]),
    ("fig_ex72_3.png", 25, [112, 294, 356, 386]),
    ("fig_ex72_4.png", 25, [524, 296, 720, 386]),
    ("fig_ex72_5.png", 25, [120, 456, 380, 538]),
    ("fig_ex72_6.png", 25, [524, 448, 772, 546]),
    ("fig_ex72_7.png", 25, [112, 576, 380, 676]),
    ("fig_ex72_8.png", 25, [526, 580, 682, 674]),
    ("fig_ex72_9.png", 25, [114, 706, 434, 804]),
    ("fig_ex72_10.png", 25, [528, 718, 838, 806]),
    ("fig_ex72_11.png", 26, [136, 102, 316, 198]),
    ("fig_ex72_12.png", 26, [558, 100, 822, 198]),
    ("fig_ex72_13.png", 26, [136, 232, 446, 318]),
    ("fig_ex72_14.png", 26, [550, 236, 844, 318]),
    ("fig_ex72_15.png", 26, [142, 360, 360, 444]),
    ("fig_ex72_16.png", 26, [556, 358, 862, 444]),
    ("fig_ex72_17.png", 26, [136, 480, 470, 566]),
    ("fig_ex72_18.png", 26, [552, 474, 776, 566]),
    ("fig_ex72_19.png", 26, [136, 678, 318, 750]),
    ("fig_ex72_20.png", 26, [550, 682, 720, 750]),
    ("fig_ex72_21.png", 26, [142, 812, 412, 910]),
    ("fig_ex72_22.png", 26, [554, 818, 718, 898]),
    ("fig_ex72_23.png", 27, [108, 88, 224, 186]),
    ("fig_ex72_24.png", 27, [522, 90, 756, 182]),
    ("fig_ex72_25.png", 27, [790, 214, 918, 356]),
    ("fig_ex72_26.png", 27, [694, 362, 918, 446]),
    ("fig_ex72_27.png", 27, [732, 464, 918, 590]),
    ("fig_ex72_28.png", 27, [756, 636, 922, 738]),
    # Classwork 7.10 (p028)
    ("fig_cw7_10.png", 28, [742, 588, 912, 686]),
    # Classwork 7.11 - 7.12 (p029)
    ("fig_cw7_11.png", 29, [714, 162, 882, 326]),
    ("fig_cw7_12.png", 29, [690, 616, 914, 686]),
    # Consolidation 3 (p030)
    ("fig_con3_1.png", 30, [718, 434, 944, 524]),
    ("fig_con3_2.png", 30, [822, 536, 944, 636]),
    ("fig_con3_3.png", 30, [746, 646, 946, 746]),
    ("fig_con3_4.png", 30, [708, 760, 948, 872]),
    # Exercise 7.3 (p031-p032)
    ("fig_ex73_1.png", 31, [670, 156, 918, 244]),
    ("fig_ex73_2.png", 31, [694, 254, 918, 376]),
    ("fig_ex73_3.png", 31, [760, 384, 920, 480]),
    ("fig_ex73_4.png", 31, [680, 492, 924, 572]),
    ("fig_ex73_5.png", 31, [758, 580, 922, 684]),
    ("fig_ex73_6.png", 31, [672, 692, 918, 782]),
    ("fig_ex73_7.png", 31, [778, 826, 922, 932]),
    ("fig_ex73_8.png", 32, [704, 66, 948, 172]),
    ("fig_ex73_9.png", 32, [742, 184, 948, 272]),
    ("fig_ex73_10.png", 32, [804, 290, 948, 404]),
    ("fig_ex73_11.png", 32, [776, 414, 948, 522]),
    ("fig_ex73_12.png", 32, [726, 534, 948, 632]),
    ("fig_ex73_13.png", 32, [802, 642, 948, 742]),
    ("fig_ex73_14.png", 32, [704, 796, 948, 898]),
    # Concept Check 5 (p034)
    ("fig_cc5_1.png", 34, [258, 130, 568, 222]),
    ("fig_cc5_2.png", 34, [152, 342, 468, 430]),
    # Classwork 7.13 (p034)
    ("fig_cw7_13.png", 34, [732, 618, 922, 698]),
    # Classwork 7.14 (p035)
    ("fig_cw7_14.png", 35, [704, 174, 896, 260]),
    # Concept Check 6 (p037)
    ("fig_cc6_1.png", 37, [118, 378, 386, 496]),
    ("fig_cc6_2.png", 37, [532, 378, 804, 496]),
    # Classwork 7.15 (p037)
    ("fig_cw7_15.png", 37, [704, 676, 892, 756]),
    # Classwork 7.17 (p038)
    ("fig_cw7_17.png", 38, [714, 548, 928, 626]),
    # Classwork 7.19 - 7.20 (p041)
    ("fig_cw7_19.png", 41, [716, 194, 882, 294]),
    ("fig_cw7_20.png", 41, [718, 558, 872, 688]),
    # Consolidation 4 (p042)
    ("fig_con4_1.png", 42, [720, 346, 938, 446]),
    ("fig_con4_2.png", 42, [700, 460, 944, 570]),
    ("fig_con4_3.png", 42, [752, 582, 948, 700]),
    ("fig_con4_4.png", 42, [746, 712, 938, 800]),
    # Exercise 7.4 (p043-p045)
    ("fig_ex74_2.png", 43, [108, 320, 434, 412]),
    ("fig_ex74_3.png", 43, [522, 316, 880, 412]),
    ("fig_ex74_4.png", 43, [110, 512, 374, 608]),
    ("fig_ex74_5.png", 43, [524, 516, 788, 606]),
    ("fig_ex74_6.png", 43, [116, 636, 374, 738]),
    ("fig_ex74_7.png", 43, [526, 632, 822, 736]),
    ("fig_ex74_8.png", 43, [110, 786, 308, 878]),
    ("fig_ex74_9.png", 43, [524, 788, 714, 878]),
    ("fig_ex74_10.png", 44, [690, 66, 954, 198]),
    ("fig_ex74_11.png", 44, [140, 260, 404, 342]),
    ("fig_ex74_12.png", 44, [558, 258, 882, 342]),
    ("fig_ex74_13.png", 44, [138, 406, 406, 490]),
    ("fig_ex74_14.png", 44, [558, 404, 810, 490]),
    ("fig_ex74_19.png", 44, [766, 766, 948, 898]),
    ("fig_ex74_20.png", 45, [704, 68, 916, 188]),
    ("fig_ex74_21.png", 45, [732, 200, 918, 322]),
    ("fig_ex74_22.png", 45, [656, 336, 922, 444]),
    ("fig_ex74_23.png", 45, [742, 472, 922, 608]),
    ("fig_ex74_24.png", 45, [732, 628, 918, 728]),
    ("fig_ex74_25.png", 45, [732, 740, 918, 922]),
    # Chapter Quiz (p046-p047)
    ("fig_cq4.png", 46, [134, 360, 624, 536]),
    ("fig_cq6.png", 46, [746, 626, 950, 738]),
    ("fig_cq7.png", 46, [728, 746, 948, 844]),
    ("fig_cq8.png", 47, [108, 136, 338, 226]),
    ("fig_cq9.png", 47, [494, 138, 750, 226]),
    ("fig_cq10.png", 47, [110, 290, 326, 384]),
    ("fig_cq11.png", 47, [496, 290, 804, 384]),
    ("fig_cq13.png", 47, [666, 480, 920, 594]),
    ("fig_cq14.png", 47, [656, 602, 924, 704]),
    ("fig_cq15.png", 47, [670, 718, 922, 826]),
    # Revision Exercise 7 (p048-p053)
    ("fig_rev7_1.png", 48, [136, 224, 344, 308]),
    ("fig_rev7_2.png", 48, [414, 222, 650, 306]),
    ("fig_rev7_3.png", 48, [688, 220, 902, 306]),
    ("fig_rev7_4.png", 48, [138, 356, 348, 444]),
    ("fig_rev7_5.png", 48, [414, 358, 632, 434]),
    ("fig_rev7_6.png", 48, [688, 364, 836, 458]),
    ("fig_rev7_7.png", 48, [138, 516, 356, 604]),
    ("fig_rev7_8.png", 48, [414, 510, 656, 604]),
    ("fig_rev7_9.png", 48, [688, 506, 892, 600]),
    ("fig_rev7_10.png", 48, [138, 658, 294, 750]),
    ("fig_rev7_11.png", 48, [414, 670, 610, 750]),
    ("fig_rev7_12.png", 48, [690, 668, 882, 746]),
    ("fig_rev7_13.png", 48, [714, 780, 938, 868]),
    ("fig_rev7_14.png", 49, [788, 68, 918, 186]),
    ("fig_rev7_15.png", 49, [110, 250, 356, 322]),
    ("fig_rev7_16.png", 49, [526, 256, 732, 322]),
    ("fig_rev7_17.png", 49, [766, 336, 924, 448]),
    ("fig_rev7_19.png", 49, [782, 562, 922, 680]),
    ("fig_rev7_20.png", 49, [674, 692, 922, 796]),
    ("fig_rev7_21.png", 49, [762, 814, 920, 912]),
    ("fig_rev7_22.png", 50, [758, 68, 944, 158]),
    ("fig_rev7_23.png", 50, [790, 174, 944, 274]),
    ("fig_rev7_24.png", 50, [784, 290, 948, 404]),
    ("fig_rev7_25.png", 50, [724, 418, 948, 548]),
    ("fig_rev7_26.png", 50, [718, 588, 948, 688]),
    ("fig_rev7_27.png", 50, [680, 698, 948, 796]),
    ("fig_rev7_28.png", 50, [802, 798, 946, 898]),
    ("fig_rev7_29.png", 51, [758, 68, 922, 172]),
    ("fig_rev7_30.png", 51, [676, 184, 920, 276]),
    ("fig_rev7_32.png", 51, [742, 434, 918, 550]),
    ("fig_rev7_33.png", 51, [702, 594, 916, 696]),
    ("fig_rev7_34.png", 51, [720, 712, 918, 798]),
    ("fig_rev7_35.png", 52, [304, 154, 510, 250]),
    ("fig_rev7_36.png", 52, [390, 304, 510, 406]),
    ("fig_rev7_37.png", 52, [242, 456, 376, 536]),
    ("fig_rev7_38.png", 52, [310, 648, 506, 730]),
    ("fig_rev7_41.png", 52, [726, 286, 950, 360]),
    ("fig_rev7_42.png", 52, [784, 416, 950, 510]),
    ("fig_rev7_43.png", 52, [794, 570, 946, 680]),
    ("fig_rev7_44.png", 52, [808, 728, 950, 800]),
    ("fig_rev7_47.png", 53, [744, 434, 920, 552]),
    ("fig_rev7_48.png", 53, [746, 580, 922, 686]),
    ("fig_rev7_49.png", 53, [712, 764, 918, 850]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch7"))

cb = ChapterBuilder(
    7,
    "07 Similar Triangles",
    "ch7",
    book_prefix="2B",
    book_name="教图 创新数学【教材 英文版】 2B",
    source_pdf=PDF_PATH,
)

# ==================== 07.01 Review Quiz (1 - 2) ====================
N = "07.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 4, "Review Quiz 1", "short_answer",
       "Find the unknowns in the following figures.\n(a) Find $x$ in $\\triangle ABC$.\n(b) $PQR$ is a straight line. Find $y$.",
       "(a) $108^\\circ$  (b) $62^\\circ$",
       figure=["fig_rq1a.png", "fig_rq1b.png"])
cb.add(K, N, 2, 4, "Review Quiz 2", "short_answer",
       "If $\\frac{x}{12} = \\frac{36}{48} = \\frac{39}{y}$, find the values of $x$ and $y$.",
       "$x = 9, y = 52$")

# ==================== 07.02 Exercise 7.0 (1 - 15) ====================
N = "07.02 Exercise 7.0"
K = "ex7_0"
cb.add(K, N, 1, 5, "Ex 7.0 Q1", "short_answer",
       "Find the unknown $x$ in the figure.", "$60^\\circ$", figure="fig_ex70_1.png")
cb.add(K, N, 2, 5, "Ex 7.0 Q2", "short_answer",
       "Find the unknown $x$ in the figure. $BAD$ is a straight line.", "$83^\\circ$", figure="fig_ex70_2.png")
cb.add(K, N, 3, 5, "Ex 7.0 Q3", "short_answer",
       "Find the unknown $x$ in the figure. $BCD$ and $CEF$ are straight lines.", "$75^\\circ$", figure="fig_ex70_3.png")
cb.add(K, N, 4, 5, "Ex 7.0 Q4", "short_answer",
       "Find the unknown $x$ in the figure. $ABC$ and $DBE$ are straight lines.", "$50^\\circ$", figure="fig_ex70_4.png")
cb.add(K, N, 5, 5, "Ex 7.0 Q5", "short_answer",
       "Find the unknown $x$ in the figure. $CEA$ and $CDB$ are straight lines.", "$102^\\circ$", figure="fig_ex70_5.png")
cb.add(K, N, 6, 5, "Ex 7.0 Q6", "short_answer",
       "Find the unknown $x$ in the figure. $ACE$ and $BCD$ are straight lines.", "$28^\\circ$", figure="fig_ex70_6.png")
cb.add(K, N, 7, 5, "Ex 7.0 Q7", "short_answer",
       "Find $x$: $\\frac{x}{4} = \\frac{5}{2}$.", "$10$")
cb.add(K, N, 8, 5, "Ex 7.0 Q8", "short_answer",
       "Find $x$: $\\frac{15}{2x} = \\frac{1}{4}$.", "$30$")
cb.add(K, N, 9, 5, "Ex 7.0 Q9", "short_answer",
       "Find $x$: $\\frac{8}{5} = \\frac{2x}{3}$.", "$2.4$")
cb.add(K, N, 10, 5, "Ex 7.0 Q10", "short_answer",
       "Find $x$: $\\frac{5}{3} = \\frac{7}{3x}$.", "$1.4$")
cb.add(K, N, 11, 5, "Ex 7.0 Q11", "short_answer",
       "Find $x$ and $y$: $\\frac{x}{35} = \\frac{y}{20} = \\frac{10}{25}$.", "$x = 14, y = 8$")
cb.add(K, N, 12, 5, "Ex 7.0 Q12", "short_answer",
       "Find $x$ and $y$: $\\frac{x}{24} = \\frac{20}{y} = \\frac{24}{18}$.", "$x = 32, y = 15$")
cb.add(K, N, 13, 5, "Ex 7.0 Q13", "short_answer",
       "In the figure, $ABC$ is a straight line.\n(a) Find $x$, $y$ and $z$.\n(b) Consider the interior angles of $\\triangle ADC$. Which angle is equal to $\\angle CBD$?",
       "(a) $x = 105^\\circ, y = 75^\\circ, z = 65^\\circ$  (b) $\\angle ADC$", figure="fig_ex70_13.png")
cb.add(K, N, 14, 5, "Ex 7.0 Q14", "short_answer",
       "In the figure, it is given that $\\frac{AB}{DE} = \\frac{BC}{EF} = \\frac{CA}{FD}$. Find $x$ and $y$.",
       "$x = 6, y = 8$", figure="fig_ex70_14.png")
cb.add(K, N, 15, 5, "Ex 7.0 Q15", "short_answer",
       "In the figure, $ADE$ and $ABC$ are straight lines. It is given that $\\frac{AB}{AE} = \\frac{BD}{EC} = \\frac{AD}{AC}$. Find $x$ and $y$.",
       "$x = 9, y = 7$", figure="fig_ex70_15.png")

# ==================== 07.03 Classwork (7.1 - 7.20) ====================
N = "07.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 9, "CW 7.1", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle XYZ$. Find $h$ and $k$.",
       "$h = 27, k = 48^\\circ$", figure="fig_cw7_1.png")
cb.add(K, N, 2, 10, "CW 7.2", "short_answer",
       "In the figure, $ABC$ and $BED$ are straight lines. If $\\triangle ABE \\sim \\triangle DBC$, find $x$.",
       "$64^\\circ$", figure="fig_cw7_2.png")
cb.add(K, N, 3, 10, "CW 7.3", "short_answer",
       "In the figure, $B$ and $C$ are points lying on $AE$ and $AD$ respectively such that $\\triangle ADE \\sim \\triangle ABC$. Find $CD$.",
       "$10$", figure="fig_cw7_3.png")
cb.add(K, N, 4, 17, "CW 7.4", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle FDE$.",
       "Proof", figure="fig_cw7_4.png")
cb.add(K, N, 5, 18, "CW 7.5", "short_answer",
       "In the figure, $D$ and $E$ are points lying on $AB$ and $BC$ respectively. Prove that $\\triangle ABC \\sim \\triangle EBD$.",
       "Proof", figure="fig_cw7_5.png")
cb.add(K, N, 6, 20, "CW 7.6", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle EDF$.",
       "Proof", figure="fig_cw7_6.png")
cb.add(K, N, 7, 20, "CW 7.7", "short_answer",
       "In the figure, $ADC$ is a straight line. Prove that $\\triangle ABC \\sim \\triangle DEA$.",
       "Proof", figure="fig_cw7_7.png")
cb.add(K, N, 8, 23, "CW 7.8", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle EAD$.",
       "Proof", figure="fig_cw7_8.png")
cb.add(K, N, 9, 23, "CW 7.9", "short_answer",
       "In the figure, $ABD$ and $CBE$ are straight lines. Prove that $\\triangle ABC \\sim \\triangle DBE$.",
       "Proof", figure="fig_cw7_9.png")
cb.add(K, N, 10, 28, "CW 7.10", "short_answer",
       "In the figure, $BCD$ and $BFE$ are straight lines. $CF // BA$ and $\\angle ABE = \\angle BED$.\n(a) Prove that $\\triangle BFC \\sim \\triangle BED$.\n(b) Find $y$.",
       "(a) Proof  (b) $7.5$", figure="fig_cw7_10.png")
cb.add(K, N, 11, 29, "CW 7.11", "short_answer",
       "In the figure, $ABC$, $BDF$ and $BEG$ are straight lines and $CA // ED$.\n(a) Prove that $\\triangle BDE \\sim \\triangle BFG$.\n(b) Prove that $CA // GF$.",
       "(a) Proof  (b) Proof", figure="fig_cw7_11.png")
cb.add(K, N, 12, 29, "CW 7.12", "short_answer",
       "In the figure, $BCD$ is a straight line. $AC \\perp CE$, $AB \\perp BD$ and $\\angle ACB = \\angle CED$.\n(a) Prove that $\\triangle ABC \\sim \\triangle CDE$.\n(b) Find the area of $\\triangle ABC$.",
       "(a) Proof  (b) $60\\text{ cm}^2$", figure="fig_cw7_12.png")
cb.add(K, N, 13, 34, "CW 7.13", "short_answer",
       "In the figure, $ABCD \\sim PQRS$. Find $x$ and $y$.",
       "$x = 120^\\circ, y = 10$", figure="fig_cw7_13.png")
cb.add(K, N, 14, 35, "CW 7.14", "short_answer",
       "In the figure, $AFE$ and $ABC$ are straight lines. It is given that $ACDE \\sim ABGF$.\n(a) Find $x$.\n(b) If $CA // GF$, prove that $CA // DE$.",
       "(a) $8$  (b) Proof", figure="fig_cw7_14.png")
cb.add(K, N, 15, 37, "CW 7.15", "short_answer",
       "In the figure, $ABCD \\sim PQRS$. If $AD : PS = 5 : 4$ and the area of $ABCD$ is $125\\text{ cm}^2$, find the area of $PQRS$.",
       "$80\\text{ cm}^2$", figure="fig_cw7_15.png")
cb.add(K, N, 16, 38, "CW 7.16", "short_answer",
       "The areas of two similar plane figures are $140\\text{ cm}^2$ and $315\\text{ cm}^2$. If the length of a side of the smaller figure is $8\\text{ cm}$, find the length of the corresponding side of the larger figure.",
       "$12\\text{ cm}$")
cb.add(K, N, 17, 38, "CW 7.17", "short_answer",
       "In the figure, $B$ and $E$ are points lying on $AC$ and $AD$ respectively such that $AB : BC = 3 : 2$. It is given that the area of $BCDE$ is $112\\text{ cm}^2$. Find the area of $\\triangle ABE$.",
       "$63\\text{ cm}^2$", figure="fig_cw7_17.png")
cb.add(K, N, 18, 39, "CW 7.18", "short_answer",
       "The scale of a map is $1 : 400$. If the actual area of a shopping mall is $1200\\text{ m}^2$, find the area of the shopping mall on the map in $\\text{cm}^2$.",
       "$75\\text{ cm}^2$")
cb.add(K, N, 19, 41, "CW 7.19", "short_answer",
       "In the figure, $ABE$ and $ADG$ are straight lines. $CD // FG$ and $BC // EF$. Ben claims that $ABCD \\sim AEFG$. Do you agree? Explain your answer.",
       "No", figure="fig_cw7_19.png")
cb.add(K, N, 20, 41, "CW 7.20", "short_answer",
       "In the figure, $ABCD$ and $PQRS$ are parallelograms. $E$ is a point lying on $BC$ such that $AE \\perp BC$.\n(a) Find the area of parallelogram $ABCD$.\n(b) If the area of parallelogram $PQRS$ is $144\\text{ cm}^2$, is $ABCD$ similar to $PQRS$? Explain your answer.",
       "(a) $216\\text{ cm}^2$  (b) No", figure="fig_cw7_20.png")

# ==================== 07.04 Concept Check (1 - 14) ====================
N = "07.04 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 9, "CC1 #1", "short_answer",
       "In the figure, the two triangles are similar.\n(a) Write down the corresponding vertices of $A$, $B$ and $C$.\n(b) Write down the corresponding side of $AC$.",
       "(a) $A \\leftrightarrow Q, B \\leftrightarrow R, C \\leftrightarrow P$  (b) $QP$", figure="fig_cc1_1.png")
cb.add(K, N, 2, 9, "CC1 #2", "short_answer",
       "In the figure, the two triangles are similar.\n(a) Write down the pair of similar triangles using the symbol '$\\sim$'.\n(b) Write down the corresponding sides of: (i) $PQ$, (ii) $YZ$.",
       "(a) $\\triangle PQR \\sim \\triangle YXZ$  (b) (i) $YX$, (ii) $PR$", figure="fig_cc1_2.png")
cb.add(K, N, 3, 9, "CC1 #3", "short_answer",
       "It is given that $\\triangle DEF \\sim \\triangle OPQ$.\n(a) Write down the corresponding angles of: (i) $\\angle F$, (ii) $\\angle POQ$.\n(b) Write down the corresponding sides of: (i) $DF$, (ii) $QP$.",
       "(a) (i) $\\angle Q$, (ii) $\\angle EDF$  (b) (i) $OQ$, (ii) $FE$")
cb.add(K, N, 4, 17, "CC2 #1", "short_answer",
       "In the figure, name a pair of similar triangles and give the reason.",
       "$\\triangle ABC \\sim \\triangle JHI$ (AAA)", figure="fig_cc2_1.png")
cb.add(K, N, 5, 17, "CC2 #2", "short_answer",
       "In the figure, name a pair of similar triangles and give the reason.",
       "$\\triangle PQR \\sim \\triangle YZX$ (AAA)", figure="fig_cc2_2.png")
cb.add(K, N, 6, 19, "CC3 #1", "short_answer",
       "In the figure, name a pair of similar triangles and give the reason.",
       "$\\triangle ABC \\sim \\triangle XYZ$ (3 sides proportional)", figure="fig_cc3_1.png")
cb.add(K, N, 7, 19, "CC3 #2", "short_answer",
       "In the figure, name a pair of similar triangles and give the reason.",
       "$\\triangle DEF \\sim \\triangle IHJ$ (3 sides proportional)", figure="fig_cc3_2.png")
cb.add(K, N, 8, 22, "CC4 #1", "short_answer",
       "In the figure, name a pair of similar triangles and give the reason.",
       "$\\triangle ABC \\sim \\triangle RQP$ (ratio of 2 sides, inc. $\\angle$)", figure="fig_cc4_1.png")
cb.add(K, N, 9, 22, "CC4 #2", "short_answer",
       "In the figure, name a pair of similar triangles and give the reason.",
       "$\\triangle DEF \\sim \\triangle HIG$ (ratio of 2 sides, inc. $\\angle$)", figure="fig_cc4_2.png")
cb.add(K, N, 10, 22, "CC4 #3", "short_answer",
       "According to the figure, determine whether each of the following is true or false.\n(a) $\\triangle ABC \\cong \\triangle PQR$ (3 sides proportional)\n(b) $\\triangle ABC \\cong \\triangle PQR$ (ratio of 2 sides, inc. $\\angle$)\n(c) $\\triangle ABC \\sim \\triangle PQR$ (SSS)\n(d) $\\triangle ABC \\sim \\triangle PQR$ (ratio of 2 sides, inc. $\\angle$)",
       "(a) False  (b) False  (c) False  (d) True", figure="fig_cc4_3.png")
cb.add(K, N, 11, 34, "CC5 #1", "short_answer",
       "In the figure, it is given that $PQRST \\sim HDEFG$.\n(a) Write down the corresponding angles of: (i) $\\angle Q$, (ii) $\\angle F$, (iii) $\\angle PTS$.\n(b) Write down the corresponding sides of: (i) $PT$, (ii) $SR$, (iii) $DE$.",
       "(a) (i) $\\angle D$, (ii) $\\angle S$, (iii) $\\angle HGF$  (b) (i) $HG$, (ii) $FE$, (iii) $QR$", figure="fig_cc5_1.png")
cb.add(K, N, 12, 34, "CC5 #2", "short_answer",
       "It is given that the two quadrilaterals in the figure are similar. Fill in the blanks.\n(a) $\\angle P = \\angle \\_\\_$, $\\angle Q = \\angle \\_\\_$, $\\angle R = \\angle \\_\\_$, $\\angle S = \\angle \\_\\_$\n(b) $PQRS \\sim \\_\\_\\_\\_$",
       "(a) $B, A, D, C$  (b) $BADC$", figure="fig_cc5_2.png")
cb.add(K, N, 13, 37, "CC6 #1", "short_answer",
       "In the pair of similar plane figures, $l_1 = 7\\text{ cm}$ and $l_2 = 9\\text{ cm}$ are their corresponding sides, $A_1$ and $A_2$ are their areas. Find $A_1 : A_2$.",
       "$49 : 81$", figure="fig_cc6_1.png")
cb.add(K, N, 14, 37, "CC6 #2", "short_answer",
       "In the pair of similar plane figures, $l_1 = 25\\text{ cm}$ and $l_2 = 15\\text{ cm}$ are their corresponding sides, $A_1$ and $A_2$ are their areas. Find $A_1 : A_2$.",
       "$25 : 9$", figure="fig_cc6_2.png")

# ==================== 07.05 Consolidation (1 - 17) ====================
N = "07.05 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 11, "Con1 #1", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle FED$. Find the unknowns $x$ and $y$.",
       "$x = 35^\\circ, y = 46^\\circ$", figure="fig_con1_1.png")
cb.add(K, N, 2, 11, "Con1 #2", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle RPQ$. Find the unknowns $x$ and $y$.",
       "$x = 9, y = 8$", figure="fig_con1_2.png")
cb.add(K, N, 3, 11, "Con1 #3", "short_answer",
       "In the figure, $ABC$ and $DBE$ are straight lines. It is given that $\\triangle BAE \\sim \\triangle BCD$.\n(a) Find $x$.\n(b) Is $AE$ parallel to $DC$? Explain your answer.",
       "(a) $65^\\circ$  (b) Yes", figure="fig_con1_3.png")
cb.add(K, N, 4, 11, "Con1 #4", "short_answer",
       "In the figure, $ABC$ is a straight line. $DA \\perp AC$. It is given that $\\triangle DAB \\sim \\triangle CAD$.\n(a) Find $BC$.\n(b) Find $CD$.",
       "(a) $14\\text{ cm}$  (b) $40\\text{ cm}$", figure="fig_con1_4.png")
cb.add(K, N, 5, 24, "Con2 #1", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle DEF$.",
       "Proof", figure="fig_con2_1.png")
cb.add(K, N, 6, 24, "Con2 #2", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle DEF$.",
       "Proof", figure="fig_con2_2.png")
cb.add(K, N, 7, 24, "Con2 #3", "short_answer",
       "In the figure, $C$ is a point lying on $BD$ such that $AB : BC : CD = 6 : 4 : 5$.\n(a) Prove that $\\triangle ABC \\sim \\triangle DBA$.\n(b) If $\\angle BAC = x$ and $\\angle ABC = y$, express $\\angle DAC$ in terms of $x$ and $y$.",
       "(a) Proof  (b) $180^\\circ - 2x - y$", figure="fig_con2_3.png")
cb.add(K, N, 8, 24, "Con2 #4", "short_answer",
       "In the figure, $AEB$ and $BDC$ are straight lines. It is given that $BD : DC = 1 : 2$.\n(a) Find $DC$.\n(b) Prove that $\\triangle BED \\sim \\triangle BCA$.",
       "(a) $8$  (b) Proof", figure="fig_con2_4.png")
cb.add(K, N, 9, 24, "Con2 #5", "short_answer",
       "In the figure, $ABC$ is a straight line. $AD // BE$, $BD // CE$, $\\angle DBA = \\angle EBC$ and $\\angle DBE = 40^\\circ$.\n(a) Find $\\angle ADB$ and $\\angle CEB$.\n(b) (i) Prove that $\\triangle ADB \\sim \\triangle CEB$. (ii) Mary claims that $\\triangle ADB \\sim \\triangle BEC$. Do you agree? Explain your answer.",
       "(a) $\\angle ADB = 40^\\circ, \\angle CEB = 40^\\circ$  (b) (i) Proof  (ii) Yes", figure="fig_con2_5.png")
cb.add(K, N, 10, 30, "Con3 #1", "short_answer",
       "Refer to the figure.\n(a) Prove that $\\triangle ABD \\sim \\triangle BCD$.\n(b) If $\\angle DAB = x$ and $\\angle ABD = y$, express $\\angle ADC$ in terms of $x$ and $y$.",
       "(a) Proof  (b) $2x + 2y$", figure="fig_con3_1.png")
cb.add(K, N, 11, 30, "Con3 #2", "short_answer",
       "In the figure, $B$ and $C$ are points lying on $AD$ and $AE$ respectively such that $BC // DE$.\n(a) Prove that $\\triangle ABC \\sim \\triangle ADE$.\n(b) If $AB : BD = 5 : 3$, find $DE : BC$.",
       "(a) Proof  (b) $8 : 5$", figure="fig_con3_2.png")
cb.add(K, N, 12, 30, "Con3 #3", "short_answer",
       "In the figure, $D$ is the mid-point of $AE$. $B$ is a point lying on $AC$ such that $\\angle ABD = \\angle AEC$.\n(a) Prove that $\\triangle ABD \\sim \\triangle AEC$.\n(b) Prove that $AD^2 = \\frac{AB \\times AC}{2}$.",
       "(a) Proof  (b) Proof", figure="fig_con3_3.png")
cb.add(K, N, 13, 30, "Con3 #4", "short_answer",
       "Refer to the Open Problem (p. 7.2). Denote the heights of the building and Mike by $AB$ and $DE$ respectively, the lengths of the shadows of the building and Mike by $BC$ and $EF$ respectively. Suppose that the Sun's rays are parallel.\n(a) Prove that $\\triangle ABC \\sim \\triangle DEF$.\n(b) If the lengths of the shadows of the building and Mike are $8\\text{ m}$ and $0.4\\text{ m}$ respectively, and the height of Mike is $1.8\\text{ m}$, find the height of the building.",
       "(a) Proof  (b) $36\\text{ m}$", figure="fig_con3_4.png")
cb.add(K, N, 14, 42, "Con4 #1", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle EAC \\sim \\triangle DEC$. $A_1$, $A_2$ and $A_3$ are their areas, $l_1$, $l_2$ and $l_3$ are their corresponding sides. Given that $A_1 : A_2 : A_3 = 256 : 400 : 625$, find $l_1 : l_2 : l_3$.",
       "$16 : 20 : 25$", figure="fig_con4_1.png")
cb.add(K, N, 15, 42, "Con4 #2", "short_answer",
       "In the figure, $ABCDE \\sim PQRST$.\n(a) If the perimeter of $ABCDE$ is $75\\text{ cm}$, find the perimeter of $PQRST$.\n(b) If the area of $PQRST$ is $200\\text{ cm}^2$, find the area of $ABCDE$.",
       "(a) $60\\text{ cm}$  (b) $312.5\\text{ cm}^2$", figure="fig_con4_2.png")
cb.add(K, N, 16, 42, "Con4 #3", "short_answer",
       "In the figure, $DEF$ and $ABC$ are straight lines. It is given that $FACD \\sim FEBA$.\n(a) Find $x$.\n(b) Find the ratio of the area of $FEBA$ to the area of $BCDE$.",
       "(a) $6$  (b) $4 : 5$", figure="fig_con4_3.png")
cb.add(K, N, 17, 42, "Con4 #4", "short_answer",
       "In the figure, the shape is formed by 4 semicircles. It is given that the ratio of the diameters of the semicircles is $1 : 1 : 2 : 5$. If the area of the smallest semicircle is $6\\text{ cm}^2$, find the area of the shaded region.",
       "$114\\text{ cm}^2$", figure="fig_con4_4.png")

# ==================== 07.06 Exercise 7.1 (1 - 26) ====================
N = "07.06 Exercise 7.1"
K = "ex7_1"
cb.add(K, N, 1, 12, "Ex 7.1 Q1", "short_answer",
       "In the figure, the two triangles are similar.\n(a) Write down the corresponding vertices of $A$, $B$ and $C$.\n(b) Write down the pair of similar triangles using the symbol '$\\sim$'.",
       "(a) $A \\leftrightarrow K, B \\leftrightarrow H, C \\leftrightarrow G$  (b) $\\triangle ABC \\sim \\triangle KHG$", figure="fig_ex71_1.png")
cb.add(K, N, 2, 12, "Ex 7.1 Q2", "short_answer",
       "In the figure, write down the pair of similar triangles using the symbol '$\\sim$'.",
       "$\\triangle ABC \\sim \\triangle DEF$", figure="fig_ex71_2.png")
cb.add(K, N, 3, 12, "Ex 7.1 Q3", "short_answer",
       "In the figure, write down the pair of similar triangles using the symbol '$\\sim$'.",
       "$\\triangle PQR \\sim \\triangle NOM$", figure="fig_ex71_3.png")
cb.add(K, N, 4, 12, "Ex 7.1 Q4", "short_answer",
       "It is given that $\\triangle PQR \\sim \\triangle GFE$.\n(a) Write down the corresponding angles of: (i) $\\angle P$, (ii) $\\angle GEF$.\n(b) Write down the corresponding sides of: (i) $QR$, (ii) $GF$.",
       "(a) (i) $\\angle G$, (ii) $\\angle PRQ$  (b) (i) $FE$, (ii) $PQ$")
cb.add(K, N, 5, 12, "Ex 7.1 Q5", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle DEF$. Find the unknowns $x$ and $y$.",
       "$x = 74^\\circ, y = 67^\\circ$", figure="fig_ex71_5.png")
cb.add(K, N, 6, 12, "Ex 7.1 Q6", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle PRQ$. Find the unknowns $x$ and $y$.",
       "$x = 54^\\circ, y = 48^\\circ$", figure="fig_ex71_6.png")
cb.add(K, N, 7, 12, "Ex 7.1 Q7", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle DEF$. Find the unknowns $x$, $y$ and $z$.",
       "$x = 77^\\circ, y = 55^\\circ, z = 48^\\circ$", figure="fig_ex71_7.png")
cb.add(K, N, 8, 12, "Ex 7.1 Q8", "short_answer",
       "In the figure, $\\triangle PQR \\sim \\triangle DEF$. Find the unknowns $x$ and $y$.",
       "$x = 15, y = 18$", figure="fig_ex71_8.png")
cb.add(K, N, 9, 13, "Ex 7.1 Q9", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle RPQ$. Find the unknowns $x$ and $y$.",
       "$x = 12, y = 36$", figure="fig_ex71_9.png")
cb.add(K, N, 10, 13, "Ex 7.1 Q10", "short_answer",
       "In the figure, $\\triangle PRQ \\sim \\triangle OMN$. Find the unknowns $x$ and $y$.",
       "$x = 12, y = 16$", figure="fig_ex71_10.png")
cb.add(K, N, 11, 13, "Ex 7.1 Q11", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle RPQ$. Find the unknowns $x$ and $y$.",
       "$x = 10, y = 118^\\circ$", figure="fig_ex71_11.png")
cb.add(K, N, 12, 13, "Ex 7.1 Q12", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle CDE$. Find the unknowns $x$ and $y$.",
       "$x = 25, y = 38^\\circ$", figure="fig_ex71_12.png")
cb.add(K, N, 13, 13, "Ex 7.1 Q13", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle RPQ$ and $\\angle B = \\angle C$.\n(a) Find $\\angle A$.\n(b) Find $\\angle P$, $\\angle Q$ and $\\angle R$.",
       "(a) $50^\\circ$  (b) $\\angle P = 65^\\circ, \\angle Q = 65^\\circ, \\angle R = 50^\\circ$", figure="fig_ex71_13.png")
cb.add(K, N, 14, 13, "Ex 7.1 Q14", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle DEF$.\n(a) Find $DF$ and $EF$.\n(b) Find the perimeter of $\\triangle DEF$.\n(c) Find the ratio of the perimeter of $\\triangle ABC$ to the perimeter of $\\triangle DEF$.",
       "(a) $DF = 13.5\\text{ cm}, EF = 12\\text{ cm}$  (b) $34.5\\text{ cm}$  (c) $2 : 3$", figure="fig_ex71_14.png")
cb.add(K, N, 15, 13, "Ex 7.1 Q15", "short_answer",
       "It is given that $\\triangle ABC \\sim \\triangle DEF$. $\\angle BAC = 38^\\circ$ and $\\angle DFE = 95^\\circ$. Find $\\angle ABC$.",
       "$47^\\circ$")
cb.add(K, N, 16, 13, "Ex 7.1 Q16", "short_answer",
       "It is given that $\\triangle ABC \\sim \\triangle XYZ$. $AC = 18\\text{ cm}$, $BC = 16\\text{ cm}$, $XZ = 9\\text{ cm}$ and $XY = 7\\text{ cm}$. Find $AB$ and $YZ$.",
       "$AB = 14\\text{ cm}, YZ = 8\\text{ cm}$")
cb.add(K, N, 17, 13, "Ex 7.1 Q17", "short_answer",
       "In the figure, $\\triangle ABC$ and $\\triangle YZX$ are right-angled triangles and similar.\n(a) Find $YZ$ and $ZX$.\n(b) Find the area of $\\triangle YZX$.\n(c) Find the ratio of the area of $\\triangle ABC$ to the area of $\\triangle YZX$.",
       "(a) $YZ = 12\\text{ cm}, ZX = 5\\text{ cm}$  (b) $30\\text{ cm}^2$  (c) $4 : 1$", figure="fig_ex71_17.png")
cb.add(K, N, 18, 13, "Ex 7.1 Q18", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle XYZ$.\n(a) Find $x$.\n(b) Find $AC : XZ$.",
       "(a) $12^\\circ$  (b) $1 : 3$", figure="fig_ex71_18.png")
cb.add(K, N, 19, 14, "Ex 7.1 Q19", "short_answer",
       "In the figure, $ADC$ is a straight line and $\\triangle ABC \\sim \\triangle EDA$. Find the unknowns $x$ and $y$.",
       "$x = 59^\\circ, y = 79^\\circ$", figure="fig_ex71_19.png")
cb.add(K, N, 20, 14, "Ex 7.1 Q20", "short_answer",
       "In the figure, $BCD$ is a straight line and $\\triangle ABC \\sim \\triangle DAC$. Find the unknowns $x$ and $y$.",
       "$x = 58^\\circ, y = 32^\\circ$", figure="fig_ex71_20.png")
cb.add(K, N, 21, 14, "Ex 7.1 Q21", "short_answer",
       "In the figure, $ABD$ and $ACE$ are straight lines and $\\triangle ABC \\sim \\triangle ADE$. Find the unknowns $x$ and $y$.",
       "$x = 2.5, y = 3.6$", figure="fig_ex71_21.png")
cb.add(K, N, 22, 14, "Ex 7.1 Q22", "short_answer",
       "In the figure, $ADC$ is a straight line and $\\triangle ABD \\sim \\triangle ACB$. Find the unknown $x$.",
       "$15$", figure="fig_ex71_22.png")
cb.add(K, N, 23, 14, "Ex 7.1 Q23", "short_answer",
       "In the figure, $PTS$ and $PQR$ are straight lines. If $\\triangle PSR \\sim \\triangle PQT$, find $\\angle RQT$.",
       "$82^\\circ$", figure="fig_ex71_23.png")
cb.add(K, N, 24, 14, "Ex 7.1 Q24", "short_answer",
       "In the figure, $ABC$ is a straight line. $\\triangle CDA \\sim \\triangle DAB$ and $CA = CD$.\n(a) Find $AB$ and $BC$.\n(b) If $\\angle DAB = 68^\\circ$, find $\\angle CDB$.",
       "(a) $AB = 18, BC = 14$  (b) $24^\\circ$", figure="fig_ex71_24.png")
cb.add(K, N, 25, 14, "Ex 7.1 Q25", "short_answer",
       "In the figure, $ABC$ and $ADE$ are straight lines. $\\triangle ABD \\sim \\triangle ACE$.\n(a) Find $AD : DE$.\n(b) Is $DB$ parallel to $EC$? Explain your answer.",
       "(a) $3 : 2$  (b) Yes", figure="fig_ex71_25.png")
cb.add(K, N, 26, 14, "Ex 7.1 Q26", "short_answer",
       "In the figure, $BCD$ is a straight line. $E$ is a point lying on $AC$ such that $AE = EC = 6\\text{ cm}$. $AD = 15\\text{ cm}$ and $\\triangle BCE \\sim \\triangle ACD$.\n(a) Find $\\angle ACD$.\n(b) Find $BE$.\n(c) Find the area of $\\triangle ABC$.",
       "(a) $90^\\circ$  (b) $10\\text{ cm}$  (c) $48\\text{ cm}^2$", figure="fig_ex71_26.png")

# ==================== 07.07 Exercise 7.2 (1 - 28) ====================
N = "07.07 Exercise 7.2"
K = "ex7_2"
cb.add(K, N, 1, 25, "Ex 7.2 Q1", "short_answer",
       "Name the pair of similar triangles in the figure and give the reason.",
       "$\\triangle DEF \\sim \\triangle ABC$ (AAA)", figure="fig_ex72_1.png")
cb.add(K, N, 2, 25, "Ex 7.2 Q2", "short_answer",
       "Name the pair of similar triangles in the figure and give the reason.",
       "$\\triangle GHI \\sim \\triangle KJL$ (ratio of 2 sides, inc. $\\angle$)", figure="fig_ex72_2.png")
cb.add(K, N, 3, 25, "Ex 7.2 Q3", "short_answer",
       "Name the pair of similar triangles in the figure and give the reason.",
       "$\\triangle MLN \\sim \\triangle OPQ$ (3 sides proportional)", figure="fig_ex72_3.png")
cb.add(K, N, 4, 25, "Ex 7.2 Q4", "short_answer",
       "Name the pair of similar triangles in the figure and give the reason.",
       "$\\triangle ABC \\sim \\triangle DEF$ (AAA)", figure="fig_ex72_4.png")
cb.add(K, N, 5, 25, "Ex 7.2 Q5", "short_answer",
       "Determine whether the triangles must be similar or not. If they must be, name the pair of similar triangles and give the reason.",
       "$\\triangle ABC \\sim \\triangle XYZ$ (ratio of 2 sides, inc. $\\angle$)", figure="fig_ex72_5.png")
cb.add(K, N, 6, 25, "Ex 7.2 Q6", "short_answer",
       "Determine whether the triangles must be similar or not. If they must be, name the pair of similar triangles and give the reason.",
       "No", figure="fig_ex72_6.png")
cb.add(K, N, 7, 25, "Ex 7.2 Q7", "short_answer",
       "Determine whether the triangles must be similar or not. If they must be, name the pair of similar triangles and give the reason.",
       "$\\triangle ABC \\sim \\triangle XZY$ (3 sides proportional)", figure="fig_ex72_7.png")
cb.add(K, N, 8, 25, "Ex 7.2 Q8", "short_answer",
       "$CAE$ and $BCD$ are straight lines. Determine whether the triangles must be similar or not. If they must be, name the pair of similar triangles and give the reason.",
       "$\\triangle ABC \\sim \\triangle EDC$ (ratio of 2 sides, inc. $\\angle$) or $\\triangle ABC \\sim \\triangle DEC$ (ratio of 2 sides, inc. $\\angle$)", figure="fig_ex72_8.png")
cb.add(K, N, 9, 25, "Ex 7.2 Q9", "short_answer",
       "Name a pair of similar triangles in the figure and give the reason.",
       "$\\triangle ABC \\sim \\triangle FDE$ (AAA)", figure="fig_ex72_9.png")
cb.add(K, N, 10, 25, "Ex 7.2 Q10", "short_answer",
       "Name a pair of similar triangles in the figure and give the reason.",
       "$\\triangle PQR \\sim \\triangle UTV$ (3 sides proportional)", figure="fig_ex72_10.png")
cb.add(K, N, 11, 26, "Ex 7.2 Q11", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle DFE$.", "Proof", figure="fig_ex72_11.png")
cb.add(K, N, 12, 26, "Ex 7.2 Q12", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle FED$.", "Proof", figure="fig_ex72_12.png")
cb.add(K, N, 13, 26, "Ex 7.2 Q13", "short_answer",
       "In the figure, prove that $\\triangle PQR \\sim \\triangle YXZ$.", "Proof", figure="fig_ex72_13.png")
cb.add(K, N, 14, 26, "Ex 7.2 Q14", "short_answer",
       "In the figure, prove that $\\triangle MNO \\sim \\triangle GEF$.", "Proof", figure="fig_ex72_14.png")
cb.add(K, N, 15, 26, "Ex 7.2 Q15", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle RPQ$.", "Proof", figure="fig_ex72_15.png")
cb.add(K, N, 16, 26, "Ex 7.2 Q16", "short_answer",
       "In the figure, prove that $\\triangle PQR \\sim \\triangle ZXY$.", "Proof", figure="fig_ex72_16.png")
cb.add(K, N, 17, 26, "Ex 7.2 Q17", "short_answer",
       "In the figure, prove that $\\triangle GHK \\sim \\triangle BAC$.", "Proof", figure="fig_ex72_17.png")
cb.add(K, N, 18, 26, "Ex 7.2 Q18", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle KGH$.", "Proof", figure="fig_ex72_18.png")
cb.add(K, N, 19, 26, "Ex 7.2 Q19", "short_answer",
       "$BDC$ is a straight line. Prove that $\\triangle ABC \\sim \\triangle DBA$.", "Proof", figure="fig_ex72_19.png")
cb.add(K, N, 20, 26, "Ex 7.2 Q20", "short_answer",
       "$AED$ and $BEC$ are straight lines. Prove that $\\triangle ABE \\sim \\triangle DCE$.", "Proof", figure="fig_ex72_20.png")
cb.add(K, N, 21, 26, "Ex 7.2 Q21", "short_answer",
       "In the figure, prove that $\\triangle CAB \\sim \\triangle CDA$.", "Proof", figure="fig_ex72_21.png")
cb.add(K, N, 22, 26, "Ex 7.2 Q22", "short_answer",
       "$ADC$ is a straight line. Prove that $\\triangle ABC \\sim \\triangle EAD$.", "Proof", figure="fig_ex72_22.png")
cb.add(K, N, 23, 27, "Ex 7.2 Q23", "short_answer",
       "$BAE$ and $CAD$ are straight lines. Prove that $\\triangle ABC \\sim \\triangle ADE$.", "Proof", figure="fig_ex72_23.png")
cb.add(K, N, 24, 27, "Ex 7.2 Q24", "short_answer",
       "$ABD$ and $ACE$ are straight lines. Prove that $\\triangle ABC \\sim \\triangle ADE$.", "Proof", figure="fig_ex72_24.png")
cb.add(K, N, 25, 27, "Ex 7.2 Q25", "short_answer",
       "In the figure, $ADC$ is a straight line.\n(a) Find $\\angle CAB$.\n(b) Hence, prove that $\\triangle ABC \\sim \\triangle BDC$.",
       "(a) $48^\\circ$  (b) Proof", figure="fig_ex72_25.png")
cb.add(K, N, 26, 27, "Ex 7.2 Q26", "short_answer",
       "In the figure, $ABD$ and $ACE$ are straight lines.\n(a) Prove that $\\triangle ABC \\sim \\triangle AED$.\n(b) If $DE = 7$, find $BC$.",
       "(a) Proof  (b) $3.5$", figure="fig_ex72_26.png")
cb.add(K, N, 27, 27, "Ex 7.2 Q27", "short_answer",
       "In the figure, $ACD$ is a straight line. $AB // ED$ and $AB \\perp BC$.\n(a) Prove that $\\triangle ABC \\sim \\triangle DEA$.\n(b) Find $BC$ and $EA$.",
       "(a) Proof  (b) $BC = 6, EA = 9$", figure="fig_ex72_27.png")
cb.add(K, N, 28, 27, "Ex 7.2 Q28", "short_answer",
       "In the figure, $AEB$, $AFD$, $BDC$ and $CFE$ are straight lines. $AD \\perp BC$ and $AB \\perp CE$.\n(a) Write down all triangles in the figure that are similar to $\\triangle AEF$.\n(b) Prove that each triangle in (a) is similar to $\\triangle AEF$.",
       "(a) $\\triangle CDF, \\triangle ADB, \\triangle CEB$  (b) Proof", figure="fig_ex72_28.png")

# ==================== 07.08 Exercise 7.3 (1 - 14) ====================
N = "07.08 Exercise 7.3"
K = "ex7_3"
cb.add(K, N, 1, 31, "Ex 7.3 Q1", "short_answer",
       "In the figure, $ABC$, $ADE$, $BFE$ and $CFD$ are straight lines.\n(a) Find $\\angle ABE$.\n(b) Prove that $\\triangle ABE \\sim \\triangle ADC$.",
       "(a) $120^\\circ$  (b) Proof", figure="fig_ex73_1.png")
cb.add(K, N, 2, 31, "Ex 7.3 Q2", "short_answer",
       "In the figure, $AED$ is a straight line. $AE = ED$ and $\\angle BAE = \\angle CDE = 90^\\circ$. It is given that the area of trapezium $ABCD$ is $78\\text{ cm}^2$.\n(a) Find $ED$.\n(b) Prove that $\\triangle ABE \\sim \\triangle DEC$.",
       "(a) $6\\text{ cm}$  (b) Proof", figure="fig_ex73_2.png")
cb.add(K, N, 3, 31, "Ex 7.3 Q3", "short_answer",
       "In the figure, $BCDE$ is a trapezium. $ABC$ and $AED$ are straight lines.\n(a) Prove that $\\triangle ABE \\sim \\triangle ACD$.\n(b) Find $AB$.",
       "(a) Proof  (b) $10$", figure="fig_ex73_3.png")
cb.add(K, N, 4, 31, "Ex 7.3 Q4", "short_answer",
       "In the figure, $ADB$ and $AEC$ are straight lines.\n(a) Prove that $\\triangle ABC \\sim \\triangle AED$.\n(b) Find $BC$.",
       "(a) Proof  (b) $27$", figure="fig_ex73_4.png")
cb.add(K, N, 5, 31, "Ex 7.3 Q5", "short_answer",
       "In the figure, $C$ is the mid-point of $AD$.\n(a) Prove that $\\triangle ABC \\sim \\triangle DEA$.\n(b) If $x + y = 90^\\circ$, find $x + z$.",
       "(a) Proof  (b) $90^\\circ$", figure="fig_ex73_5.png")
cb.add(K, N, 6, 31, "Ex 7.3 Q6", "short_answer",
       "In the figure, $ACE$ and $BCD$ are straight lines. $AB = 13\\text{ cm}$, $DE = 10.4\\text{ cm}$, $BD = 9\\text{ cm}$ and $AB // DE$.\n(a) Prove that $\\triangle ABC \\sim \\triangle EDC$.\n(b) Find $BC$.",
       "(a) Proof  (b) $5\\text{ cm}$", figure="fig_ex73_6.png")
cb.add(K, N, 7, 31, "Ex 7.3 Q7", "short_answer",
       "In the figure, $AEC$ and $BED$ are straight lines. $DE : EC = 2 : 3$, $AE = 9\\text{ cm}$, $CE = 6\\text{ cm}$ and $BD = 10\\text{ cm}$.\n(a) Prove that $\\triangle ABE \\sim \\triangle CDE$.\n(b) Hence, prove that $AB // DC$.",
       "(a) Proof  (b) Proof", figure="fig_ex73_7.png")
cb.add(K, N, 8, 32, "Ex 7.3 Q8", "short_answer",
       "In the figure, $ABC$, $AFE$, $BDE$ and $FDC$ are straight lines. $\\angle ABD = \\angle AFD$.\n(a) Prove that $\\triangle ACF \\sim \\triangle AEB$.\n(b) (i) Prove that $\\angle BCD = \\angle FED$. (ii) Hence, write down a triangle which is similar to $\\triangle CDB$.",
       "(a) Proof  (b) (i) Proof  (ii) $\\triangle EDF$", figure="fig_ex73_8.png")
cb.add(K, N, 9, 32, "Ex 7.3 Q9", "short_answer",
       "In the figure, $AFD$, $EFC$ and $BCD$ are straight lines. $BC = CD = 6$, $DE = 8$ and $\\angle ABD = \\angle CDE = \\angle AFE = 120^\\circ$.\n(a) Prove that $\\triangle ABD \\sim \\triangle CDE$.\n(b) Find $AB$.",
       "(a) Proof  (b) $9$", figure="fig_ex73_9.png")
cb.add(K, N, 10, 32, "Ex 7.3 Q10", "short_answer",
       "In the figure, $ACD$ and $BCE$ are straight lines. $\\angle BAE = \\angle AED$.\n(a) Prove that $\\triangle ABE \\sim \\triangle EAD$.\n(b) Hence, prove that $\\triangle ABE \\sim \\triangle CAE$.",
       "(a) Proof  (b) Proof", figure="fig_ex73_10.png")
cb.add(K, N, 11, 32, "Ex 7.3 Q11", "short_answer",
       "In the figure, $O$ is the centre of the semicircle with radius $r$. $OA$ and $AC$ cuts the semicircle at $P$ and $Q$ respectively. $AD \\perp CD$ and $\\angle OAD = \\angle ACD$.\n(a) Prove that $\\triangle OAD \\sim \\triangle ACD$.\n(b) (i) Prove that $AD^2 = 2r^2$. (ii) Express $OA^2$ in terms of $r$.",
       "(a) Proof  (b) (i) Proof  (ii) $3r^2$", figure="fig_ex73_11.png")
cb.add(K, N, 12, 32, "Ex 7.3 Q12", "short_answer",
       "In the figure, $ABCD$ and $DEFG$ are two squares of sides $8\\text{ cm}$ and $12\\text{ cm}$ respectively. $CDE$, $CHF$ and $DHAG$ are straight lines.\n(a) Prove that $\\triangle CDH \\sim \\triangle CEF$.\n(b) Find the area of trapezium $DEFH$.",
       "(a) Proof  (b) $100.8\\text{ cm}^2$", figure="fig_ex73_12.png")
cb.add(K, N, 13, 32, "Ex 7.3 Q13", "short_answer",
       "In the figure, $AC$ and $BE$ intersect at $F$. It is given that $\\triangle ABC \\cong \\triangle DEC$.\n(a) Prove that $\\angle BCE = \\angle ACD$.\n(b) Find $\\frac{BC}{EC}$.\n(c) Prove that $\\triangle BCE \\sim \\triangle ACD$.",
       "(a) Proof  (b) $1$  (c) Proof", figure="fig_ex73_13.png")
cb.add(K, N, 14, 32, "Ex 7.3 Q14", "short_answer",
       "In the figure, $ADB$ is a straight line. $AC \\perp BC$ and $CD \\perp AB$. Suppose that we have not learnt Pythagoras' theorem. We try to prove Pythagoras' theorem by using similar triangles.\n(a) (i) Prove that $\\triangle ABC \\sim \\triangle ACD$. (ii) Prove that $b^2 = x(x + y)$.\n(b) (i) Prove that $\\triangle ABC \\sim \\triangle CBD$. (ii) Prove that $a^2 = y(x + y)$.\n(c) Using the results of (a) and (b), prove that $BC^2 + AC^2 = AB^2$.",
       "(a) Proof  (b) Proof  (c) Proof", figure="fig_ex73_14.png")

# ==================== 07.09 Exercise 7.4 (1 - 25) ====================
N = "07.09 Exercise 7.4"
K = "ex7_4"
cb.add(K, N, 1, 43, "Ex 7.4 Q1", "short_answer",
       "It is given that $ABCDE \\sim PQRST$.\n(a) Write down the corresponding sides of: (i) $AB$, (ii) $RS$, (iii) $EA$.\n(b) Write down the corresponding angles of: (i) $\\angle B$, (ii) $\\angle S$, (iii) $\\angle EAB$.",
       "(a) (i) $PQ$, (ii) $CD$, (iii) $TP$  (b) (i) $\\angle Q$, (ii) $\\angle D$, (iii) $\\angle TPQ$")
cb.add(K, N, 2, 43, "Ex 7.4 Q2", "short_answer",
       "Write down the pair of similar plane figures using the symbol '$\\sim$'.",
       "$ABCD \\sim PQRS$", figure="fig_ex74_2.png")
cb.add(K, N, 3, 43, "Ex 7.4 Q3", "short_answer",
       "Write down the pair of similar plane figures using the symbol '$\\sim$'.",
       "$ABCDE \\sim PQRST$", figure="fig_ex74_3.png")
cb.add(K, N, 4, 43, "Ex 7.4 Q4", "short_answer",
       "In the figure, $ABCD \\sim EFGH$. Find the unknown $x$.",
       "$127^\\circ$", figure="fig_ex74_4.png")
cb.add(K, N, 5, 43, "Ex 7.4 Q5", "short_answer",
       "In the figure, $ABCD \\sim PQRS$. Find the unknowns $x$ and $y$.",
       "$x = 103^\\circ, y = 24$", figure="fig_ex74_5.png")
cb.add(K, N, 6, 43, "Ex 7.4 Q6", "short_answer",
       "In the figure, $ABCDE \\sim PQRST$. Find the unknowns $x$ and $y$.",
       "$x = 4, y = 140^\\circ$", figure="fig_ex74_6.png")
cb.add(K, N, 7, 43, "Ex 7.4 Q7", "short_answer",
       "In the figure, $ABCDEF \\sim PQRSTU$. Find the unknowns $x$ and $y$.",
       "$x = 72^\\circ, y = 12.5$", figure="fig_ex74_7.png")
cb.add(K, N, 8, 43, "Ex 7.4 Q8", "short_answer",
       "In the pair of similar plane figures, $A_1$ and $A_2$ are their areas, $l_1 = 18\\text{ cm}$ and $l_2 = 12\\text{ cm}$ are their corresponding sides. Find $A_1 : A_2$.",
       "$9 : 4$", figure="fig_ex74_8.png")
cb.add(K, N, 9, 43, "Ex 7.4 Q9", "short_answer",
       "In the pair of similar plane figures, $A_1 = 72\\text{ cm}^2$ and $A_2 = 50\\text{ cm}^2$ are their areas, $l_1$ and $l_2$ are their corresponding sides. Find $l_1 : l_2$.",
       "$6 : 5$", figure="fig_ex74_9.png")
cb.add(K, N, 10, 44, "Ex 7.4 Q10", "short_answer",
       "In the figure, $ABCDEF \\sim PQRSTU$. If $CD : RS = 5 : 3$ and the area of $ABCDEF$ is $150\\text{ cm}^2$, find the area of $PQRSTU$.",
       "$54\\text{ cm}^2$", figure="fig_ex74_10.png")
cb.add(K, N, 11, 44, "Ex 7.4 Q11", "short_answer",
       "In the pair of similar plane figures, $l_1 = 6\\text{ cm}$ and $l_2 = 5\\text{ cm}$ are their corresponding sides, $A_1 = 36\\text{ cm}^2$ and $A_2 = k\\text{ cm}^2$ are their areas. Find $k$.",
       "$25$", figure="fig_ex74_11.png")
cb.add(K, N, 12, 44, "Ex 7.4 Q12", "short_answer",
       "In the pair of similar plane figures, $l_1 = 8\\text{ cm}$ and $l_2 = 6\\text{ cm}$ are their corresponding sides, $A_1 = k\\text{ cm}^2$ and $A_2 = 27\\text{ cm}^2$ are their areas. Find $k$.",
       "$48$", figure="fig_ex74_12.png")
cb.add(K, N, 13, 44, "Ex 7.4 Q13", "short_answer",
       "In the pair of similar plane figures, $l_1 = 7\\text{ cm}$ and $l_2 = k\\text{ cm}$ are their corresponding sides, $A_1 = 245\\text{ cm}^2$ and $A_2 = 180\\text{ cm}^2$ are their areas. Find $k$.",
       "$6$", figure="fig_ex74_13.png")
cb.add(K, N, 14, 44, "Ex 7.4 Q14", "short_answer",
       "In the pair of similar plane figures, $l_1 = k\\text{ cm}$ and $l_2 = 10\\text{ cm}$ are their corresponding sides, $A_1 = 180\\text{ cm}^2$ and $A_2 = 80\\text{ cm}^2$ are their areas. Find $k$.",
       "$15$", figure="fig_ex74_14.png")
cb.add(K, N, 15, 44, "Ex 7.4 Q15", "short_answer",
       "The areas of two similar plane figures are $245\\text{ mm}^2$ and $320\\text{ mm}^2$. If the length of a side of the smaller figure is $14\\text{ mm}$, find the length of the corresponding side of the larger figure.",
       "$16\\text{ mm}$")
cb.add(K, N, 16, 44, "Ex 7.4 Q16", "short_answer",
       "The scale of a map is $1 : 2000$. If the area of a park on the map is $7\\text{ cm}^2$, find the actual area of the park in $\\text{m}^2$.",
       "$2800\\text{ m}^2$")
cb.add(K, N, 17, 44, "Ex 7.4 Q17", "short_answer",
       "The scale of a map is $1 : 1250$. If the actual area of a swimming pool is $1050\\text{ m}^2$, find the area of the swimming pool on the map in $\\text{cm}^2$.",
       "$6.72\\text{ cm}^2$")
cb.add(K, N, 18, 44, "Ex 7.4 Q18", "short_answer",
       "It is given that the scale of a map is $1 : n$. If the actual area and the area on the map of a playground are $405\\text{ m}^2$ and $45\\text{ cm}^2$ respectively, find the value of $n$.",
       "$300$")
cb.add(K, N, 19, 44, "Ex 7.4 Q19", "short_answer",
       "In the figure, $ABC$ and $AFE$ are straight lines. It is given that $ABGF \\sim ACDE$.\n(a) Find $AB$.\n(b) Prove that $BG // CD$.",
       "(a) $24$  (b) Proof", figure="fig_ex74_19.png")
cb.add(K, N, 20, 45, "Ex 7.4 Q20", "short_answer",
       "In the figure, trapezium $ABCD \\sim$ trapezium $BEFC$, where $AD // EF // BC$.\n(a) Find $\\angle ABE$.\n(b) It is given that the area of trapezium $BEFC$ is $30\\text{ cm}^2$. (i) Find $BC$. (ii) Hence, find the height of the trapezium $ABCD$.",
       "(a) $44^\\circ$  (b) (i) $8\\text{ cm}$, (ii) $10\\text{ cm}$", figure="fig_ex74_20.png")
cb.add(K, N, 21, 45, "Ex 7.4 Q21", "short_answer",
       "In the figure, $ABC$ and $AHG$ are straight lines. $DC // KB$, $DE // KJ$, $EF // JI$ and $HI // GF$. $JK = 6\\text{ cm}$, $DE = 10.5\\text{ cm}$ and $AB : BC = 3 : 2$. David claims that $ACDEFG \\sim ABKJIH$. Do you agree? Explain your answer.",
       "No", figure="fig_ex74_21.png")
cb.add(K, N, 22, 45, "Ex 7.4 Q22", "short_answer",
       "In the figure, $ABCD$ and $KFGH$ are rhombuses. $E$ is a point lying on $BC$ such that $AE \\perp BC$. $AD = 10\\text{ cm}$, $CE = 4\\text{ cm}$ and $HK = 12\\text{ cm}$.\n(a) Find the area of rhombus $ABCD$.\n(b) If the area of rhombus $KFGH$ is $96\\text{ cm}^2$, is $ABCD$ similar to $KFGH$? Explain your answer.",
       "(a) $80\\text{ cm}^2$  (b) No", figure="fig_ex74_22.png")
cb.add(K, N, 23, 45, "Ex 7.4 Q23", "short_answer",
       "In the figure, $F$ and $D$ are the mid-points of $AE$ and $CE$ respectively. $BDEF$ is a parallelogram with area $300\\text{ cm}^2$.\n(a) Find the area of trapezium $BCEF$.\n(b) Fred claims that trapezium $BCEF \\sim$ trapezium $DEAB$. Do you agree? Explain your answer.",
       "(a) $450\\text{ cm}^2$  (b) No", figure="fig_ex74_23.png")
cb.add(K, N, 24, 45, "Ex 7.4 Q24", "short_answer",
       "In the figure, $C$ and $E$ are points lying on $BD$ and $AD$ respectively such that $BA // CE$ and $AE : ED = 1 : 3$. If the area of $ABCE$ is $133\\text{ cm}^2$, find the area of $\\triangle ABD$.",
       "$304\\text{ cm}^2$", figure="fig_ex74_24.png")
cb.add(K, N, 25, 45, "Ex 7.4 Q25", "short_answer",
       "In the figure, $AFC$ is a straight line. $D$ and $E$ are the mid-points of $AB$ and $DF$ respectively. It is given that $\\angle ADF = \\angle ACB$ and the area of $\\triangle AEF$ is $84\\text{ cm}^2$.\n(a) Find the area of $\\triangle ADF$.\n(b) Find the area of $\\triangle ABC$.\n(c) Suppose that $BC = 71.4\\text{ cm}$. Peter claims that $\\triangle ABC \\sim \\triangle EAD$. Do you agree? Explain your answer.",
       "(a) $168\\text{ cm}^2$  (b) $1942.08\\text{ cm}^2$  (c) No", figure="fig_ex74_25.png")

# ==================== 07.10 Chapter Quiz (1 - 15) ====================
N = "07.10 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 46, "CQ Q1", "short_answer",
       "Determine whether the following is true or false: If $\\triangle ABC \\cong \\triangle PQR$, then $\\triangle ABC \\sim \\triangle PQR$.",
       "True")
cb.add(K, N, 2, 46, "CQ Q2", "short_answer",
       "Determine whether the following is true or false: All regular polygons with the same number of sides must be similar.",
       "True")
cb.add(K, N, 3, 46, "CQ Q3", "short_answer",
       "Determine whether the following is true or false: If $ABCD \\sim PQRS$ and the ratio of the area of $ABCD$ to the area of $PQRS$ is $1 : 9$, then $AB : PQ = 1 : 9$.",
       "False")
cb.add(K, N, 4, 46, "CQ Q4", "single_choice",
       "Which of the following pairs of triangles must be similar?",
       "C",
       options=["A", "B", "C", "D"],
       correct=3,
       figure="fig_cq4.png")
cb.add(K, N, 5, 46, "CQ Q5", "single_choice",
       "If $\\triangle ABC \\sim \\triangle PQR$ and $\\angle BAC = \\angle PRQ = 40^\\circ$, then $\\angle ABC =$",
       "A",
       options=["$100^\\circ$.", "$80^\\circ$.", "$60^\\circ$.", "$40^\\circ$."],
       correct=1)
cb.add(K, N, 6, 46, "CQ Q6", "single_choice",
       "In the figure, $P$ and $Q$ are two similar plane figures. The areas of figure $P$ and figure $Q$ are $225\\text{ cm}^2$ and $81\\text{ cm}^2$ respectively. Find the ratio of the perimeter of figure $P$ to the perimeter of figure $Q$.",
       "C",
       options=["$25 : 9$", "$9 : 25$", "$5 : 3$", "$3 : 5$"],
       correct=3,
       figure="fig_cq6.png")
cb.add(K, N, 7, 46, "CQ Q7", "single_choice",
       "In the figure, $ABC$ and $AED$ are straight lines. If $AE : ED = 3 : 2$, then $BE : CD =$",
       "B",
       options=["$3 : 2$.", "$3 : 5$.", "$2 : 3$.", "$2 : 5$."],
       correct=2,
       figure="fig_cq7.png")
cb.add(K, N, 8, 47, "CQ Q8", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle DEF$. Find the unknowns $h$ and $k$.",
       "$h = 48, k = 20$", figure="fig_cq8.png")
cb.add(K, N, 9, 47, "CQ Q9", "short_answer",
       "In the figure, $BCD$ is a straight line and $\\triangle ABD \\sim \\triangle CAD$. Find the unknowns $x$ and $y$.",
       "$x = 69^\\circ, y = 18^\\circ$", figure="fig_cq9.png")
cb.add(K, N, 10, 47, "CQ Q10", "short_answer",
       "Name the pair of similar triangles in the figure and give the reason.",
       "$\\triangle ABC \\sim \\triangle DEF$ (AAA)", figure="fig_cq10.png")
cb.add(K, N, 11, 47, "CQ Q11", "short_answer",
       "Name the pair of similar triangles in the figure and give the reason.",
       "$\\triangle ABC \\sim \\triangle DAC$ (3 sides proportional)", figure="fig_cq11.png")
cb.add(K, N, 12, 47, "CQ Q12", "short_answer",
       "It is given that the scale of a map is $1 : 90$. If the actual area of a tennis court is $324\\text{ m}^2$, find the area of the tennis court on the map in $\\text{cm}^2$.",
       "$400\\text{ cm}^2$")
cb.add(K, N, 13, 47, "CQ Q13", "short_answer",
       "In the figure, $ADC$ and $AEB$ are straight lines. It is given that $AD = DC$ and $\\angle ADE = \\angle ABC$.\n(a) Prove that $\\triangle ABC \\sim \\triangle ADE$.\n(b) Hence, find $EB$.",
       "(a) Proof  (b) $1$", figure="fig_cq13.png")
cb.add(K, N, 14, 47, "CQ Q14", "short_answer",
       "In the figure, $\\angle AED = 90^\\circ$ and $ADC$ is a straight line.\n(a) Find $AD$.\n(b) If the perimeter of $ABCDE$ is $98\\text{ cm}$, prove that $\\triangle ABC \\sim \\triangle DEA$.",
       "(a) $26\\text{ cm}$  (b) Proof", figure="fig_cq14.png")
cb.add(K, N, 15, 47, "CQ Q15", "short_answer",
       "In the figure, $ADC$ is a straight line.\n(a) Prove that $BD \\perp AC$.\n(b) (i) Prove that $\\triangle ABD \\sim \\triangle BCD$. (ii) Hence, prove that $\\angle ABC = 90^\\circ$.",
       "(a) Proof  (b) (i) Proof  (ii) Proof", figure="fig_cq15.png")

# ==================== 07.11 Revision Exercise 7 (1 - 44, 46 - 49) ====================
# Note: Q45 (HKDSE 2018 Paper 1 Q13) is blanked out / redacted in the Teacher's Edition PDF p053.
N = "07.11 Revision Exercise 7"
K = "rev7"
cb.add(K, N, 1, 48, "Rev 7 Q1", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle DEF$. Find the unknown $x$.",
       "$69^\\circ$", figure="fig_rev7_1.png")
cb.add(K, N, 2, 48, "Rev 7 Q2", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle DEF$. Find the unknown $x$.",
       "$5.6$", figure="fig_rev7_2.png")
cb.add(K, N, 3, 48, "Rev 7 Q3", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle PQR$. Find the unknowns $x$ and $y$.",
       "$x = 36^\\circ, y = 6.75$", figure="fig_rev7_3.png")
cb.add(K, N, 4, 48, "Rev 7 Q4", "short_answer",
       "In the figure, $BDE$ is a straight line and $\\triangle ABE \\sim \\triangle CDB$. Find the unknown $x$.",
       "$21^\\circ$", figure="fig_rev7_4.png")
cb.add(K, N, 5, 48, "Rev 7 Q5", "short_answer",
       "In the figure, $CDA$ is a straight line and $\\triangle ABC \\sim \\triangle BDC$. Find the unknown $x$.",
       "$3.5$", figure="fig_rev7_5.png")
cb.add(K, N, 6, 48, "Rev 7 Q6", "short_answer",
       "In the figure, $ABC$ and $DBE$ are straight lines and $\\triangle ABE \\sim \\triangle DBC$. Find the unknowns $x$ and $y$.",
       "$x = 59^\\circ, y = 16$", figure="fig_rev7_6.png")
cb.add(K, N, 7, 48, "Rev 7 Q7", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle DEF$.", "Proof", figure="fig_rev7_7.png")
cb.add(K, N, 8, 48, "Rev 7 Q8", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle DEF$.", "Proof", figure="fig_rev7_8.png")
cb.add(K, N, 9, 48, "Rev 7 Q9", "short_answer",
       "In the figure, prove that $\\triangle ABC \\sim \\triangle DEF$.", "Proof", figure="fig_rev7_9.png")
cb.add(K, N, 10, 48, "Rev 7 Q10", "short_answer",
       "In the figure, $AEB$ and $ACD$ are straight lines. Prove that $\\triangle ABC \\sim \\triangle ADE$.", "Proof", figure="fig_rev7_10.png")
cb.add(K, N, 11, 48, "Rev 7 Q11", "short_answer",
       "In the figure, $DAB$ and $CAE$ are straight lines. Prove that $\\triangle ABC \\sim \\triangle ADE$.", "Proof", figure="fig_rev7_11.png")
cb.add(K, N, 12, 48, "Rev 7 Q12", "short_answer",
       "In the figure, $ABD$ and $ACE$ are straight lines. Prove that $\\triangle ABC \\sim \\triangle ADE$.", "Proof", figure="fig_rev7_12.png")
cb.add(K, N, 13, 48, "Rev 7 Q13", "short_answer",
       "In the figure, $AEC$ and $BDC$ are straight lines.\n(a) Prove that $\\triangle ABC \\sim \\triangle DEC$.\n(b) Hence, prove that $a + d = 180^\\circ$.",
       "(a) Proof  (b) Proof", figure="fig_rev7_13.png")
cb.add(K, N, 14, 49, "Rev 7 Q14", "short_answer",
       "In the figure, $ABC$, $CDE$ and $AFE$ are straight lines. $BCDF$ is a square.\n(a) Prove that $\\triangle ABF \\sim \\triangle ACE$.\n(b) Find the side length of square $BCDF$.",
       "(a) Proof  (b) $12$", figure="fig_rev7_14.png")
cb.add(K, N, 15, 49, "Rev 7 Q15", "short_answer",
       "In the figure, $ABCD \\sim PQRS$. Find the unknowns $x$ and $y$.",
       "$x = 58^\\circ, y = 12$", figure="fig_rev7_15.png")
cb.add(K, N, 16, 49, "Rev 7 Q16", "short_answer",
       "In the figure, $ABCD \\sim PQRS$. Find the unknowns $x$ and $y$.",
       "$x = 78^\\circ, y = 30$", figure="fig_rev7_16.png")
cb.add(K, N, 17, 49, "Rev 7 Q17", "short_answer",
       "In the figure, $ABC$ and $AED$ are straight lines. It is given that the area of $\\triangle ABE$ is $1350\\text{ cm}^2$ and $AB = BC$.\n(a) Prove that $\\triangle ABE \\sim \\triangle ADC$.\n(b) Find the area of $\\triangle ADC$.",
       "(a) Proof  (b) $3456\\text{ cm}^2$", figure="fig_rev7_17.png")
cb.add(K, N, 18, 49, "Rev 7 Q18", "short_answer",
       "The areas of two similar plane figures are $128\\text{ cm}^2$ and $200\\text{ cm}^2$. If the length of a side of the smaller figure is $16\\text{ cm}$, find the length of the corresponding side of the larger figure.",
       "$20\\text{ cm}$")
cb.add(K, N, 19, 49, "Rev 7 Q19", "short_answer",
       "In the figure, $\\triangle ABD \\sim \\triangle DBC$.\n(a) Find $\\angle ABC$.\n(b) Find $BD$.",
       "(a) $50^\\circ$  (b) $24$", figure="fig_rev7_19.png")
cb.add(K, N, 20, 49, "Rev 7 Q20", "short_answer",
       "In the figure, $BCD$ is a straight line. $\\angle ACE = 90^\\circ$ and $\\triangle ABC \\sim \\triangle CDE$.\n(a) Prove that $\\angle ABC = 90^\\circ$.\n(b) (i) Find the length of $BC$. (ii) Hence, find the area of $\\triangle ABC$.",
       "(a) Proof  (b) (i) $30\\text{ cm}$, (ii) $600\\text{ cm}^2$", figure="fig_rev7_20.png")
cb.add(K, N, 21, 49, "Rev 7 Q21", "short_answer",
       "In the figure, $\\angle BAD = \\angle ACB$ and $BDC$ is a straight line.\n(a) Prove that $\\triangle ABD \\sim \\triangle CBA$.\n(b) (i) Prove that $AB : BD = 4 : 3$. (ii) Hence, find $BD$.",
       "(a) Proof  (b) (i) Proof  (ii) $9$", figure="fig_rev7_21.png")
cb.add(K, N, 22, 50, "Rev 7 Q22", "short_answer",
       "In the figure, $C$ is a point lying on $BD$ such that $\\angle BAC = \\angle ADB$.\n(a) Prove that $\\triangle CAB \\sim \\triangle ADB$.\n(b) Suppose that $BD = 25\\text{ cm}$, $AC = 12\\text{ cm}$ and $AD = 20\\text{ cm}$. Is $\\triangle CAB$ a right-angled triangle? Explain your answer.",
       "(a) Proof  (b) Yes", figure="fig_rev7_22.png")
cb.add(K, N, 23, 50, "Rev 7 Q23", "short_answer",
       "In the figure, $BCGF$ and $ACDE$ are squares, where $F$ lies on $AE$. $AC$ and $BF$ intersect at $M$. $BC = 2\\sqrt{5}$ and $BM = MF$.\n(a) Find $MC$.\n(b) Prove that $\\triangle CBM \\sim \\triangle FAM$.\n(c) Find the ratio of the area of square $BCGF$ to the area of square $ACDE$.",
       "(a) $5$  (b) Proof  (c) $5 : 9$", figure="fig_rev7_23.png")
cb.add(K, N, 24, 50, "Rev 7 Q24", "short_answer",
       "In the figure, $AFC$, $BCD$ and $DEF$ are straight lines. $\\angle ABD = \\angle BDF = \\angle ECF$.\n(a) Prove that $\\triangle ABC \\sim \\triangle CDE$.\n(b) Find $ED$.",
       "(a) Proof  (b) $5$", figure="fig_rev7_24.png")
cb.add(K, N, 25, 50, "Rev 7 Q25", "short_answer",
       "In the figure, $BCEF$, $ACD$ and $DEG$ are straight lines. $AB = k\\text{ cm}$, $CE = x\\text{ cm}$, $EF = 4\\text{ cm}$, $GF = 3\\text{ cm}$, $BF = 15\\text{ cm}$ and $\\angle ABC = \\angle CDE = \\angle EFG = 90^\\circ$.\n(a) Prove that $\\triangle ABC \\sim \\triangle EFG$.\n(b) Prove that $k = \\frac{44 - 4x}{3}$.\n(c) If $\\triangle CDE \\cong \\triangle GFE$, find $k$.",
       "(a) Proof  (b) Proof  (c) $8$", figure="fig_rev7_25.png")
cb.add(K, N, 26, 50, "Rev 7 Q26", "short_answer",
       "In the figure, $BCDE$ is a straight line and $D$ is the mid-point of $CE$. $BC = CE = 16\\text{ cm}$, $AD \\perp BE$ and $AE \\perp AB$.\n(a) Prove that $\\triangle ABE \\sim \\triangle DAE$.\n(b) Hence, find $AE$.",
       "(a) Proof  (b) $16\\text{ cm}$", figure="fig_rev7_26.png")
cb.add(K, N, 27, 50, "Rev 7 Q27", "short_answer",
       "In the figure, $B$, $C$ and $D$ are points lying on $AE$, $EF$ and $AF$ respectively such that $ABCD$ is a rhombus. It is given that $AE = 12\\text{ cm}$ and $AF = 6\\text{ cm}$.\n(a) Prove that $\\triangle BCE \\sim \\triangle AFE$.\n(b) Find the perimeter of rhombus $ABCD$.",
       "(a) Proof  (b) $16\\text{ cm}$", figure="fig_rev7_27.png")
cb.add(K, N, 28, 50, "Rev 7 Q28", "short_answer",
       "In the figure, it is given that $\\triangle DBA \\sim \\triangle DEC$.\n(a) Prove that $\\angle BDE = \\angle ADC$.\n(b) Prove that $\\triangle BDE \\sim \\triangle ADC$.",
       "(a) Proof  (b) Proof", figure="fig_rev7_28.png")
cb.add(K, N, 29, 51, "Rev 7 Q29", "short_answer",
       "In the figure, $D$ and $E$ are points lying on $AC$ and $BC$ respectively. $AB \\perp BC$.\n(a) Prove that $\\triangle ABC \\sim \\triangle EDC$.\n(b) Find $DE$.\n(c) Prove that $\\triangle ABE \\cong \\triangle ADE$.",
       "(a) Proof  (b) $3$  (c) Proof", figure="fig_rev7_29.png")
cb.add(K, N, 30, 51, "Rev 7 Q30", "short_answer",
       "In the figure, $BCDE$ and $AFE$ are straight lines. $AC \\perp BE$ and $AB = AE = 20$, $FE = AC = 12$ and $DE = 15$.\n(a) Prove that $\\triangle ABC \\cong \\triangle AEC$.\n(b) (i) Find $BC$. (ii) Hence, prove that $\\triangle ABC \\sim \\triangle DEF$.\n(c) Find the area of quadrilateral $ACDF$.",
       "(a) Proof  (b) (i) $16$, (ii) Proof  (c) $42$", figure="fig_rev7_30.png")
cb.add(K, N, 31, 51, "Rev 7 Q31", "short_answer",
       "It is given that the scale of map $A$ is $1 : 200$ and the area of a playground on map $A$ is $180\\text{ cm}^2$.\n(a) Find the actual area of the playground in $\\text{m}^2$.\n(b) The scale of map $B$ is $1 : n$. If the area of the playground on map $B$ is $80\\text{ cm}^2$, find $n$.",
       "(a) $720\\text{ m}^2$  (b) $300$")
cb.add(K, N, 32, 51, "Rev 7 Q32", "short_answer",
       "In the figure, $AGD$ is a straight line. $GE // BD$ and $BA // DE$. $C$ and $F$ are the mid-points of $BD$ and $GE$ respectively.\n(a) Prove that $\\triangle DAB \\sim \\triangle GDE$.\n(b) Prove that $DC : GF = DA : GD$.\n(c) Prove that $\\triangle DAC \\sim \\triangle GDF$.",
       "(a) Proof  (b) Proof  (c) Proof", figure="fig_rev7_32.png")
cb.add(K, N, 33, 51, "Rev 7 Q33", "short_answer",
       "In the figure, $AC$ intersects $BD$ at point $E$. $\\angle BAE = \\angle CDB = 90^\\circ$.\n(a) Prove that $\\triangle BAE \\sim \\triangle CDE$.\n(b) Suppose that $BE = x$ and $AE = y$. Prove that $\\begin{cases} 7x + 15y = 140 \\\\ 15x + 7y = 168 \\end{cases}$. Hence, find $x$ and $y$.",
       "(a) Proof  (b) $x = 8.75, y = 5.25$", figure="fig_rev7_33.png")
cb.add(K, N, 34, 51, "Rev 7 Q34", "short_answer",
       "The ratio of the width to the height of screen $A$ is $4 : 3$. It is given that the diagonal of screen $A$ is $120\\text{ cm}$.\n(a) Find the area of screen $A$.\n(b) The shapes of screen $A$ and screen $B$ are similar. If the diagonal of screen $B$ is $90\\text{ cm}$, find the area of screen $B$.\n(c) The diagonal and the area of screen $C$ are $260\\text{ cm}$ and $31\\,200\\text{ cm}^2$ respectively. Are the shapes of screen $A$ and screen $C$ similar? Explain your answer.",
       "(a) $6912\\text{ cm}^2$  (b) $3888\\text{ cm}^2$  (c) No", figure="fig_rev7_34.png")
cb.add(K, N, 35, 52, "Rev 7 Q35", "single_choice",
       "In the figure, $AEC$ and $BED$ are straight lines. If $\\triangle ABE \\cong \\triangle DCE$, how many pairs of similar triangles are there in the figure?",
       "D",
       options=["1 pair", "2 pairs", "3 pairs", "4 pairs"],
       correct=4,
       figure="fig_rev7_35.png")
cb.add(K, N, 36, 52, "Rev 7 Q36", "single_choice",
       "In the figure, $ABCD$ is a square. Which of the following triangles must be similar?",
       "B",
       options=["I and II", "I and IV", "II and III", "III and IV"],
       correct=2,
       figure="fig_rev7_36.png")
cb.add(K, N, 37, 52, "Rev 7 Q37", "single_choice",
       "According to the figure, which of the following must be correct?",
       "A",
       options=["$\\triangle ABC \\sim \\triangle PQR$ (AAA)", "$\\triangle ABC \\sim \\triangle PQR$ (AAS)", "$\\triangle ABC \\sim \\triangle PQR$ (ASA)", "$\\triangle ABC \\sim \\triangle PQR$ (ratio of 2 sides, inc. $\\angle$)"],
       correct=1,
       figure="fig_rev7_37.png")
cb.add(K, N, 38, 52, "Rev 7 Q38", "single_choice",
       "In the figure, if $\\triangle ABC \\sim \\triangle PQR$, then $x =$",
       "C",
       options=["$39^\\circ$.", "$41^\\circ$.", "$51^\\circ$.", "$90^\\circ$."],
       correct=3,
       figure="fig_rev7_38.png")
cb.add(K, N, 39, 52, "Rev 7 Q39", "single_choice",
       "If $\\triangle ABC \\sim \\triangle PQR$, $AB = 50$, $AC = 30$ and $PR = 39$, then $PQ =$",
       "C",
       options=["$45$.", "$55$.", "$65$.", "$75$."],
       correct=3)
cb.add(K, N, 40, 52, "Rev 7 Q40", "single_choice",
       "The scale of a map is $1 : 400$. If the area occupied by a building on the map is $10\\text{ cm}^2$, the actual area occupied by the building is",
       "C",
       options=["$4000\\text{ m}^2$.", "$200\\text{ m}^2$.", "$160\\text{ m}^2$.", "$40\\text{ m}^2$."],
       correct=3)
cb.add(K, N, 41, 52, "Rev 7 Q41", "single_choice",
       "In the figure, $BCD$ is a straight line. If $\\triangle ABC \\sim \\triangle DBA$, then $y =$",
       "C",
       options=["$26^\\circ$.", "$46^\\circ$.", "$62^\\circ$.", "$72^\\circ$."],
       correct=3,
       figure="fig_rev7_41.png")
cb.add(K, N, 42, 52, "Rev 7 Q42", "single_choice",
       "In the figure, $ABC$ and $AED$ are straight lines. If $\\triangle ABE \\sim \\triangle ADC$, then $y =$",
       "C",
       options=["$83^\\circ$.", "$90^\\circ$.", "$97^\\circ$.", "$118^\\circ$."],
       correct=3,
       figure="fig_rev7_42.png")
cb.add(K, N, 43, 52, "Rev 7 Q43", "single_choice",
       "In the figure, $ABC$ and $AED$ are straight lines. If $\\angle ABE = \\angle ACD$ and $AB : BC = 4 : 9$, then $y =$",
       "C",
       options=["$9$.", "$13$.", "$36$.", "$52$."],
       correct=3,
       figure="fig_rev7_43.png")
cb.add(K, N, 44, 52, "Rev 7 Q44", "single_choice",
       "In the figure, $ADB$ and $AEC$ are straight lines. If $DE : BC = 3 : 8$, then $AD : DB =$",
       "A",
       options=["$3 : 5$.", "$3 : 8$.", "$5 : 3$.", "$5 : 8$."],
       correct=1,
       figure="fig_rev7_44.png")
cb.add(K, N, 45, 53, "Rev 7 Q45", "short_answer",
       "Refer to HKDSE 2018 Paper 1 Q13 (question text redacted in source PDF copy due to publisher copyright).\n(b) (i) [Redacted]\n(ii) [Redacted]\n(iii) [Redacted]",
       "(b) (i) $48\\text{ cm}$  (ii) $750\\text{ cm}^2$  (iii) No")
cb.add(K, N, 46, 53, "Rev 7 Q46", "single_choice",
       "The actual area of a garden is $81\\text{ m}^2$. If the area of the garden on a map is $9\\text{ cm}^2$, then the scale of the map is",
       "C",
       options=["$1 : 9$.", "$1 : 30$.", "$1 : 300$.", "$1 : 90\\,000$."],
       correct=3)
cb.add(K, N, 47, 53, "Rev 7 Q47", "single_choice",
       "In the figure, $ABCD$ and $AGFE$ are straight lines. If $AB : CD = 1 : 2$ and $CF : DE = 5 : 9$, then $AG : GF =$",
       "C",
       options=["$1 : 2$.", "$1 : 4$.", "$2 : 3$.", "$3 : 4$."],
       correct=3,
       figure="fig_rev7_47.png")
cb.add(K, N, 48, 53, "Rev 7 Q48", "single_choice",
       "In the figure, $ABC$ and $AED$ are straight lines. $\\angle ADB = \\angle ACD$ and $BE // CD$. Which of the following triangles must be similar?\nI. $\\triangle ABE$\nII. $\\triangle ACD$\nIII. $\\triangle ADB$",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4,
       figure="fig_rev7_48.png")
cb.add(K, N, 49, 53, "Rev 7 Q49", "single_choice",
       "In the figure, $ABEF$ is a rectangle formed by three squares. $BF$ intersects $CH$ and $DG$ at the points $N$ and $M$ respectively. Find the ratio of the area of $AGMB$ to the area of $FMDE$.",
       "D",
       options=["$4 : 1$", "$3 : 1$", "$2 : 1$", "$8 : 5$"],
       correct=4,
       figure="fig_rev7_49.png")

if __name__ == "__main__":
    cb.save("2B Ch7 Similar Triangles", update_manifest=False)
