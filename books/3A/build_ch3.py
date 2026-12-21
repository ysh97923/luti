import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3A", "ch3", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3A", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Review Quiz (p105)
    ("fig_rq3.png", 105, [725, 720, 868, 804]),
    # Exercise 3.0 (p106)
    ("fig_ex30_5.png", 106, [768, 412, 945, 492]),
    # Concept Check 1 & Classwork 3.1 (p109)
    ("fig_cc1_1.png", 109, [455, 286, 646, 385]),
    ("fig_cc1_2.png", 109, [435, 476, 646, 588]),
    ("fig_cw3_1.png", 109, [684, 774, 898, 864]),
    # Classwork 3.2 & 3.3 (p110)
    ("fig_cw3_2.png", 110, [712, 184, 922, 288]),
    ("fig_cw3_3.png", 110, [736, 474, 898, 616]),
    # Concept Check 2 (p111)
    ("fig_cc2_1.png", 111, [635, 768, 898, 912]),
    # Classwork 3.4 & 3.5 (p112)
    ("fig_cw3_4.png", 112, [712, 208, 924, 344]),
    ("fig_cw3_5.png", 112, [712, 513, 928, 601]),
    # Consolidation 1 (p113)
    ("fig_con1_2.png", 113, [716, 170, 916, 282]),
    ("fig_con1_3.png", 113, [684, 300, 918, 450]),
    # Classwork 3.6 (p114)
    ("fig_cw3_6.png", 114, [716, 326, 924, 422]),
    # Classwork 3.7 (p115)
    ("fig_cw3_7.png", 115, [694, 170, 902, 270]),
    # Consolidation 2 (p116)
    ("fig_con2_1.png", 116, [792, 118, 944, 222]),
    ("fig_con2_2.png", 116, [744, 238, 944, 360]),
    ("fig_con2_3.png", 116, [762, 372, 946, 492]),
    ("fig_con2_4.png", 116, [762, 504, 946, 628]),
    # Exercise 3.1 (p117-p121)
    ("fig_ex31_2.png", 117, [668, 224, 918, 350]),
    ("fig_ex31_3.png", 117, [116, 418, 326, 548]),
    ("fig_ex31_4.png", 117, [398, 418, 544, 538]),
    ("fig_ex31_5.png", 117, [114, 566, 294, 676]),
    ("fig_ex31_6.png", 117, [396, 568, 574, 694]),
    ("fig_ex31_7.png", 117, [114, 728, 314, 876]),
    ("fig_ex31_8.png", 117, [394, 742, 586, 876]),
    ("fig_ex31_9.png", 118, [760, 70, 926, 198]),
    ("fig_ex31_11.png", 118, [694, 290, 944, 416]),
    ("fig_ex31_12.png", 118, [730, 434, 940, 566]),
    ("fig_ex31_13.png", 118, [136, 610, 356, 748]),
    ("fig_ex31_14.png", 118, [418, 604, 612, 752]),
    ("fig_ex31_15.png", 118, [136, 808, 298, 916]),
    ("fig_ex31_16.png", 118, [418, 808, 618, 920]),
    ("fig_ex31_17.png", 119, [754, 72, 914, 184]),
    ("fig_ex31_18.png", 119, [716, 204, 922, 314]),
    ("fig_ex31_19.png", 119, [724, 372, 914, 488]),
    ("fig_ex31_20.png", 119, [756, 502, 914, 618]),
    ("fig_ex31_21.png", 119, [692, 632, 918, 730]),
    ("fig_ex31_22.png", 119, [228, 768, 542, 888]),
    ("fig_ex31_23.png", 120, [738, 74, 940, 190]),
    ("fig_ex31_24.png", 120, [714, 208, 940, 340]),
    ("fig_ex31_25.png", 120, [670, 352, 956, 490]),
    ("fig_ex31_26.png", 120, [744, 508, 938, 618]),
    ("fig_ex31_27.png", 120, [744, 632, 930, 744]),
    ("fig_ex31_28.png", 120, [788, 760, 954, 880]),
    ("fig_ex31_30.png", 121, [724, 70, 926, 198]),
    ("fig_ex31_32.png", 121, [694, 422, 908, 588]),
    ("fig_ex31_33.png", 121, [708, 606, 918, 738]),
    # Concept Check 3 (p124)
    ("fig_cc3_1.png", 124, [760, 800, 918, 914]),
    # Classwork 3.10 & Consolidation 3 (p125)
    ("fig_cw3_10.png", 125, [716, 182, 872, 306]),
    ("fig_con3_3.png", 125, [712, 818, 918, 954]),
    # Classwork 3.13 (p129)
    ("fig_cw3_13.png", 129, [718, 190, 876, 354]),
    # Consolidation 4 (p130)
    ("fig_con4_4.png", 130, [238, 460, 578, 550]),
    # Exercise 3.2 (p131-p136)
    ("fig_ex32_1.png", 131, [694, 152, 916, 254]),
    ("fig_ex32_2.png", 131, [680, 268, 916, 358]),
    ("fig_ex32_3.png", 131, [116, 442, 244, 550]),
    ("fig_ex32_4.png", 131, [526, 458, 676, 552]),
    ("fig_ex32_6.png", 131, [744, 622, 912, 744]),
    ("fig_ex32_7.png", 131, [756, 766, 916, 864]),
    ("fig_ex32_10.png", 132, [790, 242, 940, 340]),
    ("fig_ex32_12.png", 132, [812, 424, 944, 526]),
    ("fig_ex32_13.png", 132, [136, 582, 326, 718]),
    ("fig_ex32_14.png", 132, [550, 582, 766, 718]),
    ("fig_ex32_16.png", 132, [796, 782, 938, 882]),
    ("fig_ex32_18.png", 133, [774, 124, 918, 224]),
    ("fig_ex32_19.png", 133, [116, 262, 334, 342]),
    ("fig_ex32_20.png", 133, [526, 262, 724, 342]),
    ("fig_ex32_23.png", 133, [244, 582, 526, 631]),
    ("fig_ex32_24.png", 133, [238, 782, 534, 874]),
    ("fig_ex32_25.png", 134, [134, 138, 276, 236]),
    ("fig_ex32_26.png", 134, [548, 138, 700, 236]),
    ("fig_ex32_29.png", 134, [702, 470, 944, 608]),
    ("fig_ex32_30.png", 134, [760, 622, 942, 750]),
    ("fig_ex32_31.png", 134, [734, 764, 946, 900]),
    ("fig_ex32_32.png", 135, [772, 76, 916, 156]),
    ("fig_ex32_33.png", 135, [588, 174, 916, 266]),
    ("fig_ex32_34.png", 135, [588, 300, 916, 424]),
    ("fig_ex32_37.png", 135, [672, 578, 918, 738]),
    ("fig_ex32_41.png", 136, [256, 302, 560, 400]),
    ("fig_ex32_42.png", 136, [256, 586, 560, 682]),
    # Classwork 3.14, 3.16, 3.18 (p138, p139, p141)
    ("fig_cw3_14.png", 138, [718, 376, 922, 492]),
    ("fig_cw3_16.png", 139, [694, 196, 898, 294]),
    ("fig_cw3_18.png", 141, [702, 168, 896, 280]),
    # Exercise 3.3 (p142-p145)
    ("fig_ex33_1.png", 142, [138, 172, 292, 282]),
    ("fig_ex33_2.png", 142, [550, 174, 692, 284]),
    ("fig_ex33_3.png", 142, [138, 320, 320, 424]),
    ("fig_ex33_4.png", 142, [548, 318, 814, 420]),
    ("fig_ex33_7.png", 142, [714, 534, 948, 646]),
    ("fig_ex33_8.png", 142, [818, 658, 942, 766]),
    ("fig_ex33_9.png", 142, [138, 804, 290, 914]),
    ("fig_ex33_10.png", 142, [550, 804, 692, 914]),
    ("fig_ex33_11.png", 143, [750, 74, 916, 156]),
    ("fig_ex33_12.png", 143, [696, 170, 916, 258]),
    ("fig_ex33_15.png", 143, [748, 444, 916, 560]),
    ("fig_ex33_16.png", 143, [708, 578, 916, 660]),
    ("fig_ex33_17.png", 143, [114, 748, 344, 878]),
    ("fig_ex33_18.png", 143, [526, 744, 682, 878]),
    ("fig_ex33_20.png", 144, [288, 214, 536, 336]),
    ("fig_ex33_21.png", 144, [266, 402, 550, 526]),
    ("fig_ex33_22.png", 144, [680, 602, 944, 712]),
    ("fig_ex33_24.png", 145, [720, 72, 916, 172]),
    ("fig_ex33_25.png", 145, [746, 186, 916, 316]),
    ("fig_ex33_26.png", 145, [712, 330, 916, 492]),
    # Concept Check 6 (p146)
    ("fig_cc6_1.png", 146, [394, 542, 668, 636]),
    # Quick Drill 6 & Test Yourself 6 (p148)
    ("fig_qd6.png", 148, [264, 554, 520, 662]),
    ("fig_ty6.png", 148, [714, 586, 928, 668]),
    # Consolidation 6 (p152)
    ("fig_con6_1.png", 152, [242, 140, 576, 202]),
    ("fig_con6_4.png", 152, [290, 434, 528, 514]),
    ("fig_con6_5.png", 152, [790, 568, 940, 694]),
    ("fig_con6_6.png", 152, [676, 726, 944, 872], [[670, 720, 706, 748]]),
    # Exercise 3.4 (p153-p157)
    ("fig_ex34_1.png", 153, [116, 174, 466, 260]),
    ("fig_ex34_2.png", 153, [116, 280, 456, 372]),
    ("fig_ex34_3.png", 153, [116, 428, 444, 508]),
    ("fig_ex34_4.png", 153, [116, 526, 444, 632]),
    ("fig_ex34_5.png", 153, [690, 646, 916, 730]),
    ("fig_ex34_6.png", 153, [744, 748, 916, 834]),
    ("fig_ex34_9.png", 154, [718, 168, 940, 250]),
    ("fig_ex34_10.png", 154, [646, 280, 944, 358], [[640, 275, 720, 298], [640, 328, 658, 358]]),
    ("fig_ex34_11.png", 154, [138, 392, 434, 482]),
    ("fig_ex34_12.png", 154, [548, 392, 858, 508]),
    ("fig_ex34_13.png", 154, [138, 550, 444, 662]),
    ("fig_ex34_14.png", 154, [550, 552, 916, 662]),
    ("fig_ex34_15.png", 154, [694, 676, 946, 804]),
    ("fig_ex34_16.png", 154, [716, 818, 940, 948]),
    ("fig_ex34_17.png", 155, [718, 72, 896, 184]),
    ("fig_ex34_19.png", 155, [720, 268, 916, 408]),
    ("fig_ex34_20.png", 155, [218, 496, 514, 616]),
    ("fig_ex34_21.png", 155, [664, 628, 916, 696]),
    ("fig_ex34_22.png", 155, [718, 718, 918, 816]),
    ("fig_ex34_25.png", 156, [226, 191, 594, 298]),
    ("fig_ex34_33.png", 157, [704, 366, 916, 516]),
    ("fig_ex34_34.png", 157, [766, 582, 918, 692]),
    # Chapter Quiz (p158-p159)
    ("fig_cq5.png", 158, [774, 424, 938, 538]),
    ("fig_cq9.png", 159, [692, 100, 912, 200]),
    ("fig_cq10.png", 159, [692, 294, 916, 480]),
    ("fig_cq11.png", 159, [722, 506, 914, 602]),
    ("fig_cq12.png", 159, [666, 730, 918, 860]),
    # Revision Exercise 3 (p160-p166)
    ("fig_rev3_2.png", 160, [742, 210, 934, 326]),
    ("fig_rev3_3.png", 160, [748, 344, 934, 456]),
    ("fig_rev3_5.png", 160, [690, 526, 944, 650]),
    ("fig_rev3_7.png", 160, [816, 738, 938, 834]),
    ("fig_rev3_9.png", 161, [222, 114, 548, 206]),
    ("fig_rev3_10.png", 161, [718, 300, 914, 434]),
    ("fig_rev3_13.png", 161, [692, 598, 908, 704]),
    ("fig_rev3_16.png", 162, [704, 92, 940, 186]),
    ("fig_rev3_17.png", 162, [760, 204, 934, 324]),
    ("fig_rev3_19.png", 162, [750, 440, 922, 578]),
    ("fig_rev3_21.png", 162, [740, 698, 934, 814]),
    ("fig_rev3_22.png", 162, [802, 832, 938, 934]),
    ("fig_rev3_23.png", 163, [204, 128, 566, 222]),
    ("fig_rev3_24.png", 163, [722, 296, 914, 434]),
    ("fig_rev3_25.png", 163, [578, 452, 916, 562]),
    ("fig_rev3_26.png", 163, [564, 586, 914, 686]),
    ("fig_rev3_35.png", 164, [782, 754, 932, 868]),
    ("fig_rev3_37.png", 165, [278, 316, 488, 444]),
    ("fig_rev3_39.png", 165, [194, 560, 412, 654]),
    ("fig_rev3_39_a.png", 165, [136, 708, 272, 796], [[130, 695, 278, 716]]),
    ("fig_rev3_39_b.png", 165, [336, 707, 464, 796]),
    ("fig_rev3_39_c.png", 165, [138, 802, 270, 892]),
    ("fig_rev3_39_d.png", 165, [336, 802, 464, 892]),
    ("fig_rev3_45.png", 165, [610, 774, 854, 886]),
    ("fig_rev3_49.png", 166, [748, 582, 944, 678]),
    # Skill-up Zone (p168)
    ("fig_su5.png", 168, [778, 774, 938, 916]),
    # Investigation Task (p169)
    ("fig_inv1.png", 169, [684, 356, 916, 466]),
    ("fig_inv2.png", 169, [88, 496, 884, 668]),
]

if __name__ == "__main__":
    specs_with_info = []
    for entry in CROPS:
        fname, page, bbox = entry[0], entry[1], entry[2]
        erase = entry[3] if len(entry) > 3 else None
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18, erase_rects=erase)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch3"))

cb = ChapterBuilder(
    3,
    "03 Chapter 3 Area and Volume (3)",
    "ch3",
    book_prefix="3A",
    book_name="教图 创新数学【教材 英文版】 3A",
    source_pdf=PDF_PATH,
)

# ==================== 03.01 Review Quiz (1 - 3) ====================
N = "03.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 104, "Review Quiz 1", "short_answer",
       "The angle and the arc length of a sector are $129^\\circ$ and $19.8\\text{ cm}$ respectively.\n(a) Find the radius of the sector, correct to the nearest $0.1\\text{ cm}$.\n(b) Find the area of the sector, correct to the nearest $0.1\\text{ cm}^2$.",
       "(a) $8.8\\text{ cm}$  (b) $87.1\\text{ cm}^2$")
cb.add(K, N, 2, 105, "Review Quiz 2", "short_answer",
       "A solid metal right cylinder of base radius $6\\text{ cm}$ and height $10\\text{ cm}$ is melted and recast into three identical solid right prisms of height $13\\text{ cm}$.\n(a) Find the base area of each prism.\n(b) The base perimeter of each prism is $24\\text{ cm}$. Find the total surface area of each prism.\n(Give the answers correct to 3 significant figures.)",
       "(a) $29.0\\text{ cm}^2$  (b) $370\\text{ cm}^2$")
cb.add(K, N, 3, 105, "Review Quiz 3", "short_answer",
       "In $\\triangle ABC$, $H$ is a point on $BC$ such that $AH \\perp BC$. $AB = AC = 15$ and $AH = 12$. Find $BC$.",
       "$18$", figure="fig_rq3.png")

# ==================== 03.02 Exercise 3.0 (1 - 10) ====================
N = "03.02 Exercise 3.0"
K = "ex3_0"
cb.add(K, N, 1, 106, "Ex 3.0 Q1", "short_answer",
       "Find the circumference and the area of a circle with radius $10\\text{ cm}$, correct to 3 significant figures.",
       "circumference $= 62.8\\text{ cm}$, area $= 314\\text{ cm}^2$")
cb.add(K, N, 2, 106, "Ex 3.0 Q2", "short_answer",
       "The area of a semicircle is $18\\pi\\text{ cm}^2$.\n(a) Find the radius of the semicircle.\n(b) Find the perimeter of the semicircle in terms of $\\pi$.",
       "(a) $6\\text{ cm}$  (b) $(6\\pi + 12)\\text{ cm}$")
cb.add(K, N, 3, 106, "Ex 3.0 Q3", "short_answer",
       "The radius and the angle of a sector are $11\\text{ cm}$ and $72^\\circ$ respectively. Find the arc length and the area of the sector, correct to 3 significant figures.",
       "arc length $= 13.8\\text{ cm}$, area $= 76.0\\text{ cm}^2$")
cb.add(K, N, 4, 106, "Ex 3.0 Q4", "short_answer",
       "The radius and the arc length of a sector are $5\\text{ cm}$ and $24\\text{ cm}$ respectively.\n(a) Find the angle of the sector, correct to the nearest degree.\n(b) Find the area of the sector.",
       "(a) $275^\\circ$  (b) $60\\text{ cm}^2$")
cb.add(K, N, 5, 106, "Ex 3.0 Q5", "short_answer",
       "In the figure, the base of the right prism is a right-angled triangle. Find the volume and the total surface area of the prism.",
       "volume $= 24\\text{ cm}^3$, total surface area $= 60\\text{ cm}^2$", figure="fig_ex30_5.png")
cb.add(K, N, 6, 106, "Ex 3.0 Q6", "short_answer",
       "Find the volume and the total surface area of a right cylinder with base radius $4\\text{ cm}$ and height $9\\text{ cm}$ in terms of $\\pi$.",
       "volume $= 144\\pi\\text{ cm}^3$, total surface area $= 104\\pi\\text{ cm}^2$")
cb.add(K, N, 7, 106, "Ex 3.0 Q7", "short_answer",
       "In $\\triangle ABC$, $M$ is the mid-point of $BC$. $AB = AC$, $AM = 4$ and $BC = 15$. Find $AB$.",
       "$8.5$")
cb.add(K, N, 8, 106, "Ex 3.0 Q8", "short_answer",
       "In $\\triangle PQR$, $H$ is a point on $QR$ such that $PH \\perp QR$. $PQ = PR = 25$ and $QR = 14$. Find $PH$.",
       "$24$")
cb.add(K, N, 9, 106, "Ex 3.0 Q9", "short_answer",
       "A solid metal cuboid of dimensions $6\\text{ cm}$ by $4\\text{ cm}$ by $5\\text{ cm}$ is melted and recast into two identical cylinders of height $7\\text{ cm}$.\n(a) Find the base radius of each cylinder, correct to 3 significant figures.\n(b) Is the total surface area increased or decreased?",
       "(a) $1.65\\text{ cm}$  (b) increased")
cb.add(K, N, 10, 106, "Ex 3.0 Q10", "short_answer",
       "$ABCD$ is a rectangle, where $AB = 7.4\\text{ cm}$ and $AC = 13.6\\text{ cm}$. Find the perimeter and the area of $ABCD$, correct to 3 significant figures.",
       "perimeter $= 37.6\\text{ cm}$, area $= 84.4\\text{ cm}^2$")

# ==================== 03.03 Quick Drill (1 - 6) ====================
N = "03.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 123, "Quick Drill 1", "short_answer",
       "Find the volume of a right circular cone with base radius $5\\text{ cm}$ and height $12\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$100\\pi\\text{ cm}^3$")
cb.add(K, N, 2, 127, "Quick Drill 2", "short_answer",
       "Find the curved surface area of a right circular cone with base radius $5\\text{ cm}$ and slant height $8\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$40\\pi\\text{ cm}^2$")
cb.add(K, N, 3, 127, "Quick Drill 3", "short_answer",
       "Find the total surface area of a right circular cone with base radius $7\\text{ cm}$ and slant height $10\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$119\\pi\\text{ cm}^2$")
cb.add(K, N, 4, 138, "Quick Drill 4", "short_answer",
       "Find the volume of a sphere with radius $6\\text{ cm}$ in terms of $\\pi$.",
       "$288\\pi\\text{ cm}^3$")
cb.add(K, N, 5, 140, "Quick Drill 5", "short_answer",
       "Find the surface area of a sphere with radius $4\\text{ cm}$ in terms of $\\pi$.",
       "$64\\pi\\text{ cm}^2$")
cb.add(K, N, 6, 148, "Quick Drill 6", "short_answer",
       "In the figure, $P$ and $Q$ are two similar circular cylinders. Find the following ratios:\n(a) The curved surface area of $P$ : the curved surface area of $Q$\n(b) The volume of $P$ : the volume of $Q$",
       "(a) $4 : 9$  (b) $8 : 27$", figure="fig_qd6.png")

# ==================== 03.04 Test Yourself (1 - 6) ====================
N = "03.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 123, "Test Yourself 1", "short_answer",
       "Find the volume of a right circular cone with base radius $3\\text{ cm}$ and height $7\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$21\\pi\\text{ cm}^3$")
cb.add(K, N, 2, 127, "Test Yourself 2", "short_answer",
       "Find the curved surface area of a right circular cone with base radius $4\\text{ cm}$ and slant height $7\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$28\\pi\\text{ cm}^2$")
cb.add(K, N, 3, 127, "Test Yourself 3", "short_answer",
       "Find the total surface area of a right circular cone with base radius $6\\text{ cm}$ and slant height $12\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$108\\pi\\text{ cm}^2$")
cb.add(K, N, 4, 138, "Test Yourself 4", "short_answer",
       "Find the volume of a sphere with radius $4.5\\text{ cm}$ in terms of $\\pi$.",
       "$121.5\\pi\\text{ cm}^3$")
cb.add(K, N, 5, 140, "Test Yourself 5", "short_answer",
       "Find the surface area of a sphere with radius $6.5\\text{ cm}$ in terms of $\\pi$.",
       "$169\\pi\\text{ cm}^2$")
cb.add(K, N, 6, 148, "Test Yourself 6", "short_answer",
       "In the figure, $U$ and $V$ are two similar solids. Find the following ratios:\n(a) The total surface area of $U$ : the total surface area of $V$\n(b) The volume of $U$ : the volume of $V$",
       "(a) $25 : 9$  (b) $125 : 27$", figure="fig_ty6.png")

# ==================== 03.05 Classwork (3.1 - 3.23) ====================
N = "03.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 109, "Classwork 3.1", "short_answer",
       "In the figure, $VABCD$ is an inverted pyramid. Its base is a rectangle. Find the volume of the pyramid.",
       "$60\\text{ cm}^3$", figure="fig_cw3_1.png")
cb.add(K, N, 2, 110, "Classwork 3.2", "short_answer",
       "In the figure, $VABCD$ is a pyramid. Its base is a rectangle. If the volume of the pyramid is $160\\text{ cm}^3$, find $BC$.",
       "$6\\text{ cm}$", figure="fig_cw3_2.png")
cb.add(K, N, 3, 110, "Classwork 3.3", "short_answer",
       "In the figure, $VABCD$ is a right pyramid. The base of $VABCD$ is a rectangle, where $AB = 16\\text{ cm}$ and $BC = 12\\text{ cm}$. $VC = 26\\text{ cm}$.\n(a) Find the height $OV$ of the pyramid.\n(b) Find the volume of the pyramid.",
       "(a) $24\\text{ cm}$  (b) $1536\\text{ cm}^3$", figure="fig_cw3_3.png")
cb.add(K, N, 4, 112, "Classwork 3.4", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the pyramid $VABCD$. The bases of $ABCDEFGH$ are rectangles. If the volume of the pyramid $VEFGH$ is $32\\text{ cm}^3$, find the volume of the frustum.",
       "$184\\text{ cm}^3$", figure="fig_cw3_4.png")
cb.add(K, N, 5, 112, "Classwork 3.5", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the right pyramid $VABCD$. The bases of $ABCDEFGH$ are squares.\n(a) Find $EF$.\n(b) Find the volume of the frustum.",
       "(a) $4\\text{ cm}$  (b) $294\\text{ cm}^3$", figure="fig_cw3_5.png")
cb.add(K, N, 6, 114, "Classwork 3.6", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a rectangular base. Find the total surface area of the pyramid.",
       "$584\\text{ cm}^2$", figure="fig_cw3_6.png")
cb.add(K, N, 7, 115, "Classwork 3.7", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a rectangular base.\n(a) Find the areas of $\\triangle VAB$ and $\\triangle VBC$.\n(b) Find the total surface area of the pyramid.",
       "(a) area of $\\triangle VAB = 1848\\text{ cm}^2$, area of $\\triangle VBC = 1500\\text{ cm}^2$  (b) $9996\\text{ cm}^2$", figure="fig_cw3_7.png")
cb.add(K, N, 8, 123, "Classwork 3.8", "short_answer",
       "The height and the slant height of a right circular cone are $12\\text{ cm}$ and $13\\text{ cm}$ respectively.\n(a) Find the base radius of the circular cone.\n(b) Find the volume of the circular cone. (Leave the answer in terms of $\\pi$.)",
       "(a) $5\\text{ cm}$  (b) $100\\pi\\text{ cm}^3$")
cb.add(K, N, 9, 124, "Classwork 3.9", "short_answer",
       "The height and the volume of a right circular cone are $4\\text{ cm}$ and $507\\text{ cm}^3$ respectively. Find the base radius of the circular cone. (Give the answer correct to 3 significant figures.)",
       "$11.0\\text{ cm}$")
cb.add(K, N, 10, 125, "Classwork 3.10", "short_answer",
       "The figure shows a frustum of an inverted right circular cone. The radii of the two bases of the frustum are $6\\text{ cm}$ and $2\\text{ cm}$. $VA = 3\\text{ cm}$.\n(a) Find $VC$.\n(b) Find the volume of the frustum. (Leave the answer in terms of $\\pi$.)",
       "(a) $9\\text{ cm}$  (b) $104\\pi\\text{ cm}^3$", figure="fig_cw3_10.png")
cb.add(K, N, 11, 128, "Classwork 3.11", "short_answer",
       "The height and the slant height of a right circular cone are $15\\text{ cm}$ and $17\\text{ cm}$ respectively.\n(a) Find the base radius of the circular cone.\n(b) Find the total surface area of the circular cone. (Leave the answer in terms of $\\pi$.)",
       "(a) $8\\text{ cm}$  (b) $200\\pi\\text{ cm}^2$")
cb.add(K, N, 12, 128, "Classwork 3.12", "short_answer",
       "The base diameter and the curved surface area of a right circular cone are $18\\text{ cm}$ and $135\\pi\\text{ cm}^2$ respectively.\n(a) Find the slant height of the circular cone.\n(b) Find the volume of the circular cone. (Leave the answer in terms of $\\pi$.)",
       "(a) $15\\text{ cm}$  (b) $324\\pi\\text{ cm}^3$")
cb.add(K, N, 13, 129, "Classwork 3.13", "short_answer",
       "In the figure, $VPQ$ is a sector of a circle. It is folded into a right circular cone of base radius $5\\text{ cm}$ and capacity $100\\pi\\text{ cm}^3$.\n(a) Find the height of the circular cone.\n(b) Find the angle of the sector $\\theta$. (Give the answer correct to the nearest $0.1^\\circ$.)",
       "(a) $12\\text{ cm}$  (b) $138.5^\\circ$", figure="fig_cw3_13.png")
cb.add(K, N, 14, 138, "Classwork 3.14", "short_answer",
       "In the figure, the solid consists of a hemisphere and a right circular cone. Find the volume of the solid. (Leave the answer in terms of $\\pi$.)",
       "$448\\pi\\text{ cm}^3$", figure="fig_cw3_14.png")
cb.add(K, N, 15, 138, "Classwork 3.15", "short_answer",
       "The volume of a sphere is $562.5\\pi\\text{ cm}^3$. Find the radius of the sphere.",
       "$7.5\\text{ cm}$")
cb.add(K, N, 16, 139, "Classwork 3.16", "short_answer",
       "In the figure, the base radius of the right cylindrical container is $11\\text{ cm}$. A sphere of radius $6\\text{ cm}$ completely immersed in water is taken out from the container.\n(a) Find the drop in the water level.\n(b) Find the change in the wet surface area of the container.\n(Give the answers correct to 3 significant figures.)",
       "(a) $2.38\\text{ cm}$  (b) $-165\\text{ cm}^2$", figure="fig_cw3_16.png")
cb.add(K, N, 17, 140, "Classwork 3.17", "short_answer",
       "The surface area of a sphere is $196\\pi\\text{ cm}^2$.\n(a) Find the radius of the sphere.\n(b) Find the volume of the sphere. (Leave the answer in terms of $\\pi$.)",
       "(a) $7\\text{ cm}$  (b) $\\frac{1372}{3}\\pi\\text{ cm}^3$")
cb.add(K, N, 18, 141, "Classwork 3.18", "short_answer",
       "In the figure, the solid consists of two hemispheres. The radii of the two hemispheres are $5\\text{ cm}$ and $12\\text{ cm}$.\n(a) Find the total surface area of the solid.\n(b) If the cost of painting the solid is $\\$8/\\text{m}^2$, find the total cost of painting $100$ identical solids.\n(Give the answers correct to 3 significant figures.)",
       "(a) $1510\\text{ cm}^2$  (b) $\\$121$", figure="fig_cw3_18.png")
cb.add(K, N, 19, 146, "Classwork 3.19", "short_answer",
       "$CDEF$ and $HJKL$ are two quadrilaterals of areas $112\\text{ cm}^2$ and $63\\text{ cm}^2$ respectively. Suppose that $CDEF \\sim HJKL$ and $HK = 15\\text{ cm}$. Find the length of $CE$.",
       "$20\\text{ cm}$")
cb.add(K, N, 20, 149, "Classwork 3.20", "short_answer",
       "$G$ and $H$ are similar right circular cones of volumes $686\\text{ cm}^3$ and $54\\text{ cm}^3$ respectively. Suppose that the slant height of $G$ is $14\\text{ cm}$. Find the slant height of $H$.",
       "$6\\text{ cm}$")
cb.add(K, N, 21, 149, "Classwork 3.21", "short_answer",
       "Solid $X$ is a right pyramid. When $X$ is reduced to a smaller and similar solid, the area of a lateral face of $X$ is decreased by $51\\%$.\n(a) Find the percentage decrease in the height of $X$.\n(b) Find the percentage decrease in the volume of $X$.",
       "(a) $30\\%$  (b) $65.7\\%$")
cb.add(K, N, 22, 150, "Classwork 3.22", "short_answer",
       "Sandy cuts a large right circular cone $L$ into a small right circular cone $S$ and a frustum $F$ of $L$. The height of $S$ is $4\\text{ cm}$. The ratio of the volume of $S$ to the volume of $F$ is $8 : 721$.\n(a) Find the height of $F$.\n(b) Find the ratio of the curved surface area of $S$ to the curved surface area of $F$.",
       "(a) $14\\text{ cm}$  (b) $4 : 77$")
cb.add(K, N, 23, 151, "Classwork 3.23", "short_answer",
       "In a workshop, $2$ identical solid metal right circular cones of base radius $R\\text{ cm}$ are melted and recast into $125$ smaller identical solid right circular cones of base radius $r\\text{ cm}$. It is given that the base area of a larger circular cone is $16$ times that of a smaller one.\n(a) Find $r : R$.\n(b) A worker claims that a smaller circular cone and a larger circular cone are similar. Do you agree? Explain your answer.",
       "(a) $1 : 4$  (b) no")

# ==================== 03.06 Concept Check 1 (1 - 2) ====================
N = "03.06 Concept Check 1"
K = "cc1"
cb.add(K, N, 1, 109, "Concept Check 1 Q1", "single_choice",
       "In the figure, the volume of the inverted pyramid is",
       "C",
       options=["$28 \\times 8\\text{ cm}^3$.", "$28^2 \\times 8\\text{ cm}^3$.", "$\\frac{1}{3} \\times 28 \\times 8\\text{ cm}^3$.", "$\\frac{1}{3} \\times 28^2 \\times 8\\text{ cm}^3$."],
       correct=3,
       figure="fig_cc1_1.png")
cb.add(K, N, 2, 109, "Concept Check 1 Q2", "single_choice",
       "In the figure, the pyramid and the prism have the same height $h$ and the same base area $A$. Which of the following correctly gives the expressions for the volumes of the pyramid and the prism?",
       "B",
       options=["Pyramid: $\\frac{1}{3}Ah$, Prism: $\\frac{1}{3}Ah$", "Pyramid: $\\frac{1}{3}Ah$, Prism: $Ah$", "Pyramid: $Ah$, Prism: $\\frac{1}{3}Ah$", "Pyramid: $Ah$, Prism: $Ah$"],
       correct=2,
       figure="fig_cc1_2.png")

# ==================== 03.07 Concept Check 2 (1) ====================
N = "03.07 Concept Check 2"
K = "cc2"
cb.add(K, N, 1, 111, "Concept Check 2 Q1", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the pyramid $VABCD$.\n(a) What is the height of the frustum?\n(b) Which triangle is similar to $\\triangle VBC$?",
       "(a) $9\\text{ cm}$  (b) $\\triangle VGH$", figure="fig_cc2_1.png")

# ==================== 03.08 Concept Check 3 (1) ====================
N = "03.08 Concept Check 3"
K = "cc3"
cb.add(K, N, 1, 124, "Concept Check 3 Q1", "short_answer",
       "In the figure, the volume of a large circular cone $L$ is $500\\pi\\text{ cm}^3$. When a small circular cone $S$ of volume $108\\pi\\text{ cm}^3$ is removed, a frustum $F$ of the large circular cone $L$ is obtained. What is the volume of the frustum $F$?",
       "$392\\pi\\text{ cm}^3$", figure="fig_cc3_1.png")

# ==================== 03.09 Concept Check 4 (1 - 2) ====================
N = "03.09 Concept Check 4"
K = "cc4"
cb.add(K, N, 1, 127, "Concept Check 4 Q1", "short_answer",
       "Complete the table row for a right circular cone: Base radius $= 5\\text{ cm}$, Curved surface area $= 35\\pi\\text{ cm}^2$. Find the slant height.",
       "$7\\text{ cm}$")
cb.add(K, N, 2, 127, "Concept Check 4 Q2", "short_answer",
       "Complete the table row for a right circular cone: Slant height $= 12\\text{ mm}$, Curved surface area $= 84\\pi\\text{ mm}^2$. Find the base radius.",
       "$7\\text{ mm}$")

# ==================== 03.10 Concept Check 5 (1 - 2) ====================
N = "03.10 Concept Check 5"
K = "cc5"
cb.add(K, N, 1, 140, "Concept Check 5 Q1", "short_answer",
       "Complete the table row for a hemisphere of radius $10\\text{ cm}$ (leave the answers in terms of $\\pi$):\n(a) Curved surface area\n(b) Total surface area",
       "(a) $200\\pi\\text{ cm}^2$  (b) $300\\pi\\text{ cm}^2$")
cb.add(K, N, 2, 140, "Concept Check 5 Q2", "short_answer",
       "Complete the table row for a hemisphere of radius $8\\text{ mm}$ (leave the answers in terms of $\\pi$):\n(a) Curved surface area\n(b) Total surface area",
       "(a) $128\\pi\\text{ mm}^2$  (b) $192\\pi\\text{ mm}^2$")

# ==================== 03.11 Concept Check 6 (1) ====================
N = "03.11 Concept Check 6"
K = "cc6"
cb.add(K, N, 1, 146, "Concept Check 6 Q1", "single_choice",
       "In the figure, $\\triangle ABC \\sim \\triangle PQR$. The ratio of the area of $\\triangle ABC$ to the area of $\\triangle PQR$ is",
       "D",
       options=["$2 : 3$.", "$4 : 9$.", "$8 : 27$.", "$16 : 81$."],
       correct=4,
       figure="fig_cc6_1.png")

# ==================== 03.12 Consolidation 1 (1 - 3) ====================
N = "03.12 Consolidation 1"
K = "con1"
cb.add(K, N, 1, 113, "Consolidation 1 Q1", "short_answer",
       "Find the volume of a pyramid with base area $108\\text{ cm}^2$ and height $7\\text{ cm}$.",
       "$252\\text{ cm}^3$")
cb.add(K, N, 2, 113, "Consolidation 1 Q2", "short_answer",
       "In the figure, $VABCD$ is a pyramid with a square base. Find the height of the pyramid.",
       "$15\\text{ cm}$", figure="fig_con1_2.png")
cb.add(K, N, 3, 113, "Consolidation 1 Q3", "short_answer",
       "In the figure, $VABC$ is a right pyramid. The base $ABC$ is an equilateral triangle of area $45\\text{ cm}^2$. The volume of $VABC$ is $270\\text{ cm}^3$.\n(a) Find the height of the pyramid.\n(b) If a small pyramid $VDEF$ of volume $10\\text{ cm}^3$ is cut along a plane parallel to the base $ABC$, find the volume of the frustum $ABCDEF$.",
       "(a) $18\\text{ cm}$  (b) $260\\text{ cm}^3$", figure="fig_con1_3.png")

# ==================== 03.13 Consolidation 2 (1 - 5) ====================
N = "03.13 Consolidation 2"
K = "con2"
cb.add(K, N, 1, 116, "Consolidation 2 Q1", "short_answer",
       "In the figure, $VGHIJKL$ is a regular pyramid with a hexagonal base. The area of the hexagonal base is $585\\text{ cm}^2$ and the side length of the hexagon is $15\\text{ cm}$. Find the total surface area of the pyramid.",
       "$1935\\text{ cm}^2$", figure="fig_con2_1.png")
cb.add(K, N, 2, 116, "Consolidation 2 Q2", "short_answer",
       "In the figure, $ABCDEFGH$ is a cuboid. $AEFGH$ is a pyramid. $AG \\perp GH$ and $AE \\perp EH$.\n(a) Find the volume of $AEFGH$.\n(b) Find $AE$ and $AG$.\n(c) Find the total surface area of the pyramid.",
       "(a) $2100\\text{ cm}^3$  (b) $AE = 25\\text{ cm}, AG = 29\\text{ cm}$  (c) $1080\\text{ cm}^2$", figure="fig_con2_2.png")
cb.add(K, N, 3, 116, "Consolidation 2 Q3", "short_answer",
       "In the figure, $VWXYZ$ is a right pyramid with a square base. $XY = 24\\text{ cm}$ and the total surface area of the pyramid is $1536\\text{ cm}^2$.\n(a) Find the area of $\\triangle VWX$.\n(b) Let $H$ be a point on $WX$ such that $VH \\perp WX$. Find $VH$.\n(c) Find the volume of the pyramid.",
       "(a) $240\\text{ cm}^2$  (b) $20\\text{ cm}$  (c) $3072\\text{ cm}^3$", figure="fig_con2_3.png")
cb.add(K, N, 4, 116, "Consolidation 2 Q4", "short_answer",
       "In the figure, $VPQRS$ is a right pyramid with a square base. $QR = 32\\text{ cm}$ and the area of $\\triangle VQR$ is $544\\text{ cm}^2$.\n(a) Find the total surface area of $VPQRS$.\n(b) Let $H$ be a point on $PQ$ such that $VH \\perp PQ$. Find $VH$.\n(c) Find the volume of the pyramid.",
       "(a) $3200\\text{ cm}^2$  (b) $34\\text{ cm}$  (c) $10\\,240\\text{ cm}^3$", figure="fig_con2_4.png")
cb.add(K, N, 5, 116, "Consolidation 2 Q5", "short_answer",
       "$VABCD$ is a right pyramid with a square base $ABCD$. $AB = 12\\text{ cm}$ and the height of the pyramid is $8\\text{ cm}$.\n(a) Find the volume of the pyramid.\n(b) Find the total surface area of the pyramid.",
       "(a) $384\\text{ cm}^3$  (b) $384\\text{ cm}^2$")

# ==================== 03.14 Consolidation 3 (1 - 3) ====================
N = "03.14 Consolidation 3"
K = "con3"
cb.add(K, N, 1, 125, "Consolidation 3 Q1", "short_answer",
       "Find the volume of a right circular cone with base diameter $15\\text{ cm}$ and height $20\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$375\\pi\\text{ cm}^3$")
cb.add(K, N, 2, 125, "Consolidation 3 Q2", "short_answer",
       "The base radius and the volume of a right circular cone are $6\\text{ cm}$ and $96\\pi\\text{ cm}^3$ respectively. Find the height and the slant height of the circular cone.",
       "height $= 8\\text{ cm}$, slant height $= 10\\text{ cm}$")
cb.add(K, N, 3, 125, "Consolidation 3 Q3", "short_answer",
       "A small right circular cone of volume $18\\pi\\text{ cm}^3$ is removed from a large right circular cone to form a frustum as shown in the figure.\n(a) Find $AB$.\n(b) Find $CD$.",
       "(a) $\\sqrt{6}\\text{ cm}$ (or $2.45\\text{ cm}$)  (b) $\\frac{4\\sqrt{6}}{3}\\text{ cm}$ (or $3.27\\text{ cm}$)", figure="fig_con3_3.png")

# ==================== 03.15 Consolidation 4 (1 - 4) ====================
N = "03.15 Consolidation 4"
K = "con4"
cb.add(K, N, 1, 130, "Consolidation 4 Q1", "short_answer",
       "Complete the following table for right circular cones (leave the answers in terms of $\\pi$ if necessary):\n(a) Base radius $= 8\\text{ cm}$, slant height $= 9\\text{ cm}$: find base area, curved surface area and total surface area.\n(b) Base radius $= 4\\text{ m}$, curved surface area $= 28\\pi\\text{ m}^2$: find slant height, base area and total surface area.\n(c) Slant height $= 14\\text{ mm}$, curved surface area $= 70\\pi\\text{ mm}^2$: find base radius, base area and total surface area.\n(d) Base area $= 100\\pi\\text{ cm}^2$, total surface area $= 230\\pi\\text{ cm}^2$: find base radius, slant height and curved surface area.",
       "(a) base area $= 64\\pi\\text{ cm}^2$, CSA $= 72\\pi\\text{ cm}^2$, TSA $= 136\\pi\\text{ cm}^2$  (b) slant height $= 7\\text{ m}$, base area $= 16\\pi\\text{ m}^2$, TSA $= 44\\pi\\text{ m}^2$  (c) base radius $= 5\\text{ mm}$, base area $= 25\\pi\\text{ mm}^2$, TSA $= 95\\pi\\text{ mm}^2$  (d) base radius $= 10\\text{ cm}$, slant height $= 13\\text{ cm}$, CSA $= 130\\pi\\text{ cm}^2$")
cb.add(K, N, 2, 130, "Consolidation 4 Q2", "short_answer",
       "The slant height and the base diameter of a right circular cone are $20\\text{ cm}$ and $24\\text{ cm}$. Find the curved surface area of the circular cone in terms of $\\pi$.",
       "$240\\pi\\text{ cm}^2$")
cb.add(K, N, 3, 130, "Consolidation 4 Q3", "short_answer",
       "The base area and the curved surface area of a right circular cone are $49\\pi\\text{ cm}^2$ and $77\\pi\\text{ cm}^2$ respectively.\n(a) Find the slant height of the circular cone.\n(b) Find the volume of the circular cone, correct to 3 significant figures.",
       "(a) $11\\text{ cm}$  (b) $436\\text{ cm}^3$")
cb.add(K, N, 4, 130, "Consolidation 4 Q4", "short_answer",
       "Karen folds a sector of a circle to become the curved surface of a right circular cone as shown in the figure.\n(a) Find the arc length of the sector in terms of $\\pi$.\n(b) Find the base radius of the circular cone.\n(c) Find the capacity of the circular cone in terms of $\\pi$.",
       "(a) $12\\pi\\text{ cm}$  (b) $6\\text{ cm}$  (c) $96\\pi\\text{ cm}^3$", figure="fig_con4_4.png")

# ==================== 03.16 Consolidation 5 (1 - 3) ====================
N = "03.16 Consolidation 5"
K = "con5"
cb.add(K, N, 1, 141, "Consolidation 5 Q1", "short_answer",
       "Complete the following table for spheres (leave the answers in terms of $\\pi$ if necessary):\n(a) Radius $= 3\\text{ cm}$: find volume and surface area.\n(b) Volume $= 4500\\pi\\text{ mm}^3$: find radius and surface area.\n(c) Surface area $= 9\\pi\\text{ m}^2$: find radius and volume.",
       "(a) volume $= 36\\pi\\text{ cm}^3$, surface area $= 36\\pi\\text{ cm}^2$  (b) radius $= 15\\text{ mm}$, surface area $= 900\\pi\\text{ mm}^2$  (c) radius $= 1.5\\text{ m}$, volume $= 4.5\\pi\\text{ m}^3$")
cb.add(K, N, 2, 141, "Consolidation 5 Q2", "short_answer",
       "The volume of a hemisphere is $345\\text{ cm}^3$.\n(a) Find the radius of the hemisphere.\n(b) Find the curved surface area of the hemisphere.\n(Give the answers correct to 3 significant figures.)",
       "(a) $5.48\\text{ cm}$  (b) $189\\text{ cm}^2$")
cb.add(K, N, 3, 141, "Consolidation 5 Q3", "short_answer",
       "The radius of a metal sphere is $6\\text{ cm}$. When it is put into a cylindrical container and totally immersed in the water, the water level of the container increases by $2\\text{ cm}$. Find the base radius of the container.",
       "$12\\text{ cm}$")

# ==================== 03.17 Consolidation 6 (1 - 6) ====================
N = "03.17 Consolidation 6"
K = "con6"
cb.add(K, N, 1, 152, "Consolidation 6 Q1", "short_answer",
       "In the figure, $P$, $Q$ and $R$ are similar triangles. Find the ratio of their areas.",
       "$9 : 25 : 16$", figure="fig_con6_1.png")
cb.add(K, N, 2, 152, "Consolidation 6 Q2", "short_answer",
       "$X$ and $Y$ are two similar pyramids. The areas of their corresponding lateral faces are $100\\text{ cm}^2$ and $144\\text{ cm}^2$.\n(a) Find the ratio of the height of $X$ to the height of $Y$.\n(b) Find the ratio of the volume of $X$ to the volume of $Y$.",
       "(a) $5 : 6$  (b) $125 : 216$")
cb.add(K, N, 3, 152, "Consolidation 6 Q3", "short_answer",
       "$H$ and $K$ are two similar right circular cones. The slant heights of $H$ and $K$ are $50\\text{ cm}$ and $25\\text{ cm}$ respectively. The volume of $H$ is $3136\\pi\\text{ cm}^3$. Find the volume of $K$.",
       "$392\\pi\\text{ cm}^3$")
cb.add(K, N, 4, 152, "Consolidation 6 Q4", "short_answer",
       "In the figure, the longest sides of the two cuboids are $6\\text{ cm}$ and $8\\text{ cm}$ respectively. The volumes of the two cuboids are $162\\text{ cm}^3$ and $320\\text{ cm}^3$ respectively. A student claims that the two cuboids are similar solids. Do you agree? Explain your answer.",
       "no", figure="fig_con6_4.png")
cb.add(K, N, 5, 152, "Consolidation 6 Q5", "short_answer",
       "In the figure, a large right circular cone $L$ is cut along two planes parallel to its base to obtain a smaller right circular cone $S$ and two frustums $T$ and $U$. The volumes of $S$, $T$ and $U$ are in the ratio $1 : 63 : 279$.\n(a) Find the ratio of the volume of $S$ to the volume of $L$.\n(b) Find the ratio of the base radius of $S$ to the base radius of $L$.\n(c) Find the ratio of the curved surface area of $S$ to the curved surface area of $T$.",
       "(a) $1 : 343$  (b) $1 : 7$  (c) $1 : 15$", figure="fig_con6_5.png")
cb.add(K, N, 6, 152, "Consolidation 6 Q6", "short_answer",
       "In the figure, $ABCDEF$ is a right prism. When it is cut along a plane $PQRS$ which is parallel to the face $BCDF$, a smaller prism $APQRES$ is obtained.\n(a) Find $\\frac{AP}{AB}$, $\\frac{AQ}{AC}$ and $\\frac{PQ}{BC}$.\n(b) Find $\\frac{QR}{CD}$.\n(c) Are the prisms $ABCDEF$ and $APQRES$ similar? Explain your answer.",
       "(a) $\\frac{1}{3}$  (b) $1$  (c) no", figure="fig_con6_6.png")

# ==================== 03.18 Exercise 3.1 (1 - 33) ====================
N = "03.18 Exercise 3.1"
K = "ex3_1"
cb.add(K, N, 1, 117, "Ex 3.1 Q1", "short_answer",
       "Find the volume of each of the following pyramids.\n(a) Base area $= 25\\text{ cm}^2$, height $= 6\\text{ cm}$\n(b) Base area $= 30\\text{ mm}^2$, height $= 27\\text{ mm}$",
       "(a) $50\\text{ cm}^3$  (b) $270\\text{ mm}^3$")
cb.add(K, N, 2, 117, "Ex 3.1 Q2", "short_answer",
       "In the figure, $VABC$ is a right pyramid. Find the total surface area of the pyramid.",
       "$268\\text{ cm}^2$", figure="fig_ex31_2.png")
cb.add(K, N, 3, 117, "Ex 3.1 Q3", "short_answer",
       "Find the volume of the pyramid shown in the figure.",
       "$180\\text{ cm}^3$", figure="fig_ex31_3.png")
cb.add(K, N, 4, 117, "Ex 3.1 Q4", "short_answer",
       "Find the volume of the pyramid shown in the figure. ($ABCD$ is a square.)",
       "$384\\text{ cm}^3$", figure="fig_ex31_4.png")
cb.add(K, N, 5, 117, "Ex 3.1 Q5", "short_answer",
       "Find the volume of the pyramid shown in the figure.",
       "$420\\text{ cm}^3$", figure="fig_ex31_5.png")
cb.add(K, N, 6, 117, "Ex 3.1 Q6", "short_answer",
       "Find the volume of the pyramid shown in the figure.",
       "$35\\text{ cm}^3$", figure="fig_ex31_6.png")
cb.add(K, N, 7, 117, "Ex 3.1 Q7", "short_answer",
       "Find the unknown $h$ in the pyramid shown in the figure. (Volume $= 112\\text{ cm}^3$)",
       "$12$", figure="fig_ex31_7.png")
cb.add(K, N, 8, 117, "Ex 3.1 Q8", "short_answer",
       "Find the unknown $x$ in the pyramid shown in the figure. (Volume $= 189\\text{ cm}^3$)",
       "$7$", figure="fig_ex31_8.png")
cb.add(K, N, 9, 118, "Ex 3.1 Q9", "short_answer",
       "In the figure, $VABC$ is a triangular pyramid of volume $560\\text{ cm}^3$. Let $D$ be a point on $AB$ such that $CD \\perp AB$ and $CD = 14\\text{ cm}$. The height of the triangular pyramid with respect to the base $ABC$ is $16\\text{ cm}$. Find $AB$.",
       "$15\\text{ cm}$", figure="fig_ex31_9.png")
cb.add(K, N, 10, 118, "Ex 3.1 Q10", "short_answer",
       "The height and the volume of a pyramid are $15\\text{ cm}$ and $80\\text{ cm}^3$ respectively. If the base of the pyramid is a square, find the side length of the base of the pyramid.",
       "$4\\text{ cm}$")
cb.add(K, N, 11, 118, "Ex 3.1 Q11", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the pyramid $VABCD$. The bases of $ABCDEFGH$ are squares. The volume of $VEFGH$ is $72\\text{ cm}^3$. Find the volume of the frustum.",
       "$1053\\text{ cm}^3$", figure="fig_ex31_11.png")
cb.add(K, N, 12, 118, "Ex 3.1 Q12", "short_answer",
       "The figure shows a frustum of the pyramid with pentagonal bases. Find the volume of the frustum.",
       "$1560\\text{ cm}^3$", figure="fig_ex31_12.png")
cb.add(K, N, 13, 118, "Ex 3.1 Q13", "short_answer",
       "Find the volume of the frustum of a pyramid shown in the figure. (The bases are rectangles.)",
       "$260\\text{ cm}^3$", figure="fig_ex31_13.png")
cb.add(K, N, 14, 118, "Ex 3.1 Q14", "short_answer",
       "Find the volume of the frustum of a pyramid shown in the figure.",
       "$204\\text{ cm}^3$", figure="fig_ex31_14.png")
cb.add(K, N, 15, 118, "Ex 3.1 Q15", "short_answer",
       "Find the total surface area of the right pyramid shown in the figure. ($ABCD$ is a square.)",
       "$231\\text{ cm}^2$", figure="fig_ex31_15.png")
cb.add(K, N, 16, 118, "Ex 3.1 Q16", "short_answer",
       "Find the total surface area of the right pyramid shown in the figure. ($ABCD$ is a rectangle.)",
       "$560\\text{ cm}^2$", figure="fig_ex31_16.png")
cb.add(K, N, 17, 119, "Ex 3.1 Q17", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a square base. The volume of $VABCD$ is $400\\text{ cm}^3$.\n(a) Find the height of the pyramid.\n(b) Let $M$ be a point on $AB$ such that $VM \\perp AB$. Find $VM$.\n(c) Find the total surface area of the pyramid.",
       "(a) $12\\text{ cm}$  (b) $13\\text{ cm}$  (c) $360\\text{ cm}^2$", figure="fig_ex31_17.png")
cb.add(K, N, 18, 119, "Ex 3.1 Q18", "short_answer",
       "In the figure, $VPQRS$ is a right pyramid with a square base. The total surface area of $VPQRS$ is $896\\text{ cm}^2$.\n(a) Let $H$ be a point on $PQ$ such that $VH \\perp PQ$. Find $VH$.\n(b) Find the height of the pyramid.\n(c) Find the volume of the pyramid.",
       "(a) $25\\text{ cm}$  (b) $24\\text{ cm}$  (c) $1568\\text{ cm}^3$", figure="fig_ex31_18.png")
cb.add(K, N, 19, 119, "Ex 3.1 Q19", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a rectangular base. $AB = 32\\text{ cm}$, $BC = 24\\text{ cm}$ and $VC = 29\\text{ cm}$.\n(a) Find the height of the pyramid.\n(b) Find the volume of the pyramid.",
       "(a) $21\\text{ cm}$  (b) $5376\\text{ cm}^3$", figure="fig_ex31_19.png")
cb.add(K, N, 20, 119, "Ex 3.1 Q20", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a square base. $BD = 20\\text{ cm}$ and $VC = 26\\text{ cm}$.\n(a) Find the height of the pyramid.\n(b) Find the volume of the pyramid.",
       "(a) $24\\text{ cm}$  (b) $1600\\text{ cm}^3$", figure="fig_ex31_20.png")
cb.add(K, N, 21, 119, "Ex 3.1 Q21", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a rectangular base. $AB = 24\\text{ cm}$, $BC = 16\\text{ cm}$ and $VC = 17\\text{ cm}$.\n(a) Let $M$ be the mid-point of $BC$. Find $VM$.\n(b) Let $O$ be the centroid of $ABCD$. What is the distance from $O$ to $BC$?\n(c) Find the volume of the pyramid.",
       "(a) $15\\text{ cm}$  (b) $12\\text{ cm}$  (c) $1152\\text{ cm}^3$", figure="fig_ex31_21.png")
cb.add(K, N, 22, 119, "Ex 3.1 Q22", "short_answer",
       "The figure shows the net of a right pyramid with a rectangular base. Find the volume of the pyramid.",
       "$614.4\\text{ cm}^3$", figure="fig_ex31_22.png")
cb.add(K, N, 23, 120, "Ex 3.1 Q23", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a square base. The lengths of all edges (including all slant edges) are $12\\text{ cm}$. Find the volume of the pyramid, correct to 3 significant figures.",
       "$407\\text{ cm}^3$", figure="fig_ex31_23.png")
cb.add(K, N, 24, 120, "Ex 3.1 Q24", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the right pyramid $VABCD$. The two bases $ABCD$ and $EFGH$ are rectangles.\n(a) Find $FG$.\n(b) Find the volume of the frustum.",
       "(a) $5\\text{ cm}$  (b) $1560\\text{ cm}^3$", figure="fig_ex31_24.png")
cb.add(K, N, 25, 120, "Ex 3.1 Q25", "short_answer",
       "In the figure, a right pyramid with a square base is put inside a tank. The dimensions of the tank are $20\\text{ cm}$ by $18\\text{ cm}$ by $10\\text{ cm}$. When the tank is fully filled with water, the water level is at $AB$.\n(a) Find the height of the pyramid.\n(b) A student claims that when the pyramid is taken out of the tank, the water level is less than $8\\text{ cm}$. Do you agree? Explain your answer.",
       "(a) $16\\text{ cm}$  (b) no", figure="fig_ex31_25.png")
cb.add(K, N, 26, 120, "Ex 3.1 Q26", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a rectangular base.\n(a) Find the areas of $\\triangle VAB$ and $\\triangle VBC$.\n(b) Find the total surface area of the pyramid.",
       "(a) area of $\\triangle VAB = 2028\\text{ cm}^2$, area of $\\triangle VBC = 1500\\text{ cm}^2$  (b) $10\\,956\\text{ cm}^2$", figure="fig_ex31_26.png")
cb.add(K, N, 27, 120, "Ex 3.1 Q27", "short_answer",
       "In the figure, $VABCD$ is an inverted right pyramid with a rectangular base.\n(a) Find the volume of the pyramid.\n(b) Find the total surface area of the pyramid.\n(Give the answers correct to 3 significant figures if necessary.)",
       "(a) $6560\\text{ cm}^3$  (b) $2490\\text{ cm}^2$", figure="fig_ex31_27.png")
cb.add(K, N, 28, 120, "Ex 3.1 Q28", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a square base.\n(a) Find the volume of the pyramid.\n(b) Find the total surface area of the pyramid.\n(Give the answers correct to 3 significant figures if necessary.)",
       "(a) $242\\text{ cm}^3$  (b) $246\\text{ cm}^2$", figure="fig_ex31_28.png")
cb.add(K, N, 29, 120, "Ex 3.1 Q29", "short_answer",
       "$VABCD$ is a right pyramid with a square base $ABCD$. $AB = 18\\text{ cm}$ and $VC = 41\\text{ cm}$. Find the total surface area of the pyramid.",
       "$1764\\text{ cm}^2$")
cb.add(K, N, 30, 121, "Ex 3.1 Q30", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the right pyramid $VABCD$. The bases of $ABCDEFGH$ are squares. $PQ = 6\\text{ cm}$, $BC = 15\\text{ cm}$ and $GH = 9\\text{ cm}$. Let $R$ and $S$ be the mid-points of $AB$ and $FG$ respectively.\n(a) Find $VP$.\n(b) Find the volume of the frustum.\n(c) If the cost of painting all surfaces of the frustum is $\\$0.02/\\text{cm}^2$, find the cost of painting the frustum, correct to the nearest $\\$0.01$.",
       "(a) $9\\text{ cm}$  (b) $882\\text{ cm}^3$  (c) $\\$12.56$", figure="fig_ex31_30.png")
cb.add(K, N, 31, 121, "Ex 3.1 Q31", "short_answer",
       "A large solid metal right pyramid is melted and recast into three identical small solid right pyramids. It is given that the bases of all pyramids are squares, the height and the side length of the base of the large pyramid are $20\\text{ cm}$ and $24\\text{ cm}$ respectively, and the height of the small pyramid is $15\\text{ cm}$.\n(a) Find the side length of the base of the small pyramid.\n(b) Find the change in the total surface area, correct to 3 significant figures.",
       "(a) $16\\text{ cm}$  (b) $+671\\text{ cm}^2$")
cb.add(K, N, 32, 121, "Ex 3.1 Q32", "short_answer",
       "In the figure, $\\triangle ABC$ is an equilateral triangle of side $8\\text{ cm}$. Denote the centroid of $\\triangle ABC$ by $O$. Let $M$ be the mid-point of $BC$.\n(a) Using the fact that $OB$ bisects $\\angle ABC$, find $OB$.\n(b) In the figure, $VABC$ is a regular tetrahedron of side $8\\text{ cm}$.\n(i) Using the result of (a), find $OV$.\n(ii) Hence, or otherwise, find the volume of $VABC$.\n(Give the answers correct to 3 significant figures if necessary.)",
       "(a) $4.62\\text{ cm}$  (b) (i) $6.53\\text{ cm}$ (ii) $60.3\\text{ cm}^3$", figure="fig_ex31_32.png")
cb.add(K, N, 33, 121, "Ex 3.1 Q33", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the right pyramid $VABCD$. The bases of $ABCDEFGH$ are squares.\n(a) Express the height of $VEFGH$ in terms of $a$, $b$ and $h$.\n(b) Prove that $x^3 - y^3 \\equiv (x - y)(x^2 + xy + y^2)$.\n(c) Using the results of (a) and (b), prove that the volume of the frustum is $\\frac{h}{3}(a^2 + ab + b^2)\\text{ cm}^3$.",
       "(a) $\\frac{ah}{b - a}\\text{ cm}$  (b) (proof)  (c) (proof)", figure="fig_ex31_33.png")

# ==================== 03.19 Exercise 3.2 (1 - 44) ====================
N = "03.19 Exercise 3.2"
K = "ex3_2"
cb.add(K, N, 1, 131, "Ex 3.2 Q1", "short_answer",
       "In the figure, the base area and the height of a circular cone are $25\\pi\\text{ cm}^2$ and $6\\text{ cm}$ respectively. Is the volume of the circular cone $50\\pi\\text{ cm}^3$ or $150\\pi\\text{ cm}^3$?",
       "$50\\pi\\text{ cm}^3$", figure="fig_ex32_1.png")
cb.add(K, N, 2, 131, "Ex 3.2 Q2", "short_answer",
       "In the figure, the base area and the curved surface area of a right circular cone are $16\\pi\\text{ cm}^2$ and $20\\pi\\text{ cm}^2$ respectively. Find the total surface area of the right circular cone.",
       "$36\\pi\\text{ cm}^2$", figure="fig_ex32_2.png")
cb.add(K, N, 3, 131, "Ex 3.2 Q3", "short_answer",
       "Find the volume of the right circular cone shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$120\\pi\\text{ cm}^3$", figure="fig_ex32_3.png")
cb.add(K, N, 4, 131, "Ex 3.2 Q4", "short_answer",
       "Find the volume of the right circular cone shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$54\\pi\\text{ cm}^3$", figure="fig_ex32_4.png")
cb.add(K, N, 5, 131, "Ex 3.2 Q5", "short_answer",
       "Find the volume of a right circular cone with base radius $7\\text{ cm}$ and height $15\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$245\\pi\\text{ cm}^3$")
cb.add(K, N, 6, 131, "Ex 3.2 Q6", "short_answer",
       "The base diameter and the height of a right conical paper cup are $70\\text{ mm}$ and $92\\text{ mm}$ respectively. Find the capacity of the paper cup in $\\text{cm}^3$, correct to 3 significant figures.",
       "$118\\text{ cm}^3$", figure="fig_ex32_6.png")
cb.add(K, N, 7, 131, "Ex 3.2 Q7", "short_answer",
       "In the figure, the height and the slant height of a right circular cone are $12\\text{ cm}$ and $15\\text{ cm}$ respectively.\n(a) Find the base radius of the circular cone.\n(b) Find the volume of the circular cone. (Leave the answer in terms of $\\pi$.)",
       "(a) $9\\text{ cm}$  (b) $324\\pi\\text{ cm}^3$", figure="fig_ex32_7.png")
cb.add(K, N, 8, 132, "Ex 3.2 Q8", "short_answer",
       "The base radius and the slant height of a right circular cone are $6\\text{ cm}$ and $11\\text{ cm}$ respectively.\n(a) Find the height of the circular cone.\n(b) Find the volume of the circular cone.\n(Give the answers correct to 3 significant figures.)",
       "(a) $9.22\\text{ cm}$  (b) $348\\text{ cm}^3$")
cb.add(K, N, 9, 132, "Ex 3.2 Q9", "short_answer",
       "The base radius and the volume of a right circular cone are $8\\text{ cm}$ and $384\\pi\\text{ cm}^3$ respectively. Find the height of the circular cone.",
       "$18\\text{ cm}$")
cb.add(K, N, 10, 132, "Ex 3.2 Q10", "short_answer",
       "In the figure, the base diameter and the volume of a right circular cone are $7.2\\text{ cm}$ and $133\\text{ cm}^3$ respectively.\n(a) Find the height of the circular cone.\n(b) Find the slant height of the circular cone.\n(Give the answers correct to the nearest $0.01\\text{ cm}$.)",
       "(a) $9.80\\text{ cm}$  (b) $10.44\\text{ cm}$", figure="fig_ex32_10.png")
cb.add(K, N, 11, 132, "Ex 3.2 Q11", "short_answer",
       "The height and the volume of a right circular cone are $11\\text{ cm}$ and $260\\text{ cm}^3$ respectively. Find the base radius of the circular cone, correct to 3 significant figures.",
       "$4.75\\text{ cm}$")
cb.add(K, N, 12, 132, "Ex 3.2 Q12", "short_answer",
       "In the figure, the height and the volume of a right circular cone are $19\\text{ cm}$ and $602\\text{ cm}^3$ respectively.\n(a) Find the base diameter of the circular cone.\n(b) Find the slant height of the circular cone.\n(Give the answers correct to the nearest $0.01\\text{ cm}$.)",
       "(a) $11.00\\text{ cm}$  (b) $19.78\\text{ cm}$", figure="fig_ex32_12.png")
cb.add(K, N, 13, 132, "Ex 3.2 Q13", "short_answer",
       "Find the volume of the frustum of a right circular cone shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$2352\\pi\\text{ cm}^3$", figure="fig_ex32_13.png")
cb.add(K, N, 14, 132, "Ex 3.2 Q14", "short_answer",
       "Find the volume of the frustum of a right circular cone shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$222\\pi\\text{ cm}^3$", figure="fig_ex32_14.png")
cb.add(K, N, 15, 132, "Ex 3.2 Q15", "short_answer",
       "Find the curved surface area of a right circular cone with base radius $3\\text{ cm}$ and slant height $7\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$21\\pi\\text{ cm}^2$")
cb.add(K, N, 16, 132, "Ex 3.2 Q16", "short_answer",
       "The figure shows a right circular cone with base diameter $9\\text{ cm}$ and slant height $13\\text{ cm}$. Find the curved surface area of the circular cone, correct to 3 significant figures.",
       "$184\\text{ cm}^2$", figure="fig_ex32_16.png")
cb.add(K, N, 17, 133, "Ex 3.2 Q17", "short_answer",
       "Find the total surface area of a right circular cone with base radius $8\\text{ cm}$ and slant height $18\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$208\\pi\\text{ cm}^2$")
cb.add(K, N, 18, 133, "Ex 3.2 Q18", "short_answer",
       "The figure shows a right circular cone with base diameter $11\\text{ cm}$ and slant height $14\\text{ cm}$. Find the total surface area of the circular cone, correct to 3 significant figures.",
       "$337\\text{ cm}^2$", figure="fig_ex32_18.png")
cb.add(K, N, 19, 133, "Ex 3.2 Q19", "short_answer",
       "Find the total surface area of the right circular cone shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$324\\pi\\text{ cm}^2$", figure="fig_ex32_19.png")
cb.add(K, N, 20, 133, "Ex 3.2 Q20", "short_answer",
       "Find the total surface area of the right circular cone shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$1050\\pi\\text{ cm}^2$", figure="fig_ex32_20.png")
cb.add(K, N, 21, 133, "Ex 3.2 Q21", "short_answer",
       "The slant height and the curved surface area of a right circular cone are $11\\text{ cm}$ and $88\\pi\\text{ cm}^2$ respectively.\n(a) Find the base radius of the circular cone.\n(b) Find the height of the circular cone, correct to 3 significant figures.",
       "(a) $8\\text{ cm}$  (b) $7.55\\text{ cm}$")
cb.add(K, N, 22, 133, "Ex 3.2 Q22", "short_answer",
       "The base radius and the total surface area of a right circular cone are $5\\text{ cm}$ and $60\\pi\\text{ cm}^2$ respectively.\n(a) Find the slant height of the circular cone.\n(b) Find the height of the circular cone, correct to 3 significant figures.",
       "(a) $7\\text{ cm}$  (b) $4.90\\text{ cm}$")
cb.add(K, N, 23, 133, "Ex 3.2 Q23", "short_answer",
       "A solid metal cube of side $8\\text{ cm}$ is melted and recast into a solid right circular cone of height $8\\text{ cm}$ as shown in the figure.\n(a) Find the base radius of the circular cone.\n(b) Find the slant height of the circular cone.\n(Give the answers correct to 3 significant figures.)",
       "(a) $7.82\\text{ cm}$  (b) $11.2\\text{ cm}$", figure="fig_ex32_23.png")
cb.add(K, N, 24, 133, "Ex 3.2 Q24", "short_answer",
       "A solid metal right circular cone $P$ of base radius $8\\text{ cm}$ and height $4.5\\text{ cm}$ is melted and recast into another solid right circular cone $Q$ of base radius $6\\text{ cm}$ as shown in the figure.\n(a) Find the height of the circular cone $Q$.\n(b) Find the total surface area of the circular cone $Q$. (Leave the answer in terms of $\\pi$.)",
       "(a) $8\\text{ cm}$  (b) $96\\pi\\text{ cm}^2$", figure="fig_ex32_24.png")
cb.add(K, N, 25, 134, "Ex 3.2 Q25", "short_answer",
       "Find the volume and the total surface area of the right circular cone shown in the figure. (Give the answers correct to 3 significant figures.)",
       "volume $= 3240\\text{ cm}^3$, total surface area $= 1250\\text{ cm}^2$", figure="fig_ex32_25.png")
cb.add(K, N, 26, 134, "Ex 3.2 Q26", "short_answer",
       "Find the volume and the total surface area of the right circular cone shown in the figure. (Give the answers correct to 3 significant figures.)",
       "volume $= 2420\\text{ cm}^3$, total surface area $= 1310\\text{ cm}^2$", figure="fig_ex32_26.png")
cb.add(K, N, 27, 134, "Ex 3.2 Q27", "short_answer",
       "A solid metal right circular cone $P$ of base radius $6\\text{ cm}$ and height $8\\text{ cm}$ is melted and recast into another solid right circular cone $Q$ of base radius $8\\text{ cm}$.\n(a) Find the height of $Q$.\n(b) Find the slant height of $Q$.\n(Give the answers correct to 3 significant figures if necessary.)",
       "(a) $4.5\\text{ cm}$  (b) $9.18\\text{ cm}$")
cb.add(K, N, 28, 134, "Ex 3.2 Q28", "short_answer",
       "A solid metal cube of side $8\\text{ cm}$ is melted and recast into a solid right circular cone. The base radius and the height of the circular cone are in the ratio $3 : 2$. Find the base radius of the circular cone, correct to 3 significant figures.",
       "$9.02\\text{ cm}$")
cb.add(K, N, 29, 134, "Ex 3.2 Q29", "short_answer",
       "The figure shows a frustum of a right circular cone. The base radius of the circular cone is $12\\text{ cm}$. The heights of the circular cone and the frustum are $24\\text{ cm}$ and $6\\text{ cm}$ respectively.\n(a) Find the upper base radius $AB$ of the frustum.\n(b) Find the volume of the frustum. (Leave the answer in terms of $\\pi$.)",
       "(a) $9\\text{ cm}$  (b) $666\\pi\\text{ cm}^3$", figure="fig_ex32_29.png")
cb.add(K, N, 30, 134, "Ex 3.2 Q30", "short_answer",
       "The figure shows a frustum of an inverted right circular cone. The radii of the two bases are $16\\text{ cm}$ and $6\\text{ cm}$ respectively. $VA = 9\\text{ cm}$.\n(a) Find the height $AC$ of the frustum.\n(b) Find the volume of the frustum. (Leave the answer in terms of $\\pi$.)",
       "(a) $15\\text{ cm}$  (b) $1940\\pi\\text{ cm}^3$", figure="fig_ex32_30.png")
cb.add(K, N, 31, 134, "Ex 3.2 Q31", "short_answer",
       "The figure shows a frustum of an inverted right circular cone. The height of the frustum is $4\\text{ cm}$. The height of the original circular cone is $18\\text{ cm}$. $AB = 7\\text{ cm}$. Find the volume of the frustum. (Leave the answer in terms of $\\pi$.)",
       "$259\\pi\\text{ cm}^3$", figure="fig_ex32_31.png")
cb.add(K, N, 32, 135, "Ex 3.2 Q32", "short_answer",
       "The figure shows a frustum of a right circular cone. The radii of the two bases are $6\\text{ cm}$ and $9\\text{ cm}$. The height of the frustum is $8\\text{ cm}$. Find the volume of the frustum. (Leave the answer in terms of $\\pi$.)",
       "$456\\pi\\text{ cm}^3$", figure="fig_ex32_32.png")
cb.add(K, N, 33, 135, "Ex 3.2 Q33", "short_answer",
       "In the figure, the slant height and the curved surface area of a right circular cone are $14\\text{ cm}$ and $84\\pi\\text{ cm}^2$ respectively.\n(a) Find the base radius of the circular cone.\n(b) Find the volume of the circular cone. (Give the answer correct to the nearest $0.1\\text{ cm}^3$.)",
       "(a) $6\\text{ cm}$  (b) $476.9\\text{ cm}^3$", figure="fig_ex32_33.png")
cb.add(K, N, 34, 135, "Ex 3.2 Q34", "short_answer",
       "In the figure, the base radius and the total surface area of a right circular cone are $10\\text{ cm}$ and $1062\\text{ cm}^2$ respectively.\n(a) Find the slant height of the circular cone.\n(b) Find the volume of the circular cone.\n(Give the answers correct to 3 significant figures.)",
       "(a) $23.8\\text{ cm}$  (b) $2260\\text{ cm}^3$", figure="fig_ex32_34.png")
cb.add(K, N, 35, 135, "Ex 3.2 Q35", "short_answer",
       "The base radius and the volume of a right circular cone are $12\\text{ cm}$ and $1680\\pi\\text{ cm}^3$ respectively. Find the curved surface area of the circular cone. (Leave the answer in terms of $\\pi$.)",
       "$444\\pi\\text{ cm}^2$")
cb.add(K, N, 36, 135, "Ex 3.2 Q36", "short_answer",
       "The height and the volume of a right circular cone are $9\\text{ cm}$ and $150.8\\text{ cm}^3$ respectively. Find the total surface area of the circular cone. (Give the answer correct to 3 significant figures.)",
       "$174\\text{ cm}^2$")
cb.add(K, N, 37, 135, "Ex 3.2 Q37", "short_answer",
       "Peter cuts a right circular cone along a slant height and unfolds it to become a sector of a circle as shown in the figure. The base radius and the capacity of the circular cone are $5\\text{ cm}$ and $75\\pi\\text{ cm}^3$ respectively.\n(a) Find the height of the circular cone.\n(b) Find the angle of the sector $\\theta$, correct to the nearest $0.1^\\circ$.",
       "(a) $9\\text{ cm}$  (b) $174.9^\\circ$", figure="fig_ex32_37.png")
cb.add(K, N, 38, 135, "Ex 3.2 Q38", "short_answer",
       "Sandy folds a sector of a circle to become the curved surface of a right circular cone. The height and the capacity of the circular cone are $7\\text{ cm}$ and $57.5\\text{ cm}^3$ respectively.\n(a) Find the base radius of the circular cone.\n(b) Find the angle of the sector.\n(Give the answers correct to 3 significant figures.)",
       "(a) $2.80\\text{ cm}$  (b) $134^\\circ$")
cb.add(K, N, 39, 136, "Ex 3.2 Q39", "short_answer",
       "The angle and the radius of a sector are $213^\\circ$ and $11\\text{ cm}$ respectively. Jason folds the sector to become the curved surface of a right circular cone. He claims that the capacity of the circular cone is more than $400\\text{ cm}^3$. Do you agree? Explain your answer.",
       "no")
cb.add(K, N, 40, 136, "Ex 3.2 Q40", "short_answer",
       "Ann cuts a right circular cone of base radius $r$ along a slant height and unfolds it to become a sector of a circle. Suppose that the sector is a semicircle. Express the total surface area of the circular cone in terms of $\\pi$ and $r$.",
       "$3\\pi r^2$")
cb.add(K, N, 41, 136, "Ex 3.2 Q41", "short_answer",
       "Refer to the figure. Anna has a right conical paper cup of base radius $4\\text{ cm}$ and slant height $8.5\\text{ cm}$, and an empty right cylindrical tank of base radius $15\\text{ cm}$ and height $18\\text{ cm}$.\n(a) Find the capacity of the paper cup, correct to 3 significant figures.\n(b) If Anna pours $60$ cups of water into the tank without overflowing, find the height of the water level, correct to 3 significant figures.\n(c) If Anna pours $100$ cups of water into the tank, will the water overflow? Explain your answer.",
       "(a) $126\\text{ cm}^3$  (b) $10.7\\text{ cm}$  (c) no", figure="fig_ex32_41.png")
cb.add(K, N, 42, 136, "Ex 3.2 Q42", "short_answer",
       "Refer to the figure. Thomas has a right conical paper cup and a tank in the shape of a frustum. The base radius and the slant height of the paper cup are $4.8\\text{ cm}$ and $14.8\\text{ cm}$ respectively. The radii of the two bases of the tank are $4\\text{ cm}$ and $20\\text{ cm}$, while the height of the tank is $12\\text{ cm}$.\n(a) Find the capacity of the paper cup, correct to 3 significant figures.\n(b) Find the maximum number of cups of water that can be poured into the tank without overflowing.",
       "(a) $338\\text{ cm}^3$  (b) $18$", figure="fig_ex32_42.png")
cb.add(K, N, 43, 136, "Ex 3.2 Q43", "short_answer",
       "The volume of a right circular cone is $125\\pi\\text{ cm}^3$. The base radius and the height of the circular cone are in the ratio $1 : 3$.\n(a) Find the base radius of the circular cone.\n(b) Find the total surface area of the circular cone, correct to 3 significant figures.",
       "(a) $5\\text{ cm}$  (b) $327\\text{ cm}^2$")
cb.add(K, N, 44, 136, "Ex 3.2 Q44", "short_answer",
       "A right circular cylindrical container of base radius $4\\text{ cm}$ contains some water. The height of the water level is $7.5\\text{ cm}$. All the water is then poured into an inverted right circular conical container without overflowing, and the height of the water level is $12\\text{ cm}$. Find the change in the total area of the wet surfaces, correct to 3 significant figures.",
       "$-32.3\\text{ cm}^2$")

# ==================== 03.20 Exercise 3.3 (1 - 28) ====================
N = "03.20 Exercise 3.3"
K = "ex3_3"
cb.add(K, N, 1, 142, "Ex 3.3 Q1", "short_answer",
       "Find the volume of the sphere shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$2304\\pi\\text{ cm}^3$", figure="fig_ex33_1.png")
cb.add(K, N, 2, 142, "Ex 3.3 Q2", "short_answer",
       "Find the volume of the sphere shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$972\\pi\\text{ cm}^3$", figure="fig_ex33_2.png")
cb.add(K, N, 3, 142, "Ex 3.3 Q3", "short_answer",
       "Find the volume of the solid shown in the figure. (Give the answer correct to 3 significant figures.)",
       "$1470\\text{ cm}^3$", figure="fig_ex33_3.png")
cb.add(K, N, 4, 142, "Ex 3.3 Q4", "short_answer",
       "Find the volume of the solid shown in the figure. (Give the answer correct to 3 significant figures.)",
       "$96.3\\text{ cm}^3$", figure="fig_ex33_4.png")
cb.add(K, N, 5, 142, "Ex 3.3 Q5", "short_answer",
       "The volume of a sphere is $1543.5\\pi\\text{ cm}^3$. Find the radius of the sphere.",
       "$10.5\\text{ cm}$")
cb.add(K, N, 6, 142, "Ex 3.3 Q6", "short_answer",
       "The volume of a hemisphere is $528.7\\text{ cm}^3$. Find the radius of the hemisphere, correct to 3 significant figures.",
       "$6.32\\text{ cm}$")
cb.add(K, N, 7, 142, "Ex 3.3 Q7", "short_answer",
       "The figure shows a dark chocolate ball of radius $1.5\\text{ cm}$ is coated with a layer of white chocolate. The thickness of the layer of white chocolate is $0.3\\text{ cm}$. Find the volume of white chocolate, correct to 3 significant figures.",
       "$10.3\\text{ cm}^3$", figure="fig_ex33_7.png")
cb.add(K, N, 8, 142, "Ex 3.3 Q8", "short_answer",
       "In the figure, a sphere of radius $8\\text{ cm}$ just fits in a right cylindrical vessel of height $16\\text{ cm}$. Find the volume of the empty space in the vessel, correct to 3 significant figures.",
       "$1070\\text{ cm}^3$", figure="fig_ex33_8.png")
cb.add(K, N, 9, 142, "Ex 3.3 Q9", "short_answer",
       "Find the surface area of the sphere shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$144\\pi\\text{ cm}^2$", figure="fig_ex33_9.png")
cb.add(K, N, 10, 142, "Ex 3.3 Q10", "short_answer",
       "Find the surface area of the sphere shown in the figure. (Leave the answer in terms of $\\pi$.)",
       "$121\\pi\\text{ cm}^2$", figure="fig_ex33_10.png")
cb.add(K, N, 11, 143, "Ex 3.3 Q11", "short_answer",
       "In the figure, the radius of a hemisphere is $8\\text{ cm}$.\n(a) Find the curved surface area of the hemisphere.\n(b) Find the total surface area of the hemisphere.\n(Leave the answers in terms of $\\pi$.)",
       "(a) $128\\pi\\text{ cm}^2$  (b) $192\\pi\\text{ cm}^2$", figure="fig_ex33_11.png")
cb.add(K, N, 12, 143, "Ex 3.3 Q12", "short_answer",
       "In the figure, the area of the flat surface of a hemisphere is $81\\pi\\text{ cm}^2$. Find the total surface area of the hemisphere. (Leave the answer in terms of $\\pi$.)",
       "$243\\pi\\text{ cm}^2$", figure="fig_ex33_12.png")
cb.add(K, N, 13, 143, "Ex 3.3 Q13", "short_answer",
       "The surface area of a sphere is $729\\pi\\text{ cm}^2$.\n(a) Find the radius of the sphere.\n(b) Find the volume of the sphere in terms of $\\pi$.",
       "(a) $13.5\\text{ cm}$  (b) $3280.5\\pi\\text{ cm}^3$")
cb.add(K, N, 14, 143, "Ex 3.3 Q14", "short_answer",
       "The total surface area of a hemisphere is $633.7\\text{ cm}^2$.\n(a) Find the radius of the hemisphere.\n(b) Find the volume of the hemisphere.\n(Give the answers correct to 3 significant figures.)",
       "(a) $8.20\\text{ cm}$  (b) $1150\\text{ cm}^3$")
cb.add(K, N, 15, 143, "Ex 3.3 Q15", "short_answer",
       "In the figure, the solid consists of a hemisphere and a right circular cone.\n(a) Find the total surface area of the solid in terms of $\\pi$.\n(b) The cost of painting all surfaces of the solid is $\\$0.02/\\text{cm}^2$. Find the cost of painting the solid, correct to 3 significant figures.",
       "(a) $297\\pi\\text{ cm}^2$  (b) $\\$18.7$", figure="fig_ex33_15.png")
cb.add(K, N, 16, 143, "Ex 3.3 Q16", "short_answer",
       "In the figure, the volumes of the sphere and the cube are the same.\n(a) Find the radius of the sphere, correct to 3 significant figures.\n(b) A student claims that the total surface area of the cube is larger than the surface area of the sphere. Do you agree? Explain your answer.",
       "(a) $4.34\\text{ cm}$  (b) yes", figure="fig_ex33_16.png")
cb.add(K, N, 17, 143, "Ex 3.3 Q17", "short_answer",
       "Find the volume and the total surface area of the solid shown in the figure. (Give the answers correct to 3 significant figures.)",
       "volume $= 662\\text{ cm}^3$, total surface area $= 517\\text{ cm}^2$", figure="fig_ex33_17.png")
cb.add(K, N, 18, 143, "Ex 3.3 Q18", "short_answer",
       "Find the volume and the total surface area of the solid shown in the figure. (Give the answers correct to 3 significant figures.)",
       "volume $= 186\\text{ cm}^3$, total surface area $= 182\\text{ cm}^2$", figure="fig_ex33_18.png")
cb.add(K, N, 19, 144, "Ex 3.3 Q19", "short_answer",
       "A solid metal sphere of radius $12\\text{ cm}$ is melted and recast into $n$ identical solid right circular cones of base radius $3\\text{ cm}$ and height $8\\text{ cm}$. Find the value of $n$.",
       "$96$")
cb.add(K, N, 20, 144, "Ex 3.3 Q20", "short_answer",
       "In the figure, $4$ identical spheres are put into a cylindrical vessel and totally immersed in the water. Suppose that the radius of each sphere is $3\\text{ cm}$ and the base radius of the vessel is $8\\text{ cm}$. Find the decrease in the water level when these spheres are taken out.",
       "$2.25\\text{ cm}$", figure="fig_ex33_20.png")
cb.add(K, N, 21, 144, "Ex 3.3 Q21", "short_answer",
       "In the figure, the dimensions of the base of the cuboid container are $16\\text{ cm}$ by $12\\text{ cm}$. $3$ identical spheres of radius $5\\text{ cm}$ are put into the container and totally immersed in the water.\n(a) Find the rise in the water level.\n(b) Find the change in the total area of the wet surfaces of the container.\n(Give the answers correct to 3 significant figures.)",
       "(a) $8.18\\text{ cm}$  (b) $+458\\text{ cm}^2$", figure="fig_ex33_21.png")
cb.add(K, N, 22, 144, "Ex 3.3 Q22", "short_answer",
       "In the figure, the base radius and the slant height of the conical ice-cream cone are $4\\text{ cm}$ and $14\\text{ cm}$ respectively.\n(a) Find the capacity of the ice-cream cone.\n(b) An ice-cream sphere is put on the ice-cream cone. It does not overflow after completely melting into a liquid form. Find the maximum radius of the ice-cream sphere. (Assume the volume of ice-cream does not change on melting.)\n(Give the answers correct to 3 significant figures.)",
       "(a) $225\\text{ cm}^3$  (b) $3.77\\text{ cm}$", figure="fig_ex33_22.png")
cb.add(K, N, 23, 144, "Ex 3.3 Q23", "short_answer",
       "$P$ and $Q$ are two spheres. The ratio of the volume of $P$ to the volume of $Q$ is $1 : 2$. By what percentage is the radius of $Q$ longer than the radius of $P$? (Give the answer correct to 3 significant figures.)",
       "$26.0\\%$")
cb.add(K, N, 24, 145, "Ex 3.3 Q24", "short_answer",
       "The figure shows a hemispherical wooden bowl. Its thickness is $4\\text{ cm}$.\n(a) Find the volume of the bowl in terms of $\\pi$.\n(b) It is given that each $\\text{cm}^3$ of wood weighs $0.9\\text{ g}$. Find the weight of the bowl, correct to the nearest $\\text{g}$.",
       "(a) $522\\frac{2}{3}\\pi\\text{ cm}^3$  (b) $1478\\text{ g}$", figure="fig_ex33_24.png")
cb.add(K, N, 25, 145, "Ex 3.3 Q25", "short_answer",
       "In the figure, the solid consists of a hemisphere and a cube.\n(a) Find the total surface area of the solid.\n(b) If the cost of painting the solid is $\\$4.8/\\text{m}^2$, find the total cost of painting $20$ identical solids.\n(Give the answers correct to 3 significant figures.)",
       "(a) $821\\text{ cm}^2$  (b) $\\$7.88$", figure="fig_ex33_25.png")
cb.add(K, N, 26, 145, "Ex 3.3 Q26", "short_answer",
       "In the figure, the solid consists of a right circular cone, a right circular cylinder and a hemisphere.\n(a) Find the total surface area of the solid in terms of $\\pi$.\n(b) The cost of painting the solid is $\\$6.5/\\text{m}^2$. A student claims that the total cost of painting $4$ identical solids is less than $\\$20$. Do you agree? Explain your answer.",
       "(a) $1660\\pi\\text{ cm}^2$  (b) yes", figure="fig_ex33_26.png")
cb.add(K, N, 27, 145, "Ex 3.3 Q27", "short_answer",
       "Three solid metal spheres with radii $6\\text{ cm}$, $8\\text{ cm}$ and $10\\text{ cm}$ are melted and recast into a larger solid sphere.\n(a) Find the radius of the larger sphere.\n(b) Find the percentage change in the total surface area.",
       "(a) $12\\text{ cm}$  (b) $-28\\%$")
cb.add(K, N, 28, 145, "Ex 3.3 Q28", "short_answer",
       "$S$, $T$ and $U$ are a hemisphere, a right circular cone and a right circular cylinder respectively. The radius of $S$ is $r$. The base radii of $T$ and $U$ are both $r$. If the volumes of $S$, $T$ and $U$ are equal, arrange the total surface areas $A_S$, $A_T$ and $A_U$ of $S$, $T$ and $U$ in descending order using the symbol '$>$'.",
       "$A_T > A_U > A_S$")

# ==================== 03.21 Exercise 3.4 (1 - 34) ====================
N = "03.21 Exercise 3.4"
K = "ex3_4"
cb.add(K, N, 1, 153, "Ex 3.4 Q1", "short_answer",
       "Find the unknown $A$ in the pair of similar plane figures shown in the figure.",
       "$96$", figure="fig_ex34_1.png")
cb.add(K, N, 2, 153, "Ex 3.4 Q2", "short_answer",
       "Find the unknown $x$ in the pair of similar plane figures shown in the figure.",
       "$99$", figure="fig_ex34_2.png")
cb.add(K, N, 3, 153, "Ex 3.4 Q3", "short_answer",
       "Find the unknown $k$ in the pair of similar plane figures shown in the figure. ($ABCD \\sim GHEF$)",
       "$20$", figure="fig_ex34_3.png")
cb.add(K, N, 4, 153, "Ex 3.4 Q4", "short_answer",
       "Find the unknown $r$ in the pair of similar plane figures shown in the figure. ($JKLMN \\sim PQRST$)",
       "$8$", figure="fig_ex34_4.png")
cb.add(K, N, 5, 153, "Ex 3.4 Q5", "short_answer",
       "In the figure, $AED$ and $CGD$ are straight lines. $ABCD$ and $EFGD$ are two similar parallelograms. The area of $EFGD$ is $36\\text{ cm}^2$.\n(a) Find the area of $ABCD$.\n(b) Find the area of the shaded region.",
       "(a) $225\\text{ cm}^2$  (b) $189\\text{ cm}^2$", figure="fig_ex34_5.png")
cb.add(K, N, 6, 153, "Ex 3.4 Q6", "short_answer",
       "In the figure, $Q$ and $T$ are points lying on $PR$ and $PS$ respectively such that $QT // RS$. The areas of $\\triangle PQT$ and $QRST$ are $108\\text{ cm}^2$ and $192\\text{ cm}^2$ respectively.\n(a) Find the area of $\\triangle PRS$.\n(b) Find $QT$.",
       "(a) $300\\text{ cm}^2$  (b) $18\\text{ cm}$", figure="fig_ex34_6.png")
cb.add(K, N, 7, 153, "Ex 3.4 Q7", "short_answer",
       "The scale of a map is $1\\text{ cm} : 80\\text{ m}$. The area of a park on the map is $12\\text{ cm}^2$. Find the actual area of the park in $\\text{m}^2$.",
       "$76\\,800\\text{ m}^2$")
cb.add(K, N, 8, 154, "Ex 3.4 Q8", "short_answer",
       "The diagonal of the screen of television $X$ is $90\\text{ cm}$ long. Suppose that the screens of televisions $X$ and $Y$ are similar plane figures. If the areas of the screens of $X$ and $Y$ are $4860\\text{ cm}^2$ and $2535\\text{ cm}^2$ respectively, find the length of the diagonal of the screen of $Y$.",
       "$65\\text{ cm}$")
cb.add(K, N, 9, 154, "Ex 3.4 Q9", "short_answer",
       "In the figure, $X$ and $Y$ are two similar solids. Find the following ratios:\n(a) The total surface area of $X$ : the total surface area of $Y$\n(b) The volume of $X$ : the volume of $Y$",
       "(a) $16 : 25$  (b) $64 : 125$", figure="fig_ex34_9.png")
cb.add(K, N, 10, 154, "Ex 3.4 Q10", "short_answer",
       "In the figure, $A$ and $B$ are two similar circular cones. Find the following ratios:\n(a) The base radius of $A$ : the base radius of $B$\n(b) The volume of $A$ : the volume of $B$",
       "(a) $2 : 3$  (b) $8 : 27$", figure="fig_ex34_10.png")
cb.add(K, N, 11, 154, "Ex 3.4 Q11", "short_answer",
       "Find the unknown $V$ in the pair of similar solids shown in the figure.",
       "$216$", figure="fig_ex34_11.png")
cb.add(K, N, 12, 154, "Ex 3.4 Q12", "short_answer",
       "Find the unknowns $A$ and $y$ in the pair of similar solids shown in the figure.",
       "$A = 8, y = 120$", figure="fig_ex34_12.png")
cb.add(K, N, 13, 154, "Ex 3.4 Q13", "short_answer",
       "Find the unknown $k$ in the pair of similar solids shown in the figure.",
       "$14$", figure="fig_ex34_13.png")
cb.add(K, N, 14, 154, "Ex 3.4 Q14", "short_answer",
       "Find the unknowns $S$ and $b$ in the pair of similar solids shown in the figure.",
       "$S = 24, b = 12$", figure="fig_ex34_14.png")
cb.add(K, N, 15, 154, "Ex 3.4 Q15", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the pyramid $VABCD$. The volume of $VEFGH$ is $32\\text{ cm}^3$.\n(a) Find the volume of $VABCD$.\n(b) Find the volume of $ABCDEFGH$.",
       "(a) $500\\text{ cm}^3$  (b) $468\\text{ cm}^3$", figure="fig_ex34_15.png")
cb.add(K, N, 16, 154, "Ex 3.4 Q16", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the square pyramid $VABCD$. The volume of $VEFGH$ is $32\\text{ cm}^3$.\n(a) Find the volume of $VABCD$.\n(b) Find the height of $ABCDEFGH$.",
       "(a) $864\\text{ cm}^3$  (b) $12\\text{ cm}$", figure="fig_ex34_16.png")
cb.add(K, N, 17, 155, "Ex 3.4 Q17", "short_answer",
       "The figure shows a frustum of a pyramid. The area of the upper base of the frustum is $20\\text{ cm}^2$.\n(a) Find the area of the lower base of the frustum.\n(b) Find the volume of the frustum.",
       "(a) $80\\text{ cm}^2$  (b) $420\\text{ cm}^3$", figure="fig_ex34_17.png")
cb.add(K, N, 18, 155, "Ex 3.4 Q18", "short_answer",
       "The height of the model of a building and the height of the building are in the ratio $1\\text{ cm} : 20\\text{ m}$. The volume occupied by the model is $6\\text{ cm}^3$. Find the actual volume occupied by the building in $\\text{m}^3$.",
       "$48\\,000\\text{ m}^3$")
cb.add(K, N, 19, 155, "Ex 3.4 Q19", "short_answer",
       "In the figure, the base radius and the height of the inverted circular conical vessel are $6\\text{ cm}$ and $14\\text{ cm}$ respectively. $475\\text{ cm}^3$ of water is poured into the vessel without overflowing.\n(a) Find the height of the water level, correct to the nearest $0.1\\text{ cm}$.\n(b) Find the area of the wet surface, correct to the nearest $0.1\\text{ cm}^2$.",
       "(a) $13.5\\text{ cm}$  (b) $268.2\\text{ cm}^2$", figure="fig_ex34_19.png")
cb.add(K, N, 20, 155, "Ex 3.4 Q20", "short_answer",
       "In the figure, the areas of the two plane figures are $80\\text{ cm}^2$ and $405\\text{ cm}^2$. Are they similar figures? Explain your answer.",
       "no", figure="fig_ex34_20.png")
cb.add(K, N, 21, 155, "Ex 3.4 Q21", "short_answer",
       "In the figure, $ABC$ and $CDE$ are straight lines. $\\triangle ACE \\sim \\triangle BCD$. The areas of $\\triangle BCD$ and $ABDE$ are $90\\text{ cm}^2$ and $160\\text{ cm}^2$. Find the unknowns $h$ and $k$.",
       "$h = 18, k = 10$", figure="fig_ex34_21.png")
cb.add(K, N, 22, 155, "Ex 3.4 Q22", "short_answer",
       "In the figure, $ABCD$ and $DEFG$ are straight lines. $ADGH$, $BDFJ$ and $CDEK$ are three similar rectangles. Find the ratio of the area of the shaded region to the total area of all white regions.",
       "$5 : 20$ (i.e. $1 : 4$)", figure="fig_ex34_22.png")
cb.add(K, N, 23, 155, "Ex 3.4 Q23", "short_answer",
       "A plane figure $P$ is enlarged to a similar plane figure $Q$ and then reduced to a similar plane figure $R$. The area of $Q$ is $28\\%$ larger than the area of $P$, whereas the area of $R$ is $32\\%$ less than the area of $Q$. Find the percentage change in the side length of the plane figure from $P$ to $R$, correct to the nearest $0.1\\%$.",
       "$-6.7\\%$")
cb.add(K, N, 24, 156, "Ex 3.4 Q24", "short_answer",
       "$8$ identical solid metal right circular cones $X$ of base radius $9\\text{ cm}$ are melted and recast into $27$ smaller identical solid right circular cones $Y$ of base radius $6\\text{ cm}$. Are $X$ and $Y$ similar solids? Explain your answer.",
       "yes")
cb.add(K, N, 25, 156, "Ex 3.4 Q25", "short_answer",
       "The figure shows two hollow hemispherical containers. Are the two containers similar? Explain your answer.",
       "no", figure="fig_ex34_25.png")
cb.add(K, N, 26, 156, "Ex 3.4 Q26", "short_answer",
       "A metal bar is heated such that it expands to a larger and similar metal bar. The curved surface area of the metal bar increases by $0.8016\\%$.\n(a) Find the percentage increase in the length of the metal bar.\n(b) Find the percentage increase in the volume of the metal bar, correct to the nearest $0.0001\\%$.",
       "(a) $0.4\\%$  (b) $1.2048\\%$")
cb.add(K, N, 27, 156, "Ex 3.4 Q27", "short_answer",
       "When a solid is reduced to a smaller and similar solid, its total surface area is decreased by $13\\%$.\n(a) Find the percentage decrease in the height of the solid.\n(b) Find the percentage decrease in the volume of the solid.\n(Give the answers correct to the nearest $0.01\\%$.)",
       "(a) $6.73\\%$  (b) $18.85\\%$")
cb.add(K, N, 28, 156, "Ex 3.4 Q28", "short_answer",
       "Joyce cuts a large pyramid $L$ into a small pyramid $S$ and a frustum $F$ of $L$. The height of the frustum $F$ is $4\\text{ cm}$. The ratio of the volume of $S$ to the volume of $F$ is $64 : 61$.\n(a) Find the height of $S$.\n(b) Find the ratio of the total area of the lateral faces of $S$ to the total area of the lateral faces of $F$.",
       "(a) $16\\text{ cm}$  (b) $16 : 9$")
cb.add(K, N, 29, 156, "Ex 3.4 Q29", "short_answer",
       "Matthew cuts a large right circular cone $L$ into a small right circular cone $S$ and a frustum $F$ of $L$. The ratio of the volume of $S$ to the volume of $F$ is $343 : 657$. A student claims that the curved surface area of $S$ is larger than the curved surface area of $F$. Do you agree? Explain your answer.",
       "no")
cb.add(K, N, 30, 156, "Ex 3.4 Q30", "short_answer",
       "Ann cuts a large right circular cone of height $25\\text{ cm}$ along a plane parallel to its base to obtain two solids which have the same volume. Find the height of the small right circular cone obtained, correct to the nearest $0.01\\text{ cm}$.",
       "$19.84\\text{ cm}$")
cb.add(K, N, 31, 157, "Ex 3.4 Q31", "short_answer",
       "In a factory, $500$ identical solid metal right circular cones of base radius $r\\text{ cm}$ are melted and recast into $40$ larger identical solid right circular cones of base radius $R\\text{ cm}$. It is given that the base area of a larger circular cone is $6.25$ times that of a smaller one.\n(a) Find $r : R$.\n(b) A worker claims that a smaller circular cone and a larger circular cone are similar. Do you agree? Explain your answer.",
       "(a) $2 : 5$  (b) no")
cb.add(K, N, 32, 157, "Ex 3.4 Q32", "short_answer",
       "A solid metal right cylinder of base area $14\\pi\\text{ cm}^2$ and height $26\\text{ cm}$ is melted and recast into two similar solid right circular cones. The ratio of the base area of the smaller cone to the base area of the larger cone is $9 : 16$.\n(a) Find the volume of the smaller cone in terms of $\\pi$.\n(b) If the height of the smaller cone is $4\\text{ cm}$, find the total surface area of the larger cone, correct to the nearest $\\text{cm}^2$.",
       "(a) $108\\pi\\text{ cm}^3$  (b) $564\\text{ cm}^2$")
cb.add(K, N, 33, 157, "Ex 3.4 Q33", "short_answer",
       "The figure shows a vessel in the form of a frustum which is made by cutting off the lower part of an inverted right circular cone of base radius $48\\text{ cm}$ and height $64\\text{ cm}$. The height of the vessel is $44\\text{ cm}$. The vessel is placed on a horizontal table. Some water is now poured into the vessel without overflowing. Jack finds that the depth of the water in the vessel is $32\\text{ cm}$.\n(a) Find the area of the wet curved surface of the vessel in terms of $\\pi$.\n(b) Jack claims that the volume of the water in the vessel is greater than $0.08\\text{ m}^3$. Do you agree? Explain your answer.",
       "(a) $2400\\pi\\text{ cm}^2$  (b) yes", figure="fig_ex34_33.png")
cb.add(K, N, 34, 157, "Ex 3.4 Q34", "short_answer",
       "Raymond cuts a large pyramid along two planes parallel to its base to obtain three solids which have the same total area of the lateral faces. Find the ratio of the heights of the three solids in the form $1 : a : b$, where $a$ and $b$ are expressed in surd form.",
       "$1 : (\\sqrt{2} - 1) : (\\sqrt{3} - \\sqrt{2})$", figure="fig_ex34_34.png")

# ==================== 03.22 Chapter Quiz (1 - 12) ====================
N = "03.22 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 158, "Chapter Quiz 1", "single_choice",
       "True or False: A pentagonal pyramid has 5 lateral faces.",
       "A",
       options=["True", "False"],
       correct=1)
cb.add(K, N, 2, 158, "Chapter Quiz 2", "single_choice",
       "True or False: When a sector of a circle is folded into the curved surface of a right circular cone, the base radius of the right circular cone is smaller than the radius of the sector.",
       "A",
       options=["True", "False"],
       correct=1)
cb.add(K, N, 3, 158, "Chapter Quiz 3", "single_choice",
       "True or False: The surface area of a sphere is twice the total surface area of a hemisphere of the same radius.",
       "B",
       options=["True", "False"],
       correct=2)
cb.add(K, N, 4, 158, "Chapter Quiz 4", "single_choice",
       "True or False: When a right prism is cut along a plane parallel to its bases, the two right prisms obtained are similar to the original prism.",
       "B",
       options=["True", "False"],
       correct=2)
cb.add(K, N, 5, 158, "Chapter Quiz 5", "single_choice",
       "In the figure, $VABCD$ is a right pyramid with a square base. The total surface area of $VABCD$ is",
       "B",
       options=["$75\\text{ cm}^2$.", "$100\\text{ cm}^2$.", "$150\\text{ cm}^2$.", "$175\\text{ cm}^2$."],
       correct=2,
       figure="fig_cq5.png")
cb.add(K, N, 6, 158, "Chapter Quiz 6", "single_choice",
       "The base radius and the slant height of a right circular cone are $6\\text{ cm}$ and $10\\text{ cm}$ respectively. The volume of the circular cone is",
       "A",
       options=["$96\\pi\\text{ cm}^3$.", "$120\\pi\\text{ cm}^3$.", "$128\\pi\\text{ cm}^3$.", "$200\\pi\\text{ cm}^3$."],
       correct=1)
cb.add(K, N, 7, 158, "Chapter Quiz 7", "single_choice",
       "Consider a hemisphere with radius $r$ and a right circular cone with base radius $r$ and slant height $x$. If the curved surface areas of the two solids are equal, then $x =$",
       "D",
       options=["$r$.", "$\\frac{2}{3}r$.", "$\\frac{4}{3}r$.", "$2r$."],
       correct=4)
cb.add(K, N, 8, 158, "Chapter Quiz 8", "single_choice",
       "$P$ and $Q$ are similar pyramids. The total surface areas of $P$ and $Q$ are $72\\text{ cm}^2$ and $98\\text{ cm}^2$ respectively. Which of the following is false?",
       "B",
       options=[
           "The heights of $P$ and $Q$ are in the ratio $6 : 7$.",
           "The corresponding slant edges of $P$ and $Q$ are in the ratio $36 : 49$.",
           "The base areas of $P$ and $Q$ are in the ratio $36 : 49$.",
           "The volumes of $P$ and $Q$ are in the ratio $216 : 343$.",
       ],
       correct=2)
cb.add(K, N, 9, 159, "Chapter Quiz 9", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a rectangular base.\n(a) Find the total surface area of the pyramid.\n(b) Find the volume of the pyramid.\n(Give the answers correct to 3 significant figures.)",
       "(a) $2870\\text{ cm}^2$  (b) $8840\\text{ cm}^3$", figure="fig_cq9.png")
cb.add(K, N, 10, 159, "Chapter Quiz 10", "short_answer",
       "In the figure, the curved surface of a right circular cone is unfolded to become a sector of a circle.\n(a) Find the radius of the sector.\n(b) Find the total surface area of the circular cone.\n(Give the answers correct to 3 significant figures.)",
       "(a) $22.9\\text{ cm}$  (b) $775\\text{ cm}^2$", figure="fig_cq10.png")
cb.add(K, N, 11, 159, "Chapter Quiz 11", "short_answer",
       "In the figure, the outer radius and the inner radius of a hemispherical bowl are $6.1\\text{ cm}$ and $5.9\\text{ cm}$ respectively.\n(a) Find the volume of the material used to make the bowl, correct to the nearest $0.01\\text{ cm}^3$.\n(b) Suppose that $400\\text{ mL}$ of water is poured into the bowl. Will the water overflow? Explain your answer.",
       "(a) $45.26\\text{ cm}^3$  (b) no", figure="fig_cq11.png")
cb.add(K, N, 12, 159, "Chapter Quiz 12", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of a pyramid $VABCD$.\n(a) Name the part that is similar to the pyramid $VABCD$.\n(b) Find the following ratios:\n(i) The area of $\\triangle VFG$ : the area of $\\triangle VAB$\n(ii) The area of $\\triangle VFG$ : the area of $ABGF$\n(c) The total area of the lateral faces of the frustum $ABCDEFGH$ is $336\\text{ cm}^2$. Find the total area of the lateral faces of the pyramid $VEFGH$.",
       "(a) pyramid $VEFGH$  (b) (i) $4 : 25$ (ii) $4 : 21$  (c) $64\\text{ cm}^2$", figure="fig_cq12.png")

# ==================== 03.23 Revision Exercise 3 (1 - 50) ====================
N = "03.23 Revision Exercise 3"
K = "rev3"
cb.add(K, N, 1, 160, "Rev 3 Q1", "short_answer",
       "Find the volume of a pyramid with base area $56\\text{ cm}^2$ and height $9\\text{ cm}$.",
       "$168\\text{ cm}^3$")
cb.add(K, N, 2, 160, "Rev 3 Q2", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a rectangular base. The height of the pyramid is $12\\text{ cm}$.\n(a) Find the volume of $VABCD$.\n(b) Find the total surface area of $VABCD$.",
       "(a) $720\\text{ cm}^3$  (b) $564\\text{ cm}^2$", figure="fig_rev3_2.png")
cb.add(K, N, 3, 160, "Rev 3 Q3", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a square base.\n(a) Find the side length of the base $ABCD$.\n(b) Find the volume and the total surface area of $VABCD$.",
       "(a) $16\\text{ cm}$  (b) volume $= 768\\text{ cm}^3$, total surface area $= 800\\text{ cm}^2$", figure="fig_rev3_3.png")
cb.add(K, N, 4, 160, "Rev 3 Q4", "short_answer",
       "The height and the volume of a rectangular pyramid are $25\\text{ cm}$ and $1800\\text{ cm}^3$ respectively. The length and the width of the base of the pyramid are in the ratio $3 : 2$. Find the dimensions of the base of the pyramid.",
       "$18\\text{ cm} \\times 12\\text{ cm}$")
cb.add(K, N, 5, 160, "Rev 3 Q5", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the inverted right pyramid $VABCD$. Its bases are squares. $GH = 8\\text{ cm}$.\n(a) By considering a suitable ratio, find the side length of $ABCD$.\n(b) Find the volume of $ABCDEFGH$.",
       "(a) $20\\text{ cm}$  (b) $3120\\text{ cm}^3$", figure="fig_rev3_5.png")
cb.add(K, N, 6, 160, "Rev 3 Q6", "short_answer",
       "Find the volume of a circular cone with base radius $7\\text{ cm}$ and height $12\\text{ cm}$. (Take $\\pi = \\frac{22}{7}$.)",
       "$616\\text{ cm}^3$")
cb.add(K, N, 7, 160, "Rev 3 Q7", "short_answer",
       "In the figure, the volume and the height of a right circular cone are $800\\pi\\text{ cm}^3$ and $24\\text{ cm}$ respectively.\n(a) Find the base radius and the slant height of the circular cone.\n(b) Find the curved surface area of the circular cone in terms of $\\pi$.",
       "(a) base radius $= 10\\text{ cm}$, slant height $= 26\\text{ cm}$  (b) $260\\pi\\text{ cm}^2$", figure="fig_rev3_7.png")
cb.add(K, N, 8, 160, "Rev 3 Q8", "short_answer",
       "A solid metal square pyramid of base area $49\\text{ cm}^2$ and height $6\\text{ cm}$ is melted and recast into a solid right circular cone of base radius $4\\text{ cm}$.\n(a) Find the height and the slant height of the circular cone.\n(b) Find the total surface area of the circular cone.\n(Give the answers correct to 3 significant figures.)",
       "(a) height $= 5.85\\text{ cm}$, slant height $= 7.09\\text{ cm}$  (b) $139\\text{ cm}^2$")
cb.add(K, N, 9, 161, "Rev 3 Q9", "short_answer",
       "In the figure, a sector of a circle is folded into the curved surface of a right circular cone.\n(a) Find the arc length of the sector, correct to the nearest $0.01\\text{ cm}$.\n(b) Using the fact that the arc length of the sector is equal to the base circumference of the circular cone, find the base radius of the circular cone.",
       "(a) $37.07\\text{ cm}$  (b) $5.9\\text{ cm}$", figure="fig_rev3_9.png")
cb.add(K, N, 10, 161, "Rev 3 Q10", "short_answer",
       "In the figure, the base radius and the height of the inverted circular conical vessel are $5\\text{ cm}$ and $12\\text{ cm}$ respectively. $280\\text{ cm}^3$ of water is poured into the vessel without overflowing. Find the volume of the remaining space in the vessel, correct to 3 significant figures.",
       "$34.2\\text{ cm}^3$", figure="fig_rev3_10.png")
cb.add(K, N, 11, 161, "Rev 3 Q11", "short_answer",
       "Find the volume and the total surface area of a hemisphere with radius $15\\text{ cm}$. (Take $\\pi = 3.14$.)",
       "volume $= 7065\\text{ cm}^3$, total surface area $= 2119.5\\text{ cm}^2$")
cb.add(K, N, 12, 161, "Rev 3 Q12", "short_answer",
       "The diameters of two spheres are $8\\text{ cm}$ and $10\\text{ cm}$. Find the following ratios:\n(a) The ratio of the surface areas of the two spheres\n(b) The ratio of the volumes of the two spheres",
       "(a) $16 : 25$  (b) $64 : 125$")
cb.add(K, N, 13, 161, "Rev 3 Q13", "short_answer",
       "In the figure, the dimensions of the base of the rectangular container are $25\\text{ cm}$ by $16\\text{ cm}$. $3$ identical spheres of radius $4\\text{ cm}$ are totally immersed in the water such that the water level is $12\\text{ cm}$. A student claims that when the $3$ spheres are taken out, the new water level is less than the diameter of each sphere. Do you agree? Explain your answer.",
       "no", figure="fig_rev3_13.png")
cb.add(K, N, 14, 161, "Rev 3 Q14", "short_answer",
       "Mary wants to paint all surfaces of $100$ hemispheres, each of radius $3.8\\text{ cm}$. If the cost of painting is $\\$0.005/\\text{cm}^2$, find the total cost of painting the $100$ hemispheres, correct to the nearest dollar.",
       "$\\$68$")
cb.add(K, N, 15, 161, "Rev 3 Q15", "short_answer",
       "A sphere of radius $r\\text{ cm}$ just fits into a cubic container of side $2r\\text{ cm}$.\n(a) Express the volume of the remaining space in the container in terms of $r$. (Leave the answer in terms of $\\pi$.)\n(b) If the volume of the remaining space in the container is $325\\text{ cm}^3$, find the value of $r$, correct to 3 significant figures.",
       "(a) $(8 - \\frac{4}{3}\\pi)r^3\\text{ cm}^3$  (b) $4.40$")
cb.add(K, N, 16, 162, "Rev 3 Q16", "short_answer",
       "The figure shows two similar plane figures.\n(a) Find the value of $x$.\n(b) If these plane figures are the uniform cross sections of two similar prisms, find the ratio of the volumes of the two prisms.",
       "(a) $6$  (b) $27 : 343$", figure="fig_rev3_16.png")
cb.add(K, N, 17, 162, "Rev 3 Q17", "short_answer",
       "In the figure, $ABCDEFGH$ is a frustum of the pyramid $VABCD$. The ratio of the volume of $VEFGH$ to the volume of $ABCDEFGH$ is $8 : 335$.\n(a) What is the ratio of the volume of $VEFGH$ to the volume of $VABCD$?\n(b) Find the ratio of the height of $VEFGH$ to the height of $VABCD$.",
       "(a) $8 : 343$  (b) $2 : 7$", figure="fig_rev3_17.png")
cb.add(K, N, 18, 162, "Rev 3 Q18", "short_answer",
       "The scale of a floor plan is $1 : 200$.\n(a) Rewrite the scale of the floor plan into the form $1\\text{ cm} : x\\text{ m}$.\n(b) The area of a flat in the floor plan is $12.8\\text{ cm}^2$. Find the actual area of the flat.",
       "(a) $1\\text{ cm} : 2\\text{ m}$  (b) $51.2\\text{ m}^2$")
cb.add(K, N, 19, 162, "Rev 3 Q19", "short_answer",
       "The figure shows a frustum which is made by cutting off the upper part of a right circular cone. The volume of the part cut off is $2430\\text{ cm}^3$. Find the volume of the frustum.",
       "$8820\\text{ cm}^3$", figure="fig_rev3_19.png")
cb.add(K, N, 20, 162, "Rev 3 Q20", "short_answer",
       "Peter has two similar solids $X$ and $Y$. The volume of $X$ is $250\\text{ cm}^3$. The heights of $X$ and $Y$ are $h$ and $1.2h$ respectively. By how much is the volume of $Y$ larger than the volume of $X$?",
       "$182\\text{ cm}^3$")
cb.add(K, N, 21, 162, "Rev 3 Q21", "short_answer",
       "In the figure, $VABCD$ is a right pyramid with a rectangular base. $AB = 20\\text{ cm}$, $BC = 16\\text{ cm}$ and $VC = 23\\text{ cm}$.\n(a) Find the volume of the pyramid.\n(b) Find the total surface area of the pyramid.\n(Give the answers correct to 3 significant figures.)",
       "(a) $2040\\text{ cm}^3$  (b) $1070\\text{ cm}^2$", figure="fig_rev3_21.png")
cb.add(K, N, 22, 162, "Rev 3 Q22", "short_answer",
       "In the figure, $VGHIJKL$ is a regular hexagonal pyramid. The side length of its base $GHIJKL$ is $8\\text{ cm}$ and each slant edge is $17\\text{ cm}$ long.\n(a) Find the volume of $VGHIJKL$.\n(b) Find the total surface area of $VGHIJKL$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $831\\text{ cm}^3$  (b) $563\\text{ cm}^2$", figure="fig_rev3_22.png")
cb.add(K, N, 23, 163, "Rev 3 Q23", "short_answer",
       "In the figure, the base of the right pyramid is a square of side $16\\text{ cm}$. When it is immersed in the tank of water, the height of the water level becomes $10\\text{ cm}$.\n(a) Find the volume of the part of the pyramid under the water level.\n(b) If the pyramid is then taken out of the tank, find the new water level.\n(Give the answers correct to 3 significant figures.)",
       "(a) $1250\\text{ cm}^3$  (b) $7.92\\text{ cm}$", figure="fig_rev3_23.png")
cb.add(K, N, 24, 163, "Rev 3 Q24", "short_answer",
       "The figure shows a frustum of an inverted right circular cone. The radii of the two bases of the frustum are $9\\text{ cm}$ and $7\\text{ cm}$.\n(a) Find the volume of the frustum.\n(b) Find the curved surface area of the frustum.\n(Give the answers correct to 3 significant figures.)",
       "(a) $1210\\text{ cm}^3$  (b) $327\\text{ cm}^2$", figure="fig_rev3_24.png")
cb.add(K, N, 25, 163, "Rev 3 Q25", "short_answer",
       "In the figure, the shape of the vessel consists of a right circular cylinder and a right circular cone. Sandy observes that the vessel is half full of water as it is held horizontally. Find the depth of the water when the vessel is held vertically, correct to the nearest $0.01\\text{ cm}$.",
       "$3.50\\text{ cm}$", figure="fig_rev3_25.png")
cb.add(K, N, 26, 163, "Rev 3 Q26", "short_answer",
       "In the figure, a sector $VAB$ of a circle and a smaller circle (centered at $O$) are folded into a hollow right circular cone. The base radius and the capacity of the circular cone are $4.6\\text{ cm}$ and $195\\text{ cm}^3$ respectively. Find the angle of the sector $\\theta$, correct to the nearest $0.1^\\circ$.",
       "$167.2^\\circ$", figure="fig_rev3_26.png")
cb.add(K, N, 27, 163, "Rev 3 Q27", "short_answer",
       "A solid metal hemisphere is melted and recast into a solid sphere. Find the percentage change in the total surface area, correct to the nearest $0.1\\%$.",
       "$-16.0\\%$")
cb.add(K, N, 28, 163, "Rev 3 Q28", "short_answer",
       "The radius of a sphere is measured as $11\\text{ cm}$ correct to the nearest $\\text{cm}$.\n(a) Find the least possible volume of the sphere.\n(b) Find the least possible surface area of the sphere.\n(Leave the answers in terms of $\\pi$.)",
       "(a) $1543.5\\pi\\text{ cm}^3$  (b) $441\\pi\\text{ cm}^2$")
cb.add(K, N, 29, 164, "Rev 3 Q29", "short_answer",
       "A craftsman melted $5$ identical solid metal right circular cones of base radius $R\\text{ cm}$ and recast them into $36$ smaller identical solid right circular cones of base radius $r\\text{ cm}$ and height $15\\text{ cm}$. It is given that the base area of a larger circular cone is $2.25$ times that of a smaller one.\n(a) Find\n(i) $r : R$,\n(ii) the height of a larger circular cone.\n(b) The craftsman claims that a smaller circular cone and a larger circular cone are similar. Do you agree? Explain your answer.",
       "(a) (i) $2 : 3$ (ii) $48\\text{ cm}$  (b) no")
cb.add(K, N, 30, 164, "Rev 3 Q30", "short_answer",
       "The base radius and the height of a right circular cone are in the ratio $3 : 4$. The base radius of the right circular cone and the radius of a sphere are in the ratio $2 : 3$. Find the ratio of the volume of the right circular cone to the volume of the sphere.",
       "$8 : 81$")
cb.add(K, N, 31, 164, "Rev 3 Q31", "short_answer",
       "$S$, $T$ and $U$ are a hemisphere, a right circular cone and a right circular cylinder respectively. The radius of $S$ is $r$. The base radii of $T$ and $U$ are both $r$. If the total surface areas of $S$, $T$ and $U$ are equal, arrange the volumes $V_S$, $V_T$ and $V_U$ of $S$, $T$ and $U$ in descending order using the symbol '$>$'.",
       "$V_S > V_T > V_U$")
cb.add(K, N, 32, 164, "Rev 3 Q32", "short_answer",
       "$X$, $Y$ and $Z$ are similar solids. The height of $X$ is $50\\%$ greater than the height of $Y$. The total surface area of $Y$ is $64\\%$ less than the total surface area of $Z$. Find the ratio of the volume of $X$ to the volume of $Z$.",
       "$729 : 1000$")
cb.add(K, N, 33, 164, "Rev 3 Q33", "short_answer",
       "$VABCD$ is a right pyramid with a square base. All edges (including all sides of the base $ABCD$ and all slant edges $VA$, $VB$, $VC$ and $VD$) are equal in length. Suppose that the base area of the pyramid is $225\\text{ cm}^2$.\n(a) Find the volume of the pyramid.\n(b) Find the total surface area of the pyramid.\n(Give the answers correct to 3 significant figures.)",
       "(a) $795\\text{ cm}^3$  (b) $615\\text{ cm}^2$")
cb.add(K, N, 34, 164, "Rev 3 Q34", "short_answer",
       "A cube just fits in a hollow sphere. Find the percentage of the volume of the empty space in the sphere, correct to the nearest $0.01\\%$.",
       "$63.25\\%$")
cb.add(K, N, 35, 164, "Rev 3 Q35", "short_answer",
       "A large right circular cone $L$ is cut along three planes parallel to its base as shown in the figure.\n(a) Sandy claims that the curved surface area of the frustum $P$ is larger than the curved surface area of the frustum $Q$. Do you agree? Explain your answer.\n(b) Matthew claims that the volume of the frustum $P$ is larger than the volume of the frustum $Q$. Do you agree? Explain your answer.",
       "(a) yes  (b) no", figure="fig_rev3_35.png")
cb.add(K, N, 36, 165, "Rev 3 Q36", "single_choice",
       "The base of a right pyramid is a square. The side length of the base is $18\\text{ cm}$. If the total surface area of the pyramid is $756\\text{ cm}^2$, the length of each slant edge is",
       "D",
       options=["$6\\text{ cm}$.", "$7.5\\text{ cm}$.", "$12\\text{ cm}$.", "$15\\text{ cm}$."],
       correct=4)
cb.add(K, N, 37, 165, "Rev 3 Q37", "single_choice",
       "In the figure, the areas of $ABCD$ and $EFGH$ are $363\\text{ cm}^2$ and $48\\text{ cm}^2$ respectively. The volume of the frustum of the inverted pyramid is",
       "B",
       options=["$1566\\text{ cm}^3$.", "$2534\\text{ cm}^3$.", "$4698\\text{ cm}^3$.", "$7602\\text{ cm}^3$."],
       correct=2,
       figure="fig_rev3_37.png")
cb.add(K, N, 38, 165, "Rev 3 Q38", "single_choice",
       "The volume and the base radius of a right circular cone are $350\\pi\\text{ cm}^3$ and $10\\text{ cm}$ respectively. The total surface area of the circular cone is",
       "D",
       options=["$105\\pi\\text{ cm}^2$.", "$145\\pi\\text{ cm}^2$.", "$205\\pi\\text{ cm}^2$.", "$245\\pi\\text{ cm}^2$."],
       correct=4)
cb.add(K, N, 39, 165, "Rev 3 Q39", "single_choice",
       "In the figure, $OAB$ is a sector of a circle. By joining $OA$ and $OB$ together, which of the following right circular cones can be folded?",
       "B",
       options=["", "", "", ""],
       option_figures=["fig_rev3_39_a.png", "fig_rev3_39_b.png", "fig_rev3_39_c.png", "fig_rev3_39_d.png"],
       correct=2,
       figure="fig_rev3_39.png")
cb.add(K, N, 40, 165, "Rev 3 Q40", "single_choice",
       "In a frustum of a right circular cone, the areas of the upper base and the lower base are $49\\pi\\text{ cm}^2$ and $100\\pi\\text{ cm}^2$ respectively. If the volume of the frustum is $328.5\\pi\\text{ cm}^3$, the height of the frustum is",
       "C",
       options=["$1.5\\text{ cm}$.", "$3.5\\text{ cm}$.", "$4.5\\text{ cm}$.", "$10.5\\text{ cm}$."],
       correct=3)
cb.add(K, N, 41, 165, "Rev 3 Q41", "single_choice",
       "If a solid metal hemisphere of radius $r$ is melted and recast into $4$ identical solid right circular cones of base radius $r$ and height $h$, then $r : h =$",
       "C",
       options=["$1 : 1$.", "$1 : 2$.", "$2 : 1$.", "$4 : 3$."],
       correct=3)
cb.add(K, N, 42, 165, "Rev 3 Q42", "single_choice",
       "If a solid metal sphere $X$ is melted and recast into $9$ identical small solid spheres, then the total surface area of the $9$ small spheres is",
       "C",
       options=[
           "about $0.48$ times the surface area of $X$.",
           "the same as the surface area of $X$.",
           "about $2.08$ times the surface area of $X$.",
           "$3$ times the surface area of $X$.",
       ],
       correct=3)
cb.add(K, N, 43, 165, "Rev 3 Q43", "single_choice",
       "The corresponding sides of two similar solids are in the ratio $2 : 5$. If the volume of the smaller solid is $80\\text{ cm}^3$, then the volume of the larger solid is",
       "D",
       options=["$200\\text{ cm}^3$.", "$250\\text{ cm}^3$.", "$500\\text{ cm}^3$.", "$1250\\text{ cm}^3$."],
       correct=4)
cb.add(K, N, 44, 165, "Rev 3 Q44", "single_choice",
       "The ratio of the volumes of two similar solids is $64 : 27$. The ratio of the total surface areas of the two solids is",
       "D",
       options=["$2 : 3$.", "$4 : 9$.", "$4 : 3$.", "$16 : 9$."],
       correct=4)
cb.add(K, N, 45, 165, "Rev 3 Q45", "single_choice",
       "In the figure, $ABCDEF$ is a right prism. It is cut into two parts along the plane $PQRS$ which is parallel to the face $BCDF$. If $AP : PB = 3 : 5$, then $\\frac{\\text{the volume of } APQRES}{\\text{the volume of } BCQPSFDR} =$",
       "B",
       options=["$9 : 25$.", "$9 : 55$.", "$27 : 125$.", "$27 : 387$."],
       correct=2,
       figure="fig_rev3_45.png")
cb.add(K, N, 46, 166, "Rev 3 Q46", "short_answer",
       "Refer to HKDSE 2019 Paper 1 Q9 (question text redacted in source PDF copy due to publisher copyright).\n(a) [Redacted]\n(b) [Redacted]",
       "(a) $288\\pi\\text{ cm}^3$  (b) $180\\pi\\text{ cm}^2$")
cb.add(K, N, 47, 166, "Rev 3 Q47", "single_choice",
       "The base of a solid right pyramid is a square. If the perimeter of the base is $40\\text{ cm}$ and the length of each slant edge of the pyramid is $13\\text{ cm}$, then the total surface area of the pyramid is",
       "C",
       options=["$240\\text{ cm}^2$.", "$260\\text{ cm}^2$.", "$340\\text{ cm}^2$.", "$360\\text{ cm}^2$."],
       correct=3)
cb.add(K, N, 48, 166, "Rev 3 Q48", "single_choice",
       "The base radius of a right circular cylinder is $3$ times the base radius of a right circular cone while the height of the right circular cone is $5$ times the height of the right circular cylinder. If the volume of the circular cone is $45\\pi\\text{ cm}^3$, then the volume of the circular cylinder is",
       "D",
       options=["$25\\pi\\text{ cm}^3$.", "$81\\pi\\text{ cm}^3$.", "$125\\pi\\text{ cm}^3$.", "$243\\pi\\text{ cm}^3$."],
       correct=4)
cb.add(K, N, 49, 166, "Rev 3 Q49", "single_choice",
       "The height and the base radius of a right circular cone are $15\\text{ cm}$ and $10\\text{ cm}$ respectively. The figure shows a frustum which is made by cutting off the upper part of the circular cone. The height of the frustum is $9\\text{ cm}$. The volume of the frustum is",
       "B",
       options=["$392\\pi\\text{ cm}^3$.", "$468\\pi\\text{ cm}^3$.", "$500\\pi\\text{ cm}^3$.", "$1404\\pi\\text{ cm}^3$."],
       correct=2,
       figure="fig_rev3_49.png")
cb.add(K, N, 50, 166, "Rev 3 Q50", "single_choice",
       "The scale of a map is $1 : 16\\,000$. If the area of a park in the map is $8\\text{ cm}^2$, then the actual area of the park is",
       "B",
       options=["$1.28 \\times 10^5\\text{ m}^2$.", "$2.048 \\times 10^5\\text{ m}^2$.", "$3.2 \\times 10^5\\text{ m}^2$.", "$1.024 \\times 10^6\\text{ m}^2$."],
       correct=2)

# ==================== 03.24 Skill-up Zone (1 - 5) ====================
N = "03.24 Skill-up Zone"
K = "skill_up"
cb.add(K, N, 1, 167, "Skill-up Zone 1", "single_choice",
       "The actual area of a sports ground is $6000\\text{ m}^2$. If the area of the sports ground on a map is $15\\text{ cm}^2$, then the scale of the map is",
       "C",
       options=["$1 : 200$.", "$1 : 400$.", "$1 : 2000$.", "$1 : 40\\,000$."],
       correct=3)
cb.add(K, N, 2, 167, "Skill-up Zone 2", "single_choice",
       "It is given that $P$, $Q$ and $R$ are similar solids. If the volume of $P$ : the volume of $Q = 1 : 27$ and the total surface area of $P$ : the total surface area of $R = 4 : 25$, then the height of $Q$ : the height of $R =$",
       "B",
       options=["$3 : 5$.", "$6 : 5$.", "$27 : 25$.", "$108 : 25$."],
       correct=2)
cb.add(K, N, 3, 167, "Skill-up Zone 3", "short_answer",
       "The base radius and the height of a right circular cylindrical container are $8\\text{ cm}$ and $27\\text{ cm}$ respectively. An inverted right circular conical vessel of base radius $14\\text{ cm}$ and height $42\\text{ cm}$ is held vertically.\n(a) Find the capacities of the container and the vessel in terms of $\\pi$.\n(b) The container is fully filled with water. The water in the container is now poured into the vessel. Find the depth of water in the vessel.",
       "(a) container: $1728\\pi\\text{ cm}^3$, vessel: $2744\\pi\\text{ cm}^3$  (b) $36\\text{ cm}$")
cb.add(K, N, 4, 167, "Skill-up Zone 4", "short_answer",
       "An inverted right circular conical vessel contains some water. The vessel is held vertically. The depth of water in the vessel is $12\\text{ cm}$. Andy then pours $558\\pi\\text{ cm}^3$ of water into the vessel without overflowing. He then finds that the depth of water is $21\\text{ cm}$. Express the final volume of water in the vessel in terms of $\\pi$.",
       "$686\\pi\\text{ cm}^3$")
cb.add(K, N, 5, 168, "Skill-up Zone 5", "short_answer",
       "In the figure, the base radius and the height of a solid metal right circular cone are $36\\text{ cm}$ and $60\\text{ cm}$ respectively.\n(a) Find the volume of the circular cone in terms of $\\pi$.\n(b) A hemispherical vessel of radius $39\\text{ cm}$ is held vertically on a horizontal surface. The vessel is fully filled with water.\n(i) Find the volume of the water in the vessel in terms of $\\pi$.\n(ii) The circular cone is now held vertically in the vessel as shown in the figure. A student claims that the volume of the water remaining in the vessel is greater than $0.075\\text{ m}^3$. Do you agree? Explain your answer.",
       "(a) $25\\,920\\pi\\text{ cm}^3$  (b) (i) $39\\,546\\pi\\text{ cm}^3$ (ii) yes", figure="fig_su5.png")

# ==================== 03.25 Investigation Task (1 - 2) ====================
N = "03.25 Investigation Task"
K = "inv_task"
cb.add(K, N, 1, 169, "Investigation Task 1", "short_answer",
       "The figure shows a hologram projector. Find the total area of the materials needed to make the projector.",
       "$49\\text{ cm}^2$", figure="fig_inv1.png")
cb.add(K, N, 2, 169, "Investigation Task 2", "short_answer",
       "There is a transparent film of dimensions $17\\text{ cm} \\times 26\\text{ cm}$. If you want to make as many hologram projectors in Q1 as possible, whose method (Hugo's or Amy's) should you use? At most how many hologram projectors can be made?",
       "Hugo's method, $8$", figure="fig_inv2.png")

if __name__ == "__main__":
    cb.save("3A Ch3 Area and Volume (3)", update_manifest=False)
