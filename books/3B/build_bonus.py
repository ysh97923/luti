import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3B", "bonus", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Stage Test 11 (p280 - p284)
    ("fig_st11_11.png", 281, [225, 275, 396, 384]),
    ("fig_st11_12.png", 281, [218, 554, 408, 666]),
    ("fig_st11_19.png", 282, [708, 362, 888, 456]),
    ("fig_st11_23.png", 282, [714, 706, 882, 830]),
    ("fig_st11_25.png", 283, [720, 238, 924, 336]),
    ("fig_st11_28.png", 283, [694, 594, 944, 708]),
    ("fig_st11_29.png", 283, [728, 796, 916, 898]),
    ("fig_st11_31.png", 284, [696, 266, 896, 386]),
    ("fig_st11_32.png", 284, [666, 466, 924, 594]),

    # Stage Test 12 (p285 - p291)
    ("fig_st12_1.png", 285, [336, 206, 506, 338]),
    ("fig_st12_3.png", 285, [222, 566, 396, 712]),
    ("fig_st12_4.png", 285, [632, 188, 858, 334]),
    ("fig_st12_6.png", 286, [186, 130, 382, 212]),
    ("fig_st12_7.png", 286, [192, 388, 376, 470]),
    ("fig_st12_8.png", 286, [154, 686, 416, 758]),
    ("fig_st12_11.png", 286, [558, 384, 880, 596]),
    ("fig_st12_13.png", 287, [196, 271, 418, 383]),
    ("fig_st12_14.png", 287, [576, 110, 942, 178]),
    ("fig_st12_17.png", 287, [720, 712, 924, 866]),
    ("fig_st12_18.png", 288, [692, 70, 906, 198]),
    ("fig_st12_19.png", 288, [698, 210, 900, 294]),
    ("fig_st12_20.png", 288, [696, 322, 906, 478]),
    ("fig_st12_21.png", 288, [704, 504, 898, 666]),
    ("fig_st12_22.png", 288, [714, 678, 882, 760]),
    ("fig_st12_23.png", 289, [232, 148, 592, 236]),
    ("fig_st12_24.png", 289, [140, 421, 518, 506]),
    ("fig_st12_25.png", 289, [140, 614, 564, 666]),
    ("fig_st12_26.png", 290, [660, 70, 924, 200]),
    ("fig_st12_28.png", 290, [700, 366, 896, 484]),
    ("fig_st12_29.png", 290, [116, 534, 608, 604]),
    ("fig_st12_31.png", 291, [738, 446, 908, 602]),
    ("fig_st12_32.png", 291, [712, 616, 928, 780]),

    # STEM Project (p293, p295, p296, p297, p298)
    ("fig_stem_1.png", 293, [370, 266, 684, 408]),
    ("fig_stem_2b.png", 295, [374, 170, 672, 386]),
    ("fig_stem_2c.png", 295, [676, 168, 944, 386]),
    ("fig_stem_3.png", 296, [346, 154, 662, 326]),
    ("fig_stem_4.png", 297, [628, 524, 944, 678]),
    ("fig_stem_5.png", 298, [108, 268, 424, 446]),
    ("fig_stem_6.png", 298, [554, 268, 872, 446]),

    # Bridging Assessment Pack (p301 - p307)
    ("fig_bp_13.png", 301, [582, 144, 892, 178]),
    ("fig_bp_18.png", 301, [752, 748, 944, 826]),
    ("fig_bp_19.png", 302, [286, 108, 484, 222]),
    ("fig_bp_20.png", 302, [336, 268, 488, 382]),
    ("fig_bp_21.png", 302, [146, 424, 404, 524]),
    ("fig_bp_22.png", 302, [334, 702, 484, 796]),
    ("fig_bp_23.png", 302, [714, 140, 916, 242]),
    ("fig_bp_25.png", 302, [582, 554, 854, 684]),
    ("fig_bp_35.png", 304, [202, 144, 358, 232]),
    ("fig_bp_36.png", 304, [242, 464, 484, 542]),
    ("fig_bp_38.png", 304, [638, 112, 798, 172]),
    ("fig_bp_39.png", 304, [722, 360, 922, 446]),
    ("fig_bp_40.png", 304, [778, 482, 924, 566]),
    ("fig_bp_42.png", 304, [756, 774, 920, 868]),
    ("fig_bp_43.png", 305, [310, 128, 508, 232]),
    ("fig_bp_46.png", 305, [138, 696, 480, 848]),
    ("fig_bp_47.png", 305, [576, 144, 912, 288]),
    ("fig_bp_50.png", 306, [326, 326, 488, 412]),
    ("fig_bp_51.png", 306, [318, 474, 484, 556]),
    ("fig_bp_52.png", 306, [290, 668, 484, 776]),
    ("fig_bp_53.png", 306, [616, 200, 822, 300]),
    ("fig_bp_54.png", 306, [780, 478, 920, 588]),
    ("fig_bp_55.png", 306, [784, 684, 922, 804]),
    ("fig_bp_56.png", 307, [310, 144, 508, 240]),
    ("fig_bp_57.png", 307, [238, 313, 384, 422]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=16)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_bonus"))

cb = ChapterBuilder(
    12,
    "06 Bonus Resources",
    "bonus",
    book_prefix="3B",
    book_name="教图 创新数学【教材 英文版】 3B",
    source_pdf=PDF_PATH,
)

# ==================== 12.01 Stage Test 11 (1 - 32) ====================
N = "12.01 Stage Test 11"
K = "stage_test_11"

cb.add(K, N, 1, 280, "Stage Test 11 Q1", "single_choice",
       "$\\frac{3x^2}{2} - x - 4 =$",
       "C",
       options=[
           "$\\frac{1}{2}(x + 1)(3x - 4).$",
           "$\\frac{1}{2}(x - 1)(3x + 4).$",
           "$\\frac{1}{2}(x - 2)(3x + 4).$",
           "$\\frac{1}{2}(x + 2)(3x - 4).$",
       ],
       correct=3,
       answer_page=309)
cb.add(K, N, 2, 280, "Stage Test 11 Q2", "single_choice",
       "Which of the following do NOT have $2x - 3y$ as a factor?\nI. $4x^2 + 9y^2$\nII. $4x^2y^3 - 12xy^3 + 9y^3$\nIII. $4x^2 - 10xy + 6y^2$",
       "A",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=1,
       answer_page=309)
cb.add(K, N, 3, 280, "Stage Test 11 Q3", "single_choice",
       "$(3h - 4k)^2 - (2h - 7k)^2 =$",
       "B",
       options=["$(5h - 11k)(h - 11k).$", "$(5h - 11k)(h + 3k).$", "$(2h + 3k)^2.$", "$(5h - 11k)^2.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 4, 280, "Stage Test 11 Q4", "single_choice",
       "$25x^3 + 5y^3 - 125x^2y - xy^2 =$",
       "D",
       options=[
           "$(x + 5y)(5x - y)^2.$",
           "$(x - 5y)(5x - y)^2.$",
           "$(x + 5y)(5x + y)(5x - y).$",
           "$(x - 5y)(5x + y)(5x - y).$",
       ],
       correct=4,
       answer_page=309)
cb.add(K, N, 5, 280, "Stage Test 11 Q5", "single_choice",
       "$14b^{n+1} + 27b^n - 20b^{n-1} =$",
       "B",
       options=[
           "$b^{n-1}(2b - 5)(7b + 4).$",
           "$b^{n-1}(2b + 5)(7b - 4).$",
           "$b^n(2b - 5)(7b + 4).$",
           "$b^n(2b + 5)(7b - 4).$",
       ],
       correct=2,
       answer_page=309)
cb.add(K, N, 6, 280, "Stage Test 11 Q6", "single_choice",
       "Which of the following are irrational numbers?\nI. $3.5254\\pi$\nII. $\\sqrt{2} - (2 - \\sqrt{2})$\nIII. $\\frac{4\\sqrt{24}}{\\sqrt{384}}$",
       "A",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=1,
       answer_page=309)
cb.add(K, N, 7, 280, "Stage Test 11 Q7", "single_choice",
       "$\\frac{\\sqrt{48} \\times \\sqrt{66} \\times \\sqrt{22}}{11 \\times \\sqrt{6} \\times \\sqrt{12}} =$",
       "C",
       options=["$\\sqrt{2}.$", "$\\frac{\\sqrt{22}}{11}.$", "$2\\sqrt{2}.$", "$\\frac{2\\sqrt{22}}{11}.$"],
       correct=3,
       answer_page=309)
cb.add(K, N, 8, 280, "Stage Test 11 Q8", "single_choice",
       "If $a > 0$ and $b > 0$, then $\\frac{a}{b^3} \\div \\sqrt{\\frac{a}{b^5}} =$",
       "B",
       options=["$\\frac{\\sqrt{ab}}{a}.$", "$\\frac{\\sqrt{ab}}{b}.$", "$\\frac{\\sqrt{ab}}{b^2}.$", "$\\frac{a\\sqrt{ab}}{b^6}.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 9, 280, "Stage Test 11 Q9", "single_choice",
       "Let $a > 0$. Which of the following are true?\nI. $\\sqrt{32a} + \\sqrt{72a} = 10\\sqrt{2a}$\nII. $\\sqrt{2a}(\\sqrt{6a} - \\sqrt{8a}) = (2\\sqrt{3} - 4)a$\nIII. $\\frac{\\sqrt{3a}}{2} - \\frac{a}{\\sqrt{3a}} = \\frac{\\sqrt{3a}}{6}$",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4,
       answer_page=309)
cb.add(K, N, 10, 281, "Stage Test 11 Q10", "single_choice",
       "If $x + \\frac{1}{x} = 4 + \\sqrt{3}$, then $x^2 + \\frac{1}{x^2} =$",
       "B",
       options=["$19.$", "$17 + 8\\sqrt{3}.$", "$18 + 4\\sqrt{3}.$", "$19 + 8\\sqrt{3}.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 11, 281, "Stage Test 11 Q11", "single_choice",
       "In the figure, the scale of the contour map is $1 : 16\\,000$. If $AB$ is measured as $3.5\\text{ cm}$ on the map, find the angle of inclination of $AB$, correct to the nearest $0.1^\\circ$.",
       "A",
       options=["$15.0^\\circ$", "$15.5^\\circ$", "$28.2^\\circ$", "$74.5^\\circ$"],
       correct=1,
       figure="fig_st11_11.png",
       answer_page=309)
cb.add(K, N, 12, 281, "Stage Test 11 Q12", "single_choice",
       "In the figure, $AB$ and $CD$ are two vertical poles standing on the horizontal ground. The angle of elevation of $A$ from $C$ is $30^\\circ$ and the angle of depression of $B$ from $C$ is $20^\\circ$. If $CD = 10$, then $AB =$",
       "A",
       options=[
           "$\\frac{10\\tan 20^\\circ + 10\\tan 30^\\circ}{\\tan 20^\\circ}.$",
           "$\\frac{10\\tan 20^\\circ + 10\\tan 30^\\circ}{\\tan 30^\\circ}.$",
           "$\\frac{10}{\\tan 20^\\circ \\tan 30^\\circ}.$",
           "$10\\tan 20^\\circ \\tan 30^\\circ.$",
       ],
       correct=1,
       figure="fig_st11_12.png",
       answer_page=309)
cb.add(K, N, 13, 281, "Stage Test 11 Q13", "single_choice",
       "If $x$ is an acute angle and $\\sin x = \\frac{m}{3}$, then $\\tan(90^\\circ - x) =$",
       "C",
       options=[
           "$\\frac{3}{\\sqrt{9 - m^2}}.$",
           "$\\frac{3}{\\sqrt{9 + m^2}}.$",
           "$\\frac{\\sqrt{9 - m^2}}{m}.$",
           "$\\frac{\\sqrt{9 + m^2}}{m}.$",
       ],
       correct=3,
       answer_page=309)
cb.add(K, N, 14, 281, "Stage Test 11 Q14", "single_choice",
       "If $0^\\circ < \\theta < 90^\\circ$, which of the following must be true?\nI. $\\sin\\theta \\cos\\theta < 1$\nII. $\\sin\\theta < \\cos\\theta$\nIII. $\\sin^2\\theta = 1 + \\cos^2\\theta$",
       "A",
       options=["I only", "II only", "I and II only", "II and III only"],
       correct=1,
       answer_page=309)
cb.add(K, N, 15, 281, "Stage Test 11 Q15", "single_choice",
       "$\\left(\\cos\\theta - \\frac{1}{\\cos\\theta}\\right)\\frac{1}{\\sin(90^\\circ - \\theta)} =$",
       "D",
       options=["$\\tan\\theta.$", "$-\\tan\\theta.$", "$\\tan^2\\theta.$", "$-\\tan^2\\theta.$"],
       correct=4,
       answer_page=309)
cb.add(K, N, 16, 282, "Stage Test 11 Q16", "short_answer",
       "Factorize\n(a) $4y^2 + 28y - 576$,\n(b) $4(a^2 + 8a)^2 + 28(a^2 + 8a) - 576$. (5 marks)",
       "(a) $4(y - 9)(y + 16)$\n(b) $4(a - 1)(a + 9)(a + 4)^2$",
       answer_page=309)
cb.add(K, N, 17, 282, "Stage Test 11 Q17", "short_answer",
       "Factorize $(x + 1)^4 - (x^2 - 1)^2$. (4 marks)",
       "$4x(x + 1)^2$",
       answer_page=309)
cb.add(K, N, 18, 282, "Stage Test 11 Q18", "short_answer",
       "Simplify each of the following expressions.\n(a) $\\sqrt{20} + \\sqrt{80} - \\sqrt{180}$\n(b) $\\frac{\\sqrt{18}}{\\sqrt{14}} - \\frac{\\sqrt{14}}{\\sqrt{18}}$ (5 marks)",
       "(a) $0$\n(b) $\\frac{2\\sqrt{7}}{21}$",
       answer_page=309)
cb.add(K, N, 19, 282, "Stage Test 11 Q19", "short_answer",
       "In the figure, a polygon consists of two squares with areas $48\\text{ cm}^2$ and $147\\text{ cm}^2$ respectively. Find the perimeter of the polygon. (Leave the answer in surd form.) (4 marks)",
       "$36\\sqrt{3}\\text{ cm}$",
       figure="fig_st11_19.png",
       answer_page=309)
cb.add(K, N, 20, 282, "Stage Test 11 Q20", "short_answer",
       "(a) Factorize $15 + 2x - x^2$.\n(b) Hence, simplify $15 + 2(\\sqrt{3} + 5) - (\\sqrt{3} + 5)^2$. (4 marks)",
       "(a) $-(x - 5)(x + 3)$\n(b) $-3 - 8\\sqrt{3}$",
       answer_page=309)
cb.add(K, N, 21, 282, "Stage Test 11 Q21", "short_answer",
       "Without using a calculator, express $\\frac{\\cos 45^\\circ \\times \\sin 60^\\circ}{\\sin 30^\\circ} - \\frac{\\sin 45^\\circ \\times \\cos 60^\\circ}{\\cos 30^\\circ}$ in surd form. (5 marks)",
       "$\\frac{\\sqrt{6}}{3}$",
       answer_page=309)
cb.add(K, N, 22, 282, "Stage Test 11 Q22", "short_answer",
       "Prove that $\\frac{\\tan^2\\theta}{\\tan^2\\theta + \\tan 45^\\circ} - \\sin^2(90^\\circ - \\theta) \\equiv \\sin^2\\theta - \\cos^2\\theta$. (5 marks)",
       "Proof",
       answer_page=309)
cb.add(K, N, 23, 282, "Stage Test 11 Q23", "short_answer",
       "In the figure, a square box $ABCD$ leans against a vertical wall. Find the shortest distance from $B$ to the horizontal ground. (Leave the answer in surd form.) (4 marks)",
       "$\\frac{15\\sqrt{2}}{2}\\text{ cm}$",
       figure="fig_st11_23.png",
       answer_page=309)
cb.add(K, N, 24, 283, "Stage Test 11 Q24", "short_answer",
       "The gradient of an inclined road is $1 : 9$. A boy ran along the road and ascended a vertical distance of $30\\text{ m}$ in $1$ minute.\n(a) How far did he run?\n(b) He is going to run along another inclined road with a gradient of $1 : 5$ at the same speed. Find the horizontal distance he can run in $2$ minutes.\n(Give the answers correct to 3 significant figures.) (6 marks)",
       "(a) $272\\text{ m}$\n(b) $533\\text{ m}$",
       answer_page=309)
cb.add(K, N, 25, 283, "Stage Test 11 Q25", "short_answer",
       "In the figure, $O$ is the centre of the semicircle $ABCD$. $AD // OC$, $OA = 6\\text{ cm}$ and $\\angle OAD = 52^\\circ$.\n(a) Find $\\angle COD$.\n(b) Find the area of the shaded region, correct to 3 significant figures. (6 marks)",
       "(a) $52^\\circ$\n(b) $33.8\\text{ cm}^2$",
       figure="fig_st11_25.png",
       answer_page=309)
cb.add(K, N, 26, 283, "Stage Test 11 Q26", "short_answer",
       "Factorize\n(a) $x^2 - 4xy + 4y^2$,\n(b) $a^2 - 8ab + 12b^2$,\n(c) $x^2 - 4xy + 4y^2 - 8xz + 16yz + 12z^2$. (7 marks)",
       "(a) $(x - 2y)^2$\n(b) $(a - 2b)(a - 6b)$\n(c) $(x - 2y - 2z)(x - 2y - 6z)$",
       answer_page=309)
cb.add(K, N, 27, 283, "Stage Test 11 Q27", "short_answer",
       "(a) Factorize $x^4 - 16x^2 + 40x - 25$.\n(b) It is given that the volume of a cuboid is $(x^4 - 16x^2 + 40x - 25)\\text{ cm}^3$. If its width and height are $(x - 1)\\text{ cm}$ and $(x^2 - 4x + 5)\\text{ cm}$ respectively, express its length in terms of $x$. (7 marks)",
       "(a) $(x + 5)(x - 1)(x^2 - 4x + 5)$\n(b) $(x + 5)\\text{ cm}$",
       answer_page=309)
cb.add(K, N, 28, 283, "Stage Test 11 Q28", "short_answer",
       "In the figure, Amy stands at a point $A$ in front of a building $PQ$. The angle of elevation of $P$ from $A$ is $36^\\circ$. If she walks $28\\text{ m}$ towards the building to a point $B$, the angle of elevation will become $48^\\circ$. It is given that $A$, $B$ and $Q$ lie on the same horizontal line.\n(a) Find the height of the building.\n(b) Emily stands at a point $C$ behind the building, where $A$, $B$, $Q$ and $C$ lie on the same horizontal line. If the angle of elevation of $P$ from $C$ is $50^\\circ$, find the distance between $A$ and $C$.\n(Give the answers correct to 3 significant figures.) (7 marks)",
       "(a) $58.8\\text{ m}$\n(b) $130\\text{ m}$",
       figure="fig_st11_28.png",
       answer_page=309)
cb.add(K, N, 29, 283, "Stage Test 11 Q29", "short_answer",
       "In the figure, a bus travels $3\\text{ km}$ from bus stop $A$ due west to bus stop $B$ and then $4\\text{ km}$ in the direction $325^\\circ$ to bus stop $C$.\n(a) Find the distance between $A$ and $C$, correct to 3 significant figures.\n(b) Suppose that the bus returns from bus stop $C$ straight back to bus stop $A$ at a speed of $40\\text{ km/h}$.\n(i) Find the true bearing of $C$ from $A$, correct to the nearest degree.\n(ii) Someone claims that the bus will be closest to $B$ within $5$ minutes after it leaves $C$. Do you agree? Explain your answer. (8 marks)",
       "(a) $6.23\\text{ km}$\n(b) (i) $302^\\circ$  (ii) No",
       figure="fig_st11_29.png",
       answer_page=309)
cb.add(K, N, 30, 284, "Stage Test 11 Q30", "short_answer",
       "(a) Factorize $2x^2 + 3x - 2$.\n(b) Prove that $\\frac{2\\sin^3\\theta + 3\\sin^2\\theta - 2\\sin\\theta}{\\sin(90^\\circ - \\theta)\\cos(90^\\circ - \\theta) + 2\\cos\\theta} \\equiv \\tan\\theta(2\\sin\\theta - 1)$.\n(c) If $\\tan\\theta = \\frac{2}{3}$, find the value of $\\frac{2\\sin^3\\theta + 3\\sin^2\\theta - 2\\sin\\theta}{\\sin(90^\\circ - \\theta)\\cos(90^\\circ - \\theta) + 2\\cos\\theta}$ without using a calculator. (Leave the answer in surd form.) (9 marks)",
       "(a) $(2x - 1)(x + 2)$\n(b) Proof\n(c) $\\frac{8}{3\\sqrt{13}} - \\frac{2}{3}$ (or $\\frac{8\\sqrt{13} - 26}{39}$)",
       answer_page=309)
cb.add(K, N, 31, 284, "Stage Test 11 Q31", "short_answer",
       "In the figure, $AB$ is a building and $CD$ is an inclined road. The angle of elevation of $A$ from $C$ is $51^\\circ$ and the angle of depression of $D$ from $A$ is $28^\\circ$. The angle of inclination of the road $CD$ is $34^\\circ$. The horizontal distance between $D$ and the building is $33\\text{ m}$.\n(a) Find the distance between $B$ and $C$.\n(b) An ant crawls from $C$ towards $D$ along the inclined road at a constant speed of $0.03\\text{ m/s}$. Find the angle of elevation of $A$ from the ant after $2$ minutes.\n(Give the answers correct to 3 significant figures.) (9 marks)",
       "(a) $20.8\\text{ m}$\n(b) $44.9^\\circ$",
       figure="fig_st11_31.png",
       answer_page=309)
cb.add(K, N, 32, 284, "Stage Test 11 Q32", "short_answer",
       "A ship $X$ sails from pier $A$ to pier $B$ in the direction $\\text{N}73^\\circ\\text{E}$ at a constant speed of $90\\text{ km/h}$ for $10$ minutes. Then it sails to pier $C$ at a constant speed of $100\\text{ km/h}$ for $12$ minutes. The true bearing of pier $B$ from pier $C$ is $313^\\circ$. Ship $Y$ sails from pier $A$ to pier $C$ at a constant speed of $65\\text{ km/h}$.\n(a) Can ship $Y$ reach pier $C$ within $30$ minutes? Explain your answer.\n(b) Find the shortest distance between ship $Y$ and pier $B$, correct to 3 significant figures.\n(c) Find the compass bearing of pier $C$ from pier $A$, correct to the nearest degree. (9 marks)",
       "(a) Yes\n(b) $8.54\\text{ km}$\n(c) $\\text{S}72^\\circ\\text{E}$",
       figure="fig_st11_32.png",
       answer_page=309)

# ==================== 12.02 Stage Test 12 (1 - 32) ====================
N = "12.02 Stage Test 12"
K = "stage_test_12"

cb.add(K, N, 1, 285, "Stage Test 12 Q1", "single_choice",
       "In the figure, the slopes of the straight lines $L_1$, $L_2$ and $L_3$ are $m_1$, $m_2$ and $m_3$ respectively. Which of the following is true?",
       "B",
       options=["$m_1 > m_2 > m_3$", "$m_1 > m_3 > m_2$", "$m_2 > m_3 > m_1$", "$m_3 > m_2 > m_1$"],
       correct=2,
       figure="fig_st12_1.png",
       answer_page=309)
cb.add(K, N, 2, 285, "Stage Test 12 Q2", "single_choice",
       "If the distance between $A(k, 6)$ and $B(0, -2)$ is $10$ units, then $k =$",
       "B",
       options=["$6.$", "$6$ or $-6.$", "$\\sqrt{84}.$", "$\\sqrt{84}$ or $-\\sqrt{84}.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 3, 285, "Stage Test 12 Q3", "single_choice",
       "In the figure, the $y$-intercepts of the straight lines $L_1$ and $L_3$ are both $3$, while the $x$-intercept of the straight line $L_1$ is $2$. $L_2$ is parallel to $L_1$ and perpendicular to $L_3$. Which of the following is/are true?\nI. The slope of $L_1$ is $-1.5$.\nII. The slope of $L_2$ is $1.5$.\nIII. The $x$-intercept of $L_3$ is $-4.5$.",
       "C",
       options=["I only", "II only", "I and III only", "I, II and III"],
       correct=3,
       figure="fig_st12_3.png",
       answer_page=309)
cb.add(K, N, 4, 285, "Stage Test 12 Q4", "single_choice",
       "In the figure, $ABCD$ is a parallelogram. Find the slope of $BD$.",
       "C",
       options=["$\\frac{1}{3}$", "$1$", "$\\frac{7}{9}$", "$\\frac{9}{7}$"],
       correct=3,
       figure="fig_st12_4.png",
       answer_page=309)
cb.add(K, N, 5, 285, "Stage Test 12 Q5", "single_choice",
       "$A(1, 8)$, $B(-5, -4)$ and $C(8, 0)$ are the vertices of $\\triangle ABC$. $D$ is the mid-point of $AB$. If $E$ is a point lying on $CD$ such that $CE : ED = 2 : 1$, then the coordinates of $E$ are",
       "B",
       options=["$(3, 1).$", "$\\left(\\frac{4}{3}, \\frac{4}{3}\\right).$", "$\\left(\\frac{5}{4}, 3\\right).$", "$\\left(\\frac{14}{3}, \\frac{2}{3}\\right).$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 6, 286, "Stage Test 12 Q6", "single_choice",
       "In the figure, $\\triangle ABD$ is a right-angled triangle with $\\angle BAD = 90^\\circ$. $BCD$ is a straight line. $AC$ is an altitude of $\\triangle ABD$. Which of the following are true?\nI. $AC = 6\\text{ cm}$\nII. $\\triangle ABC \\sim \\triangle DBA$\nIII. The area of $\\triangle ABC$ is $13.5\\text{ cm}^2$.",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4,
       figure="fig_st12_6.png",
       answer_page=309)
cb.add(K, N, 7, 286, "Stage Test 12 Q7", "single_choice",
       "In the figure, $D$ is the incentre of $\\triangle ABC$. If $\\angle BAC = a$, then $\\angle BDC =$",
       "C",
       options=["$180^\\circ + \\frac{a}{2}.$", "$180^\\circ - \\frac{a}{2}.$", "$90^\\circ + \\frac{a}{2}.$", "$90^\\circ - \\frac{a}{2}.$"],
       correct=3,
       figure="fig_st12_7.png",
       answer_page=309)
cb.add(K, N, 8, 286, "Stage Test 12 Q8", "single_choice",
       "In the figure, $O$ is the centroid of $\\triangle ABC$. $BO$ is produced to cut $AC$ at $E$. $D$ is a point lying on $AB$ such that $BD : DA = 1 : 4$. If the area of $\\triangle BCE$ is $20\\text{ cm}^2$, find the area of $\\triangle ACD$.",
       "C",
       options=["$25\\text{ cm}^2$", "$30\\text{ cm}^2$", "$32\\text{ cm}^2$", "$40\\text{ cm}^2$"],
       correct=3,
       figure="fig_st12_8.png",
       answer_page=309)
cb.add(K, N, 9, 286, "Stage Test 12 Q9", "single_choice",
       "In $\\triangle PQR$, $PQ^2 = QR^2 + PR^2$. Which of the following must be true?",
       "B",
       options=[
           "$PR$ is a perpendicular bisector of $\\triangle PQR$.",
           "$R$ is the orthocentre of $\\triangle PQR$.",
           "The circumcentre of $\\triangle PQR$ lies inside $\\triangle PQR$.",
           "The angle bisector of $\\angle R$ bisects $PQ$.",
       ],
       correct=2,
       answer_page=309)
cb.add(K, N, 10, 286, "Stage Test 12 Q10", "single_choice",
       "In $\\triangle ABC$, the coordinates of the points $A$ and $B$ are $(8, 1)$ and $(-10, 1)$ respectively. The $x$-coordinate of the circumcentre of $\\triangle ABC$ is",
       "B",
       options=["$-2.$", "$-1.$", "$0.$", "$1.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 11, 286, "Stage Test 12 Q11", "single_choice",
       "The cumulative frequency polygon shows the numbers of comics that $40$ students have. Find the median number of comics that the students have.",
       "A",
       options=["$18$", "$19$", "$20$", "$30$"],
       correct=1,
       figure="fig_st12_11.png",
       answer_page=309)
cb.add(K, N, 12, 287, "Stage Test 12 Q12", "single_choice",
       "In a mathematics test, the mean score of $25$ students is $66$. If the mean score of $3$ of the students is $88$, then the mean score of the other $22$ students is",
       "A",
       options=["$63.$", "$70.$", "$77.$", "$87.$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 13, 287, "Stage Test 12 Q13", "single_choice",
       "The graph shows the frequency curves of two symmetric distributions $A$ and $B$. Which of the following must be true?\nI. Mean of $A <$ Mean of $B$\nII. Mode of $A >$ Mode of $B$\nIII. Median of $A <$ Median of $B$",
       "C",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=3,
       figure="fig_st12_13.png",
       answer_page=309)
cb.add(K, N, 14, 287, "Stage Test 12 Q14", "single_choice",
       "The following table shows the numbers of spelling mistakes made by $28$ S.3 students in a dictation. If the median of the number of spelling mistakes is $1.5$, then the mode of the number of spelling mistakes is",
       "A",
       options=["$0.$", "$2.$", "$3.$", "$11.$"],
       correct=1,
       figure="fig_st12_14.png",
       answer_page=309)
cb.add(K, N, 15, 287, "Stage Test 12 Q15", "single_choice",
       "The mean of a set of numbers is $a$. Each number of the set is divided by $5$ and then $2$ is subtracted from each resulting number to form a new set of numbers. The mean of the new set of numbers is",
       "C",
       options=["$\\frac{a - 5}{2}.$", "$\\frac{a - 2}{5}.$", "$\\frac{a}{5} - 2.$", "$\\frac{a}{2} - 5.$"],
       correct=3,
       answer_page=309)
cb.add(K, N, 16, 287, "Stage Test 12 Q16", "short_answer",
       "$L_1$ is a straight line. Its $y$-intercept is $3$ times its $x$-intercept.\n(a) Find the slope of $L_1$.\n(b) $L_2$ is a straight line passing through $(4, 4d - 3)$ and $(d + 5, 6)$. If $L_1 // L_2$, find the value of $d$. (4 marks)",
       "(a) $-3$\n(b) $12$",
       answer_page=309)
cb.add(K, N, 17, 287, "Stage Test 12 Q17", "short_answer",
       "In the figure, $T$ is a point lying on $PS$.\n(a) Is $RT$ perpendicular to $PS$? Explain your answer.\n(b) Find the area of $PQRS$. (5 marks)",
       "(a) Yes\n(b) $60$ sq. units",
       figure="fig_st12_17.png",
       answer_page=309)
cb.add(K, N, 18, 288, "Stage Test 12 Q18", "short_answer",
       "In the figure, $C$ is a point lying on the positive $y$-axis. $A$ is a point lying on $BC$ such that $OA$ is an altitude of $\\triangle OBC$.\n(a) Find $q$.\n(b) Find $CA : AB$ and the coordinates of $C$. (6 marks)",
       "(a) $12$\n(b) $CA : AB = 9 : 16$, $C\\left(0, \\frac{75}{4}\\right)$",
       figure="fig_st12_18.png",
       answer_page=309)
cb.add(K, N, 19, 288, "Stage Test 12 Q19", "short_answer",
       "In the figure, $AD \\perp AB$.\n(a) Find $AD$.\n(b) $BD$ is the angle bisector of $\\angle ABC$. If the perimeter of $ABCD$ is $132\\text{ cm}$, find $DC$. (6 marks)",
       "(a) $15\\text{ cm}$\n(b) $25\\text{ cm}$",
       figure="fig_st12_19.png",
       answer_page=309)
cb.add(K, N, 20, 288, "Stage Test 12 Q20", "short_answer",
       "In the figure, $DM$ is the perpendicular bisector of $AB$, where $M$ is a point lying on $AB$.\n(a) Write down the coordinates of $M$.\n(b) Let $(s, t)$ be the coordinates of $D$.\n(i) Prove that $s = \\frac{41 - 6t}{5}$.\n(ii) If the ratio of the area of $\\triangle ADC$ to the area of $\\triangle ABC$ is $1 : 4$, find the coordinates of $D$. (6 marks)",
       "(a) $(1, 6)$\n(b) (i) Proof  (ii) $\\left(\\frac{23}{5}, 3\\right)$",
       figure="fig_st12_20.png",
       answer_page=309)
cb.add(K, N, 21, 288, "Stage Test 12 Q21", "short_answer",
       "In the figure, $AP$ is an altitude of $\\triangle OAB$. $OPB$ is a straight line.\n(a) Find the slope of $AP$.\n(b) Find the coordinates of the orthocentre $H$ of $\\triangle OAB$. (6 marks)",
       "(a) $-\\frac{4}{3}$\n(b) $(3, 6)$",
       figure="fig_st12_21.png",
       answer_page=309)
cb.add(K, N, 22, 288, "Stage Test 12 Q22", "short_answer",
       "In the figure, $\\triangle ABD$ and $\\triangle BCD$ are equilateral triangles. $AC$ and $BD$ intersect at $E$.\n(a) Prove that $AC \\perp BD$.\n(b) Prove that $B$ is the circumcentre of $\\triangle ACD$. (6 marks)",
       "(a) Proof\n(b) Proof",
       figure="fig_st12_22.png",
       answer_page=309)
cb.add(K, N, 23, 289, "Stage Test 12 Q23", "short_answer",
       "Tim conducts a survey on the numbers of hours spent on mobile phone in a week by elderly people. Questionnaires are sent out and fifteen of them are returned. The stem-and-leaf diagram below shows the numbers of hours recorded in the fifteen questionnaires.\n(a) Find the mean and the median number of hours recorded in the fifteen questionnaires.\n(b) Tim receives three more questionnaires. He finds that the median number of hours recorded in the three questionnaires is $22$. Is it possible that the mean number of hours recorded in the eighteen questionnaires is the same as the mean found in (a)? Explain your answer. (6 marks)",
       "(a) Mean $= 21$, median $= 22$\n(b) Yes",
       figure="fig_st12_23.png",
       answer_page=309)
cb.add(K, N, 24, 289, "Stage Test 12 Q24", "short_answer",
       "The following table shows the scores of Peter and Mary in a drawing competition and the corresponding weights of the scores. The weighted mean scores of Peter and Mary are $19.5$ and $24.5$ respectively. Find the values of $a$ and $b$. (5 marks)",
       "$a = 24, b = 4$",
       figure="fig_st12_24.png",
       answer_page=309)
cb.add(K, N, 25, 289, "Stage Test 12 Q25", "short_answer",
       "The following table shows the numbers of emails received by a group of people yesterday. It is given that $h$ is a positive integer.\n(a) If the mode of the number of emails received is $7$, write down\n(i) the least possible value of $h$,\n(ii) the greatest possible value of $h$.\n(b) If the median of the number of emails received is $8$, write down\n(i) the least possible value of $h$,\n(ii) the greatest possible value of $h$.\n(c) If the mean of the number of emails received is $8.1$, find the value of $h$. (6 marks)",
       "(a) (i) $1$  (ii) $12$\n(b) (i) $1$  (ii) $21$\n(c) $14$",
       figure="fig_st12_25.png",
       answer_page=309)
cb.add(K, N, 26, 290, "Stage Test 12 Q26", "short_answer",
       "In the figure, $AB // DC$.\n(a) Find the coordinates of $C$ and $D$.\n(b) Is $ABCD$ a rectangle? Explain your answer.\n(c) Find the area of $ABCD$. (8 marks)",
       "(a) $C(7, -7), D(-5, -1)$\n(b) Yes\n(c) $60$ sq. units",
       figure="fig_st12_26.png",
       answer_page=309)
cb.add(K, N, 27, 290, "Stage Test 12 Q27", "short_answer",
       "The coordinates of the points $A$ and $B$ are $(0, r)$ and $(0, -r)$ respectively. It is given that $AB$ is a diameter of a circle and $C(h, k)$ is a point lying on the circle.\n(a) Write down the coordinates of the centre of the circle.\n(b) Prove that $h^2 = r^2 - k^2$.\n(c) Hence, prove that $AC \\perp BC$. (7 marks)",
       "(a) $(0, 0)$\n(b) Proof\n(c) Proof",
       answer_page=309)
cb.add(K, N, 28, 290, "Stage Test 12 Q28", "short_answer",
       "In the figure, $ANC$ and $BMC$ are straight lines. $NM$ is a median of $\\triangle BCN$ and $NB$ is the angle bisector of $\\angle ABC$. $BA // MN$.\n(a) Prove that $BM = MN = MC$.\n(b) Prove that the orthocentre of $\\triangle ABC$ lies on $BN$. (7 marks)",
       "(a) Proof\n(b) Proof",
       figure="fig_st12_28.png",
       answer_page=309)
cb.add(K, N, 29, 290, "Stage Test 12 Q29", "short_answer",
       "The following table shows the prices of the stationeries in a shop. The owner of the shop plans to increase the prices of the stationeries.\n(a) Find the mean of the original prices of the stationeries.\n(b) Find the percentage increase in the mean price of the stationeries.\n(c) Suppose that the ratio of the numbers of stationeries sold in each week is $8 : 12 : 5 : 4 : 6$. The owner claims that the percentage increase in the income of selling the stationeries is the same as the percentage increase in the mean price of the stationeries. Is the claim misleading? Explain your answer. (7 marks)",
       "(a) $\\$11.5$\n(b) $20\\%$\n(c) Yes",
       figure="fig_st12_29.png",
       answer_page=309)
cb.add(K, N, 30, 291, "Stage Test 12 Q30", "short_answer",
       "The following shows the percentages of citizens who watch TV channel $A$ at 9 p.m. from Monday to Friday of a certain week in a city:\n$43\\% \\quad 48\\% \\quad 34\\% \\quad 36\\% \\quad 24\\%$\n(a) Find the median and the mean of the above data.\n(b) Let $x\\%$ and $y\\%$ be the percentages of citizens who watch channel $A$ at 9 p.m. on Saturday and Sunday of that week respectively.\n(i) Write down the least possible value and the greatest possible value of the median of the percentages of citizens who watch channel $A$ at 9 p.m. in that week.\n(ii) It is given that the median of the percentages of citizens who watch channel $A$ at 9 p.m. in that week is the same as that found in (a). Write down one pair of possible values of $x$ and $y$.\n(c) There are only two TV channels, channel $A$ and channel $B$, in the city. Someone claims that channel $A$ is less popular than channel $B$ because the median and the mean found in (a) are less than $50\\%$. Do you agree? Explain your answer. (7 marks)",
       "(a) Median $= 36\\%$, mean $= 37\\%$\n(b) (i) Least possible value $= 34\\%$, greatest possible value $= 43\\%$  (ii) $x = 35, y = 37$ (or other reasonable answers)\n(c) No",
       answer_page=309)
cb.add(K, N, 31, 291, "Stage Test 12 Q31", "short_answer",
       "In the figure, $O$, $A(5, 12)$ and $B(10, 0)$ are the vertices of $\\triangle OAB$. $I$ is the incentre of $\\triangle OAB$. $C$ and $D$ are the feet of the perpendiculars from $I$ to $OB$ and $OA$ respectively.\n(a) Find the length of $OA$.\n(b) By considering the lengths of $OD$ and $AD$, find the coordinates of $D$.\n(c) Find the coordinates of $I$. (9 marks)",
       "(a) $13$ units\n(b) $\\left(\\frac{25}{13}, \\frac{60}{13}\\right)$\n(c) $\\left(5, \\frac{10}{3}\\right)$",
       figure="fig_st12_31.png",
       answer_page=309)
cb.add(K, N, 32, 291, "Stage Test 12 Q32", "short_answer",
       "In the figure, $O$, $A(75, 0)$ and $B(54, 72)$ are the vertices of $\\triangle OAB$. The graph $L$ of the equation $3x + 4y = 225$ passes through $A$ and cuts $OB$ at $C$. It is given that the orthocentre of $\\triangle OAB$ lies on $L$.\n(a) Find the coordinates of the orthocentre of $\\triangle OAB$.\n(b) Prove that $C$ is the mid-point of $OB$.\n(c) Let $P$ be the circumcentre of $\\triangle OAB$.\n(i) Prove that $P$ lies on $L$.\n(ii) Find the coordinates of $P$.\n(iii) Find $CP : PA$. (10 marks)",
       "(a) $\\left(54, \\frac{63}{4}\\right)$\n(b) Proof\n(c) (i) Proof  (ii) $\\left(\\frac{75}{2}, \\frac{225}{8}\\right)$  (iii) $7 : 25$",
       figure="fig_st12_32.png",
       answer_page=309)

# ==================== 12.03 STEM Project (1 - 18) ====================
N = "12.03 STEM Project"
K = "stem_project"

cb.add(K, N, 1, 293, "STEM Project Q1", "short_answer",
       "Refer to Figure 1. $h$ is the height of the eye level of the observer. $d$ is the horizontal distance between the observer and the building. $\\theta$ is the angle of elevation of the top of the building from the observer. $H$ is the height of the building.\n(a) Express $BC$ in terms of $d$ and $\\theta$.\n(b) Express $H$ in terms of $h$, $d$ and $\\theta$.\n(c) If $h$, $d$ and $\\theta$ are known, could you find the value of $H$?",
       "(a) $d\\tan\\theta$\n(b) $h + d\\tan\\theta$\n(c) Yes",
       figure="fig_stem_1.png",
       answer_page=309)
cb.add(K, N, 2, 293, "STEM Project Q2", "short_answer",
       "Name a tool for measuring $h$ and $d$.",
       "Measuring tape",
       answer_page=309)
cb.add(K, N, 3, 293, "STEM Project Q3", "short_answer",
       "(a) Name a simple tool for measuring the size of an angle.\n(b) In Figure 1, could we use the tool in (a) to measure the angle of elevation $\\theta$? Why?\n(c) Do you think we can modify the tool in (a) to measure any angle of elevation?",
       "(a) Protractor\n(b) No\n(c) Yes",
       answer_page=309)
cb.add(K, N, 4, 295, "STEM Project Q4", "short_answer",
       "What is the function of attaching the weight to the string?",
       "To keep the string vertical",
       answer_page=309)
cb.add(K, N, 5, 295, "STEM Project Q5", "short_answer",
       "Refer to Figure 2(b).\n(a) Express $a$ and $b$ in terms of $\\theta$.\n(b) Name the angle that is equal to the angle of elevation $\\theta$.\n(c) Suppose the vertical string overlaps with the mark $x$ on the scale of the protractor.\n(i) Express $b$ in terms of $x$.\n(ii) Express the angle of elevation $\\theta$ in terms of $x$.",
       "(a) $a = 90^\\circ - \\theta, b = \\theta$\n(b) $b$\n(c) (i) $90^\\circ - x$  (ii) $90^\\circ - x$",
       figure="fig_stem_2b.png",
       answer_page=309)
cb.add(K, N, 6, 295, "STEM Project Q6", "short_answer",
       "Refer to Figure 2(c).\n(a) Express $\\phi$, $p$ and $q$ in terms of $\\beta$.\n(b) Name the angle that is equal to the angle of depression $\\beta$.\n(c) Suppose the vertical string overlaps with the mark $y$ on the scale of the protractor.\n(i) Express $q$ in terms of $y$.\n(ii) Express the angle of depression $\\beta$ in terms of $y$.",
       "(a) $\\phi = \\beta, p = 90^\\circ - \\beta, q = \\beta$\n(b) $q$\n(c) (i) $y - 90^\\circ$  (ii) $y - 90^\\circ$",
       figure="fig_stem_2c.png",
       answer_page=309)
cb.add(K, N, 7, 295, "STEM Project Q7", "short_answer",
       "From the results of Q5 and Q6, could the angle of elevation or depression be calculated after reading from the scale on the protractor?",
       "Yes",
       answer_page=309)
cb.add(K, N, 8, 296, "STEM Project Q8", "short_answer",
       "Refer to Figure 3. $h$ is the height of the eye level of the observer. $d$ is the horizontal distance between the observer and the basketball hoop. $\\theta$ is the angle of elevation of the basketball hoop from the observer. $H$ is the height of the basketball hoop. Express $H$ in terms of $h$, $d$ and $\\theta$.",
       "$h + d\\tan\\theta$",
       figure="fig_stem_3.png",
       answer_page=309)
cb.add(K, N, 9, 296, "STEM Project Q9", "short_answer",
       "Will $h$ change for the same observer?",
       "No",
       answer_page=309)
cb.add(K, N, 10, 296, "STEM Project Q10", "short_answer",
       "The same observer would like to collect more sets of data ($d$ and $\\theta$). Suggest how the measured values of $d$ and $\\theta$ can be changed.",
       "Adjust the position of observation",
       answer_page=309)
cb.add(K, N, 11, 296, "STEM Project Q11", "short_answer",
       "Record five different sets of values of $h$, $d$ and $\\theta$. Calculate $H$ for each set of measurements. Fill in the results in the table.",
       "Activity (record experimental measurements)",
       answer_page=309)
cb.add(K, N, 12, 296, "STEM Project Q12", "short_answer",
       "Should the values of $H$ calculated from different sets be close to each other? If they should, find the mean of the values of $H$.",
       "Yes",
       answer_page=309)
cb.add(K, N, 13, 297, "STEM Project Q13", "short_answer",
       "To obtain the height $H$ of a basketball hoop in Figure 4, perform the following steps.\nTaking related measurements: Measure $\\theta$ by a ________. Measure $d$ and $h$ by a ________.",
       "clinometer, measuring tape",
       figure="fig_stem_4.png",
       answer_page=309)
cb.add(K, N, 14, 297, "STEM Project Q14", "short_answer",
       "Calculating for $H$: The height $H$ could be obtained by the formula ________.",
       "$H = h + d\\tan\\theta$",
       answer_page=309)
cb.add(K, N, 15, 297, "STEM Project Q15", "short_answer",
       "Obtaining different sets of data ($h$, $d$ and $\\theta$) to check the consistency of $H$:\n(a) To obtain different values of $d$ and $\\theta$, the same observer could adjust the ________.\n(b) To obtain different values of $h$, the ________ could be changed.",
       "(a) position of observation\n(b) observer",
       answer_page=309)
cb.add(K, N, 16, 298, "STEM Project Q16", "short_answer",
       "Refer to Figure 5.\n(a) Prove that $\\frac{BC}{\\tan\\theta} - \\frac{BC}{\\tan\\alpha} = d$.\n(b) Make $BC$ the subject of the formula in (a).\n(c) Hence, express $H$ in terms of $h$, $d$, $\\theta$ and $\\alpha$.",
       "(a) Proof\n(b) $BC = \\frac{d\\tan\\alpha\\tan\\theta}{\\tan\\alpha - \\tan\\theta}$\n(c) $h + \\frac{d\\tan\\alpha\\tan\\theta}{\\tan\\alpha - \\tan\\theta}$",
       figure="fig_stem_5.png",
       answer_page=309)
cb.add(K, N, 17, 298, "STEM Project Q17", "short_answer",
       "Refer to Figure 6.\n(a) Consider $\\triangle ACD$. Express $AC$ in terms of $h$ and $\\alpha$.\n(b) Consider $\\triangle ABC$. Express $BC$ in terms of $h$, $\\alpha$ and $\\theta$.\n(c) Hence, express $H$ in terms of $h$, $\\alpha$ and $\\theta$.",
       "(a) $\\frac{h}{\\tan\\alpha}$\n(b) $\\frac{h\\tan\\theta}{\\tan\\alpha}$\n(c) $h\\left(1 + \\frac{\\tan\\theta}{\\tan\\alpha}\\right)$",
       figure="fig_stem_6.png",
       answer_page=309)
cb.add(K, N, 18, 298, "STEM Project Q18", "short_answer",
       "Consider models I, II and III. Which model do you prefer to calculate $H$? Explain your answer.",
       "Open-ended (any reasonable answer with explanation)",
       answer_page=309)

# ==================== 12.04 Bridging Assessment Pack (1 - 60) ====================
N = "12.04 Bridging Assessment Pack"
K = "bridging_assessment_pack"

cb.add(K, N, 1, 300, "Bridging Assessment Pack Q1", "single_choice",
       "A sum of $\\$12\\,345$ is deposited at an interest rate of $2.5\\%$ per annum for $4$ years, compounded half-yearly. Find the interest correct to the nearest dollar.",
       "D",
       options=["$\\$629$", "$\\$1235$", "$\\$1282$", "$\\$1290$"],
       correct=4,
       answer_page=309)
cb.add(K, N, 2, 300, "Bridging Assessment Pack Q2", "single_choice",
       "The price of television $P$ is $30\\%$ less than that of television $Q$ while the price of television $R$ is $30\\%$ more than that of television $P$. It is given that the price of television $R$ is $\\$19\\,110$. The price of television $Q$ is",
       "C",
       options=["$\\$10\\,290.$", "$\\$19\\,110.$", "$\\$21\\,000.$", "$\\$39\\,000.$"],
       correct=3,
       answer_page=309)
cb.add(K, N, 3, 300, "Bridging Assessment Pack Q3", "single_choice",
       "If the number of tourists of a city is increased by $30\\%$ and then decreased by $20\\%$, find the percentage change in the number of tourists.",
       "C",
       options=["$-44\\%$", "$-16\\%$", "$4\\%$", "$56\\%$"],
       correct=3,
       answer_page=309)
cb.add(K, N, 4, 300, "Bridging Assessment Pack Q4", "single_choice",
       "If $x$ and $y$ are non-zero numbers such that $(2x + 3y) : (6y - x) = 4 : 5$, then $x : y =$",
       "A",
       options=["$9 : 14.$", "$13 : 2.$", "$14 : 1.$", "$18 : 13.$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 5, 300, "Bridging Assessment Pack Q5", "single_choice",
       "The cost of rice of brand $A$ is $\\$28/\\text{kg}$. If $5\\text{ kg}$ of rice of brand $A$ and $3\\text{ kg}$ of rice of brand $B$ are mixed so that the cost of the mixture is $\\$22/\\text{kg}$, find the cost of rice of brand $B$.",
       "A",
       options=["$\\$12/\\text{kg}$", "$\\$17/\\text{kg}$", "$\\$18.4/\\text{kg}$", "$\\$25.75/\\text{kg}$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 6, 300, "Bridging Assessment Pack Q6", "single_choice",
       "Let $x$, $y$ and $z$ be non-zero numbers. If $4x = y$ and $x : z = 3 : 2$, then $\\frac{2x + z}{y - 3z} =$",
       "D",
       options=["$-7.$", "$\\frac{7}{17}.$", "$\\frac{4}{9}.$", "$\\frac{4}{3}.$"],
       correct=4,
       answer_page=309)
cb.add(K, N, 7, 301, "Bridging Assessment Pack Q7", "single_choice",
       "$pr - qr + ps - qs - pt + qt =$",
       "D",
       options=["$(p + q)(r + s - t).$", "$(p - q)(r - s - t).$", "$(p + q)(r - s + t).$", "$(p - q)(r + s - t).$"],
       correct=4,
       answer_page=309)
cb.add(K, N, 8, 301, "Bridging Assessment Pack Q8", "single_choice",
       "$4p^2 - 10p - 9q^2 - 15q =$",
       "B",
       options=["$(2p + 3q)(2p + 3q - 5).$", "$(2p + 3q)(2p - 3q - 5).$", "$(2p - 3q)(2p + 3q + 5).$", "$(2p - 3q)(2p - 3q + 5).$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 9, 301, "Bridging Assessment Pack Q9", "single_choice",
       "$36 - (5a - b)^2 =$",
       "A",
       options=["$(6 - 5a + b)(6 + 5a - b).$", "$(6 - 5a + b)(6 + 5a + b).$", "$(6 - 5a - b)(6 + 5a - b).$", "$(6 - 5a - b)(6 + 5a + b).$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 10, 301, "Bridging Assessment Pack Q10", "single_choice",
       "If $a$ and $b$ are constants such that $ax(x - 2) + b(x + 4) \\equiv 3x^2 + a(x - 3) + 45$, then $b =$",
       "D",
       options=["$-9.$", "$-3.$", "$3.$", "$9.$"],
       correct=4,
       answer_page=309)
cb.add(K, N, 11, 301, "Bridging Assessment Pack Q11", "single_choice",
       "$\\frac{1}{5x + 8} - \\frac{1}{5x - 8} =$",
       "A",
       options=["$\\frac{16}{64 - 25x^2}.$", "$\\frac{16}{25x^2 - 64}.$", "$\\frac{10x}{64 - 25x^2}.$", "$\\frac{10x}{25x^2 - 64}.$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 12, 301, "Bridging Assessment Pack Q12", "single_choice",
       "If $\\frac{2x - y}{3y} = \\frac{x}{y} - 1$, then $y =$",
       "A",
       options=["$\\frac{x}{2}.$", "$2x.$", "$\\frac{2x}{5}.$", "$\\frac{5x}{2}.$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 13, 301, "Bridging Assessment Pack Q13", "single_choice",
       "In the figure, the 1st pattern consists of $5$ dots. For any positive integer $n$, the $(n + 1)$th pattern is formed by adding $3$ dots to the $n$th pattern. Find the number of dots in the 9th pattern.",
       "B",
       options=["$26$", "$29$", "$32$", "$35$"],
       correct=2,
       figure="fig_bp_13.png",
       answer_page=309)
cb.add(K, N, 14, 301, "Bridging Assessment Pack Q14", "single_choice",
       "If $3x + y + 30 = x + 5y = 13$, then $x =$",
       "B",
       options=["$-62.$", "$-7.$", "$4.$", "$15.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 15, 301, "Bridging Assessment Pack Q15", "single_choice",
       "$\\left(\\frac{1^{111}}{8^{333}}\\right)2^{222} =$",
       "D",
       options=["$1.$", "$\\frac{1}{2^{111}}.$", "$\\frac{1}{2^{333}}.$", "$\\frac{1}{2^{777}}.$"],
       correct=4,
       answer_page=309)
cb.add(K, N, 16, 301, "Bridging Assessment Pack Q16", "single_choice",
       "$\\frac{2^{3n+1}}{8^{n+1}} =$",
       "A",
       options=["$\\frac{1}{4}.$", "$1.$", "$2^{n-1}.$", "$4^n.$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 17, 301, "Bridging Assessment Pack Q17", "single_choice",
       "$10 + 2^4 + 2^9 + 2^{11} =$",
       "B",
       options=["$101000010010_2.$", "$101000011010_2.$", "$10100010010_2.$", "$10100011010_2.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 18, 301, "Bridging Assessment Pack Q18", "single_choice",
       "In the figure, $XW$ is an altitude of $\\triangle XYZ$. It is given that $YZ = 40\\text{ cm}$ and $XW = 12\\text{ cm}$. If the area of $\\triangle XWZ$ is less than the area of $\\triangle XWY$ by $180\\text{ cm}^2$, then the perimeter of $\\triangle XYZ$ is",
       "A",
       options=["$90\\text{ cm}.$", "$102\\text{ cm}.$", "$114\\text{ cm}.$", "$240\\text{ cm}.$"],
       correct=1,
       figure="fig_bp_18.png",
       answer_page=309)
cb.add(K, N, 19, 302, "Bridging Assessment Pack Q19", "single_choice",
       "In the figure, the length of the line segment joining $A$ and $I$ is",
       "C",
       options=["$5.$", "$12.$", "$13.$", "$17.$"],
       correct=3,
       figure="fig_bp_19.png",
       answer_page=309)
cb.add(K, N, 20, 302, "Bridging Assessment Pack Q20", "single_choice",
       "In the figure, the volume of the solid right circular cone is",
       "C",
       options=["$184\\pi\\text{ cm}^3.$", "$200\\pi\\text{ cm}^3.$", "$320\\pi\\text{ cm}^3.$", "$\\frac{1088}{3}\\pi\\text{ cm}^3.$"],
       correct=3,
       figure="fig_bp_20.png",
       answer_page=309)
cb.add(K, N, 21, 302, "Bridging Assessment Pack Q21", "single_choice",
       "The figure shows a right prism. Find the volume of the prism.",
       "B",
       options=["$5376\\text{ cm}^3$", "$5808\\text{ cm}^3$", "$6192\\text{ cm}^3$", "$6888\\text{ cm}^3$"],
       correct=2,
       figure="fig_bp_21.png",
       answer_page=309)
cb.add(K, N, 22, 302, "Bridging Assessment Pack Q22", "single_choice",
       "The figure shows a frustum which is made by cutting off the upper part of a right circular cone of base radius $10\\text{ cm}$. The height and the upper base radius of the frustum are $12\\text{ cm}$ and $6\\text{ cm}$ respectively. Find the volume of the frustum.",
       "C",
       options=["$400\\pi\\text{ cm}^3$", "$\\frac{1712}{3}\\pi\\text{ cm}^3$", "$784\\pi\\text{ cm}^3$", "$2352\\pi\\text{ cm}^3$"],
       correct=3,
       figure="fig_bp_22.png",
       answer_page=309)
cb.add(K, N, 23, 302, "Bridging Assessment Pack Q23", "single_choice",
       "In the figure, $ABCD$ is a rhombus. $E$ and $F$ are points lying on $BC$ and $CD$ respectively such that $CE = CF$ and $\\angle AFD = 52^\\circ$. If $\\angle EAF = 34^\\circ$, then $\\angle BCD =$",
       "D",
       options=["$18^\\circ.$", "$34^\\circ.$", "$52^\\circ.$", "$70^\\circ.$"],
       correct=4,
       figure="fig_bp_23.png",
       answer_page=309)
cb.add(K, N, 24, 302, "Bridging Assessment Pack Q24", "single_choice",
       "If an interior angle of a regular $n$-sided polygon is greater than an exterior angle by $160^\\circ$, which of the following are true?\nI. The value of $n$ is $32$.\nII. Each exterior angle of the polygon is $10^\\circ$.\nIII. The sum of the interior angles of the polygon is $6120^\\circ$.",
       "C",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=3,
       answer_page=309)
cb.add(K, N, 25, 302, "Bridging Assessment Pack Q25", "single_choice",
       "The bar chart below shows the distribution of the numbers of pens owned by a group of students. If a student is randomly selected from the group, find the probability that the selected student owns at least $3$ pens.",
       "D",
       options=["$\\frac{2}{9}$", "$\\frac{5}{18}$", "$\\frac{1}{2}$", "$\\frac{7}{9}$"],
       correct=4,
       figure="fig_bp_25.png",
       answer_page=309)
cb.add(K, N, 26, 303, "Bridging Assessment Pack Q26", "single_choice",
       "Consider the following data:\n$27 \\quad 33 \\quad 42 \\quad 42 \\quad 50 \\quad 67 \\quad 89 \\quad p \\quad q \\quad r$\nIf the mean and the mode of the above data are $59$ and $89$ respectively, then the median of the above data is",
       "B",
       options=["$42.$", "$56.$", "$58.5.$", "$59.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 27, 303, "Bridging Assessment Pack Q27", "single_choice",
       "The mean of the amounts of money in $20$ wallets is $\\$423$. If the mean of the amounts of money in $15$ of these $20$ wallets is $\\$506$, then the mean of the amounts of money of the remaining $5$ wallets is",
       "A",
       options=["$\\$174.$", "$\\$755.$", "$\\$3210.$", "$\\$3293.$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 28, 303, "Bridging Assessment Pack Q28", "single_choice",
       "Paul sells two mobile phones for $\\$1680$ each. He gains $40\\%$ on one and loses $40\\%$ on the other. After two transactions, Paul",
       "B",
       options=["loses $\\$1792$.", "loses $\\$640$.", "gains $\\$1152$.", "has no gain and no loss."],
       correct=2,
       answer_page=309)
cb.add(K, N, 29, 303, "Bridging Assessment Pack Q29", "single_choice",
       "If the angle and the radius of a sector are increased by $y\\%$ and $25\\%$ respectively so that its area is increased by $125\\%$, then $y =$",
       "B",
       options=["$0.$", "$44.$", "$80.$", "$100.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 30, 303, "Bridging Assessment Pack Q30", "single_choice",
       "It is given that $\\frac{5}{6x} = \\frac{6}{7y} = \\frac{7}{9z}$, where $x$, $y$ and $z$ are positive numbers. Which of the following is true?",
       "D",
       options=["$x < y < z$", "$x < z < y$", "$y < z < x$", "$z < x < y$"],
       correct=4,
       answer_page=309)
cb.add(K, N, 31, 303, "Bridging Assessment Pack Q31", "single_choice",
       "The base and the height of a wooden board in the shape of parallelogram are measured as $9\\text{ cm}$ and $5\\text{ cm}$ correct to the nearest cm respectively. Let $x\\text{ cm}^2$ be the actual area of the wooden board. Find the range of values of $x$.",
       "A",
       options=["$38.25 \\le x < 52.25$", "$38.25 < x \\le 52.25$", "$44.5 \\le x < 45.5$", "$44.5 < x \\le 45.5$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 32, 303, "Bridging Assessment Pack Q32", "single_choice",
       "There is a bag of salt. The weight of salt in the bag is measured as $8\\text{ kg}$ correct to the nearest kg. If the bag of salt is packed into $n$ packets such that the weight of salt in each packet is measured as $25\\text{ g}$ correct to the nearest g, find the greatest possible value of $n$.",
       "C",
       options=["$320$", "$333$", "$346$", "$347$"],
       correct=3,
       answer_page=309)
cb.add(K, N, 33, 303, "Bridging Assessment Pack Q33", "single_choice",
       "If $x < y$ and $k < 0$, which of the following must be true?\nI. $k - x > k - y$\nII. $kx < ky$\nIII. $\\frac{x + y}{k^2} > 0$",
       "A",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=1,
       answer_page=309)
cb.add(K, N, 34, 303, "Bridging Assessment Pack Q34", "single_choice",
       "The scale of a map is $1 : 60\\,000$. If the area of a shopping mall on the map is $12\\text{ cm}^2$, then the actual area of the shopping mall is",
       "B",
       options=["$7.2 \\times 10^5\\text{ m}^2.$", "$4.32 \\times 10^6\\text{ m}^2.$", "$8.64 \\times 10^6\\text{ m}^2.$", "$2.5 \\times 10^7\\text{ m}^2.$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 35, 304, "Bridging Assessment Pack Q35", "single_choice",
       "In the figure, $OPQ$ and $ORS$ are sectors with centre $O$, where $\\angle POQ = 72^\\circ$ and $PR = 5\\text{ cm}$. The area of the shaded region $PRSQ$ is $25\\pi\\text{ cm}^2$. Which of the following is/are true?\nI. The length of $OP$ is $10\\text{ cm}$.\nII. The area of the sector $ORS$ is $45\\pi\\text{ cm}^2$.\nIII. The perimeter of the shaded region is $10\\pi\\text{ cm}$.",
       "A",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=1,
       figure="fig_bp_35.png",
       answer_page=309)
cb.add(K, N, 36, 304, "Bridging Assessment Pack Q36", "single_choice",
       "In the figure, $ABCD$, $CDEF$ and $EFGH$ are three identical rectangles. $BH$ cuts $CD$ and $EF$ at $S$ and $T$ respectively. Find the ratio of the area of quadrilateral $CFTS$ to the area of quadrilateral $ABSD$.",
       "C",
       options=["$1 : 5$", "$2 : 3$", "$3 : 5$", "$4 : 9$"],
       correct=3,
       figure="fig_bp_36.png",
       answer_page=309)
cb.add(K, N, 37, 304, "Bridging Assessment Pack Q37", "single_choice",
       "The base radius of a right circular cylinder is $3$ times the base radius of a right circular cone while the height of the circular cone is $2$ times the height of the circular cylinder. If the volume of the circular cylinder is $162\\pi\\text{ cm}^3$, then the volume of the circular cone is",
       "C",
       options=["$3\\pi\\text{ cm}^3.$", "$9\\pi\\text{ cm}^3.$", "$12\\pi\\text{ cm}^3.$", "$36\\pi\\text{ cm}^3.$"],
       correct=3,
       answer_page=309)
cb.add(K, N, 38, 304, "Bridging Assessment Pack Q38", "single_choice",
       "According to the figure, which of the following must be true?\nI. $a + c = 360^\\circ$\nII. $a = b + c$\nIII. $b + 2c = 360^\\circ$",
       "B",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=2,
       figure="fig_bp_38.png",
       answer_page=309)
cb.add(K, N, 39, 304, "Bridging Assessment Pack Q39", "single_choice",
       "In the figure, $PQRS$ is a parallelogram. $T$ is a point lying on $PS$ such that $RS = ST$. If $\\angle QPS = 40^\\circ$, then $\\angle PTR =$",
       "D",
       options=["$130^\\circ.$", "$140^\\circ.$", "$150^\\circ.$", "$160^\\circ.$"],
       correct=4,
       figure="fig_bp_39.png",
       answer_page=309)
cb.add(K, N, 40, 304, "Bridging Assessment Pack Q40", "single_choice",
       "In the figure, $BCD$ is a straight line. $BC =$",
       "B",
       options=["$x\\sin\\alpha - y\\sin\\beta.$", "$x\\sin\\alpha - y\\cos\\beta.$", "$x\\cos\\alpha - y\\sin\\beta.$", "$x\\cos\\alpha - y\\cos\\beta.$"],
       correct=2,
       figure="fig_bp_40.png",
       answer_page=309)
cb.add(K, N, 41, 304, "Bridging Assessment Pack Q41", "single_choice",
       "In $\\triangle PQR$, $PQ : QR : PR = 5 : 12 : 13$. Find $\\sin\\angle R : \\sin\\angle P$.",
       "A",
       options=["$5 : 12$", "$5 : 13$", "$12 : 5$", "$12 : 13$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 42, 304, "Bridging Assessment Pack Q42", "single_choice",
       "In the figure, the bearing of $H$ from $O$ is $\\text{N}50^\\circ\\text{W}$ and the bearing of $K$ from $O$ is $\\text{S}66^\\circ\\text{E}$. If $H$ and $K$ are equidistant from $O$, then the bearing of $K$ from $H$ is",
       "D",
       options=["$\\text{N}54^\\circ\\text{W}.$", "$\\text{N}58^\\circ\\text{W}.$", "$\\text{S}54^\\circ\\text{E}.$", "$\\text{S}58^\\circ\\text{E}.$"],
       correct=4,
       figure="fig_bp_42.png",
       answer_page=309)
cb.add(K, N, 43, 305, "Bridging Assessment Pack Q43", "single_choice",
       "In the figure, $ABCD$ is a rectangle. If $E$ is a point lying on $BC$ such that $\\angle AEB = 65^\\circ$, find $\\angle CDE$ correct to the nearest degree.",
       "D",
       options=["$40^\\circ$", "$44^\\circ$", "$46^\\circ$", "$50^\\circ$"],
       correct=4,
       figure="fig_bp_43.png",
       answer_page=309)
cb.add(K, N, 44, 305, "Bridging Assessment Pack Q44", "single_choice",
       "Tom has one $\\$20$ banknote, one $\\$50$ banknote, one $\\$100$ banknote and one $\\$500$ banknote in his wallet. If Tom takes out three banknotes randomly from his wallet, find the probability that he gets at most $\\$570$.",
       "A",
       options=["$\\frac{1}{2}$", "$\\frac{1}{4}$", "$\\frac{3}{4}$", "$\\frac{23}{24}$"],
       correct=1,
       answer_page=309)
cb.add(K, N, 45, 305, "Bridging Assessment Pack Q45", "single_choice",
       "A fair dice is thrown twice in a game. If one of the numbers thrown is larger than the other by $1$, $\\$54$ will be gained; otherwise, $\\$18$ will be gained. Find the expected gain of the game.",
       "B",
       options=["$\\$23$", "$\\$28$", "$\\$44$", "$\\$48$"],
       correct=2,
       answer_page=309)
cb.add(K, N, 46, 305, "Bridging Assessment Pack Q46", "single_choice",
       "The stem-and-leaf diagram below shows the distribution of the weights (in kg) of a group of workers in a factory. A worker is randomly selected from the group. Find the probability that the weight of the selected worker is at least $62\\text{ kg}$.",
       "D",
       options=["$0.16$", "$0.32$", "$0.68$", "$0.8$"],
       correct=4,
       figure="fig_bp_46.png",
       answer_page=309)
cb.add(K, N, 47, 305, "Bridging Assessment Pack Q47", "single_choice",
       "The pie charts below show the distributions of the grades obtained by students in group $X$ and group $Y$ in a Mathematics test. Which of the following must be true?",
       "D",
       options=[
           "$\\theta = 54^\\circ$",
           "$k = 10$",
           "In the test, the number of students obtaining grade B in group $X$ is the same as that in group $Y$.",
           "In the test, the total number of students obtaining grade A and grade D in group $Y$ is less than that obtaining grade B and grade E in the group.",
       ],
       correct=4,
       figure="fig_bp_47.png",
       answer_page=309)
cb.add(K, N, 48, 305, "Bridging Assessment Pack Q48", "single_choice",
       "Consider the following integers:\n$1 \\quad 4 \\quad 4 \\quad 4 \\quad 4 \\quad 6 \\quad 6 \\quad 6 \\quad 6 \\quad 6 \\quad 9 \\quad 10 \\quad 10 \\quad 11 \\quad x$\nLet $a$, $b$ and $c$ be the mean, the median and the mode of the above integers respectively. If $4 \\le x \\le 6$, which of the following must be true?\nI. $a > b$\nII. $a > c$\nIII. $b > c$",
       "A",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=1,
       answer_page=309)
cb.add(K, N, 49, 306, "Bridging Assessment Pack Q49", "single_choice",
       "The area of a library on a map is $4\\text{ cm}^2$. If the actual area of the library is $1600\\text{ m}^2$, then the scale of the map is",
       "C",
       options=["$1 : 20.$", "$1 : 400.$", "$1 : 2000.$", "$1 : 4\\,000\\,000.$"],
       correct=3,
       answer_page=309)
cb.add(K, N, 50, 306, "Bridging Assessment Pack Q50", "single_choice",
       "In the figure, $ABCD$ is a trapezium with $AD // BC$ and $BC : AD = 3 : 4$. Let $E$ be the mid-point of $AD$. $AC$ and $BE$ intersect at $F$. If the area of $\\triangle BCF$ is $54\\text{ cm}^2$, then the area of the trapezium $ABCD$ is",
       "C",
       options=["$180\\text{ cm}^2.$", "$186\\text{ cm}^2.$", "$210\\text{ cm}^2.$", "$234\\text{ cm}^2.$"],
       correct=3,
       figure="fig_bp_50.png",
       answer_page=309)
cb.add(K, N, 51, 306, "Bridging Assessment Pack Q51", "single_choice",
       "In the figure, the diameter of the semicircle $ABC$ is $6\\text{ cm}$. If $AC = 4\\text{ cm}$, find the area of the shaded region correct to the nearest $0.01\\text{ cm}^2$.",
       "B",
       options=["$0.92\\text{ cm}^2$", "$2.10\\text{ cm}^2$", "$2.57\\text{ cm}^2$", "$3.10\\text{ cm}^2$"],
       correct=2,
       figure="fig_bp_51.png",
       answer_page=309)
cb.add(K, N, 52, 306, "Bridging Assessment Pack Q52", "single_choice",
       "In the figure, $O$ is the centre of the sector $OPQRS$. $PS$ and $OQ$ are perpendicular to each other and intersect at the point $T$. $U$ is a point lying on $PS$ such that $RU$ is perpendicular to $PS$. If $SU = 39\\text{ cm}$, $PU = 141\\text{ cm}$ and $OT = 48\\text{ cm}$, then the area of the sector $OQR$ is",
       "B",
       options=["$768\\pi\\text{ cm}^2.$", "$867\\pi\\text{ cm}^2.$", "$1536\\pi\\text{ cm}^2.$", "$1734\\pi\\text{ cm}^2.$"],
       correct=2,
       figure="fig_bp_52.png",
       answer_page=309)
cb.add(K, N, 53, 306, "Bridging Assessment Pack Q53", "single_choice",
       "In the figure, $D$ is a point lying on $AC$ such that $AD : DC = 3 : 5$. It is given that $DE // CB$. If the area of $\\triangle ADE$ and the area of $\\triangle ABE$ are $6\\text{ cm}^2$ and $8\\text{ cm}^2$ respectively, then the area of the trapezium $BCDE$ is",
       "A",
       options=["$50\\text{ cm}^2.$", "$56\\text{ cm}^2.$", "$58\\text{ cm}^2.$", "$64\\text{ cm}^2.$"],
       correct=1,
       figure="fig_bp_53.png",
       answer_page=309)
cb.add(K, N, 54, 306, "Bridging Assessment Pack Q54", "single_choice",
       "In the figure, $PQRS$ and $QUST$ are parallelograms. $T$ is a point lying on $PQ$ such that $PT : TQ = 4 : 5$. $PR$ cuts $ST$ and $QU$ at $V$ and $W$ respectively. If the area of $\\triangle PSV$ is $36\\text{ cm}^2$, then the area of the quadrilateral $QWVT$ is",
       "C",
       options=["$16\\text{ cm}^2.$", "$45\\text{ cm}^2.$", "$65\\text{ cm}^2.$", "$81\\text{ cm}^2.$"],
       correct=3,
       figure="fig_bp_54.png",
       answer_page=309)
cb.add(K, N, 55, 306, "Bridging Assessment Pack Q55", "single_choice",
       "In the figure, $PQR$ is an isosceles triangle with $PQ = PR$. $S$ and $T$ are points lying on $PR$ and $QR$ respectively such that $\\angle PTS = \\angle SRT$. It is given that $PS = 34\\text{ cm}$, $RS = 6\\text{ cm}$ and $QT = 10\\text{ cm}$. Find $TR$.",
       "B",
       options=["$12\\text{ cm}$", "$24\\text{ cm}$", "$30\\text{ cm}$", "$34\\text{ cm}$"],
       correct=2,
       figure="fig_bp_55.png",
       answer_page=309)
cb.add(K, N, 56, 307, "Bridging Assessment Pack Q56", "single_choice",
       "In the figure, $ABCD$ is a rectangle. $AD$ is produced to $G$ such that $\\angle DCG = 28^\\circ$. $E$ is a point lying on $BC$ such that $BE = DG$. $AC$ and $EG$ intersect at $F$. If $\\angle AFG = 104^\\circ$, then $\\angle AEG =$",
       "D",
       options=["$48^\\circ.$", "$62^\\circ.$", "$79^\\circ.$", "$80^\\circ.$"],
       correct=4,
       figure="fig_bp_56.png",
       answer_page=309)
cb.add(K, N, 57, 307, "Bridging Assessment Pack Q57", "single_choice",
       "In the figure, $PQRST$ is a regular pentagon. $PR$ and $QS$ intersect at the point $U$. Which of the following are true?\nI. $\\triangle PQU$ is an isosceles triangle.\nII. $\\triangle PTU \\cong \\triangle STU$\nIII. $\\angle SUT + \\angle RSU = 90^\\circ$",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4,
       figure="fig_bp_57.png",
       answer_page=309)
cb.add(K, N, 58, 307, "Bridging Assessment Pack Q58", "single_choice",
       "$PQRS$ is a parallelogram. Let $T$ be the mid-point of $PS$. If $\\angle PQT = \\angle RQS = \\angle SQT$, which of the following are true?\nI. $\\triangle PQS$ is an isosceles triangle.\nII. $\\angle RQT = 90^\\circ$\nIII. $\\triangle PQT \\cong \\triangle SQT$",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4,
       answer_page=309)
cb.add(K, N, 59, 307, "Bridging Assessment Pack Q59", "single_choice",
       "If the coordinates of the points $P$, $Q$ and $R$ are $(8, 0)$, $(24, 0)$ and $(24, 12)$ respectively, then the $x$-coordinate of the circumcentre of $\\triangle PQR$ is",
       "C",
       options=["$6.$", "$8.$", "$16.$", "$24.$"],
       correct=3,
       answer_page=309)
cb.add(K, N, 60, 307, "Bridging Assessment Pack Q60", "single_choice",
       "If the coordinates of the points $A$, $B$ and $C$ are $(40, 90)$, $(80, -30)$ and $(170, 90)$ respectively, then the $y$-coordinate of the orthocentre of $\\triangle ABC$ is",
       "C",
       options=["$45.$", "$50.$", "$60.$", "$80.$"],
       correct=3,
       answer_page=309)

if __name__ == "__main__":
    cb.save("3B Bonus Resources", update_manifest=False)
