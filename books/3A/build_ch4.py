import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3A", "ch4", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3A", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Exercise 4.0 (p179)
    ("fig_ex40_1.png", 179, [110, 212, 290, 294]),
    ("fig_ex40_2.png", 179, [388, 198, 566, 300]),
    ("fig_ex40_3.png", 179, [666, 206, 856, 302]),
    ("fig_ex40_4.png", 179, [110, 350, 286, 444]),
    ("fig_ex40_5.png", 179, [388, 344, 560, 444]),
    ("fig_ex40_6.png", 179, [666, 352, 840, 444]),
    ("fig_ex40_7.png", 179, [752, 492, 922, 586]),
    ("fig_ex40_8.png", 179, [752, 608, 922, 700]),
    ("fig_ex40_9.png", 179, [698, 720, 922, 822]),

    # Concept Check 1 (p181)
    ("fig_cc1_1.png", 181, [154, 150, 902, 434]),

    # Concept Check 2 (p184)
    ("fig_cc2_1.png", 184, [152, 174, 294, 258]),
    ("fig_cc2_2.png", 184, [426, 186, 578, 258]),
    ("fig_cc2_3.png", 184, [704, 174, 842, 258]),

    # Classwork 4.1 (p184)
    ("fig_cw4_1a.png", 184, [728, 476, 932, 568]),
    ("fig_cw4_1b.png", 184, [728, 594, 942, 678]),

    # Classwork 4.2 - 4.3 (p185)
    ("fig_cw4_2.png", 185, [700, 178, 902, 244]),
    ("fig_cw4_3.png", 185, [710, 520, 896, 594]),

    # Consolidation 1 (p186)
    ("fig_con1_1.png", 186, [136, 166, 396, 256]),
    ("fig_con1_2.png", 186, [466, 164, 616, 260]),
    ("fig_con1_3.png", 186, [760, 268, 948, 372]),

    # Exercise 4.1 (p186-p189)
    ("fig_ex41_1.png", 186, [138, 566, 336, 658]),
    ("fig_ex41_2.png", 186, [416, 566, 594, 654]),
    ("fig_ex41_3.png", 186, [696, 566, 868, 672]),
    ("fig_ex41_4.png", 186, [138, 760, 344, 858]),
    ("fig_ex41_5.png", 186, [416, 760, 582, 888]),
    ("fig_ex41_6.png", 186, [696, 760, 888, 892]),
    ("fig_ex41_7.png", 187, [112, 118, 286, 210]),
    ("fig_ex41_8.png", 187, [388, 118, 618, 224]),
    ("fig_ex41_9.png", 187, [666, 118, 892, 220]),
    ("fig_ex41_10.png", 187, [112, 276, 282, 376]),
    ("fig_ex41_11.png", 187, [388, 276, 582, 386]),
    ("fig_ex41_12.png", 187, [666, 276, 886, 416]),
    ("fig_ex41_13.png", 187, [706, 428, 916, 536]),
    ("fig_ex41_14.png", 187, [718, 544, 922, 628]),
    ("fig_ex41_15.png", 187, [708, 668, 920, 764]),
    ("fig_ex41_16.png", 187, [692, 774, 922, 868]),
    ("fig_ex41_17.png", 188, [774, 98, 948, 202]),
    ("fig_ex41_18.png", 188, [706, 210, 948, 306]),
    ("fig_ex41_19.png", 188, [702, 326, 948, 452]),
    ("fig_ex41_20.png", 188, [714, 464, 948, 578]),
    ("fig_ex41_21.png", 188, [752, 602, 942, 732]),
    ("fig_ex41_22.png", 188, [696, 742, 948, 832]),
    ("fig_ex41_23.png", 188, [736, 850, 948, 932]),
    ("fig_ex41_24.png", 189, [702, 78, 920, 174]),
    ("fig_ex41_25.png", 189, [694, 186, 920, 260]),
    ("fig_ex41_26.png", 189, [702, 312, 920, 434]),

    # Concept Check 3 (p190)
    ("fig_cc3_1.png", 190, [152, 540, 326, 662]),
    ("fig_cc3_2.png", 190, [152, 664, 326, 786]),

    # Classwork 4.4 (p191)
    ("fig_cw4_4.png", 191, [742, 170, 860, 324]),

    # Concept Check 4 (p193)
    ("fig_cc4_1.png", 193, [126, 158, 376, 260]),
    ("fig_cc4_2.png", 193, [126, 294, 376, 444]),

    # Classwork 4.5 (p193)
    ("fig_cw4_5.png", 193, [714, 608, 888, 690]),

    # Classwork 4.6 (p194)
    ("fig_cw4_6.png", 194, [752, 186, 896, 278]),

    # Concept Check 5 (p196)
    ("fig_cc5_1.png", 196, [150, 134, 248, 224]),
    ("fig_cc5_2.png", 196, [564, 134, 660, 224]),

    # Classwork 4.7 (p196)
    ("fig_cw4_7.png", 196, [756, 398, 884, 498]),

    # Consolidation 2 (p197)
    ("fig_con2_1.png", 197, [118, 188, 280, 288]),
    ("fig_con2_2.png", 197, [388, 188, 610, 292]),
    ("fig_con2_3.png", 197, [666, 186, 782, 288]),
    ("fig_con2_4.png", 197, [732, 306, 922, 396]),
    ("fig_con2_5.png", 197, [802, 412, 922, 512]),

    # Exercise 4.2 (p197-p200)
    ("fig_ex42_1.png", 197, [118, 662, 280, 758]),
    ("fig_ex42_2.png", 197, [392, 662, 560, 766]),
    ("fig_ex42_3.png", 197, [666, 662, 800, 758]),
    ("fig_ex42_4.png", 197, [118, 822, 280, 938]),
    ("fig_ex42_5.png", 197, [392, 822, 578, 938]),
    ("fig_ex42_6.png", 197, [666, 822, 806, 938]),
    ("fig_ex42_7.png", 198, [144, 126, 282, 250]),
    ("fig_ex42_8.png", 198, [414, 132, 594, 252]),
    ("fig_ex42_9.png", 198, [694, 140, 830, 252]),
    ("fig_ex42_10.png", 198, [784, 260, 948, 362]),
    ("fig_ex42_11.png", 198, [742, 376, 922, 480]),
    ("fig_ex42_12.png", 198, [732, 496, 948, 592]),
    ("fig_ex42_13.png", 198, [728, 604, 942, 720]),
    ("fig_ex42_14.png", 198, [784, 738, 948, 846]),
    ("fig_ex42_15.png", 199, [804, 76, 922, 178]),
    ("fig_ex42_16.png", 199, [702, 198, 922, 294]),
    ("fig_ex42_17.png", 199, [714, 344, 922, 466]),
    ("fig_ex42_18.png", 199, [784, 490, 922, 588]),
    ("fig_ex42_19.png", 199, [752, 596, 916, 696]),
    ("fig_ex42_20.png", 199, [714, 710, 922, 830]),
    ("fig_ex42_21.png", 200, [742, 76, 948, 166]),
    ("fig_ex42_22.png", 200, [772, 184, 948, 286]),
    ("fig_ex42_23.png", 200, [732, 298, 948, 396]),
    ("fig_ex42_24.png", 200, [816, 404, 942, 514]),
    ("fig_ex42_25.png", 200, [742, 558, 948, 668]),

    # Concept Check 6 (p202)
    ("fig_cc6_1.png", 202, [306, 212, 520, 304]),
    ("fig_cc6_2.png", 202, [306, 554, 520, 646]),

    # Concept Check 7 (p203)
    ("fig_cc7_1.png", 203, [120, 692, 282, 774]),
    ("fig_cc7_2.png", 203, [402, 686, 560, 774]),
    ("fig_cc7_3.png", 203, [676, 692, 814, 774]),
    ("fig_cc7_4.png", 203, [128, 824, 266, 912]),
    ("fig_cc7_5.png", 203, [402, 824, 540, 912]),
    ("fig_cc7_6.png", 203, [676, 824, 830, 912]),

    # Classwork 4.8 - 4.10 (p204-p205)
    ("fig_cw4_8.png", 204, [724, 636, 928, 744]),
    ("fig_cw4_9.png", 205, [710, 156, 896, 252]),
    ("fig_cw4_10.png", 205, [712, 596, 888, 670]),

    # Consolidation 3 (p206)
    ("fig_con3_1.png", 206, [732, 120, 948, 226]),
    ("fig_con3_2.png", 206, [752, 240, 948, 314]),

    # Exercise 4.3 (p206-p208)
    ("fig_ex43_1.png", 206, [142, 444, 314, 530]),
    ("fig_ex43_2.png", 206, [414, 444, 594, 530]),
    ("fig_ex43_3.png", 206, [694, 444, 868, 530]),
    ("fig_ex43_4.png", 206, [138, 544, 296, 628]),
    ("fig_ex43_5.png", 206, [414, 544, 566, 628]),
    ("fig_ex43_6.png", 206, [694, 544, 872, 628]),
    ("fig_ex43_7.png", 206, [140, 718, 304, 792]),
    ("fig_ex43_8.png", 206, [414, 718, 592, 804]),
    ("fig_ex43_9.png", 206, [680, 718, 850, 812]),
    ("fig_ex43_10.png", 206, [784, 822, 948, 944]),
    ("fig_ex43_11.png", 207, [694, 74, 922, 156]),
    ("fig_ex43_12.png", 207, [660, 168, 922, 272]),
    ("fig_ex43_13.png", 207, [808, 290, 920, 404]),
    ("fig_ex43_14.png", 207, [720, 420, 920, 514]),
    ("fig_ex43_15.png", 207, [732, 524, 916, 646]),
    ("fig_ex43_16.png", 207, [714, 666, 920, 764]),
    ("fig_ex43_17.png", 207, [702, 782, 918, 882]),
    ("fig_ex43_18.png", 208, [782, 98, 948, 194]),
    ("fig_ex43_19.png", 208, [756, 210, 948, 294]),
    ("fig_ex43_20.png", 208, [748, 310, 948, 396]),
    ("fig_ex43_21.png", 208, [742, 412, 948, 516]),
    ("fig_ex43_22.png", 208, [752, 528, 948, 636]),
    ("fig_ex43_23.png", 208, [766, 650, 948, 774]),
    ("fig_ex43_24.png", 208, [732, 822, 940, 954]),

    # Classwork 4.11 - 4.13 (p209-p210)
    ("fig_cw4_11.png", 209, [710, 456, 892, 536]),
    ("fig_cw4_12.png", 209, [702, 762, 896, 882]),
    ("fig_cw4_13.png", 210, [742, 158, 892, 276]),

    # Consolidation 4 (p210)
    ("fig_con4_1.png", 210, [758, 558, 948, 646]),
    ("fig_con4_2.png", 210, [758, 658, 942, 742]),
    ("fig_con4_3.png", 210, [768, 756, 942, 846]),

    # Exercise 4.4 (p211-p213)
    ("fig_ex44_1.png", 211, [772, 146, 922, 236]),
    ("fig_ex44_2.png", 211, [784, 246, 922, 336]),
    ("fig_ex44_3.png", 211, [714, 344, 922, 420]),
    ("fig_ex44_4.png", 211, [762, 434, 922, 536]),
    ("fig_ex44_5.png", 211, [752, 544, 922, 656]),
    ("fig_ex44_6.png", 211, [718, 666, 922, 766]),
    ("fig_ex44_7.png", 211, [802, 774, 922, 880]),
    ("fig_ex44_8.png", 212, [790, 72, 948, 168]),
    ("fig_ex44_9.png", 212, [790, 186, 940, 308]),
    ("fig_ex44_10.png", 212, [802, 318, 948, 444]),
    ("fig_ex44_11.png", 212, [752, 464, 948, 578]),
    ("fig_ex44_12.png", 212, [718, 590, 942, 686]),
    ("fig_ex44_13.png", 212, [784, 730, 948, 822]),
    ("fig_ex44_14.png", 212, [772, 848, 948, 956]),
    ("fig_ex44_15.png", 213, [752, 72, 922, 176]),
    ("fig_ex44_16.png", 213, [778, 188, 922, 306]),
    ("fig_ex44_17.png", 213, [724, 324, 922, 446]),
    ("fig_ex44_18.png", 213, [752, 480, 922, 590]),
    ("fig_ex44_19.png", 213, [794, 610, 922, 730]),
    ("fig_ex44_20.png", 213, [780, 776, 922, 896]),

    # Classwork 4.14 - 4.19 (p215-p220)
    ("fig_cw4_14.png", 215, [714, 672, 882, 758]),
    ("fig_cw4_15.png", 216, [724, 188, 916, 276]),
    ("fig_cw4_16.png", 216, [732, 540, 902, 658]),
    ("fig_cw4_17.png", 218, [742, 200, 918, 288]),
    ("fig_cw4_18.png", 219, [714, 444, 886, 538]),
    ("fig_cw4_19.png", 220, [742, 186, 918, 328]),

    # Concept Check 8 (p219)
    ("fig_cc8_1.png", 219, [126, 134, 272, 244]),
    ("fig_cc8_2.png", 219, [538, 134, 682, 244]),

    # Consolidation 5 (p221)
    ("fig_con5_1.png", 221, [118, 174, 306, 278]),
    ("fig_con5_2.png", 221, [536, 162, 704, 282]),
    ("fig_con5_3.png", 221, [742, 294, 922, 390]),

    # Exercise 4.5 (p221-p224)
    ("fig_ex45_1.png", 221, [114, 528, 260, 628]),
    ("fig_ex45_2.png", 221, [388, 526, 566, 628]),
    ("fig_ex45_3.png", 221, [676, 526, 822, 628]),
    ("fig_ex45_4.png", 221, [118, 668, 272, 766]),
    ("fig_ex45_5.png", 221, [392, 668, 548, 766]),
    ("fig_ex45_6.png", 221, [676, 678, 830, 766]),
    ("fig_ex45_7.png", 221, [114, 832, 314, 932]),
    ("fig_ex45_8.png", 221, [394, 832, 602, 938]),
    ("fig_ex45_9.png", 221, [666, 832, 856, 964]),
    ("fig_ex45_10.png", 222, [138, 148, 312, 232]),
    ("fig_ex45_11.png", 222, [414, 148, 594, 248]),
    ("fig_ex45_12.png", 222, [694, 134, 856, 250]),
    ("fig_ex45_13.png", 222, [780, 260, 948, 376]),
    ("fig_ex45_14.png", 222, [742, 390, 948, 480]),
    ("fig_ex45_15.png", 222, [784, 502, 948, 606]),
    ("fig_ex45_16.png", 222, [752, 616, 948, 718]),
    ("fig_ex45_17.png", 222, [758, 738, 948, 836]),
    ("fig_ex45_18.png", 222, [688, 852, 948, 948]),
    ("fig_ex45_19.png", 223, [718, 78, 922, 190]),
    ("fig_ex45_20.png", 223, [748, 206, 922, 316]),
    ("fig_ex45_21.png", 223, [732, 358, 922, 474]),
    ("fig_ex45_22.png", 223, [724, 492, 922, 594]),
    ("fig_ex45_23.png", 223, [748, 606, 922, 712]),
    ("fig_ex45_24.png", 223, [752, 720, 922, 822]),
    ("fig_ex45_25.png", 223, [724, 840, 922, 944]),
    ("fig_ex45_26.png", 224, [808, 70, 948, 178]),
    ("fig_ex45_27.png", 224, [784, 198, 948, 304]),
    ("fig_ex45_28.png", 224, [704, 318, 948, 424]),
    ("fig_ex45_29.png", 224, [772, 444, 948, 556]),
    ("fig_ex45_30.png", 224, [732, 578, 948, 658]),
    ("fig_ex45_31.png", 224, [772, 686, 948, 794]),
    ("fig_ex45_32.png", 224, [742, 842, 948, 948]),

    # Classwork 4.20 - 4.22 (p226-p227)
    ("fig_cw4_20.png", 226, [720, 184, 920, 294]),
    ("fig_cw4_21.png", 226, [732, 588, 916, 670]),
    ("fig_cw4_22.png", 227, [700, 356, 906, 456]),

    # Consolidation 6 (p228)
    ("fig_con6_1.png", 228, [732, 118, 948, 224]),
    ("fig_con6_2.png", 228, [752, 236, 948, 336]),

    # Exercise 4.6 (p228-p229)
    ("fig_ex46_1.png", 228, [138, 474, 358, 556]),
    ("fig_ex46_2.png", 228, [414, 474, 622, 556]),
    ("fig_ex46_3.png", 228, [694, 474, 896, 556]),
    ("fig_ex46_4.png", 228, [784, 600, 942, 712]),
    ("fig_ex46_5.png", 228, [732, 722, 948, 848]),
    ("fig_ex46_6.png", 228, [784, 864, 948, 968]),
    ("fig_ex46_7.png", 229, [752, 98, 922, 190]),
    ("fig_ex46_8.png", 229, [724, 206, 922, 304]),
    ("fig_ex46_9.png", 229, [714, 318, 922, 412]),
    ("fig_ex46_10.png", 229, [732, 424, 922, 528]),
    ("fig_ex46_11.png", 229, [752, 552, 922, 646]),
    ("fig_ex46_12.png", 229, [732, 658, 922, 762]),
    ("fig_ex46_13.png", 229, [752, 842, 922, 968]),

    # Chapter Quiz (p230-p231)
    ("fig_cq2.png", 230, [342, 260, 488, 372]),
    ("fig_cq3.png", 230, [316, 428, 496, 506]),
    ("fig_cq4.png", 230, [742, 578, 946, 682]),
    ("fig_cq5.png", 230, [842, 748, 948, 882]),
    ("fig_cq6.png", 231, [742, 68, 916, 178]),
    ("fig_cq7a.png", 231, [142, 282, 398, 372]),
    ("fig_cq7b.png", 231, [548, 272, 718, 362]),
    ("fig_cq8.png", 231, [778, 420, 920, 608]),
    ("fig_cq9.png", 231, [714, 616, 920, 714]),
    ("fig_cq10.png", 231, [732, 792, 920, 896]),

    # Revision Exercise 4 (p232-p239)
    ("fig_rev4_1.png", 232, [138, 224, 322, 322]),
    ("fig_rev4_2.png", 232, [414, 224, 622, 322]),
    ("fig_rev4_3.png", 232, [694, 224, 868, 322]),
    ("fig_rev4_4.png", 232, [758, 336, 948, 418]),
    ("fig_rev4_5.png", 232, [138, 508, 304, 614]),
    ("fig_rev4_6.png", 232, [414, 512, 594, 618]),
    ("fig_rev4_7.png", 232, [694, 520, 848, 628]),
    ("fig_rev4_8.png", 232, [784, 646, 948, 744]),
    ("fig_rev4_9.png", 232, [772, 760, 948, 878]),
    ("fig_rev4_10.png", 233, [704, 92, 916, 198]),
    ("fig_rev4_11.png", 233, [714, 210, 922, 306]),
    ("fig_rev4_12.png", 233, [732, 322, 916, 416]),
    ("fig_rev4_13.png", 233, [752, 444, 916, 540]),
    ("fig_rev4_14.png", 233, [752, 548, 916, 650]),
    ("fig_rev4_15.png", 233, [732, 660, 922, 756]),
    ("fig_rev4_16.png", 233, [114, 842, 286, 956]),
    ("fig_rev4_17.png", 233, [388, 842, 578, 956]),
    ("fig_rev4_18.png", 233, [666, 854, 836, 956]),
    ("fig_rev4_19.png", 234, [784, 92, 948, 174]),
    ("fig_rev4_20.png", 234, [772, 188, 948, 294]),
    ("fig_rev4_21.png", 234, [766, 306, 948, 408]),
    ("fig_rev4_22.png", 234, [784, 448, 948, 536]),
    ("fig_rev4_23.png", 234, [784, 546, 948, 656]),
    ("fig_rev4_24.png", 234, [772, 666, 948, 796]),
    ("fig_rev4_25.png", 234, [752, 804, 948, 916]),
    ("fig_rev4_26.png", 235, [114, 140, 240, 240]),
    ("fig_rev4_27.png", 235, [526, 138, 686, 236]),
    ("fig_rev4_28.png", 235, [758, 250, 918, 356]),
    ("fig_rev4_29.png", 235, [748, 368, 922, 474]),
    ("fig_rev4_30.png", 235, [748, 486, 922, 594]),
    ("fig_rev4_32.png", 235, [680, 686, 920, 796]),
    ("fig_rev4_33.png", 235, [758, 810, 920, 932]),
    ("fig_rev4_34.png", 236, [804, 78, 948, 178]),
    ("fig_rev4_35.png", 236, [790, 190, 948, 306]),
    ("fig_rev4_36.png", 236, [752, 314, 938, 428]),
    ("fig_rev4_37.png", 236, [752, 444, 948, 546]),
    ("fig_rev4_38.png", 236, [778, 560, 948, 676]),
    ("fig_rev4_39.png", 236, [778, 684, 948, 782]),
    ("fig_rev4_40.png", 236, [772, 790, 948, 892]),
    ("fig_rev4_41.png", 237, [748, 72, 922, 176]),
    ("fig_rev4_42.png", 237, [708, 256, 922, 386]),
    ("fig_rev4_43.png", 237, [224, 476, 804, 596]),
    ("fig_rev4_44.png", 237, [310, 804, 492, 896]),
    ("fig_rev4_45.png", 237, [718, 818, 916, 922]),
    ("fig_rev4_46.png", 238, [246, 138, 412, 214]),
    ("fig_rev4_47.png", 238, [246, 312, 434, 392]),
    ("fig_rev4_48.png", 238, [240, 502, 418, 580]),
    ("fig_rev4_49.png", 238, [266, 678, 392, 774]),
    ("fig_rev4_50.png", 238, [676, 156, 840, 232]),
    ("fig_rev4_51.png", 238, [676, 336, 840, 412]),
    ("fig_rev4_52.png", 238, [742, 524, 948, 616]),
    ("fig_rev4_53a.png", 238, [582, 668, 760, 756]),
    ("fig_rev4_53b.png", 238, [784, 658, 942, 756]),
    ("fig_rev4_53c.png", 238, [586, 760, 752, 862]),
    ("fig_rev4_53d.png", 238, [784, 760, 942, 862]),
    ("fig_rev4_54.png", 239, [680, 102, 922, 180]),
    ("fig_rev4_55.png", 239, [688, 270, 922, 366]),
    ("fig_rev4_56.png", 239, [718, 428, 922, 530]),

    # Investigation Task (p240)
    ("fig_inv3.png", 240, [772, 742, 948, 822]),

    # Appendix Concept Check 9 (p241)
    ("fig_cc9_1.png", 241, [714, 662, 898, 770]),
    ("fig_cc9_2.png", 241, [120, 848, 298, 946]),
    ("fig_cc9_3.png", 241, [396, 848, 582, 946]),
    ("fig_cc9_4.png", 241, [670, 848, 846, 946]),

    # Appendix Concept Check 10 (p242)
    ("fig_cc10_1.png", 242, [742, 654, 870, 744]),
    ("fig_cc10_2.png", 242, [154, 800, 326, 880]),
    ("fig_cc10_3.png", 242, [426, 800, 594, 880]),
    ("fig_cc10_4.png", 242, [698, 800, 866, 880]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch4"))

cb = ChapterBuilder(
    4,
    "04 Quadrilaterals",
    "ch4",
    book_prefix="3A",
    book_name="教图 创新数学【教材 英文版】 3A",
    source_pdf=PDF_PATH,
)

# ==================== 04.01 Exercise 4.0 (1 - 9) ====================
N = "04.01 Exercise 4.0"
K = "ex4_0"
cb.add(K, N, 1, 179, "Ex 4.0 Q1", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $AFB$ and $CFD$ are straight lines.",
       "$x = 32^\\circ, y = 108^\\circ$", figure="fig_ex40_1.png")
cb.add(K, N, 2, 179, "Ex 4.0 Q2", "short_answer",
       "Find the unknown $x$ in the figure.",
       "$85^\\circ$", figure="fig_ex40_2.png")
cb.add(K, N, 3, 179, "Ex 4.0 Q3", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $BCD$ is a straight line.",
       "$x = 60^\\circ, y = 120^\\circ$", figure="fig_ex40_3.png")
cb.add(K, N, 4, 179, "Ex 4.0 Q4", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $BCD$ is a straight line.",
       "$x = 65^\\circ, y = 115^\\circ$", figure="fig_ex40_4.png")
cb.add(K, N, 5, 179, "Ex 4.0 Q5", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $\\triangle ABC \\cong \\triangle ADC$.",
       "$x = 5, y = 61^\\circ$", figure="fig_ex40_5.png")
cb.add(K, N, 6, 179, "Ex 4.0 Q6", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $ABD$ and $ACE$ are straight lines.",
       "$x = 50^\\circ, y = 56^\\circ$", figure="fig_ex40_6.png")
cb.add(K, N, 7, 179, "Ex 4.0 Q7", "short_answer",
       "In the figure, $AD // BC$ and $BA // CD$.\n(a) Prove that $\\triangle ABD \\cong \\triangle CDB$.\n(b) Hence, prove that $\\angle ABC = \\angle ADC$.",
       "(a) Proof.  (b) Proof.", figure="fig_ex40_7.png")
cb.add(K, N, 8, 179, "Ex 4.0 Q8", "short_answer",
       "In the figure, $ABCD$ is a quadrilateral. It is given that $p + q = r + s$. Prove that $AD // BC$.",
       "Proof.", figure="fig_ex40_8.png")
cb.add(K, N, 9, 179, "Ex 4.0 Q9", "short_answer",
       "In the figure, $BCE$ is a straight line. It is given that $AC = CD$, $\\angle BCD = \\angle ACE = 110^\\circ$ and $\\angle BAD = 140^\\circ$.\n(a) Find $\\angle ACD$.\n(b) Prove that $AD // BC$.\n(c) Prove that $AB = BC$.",
       "(a) $40^\\circ$  (b) Proof.  (c) Proof.", figure="fig_ex40_9.png")

# ==================== 04.02 Concept Check (1 - 11) ====================
N = "04.02 Concept Check"
K = "concept_check"
# CC1 (p181)
cb.add(K, N, 1, 181, "CC1 Q1", "short_answer",
       "Determine whether each of the following is a property of the quadrilaterals (Square, Rectangle, Rhombus, Parallelogram, Trapezium). If it is, put a '✓' in the box; otherwise, put a '✗'.\n(a) 4 right angles\n(b) 4 equal sides\n(c) Only 1 pair of parallel opposite sides\n(d) 2 pairs of parallel opposite sides",
       "(a) ✓, ✓, ✗, ✗, ✗  (b) ✓, ✗, ✓, ✗, ✗  (c) ✗, ✗, ✗, ✗, ✓  (d) ✓, ✓, ✓, ✓, ✗",
       figure="fig_cc1_1.png")
# CC2 (p184)
cb.add(K, N, 2, 184, "CC2 Q1", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknown angles. If it cannot be found, write down a '✗'.\n(a) $\\angle BAC$\n(b) $\\angle CAD$",
       "(a) ✗  (b) $30^\\circ$", figure="fig_cc2_1.png")
cb.add(K, N, 3, 184, "CC2 Q2", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknown angles.\n(a) $\\angle BAD$\n(b) $\\angle ADC$",
       "(a) $60^\\circ$  (b) $120^\\circ$", figure="fig_cc2_2.png")
cb.add(K, N, 4, 184, "CC2 Q3", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. Find the unknown sides. If it cannot be found, write down a '✗'.\n(a) $BC$\n(b) $CD$\n(c) $DE$\n(d) $AE$",
       "(a) $11$  (b) ✗  (c) ✗  (d) $8$", figure="fig_cc2_3.png")
# CC3 (p190)
cb.add(K, N, 5, 190, "CC3 Q1", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 8, y = 5$", figure="fig_cc3_1.png")
cb.add(K, N, 6, 190, "CC3 Q2", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 50^\\circ, y = 40^\\circ$", figure="fig_cc3_2.png")
# CC4 (p193)
cb.add(K, N, 7, 193, "CC4 Q1", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$, $y$ and $z$.",
       "$x = 90^\\circ, y = 65^\\circ, z = 65^\\circ$", figure="fig_cc4_1.png")
cb.add(K, N, 8, 193, "CC4 Q2", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AC$ and $BD$ intersect at $E$. Find the unknowns $w$, $x$, $y$ and $z$.",
       "$w = 5, x = 5, y = 4, z = 3$", figure="fig_cc4_2.png")
# CC5 (p196)
cb.add(K, N, 9, 196, "CC5 Q1", "short_answer",
       "In the figure, $ABCD$ is a square. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$, $y$ and $z$.",
       "$x = 6, y = 90^\\circ, z = 45^\\circ$", figure="fig_cc5_1.png")
cb.add(K, N, 10, 196, "CC5 Q2", "short_answer",
       "In the figure, $ABCD$ is a square. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$, $y$ and $z$.",
       "$x = 4, y = 4, z = 90^\\circ$", figure="fig_cc5_2.png")
# CC6 (p202)
cb.add(K, N, 11, 202, "CC6 Q1", "short_answer",
       "Amy's work: Consider a quadrilateral $ABCD$ with $AD = CB$ and $BA = DC$. Fill in the blanks in the proof.\nIn $\\triangle ABC$ and $\\triangle CDA$, $AD = CB$ (given), $BA = DC$ (given), $AC = CA$ (common side).\n$\\therefore \\triangle ABC \\cong \\triangle CDA$ (____)\n$\\therefore a = b$ (corr. $\\angle$s, $\\cong \\triangle$s)\n$\\therefore AD // BC$ (____)\n$\\because x = y$ (____)\n$\\therefore BA // CD$ (____)\n$\\therefore AD // BC$ and $BA // CD$. $\\therefore ABCD$ is a parallelogram. (by definition)",
       "$\\text{SSS}$; alt. $\\angle$s equal; corr. $\\angle$s, $\\cong \\triangle$s; alt. $\\angle$s equal",
       figure="fig_cc6_1.png")
cb.add(K, N, 12, 202, "CC6 Q2", "short_answer",
       "Hugo's work: Consider a quadrilateral $ABCD$ with $\\angle A = \\angle C$ and $\\angle B = \\angle D$. Let $\\angle A = \\angle C = x$ and $\\angle B = \\angle D = y$. Fill in the blanks.\n$x + y + x + y = (4 - 2) \\times 180^\\circ \\implies x + y = 180^\\circ$.\n$\\because \\angle A + \\angle B = x + y = 180^\\circ$, $\\therefore AD // BC$ (____).\n$\\because \\angle A + \\angle D = x + y = 180^\\circ$, $\\therefore BA // CD$ (____).\n$\\therefore ABCD$ is a parallelogram. (by definition)",
       "int. $\\angle$s supp.; int. $\\angle$s supp.", figure="fig_cc6_2.png")
# CC7 (p203)
cb.add(K, N, 13, 203, "CC7 Q1", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give the reason.",
       "Yes, opp. sides equal and //", figure="fig_cc7_1.png")
cb.add(K, N, 14, 203, "CC7 Q2", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give the reason.",
       "Yes, opp. sides equal", figure="fig_cc7_2.png")
cb.add(K, N, 15, 203, "CC7 Q3", "short_answer",
       "In the figure, $AC$ and $BD$ intersect at $E$. Determine whether $ABCD$ is always a parallelogram or not. If it is, give the reason.",
       "No", figure="fig_cc7_3.png")
cb.add(K, N, 16, 203, "CC7 Q4", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give the reason.",
       "No", figure="fig_cc7_4.png")
cb.add(K, N, 17, 203, "CC7 Q5", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give the reason.",
       "No", figure="fig_cc7_5.png")
cb.add(K, N, 18, 203, "CC7 Q6", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give the reason.",
       "Yes, opp. $\\angle$s equal", figure="fig_cc7_6.png")
# CC8 (p219)
cb.add(K, N, 19, 219, "CC8 Q1", "short_answer",
       "In the figure, $AMB$ and $ANC$ are straight lines. Fill in the blank.\n$\\because AM = MB$ and $AN = NC$\n$\\therefore MN // BC$ (____)",
       "mid-pt. theorem", figure="fig_cc8_1.png")
cb.add(K, N, 20, 219, "CC8 Q2", "short_answer",
       "In the figure, $AMB$ and $ANC$ are straight lines. Fill in the blank.\n$\\because AM = MB$ and $MN // BC$\n$\\therefore AN = NC$ (____)",
       "intercept theorem", figure="fig_cc8_2.png")
# CC9 (p241)
cb.add(K, N, 21, 241, "CC9 Q1", "short_answer",
       "In the figure, $ABCD$ is a kite, where $AB = BC$ and $AD = CD$. $AC$ and $BD$ intersect at $E$.\n(a) (i) Prove that $\\triangle ABD \\cong \\triangle CBD$. (ii) Hence, prove that $\\angle BAD = \\angle BCD$, $\\angle ABD = \\angle CBD$ and $\\angle ADB = \\angle CDB$.\n(b) (i) Prove that $\\triangle ABE \\cong \\triangle CBE$. (ii) Hence, prove that $AE = CE$ and $AC \\perp BD$.",
       "(a) Proof.  (b) Proof.", figure="fig_cc9_1.png")
cb.add(K, N, 22, 241, "CC9 Q2", "short_answer",
       "In the figure, $PQRS$ is a kite. $PR$ and $QS$ intersect at $T$. Find the unknowns $x$, $y$ and $z$.",
       "$x = 8, y = 3, z = 5$", figure="fig_cc9_2.png")
cb.add(K, N, 23, 241, "CC9 Q3", "short_answer",
       "In the figure, $PQRS$ is a kite. $PR$ and $QS$ intersect at $T$. Find the unknowns $c$ and $d$.",
       "$c = 65^\\circ, d = 85^\\circ$", figure="fig_cc9_3.png")
cb.add(K, N, 24, 241, "CC9 Q4", "short_answer",
       "In the figure, $PQRS$ is a kite. $PR$ and $QS$ intersect at $T$. Find the unknowns $x$ and $y$.",
       "$x = 90^\\circ, y = 60^\\circ$", figure="fig_cc9_4.png")
# CC10 (p242)
cb.add(K, N, 25, 242, "CC10 Q1", "short_answer",
       "In the figure, $ABCD$ is an isosceles trapezium, where $AD // BC$ and $AB = DC$. Construct $DE$ such that $E$ is a point lying on $BC$ and $BA // ED$.\n(a) Prove that $\\angle ABC = \\angle DCB$ and $\\angle DAB = \\angle ADC$.\n(b) Prove that $AC = DB$.",
       "(a) Proof.  (b) Proof.", figure="fig_cc10_1.png")
cb.add(K, N, 26, 242, "CC10 Q2", "short_answer",
       "In the figure, $EFGH$ is an isosceles trapezium, where $EH // FG$ and $EG = 13\\text{ cm}$. Find the unknowns $x$ and $y$.",
       "$x = 8, y = 4$", figure="fig_cc10_2.png")
cb.add(K, N, 27, 242, "CC10 Q3", "short_answer",
       "In the figure, $EFGH$ is an isosceles trapezium, where $EH // FG$. Find the unknowns $p$ and $q$.",
       "$p = 29^\\circ, q = 118^\\circ$", figure="fig_cc10_3.png")
cb.add(K, N, 28, 242, "CC10 Q4", "short_answer",
       "In the figure, $EFGH$ is an isosceles trapezium, where $EH // FG$. Find the unknowns $x$ and $y$.",
       "$x = 72^\\circ, y = 72^\\circ$", figure="fig_cc10_4.png")
# CC11 (p244)
cb.add(K, N, 29, 244, "CC11 Q1", "short_answer",
       "In the 'Guess My Quadrilateral' game (options: isosceles trapezium, rectangle, rhombus, kite), for Question 1 of the example, suggest a question for Amy to eliminate two options.",
       "Open-ended (e.g., 'Are its diagonals equal in length?' or 'Are all its sides equal?' — wait: 'Does it have two pairs of equal sides?' eliminates two options).")
cb.add(K, N, 30, 244, "CC11 Q2", "short_answer",
       "Play the 'Guess My Quadrilateral' game with your classmates using more quadrilaterals.",
       "Open-ended class activity.")

# ==================== 04.03 Classwork (4.1 - 4.22) ====================
N = "04.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 184, "CW 4.1", "short_answer",
       "In each of the following figures, $ABCD$ is a parallelogram. Find the unknowns.\n(a) Find $w$, $x$ and $y$.\n(b) $AC$ and $BD$ intersect at $O$. Find $z$.",
       "(a) $w = 4, x = 25^\\circ, y = 14$  (b) $8$",
       figure=["fig_cw4_1a.png", "fig_cw4_1b.png"])
cb.add(K, N, 2, 185, "CW 4.2", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $BC$ such that $AB = BE$. Find $\\angle BAE$.",
       "$69^\\circ$", figure="fig_cw4_2.png")
cb.add(K, N, 3, 185, "CW 4.3", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. It is given that $AC = 18\\text{ cm}$, $BD = 30\\text{ cm}$ and $\\angle BAC = 90^\\circ$.\n(a) Find $AB$.\n(b) Find the perimeter of $ABCD$, correct to 3 significant figures.",
       "(a) $12\\text{ cm}$  (b) $67.3\\text{ cm}$", figure="fig_cw4_3.png")
cb.add(K, N, 4, 191, "CW 4.4", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $AC$ and $BD$ intersect at $E$. Find $x$ and $y$.",
       "$x = 64^\\circ, y = 32^\\circ$", figure="fig_cw4_4.png")
cb.add(K, N, 5, 193, "CW 4.5", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AC$ and $BD$ intersect at $E$. Find $x$ and $y$.",
       "$x = 55^\\circ, y = 35^\\circ$", figure="fig_cw4_5.png")
cb.add(K, N, 6, 194, "CW 4.6", "short_answer",
       "In the figure, $PQRS$ is a rhombus. $PR$ and $QS$ intersect at $O$. It is given that $OQ = 24\\text{ cm}$ and the perimeter of $PQRS$ is $120\\text{ cm}$.\n(a) Find $PQ$ and $PR$.\n(b) Find the area of $PQRS$.",
       "(a) $PQ = 30\\text{ cm}, PR = 36\\text{ cm}$  (b) $864\\text{ cm}^2$", figure="fig_cw4_6.png")
cb.add(K, N, 7, 196, "CW 4.7", "short_answer",
       "In the figure, $ABCD$ is a square. $AGD$, $AFC$, $BEC$ and $EFG$ are straight lines. If $AE = GE$, find $\\angle CEG$.",
       "$78^\\circ$", figure="fig_cw4_7.png")
cb.add(K, N, 8, 204, "CW 4.8", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. If $BE = AF$, prove that $ABEF$ is a parallelogram.",
       "Proof.", figure="fig_cw4_8.png")
cb.add(K, N, 9, 205, "CW 4.9", "short_answer",
       "In the figure, $ABCD$ is a quadrilateral.\n(a) Find $x$.\n(b) Prove that $ABCD$ is a parallelogram.",
       "(a) $40^\\circ$  (b) Proof.", figure="fig_cw4_9.png")
cb.add(K, N, 10, 205, "CW 4.10", "short_answer",
       "In the figure, $BEFD$ is a straight line such that $BE = DF$. $ABCD$ is a parallelogram. Prove that $AECF$ is a parallelogram.",
       "Proof.", figure="fig_cw4_10.png")
cb.add(K, N, 11, 209, "CW 4.11", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ and $F$ are points lying on $BD$ such that $BE = DF$. Prove that $AE = CF$.",
       "Proof.", figure="fig_cw4_11.png")
cb.add(K, N, 12, 209, "CW 4.12", "short_answer",
       "In the figure, $ACDE$ is a rectangle. $BCD$ is a straight line. Given that $\\angle BAC = \\angle ACE$, prove that $BD = 2AE$.",
       "Proof.", figure="fig_cw4_12.png")
cb.add(K, N, 13, 210, "CW 4.13", "short_answer",
       "In the figure, $ABCD$ is a square. $AEC$ is a straight line.\n(a) Prove that $\\triangle BCE \\cong \\triangle DCE$.\n(b) If $\\angle CBE = 32^\\circ$, find $\\angle BED$.",
       "(a) Proof.  (b) $154^\\circ$", figure="fig_cw4_13.png")
cb.add(K, N, 14, 215, "CW 4.14", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AB$ and $AC$ respectively. Find $x$ and $y$.",
       "$x = 63^\\circ, y = 16$", figure="fig_cw4_14.png")
cb.add(K, N, 15, 216, "CW 4.15", "short_answer",
       "In the figure, $ACDE$ is a parallelogram. $AGC$, $AHD$, $BCD$, $CHE$ and $FGH$ are straight lines. $F$ is the mid-point of $AB$. Find $\\angle FAH$.",
       "$65^\\circ$", figure="fig_cw4_15.png")
cb.add(K, N, 16, 216, "CW 4.16", "short_answer",
       "In the figure, $E$, $F$, $G$ and $H$ are the mid-points of $AB$, $BC$, $CD$ and $AD$ respectively. Prove that $EFGH$ is a parallelogram.",
       "Proof.", figure="fig_cw4_16.png")
cb.add(K, N, 17, 218, "CW 4.17", "short_answer",
       "In the figure, $AEFB$ and $DGHC$ are straight lines. It is given that $AD // EG // FH // BC$. Find $EF$ and $DG$.",
       "$EF = 3, DG = 8$", figure="fig_cw4_17.png")
cb.add(K, N, 18, 219, "CW 4.18", "short_answer",
       "In the figure, $ACE$, $BDF$, $BGE$ and $CGD$ are straight lines. Given that $AB // CD // EF$ and $AC = CE$, find the values of $a$, $b$ and $c$.",
       "$a = 10, b = 6, c = 12$", figure="fig_cw4_18.png")
cb.add(K, N, 19, 220, "CW 4.19", "short_answer",
       "In the figure, $D$ is the mid-point of $BF$. $AGHF$, $BGCE$ and $CHD$ are straight lines. It is given that $DH = 1\\text{ cm}$ and $HC = 3\\text{ cm}$.\n(a) Prove that $\\triangle ABG \\sim \\triangle FEG$.\n(b) Find $FG : FA$.",
       "(a) Proof.  (b) $4 : 5$", figure="fig_cw4_19.png")
cb.add(K, N, 20, 226, "CW 4.20", "short_answer",
       "In the figure, $D$ is a point lying on $AC$ such that $AD : DC = 5 : 3$. If the area of $\\triangle BCD$ is $36\\text{ cm}^2$, find the area of $\\triangle ABC$.",
       "$96\\text{ cm}^2$", figure="fig_cw4_20.png")
cb.add(K, N, 21, 226, "CW 4.21", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $CD$ such that $CE : ED = 3 : 1$. Find the ratio of the area of $\\triangle BCE$ to the area of quadrilateral $ABED$.",
       "$3 : 5$", figure="fig_cw4_21.png")
cb.add(K, N, 22, 227, "CW 4.22", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $BC$ such that $BE : EC = 2 : 1$. $AE$ and $BD$ intersect at $F$. It is given that the area of $\\triangle ABF$ is $42\\text{ cm}^2$.\n(a) Find the area of $\\triangle ADF$.\n(b) Find the area of $\\triangle BEF$.\n(c) Find the area of $CDFE$.",
       "(a) $63\\text{ cm}^2$  (b) $28\\text{ cm}^2$  (c) $77\\text{ cm}^2$", figure="fig_cw4_22.png")

# ==================== 04.04 Consolidation (1 - 6) ====================
N = "04.04 Consolidation"
K = "consolidation"
# Con 1 (p186)
cb.add(K, N, 1, 186, "Con 1 Q1", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknowns $p$ and $q$.",
       "$p = 11, q = 5$", figure="fig_con1_1.png")
cb.add(K, N, 2, 186, "Con 1 Q2", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknown angle.",
       "$41^\\circ$", figure="fig_con1_2.png")
cb.add(K, N, 3, 186, "Con 1 Q3", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknown angle.",
       "$15^\\circ$", figure="fig_con1_3.png")
# Con 2 (p197)
cb.add(K, N, 4, 197, "Con 2 Q1", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $AEC$ and $BED$ are straight lines. Find the unknown $x$.",
       "$23^\\circ$", figure="fig_con2_1.png")
cb.add(K, N, 5, 197, "Con 2 Q2", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AEC$ and $BED$ are straight lines. Find the unknowns $x$ and $y$.",
       "$x = 58^\\circ, y = 10$", figure="fig_con2_2.png")
cb.add(K, N, 6, 197, "Con 2 Q3", "short_answer",
       "In the figure, $ABCD$ is a square. $CFD$, $AEF$ and $BED$ are straight lines. Find the unknowns $x$ and $y$.",
       "$x = 40^\\circ, y = 85^\\circ$", figure="fig_con2_3.png")
cb.add(K, N, 7, 197, "Con 2 Q4", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $CDE$ is a straight line and $CD = DE$. Find $\\angle BCA$.",
       "$36^\\circ$", figure="fig_con2_4.png")
cb.add(K, N, 8, 197, "Con 2 Q5", "short_answer",
       "In the figure, $ABCD$ is a square. $\\triangle CDE$ is an equilateral triangle. $BD$ and $CE$ intersect at $F$. Find $\\angle DBE$.",
       "$30^\\circ$", figure="fig_con2_5.png")
# Con 3 (p206)
cb.add(K, N, 9, 206, "Con 3 Q1", "short_answer",
       "In the figure, $AF = BG = CD$, $AB = FG$ and $BG // CD$. Prove that each of the following quadrilaterals is a parallelogram.\n(a) $ABGF$\n(b) $BCDG$\n(c) $DEFG$\n(d) $ACDF$",
       "(a) Proof.  (b) Proof.  (c) Proof.  (d) Proof.", figure="fig_con3_1.png")
cb.add(K, N, 10, 206, "Con 3 Q2", "short_answer",
       "In the figure, $\\angle BAC = \\angle DCA = 90^\\circ$ and $AD = BC$.\n(a) Prove that $\\triangle ABC \\cong \\triangle CDA$.\n(b) Prove that $ABCD$ is a parallelogram.",
       "(a) Proof.  (b) Proof.", figure="fig_con3_2.png")
# Con 4 (p210)
cb.add(K, N, 11, 210, "Con 4 Q1", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $A$ and $B$ are points lying on $SR$ and $PS$ respectively such that $QA \\perp SR$ and $QB \\perp PS$. Prove that $\\triangle BQP \\sim \\triangle AQR$.",
       "Proof.", figure="fig_con4_1.png")
cb.add(K, N, 12, 210, "Con 4 Q2", "short_answer",
       "In the figure, $PQRS$ is a rectangle. $A$ and $C$ are points lying on $PS$ and $QR$ respectively such that $AQ // SC$. $CP$ and $AQ$ intersect at $B$. $AR$ and $CS$ intersect at $D$. Prove that $\\triangle AQR \\cong \\triangle CSP$.",
       "Proof.", figure="fig_con4_2.png")
cb.add(K, N, 13, 210, "Con 4 Q3", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $E$ and $F$ are the mid-points of $BC$ and $CD$ respectively. Prove that $AE = AF$.",
       "Proof.", figure="fig_con4_3.png")
# Con 5 (p221)
cb.add(K, N, 14, 221, "Con 5 Q1", "short_answer",
       "In the figure, $ABD$ and $ACE$ are straight lines. It is given that $AD = ED$. Find the unknown $x$.",
       "$70^\\circ$", figure="fig_con5_1.png")
cb.add(K, N, 15, 221, "Con 5 Q2", "short_answer",
       "In the figure, $ABD$ and $ACE$ are straight lines. Find the unknown $y$.",
       "$20$", figure="fig_con5_2.png")
cb.add(K, N, 16, 221, "Con 5 Q3", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ and $F$ are the mid-points of $AD$ and $BC$ respectively. $AGHC$ is a straight line.\n(a) Prove that $BEDF$ is a parallelogram.\n(b) Prove that $AG = GH = HC$.",
       "(a) Proof.  (b) Proof.", figure="fig_con5_3.png")
# Con 6 (p228)
cb.add(K, N, 17, 228, "Con 6 Q1", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $AD$ such that $AE = 2DE$. Determine whether each of the following is true or false.\n(a) $\\text{Area of } \\triangle ABE : \\text{Area of } \\triangle CDE = 4 : 1$\n(b) $\\text{Area of } \\triangle ABE : \\text{Area of } \\triangle BCE = 2 : 3$\n(c) $\\text{Area of } \\triangle ABE + \\text{Area of } \\triangle CDE = \\text{Area of } \\triangle BCE$",
       "(a) False  (b) True  (c) True", figure="fig_con6_1.png")
cb.add(K, N, 18, 228, "Con 6 Q2", "short_answer",
       "In the figure, $D$ and $E$ are points lying on $AB$ and $AC$ respectively such that $AD : DB = 3 : 2$ and $AE : EC = 3 : 4$. Find the ratio of\n(a) the area of $\\triangle ABC$ to the area of $\\triangle BCD$,\n(b) the area of $\\triangle ABC$ to the area of $\\triangle BCE$,\n(c) the area of $\\triangle BCD$ to the area of $\\triangle BCE$.",
       "(a) $5 : 2$  (b) $7 : 4$  (c) $7 : 10$", figure="fig_con6_2.png")

# ==================== 04.05 Exercise 4.1 (1 - 26) ====================
N = "04.05 Exercise 4.1"
K = "ex4_1"
cb.add(K, N, 1, 186, "Ex 4.1 Q1", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknowns $x$ and $y$.",
       "$x = 2, y = 3$", figure="fig_ex41_1.png")
cb.add(K, N, 2, 186, "Ex 4.1 Q2", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknowns $x$ and $y$.",
       "$x = 50^\\circ, y = 130^\\circ$", figure="fig_ex41_2.png")
cb.add(K, N, 3, 186, "Ex 4.1 Q3", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknowns $s$ and $t$.",
       "$s = 9, t = 7$", figure="fig_ex41_3.png")
cb.add(K, N, 4, 186, "Ex 4.1 Q4", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknowns $a$ and $b$.",
       "$a = 3, b = 6$", figure="fig_ex41_4.png")
cb.add(K, N, 5, 186, "Ex 4.1 Q5", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknowns $h$ and $k$.",
       "$h = 21^\\circ, k = 25^\\circ$", figure="fig_ex41_5.png")
cb.add(K, N, 6, 186, "Ex 4.1 Q6", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknowns $x$ and $y$.",
       "$x = 2, y = 5$", figure="fig_ex41_6.png")
cb.add(K, N, 7, 186, "Ex 4.1 Q7", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. Find the unknowns $a$ and $b$.",
       "$a = 4, b = 6$", figure="fig_ex41_7.png")
cb.add(K, N, 8, 186, "Ex 4.1 Q8", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 3, y = 42^\\circ$", figure="fig_ex41_8.png")
cb.add(K, N, 9, 186, "Ex 4.1 Q9", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 2, y = 17^\\circ$", figure="fig_ex41_9.png")
cb.add(K, N, 10, 187, "Ex 4.1 Q10", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. Find the unknowns $b$ and $c$.",
       "$b = 4, c = 8$", figure="fig_ex41_10.png")
cb.add(K, N, 11, 187, "Ex 4.1 Q11", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. Find the unknowns $h$ and $k$.",
       "$h = 6, k = 9$", figure="fig_ex41_11.png")
cb.add(K, N, 12, 187, "Ex 4.1 Q12", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 4, y = 5$", figure="fig_ex41_12.png")
cb.add(K, N, 13, 187, "Ex 4.1 Q13", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $PR$ and $QS$ intersect perpendicularly at $T$. Find $QS$.",
       "$60\\text{ cm}$", figure="fig_ex41_13.png")
cb.add(K, N, 14, 187, "Ex 4.1 Q14", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $AD$ such that $CD = DE$.\n(a) Find $\\angle DCE$.\n(b) Find $\\angle AEC$.",
       "(a) $67.5^\\circ$  (b) $112.5^\\circ$", figure="fig_ex41_14.png")
cb.add(K, N, 15, 187, "Ex 4.1 Q15", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $AD$ such that $AE = BE = CD$. Find $\\angle BAE$.",
       "$60^\\circ$", figure="fig_ex41_15.png")
cb.add(K, N, 16, 187, "Ex 4.1 Q16", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $PTS$ is a straight line. Find $x$ and $y$.",
       "$x = 29^\\circ, y = 151^\\circ$", figure="fig_ex41_16.png")
cb.add(K, N, 17, 188, "Ex 4.1 Q17", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $BC$ produced such that $DE \\perp BE$. It is given that the perimeter of parallelogram $ABCD$ is $30\\text{ cm}$.\n(a) Find $BC$.\n(b) Find the area of $ABCD$.",
       "(a) $5\\text{ cm}$  (b) $40\\text{ cm}^2$", figure="fig_ex41_17.png")
cb.add(K, N, 18, 188, "Ex 4.1 Q18", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AC$ and $BD$ intersect at $E$. $AC \\perp AB$, $BD = 20\\text{ cm}$ and $AC = 12\\text{ cm}$.\n(a) Find $AB$.\n(b) Find the area of $ABCD$.",
       "(a) $8\\text{ cm}$  (b) $96\\text{ cm}^2$", figure="fig_ex41_18.png")
cb.add(K, N, 19, 188, "Ex 4.1 Q19", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $PR$ and $QS$ intersect at $T$. It is given that $PR \\perp QR$.\n(a) Find the area of $\\triangle QRS$.\n(b) Find $QS$.\n(c) Find the shortest distance from $R$ to $QS$.\n(Give the answers correct to 3 significant figures if necessary.)",
       "(a) $54\\text{ cm}^2$  (b) $21.6\\text{ cm}$  (c) $4.99\\text{ cm}$", figure="fig_ex41_19.png")
cb.add(K, N, 20, 188, "Ex 4.1 Q20", "short_answer",
       "In the figure, $ABCG$ and $AEFG$ are parallelograms. $AE$ and $CG$ intersect at $D$. Find $\\angle EFG$.",
       "$50^\\circ$", figure="fig_ex41_20.png")
cb.add(K, N, 21, 188, "Ex 4.1 Q21", "short_answer",
       "In the figure, $ABCD$ and $BCEF$ are parallelograms. $BDF$ is a straight line.\n(a) Find $\\angle BDC$.\n(b) Find $\\angle ADF$.",
       "(a) $67^\\circ$  (b) $109^\\circ$", figure="fig_ex41_21.png")
cb.add(K, N, 22, 188, "Ex 4.1 Q22", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $QTR$ is a straight line. Does $PT$ bisect $\\angle QPS$? Explain your answer.",
       "No", figure="fig_ex41_22.png")
cb.add(K, N, 23, 188, "Ex 4.1 Q23", "short_answer",
       "In the figure, $BCDE$ is a parallelogram. $E$ is a point lying on $AD$ such that $AB = BE$. Is $AB$ perpendicular to $BE$? Explain your answer.",
       "Yes", figure="fig_ex41_23.png")
cb.add(K, N, 24, 189, "Ex 4.1 Q24", "short_answer",
       "In the figure, $ABCD$ and $CEFG$ are parallelograms. $BGC$, $CHD$, $DFG$ and $EHF$ are straight lines.\n(a) Find $\\angle DGC$.\n(b) Is $\\triangle CEH$ an isosceles triangle? Explain your answer.",
       "(a) $70^\\circ$  (b) Yes", figure="fig_ex41_24.png")
cb.add(K, N, 25, 189, "Ex 4.1 Q25", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $T$ is a point lying on $QR$ such that $PS = ST$.\n(a) Find $\\angle PST$.\n(b) If $PQ = 10\\text{ cm}$, find $TR$.",
       "(a) $22^\\circ$  (b) $10\\text{ cm}$", figure="fig_ex41_25.png")
cb.add(K, N, 26, 189, "Ex 4.1 Q26", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $PR$ and $QS$ intersect at $T$. $\\triangle PTU$ is an equilateral triangle with side $10\\text{ cm}$. $RSU$ is a straight line.\n(a) Find $TR$.\n(b) Find $\\angle RUT$ and $\\angle PRU$.\n(c) Find the area of $\\triangle PRU$ correct to 3 significant figures.",
       "(a) $10\\text{ cm}$  (b) $\\angle RUT = 30^\\circ, \\angle PRU = 30^\\circ$  (c) $86.6\\text{ cm}^2$",
       figure="fig_ex41_26.png")

# ==================== 04.06 Exercise 4.2 (1 - 25) ====================
N = "04.06 Exercise 4.2"
K = "ex4_2"
cb.add(K, N, 1, 197, "Ex 4.2 Q1", "short_answer",
       "In the figure, $PQRS$ is a rectangle. $PR$ and $QS$ intersect at $T$. Find the unknowns $x$ and $y$.",
       "$x = 7, y = 32^\\circ$", figure="fig_ex42_1.png")
cb.add(K, N, 2, 197, "Ex 4.2 Q2", "short_answer",
       "In the figure, $PQRS$ is a rectangle. $PR$ and $QS$ intersect at $T$. Find the unknowns $a$ and $b$.",
       "$a = 3, b = 6$", figure="fig_ex42_2.png")
cb.add(K, N, 3, 197, "Ex 4.2 Q3", "short_answer",
       "In the figure, $PQRS$ is a rectangle. $PR$ and $QS$ intersect at $T$. Find the unknowns $x$ and $y$.",
       "$x = 38^\\circ, y = 52^\\circ$", figure="fig_ex42_3.png")
cb.add(K, N, 4, 197, "Ex 4.2 Q4", "short_answer",
       "In the figure, $ABCD$ is a rhombus. Find the unknowns $x$ and $y$.",
       "$x = 53^\\circ, y = 74^\\circ$", figure="fig_ex42_4.png")
cb.add(K, N, 5, 197, "Ex 4.2 Q5", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 18^\\circ, y = 32^\\circ$", figure="fig_ex42_5.png")
cb.add(K, N, 6, 197, "Ex 4.2 Q6", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 6, y = 4$", figure="fig_ex42_6.png")
cb.add(K, N, 7, 198, "Ex 4.2 Q7", "short_answer",
       "In the figure, $CDEF$ is a square. $CE$ and $DF$ intersect at $G$. Find the unknowns $x$ and $y$.",
       "$x = 15^\\circ, y = 9^\\circ$", figure="fig_ex42_7.png")
cb.add(K, N, 8, 198, "Ex 4.2 Q8", "short_answer",
       "In the figure, $CDEF$ is a square. $CGF$ is a straight line. Find the unknowns $a$ and $b$.",
       "$a = 25^\\circ, b = 3$", figure="fig_ex42_8.png")
cb.add(K, N, 9, 198, "Ex 4.2 Q9", "short_answer",
       "In the figure, $CDEF$ is a square. $CHF$, $DGF$ and $EGH$ are straight lines. Find the unknowns $x$ and $y$.",
       "$x = 55^\\circ, y = 125^\\circ$", figure="fig_ex42_9.png")
cb.add(K, N, 10, 198, "Ex 4.2 Q10", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $E$ is a point lying inside the rectangle such that $AB = BE = CE$. It is given that $\\angle BCE = 40^\\circ$.\n(a) Find $\\angle ABE$.\n(b) Find $\\angle DAE$.",
       "(a) $50^\\circ$  (b) $25^\\circ$", figure="fig_ex42_10.png")
cb.add(K, N, 11, 198, "Ex 4.2 Q11", "short_answer",
       "In the figure, $CDEF$ is a rectangle. $CE$ and $DF$ intersect at $G$. Find the perimeter of rectangle $CDEF$.",
       "$84\\text{ cm}$", figure="fig_ex42_11.png")
cb.add(K, N, 12, 198, "Ex 4.2 Q12", "short_answer",
       "In the figure, $PQTS$ is a rectangle. $QTR$ is a straight line.\n(a) Find $TR$.\n(b) If the perimeter of $PQRS$ is $76\\text{ cm}$, find $PS$.",
       "(a) $8\\text{ cm}$  (b) $18\\text{ cm}$", figure="fig_ex42_12.png")
cb.add(K, N, 13, 198, "Ex 4.2 Q13", "short_answer",
       "In the figure, $PQRS$ is a rhombus. $U$ is a point lying on $QR$ such that $SU$ and $PR$ intersect at $T$. It is given that $PS = PT$.\n(a) Find $\\angle PTS$.\n(b) Find $\\angle RSU$.",
       "(a) $70^\\circ$  (b) $30^\\circ$", figure="fig_ex42_13.png")
cb.add(K, N, 14, 198, "Ex 4.2 Q14", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $E$ is a point lying on $AD$ such that $AB = BE$. Find $\\angle DBE$.",
       "$15^\\circ$", figure="fig_ex42_14.png")
cb.add(K, N, 15, 199, "Ex 4.2 Q15", "short_answer",
       "In the figure, $PQRS$ is a square. $PR$ and $QS$ intersect at $T$. If the area of $PQRS$ is $512\\text{ cm}^2$, find $QT$.",
       "$16\\text{ cm}$", figure="fig_ex42_15.png")
cb.add(K, N, 16, 199, "Ex 4.2 Q16", "short_answer",
       "In the figure, $ABCD$ is a square. $CDE$ is a straight line. Find $\\angle DBE$.",
       "$20^\\circ$", figure="fig_ex42_16.png")
cb.add(K, N, 17, 199, "Ex 4.2 Q17", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AC$ and $BD$ intersect at $E$. It is given that $AC = 24\\text{ cm}$ and the perimeter of $ABCD$ is $52\\text{ cm}$.\n(a) Find $AB$ and $BE$.\n(b) Find the area of rhombus $ABCD$.",
       "(a) $AB = 13\\text{ cm}, BE = 5\\text{ cm}$  (b) $120\\text{ cm}^2$", figure="fig_ex42_17.png")
cb.add(K, N, 18, 199, "Ex 4.2 Q18", "short_answer",
       "In the figure, $ABCD$ is a square. $AC$ and $BD$ intersect at $E$. $F$ is a point lying on $AC$ such that $AB = AF$. Find $\\angle EBF$.",
       "$22.5^\\circ$", figure="fig_ex42_18.png")
cb.add(K, N, 19, 199, "Ex 4.2 Q19", "short_answer",
       "In the figure, $CDEF$ is a rhombus. $G$ is a point lying inside $\\triangle CEF$ such that $CG$ bisects $\\angle ECF$ and $EG$ bisects $\\angle CEF$. Find $\\angle CGE$.",
       "$145^\\circ$", figure="fig_ex42_19.png")
cb.add(K, N, 20, 199, "Ex 4.2 Q20", "short_answer",
       "In the figure, $PQRS$ is a square and $TQRV$ is a rhombus. $PQ$ and $TV$ intersect at $W$. $QS$ and $RV$ intersect at $U$. Find $\\angle VQU$.",
       "$17^\\circ$", figure="fig_ex42_20.png")
cb.add(K, N, 21, 200, "Ex 4.2 Q21", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AED$ and $BAF$ are straight lines. If $AE = EF$ and $\\angle AEF = 76^\\circ$, find $\\angle BCA$.",
       "$64^\\circ$", figure="fig_ex42_21.png")
cb.add(K, N, 22, 200, "Ex 4.2 Q22", "short_answer",
       "In the figure, $ABCD$ is a square. $BEC$ and $CFDG$ are straight lines. It is given that $\\triangle ABE \\cong \\triangle ADG$ and $\\triangle AEF \\cong \\triangle AGF$.\n(a) Find $\\angle EAF$.\n(b) Find $\\angle AEF$.",
       "(a) $45^\\circ$  (b) $63^\\circ$", figure="fig_ex42_22.png")
cb.add(K, N, 23, 200, "Ex 4.2 Q23", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $E$ and $F$ are points lying on $AB$ and $BC$ respectively such that $AE = CF$. $\\angle BCD = 50^\\circ$ and $\\angle EDF = 36^\\circ$.\n(a) Is $\\angle ADE$ equal to $\\angle CDF$? Explain your answer.\n(b) Find $\\angle AED$.",
       "(a) Yes  (b) $83^\\circ$", figure="fig_ex42_23.png")
cb.add(K, N, 24, 200, "Ex 4.2 Q24", "short_answer",
       "In the figure, $CDEF$ is a square, $DEI$ is an equilateral triangle and $DGHI$ is a parallelogram. $CIH$, $EHF$, $EJI$ and $GJH$ are straight lines.\n(a) Is $\\triangle EHJ$ an isosceles triangle? Explain your answer.\n(b) Find $\\angle GHI$.",
       "(a) Yes  (b) $75^\\circ$", figure="fig_ex42_24.png")
cb.add(K, N, 25, 200, "Ex 4.2 Q25", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $AC$ and $BD$ intersect at $E$. $F$ is a point lying on $BC$ such that $AF$ bisects $\\angle BAD$ and intersects $BD$ at $G$. If $\\angle CAF = 15^\\circ$, find $\\angle BEF$.",
       "$75^\\circ$", figure="fig_ex42_25.png")

# ==================== 04.07 Exercise 4.3 (1 - 24) ====================
N = "04.07 Exercise 4.3"
K = "ex4_3"
cb.add(K, N, 1, 206, "Ex 4.3 Q1", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give a reason.",
       "Yes, opp. $\\angle$s equal", figure="fig_ex43_1.png")
cb.add(K, N, 2, 206, "Ex 4.3 Q2", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give a reason.",
       "Yes, opp. sides equal and //", figure="fig_ex43_2.png")
cb.add(K, N, 3, 206, "Ex 4.3 Q3", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give a reason.",
       "Yes, diags. bisect each other", figure="fig_ex43_3.png")
cb.add(K, N, 4, 206, "Ex 4.3 Q4", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give a reason.",
       "Yes, opp. sides equal", figure="fig_ex43_4.png")
cb.add(K, N, 5, 206, "Ex 4.3 Q5", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give a reason.",
       "No", figure="fig_ex43_5.png")
cb.add(K, N, 6, 206, "Ex 4.3 Q6", "short_answer",
       "Determine whether $ABCD$ is always a parallelogram or not. If it is, give a reason.",
       "No", figure="fig_ex43_6.png")
cb.add(K, N, 7, 206, "Ex 4.3 Q7", "short_answer",
       "In the figure, prove that $ABCD$ is a parallelogram.",
       "Proof.", figure="fig_ex43_7.png")
cb.add(K, N, 8, 206, "Ex 4.3 Q8", "short_answer",
       "In the figure, prove that $ABCD$ is a parallelogram.",
       "Proof.", figure="fig_ex43_8.png")
cb.add(K, N, 9, 206, "Ex 4.3 Q9", "short_answer",
       "In the figure, $AC$ and $BD$ intersect at $E$. Prove that $ABCD$ is a parallelogram.",
       "Proof.", figure="fig_ex43_9.png")
cb.add(K, N, 10, 206, "Ex 4.3 Q10", "short_answer",
       "In the figure, the perimeter of $ABCD$ is $60$.\n(a) Find $x$.\n(b) Prove that $ABCD$ is a parallelogram.",
       "(a) $5$  (b) Proof.", figure="fig_ex43_10.png")
cb.add(K, N, 11, 207, "Ex 4.3 Q11", "short_answer",
       "In the figure, $AB // DC$.\n(a) Find $x$.\n(b) Prove that $ABCD$ is a parallelogram.",
       "(a) $45^\\circ$  (b) Proof.", figure="fig_ex43_11.png")
cb.add(K, N, 12, 207, "Ex 4.3 Q12", "short_answer",
       "In the figure, $ABCF$ is a parallelogram.\n(a) Find $CF$.\n(b) Prove that $CDEF$ is a parallelogram.",
       "(a) $15\\text{ cm}$  (b) Proof.", figure="fig_ex43_12.png")
cb.add(K, N, 13, 207, "Ex 4.3 Q13", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. It is given that $PQ = TU$ and $RU = ST$. Prove that $RSTU$ is a parallelogram.",
       "Proof.", figure="fig_ex43_13.png")
cb.add(K, N, 14, 207, "Ex 4.3 Q14", "short_answer",
       "In the figure, $DEC$ is a straight line. $\\angle BEC = \\angle BCE$, $AB = DE$ and $AD = BC$. Prove that $ABED$ is a parallelogram.",
       "Proof.", figure="fig_ex43_14.png")
cb.add(K, N, 15, 207, "Ex 4.3 Q15", "short_answer",
       "In the figure, $PQRS$ is a quadrilateral.\n(a) Find $x$.\n(b) Prove that $PQRS$ is a parallelogram.",
       "(a) $39^\\circ$  (b) Proof.", figure="fig_ex43_15.png")
cb.add(K, N, 16, 207, "Ex 4.3 Q16", "short_answer",
       "In the figure, $ABCD$ is a quadrilateral. Prove that $ABCD$ is a parallelogram.",
       "Proof.", figure="fig_ex43_16.png")
cb.add(K, N, 17, 207, "Ex 4.3 Q17", "short_answer",
       "In the figure, $AEC$ and $BED$ are straight lines and $\\triangle ABE \\cong \\triangle CDE$. Prove that $ABCD$ is a parallelogram.",
       "Proof.", figure="fig_ex43_17.png")
cb.add(K, N, 18, 208, "Ex 4.3 Q18", "short_answer",
       "In the figure, $EH = FH$ and $GF // HE$. Prove that $EFGH$ is a parallelogram.",
       "Proof.", figure="fig_ex43_18.png")
cb.add(K, N, 19, 208, "Ex 4.3 Q19", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ and $F$ are points lying on $AB$ and $CD$ respectively such that $AE = CF$. Prove that $BEDF$ is a parallelogram.",
       "Proof.", figure="fig_ex43_19.png")
cb.add(K, N, 20, 208, "Ex 4.3 Q20", "short_answer",
       "In the figure, $ABCD$ is a parallelogram and $AEFC$ is a straight line. If $AF = CE$, prove that $BEDF$ is a parallelogram.",
       "Proof.", figure="fig_ex43_20.png")
cb.add(K, N, 21, 208, "Ex 4.3 Q21", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $F$ and $H$ are the mid-points of $AB$ and $DC$ respectively. It is given that $BG = DE$.\n(a) Prove that $BHDF$ is a parallelogram.\n(b) Prove that $EFGH$ is a parallelogram.",
       "(a) Proof.  (b) Proof.", figure="fig_ex43_21.png")
cb.add(K, N, 22, 208, "Ex 4.3 Q22", "short_answer",
       "In the figure, $POR$, $PST$ and $QOS$ are straight lines. It is given that $\\angle RQS = \\angle RTS$, $PR = 2OR$ and $QS = 2OS$.\n(a) Prove that $PQRS$ is a parallelogram.\n(b) Prove that $QRTS$ is a parallelogram.",
       "(a) Proof.  (b) Proof.", figure="fig_ex43_22.png")
cb.add(K, N, 23, 208, "Ex 4.3 Q23", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $PUR$ and $QVUTS$ are straight lines. It is given that $\\angle UPV = \\angle URT$.\n(a) Prove that $\\triangle PUV \\cong \\triangle RUT$.\n(b) Prove that $PVRT$ is a parallelogram.",
       "(a) Proof.  (b) Proof.", figure="fig_ex43_23.png")
cb.add(K, N, 24, 208, "Ex 4.3 Q24", "short_answer",
       "In the figure, $PRTV$ is a parallelogram. $PR$ and $QT$ intersect at $S$. $PU$ and $TV$ intersect at $W$. It is given that $\\triangle PQR \\cong \\triangle TUV$.\n(a) Prove that $\\triangle QRT \\cong \\triangle UVP$.\n(b) Prove that $PQTU$ is a parallelogram.\n(c) Prove that $PSTW$ is a parallelogram.",
       "(a) Proof.  (b) Proof.  (c) Proof.", figure="fig_ex43_24.png")

# ==================== 04.08 Exercise 4.4 (1 - 20) ====================
N = "04.08 Exercise 4.4"
K = "ex4_4"
cb.add(K, N, 1, 211, "Ex 4.4 Q1", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ and $F$ are points lying on $AD$ and $BC$ respectively such that $\\angle AFB = \\angle CED$. Prove that $AF = CE$.",
       "Proof.", figure="fig_ex44_1.png")
cb.add(K, N, 2, 211, "Ex 4.4 Q2", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $T$ and $U$ are points lying on $QS$ such that $\\angle PUQ = \\angle RTS$. Prove that $PU = RT$.",
       "Proof.", figure="fig_ex44_2.png")
cb.add(K, N, 3, 211, "Ex 4.4 Q3", "short_answer",
       "In the figure, $B$ is the mid-point of $AC$. $ABDE$ is a parallelogram. Prove that $BE // CD$.",
       "Proof.", figure="fig_ex44_3.png")
cb.add(K, N, 4, 211, "Ex 4.4 Q4", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $QP$ is produced to $U$ such that $UR$ and $PS$ intersect at $T$, where $PU = PT$. Prove that $RU$ bisects $\\angle QRS$.",
       "Proof.", figure="fig_ex44_4.png")
cb.add(K, N, 5, 211, "Ex 4.4 Q5", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $EDC$ and $ADF$ are straight lines. $DE = DF$. Prove that $\\triangle ADE \\cong \\triangle CDF$.",
       "Proof.", figure="fig_ex44_5.png")
cb.add(K, N, 6, 211, "Ex 4.4 Q6", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $E$ and $F$ are points lying on $AC$ such that $AE = CF$. Prove that $\\angle DEF = \\angle DFE$.",
       "Proof.", figure="fig_ex44_6.png")
cb.add(K, N, 7, 211, "Ex 4.4 Q7", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $ADF$ and $EBC$ are straight lines. $\\angle AEB = \\angle CFD$.\n(a) Prove that $\\angle BAE = \\angle DCF$.\n(b) Prove that $AE = CF$.",
       "(a) Proof.  (b) Proof.", figure="fig_ex44_7.png")
cb.add(K, N, 8, 212, "Ex 4.4 Q8", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $DECF$ is a straight line and $DE = CF$.\n(a) Prove that $AB = EF$.\n(b) Prove that $\\angle BAE = \\angle BFE$.",
       "(a) Proof.  (b) Proof.", figure="fig_ex44_8.png")
cb.add(K, N, 9, 212, "Ex 4.4 Q9", "short_answer",
       "In the figure, $PQRS$ is a square. $T$ and $U$ are the mid-points of $PS$ and $RS$ respectively. Prove that $\\triangle QTU$ is an isosceles triangle.",
       "Proof.", figure="fig_ex44_9.png")
cb.add(K, N, 10, 212, "Ex 4.4 Q10", "short_answer",
       "In the figure, $ABCD$ is a square. $E$ and $F$ are points lying on $CD$ and $AD$ respectively such that $CE = DF$. Prove that $\\angle EBC = \\angle ECG$.",
       "Proof.", figure="fig_ex44_10.png")
cb.add(K, N, 11, 212, "Ex 4.4 Q11", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $BC$ is produced to $E$ such that $CA // ED$.\n(a) Find $\\angle ADE$.\n(b) Prove that $ACED$ is a rectangle.",
       "(a) $90^\\circ$  (b) Proof.", figure="fig_ex44_11.png")
cb.add(K, N, 12, 212, "Ex 4.4 Q12", "short_answer",
       "In the figure, $ABCD$ is a parallelogram, where $\\angle ABD = \\angle ADB$.\n(a) Prove that $AD = CD$.\n(b) Prove that $ABCD$ is a rhombus.",
       "(a) Proof.  (b) Proof.", figure="fig_ex44_12.png")
cb.add(K, N, 13, 212, "Ex 4.4 Q13", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AEFD$ is a straight line. $BF$ and $CE$ are the angle bisectors of $\\angle ABC$ and $\\angle BCD$ respectively. $CE$ and $BF$ intersect at $G$.\n(a) Prove that $CE \\perp BF$.\n(b) If $\\angle ADC = 72^\\circ$, find $\\angle AEC$.",
       "(a) Proof.  (b) $126^\\circ$", figure="fig_ex44_13.png")
cb.add(K, N, 14, 212, "Ex 4.4 Q14", "short_answer",
       "In the figure, $ABCD$ is a rectangle. Given that $AE = DE$, prove that $BE = CE$.",
       "Proof.", figure="fig_ex44_14.png")
cb.add(K, N, 15, 213, "Ex 4.4 Q15", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $F$ is a point lying on $BC$ such that $AF = BC$. $E$ is a point lying on $AF$ such that $DE \\perp AF$.\n(a) Prove that $\\angle AFD = \\angle CFD$.\n(b) Prove that $CF = EF$.",
       "(a) Proof.  (b) Proof.", figure="fig_ex44_15.png")
cb.add(K, N, 16, 213, "Ex 4.4 Q16", "short_answer",
       "In the figure, $ABCD$ is a square. $BED$ and $BFC$ are straight lines. $BF = DE$ and $AB = BE$.\n(a) Prove that $\\triangle ADE \\cong \\triangle EBF$.\n(b) Prove that $AE \\perp EF$.",
       "(a) Proof.  (b) Proof.", figure="fig_ex44_16.png")
cb.add(K, N, 17, 213, "Ex 4.4 Q17", "short_answer",
       "In the figure, $ABCD$ is a square. $F$ is a point lying on $AD$. $BD$ and $CF$ intersect at $E$. Let $G$ be a point such that $CF // DG$ and $DB // GF$.\n(a) Prove that (i) $\\triangle DEF \\cong \\triangle FGD$, (ii) $\\triangle BEC \\sim \\triangle DEF$.\n(b) If $AF : FD = 3 : 5$, find $GF : DB$.",
       "(a) Proof.  (b) $5 : 13$", figure="fig_ex44_17.png")
cb.add(K, N, 18, 213, "Ex 4.4 Q18", "short_answer",
       "In the figure, $AB = AD$, $CB = CD$ and $\\angle ABC = 90^\\circ$. $E$ is a point lying on $AC$ such that $AE = DE$. $F$ and $G$ are the feet of the perpendiculars from $E$ to $AB$ and $BC$ respectively.\n(a) What kind of quadrilateral is $BGEF$?\n(b) Prove that $\\angle BAC = \\angle DAC$.\n(c) Prove that $AE = FG$.",
       "(a) Rectangle  (b) Proof.  (c) Proof.", figure="fig_ex44_18.png")
cb.add(K, N, 19, 213, "Ex 4.4 Q19", "short_answer",
       "In the figure, $PQRS$ is a rectangle. $PTQ$, $QUS$, $RVS$ and $TUV$ are straight lines. It is given that $QS \\perp TV$ and $TU = VU$. Prove that $QVST$ is a rhombus.",
       "Proof.", figure="fig_ex44_19.png")
cb.add(K, N, 20, 213, "Ex 4.4 Q20", "short_answer",
       "In the figure, $ABCD$ is a square. $AC$ and $BD$ intersect at $E$. $F$ and $G$ are points lying on $AE$ and $DE$ respectively such that $AD // FG$.\n(a) Prove that $AG = BF$.\n(b) Suppose that $BF$ is produced to intersect $AG$ at $M$. Is $\\triangle AFM$ a right-angled triangle? Explain your answer.",
       "(a) Proof.  (b) Yes", figure="fig_ex44_20.png")

# ==================== 04.09 Exercise 4.5 (1 - 32) ====================
N = "04.09 Exercise 4.5"
K = "ex4_5"
cb.add(K, N, 1, 221, "Ex 4.5 Q1", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AB$ and $AC$ respectively. Find the unknown $x$.",
       "$14$", figure="fig_ex45_1.png")
cb.add(K, N, 2, 221, "Ex 4.5 Q2", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AB$ and $AC$ respectively. Find the unknown $y$.",
       "$5$", figure="fig_ex45_2.png")
cb.add(K, N, 3, 221, "Ex 4.5 Q3", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AB$ and $AC$ respectively. Find the unknown $x$.",
       "$63^\\circ$", figure="fig_ex45_3.png")
cb.add(K, N, 4, 221, "Ex 4.5 Q4", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AB$ and $AC$ respectively. Find the unknowns $m$ and $n$.",
       "$m = 48^\\circ, n = 91^\\circ$", figure="fig_ex45_4.png")
cb.add(K, N, 5, 221, "Ex 4.5 Q5", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AB$ and $AC$ respectively. Find the unknowns $a$ and $z$.",
       "$a = 45^\\circ, z = 7$", figure="fig_ex45_5.png")
cb.add(K, N, 6, 221, "Ex 4.5 Q6", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AB$ and $AC$ respectively. Find the unknowns $x$ and $y$.",
       "$x = 52^\\circ, y = 24$", figure="fig_ex45_6.png")
cb.add(K, N, 7, 221, "Ex 4.5 Q7", "short_answer",
       "In the figure, $PRT$ and $QSU$ are straight lines. Find the unknown $x$.",
       "$4$", figure="fig_ex45_7.png")
cb.add(K, N, 8, 221, "Ex 4.5 Q8", "short_answer",
       "In the figure, $PRTV$ and $QSUW$ are straight lines. Find the unknown $y$.",
       "$9$", figure="fig_ex45_8.png")
cb.add(K, N, 9, 221, "Ex 4.5 Q9", "short_answer",
       "In the figure, $ACEG$ and $BDFH$ are straight lines. Find the unknown $z$.",
       "$9$", figure="fig_ex45_9.png")
cb.add(K, N, 10, 222, "Ex 4.5 Q10", "short_answer",
       "In the figure, $ABE$, $ACF$ and $ADG$ are straight lines. Find the unknowns $a$ and $b$.",
       "$a = 6, b = 5$", figure="fig_ex45_10.png")
cb.add(K, N, 11, 222, "Ex 4.5 Q11", "short_answer",
       "In the figure, $ADG$, $BEH$ and $CFI$ are straight lines. Find the unknowns $x$ and $y$.",
       "$x = 5, y = 7$", figure="fig_ex45_11.png")
cb.add(K, N, 12, 222, "Ex 4.5 Q12", "short_answer",
       "In the figure, $ACF$, $ADG$ and $BEH$ are straight lines. Find the unknowns $w$ and $z$.",
       "$w = 9, z = 12$", figure="fig_ex45_12.png")
cb.add(K, N, 13, 222, "Ex 4.5 Q13", "short_answer",
       "In the figure, $ABCD$, $BGE$ and $CGF$ are straight lines.\n(a) Find $BG$.\n(b) Find $\\angle BED$.",
       "(a) $7\\text{ cm}$  (b) $60^\\circ$", figure="fig_ex45_13.png")
cb.add(K, N, 14, 222, "Ex 4.5 Q14", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $P$ and $Q$ are the mid-points of $AD$ and $CD$ respectively. Find $x$.",
       "$116^\\circ$", figure="fig_ex45_14.png")
cb.add(K, N, 15, 222, "Ex 4.5 Q15", "short_answer",
       "In the figure, $PVQ$, $PUS$, $QRST$ and $TUV$ are straight lines. Find $SU : SP$.",
       "$1 : 4$", figure="fig_ex45_15.png")
cb.add(K, N, 16, 222, "Ex 4.5 Q16", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$. $AEC$, $BFC$ and $DEF$ are straight lines. $AE = EC$ and $BF = FC$.\n(a) Is $ABFD$ a parallelogram? Explain your answer.\n(b) Find $EF$ and $DE$.",
       "(a) Yes  (b) $EF = 6\\text{ cm}, DE = 6\\text{ cm}$", figure="fig_ex45_16.png")
cb.add(K, N, 17, 222, "Ex 4.5 Q17", "short_answer",
       "In the figure, $C$, $F$ and $G$ are the mid-points of $BD$, $AB$ and $BE$ respectively. $AGC$ is a straight line.\n(a) Find $GC$.\n(b) Is $\\triangle BDE$ a right-angled triangle? Explain your answer.",
       "(a) $15\\text{ cm}$  (b) No", figure="fig_ex45_17.png")
cb.add(K, N, 18, 222, "Ex 4.5 Q18", "short_answer",
       "In the figure, $PRTV$ and $QSUW$ are straight lines. It is given that $PQ // RS // TU // VW$. Find $RT$ and $QW$.",
       "$RT = 13\\text{ cm}, QW = 64\\text{ cm}$", figure="fig_ex45_18.png")
cb.add(K, N, 19, 223, "Ex 4.5 Q19", "short_answer",
       "In the figure, $PRTV$ and $QSUW$ are straight lines. It is given that $QS = 16\\text{ cm}$, $UW = 8\\text{ cm}$, $RT = TV = 9\\text{ cm}$ and $PQ // RS // TU // VW$. Find $SU$ and $PR$.",
       "$SU = 8\\text{ cm}, PR = 18\\text{ cm}$", figure="fig_ex45_19.png")
cb.add(K, N, 20, 223, "Ex 4.5 Q20", "short_answer",
       "In the figure, $ABD$, $ACEF$, $BGF$ and $DGE$ are straight lines. It is given that $BC // DE$, $AB = BD$, $BG = FG$, $AC = EF = 25\\text{ cm}$ and $BC = 24\\text{ cm}$.\n(a) Find $CE$.\n(b) Find $EG$.",
       "(a) $25\\text{ cm}$  (b) $12\\text{ cm}$", figure="fig_ex45_20.png")
cb.add(K, N, 21, 223, "Ex 4.5 Q21", "short_answer",
       "In the figure, $D$ and $E$ are the mid-points of $AB$ and $BC$ respectively.\n(a) Find $\\angle ABC$.\n(b) Find the area of $\\triangle BDE$.",
       "(a) $90^\\circ$  (b) $37.5\\text{ cm}^2$", figure="fig_ex45_21.png")
cb.add(K, N, 22, 223, "Ex 4.5 Q22", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $F$ is the mid-point of $AG$. $AEC$ and $BEDF$ are straight lines. Find $\\angle CAF$.",
       "$55^\\circ$", figure="fig_ex45_22.png")
cb.add(K, N, 23, 223, "Ex 4.5 Q23", "short_answer",
       "In the figure, $E$, $F$ and $G$ are the mid-points of $AB$, $BD$ and $DC$ respectively. $EFG$ is a straight line.\n(a) Find $EG$.\n(b) Find $\\angle EFB$.",
       "(a) $20\\text{ cm}$  (b) $43^\\circ$", figure="fig_ex45_23.png")
cb.add(K, N, 24, 223, "Ex 4.5 Q24", "short_answer",
       "In the figure, $ADB$ and $AEC$ are straight lines.\n(a) Find $DE : BC$.\n(b) Find the area of $\\triangle ADE :$ the area of $BCED$.",
       "(a) $1 : 2$  (b) $1 : 3$", figure="fig_ex45_24.png")
cb.add(K, N, 25, 223, "Ex 4.5 Q25", "short_answer",
       "In the figure, $M$ is the mid-point of $AB$ and the mid-point of $DE$. $N$ is the mid-point of $AC$ and the mid-point of $DF$. Prove that $BCFE$ is a parallelogram.",
       "Proof.", figure="fig_ex45_25.png")
cb.add(K, N, 26, 224, "Ex 4.5 Q26", "short_answer",
       "In the figure, $APB$, $ASD$, $BQSC$ and $CRD$ are straight lines. $AP = PB$, $BQ = QC$, $AS = SD$ and $CR = RD$. Prove that $PQRS$ is a parallelogram.",
       "Proof.", figure="fig_ex45_26.png")
cb.add(K, N, 27, 224, "Ex 4.5 Q27", "short_answer",
       "In the figure, $ACE$, $AGF$, $BDF$ and $CGD$ are straight lines. It is given that $AB // CD // EF$, $AC = CE$, $AB = 4\\text{ cm}$ and $CD = 5\\text{ cm}$. Find $EF$.",
       "$6\\text{ cm}$", figure="fig_ex45_27.png")
cb.add(K, N, 28, 224, "Ex 4.5 Q28", "short_answer",
       "In the figure, $ABDF$ and $ACEG$ are straight lines.\n(a) Find $FG$.\n(b) Find $DE$.",
       "(a) $16\\text{ cm}$  (b) $12\\text{ cm}$", figure="fig_ex45_28.png")
cb.add(K, N, 29, 224, "Ex 4.5 Q29", "short_answer",
       "In the figure, $B$ is the mid-point of $AD$. $ACFE$, $BCG$ and $DFG$ are straight lines. It is given that $BC : CG = 2 : 1$ and $BG // DE$.\n(a) Prove that $\\triangle CFG \\sim \\triangle EFD$.\n(b) Find $AF : FE$.",
       "(a) Proof.  (b) $3 : 2$", figure="fig_ex45_29.png")
cb.add(K, N, 30, 224, "Ex 4.5 Q30", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AC$ and $BC$ respectively. $BQM$ and $AQNP$ are straight lines. $BM // PC$.\n(a) Prove that $\\triangle BNQ \\cong \\triangle CNP$.\n(b) Find $PC : BM$.\n(c) Find $PN : NA$.",
       "(a) Proof.  (b) $2 : 3$  (c) $1 : 3$", figure="fig_ex45_30.png")
cb.add(K, N, 31, 224, "Ex 4.5 Q31", "short_answer",
       "In the figure, $PQRS$ is a rhombus. $PR$ and $QS$ intersect at $O$. $T$ is a point lying on $RS$ such that $OT // QR$. $QT$ and $OR$ intersect at $U$.\n(a) Prove that $RU = 2OU$.\n(b) If $OQ = 24\\text{ cm}$ and $QU = 26\\text{ cm}$, find $PR$.",
       "(a) Proof.  (b) $60\\text{ cm}$", figure="fig_ex45_31.png")
cb.add(K, N, 32, 224, "Ex 4.5 Q32", "short_answer",
       "In the figure, $ABC$ and $DEF$ are straight lines. $AD // BE // CF$ and $AB = BC$. Prove that $BE = \\frac{1}{2}(AD + CF)$.",
       "Proof.", figure="fig_ex45_32.png")

# ==================== 04.10 Exercise 4.6 (1 - 13) ====================
N = "04.10 Exercise 4.6"
K = "ex4_6"
cb.add(K, N, 1, 228, "Ex 4.6 Q1", "short_answer",
       "Find the ratio of the area of $\\triangle ABC$ to the area of $\\triangle DEF$ in the figure.",
       "$3 : 2$", figure="fig_ex46_1.png")
cb.add(K, N, 2, 228, "Ex 4.6 Q2", "short_answer",
       "Find the ratio of the area of $\\triangle ABC$ to the area of $\\triangle DEF$ in the figure.",
       "$2 : 1$", figure="fig_ex46_2.png")
cb.add(K, N, 3, 228, "Ex 4.6 Q3", "short_answer",
       "Find the ratio of the area of $\\triangle ABC$ to the area of $\\triangle DEF$ in the figure.",
       "$1 : 1$", figure="fig_ex46_3.png")
cb.add(K, N, 4, 228, "Ex 4.6 Q4", "short_answer",
       "In the figure, $D$ is a point lying on $BC$ such that $BD : DC = 5 : 4$. If the area of $\\triangle ACD$ is $24\\text{ cm}^2$, find the area of $\\triangle ABD$.",
       "$30\\text{ cm}^2$", figure="fig_ex46_4.png")
cb.add(K, N, 5, 228, "Ex 4.6 Q5", "short_answer",
       "In the figure, $D$ and $E$ are points lying on $AB$ and $BC$ respectively such that $AD : DB = 2 : 1$ and $AE \\perp BC$. $AE = 8\\text{ cm}$ and $BC = 9\\text{ cm}$.\n(a) Find the area of $\\triangle ABC$.\n(b) Find the area of $\\triangle ADC$.",
       "(a) $36\\text{ cm}^2$  (b) $24\\text{ cm}^2$", figure="fig_ex46_5.png")
cb.add(K, N, 6, 228, "Ex 4.6 Q6", "short_answer",
       "In the figure, $ABCD$ is a quadrilateral. $F$ and $E$ are points lying on $CD$ such that $AE \\perp CD$, $BF \\perp CD$ and $BF : AE = 3 : 4$. If the area of $\\triangle ACD$ is $32\\text{ cm}^2$, find the area of $\\triangle BCD$.",
       "$24\\text{ cm}^2$", figure="fig_ex46_6.png")
cb.add(K, N, 7, 229, "Ex 4.6 Q7", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $T$ is a point lying on $QR$ such that $QT : TR = 4 : 3$. Find the ratio of the area of $\\triangle PQT$ to the area of $PSRT$.",
       "$2 : 5$", figure="fig_ex46_7.png")
cb.add(K, N, 8, 229, "Ex 4.6 Q8", "short_answer",
       "In the figure, $PQRS$ is a rhombus. $T$ is a point lying on $PS$ such that $3PT = 2PS$.\n(a) Find $PT : TS$.\n(b) If the area of $\\triangle PQT$ is $30\\text{ cm}^2$, find the area of $QRST$.",
       "(a) $2 : 1$  (b) $60\\text{ cm}^2$", figure="fig_ex46_8.png")
cb.add(K, N, 9, 229, "Ex 4.6 Q9", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $E$ and $F$ are points lying on $BC$ and $CD$ respectively such that $BE : EC = 1 : 3$ and $DF : FC = 1 : 2$. Find the ratio of the area of $\\triangle ABE$ to the area of $\\triangle CEF$.",
       "$1 : 2$", figure="fig_ex46_9.png")
cb.add(K, N, 10, 229, "Ex 4.6 Q10", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $T$ is a point lying on $PQ$ such that $7PT = 5PQ$. $PR$ and $ST$ intersect at $U$. If the area of $\\triangle PTU$ is $75\\text{ cm}^2$, find the area of each of the following polygons.\n(a) $\\triangle RSU$\n(b) $\\triangle PSU$\n(c) $QRUT$",
       "(a) $147\\text{ cm}^2$  (b) $105\\text{ cm}^2$  (c) $177\\text{ cm}^2$", figure="fig_ex46_10.png")
cb.add(K, N, 11, 229, "Ex 4.6 Q11", "short_answer",
       "In the figure, $ABCD$ is a trapezium and $ABED$ is a parallelogram. $AFC$, $BEC$ and $DFE$ are straight lines. It is given that the areas of $\\triangle CEF$ and $\\triangle CDF$ are $3\\text{ cm}^2$ and $12\\text{ cm}^2$ respectively.\n(a) Find $BE : EC$.\n(b) Find the area of trapezium $ABCD$.",
       "(a) $4 : 1$  (b) $135\\text{ cm}^2$", figure="fig_ex46_11.png")
cb.add(K, N, 12, 229, "Ex 4.6 Q12", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ and $F$ are points lying on $AD$ and $BC$ such that $AE : ED = 3 : 2$ and $BF : FC = 4 : 1$. $AF$ and $BE$ intersect at $G$. It is given that the area of $\\triangle AEG$ is $18\\text{ cm}^2$.\n(a) Find $AE : BF$.\n(b) Find the area of each of the following polygons: (i) $\\triangle BFG$, (ii) $\\triangle ABF$, (iii) $ABCD$, (iv) $CDEGF$.",
       "(a) $3 : 4$  (b) (i) $32\\text{ cm}^2$  (ii) $56\\text{ cm}^2$  (iii) $140\\text{ cm}^2$  (iv) $66\\text{ cm}^2$",
       figure="fig_ex46_12.png")
cb.add(K, N, 13, 229, "Ex 4.6 Q13", "short_answer",
       "In the figure, $D$ and $E$ are points lying on $AB$ and $AC$ respectively such that $AD : DB = 2 : 3$ and $AE : EC = 2 : 1$. $BE$ and $CD$ intersect at $F$. Find the ratio of the area of $\\triangle BCE$ to the area of quadrilateral $BCED$.",
       "$5 : 11$", figure="fig_ex46_13.png")

# ==================== 04.11 Chapter Quiz (1 - 10) ====================
N = "04.11 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 230, "CQ Q1", "short_answer",
       "Determine whether the following is true or false: If the diagonals of a quadrilateral $ABCD$ bisect each other, then $ABCD$ must be a rhombus.",
       "False")
cb.add(K, N, 2, 230, "CQ Q2", "short_answer",
       "In the figure, $ABCD$ is a square and $BED$ is a straight line. Determine whether the following is true or false: $\\triangle BCE$ is an isosceles triangle.",
       "False", figure="fig_cq2.png")
cb.add(K, N, 3, 230, "CQ Q3", "short_answer",
       "In the figure, $ABD$ and $ACE$ are straight lines. Determine whether the following is true or false: $DE = 34\\text{ cm}$.",
       "True", figure="fig_cq3.png")
cb.add(K, N, 4, 230, "CQ Q4", "single_choice",
       "$ABCD$ is a rhombus. $AEFC$ is a straight line. If $AE = CF$, which of the following must be true?\nI. $\\triangle ADF \\cong \\triangle CDE$\nII. $\\angle DEF = \\angle DFE$\nIII. If $\\angle DAE = \\angle ADE = 30^\\circ$, then $AE = EF = CF$.",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4, figure="fig_cq4.png")
cb.add(K, N, 5, 230, "CQ Q5", "single_choice",
       "In the figure, $PQRS$ is a rectangle. $T$ and $U$ are points lying on $PS$ and $PQ$ respectively such that $PT : TS = 1 : 2$ and $PU : UQ = 2 : 3$. If the area of $\\triangle RTU$ is $18\\text{ cm}^2$, then the area of $\\triangle RST$ is",
       "B",
       options=["$18\\text{ cm}^2$.", "$20\\text{ cm}^2$.", "$27\\text{ cm}^2$.", "$40\\text{ cm}^2$."],
       correct=2, figure="fig_cq5.png")
cb.add(K, N, 6, 231, "CQ Q6", "single_choice",
       "In the figure, $ABCD$ is a parallelogram. $F$ is the mid-point of $BC$ and $E$ is a point lying on $AD$ such that $ED = 2AE$. $AC$ and $EF$ intersect at $G$. $AG : GC =$",
       "C",
       options=["$1 : 2$.", "$1 : 3$.", "$2 : 3$.", "$3 : 4$."],
       correct=3, figure="fig_cq6.png")
cb.add(K, N, 7, 231, "CQ Q7", "short_answer",
       "Find the unknowns in the following figures.\n(a) $ABCD$ is a parallelogram. Find $x$ and $y$.\n(b) $ABCD$ is a rhombus. $AC$ and $BD$ intersect at $E$. Find $a$ and $b$.",
       "(a) $x = 9, y = 108^\\circ$  (b) $a = 61^\\circ, b = 9$",
       figure=["fig_cq7a.png", "fig_cq7b.png"])
cb.add(K, N, 8, 231, "CQ Q8", "short_answer",
       "In the figure, $ABCD$ is a square. $AFD$, $AGC$, $BGD$ and $EFG$ are straight lines. It is given that $DE = DG$ and $\\angle DEG = 30^\\circ$.\n(a) Find $\\angle ADE$.\n(b) Is $FE$ equal to $DE$? Explain your answer.",
       "(a) $75^\\circ$  (b) Yes", figure="fig_cq8.png")
cb.add(K, N, 9, 231, "CQ Q9", "short_answer",
       "In the figure, $ABCD$ is a quadrilateral.\n(a) Find $x$.\n(b) Prove that $ABCD$ is a parallelogram.",
       "(a) $60^\\circ$  (b) Proof.", figure="fig_cq9.png")
cb.add(K, N, 10, 231, "CQ Q10", "short_answer",
       "In the figure, $BCD$ is a straight line. $ABCE$ is a parallelogram. $ABDE$ is a trapezium and $\\angle B = \\angle D$. Prove that $AB = DE$.",
       "Proof.", figure="fig_cq10.png")

# ==================== 04.12 Revision Exercise 4 (1 - 58) ====================
N = "04.12 Revision Exercise 4"
K = "rev4"
cb.add(K, N, 1, 232, "Rev 4 Q1", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AEC$ and $BED$ are straight lines. Find the unknowns $x$ and $y$.",
       "$x = 3, y = 8$", figure="fig_rev4_1.png")
cb.add(K, N, 2, 232, "Rev 4 Q2", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. Find the unknowns $x$ and $y$.",
       "$x = 15^\\circ, y = 115^\\circ$", figure="fig_rev4_2.png")
cb.add(K, N, 3, 232, "Rev 4 Q3", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $EAC$ is a straight line. Find the unknowns $x$ and $y$.",
       "$x = 50^\\circ, y = 120^\\circ$", figure="fig_rev4_3.png")
cb.add(K, N, 4, 232, "Rev 4 Q4", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $BCE$ is a straight line and $CD = DE$. Find $\\angle BAD$.",
       "$117^\\circ$", figure="fig_rev4_4.png")
cb.add(K, N, 5, 232, "Rev 4 Q5", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 8, y = 28^\\circ$", figure="fig_rev4_5.png")
cb.add(K, N, 6, 232, "Rev 4 Q6", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 90^\\circ, y = 16$", figure="fig_rev4_6.png")
cb.add(K, N, 7, 232, "Rev 4 Q7", "short_answer",
       "In the figure, $ABCD$ is a square. $GFD$, $AGB$ and $AFEC$ are straight lines. $AC$ and $BD$ intersect at $E$. Find the unknowns $x$ and $y$.",
       "$x = 70^\\circ, y = 9$", figure="fig_rev4_7.png")
cb.add(K, N, 8, 232, "Rev 4 Q8", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AB = DC$ and $AD // BC$. $E$ is a point lying on $BC$ such that $BE : EC = 1 : 3$ and $ADCE$ is a rhombus. If the perimeter of $ADCE$ is $48\\text{ cm}$, find the perimeter of $ABCD$.",
       "$52\\text{ cm}$", figure="fig_rev4_8.png")
cb.add(K, N, 9, 232, "Rev 4 Q9", "short_answer",
       "In the figure, $BCDE$ is a rectangle. $AB = BC$ and $AD = CD$. $AD$ and $BE$ intersect at $F$.\n(a) Is $\\triangle ABF$ a right-angled triangle? Explain your answer.\n(b) Find $\\angle ABF$ and $\\angle BFD$.",
       "(a) Yes  (b) $\\angle ABF = 35^\\circ, \\angle BFD = 125^\\circ$", figure="fig_rev4_9.png")
cb.add(K, N, 10, 233, "Rev 4 Q10", "short_answer",
       "In the figure, $PQRS$ is a quadrilateral and $\\triangle PTS$ is an isosceles triangle, where $PS = PT$.\n(a) Find $\\angle PST$ and $\\angle TPS$.\n(b) Prove that $PQRS$ is a parallelogram.",
       "(a) $\\angle PST = 76^\\circ, \\angle TPS = 28^\\circ$  (b) Proof.", figure="fig_rev4_10.png")
cb.add(K, N, 11, 233, "Rev 4 Q11", "short_answer",
       "In the figure, $ABC$, $AGE$, $BGD$, $BHF$, $CHE$ and $DEF$ are straight lines. $BC = DE$. If $ABFE$ is a parallelogram, prove that $BCED$ is a parallelogram.",
       "Proof.", figure="fig_rev4_11.png")
cb.add(K, N, 12, 233, "Rev 4 Q12", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AED$ and $BFC$ are straight lines. $EB$ bisects $\\angle ABC$ and $FD$ bisects $\\angle ADC$. Prove that $BEDF$ is a parallelogram.",
       "Proof.", figure="fig_rev4_12.png")
cb.add(K, N, 13, 233, "Rev 4 Q13", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $E$ and $F$ are points lying on $AB$ such that $CE = DF$. $CE$ and $DF$ intersect at $G$.\n(a) Prove that $\\triangle ADF \\cong \\triangle BCE$.\n(b) Hence, prove that $EG = FG$.",
       "(a) Proof.  (b) Proof.", figure="fig_rev4_13.png")
cb.add(K, N, 14, 233, "Rev 4 Q14", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ and $F$ are points lying on $AB$ and $CD$ respectively such that $\\angle ABF = \\angle CBF = x$ and $\\angle BCE = \\angle DCE = y$. $CE$ and $BF$ intersect at $G$.\n(a) Prove that $x + y = 90^\\circ$.\n(b) Hence, prove that $BF \\perp CE$.",
       "(a) Proof.  (b) Proof.", figure="fig_rev4_14.png")
cb.add(K, N, 15, 233, "Rev 4 Q15", "short_answer",
       "In the figure, $CDEF$ and $CEGF$ are parallelograms. $DEG$ is a straight line. It is given that $\\angle DCE = \\angle ECF$.\n(a) Prove that $DC = DE$.\n(b) Find the perimeter of $CDGF$.",
       "(a) Proof.  (b) $22\\text{ cm}$", figure="fig_rev4_15.png")
cb.add(K, N, 16, 233, "Rev 4 Q16", "short_answer",
       "In the figure, $ABD$ and $ACE$ are straight lines. Find the unknowns $x$ and $y$.",
       "$x = 71^\\circ, y = 44^\\circ$", figure="fig_rev4_16.png")
cb.add(K, N, 17, 233, "Rev 4 Q17", "short_answer",
       "In the figure, $ABDF$ and $ACEG$ are straight lines. Find the unknowns $x$ and $y$.",
       "$x = 7, y = 28$", figure="fig_rev4_17.png")
cb.add(K, N, 18, 233, "Rev 4 Q18", "short_answer",
       "In the figure, $ACE$, $BGE$, $BDF$ and $CGD$ are straight lines. Find the unknowns $x$, $y$ and $z$.",
       "$x = 11, y = 4, z = 10$", figure="fig_rev4_18.png")
cb.add(K, N, 19, 234, "Rev 4 Q19", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AED$, $BFD$ and $CFE$ are straight lines. Find\n(a) the area of $\\triangle EBC :$ the area of $\\triangle DBC$,\n(b) the area of $\\triangle BEF :$ the area of $\\triangle CDF$.",
       "(a) $1 : 1$  (b) $1 : 1$", figure="fig_rev4_19.png")
cb.add(K, N, 20, 234, "Rev 4 Q20", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$. $E$ is the mid-point of $CD$. It is given that $AD : BC = 3 : 5$. Find\n(a) the area of $\\triangle ABC :$ the area of $\\triangle ACD$,\n(b) the area of $\\triangle ABC :$ the area of $\\triangle BCE$.",
       "(a) $5 : 3$  (b) $2 : 1$", figure="fig_rev4_20.png")
cb.add(K, N, 21, 234, "Rev 4 Q21", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $CD$ such that $CE = 2DE$. The area of $\\triangle ADE$ is $12\\text{ cm}^2$.\n(a) Find the area of $\\triangle ACE$.\n(b) Hence, find the area of quadrilateral $ABCE$.",
       "(a) $24\\text{ cm}^2$  (b) $60\\text{ cm}^2$", figure="fig_rev4_21.png")
cb.add(K, N, 22, 234, "Rev 4 Q22", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $EAB$ is a straight line such that $EA = ED$. Is $\\triangle BDE$ a right-angled triangle? Explain your answer.",
       "No", figure="fig_rev4_22.png")
cb.add(K, N, 23, 234, "Rev 4 Q23", "short_answer",
       "In the figure, $ABCD$ and $ABEF$ are parallelograms. $AED$ is a straight line.\n(a) Find $EF$.\n(b) Find $\\angle CBE$ and $\\angle BED$.",
       "(a) $5\\text{ cm}$  (b) $\\angle CBE = 54^\\circ, \\angle BED = 126^\\circ$", figure="fig_rev4_23.png")
cb.add(K, N, 24, 234, "Rev 4 Q24", "short_answer",
       "In the figure, $PQRS$ is a rectangle and $PQTV$ is a rhombus. $PR$ and $QS$ intersect at $T$. $PS$ and $TV$ intersect at $U$. It is given that $PR = 32\\text{ cm}$.\n(a) Find $PQ$.\n(b) Find $\\angle UPV$.",
       "(a) $16\\text{ cm}$  (b) $30^\\circ$", figure="fig_rev4_24.png")
cb.add(K, N, 25, 234, "Rev 4 Q25", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $AC$ and $BD$ intersect at $E$. $G$ is a point lying on $AD$ such that $BEFG$ is a rhombus.\n(a) Find $\\angle ADE$.\n(b) Find $\\angle FDG$.",
       "(a) $23^\\circ$  (b) $53^\\circ$", figure="fig_rev4_25.png")
cb.add(K, N, 26, 235, "Rev 4 Q26", "short_answer",
       "In the figure, $AC$ and $BD$ intersect at $E$. $F$ and $G$ are points lying on two sides of the square $ABCD$. Find the ratio of the area of the shaded region to the area of $ABCD$.",
       "$1 : 4$", figure="fig_rev4_26.png")
cb.add(K, N, 27, 235, "Rev 4 Q27", "short_answer",
       "In the figure, $AC$ and $BD$ intersect at $E$. $F$ and $G$ are points lying on two sides of the rectangle $ABCD$. $FEG$ is a straight line. Find the ratio of the area of the shaded region to the area of $ABCD$.",
       "$1 : 4$", figure="fig_rev4_27.png")
cb.add(K, N, 28, 235, "Rev 4 Q28", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $E$ is the mid-point of $AD$. $F$ and $G$ are points lying on $BC$ such that $BF : FG : GC = 2 : 3 : 1$. $CE$ and $DG$ intersect at $H$. The area of $\\triangle CDH$ is $9\\text{ cm}^2$.\n(a) Find the area of $\\triangle CGH$.\n(b) Find the area of quadrilateral $EFGH$.",
       "(a) $3\\text{ cm}^2$  (b) $45\\text{ cm}^2$", figure="fig_rev4_28.png")
cb.add(K, N, 29, 235, "Rev 4 Q29", "short_answer",
       "In the figure, $ADC$, $BFC$ and $DEF$ are straight lines. $AD = DC$, $DE = 2EF$ and $AB // DE$. The area of $\\triangle BEF$ is $6\\text{ cm}^2$.\n(a) Find the area of $\\triangle CEF$ and $\\triangle CDE$.\n(b) Hence, find the area of trapezium $ABED$.",
       "(a) Area of $\\triangle CEF = 6\\text{ cm}^2$, area of $\\triangle CDE = 12\\text{ cm}^2$  (b) $48\\text{ cm}^2$",
       figure="fig_rev4_29.png")
cb.add(K, N, 30, 235, "Rev 4 Q30", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AFB$, $CBE$, $CGD$ and $EFG$ are straight lines. $EB : BC = 1 : 1$ and $BF : FA = 2 : 3$. The area of $\\triangle BEF$ is $12\\text{ cm}^2$.\n(a) Find $CG : GD$.\n(b) Find the area of parallelogram $ABCD$.",
       "(a) $4 : 1$  (b) $60\\text{ cm}^2$", figure="fig_rev4_30.png")
cb.add(K, N, 31, 235, "Rev 4 Q31", "short_answer",
       "It is given that $ABCD$ is a parallelogram, $AED$ and $BFC$ are straight lines such that $EF = AB$. Is $ABFE$ always a parallelogram? If so, prove it. Otherwise, sketch a figure to illustrate that $ABFE$ may not be a parallelogram.",
       "No")
cb.add(K, N, 32, 235, "Rev 4 Q32", "short_answer",
       "In the figure, $PQRS$ is a parallelogram. $T$ and $U$ are points lying inside $PQRS$ such that $QT = SU$ and $\\angle PQT = \\angle RSU$.\n(a) Prove that $\\triangle PQT \\cong \\triangle RSU$.\n(b) Prove that $\\triangle QRT \\cong \\triangle SPU$.\n(c) Prove that $PTRU$ is a parallelogram.",
       "(a) Proof.  (b) Proof.  (c) Proof.", figure="fig_rev4_32.png")
cb.add(K, N, 33, 235, "Rev 4 Q33", "short_answer",
       "In the figure, $ABCDE$ is a regular pentagon. $BD$ and $CE$ intersect at $F$.\n(a) Find $\\angle CED$.\n(b) Prove that $ABFE$ is a parallelogram.",
       "(a) $36^\\circ$  (b) Proof.", figure="fig_rev4_33.png")
cb.add(K, N, 34, 236, "Rev 4 Q34", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. It is given that $AE \\perp CD$, $CF \\perp AD$ and $AE = CF$.\n(a) By considering the area of $ABCD$, prove that $ABCD$ is a rhombus.\n(b) Prove that $AF = CE$.",
       "(a) Proof.  (b) Proof.", figure="fig_rev4_34.png")
cb.add(K, N, 35, 236, "Rev 4 Q35", "short_answer",
       "In the figure, $ABCD$ is a square. $BA$ is produced to $E$ such that $\\angle EBF = \\angle EDA$. $BF$ and $AD$ intersect at $G$.\n(a) Prove that $AE = AG$.\n(b) Is $\\triangle DFG$ a right-angled triangle? Explain your answer.",
       "(a) Proof.  (b) Yes", figure="fig_rev4_35.png")
cb.add(K, N, 36, 236, "Rev 4 Q36", "short_answer",
       "In the figure, $O$ is the mid-point of $PS$ and $QR$. $PRTU$ and $PQWV$ are squares.\n(a) Prove that $PR = QS$ and $PR // QS$.\n(b) Prove that $\\angle VPU = \\angle PQS$.\n(c) Prove that $UV = 2OP$.",
       "(a) Proof.  (b) Proof.  (c) Proof.", figure="fig_rev4_36.png")
cb.add(K, N, 37, 236, "Rev 4 Q37", "short_answer",
       "In the figure, $ABCD$ is a square. $AEB$ and $BFCG$ are straight lines. It is given that $AE = CG$, $\\angle CDG = 38^\\circ$ and $\\angle CDF = 7^\\circ$.\n(a) Prove that $\\triangle ADE \\cong \\triangle CDG$.\n(b) (i) Prove that $\\triangle DEF \\cong \\triangle DGF$. (ii) Hence, find $\\angle DFE$.",
       "(a) Proof.  (b) (i) Proof.  (ii) $83^\\circ$", figure="fig_rev4_37.png")
cb.add(K, N, 38, 236, "Rev 4 Q38", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$, $F$ and $G$ are points lying on $AB$, $CD$ and $DA$ respectively. $CE$ and $CG$ divide $\\angle BCD$ into 3 equal parts and $BF$ bisects $\\angle ABC$. $CE$ and $CG$ intersect $BF$ at $H$ and $I$ respectively. Prove that $\\angle EHF + \\angle GIF = 180^\\circ$.",
       "Proof.", figure="fig_rev4_38.png")
cb.add(K, N, 39, 236, "Rev 4 Q39", "short_answer",
       "In the figure, $E$ is the mid-point of $BC$. $D$ is a point lying on $AC$ such that $AB // DE$.\n(a) Prove that $AB = 2DE$.\n(b) Find the ratio of the area of $\\triangle ABD$ to the area of $\\triangle AED$.",
       "(a) Proof.  (b) $2 : 1$", figure="fig_rev4_39.png")
cb.add(K, N, 40, 236, "Rev 4 Q40", "short_answer",
       "In the figure, $D$ is the mid-point of $BF$. $ACE$, $APRF$, $BPQE$ and $CQRD$ are straight lines. $AB // CD // EF$.\n(a) Find $CD$.\n(b) Find $QR$.",
       "(a) $22\\text{ cm}$  (b) $10\\text{ cm}$", figure="fig_rev4_40.png")
cb.add(K, N, 41, 237, "Rev 4 Q41", "short_answer",
       "In the figure, $ABCDE$, $AHG$, $CIG$, $EFG$ and $HIF$ are straight lines. $AB = BC = CD = DE$ and $BH // CG // DF$.\n(a) Prove that $BDFH$ is a parallelogram.\n(b) If $BDFH$ is a rhombus, describe the geometric relationship between $AE$ and $CG$.\n(c) If $BDFH$ is a rectangle, describe the geometric relationship between $AE$ and $CG$.",
       "(a) Proof.  (b) $AE = CG$  (c) $AE \\perp CG$", figure="fig_rev4_41.png")
cb.add(K, N, 42, 237, "Rev 4 Q42", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AEFC$, $BED$, $BFGH$ and $CGD$ are straight lines. $BF = FH$ and $AD // EG // BC$.\n(a) Prove that $AC // DH$.\n(b) Prove that $\\triangle CFG \\cong \\triangle DHG$.\n(c) Find $EF : AC$.\n(d) Find $HG : GB$.",
       "(a) Proof.  (b) Proof.  (c) $1 : 6$  (d) $1 : 3$", figure="fig_rev4_42.png")
cb.add(K, N, 43, 237, "Rev 4 Q43", "short_answer",
       "In Figure (a), $L_1 // L_2 // L_3$. A straight line intersects the three parallel lines at the points $A$, $B$ and $C$. (Note that $AB$ may not equal $BC$.) Another straight line intersects the three parallel lines at the points $P$, $Q$ and $R$. Considering the areas of the shaded triangles in Figure (b) and Figure (c), prove that $\\frac{AB}{BC} = \\frac{PQ}{QR}$.",
       "Proof.", figure="fig_rev4_43.png")
cb.add(K, N, 44, 237, "Rev 4 Q44", "single_choice",
       "In the figure, $PQRS$ is a square and $RST$ is an equilateral triangle. Find $\\angle SQT$.",
       "D",
       options=["$15^\\circ$", "$22.5^\\circ$", "$25^\\circ$", "$30^\\circ$"],
       correct=4, figure="fig_rev4_44.png")
cb.add(K, N, 45, 237, "Rev 4 Q45", "single_choice",
       "In the figure, $PQRS$ is a parallelogram. $QRTS$ is a trapezium, where $QS // RT$. If $\\angle QPS = 65^\\circ$ and $\\angle SRT = 54^\\circ$, then $\\angle PSQ =$",
       "C",
       options=["$54^\\circ$.", "$60^\\circ$.", "$61^\\circ$.", "$65^\\circ$."],
       correct=3, figure="fig_rev4_45.png")
cb.add(K, N, 46, 238, "Rev 4 Q46", "single_choice",
       "In the figure, $PQRS$ is a parallelogram. $PTS$ is a straight line. It is given that $PQ = QT$, $QR = QS$ and $\\angle SQT = 18^\\circ$. Find $\\angle PQT$.",
       "B",
       options=["$36^\\circ$", "$48^\\circ$", "$53^\\circ$", "$66^\\circ$"],
       correct=2, figure="fig_rev4_46.png")
cb.add(K, N, 47, 238, "Rev 4 Q47", "single_choice",
       "In the figure, $ABCD$ is a rhombus. $BC$ is produced to $E$ such that $CD = DE$. If $\\angle CDE = 56^\\circ$, then $\\angle ABD =$",
       "C",
       options=["$28^\\circ$.", "$30^\\circ$.", "$31^\\circ$.", "$34^\\circ$."],
       correct=3, figure="fig_rev4_47.png")
cb.add(K, N, 48, 238, "Rev 4 Q48", "single_choice",
       "In the figure, $\\triangle PQR$ is an equilateral triangle and $PRST$ is a rhombus. $QRS$ is a straight line. If $PQ = 6\\text{ cm}$, find $PS$ correct to 3 significant figures.",
       "B",
       options=["$8.49\\text{ cm}$", "$10.4\\text{ cm}$", "$12.0\\text{ cm}$", "$13.4\\text{ cm}$"],
       correct=2, figure="fig_rev4_48.png")
cb.add(K, N, 49, 238, "Rev 4 Q49", "single_choice",
       "In the figure, $ABCD$ is a square. $AFE$, $BEC$ and $BFD$ are straight lines. $\\angle DAE = \\angle DFA$. If $AB = x$, then $CE =$",
       "C",
       options=["$(\\sqrt{2} - 1)x$.", "$\\frac{x}{2}$.", "$(2 - \\sqrt{2})x$.", "$\\sqrt{2}x$."],
       correct=3, figure="fig_rev4_49.png")
cb.add(K, N, 50, 238, "Rev 4 Q50", "single_choice",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$ and $AD : BC = 3 : 7$. $ABFD$ is a parallelogram. $AC$ and $DF$ intersect at $E$. If the area of $\\triangle ADE$ is $9\\text{ cm}^2$, then the area of $ABFE$ is",
       "C",
       options=["$19\\text{ cm}^2$.", "$28\\text{ cm}^2$.", "$33\\text{ cm}^2$.", "$42\\text{ cm}^2$."],
       correct=3, figure="fig_rev4_50.png")
cb.add(K, N, 51, 238, "Rev 4 Q51", "single_choice",
       "In the figure, $ABCD$ is a parallelogram. It is given that $AF = 3FD$ and $AE = ED$. Find the ratio of the area of $\\triangle EFG$ to the area of $\\triangle BCG$.",
       "D",
       options=["$1 : 3$", "$1 : 4$", "$1 : 9$", "$1 : 16$"],
       correct=4, figure="fig_rev4_51.png")
cb.add(K, N, 52, 238, "Rev 4 Q52", "single_choice",
       "In the figure, $ABC$, $ADG$, $BDFH$ and $CEGH$ are straight lines. $D$ is the mid-point of $AG$. It is given that $AC // DE // FG$ and $GH : CG = 1 : 2$. Find $GF : CA$.",
       "A",
       options=["$1 : 4$.", "$1 : 3$.", "$1 : 2$.", "$2 : 3$."],
       correct=1, figure="fig_rev4_52.png")
cb.add(K, N, 53, 238, "Rev 4 Q53", "single_choice",
       "Which of the following quadrilaterals must be a parallelogram?",
       "D",
       options=["A (fig_rev4_53a)", "B (fig_rev4_53b)", "C (fig_rev4_53c)", "D (fig_rev4_53d)"],
       correct=4, figure=["fig_rev4_53a.png", "fig_rev4_53b.png", "fig_rev4_53c.png", "fig_rev4_53d.png"])
cb.add(K, N, 54, 239, "Rev 4 Q54", "single_choice",
       "In the figure, $ABCD$, $CDEF$, $EFGH$ and $GHIJ$ are squares. $BI$ cuts $CD$, $EF$ and $GH$ at $P$, $Q$ and $R$ respectively. Find the ratio of the area of quadrilateral $FGRQ$ to the area of quadrilateral $ABPD$.",
       "C",
       options=["$2 : 3$", "$3 : 4$", "$5 : 7$", "$9 : 16$"],
       correct=3, figure="fig_rev4_54.png")
cb.add(K, N, 55, 239, "Rev 4 Q55", "single_choice",
       "In the figure, $ABCD$ is a parallelogram. $F$ is a point lying on $AD$. $BF$ produced and $CD$ produced meet at $E$. If $FA : CB = 2 : 3$, then $EF : BF =$",
       "A",
       options=["$1 : 2$.", "$1 : 3$.", "$1 : 9$.", "$2 : 3$."],
       correct=1, figure="fig_rev4_55.png")
cb.add(K, N, 56, 239, "Rev 4 Q56", "single_choice",
       "In the figure, $PQRS$ and $PTRU$ are parallelograms. $T$ is a point lying on $PQ$ such that $PT : QT = 6 : 5$. $QS$ cuts $PU$ and $RT$ at $V$ and $W$ respectively. If the area of $RUVW$ is $480\\text{ cm}^2$, then the area of $\\triangle PSV$ is",
       "B",
       options=["$150\\text{ cm}^2$.", "$275\\text{ cm}^2$.", "$400\\text{ cm}^2$.", "$880\\text{ cm}^2$."],
       correct=2, figure="fig_rev4_56.png")
cb.add(K, N, 57, 239, "Rev 4 Q57", "single_choice",
       "Refer to HKDSE 2014 Paper 2 Q16 (question text redacted in source PDF copy due to publisher copyright).",
       "C",
       options=["A", "B", "C", "D"],
       correct=3)
cb.add(K, N, 58, 239, "Rev 4 Q58", "single_choice",
       "Refer to HKDSE 2017 Paper 2 Q20 (question text redacted in source PDF copy due to publisher copyright).",
       "D",
       options=["A", "B", "C", "D"],
       correct=4)

# ==================== 04.13 Investigation Task (1 - 4) ====================
N = "04.13 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 240, "Inv Q1", "short_answer",
       "In the paper-dividing investigation ('How to Divide a Piece of Rectangular Paper into 3 Equal Parts?'): Are the 3 parts obtained identical?",
       "Yes")
cb.add(K, N, 2, 240, "Inv Q2", "short_answer",
       "Repeat the steps by drawing another straight line in step 1 and using another fixed radius in steps 2 and 3. Are the 3 parts obtained identical?",
       "Yes")
cb.add(K, N, 3, 240, "Inv Q3", "short_answer",
       "Prove that $AB' = B'C' = C'D'$. Fill in the blanks.\nSince the radii of the arcs drawn are equal, we have $AB =$ ____ $=$ ____.\nAlso, by construction, we have $BB' //$ ____ $//$ ____.\n$\\therefore AB' = B'C' = C'D'$ (____)",
       "$BC$; $CD$; $CC'$; $DD'$; intercept theorem", figure="fig_inv3.png")
cb.add(K, N, 4, 240, "Inv Q4", "short_answer",
       "Conclusion: By ____ theorem, a piece of rectangular paper can be divided into 3 equal parts.",
       "intercept")

if __name__ == "__main__":
    cb.save("3A Ch4 Quadrilaterals", update_manifest=False)
