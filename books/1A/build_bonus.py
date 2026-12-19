import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

FIG_DIR = r"D:\work\agent\录题\workspaces\1A\bonus\figures"
# Remove old bad crops first so no stale files remain
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

CROP_SPECS = [
    ("bonus_st1_15", 324, [582, 282, 938, 316], "st1_q15.png", "Stage Test 1 Q15 dot pattern"),
    ("bonus_st1_17", 324, [742, 622, 955, 755], "st1_q17.png", "Stage Test 1 Q17 cardboard 96x60"),
    ("bonus_st1_20", 325, [205, 212, 558, 250], "st1_q20.png", "Stage Test 1 Q20 number line"),
    ("bonus_st1_27", 326, [135, 293, 635, 383], "st1_q27.png", "Stage Test 1 Q27 score table"),
    ("bonus_st1_29", 326, [745, 760, 955, 875], "st1_q29.png", "Stage Test 1 Q29 sheet cutout"),
    ("bonus_st2_12_stem", 329, [225, 415, 365, 535], "st2_q12.png", "Stage Test 2 Q12 right prism PQR"),
    ("bonus_st2_12_A", 329, [134, 575, 200, 638], "st2_q12_A.png", "Stage Test 2 Q12 opt A"),
    ("bonus_st2_12_B", 329, [312, 575, 375, 646], "st2_q12_B.png", "Stage Test 2 Q12 opt B"),
    ("bonus_st2_12_C", 329, [134, 647, 210, 720], "st2_q12_C.png", "Stage Test 2 Q12 opt C"),
    ("bonus_st2_12_D", 329, [312, 650, 375, 720], "st2_q12_D.png", "Stage Test 2 Q12 opt D"),
    ("bonus_st2_13", 329, [630, 118, 825, 250], "st2_q13.png", "Stage Test 2 Q13 trapezium prism"),
    ("bonus_st2_14", 329, [606, 355, 855, 439], "st2_q14.png", "Stage Test 2 Q14 triangular prism"),
    ("bonus_st2_23_solid", 331, [745, 70, 915, 175], "st2_q23_solid.png", "Stage Test 2 Q23 blue solid"),
    ("bonus_st2_23_grid", 331, [105, 108, 612, 294], "st2_q23_grid.png", "Stage Test 2 Q23 grid papers"),
    ("bonus_st2_24", 331, [680, 320, 920, 465], "st2_q24.png", "Stage Test 2 Q24 yellow L prism"),
    ("bonus_st2_25", 331, [685, 480, 916, 612], "st2_q25.png", "Stage Test 2 Q25 green star prism"),
    ("bonus_st2_29", 332, [325, 338, 515, 442], "st2_q29.png", "Stage Test 2 Q29 triangular prism"),
    ("bonus_st2_30", 332, [185, 595, 635, 705], "st2_q30.png", "Stage Test 2 Q30 cardboard net + box"),
    ("bonus_st2_32", 333, [135, 366, 635, 509], "st2_q32.png", "Stage Test 2 Q32 water containers"),
]

crop_results = []
for qid, pg, box, fname, desc in CROP_SPECS:
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=22, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1A\verify_sheets\verify_bonus",
    per_sheet=7,
)
print("Generated verification sheets:", sheets)

cb = ChapterBuilder(7, "07 Bonus Resources", "bonus", "1A")

# ==================== 07.01 Stage Test 1 (Ch 1-3, Q1-32) ====================
N = "07.01 Stage Test 1 (Ch 1-3)"
K = "st1"
st1_mc = [
    (1, 323, "Which of the following numbers is/are divisible by $9$?\nI. $1234$\nII. $3456$\nIII. $5678$", ["I only", "II only", "I and III only", "II and III only"], 2, None, None),
    (2, 323, "$7\\bigstar\\blacklozenge 92$, $\\bigstar\\blacklozenge 786$ and $\\bigstar 5\\blacklozenge 74$ are five-digit numbers, where $\\bigstar$ and $\\blacklozenge$ are integers from $1$ to $9$ inclusive. Which of the above numbers is/are divisible by $4$?", ["$7\\bigstar\\blacklozenge 92$ only", "$\\bigstar 5\\blacklozenge 74$ only", "$7\\bigstar\\blacklozenge 92$ and $\\bigstar\\blacklozenge 786$ only", "$\\bigstar\\blacklozenge 786$ and $\\bigstar 5\\blacklozenge 74$ only"], 1, None, None),
    (3, 323, "Suppose that $a$ and $b$ are two different positive integers. $a$ is divisible by $3$ while $b$ is divisible by $5$. Which of the following numbers must be divisible by $15$?", ["$a + b$", "$a - b$", "$ab$", "$\\frac{a}{b}$"], 3, None, None),
    (4, 323, "The H.C.F. of $16, 28$ and $48$ is", ["$2$.", "$4$.", "$8$.", "$16$."], 2, None, None),
    (5, 323, "The L.C.M. of $384$ and $N$ is $2688$. $N$ may be", ["$24$.", "$84$.", "$144$.", "$204$."], 2, None, None),
    (6, 323, "$\\left(\\frac{5}{8} + 1\\frac{1}{12} - \\frac{5}{6}\\right) \\div 2.75 =$", ["$\\frac{3}{22}$.", "$\\frac{7}{22}$.", "$\\frac{33}{32}$.", "$\\frac{77}{32}$."], 2, None, None),
    (7, 323, "Suppose that $p = 0, q = -2, r = -1.6$ and $s = -\\frac{13}{8}$. Which of the following is correct?", ["$p < s < r < q$", "$p < r < s < q$", "$p > s > r > q$", "$p > r > s > q$"], 4, None, None),
    (8, 323, "$1 + (-2) - (+3) - (-4) + 5 =$", ["$-5$.", "$5$.", "$9$.", "$11$."], 2, None, None),
    (9, 323, "Suppose that $a$ and $b$ are positive numbers, while $c$ is a negative number. Which of the following results must be a negative number?", ["$b(c - a)$", "$\\frac{c}{a} + b$", "$a + bc$", "$\\frac{a}{b - c}$"], 1, None, None),
    (10, 323, "$\\frac{6 - (-6)}{-6} =$", ["$-6$.", "$-2$.", "$2$.", "$6$."], 2, None, None),
    (11, 324, "The prices of a bottle of apple juice and a carton of orange juice are $\\$x$ and $\\$y$ respectively. Susan pays $\\$500$ to buy $5$ bottles of apple juice and $2$ cartons of orange juice. What is the change?", ["$\\$(5x + 2y - 500)$", "$\\$(2x + 5y - 500)$", "$\\$(500 - 5x - 2y)$", "$\\$(500 - 2x - 5y)$"], 3, None, None),
    (12, 324, "$u + u + u + v + v =$", ["$u^3 v^2$.", "$u^3 + v^2$.", "$3u + 2v$.", "$6uv$."], 3, None, None),
    (13, 324, "$\\frac{k}{2} + \\frac{k}{7} =$", ["$\\frac{k}{9}$.", "$\\frac{2k}{9}$.", "$\\frac{5k}{14}$.", "$\\frac{9k}{14}$."], 4, None, None),
    (14, 324, "Consider the formula $y = \\frac{12}{x} - 3$. When $x = -3$, $y =$", ["$12$.", "$7$.", "$-1$.", "$-7$."], 4, None, None),
    (15, 324, "In the figure, the 1st pattern consists of $1$ dot. For any positive integer $n$, the $(n + 1)$th pattern is formed by adding $(2n + 1)$ dots to the $n$th pattern. Find the number of dots in the 5th pattern.", ["$23$", "$25$", "$27$", "$30$"], 2, "st1_q15.png", None),
]
for qn, pg, st, opts, corr, fig, opt_figs in st1_mc:
    cb.add(K, N, qn, pg, "Multiple-choice Questions", "single_choice", st, "", options=opts, correct=corr, figure=fig, option_figures=opt_figs)

st1_open = [
    (16, 324, "Short Questions", "Find the L.C.M. of $20, 30$ and $45$ by prime factorization. (5 marks)", "$180$", None),
    (17, 324, "Short Questions", "Mr. Chan has a piece of rectangular cardboard. The dimensions of the cardboard are $96\\text{ cm}$ by $60\\text{ cm}$. Without any waste of cardboard, he wants to cut the cardboard into identical squares which have the maximum dimensions.\n(a) Find the side length of each square.\n(b) How many squares does Mr. Chan obtain? (5 marks)", "(a) $12\\text{ cm}$  (b) $40$", "st1_q17.png"),
    (18, 324, "Short Questions", "Calculate each of the following expressions. (6 marks)\n(a) $123 - [(3 + 21) \\times 4]$\n(b) $\\left(5\\frac{1}{3} - 1\\frac{1}{2}\\right) \\div 2\\frac{5}{9}$", "(a) $27$  (b) $\\frac{3}{2}$ (or $1\\frac{1}{2}$)", None),
    (19, 325, "Short Questions", "Calculate each of the following expressions. (6 marks)\n(a) $(4.9 - 2.65) \\times (1.48 + 3.32)$\n(b) $\\frac{5}{2} \\div [6 - (7 - 2.5)]$", "(a) $10.8$  (b) $\\frac{5}{3}$ (or $1\\frac{2}{3}$)", None),
    (20, 325, "Short Questions", "The figure shows the positions of three numbers $a, b$ and $c$ on the number line.\n(a) Write down the values of $a, b$ and $c$.\n(b) Calculate $(c - a) \\times (a + b)$. (5 marks)", "(a) $a = -5, b = 10, c = 15$\n(b) $100$", "st1_q20.png"),
    (21, 325, "Short Questions", "Calculate each of the following expressions. (5 marks)\n(a) $\\frac{-(-25)(-4)(9)}{+12}$\n(b) $\\frac{-(-25) - (-4 + 9)}{+12}$", "(a) $-75$  (b) $\\frac{5}{3}$ (or $1\\frac{2}{3}$)", None),
    (22, 325, "Short Questions", "Lily buys some snacks using her Octopus card. The price of the snacks is $\\$98.6$ and the remaining value of her card is $-\\$22.1$.\n(a) Find the remaining value of her card before buying snacks.\n(b) Lily then adds $\\$500$ to her card. If she uses the card to buy $6$ books which costs $\\$80$ each, will the remaining value of her card become less than zero? Explain your answer. (5 marks)", "(a) $\\$76.5$\n(b) Yes", None),
    (23, 325, "Short Questions", "Represent the following sentences by algebraic expressions. (5 marks)\n(a) Subtract $10$ from $x$, then divide the difference by $y$.\n(b) Multiply the square of $k$ by the sum of $h$ and $5$.", "(a) $\\frac{x - 10}{y}$\n(b) $k^2(h + 5)$", None),
    (24, 325, "Short Questions", "Simplify the following expressions. (4 marks)\n(a) $7 \\div (-m) \\times n$\n(b) $3(a + 2) - a - 11$", "(a) $-\\frac{7n}{m}$\n(b) $2a - 5$", None),
    (25, 325, "Short Questions", "The $n$th term of a sequence is $23 + 6n$.\n(a) Find the 15th term of the sequence.\n(b) Is $123$ a term of the sequence? Explain your answer. (5 marks)", "(a) $113$\n(b) No", None),
    (26, 326, "Long Questions", "Consider three numbers $x, 4x$ and $6x$, where $x$ is a prime number.\n(a) What is the H.C.F. of these three numbers?\n(b) Find the L.C.M. of these three numbers by short division.\n(c) If $x$ is replaced by a composite number, say $x = 10$, will the result in (b) remain unchanged? Verify the result by finding the L.C.M. of $10, 40$ and $60$ by short division. (7 marks)", "(a) $x$  (b) $12x$  (c) Yes", None),
    (27, 326, "Long Questions", "There are $45$ multiple-choice questions in a test. The following table shows the scores in each question under various situations.\n(a) Write down\n(i) the highest test score that a student can obtain,\n(ii) the lowest test score that a student can obtain.\n(b) Jane only answered $41$ questions, giving up $4$ questions. $36$ out of $41$ questions were answered correctly. Find Jane's test score.\n(c) Peter answered $5$ questions correctly. His test score is $-7$. How many questions did Peter give up? (8 marks)", "(a) (i) $90$ (ii) $-45$\n(b) $67$\n(c) $23$", "st1_q27.png"),
    (28, 326, "Long Questions", "There are some sweets in a bag. If the sweets are equally shared among $7$ children, each child will receive $N$ sweets, remaining $4$ sweets in the bag.\n(a) Express the total number of sweets in terms of $N$.\n(b) Suppose that all sweets are equally shared among $9$ children. Express the number of sweets each child can get in terms of $N$.\n(c) Using the result of (b), or otherwise, express the difference in the numbers of sweets each child can get when the sweets are equally shared among $7$ children and $9$ children in terms of $N$. (Simplify the expression.) (7 marks)", "(a) $7N + 4$\n(b) $\\frac{7N + 4}{9}$\n(c) $\\frac{2N - 4}{9}$", None),
    (29, 326, "Long Questions", "The width of a rectangular sheet is $k\\text{ cm}$. The length of the rectangular sheet is $8\\text{ cm}$ longer than its width.\n(a) Express the perimeter of the sheet in terms of $k$.\n(b) Two rectangles of length $\\frac{k}{2}\\text{ cm}$ are cut away from the sheet as shown in the figure.\n(i) Express the perimeter of the remaining part in terms of $k$.\n(ii) When $k = 20$, find the perimeter of the remaining part. (7 marks)", "(a) $(4k + 16)\\text{ cm}$\n(b) (i) $(6k + 16)\\text{ cm}$ (ii) $136\\text{ cm}$", "st1_q29.png"),
    (30, 327, "Long Questions", "The number of days $D$ required by a company to complete a task is given by the formula $D = \\frac{N}{x + y}$, where $N$ is a constant, $x$ and $y$ are the numbers of employees in the two departments $X$ and $Y$ of the company respectively. When $x = 18$ and $y = 12$, $D = 4$.\n(a) Find the value of $N$.\n(b) There are $12$ and $8$ employees now in $X$ and $Y$ respectively.\n(i) Find the number of days required to complete the task.\n(ii) Next month, a number of temporary employees are hired by the two departments. Someone claims that if the total number of temporary employees is $20$, then the number of days required to complete a task is reduced by half. Do you agree? Explain your answer. (7 marks)", "(a) $120$\n(b) (i) $6$ (ii) Yes", None),
    (31, 327, "Bonus Questions", "The principal of a school has some sweets. It is known that the sweets can be evenly distributed to $54, 63$ or $90$ students.\n(a) Find the least possible number of sweets that the principal has.\n(b) When all sweets are evenly distributed to a certain number of students, each student receives exactly $70$ sweets.\n(i) Find the least possible number of students who receive sweets.\n(ii) Is it possible that exactly $70$ students are given sweets? Explain your answer. (9 marks)", "(a) $1890$\n(b) (i) $27$ (ii) No", None),
    (32, 327, "Bonus Questions", "It is given that the sum $S$ of the first $n$ natural numbers is given by the formula\n$$S = \\frac{1}{2}n(n + 1),$$\nwhere $S = 1 + 2 + 3 + \\dots + n$.\n(a) Find $1 + 2 + 3 + \\dots + 40$.\n(b) (i) Find $1 + 2 + 3 + \\dots + 100$.\n(ii) Hence, or otherwise, find $41 + 42 + 43 + \\dots + 100$.\n(c) (i) Find $2 + 4 + 6 + \\dots + 80$.\n(ii) Hence, or otherwise, find $1 + 3 + 5 + \\dots + 79$.\n(d) Find $81 + 83 + 85 + \\dots + 199$. (10 marks)", "(a) $820$\n(b) (i) $5050$ (ii) $4230$\n(c) (i) $1640$ (ii) $1600$\n(d) $8400$", None),
]
for qn, pg, lv, st, an, fig in st1_open:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 07.02 Stage Test 2 (Ch 4-6, Q1-32) ====================
N = "07.02 Stage Test 2 (Ch 4-6)"
K = "st2"
st2_mc = [
    (1, 328, "Which of the following is an equation?", ["$3x - 5y$", "$3x > 5y$", "$3 \\times 2 - 5 = 1$", "$3 \\times x - 5 = 1$"], 4, None, None),
    (2, 328, "In a shooting competition, Kelvin's final score is $22$ points. He fires $30$ shots in total, in which $x$ shots hit the target, receiving $5$ points each, while the remaining shots miss the target, receiving $-3$ points each. Which of the following equations can be used to find the value of $x$?", ["$5x - 3x = 22$", "$3x - 5 \\times 30 = 22$", "$5x - 3(30 - x) = 22$", "$3x - 5(30 - x) = 22$"], 3, None, None),
    (3, 328, "Amy solved an equation as follows:\n$$11 - 3(x + 2) = 1 - 5x$$\n1st line: $11 - 3x - 6 = 1 - 5x$\n2nd line: $-3x + 5x = 1 + 11 + 6$\n3rd line: $2x = 18$\n4th line: $x = 9$\nDetermine on which line Amy first made a mistake.", ["1st line", "2nd line", "3rd line", "4th line"], 2, None, None),
    (4, 328, "Which of the following is an equation with the solution $-6$?", ["$-(1 + 4x) = 23$", "$4x = -10$", "$-4x + 6 = -18$", "$\\frac{x + 4}{4} = -2$"], 1, None, None),
    (5, 328, "If $k \\ne 0$, which of the following must be correct?", ["$k^5 \\times k^2 = k^{10}$", "$\\frac{k^8}{k^4} = k^2$", "$(k^3)^4 = k^{12}$", "$(-k^4)^5 = (k^4)^5$"], 3, None, None),
    (6, 328, "Which of the following is a polynomial?", ["$\\frac{1}{2}x^2 + 3x + 4$", "$2^x + 3x + 4$", "$\\frac{1}{2x^2} + 3x + 4$", "$x^2 + \\frac{3}{x} + 4$"], 1, None, None),
    (7, 328, "Find the degree of the polynomial $10 + 8y^5 - 9x^2 + 7x^3 y - 6x^4 y^2$.", ["$3$", "$4$", "$5$", "$6$"], 4, None, None),
    (8, 328, "The constant term of the polynomial $2x^3 - 3x^2 + 13x - 10$ is", ["$2$.", "$-3$.", "$13$.", "$-10$."], 4, None, None),
    (9, 328, "$(2x + 1)(2x - 1) =$", ["$4x - 1$.", "$2x^2 + 1$.", "$4x^2 - 1$.", "$4x^2 - 4x + 1$."], 3, None, None),
    (10, 329, "The length and the width of a rectangle are $(6a - b)\\text{ cm}$ and $(2a + 3b)\\text{ cm}$ respectively. The perimeter of the rectangle is", ["$(8a + 2b)\\text{ cm}$.", "$(8a - 4b)\\text{ cm}$.", "$(16a + 4b)\\text{ cm}$.", "$(16a - 8b)\\text{ cm}$."], 3, None, None),
    (11, 329, "Which of the following is correct?", ["All faces of a regular tetrahedron are quadrilaterals.", "All faces of a regular hexahedron are hexagons.", "A regular tetrahedron is a pyramid.", "A regular hexahedron is a pyramid."], 3, None, None),
    (12, 329, "A right prism is placed horizontally as shown. Its base $PQR$ is a triangle. Susan sketches a cross-section which is cut along $AB$ and is perpendicular to the base. Which of the following could express the plane diagram of the cross-section?", ["", "", "", ""], 4, "st2_q12.png", ["st2_q12_A.png", "st2_q12_B.png", "st2_q12_C.png", "st2_q12_D.png"]),
    (13, 329, "In the figure, the base of the right prism is a trapezium. If the volume of the prism is $792\\text{ cm}^3$, then $h =$", ["$10$.", "$12$.", "$15$.", "$18$."], 2, "st2_q13.png", None),
    (14, 329, "In the figure, the total surface area of the right prism is", ["$300\\text{ cm}^2$.", "$330\\text{ cm}^2$.", "$360\\text{ cm}^2$.", "$420\\text{ cm}^2$."], 3, "st2_q14.png", None),
    (15, 329, "The dimensions of one of the faces of a cuboid are $8\\text{ cm}$ by $6\\text{ cm}$. If the total surface area of the cuboid is $348\\text{ cm}^2$, then the volume of the cuboid is", ["$299\\text{ cm}^3$.", "$432\\text{ cm}^3$.", "$600\\text{ cm}^3$.", "$864\\text{ cm}^3$."], 2, None, None),
]
for qn, pg, st, opts, corr, fig, opt_figs in st2_mc:
    cb.add(K, N, qn, pg, "Multiple-choice Questions", "single_choice", st, "", options=opts, correct=corr, figure=fig, option_figures=opt_figs)

st2_open = [
    (16, 330, "Short Questions", "Solve the following equations. (6 marks)\n(a) $7 - 2(x - 6) = 1$\n(b) $3(2y - 1) - 4(1 + 3y) = 5$", "(a) $9$  (b) $-2$", None),
    (17, 330, "Short Questions", "Solve the equation $\\frac{k - 1}{2} - \\frac{k + 5}{4} = -1$. (4 marks)", "$3$", None),
    (18, 330, "Short Questions", "The sum of three consecutive negative odd numbers is $-87$.\n(a) Let $x$ be the smallest negative odd number. Formulate an equation from the above situation.\n(b) Using the result of (a), find the three numbers. (4 marks)", "(a) $x + (x + 2) + (x + 4) = -87$\n(b) $-31, -29, -27$", None),
    (19, 330, "Short Questions", "Mary is $9$ years older than Tom. $6$ years later, Mary's age will be $13$ less than twice Tom's age.\n(a) Let $y$ be Mary's present age. Formulate an equation from the above situation.\n(b) Using the result of (a), find Mary's present age. (5 marks)", "(a) $y + 6 = 2(y - 9 + 6) - 13$\n(b) $25$", None),
    (20, 330, "Short Questions", "Simplify each of the following expressions. (5 marks)\n(a) $\\frac{(-2b^2)^2}{24a^8 b^6}$\n(b) $\\frac{(-2b^2)^2}{24a^8 b^6} \\times \\left(\\frac{3}{a}\\right)^3$", "(a) $\\frac{1}{6a^8 b^2}$  (b) $\\frac{9}{2a^{11} b^2}$", None),
    (21, 330, "Short Questions", "Simplify each of the following expressions. (5 marks)\n(a) $(3x^2 - 5x + 1) - (7 - 2x^2)$\n(b) $(5k + 4k)(5k \\times 4k)$", "(a) $5x^2 - 5x - 6$  (b) $180k^3$", None),
    (22, 330, "Short Questions", "Simplify each of the following expressions. (5 marks)\n(a) $(-m + 4mn - 3) \\times 7m^2$\n(b) $2a(a + 2b) - 3b(4a - 5b)$", "(a) $-7m^3 + 28m^3 n - 21m^2$  (b) $2a^2 - 8ab + 15b^2$", None),
    (23, 331, "Short Questions", "Sketch the solid on the right on the piece of oblique grid paper and the piece of isometric grid paper provided. (6 marks)", "（作图题，答案页略）", ["st2_q23_solid.png", "st2_q23_grid.png"]),
    (24, 331, "Short Questions", "A right prism is placed horizontally as shown in the figure.\n(a) Suppose that the prism is cut horizontally. Determine whether it is possible to obtain the cross-section in each of the following shapes.\n(i) A rectangle of dimensions $9\\text{ cm}$ by $3\\text{ cm}$\n(ii) A right-angled triangle of base $3\\text{ cm}$ and height $4\\text{ cm}$\n(b) Find the volume of the prism. (6 marks)", "(a) (i) Yes (ii) No\n(b) $243\\text{ cm}^3$", "st2_q24.png"),
    (25, 331, "Short Questions", "In the figure, the volume of the right prism is $4590\\text{ cm}^3$. The perimeter and the area of the uniform cross-section of the prism are $120\\text{ cm}$ and $306\\text{ cm}^2$ respectively.\n(a) Find the height of the prism.\n(b) Find the total surface area of the prism. (5 marks)", "(a) $15\\text{ cm}$\n(b) $2412\\text{ cm}^2$", "st2_q25.png"),
    (26, 331, "Long Questions", "(a) Solve the equation $\\frac{2x - 3}{4} - \\frac{x - 4}{3} = 0.75$.\n(b) Using the result of (a), or otherwise, solve the equation $\\frac{2(100k - 7) - 3}{4} - \\frac{100k - 11}{3} = 0.75$. (7 marks)", "(a) $1$\n(b) $0.08$ (or $\\frac{2}{25}$)", None),
    (27, 331, "Long Questions", "It is given that the number of stickers owned by Patrick is $5$ less than two-thirds that owned by Susan, while the number of stickers owned by Ryan is twice that owned by Patrick. Suppose that the total number of stickers owned by Susan, Patrick and Ryan is $102$.\n(a) Find the number of stickers owned by Susan.\n(b) If Susan gives some stickers to Patrick, will the number of stickers owned by Susan become half of that owned by Patrick? Explain your answer. (7 marks)", "(a) $39$\n(b) Yes", None),
    (28, 332, "Long Questions", "Consider the polynomial $3x^3 y - 6x^n y^3 - x^2 y^4$, where $n$ is a positive integral constant.\n(a) Arrange the terms of the polynomial in descending powers of $y$.\n(b) It is given that the above polynomial is equal to the expansion of $x^2 y(3x^p - 6x^{n-2} y^2 - y^q)$, where $p$ and $q$ are positive integral constants. Find the values of $p$ and $q$.\n(c) Suppose that the degree of the polynomial is $7$.\n(i) Write down the value of $n$.\n(ii) Arrange the terms of the polynomial in ascending powers of $x$.\n(iii) Find the value of the polynomial when $x = -1$ and $y = 2$. (7 marks)", "(a) $-x^2 y^4 - 6x^n y^3 + 3x^3 y$\n(b) $p = 1, q = 3$\n(c) (i) $4$ (ii) $-x^2 y^4 + 3x^3 y - 6x^4 y^3$ (iii) $-70$", None),
    (29, 332, "Long Questions", "In the figure, the base of the right prism is a right-angled triangle. The total surface area of the prism is $520\\text{ cm}^2$.\n(a) Find the value of $x$.\n(b) It is given that the material used to make the prism weighs $3000\\text{ kg}$ for each $\\text{m}^3$. $400$ such prisms are produced in a factory. Find the total weight of these prisms. (7 marks)", "(a) $15$\n(b) $720\\text{ kg}$", "st2_q29.png"),
    (30, 332, "Long Questions", "In the figure, $4$ small squares are cut away from the $4$ corners of a rectangular cardboard to form a net of an open box. The dimensions of the base of the open box are $12\\text{ cm}$ by $10\\text{ cm}$.\n(a) Express the area of the net in terms of $x$.\n(b) Suppose that the area of the net is $252\\text{ cm}^2$.\n(i) Find the length and the width of the rectangular cardboard.\n(ii) Find the capacity of the open box in $\\text{cm}^3$.\n(iii) A student claims that if the side length of the $4$ squares being cut away from the given cardboard is $4\\text{ cm}$, the capacity of the open box would be larger than the capacity in (b)(ii). Do you agree? Explain your answer. (8 marks)", "(a) $(44x + 120)\\text{ cm}^2$\n(b) (i) Length $= 18\\text{ cm}$, width $= 16\\text{ cm}$ (ii) $360\\text{ cm}^3$ (iii) No", "st2_q30.png"),
    (31, 333, "Bonus Questions", "Consider $(p + q)(p^2 - pq + q^2)$ and $(p - q)(p^2 + pq + q^2)$.\n(a) (i) Expand $(p + q)(p^2 - pq + q^2)$.\n(ii) Expand $(p - q)(p^2 + pq + q^2)$.\n(iii) Hence, expand $(p + q)(p^2 - pq + q^2)(p - q)(p^2 + pq + q^2)$.\n(b) Consider $(p + q)(p - q)$ and $(p^2 + pq + q^2)(p^2 - pq + q^2)$.\n(i) Expand $(p + q)(p - q)$.\n(ii) Expand $(p^2 + pq + q^2)(p^2 - pq + q^2)$.\n(iii) When the expressions in (b)(i) and (b)(ii) are multiplied together, what is the result? (9 marks)", "(a) (i) $p^3 + q^3$ (ii) $p^3 - q^3$ (iii) $p^6 - q^6$\n(b) (i) $p^2 - q^2$ (ii) $p^4 + p^2 q^2 + q^4$ (iii) $p^6 - q^6$", None),
    (32, 333, "Bonus Questions", "A rectangular container is filled with water of depth $14\\text{ cm}$ as shown in Figure (a). When a prism of height over $20\\text{ cm}$ is placed into the container, the depth of water becomes $16\\text{ cm}$ as shown in Figure (b).\n(a) Let $A\\text{ cm}^2$ be the total area of the wet lateral faces of the container in Figure (a). Express the total area of the wet lateral faces of the container in Figure (b) in terms of $A$.\n(b) Let $S\\text{ cm}^2$ be the area of the water surface in Figure (a). Express the volume of the prism under water in Figure (b) in terms of $S$.\n(c) A student claims that by moving the prism upwards by $8\\text{ cm}$, the depth of water becomes $15\\text{ cm}$. Do you agree? Explain your answer. (9 marks)", "(a) $\\frac{8}{7}A\\text{ cm}^2$\n(b) $2S\\text{ cm}^3$\n(c) No", "st2_q32.png"),
]
for qn, pg, lv, st, an, fig in st2_open:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

cb.save("教图 创新数学 1A · Bonus (Stage Tests)", update_manifest=False)
