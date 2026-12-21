import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2B", "ch11", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "2B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops: (fname, page_num, bbox_norm [x1, y1, x2, y2], erase_rects)
CROPS = [
    # Concept Check 1 (p236)
    ("fig_cc1_1.png", 236, [152, 507, 303, 623], [[110, 500, 168, 520]]),
    ("fig_cc1_2.png", 236, [432, 507, 583, 623], [[395, 500, 448, 520]]),
    # Classwork 11.2 (p237)
    ("fig_cw11_2.png", 237, [705, 220, 890, 322], [[850, 215, 915, 238]]),
    # Consolidation 1 (p239)
    ("fig_con1_3a.png", 239, [138, 285, 272, 383], [[105, 270, 148, 294], [225, 275, 278, 291]]),
    ("fig_con1_3b.png", 239, [392, 276, 588, 385], [[508, 270, 588, 292]]),
    ("fig_con1_4.png", 239, [112, 417, 392, 528], None),
    ("fig_con1_5.png", 239, [738, 560, 912, 700], None),
    # Concept Check 2 (p240)
    ("fig_cc2_1.png", 240, [150, 808, 308, 878], None),
    ("fig_cc2_2.png", 240, [430, 805, 560, 892], None),
    # Quick Drill 1, Test Yourself 1, Classwork 11.4 (p242)
    ("fig_qd1.png", 242, [332, 442, 460, 535], None),
    ("fig_ty1.png", 242, [740, 462, 910, 592], None),
    ("fig_cw11_4.png", 242, [752, 796, 900, 888], None),
    # Classwork 11.5 (p243)
    ("fig_cw11_5.png", 243, [725, 196, 875, 306], [[842, 185, 918, 212]]),
    # Classwork 11.6 (p244)
    ("fig_cw11_6.png", 244, [728, 192, 922, 285], None),
    # Consolidation 2 (p245)
    ("fig_con2_1a.png", 245, [142, 142, 272, 240], [[105, 125, 185, 178]]),
    ("fig_con2_1b.png", 245, [392, 140, 545, 255], [[355, 130, 422, 168]]),
    ("fig_con2_4.png", 245, [305, 428, 465, 545], None),
    ("fig_con2_5.png", 245, [288, 658, 480, 748], None),
    # Exercise 11.1 (p246-p249)
    ("fig_ex111_5.png", 246, [145, 440, 302, 515], [[292, 432, 338, 462]]),
    ("fig_ex111_6.png", 246, [415, 440, 560, 552], [[542, 432, 575, 452]]),
    ("fig_ex111_9.png", 246, [142, 692, 248, 800], [[232, 682, 272, 712]]),
    ("fig_ex111_10.png", 246, [415, 692, 578, 810], [[510, 682, 592, 712]]),
    ("fig_ex111_11.png", 246, [685, 692, 892, 778], [[835, 682, 912, 715]]),
    ("fig_ex111_13.png", 247, [752, 72, 920, 168], None),
    ("fig_ex111_15.png", 247, [768, 220, 922, 318], None),
    ("fig_ex111_17.png", 247, [115, 405, 238, 498], None),
    ("fig_ex111_18.png", 247, [392, 405, 522, 502], [[510, 395, 545, 428]]),
    ("fig_ex111_19.png", 247, [795, 515, 918, 616], None),
    ("fig_ex111_20.png", 247, [750, 628, 918, 760], None),
    ("fig_ex111_21.png", 247, [682, 768, 922, 878], None),
    ("fig_ex111_23.png", 248, [142, 155, 292, 260], [[278, 145, 318, 178]]),
    ("fig_ex111_24.png", 248, [418, 155, 658, 260], [[632, 145, 685, 178]]),
    ("fig_ex111_25.png", 248, [140, 275, 310, 392], [[282, 262, 325, 296]]),
    ("fig_ex111_26.png", 248, [430, 278, 595, 390], [[510, 266, 598, 298]]),
    ("fig_ex111_28.png", 248, [720, 548, 932, 688], None),
    ("fig_ex111_29.png", 248, [795, 705, 955, 822], None),
    ("fig_ex111_30.png", 248, [715, 825, 945, 912], None),
    ("fig_ex111_31.png", 249, [755, 68, 920, 180], None),
    ("fig_ex111_33.png", 249, [115, 295, 315, 412], None),
    ("fig_ex111_34.png", 249, [395, 292, 668, 378], [[382, 280, 448, 312]]),
    ("fig_ex111_35.png", 249, [725, 425, 922, 512], None),
    ("fig_ex111_36.png", 249, [705, 528, 925, 622], None),
    ("fig_ex111_37.png", 249, [785, 638, 922, 722], None),
    ("fig_ex111_38.png", 249, [728, 735, 915, 825], None),
    ("fig_ex111_39.png", 249, [752, 842, 918, 962], None),
    # Classwork 11.8, 11.9 (p252)
    ("fig_cw11_8.png", 252, [718, 194, 935, 282], None),
    ("fig_cw11_9.png", 252, [738, 556, 915, 675], [[715, 535, 922, 562]]),
    # Consolidation 3 Q4 (p253)
    ("fig_con3_4.png", 253, [762, 298, 922, 412], None),
    # Quick Drill 3, Test Yourself 3, Classwork 11.10 (p254)
    ("fig_qd3.png", 254, [332, 148, 462, 224], None),
    ("fig_ty3.png", 254, [750, 192, 908, 282], None),
    ("fig_cw11_10.png", 254, [760, 440, 895, 558], None),
    # Classwork 11.12 (p255)
    ("fig_cw11_12.png", 255, [722, 180, 868, 285], None),
    # Classwork 11.13, 11.14 (p256)
    ("fig_cw11_13.png", 256, [750, 168, 898, 260], None),
    ("fig_cw11_14.png", 256, [715, 685, 935, 780], None),
    # Consolidation 4 (p257)
    ("fig_con4_1a.png", 257, [140, 396, 275, 492], [[212, 385, 298, 415]]),
    ("fig_con4_1b.png", 257, [388, 396, 542, 502], [[502, 385, 568, 415]]),
    ("fig_con4_4.png", 257, [702, 668, 918, 782], None),
    # Exercise 11.2 (p258-p261)
    ("fig_ex112_1.png", 258, [142, 172, 292, 290], [[272, 162, 330, 186]]),
    ("fig_ex112_2.png", 258, [422, 172, 572, 290], [[548, 162, 595, 186]]),
    ("fig_ex112_7.png", 258, [795, 438, 948, 518], None),
    ("fig_ex112_9.png", 258, [140, 635, 310, 710], [[298, 625, 335, 656]]),
    ("fig_ex112_10.png", 258, [420, 635, 568, 725], [[538, 625, 580, 652]]),
    ("fig_ex112_11.png", 258, [702, 735, 942, 825], None),
    ("fig_ex112_12.png", 258, [708, 830, 948, 962], None),
    ("fig_ex112_13.png", 259, [112, 92, 282, 202], [[232, 80, 298, 108]]),
    ("fig_ex112_14.png", 259, [395, 88, 528, 208], [[482, 80, 545, 108]]),
    ("fig_ex112_15.png", 259, [665, 92, 825, 212], [[740, 96, 845, 118]]),
    ("fig_ex112_17.png", 259, [755, 345, 922, 442], None),
    ("fig_ex112_19.png", 259, [778, 505, 920, 618], None),
    ("fig_ex112_21.png", 259, [755, 705, 918, 795], None),
    ("fig_ex112_23.png", 260, [142, 112, 302, 232], [[242, 102, 318, 135]]),
    ("fig_ex112_24.png", 260, [412, 112, 592, 224], [[566, 102, 612, 135]]),
    ("fig_ex112_25.png", 260, [715, 248, 945, 342], None),
    ("fig_ex112_26.png", 260, [715, 355, 945, 428], None),
    ("fig_ex112_27.png", 260, [138, 580, 285, 688], [[232, 570, 298, 602]]),
    ("fig_ex112_28.png", 260, [415, 580, 588, 692], [[405, 570, 478, 602]]),
    ("fig_ex112_29.png", 260, [325, 745, 505, 830], None),
    ("fig_ex112_30.png", 260, [768, 882, 952, 985], None),
    ("fig_ex112_31.png", 261, [728, 70, 915, 178], None),
    ("fig_ex112_32.png", 261, [728, 192, 915, 282], None),
    ("fig_ex112_33.png", 261, [722, 300, 918, 392], None),
    ("fig_ex112_34.png", 261, [762, 422, 912, 548], None),
    ("fig_ex112_35.png", 261, [728, 558, 922, 682], None),
    ("fig_ex112_36.png", 261, [788, 710, 920, 800], None),
    ("fig_ex112_37.png", 261, [752, 835, 922, 962], None),
    # Classwork 11.16 (p263)
    ("fig_cw11_16.png", 263, [695, 505, 905, 570], None),
    # Classwork 11.17 & Consolidation 5 Q4 (p264)
    ("fig_cw11_17.png", 264, [715, 250, 938, 355], None),
    ("fig_con5_4.png", 264, [675, 770, 948, 922], None),
    # Quick Drill 5 (p266)
    ("fig_qd5.png", 266, [412, 152, 688, 245], None),
    # Classwork 11.19 (p267)
    ("fig_cw11_19.png", 267, [725, 212, 868, 315], None),
    # Exercise 11.3 (p269-p273)
    ("fig_ex113_1.png", 269, [672, 150, 925, 250], None),
    ("fig_ex113_2.png", 269, [632, 265, 920, 360], None),
    ("fig_ex113_3.png", 269, [118, 442, 295, 530], None),
    ("fig_ex113_4.png", 269, [392, 442, 540, 535], [[488, 432, 552, 465]]),
    ("fig_ex113_6.png", 269, [755, 618, 882, 662], [[695, 595, 760, 670]]),
    ("fig_ex113_8.png", 269, [742, 708, 880, 815], None),
    ("fig_ex113_13.png", 270, [142, 298, 260, 395], [[250, 288, 282, 316]]),
    ("fig_ex113_14.png", 270, [422, 298, 558, 405], [[528, 288, 570, 316]]),
    ("fig_ex113_15.png", 270, [140, 458, 308, 565], None),
    ("fig_ex113_16.png", 270, [415, 458, 608, 535], None),
    ("fig_ex113_17.png", 270, [802, 582, 945, 700], None),
    ("fig_ex113_23.png", 271, [772, 260, 922, 365], None),
    ("fig_ex113_24.png", 271, [738, 380, 922, 530], None),
    ("fig_ex113_27.png", 271, [650, 735, 918, 838], None),
    ("fig_ex113_29.png", 272, [725, 68, 932, 138], [[695, 118, 768, 150]]),
    ("fig_ex113_30.png", 272, [752, 195, 922, 355], None),
    ("fig_ex113_32.png", 272, [692, 545, 948, 700], None),
    ("fig_ex113_33.png", 272, [142, 750, 358, 868], [[140, 862, 320, 880]]),
    ("fig_ex113_34.png", 272, [422, 765, 592, 856], None),
    ("fig_ex113_35.png", 273, [665, 70, 922, 175], None),
    ("fig_ex113_38a.png", 273, [195, 470, 355, 588], None),
    ("fig_ex113_38b.png", 273, [392, 468, 578, 588], None),
    # Chapter Quiz (p274-p275)
    ("fig_cq8.png", 274, [750, 755, 945, 882], None),
    ("fig_cq9.png", 275, [742, 95, 920, 180], None),
    ("fig_cq10.png", 275, [722, 292, 918, 388], None),
    ("fig_cq11.png", 275, [738, 468, 918, 525], None),
    ("fig_cq12.png", 275, [195, 725, 545, 825], None),
    # Revision Exercise 11 (p276-p282)
    ("fig_rev3a.png", 276, [168, 332, 318, 422], None),
    ("fig_rev3b.png", 276, [418, 332, 568, 412], None),
    ("fig_rev4a.png", 276, [168, 472, 292, 570], None),
    ("fig_rev4b.png", 276, [418, 472, 545, 558], [[510, 462, 560, 494]]),
    ("fig_rev9.png", 277, [735, 88, 925, 202], None),
    ("fig_rev10.png", 277, [708, 212, 920, 280], None),
    ("fig_rev11.png", 277, [708, 328, 920, 418], None),
    ("fig_rev12.png", 277, [748, 458, 920, 565], None),
    ("fig_rev14.png", 277, [665, 650, 932, 745], None),
    ("fig_rev17.png", 278, [822, 72, 945, 195], None),
    ("fig_rev18.png", 278, [775, 210, 945, 322], None),
    ("fig_rev19a.png", 278, [168, 430, 335, 538], [[288, 418, 358, 452]]),
    ("fig_rev19b.png", 278, [422, 438, 682, 518], [[412, 420, 578, 452]]),
    ("fig_rev20.png", 278, [795, 550, 948, 668], None),
    ("fig_rev22.png", 278, [795, 775, 948, 892], None),
    ("fig_rev23.png", 279, [768, 68, 918, 165], None),
    ("fig_rev24.png", 279, [685, 192, 918, 310], None),
    ("fig_rev26.png", 279, [678, 438, 918, 545], None),
    ("fig_rev27.png", 279, [795, 560, 918, 645], None),
    ("fig_rev28.png", 279, [228, 708, 545, 815], None),
    ("fig_rev29.png", 280, [842, 68, 945, 218], None),
    ("fig_rev33.png", 280, [775, 585, 945, 685], None),
    ("fig_rev34.png", 280, [755, 702, 945, 795], None),
    ("fig_rev35.png", 280, [718, 815, 945, 948], None),
    ("fig_rev40.png", 281, [220, 670, 382, 795], None),
    ("fig_rev41.png", 281, [652, 180, 812, 268], None),
    ("fig_rev49.png", 282, [725, 600, 945, 764], None),
    # Investigation Task (p283)
    ("fig_inv_1.png", 283, [448, 208, 918, 392], None),
    ("fig_inv_2.png", 283, [522, 442, 912, 582], None),
    ("fig_inv_3.png", 283, [522, 598, 912, 712], None),
    ("fig_inv_4.png", 283, [708, 735, 882, 838], None),
    # Concept Check 3 (p285)
    ("fig_cc3_1.png", 285, [720, 315, 895, 495], [[692, 438, 740, 490]]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox, erase_rects in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18, erase_rects=erase_rects)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch11"))

cb = ChapterBuilder(
    11,
    "11 Area and Volume (2)",
    "ch11",
    book_prefix="2B",
    book_name="教图 创新数学【教材 英文版】 2B",
    source_pdf=PDF_PATH,
)

# ==================== 11.01 Quick Drill (1 - 6) ====================
N = "11.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 242, "Quick Drill 1", "short_answer",
       "In the figure, $OPQ$ is a sector with centre $O$. $OQ = 9\\text{ cm}$ and $\\angle POQ = 60^\\circ$. Find $\\widehat{PQ}$. (Leave the answer in terms of $\\pi$.)",
       "$3\\pi\\text{ cm}$", figure="fig_qd1.png", answer_page=286)
cb.add(K, N, 2, 251, "Quick Drill 2", "short_answer",
       "Find the area of each of the following circles. (Give the answers correct to 3 significant figures.)\n(a) A circle of radius $3\\text{ cm}$\n(b) A circle of diameter $14\\text{ cm}$",
       "(a) $28.3\\text{ cm}^2$  (b) $154\\text{ cm}^2$", answer_page=286)
cb.add(K, N, 3, 254, "Quick Drill 3", "short_answer",
       "In the figure, $OPQ$ is a sector with centre $O$. $OQ = 8\\text{ cm}$ and $\\angle POQ = 45^\\circ$. Find the area of the sector. (Leave the answer in terms of $\\pi$.)",
       "$8\\pi\\text{ cm}^2$", figure="fig_qd3.png", answer_page=286)
cb.add(K, N, 4, 262, "Quick Drill 4", "short_answer",
       "Find the volume of a cylinder with base radius $8\\text{ cm}$ and height $12\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$768\\pi\\text{ cm}^3$", answer_page=286)
cb.add(K, N, 5, 266, "Quick Drill 5", "short_answer",
       "Find the curved surface area of a cylinder with base radius $3\\text{ cm}$ and height $10\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$60\\pi\\text{ cm}^2$", figure="fig_qd5.png", answer_page=286)
cb.add(K, N, 6, 266, "Quick Drill 6", "short_answer",
       "Find the total surface area of a cylinder with base radius $8\\text{ cm}$ and height $12\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$320\\pi\\text{ cm}^2$", answer_page=286)

# ==================== 11.02 Test Yourself (1 - 6) ====================
N = "11.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 242, "Test Yourself 1", "short_answer",
       "In the figure, $O$ is the centre of the circle. $OA = 6\\text{ cm}$ and $\\angle AOB = 120^\\circ$. (Leave the answers in terms of $\\pi$.)\n(a) Find $\\widehat{ACB}$.\n(b) Find $\\widehat{ADB}$.",
       "(a) $4\\pi\\text{ cm}$  (b) $8\\pi\\text{ cm}$", figure="fig_ty1.png", answer_page=286)
cb.add(K, N, 2, 251, "Test Yourself 2", "short_answer",
       "Find the area of each of the following circles. (Give the answers correct to 3 significant figures.)\n(a) A circle of radius $5\\text{ cm}$\n(b) A circle of diameter $12\\text{ cm}$",
       "(a) $78.5\\text{ cm}^2$  (b) $113\\text{ cm}^2$", answer_page=286)
cb.add(K, N, 3, 254, "Test Yourself 3", "short_answer",
       "In the figure, $OAB$ is a sector with centre $O$. $OA = 15\\text{ cm}$ and $\\angle AOB = 96^\\circ$. Find the area of the sector. (Leave the answer in terms of $\\pi$.)",
       "$60\\pi\\text{ cm}^2$", figure="fig_ty3.png", answer_page=286)
cb.add(K, N, 4, 262, "Test Yourself 4", "short_answer",
       "Find the volume of a cylinder with base radius $3\\text{ cm}$ and height $8\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$72\\pi\\text{ cm}^3$", answer_page=286)
cb.add(K, N, 5, 266, "Test Yourself 5", "short_answer",
       "Find the curved surface area of a cylinder with base radius $2\\text{ cm}$ and height $5\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$20\\pi\\text{ cm}^2$", answer_page=286)
cb.add(K, N, 6, 266, "Test Yourself 6", "short_answer",
       "Find the total surface area of a cylinder with base radius $3\\text{ cm}$ and height $8\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$66\\pi\\text{ cm}^2$", answer_page=286)

# ==================== 11.03 Classwork (11.1 - 11.20) ====================
N = "11.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 236, "Classwork 11.1", "short_answer",
       "The circumference of a circle is $83\\text{ cm}$. Find its diameter. (Give the answer correct to the nearest $0.1\\text{ cm}$.)",
       "$26.4\\text{ cm}$", answer_page=286)
cb.add(K, N, 2, 237, "Classwork 11.2", "short_answer",
       "In the figure, $AC$ and $BC$ are the diameters of the larger semicircle and the smaller semicircle respectively. $AB = 6\\text{ cm}$ and $BC = 10\\text{ cm}$. Find the perimeter of the shaded region. (Give the answer correct to the nearest $0.01\\text{ cm}$.)",
       "$46.84\\text{ cm}$", figure="fig_cw11_2.png", answer_page=286)
cb.add(K, N, 3, 237, "Classwork 11.3", "short_answer",
       "The radius of a circus wheel is $28\\text{ cm}$. (Take $\\pi = \\frac{22}{7}$.)\n(a) Find the distance that the wheel covers in one revolution.\n(b) A clown rides on the wheel and travels for $8.8\\text{ m}$. How many revolutions does the wheel turn?",
       "(a) $176\\text{ cm}$  (b) $5$", answer_page=286)
cb.add(K, N, 4, 242, "Classwork 11.4", "short_answer",
       "In the figure, $OAB$ is a sector with centre $O$. $\\widehat{AB} = 3.6\\pi\\text{ cm}$ and $OB = 12\\text{ cm}$. Find $\\theta$.",
       "$54^\\circ$", figure="fig_cw11_4.png", answer_page=286)
cb.add(K, N, 5, 243, "Classwork 11.5", "short_answer",
       "In the figure, $OPQ$ is a sector with centre $O$ and $\\angle POQ = 90^\\circ$. If the perimeter of the sector $OPQ$ is $25\\text{ cm}$, find the radius of the sector, correct to 3 significant figures.",
       "$7.00\\text{ cm}$", figure="fig_cw11_5.png", answer_page=286)
cb.add(K, N, 6, 244, "Classwork 11.6", "short_answer",
       "In the figure, $OAB$ and $OCD$ are sectors with centre $O$. $\\widehat{AB} = 21\\pi\\text{ cm}$, $\\widehat{CD} = 28\\pi\\text{ cm}$ and $AC = 8\\text{ cm}$. Find $OA$.",
       "$24\\text{ cm}$", figure="fig_cw11_6.png", answer_page=286)
cb.add(K, N, 7, 251, "Classwork 11.7", "short_answer",
       "The area of a circle is $94\\text{ cm}^2$. Find its radius. (Give the answer correct to 3 significant figures.)",
       "$5.47\\text{ cm}$", answer_page=286)
cb.add(K, N, 8, 252, "Classwork 11.8", "short_answer",
       "In the figure, $ABCD$ is a rectangle of length $125\\text{ m}$. $AB$ and $CD$ are the diameters of the two semicircles respectively. Find the area of the shaded region. (Take $\\pi = 3.14$.)",
       "$10\\,326\\text{ m}^2$", figure="fig_cw11_8.png", answer_page=286)
cb.add(K, N, 9, 252, "Classwork 11.9", "short_answer",
       "In the figure, $O$ is the centre of the semicircle. Find the area of the shaded region, correct to 3 significant figures.",
       "$253\\text{ cm}^2$", figure="fig_cw11_9.png", answer_page=286)
cb.add(K, N, 10, 254, "Classwork 11.10", "short_answer",
       "In the figure, the radius and the area of the sector are $12\\text{ cm}$ and $26.4\\pi\\text{ cm}^2$ respectively. Find $\\theta$.",
       "$66^\\circ$", figure="fig_cw11_10.png", answer_page=286)
cb.add(K, N, 11, 254, "Classwork 11.11", "short_answer",
       "$OAB$ is a minor sector with centre $O$. The area of the sector is $67.5\\pi\\text{ cm}^2$ and $\\angle AOB = 75^\\circ$. Find the radius of the sector $OAB$.",
       "$18\\text{ cm}$", answer_page=286)
cb.add(K, N, 12, 255, "Classwork 11.12", "short_answer",
       "In the figure, $OPQ$ and $ORS$ are sectors with centre $O$. It is given that $\\angle POQ = 72^\\circ$, $\\widehat{PQ} = 6\\pi\\text{ cm}$ and $OP : PR = 2 : 3$.\n(a) Find $OP$.\n(b) Find the area of the sector $ORS$, correct to 3 significant figures.",
       "(a) $15\\text{ cm}$  (b) $884\\text{ cm}^2$", figure="fig_cw11_12.png", answer_page=286)
cb.add(K, N, 13, 256, "Classwork 11.13", "short_answer",
       "In the figure, $OPQ$ is a sector with centre $O$. $PH \\perp OQ$, $OP = 14\\text{ cm}$ and $\\angle POQ = 45^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $PH$.\n(b) Find the area of the shaded region.",
       "(a) $9.90\\text{ cm}$  (b) $28.0\\text{ cm}^2$", figure="fig_cw11_13.png", answer_page=286)
cb.add(K, N, 14, 256, "Classwork 11.14", "short_answer",
       "In the figure, $ABDC$ is a garden. $OAB$ and $OCD$ are sectors with centre $O$. $\\angle COD = 135^\\circ$, $OB = 15\\text{ m}$ and $BD = 5\\text{ m}$.\n(a) Find the area of the garden, correct to 3 significant figures.\n(b) The cost of planting the garden is $\\$95/\\text{m}^2$. Is it possible that the planting cost of the garden is less than $\\$20\\,000$? Explain your answer.",
       "(a) $206\\text{ m}^2$  (b) Yes", figure="fig_cw11_14.png", answer_page=286)
cb.add(K, N, 15, 263, "Classwork 11.15", "short_answer",
       "The height and the volume of a cylinder are $5\\text{ cm}$ and $5000\\text{ cm}^3$ respectively. Find the base radius of the cylinder. (Give the answer correct to 3 significant figures.)",
       "$17.8\\text{ cm}$", answer_page=286)
cb.add(K, N, 16, 263, "Classwork 11.16", "short_answer",
       "In the figure, the water pipe is $1.8\\text{ m}$ long. The inner base diameter and the thickness of the water pipe are $6.4\\text{ cm}$ and $0.4\\text{ cm}$ respectively. (Give the answers correct to 3 significant figures.)\n(a) Find the volume of the material required to produce the pipe.\n(b) If the cost of the material is $\\$0.03/\\text{cm}^3$, find the cost of the material in producing the pipe.",
       "(a) $1540\\text{ cm}^3$  (b) $\\$46.1$", figure="fig_cw11_16.png", answer_page=286)
cb.add(K, N, 17, 264, "Classwork 11.17", "short_answer",
       "The figure shows a cylindrical glass container with some water. 9 identical cylindrical blocks are totally immersed in the water. The ratio of the base radius of each block to the base radius of the container is $1 : 3$. The height of each block is $2\\text{ cm}$. Let $r\\text{ cm}$ be the base radius of each block.\n(a) Express the total volume of the 9 blocks in terms of $\\pi$ and $r$.\n(b) A student claims that the rise in the water level is the same as the height of each block. Do you agree? Explain your answer.",
       "(a) $18\\pi r^2\\text{ cm}^3$  (b) Yes", figure="fig_cw11_17.png", answer_page=286)
cb.add(K, N, 18, 266, "Classwork 11.18", "short_answer",
       "The base diameter and the total surface area of a cylinder are $14\\text{ cm}$ and $350\\pi\\text{ cm}^2$ respectively. Find the height of the cylinder.",
       "$18\\text{ cm}$", answer_page=286)
cb.add(K, N, 19, 267, "Classwork 11.19", "short_answer",
       "A cylindrical hole of base radius $5\\text{ cm}$ is drilled vertically through a wooden cube of side $12\\text{ cm}$. Find the volume and the total surface area of the remaining wood, correct to 3 significant figures.",
       "Volume $= 786\\text{ cm}^3$, total surface area $= 1080\\text{ cm}^2$", figure="fig_cw11_19.png", answer_page=286)
cb.add(K, N, 20, 267, "Classwork 11.20", "short_answer",
       "A large solid metal cylinder of base radius $6\\text{ cm}$ and height $14\\text{ cm}$ is melted and recast into seven identical small cylinders. The height of each small cylinder is $18\\text{ cm}$.\n(a) Find the base radius of each small cylinder.\n(b) Find the total surface area of each small cylinder in terms of $\\pi$.",
       "(a) $2\\text{ cm}$  (b) $80\\pi\\text{ cm}^2$", answer_page=286)

# ==================== 11.04 Concept Check (1 - 6) ====================
N = "11.04 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 236, "Concept Check 1 Q1", "short_answer",
       "Find the circumference of the circle with diameter $8\\text{ cm}$. Leave the answer in terms of $\\pi$.",
       "$8\\pi\\text{ cm}$", figure="fig_cc1_1.png", answer_page=286)
cb.add(K, N, 2, 236, "Concept Check 1 Q2", "short_answer",
       "Find the circumference of the circle with radius $2.5\\text{ mm}$. Leave the answer in terms of $\\pi$.",
       "$5\\pi\\text{ mm}$", figure="fig_cc1_2.png", answer_page=286)
cb.add(K, N, 3, 240, "Concept Check 2 Q1", "short_answer",
       "Determine whether the marked angle $x$ is the angle of the sector.",
       "Yes", figure="fig_cc2_1.png", answer_page=286)
cb.add(K, N, 4, 240, "Concept Check 2 Q2", "short_answer",
       "Determine whether the marked angle $\\theta$ is the angle of the sector.",
       "No", figure="fig_cc2_2.png", answer_page=286)
cb.add(K, N, 5, 285, "Concept Check 3 Q1", "short_answer",
       "In the figure, $PQ$ is a side of an inscribed regular $n$-sided polygon in a circle of centre $O$ with a radius of $1$ unit. $PR$ and $RQ$ are two sides of the inscribed regular $2n$-sided polygon. $OP = OQ = OR = 1$, $QM = PM = \\frac{1}{2}PQ = \\frac{L_n}{2}$, $PR = QR = L_{2n}$ and $\\angle OMQ = 90^\\circ$.\n(a) (i) Consider $\\triangle MOQ$. Express $OM$ in terms of $L_n$.\n(ii) Hence, prove that $MR = 1 - \\sqrt{1 - \\frac{L_n^2}{4}}$.\n(b) Consider $\\triangle MQR$. Prove that $L_{2n} = \\sqrt{\\frac{L_n^2}{4} + \\left(1 - \\sqrt{1 - \\frac{L_n^2}{4}}\\right)^2}$.",
       "(a) (i) $\\sqrt{1 - \\frac{L_n^2}{4}}$  (ii) Proof  (b) Proof", figure="fig_cc3_1.png", answer_page=286)
cb.add(K, N, 6, 285, "Concept Check 3 Q2", "short_answer",
       "Using formulas (1) $A_{2n} = \\frac{n}{2}L_n$ and (2) $L_{2n} = \\sqrt{\\frac{L_n^2}{4} + \\left(1 - \\sqrt{1 - \\frac{L_n^2}{4}}\\right)^2}$:\n(a) Write down the value of $L_6$.\n(b) Actually, Liu Hui could start from a regular polygon of any number of sides, such as $n = 4$, which gives a square. What is the advantage to start from $n = 6$?\n(c) Find an approximation of $\\pi$ by calculating $A_{24}$, correct to 4 decimal places. [Hint: Find $L_{12}$ from $L_6$ by using (2) first. Then, find $A_{24}$ from $L_{12}$ by using (1).]\n(d) Find an approximation of $\\pi$ by calculating $A_{48}$, correct to 4 decimal places.",
       "(a) $1$  (b) It is easy to find $L_6$.  (c) $3.1058$  (d) $3.1326$", answer_page=286)

# ==================== 11.05 Discussion Corner (1 - 3) ====================
N = "11.05 Discussion Corner"
K = "discussion_corner"
cb.add(K, N, 1, 238, "Discussion Corner 1 Q1", "short_answer",
       "In each of the following cases, find the circumference of a circle with radius $50\\text{ cm}$. (Give the answers correct to the nearest $0.000\\,001\\text{ cm}$ if necessary.)\n(a) Take $\\pi = 3.14$.\n(b) Use the value of $\\pi$ in the calculator.\n(c) Take $\\pi = \\frac{22}{7}$.",
       "(a) $314\\text{ cm}$  (b) $314.159\\,265\\text{ cm}$  (c) $314.285\\,714\\text{ cm}$", answer_page=286)
cb.add(K, N, 2, 238, "Discussion Corner 1 Q2", "short_answer",
       "Find the following values, correct to the nearest $0.000\\,001\\text{ cm}$.\n(a) The difference of subtracting the result in Q1(a) from the result in Q1(b)\n(b) The difference of subtracting the result in Q1(b) from the result in Q1(c)",
       "(a) $0.159\\,265\\text{ cm}$  (b) $0.126\\,449\\text{ cm}$", answer_page=286)
cb.add(K, N, 3, 238, "Discussion Corner 1 Q3", "short_answer",
       "Among $3.14$ and $\\frac{22}{7}$, when finding the circumference of a circle, we may take $\\pi = \\_\\_\\_$ in order to obtain a result with a smaller error.",
       "$\\frac{22}{7}$", answer_page=286)

# ==================== 11.06 Consolidation (1 - 28) ====================
N = "11.06 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 239, "Consolidation 1 Q1", "short_answer",
       "Find the circumference of a circle with radius $9.5\\text{ cm}$. Leave the answer in terms of $\\pi$.",
       "$19\\pi\\text{ cm}$", answer_page=286)
cb.add(K, N, 2, 239, "Consolidation 1 Q2", "short_answer",
       "A wire is bent into a square of side $15.7\\text{ cm}$. It is then bent into a circle. Find the diameter of the circle. (Take $\\pi = 3.14$.)",
       "$20\\text{ cm}$", answer_page=286)
cb.add(K, N, 3, 239, "Consolidation 1 Q3", "short_answer",
       "In each of the following figures, all curves are semicircles. Find the perimeter of the shaded region. (Give the answers correct to the nearest $0.1\\text{ cm}$.)\n(a) Square $ABCD$ of side $9\\text{ cm}$ with semicircles on opposite sides.\n(b) Large semicircle with diameter $8 + 2 + 2 = 12\\text{ cm}$ and a smaller semicircle of diameter $8\\text{ cm}$ on top.",
       "(a) $46.3\\text{ cm}$  (b) $35.4\\text{ cm}$", figure=["fig_con1_3a.png", "fig_con1_3b.png"], answer_page=286)
cb.add(K, N, 4, 239, "Consolidation 1 Q4", "short_answer",
       "Which of the following figures has a larger perimeter? Show your workings.",
       "The same", figure="fig_con1_4.png", answer_page=286)
cb.add(K, N, 5, 239, "Consolidation 1 Q5", "short_answer",
       "The radii of the front wheel and the rear wheel of a circus bicycle are $36\\text{ cm}$ and $24\\text{ cm}$ respectively. (Take $\\pi = 3.14$.)\n(a) Find the distance travelled by the bicycle when the front wheel makes $20$ revolutions.\n(b) When the front wheel of the bicycle makes $20$ revolutions, find the number of revolutions that the rear wheel makes.",
       "(a) $4521.6\\text{ cm}$  (b) $30$", figure="fig_con1_5.png", answer_page=286)

cb.add(K, N, 6, 245, "Consolidation 2 Q1", "short_answer",
       "Find $\\widehat{AB}$ in each of the following figures. (Leave the answers in terms of $\\pi$.)\n(a) Sector $OAB$ with radius $11\\text{ cm}$ and $\\angle AOB = 72^\\circ$.\n(b) Major sector with radius $9\\text{ cm}$ and minor angle $60^\\circ$.",
       "(a) $4.4\\pi\\text{ cm}$  (b) $15\\pi\\text{ cm}$", figure=["fig_con2_1a.png", "fig_con2_1b.png"], answer_page=286)
cb.add(K, N, 7, 245, "Consolidation 2 Q2", "short_answer",
       "$OAB$ is a minor sector with centre $O$. $\\widehat{AB} = 39.25\\text{ cm}$ and $\\angle AOB = 125^\\circ$. Find $OA$. (Take $\\pi = 3.14$.)",
       "$18\\text{ cm}$", answer_page=286)
cb.add(K, N, 8, 245, "Consolidation 2 Q3", "short_answer",
       "$\\widehat{PQ}$ is an arc on a circle. The length of $\\widehat{PQ}$ is $\\frac{4}{9}$ of the circumference of the circle. Find the angle at the centre subtended by $\\widehat{PQ}$.",
       "$160^\\circ$", answer_page=286)
cb.add(K, N, 9, 245, "Consolidation 2 Q4", "short_answer",
       "In the figure, $OACB$ is a sector with centre $O$. $M$ is the mid-point of $AB$. $OA = OB = 6\\text{ cm}$ and $\\angle AOB = 64^\\circ$.\n(a) Write down the size of $\\angle OAM$.\n(b) By considering $\\triangle OAM$, find $AM$, correct to 3 significant figures.\n(c) Find the perimeter of the shaded region, correct to 3 significant figures.",
       "(a) $58^\\circ$  (b) $3.18\\text{ cm}$  (c) $13.1\\text{ cm}$", figure="fig_con2_4.png", answer_page=286)
cb.add(K, N, 10, 245, "Consolidation 2 Q5", "short_answer",
       "In the figure, $OPS$ and $OQR$ are sectors with centre $O$. $OP : PQ = 2 : 1$.\n(a) If $OP = 16\\text{ cm}$, find $OQ$.\n(b) If $\\widehat{PS} = 4\\pi\\text{ cm}$, find $\\widehat{QR}$. (Leave the answer in terms of $\\pi$.)",
       "(a) $24\\text{ cm}$  (b) $6\\pi\\text{ cm}$", figure="fig_con2_5.png", answer_page=286)

cb.add(K, N, 11, 253, "Consolidation 3 Q1", "short_answer",
       "Find the area of a semicircle with radius $11\\text{ cm}$. Leave the answer in terms of $\\pi$.",
       "$60.5\\pi\\text{ cm}^2$", answer_page=286)
cb.add(K, N, 12, 253, "Consolidation 3 Q2", "short_answer",
       "The circumference of a circle is $36\\pi\\text{ cm}$.\n(a) Find the radius of the circle.\n(b) Find the area of the circle in terms of $\\pi$.",
       "(a) $18\\text{ cm}$  (b) $324\\pi\\text{ cm}^2$", answer_page=286)
cb.add(K, N, 13, 253, "Consolidation 3 Q3", "short_answer",
       "The area of a semicircle is $245.5\\text{ cm}^2$. Find the diameter of the semicircle, correct to 3 significant figures.",
       "$25.0\\text{ cm}$", answer_page=286)
cb.add(K, N, 14, 253, "Consolidation 3 Q4", "short_answer",
       "In the figure, the centres of 4 identical circles are at the vertices of a square of side length $20\\text{ cm}$. Find the perimeter and the area of the shaded region. (Take $\\pi = 3.14$.)",
       "Perimeter $= 123.36\\text{ cm}$; Area $= 550.72\\text{ cm}^2$", figure="fig_con3_4.png", answer_page=286)

cb.add(K, N, 15, 257, "Consolidation 4 Q1", "short_answer",
       "Find the area of each of the following sectors. (Leave the answers in terms of $\\pi$.)\n(a) Sector $OAB$ with radius $11\\text{ cm}$ and $\\angle AOB = 72^\\circ$.\n(b) Major sector with radius $9\\text{ cm}$ and minor angle $60^\\circ$.",
       "(a) $24.2\\pi\\text{ cm}^2$  (b) $67.5\\pi\\text{ cm}^2$", figure=["fig_con4_1a.png", "fig_con4_1b.png"], answer_page=286)
cb.add(K, N, 16, 257, "Consolidation 4 Q2", "short_answer",
       "$OPQ$ is a major sector with centre $O$. The area of the sector is $320.28\\text{ cm}^2$ and $\\angle POQ = 105^\\circ$. Find $OP$. (Take $\\pi = 3.14$.)",
       "$12\\text{ cm}$", answer_page=286)
cb.add(K, N, 17, 257, "Consolidation 4 Q3", "short_answer",
       "$OCD$ is a sector with centre $O$. The area of the sector is $37.5\\pi\\text{ cm}^2$ and $OC = 10\\text{ cm}$.\n(a) Find $\\angle COD$.\n(b) Find the perimeter of the sector. (Leave the answer in terms of $\\pi$.)",
       "(a) $135^\\circ$  (b) $(7.5\\pi + 20)\\text{ cm}$", answer_page=286)
cb.add(K, N, 18, 257, "Consolidation 4 Q4", "short_answer",
       "In the figure, $OACB$ is a sector with centre $O$. $OH \\perp AB$, $OA = 12\\text{ cm}$ and $\\angle OAB = 18^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find the area of the sector $OACB$.\n(b) By considering $\\triangle OAH$, find $OH$.\n(c) Find the area of the shaded region.",
       "(a) $181\\text{ cm}^2$  (b) $3.71\\text{ cm}$  (c) $139\\text{ cm}^2$", figure="fig_con4_4.png", answer_page=286)

cb.add(K, N, 19, 264, "Consolidation 5 Q1", "short_answer",
       "Find the volume of a cylinder with base diameter $16\\text{ cm}$ and height $10\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$640\\pi\\text{ cm}^3$", answer_page=286)
cb.add(K, N, 20, 264, "Consolidation 5 Q2", "short_answer",
       "The base radius and the volume of a cylinder are $7.8\\text{ cm}$ and $2485\\text{ cm}^3$ respectively. Find the height of the cylinder, correct to 3 significant figures.",
       "$13.0\\text{ cm}$", answer_page=286)
cb.add(K, N, 21, 264, "Consolidation 5 Q3", "short_answer",
       "The inner radius of a water pipe is $2\\text{ cm}$. Water flows through the pipe continuously at a speed of $0.3\\text{ m/s}$. Find the volume of water flowing through the pipe in $3$ minutes, correct to 2 significant figures.",
       "$68\\,000\\text{ cm}^3$ (or $0.068\\text{ m}^3$)", answer_page=286)
cb.add(K, N, 22, 264, "Consolidation 5 Q4", "short_answer",
       "The base radius of a cylindrical container is $8\\text{ cm}$. It contains $384\\pi\\text{ cm}^3$ of water. A cylindrical rod of base diameter $8\\text{ cm}$ is then placed vertically into the container as shown in the figure.\n(a) Let $h\\text{ cm}$ be the height of the new water level. Express the volume of the part of the rod under water in terms of $h$. (Leave the answer in terms of $\\pi$.)\n(b) Find the height of the new water level.",
       "(a) $16h\\pi\\text{ cm}^3$  (b) $8\\text{ cm}$", figure="fig_con5_4.png", answer_page=286)

cb.add(K, N, 23, 268, "Consolidation 6 Q1", "short_answer",
       "The base area and the height of a cylinder are $9\\pi\\text{ cm}^2$ and $9\\text{ cm}$ respectively.\n(a) Find the base radius of the cylinder.\n(b) Find the curved surface area of the cylinder. (Leave the answer in terms of $\\pi$.)",
       "(a) $3\\text{ cm}$  (b) $54\\pi\\text{ cm}^2$", answer_page=286)
cb.add(K, N, 24, 268, "Consolidation 6 Q2", "short_answer",
       "Find the total surface area of a cylinder with base diameter $16\\text{ cm}$ and height $10\\text{ cm}$. (Leave the answer in terms of $\\pi$.)",
       "$288\\pi\\text{ cm}^2$", answer_page=286)
cb.add(K, N, 25, 268, "Consolidation 6 Q3", "short_answer",
       "The height and the curved surface area of a cylinder are $13\\text{ cm}$ and $104\\pi\\text{ cm}^2$ respectively. Find the base radius of the cylinder.",
       "$4\\text{ cm}$", answer_page=286)
cb.add(K, N, 26, 268, "Consolidation 6 Q4", "short_answer",
       "The base area of a cylinder is $283.5\\text{ cm}^2$. (Give the answers correct to 3 significant figures.)\n(a) Find the base radius of the cylinder.\n(b) The total surface area of the cylinder is $1331\\text{ cm}^2$. Find the height of the cylinder.",
       "(a) $9.50\\text{ cm}$  (b) $12.8\\text{ cm}$", answer_page=286)
cb.add(K, N, 27, 268, "Consolidation 6 Q5", "short_answer",
       "Complete the following table for cylinders. (Leave the answers in terms of $\\pi$ if necessary.)\n(a) Base radius $= 8\\text{ cm}$, Height $= 5\\text{ cm}$. Find Base area, Curved surface area and Total surface area.\n(b) Height $= 4\\text{ m}$, Base area $= 16\\pi\\text{ m}^2$. Find Base radius, Curved surface area and Total surface area.\n(c) Base radius $= 10\\text{ mm}$, Curved surface area $= 500\\pi\\text{ mm}^2$. Find Height, Base area and Total surface area.\n(d) Height $= 12\\text{ cm}$, Curved surface area $= 72\\pi\\text{ cm}^2$. Find Base radius, Base area and Total surface area.",
       "(a) $64\\pi\\text{ cm}^2$, $80\\pi\\text{ cm}^2$, $208\\pi\\text{ cm}^2$  (b) $4\\text{ m}$, $32\\pi\\text{ m}^2$, $64\\pi\\text{ m}^2$  (c) $25\\text{ mm}$, $100\\pi\\text{ mm}^2$, $700\\pi\\text{ mm}^2$  (d) $3\\text{ cm}$, $9\\pi\\text{ cm}^2$, $90\\pi\\text{ cm}^2$", answer_page=286)
cb.add(K, N, 28, 268, "Consolidation 6 Q6", "short_answer",
       "The base radius of a cylindrical container is $6\\text{ cm}$. It contains $252\\pi\\text{ cm}^3$ of water.\n(a) Find the height of the water level.\n(b) $54\\pi\\text{ cm}^3$ of water is now pumped away from the container. Find the decrease in the curved surface area of the container which is in contact with water. (Leave the answer in terms of $\\pi$.)",
       "(a) $7\\text{ cm}$  (b) $18\\pi\\text{ cm}^2$", answer_page=286)

# ==================== 11.07 Exercise 11.1 (1 - 39) ====================
N = "11.07 Exercise 11.1"
K = "ex11_1"
ex111_data = [
    (1, 246, "Complete the following table for circles. (Leave the answers in terms of $\\pi$ if necessary.)\n(a) Radius $= 5\\text{ cm}$. Find Diameter and Circumference.\n(b) Diameter $= 18\\text{ mm}$. Find Radius and Circumference.", "(a) Diameter $= 10\\text{ cm}$, Circumference $= 10\\pi\\text{ cm}$  (b) Radius $= 9\\text{ mm}$, Circumference $= 18\\pi\\text{ mm}$", None),
    (2, 246, "Find the arc length of a semicircle of radius $14\\text{ cm}$. (Leave the answer in terms of $\\pi$.)", "$14\\pi\\text{ cm}$", None),
    (3, 246, "The circumference of a circle is $14.7\\text{ m}$. Find its radius, correct to 3 significant figures.", "$2.34\\text{ m}$", None),
    (4, 246, "The circumference of a circle is $50\\text{ cm}$. Find its diameter, correct to the nearest $0.1\\text{ cm}$.", "$15.9\\text{ cm}$", None),
    (5, 246, "In the figure, all curves are semicircles. Find the perimeter of the shaded region. (Take $\\pi = 3.14$.)", "$56.54\\text{ cm}$", "fig_ex111_5.png"),
    (6, 246, "In the figure, all curves are semicircles. Find the perimeter of the shaded region. (Take $\\pi = 3.14$.)", "$82.24\\text{ cm}$", "fig_ex111_6.png"),
    (7, 246, "The radius of each wheel of a bicycle is $20\\text{ cm}$. Suppose that each wheel makes $48$ revolutions. Find the distance travelled by the bicycle in the unit m, correct to 3 significant figures.", "$60.3\\text{ m}$", None),
    (8, 246, "A farmer encloses his farm by building a circular fence. The radius of the farm is $60\\text{ m}$. The cost of building the fence is $\\$50/\\text{m}$. Find the cost of enclosing the farm, correct to the nearest $\\$10$.", "$\\$18\\,850$", None),
    (9, 246, "In the figure, find the arc length. (Leave the answer in terms of $\\pi$.)", "$2\\pi\\text{ cm}$", "fig_ex111_9.png"),
    (10, 246, "In the figure, find the arc length. (Leave the answer in terms of $\\pi$.)", "$28\\pi\\text{ mm}$", "fig_ex111_10.png"),
    (11, 246, "In the figure, find the arc length. (Leave the answer in terms of $\\pi$.)", "$16.15\\pi\\text{ cm}$", "fig_ex111_11.png"),
    (12, 246, "Complete the following table for sectors. (Leave the answers in terms of $\\pi$ if necessary.)\n(a) Radius $= 6\\text{ cm}$, Angle at the centre $= 60^\\circ$. Find Arc length.\n(b) Radius $= 28\\text{ m}$, Arc length $= 35\\pi\\text{ m}$. Find Angle at the centre.\n(c) Angle at the centre $= 162^\\circ$, Arc length $= 18\\pi\\text{ mm}$. Find Radius.", "(a) $2\\pi\\text{ cm}$  (b) $225^\\circ$  (c) $20\\text{ mm}$", None),
    (13, 247, "In the figure, $OXY$ is a sector with centre $O$. $\\widehat{XY} = 21\\pi\\text{ cm}$ and $OX = 15\\text{ cm}$. Find $\\theta$.", "$252^\\circ$", "fig_ex111_13.png"),
    (14, 247, "$OHK$ is a sector with centre $O$. $\\widehat{HK} = 17\\pi\\text{ cm}$ and $OH = 20\\text{ cm}$. Find $\\angle HOK$.", "$153^\\circ$", None),
    (15, 247, "In the figure, $OAB$ is a sector with centre $O$. $\\widehat{AB} = 8\\pi\\text{ cm}$ and $\\angle AOB = 75^\\circ$. Find the radius of the sector.", "$19.2\\text{ cm}$", "fig_ex111_15.png"),
    (16, 247, "$OEF$ is a minor sector with centre $O$. $\\widehat{EF} = 61\\text{ cm}$ and $\\angle EOF = 136^\\circ$. Find the radius of the sector, correct to 3 significant figures.", "$25.7\\text{ cm}$", None),
    (17, 247, "In the figure, find the perimeter of the sector. (Leave the answer in terms of $\\pi$.)", "$(4\\pi + 16)\\text{ cm}$", "fig_ex111_17.png"),
    (18, 247, "In the figure, find the perimeter of the sector. (Leave the answer in terms of $\\pi$.)", "$(12.5\\pi + 20)\\text{ cm}$", "fig_ex111_18.png"),
    (19, 247, "The figure shows a pendulum of length $10\\text{ cm}$. The small ball swings at an angle of $40^\\circ$. Find the distance travelled by the ball when it swings from point $A$ to point $B$, correct to 3 significant figures.", "$6.98\\text{ cm}$", "fig_ex111_19.png"),
    (20, 247, "The figure shows a clock. The length of the minute hand is $9\\text{ cm}$. Find the distance travelled by the tip of the minute hand from 10:10 p.m. to 10:30 p.m. (Leave the answer in terms of $\\pi$.)", "$6\\pi\\text{ cm}$", "fig_ex111_20.png"),
    (21, 247, "A paper fan is in the shape of a sector of radius $20\\text{ cm}$. The length of the outer arc is $49\\text{ cm}$ as shown in the figure. Find the angle at the centre $\\theta$, correct to the nearest degree.", "$140^\\circ$", "fig_ex111_21.png"),
    (22, 247, "A slice of pizza is in the shape of a sector of a circle. The angle at the centre and the arc length are $60^\\circ$ and $18.8\\text{ cm}$ respectively. Find the radius of the slice of pizza, correct to the nearest cm.", "$18\\text{ cm}$", None),
    (23, 248, "In the figure, all curves are semicircles or quarter circles. Find the perimeter of the shaded region. (Give the answer correct to 3 significant figures.)", "$62.1\\text{ cm}$", "fig_ex111_23.png"),
    (24, 248, "In the figure, all curves are semicircles or quarter circles. Find the perimeter of the shaded region. (Give the answer correct to 3 significant figures.)", "$55.7\\text{ cm}$", "fig_ex111_24.png"),
    (25, 248, "In the figure, all curves are semicircles or quarter circles. Find the perimeter of the shaded region. (Give the answer correct to 3 significant figures.)", "$29.7\\text{ cm}$", "fig_ex111_25.png"),
    (26, 248, "In the figure, all curves are semicircles or quarter circles. Find the perimeter of the shaded region. (Give the answer correct to 3 significant figures.)", "$38.8\\text{ cm}$", "fig_ex111_26.png"),
    (27, 248, "The diameter of each tyre of a private car is $40\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find the distance travelled by the car when the tyres complete one revolution.\n(b) The speed of the car is $60\\text{ km/h}$. Find the number of revolutions made by each tyre in one minute.", "(a) $126\\text{ cm}$ (or $1.26\\text{ m}$)  (b) $796$", None),
    (28, 248, "Refer to the Open Problem (p. 11.2). Suppose that the diameter of the Hong Kong Observation Wheel is $60\\text{ m}$. It takes about $15$ minutes to make one revolution. (Give the answers correct to 2 significant figures.)\n(a) Find the circumference of the wheel.\n(b) Find the average speed of each cabin of the wheel in the unit m/s.", "(a) $190\\text{ m}$  (b) $0.21\\text{ m/s}$", "fig_ex111_28.png"),
    (29, 248, "In the figure, a circle of radius $r\\text{ cm}$ passes through the four vertices of a square. The diagonals of the square pass through the centre $O$ of the circle. The area of the square is $45\\text{ cm}^2$. (Give the answers correct to 3 significant figures.)\n(a) Find the value of $r$.\n(b) Find the circumference of the circle.", "(a) $4.74$  (b) $29.8\\text{ cm}$", "fig_ex111_29.png"),
    (30, 248, "Mr. Lee wants to build a fence to enclose a garden as shown in the figure. (Give the answers correct to 3 significant figures.)\n(a) Find the perimeter of the garden.\n(b) If the cost of building the fence is $\\$84/\\text{m}$, find the cost of enclosing the garden.", "(a) $106\\text{ m}$  (b) $\\$8930$", "fig_ex111_30.png"),
    (31, 249, "In the figure, $OAB$ is a sector with centre $O$ and reflex $\\angle AOB = 215^\\circ$. If the perimeter of the sector $OAB$ is $74.8\\text{ cm}$, find the radius of the sector, correct to 3 significant figures.", "$13.0\\text{ cm}$", "fig_ex111_31.png"),
    (32, 249, "$OPQ$ is a minor sector with centre $O$ and $\\angle POQ = 83^\\circ$. If the perimeter of the sector $OPQ$ is $28.45\\text{ cm}$, find the radius of the sector, correct to 3 significant figures.", "$8.25\\text{ cm}$", None),
    (33, 249, "In the figure, find the perimeter of the shaded region. (Give the answer correct to 3 significant figures.)", "$56.5\\text{ cm}$", "fig_ex111_33.png"),
    (34, 249, "In the figure, find the perimeter of the shaded region. (Give the answer correct to 3 significant figures.)", "$108\\text{ cm}$", "fig_ex111_34.png"),
    (35, 249, "In the figure, $OAD$ and $OBC$ are sectors with centre $O$. $\\widehat{AD} = 9\\pi\\text{ cm}$, $\\widehat{BC} = 15\\pi\\text{ cm}$ and $OA = 12\\text{ cm}$. Find $AB$.", "$8\\text{ cm}$", "fig_ex111_35.png"),
    (36, 249, "In the figure, $OHK$ and $OMN$ are sectors with centre $O$. $\\widehat{HK} = 26\\pi\\text{ cm}$, $\\widehat{MN} = 39\\pi\\text{ cm}$ and $HM = 15\\text{ cm}$. Find $OH$.", "$30\\text{ cm}$", "fig_ex111_36.png"),
    (37, 249, "In the figure, $OAB$ and $OPQ$ are sectors with centre $O$. $\\widehat{AB} = 14\\pi\\text{ cm}$, $\\widehat{PQ} = 21\\pi\\text{ cm}$ and $\\angle POQ = 60^\\circ$. Find $AP$.", "$21\\text{ cm}$", "fig_ex111_37.png"),
    (38, 249, "In the figure, $OAB$ and $OPQ$ are sectors with centre $O$. $\\widehat{PQ} = 20\\pi\\text{ cm}$, $AP = 10\\text{ cm}$ and $\\angle POQ = 144^\\circ$. Find $\\widehat{AB}$. (Leave the answer in terms of $\\pi$.)", "$12\\pi\\text{ cm}$", "fig_ex111_38.png"),
    (39, 249, "In the figure, a circle with centre $O$ passes through the four vertices of the rectangle $ABCD$. The diagonals of $ABCD$ pass through $O$. Suppose that the dimensions of the rectangle are $24\\text{ cm} \\times 10\\text{ cm}$. Find the minor arc $\\widehat{AD}$, correct to the nearest $0.01\\text{ cm}$.", "$30.58\\text{ cm}$", "fig_ex111_39.png"),
]
for qn, pg, stem, ans, fig in ex111_data:
    cb.add(K, N, qn, pg, f"Ex 11.1 Q{qn}", "short_answer", stem, ans, figure=fig, answer_page=287)

# ==================== 11.08 Exercise 11.2 (1 - 37) ====================
N = "11.08 Exercise 11.2"
K = "ex11_2"
ex112_data = [
    (1, 258, "Find the area of the circle in the figure. (Leave the answer in terms of $\\pi$.)", "$100\\pi\\text{ cm}^2$", "fig_ex112_1.png"),
    (2, 258, "Find the area of the circle in the figure. (Leave the answer in terms of $\\pi$.)", "$64\\pi\\text{ mm}^2$", "fig_ex112_2.png"),
    (3, 258, "The radius of a circle is $7\\text{ cm}$. Find its area, correct to 3 significant figures.", "$154\\text{ cm}^2$", None),
    (4, 258, "The diameter of a circle is $15\\text{ cm}$. Find its area, correct to 3 significant figures.", "$177\\text{ cm}^2$", None),
    (5, 258, "The area of a circle is $120\\text{ cm}^2$. Find its radius, correct to 3 significant figures.", "$6.18\\text{ cm}$", None),
    (6, 258, "The area of a circle is $57\\text{ cm}^2$. Find its diameter, correct to 3 significant figures.", "$8.52\\text{ cm}$", None),
    (7, 258, "The arc length of a semicircle is $17\\pi\\text{ cm}$.\n(a) Find the radius of the semicircle.\n(b) Find the area of the semicircle in terms of $\\pi$.", "(a) $17\\text{ cm}$  (b) $144.5\\pi\\text{ cm}^2$", "fig_ex112_7.png"),
    (8, 258, "The area of a semicircle is $72\\pi\\text{ cm}^2$.\n(a) Find the radius of the semicircle.\n(b) Find the perimeter of the semicircle in terms of $\\pi$.", "(a) $12\\text{ cm}$  (b) $(12\\pi + 24)\\text{ cm}$", None),
    (9, 258, "In the figure, all curves are semicircles. Find the area of the shaded region. (Take $\\pi = 3.14$.)", "$82.24\\text{ cm}^2$", "fig_ex112_9.png"),
    (10, 258, "In the figure, all curves are semicircles. Find the area of the shaded region. (Take $\\pi = 3.14$.)", "$190.755\\text{ cm}^2$", "fig_ex112_10.png"),
    (11, 258, "The dimensions of a piece of paper are $28\\text{ cm} \\times 12\\text{ cm}$. Susan cuts the largest possible semicircle from the piece of paper such that the diameter lies on an edge of the piece of paper. Find the area of the semicircle, correct to 3 significant figures.", "$226\\text{ cm}^2$", "fig_ex112_11.png"),
    (12, 258, "A fountain is in the shape of a circle. The radius of the fountain is $10\\text{ m}$. A pavement of width $2\\text{ m}$ is constructed around the fountain. If the material cost of the pavement is $\\$28/\\text{m}^2$, find the cost of constructing the pavement, correct to the nearest $\\$10$.", "$\\$3870$", "fig_ex112_12.png"),
    (13, 259, "In the figure, find the area of the sector. (Leave the answer in terms of $\\pi$.)", "$50\\pi\\text{ cm}^2$", "fig_ex112_13.png"),
    (14, 259, "In the figure, find the area of the sector. (Leave the answer in terms of $\\pi$.)", "$35\\pi\\text{ mm}^2$", "fig_ex112_14.png"),
    (15, 259, "In the figure, find the area of the sector. (Leave the answer in terms of $\\pi$.)", "$42.048\\pi\\text{ cm}^2$", "fig_ex112_15.png"),
    (16, 259, "Complete the following table for sectors. (Leave the answers in terms of $\\pi$ if necessary.)\n(a) Radius $= 12\\text{ cm}$, Angle at the centre $= 75^\\circ$. Find Area of the sector.\n(b) Radius $= 9\\text{ m}$, Area of the sector $= 54\\pi\\text{ m}^2$. Find Angle at the centre.\n(c) Angle at the centre $= 144^\\circ$, Area of the sector $= 490\\pi\\text{ mm}^2$. Find Radius.", "(a) $30\\pi\\text{ cm}^2$  (b) $240^\\circ$  (c) $35\\text{ mm}$", None),
    (17, 259, "In the figure, the radius and the area of the sector are $10\\text{ cm}$ and $55\\pi\\text{ cm}^2$ respectively. Find $\\theta$.", "$198^\\circ$", "fig_ex112_17.png"),
    (18, 259, "The radius and the area of a sector are $20\\text{ cm}$ and $130\\pi\\text{ cm}^2$ respectively. Find the angle of the sector.", "$117^\\circ$", None),
    (19, 259, "$OAB$ is a minor sector with centre $O$. The area of the sector is $72.2\\pi\\text{ cm}^2$ and $\\angle AOB = 72^\\circ$. Find the radius of the sector.", "$19\\text{ cm}$", "fig_ex112_19.png"),
    (20, 259, "$OEF$ is a major sector with centre $O$. The area of the sector is $289\\text{ cm}^2$ and reflex $\\angle EOF = 255^\\circ$. Find the radius of the sector, correct to 3 significant figures.", "$11.4\\text{ cm}$", None),
    (21, 259, "In the figure, $OQR$ is a major sector with centre $O$. $\\widehat{QR} = 17.5\\pi\\text{ cm}$ and $\\angle QOR = 150^\\circ$.\n(a) Find the radius of the sector.\n(b) Find the area of the sector in terms of $\\pi$.", "(a) $15\\text{ cm}$  (b) $131.25\\pi\\text{ cm}^2$", "fig_ex112_21.png"),
    (22, 259, "$ODE$ is a minor sector with centre $O$. The area of the sector is $110\\pi\\text{ cm}^2$ and $\\angle DOE = 99^\\circ$.\n(a) Find the radius of the sector.\n(b) Find $\\widehat{DE}$ in terms of $\\pi$.", "(a) $20\\text{ cm}$  (b) $11\\pi\\text{ cm}$", None),
    (23, 260, "In the figure, find the area of the shaded region. (Leave the answer in terms of $\\pi$.)", "$64\\pi\\text{ cm}^2$", "fig_ex112_23.png"),
    (24, 260, "In the figure, find the area of the shaded region. (Leave the answer in terms of $\\pi$.)", "$(81 - 13.5\\pi)\\text{ cm}^2$", "fig_ex112_24.png"),
    (25, 260, "The figure shows the windscreen wiper of a car. The length of the wiper is $60\\text{ cm}$. The angle that the wiper turns is $160^\\circ$. Find the area that the wiper wipes, correct to 3 significant figures.", "$5030\\text{ cm}^2$", "fig_ex112_25.png"),
    (26, 260, "In the figure, the areas of the square $ABCD$ and the sector $OPQ$ are the same. Suppose that $AB = OP = 6\\text{ cm}$.\n(a) Express $\\frac{\\angle POQ}{360^\\circ}$ in terms of $\\pi$.\n(b) Find the difference between the perimeters of $ABCD$ and the sector $OPQ$.", "(a) $\\frac{1}{\\pi}$  (b) $0\\text{ cm}$", "fig_ex112_26.png"),
    (27, 260, "In the figure, all curves are semicircles or quarter circles. Find the area of the shaded region. (Give the answer correct to 3 significant figures.)", "$104\\text{ cm}^2$", "fig_ex112_27.png"),
    (28, 260, "In the figure, all curves are semicircles or quarter circles. Find the area of the shaded region. (Give the answer correct to 3 significant figures.)", "$34.5\\text{ cm}^2$", "fig_ex112_28.png"),
    (29, 260, "In the figure, $AB$, $AC$ and $BC$ are the diameters of the semicircles $ACB$, $APC$ and $BQC$ respectively. Find the total area of the two lunes.", "$96\\text{ cm}^2$", "fig_ex112_29.png"),
    (30, 260, "In the figure, 5 identical circles are enclosed by a rectangle of length $54\\text{ cm}$.\n(a) Find the width of the rectangle, correct to the nearest $0.01\\text{ cm}$.\n(b) Find the percentage of the area of the shaded region in the rectangle, correct to the nearest $0.01\\%$.", "(a) $33.59\\text{ cm}$  (b) $29.85\\%$", "fig_ex112_30.png"),
    (31, 261, "In the figure, $OAB$ and $OCD$ are sectors with centre $O$. It is given that $\\angle COD = 84^\\circ$, $\\widehat{AB} = 7\\pi\\text{ cm}$ and $OA : AC = 3 : 2$.\n(a) Find $OC$.\n(b) Find the area of sector $OCD$, correct to 3 significant figures.", "(a) $25\\text{ cm}$  (b) $458\\text{ cm}^2$", "fig_ex112_31.png"),
    (32, 261, "In the figure, $OPS$ and $OQR$ are sectors with centre $O$. It is given that $\\angle QOR = 36^\\circ$, $\\widehat{QR} = 11\\pi\\text{ cm}$ and $PQ = 20\\text{ cm}$.\n(a) Find $OP : PQ$.\n(b) Find the area of sector $OPS$ in terms of $\\pi$.", "(a) $7 : 4$  (b) $122.5\\pi\\text{ cm}^2$", "fig_ex112_32.png"),
    (33, 261, "In the figure, $OAB$ is a sector with centre $O$. $AP \\perp OB$, $OA = OB = 12\\text{ cm}$ and $\\angle AOB = 40^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find $AP$.\n(b) Find the area of the shaded region.", "(a) $7.71\\text{ cm}$  (b) $14.8\\text{ cm}^2$", "fig_ex112_33.png"),
    (34, 261, "In the figure, $OACB$ is a sector with centre $O$. $OA = OB = 16\\text{ cm}$ and $\\angle AOB = 48^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find the perpendicular distance of $B$ from $OA$.\n(b) Find the area of the shaded region.", "(a) $11.9\\text{ cm}$  (b) $12.1\\text{ cm}^2$", "fig_ex112_34.png"),
    (35, 261, "In the figure, $OAD$ and $OBC$ are sectors with centre $O$. $\\angle AOD = 54^\\circ$, $OA = 5\\text{ cm}$ and $AB = 6\\text{ cm}$.\n(a) Find the area of the shaded region, correct to 3 significant figures.\n(b) Joyce wants to use cardboard to make 200 paper fans in the shape of $ABCD$. The cost of cardboard is $\\$5/\\text{m}^2$. Is it possible that the total cost of cardboard used is less than $\\$4$? Explain your answer.", "(a) $45.2\\text{ cm}^2$  (b) No", "fig_ex112_35.png"),
    (36, 261, "Tina cuts the largest possible sector from a piece of paper in the shape of an equilateral triangle. Find the percentage of the area of the sector in the triangle, correct to the nearest $0.1\\%$.", "$90.7\\%$", "fig_ex112_36.png"),
    (37, 261, "In the figure, $PSR$ is a quarter circle. $C_1$ and $C_2$ are the centres of the two semicircles with diameters $PQ$ and $RU$ respectively. The two semicircles touch each other at $T$. Find the area of the shaded region, correct to 3 significant figures.", "$70.7\\text{ cm}^2$", "fig_ex112_37.png"),
]
for qn, pg, stem, ans, fig in ex112_data:
    cb.add(K, N, qn, pg, f"Ex 11.2 Q{qn}", "short_answer", stem, ans, figure=fig, answer_page=287)

# ==================== 11.09 Exercise 11.3 (1 - 38) ====================
N = "11.09 Exercise 11.3"
K = "ex11_3"
ex113_data = [
    (1, 269, "The base area and the height of a cylinder are $25\\pi\\text{ cm}^2$ and $16\\text{ cm}$ respectively. What is the volume of the cylinder? (Leave the answer in terms of $\\pi$.)", "$400\\pi\\text{ cm}^3$", "fig_ex113_1.png"),
    (2, 269, "The base circumference and the height of a cylinder are $12\\pi\\text{ cm}$ and $10\\text{ cm}$ respectively. What is the curved surface area of the cylinder? (Leave the answer in terms of $\\pi$.)", "$120\\pi\\text{ cm}^2$", "fig_ex113_2.png"),
    (3, 269, "Find the volume of the cylinder in the figure. (Leave the answer in terms of $\\pi$.)", "$128\\pi\\text{ cm}^3$", "fig_ex113_3.png"),
    (4, 269, "Find the volume of the cylinder in the figure. (Leave the answer in terms of $\\pi$.)", "$175\\pi\\text{ mm}^3$", "fig_ex113_4.png"),
    (5, 269, "Find the volume of a cylinder with base radius $4\\text{ cm}$ and height $10\\text{ cm}$. (Leave the answer in terms of $\\pi$.)", "$160\\pi\\text{ cm}^3$", None),
    (6, 269, "The base diameter and the height of a $\\$5$ coin are $27\\text{ mm}$ and $3.3\\text{ mm}$ respectively. Find the volume of a $\\$5$ coin, correct to 3 significant figures.", "$1890\\text{ mm}^3$", "fig_ex113_6.png"),
    (7, 269, "The base radius and the volume of a cylinder are $5\\text{ m}$ and $100\\pi\\text{ m}^3$ respectively. Find the height of the cylinder.", "$4\\text{ m}$", None),
    (8, 269, "The base diameter of a cylindrical container is $17\\text{ cm}$. $1044\\text{ cm}^3$ of water is poured into the container. Find the height of the water level, correct to the nearest $0.1\\text{ cm}$.", "$4.6\\text{ cm}$", "fig_ex113_8.png"),
    (9, 269, "The height and the volume of a cylinder are $17\\text{ cm}$ and $1675\\text{ cm}^3$ respectively. Find the base radius of the cylinder, correct to 3 significant figures.", "$5.60\\text{ cm}$", None),
    (10, 269, "The height and the volume of a cylinder are $21\\text{ cm}$ and $5344\\text{ cm}^3$ respectively. Find the base diameter of the cylinder, correct to the nearest cm.", "$18\\text{ cm}$", None),
    (11, 270, "A copper wire of length $1\\text{ m}$ is in the shape of a cylinder. The base radius of the wire is $0.9\\text{ mm}$.\n(a) Find the volume of the wire, correct to the nearest $0.001\\text{ cm}^3$.\n(b) Find the weight of the copper wire, correct to the nearest $0.1\\text{ g}$. [It is given that each $\\text{cm}^3$ of copper weighs $8.96\\text{ g}$.]", "(a) $2.545\\text{ cm}^3$  (b) $22.8\\text{ g}$", None),
    (12, 270, "The cost of plastic is $\\$0.02/\\text{cm}^3$. A factory produces 3000 small plastic cylinders of base radius $8\\text{ mm}$ and height $5\\text{ cm}$. Find the total cost of the plastic used, correct to the nearest $\\$10$.", "$\\$600$", None),
    (13, 270, "Find the curved surface area of the cylinder in the figure. (Leave the answer in terms of $\\pi$.)", "$28\\pi\\text{ cm}^2$", "fig_ex113_13.png"),
    (14, 270, "Find the curved surface area of the cylinder in the figure. (Leave the answer in terms of $\\pi$.)", "$160\\pi\\text{ mm}^2$", "fig_ex113_14.png"),
    (15, 270, "Find the total surface area of the cylinder in the figure. (Leave the answer in terms of $\\pi$.)", "$252\\pi\\text{ cm}^2$", "fig_ex113_15.png"),
    (16, 270, "Find the total surface area of the cylinder in the figure. (Leave the answer in terms of $\\pi$.)", "$144\\pi\\text{ cm}^2$", "fig_ex113_16.png"),
    (17, 270, "The base diameter and the height of a cylinder are $12\\text{ cm}$ and $16\\text{ cm}$ respectively. (Leave the answers in terms of $\\pi$.)\n(a) Find the volume of the cylinder.\n(b) Find the curved surface area of the cylinder.", "(a) $576\\pi\\text{ cm}^3$  (b) $192\\pi\\text{ cm}^2$", "fig_ex113_17.png"),
    (18, 270, "The base area and the height of a cylinder are $78.5\\text{ cm}^2$ and $11\\text{ cm}$ respectively.\n(a) Find the volume of the cylinder.\n(b) Find the total surface area of the cylinder, correct to the nearest $0.1\\text{ cm}^2$.", "(a) $863.5\\text{ cm}^3$  (b) $502.5\\text{ cm}^2$", None),
    (19, 270, "The base diameter and the total surface area of a cylinder are $12\\text{ cm}$ and $252\\pi\\text{ cm}^2$ respectively. Find the height of the cylinder.", "$15\\text{ cm}$", None),
    (20, 270, "The base area and the total surface area of a cylinder are $88\\text{ cm}^2$ and $728\\text{ cm}^2$ respectively. Find the height of the cylinder, correct to 3 significant figures.", "$16.6\\text{ cm}$", None),
    (21, 271, "The height and the volume of a cylinder are $13\\text{ cm}$ and $468\\pi\\text{ cm}^3$ respectively.\n(a) Find the base radius of the cylinder.\n(b) Find the total surface area of the cylinder in terms of $\\pi$.", "(a) $6\\text{ cm}$  (b) $228\\pi\\text{ cm}^2$", None),
    (22, 271, "The base radius and the total surface area of a cylinder are $8\\text{ cm}$ and $432\\pi\\text{ cm}^2$ respectively.\n(a) Find the height of the cylinder.\n(b) Find the volume of the cylinder in terms of $\\pi$.", "(a) $19\\text{ cm}$  (b) $1216\\pi\\text{ cm}^3$", None),
    (23, 271, "Referring to the cylindrical container in the figure, find the total area of the wet surfaces of the container, correct to the nearest $\\text{cm}^2$.", "$377\\text{ cm}^2$", "fig_ex113_23.png"),
    (24, 271, "Susan cuts a rectangle and two identical circles from a piece of paper as shown in the figure to make a cylinder. The dimensions of the piece of paper are $40\\text{ cm} \\times 30\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find the radius of each circle.\n(b) Find the total surface area of the cylinder.", "(a) $4.77\\text{ cm}$  (b) $770\\text{ cm}^2$", "fig_ex113_24.png"),
    (25, 271, "The length and the inner radius of a water pipe are $5\\text{ m}$ and $6\\text{ cm}$ respectively. Water flows through the pipe continuously at a speed of $0.5\\text{ m/s}$. Find the volume of water flowing through the pipe in one minute, correct to 3 significant figures.", "$339\\,000\\text{ cm}^3$ (or $0.339\\text{ m}^3$)", None),
    (26, 271, "The base radii of two cylinders $P$ and $Q$ are in the ratio $1 : 2$. The heights of the two cylinders are in the ratio $2 : 3$. Find the ratio of the volume of $P$ to the volume of $Q$.", "$1 : 6$", None),
    (27, 271, "In the figure, the volumes of the two cylinders are the same. Find the height of cylinder $B$.", "$8\\text{ cm}$", "fig_ex113_27.png"),
    (28, 271, "The base area and the height of a solid metal cylinder are $36\\pi\\text{ cm}^2$ and $10\\text{ cm}$ respectively. It is melted and recast into 8 identical small cylinders. The height of each small cylinder is $5\\text{ cm}$. Find the base radius of each small cylinder.", "$3\\text{ cm}$", None),
    (29, 272, "In the figure, the plastic water pipe is $8\\text{ m}$ long. The inner base diameter and the thickness of the water pipe are $18\\text{ cm}$ and $1\\text{ cm}$ respectively. (Give the answers correct to 3 significant figures.)\n(a) Find the volume of plastic used to produce the pipe.\n(b) If each $\\text{m}^3$ of plastic weighs $980\\text{ kg}$, find the weight of the water pipe.", "(a) $47\\,800\\text{ cm}^3$ (or $0.0478\\text{ m}^3$)  (b) $46.8\\text{ kg}$", "fig_ex113_29.png"),
    (30, 272, "In the figure, the base diameter and the height of the wooden half-cylinder are $20\\text{ cm}$ and $32\\text{ cm}$ respectively. (Give the answers correct to 3 significant figures.)\n(a) Find the volume of the wooden half-cylinder.\n(b) Suppose that the wooden half-cylinder is drilled to become a container of thickness $1\\text{ cm}$. Find the weight of the container. [It is given that each $\\text{cm}^3$ of wood weighs $0.9\\text{ g}$.]", "(a) $5030\\text{ cm}^3$  (b) $1090\\text{ g}$ (or $1.09\\text{ kg}$)", "fig_ex113_30.png"),
    (31, 272, "The base radius and the height of a cylindrical tank are $20\\text{ cm}$ and $50\\text{ cm}$ respectively. Water flows from a pipe into the tank continuously at a rate of $46\\text{ cm}^3/\\text{s}$.\n(a) Suppose that the inner radius of the pipe is $2\\text{ cm}$. Find the speed of the water in the pipe in the unit m/s, correct to 3 significant figures.\n(b) Someone claims that water overflows when water flows from the pipe to the tank for $20$ minutes. Do you agree? Explain your answer.", "(a) $0.0366\\text{ m/s}$  (b) No", None),
    (32, 272, "In the figure, the cylindrical vessel contains some water. Someone claims that water overflows when the solid rod on the right is put vertically into the vessel. Do you agree? Explain your answer.", "No", "fig_ex113_32.png"),
    (33, 272, "Find the volume and the total surface area of the solid in the figure. (Give the answers correct to 3 significant figures.)", "Volume $= 328\\text{ cm}^3$, total surface area $= 294\\text{ cm}^2$", "fig_ex113_33.png"),
    (34, 272, "Find the volume and the total surface area of the solid in the figure. (Give the answers correct to 3 significant figures.)", "Volume $= 3640\\text{ cm}^3$, total surface area $= 1510\\text{ cm}^2$", "fig_ex113_34.png"),
    (35, 273, "The base radius and the height of a cylindrical cup are $3\\text{ cm}$ and $9\\text{ cm}$ respectively. 6 cups of water are poured into a cylindrical container. The ratio of the base radius of each cup to the base radius of the container is $1 : 3$.\n(a) Find the height of the water level in the container.\n(b) Find the total area of the wet surfaces of the container, correct to 3 significant figures.", "(a) $6\\text{ cm}$  (b) $594\\text{ cm}^2$", "fig_ex113_35.png"),
    (36, 273, "A large solid metal cylinder of base area $49\\pi\\text{ cm}^2$ and height $16\\text{ cm}$ is melted and recast into two cylinders $P$ and $Q$. The base areas of $P$ and $Q$ are the same. The ratio of the height of $P$ to the height of $Q$ is $2 : 5$.\n(a) Find the volume of $Q$ in terms of $\\pi$.\n(b) If the height of $Q$ is $35\\text{ cm}$, find the total surface area of $Q$ in terms of $\\pi$.", "(a) $560\\pi\\text{ cm}^3$  (b) $312\\pi\\text{ cm}^2$", None),
    (37, 273, "A student cuts a cube of side $d\\text{ cm}$ to obtain the largest possible cylinder. Find the volume and the total surface area of the cylinder in terms of $d$. (Leave the answer in terms of $\\pi$.)", "Volume $= \\frac{d^3}{4}\\pi\\text{ cm}^3$, total surface area $= \\frac{3d^2}{2}\\pi\\text{ cm}^2$", None),
    (38, 273, "In Figure (a), $\\widehat{ABC}$ is an arc with centre $O$. $OA = 6\\text{ cm}$ and $\\angle AOC = 150^\\circ$.\n(a) Find $AC$, correct to the nearest $0.1\\text{ cm}$.\n(b) Figure (b) shows a Swiss roll. Its uniform cross-section is the same as Figure (a).\n(i) Other than the two bases, the faces of the Swiss roll are now wrapped by a single piece of rectangular paper. Find the least possible area of the paper, correct to the nearest $\\text{cm}^2$.\n(ii) Find the volume of the Swiss roll, correct to the nearest $\\text{cm}^3$.", "(a) $11.6\\text{ cm}$  (b) (i) $504\\text{ cm}^2$  (ii) $1125\\text{ cm}^3$", ["fig_ex113_38a.png", "fig_ex113_38b.png"]),
]
for qn, pg, stem, ans, fig in ex113_data:
    cb.add(K, N, qn, pg, f"Ex 11.3 Q{qn}", "short_answer", stem, ans, figure=fig, answer_page=287)

# ==================== 11.10 Chapter Quiz (1 - 12) ====================
N = "11.10 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 274, "Chapter Quiz Q1", "short_answer",
       "Determine whether true or false: The area of a circle with radius $2r$ is twice the area of a circle with radius $r$.",
       "False", answer_page=287)
cb.add(K, N, 2, 274, "Chapter Quiz Q2", "short_answer",
       "Determine whether true or false: The arc length of a sector is directly proportional to the angle at the centre.",
       "True", answer_page=287)
cb.add(K, N, 3, 274, "Chapter Quiz Q3", "short_answer",
       "Determine whether true or false: A sector with radius $9\\text{ cm}$ and angle at the centre $72^\\circ$ is similar to a sector with radius $18\\text{ cm}$ and angle at the centre $144^\\circ$.",
       "False", answer_page=287)
cb.add(K, N, 4, 274, "Chapter Quiz Q4", "short_answer",
       "Determine whether true or false: When the height of a cylinder is equal to its base radius $r$, the total surface area of the cylinder is $4\\pi r^2$.",
       "True", answer_page=287)
cb.add(K, N, 5, 274, "Chapter Quiz Q5", "single_choice",
       "The circumference of a circle with diameter $8\\text{ cm}$ is",
       "B",
       options=["A. $4\\pi\\text{ cm}$.", "B. $8\\pi\\text{ cm}$.", "C. $16\\pi\\text{ cm}$.", "D. $64\\pi\\text{ cm}$."],
       correct=2, answer_page=287)
cb.add(K, N, 6, 274, "Chapter Quiz Q6", "single_choice",
       "The area of a sector is $100\\text{ cm}^2$. Which of the following cannot be the radius of the sector?",
       "A",
       options=["A. $4\\text{ cm}$", "B. $6\\text{ cm}$", "C. $8\\text{ cm}$", "D. $10\\text{ cm}$"],
       correct=1, answer_page=287)
cb.add(K, N, 7, 274, "Chapter Quiz Q7", "single_choice",
       "The volume and the height of a cylinder are $571\\text{ cm}^3$ and $13\\text{ cm}$ respectively. Find the base diameter of the cylinder, correct to the nearest $0.01\\text{ cm}$.",
       "C",
       options=["A. $3.74\\text{ cm}$", "B. $6.63\\text{ cm}$", "C. $7.48\\text{ cm}$", "D. $13.25\\text{ cm}$"],
       correct=3, answer_page=287)
cb.add(K, N, 8, 274, "Chapter Quiz Q8", "single_choice",
       "The figure shows the net of a cylinder. Find the total surface area of the cylinder. (Take $\\pi = 3.14$.)",
       "B",
       options=["A. $459.225\\text{ cm}^2$", "B. $522.81\\text{ cm}^2$", "C. $649.98\\text{ cm}^2$", "D. $904.32\\text{ cm}^2$"],
       correct=2, figure="fig_cq8.png", answer_page=287)
cb.add(K, N, 9, 275, "Chapter Quiz Q9", "short_answer",
       "The figure on the right consists of 3 semicircles. (Leave the answers in terms of $\\pi$.)\n(a) Find the perimeter of the shaded region.\n(b) Find the area of the shaded region.",
       "(a) $18\\pi\\text{ cm}$  (b) $18\\pi\\text{ cm}^2$", figure="fig_cq9.png", answer_page=287)
cb.add(K, N, 10, 275, "Chapter Quiz Q10", "short_answer",
       "In the figure, $OA = 8.4\\text{ cm}$ and the area of the sector $OAB$ is $86.2\\text{ cm}^2$.\n(a) Find $\\angle AOB$, correct to the nearest degree.\n(b) Find the perimeter of the sector $OAB$, correct to the nearest $0.1\\text{ cm}$.",
       "(a) $140^\\circ$  (b) $37.3\\text{ cm}$", figure="fig_cq10.png", answer_page=287)
cb.add(K, N, 11, 275, "Chapter Quiz Q11", "short_answer",
       "The figure on the right is a half-cylinder. (Leave the answers in terms of $\\pi$.)\n(a) Find the volume of the half-cylinder.\n(b) Find the total surface area of the half-cylinder.",
       "(a) $360\\pi\\text{ cm}^3$  (b) $(156\\pi + 240)\\text{ cm}^2$", figure="fig_cq11.png", answer_page=287)
cb.add(K, N, 12, 275, "Chapter Quiz Q12", "short_answer",
       "12 identical small solid metal cylinders are melted and recast into a large cylinder with base radius $8\\text{ cm}$. It is given that the height of the large cylinder is 3 times the height of each of the small cylinders.\n(a) Find the base radius of each small cylinder.\n(b) If the height of the large cylinder is $24\\text{ cm}$, find the percentage change in the total surface area.",
       "(a) $4\\text{ cm}$  (b) $-55\\frac{5}{9}\\%$", figure="fig_cq12.png", answer_page=287)

# ==================== 11.11 Revision Exercise 11 (1 - 50) ====================
N = "11.11 Revision Exercise 11"
K = "rev_ex11"
rev_short = [
    (1, 276, "Find the circumference and the area of a circle with radius $11\\text{ cm}$, correct to 3 significant figures.", "Circumference $= 69.1\\text{ cm}$, area $= 380\\text{ cm}^2$", None),
    (2, 276, "Find the perimeter and the area of a semicircle with diameter $14\\text{ cm}$. (Take $\\pi = \\frac{22}{7}$.)", "Perimeter $= 36\\text{ cm}$, area $= 77\\text{ cm}^2$", None),
    (3, 276, "In each of the following figures, all curves are semicircles. Find the perimeter and the area of the shaded region. (Take $\\pi = 3.14$.)\n(a) Figure (a)\n(b) Figure (b)", "(a) Perimeter $= 25.12\\text{ cm}$, area $= 25.12\\text{ cm}^2$  (b) Perimeter $= 33.12\\text{ cm}$, area $= 50.24\\text{ cm}^2$", ["fig_rev3a.png", "fig_rev3b.png"]),
    (4, 276, "In each of the following figures, find the perimeter and the area of the sector. (Leave the answers in terms of $\\pi$.)\n(a) Figure (a)\n(b) Figure (b)", "(a) Perimeter $= (18\\pi + 48)\\text{ cm}$, area $= 216\\pi\\text{ cm}^2$  (b) Perimeter $= (20\\pi + 30)\\text{ cm}$, area $= 150\\pi\\text{ cm}^2$", ["fig_rev4a.png", "fig_rev4b.png"]),
    (5, 276, "The circumference of a circle is $101.8\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find the radius of the circle.\n(b) Find the area of the circle.", "(a) $16.2\\text{ cm}$  (b) $825\\text{ cm}^2$", None),
    (6, 276, "The area of a quarter circle is $42.25\\pi\\text{ cm}^2$.\n(a) Find the radius of the quarter circle.\n(b) Find the perimeter of the quarter circle in terms of $\\pi$.", "(a) $13\\text{ cm}$  (b) $(6.5\\pi + 26)\\text{ cm}$", None),
    (7, 276, "The radius and the arc length of a sector are $9\\text{ cm}$ and $41\\text{ cm}$ respectively.\n(a) Find the angle of the sector, correct to the nearest degree.\n(b) Find the area of the sector.", "(a) $261^\\circ$  (b) $184.5\\text{ cm}^2$", None),
    (8, 276, "The angle at the centre and the area of a sector are $162^\\circ$ and $115.2\\pi\\text{ cm}^2$ respectively.\n(a) Find the radius of the sector.\n(b) Find the perimeter of the sector in terms of $\\pi$.", "(a) $16\\text{ cm}$  (b) $(14.4\\pi + 32)\\text{ cm}$", None),
    (9, 277, "In the figure, $O$ is the common centre of the two circles. Let $x\\text{ cm}$ be the width of the shaded region.\n(a) Let $r\\text{ cm}$ be the radius of the inner circle. Express the circumference of the outer circle in terms of $\\pi$, $r$ and $x$.\n(b) If the difference in the circumferences of the two circles is $8\\pi\\text{ cm}$, find the value of $x$.", "(a) $2\\pi(r + x)\\text{ cm}$  (b) $4$", "fig_rev9.png"),
    (10, 277, "A wire is bent into a square. It is then bent into a sector of a circle. The radius of the sector and the side length of the square are $8\\text{ cm}$.\n(a) What is the arc length of the sector?\n(b) Find the angle at the centre of the sector, correct to the nearest $0.1^\\circ$.", "(a) $16\\text{ cm}$  (b) $114.6^\\circ$", "fig_rev10.png"),
    (11, 277, "In the figure, the area of the circle is equal to the area of the square. Suppose that the side length of the square is $10\\text{ cm}$.\n(a) Find the diameter of the circle, correct to the nearest $0.01\\text{ cm}$.\n(b) Can the square be completely placed inside the circle? Explain your answer.", "(a) $11.28\\text{ cm}$  (b) No", "fig_rev11.png"),
    (12, 277, "In the figure, $OAD$ and $OBC$ are sectors with centre $O$. $\\angle AOD = 48^\\circ$ and $OA = 6\\text{ cm}$.\n(a) Find the area of sector $OAD$ in terms of $\\pi$.\n(b) Suppose that the area of $ABCD$ is three times the area of sector $OAD$. Are $OA$ and $AB$ equal in length? Explain your answer.", "(a) $4.8\\pi\\text{ cm}^2$  (b) Yes", "fig_rev12.png"),
    (13, 277, "Find the volume and the total surface area of a cylinder with base area $81\\pi\\text{ cm}^2$ and height $15\\text{ cm}$ in terms of $\\pi$.", "Volume $= 1215\\pi\\text{ cm}^3$, total surface area $= 432\\pi\\text{ cm}^2$", None),
    (14, 277, "The dimensions of a wooden cuboid are $12\\text{ cm} \\times 12\\text{ cm} \\times 20\\text{ cm}$. Peter cuts the cuboid to obtain the largest possible cylinder. Find the volume and the total surface area of the cylinder in terms of $\\pi$.", "Volume $= 720\\pi\\text{ cm}^3$, total surface area $= 312\\pi\\text{ cm}^2$", "fig_rev14.png"),
    (15, 277, "The height and the volume of a cylinder are $11.6\\text{ cm}$ and $840\\text{ cm}^3$ respectively. Find the base radius of the cylinder, correct to 3 significant figures.", "$4.80\\text{ cm}$", None),
    (16, 277, "The inner radius of a water pipe is $4\\text{ cm}$. Water flows through the pipe continuously at a speed of $10\\text{ cm/s}$. Find the time required for $4480\\pi\\text{ cm}^3$ of water to flow through the pipe.", "$28\\text{ s}$", None),
    (17, 278, "In the figure, the height and the curved surface area of a can of potato chips are $13\\text{ cm}$ and $104\\pi\\text{ cm}^2$ respectively.\n(a) Find the base radius of the can.\n(b) Find the capacity of the can in terms of $\\pi$.", "(a) $4\\text{ cm}$  (b) $208\\pi\\text{ cm}^3$", "fig_rev17.png"),
    (18, 278, "When $2915\\text{ cm}^3$ of water is poured into a cylindrical container, the height of the water level is $14.5\\text{ cm}$.\n(a) Find the base radius of the container, correct to the nearest $0.1\\text{ cm}$.\n(b) Find the total area of the surfaces of the container which are in contact with water, correct to the nearest $\\text{cm}^2$.", "(a) $8.0\\text{ cm}$  (b) $930\\text{ cm}^2$", "fig_rev18.png"),
    (19, 278, "In each of the following figures, all curves are semicircles. Find the perimeter and the area of the shaded region. (Give the answers correct to 3 significant figures.)\n(a) Figure (a)\n(b) Figure (b)", "(a) Perimeter $= 49.7\\text{ cm}$, area $= 110\\text{ cm}^2$  (b) Perimeter $= 24.8\\text{ cm}$, area $= 39.3\\text{ cm}^2$", ["fig_rev19a.png", "fig_rev19b.png"]),
    (20, 278, "In the figure, the four vertices of a square lie on a circle. It is given that the area of the circle is $144\\pi\\text{ cm}^2$.\n(a) Find the radius of the circle.\n(b) Find the side length of the square, correct to the nearest $0.01\\text{ cm}$.", "(a) $12\\text{ cm}$  (b) $16.97\\text{ cm}$", "fig_rev20.png"),
    (21, 278, "The ratio of the radii of two circles $C_1$ and $C_2$ is $3 : 5$. Find the following ratios.\n(a) The circumference of $C_1$ : the circumference of $C_2$\n(b) The area of $C_1$ : the area of $C_2$", "(a) $3 : 5$  (b) $9 : 25$", None),
    (22, 278, "In the figure, $O$ is the common centre of the two circles. The area of the smaller circle and the area of the shaded region are in the ratio $25 : 56$. Find the ratio of the radii of the two circles.", "$5 : 9$", "fig_rev22.png"),
    (23, 279, "In the figure, $H$ is the centre of a semicircle with radius $8\\text{ cm}$. $OA$ and $OB$ are the radii of the sector $OAB$ with centre $O$. $CH \\perp OA$.\n(a) Write down the size of $\\angle AOB$.\n(b) Find $\\widehat{AB}$ in terms of $\\pi$.\n(c) Find the area of the shaded region in terms of $\\pi$.", "(a) $45^\\circ$  (b) $4\\pi\\text{ cm}$  (c) $(32\\pi - 64)\\text{ cm}^2$", "fig_rev23.png"),
    (24, 279, "In the figure, $O$ and $C$ are the centres of two identical circles with radii $5\\text{ cm}$. $PQ = 8\\text{ cm}$.\n(a) Denote the point of intersection of $OC$ and $PQ$ by $M$. Find $\\angle MOP$, correct to the nearest $0.01^\\circ$.\n(b) Find the perimeter and the area of the shaded region, correct to 3 significant figures.", "(a) $53.13^\\circ$  (b) Perimeter $= 18.5\\text{ cm}$, area $= 22.4\\text{ cm}^2$", "fig_rev24.png"),
    (25, 279, "$P$ and $Q$ are two sectors. The angles at the centres of $P$ and $Q$ are in the ratio $3 : 4$. The arc lengths of $P$ and $Q$ are in the ratio $3 : 2$. Find the following ratios.\n(a) The radius of $P$ : the radius of $Q$\n(b) The area of $P$ : the area of $Q$", "(a) $2 : 1$  (b) $3 : 1$", None),
    (26, 279, "In the figure, $OAB$ is a sector with centre $O$. When it is enlarged to $OA'B'$, the area of the sector is increased by $69\\%$. Find the percentage increase in the radius of the sector.", "$30\\%$", "fig_rev26.png"),
    (27, 279, "A silver ring is in the shape of a hollow cylinder. The inner base diameter, the outer base diameter and the height of the ring are $16\\text{ mm}$, $18\\text{ mm}$ and $4\\text{ mm}$ respectively.\n(a) Find the volume of the ring, correct to the nearest $0.0001\\text{ cm}^3$.\n(b) Find the weight of the ring, correct to the nearest $0.001\\text{ g}$. [It is given that each $\\text{cm}^3$ of silver weighs $10.5\\text{ g}$.]", "(a) $0.2136\\text{ cm}^3$  (b) $2.243\\text{ g}$", "fig_rev27.png"),
    (28, 279, "In the figure, the thickness of the cylindrical container is $0.5\\text{ cm}$. (Give the answers correct to 3 significant figures.)\n(a) Find the total surface area of the container.\n(b) If the cost of coating all surfaces of the container is $\\$2/\\text{m}^2$, find the total cost of coating 500 such containers.", "(a) $859\\text{ cm}^2$  (b) $\\$85.9$", "fig_rev28.png"),
    (29, 280, "In the figure, the solid is formed by placing three cylinders one on top of the other. The centres of all bases of the three cylinders lie on the same straight line. The base radius of the middle cylinder is $3\\text{ cm}$.\n(a) Suppose that the heights of the three cylinders are equal to $7\\text{ cm}$. Find the total area of all curved surfaces of the solid in terms of $\\pi$.\n(b) Suppose that the heights of the three cylinders are not the same. A student claims that the total area of all curved surfaces of the solid can be found without the value of $x$. Do you agree? Explain your answer.", "(a) $126\\pi\\text{ cm}^2$  (b) No", "fig_rev29.png"),
    (30, 280, "The base radius and the height of a cylinder are in the ratio $2 : 5$. If the total surface area of the cylinder is $252\\pi\\text{ cm}^2$, find (Leave the answers in terms of $\\pi$.)\n(a) the base area of the cylinder,\n(b) the volume of the cylinder.", "(a) $36\\pi\\text{ cm}^2$  (b) $540\\pi\\text{ cm}^3$", None),
    (31, 280, "The ratio of the base radii of two cylinders $X$ and $Y$ is $2 : 3$. The ratio of the heights of $X$ and $Y$ is $1 : 2$. Find the following ratios.\n(a) The volume of $X$ : the volume of $Y$\n(b) The curved surface area of $X$ : the curved surface area of $Y$", "(a) $2 : 9$  (b) $1 : 3$", None),
    (32, 280, "A large solid metal cylinder is melted and recast into three identical small cylinders. If the height of each of the small cylinders is half of the height of the large cylinder, find the percentage decrease in the base radius, correct to the nearest $0.01\\%$.", "$18.35\\%$", None),
    (33, 280, "In the figure, all curves are quarter circles of radius $10\\text{ cm}$. Find the perimeter and the area of the shaded region, correct to 3 significant figures.", "Perimeter $= 20.9\\text{ cm}$, area $= 31.5\\text{ cm}^2$", "fig_rev33.png"),
    (34, 280, "In the figure, $OAB$ is a sector with centre $O$. $\\widehat{AB} = 40\\text{ cm}$ and the area of the sector $OAB$ is $360\\text{ cm}^2$.\n(a) Find $OA$.\n(b) Find $\\angle AOB$, correct to the nearest $0.1^\\circ$.", "(a) $18\\text{ cm}$  (b) $127.3^\\circ$", "fig_rev34.png"),
    (35, 280, "In the figure, $O_1$ and $O_2$ are the centres of the two bases of an oblique cylinder. $O_1P \\perp O_2P$, $O_1O_2 = 10\\text{ cm}$ and $\\angle O_1O_2P = 60^\\circ$. (Give the answers correct to 3 significant figures.)\n(a) Find the height of the cylinder.\n(b) Find the volume of the cylinder.", "(a) $8.66\\text{ cm}$  (b) $680\\text{ cm}^3$", "fig_rev35.png"),
]
for qn, pg, stem, ans, fig in rev_short:
    cb.add(K, N, qn, pg, f"Rev Ex 11 Q{qn}", "short_answer", stem, ans, figure=fig, answer_page=288)

# Multiple-choice Questions (36 - 45)
cb.add(K, N, 36, 281, "Rev Ex 11 Q36", "single_choice",
       "The perimeter of a semicircle is $27\\text{ cm}$. Find the area of the semicircle, correct to the nearest $0.1\\text{ cm}^2$.",
       "A",
       options=["A. $43.3\\text{ cm}^2$", "B. $58.0\\text{ cm}^2$", "C. $86.6\\text{ cm}^2$", "D. $116.0\\text{ cm}^2$"],
       correct=1, answer_page=288)
cb.add(K, N, 37, 281, "Rev Ex 11 Q37", "single_choice",
       "The radius of a circle is measured as $8\\text{ cm}$, correct to the nearest cm. The least possible area of the circle is",
       "B",
       options=["A. $49\\pi\\text{ cm}^2$.", "B. $56.25\\pi\\text{ cm}^2$.", "C. $62.41\\pi\\text{ cm}^2$.", "D. $63.2025\\pi\\text{ cm}^2$."],
       correct=2, answer_page=288)
cb.add(K, N, 38, 281, "Rev Ex 11 Q38", "single_choice",
       "$P$ and $Q$ are two points on a circle with centre $O$. Suppose that $\\angle POQ = 108^\\circ$. The ratio of the major arc $PQ$ to the minor arc $PQ$ is",
       "D",
       options=["A. $2 : 3$.", "B. $3 : 7$.", "C. $3 : 2$.", "D. $7 : 3$."],
       correct=4, answer_page=288)
cb.add(K, N, 39, 281, "Rev Ex 11 Q39", "single_choice",
       "If the angle at the centre and the radius of a sector are increased by $25\\%$ and $x\\%$ respectively so that its area is increased by $80\\%$, then $x =$",
       "B",
       options=["A. $15.2$.", "B. $20$.", "C. $44$.", "D. $55$."],
       correct=2, answer_page=288)
cb.add(K, N, 40, 281, "Rev Ex 11 Q40", "single_choice",
       "In the figure, the radius of the circle is $7\\text{ cm}$. Find the area of the shaded region, correct to the nearest $0.1\\text{ cm}^2$.",
       "B",
       options=["A. $9.18\\text{ cm}^2$", "B. $10.1\\text{ cm}^2$", "C. $18.6\\text{ cm}^2$", "D. $19.5\\text{ cm}^2$"],
       correct=2, figure="fig_rev40.png", answer_page=288)
cb.add(K, N, 41, 281, "Rev Ex 11 Q41", "single_choice",
       "In the figure, $OAP$, $OBQ$, $OCR$ and $ODS$ are sectors with centre $O$, where $OA = AB = BC = CD$. Find the ratio of the total area of the shaded region to the total area of the white region.",
       "D",
       options=["A. $2 : 1$", "B. $3 : 2$", "C. $4 : 3$", "D. $5 : 3$"],
       correct=4, figure="fig_rev41.png", answer_page=288)
cb.add(K, N, 42, 281, "Rev Ex 11 Q42", "single_choice",
       "There are two solid metal cylinders, one with base radius $6\\text{ cm}$ and height $9\\text{ cm}$, the other with base radius $9\\text{ cm}$ and height $16\\text{ cm}$. Both of them are melted and recast into a large cylinder of base radius $18\\text{ cm}$. Find the height of the large cylinder.",
       "B",
       options=["A. $2.5\\text{ cm}$", "B. $5\\text{ cm}$", "C. $9\\text{ cm}$", "D. $18\\text{ cm}$"],
       correct=2, answer_page=288)
cb.add(K, N, 43, 281, "Rev Ex 11 Q43", "single_choice",
       "The height and the volume of a cylinder are $9\\text{ cm}$ and $144\\pi\\text{ cm}^3$ respectively. The curved surface area of the cylinder is",
       "B",
       options=["A. $36\\pi\\text{ cm}^2$.", "B. $72\\pi\\text{ cm}^2$.", "C. $104\\pi\\text{ cm}^2$.", "D. $144\\pi\\text{ cm}^2$."],
       correct=2, answer_page=288)
cb.add(K, N, 44, 281, "Rev Ex 11 Q44", "single_choice",
       "The weight of a metal cylinder is $63\\text{ kg}$. Suppose that the height of the cylinder is $28\\text{ cm}$. Find the base diameter of the cylinder, correct to the nearest $0.1\\text{ cm}$. [It is given that each $\\text{m}^3$ of the metal weighs $5250\\text{ kg}$.]",
       "C",
       options=["A. $11.7\\text{ cm}$", "B. $20.7\\text{ cm}$", "C. $23.4\\text{ cm}$", "D. $41.4\\text{ cm}$"],
       correct=3, answer_page=288)
cb.add(K, N, 45, 281, "Rev Ex 11 Q45", "single_choice",
       "The base radius, the height and the total surface area of a cylinder are $r$, $h$ and $S$ respectively. The total surface area of another cylinder with base radius $4r$ and height $5h$ lies between",
       "C",
       options=["A. $4S$ and $5S$.", "B. $8S$ and $10S$.", "C. $16S$ and $20S$.", "D. $20S$ and $25S$."],
       correct=3, answer_page=288)

# Exam Practice (46 - 50)
cb.add(K, N, 46, 282, "Rev Ex 11 Q46", "short_answer",
       "The radius and the area of a sector are $15\\text{ cm}$ and $45\\pi\\text{ cm}^2$ respectively.\n(a) Find the angle of the sector.\n(b) Express the perimeter of the sector in terms of $\\pi$.\n(5 marks) Refer to HKDSE 2015 Paper 1 Q9",
       "(a) $72^\\circ$  (b) $(6\\pi + 30)\\text{ cm}$", answer_page=288)
cb.add(K, N, 47, 282, "Rev Ex 11 Q47", "short_answer",
       "A cylindrical container of base radius $6\\text{ cm}$ and height $20\\text{ cm}$ is fully filled with water.\n(a) Find the volume of water in the container in terms of $\\pi$.\n(b) The water in the container is now poured into a rectangular tank. The dimensions of the tank are $18\\text{ cm}$ by $15\\text{ cm}$ by $12\\text{ cm}$. If two cubes of side $7\\text{ cm}$ are then put into the tank and the cubes are totally immersed in the water, will the water overflow? Explain your answer.\n(5 marks) Refer to HKDSE 2018 Paper 1 Q14",
       "(a) $720\\pi\\text{ cm}^3$  (b) No", answer_page=288)
cb.add(K, N, 48, 282, "Rev Ex 11 Q48", "single_choice",
       "HKDSE 2018 Paper 2 Q17 (question body omitted/blank green box in the source PDF; answer key on p. 11.55 lists B).",
       "B",
       options=["A", "B", "C", "D"],
       correct=2, answer_page=288)
cb.add(K, N, 49, 282, "Rev Ex 11 Q49", "single_choice",
       "In the figure, $OMN$ and $OPQ$ are sectors with centre $O$, where $ON = 25\\text{ cm}$ and $OQ = 15\\text{ cm}$. The difference between the lengths of the two arcs is $4\\pi\\text{ cm}$. Which of the following is/are true?\nI. The angle of the sector $OPQ$ is $72^\\circ$.\nII. The area of the shaded region is $10\\pi\\text{ cm}^2$.\nIII. The perimeter of the sector $OPQ$ is $6\\pi\\text{ cm}$.\nRefer to HKDSE 2016 Paper 2 Q19",
       "A",
       options=["A. I only", "B. II only", "C. I and III only", "D. II and III only"],
       correct=1, figure="fig_rev49.png", answer_page=288)
cb.add(K, N, 50, 282, "Rev Ex 11 Q50", "single_choice",
       "The base radius of cylinder $P$ is 3 times the base radius of cylinder $Q$ while the height of cylinder $Q$ is 4 times the height of cylinder $P$. If the volume of cylinder $P$ is $144\\pi\\text{ cm}^3$, then the volume of cylinder $Q$ is\nRefer to HKDSE 2017 Paper 2 Q15",
       "B",
       options=["A. $27\\pi\\text{ cm}^3$.", "B. $64\\pi\\text{ cm}^3$.", "C. $324\\pi\\text{ cm}^3$.", "D. $768\\pi\\text{ cm}^3$."],
       correct=2, answer_page=288)

# ==================== 11.12 Investigation Task (1 - 4) ====================
N = "11.12 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 283, "Investigation Task Q1", "short_answer",
       "Figure 1 shows a 4-lane track in a school. Each lane consists of a straight line and a quarter circle with centre $O$. The lengths of the lanes are measured by the dotted lines (runners are supposed to run along them) in the figure. For example, length of lane 1 $= [2\\pi \\times (30 + 0.3) \\div 4 + 60]\\text{ m} \\approx 107.595\\text{ m}$. Find the length of lane 2 correct to the nearest $0.001\\text{ m}$.",
       "$109.951\\text{ m}$", figure="fig_inv_1.png", answer_page=288)
cb.add(K, N, 2, 283, "Investigation Task Q2", "short_answer",
       "For a 100-m race, the start of lane 1 should be located at a place $7.595\\text{ m}$ (blue dotted arc) ahead of the initial start as shown in Figure 2, giving $\\theta_1 \\approx 14.362^\\circ$. Using the result of Q1, find the angle $\\theta_2$ in Figure 2 correct to the nearest $0.01^\\circ$.",
       "$17.93^\\circ$", figure="fig_inv_2.png", answer_page=288)
cb.add(K, N, 3, 283, "Investigation Task Q3", "short_answer",
       "Since the centre $O$ is inside the building, it is not possible to measure the angle at the centre. Consider the perpendicular distances from the two ends of the 100-m start to the initial start as shown in Figure 3. By using trigonometric ratios, find $x$ and $y$ in Figure 3 correct to 3 decimal places.",
       "$x = 0.938$, $y = 0.516$", figure=["fig_inv_3.png", "fig_inv_4.png"], answer_page=288)
cb.add(K, N, 4, 283, "Investigation Task Q4", "short_answer",
       "Which trigonometric ratio have you used in the calculation of Q3?",
       "Cosine ratio", answer_page=288)

cb.save("Ch 11 Area and Volume (2)", update_manifest=False)
