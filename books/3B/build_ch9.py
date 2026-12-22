import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3B", "ch9", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # 09.01 Review Quiz
    ("fig_rq_1.png", 120, [722, 492, 922, 642]),
    ("fig_rq_4.png", 122, [748, 338, 892, 396]),
    # 09.02 Exercise 9.0
    ("fig_ex90_1.png", 122, [696, 538, 938, 642]),
    ("fig_ex90_3.png", 122, [810, 728, 944, 782]),
    ("fig_ex90_4.png", 122, [742, 800, 940, 890]),
    # 09.03 Classwork
    ("fig_cw_9_1.png", 125, [718, 476, 882, 646]),
    ("fig_cw_9_2.png", 126, [718, 158, 930, 246]),
    ("fig_cw_9_4.png", 136, [714, 168, 914, 340]),
    ("fig_cw_9_7.png", 138, [714, 174, 924, 296]),
    ("fig_cw_9_9.png", 144, [714, 398, 928, 536]),
    ("fig_cw_9_10.png", 145, [694, 198, 906, 326]),
    ("fig_cw_9_12.png", 147, [694, 532, 912, 666]),
    ("fig_cw_9_14.png", 154, [734, 750, 916, 922]),
    ("fig_cw_9_15.png", 155, [696, 170, 906, 246]),
    ("fig_cw_9_16.png", 157, [698, 574, 898, 690]),
    ("fig_cw_9_17.png", 158, [734, 144, 910, 298]),
    ("fig_cw_9_18.png", 163, [708, 628, 892, 718]),
    ("fig_cw_9_19.png", 164, [722, 188, 922, 300]),
    ("fig_cw_9_20.png", 165, [700, 160, 898, 290]),
    # 09.04 Concept Check
    ("fig_cc2_1.png", 133, [456, 588, 628, 744]),
    ("fig_cc3_1.png", 135, [670, 832, 904, 954]),
    ("fig_cc7_2.png", 157, [128, 300, 282, 412]),
    ("fig_cc7_3.png", 157, [406, 302, 588, 396]),
    # 09.05 Consolidation
    ("fig_cons1_2.png", 127, [654, 682, 918, 838]),
    ("fig_cons2_4.png", 138, [716, 832, 938, 964]),
    ("fig_cons4_3.png", 155, [680, 814, 918, 946]),
    ("fig_cons6_1.png", 166, [752, 120, 942, 246]),
    ("fig_cons6_2.png", 166, [752, 258, 942, 362]),
    # 09.06 Exercise 9.1
    ("fig_ex91_7.png", 128, [142, 352, 290, 464]),
    ("fig_ex91_8.png", 128, [420, 350, 660, 480]),
    ("fig_ex91_9.png", 128, [142, 496, 336, 632]),
    ("fig_ex91_10.png", 128, [420, 496, 638, 668]),
    ("fig_ex91_11.png", 128, [142, 686, 344, 846]),
    ("fig_ex91_12.png", 128, [420, 686, 610, 842]),
    ("fig_ex91_13.png", 129, [714, 72, 916, 198]),
    ("fig_ex91_14.png", 129, [688, 224, 916, 330]),
    ("fig_ex91_15.png", 129, [694, 356, 924, 488]),
    ("fig_ex91_18.png", 129, [696, 608, 902, 742]),
    ("fig_ex91_19.png", 129, [708, 760, 914, 886]),
    ("fig_ex91_20.png", 130, [714, 102, 940, 226]),
    ("fig_ex91_21.png", 130, [734, 242, 940, 342]),
    ("fig_ex91_22.png", 130, [774, 356, 942, 502]),
    ("fig_ex91_23.png", 130, [778, 524, 940, 654]),
    ("fig_ex91_26.png", 131, [684, 74, 918, 174]),
    ("fig_ex91_27.png", 131, [766, 212, 918, 354]),
    ("fig_ex91_28.png", 131, [682, 372, 912, 490]),
    ("fig_ex91_29.png", 131, [626, 504, 914, 592]),
    ("fig_ex91_30.png", 131, [680, 642, 910, 778]),
    # 09.07 Exercise 9.2
    ("fig_ex92_1.png", 139, [118, 170, 864, 298]),
    ("fig_ex92_2.png", 139, [740, 312, 918, 450]),
    ("fig_ex92_3.png", 139, [796, 468, 916, 578]),
    ("fig_ex92_4.png", 139, [118, 650, 742, 796]),
    ("fig_ex92_6.png", 140, [142, 96, 376, 206]),
    ("fig_ex92_7.png", 140, [420, 96, 616, 214]),
    ("fig_ex92_12.png", 140, [780, 484, 942, 596]),
    ("fig_ex92_17.png", 141, [766, 74, 918, 184]),
    ("fig_ex92_19.png", 141, [716, 270, 918, 390]),
    ("fig_ex92_21.png", 141, [718, 458, 920, 574]),
    ("fig_ex92_24.png", 141, [708, 780, 916, 936]),
    ("fig_ex92_28.png", 142, [698, 342, 940, 480]),
    ("fig_ex92_29.png", 142, [718, 532, 934, 706]),
    # 09.08 Exercise 9.3
    ("fig_ex93_1.png", 149, [120, 190, 774, 258]),
    ("fig_ex93_4.png", 149, [118, 534, 336, 676]),
    ("fig_ex93_5.png", 149, [528, 534, 718, 676]),
    ("fig_ex93_8.png", 149, [118, 804, 320, 940]),
    ("fig_ex93_9.png", 149, [530, 804, 748, 932]),
    ("fig_ex93_16.png", 150, [766, 412, 936, 530]),
    ("fig_ex93_17.png", 150, [706, 548, 942, 650]),
    ("fig_ex93_18.png", 150, [726, 666, 938, 804]),
    ("fig_ex93_19.png", 150, [766, 822, 936, 950]),
    ("fig_ex93_22.png", 151, [718, 296, 920, 448]),
    ("fig_ex93_23.png", 151, [668, 476, 918, 636]),
    ("fig_ex93_24.png", 151, [714, 652, 916, 770]),
    ("fig_ex93_26.png", 152, [746, 72, 942, 200]),
    ("fig_ex93_29.png", 152, [766, 434, 938, 550]),
    ("fig_ex93_30.png", 152, [712, 608, 940, 714]),
    ("fig_ex93_31.png", 152, [706, 738, 940, 864]),
    # 09.09 Exercise 9.4
    ("fig_ex94_1.png", 159, [118, 194, 304, 302]),
    ("fig_ex94_2.png", 159, [396, 194, 590, 288]),
    ("fig_ex94_4.png", 159, [118, 484, 276, 598]),
    ("fig_ex94_5.png", 159, [398, 486, 628, 604]),
    ("fig_ex94_8.png", 159, [118, 788, 380, 910]),
    ("fig_ex94_9.png", 159, [436, 788, 628, 908]),
    ("fig_ex94_11.png", 160, [142, 272, 356, 392]),
    ("fig_ex94_12.png", 160, [418, 272, 654, 392]),
    ("fig_ex94_15.png", 160, [686, 520, 942, 666]),
    ("fig_ex94_16.png", 160, [142, 718, 276, 834]),
    ("fig_ex94_17.png", 160, [424, 720, 600, 822]),
    ("fig_ex94_19.png", 161, [746, 102, 916, 204]),
    ("fig_ex94_20.png", 161, [670, 222, 916, 354]),
    ("fig_ex94_22.png", 161, [722, 440, 916, 562]),
    ("fig_ex94_23.png", 161, [658, 582, 916, 704]),
    ("fig_ex94_24.png", 161, [706, 720, 916, 870]),
    ("fig_ex94_25.png", 162, [814, 74, 940, 218]),
    ("fig_ex94_27.png", 162, [722, 364, 940, 464]),
    ("fig_ex94_28.png", 162, [734, 488, 940, 620]),
    ("fig_ex94_29.png", 162, [710, 638, 940, 790]),
    ("fig_ex94_30.png", 162, [716, 836, 940, 950]),
    # 09.10 Exercise 9.5
    ("fig_ex95_1.png", 166, [752, 482, 940, 588]),
    ("fig_ex95_2.png", 166, [728, 616, 922, 728]),
    ("fig_ex95_3.png", 166, [774, 748, 926, 864]),
    ("fig_ex95_4.png", 167, [740, 72, 916, 192]),
    ("fig_ex95_5.png", 167, [756, 212, 916, 330]),
    ("fig_ex95_6.png", 167, [696, 344, 906, 480]),
    ("fig_ex95_7.png", 167, [718, 510, 916, 668]),
    ("fig_ex95_8.png", 167, [706, 718, 916, 842]),
    ("fig_ex95_9.png", 168, [688, 72, 940, 206]),
    ("fig_ex95_10.png", 168, [690, 234, 940, 362]),
    ("fig_ex95_11.png", 168, [684, 378, 932, 510]),
    ("fig_ex95_12.png", 168, [746, 526, 940, 646]),
    ("fig_ex95_13.png", 168, [722, 700, 940, 822]),
    # 09.11 Chapter Quiz
    ("fig_cq_4.png", 169, [758, 408, 916, 528]),
    ("fig_cq_5.png", 169, [762, 542, 916, 628]),
    ("fig_cq_6.png", 169, [762, 666, 916, 778]),
    ("fig_cq_7.png", 170, [712, 102, 932, 222]),
    ("fig_cq_8.png", 170, [710, 266, 936, 404]),
    ("fig_cq_9.png", 170, [758, 476, 940, 588]),
    ("fig_cq_10.png", 170, [778, 666, 936, 798]),
    # 09.12 Revision Exercise 9
    ("fig_rev9_5.png", 171, [740, 528, 918, 654]),
    ("fig_rev9_13.png", 172, [712, 178, 942, 342]),
    ("fig_rev9_14.png", 172, [718, 378, 936, 478]),
    ("fig_rev9_17.png", 172, [694, 662, 934, 814]),
    ("fig_rev9_20.png", 173, [670, 134, 916, 212]),
    ("fig_rev9_21.png", 173, [740, 224, 918, 314]),
    ("fig_rev9_22.png", 173, [766, 352, 918, 464]),
    ("fig_rev9_23.png", 173, [744, 484, 916, 608]),
    ("fig_rev9_24.png", 173, [666, 636, 916, 738]),
    ("fig_rev9_25.png", 173, [662, 756, 916, 888]),
    ("fig_rev9_29.png", 174, [788, 332, 938, 504]),
    ("fig_rev9_30.png", 174, [696, 526, 938, 678]),
    ("fig_rev9_33.png", 175, [644, 72, 914, 220]),
    ("fig_rev9_34.png", 175, [724, 248, 914, 384]),
    ("fig_rev9_35.png", 175, [680, 404, 918, 514]),
    ("fig_rev9_36.png", 175, [696, 540, 918, 666]),
    ("fig_rev9_37.png", 175, [710, 682, 920, 826]),
    ("fig_rev9_38.png", 176, [766, 72, 938, 190]),
    ("fig_rev9_39.png", 176, [724, 242, 940, 380]),
    ("fig_rev9_40.png", 176, [706, 406, 940, 598]),
    ("fig_rev9_42.png", 177, [212, 304, 388, 414]),
    ("fig_rev9_45.png", 177, [624, 140, 838, 286]),
    ("fig_rev9_46.png", 177, [644, 444, 820, 574]),
    ("fig_rev9_47.png", 178, [238, 128, 410, 250]),
    ("fig_rev9_50.png", 178, [658, 248, 846, 384]),
    ("fig_rev9_51.png", 178, [746, 650, 938, 790]),
    ("fig_rev9_52.png", 179, [706, 108, 918, 266]),
    ("fig_rev9_55.png", 179, [728, 676, 916, 842]),
    ("fig_rev9_56.png", 180, [742, 102, 938, 206]),
    # 09.13 Investigation Task
    ("fig_inv_1.png", 181, [660, 284, 888, 412]),
    ("fig_inv_2.png", 181, [632, 476, 888, 560]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch9"))

cb = ChapterBuilder(
    9,
    "03 Chapter 9 Coordinate Geometry (2)",
    "ch9",
    book_prefix="3B",
    book_name="教图 创新数学【教材 英文版】 3B",
    source_pdf=PDF_PATH,
)

# ==================== 09.01 Review Quiz (1 - 4) ====================
N = "09.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 120, "Review Quiz 1", "short_answer",
       "Plot $P(4, 1)$, $Q(-2, -3)$ and $R(0, 4)$ on the given rectangular coordinate plane.",
       "Plot points $P(4, 1)$, $Q(-2, -3)$ and $R(0, 4)$ at their respective coordinates on the plane.",
       figure="fig_rq_1.png")
cb.add(K, N, 2, 121, "Review Quiz 2", "single_choice",
       "Which of the following points is obtained by translating $A(-2, 3)$ downwards by $4$ units and then reflecting with respect to the $y$-axis?",
       "D",
       options=["$(-2, 1)$", "$(-2, -1)$", "$(2, 1)$", "$(2, -1)$"],
       correct=4)
cb.add(K, N, 3, 121, "Review Quiz 3", "single_choice",
       "Which of the following points is obtained by rotating $B(5, 6)$ anti-clockwise about the origin through $90^\\circ$?",
       "C",
       options=["$(6, 5)$", "$(6, -5)$", "$(-6, 5)$", "$(-5, -6)$"],
       correct=3)
cb.add(K, N, 4, 122, "Review Quiz 4", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $AB = 4$ and $AC = 8$. Find $BC$. (Leave the answer in surd form.)",
       "$4\\sqrt{5}$ (or $\\sqrt{80}$)",
       figure="fig_rq_4.png")

# ==================== 09.02 Exercise 9.0 (1 - 5) ====================
N = "09.02 Exercise 9.0"
K = "ex9_0"
cb.add(K, N, 1, 122, "Ex 9.0 Q1", "short_answer",
       "Refer to the figure.\n(a) Find the lengths of the line segments $AB$ and $CD$.\n(b) Write down the coordinates of the point of intersection of $AB$ and the $y$-axis.",
       "(a) $AB = 10$ units, $CD = 5$ units  (b) $(0, -5)$",
       figure="fig_ex90_1.png")
cb.add(K, N, 2, 122, "Ex 9.0 Q2", "short_answer",
       "(a) If $P(11, 2)$ is translated upwards by $5$ units to $P'$, find the coordinates of $P'$.\n(b) If $Q(-3, 6)$ is reflected with respect to the $y$-axis to $Q'$, find the coordinates of $Q'$.\n(c) If $R(7, -8)$ is rotated about the origin through $180^\\circ$ to $R'$, find the coordinates of $R'$.",
       "(a) $(11, 7)$  (b) $(3, 6)$  (c) $(-7, 8)$")
cb.add(K, N, 3, 122, "Ex 9.0 Q3", "short_answer",
       "Refer to the figure. Prove that $\\triangle PQR$ is a right-angled triangle.",
       "$PR^2 + QR^2 = 10^2 + 24^2 = 676 = 26^2 = PQ^2$. By the converse of Pythagoras' theorem, $\\triangle PQR$ is a right-angled triangle with $\\angle R = 90^\\circ$.",
       figure="fig_ex90_3.png")
cb.add(K, N, 4, 122, "Ex 9.0 Q4", "short_answer",
       "The figure shows a rectangle $ABCD$.\n(a) Find the perimeter of $ABCD$.\n(b) Find the area of $ABCD$.",
       "(a) $26$ units  (b) $36$ sq. units",
       figure="fig_ex90_4.png")
cb.add(K, N, 5, 122, "Ex 9.0 Q5", "short_answer",
       "$A(-6, -2)$ is translated to the right by $11$ units and then downwards by $2$ units to $A'$. $B(-3, 5)$ is rotated anti-clockwise about the origin through $270^\\circ$ to $B'$. Find the distance between $A'$ and $B'$.",
       "$7$ units")

# ==================== 09.03 Classwork (9.1 - 9.20) ====================
N = "09.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 125, "Classwork 9.1", "short_answer",
       "The figure shows a kite $ABCD$, where $AB = AD$ and $BC = CD$.\n(a) Find the lengths of $AB$ and $BC$. (Leave the answers in surd form.)\n(b) Find the perimeter of the kite $ABCD$, correct to $3$ significant figures.",
       "(a) $AB = \\sqrt{10}$ units, $BC = \\sqrt{50}$ units (or $5\\sqrt{2}$ units)  (b) $20.5$ units",
       figure="fig_cw_9_1.png")
cb.add(K, N, 2, 126, "Classwork 9.2", "short_answer",
       "The figure shows $\\triangle ABC$ on a rectangular coordinate plane.\n(a) Is $\\triangle ABC$ a right-angled triangle? Explain your answer.\n(b) Find the area of $\\triangle ABC$.",
       "(a) Yes  (b) $20$ sq. units",
       figure="fig_cw_9_2.png")
cb.add(K, N, 3, 127, "Classwork 9.3", "short_answer",
       "The coordinates of the points $A$ and $B$ are $(-8, 2)$ and $(0, -6)$ respectively. If $C$ is a point lying on the $x$-axis such that $C$ is equidistant from $A$ and $B$, find the coordinates of $C$.",
       "$(-2, 0)$")
cb.add(K, N, 4, 136, "Classwork 9.4", "short_answer",
       "The figure shows a triangle $ABC$. Find the slope of each side of $\\triangle ABC$.",
       "$m_{AB} =$ undefined, $m_{AC} = -\\frac{5}{9}$, $m_{BC} = \\frac{2}{3}$",
       figure="fig_cw_9_4.png")
cb.add(K, N, 5, 136, "Classwork 9.5", "short_answer",
       "If the slope of the straight line passing through $A(3, 4)$ and $B(k, -5)$ is $2$, find the value of $k$.",
       "$-1.5$")
cb.add(K, N, 6, 137, "Classwork 9.6", "short_answer",
       "Prove that the three points $P(-10, 6)$, $Q(-5, 3)$ and $R(10, -6)$ are collinear.",
       "$m_{PQ} = \\frac{3 - 6}{-5 - (-10)} = -\\frac{3}{5}$ and $m_{QR} = \\frac{-6 - 3}{10 - (-5)} = -\\frac{3}{5}$. Since $m_{PQ} = m_{QR}$ and $Q$ is a common point, $P$, $Q$ and $R$ are collinear.")
cb.add(K, N, 7, 138, "Classwork 9.7", "short_answer",
       "In the figure, the straight line passes through $C(3, 1)$ and $D(-3, -2)$. Find the $y$-intercept of the straight line.",
       "$-0.5$",
       figure="fig_cw_9_7.png")
cb.add(K, N, 8, 144, "Classwork 9.8", "short_answer",
       "The slope of $L_1$ is $-3$. $L_2$ passes through $(2, 4)$ and $(5, -5)$. Prove that $L_1 // L_2$.",
       "$m_2 = \\frac{-5 - 4}{5 - 2} = -3 = m_1$. Therefore $L_1 // L_2$.")
cb.add(K, N, 9, 144, "Classwork 9.9", "short_answer",
       "In the figure, $A(1, 6)$ and $B(-5, -2)$ are points lying on $L_1$.\n(a) Find the slope of $L_1$.\n(b) $L_2$ passes through $C$ and $D(14, 8)$, where $C$ is a point lying on the $x$-axis. If $L_1 // L_2$, find the coordinates of $C$.",
       "(a) $\\frac{4}{3}$  (b) $(8, 0)$",
       figure="fig_cw_9_9.png")
cb.add(K, N, 10, 145, "Classwork 9.10", "short_answer",
       "The figure shows a quadrilateral $ABCD$ with vertices $A(-6, 4)$, $B(-2, -4)$, $C(6, 0)$ and $D(2, 8)$. Determine whether $ABCD$ is a parallelogram.",
       "Yes",
       figure="fig_cw_9_10.png")
cb.add(K, N, 11, 147, "Classwork 9.11", "short_answer",
       "$X(4, 4)$, $Y(-1, 3)$ and $Z(5, -1)$ are points on a rectangular coordinate plane. Prove that $XY$ is perpendicular to $XZ$.",
       "$m_{XY} = \\frac{3 - 4}{-1 - 4} = \\frac{1}{5}$ and $m_{XZ} = \\frac{-1 - 4}{5 - 4} = -5$. Since $m_{XY} \\times m_{XZ} = \\frac{1}{5} \\times (-5) = -1$, $XY \\perp XZ$.")
cb.add(K, N, 12, 147, "Classwork 9.12", "short_answer",
       "The figure shows a square $ABCD$ with vertices $A(-12, -2)$, $B(b, 0)$, $C(0, c)$ and $D(-10, -12)$. Find the values of $b$ and $c$.",
       "$b = -2$, $c = -10$",
       figure="fig_cw_9_12.png")
cb.add(K, N, 13, 148, "Classwork 9.13", "short_answer",
       "$P(-7, 2)$ is translated downwards by $3$ units to $P'$. $Q(-5, 3)$ is reflected with respect to the $y$-axis to $Q'$. Determine whether $PQ$ is perpendicular to $P'Q'$.",
       "No")
cb.add(K, N, 14, 154, "Classwork 9.14", "short_answer",
       "In the figure, if $M(12, 4)$ is the mid-point of the line segment joining $C(9, c)$ and $D(d, -4)$, find the values of $c$ and $d$.",
       "$c = 12$, $d = 15$",
       figure="fig_cw_9_14.png")
cb.add(K, N, 15, 155, "Classwork 9.15", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. The diagonals $AC$ and $BD$ intersect at $E$.\n(a) Find the coordinates of $E$.\n(b) Hence, find the coordinates of $B$.",
       "(a) $(0, 1.5)$  (b) $(-2, 3)$",
       figure="fig_cw_9_15.png")
cb.add(K, N, 16, 157, "Classwork 9.16", "short_answer",
       "In the figure, $P(2, 3)$ is a point lying on the line segment joining $A(-2, -3)$ and $B$ such that $AP : PB = 2 : 1$. Find the coordinates of $B$.",
       "$(4, 6)$",
       figure="fig_cw_9_16.png")
cb.add(K, N, 17, 158, "Classwork 9.17", "short_answer",
       "In the figure, $AB$ cuts the $x$-axis at $P$.\n(a) Find $AP : PB$.\n(b) Find the coordinates of $P$.",
       "(a) $3 : 2$  (b) $(1, 0)$",
       figure="fig_cw_9_17.png")
cb.add(K, N, 18, 163, "Classwork 9.18", "short_answer",
       "In the figure, $PQRS$ is a parallelogram.\n(a) Express the coordinates of $S$ in terms of $p$ and $r$.\n(b) Prove that the diagonals of $PQRS$ bisect each other.",
       "(a) $(p, r)$  (b) Mid-point of $PR = \\left(\\frac{p+q}{2}, \\frac{r}{2}\\right)$ and mid-point of $QS = \\left(\\frac{p+q}{2}, \\frac{r}{2}\\right)$. Since they are the same, the diagonals bisect each other.",
       figure="fig_cw_9_18.png")
cb.add(K, N, 19, 164, "Classwork 9.19", "short_answer",
       "In the figure, $ABCD$ is a trapezium with $AB // DC$. $M$ and $N$ are the mid-points of $AD$ and $BC$ respectively.\n(a) Prove that $AB // MN // DC$.\n(b) Prove that $MN = \\frac{AB + DC}{2}$.",
       "(a) $M = \\left(0, \\frac{b}{2}\\right)$, $N = \\left(\\frac{a+c}{2}, \\frac{b}{2}\\right)$. Since $AB$, $MN$ and $DC$ are all horizontal line segments, $AB // MN // DC$.  (b) $MN = \\frac{a+c}{2} = \\frac{AB + DC}{2}$.",
       figure="fig_cw_9_19.png")
cb.add(K, N, 20, 165, "Classwork 9.20", "short_answer",
       "In the figure, the figure shows a quadrilateral $OPQR$.\n(a) Prove that $PQ = QR$.\n(b) Prove that the diagonals of $OPQR$ are perpendicular to each other.",
       "(a) $PQ = \\sqrt{k^2 + h^2} = QR$.  (b) $m_{OQ} = 1$, $m_{PR} = \\frac{h - k}{k - h} = -1$, so $m_{OQ} \\times m_{PR} = -1$, hence $OQ \\perp PR$.",
       figure="fig_cw_9_20.png")

# ==================== 09.04 Concept Check (1 - 23) ====================
N = "09.04 Concept Check"
K = "concept_check"
# Concept Check 1 (p125 = 9.8)
cb.add(K, N, 1, 125, "Concept Check 1 Q1", "single_choice",
       "If $A(6, 4)$ and $B(-3, 5)$ are points on a rectangular coordinate plane, then the distance between $A$ and $B$ is",
       "D",
       options=[
           "$\\sqrt{[6 - (-3)] - (4 - 5)}$ units.",
           "$\\sqrt{[6 - (-3)]^2 - (4 - 5)^2}$ units.",
           "$\\sqrt{[6 - (-3)] + (4 - 5)}$ units.",
           "$\\sqrt{[6 - (-3)]^2 + (4 - 5)^2}$ units.",
       ],
       correct=4)
cb.add(K, N, 2, 125, "Concept Check 1 Q2", "short_answer",
       "Find the distance between $H(8, 12)$ and $K(2, 4)$.",
       "$10$ units")
cb.add(K, N, 3, 125, "Concept Check 1 Q3", "short_answer",
       "Find the distance between $M(9, 0)$ and $N(-3, -5)$.",
       "$13$ units")
cb.add(K, N, 4, 125, "Concept Check 1 Q4", "short_answer",
       "Find the distance between $P(-3, 22)$ and $Q(-11, 7)$.",
       "$17$ units")
cb.add(K, N, 5, 125, "Concept Check 1 Q5", "short_answer",
       "Find the distance between $X(-5, -2)$ and $Y(19, -9)$.",
       "$25$ units")
# Concept Check 2 (p133 = 9.16)
cb.add(K, N, 6, 133, "Concept Check 2 Q1", "single_choice",
       "If $A(-2, 7)$ and $B(5, -4)$ are points lying on a straight line $L$ on the rectangular coordinate plane, then the slope of $L$ is",
       "C",
       options=[
           "$\\frac{-2 - 5}{7 - (-4)}$.",
           "$\\frac{5 - (-2)}{7 - (-4)}$.",
           "$\\frac{7 - (-4)}{-2 - 5}$.",
           "$\\frac{7 - (-4)}{5 - (-2)}$.",
       ],
       correct=3,
       figure="fig_cc2_1.png")
cb.add(K, N, 7, 133, "Concept Check 2 Q2", "short_answer",
       "Find the slope of the straight line passing through $H(3, 4)$ and $K(7, 6)$.",
       "$\\frac{1}{2}$")
cb.add(K, N, 8, 133, "Concept Check 2 Q3", "short_answer",
       "Find the slope of the straight line passing through $M(3, 0)$ and $N(-15, -18)$.",
       "$1$")
cb.add(K, N, 9, 133, "Concept Check 2 Q4", "short_answer",
       "Find the slope of the straight line passing through $P(-8, 6)$ and $Q(-5, 10)$.",
       "$\\frac{4}{3}$")
cb.add(K, N, 10, 133, "Concept Check 2 Q5", "short_answer",
       "Find the slope of the straight line passing through $X(-3, -5)$ and $Y(9, -7)$.",
       "$-\\frac{1}{6}$")
# Concept Check 3 (p135 = 9.18)
cb.add(K, N, 11, 135, "Concept Check 3 Q1", "short_answer",
       "The figure shows four straight lines $L_1$, $L_2$, $L_3$ and $L_4$ with slopes $m_1$, $m_2$, $m_3$ and $m_4$ respectively. Which straight lines have negative slopes?",
       "$L_1$, $L_3$",
       figure="fig_cc3_1.png")
cb.add(K, N, 12, 135, "Concept Check 3 Q2", "short_answer",
       "Referring to the figure in Concept Check 3, arrange the slopes of the lines $L_1$, $L_2$, $L_3$ and $L_4$ in ascending order using the symbol '$<$'.",
       "$m_3 < m_1 < m_4 < m_2$",
       figure="fig_cc3_1.png")
# Concept Check 4 (p143 = 9.26)
cb.add(K, N, 13, 143, "Concept Check 4 Q1", "short_answer",
       "The table shows the slopes of $5$ straight lines $L_1$ to $L_5$:\n| Straight line | $L_1$ | $L_2$ | $L_3$ | $L_4$ | $L_5$ |\n| --- | --- | --- | --- | --- | --- |\n| Slope | $-\\frac{1}{5}$ | $5$ | $0.2$ | $-5$ | $\\frac{1}{5}$ |\nWhich two straight lines are parallel?",
       "$L_3$, $L_5$")
cb.add(K, N, 14, 143, "Concept Check 4 Q2", "short_answer",
       "Determine whether the straight line $L_1$ passing through $(2, 1)$ and $(5, 4)$ is parallel to the straight line $L_2$ passing through $(3, -2)$ and $(7, 2)$.",
       "Yes")
# Concept Check 5 (p146 = 9.29)
cb.add(K, N, 15, 146, "Concept Check 5 Q1", "short_answer",
       "The table shows the slopes of $6$ straight lines $L_1$ to $L_6$:\n| Straight line | $L_1$ | $L_2$ | $L_3$ | $L_4$ | $L_5$ | $L_6$ |\n| --- | --- | --- | --- | --- | --- | --- |\n| Slope | $3$ | $-3$ | $\\frac{1}{3}$ | $-\\frac{1}{3}$ | $0.3$ | $-0.3$ |\nIdentify all pairs of perpendicular lines.",
       "$L_1$ and $L_4$, $L_2$ and $L_3$")
cb.add(K, N, 16, 146, "Concept Check 5 Q2", "short_answer",
       "Determine whether $L_1$ passing through $(1, -3)$ and $(3, 1)$ is perpendicular to $L_2$ passing through $(-2, 4)$ and $(2, 2)$.",
       "Yes")
# Concept Check 6 (p154 = 9.37)
cb.add(K, N, 17, 154, "Concept Check 6 Q1", "single_choice",
       "$A(3, 8)$ and $B(-4, -7)$ are points on a rectangular coordinate plane. The coordinates of the mid-point of $AB$ are",
       "A",
       options=[
           "$\\left(\\frac{3 + (-4)}{2}, \\frac{8 + (-7)}{2}\\right)$.",
           "$(3 + (-4), 8 + (-7))$.",
           "$\\left(\\frac{3 - (-4)}{2}, \\frac{8 - (-7)}{2}\\right)$.",
           "$(3 - (-4), 8 - (-7))$.",
       ],
       correct=1)
cb.add(K, N, 18, 154, "Concept Check 6 Q2", "short_answer",
       "Find the coordinates of the mid-point of the line segment joining $(5, -7)$ and $(-12, 4)$.",
       "$(-3.5, -1.5)$")
cb.add(K, N, 19, 154, "Concept Check 6 Q3", "short_answer",
       "Find the coordinates of the mid-point of the line segment joining $(-8, 6)$ and $(-1, 10)$.",
       "$(-4.5, 8)$")
cb.add(K, N, 20, 154, "Concept Check 6 Q4", "short_answer",
       "Find the coordinates of the mid-point of the line segment joining $(0, -9)$ and $(-8, -11)$.",
       "$(-4, -10)$")
# Concept Check 7 (p157 = 9.40)
cb.add(K, N, 21, 157, "Concept Check 7 Q1", "single_choice",
       "If $P(x, y)$ is a point lying on the line segment joining $A(-12, 9)$ and $B(8, -11)$ such that $AP : PB = 1 : 2$, then",
       "B",
       options=[
           "$x = \\frac{1(-12) + 2(8)}{1 + 2}$.",
           "$x = \\frac{1(8) + 2(-12)}{1 + 2}$.",
           "$y = \\frac{1(8) + 2(-12)}{1 + 2}$.",
           "$y = \\frac{1(9) + 2(-11)}{1 + 2}$.",
       ],
       correct=2)
cb.add(K, N, 22, 157, "Concept Check 7 Q2", "short_answer",
       "In the figure, $P$ divides $AB$ internally such that $AP : PB = 1 : 5$. Find the coordinates of $P$.",
       "$(1, 4)$",
       figure="fig_cc7_2.png")
cb.add(K, N, 23, 157, "Concept Check 7 Q3", "short_answer",
       "In the figure, $P$ divides $AB$ internally such that $AP : PB = 4 : 3$. Find the coordinates of $P$.",
       "$(-1, 1)$",
       figure="fig_cc7_3.png")

# ==================== 09.05 Consolidation (1 - 16) ====================
N = "09.05 Consolidation"
K = "consolidation"
# Consolidation 1 (p127 = 9.10)
cb.add(K, N, 1, 127, "Consolidation 1 Q1", "short_answer",
       "(a) Find the distance between each of the following pairs of points.\n(i) $A(6, 30), B(-4, 6)$\n(ii) $P(-6, 18), Q(1, -6)$\n(b) Which line segment, $AB$ or $PQ$, is longer?",
       "(a) (i) $26$ units  (ii) $25$ units  (b) $AB$")
cb.add(K, N, 2, 127, "Consolidation 1 Q2", "short_answer",
       "The figure shows a rectangle $ABCD$. Find its area.",
       "$640$ sq. units",
       figure="fig_cons1_2.png")
cb.add(K, N, 3, 127, "Consolidation 1 Q3", "short_answer",
       "If the distance between $M(h, 7)$ and $N(0, -8)$ is $17$ units, where $h > 0$, find the value of $h$.",
       "$8$")
# Consolidation 2 (p138 = 9.21)
cb.add(K, N, 4, 138, "Consolidation 2 Q1", "short_answer",
       "(a) Find the slope of each of the following straight lines.\n(i) $L_1$: passes through $(-3, -5)$ and $(-7, -4)$\n(ii) $L_2$: passes through $(11, 4)$ and $(8, 9)$\n(b) Which line, $L_1$ or $L_2$, is steeper?",
       "(a) (i) $-\\frac{1}{4}$  (ii) $-\\frac{5}{3}$  (b) $L_2$")
cb.add(K, N, 5, 138, "Consolidation 2 Q2", "short_answer",
       "It is given that $P(3, 2)$, $Q(9, 4)$ and $R(r + 3, r - 1)$ are collinear. Find the value of $r$.",
       "$4.5$")
cb.add(K, N, 6, 138, "Consolidation 2 Q3", "short_answer",
       "If the $x$-intercept and the $y$-intercept of a straight line $L$ are $-6$ and $8$ respectively, find the slope of $L$.",
       "$\\frac{4}{3}$")
cb.add(K, N, 7, 138, "Consolidation 2 Q4", "short_answer",
       "The figure shows the rectangular coordinate plane in the Open Problem (see p. 9.2).\n(a) Determine whether $A$, $C$ and $D$ are collinear.\n(b) Is the polygon $OACD$ a triangle?\n(c) Whose method, Amy's or Hugo's, is correct?",
       "(a) No  (b) No  (c) Amy",
       figure="fig_cons2_4.png")
# Consolidation 3 (p148 = 9.31)
cb.add(K, N, 8, 148, "Consolidation 3 Q1", "short_answer",
       "Determine whether the straight line $L_1$ passing through $(2, -5)$ and $(6, -7)$ is parallel to, perpendicular to, or neither parallel nor perpendicular to $L_2$ passing through $(1, -3)$ and $(3, 1)$.",
       "Perpendicular")
cb.add(K, N, 9, 148, "Consolidation 3 Q2", "short_answer",
       "If $A(2, -1)$, $B(6, 7)$, $C(-3, 5)$ and $D(k, 13)$ satisfy $AB // CD$, find the value of $k$.",
       "$1$")
# Consolidation 4 (p155 = 9.38)
cb.add(K, N, 10, 155, "Consolidation 4 Q1", "short_answer",
       "Using the fact that the two diagonals of a parallelogram have the same mid-point, try to solve Example 9.10 (p. 9.28) and Example 9.12 (p. 9.30).",
       "For Example 9.10: mid-points of $PR$ and $QS$ are both $(3, 4)$, so $PQRS$ is a parallelogram. For Example 9.12: equating mid-points of $PR$ and $QS$ gives $b = -2$ and $r = -2$, $q = -3$.")
cb.add(K, N, 11, 155, "Consolidation 4 Q2", "short_answer",
       "Consider $A(-1, -2)$, $B(6, 5)$ and $P(h, h)$, where $AP = PB$. Someone claims that $h = \\frac{-1 + 6}{2} = 2.5$. Do you agree? Explain your answer.",
       "No")
cb.add(K, N, 12, 155, "Consolidation 4 Q3", "short_answer",
       "In the figure, $A$, $B$ and $C$ are the mid-points of $PQ$, $PR$ and $SR$ respectively.\n(a) Find the coordinates of $A$, $B$ and $C$.\n(b) Is $B$ the mid-point of $AC$? Explain your answer.",
       "(a) $A(-5, 4.5)$, $B(0, 5)$, $C(5, 5.5)$  (b) Yes",
       figure="fig_cons4_3.png")
# Consolidation 5 (p158 = 9.41)
cb.add(K, N, 13, 158, "Consolidation 5 Q1", "short_answer",
       "$P(h, 7)$ is a point lying on the line segment joining $A(-12, k)$ and $B(8, 14)$ such that $AP : PB = 3 : 7$. Find the values of $h$ and $k$.",
       "$h = -6$, $k = 4$")
cb.add(K, N, 14, 158, "Consolidation 5 Q2", "short_answer",
       "$P$ is a point lying on the line segment joining $A(-5, -2)$ and $B(4, 4)$ such that $AB : PB = 3 : 1$.\n(a) Find $AP : PB$.\n(b) Find the coordinates of $P$.",
       "(a) $2 : 1$  (b) $(1, 2)$")
# Consolidation 6 (p166 = 9.49)
cb.add(K, N, 15, 166, "Consolidation 6 Q1", "short_answer",
       "In the figure, $PQRS$ is a square. Prove that the diagonals of $PQRS$ are perpendicular to each other.",
       "$m_{PR} = \\frac{r - 0}{r - 0} = 1$, $m_{QS} = \\frac{r - 0}{0 - r} = -1$. Since $m_{PR} \\times m_{QS} = -1$, $PR \\perp QS$.",
       figure="fig_cons6_1.png")
cb.add(K, N, 16, 166, "Consolidation 6 Q2", "short_answer",
       "In the figure, $OXYZ$ is a rectangle. $M$ and $N$ are the mid-points of $OX$ and $YZ$ respectively. Prove that $ZM // NX$.",
       "$M = \\left(\\frac{h}{2}, 0\\right)$, $N = \\left(\\frac{h}{2}, k\\right)$. $m_{ZM} = \\frac{0 - k}{h/2 - 0} = -\\frac{2k}{h}$ and $m_{NX} = \\frac{0 - k}{h - h/2} = -\\frac{2k}{h}$. Since $m_{ZM} = m_{NX}$, $ZM // NX$.",
       figure="fig_cons6_2.png")

# ==================== 09.06 Exercise 9.1 (1 - 30) ====================
N = "09.06 Exercise 9.1"
K = "ex9_1"
cb.add(K, N, 1, 128, "Ex 9.1 Q1", "short_answer",
       "Find the distance between $A(0, -2)$ and $B(3, 2)$.",
       "$5$ units")
cb.add(K, N, 2, 128, "Ex 9.1 Q2", "short_answer",
       "Find the distance between $C(12, -1)$ and $D(0, 4)$.",
       "$13$ units")
cb.add(K, N, 3, 128, "Ex 9.1 Q3", "short_answer",
       "Find the distance between $E(17, -23)$ and $F(9, -8)$.",
       "$17$ units")
cb.add(K, N, 4, 128, "Ex 9.1 Q4", "short_answer",
       "Find the distance between $G(5, 18)$ and $H(-2, -6)$.",
       "$25$ units")
cb.add(K, N, 5, 128, "Ex 9.1 Q5", "short_answer",
       "Find the distance between $I(13, 6)$ and $J(-8, 26)$.",
       "$29$ units")
cb.add(K, N, 6, 128, "Ex 9.1 Q6", "short_answer",
       "Find the distance between $K(-3, -46)$ and $L(-15, -11)$.",
       "$37$ units")
cb.add(K, N, 7, 128, "Ex 9.1 Q7", "short_answer",
       "Find the length of the line segment $AB$ in the figure. (Leave the answer in surd form if necessary.)",
       "$2\\sqrt{13}$ units (or $\\sqrt{52}$ units)",
       figure="fig_ex91_7.png")
cb.add(K, N, 8, 128, "Ex 9.1 Q8", "short_answer",
       "Find the length of the line segment $CD$ in the figure. (Leave the answer in surd form if necessary.)",
       "$\\sqrt{58}$ units",
       figure="fig_ex91_8.png")
cb.add(K, N, 9, 128, "Ex 9.1 Q9", "short_answer",
       "Find the length of the line segment $AB$ in the figure. (Leave the answer in surd form if necessary.)",
       "$5$ units",
       figure="fig_ex91_9.png")
cb.add(K, N, 10, 128, "Ex 9.1 Q10", "short_answer",
       "Find the length of the line segment $CD$ in the figure. (Leave the answer in surd form if necessary.)",
       "$\\sqrt{269}$ units",
       figure="fig_ex91_10.png")
cb.add(K, N, 11, 128, "Ex 9.1 Q11", "short_answer",
       "Find the length of the line segment $AB$ in the figure. (Leave the answer in surd form if necessary.)",
       "$\\sqrt{41}$ units",
       figure="fig_ex91_11.png")
cb.add(K, N, 12, 128, "Ex 9.1 Q12", "short_answer",
       "Find the length of the line segment $CD$ in the figure. (Leave the answer in surd form if necessary.)",
       "$\\sqrt{85}$ units",
       figure="fig_ex91_12.png")
cb.add(K, N, 13, 129, "Ex 9.1 Q13", "short_answer",
       "The figure shows $\\triangle ABC$ on a rectangular coordinate plane.\n(a) Find the lengths of $AB$ and $BC$. (Leave the answers in surd form.)\n(b) Find the perimeter of $\\triangle ABC$, correct to $3$ significant figures.",
       "(a) $AB = \\sqrt{61}$ units, $BC = \\sqrt{40}$ units (or $2\\sqrt{10}$ units)  (b) $21.1$ units",
       figure="fig_ex91_13.png")
cb.add(K, N, 14, 129, "Ex 9.1 Q14", "short_answer",
       "In the figure, $A(-4, 1)$, $B(-2, 4)$ and $C(4, 0)$ are the vertices of a triangle with $\\angle ABC = 90^\\circ$.\n(a) Find the lengths of $AB$ and $BC$. (Leave the answers in surd form.)\n(b) Find the area of $\\triangle ABC$.",
       "(a) $AB = \\sqrt{13}$ units, $BC = \\sqrt{52}$ units (or $2\\sqrt{13}$ units)  (b) $13$ sq. units",
       figure="fig_ex91_14.png")
cb.add(K, N, 15, 129, "Ex 9.1 Q15", "short_answer",
       "In the figure, $A(1, 3)$, $B(5, 6)$, $C(11, -2)$ and $D(4, -1)$ are the vertices of a trapezium with $\\angle ABC = 90^\\circ$ and $AD // BC$.\n(a) Find the lengths of $AB$, $AD$ and $BC$.\n(b) Find the area of the trapezium $ABCD$.",
       "(a) $AB = 5$ units, $AD = 5$ units, $BC = 10$ units  (b) $37.5$ sq. units",
       figure="fig_ex91_15.png")
cb.add(K, N, 16, 129, "Ex 9.1 Q16", "short_answer",
       "$A(1, -8)$, $B(-4, -2)$ and $C(5, 0)$ are points on a rectangular coordinate plane. Which of the line segments, $AB$, $BC$ or $AC$, is the shortest?",
       "$AB$")
cb.add(K, N, 17, 129, "Ex 9.1 Q17", "short_answer",
       "Which of the points $P(8, 5)$, $Q(1, -6)$ and $R(14, -3)$ is closest to the point $X(7, -3)$?",
       "$Q$")
cb.add(K, N, 18, 129, "Ex 9.1 Q18", "short_answer",
       "In the figure, $A(4, 6)$, $B(-3, 5)$ and $C(5, -1)$ are the vertices of a triangle.\n(a) Find the lengths of $AB$, $BC$ and $CA$. (Leave the answers in surd form if necessary.)\n(b) Is $\\triangle ABC$ an isosceles triangle? Explain your answer.",
       "(a) $AB = \\sqrt{50}$ units (or $5\\sqrt{2}$ units), $BC = 10$ units, $CA = \\sqrt{50}$ units (or $5\\sqrt{2}$ units)  (b) Yes",
       figure="fig_ex91_18.png")
cb.add(K, N, 19, 129, "Ex 9.1 Q19", "short_answer",
       "In the figure, $A(a, 0)$, $B(6, 8)$ and $O$ are the vertices of an isosceles triangle with $OA = OB$. Find the value of $a$.",
       "$10$",
       figure="fig_ex91_19.png")
cb.add(K, N, 20, 130, "Ex 9.1 Q20", "short_answer",
       "The figure shows a rectangle $OABC$. Find its perimeter and area. (Give the answers correct to $3$ significant figures if necessary.)",
       "Perimeter $= 13.4$ units, area $= 10$ sq. units",
       figure="fig_ex91_20.png")
cb.add(K, N, 21, 130, "Ex 9.1 Q21", "short_answer",
       "The figure shows $\\triangle ABC$ on a rectangular coordinate plane.\n(a) Is $\\triangle ABC$ a right-angled triangle? Explain your answer.\n(b) Find the area of $\\triangle ABC$.",
       "(a) Yes  (b) $37.5$ sq. units",
       figure="fig_ex91_21.png")
cb.add(K, N, 22, 130, "Ex 9.1 Q22", "short_answer",
       "The figure shows a rhombus $OPQR$ on a rectangular coordinate plane.\n(a) Find the lengths of $PR$ and $OQ$. Hence, or otherwise, find the area of $OPQR$.\n(b) Find the perimeter of $OPQR$. (Give the answers correct to $3$ significant figures if necessary.)",
       "(a) $PR = 4.24$ units, $OQ = 7.07$ units, area $= 15$ sq. units  (b) $16.5$ units",
       figure="fig_ex91_22.png")
cb.add(K, N, 23, 130, "Ex 9.1 Q23", "short_answer",
       "In the figure, $AB = AC$. $AB$ is parallel to the $y$-axis.\n(a) Write down the value of $h$.\n(b) Hence, find the value of $k$.",
       "(a) $1$  (b) $5$",
       figure="fig_ex91_23.png")
cb.add(K, N, 24, 130, "Ex 9.1 Q24", "short_answer",
       "The coordinates of the points $A$ and $B$ are $(0, -8)$ and $(8, -4)$ respectively. If $C$ is a point lying on the $x$-axis such that $AC = BC$, find the coordinates of $C$.",
       "$(1, 0)$")
cb.add(K, N, 25, 130, "Ex 9.1 Q25", "short_answer",
       "$A(0, a)$, $B(6, 0)$ and $C(8, -6)$ are points on a rectangular coordinate plane. If $B$ is equidistant from $A$ and $C$, find all the possible values of $a$.",
       "$2$, $-2$")
cb.add(K, N, 26, 131, "Ex 9.1 Q26", "short_answer",
       "In the figure, $A(0, 6)$, $B(b, 0)$ and $D(d, 0)$ are the three vertices of a triangle. $C(-2.5, 0)$ is a point lying on the line segment $BD$.\n(a) Find the length of $AC$.\n(b) It is given that $AC = BC = CD$.\n(i) Find the values of $b$ and $d$.\n(ii) Hence, determine whether $\\triangle BAD$ is a right-angled triangle.",
       "(a) $6.5$ units  (b) (i) $b = -9$, $d = 4$  (ii) Yes",
       figure="fig_ex91_26.png")
cb.add(K, N, 27, 131, "Ex 9.1 Q27", "short_answer",
       "The figure shows a rhombus $ABCD$. $A(0, a)$ is a point lying on the $y$-axis. The coordinates of $B$ and $D$ are $(0, -8)$ and $(4, 0)$ respectively.\n(a) Find the value of $a$.\n(b) Find the coordinates of $C$.",
       "(a) $-3$  (b) $(4, -5)$",
       figure="fig_ex91_27.png")
cb.add(K, N, 28, 131, "Ex 9.1 Q28", "short_answer",
       "In the figure, the length of the line segment joining $A(0, a)$ and $B(15, 0)$ is $17$ units.\n(a) Find the value of $a$.\n(b) (i) Find the area of $\\triangle AOB$.\n(ii) Find the shortest distance from the origin to $AB$.",
       "(a) $8$  (b) (i) $60$ sq. units  (ii) $\\frac{120}{17}$ units (or $7.06$ units)",
       figure="fig_ex91_28.png")
cb.add(K, N, 29, 131, "Ex 9.1 Q29", "short_answer",
       "The figure shows a parallelogram $ABCD$ with $BC = 2AB$.\n(a) Find the value of $c$.\n(b) (i) Find the area of the parallelogram $ABCD$.\n(ii) Find the perpendicular distance from $B$ to $CD$.",
       "(a) $10$  (b) (i) $30$ sq. units  (ii) $6$ units",
       figure="fig_ex91_29.png")
cb.add(K, N, 30, 131, "Ex 9.1 Q30", "short_answer",
       "The figure shows a square $ABCD$.\n(a) Prove that $k = 4h + 2$.\n(b) By considering $\\triangle ABC$, find the coordinates of $B$.",
       "(a) Since $AB = BC$, $(h + 4)^2 + (k - 3)^2 = (h - 4)^2 + (k - 1)^2$, which simplifies to $k = 4h + 2$.  (b) $(1, 6)$",
       figure="fig_ex91_30.png")

# ==================== 09.07 Exercise 9.2 (1 - 29) ====================
N = "09.07 Exercise 9.2"
K = "ex9_2"
cb.add(K, N, 1, 139, "Ex 9.2 Q1", "short_answer",
       "In each of the following figures, find the slope of the straight line passing through $A$ and $B$.\n(a) Figure (a)\n(b) Figure (b)\n(c) Figure (c)",
       "(a) $-1$  (b) $\\frac{7}{8}$  (c) $\\frac{1}{2}$",
       figure="fig_ex92_1.png")
cb.add(K, N, 2, 139, "Ex 9.2 Q2", "short_answer",
       "The figure shows $5$ straight lines $L_1$, $L_2$, $L_3$, $L_4$ and $L_5$ with slopes $m_1$, $m_2$, $m_3$, $m_4$ and $m_5$ respectively.\n(a) Which straight lines have positive slopes?\n(b) Arrange the slopes of these lines in descending order using the symbol '$>$'.",
       "(a) $L_3, L_4, L_5$  (b) $m_5 > m_3 > m_4 > m_1 > m_2$",
       figure="fig_ex92_2.png")
cb.add(K, N, 3, 139, "Ex 9.2 Q3", "short_answer",
       "Write down the $x$-intercept and the $y$-intercept of the straight line in the figure.",
       "$x$-intercept $= -2$, $y$-intercept $= 7$",
       figure="fig_ex92_3.png")
cb.add(K, N, 4, 139, "Ex 9.2 Q4", "short_answer",
       "In each of the following figures, find the slope of the line segment $AB$.\n(a) Figure (a)\n(b) Figure (b)",
       "(a) $-\\frac{1}{3}$  (b) $\\frac{1}{2}$",
       figure="fig_ex92_4.png")
cb.add(K, N, 5, 139, "Ex 9.2 Q5", "short_answer",
       "Find the slope of the straight line passing through each of the following pairs of points.\n(a) $A(9, 1), B(4, 2)$\n(b) $C(-7, -8), D(5, 8)$\n(c) $M(8, 3), N(-16, 3)$\n(d) $P(-11, -2), Q(7, -17)$\n(e) $S(0, 9), T(-2, -5)$\n(f) $R(-6, 8), S(-6, -1)$",
       "(a) $-\\frac{1}{5}$  (b) $\\frac{4}{3}$  (c) $0$  (d) $-\\frac{5}{6}$  (e) $7$  (f) Undefined")
cb.add(K, N, 6, 140, "Ex 9.2 Q6", "short_answer",
       "Find the slopes of all sides of the triangle $ABC$ in the figure.",
       "$m_{AB} = -\\frac{1}{3}$, $m_{BC} = \\frac{1}{3}$, $m_{AC} =$ undefined",
       figure="fig_ex92_6.png")
cb.add(K, N, 7, 140, "Ex 9.2 Q7", "short_answer",
       "Find the slopes of all sides of the quadrilateral $PQRS$ in the figure.",
       "$m_{PQ} = \\frac{7}{2}$, $m_{QR} = -\\frac{1}{5}$, $m_{RS} = 6$, $m_{PS} = 0$",
       figure="fig_ex92_7.png")
cb.add(K, N, 8, 140, "Ex 9.2 Q8", "short_answer",
       "A straight line $L$ passes through $(3, 4)$ and its $y$-intercept is $-5$. Find the slope of $L$.",
       "$3$")
cb.add(K, N, 9, 140, "Ex 9.2 Q9", "short_answer",
       "If the slope of the straight line passing through $A(h, 6)$ and $B(-3, -2)$ is $\\frac{2}{3}$, find the value of $h$.",
       "$9$")
cb.add(K, N, 10, 140, "Ex 9.2 Q10", "short_answer",
       "If the slope of the straight line passing through $A(0, -7)$ and $B(4k + 5, 8)$ is $-5$, find the value of $k$.",
       "$-2$")
cb.add(K, N, 11, 140, "Ex 9.2 Q11", "short_answer",
       "If the slope of the straight line passing through $A(a, 0)$ and $B(6, 2a - 4)$ is $-\\frac{2}{5}$, find the value of $a$.",
       "$1$")
cb.add(K, N, 12, 140, "Ex 9.2 Q12", "short_answer",
       "In the figure, the slope of the straight line passing through $A$ and $B$ is $-\\frac{3}{8}$. If $A$ lies on the $y$-axis, find the coordinates of $A$.",
       "$(0, 9)$",
       figure="fig_ex92_12.png")
cb.add(K, N, 13, 140, "Ex 9.2 Q13", "short_answer",
       "The slope of a straight line $L$ passing through $A(-5, 3)$ is $\\frac{1}{2}$. Find the $x$-intercept of $L$.",
       "$-11$")
cb.add(K, N, 14, 140, "Ex 9.2 Q14", "short_answer",
       "Prove that the three points $C(-5, 7)$, $D(-2, -2)$ and $E(2, -14)$ are collinear.",
       "$m_{CD} = \\frac{-2 - 7}{-2 - (-5)} = -3$ and $m_{DE} = \\frac{-14 - (-2)}{2 - (-2)} = -3$. Since $m_{CD} = m_{DE}$ and $D$ is a common point, $C$, $D$ and $E$ are collinear.")
cb.add(K, N, 15, 140, "Ex 9.2 Q15", "short_answer",
       "Do the three points $P(-2, 9)$, $Q(1, 3)$ and $R(4, -3)$ lie on the same straight line? Explain your answer.",
       "Yes")
cb.add(K, N, 16, 140, "Ex 9.2 Q16", "short_answer",
       "$A(-12, 2)$, $B(-5, -3)$ and $C(6, -7)$ are the vertices of a triangle on a rectangular coordinate plane.\n(a) Find the slopes of the line segments $AB$, $BC$ and $AC$.\n(b) Which line segment is the steepest?",
       "(a) $m_{AB} = -\\frac{5}{7}$, $m_{BC} = -\\frac{4}{11}$, $m_{AC} = -\\frac{1}{2}$  (b) $AB$")
cb.add(K, N, 17, 141, "Ex 9.2 Q17", "short_answer",
       "The figure shows a straight line with $x$-intercept $a$ and $y$-intercept $2a$, where $a > 0$. Find the slope of the straight line.",
       "$-2$",
       figure="fig_ex92_17.png")
cb.add(K, N, 18, 141, "Ex 9.2 Q18", "short_answer",
       "$L_1$ is a straight line passing through $A(-6, 8)$ and $B(3, -4)$ while $L_2$ is a straight line passing through $C(12, -5)$ and $D(7, d)$. If the slopes of $L_1$ and $L_2$ are the same, find the value of $d$.",
       "$\\frac{5}{3}$")
cb.add(K, N, 19, 141, "Ex 9.2 Q19", "short_answer",
       "In the figure, if $P(-2, 1)$, $Q(4, k)$ and $R(2, 5)$ are collinear, find the value of $k$.",
       "$7$",
       figure="fig_ex92_19.png")
cb.add(K, N, 20, 141, "Ex 9.2 Q20", "short_answer",
       "It is given that $P(12, -8)$, $Q(2r + 8, 4 - r)$ and $R(5 + 2r, 6 - r)$ are collinear. Find the value of $r$.",
       "$10$")
cb.add(K, N, 21, 141, "Ex 9.2 Q21", "short_answer",
       "In the figure, the straight line passes through $A(-6, -2)$ and $B(3, 4)$. Find the $x$-intercept of the straight line.",
       "$-3$",
       figure="fig_ex92_21.png")
cb.add(K, N, 22, 141, "Ex 9.2 Q22", "short_answer",
       "Find the $y$-intercept of the straight line passing through $X(-5, 7)$ and $Y(-2, -2)$.",
       "$-8$")
cb.add(K, N, 23, 141, "Ex 9.2 Q23", "short_answer",
       "Consider a triangle $ABC$ with vertices $A(7, 3k - 1)$, $B(8, -9)$ and $C(k + 1, 5)$. It is given that the slope of $AC$ is $-\\frac{3}{5}$.\n(a) Find the value of $k$.\n(b) Someone claims that $AB$ has the largest slope among the three sides of $\\triangle ABC$. Do you agree? Explain your answer.",
       "(a) $1$  (b) No")
cb.add(K, N, 24, 141, "Ex 9.2 Q24", "short_answer",
       "In the figure, a straight line $L$ passes through $P(-10, -9)$ and cuts the $x$-axis and the $y$-axis at $H$ and $K$ respectively. If $3OH = 2OK$, find the coordinates of $H$ and $K$.",
       "$H(-4, 0)$, $K(0, 6)$",
       figure="fig_ex92_24.png")
cb.add(K, N, 25, 142, "Ex 9.2 Q25", "short_answer",
       "Consider the three points $A(-2, 7)$, $B(2, 3)$ and $C(6, -1)$.\n(a) Prove that $C$ lies on the straight line passing through $A$ and $B$.\n(b) Is $B$ the mid-point of the line segment $AC$? Explain your answer.",
       "(a) $m_{AB} = -1$ and $m_{BC} = -1$, so $A, B, C$ are collinear.  (b) Yes",
       )
cb.add(K, N, 26, 142, "Ex 9.2 Q26", "short_answer",
       "$A(5, -3)$ is rotated clockwise about the origin through $270^\\circ$ to a point $A'$.\n(a) Find the coordinates of $A'$.\n(b) Find the slope of $AA'$.",
       "(a) $(3, 5)$  (b) $-4$")
cb.add(K, N, 27, 142, "Ex 9.2 Q27", "short_answer",
       "The coordinates of $A$ and $B$ are $(2, 3)$ and $(-3, -2)$ respectively. $A$ is rotated anti-clockwise about the origin $O$ through $90^\\circ$ to $A'$. $B$ is reflected with respect to the $y$-axis to $B'$.\n(a) Find the coordinates of $A'$ and $B'$.\n(b) Are $A'$, $O$ and $B'$ collinear? Explain your answer.",
       "(a) $A'(-3, 2)$, $B'(3, -2)$  (b) Yes")
cb.add(K, N, 28, 142, "Ex 9.2 Q28", "short_answer",
       "In the figure, $L_1$ is a straight line passing through $A(-5, -1)$ while $L_2$ is a straight line passing through $B(3, 0)$. $L_1$ and $L_2$ intersect at $C(k, 5)$. The slope of $L_2$ is $2.5$ times the slope of $L_1$.\n(a) Find the value of $k$.\n(b) $L_1$ cuts the $x$-axis at $D$.\n(i) Find the coordinates of $D$.\n(ii) Find the area of $\\triangle BCD$.",
       "(a) $7$  (b) (i) $(-3, 0)$  (ii) $15$ sq. units",
       figure="fig_ex92_28.png")
cb.add(K, N, 29, 142, "Ex 9.2 Q29", "short_answer",
       "$A(a, 5)$ and $B(3, b)$ are points lying on the graph of the equation $10x - 6y = 15$.\n(a) Find the values of $a$ and $b$.\n(b) Find the slope of the graph of the equation $10x - 6y = 15$.",
       "(a) $a = 4.5$, $b = 2.5$  (b) $\\frac{5}{3}$",
       figure="fig_ex92_29.png")

# ==================== 09.08 Exercise 9.3 (1 - 31) ====================
N = "09.08 Exercise 9.3"
K = "ex9_3"
cb.add(K, N, 1, 149, "Ex 9.3 Q1", "short_answer",
       "The slope of a straight line $L$ is $\\frac{6}{7}$. The following table shows the slopes of $6$ other straight lines.\n| Straight line | $L_1$ | $L_2$ | $L_3$ | $L_4$ | $L_5$ | $L_6$ |\n| --- | --- | --- | --- | --- | --- | --- |\n| Slope | $\\frac{6}{7}$ | $-\\frac{6}{7}$ | $\\frac{7}{6}$ | $-\\frac{7}{6}$ | $1\\frac{1}{6}$ | $-1\\frac{1}{6}$ |\n(a) Which of the above straight lines is/are parallel to $L$?\n(b) Which of the above straight lines is/are perpendicular to $L$?",
       "(a) $L_1$  (b) $L_4, L_6$",
       figure="fig_ex93_1.png")
cb.add(K, N, 2, 149, "Ex 9.3 Q2", "short_answer",
       "$L_1$ and $L_2$ are two straight lines on a rectangular coordinate plane. $L_1$ passes through $A(3, -5)$ and $B(-1, 1)$.\n(a) Find the slope of $L_1$.\n(b) If $L_1 // L_2$, find the slope of $L_2$.",
       "(a) $-\\frac{3}{2}$  (b) $-\\frac{3}{2}$")
cb.add(K, N, 3, 149, "Ex 9.3 Q3", "short_answer",
       "$L_1$ and $L_2$ are two straight lines on a rectangular coordinate plane. $L_2$ passes through $C(6, 3)$ and $D(-4, 5)$.\n(a) Find the slope of $L_2$.\n(b) If $L_1 \\perp L_2$, find the slope of $L_1$.",
       "(a) $-\\frac{1}{5}$  (b) $5$")
cb.add(K, N, 4, 149, "Ex 9.3 Q4", "short_answer",
       "In the figure, the straight line $L$ is parallel to $AB$. Find the slope of $L$.",
       "$\\frac{2}{3}$",
       figure="fig_ex93_4.png")
cb.add(K, N, 5, 149, "Ex 9.3 Q5", "short_answer",
       "In the figure, the straight line $L$ is parallel to $AB$. Find the slope of $L$.",
       "$-\\frac{3}{5}$",
       figure="fig_ex93_5.png")
cb.add(K, N, 6, 149, "Ex 9.3 Q6", "short_answer",
       "The slope of $L_1$ is $6$. $L_2$ passes through $(7, 7)$ and $(8, 13)$. Prove that $L_1 // L_2$.",
       "$m_2 = \\frac{13 - 7}{8 - 7} = 6 = m_1$. Therefore $L_1 // L_2$.")
cb.add(K, N, 7, 149, "Ex 9.3 Q7", "short_answer",
       "The slope of $L_1$ is $\\frac{3}{4}$. $L_2$ passes through $(-5, 3)$ and $(-1, 6)$. Prove that $L_1 // L_2$.",
       "$m_2 = \\frac{6 - 3}{-1 - (-5)} = \\frac{3}{4} = m_1$. Therefore $L_1 // L_2$.")
cb.add(K, N, 8, 149, "Ex 9.3 Q8", "short_answer",
       "In the figure, the straight line $L$ is perpendicular to $AB$. Find the slope of $L$.",
       "$\\frac{5}{6}$",
       figure="fig_ex93_8.png")
cb.add(K, N, 9, 149, "Ex 9.3 Q9", "short_answer",
       "In the figure, the straight line $L$ is perpendicular to $AB$. Find the slope of $L$.",
       "$-\\frac{7}{3}$",
       figure="fig_ex93_9.png")
cb.add(K, N, 10, 150, "Ex 9.3 Q10", "short_answer",
       "The slope of $L_1$ is $-6$. $L_2$ passes through $(2, 5)$ and $(-4, 4)$. Prove that $L_1 \\perp L_2$.",
       "$m_2 = \\frac{4 - 5}{-4 - 2} = \\frac{1}{6}$. Since $m_1 \\times m_2 = (-6) \\times \\frac{1}{6} = -1$, $L_1 \\perp L_2$.")
cb.add(K, N, 11, 150, "Ex 9.3 Q11", "short_answer",
       "The slope of $L_1$ is $-\\frac{5}{8}$. $L_2$ passes through $(6, 4)$ and $(1, -4)$. Prove that $L_1 \\perp L_2$.",
       "$m_2 = \\frac{-4 - 4}{1 - 6} = \\frac{8}{5}$. Since $m_1 \\times m_2 = -\\frac{5}{8} \\times \\frac{8}{5} = -1$, $L_1 \\perp L_2$.")
cb.add(K, N, 12, 150, "Ex 9.3 Q12", "short_answer",
       "$A(0, 2)$, $B(12, 8)$, $C(8, 0)$ and $D(-4, -6)$ are points on a rectangular coordinate plane. Prove that $AB // CD$.",
       "$m_{AB} = \\frac{8 - 2}{12 - 0} = \\frac{1}{2}$ and $m_{CD} = \\frac{-6 - 0}{-4 - 8} = \\frac{1}{2}$. Since $m_{AB} = m_{CD}$, $AB // CD$.")
cb.add(K, N, 13, 150, "Ex 9.3 Q13", "short_answer",
       "$P(2, 8)$, $Q(10, -2)$, $R(-6, 2)$ and $S(-2, -3)$ are points on a rectangular coordinate plane. Is $PQ$ parallel to $RS$? Explain your answer.",
       "Yes")
cb.add(K, N, 14, 150, "Ex 9.3 Q14", "short_answer",
       "$P(9, 9)$, $Q(7, 3)$ and $R(1, 5)$ are points on a rectangular coordinate plane. Prove that $PQ \\perp QR$.",
       "$m_{PQ} = \\frac{3 - 9}{7 - 9} = 3$ and $m_{QR} = \\frac{5 - 3}{1 - 7} = -\\frac{1}{3}$. Since $m_{PQ} \\times m_{QR} = -1$, $PQ \\perp QR$.")
cb.add(K, N, 15, 150, "Ex 9.3 Q15", "short_answer",
       "$A(9, 1)$, $B(-3, 9)$, $C(-11, -3)$ and $D(-5, 6)$ are points on a rectangular coordinate plane. Is $AB$ perpendicular to $CD$? Explain your answer.",
       "Yes")
cb.add(K, N, 16, 150, "Ex 9.3 Q16", "short_answer",
       "In the figure, $L_1$ passes through $A(1, -2)$ and $B(7, 2)$.\n(a) Find the slope of $L_1$.\n(b) $L_2$ passes through $C$ and $D(6, 5)$, where $C$ is a point lying on the $y$-axis. If $L_1 // L_2$, find the coordinates of $C$.",
       "(a) $\\frac{2}{3}$  (b) $(0, 1)$",
       figure="fig_ex93_16.png")
cb.add(K, N, 17, 150, "Ex 9.3 Q17", "short_answer",
       "In the figure, $L_1$ passes through $A(-6, 1)$ and $B(2, -3)$.\n(a) Find the slope of $L_1$.\n(b) $L_2$ passes through $(-1, 2)$. If $L_1 // L_2$, find the $x$-intercept of $L_2$.",
       "(a) $-\\frac{1}{2}$  (b) $3$",
       figure="fig_ex93_17.png")
cb.add(K, N, 18, 150, "Ex 9.3 Q18", "short_answer",
       "In the figure, the $x$-intercept and the $y$-intercept of $L_1$ are $-6$ and $4$ respectively.\n(a) Find the slope of $L_1$.\n(b) $L_2$ passes through $(1, 9)$ and cuts the $x$-axis at a point $C$. If $L_1 \\perp L_2$, find the coordinates of $C$.",
       "(a) $\\frac{2}{3}$  (b) $(7, 0)$",
       figure="fig_ex93_18.png")
cb.add(K, N, 19, 150, "Ex 9.3 Q19", "short_answer",
       "Consider two points $A(-9, 0)$ and $B(-1, -6)$.\n(a) Find the slope of the straight line joining $A$ and $B$.\n(b) $L$ is a straight line passing through $C(-7, 0)$ and $D(-d, d)$. If $L$ is perpendicular to $AB$, find the value of $d$.",
       "(a) $-\\frac{3}{4}$  (b) $4$",
       figure="fig_ex93_19.png")
cb.add(K, N, 20, 151, "Ex 9.3 Q20", "short_answer",
       "$A(4k, -4)$ and $B(12, 0)$ are points lying on $L_1$.\n(a) Prove that the slope of $L_1$ is $\\frac{1}{3 - k}$.\n(b) $L_2$ passes through $C(5 - k, -10)$ and $D(16, -4)$. If $L_1 // L_2$, find the value of $k$.",
       "(a) $m_{AB} = \\frac{0 - (-4)}{12 - 4k} = \\frac{4}{4(3 - k)} = \\frac{1}{3 - k}$.  (b) $1.4$")
cb.add(K, N, 21, 151, "Ex 9.3 Q21", "short_answer",
       "$A(-2, 16)$ and $B(r, r + 18)$ are points lying on $L_1$.\n(a) Find the slope of $L_1$.\n(b) $L_2$ passes through $D(-8, 10)$. If $L_1 \\perp L_2$, find the $y$-intercept of $L_2$.",
       "(a) $1$  (b) $2$")
cb.add(K, N, 22, 151, "Ex 9.3 Q22", "short_answer",
       "The figure shows a quadrilateral $ABCD$ with vertices $A(-8, 6)$, $B(0, 4)$, $C(2, -6)$ and $D(-6, -4)$. Determine whether $ABCD$ is a parallelogram.",
       "Yes",
       figure="fig_ex93_22.png")
cb.add(K, N, 23, 151, "Ex 9.3 Q23", "short_answer",
       "The figure shows a quadrilateral $PQRS$ with vertices $P(2, 12)$, $Q(10, 6)$, $R(-2, -10)$ and $S(-10, -4)$.\n(a) Prove that $PQRS$ is a parallelogram.\n(b) Someone claims that $PQRS$ is a rectangle. Do you agree? Explain your answer.",
       "(a) $m_{PQ} = m_{SR} = -\\frac{3}{4}$ and $m_{QR} = m_{PS} = \\frac{4}{3}$, so $PQRS$ is a parallelogram.  (b) Yes",
       figure="fig_ex93_23.png")
cb.add(K, N, 24, 151, "Ex 9.3 Q24", "short_answer",
       "The figure shows a quadrilateral $ABCD$ with vertices $A(-2, 2)$, $B(k, 3)$, $C(h, 0)$ and $D(-3, -1)$.\n(a) Find the slope of $AD$.\n(b) It is given that $AD // BC$.\n(i) Prove that $h = k - 1$.\n(ii) Someone claims that $AD = BC$. Do you agree? Explain your answer.",
       "(a) $3$  (b) (i) $m_{BC} = \\frac{3 - 0}{k - h} = 3 \\implies k - h = 1 \\implies h = k - 1$.  (ii) Yes",
       figure="fig_ex93_24.png")
cb.add(K, N, 25, 151, "Ex 9.3 Q25", "short_answer",
       "Consider a square $ABCD$ with vertices $A(-1, a)$, $B(b, -1)$, $C(2, -3)$ and $D(4, 2)$. Find the values of $a$ and $b$.",
       "$a = 4$, $b = -3$")
cb.add(K, N, 26, 152, "Ex 9.3 Q26", "short_answer",
       "The figure shows a quadrilateral $PQRS$. It is given that $OR : OS = 1 : 4$ and $PS // QR$.\n(a) Prove that $PQRS$ is a parallelogram.\n(b) If $PR \\perp QS$, find the coordinates of $R$.",
       "(a) Since $OR : OS = 1 : 4$, $m_{RS} = \\frac{1}{4}$. Also $m_{PQ} = \\frac{10 - 8}{2 - (-6)} = \\frac{1}{4}$, so $PQ // RS$ and $PQRS$ is a parallelogram.  (b) $(0, 2)$",
       figure="fig_ex93_26.png")
cb.add(K, N, 27, 152, "Ex 9.3 Q27", "short_answer",
       "$A(7, 3)$ is rotated anti-clockwise about the origin through $270^\\circ$ to a point $A'$. $B(-2, -6)$ is translated to the left by $3$ units and then upwards by $7$ units to a point $B'$.\n(a) Find the coordinates of $A'$ and $B'$.\n(b) Is $AB$ perpendicular to $A'B'$? Explain your answer.",
       "(a) $A'(3, -7)$, $B'(-5, 1)$  (b) Yes")
cb.add(K, N, 28, 152, "Ex 9.3 Q28", "short_answer",
       "$A(-1, 2)$ is translated to the right by $4$ units and then downwards by $4$ units to a point $A'$. $B(2, 1)$ is reflected with respect to the vertical line which passes through $(-2, 0)$ to a point $B'$.\n(a) Find the coordinates of $A'$ and $B'$.\n(b) Is $AB$ parallel to $A'B'$? Explain your answer.",
       "(a) $A'(3, -2)$, $B'(-6, 1)$  (b) Yes")
cb.add(K, N, 29, 152, "Ex 9.3 Q29", "short_answer",
       "In the figure, the slope of $L_1$ is $2$. $L_1$ cuts the $x$-axis at $A$ and $L_2$ cuts the $y$-axis at $B$. $L_1$ and $L_2$ are perpendicular to each other and intersect at $C(-8, -6)$.\n(a) Find the coordinates of $A$ and $B$.\n(b) Find the area of the quadrilateral $OACB$.",
       "(a) $A(-5, 0)$, $B(0, -10)$  (b) $55$ sq. units",
       figure="fig_ex93_29.png")
cb.add(K, N, 30, 152, "Ex 9.3 Q30", "short_answer",
       "In the figure, $OABC$ is a trapezium with $OC // AB$. Let $D(h, k)$ be a point lying on $OC$ such that $OC \\perp AD$.\n(a) (i) Prove that $h = -4k$.\n(ii) Find the coordinates of $D$.\n(b) Find the area of the trapezium $OABC$.",
       "(a) (i) $m_{OC} = -\\frac{1}{4}$, so $m_{AD} = 4 = \\frac{k - 3}{h - 5}$. Since $k = -\\frac{h}{4}$, $h = -4k$.  (ii) $(4, -1)$  (b) $34$ sq. units",
       figure="fig_ex93_30.png")
cb.add(K, N, 31, 152, "Ex 9.3 Q31", "short_answer",
       "In the figure, $ABC$ is a triangle with vertices $A(2, 0)$, $B(8, 6)$ and $C(16, -2)$.\n(a) Prove that $\\angle ABC = 90^\\circ$.\n(b) Find the area of $\\triangle ABC$.\n(c) $AC$ represents a straight path. A frog is resting at $B$. Ben has a tool that can catch a frog within a distance of $7$ m. He claims that he can find a location along the path $AC$ to catch the frog using the tool. Do you agree? Explain your answer. (Assume that $1$ unit in the rectangular coordinate plane represents an actual distance of $1$ m.)",
       "(a) $m_{AB} = 1$, $m_{BC} = -1$, $m_{AB} \\times m_{BC} = -1$, so $\\angle ABC = 90^\\circ$.  (b) $48$ sq. units  (c) Yes",
       figure="fig_ex93_31.png")

# ==================== 09.09 Exercise 9.4 (1 - 30) ====================
N = "09.09 Exercise 9.4"
K = "ex9_4"
cb.add(K, N, 1, 159, "Ex 9.4 Q1", "short_answer",
       "Find the coordinates of the mid-point $M$ of $AB$ in the figure.",
       "$(2, -1)$",
       figure="fig_ex94_1.png")
cb.add(K, N, 2, 159, "Ex 9.4 Q2", "short_answer",
       "Find the coordinates of the mid-point $M$ of $AB$ in the figure.",
       "$(-1, 1)$",
       figure="fig_ex94_2.png")
cb.add(K, N, 3, 159, "Ex 9.4 Q3", "short_answer",
       "Find the coordinates of the mid-point of the line segment joining each of the following pairs of points.\n(a) $A(6, -3), B(-8, 11)$\n(b) $C(4, 5), D(8, -9)$\n(c) $E(-5, 10), F(2, 0)$\n(d) $G(-13, -6), H(5, 8)$",
       "(a) $(-1, 4)$  (b) $(6, -2)$  (c) $(-1.5, 5)$  (d) $(-4, 1)$")
cb.add(K, N, 4, 159, "Ex 9.4 Q4", "short_answer",
       "Find the values of the unknowns in the figure, where $M$ is the mid-point of $AB$.",
       "$h = 4$, $k = -5$",
       figure="fig_ex94_4.png")
cb.add(K, N, 5, 159, "Ex 9.4 Q5", "short_answer",
       "Find the values of the unknowns in the figure, where $M$ is the mid-point of $AB$.",
       "$a = 3$, $b = 2$",
       figure="fig_ex94_5.png")
cb.add(K, N, 6, 159, "Ex 9.4 Q6", "short_answer",
       "If $M(3, -7)$ is the mid-point of the line segment joining $A$ and $B(11, -5)$, find the coordinates of $A$.",
       "$(-5, -9)$")
cb.add(K, N, 7, 159, "Ex 9.4 Q7", "short_answer",
       "If $M(c, 5)$ is the mid-point of the line segment joining $C(-20, -3)$ and $D(8, d)$, find the values of $c$ and $d$.",
       "$c = -6$, $d = 13$")
cb.add(K, N, 8, 159, "Ex 9.4 Q8", "short_answer",
       "In the figure, $P$ divides $AB$ internally such that $AP : PB = 1 : 4$. Find the coordinates of $P$.",
       "$(-1, -2)$",
       figure="fig_ex94_8.png")
cb.add(K, N, 9, 159, "Ex 9.4 Q9", "short_answer",
       "In the figure, $P$ divides $AB$ internally such that $AP : PB = 5 : 3$. Find the coordinates of $P$.",
       "$(3, -10)$",
       figure="fig_ex94_9.png")
cb.add(K, N, 10, 160, "Ex 9.4 Q10", "short_answer",
       "In each of the following, $P$ is a point lying on the line segment $AB$. Find the coordinates of $P$.\n(a) $A(-9, -2), B(7, 10), AP : PB = 3 : 1$\n(b) $A(11, -8), B(-3, 13), AP : PB = 4 : 3$\n(c) $A(0, 3), B(14, 10), AP : PB = 2 : 5$\n(d) $A(-6, 4), B(5, -8), AP : PB = 4 : 7$",
       "(a) $(3, 7)$  (b) $(3, 4)$  (c) $(4, 5)$  (d) $\\left(-2, -\\frac{4}{11}\\right)$")
cb.add(K, N, 11, 160, "Ex 9.4 Q11", "short_answer",
       "In the figure, $P$ divides $UV$ internally such that $UP : PV = 5 : 1$. Find the coordinates of $U$.",
       "$(1, 3)$",
       figure="fig_ex94_11.png")
cb.add(K, N, 12, 160, "Ex 9.4 Q12", "short_answer",
       "In the figure, $P$ divides $UV$ internally such that $UP : PV = 2 : 3$. Find the coordinates of $U$.",
       "$(-8, -6)$",
       figure="fig_ex94_12.png")
cb.add(K, N, 13, 160, "Ex 9.4 Q13", "short_answer",
       "If $P(4, -3)$ is a point lying on the line segment joining $X$ and $Y(-1, -13)$ such that $XP : PY = 4 : 5$, find the coordinates of $X$.",
       "$(8, 5)$")
cb.add(K, N, 14, 160, "Ex 9.4 Q14", "short_answer",
       "If $P(5, 9)$ is a point lying on the line segment joining $Z(h, 13)$ and $W(-16, k)$ such that $ZP : PW = 2 : 7$, find the values of $h$ and $k$.",
       "$h = 11$, $k = -5$")
cb.add(K, N, 15, 160, "Ex 9.4 Q15", "short_answer",
       "In the figure, $P$ and $Q$ divide the line segment joining $A(-9, -6)$ and $B(3, 3)$ into $3$ equal parts. Find the coordinates of $P$ and $Q$.",
       "$P(-5, -3)$, $Q(-1, 0)$",
       figure="fig_ex94_15.png")
cb.add(K, N, 16, 160, "Ex 9.4 Q16", "short_answer",
       "In the figure, $P$ is an internal point of division of $AB$. Find $AP : PB$.",
       "$1 : 3$",
       figure="fig_ex94_16.png")
cb.add(K, N, 17, 160, "Ex 9.4 Q17", "short_answer",
       "In the figure, $P$ is an internal point of division of $AB$. Find $AP : PB$.",
       "$2 : 1$",
       figure="fig_ex94_17.png")
cb.add(K, N, 18, 160, "Ex 9.4 Q18", "short_answer",
       "In what ratio does the $x$-axis divide the line segment joining $A(8, -4)$ and $B(1, 10)$ internally?",
       "$2 : 5$")
cb.add(K, N, 19, 161, "Ex 9.4 Q19", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. The diagonals $AC$ and $BD$ intersect at $E$.\n(a) Find the coordinates of $E$.\n(b) Hence, find the coordinates of $B$.",
       "(a) $(-2, 0.5)$  (b) $(-5, 2)$",
       figure="fig_ex94_19.png")
cb.add(K, N, 20, 161, "Ex 9.4 Q20", "short_answer",
       "In the figure, $E$, $F$, $G$ and $H$ are the mid-points of the sides of quadrilateral $ABCD$.\n(a) Find the coordinates of $E$, $F$, $G$ and $H$.\n(b) Are the mid-points of $EG$ and $FH$ the same? Explain your answer.",
       "(a) $E(-6, 1.5)$, $F(0, -2.5)$, $G(6.5, 2.5)$, $H(0.5, 6.5)$  (b) Yes",
       figure="fig_ex94_20.png")
cb.add(K, N, 21, 161, "Ex 9.4 Q21", "short_answer",
       "$A(9, -12)$ and $E(-7, 8)$ are the end-points of a line segment. If $C$ is the mid-point of $AE$, $B$ is the mid-point of $AC$, and $D$ is the mid-point of $CE$, find the coordinates of $B$ and $D$.",
       "$B(5, -7)$, $D(-3, 3)$")
cb.add(K, N, 22, 161, "Ex 9.4 Q22", "short_answer",
       "In the figure, $P(1, 2)$ and $Q(2, 0)$ are the mid-points of $AB$ and $AC$ respectively.\n(a) Find the coordinates of $B$ and $C$.\n(b) Is $BC$ perpendicular to $AC$? Explain your answer.",
       "(a) $B(-3, 1)$, $C(-1, -3)$  (b) No",
       figure="fig_ex94_22.png")
cb.add(K, N, 23, 161, "Ex 9.4 Q23", "short_answer",
       "In the figure, $P$, $Q$ and $R$ are the mid-points of the sides of $\\triangle ABC$.\n(a) Find the coordinates of $P$, $Q$ and $R$.\n(b) Is $ARPQ$ a parallelogram? Explain your answer.",
       "(a) $P(2, 0)$, $Q(-3, 5)$, $R(-6, -2)$  (b) Yes",
       figure="fig_ex94_23.png")
cb.add(K, N, 24, 161, "Ex 9.4 Q24", "short_answer",
       "In the figure, $R$ is a point lying on the $x$-axis. The slope of the line segment $QR$ is $-\\frac{3}{4}$. $M$ and $N$ are the mid-points of $PQ$ and $QR$ respectively.\n(a) Find the coordinates of $R$.\n(b) Find the coordinates of $M$ and $N$.\n(c) Someone claims that $PR // MN$. Do you agree? Explain your answer.",
       "(a) $(-3, 0)$  (b) $M(3, -1)$, $N(1, -3)$  (c) Yes",
       figure="fig_ex94_24.png")
cb.add(K, N, 25, 162, "Ex 9.4 Q25", "short_answer",
       "In the figure, $AB$ cuts the $x$-axis at $C$.\n(a) Find $AC : CB$.\n(b) Find the $x$-intercept of $AB$.",
       "(a) $3 : 5$  (b) $-4$",
       figure="fig_ex94_25.png")
cb.add(K, N, 26, 162, "Ex 9.4 Q26", "short_answer",
       "$P(-4, 7)$ is a point lying on the line segment joining $H$ and $K(-24, 12)$ such that $HP : HK = 3 : 8$.\n(a) Find the coordinates of $H$.\n(b) Suppose $HK$ passes through $Q(a, 9)$.\n(i) Find $HQ : QK$.\n(ii) Find the value of $a$.",
       "(a) $(8, 4)$  (b) (i) $5 : 3$  (ii) $-12$")
cb.add(K, N, 27, 162, "Ex 9.4 Q27", "short_answer",
       "In the figure, $AB$ cuts the $x$-axis and the $y$-axis at $P$ and $Q$ respectively.\n(a) (i) Find $AP : PB$.\n(ii) Find the coordinates of $P$.\n(b) (i) Find $AQ : QB$.\n(ii) Find the coordinates of $Q$.",
       "(a) (i) $4 : 5$  (ii) $(-5, 0)$  (b) (i) $2 : 1$  (ii) $(0, 3)$",
       figure="fig_ex94_27.png")
cb.add(K, N, 28, 162, "Ex 9.4 Q28", "short_answer",
       "In the figure, $AB = AD$ and $BC = DC$. $P$ divides $AC$ internally in the ratio $4 : 7$.\n(a) Find the coordinates of $P$.\n(b) (i) Prove that $BP = PD$.\n(ii) Is $P$ the mid-point of $BD$? Explain your answer.",
       "(a) $(0, 3)$  (b) (i) $BP = \\sqrt{(2 - 0)^2 + (0 - 3)^2} = \\sqrt{13}$ units, $PD = \\sqrt{(-3 - 0)^2 + (5 - 3)^2} = \\sqrt{13}$ units, so $BP = PD$.  (ii) No",
       figure="fig_ex94_28.png")
cb.add(K, N, 29, 162, "Ex 9.4 Q29", "short_answer",
       "In the figure, the line segments $AC$ and $DE$ intersect at $B$. $A$ and $B$ are points lying on the $y$-axis and the $x$-axis respectively.\n(a) Find the coordinates of $B$.\n(b) Suppose that $AC \\perp DE$.\n(i) Find the coordinates of $A$.\n(ii) If the coordinates of $C$ are $(12, -2)$, find $AB : BC$.",
       "(a) $(9, 0)$  (b) (i) $(0, 6)$  (ii) $3 : 1$",
       figure="fig_ex94_29.png")
cb.add(K, N, 30, 162, "Ex 9.4 Q30", "short_answer",
       "In the figure, $E$ is a point lying on $AD$. $AC$ cuts the $x$-axis at $B$.\n(a) (i) Find $AB : BC$.\n(ii) Find the coordinates of $B$.\n(b) If $AB \\times AD = AC \\times AE$, find the coordinates of $E$.",
       "(a) (i) $1 : 3$  (ii) $(5, 0)$  (b) $(4, 1.5)$",
       figure="fig_ex94_30.png")

# ==================== 09.10 Exercise 9.5 (1 - 13) ====================
N = "09.10 Exercise 9.5"
K = "ex9_5"
cb.add(K, N, 1, 166, "Ex 9.5 Q1", "short_answer",
       "In the figure, $ABCD$ is a rectangle.\n(a) Express the coordinates of $D$ in terms of $a$ and $b$.\n(b) Prove that the diagonals of $ABCD$ bisect each other.",
       "(a) $(a, b)$  (b) Mid-point of $AC = \\left(\\frac{a}{2}, \\frac{b}{2}\\right)$ and mid-point of $BD = \\left(\\frac{a}{2}, \\frac{b}{2}\\right)$. Since they are the same, the diagonals bisect each other.",
       figure="fig_ex95_1.png")
cb.add(K, N, 2, 166, "Ex 9.5 Q2", "short_answer",
       "In the figure, $OABC$ is a square. $M$ and $N$ are the mid-points of $OA$ and $OC$ respectively.\n(a) Express the coordinates of $M$ and $N$ in terms of $a$.\n(b) Prove that $BN = CM$.",
       "(a) $M\\left(-\\frac{a}{2}, 0\\right)$, $N\\left(0, \\frac{a}{2}\\right)$  (b) $BN = \\sqrt{a^2 + \\left(\\frac{a}{2}\\right)^2} = \\frac{\\sqrt{5}}{2}a = CM$.",
       figure="fig_ex95_2.png")
cb.add(K, N, 3, 166, "Ex 9.5 Q3", "short_answer",
       "In the figure, $OPQR$ is a square. $M$ is a point lying on $QR$ such that $QM = MR$.\n(a) Express the coordinates of $P$ and $M$ in terms of $r$.\n(b) Prove that $PM = OM$.",
       "(a) $P(0, 4r)$, $M(4r, 2r)$  (b) $PM = \\sqrt{(4r)^2 + (-2r)^2} = 2\\sqrt{5}r = OM$.",
       figure="fig_ex95_3.png")
cb.add(K, N, 4, 167, "Ex 9.5 Q4", "short_answer",
       "In the figure, $\\triangle OAB$ is a right-angled triangle. $M$ is the mid-point of $AB$. Prove that $AM = OM = BM$.",
       "$M\\left(\\frac{a}{2}, \\frac{b}{2}\\right)$. $AM = OM = BM = \\frac{1}{2}\\sqrt{a^2 + b^2}$.",
       figure="fig_ex95_4.png")
cb.add(K, N, 5, 167, "Ex 9.5 Q5", "short_answer",
       "In the figure, $\\triangle OAB$ is an isosceles triangle with $OA = OB$. $M$ is a point lying on $AB$ such that $OM \\perp AB$.\n(a) Prove that $h = -k$.\n(b) Prove that $M$ is the mid-point of $AB$.",
       "(a) $m_{AB} = \\frac{-a - (-b)}{b - a} = 1$. Since $OM \\perp AB$, $m_{OM} = \\frac{k}{h} = -1 \\implies h = -k$.  (b) Since $M$ lies on $AB$ and $h = -k$, $h = \\frac{a+b}{2}$ and $k = -\\frac{a+b}{2}$, so $M$ is the mid-point of $AB$.",
       figure="fig_ex95_5.png")
cb.add(K, N, 6, 167, "Ex 9.5 Q6", "short_answer",
       "In the figure, $M$ is the mid-point of $AC$.\n(a) Prove that $AC \\perp OB$.\n(b) Prove that $M$ lies on $OB$.",
       "(a) $m_{AC} = \\frac{-2a - 0}{0 - (-2a)} = -1$, $m_{OB} = \\frac{-b}{-b} = 1$. Since $m_{AC} \\times m_{OB} = -1$, $AC \\perp OB$.  (b) $M(-a, -a)$, so $m_{OM} = 1 = m_{OB}$; hence $M$ lies on $OB$.",
       figure="fig_ex95_6.png")
cb.add(K, N, 7, 167, "Ex 9.5 Q7", "short_answer",
       "In the figure, $D(2b, 0)$, $E(3b, h)$ and $F(b, h)$ are the mid-points of $BC$, $AC$ and $AB$ respectively.\n(a) Prove that $\\triangle DEF$ is an isosceles triangle.\n(b) Prove that the area of $\\triangle ABC$ is $4$ times the area of $\\triangle DEF$.",
       "(a) $DF = DE = \\sqrt{b^2 + h^2}$, so $\\triangle DEF$ is isosceles.  (b) Area of $\\triangle ABC = \\frac{1}{2}(4b)(2h) = 4bh$ and area of $\\triangle DEF = \\frac{1}{2}(2b)(h) = bh$, so $\\text{Area}(\\triangle ABC) = 4\\,\\text{Area}(\\triangle DEF)$.",
       figure="fig_ex95_7.png")
cb.add(K, N, 8, 167, "Ex 9.5 Q8", "short_answer",
       "In the figure, $OABC$ is a rectangle and $OCDE$ is a parallelogram.\n(a) Express the coordinates of $B$ and $E$ in terms of $p$, $q$, $r$ and $s$.\n(b) Prove that $AE // BD$.",
       "(a) $B(q, p)$, $E(r - q, s)$  (b) $m_{AE} = \\frac{s - p}{r - q} = m_{BD}$, so $AE // BD$.",
       figure="fig_ex95_8.png")
cb.add(K, N, 9, 168, "Ex 9.5 Q9", "short_answer",
       "The figure shows a quadrilateral $ABCD$. $P$, $Q$, $R$ and $S$ are the mid-points of $AB$, $BC$, $CD$ and $DA$ respectively.\n(a) Prove that $PQ // AC // SR$.\n(b) Prove that $PQ = SR$.",
       "(a) $P\\left(\\frac{a}{2}, \\frac{b}{2}\\right)$, $Q\\left(\\frac{c}{2}, 0\\right)$, $R\\left(\\frac{c+d}{2}, \\frac{e}{2}\\right)$, $S\\left(\\frac{a+d}{2}, \\frac{b+e}{2}\\right)$. $m_{PQ} = m_{AC} = m_{SR} = \\frac{b}{a - c}$, so $PQ // AC // SR$.  (b) $PQ = SR = \\frac{1}{2}\\sqrt{(a - c)^2 + b^2}$.",
       figure="fig_ex95_9.png")
cb.add(K, N, 10, 168, "Ex 9.5 Q10", "short_answer",
       "The figure shows a quadrilateral $ABCD$. $P$, $Q$, $R$ and $S$ are the mid-points of $AB$, $BC$, $CD$ and $DA$ respectively.\n(a) Prove that $ABCD$ is a rhombus.\n(b) Prove that $PQRS$ is a rectangle.",
       "(a) All four sides $AB = BC = CD = DA = \\sqrt{h^2 + k^2}$, so $ABCD$ is a rhombus.  (b) $PQ // RS$ and $PS // QR$ with $PQ$ horizontal and $QR$ vertical, so $\\angle PQR = 90^\\circ$ and $PQRS$ is a rectangle.",
       figure="fig_ex95_10.png")
cb.add(K, N, 11, 168, "Ex 9.5 Q11", "short_answer",
       "In the figure, $A(0, -2a)$, $B(-2b, 0)$ and $C(2c, 0)$ are the vertices of a triangle. $M$ is a point lying on $BC$ such that $AM = BM = CM$.\n(a) (i) Express the coordinates of $M$ in terms of $b$ and $c$.\n(ii) Prove that $a^2 = bc$.\n(b) Prove that $BA \\perp AC$.",
       "(a) (i) $(c - b, 0)$  (ii) $AM = BM \\implies (c - b)^2 + 4a^2 = (b + c)^2 \\implies 4a^2 = 4bc \\implies a^2 = bc$.  (b) $m_{AB} \\times m_{AC} = \\left(-\\frac{a}{b}\\right)\\left(\\frac{a}{c}\\right) = -\\frac{a^2}{bc} = -1$, so $BA \\perp AC$.",
       figure="fig_ex95_11.png")
cb.add(K, N, 12, 168, "Ex 9.5 Q12", "short_answer",
       "The figure shows a square $ABCD$. $P$, $Q$, $R$ and $S$ divide $AB$, $BC$, $CD$ and $DA$ internally in the ratio $1 : 3$ respectively. $PR$ and $QS$ intersect at $T$.\n(a) Prove that $PR \\perp QS$.\n(b) Prove that $PR$ and $QS$ bisect each other.",
       "(a) $P\\left(0, \\frac{3a}{4}\\right)$, $Q\\left(\\frac{a}{4}, 0\\right)$, $R\\left(a, \\frac{a}{4}\\right)$, $S\\left(\\frac{3a}{4}, a\\right)$. $m_{PR} = -\\frac{1}{2}$, $m_{QS} = 2$, so $m_{PR} \\times m_{QS} = -1$ and $PR \\perp QS$.  (b) Mid-points of $PR$ and $QS$ are both $\\left(\\frac{a}{2}, \\frac{a}{2}\\right)$, so they bisect each other.",
       figure="fig_ex95_12.png")
cb.add(K, N, 13, 168, "Ex 9.5 Q13", "short_answer",
       "The figure shows a trapezium $OABC$, where $AB // OC$ and $AO = BC$. $M$ is the point of intersection of $AC$ and $OB$.\n(a) Express the coordinates of $B$ in terms of $a$ and $b$.\n(b) (i) Suppose that $AM : MC = 1 : r$. By expressing the coordinates of $M$ in terms of $a$, $b$ and $r$, find the value of $r$.\n(ii) Hence, prove that the coordinates of $M$ are $(1.5a, 0.75b)$.",
       "(a) $(2a, b)$  (b) (i) $r = 3$  (ii) Substituting $r = 3$ gives $M\\left(\\frac{3(a) + 1(3a)}{4}, \\frac{3(b) + 1(0)}{4}\\right) = (1.5a, 0.75b)$.",
       figure="fig_ex95_13.png")

# ==================== 09.11 Chapter Quiz (1 - 10) ====================
N = "09.11 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 169, "Chapter Quiz 1", "short_answer",
       "Determine whether the following statement is true or false:\n$A(-15, 8)$ and $B(15, -20)$ are points on a rectangular coordinate plane. $A$ is closer to the origin.",
       "True")
cb.add(K, N, 2, 169, "Chapter Quiz 2", "short_answer",
       "Determine whether the following statement is true or false:\nIf the slope of the straight line $L_1$ is $\\frac{3}{4}$ and $L_1 \\perp L_2$, then the slope of the straight line $L_2$ is $\\frac{3}{4}$.",
       "False")
cb.add(K, N, 3, 169, "Chapter Quiz 3", "short_answer",
       "Determine whether the following statement is true or false:\nIf $ABCD$ is a rectangle on a rectangular coordinate plane, then the product of the slopes of its diagonals must be $-1$.",
       "False")
cb.add(K, N, 4, 169, "Chapter Quiz 4", "single_choice",
       "In the figure, $L_1$, $L_2$ and $L_3$ are straight lines. If $m_1$, $m_2$ and $m_3$ are the slopes of $L_1$, $L_2$ and $L_3$ respectively, which of the following is true?",
       "B",
       options=[
           "$m_1 < m_2 < m_3$",
           "$m_2 < m_1 < m_3$",
           "$m_1 < m_3 < m_2$",
           "$m_3 < m_1 < m_2$",
       ],
       correct=2,
       figure="fig_cq_4.png")
cb.add(K, N, 5, 169, "Chapter Quiz 5", "single_choice",
       "In the figure, $P$ is a point lying on the $x$-axis such that $AP = PB$. Find the coordinates of $P$.",
       "A",
       options=["$(-1, 0)$", "$(0, -1)$", "$(1, 0)$", "$(0, 1)$"],
       correct=1,
       figure="fig_cq_5.png")
cb.add(K, N, 6, 169, "Chapter Quiz 6", "single_choice",
       "In the figure, $OACB$ is a parallelogram. The coordinates of $C$ are",
       "D",
       options=[
           "$(2a, 2a)$.",
           "$(2b, 2b)$.",
           "$(2a + 2b, 2a + 2b)$.",
           "$(a + b, a + b)$.",
       ],
       correct=4,
       figure="fig_cq_6.png")
cb.add(K, N, 7, 170, "Chapter Quiz 7", "short_answer",
       "In the figure, $ABCD$ is a trapezium with $AB // DC$.\n(a) Find the value of $a$.\n(b) Find the difference between the lengths of $AB$ and $CD$.",
       "(a) $1$  (b) $5$ units",
       figure="fig_cq_7.png")
cb.add(K, N, 8, 170, "Chapter Quiz 8", "short_answer",
       "In the figure, $\\triangle ABC$ is a right-angled triangle with $\\angle BAC = 90^\\circ$. $AB$ and $AC$ cut the $x$-axis and the $y$-axis at $P$ and $Q$ respectively.\n(a) Find the coordinates of $P$.\n(b) Is $Q$ the mid-point of $AC$? Explain your answer.",
       "(a) $(-11, 0)$  (b) Yes",
       figure="fig_cq_8.png")
cb.add(K, N, 9, 170, "Chapter Quiz 9", "short_answer",
       "In the figure, $AC$ and $OB$ intersect at $P(h, k)$, where $BP : PO = 1 : r$ and $AP : PC = 1 : s$.\n(a) Prove that $h = -2k$.\n(b) Hence, find the values of $r$ and $s$.",
       "(a) $m_{OP} = m_{OB} \\implies \\frac{k}{h} = -\\frac{1}{2} \\implies h = -2k$.  (b) $r = \\frac{3}{2}$ (or $1.5$), $s = 2$",
       figure="fig_cq_9.png")
cb.add(K, N, 10, 170, "Chapter Quiz 10", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AO$ and $AB$ respectively. $BM$ and $ON$ intersect at $P$.\n(a) Express the coordinates of $M$ and $N$ in terms of $a$ and $b$.\n(b) Prove that $OP : PN = 2 : 1$.",
       "(a) $M(2a, b)$, $N(3a, -3b)$  (b) Since $P$ lies on $ON$, $P(3at, -3bt)$. Using collinearity of $B, P, M$ gives $t = \\frac{2}{3}$, so $OP : PN = 2 : 1$.",
       figure="fig_cq_10.png")

# ==================== 09.12 Revision Exercise 9 (1 - 59) ====================
N = "09.12 Revision Exercise 9"
K = "revision_ex9"
cb.add(K, N, 1, 171, "Rev 9 Q1", "short_answer",
       "Find the distance between each of the following pairs of points. (Leave the answers in surd form if necessary.)\n(a) $A(3, 4), B(-5, -2)$\n(b) $C(0, -6), D(9, 6)$\n(c) $E(-7, 1), F(4, -3)$",
       "(a) $10$ units  (b) $15$ units  (c) $\\sqrt{137}$ units")
cb.add(K, N, 2, 171, "Rev 9 Q2", "short_answer",
       "Which of the points, $X(1, 5)$ or $Y(-6, -2)$, is farther from $P(4, -4)$? Explain your answer.",
       "$Y$")
cb.add(K, N, 3, 171, "Rev 9 Q3", "short_answer",
       "Consider $\\triangle ABC$ with vertices $A(-3, 2)$, $B(4, -2)$ and $C(5, 3)$.\n(a) Find the length of each side of $\\triangle ABC$. (Leave the answers in surd form.)\n(b) State the type of $\\triangle ABC$.",
       "(a) $AB = \\sqrt{65}$ units, $BC = \\sqrt{26}$ units, $CA = \\sqrt{65}$ units  (b) Isosceles triangle")
cb.add(K, N, 4, 171, "Rev 9 Q4", "short_answer",
       "Find the slope of the straight line passing through each of the following pairs of points.\n(a) $G(8, 1), H(-4, -2)$\n(b) $M(-5, 1), N(3, -13)$\n(c) $P(2, 10), Q(7, 0)$",
       "(a) $\\frac{1}{4}$  (b) $-\\frac{7}{4}$  (c) $-2$")
cb.add(K, N, 5, 171, "Rev 9 Q5", "short_answer",
       "The figure shows three straight lines $L_1$, $L_2$ and $L_3$ with slopes $m_1$, $m_2$ and $m_3$ respectively. Arrange the slopes of these lines in descending order using the symbol '$>$'.",
       "$m_1 > m_3 > m_2$",
       figure="fig_rev9_5.png")
cb.add(K, N, 6, 171, "Rev 9 Q6", "short_answer",
       "Consider the three points $P(7, 1)$, $Q(4, 5)$ and $R(2, -3)$. Which of the line segments, $PQ$, $QR$ or $RP$, has the smallest slope? Explain your answer.",
       "$PQ$")
cb.add(K, N, 7, 171, "Rev 9 Q7", "short_answer",
       "Are the three points $X(-7, 3)$, $Y(8, -3)$ and $Z(13, -5)$ collinear? Explain your answer.",
       "Yes")
cb.add(K, N, 8, 171, "Rev 9 Q8", "short_answer",
       "If the $x$-intercept of a straight line passing through $A(-5, -5)$ and $B(b, 5)$ is $3$, find the value of $b$.",
       "$11$")
cb.add(K, N, 9, 171, "Rev 9 Q9", "short_answer",
       "Determine whether $L_1$ and $L_2$ are parallel or perpendicular:\nSlope of $L_1 = -1$, $L_2$ passes through $P(5, 6)$ and $Q(-6, -5)$.",
       "Perpendicular")
cb.add(K, N, 10, 171, "Rev 9 Q10", "short_answer",
       "Determine whether $L_1$ and $L_2$ are parallel or perpendicular:\n$L_1$ passes through $A(-5, -1)$ and $B(3, 11)$, $L_2$ passes through $C(6, 4)$ and its $y$-intercept is $-5$.",
       "Parallel")
cb.add(K, N, 11, 172, "Rev 9 Q11", "short_answer",
       "Consider the four points $P(-1, 2)$, $Q(11, 5)$, $R(k, -1)$ and $S(5, -3)$. If $PQ // RS$, find the value of $k$.",
       "$13$")
cb.add(K, N, 12, 172, "Rev 9 Q12", "short_answer",
       "Consider the three points $X(1, 2)$, $Y(7, -8)$ and $Z(22, k)$. If $\\angle XYZ = 90^\\circ$, find the value of $k$.",
       "$1$")
cb.add(K, N, 13, 172, "Rev 9 Q13", "short_answer",
       "In the figure, $L_1$ passes through $(6, 2)$ and $(-2, -8)$. $L_2$ passes through $(0, 4)$ and $(-4, b)$.\n(a) If $L_1$ is parallel to $L_2$, find the value of $b$.\n(b) $L_3$ passes through $(a, -7)$. If $L_1$ is perpendicular to $L_3$ and they intersect at $(2, -3)$, find the value of $a$.",
       "(a) $-1$  (b) $7$",
       figure="fig_rev9_13.png")
cb.add(K, N, 14, 172, "Rev 9 Q14", "short_answer",
       "In the figure, $L_1$ cuts the $x$-axis at $Q(-11, 0)$. $L_1$ and $L_2$ are perpendicular to each other and intersect at $R(-2, 6)$.\n(a) Find the slopes of $L_1$ and $L_2$.\n(b) Find the $y$-intercept of $L_2$.",
       "(a) $m_1 = \\frac{2}{3}$, $m_2 = -\\frac{3}{2}$  (b) $3$",
       figure="fig_rev9_14.png")
cb.add(K, N, 15, 172, "Rev 9 Q15", "short_answer",
       "Find the coordinates of the mid-point of the line segment joining each of the following pairs of points.\n(a) $A(8, -5), B(2, 3)$\n(b) $C(11, 2), D(-3, 14)$",
       "(a) $(5, -1)$  (b) $(4, 8)$")
cb.add(K, N, 16, 172, "Rev 9 Q16", "short_answer",
       "If $M(5, 1)$ is the mid-point of the line segment joining $X(3, -7)$ and $Y$, find the coordinates of $Y$.",
       "$(7, 9)$")
cb.add(K, N, 17, 172, "Rev 9 Q17", "short_answer",
       "The figure shows a quadrilateral $ABCD$. $P$, $Q$, $R$ and $S$ are the mid-points of $AB$, $BC$, $CD$ and $DA$ respectively. $M$ and $N$ are the mid-points of $PS$ and $QR$ respectively.\n(a) Find the coordinates of $M$ and $N$.\n(b) Do $A$, $M$ and $N$ lie on the same straight line? Explain your answer.",
       "(a) $M(0.5, 3.5)$, $N(5.5, 2.5)$  (b) No",
       figure="fig_rev9_17.png")
cb.add(K, N, 18, 172, "Rev 9 Q18", "short_answer",
       "If $P$ divides the line segment joining $A(-12, 4)$ and $B(6, -5)$ internally in the ratio $5 : 4$, find the coordinates of $P$.",
       "$(-2, -1)$")
cb.add(K, N, 19, 173, "Rev 9 Q19", "short_answer",
       "If $C$ is a point lying on the line segment joining $A(12, 2)$ and $B(-3, -8)$ such that $AC : CB = 4 : 1$, find the coordinates of $C$.",
       "$(0, -6)$")
cb.add(K, N, 20, 173, "Rev 9 Q20", "short_answer",
       "In the figure, $C$ divides $AB$ internally in the ratio $3 : 2$. $C$ lies on the $x$-axis. Find the values of $h$ and $k$.",
       "$h = 4$, $k = -3$",
       figure="fig_rev9_20.png")
cb.add(K, N, 21, 173, "Rev 9 Q21", "short_answer",
       "In the figure, the line segment joining $P$ and $Q$ cuts the $x$-axis at $D$.\n(a) Find $PD : DQ$.\n(b) Find the coordinates of $D$.",
       "(a) $2 : 3$  (b) $(-7, 0)$",
       figure="fig_rev9_21.png")
cb.add(K, N, 22, 173, "Rev 9 Q22", "short_answer",
       "In the figure, $A$ is a point lying on the $x$-axis. $O$ is the mid-point of $AB$.\n(a) Express the coordinates of $A$ in terms of $a$.\n(b) Prove that $\\triangle ABC$ is an equilateral triangle.",
       "(a) $(-a, 0)$  (b) $AB = 2a$, $AC = \\sqrt{a^2 + 3a^2} = 2a$, $BC = \\sqrt{a^2 + 3a^2} = 2a$, so $\\triangle ABC$ is equilateral.",
       figure="fig_rev9_22.png")
cb.add(K, N, 23, 173, "Rev 9 Q23", "short_answer",
       "In the figure, $OABC$ is a square. $C$ is a point lying on the $x$-axis. $M$ and $N$ are the mid-points of $OA$ and $AB$ respectively. Prove that\n(a) $BM \\perp CN$,\n(b) $BM = CN$.",
       "(a) $m_{BM} = \\frac{1}{2}$, $m_{CN} = -2$, $m_{BM} \\times m_{CN} = -1$, so $BM \\perp CN$.  (b) $BM = CN = \\frac{\\sqrt{5}}{2}a$.",
       figure="fig_rev9_23.png")
cb.add(K, N, 24, 173, "Rev 9 Q24", "short_answer",
       "In the figure, $OABC$ is a rectangle. $A$ and $C$ are points lying on the $x$-axis and the $y$-axis respectively. $D$ is a point lying on $OA$ such that $AD = 4OD$. Prove that $\\triangle BCD$ is a right-angled triangle.",
       "$D(b, 0)$, $C(0, 2b)$. $m_{CD} = -2$, $m_{BD} = \\frac{1}{2}$. Since $m_{CD} \\times m_{BD} = -1$, $\\angle CDB = 90^\\circ$, so $\\triangle BCD$ is a right-angled triangle.",
       figure="fig_rev9_24.png")
cb.add(K, N, 25, 173, "Rev 9 Q25", "short_answer",
       "In the figure, $ABCD$ and $CDEF$ are parallelograms. Prove that\n(a) $AE = BF$,\n(b) $AE // BF$.",
       "(a) $A(a, b + h)$, $E(c, d + h)$, so $AE = \\sqrt{(c - a)^2 + (d - b)^2} = BF$.  (b) $m_{AE} = \\frac{d - b}{c - a} = m_{BF}$, so $AE // BF$.",
       figure="fig_rev9_25.png")
cb.add(K, N, 26, 174, "Rev 9 Q26", "short_answer",
       "Suppose that $A(k, -2)$, $B(7, 2)$ and $C(-3, 2)$ are the vertices of an isosceles triangle with $AB = AC$. Find the value of $k$.",
       "$2$")
cb.add(K, N, 27, 174, "Rev 9 Q27", "short_answer",
       "$A(b + 3, 1 - a)$ and $B(2b, a + 2)$ are points on a rectangular coordinate plane, where $b \\ne 3$.\n(a) Express the slope of the straight line passing through $A$ and $B$ in terms of $a$ and $b$.\n(b) Are $A$, $B$ and $C(4b - 6, 5a + 4)$ collinear? Explain your answer.",
       "(a) $\\frac{2a + 1}{b - 3}$  (b) Yes")
cb.add(K, N, 28, 174, "Rev 9 Q28", "short_answer",
       "The coordinates of the points $A$ and $D$ are $(-25, 15)$ and $(15, -25)$ respectively. $B$ and $C$ are points lying on the line segment joining $A$ and $D$ such that $AB : BC : CD = 1 : 2 : 2$. Find the coordinates of $B$ and $C$.",
       "$B(-17, 7)$, $C(-1, -9)$")
cb.add(K, N, 29, 174, "Rev 9 Q29", "short_answer",
       "Consider the two points $A(-14, 27)$ and $B(-2, 3)$ as shown in the figure.\n(a) If $P$ divides $AB$ internally in the ratio $5 : 1$, find the coordinates of $P$.\n(b) If $B$ divides $AQ$ internally in the ratio $3 : 2$, find the coordinates of $Q$.\n(c) Find $PB : BQ$.",
       "(a) $(-4, 7)$  (b) $(6, -13)$  (c) $1 : 4$",
       figure="fig_rev9_29.png")
cb.add(K, N, 30, 174, "Rev 9 Q30", "short_answer",
       "The figure shows a parallelogram $ABCD$. $E$ is the point of intersection of the diagonals $AC$ and $BD$.\n(a) Find the coordinates of $E$ and $C$.\n(b) Is $ABCD$ a rectangle? Explain your answer.",
       "(a) $E(-0.5, 6)$, $C(8, 8)$  (b) Yes",
       figure="fig_rev9_30.png")
cb.add(K, N, 31, 174, "Rev 9 Q31", "short_answer",
       "It is given that $P(-2, 3)$ and $Q(4, -9)$ are the end-points of a line segment. $L$ is a straight line passing through the mid-point of $PQ$. If $R(9, a)$ is a point lying on $L$ and $L$ is perpendicular to $PQ$, find the value of $a$.",
       "$1$")
cb.add(K, N, 32, 174, "Rev 9 Q32", "short_answer",
       "$A(1, 5)$, $B(10, -2)$ and $C(7, 7)$ are points on a rectangular coordinate plane. $O$ is the origin.\n(a) (i) Is $OA$ perpendicular to $OB$? Explain your answer.\n(ii) Is $CA$ perpendicular to $CB$? Explain your answer.\n(b) Find the area of the quadrilateral $OACB$.",
       "(a) (i) Yes  (ii) Yes  (b) $39$ sq. units")
cb.add(K, N, 33, 175, "Rev 9 Q33", "short_answer",
       "In the figure, $L_1$ is parallel to $L_2$ and perpendicular to $L_3$. $A(a, 2)$ is the point of intersection of $L_1$ and $L_3$.\n(a) Find the value of $a$.\n(b) Find the slope of $L_3$.\n(c) Find the coordinates of the point of intersection of $L_2$ and $L_3$.",
       "(a) $7$  (b) $\\frac{4}{3}$  (c) $(4, -2)$",
       figure="fig_rev9_33.png")
cb.add(K, N, 34, 175, "Rev 9 Q34", "short_answer",
       "In the figure, $A$ and $B$ are points lying on the graph of the equation $2y = -3x$. $AC$ is a horizontal line segment and $BC$ is a vertical line segment.\n(a) Find the coordinates of $A$ and $B$.\n(b) Find the length of $AB$. (Leave the answer in surd form.)",
       "(a) $A(4, -6)$, $B(-2, 3)$  (b) $3\\sqrt{13}$ units (or $\\sqrt{117}$ units)",
       figure="fig_rev9_34.png")
cb.add(K, N, 35, 175, "Rev 9 Q35", "short_answer",
       "In the figure, $OABC$ is a trapezium with $AB // OC$ and $AO = BC$. $P$, $Q$, $R$ and $S$ are the mid-points of $OA$, $AB$, $BC$ and $CO$ respectively.\n(a) Express the coordinates of $B$ in terms of $a$, $b$ and $h$.\n(b) Prove that $PQRS$ is a rhombus.",
       "(a) $(2b - 2a, 2h)$  (b) $P(a, h)$, $Q(b, 2h)$, $R(2b - a, h)$, $S(b, 0)$. All four sides $PQ = QR = RS = SP = \\sqrt{(b - a)^2 + h^2}$, so $PQRS$ is a rhombus.",
       figure="fig_rev9_35.png")
cb.add(K, N, 36, 175, "Rev 9 Q36", "short_answer",
       "The figure shows a triangle $ABC$. $P$ and $Q$ divide $AB$ and $AC$ internally in the ratio $4 : 3$ respectively. Prove that\n(a) $PQ // BC$,\n(b) $7PQ = 4BC$.",
       "(a) $P\\left(\\frac{3b}{7}, \\frac{3c}{7}\\right)$, $Q\\left(\\frac{4a + 3b}{7}, \\frac{3c}{7}\\right)$. Both $PQ$ and $BC$ are horizontal, so $PQ // BC$.  (b) $PQ = \\frac{4a}{7} = \\frac{4}{7}BC \\implies 7PQ = 4BC$.",
       figure="fig_rev9_36.png")
cb.add(K, N, 37, 175, "Rev 9 Q37", "short_answer",
       "In the figure, $A$, $B$, $C$ and $D$ are the vertices of a parallelogram.\n(a) Find the values of $a$ and $b$.\n(b) $M$ and $N$ divide $BC$ and $AD$ internally in the ratio $3 : 2$ respectively.\n(i) Find the coordinates of $M$ and $N$.\n(ii) Is $ABMN$ a rhombus? Explain your answer.",
       "(a) $a = 7$, $b = -1$  (b) (i) $M(5, -2)$, $N(2, 4)$  (ii) No",
       figure="fig_rev9_37.png")
cb.add(K, N, 38, 176, "Rev 9 Q38", "short_answer",
       "In the figure, $OABC$ is a rectangle. $A(0, 3)$ and $C(4, 0)$ lie on the $y$-axis and the $x$-axis respectively. $M$ is the mid-point of $OC$. $P$ is the point of intersection of $AC$ and $BM$.\n(a) Find the coordinates of $M$.\n(b) Find the coordinates of $P$.",
       "(a) $(2, 0)$  (b) $\\left(\\frac{8}{3}, 1\\right)$",
       figure="fig_rev9_38.png")
cb.add(K, N, 39, 176, "Rev 9 Q39", "short_answer",
       "In the figure, $ABCD$ is a rhombus. The diagonals $AC$ and $BD$ cut the $y$-axis at $E$.\n(a) (i) Find the coordinates of $E$.\n(ii) Find the slope of $BD$.\n(b) It is given that the slope of $AB$ is $\\frac{1}{8}$. Find the length of $AD$. (Leave the answer in surd form.)",
       "(a) (i) $(0, 14)$  (ii) $\\frac{2}{3}$  (b) $\\sqrt{130}$ units",
       figure="fig_rev9_39.png")
cb.add(K, N, 40, 176, "Rev 9 Q40", "short_answer",
       "In the figure, $M$ is the mid-point of $AB$ and $C$ is a point lying on the $y$-axis. $BD$ and $CM$ intersect at $K$. The slope of $CM$ is $-\\frac{8}{9}$.\n(a) Find the coordinates of $M$.\n(b) Find the coordinates of $C$.\n(c) (i) Find the slope of $BD$.\n(ii) Find the coordinates of $K$.\n(iii) Hence, find the ratio of the area of $\\triangle AMK$ to the area of $\\triangle AKC$.",
       "(a) $(-4.5, -1)$  (b) $(0, -5)$  (c) (i) $\\frac{7}{9}$  (ii) $(-1.8, -3.4)$  (iii) $3 : 2$",
       figure="fig_rev9_40.png")
cb.add(K, N, 41, 177, "Rev 9 Q41", "single_choice",
       "If $A(3, 4)$ and $B(-6, 5)$ are points on a rectangular coordinate plane, then the distance between $A$ and $B$ is",
       "B",
       options=[
           "$\\sqrt{[3 - (-6)] + (4 - 5)}$ units.",
           "$\\sqrt{[3 - (-6)]^2 + (4 - 5)^2}$ units.",
           "$\\sqrt{[3 + (-6)] + (4 - 5)}$ units.",
           "$\\sqrt{[3 + (-6)]^2 + (4 - 5)^2}$ units.",
       ],
       correct=2)
cb.add(K, N, 42, 177, "Rev 9 Q42", "single_choice",
       "In the figure, $ABCD$ is a square. Find its area.",
       "D",
       options=["$12.5$ sq. units", "$13$ sq. units", "$25$ sq. units", "$26$ sq. units"],
       correct=4,
       figure="fig_rev9_42.png")
cb.add(K, N, 43, 177, "Rev 9 Q43", "single_choice",
       "On a rectangular coordinate plane, $A(3a, -2b)$ and $B(-6b, a)$ are points lying on a straight line $L$. Find the slope of $L$.",
       "A",
       options=["$-\\frac{1}{3}$", "$-3$", "$\\frac{1}{3}$", "$3$"],
       correct=1)
cb.add(K, N, 44, 177, "Rev 9 Q44", "single_choice",
       "Consider two points $P(-3, 2)$ and $Q(6, 1)$. The $x$-intercept of the line joining $P$ and $Q$ is",
       "D",
       options=["$-3$.", "$0$.", "$6$.", "$15$."],
       correct=4)
cb.add(K, N, 45, 177, "Rev 9 Q45", "single_choice",
       "Refer to the figure. If $AB // DC$, then the $y$-coordinate of $D$ is",
       "D",
       options=["$0$.", "$4$.", "$5$.", "$6$."],
       correct=4,
       figure="fig_rev9_45.png")
cb.add(K, N, 46, 177, "Rev 9 Q46", "single_choice",
       "In the figure, $L_1$ cuts the $y$-axis at $A$ and $L_2$ cuts the $x$-axis at $C$. $L_1$ and $L_2$ are perpendicular to each other, and they intersect at $B(5, 5)$. Find the coordinates of $C$.",
       "A",
       options=["$(6, 0)$", "$(0, 6)$", "$(8, 0)$", "$(0, 8)$"],
       correct=1,
       figure="fig_rev9_46.png")
cb.add(K, N, 47, 178, "Rev 9 Q47", "single_choice",
       "In the figure, $AB$ and $NM$ intersect at $M$. $M$ and $P(2, 1)$ are the mid-points of $AB$ and $NM$ respectively. Find the coordinates of $N$.",
       "D",
       options=["$(1, -1)$", "$(2, 3)$", "$(3, 2)$", "$(3, 3)$"],
       correct=4,
       figure="fig_rev9_47.png")
cb.add(K, N, 48, 178, "Rev 9 Q48", "single_choice",
       "$M$ is the mid-point of the line segment joining $A(-8, 3)$ and $B(-2, 7)$ while $N$ is the mid-point of the line segment joining $C(-3, -4)$ and $D(5, 4)$. Find the slope of a straight line which is perpendicular to $MN$.",
       "D",
       options=["$-\\frac{5}{4}$", "$-\\frac{5}{6}$", "$\\frac{4}{5}$", "$\\frac{6}{5}$"],
       correct=4)
cb.add(K, N, 49, 178, "Rev 9 Q49", "single_choice",
       "If $P(p, p)$ divides the line segment joining $A(1, 5)$ and $B(8, 2)$ internally, then $AP : PB =$",
       "C",
       options=["$9 : 7$.", "$7 : 3$.", "$3 : 2$.", "$2 : 3$."],
       correct=3)
cb.add(K, N, 50, 178, "Rev 9 Q50", "single_choice",
       "In the figure, $\\triangle ABC$ is an isosceles triangle with $AC = BC$. $M$ is the mid-point of $AB$. Which of the following are true?\nI. The coordinates of $M$ are $\\left(2a, \\frac{a + b}{2}\\right)$.\nII. $a^2 = (4a - b)^2$\nIII. $AB \\perp MC$",
       "B",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=2,
       figure="fig_rev9_50.png")
cb.add(K, N, 51, 178, "Rev 9 Q51", "short_answer",
       "In the figure, the coordinates of the points $A$ and $B$ are $(-4, -4)$ and $(7, -5)$ respectively. $A'$ is the reflection image of $A$ with respect to the $y$-axis. $B$ is rotated anti-clockwise about the origin through $90^\\circ$ to $B'$.\n(a) Write down the coordinates of $A'$ and $B'$.\n(b) Are the lengths of $AB$ and $A'B'$ equal? Explain your answer.\n(Refer to HKCEE 2006 Paper 1 Q7)",
       "(a) $A'(4, -4)$, $B'(5, 7)$  (b) Yes",
       figure="fig_rev9_51.png")
cb.add(K, N, 52, 179, "Rev 9 Q52", "short_answer",
       "In the figure, the coordinates of the points $P$ and $Q$ are $(1, 8)$ and $(-3, 2)$ respectively. $P$ is translated vertically downwards by $5$ units to $P'$. $Q'$ is the reflection image of $Q$ with respect to the $x$-axis.\n(a) Write down the coordinates of $P'$ and $Q'$.\n(b) Is $PQ$ parallel to $P'Q'$? Explain your answer.\n(Refer to HKCEE 2009 Paper 1 Q9)",
       "(a) $P'(1, 3)$, $Q'(-3, -2)$  (b) No",
       figure="fig_rev9_52.png")
cb.add(K, N, 53, 179, "Rev 9 Q53", "short_answer",
       "The coordinates of the points $X$ and $Y$ are $(8, -3)$ and $(-13, 4)$ respectively. $X$ is rotated anti-clockwise about the origin through $270^\\circ$ to $X'$. $Y$ is translated rightwards by $14$ units to $Y'$.\n(a) Write down the coordinates of $X'$ and $Y'$.\n(b) Prove that $XY$ is perpendicular to $X'Y'$.\n(Refer to HKDSE 2014 Paper 1 Q8)",
       "(a) $X'(-3, -8)$, $Y'(1, 4)$  (b) $m_{XY} = -\\frac{1}{3}$, $m_{X'Y'} = 3$, $m_{XY} \\times m_{X'Y'} = -1$, so $XY \\perp X'Y'$.")
cb.add(K, N, 54, 179, "Rev 9 Q54", "short_answer",
       "The coordinates of the point $A$ are $(11, 5)$. $A$ is rotated clockwise about the origin $O$ through $270^\\circ$ to $B$. $M$ is the mid-point of $AB$.\n(a) Find the coordinates of $M$.\n(b) Is $OM$ perpendicular to $AB$? Explain your answer.\n(Refer to HKCEE 2011 Paper 1 Q8)",
       "(a) $(3, 8)$  (b) Yes")
cb.add(K, N, 55, 179, "Rev 9 Q55", "short_answer",
       "In the figure, the straight line passing through $A$ and $B$ is perpendicular to the straight line passing through $A$ and $C$, where $C$ is a point lying on the $y$-axis.\n(a) Find the slope of the straight line passing through $A$ and $B$.\n(b) Find the coordinates of $C$.\n(c) Find the area of $\\triangle ABC$.\n(d) A straight line passing through $A$ cuts the line segment $BC$ at $D$ such that the area of $\\triangle ABD$ is $10$ sq. units. Let $BD : DC = r : 1$. Find the value of $r$.\n(Refer to HKCEE 2010 Paper 1 Q12)",
       "(a) $-\\frac{1}{2}$  (b) $(0, 3)$  (c) $15$ sq. units  (d) $2$",
       figure="fig_rev9_55.png")
cb.add(K, N, 56, 180, "Rev 9 Q56", "single_choice",
       "In the figure, the straight lines $L_1$ and $L_2$ cut the $x$-axis at $(-7, 0)$ while the straight lines $L_1$ and $L_3$ cut the $y$-axis at $(0, 4)$. Which of the following are true?\nI. The $x$-intercept of $L_2$ is $-7$.\nII. The slope of $L_1$ is $\\frac{4}{7}$.\nIII. The point $(4, 1)$ lies on $L_3$.\n(Refer to HKDSE Practice Paper Paper 2 Q7)",
       "A",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=1,
       figure="fig_rev9_56.png")
cb.add(K, N, 57, 180, "Rev 9 Q57", "single_choice",
       "The coordinates of the points $A$ and $B$ are $(2, 4)$ and $(-3, -1)$ respectively. If $P$ is a point lying on the graph of the equation $y = x - 1$ such that $AP = PB$, then the coordinates of $P$ are\n(Refer to HKDSE Practice Paper Paper 2 Q26)",
       "C",
       options=["$(0.5, -0.5)$.", "$(-0.5, 1.5)$.", "$(1, 0)$.", "$(2, 3)$."],
       correct=3)
cb.add(K, N, 58, 180, "Rev 9 Q58", "single_choice",
       "The coordinates of the points $A$ and $B$ are $(a, 5)$ and $(-1, b)$ respectively. If the coordinates of the mid-point of $AB$ are $(4, -3)$, then $a =$\n(Refer to HKCEE 2008 Paper 2 Q29)",
       "D",
       options=["$-11$.", "$-9$.", "$-8$.", "$9$."],
       correct=4)
cb.add(K, N, 59, 180, "Rev 9 Q59", "single_choice",
       "If the points $(0, 1)$, $(0, -1)$ and $(a, 0)$ are the vertices of an equilateral triangle, then $a =$\n(Refer to HKCEE 2006 Paper 2 Q31)",
       "B",
       options=["$-2$ or $2$.", "$-\\sqrt{3}$ or $\\sqrt{3}$.", "$\\sqrt{3}$.", "$2$."],
       correct=2)

# ==================== 09.13 Investigation Task (1 - 3) ====================
N = "09.13 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 181, "Investigation Task 1", "short_answer",
       "In the figure, $P(x, y)$ divides $AB$ externally in the ratio $4 : 1$.\n(a) Find $AB : BP$.\n(b) Hence, by the section formula for an internal point of division, find the coordinates of $P$.",
       "(a) $3 : 1$  (b) $(7, 8)$",
       figure="fig_inv_1.png")
cb.add(K, N, 2, 181, "Investigation Task 2", "short_answer",
       "(a) Suppose $P(x, y)$ divides the line segment joining $A(x_1, y_1)$ and $B(x_2, y_2)$ externally in the ratio $r : s$, i.e., $AP : BP = r : s$. Then, we have $AB : BP = \\underline{\\quad} : \\underline{\\quad}$.\n(b) By using the section formula for an internal point of division, express $x$ and $y$ in terms of $x_1, y_1, x_2, y_2, r$ and $s$.",
       "(a) $AP : BP = r : s$; $AB : BP = (r - s) : s$  (b) $x = \\frac{rx_2 - sx_1}{r - s}$, $y = \\frac{ry_2 - sy_1}{r - s}$",
       figure="fig_inv_2.png")
cb.add(K, N, 3, 181, "Investigation Task 3", "short_answer",
       "If $P(x, y)$ divides the line segment joining $A(x_1, y_1)$ and $B(x_2, y_2)$ externally in the ratio $r : s$, then the coordinates of $P$ are $\\left(\\underline{\\qquad}, \\underline{\\qquad}\\right)$.",
       "$\\left(\\frac{rx_2 - sx_1}{r - s}, \\frac{ry_2 - sy_1}{r - s}\\right)$")

if __name__ == "__main__":
    cb.save("3B Ch9 Coordinate Geometry (2)", update_manifest=False)
