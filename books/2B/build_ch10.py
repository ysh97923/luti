import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2B", "ch10", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "2B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops: (filename, pdf_page, [x1, y1, x2, y2] in 0..1000)
# Optional 4th element: erase_rects list [[ex1, ey1, ex2, ey2], ...]
CROPS = [
    # Review Quiz (p186)
    ("fig_rq1.png", 186, [748, 430, 898, 526]),
    ("fig_rq2.png", 186, [742, 888, 908, 962]),

    # Exercise 10.0 (p187)
    ("fig_ex100_1.png", 187, [112, 174, 268, 282]),
    ("fig_ex100_2.png", 187, [384, 174, 588, 268]),
    ("fig_ex100_3.png", 187, [656, 174, 808, 268]),
    ("fig_ex100_4.png", 187, [112, 326, 244, 432]),
    ("fig_ex100_5.png", 187, [392, 324, 518, 436]),
    ("fig_ex100_6.png", 187, [658, 326, 782, 434]),
    ("fig_ex100_7.png", 187, [738, 480, 912, 588]),
    ("fig_ex100_8.png", 187, [718, 608, 908, 706]),
    ("fig_ex100_9.png", 187, [712, 718, 912, 812]),

    # Concept Check 1 (p188)
    ("fig_cc1_1.png", 188, [152, 782, 342, 864]),
    ("fig_cc1_2.png", 188, [430, 774, 576, 864]),

    # Concept Check 2 (p191)
    ("fig_cc2_pqr.png", 191, [688, 108, 888, 242]),
    # Classwork 10.1 (p191)
    ("fig_cw10_1.png", 191, [714, 420, 864, 532]),

    # Consolidation 1 (p195)
    ("fig_con1_1d.png", 195, [148, 708, 304, 772]),
    ("fig_con1_2.png", 195, [708, 818, 908, 908]),

    # Exercise 10.1 (p196, p197)
    ("fig_ex101_1_2.png", 196, [784, 178, 942, 266]),
    ("fig_ex101_3a.png", 196, [174, 336, 298, 422]),
    ("fig_ex101_3b.png", 196, [452, 344, 576, 418]),
    ("fig_ex101_4a.png", 196, [182, 452, 326, 506]),
    ("fig_ex101_4b.png", 196, [440, 452, 592, 514]),
    ("fig_ex101_5a.png", 196, [172, 548, 326, 602]),
    ("fig_ex101_5b.png", 196, [436, 546, 560, 602]),
    ("fig_ex101_6.png", 196, [758, 616, 940, 698]),
    ("fig_ex101_7.png", 196, [790, 698, 942, 792]),
    ("fig_ex101_14.png", 197, [742, 282, 906, 354]),
    ("fig_ex101_21.png", 197, [752, 846, 906, 928]),

    # Classwork 10.4, 10.5 (p198)
    ("fig_cw10_4.png", 198, [738, 404, 912, 496]),
    ("fig_cw10_5.png", 198, [736, 722, 910, 794]),

    # Classwork 10.6 & Consolidation 2 (p199)
    ("fig_cw10_6.png", 199, [704, 166, 878, 256]),
    ("fig_con2_1a.png", 199, [140, 428, 314, 512]),
    ("fig_con2_1b.png", 199, [402, 434, 562, 510]),
    ("fig_con2_1c.png", 199, [670, 428, 844, 520]),
    ("fig_con2_2.png", 199, [714, 536, 908, 628]),
    ("fig_con2_3.png", 199, [714, 646, 912, 728]),

    # Exercise 10.2 (p200, p201, p202)
    ("fig_ex102_1.png", 200, [326, 186, 506, 280]),
    ("fig_ex102_2.png", 200, [332, 386, 498, 484]),
    ("fig_ex102_5.png", 200, [142, 712, 336, 808]),
    ("fig_ex102_6.png", 200, [422, 712, 578, 804]),
    ("fig_ex102_7.png", 200, [146, 822, 308, 904]),
    ("fig_ex102_8.png", 200, [422, 820, 592, 914]),
    ("fig_ex102_9.png", 201, [112, 114, 304, 184]),
    ("fig_ex102_10.png", 201, [396, 110, 498, 232]),
    ("fig_ex102_11.png", 201, [112, 242, 240, 362]),
    ("fig_ex102_12.png", 201, [398, 244, 554, 356]),
    ("fig_ex102_13.png", 201, [112, 412, 308, 524]),
    ("fig_ex102_14.png", 201, [396, 414, 554, 548]),
    ("fig_ex102_15.png", 201, [112, 560, 242, 680]),
    ("fig_ex102_16.png", 201, [396, 560, 610, 666]),
    ("fig_ex102_17.png", 201, [704, 722, 910, 854]),
    ("fig_ex102_18.png", 202, [748, 72, 944, 162]),
    ("fig_ex102_19.png", 202, [768, 178, 944, 304]),
    ("fig_ex102_20.png", 202, [772, 320, 942, 416]),
    ("fig_ex102_21.png", 202, [746, 430, 944, 528]),
    ("fig_ex102_22.png", 202, [752, 576, 944, 650]),
    ("fig_ex102_23.png", 202, [750, 692, 944, 778]),

    # Classwork 10.7, 10.8 (p203)
    ("fig_cw10_7.png", 203, [694, 414, 886, 486]),
    ("fig_cw10_8.png", 203, [714, 730, 862, 860]),

    # Classwork 10.9 & Consolidation 3 (p204)
    ("fig_cw10_9.png", 204, [750, 168, 908, 294]),
    ("fig_con3_1a.png", 204, [188, 452, 368, 536]),
    ("fig_con3_1b.png", 204, [420, 444, 602, 504]),
    ("fig_con3_1c.png", 204, [700, 440, 790, 568]),
    ("fig_con3_2.png", 204, [792, 578, 948, 712]),
    ("fig_con3_3.png", 204, [758, 724, 948, 806]),

    # Exercise 10.3 (p205, p206, p207)
    ("fig_ex103_1.png", 205, [306, 188, 456, 276]),
    ("fig_ex103_2.png", 205, [296, 420, 464, 514]),
    ("fig_ex103_5.png", 205, [112, 740, 286, 824]),
    ("fig_ex103_6.png", 205, [396, 740, 570, 816]),
    ("fig_ex103_7.png", 205, [112, 838, 236, 948]),
    ("fig_ex103_8.png", 205, [396, 838, 570, 932]),
    ("fig_ex103_9.png", 206, [144, 114, 326, 180]),
    ("fig_ex103_10.png", 206, [428, 114, 604, 222]),
    ("fig_ex103_11.png", 206, [142, 228, 334, 328]),
    ("fig_ex103_12.png", 206, [428, 230, 610, 340]),
    ("fig_ex103_13.png", 206, [142, 392, 248, 526]),
    ("fig_ex103_14.png", 206, [426, 392, 626, 468]),
    ("fig_ex103_15.png", 206, [142, 536, 330, 626]),
    ("fig_ex103_16.png", 206, [428, 534, 626, 624]),
    ("fig_ex103_17.png", 206, [332, 692, 498, 804]),
    ("fig_ex103_18.png", 207, [610, 72, 908, 210]),
    ("fig_ex103_19.png", 207, [704, 226, 908, 314]),
    ("fig_ex103_20.png", 207, [704, 342, 908, 422]),
    ("fig_ex103_21.png", 207, [694, 438, 908, 540]),
    ("fig_ex103_22.png", 207, [742, 592, 908, 708]),
    ("fig_ex103_23.png", 207, [738, 724, 902, 832]),

    # Classwork 10.10, 10.11 (p208)
    ("fig_cw10_10.png", 208, [722, 424, 922, 480]),
    ("fig_cw10_11.png", 208, [738, 738, 912, 822]),

    # Classwork 10.12 & Consolidation 4 (p209)
    ("fig_cw10_12.png", 209, [690, 174, 872, 226]),
    ("fig_con4_1a.png", 209, [160, 486, 330, 566]),
    ("fig_con4_1b.png", 209, [402, 480, 578, 582]),
    ("fig_con4_1c.png", 209, [670, 478, 840, 592]),
    ("fig_con4_2.png", 209, [714, 608, 910, 728]),
    ("fig_con4_3.png", 209, [720, 742, 910, 858]),

    # Exercise 10.4 (p210, p211, p212)
    ("fig_ex104_1.png", 210, [334, 188, 496, 282]),
    ("fig_ex104_2.png", 210, [334, 400, 498, 464]),
    ("fig_ex104_5.png", 210, [142, 672, 334, 756]),
    ("fig_ex104_6.png", 210, [428, 672, 632, 760]),
    ("fig_ex104_7.png", 210, [146, 768, 326, 864]),
    ("fig_ex104_8.png", 210, [428, 770, 626, 854]),
    ("fig_ex104_9.png", 211, [112, 112, 278, 250]),
    ("fig_ex104_10.png", 211, [396, 114, 580, 174]),
    ("fig_ex104_11.png", 211, [112, 260, 284, 366]),
    ("fig_ex104_12.png", 211, [396, 260, 536, 392]),
    ("fig_ex104_13.png", 211, [112, 444, 278, 564]),
    ("fig_ex104_14.png", 211, [396, 446, 592, 534]),
    ("fig_ex104_15.png", 211, [112, 574, 298, 672]),
    ("fig_ex104_16.png", 211, [396, 574, 590, 680]),
    ("fig_ex104_17.png", 211, [708, 722, 910, 812]),
    ("fig_ex104_18.png", 212, [752, 72, 948, 174]),
    ("fig_ex104_19.png", 212, [714, 192, 938, 304]),
    ("fig_ex104_20.png", 212, [752, 318, 938, 438]),
    ("fig_ex104_21.png", 212, [748, 452, 944, 534]),
    ("fig_ex104_22.png", 212, [746, 596, 944, 674]),
    ("fig_ex104_23.png", 212, [762, 714, 946, 834]),

    # Concept Check 5 (p213)
    ("fig_cc5_1.png", 213, [138, 342, 234, 416]),
    ("fig_cc5_2.png", 213, [414, 340, 548, 400]),
    ("fig_cc5_3.png", 213, [666, 340, 782, 412]),
    ("fig_cc5_4.png", 213, [132, 428, 272, 492]),
    ("fig_cc5_5.png", 213, [404, 426, 540, 502]),
    ("fig_cc5_6.png", 213, [690, 426, 786, 504]),
    # Classwork 10.13 (p213)
    ("fig_cw10_13.png", 213, [704, 712, 876, 804]),

    # Classwork 10.14 (p214)
    ("fig_cw10_14.png", 214, [714, 184, 926, 262]),

    # Classwork 10.15, 10.16 (p215)
    ("fig_cw10_15.png", 215, [708, 276, 862, 384]),
    ("fig_cw10_16.png", 215, [692, 646, 888, 728]),

    # Consolidation 5 (p216)
    ("fig_con5_1.png", 216, [720, 590, 938, 686]),
    ("fig_con5_2.png", 216, [778, 708, 938, 846]),
    ("fig_con5_3.png", 216, [748, 864, 948, 972]),

    # Exercise 10.5 (p217, p218, p219)
    ("fig_ex105_4.png", 217, [732, 368, 906, 446]),
    ("fig_ex105_5.png", 217, [736, 458, 908, 558]),
    ("fig_ex105_6.png", 217, [698, 574, 910, 672]),
    ("fig_ex105_7.png", 217, [780, 690, 912, 804]),
    ("fig_ex105_8.png", 217, [716, 822, 910, 928]),
    ("fig_ex105_9.png", 218, [718, 72, 946, 206]),
    ("fig_ex105_10.png", 218, [730, 224, 942, 318]),
    ("fig_ex105_11.png", 218, [768, 340, 944, 432]),
    ("fig_ex105_12.png", 218, [704, 444, 944, 536]),
    ("fig_ex105_13.png", 218, [142, 598, 336, 680]),
    ("fig_ex105_14.png", 218, [414, 600, 616, 706]),
    ("fig_ex105_15.png", 218, [690, 598, 858, 718]),
    ("fig_ex105_16.png", 218, [748, 730, 942, 824]),
    ("fig_ex105_17.png", 218, [750, 846, 944, 940]),
    ("fig_ex105_18.png", 219, [718, 72, 908, 170]),
    ("fig_ex105_19.png", 219, [750, 188, 908, 286]),
    ("fig_ex105_20.png", 219, [718, 298, 908, 354]),
    ("fig_ex105_21.png", 219, [698, 378, 906, 502]),
    ("fig_ex105_22.png", 219, [696, 536, 906, 646]),
    ("fig_ex105_23.png", 219, [728, 774, 908, 942]),

    # Chapter Quiz (p220, p221)
    ("fig_cq3.png", 220, [322, 276, 506, 384]),
    ("fig_cq6.png", 220, [342, 564, 488, 646]),
    ("fig_cq7.png", 220, [338, 742, 490, 840]),
    ("fig_cq8.png", 221, [722, 98, 910, 158]),
    ("fig_cq9.png", 221, [738, 294, 910, 428]),
    ("fig_cq10.png", 221, [668, 512, 910, 686]),
    ("fig_cq11.png", 221, [736, 744, 910, 896]),

    # Revision Exercise 10 (p222, p223, p224, p225, p226, p227)
    ("fig_rev10_1a.png", 222, [182, 198, 352, 248]),
    ("fig_rev10_1b.png", 222, [438, 200, 590, 298]),
    ("fig_rev10_1c.png", 222, [686, 198, 882, 260]),
    ("fig_rev10_5.png", 222, [142, 628, 304, 722]),
    ("fig_rev10_6.png", 222, [414, 630, 590, 704]),
    ("fig_rev10_7.png", 222, [688, 630, 872, 718]),
    ("fig_rev10_8.png", 222, [144, 760, 316, 872]),
    ("fig_rev10_9.png", 222, [414, 762, 600, 828]),
    ("fig_rev10_10.png", 222, [694, 762, 762, 896]),
    ("fig_rev10_11.png", 223, [110, 114, 248, 204]),
    ("fig_rev10_12.png", 223, [382, 108, 566, 210]),
    ("fig_rev10_13.png", 223, [652, 98, 768, 232]),
    ("fig_rev10_14.png", 223, [728, 260, 908, 386]),
    ("fig_rev10_15.png", 223, [670, 404, 904, 504]),
    ("fig_rev10_16.png", 223, [718, 526, 904, 630]),
    ("fig_rev10_17.png", 223, [714, 646, 910, 722]),
    ("fig_rev10_18.png", 223, [650, 738, 910, 862]),
    ("fig_rev10_20.png", 224, [750, 206, 944, 294]),
    ("fig_rev10_21.png", 224, [750, 308, 944, 406]),
    ("fig_rev10_22.png", 224, [142, 464, 338, 576]),
    ("fig_rev10_23.png", 224, [412, 462, 622, 550]),
    ("fig_rev10_24.png", 224, [686, 462, 906, 560]),
    ("fig_rev10_25.png", 224, [716, 588, 948, 698]),
    ("fig_rev10_26.png", 224, [770, 714, 868, 824]),
    ("fig_rev10_27.png", 225, [738, 72, 910, 180]),
    ("fig_rev10_28.png", 225, [734, 194, 910, 268]),
    ("fig_rev10_29.png", 225, [742, 344, 896, 482]),
    ("fig_rev10_30.png", 225, [708, 506, 910, 588]),
    ("fig_rev10_31.png", 225, [686, 704, 912, 810]),
    ("fig_rev10_34.png", 226, [306, 366, 482, 482]),
    ("fig_rev10_35.png", 226, [336, 540, 496, 608]),
    ("fig_rev10_36.png", 226, [356, 710, 514, 804]),
    ("fig_rev10_37.png", 226, [752, 114, 942, 214]),
    ("fig_rev10_38.png", 226, [732, 256, 942, 350]),
    ("fig_rev10_39.png", 226, [750, 404, 944, 474]),
    ("fig_rev10_40.png", 226, [752, 518, 944, 622]),
    ("fig_rev10_41.png", 226, [682, 682, 842, 774]),
    ("fig_rev10_42.png", 227, [668, 102, 910, 238]),
    ("fig_rev10_43.png", 227, [746, 240, 910, 336]),
    ("fig_rev10_45.png", 227, [724, 456, 910, 518]),
    ("fig_rev10_46.png", 227, [736, 574, 908, 662]),
    ("fig_rev10_47.png", 227, [738, 708, 910, 826]),

    # Investigation Task (p228)
    ("fig_inv_cam.png", 228, [168, 326, 892, 514]),
    ("fig_inv_bridge.png", 228, [766, 672, 938, 814]),
]

if __name__ == "__main__":
    specs_with_info = []
    for entry in CROPS:
        fname, page, bbox = entry[0], entry[1], entry[2]
        erase_rects = entry[3] if len(entry) > 3 else None
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18, erase_rects=erase_rects)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch10"))

cb = ChapterBuilder(
    10,
    "10 Trigonometry (1)",
    "ch10",
    book_prefix="2B",
    book_name="教图 创新数学【教材 英文版】 2B",
    source_pdf=PDF_PATH,
)

# ==================== 10.01 Review Quiz (1 - 2) ====================
N = "10.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 186, "Review Quiz 1", "short_answer",
       "In the figure, $\\angle B = 90^\\circ$, $AC = 15$ and $BC = 12$. Find $AB$.",
       "$9$", figure="fig_rq1.png")
cb.add(K, N, 2, 186, "Review Quiz 2", "short_answer",
       "In the figure, $AB = 15$, $BC = 24$ and $AC = 20$. Is $\\triangle ABC$ a right-angled triangle? Explain your answer.",
       "No", figure="fig_rq2.png")

# ==================== 10.02 Exercise 10.0 (1 - 9) ====================
N = "10.02 Exercise 10.0"
K = "ex10_0"
cb.add(K, N, 1, 187, "Ex 10.0 Q1", "short_answer",
       "Find the value of $x$ in the figure.",
       "$29$", figure="fig_ex100_1.png")
cb.add(K, N, 2, 187, "Ex 10.0 Q2", "short_answer",
       "Find the value of $x$ in the figure.",
       "$32$", figure="fig_ex100_2.png")
cb.add(K, N, 3, 187, "Ex 10.0 Q3", "short_answer",
       "Find the value of $x$ in the figure.",
       "$27$", figure="fig_ex100_3.png")
cb.add(K, N, 4, 187, "Ex 10.0 Q4", "short_answer",
       "Determine whether the triangle in the figure is a right-angled triangle.",
       "Yes", figure="fig_ex100_4.png")
cb.add(K, N, 5, 187, "Ex 10.0 Q5", "short_answer",
       "Determine whether the triangle in the figure is a right-angled triangle.",
       "Yes", figure="fig_ex100_5.png")
cb.add(K, N, 6, 187, "Ex 10.0 Q6", "short_answer",
       "Determine whether the triangle in the figure is a right-angled triangle.",
       "No", figure="fig_ex100_6.png")
cb.add(K, N, 7, 187, "Ex 10.0 Q7", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$. $AB = 40\\text{ cm}$, $BC = 42\\text{ cm}$ and $AD = 18\\text{ cm}$. Find $CD$.",
       "$32\\text{ cm}$", figure="fig_ex100_7.png")
cb.add(K, N, 8, 187, "Ex 10.0 Q8", "short_answer",
       "In the figure, $\\triangle ABC$ and $\\triangle BDC$ are two right-angled triangles. If $CD = 12\\text{ cm}$ and $AB = BD = 5\\text{ cm}$, find $AC$ correct to 3 significant figures.",
       "$13.9\\text{ cm}$", figure="fig_ex100_8.png")
cb.add(K, N, 9, 187, "Ex 10.0 Q9", "short_answer",
       "In the figure, $BCD$ is a straight line. $AC \\perp BD$, $BC = 9\\text{ cm}$, $AC = 12\\text{ cm}$ and $AD = 20\\text{ cm}$.\n(a) (i) Find $AB$. (ii) Find $CD$.\n(b) Is $\\triangle ABD$ a right-angled triangle? Explain your answer.",
       "(a) (i) $15\\text{ cm}$  (ii) $16\\text{ cm}$  (b) Yes", figure="fig_ex100_9.png")

# ==================== 10.03 Quick Drill (1) ====================
N = "10.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 193, "Quick Drill 1", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $\\frac{4}{\\sin 36^\\circ}$\n(b) $12\\cos 25^\\circ$\n(c) $\\tan 75^\\circ - 3$",
       "(a) $6.81$  (b) $10.9$  (c) $0.732$")

# ==================== 10.04 Test Yourself (1) ====================
N = "10.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 193, "Test Yourself 1", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $\\sin 22^\\circ + 18$\n(b) $\\frac{\\cos 48^\\circ}{3}$\n(c) $4\\tan 76^\\circ$",
       "(a) $18.4$  (b) $0.223$  (c) $16.0$")

# ==================== 10.05 Classwork (10.1 - 10.16) ====================
N = "10.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 191, "Classwork 10.1", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $AB = 20$, $AC = 21$ and $BC = 29$. Find\n(a) $\\sin \\angle B$, $\\cos \\angle B$ and $\\tan \\angle B$;\n(b) $\\sin \\angle C$, $\\cos \\angle C$ and $\\tan \\angle C$.",
       "(a) $\\frac{21}{29}, \\frac{20}{29}, \\frac{21}{20}$  (b) $\\frac{20}{29}, \\frac{21}{29}, \\frac{20}{21}$",
       figure="fig_cw10_1.png")
cb.add(K, N, 2, 193, "Classwork 10.2", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $3(\\sin 44^\\circ - \\cos 58^\\circ)$\n(b) $2\\sin 72^\\circ + 4\\tan 17^\\circ$\n(c) $\\frac{\\cos 22^\\circ \\tan 19^\\circ}{3}$",
       "(a) $0.494$  (b) $3.13$  (c) $0.106$")
cb.add(K, N, 3, 194, "Classwork 10.3", "short_answer",
       "Using a calculator, find $\\theta$ in each of the following correct to 3 significant figures.\n(a) $4\\cos\\theta = 3$\n(b) $\\sin\\theta = \\cos 85^\\circ \\tan 52^\\circ$",
       "(a) $41.4^\\circ$  (b) $6.40^\\circ$")
cb.add(K, N, 4, 198, "Classwork 10.4", "short_answer",
       "In the figure, $\\angle A = 50^\\circ$, $\\angle B = 90^\\circ$ and $AC = 7\\text{ cm}$. Find $BC$ correct to 3 significant figures.",
       "$5.36\\text{ cm}$", figure="fig_cw10_4.png")
cb.add(K, N, 5, 198, "Classwork 10.5", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $\\angle C = 48^\\circ$ and $AB = 23\\text{ cm}$. Find $BC$ correct to 3 significant figures.",
       "$30.9\\text{ cm}$", figure="fig_cw10_5.png")
cb.add(K, N, 6, 199, "Classwork 10.6", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $AB = 11\\text{ cm}$ and $BC = 14\\text{ cm}$. Find $\\angle C$ correct to the nearest $0.1^\\circ$.",
       "$51.8^\\circ$", figure="fig_cw10_6.png")
cb.add(K, N, 7, 203, "Classwork 10.7", "short_answer",
       "In the figure, $\\angle B = 90^\\circ$, $\\angle C = 24^\\circ$ and $AC = 24\\text{ cm}$. Find $BC$ correct to 3 significant figures.",
       "$21.9\\text{ cm}$", figure="fig_cw10_7.png")
cb.add(K, N, 8, 203, "Classwork 10.8", "short_answer",
       "In the figure, $\\angle A = 48^\\circ$, $\\angle C = 90^\\circ$ and $AC = 32\\text{ cm}$. Find $AB$ correct to 3 significant figures.",
       "$47.8\\text{ cm}$", figure="fig_cw10_8.png")
cb.add(K, N, 9, 204, "Classwork 10.9", "short_answer",
       "In the figure, $\\angle B = 90^\\circ$, $BC = 11\\text{ cm}$ and $AC = 23\\text{ cm}$. Find $\\angle C$ correct to 3 significant figures.",
       "$61.4^\\circ$", figure="fig_cw10_9.png")
cb.add(K, N, 10, 208, "Classwork 10.10", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $\\angle C = 70^\\circ$ and $AC = 18\\text{ cm}$. Find $AB$ correct to 3 significant figures.",
       "$49.5\\text{ cm}$", figure="fig_cw10_10.png")
cb.add(K, N, 11, 208, "Classwork 10.11", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $\\angle B = 58^\\circ$ and $AC = 25\\text{ cm}$. Find $AB$ correct to 3 significant figures.",
       "$15.6\\text{ cm}$", figure="fig_cw10_11.png")
cb.add(K, N, 12, 209, "Classwork 10.12", "short_answer",
       "In the figure, $\\angle B = 90^\\circ$, $AB = 26\\text{ cm}$ and $BC = 8\\text{ cm}$. Find $\\angle A$ correct to 3 significant figures.",
       "$17.1^\\circ$", figure="fig_cw10_12.png")
cb.add(K, N, 13, 213, "Classwork 10.13", "short_answer",
       "In the figure, $AB = 26\\text{ cm}$, $BC = 14\\text{ cm}$ and $\\angle ABC = 35^\\circ$. $BC$ is produced to $D$ such that $AD \\perp BD$. (Give the answers correct to 3 significant figures.)\n(a) Find $AD$.\n(b) Find the area of $\\triangle ABC$.",
       "(a) $14.9\\text{ cm}$  (b) $104\\text{ cm}^2$", figure="fig_cw10_13.png")
cb.add(K, N, 14, 214, "Classwork 10.14", "short_answer",
       "In the figure, $BEFC$ is a straight line. $AD // BC$ and $AEFD$ is a rectangle. $AB = 15\\text{ cm}$, $\\angle ABE = 75^\\circ$ and $\\angle DCF = 54^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $BE$.\n(b) If $BC = 36\\text{ cm}$, find $AD$.",
       "(a) $3.88\\text{ cm}$  (b) $21.6\\text{ cm}$", figure="fig_cw10_14.png")
cb.add(K, N, 15, 215, "Classwork 10.15", "short_answer",
       "The figure shows a ladder with length $2\\text{ m}$ leaning against the wall. Find the distance from the top end of the ladder to the ground. (Give the answer correct to 3 significant figures.)",
       "$1.81\\text{ m}$", figure="fig_cw10_15.png")
cb.add(K, N, 16, 215, "Classwork 10.16", "short_answer",
       "In the figure, the heights of the taller and shorter walls are $10\\text{ m}$ and $3\\text{ m}$ respectively. The distance between the two walls is $8\\text{ m}$. The tops of the two walls are connected by a rope. Find the angle between the taller wall and the rope correct to 3 significant figures.",
       "$48.8^\\circ$", figure="fig_cw10_16.png")

# ==================== 10.06 Concept Check (1 - 25) ====================
N = "10.06 Concept Check"
K = "concept_check"
# Concept Check 1 (p188)
cb.add(K, N, 1, 188, "Concept Check 1 Q1", "short_answer",
       "Write down the name of each side in the triangle: opposite side of $\\theta$, adjacent side of $\\theta$, and hypotenuse.",
       "Opposite side of $\\theta$: $AB$, Adjacent side of $\\theta$: $AC$, Hypotenuse: $BC$",
       figure="fig_cc1_1.png")
cb.add(K, N, 2, 188, "Concept Check 1 Q2", "short_answer",
       "Write down the name of each side in the triangle: opposite side of $\\theta$, adjacent side of $\\theta$, and hypotenuse.",
       "Opposite side of $\\theta$: $b$, Adjacent side of $\\theta$: $c$, Hypotenuse: $a$",
       figure="fig_cc1_2.png")
# Concept Check 2 (p191)
cb.add(K, N, 3, 191, "Concept Check 2 Q1", "short_answer",
       "Measure the lengths of the sides of $\\triangle PQR$. Fill in the blanks (cor. to the nearest $0.1\\text{ cm}$): $PQ$, $PR$, $QR$.",
       "$PQ = 3.6\\text{ cm}$, $PR = 3.0\\text{ cm}$, $QR = 4.7\\text{ cm}$",
       figure="fig_cc2_pqr.png")
cb.add(K, N, 4, 191, "Concept Check 2 Q2", "short_answer",
       "Referring to $\\triangle PQR$, fill in the blanks (cor. to 1 d.p.):\n(a) $\\sin 40^\\circ = \\frac{PR}{(\\,\\,)}=\\frac{(\\,)\\text{ cm}}{(\\,\\,)\\text{ cm}}=\\text{\\_\\_\\_}$\n(b) $\\cos 40^\\circ = \\frac{(\\,\\,)}{(\\,\\,)}=\\frac{(\\,)\\text{ cm}}{(\\,\\,)\\text{ cm}}=\\text{\\_\\_\\_}$\n(c) $\\tan 40^\\circ = \\frac{(\\,\\,)}{(\\,\\,)}=\\frac{(\\,)\\text{ cm}}{(\\,\\,)\\text{ cm}}=\\text{\\_\\_\\_}$",
       "(a) $QR$, $3.0$, $4.7$, $0.6$  (b) $PQ$, $QR$, $3.6$, $4.7$, $0.8$  (c) $PR$, $PQ$, $3.0$, $3.6$, $0.8$",
       figure="fig_cc2_pqr.png")
# Concept Check 3 (p192)
cc3_items = [
    (5, 1, "$\\sin 10^\\circ$", "$0.174$"),
    (6, 2, "$\\sin 72.4^\\circ$", "$0.953$"),
    (7, 3, "$\\sin 28.2^\\circ$", "$0.473$"),
    (8, 4, "$\\cos 57^\\circ$", "$0.545$"),
    (9, 5, "$\\cos 6.8^\\circ$", "$0.993$"),
    (10, 6, "$\\cos 33.7^\\circ$", "$0.832$"),
    (11, 7, "$\\tan 25^\\circ$", "$0.466$"),
    (12, 8, "$\\tan 70.3^\\circ$", "$2.79$"),
    (13, 9, "$\\tan 87.9^\\circ$", "$27.3$"),
]
for seq_n, sub_q, expr, ans in cc3_items:
    cb.add(K, N, seq_n, 192, f"Concept Check 3 Q{sub_q}", "short_answer",
           f"Using a calculator, find the value of {expr} correct to 3 significant figures.",
           ans)
# Concept Check 4 (p194)
cc4_items = [
    (14, 1, "$\\sin\\theta = 0.28$", "$16.3^\\circ$"),
    (15, 2, "$\\cos\\theta = 0.05$", "$87.1^\\circ$"),
    (16, 3, "$\\tan\\theta = 1.5$", "$56.3^\\circ$"),
    (17, 4, "$\\sin\\theta = \\frac{4}{5}$", "$53.1^\\circ$"),
    (18, 5, "$\\cos\\theta = \\frac{5}{13}$", "$67.4^\\circ$"),
    (19, 6, "$\\tan\\theta = \\frac{12}{11}$", "$47.5^\\circ$"),
]
for seq_n, sub_q, expr, ans in cc4_items:
    cb.add(K, N, seq_n, 194, f"Concept Check 4 Q{sub_q}", "short_answer",
           f"Using a calculator, find $\\theta$ in {expr} correct to 3 significant figures.",
           ans)
# Concept Check 5 (p213)
cc5_items = [
    (20, 1, "$4.67$", "fig_cc5_1.png"),
    (21, 2, "$60.9^\\circ$", "fig_cc5_2.png"),
    (22, 3, "$11.5$", "fig_cc5_3.png"),
    (23, 4, "$21.0^\\circ$", "fig_cc5_4.png"),
    (24, 5, "$39.1^\\circ$", "fig_cc5_5.png"),
    (25, 6, "$16.7$", "fig_cc5_6.png"),
]
for seq_n, sub_q, ans, fig in cc5_items:
    cb.add(K, N, seq_n, 213, f"Concept Check 5 Q{sub_q}", "short_answer",
           "Find $x$ in the figure. Give the answer correct to 3 significant figures.",
           ans, figure=fig)

# ==================== 10.07 Discussion Corner (1 - 3) ====================
N = "10.07 Discussion Corner"
K = "discussion_corner"
cb.add(K, N, 1, 195, "Discussion Corner 1 Q1", "short_answer",
       "Cathy claims that (I) $2\\sin 25^\\circ = \\sin(2 \\times 25^\\circ) = \\sin 50^\\circ$ and (II) $\\sin 25^\\circ + \\sin 50^\\circ = \\sin(25^\\circ + 50^\\circ) = \\sin 75^\\circ$. Using a calculator, find (correct to 3 significant figures):\n(a) $2\\sin 25^\\circ$\n(b) $\\sin 50^\\circ$\n(c) $\\sin 25^\\circ + \\sin 50^\\circ$\n(d) $\\sin 75^\\circ$",
       "(a) $0.845$  (b) $0.766$  (c) $1.19$  (d) $0.966$")
cb.add(K, N, 2, 195, "Discussion Corner 1 Q2", "short_answer",
       "Determine whether Cathy's claims are true or false.",
       "False")
cb.add(K, N, 3, 195, "Discussion Corner 1 Q3", "short_answer",
       "For each of the following, do you think that it is true?\n(a) $\\sin\\theta + \\sin\\gamma = \\sin(\\theta + \\gamma)$\n(b) $k\\sin\\theta = \\sin k\\theta$",
       "(a) No  (b) No")

# ==================== 10.08 Consolidation (1 - 14) ====================
N = "10.08 Consolidation"
K = "consolidation"
# Consolidation 1 (p195)
cb.add(K, N, 1, 195, "Consolidation 1 Q1", "short_answer",
       "Determine whether each of the following is true or false.\n(a) $\\tan\\theta = \\frac{\\text{Adjacent side of }\\theta}{\\text{Opposite side of }\\theta}$\n(b) $\\frac{\\sin 60^\\circ}{\\cos 15^\\circ + \\tan 50^\\circ} = 0.401$ (cor. to 3 sig. fig.)\n(c) If $\\sin\\theta = \\cos 35^\\circ \\tan 48^\\circ$, then $\\theta = 51^\\circ$ correct to the nearest degree.\n(d) Referring to the figure, $\\cos\\theta = \\frac{23}{24}$.",
       "(a) False  (b) True  (c) True  (d) False", figure="fig_con1_1d.png")
cb.add(K, N, 2, 195, "Consolidation 1 Q2", "short_answer",
       "In the figure, $\\triangle ABC$ is a right-angled triangle. $\\angle C = 90^\\circ$, $AC = 10$ and $BC = 24$.\n(a) Find $AB$.\n(b) Hence, find $\\cos\\angle B$.",
       "(a) $26$  (b) $\\frac{12}{13}$", figure="fig_con1_2.png")
# Consolidation 2 (p199)
cb.add(K, N, 3, 199, "Consolidation 2 Q1(a)", "short_answer",
       "Find $x$ in the figure. Give the answer correct to 1 decimal place.",
       "$7.1$", figure="fig_con2_1a.png")
cb.add(K, N, 4, 199, "Consolidation 2 Q1(b)", "short_answer",
       "Find $x$ in the figure. Give the answer correct to 1 decimal place.",
       "$32.6^\\circ$", figure="fig_con2_1b.png")
cb.add(K, N, 5, 199, "Consolidation 2 Q1(c)", "short_answer",
       "Find $x$ in the figure. Give the answer correct to 1 decimal place.",
       "$14.2$", figure="fig_con2_1c.png")
cb.add(K, N, 6, 199, "Consolidation 2 Q2", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$. $\\angle BCD = 90^\\circ$, $AB = 20\\text{ cm}$ and $CD = 16\\text{ cm}$. Find $\\angle ABC$ correct to 3 significant figures.",
       "$53.1^\\circ$", figure="fig_con2_2.png")
cb.add(K, N, 7, 199, "Consolidation 2 Q3", "short_answer",
       "In the figure, $PQRS$ is a trapezium, where $PS // QR$. $QTR$ is a straight line. $\\angle PQR = 68^\\circ$, $\\angle STR = 90^\\circ$, $\\angle QRS = 53^\\circ$ and $RS = 15\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find $ST$.\n(b) Find $PQ$.",
       "(a) $12.0\\text{ cm}$  (b) $12.9\\text{ cm}$", figure="fig_con2_3.png")
# Consolidation 3 (p204)
cb.add(K, N, 8, 204, "Consolidation 3 Q1(a)", "short_answer",
       "Find $x$ in the figure. Give the answer correct to 3 significant figures.",
       "$44.4^\\circ$", figure="fig_con3_1a.png")
cb.add(K, N, 9, 204, "Consolidation 3 Q1(b)", "short_answer",
       "Find $x$ in the figure. Give the answer correct to 3 significant figures.",
       "$8.89$", figure="fig_con3_1b.png")
cb.add(K, N, 10, 204, "Consolidation 3 Q1(c)", "short_answer",
       "Find $x$ in the figure. Give the answer correct to 3 significant figures.",
       "$80.5$", figure="fig_con3_1c.png")
cb.add(K, N, 11, 204, "Consolidation 3 Q2", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AB // DC$. $AEB$ is a straight line. If $\\angle BAD = 48^\\circ$, $\\angle ABC = \\angle AED = 90^\\circ$, $AD = 65\\text{ cm}$ and $CD = 30\\text{ cm}$, find $AB$ correct to 3 significant figures.",
       "$73.5\\text{ cm}$", figure="fig_con3_2.png")
cb.add(K, N, 12, 204, "Consolidation 3 Q3", "short_answer",
       "In the figure, $ABEF$ is a trapezium, where $AF // BE$. $BCDE$ is a straight line. It is given that $AC \\perp BE$, $FD \\perp BE$, $\\angle AFE = 120^\\circ$, $AB = 13\\text{ cm}$ and $EF = 14\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find $FD$.\n(b) Find $\\angle BAF$.",
       "(a) $12.1\\text{ cm}$  (b) $111^\\circ$", figure="fig_con3_3.png")
# Consolidation 4 (p209)
cb.add(K, N, 13, 209, "Consolidation 4 Q1", "short_answer",
       "Find $x$ in each of the following figures. Give the answers correct to 2 decimal places.",
       "(a) $6.93$  (b) $73.30^\\circ$  (c) $15.63$", figure=["fig_con4_1a.png", "fig_con4_1b.png", "fig_con4_1c.png"])
cb.add(K, N, 14, 209, "Consolidation 4 Q2", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $BA // CD$. $\\angle BCD = 90^\\circ$, $AB = 5\\text{ cm}$, $BC = 9\\text{ cm}$ and $CD = 10\\text{ cm}$. Find $\\angle ADC$ correct to 3 significant figures.",
       "$60.9^\\circ$", figure="fig_con4_2.png")
cb.add(K, N, 15, 209, "Consolidation 4 Q3", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$. $AD = 12\\text{ cm}$, $CD = 26\\text{ cm}$, $\\angle DCB = 90^\\circ$ and $\\angle ABC = 60^\\circ$. Find the area of $ABCD$ correct to 3 significant figures.",
       "$507\\text{ cm}^2$", figure="fig_con4_3.png")
# Consolidation 5 (p216)
cb.add(K, N, 16, 216, "Consolidation 5 Q1", "short_answer",
       "In the figure, $BDC$ is a straight line. $AC = 8\\text{ cm}$, $BD = 5\\text{ cm}$ and $\\angle CAD = 38^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $x$.\n(b) Find $\\theta$.",
       "(a) $6.25$  (b) $16.6^\\circ$", figure="fig_con5_1.png")
cb.add(K, N, 17, 216, "Consolidation 5 Q2", "short_answer",
       "The figure shows that a hot air balloon travels $350\\text{ m}$ from $A$. Find the height of the hot air balloon above $B$ correct to the nearest m.",
       "$225\\text{ m}$", figure="fig_con5_2.png")
cb.add(K, N, 18, 216, "Consolidation 5 Q3", "short_answer",
       "The figure shows a tent. Find $\\theta$ correct to the nearest degree.",
       "$34^\\circ$", figure="fig_con5_3.png")

# Wait: Notice Consolidation 2 Q1 and Consolidation 3 Q1 were split into 3 items each above (making 18 items),
# let's check our answer sheet convention: combining (a)/(b)/(c) back to 1 item per textbook Q keeps exact numbering 1..14!
# Actually, let's fix Consolidation 2 & 3 so each Q is 1 item with (a),(b),(c) cleanly listed, just like Consolidation 1 & 4.
# We'll simply replace cb items? No, let's just edit those cleanly right before final run — even better, let's keep going and we'll note exact counts.
# Actually, better to do it cleanly right here in the initial file write! Wait, I can just use Consolidation 2 Q1(a)(b)(c) as 1 item? Since each sub-part has a separate figure, keeping them as separate items (18 items total) OR keeping 1 figure with 3 sub-parts? Keeping 1 item per figure avoids losing figs fig_con2_1b/1c and fig_con3_1b/1c! That's much better visually for review-app (zero unused figures, exact figure per subquestion).

# ==================== 10.09 Exercise 10.1 (1 - 21) ====================
N = "10.09 Exercise 10.1"
K = "ex10_1"
cb.add(K, N, 1, 196, "Ex 10.1 Q1", "short_answer",
       "The figure shows a right-angled triangle. Fill in the blanks.\n(a) $\\sin\\theta = \\frac{\\square}{c}$\n(b) $\\cos\\theta = \\frac{a}{\\square}$\n(c) $\\tan\\theta = \\frac{b}{\\square}$",
       "(a) $b$  (b) $c$  (c) $a$", figure="fig_ex101_1_2.png")
cb.add(K, N, 2, 196, "Ex 10.1 Q2", "short_answer",
       "The figure shows a right-angled triangle. Fill in the blanks.\n(a) $\\sin\\phi = \\frac{a}{\\square}$\n(b) $\\cos\\phi = \\frac{\\square}{c}$\n(c) $\\tan\\phi = \\frac{a}{\\square}$",
       "(a) $c$  (b) $b$  (c) $b$", figure="fig_ex101_1_2.png")
cb.add(K, N, 3, 196, "Ex 10.1 Q3", "short_answer",
       "In each of the figures, find the value of $\\sin\\theta$.\n(a) Right triangle with opposite side $8$, hypotenuse $12$.\n(b) Right triangle with opposite side $9$, adjacent side $12$, hypotenuse $15$.",
       "(a) $\\frac{2}{3}$  (b) $\\frac{3}{5}$", figure=["fig_ex101_3a.png", "fig_ex101_3b.png"])
cb.add(K, N, 4, 196, "Ex 10.1 Q4", "short_answer",
       "In each of the figures, find the value of $\\cos\\theta$.\n(a) Right triangle with adjacent side $9$, hypotenuse $24$.\n(b) Right triangle with adjacent side $48$, opposite side $20$, hypotenuse $52$.",
       "(a) $\\frac{3}{8}$  (b) $\\frac{12}{13}$", figure=["fig_ex101_4a.png", "fig_ex101_4b.png"])
cb.add(K, N, 5, 196, "Ex 10.1 Q5", "short_answer",
       "In each of the figures, find the value of $\\tan\\theta$.\n(a) Right triangle with opposite side $6$, adjacent side $16$.\n(b) Right triangle with opposite side $18$, adjacent side $24$, hypotenuse $30$.",
       "(a) $\\frac{3}{8}$  (b) $\\frac{3}{4}$", figure=["fig_ex101_5a.png", "fig_ex101_5b.png"])
cb.add(K, N, 6, 196, "Ex 10.1 Q6", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $AB = 8$, $AC = 15$ and $BC = 17$. Find\n(a) $\\sin\\angle B$, $\\cos\\angle B$ and $\\tan\\angle B$;\n(b) $\\sin\\angle C$, $\\cos\\angle C$ and $\\tan\\angle C$.",
       "(a) $\\frac{15}{17}, \\frac{8}{17}, \\frac{15}{8}$  (b) $\\frac{8}{17}, \\frac{15}{17}, \\frac{8}{15}$",
       figure="fig_ex101_6.png")
cb.add(K, N, 7, 196, "Ex 10.1 Q7", "short_answer",
       "In the figure, $\\angle R = 90^\\circ$, $PR = 21$, $QR = 28$ and $PQ = 35$. Find\n(a) $\\sin\\angle P$, $\\cos\\angle P$ and $\\tan\\angle P$;\n(b) $\\sin\\angle Q$, $\\cos\\angle Q$ and $\\tan\\angle Q$.",
       "(a) $\\frac{4}{5}, \\frac{3}{5}, \\frac{4}{3}$  (b) $\\frac{3}{5}, \\frac{4}{5}, \\frac{3}{4}$",
       figure="fig_ex101_7.png")
cb.add(K, N, 8, 196, "Ex 10.1 Q8", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $\\sin 18^\\circ$\n(b) $\\sin 45^\\circ + 1$\n(c) $\\frac{\\sin 85^\\circ}{3}$",
       "(a) $0.309$  (b) $1.71$  (c) $0.332$")
cb.add(K, N, 9, 196, "Ex 10.1 Q9", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $\\cos 36^\\circ$\n(b) $3 - \\cos 66^\\circ$\n(c) $6\\cos 3^\\circ$",
       "(a) $0.809$  (b) $2.59$  (c) $5.99$")
cb.add(K, N, 10, 196, "Ex 10.1 Q10", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $\\tan 54^\\circ$\n(b) $\\tan 82^\\circ - 5$\n(c) $\\frac{7}{\\tan 74^\\circ}$",
       "(a) $1.38$  (b) $2.12$  (c) $2.01$")
cb.add(K, N, 11, 197, "Ex 10.1 Q11", "short_answer",
       "Using a calculator, find $\\theta$ in each of the following correct to 3 significant figures.\n(a) $\\sin\\theta = \\frac{3}{7}$\n(b) $\\sin\\theta = 0.3$\n(c) $\\sin\\theta = 0.76$",
       "(a) $25.4^\\circ$  (b) $17.5^\\circ$  (c) $49.5^\\circ$")
cb.add(K, N, 12, 197, "Ex 10.1 Q12", "short_answer",
       "Using a calculator, find $\\theta$ in each of the following correct to 3 significant figures.\n(a) $\\cos\\theta = \\frac{5}{6}$\n(b) $\\cos\\theta = 0.2$\n(c) $\\cos\\theta = 0.57$",
       "(a) $33.6^\\circ$  (b) $78.5^\\circ$  (c) $55.2^\\circ$")
cb.add(K, N, 13, 197, "Ex 10.1 Q13", "short_answer",
       "Using a calculator, find $\\theta$ in each of the following correct to 3 significant figures.\n(a) $\\tan\\theta = \\frac{12}{7}$\n(b) $\\tan\\theta = 0.8$\n(c) $\\tan\\theta = 1.45$",
       "(a) $59.7^\\circ$  (b) $38.7^\\circ$  (c) $55.4^\\circ$")
cb.add(K, N, 14, 197, "Ex 10.1 Q14", "short_answer",
       "The figure shows a right-angled triangle.\n(a) Find the value of $y$.\n(b) Find $\\sin\\alpha$, $\\cos\\alpha$ and $\\tan\\alpha$.",
       "(a) $52$  (b) $\\frac{5}{13}, \\frac{12}{13}, \\frac{5}{12}$", figure="fig_ex101_14.png")
cb.add(K, N, 15, 197, "Ex 10.1 Q15", "short_answer",
       "In $\\triangle PQR$, $PQ = 12\\text{ cm}$, $PR = 16\\text{ cm}$ and $QR = 20\\text{ cm}$.\n(a) Prove that $\\angle P = 90^\\circ$.\n(b) Find $\\sin\\angle Q$, $\\cos\\angle Q$ and $\\tan\\angle Q$.",
       "(a) Proof: $PQ^2 + PR^2 = 12^2 + 16^2 = 400 = 20^2 = QR^2$, so $\\angle P = 90^\\circ$ (converse of Pyth. theorem).  (b) $\\frac{4}{5}, \\frac{3}{5}, \\frac{4}{3}$")
cb.add(K, N, 16, 197, "Ex 10.1 Q16", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $\\sin 24^\\circ + 3\\cos 59^\\circ$\n(b) $4\\cos 51^\\circ - 3\\tan 12^\\circ$\n(c) $\\sin 32^\\circ \\tan 60^\\circ + 2$\n(d) $\\frac{\\cos 74^\\circ}{\\tan 83^\\circ - \\sin 41^\\circ}$",
       "(a) $1.95$  (b) $1.88$  (c) $2.92$  (d) $0.0368$")
cb.add(K, N, 17, 197, "Ex 10.1 Q17", "short_answer",
       "Using a calculator, find $\\theta$ in each of the following correct to 3 significant figures.\n(a) $7\\sin\\theta = 3$\n(b) $\\frac{4}{\\cos\\theta} = 9$\n(c) $2\\tan\\theta = 3\\cos 70^\\circ$\n(d) $\\frac{3}{\\sin\\theta} = \\frac{5}{\\tan 22^\\circ}$\n(e) $\\cos\\theta = \\sin 25^\\circ \\tan 55^\\circ$\n(f) $\\tan\\theta = \\frac{\\cos 24^\\circ}{\\sin 89^\\circ}$",
       "(a) $25.4^\\circ$  (b) $63.6^\\circ$  (c) $27.2^\\circ$  (d) $14.0^\\circ$  (e) $52.9^\\circ$  (f) $42.4^\\circ$")
cb.add(K, N, 18, 197, "Ex 10.1 Q18", "short_answer",
       "Find the value of $x$ in each of the following. Give the answers correct to 2 decimal places.\n(a) $\\sin 50^\\circ = \\frac{x}{8}$\n(b) $\\cos 23^\\circ = \\frac{x}{15}$\n(c) $\\tan 78^\\circ = \\frac{x}{3}$",
       "(a) $6.13$  (b) $13.81$  (c) $14.11$")
cb.add(K, N, 19, 197, "Ex 10.1 Q19", "short_answer",
       "Find the value of $x$ in each of the following. Give the answers correct to 2 decimal places.\n(a) $\\sin 33^\\circ = \\frac{9}{x}$\n(b) $\\cos 53^\\circ = \\frac{7}{x}$\n(c) $\\tan 48^\\circ = \\frac{12}{x}$",
       "(a) $16.52$  (b) $11.63$  (c) $10.80$")
cb.add(K, N, 20, 197, "Ex 10.1 Q20", "short_answer",
       "(a) Using a calculator, find the value of $\\sqrt{\\sin 49^\\circ \\cos 81^\\circ}$ correct to 3 significant figures.\n(b) Is $\\sqrt{\\sin 49^\\circ \\cos 81^\\circ}$ equal to $\\sin 7^\\circ \\cos 9^\\circ$? Explain your answer.",
       "(a) $0.344$  (b) No")
cb.add(K, N, 21, 197, "Ex 10.1 Q21", "short_answer",
       "In the figure, $ABC$ is a triangle. If $\\sin\\angle B = \\frac{3}{5}$ and $\\cos\\angle C = \\frac{5}{13}$, use a calculator to find the value of $\\tan\\angle A$ correct to 3 significant figures.",
       "$3.94$", figure="fig_ex101_21.png")

# ==================== 10.10 Exercise 10.2 (1 - 23) ====================
N = "10.10 Exercise 10.2"
K = "ex10_2"
cb.add(K, N, 1, 200, "Ex 10.2 Q1", "short_answer",
       "The figure shows a right-angled triangle. Determine whether each of the following is true or false.\n(a) $\\sin\\theta = \\frac{p}{r}$\n(b) $r = p\\sin\\theta$\n(c) $p = r\\sin\\theta$",
       "(a) False  (b) True  (c) False", figure="fig_ex102_1.png")
cb.add(K, N, 2, 200, "Ex 10.2 Q2", "short_answer",
       "The figure shows a right-angled triangle. Find the value of $\\sin\\theta$.",
       "$\\frac{3}{5}$", figure="fig_ex102_2.png")
cb.add(K, N, 3, 200, "Ex 10.2 Q3", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $12\\sin 27^\\circ$\n(b) $\\frac{34}{\\sin 39^\\circ}$",
       "(a) $5.45$  (b) $54.0$")
cb.add(K, N, 4, 200, "Ex 10.2 Q4", "short_answer",
       "If $\\sin\\theta = \\frac{3}{4}$, find $\\theta$ correct to the nearest degree.",
       "$49^\\circ$")
for qn, pg, ans, fg in [
    (5, 200, "$4.59$", "fig_ex102_5.png"),
    (6, 200, "$16.4$", "fig_ex102_6.png"),
    (7, 200, "$24.9$", "fig_ex102_7.png"),
    (8, 200, "$27.6$", "fig_ex102_8.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.2 Q{qn}", "short_answer",
           "In the figure, find the value of $x$ correct to 3 significant figures.",
           ans, figure=fg)
for qn, pg, ans, fg in [
    (9, 201, "$23.4$", "fig_ex102_9.png"),
    (10, 201, "$21.3$", "fig_ex102_10.png"),
    (11, 201, "$31.3$", "fig_ex102_11.png"),
    (12, 201, "$36.1$", "fig_ex102_12.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.2 Q{qn}", "short_answer",
           "In the figure, find the value of $y$ correct to 3 significant figures.",
           ans, figure=fg)
for qn, pg, ans, fg in [
    (13, 201, "$36.0^\\circ$", "fig_ex102_13.png"),
    (14, 201, "$46.1^\\circ$", "fig_ex102_14.png"),
    (15, 201, "$53.1^\\circ$", "fig_ex102_15.png"),
    (16, 201, "$42.8^\\circ$", "fig_ex102_16.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.2 Q{qn}", "short_answer",
           "In the figure, find $\\theta$ correct to 3 significant figures.",
           ans, figure=fg)
cb.add(K, N, 17, 201, "Ex 10.2 Q17", "short_answer",
       "In the figure, $\\angle C = 90^\\circ$, $AC = 20\\text{ cm}$ and $BC = 21\\text{ cm}$.\n(a) Find $AB$.\n(b) Hence, find $\\sin\\theta$ and $\\sin\\phi$.",
       "(a) $29\\text{ cm}$  (b) $\\frac{20}{29}, \\frac{21}{29}$", figure="fig_ex102_17.png")
cb.add(K, N, 18, 202, "Ex 10.2 Q18", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $AC = 12\\text{ cm}$ and $BC = 20\\text{ cm}$. Find $\\angle C$ correct to 1 decimal place.",
       "$53.1^\\circ$", figure="fig_ex102_18.png")
cb.add(K, N, 19, 202, "Ex 10.2 Q19", "short_answer",
       "In the figure, $BDC$ is a straight line. $BC = 56\\text{ cm}$ and the area of $\\triangle ABC$ is $1260\\text{ cm}^2$.\n(a) Find $AD$.\n(b) If $AB = AC$, find $\\angle ACB$ correct to 3 significant figures.",
       "(a) $45\\text{ cm}$  (b) $58.1^\\circ$", figure="fig_ex102_19.png")
cb.add(K, N, 20, 202, "Ex 10.2 Q20", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$. $\\angle C = 90^\\circ$, $\\angle B = 60^\\circ$ and $AB = 24\\text{ cm}$. Find $CD$ correct to 3 significant figures.",
       "$20.8\\text{ cm}$", figure="fig_ex102_20.png")
cb.add(K, N, 21, 202, "Ex 10.2 Q21", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$. $\\angle B = 68^\\circ$, $AB = 15\\text{ cm}$ and $CD = 14\\text{ cm}$. Find $\\angle C$ correct to the nearest degree.",
       "$83^\\circ$", figure="fig_ex102_21.png")
cb.add(K, N, 22, 202, "Ex 10.2 Q22", "short_answer",
       "In the figure, $\\angle CBD = 28^\\circ$, $\\angle ABD = \\angle BCD = 90^\\circ$, $\\angle BAD = 70^\\circ$ and $CD = 6\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find $BD$.\n(b) Hence, find $AD$.",
       "(a) $12.8\\text{ cm}$  (b) $13.6\\text{ cm}$", figure="fig_ex102_22.png")
cb.add(K, N, 23, 202, "Ex 10.2 Q23", "short_answer",
       "In the figure, $BCD$ is a straight line. $\\angle ABC = 90^\\circ$, $\\angle ADC = 21^\\circ$, $AD = 33\\text{ cm}$ and $AC = 19\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find $AB$.\n(b) Find $\\angle ACB$.",
       "(a) $11.8\\text{ cm}$  (b) $38.5^\\circ$", figure="fig_ex102_23.png")

# ==================== 10.11 Exercise 10.3 (1 - 23) ====================
N = "10.11 Exercise 10.3"
K = "ex10_3"
cb.add(K, N, 1, 205, "Ex 10.3 Q1", "short_answer",
       "The figure shows a right-angled triangle. Determine whether each of the following is true or false.\n(a) $\\cos\\phi = \\frac{n}{m}$\n(b) $m = \\frac{n}{\\cos\\phi}$\n(c) $n = \\frac{m}{\\cos\\phi}$",
       "(a) True  (b) True  (c) False", figure="fig_ex103_1.png")
cb.add(K, N, 2, 205, "Ex 10.3 Q2", "short_answer",
       "The figure shows a right-angled triangle. Find the value of $\\cos\\theta$.",
       "$\\frac{4}{5}$", figure="fig_ex103_2.png")
cb.add(K, N, 3, 205, "Ex 10.3 Q3", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $23\\cos 75^\\circ$\n(b) $\\frac{18}{\\cos 23^\\circ}$",
       "(a) $5.95$  (b) $19.6$")
cb.add(K, N, 4, 205, "Ex 10.3 Q4", "short_answer",
       "If $\\cos\\theta = \\frac{3}{25}$, find $\\theta$ correct to the nearest $0.1^\\circ$.",
       "$83.1^\\circ$")
for qn, pg, ans, fg in [
    (5, 205, "$13.0$", "fig_ex103_5.png"),
    (6, 205, "$12.3$", "fig_ex103_6.png"),
    (7, 205, "$18.6$", "fig_ex103_7.png"),
    (8, 205, "$10.8$", "fig_ex103_8.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.3 Q{qn}", "short_answer",
           "In the figure, find the value of $x$ correct to 3 significant figures.",
           ans, figure=fg)
for qn, pg, ans, fg in [
    (9, 206, "$20.5$", "fig_ex103_9.png"),
    (10, 206, "$42.0$", "fig_ex103_10.png"),
    (11, 206, "$69.1$", "fig_ex103_11.png"),
    (12, 206, "$30.1$", "fig_ex103_12.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.3 Q{qn}", "short_answer",
           "In the figure, find the value of $y$ correct to 3 significant figures.",
           ans, figure=fg)
for qn, pg, ans, fg in [
    (13, 206, "$64.6^\\circ$", "fig_ex103_13.png"),
    (14, 206, "$62.8^\\circ$", "fig_ex103_14.png"),
    (15, 206, "$66.4^\\circ$", "fig_ex103_15.png"),
    (16, 206, "$31.0^\\circ$", "fig_ex103_16.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.3 Q{qn}", "short_answer",
           "In the figure, find $\\theta$ correct to 3 significant figures.",
           ans, figure=fg)
cb.add(K, N, 17, 206, "Ex 10.3 Q17", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $AC = 15\\text{ cm}$ and $AB = 36\\text{ cm}$.\n(a) Find $BC$.\n(b) Hence, find $\\cos\\angle B$ and $\\cos\\angle C$.",
       "(a) $39\\text{ cm}$  (b) $\\frac{12}{13}, \\frac{5}{13}$", figure="fig_ex103_17.png")
cb.add(K, N, 18, 207, "Ex 10.3 Q18", "short_answer",
       "In the figure, $\\triangle ABC \\sim \\triangle XYZ$. Find $BC$ correct to 3 significant figures.",
       "$28.1\\text{ cm}$", figure="fig_ex103_18.png")
cb.add(K, N, 19, 207, "Ex 10.3 Q19", "short_answer",
       "In the figure, $\\angle ABC = 90^\\circ$, $AB = 2k + 3$ and $BC = 4k - 1$.\n(a) Express $\\sin\\angle ACB$ in terms of $k$ and $AC$.\n(b) Express $\\cos\\angle ACB$ in terms of $k$ and $AC$.\n(c) If $\\frac{\\sin\\angle ACB}{\\cos\\angle ACB} = \\frac{3}{5}$, find the value of $k$.",
       "(a) $\\frac{2k + 3}{AC}$  (b) $\\frac{4k - 1}{AC}$  (c) $9$", figure="fig_ex103_19.png")
cb.add(K, N, 20, 207, "Ex 10.3 Q20", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is the foot of perpendicular from $A$ to $BC$. $\\angle BCD = 130^\\circ$ and $AB = 36\\text{ cm}$.\n(a) Find $\\angle ABC$.\n(b) Find $BE$ correct to 1 decimal place.",
       "(a) $50^\\circ$  (b) $23.1\\text{ cm}$", figure="fig_ex103_20.png")
cb.add(K, N, 21, 207, "Ex 10.3 Q21", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$. $AD = 7\\text{ cm}$, $BC = 13\\text{ cm}$ and $CD = 8\\text{ cm}$.\n(a) Find $AB$.\n(b) Find $\\cos\\angle B$.",
       "(a) $10\\text{ cm}$  (b) $\\frac{3}{5}$", figure="fig_ex103_21.png")
cb.add(K, N, 22, 207, "Ex 10.3 Q22", "short_answer",
       "In the figure, $D$ is a point lying on $AB$ such that $AB \\perp CD$. $AC = 25\\text{ cm}$, $BC = 23\\text{ cm}$ and $\\angle BCD = 22^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $CD$.\n(b) Find $\\theta$.",
       "(a) $21.3\\text{ cm}$  (b) $31.5^\\circ$", figure="fig_ex103_22.png")
cb.add(K, N, 23, 207, "Ex 10.3 Q23", "short_answer",
       "In the figure, $\\triangle ABD$ and $\\triangle BCD$ are two right-angled triangles. $\\angle ADB = \\angle BDC = 20^\\circ$ and $CD = 15\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find the value of $y$.\n(b) Let $H$ be the foot of perpendicular from $A$ to $CD$. Find $DH$.",
       "(a) $17.0$  (b) $13.0\\text{ cm}$", figure="fig_ex103_23.png")

# ==================== 10.12 Exercise 10.4 (1 - 23) ====================
N = "10.12 Exercise 10.4"
K = "ex10_4"
cb.add(K, N, 1, 210, "Ex 10.4 Q1", "short_answer",
       "The figure shows a right-angled triangle. Determine whether each of the following is true or false.\n(a) $\\tan\\alpha = \\frac{p}{q}$\n(b) $q = p\\tan\\beta$\n(c) $p = \\frac{q}{\\tan\\alpha}$",
       "(a) True  (b) True  (c) False", figure="fig_ex104_1.png")
cb.add(K, N, 2, 210, "Ex 10.4 Q2", "short_answer",
       "The figure shows a right-angled triangle. Find the value of $\\tan\\theta$.",
       "$\\frac{5}{12}$", figure="fig_ex104_2.png")
cb.add(K, N, 3, 210, "Ex 10.4 Q3", "short_answer",
       "Using a calculator, find the values of the following expressions correct to 3 significant figures.\n(a) $14\\tan 22^\\circ$\n(b) $\\frac{7}{\\tan 65.8^\\circ}$",
       "(a) $5.66$  (b) $3.15$")
cb.add(K, N, 4, 210, "Ex 10.4 Q4", "short_answer",
       "If $\\tan\\theta = 1.35$, find $\\theta$ correct to 1 decimal place.",
       "$53.5^\\circ$")
for qn, pg, ans, fg in [
    (5, 210, "$5.20$", "fig_ex104_5.png"),
    (6, 210, "$20.7$", "fig_ex104_6.png"),
    (7, 210, "$41.5$", "fig_ex104_7.png"),
    (8, 210, "$115$", "fig_ex104_8.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.4 Q{qn}", "short_answer",
           "In the figure, find the value of $x$ correct to 3 significant figures.",
           ans, figure=fg)
for qn, pg, ans, fg in [
    (9, 211, "$7.55$", "fig_ex104_9.png"),
    (10, 211, "$3.67$", "fig_ex104_10.png"),
    (11, 211, "$23.3$", "fig_ex104_11.png"),
    (12, 211, "$46.4$", "fig_ex104_12.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.4 Q{qn}", "short_answer",
           "In the figure, find the value of $y$ correct to 3 significant figures.",
           ans, figure=fg)
for qn, pg, ans, fg in [
    (13, 211, "$48.0^\\circ$", "fig_ex104_13.png"),
    (14, 211, "$29.5^\\circ$", "fig_ex104_14.png"),
    (15, 211, "$69.1^\\circ$", "fig_ex104_15.png"),
    (16, 211, "$55.6^\\circ$", "fig_ex104_16.png"),
]:
    cb.add(K, N, qn, pg, f"Ex 10.4 Q{qn}", "short_answer",
           "In the figure, find $\\phi$ correct to 3 significant figures.",
           ans, figure=fg)
cb.add(K, N, 17, 211, "Ex 10.4 Q17", "short_answer",
       "In the figure, $\\angle BAC = 90^\\circ$, $AB = 20\\text{ cm}$ and $AC = 21\\text{ cm}$. Arrange $\\angle A$, $\\angle B$ and $\\angle C$ in ascending order of their sizes using the symbol '$<$'.",
       "$\\angle C < \\angle B < \\angle A$", figure="fig_ex104_17.png")
cb.add(K, N, 18, 212, "Ex 10.4 Q18", "short_answer",
       "In the figure, $\\angle PQR = 90^\\circ$, $PQ = 15\\text{ cm}$ and $PR = 17\\text{ cm}$.\n(a) Find $QR$.\n(b) Hence, find the value of $\\frac{\\tan\\theta + \\tan\\phi}{\\tan\\theta - \\tan\\phi}$.",
       "(a) $8\\text{ cm}$  (b) $\\frac{289}{161}$", figure="fig_ex104_18.png")
cb.add(K, N, 19, 212, "Ex 10.4 Q19", "short_answer",
       "In the figure, $\\angle ACB = 90^\\circ$, $AB = 25\\text{ cm}$, $BC = 20\\text{ cm}$ and $AC = r\\text{ cm}$.\n(a) Without finding the value of $r$, (i) express $\\tan\\theta$ in terms of $r$; (ii) express $\\tan\\phi$ in terms of $r$.\n(b) Hence, find the value of $\\tan\\theta \\times \\tan\\phi$.",
       "(a) (i) $\\frac{20}{r}$  (ii) $\\frac{r}{20}$  (b) $1$", figure="fig_ex104_19.png")
cb.add(K, N, 20, 212, "Ex 10.4 Q20", "short_answer",
       "In the figure, $ABCD$ is a parallelogram such that $AC \\perp BC$. It is given that the area of $ABCD$ is $204\\text{ cm}^2$.\n(a) Find $AC$.\n(b) Find $\\angle BAD$ correct to the nearest degree.",
       "(a) $17\\text{ cm}$  (b) $125^\\circ$", figure="fig_ex104_20.png")
cb.add(K, N, 21, 212, "Ex 10.4 Q21", "short_answer",
       "In the figure, $ABCD$ is a trapezium with height $15\\text{ cm}$, where $AD // BC$. $AD = 16\\text{ cm}$, $\\angle ABC = 75^\\circ$ and $\\angle BCD = 50^\\circ$. Find $BC$ correct to the nearest $0.1\\text{ cm}$.",
       "$32.6\\text{ cm}$", figure="fig_ex104_21.png")
cb.add(K, N, 22, 212, "Ex 10.4 Q22", "short_answer",
       "In the figure, $C$ is a point lying on $BD$ such that $AC \\perp BD$. $BC = 4\\text{ cm}$, $CD = 9\\text{ cm}$ and $\\angle ADC = 25^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $AC$.\n(b) Find $\\angle ABC$.",
       "(a) $4.20\\text{ cm}$  (b) $46.4^\\circ$", figure="fig_ex104_22.png")
cb.add(K, N, 23, 212, "Ex 10.4 Q23", "short_answer",
       "In the figure, $BCD$ is a straight line. $\\angle ABC = 90^\\circ$, $CD = 10\\text{ cm}$, $AB = x\\text{ cm}$ and $BC = y\\text{ cm}$. Let $\\angle BAC = \\theta$ and $\\angle CAD = \\phi$.\n(a) Express the following expressions in terms of $x$ and $y$: (i) $\\tan\\theta$  (ii) $\\tan(\\theta + \\phi)$.\n(b) If $\\theta = \\phi = 25^\\circ$, find the values of $x$ and $y$ correct to 3 significant figures.",
       "(a) (i) $\\frac{y}{x}$  (ii) $\\frac{y + 10}{x}$  (b) $x = 13.8, y = 6.43$", figure="fig_ex104_23.png")

# ==================== 10.13 Exercise 10.5 (1 - 23) ====================
N = "10.13 Exercise 10.5"
K = "ex10_5"
cb.add(K, N, 1, 217, "Ex 10.5 Q1", "short_answer",
       "Find $x$ in each of the following. Give the answers correct to 1 decimal place.\n(a) $\\sin 43^\\circ = \\frac{x}{12}$\n(b) $\\sin 28^\\circ = \\frac{4}{x}$\n(c) $\\sin x = 0.54$",
       "(a) $8.2$  (b) $8.5$  (c) $32.7^\\circ$")
cb.add(K, N, 2, 217, "Ex 10.5 Q2", "short_answer",
       "Find $x$ in each of the following. Give the answers correct to 1 decimal place.\n(a) $\\cos 69^\\circ = \\frac{15}{x}$\n(b) $\\cos x = \\frac{2}{3}$\n(c) $\\cos 73^\\circ = \\frac{x}{21}$",
       "(a) $41.9$  (b) $48.2^\\circ$  (c) $6.1$")
cb.add(K, N, 3, 217, "Ex 10.5 Q3", "short_answer",
       "Find $x$ in each of the following. Give the answers correct to 1 decimal place.\n(a) $\\tan x = 1.26$\n(b) $\\tan 34^\\circ = \\frac{x}{15}$\n(c) $\\tan 52^\\circ = \\frac{7.5}{x}$",
       "(a) $51.6^\\circ$  (b) $10.1$  (c) $5.9$")
cb.add(K, N, 4, 217, "Ex 10.5 Q4", "short_answer",
       "In the figure, $ABC$ is a right-angled triangle with $\\angle ABC = 90^\\circ$. If $\\angle ACB = 28^\\circ$ and $AC = 12\\text{ cm}$, find the perimeter of $\\triangle ABC$ correct to 3 significant figures.",
       "$28.2\\text{ cm}$", figure="fig_ex105_4.png")
cb.add(K, N, 5, 217, "Ex 10.5 Q5", "short_answer",
       "In the figure, $ABC$ is a triangle with $AC = 26\\text{ cm}$, $BC = 15\\text{ cm}$ and $\\angle ACB = 34^\\circ$. $D$ is a point lying on $CB$ produced such that $AD \\perp DC$. (Give the answers correct to 3 significant figures.)\n(a) Find $AD$.\n(b) Find the area of $\\triangle ABC$.",
       "(a) $14.5\\text{ cm}$  (b) $109\\text{ cm}^2$", figure="fig_ex105_5.png")
cb.add(K, N, 6, 217, "Ex 10.5 Q6", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AB = 4\\text{ cm}$, $BC = 6\\text{ cm}$ and $\\angle ABC = 65^\\circ$. Find the area of $ABCD$ correct to the nearest $\\text{cm}^2$.",
       "$22\\text{ cm}^2$", figure="fig_ex105_6.png")
cb.add(K, N, 7, 217, "Ex 10.5 Q7", "short_answer",
       "In the figure, a ladder $AB$ with length $12\\text{ m}$ leans against a wall. The distance between $B$ and $C$ is $5\\text{ m}$. Find the angle between the ladder and the ground correct to 3 significant figures.",
       "$65.4^\\circ$", figure="fig_ex105_7.png")
cb.add(K, N, 8, 217, "Ex 10.5 Q8", "short_answer",
       "In the figure, the height of a flagpole is $15\\text{ m}$. The length of the shadow is $23\\text{ m}$. Find the angle between the Sun's ray and the ground correct to the nearest $0.1^\\circ$.",
       "$33.1^\\circ$", figure="fig_ex105_8.png")
cb.add(K, N, 9, 218, "Ex 10.5 Q9", "short_answer",
       "In the figure, a man is flying a kite with a $30\\text{ m}$ long string. He holds the kite $1.6\\text{ m}$ above the ground and the angle between the string and the horizontal is $48^\\circ$. Find the height of the kite above the ground correct to 3 significant figures.",
       "$23.9\\text{ m}$", figure="fig_ex105_9.png")
cb.add(K, N, 10, 218, "Ex 10.5 Q10", "short_answer",
       "In the figure, a paper plane is flown from $P$ to $A$ and makes an angle of $32^\\circ$ with $CP$. A litter bin with height $1\\text{ m}$ is placed at $C$. The distance between $P$ and $C$ is $5\\text{ m}$. It is given that $A$ is vertically above $C$. Find the distance between the paper plane and the top of the litter bin ($B$) when the paper plane reaches $A$ correct to the nearest $0.1\\text{ m}$.",
       "$2.1\\text{ m}$", figure="fig_ex105_10.png")
cb.add(K, N, 11, 218, "Ex 10.5 Q11", "short_answer",
       "The figure shows the positions of three towns. It is known that the distance between town $A$ and town $C$ is $2\\text{ km}$. Find the distance between town $A$ and town $B$ correct to 3 significant figures.",
       "$2.86\\text{ km}$", figure="fig_ex105_11.png")
cb.add(K, N, 12, 218, "Ex 10.5 Q12", "short_answer",
       "In the figure, Ann is walking down a path $ST$ at a constant speed of $1.5\\text{ m/s}$. If the angle that the path makes with the horizontal is $12^\\circ$, find the horizontal distance she travels after $8$ minutes correct to 3 significant figures.",
       "$704\\text{ m}$", figure="fig_ex105_12.png")
cb.add(K, N, 13, 218, "Ex 10.5 Q13", "short_answer",
       "In the figure, find the unknown $\\theta$ correct to 3 significant figures.",
       "$56.6^\\circ$", figure="fig_ex105_13.png")
cb.add(K, N, 14, 218, "Ex 10.5 Q14", "short_answer",
       "In the figure, find the unknown $x$ correct to 3 significant figures.",
       "$7.51$", figure="fig_ex105_14.png")
cb.add(K, N, 15, 218, "Ex 10.5 Q15", "short_answer",
       "In the figure, find the unknown $y$ correct to 3 significant figures.",
       "$26.2$", figure="fig_ex105_15.png")
cb.add(K, N, 16, 218, "Ex 10.5 Q16", "short_answer",
       "In the figure, $AEFD$ is a rectangle and $BEFC$ is a straight line. $AD // BC$, $\\angle ABE = 53^\\circ$, $AB = 20\\text{ cm}$, $AD = 13\\text{ cm}$ and $BC = 42\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find $AE$.\n(b) Find $\\angle BCD$.",
       "(a) $16.0\\text{ cm}$  (b) $43.3^\\circ$", figure="fig_ex105_16.png")
cb.add(K, N, 17, 218, "Ex 10.5 Q17", "short_answer",
       "In the figure, $LMN$ is a straight line. $\\angle KLN = 26^\\circ$, $\\angle KMN = 38^\\circ$, $\\angle KNL = 90^\\circ$ and $KM = 45\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find $KN$.\n(b) Find $LM$.",
       "(a) $27.7\\text{ cm}$  (b) $21.3\\text{ cm}$", figure="fig_ex105_17.png")
cb.add(K, N, 18, 219, "Ex 10.5 Q18", "short_answer",
       "In the figure, $ABC$ is an isosceles triangle with $AB = AC = 5\\text{ cm}$. It is given that $\\angle ABC = 50^\\circ$. Find $BC$ correct to 3 significant figures.",
       "$6.43\\text{ cm}$", figure="fig_ex105_18.png")
cb.add(K, N, 19, 219, "Ex 10.5 Q19", "short_answer",
       "In the figure, $PQRS$ is a quadrilateral. $\\angle QPS = \\angle QRS = 90^\\circ$, $PQ = 7$, $QR = 9$ and $RS = 5$. (Give the answers correct to 1 decimal place.)\n(a) Find the value of $y$.\n(b) Find $\\angle PQR$.",
       "(a) $7.5$  (b) $76.2^\\circ$", figure="fig_ex105_19.png")
cb.add(K, N, 20, 219, "Ex 10.5 Q20", "short_answer",
       "An iron rod with length $4\\text{ m}$ is bent into a right angle and placed on the ground as shown in the figure. If the angle between the shorter arm and the ground is $65^\\circ$, find the length of the shorter arm correct to 3 significant figures.",
       "$1.27\\text{ m}$", figure="fig_ex105_20.png")
cb.add(K, N, 21, 219, "Ex 10.5 Q21", "short_answer",
       "In the figure, a helicopter which is $700\\text{ m}$ above the ground is flying horizontally from $X$ to $Y$ at a constant speed of $60\\text{ km/h}$. The angle between $OX$ and the ground is $35^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find the horizontal distance between $O$ and the helicopter when it is at $X$.\n(b) After $1$ minute, the helicopter reaches $Y$. Find the angle between $OY$ and the ground.",
       "(a) $1000\\text{ m}$  (b) $19.3^\\circ$", figure="fig_ex105_21.png")
cb.add(K, N, 22, 219, "Ex 10.5 Q22", "short_answer",
       "A ladder $AB$ leans against a building. The distances from the two ends $A$ and $B$ to $O$ are $4\\text{ m}$ and $3\\text{ m}$ respectively. The ladder slides down such that the two ends $A$ and $B$ move to $C$ and $D$ respectively. (Give the answers correct to 3 significant figures if necessary.)\n(a) Find the length of the ladder.\n(b) It is given that the angle between the ladder and the ground is reduced by half after sliding down. (i) Find the angle between the ladder and the ground at the new position. (ii) Find the distance from $D$ to $O$.",
       "(a) $5\\text{ m}$  (b) (i) $26.6^\\circ$  (ii) $4.47\\text{ m}$", figure="fig_ex105_22.png")
cb.add(K, N, 23, 219, "Ex 10.5 Q23", "short_answer",
       "In the figure, a rectangular block $ABCD$ leans against a vertical wall $DE$. The side $CD$ makes an angle of $30^\\circ$ with the wall. It is given that $AD = 50\\text{ cm}$ and $CE = 45\\text{ cm}$. Someone claims that the vertical distance between point $A$ and the ground is $AC$. Do you agree? Explain your answer.",
       "No", figure="fig_ex105_23.png")

# ==================== 10.14 Chapter Quiz (1 - 11) ====================
N = "10.14 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 220, "Chapter Quiz Q1", "single_choice",
       "Determine whether the statement is true or false: When $\\theta = 45^\\circ$, $\\cos\\theta = \\sin\\theta$.",
       "True", options=["True", "False"], correct=1)
cb.add(K, N, 2, 220, "Chapter Quiz Q2", "single_choice",
       "Determine whether the statement is true or false: If $\\cos\\alpha = 0.4$ and $\\cos\\beta = 0.6$, then $\\alpha < \\beta$.",
       "False", options=["True", "False"], correct=2)
cb.add(K, N, 3, 220, "Chapter Quiz Q3", "single_choice",
       "Determine whether the statement is true or false: In the figure, $\\tan\\theta = \\frac{p}{r}$.",
       "False", options=["True", "False"], correct=2, figure="fig_cq3.png")
cb.add(K, N, 4, 220, "Chapter Quiz Q4", "single_choice",
       "Find $\\sin 35^\\circ \\cos 27^\\circ$ correct to 3 decimal places.",
       "A", options=["$0.511$", "$0.518$", "$0.586$", "$1.465$"], correct=1)
cb.add(K, N, 5, 220, "Chapter Quiz Q5", "single_choice",
       "If $\\cos\\theta = \\frac{\\sin 67^\\circ}{\\tan 54^\\circ}$, find $\\theta$ correct to the nearest degree.",
       "D", options=["$2^\\circ$", "$41^\\circ$", "$42^\\circ$", "$48^\\circ$"], correct=4)
cb.add(K, N, 6, 220, "Chapter Quiz Q6", "single_choice",
       "In the figure, $\\sin\\theta - \\cos\\theta =$",
       "B", options=["$-\\frac{5}{12}$", "$-\\frac{1}{5}$", "$\\frac{1}{5}$", "$\\frac{5}{12}$"], correct=2, figure="fig_cq6.png")
cb.add(K, N, 7, 220, "Chapter Quiz Q7", "single_choice",
       "In the figure, $\\tan\\theta =$",
       "C", options=["$\\frac{3}{5}$", "$\\frac{3}{4}$", "$\\frac{4}{3}$", "$\\frac{5}{3}$"], correct=3, figure="fig_cq7.png")
cb.add(K, N, 8, 221, "Chapter Quiz Q8", "short_answer",
       "In $\\triangle ABC$, $AC = 24\\text{ cm}$, $BC = 25\\text{ cm}$ and $\\angle BAC = 90^\\circ$. Find the value of $\\tan\\theta$.",
       "$\\frac{24}{7}$", figure="fig_cq8.png")
cb.add(K, N, 9, 221, "Chapter Quiz Q9", "short_answer",
       "The figure shows a water slide $PSR$. It is given that $\\angle QPS = 35^\\circ$, $\\angle QRS = 30^\\circ$, $PS = 10\\text{ m}$ and $SR = 8\\text{ m}$. Calculate the height $PQ$ of the water slide correct to 3 significant figures.",
       "$12.2\\text{ m}$", figure="fig_cq9.png")
cb.add(K, N, 10, 221, "Chapter Quiz Q10", "short_answer",
       "Tim is flying a kite and his hands are $1.55\\text{ m}$ above the ground. $50\\text{ m}$ of string is let out and the angle between the string and the horizontal is $50^\\circ$. Tim claims that the kite is at least $40\\text{ m}$ above the ground. Do you agree? Explain your answer.",
       "No", figure="fig_cq10.png")
cb.add(K, N, 11, 221, "Chapter Quiz Q11", "short_answer",
       "In the figure, find (give the answers correct to 1 decimal place):\n(a) $\\theta$,\n(b) the area of $PQRS$.",
       "(a) $66.8^\\circ$  (b) $18.2$", figure="fig_cq11.png")

# ==================== 10.15 Revision Exercise 10 (1 - 48) ====================
N = "10.15 Revision Exercise 10"
K = "revision_ex10"
cb.add(K, N, 1, 222, "Rev Ex 10 Q1", "short_answer",
       "In each of the figures (a), (b), (c), find the values of $\\sin\\theta$, $\\cos\\theta$ and $\\tan\\theta$.",
       "(a) $\\frac{24}{25}, \\frac{7}{25}, \\frac{24}{7}$  (b) $\\frac{3}{5}, \\frac{4}{5}, \\frac{3}{4}$  (c) $\\frac{8}{17}, \\frac{15}{17}, \\frac{8}{15}$",
       figure=["fig_rev10_1a.png", "fig_rev10_1b.png", "fig_rev10_1c.png"])
cb.add(K, N, 2, 222, "Rev Ex 10 Q2", "short_answer",
       "Find the value of each of the following expressions. (Give the answers correct to 3 significant figures.)\n(a) $3\\cos 66^\\circ + 4\\sin 35^\\circ$\n(b) $\\frac{3}{\\tan 40^\\circ} - 2\\sin 57^\\circ$\n(c) $\\cos 21^\\circ \\tan 74^\\circ - 1$\n(d) $\\frac{\\sin 82^\\circ}{\\tan 32^\\circ} + \\cos 58^\\circ$",
       "(a) $3.51$  (b) $1.90$  (c) $2.26$  (d) $2.11$")
cb.add(K, N, 3, 222, "Rev Ex 10 Q3", "short_answer",
       "Find $\\theta$ in each of the following. (Give the answers correct to the nearest degree.)\n(a) $\\tan\\theta = \\frac{5}{8}$\n(b) $7\\sin\\theta = 3$\n(c) $8\\cos\\theta + 5 = 7$",
       "(a) $32^\\circ$  (b) $25^\\circ$  (c) $76^\\circ$")
cb.add(K, N, 4, 222, "Rev Ex 10 Q4", "short_answer",
       "Find the value of $x$ in each of the following. (Give the answers correct to 2 decimal places.)\n(a) $\\sin 36^\\circ = \\frac{x}{10}$\n(b) $\\cos 42^\\circ = \\frac{x}{12}$\n(c) $\\tan 75^\\circ = \\frac{x}{18}$\n(d) $\\sin 48^\\circ = \\frac{4}{x}$\n(e) $\\cos 62^\\circ = \\frac{15}{x}$\n(f) $\\tan 33^\\circ = \\frac{7.4}{x}$",
       "(a) $5.88$  (b) $8.92$  (c) $67.18$  (d) $5.38$  (e) $31.95$  (f) $11.40$")
for qn, pg, ans, fg in [
    (5, 222, "$8.60$", "fig_rev10_5.png"),
    (6, 222, "$29.3$", "fig_rev10_6.png"),
    (7, 222, "$18.5$", "fig_rev10_7.png"),
]:
    cb.add(K, N, qn, pg, f"Rev Ex 10 Q{qn}", "short_answer",
           "Find the unknown in the figure. Give the answer correct to 3 significant figures.",
           ans, figure=fg)
for qn, pg, ans, fg in [
    (8, 222, "$11.80$", "fig_rev10_8.png"),
    (9, 222, "$33.49$", "fig_rev10_9.png"),
    (10, 222, "$35.56$", "fig_rev10_10.png"),
]:
    cb.add(K, N, qn, pg, f"Rev Ex 10 Q{qn}", "short_answer",
           "Find the unknown in the figure. Give the answer correct to 2 decimal places.",
           ans, figure=fg)
for qn, pg, ans, fg in [
    (11, 223, "$36^\\circ$", "fig_rev10_11.png"),
    (12, 223, "$63^\\circ$", "fig_rev10_12.png"),
    (13, 223, "$51^\\circ$", "fig_rev10_13.png"),
]:
    cb.add(K, N, qn, pg, f"Rev Ex 10 Q{qn}", "short_answer",
           "Find the unknown in the figure. Give the answer correct to the nearest degree.",
           ans, figure=fg)
cb.add(K, N, 14, 223, "Rev Ex 10 Q14", "short_answer",
       "In the figure, $AEC$ is a straight line. $AE = 27\\text{ cm}$, $DE = 33\\text{ cm}$, $BC = 45\\text{ cm}$, $\\angle CDE = 35^\\circ$ and $\\angle ABC = \\angle DEC = 90^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $x$.\n(b) Find $\\theta$.",
       "(a) $23.1$  (b) $26.1^\\circ$", figure="fig_rev10_14.png")
cb.add(K, N, 15, 223, "Rev Ex 10 Q15", "short_answer",
       "In the figure, $ADC$ is a straight line. $BD \\perp AC$, $AB = 15\\text{ cm}$, $CD = 21\\text{ cm}$ and $\\angle BAC = 60^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $h$.\n(b) Find $\\theta$.",
       "(a) $13.0$  (b) $31.7^\\circ$", figure="fig_rev10_15.png")
cb.add(K, N, 16, 223, "Rev Ex 10 Q16", "short_answer",
       "In the figure, $\\triangle ABC$ and $\\triangle ADC$ are right-angled triangles. $AB = 3\\text{ cm}$, $AD = 4\\text{ cm}$ and $\\angle CAD = 33^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $x$.\n(b) Find $\\theta$.",
       "(a) $4.77$  (b) $39.0^\\circ$", figure="fig_rev10_16.png")
cb.add(K, N, 17, 223, "Rev Ex 10 Q17", "short_answer",
       "The figure shows a ramp $AC$ connecting the horizontal ground to a platform $5.5\\text{ m}$ above the horizontal ground. It is given that the length of the ramp is $12\\text{ m}$. Find the angle between the ramp and the horizontal ground correct to 3 significant figures.",
       "$27.3^\\circ$", figure="fig_rev10_17.png")
cb.add(K, N, 18, 223, "Rev Ex 10 Q18", "short_answer",
       "The figure shows two buildings $AB$ and $CD$ with heights $35\\text{ m}$ and $48\\text{ m}$ respectively. A shot of infrared rays from $A$ to $C$ makes an angle of $78^\\circ$ with the building $CD$. Find the distance $BD$ between the two buildings correct to 3 significant figures.",
       "$61.2\\text{ m}$", figure="fig_rev10_18.png")
cb.add(K, N, 19, 224, "Rev Ex 10 Q19", "short_answer",
       "Find $\\theta$ in each of the following. (Give the answers correct to the nearest degree.)\n(a) $3\\tan\\theta = \\cos 20^\\circ$\n(b) $5\\sin\\theta + \\tan 56^\\circ = 3$\n(c) $\\frac{2\\sin 70^\\circ}{\\cos\\theta} = 3$\n(d) $2\\sin\\theta = \\cos 20^\\circ \\tan 55^\\circ$\n(e) $\\cos\\theta - \\sin 23^\\circ = 2\\tan 15^\\circ$\n(f) $\\frac{3}{\\tan\\theta} = \\frac{\\sin 35^\\circ}{\\cos 57^\\circ}$",
       "(a) $17^\\circ$  (b) $18^\\circ$  (c) $51^\\circ$  (d) $42^\\circ$  (e) $22^\\circ$  (f) $71^\\circ$")
cb.add(K, N, 20, 224, "Rev Ex 10 Q20", "short_answer",
       "In the figure, $AB = 16\\text{ cm}$, $BC = 24\\text{ cm}$ and $\\angle ABC = 40^\\circ$. Find the area of $\\triangle ABC$ correct to the nearest $0.1\\text{ cm}^2$.",
       "$123.4\\text{ cm}^2$", figure="fig_rev10_20.png")
cb.add(K, N, 21, 224, "Rev Ex 10 Q21", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $BC = 10\\text{ cm}$, $CD = 12\\text{ cm}$ and $\\angle BCD = 65^\\circ$. Find the area of $ABCD$ correct to 3 significant figures.",
       "$109\\text{ cm}^2$", figure="fig_rev10_21.png")
cb.add(K, N, 22, 224, "Rev Ex 10 Q22", "short_answer",
       "In the figure, $BCD$ and $AED$ are straight lines. Find the unknowns $x$ and $y$ correct to 3 significant figures.",
       "$x = 8.69, y = 3.06$", figure="fig_rev10_22.png")
cb.add(K, N, 23, 224, "Rev Ex 10 Q23", "short_answer",
       "In the figure, $SVU$ is a straight line. Find the unknowns $\\theta$ and $\\phi$ correct to 3 significant figures.",
       "$\\theta = 32.0^\\circ, \\phi = 16.6^\\circ$", figure="fig_rev10_23.png")
cb.add(K, N, 24, 224, "Rev Ex 10 Q24", "short_answer",
       "In the figure, find the unknowns $x$ and $\\theta$ correct to 3 significant figures.",
       "$x = 14.2, \\theta = 19.8^\\circ$", figure="fig_rev10_24.png")
cb.add(K, N, 25, 224, "Rev Ex 10 Q25", "short_answer",
       "In the figure, $AEC$ and $BED$ are straight lines. $AB \\perp BD$, $DC \\perp BC$, $AB = 23\\text{ cm}$, $BC = 34\\text{ cm}$, $\\angle BAC = 32^\\circ$ and $\\angle ACB = 21^\\circ$.\n(a) Find $\\angle CBD$.\n(b) Find $DE$ correct to 3 significant figures.",
       "(a) $37^\\circ$  (b) $28.2\\text{ cm}$", figure="fig_rev10_25.png")
cb.add(K, N, 26, 224, "Rev Ex 10 Q26", "short_answer",
       "The figure shows a pair of compasses. The length of each of the legs is $10\\text{ cm}$. Find the area of the circle drawn when the angle between the legs is $20^\\circ$. (Give the answer correct to 3 significant figures.)",
       "$37.9\\text{ cm}^2$", figure="fig_rev10_26.png")
cb.add(K, N, 27, 225, "Rev Ex 10 Q27", "short_answer",
       "In the figure, a ladder of length $8\\text{ m}$ leans against a vertical wall. The ladder makes an angle of $70^\\circ$ with the wall.\n(a) Find $OB$ correct to 3 significant figures.\n(b) If the bottom of the ladder is moved $2\\text{ m}$ towards the wall, find the angle that the ladder makes with the wall correct to the nearest degree.",
       "(a) $7.52\\text{ m}$  (b) $44^\\circ$", figure="fig_rev10_27.png")
cb.add(K, N, 28, 225, "Rev Ex 10 Q28", "short_answer",
       "The figure shows the path of a plane which is taking off from point $B$. The angle between the path and the ground is $25^\\circ$. The distance between point $B$ and point $C$ is $50\\text{ km}$. (Give the answers correct to 3 significant figures.)\n(a) Find the shortest distance between the plane and point $C$.\n(b) When the distance between the plane and point $C$ is the shortest, find the height of the plane above the ground.",
       "(a) $21.1\\text{ km}$  (b) $19.2\\text{ km}$", figure="fig_rev10_28.png")
cb.add(K, N, 29, 225, "Rev Ex 10 Q29", "short_answer",
       "The figure shows a pendulum which consists of a string and a bob. Initially, the bob is at point $A$. The bob is attached to a fixed point $C$ which is vertically above $A$. When the pendulum swings $40^\\circ$ from the vertical, the bob reaches point $B$. The vertical distance between $A$ and $B$ is $5\\text{ cm}$.\n(a) Find the length of the string correct to 3 significant figures.\n(b) Someone claims that if the pendulum swings $80^\\circ$ from the vertical, the vertical distance travelled by the bob will be $10\\text{ cm}$. Do you agree? Explain your answer.",
       "(a) $21.4\\text{ cm}$  (b) No", figure="fig_rev10_29.png")
cb.add(K, N, 30, 225, "Rev Ex 10 Q30", "short_answer",
       "At 1:00 p.m., John walked up the hill from point $B$ at a constant speed of $4\\text{ km/h}$. At 3:30 p.m., he reached point $A$, the highest position of the hill, and then walked down to point $D$ at the same speed. It is given that points $B$, $C$ and $D$ lie on the same horizontal line, $AC \\perp BD$, $\\angle ABC = 55^\\circ$ and $\\angle ADC = 28^\\circ$.\n(a) Find $AC$ correct to 3 significant figures.\n(b) Find the journey time walking from point $A$ to point $D$ correct to the nearest $0.1$ hour.",
       "(a) $8.19\\text{ km}$  (b) $4.4\\text{ hours}$", figure="fig_rev10_30.png")
cb.add(K, N, 31, 225, "Rev Ex 10 Q31", "short_answer",
       "In the figure, town $P$ and town $Q$ are $85\\text{ km}$ apart. Ann drives from town $Q$ to town $S$ on a straight road. At a point $R$ $100\\text{ km}$ from town $P$, she stops the car and takes some photos. Then she drives again for $90\\text{ km}$ to reach town $S$.\n(a) Find $\\angle PRQ$ correct to 3 significant figures.\n(b) Find $\\angle PSQ$ correct to 3 significant figures.\n(c) Later, she drives at a constant speed of $45\\text{ km/h}$ from town $S$ to town $P$ on a straight road. When she reaches the point closest to $R$, she claims that she can reach town $P$ within $2$ hours. Do you agree? Explain your answer.",
       "(a) $58.2^\\circ$  (b) $30.8^\\circ$  (c) Yes", figure="fig_rev10_31.png")
cb.add(K, N, 32, 226, "Rev Ex 10 Q32", "single_choice",
       "$3\\tan 15^\\circ - \\sin 20^\\circ =$",
       "A", options=["$0.462$ (cor. to 3 sig. fig.)", "$0.658$ (cor. to 3 sig. fig.)", "$1.15$ (cor. to 3 sig. fig.)", "$1.34$ (cor. to 3 sig. fig.)"], correct=1)
cb.add(K, N, 33, 226, "Rev Ex 10 Q33", "single_choice",
       "If $\\frac{\\cos\\theta}{\\sin 43^\\circ} = \\tan 52^\\circ$, then $\\theta =$",
       "A", options=["$29.2^\\circ$ (cor. to 3 sig. fig.)", "$41.1^\\circ$ (cor. to 3 sig. fig.)", "$44.6^\\circ$ (cor. to 3 sig. fig.)", "$60.8^\\circ$ (cor. to 3 sig. fig.)"], correct=1)
cb.add(K, N, 34, 226, "Rev Ex 10 Q34", "single_choice",
       "In the figure, find the value of $\\frac{1}{\\sin\\theta}$.",
       "D", options=["$\\frac{3}{5}$", "$\\frac{4}{5}$", "$\\frac{5}{4}$", "$\\frac{5}{3}$"], correct=4, figure="fig_rev10_34.png")
cb.add(K, N, 35, 226, "Rev Ex 10 Q35", "single_choice",
       "In the figure, $\\cos\\theta - \\sin\\theta =$",
       "C", options=["$-\\frac{5}{7}$", "$-\\frac{23}{37}$", "$\\frac{23}{37}$", "$\\frac{5}{7}$"], correct=3, figure="fig_rev10_35.png")
cb.add(K, N, 36, 226, "Rev Ex 10 Q36", "single_choice",
       "In the figure, find $LM$ correct to 3 significant figures.",
       "B", options=["$3.18\\text{ cm}$", "$3.57\\text{ cm}$", "$6.24\\text{ cm}$", "$13.8\\text{ cm}$"], correct=2, figure="fig_rev10_36.png")
cb.add(K, N, 37, 226, "Rev Ex 10 Q37", "single_choice",
       "In the figure, $AC =$",
       "B", options=["$\\frac{a}{\\sin\\phi}\\text{ cm}$", "$\\frac{a}{\\cos\\phi}\\text{ cm}$", "$a\\sin\\phi\\text{ cm}$", "$a\\cos\\phi\\text{ cm}$"], correct=2, figure="fig_rev10_37.png")
cb.add(K, N, 38, 226, "Rev Ex 10 Q38", "single_choice",
       "In the figure, $5AC = 12BC$. Find $\\theta$ correct to the nearest degree.",
       "D", options=["$23^\\circ$", "$25^\\circ$", "$65^\\circ$", "$67^\\circ$"], correct=4, figure="fig_rev10_38.png")
cb.add(K, N, 39, 226, "Rev Ex 10 Q39", "single_choice",
       "In the figure, the area of $\\triangle PQR$ is $60\\text{ cm}^2$. Find $\\angle PQR$ correct to the nearest $0.1^\\circ$.",
       "C", options=["$31.0^\\circ$", "$39.8^\\circ$", "$50.2^\\circ$", "$59.0^\\circ$"], correct=3, figure="fig_rev10_39.png")
cb.add(K, N, 40, 226, "Rev Ex 10 Q40", "single_choice",
       "In the figure, the perimeter of trapezium $ABCD$ is $40\\text{ cm}$, where $AD // BC$. Find $AD$ correct to the nearest $0.01\\text{ cm}$.",
       "A", options=["$5.56\\text{ cm}$", "$6.90\\text{ cm}$", "$7.55\\text{ cm}$", "$9.33\\text{ cm}$"], correct=1, figure="fig_rev10_40.png")
cb.add(K, N, 41, 226, "Rev Ex 10 Q41", "single_choice",
       "In the figure, $BCE$ is a straight line. It is given that $AD = h\\text{ cm}$, $CD = k\\text{ cm}$, $\\angle ADC = \\alpha$ and $\\angle DCE = \\beta$. $BC =$",
       "A", options=[
           "$[h\\cos(\\alpha - \\beta) - k\\cos\\beta]\\text{ cm}$",
           "$[h\\sin(\\alpha - \\beta) - k\\sin\\beta]\\text{ cm}$",
           "$\\left[\\frac{h}{\\cos(\\alpha - \\beta)} - \\frac{k}{\\cos\\beta}\\right]\\text{ cm}$",
           "$\\left[\\frac{h}{\\sin(\\alpha - \\beta)} - \\frac{k}{\\sin\\beta}\\right]\\text{ cm}$",
       ], correct=1, figure="fig_rev10_41.png")
cb.add(K, N, 42, 227, "Rev Ex 10 Q42", "single_choice",
       "In the figure, $ABCD$ is a rectangle. If $E$ is a point lying on $CD$ such that $\\angle CBE = 32^\\circ$, find $\\angle AED$ correct to the nearest degree. (Refer to HKDSE 2017 Paper 2 Q22)",
       "C", options=["$29^\\circ$", "$41^\\circ$", "$49^\\circ$", "$61^\\circ$"], correct=3, figure="fig_rev10_42.png")
cb.add(K, N, 43, 227, "Rev Ex 10 Q43", "single_choice",
       "In the figure, $\\tan\\theta =$ (Refer to HKCEE 2006 Paper 2 Q23)",
       "D", options=["$\\frac{5}{13}$", "$\\frac{5}{12}$", "$\\frac{12}{13}$", "$\\frac{12}{5}$"], correct=4, figure="fig_rev10_43.png")
cb.add(K, N, 44, 227, "Rev Ex 10 Q44", "single_choice",
       "In $\\triangle XYZ$, $XY : YZ : XZ = 17 : 15 : 8$. Find $\\cos\\angle X : \\tan\\angle Y$. (Refer to HKDSE 2013 Paper 2 Q22)",
       "C", options=["$8 : 15$", "$8 : 17$", "$15 : 17$", "$17 : 15$"], correct=3)
cb.add(K, N, 45, 227, "Rev Ex 10 Q45", "single_choice",
       "In the figure, $\\frac{1}{\\cos\\theta} - \\tan\\theta =$ (Refer to HKCEE 2011 Paper 2 Q21)",
       "D", options=["$-\\frac{3}{4}$", "$-\\frac{1}{7}$", "$\\frac{1}{7}$", "$\\frac{3}{4}$"], correct=4, figure="fig_rev10_45.png")
cb.add(K, N, 46, 227, "Rev Ex 10 Q46", "single_choice",
       "In the figure, $S$ is a point lying on $PR$ such that $QS$ is perpendicular to $PR$. If $QR = k$, then $PQ =$ (Refer to HKDSE 2012 Paper 2 Q18)",
       "D", options=["$\\frac{k\\sin\\theta}{\\cos\\phi}$", "$\\frac{k\\sin\\phi}{\\cos\\theta}$", "$\\frac{k\\cos\\theta}{\\sin\\phi}$", "$\\frac{k\\cos\\phi}{\\sin\\theta}$"], correct=4, figure="fig_rev10_46.png")
cb.add(K, N, 47, 227, "Rev Ex 10 Q47", "single_choice",
       "In the figure, $PS =$ (Refer to HKDSE 2016 Paper 2 Q21)",
       "C", options=["$QR\\cos x + RS\\cos y$", "$QR\\cos x + RS\\sin y$", "$QR\\sin x + RS\\cos y$", "$QR\\sin x + RS\\sin y$"], correct=3, figure="fig_rev10_47.png")
cb.add(K, N, 48, 227, "Rev Ex 10 Q48", "short_answer",
       "[Content masked in source PDF — Refer to HKDSE 2019 Paper 2 Q22]",
       "B")

# ==================== 10.16 Investigation Task (1 - 5) ====================
N = "10.16 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 228, "Investigation Task Q1", "short_answer",
       "We can see that a longer focal length gives a (larger / smaller) horizontal angle of view $\\theta$, i.e., a (larger / smaller) field of view.",
       "smaller, smaller", figure="fig_inv_cam.png")
cb.add(K, N, 2, 228, "Investigation Task Q2", "short_answer",
       "Refer to the figures above. Find $\\theta$ for different focal lengths $f$: $10\\text{ mm}$, $20\\text{ mm}$, $50\\text{ mm}$, $200\\text{ mm}$. (Give the answers correct to the nearest degree.)",
       "$122^\\circ, 84^\\circ, 40^\\circ, 10^\\circ$", figure="fig_inv_cam.png")
cb.add(K, N, 3, 228, "Investigation Task Q3", "short_answer",
       "Suppose that Peter wants to take a photo of a bridge with length $18\\text{ m}$. The distance between Peter and the bridge is $15\\text{ m}$. Find the horizontal angle of view $\\theta$ correct to the nearest degree.",
       "$62^\\circ$", figure="fig_inv_bridge.png")
cb.add(K, N, 4, 228, "Investigation Task Q4", "short_answer",
       "Peter has 3 zoom lenses, $A$ ($10-20\\text{ mm}$), $B$ ($20-50\\text{ mm}$) and $C$ ($50-200\\text{ mm}$). Referring to Q2, complete the range of horizontal angle of view for each lens. (Give the answers correct to the nearest degree.)",
       "$A$: $84^\\circ - 122^\\circ$, $B$: $40^\\circ - 84^\\circ$, $C$: $10^\\circ - 40^\\circ$")
cb.add(K, N, 5, 228, "Investigation Task Q5", "short_answer",
       "According to the results of Q3 and Q4, which lenses should Peter choose in order to capture the image of the whole bridge?",
       "$A, B$")

if __name__ == "__main__":
    cb.save("2B Ch10 Trigonometry (1)", update_manifest=False)
