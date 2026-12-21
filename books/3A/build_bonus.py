import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3A", "bonus", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3A", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Stage Test 9 (p343 - p348)
    ("fig_st9_1.png", 343, [118, 190, 355, 405]),
    ("fig_st9_13.png", 344, [700, 288, 948, 424]),
    ("fig_st9_15.png", 344, [816, 710, 945, 845]),
    ("fig_st9_23.png", 346, [748, 212, 892, 345]),
    ("fig_st9_24.png", 346, [722, 366, 906, 502]),
    ("fig_st9_25.png", 346, [682, 505, 946, 616]),
    ("fig_st9_27.png", 347, [118, 95, 650, 174]),
    ("fig_st9_30.png", 348, [685, 76, 942, 232]),
    ("fig_st9_32.png", 348, [702, 600, 942, 712]),
    # Stage Test 10 (p349 - p354)
    ("fig_st10_1.png", 349, [265, 206, 480, 298]),
    ("fig_st10_2.png", 349, [290, 365, 488, 452]),
    ("fig_st10_3.png", 349, [282, 500, 486, 618]),
    ("fig_st10_4.png", 349, [318, 682, 486, 782]),
    ("fig_st10_5.png", 349, [746, 208, 922, 304]),
    ("fig_st10_6.png", 349, [606, 385, 826, 460]),
    ("fig_st10_7.png", 349, [746, 678, 920, 784]),
    ("fig_st10_8.png", 350, [334, 146, 506, 270]),
    ("fig_st10_11.png", 350, [694, 147, 942, 308]),
    ("fig_st10_12.png", 350, [572, 368, 936, 412]),
    ("fig_st10_13.png", 350, [744, 692, 944, 845]),
    ("fig_st10_16.png", 351, [724, 344, 868, 442]),
    ("fig_st10_17.png", 351, [716, 456, 876, 578]),
    ("fig_st10_18.png", 351, [700, 590, 902, 674]),
    ("fig_st10_19.png", 351, [704, 698, 892, 826]),
    ("fig_st10_20.png", 352, [730, 72, 912, 190]),
    ("fig_st10_26.png", 353, [692, 108, 906, 232]),
    ("fig_st10_27.png", 353, [714, 260, 884, 396]),
    ("fig_st10_28.png", 353, [114, 480, 586, 538]),
    ("fig_st10_31.png", 354, [698, 376, 944, 488]),
    ("fig_st10_32.png", 354, [136, 608, 654, 696]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_bonus"))

cb = ChapterBuilder(
    7,
    "07 Bonus Resources",
    "bonus",
    book_prefix="3A",
    book_name="教图 创新数学【教材 英文版】 3A",
    source_pdf=PDF_PATH,
)

# ==================== 07.01 Stage Test 9 (1 - 32) ====================
N = "07.01 Stage Test 9"
K = "stage_test_9"

cb.add(K, N, 1, 343, "Stage Test 9 Q1", "single_choice",
       "Which of the following diagrams represents the solution of the inequality $-(x + 1) \\ge -8$?",
       "A",
       options=["Diagram A", "Diagram B", "Diagram C", "Diagram D"],
       correct=1,
       figure="fig_st9_1.png",
       answer_page=355)
cb.add(K, N, 2, 343, "Stage Test 9 Q2", "single_choice",
       "If $a$ and $b$ are integers such that $ab < 0$, which of the following must be true?",
       "D",
       options=["$a + b > 0$", "$a - b < 0$", "$(a + b)^2 > 0$", "$a^2 + b^2 > 0$"],
       correct=4,
       answer_page=355)
cb.add(K, N, 3, 343, "Stage Test 9 Q3", "single_choice",
       "If $x > y$ and $a < 0$, which of the following must be true?\nI. $x + a > y + a$\nII. $x - y > y - x$\nIII. $\\frac{x^3}{a} > \\frac{y^3}{a}$",
       "A",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=1,
       answer_page=355)
cb.add(K, N, 4, 343, "Stage Test 9 Q4", "single_choice",
       "How many positive integers satisfy the inequality $3 - \\frac{2x - 1}{4} \\ge \\frac{x - 7}{-3}$?",
       "B",
       options=["$0$", "$5$", "$6$", "$7$"],
       correct=2,
       answer_page=355)
cb.add(K, N, 5, 343, "Stage Test 9 Q5", "single_choice",
       "The sum of three consecutive multiples of $4$ is less than $218$. Let $4y$ be the largest number. Which of the following inequalities can be used to find the range of values of $y$?",
       "D",
       options=["$4y + (4y + 4) + (4y + 8) < 218$", "$4y + (4y + 1) + (4y + 2) < 218$", "$(4y - 2) + (4y - 1) + 4y < 218$", "$(4y - 8) + (4y - 4) + 4y < 218$"],
       correct=4,
       answer_page=355)
cb.add(K, N, 6, 343, "Stage Test 9 Q6", "single_choice",
       "If the value of a mobile phone decreases by $24\\%$ each year, find the percentage decrease in the value of the mobile phone over $3$ years. (Give the answer correct to 2 significant figures.)",
       "C",
       options=["$28\\%$", "$44\\%$", "$56\\%$", "$72\\%$"],
       correct=3,
       answer_page=355)
cb.add(K, N, 7, 343, "Stage Test 9 Q7", "single_choice",
       "If the height of a right circular cylinder increases by $25\\%$ and its curved surface area remains unchanged, then the volume of the cylinder",
       "D",
       options=["increases by $25\\%$.", "decreases by $25\\%$.", "increases by $20\\%$.", "decreases by $20\\%$."],
       correct=4,
       answer_page=355)
cb.add(K, N, 8, 343, "Stage Test 9 Q8", "single_choice",
       "The compound interest on a sum of money at an interest rate of $5\\%$ p.a. for $3$ years compounded quarterly is $4$ times the simple interest on the same principal at an interest rate of $r\\%$ p.a. for $3$ years. Find the value of $r$, correct to 3 significant figures.",
       "B",
       options=["$1.31$", "$1.34$", "$2.83$", "$5.36$"],
       correct=2,
       answer_page=355)
cb.add(K, N, 9, 344, "Stage Test 9 Q9", "single_choice",
       "Nancy borrows some money from a bank at an interest rate of $12\\%$ p.a., compounded monthly. If she expects that the interest after one year is at most $\\$1670$, find the maximum amount of money that Nancy can borrow, correct to the nearest dollar. (Assume that the loan and interest will be repaid after one year only.)",
       "A",
       options=["$\\$13\\,167$", "$\\$13\\,168$", "$\\$13\\,511$", "$\\$13\\,917$"],
       correct=1,
       answer_page=355)
cb.add(K, N, 10, 344, "Stage Test 9 Q10", "single_choice",
       "Last year, the annual income of Mr. Cheng was $\\$480\\,000$ and his total allowance was $\\$384\\,000$. If the annual income decreases by $5\\%$ this year and the total allowance remains unchanged, find the percentage decrease in his salaries tax payable charged at progressive rates over these $2$ years, correct to the nearest $1\\%$.\nThe progressive rates refer to the following table.\nOn the first $\\$50\\,000$: Rate $2\\%$, Tax $\\$1000$\nOn the next $\\$50\\,000$: Rate $6\\%$, Tax $\\$3000$\nOn the next $\\$50\\,000$: Rate $10\\%$, Tax $\\$5000$\nOn the next $\\$50\\,000$: Rate $14\\%$, Tax $\\$7000$\nRemainder: Rate $17\\%$",
       "B",
       options=["$5\\%$", "$38\\%$", "$52\\%$", "$62\\%$"],
       correct=2,
       answer_page=355)
cb.add(K, N, 11, 344, "Stage Test 9 Q11", "single_choice",
       "The sum of the surface areas of two spheres is $180\\pi\\text{ cm}^2$. If the radius of the larger sphere is equal to the diameter of the smaller sphere, then the volume of the smaller sphere is",
       "B",
       options=["$20\\pi\\text{ cm}^3$.", "$36\\pi\\text{ cm}^3$.", "$108\\pi\\text{ cm}^3$.", "$288\\pi\\text{ cm}^3$."],
       correct=2,
       answer_page=355)
cb.add(K, N, 12, 344, "Stage Test 9 Q12", "single_choice",
       "Find the total surface area of a hemisphere of diameter $8\\text{ cm}$.",
       "B",
       options=["$32\\pi\\text{ cm}^2$", "$48\\pi\\text{ cm}^2$", "$64\\pi\\text{ cm}^2$", "$192\\pi\\text{ cm}^2$"],
       correct=2,
       answer_page=355)
cb.add(K, N, 13, 344, "Stage Test 9 Q13", "single_choice",
       "In the figure, a right circular cylindrical vessel contains some water. A right circular cone of the same base radius is put into the vessel. If the water level rises to $24\\text{ cm}$ which is the same as the height of the circular cone, find the original water level.",
       "C",
       options=["$8\\text{ cm}$", "$12\\text{ cm}$", "$16\\text{ cm}$", "$20\\text{ cm}$"],
       correct=3,
       figure="fig_st9_13.png",
       answer_page=355)
cb.add(K, N, 14, 344, "Stage Test 9 Q14", "single_choice",
       "The height a right pyramid is $21\\text{ cm}$ and the perimeter of its square base is $112\\text{ cm}$. A frustum is made by cutting off the upper part of the pyramid. The height of the frustum is $12\\text{ cm}$. The volume of the frustum is",
       "C",
       options=["$2352\\text{ cm}^3$.", "$3136\\text{ cm}^3$.", "$5056\\text{ cm}^3$.", "$5488\\text{ cm}^3$."],
       correct=3,
       answer_page=355)
cb.add(K, N, 15, 344, "Stage Test 9 Q15", "single_choice",
       "The figure shows an inverted right circular conical vessel. Initially, the vessel contains some water. Then, Keith pours more water into the vessel so that the volume of water increases by $72.8\\%$. Find the percentage increase in the wet surface area of the vessel.",
       "C",
       options=["$20\\%$", "$36.4\\%$", "$44\\%$", "$72.8\\%$"],
       correct=3,
       figure="fig_st9_15.png",
       answer_page=355)
cb.add(K, N, 16, 345, "Stage Test 9 Q16", "short_answer",
       "Suppose that $3(2x + y) + 9y = 6$. If $y \\ge -6$, find the range of values of $x$. (5 marks)",
       "$x \\le 13$",
       answer_page=355)
cb.add(K, N, 17, 345, "Stage Test 9 Q17", "short_answer",
       "(a) Solve the inequality $\\frac{2}{5}(y - 14) - \\frac{5}{6}(2y + 8) \\ge -11$.\n(b) Hence, find the least integer satisfying the inequality $\\frac{2}{5}\\left[\\left(6 - \\frac{x}{15}\\right) - 14\\right] - \\frac{5}{6}\\left[2\\left(6 - \\frac{x}{15}\\right) + 8\\right] \\ge -11$. (5 marks)",
       "(a) $y \\le -1$\n(b) $105$",
       answer_page=355)
cb.add(K, N, 18, 345, "Stage Test 9 Q18", "short_answer",
       "Juice $P$ is made by mixing apple juice and lemon juice in the ratio $3 : 2$ by volume. Juice $Q$ is made by mixing apple juice and lemon juice in the ratio $1 : 2$ by volume. Sam wants to make a new juice $R$ by mixing juice $P$ and juice $Q$. It is given that he makes $15\\text{ L}$ of juice $R$. Let $p\\text{ L}$ be the volume of juice $P$ used to make juice $R$.\n(a) Express the volume of apple juice in juice $R$ in terms of $p$.\n(b) If the percentage of apple juice in juice $R$ is at most $48\\%$, find the maximum possible volume of juice $P$ used. (6 marks)",
       "(a) $\\left(5 + \\frac{4p}{15}\\right)\\text{ L}$\n(b) $8.25\\text{ L}$",
       answer_page=355)
cb.add(K, N, 19, 345, "Stage Test 9 Q19", "short_answer",
       "The number of cars in a city was $12\\,500$ at the beginning of 2011 and its growth rate was $y\\%$ for every quarter. At the beginning of 2012, there were $25\\,920$ cars in the city.\n(a) Find the value of $y$.\n(b) Starting from the beginning of 2014, the number of cars in the city decreases by $8\\%$ each quarter. Find the number of cars in the city at the beginning of 2016, correct to the nearest integer. (5 marks)",
       "(a) $20$\n(b) $57\\,199$",
       answer_page=355)
cb.add(K, N, 20, 345, "Stage Test 9 Q20", "short_answer",
       "The production cost of a T-shirt is $\\$120$. It is given that the production cost of a T-shirt consists of $3$ parts, which are $12.5\\%$ in materials, $22.5\\%$ in wages and $65\\%$ in design. Now the costs of materials and wages both increase by $20\\%$ while the cost of design remains unchanged.\n(a) Find the new production cost of a T-shirt.\n(b) The manufacturer wants to reduce the cost of design such that the production cost of a T-shirt remains $\\$120$. Find the percentage change in the cost of design, correct to 3 significant figures. (5 marks)",
       "(a) $\\$128.4$\n(b) $-10.8\\%$",
       answer_page=355)
cb.add(K, N, 21, 345, "Stage Test 9 Q21", "short_answer",
       "Betty is going to deposit a sum of money in bank $X$ or bank $Y$ for $5$ years. Bank $X$ offers interest at $3.6\\%$ p.a. compounded half-yearly and bank $Y$ offers interest at $2.4\\%$ p.a. compounded monthly. Which bank should Betty choose in order to receive more interest? Explain your answer. (5 marks)",
       "Bank $X$",
       answer_page=355)
cb.add(K, N, 22, 346, "Stage Test 9 Q22", "short_answer",
       "Peter deposits a sum of money in a bank for some years. When the simple interest rate increases from $3\\%$ p.a. to $6\\%$ p.a., the amount received increases from $\\$A$ to $\\$1.5A$.\n(a) Find the deposit time.\n(b) Find, in terms of $A$, the amount received when the simple interest rate increases to $9\\%$ p.a. and the deposit time is the same as (a). (5 marks)",
       "(a) $33\\frac{1}{3}$ years ($33$ years and $4$ months)\n(b) $\\$2A$",
       answer_page=355)
cb.add(K, N, 23, 346, "Stage Test 9 Q23", "short_answer",
       "In the figure, the solid consists of a right circular cone and a hemisphere with a common base. The ratio of the base radius to the height of the right circular cone is $3 : 4$. It is given that the total surface area of the solid is $1188\\pi\\text{ cm}^2$.\n(a) Find the height of the right circular cone.\n(b) Find the volume of the solid in terms of $\\pi$. (5 marks)",
       "(a) $24\\text{ cm}$\n(b) $6480\\pi\\text{ cm}^3$",
       figure="fig_st9_23.png",
       answer_page=355)
cb.add(K, N, 24, 346, "Stage Test 9 Q24", "short_answer",
       "In the figure, the regular tetrahedron $VABC$ is cut from the regular tetrahedron $VDEF$ to form a frustum $ABCDEF$. The ratio of the volume of $VABC$ to the volume of $ABCDEF$ is $64 : 61$.\n(a) Find $VA : AE$.\n(b) If the total surface area of $VABC$ is $144\\text{ cm}^2$, find the total surface area of $ABCDEF$. (6 marks)",
       "(a) $4 : 1$\n(b) $153\\text{ cm}^2$",
       figure="fig_st9_24.png",
       answer_page=355)
cb.add(K, N, 25, 346, "Stage Test 9 Q25", "short_answer",
       "In the figure, $OAB$ is a piece of paper in the shape of a sector of a circle. It is folded to form the curved surface of right circular cone $X$.\n(a) Find the height of $X$.\n(b) The angle and the radius of the sector both decrease by $50\\%$. It is folded to form the curved surface of right circular cone $Y$. Are $X$ and $Y$ similar? Explain your answer. (6 marks)",
       "(a) $9\\text{ cm}$\n(b) No",
       figure="fig_st9_25.png",
       answer_page=355)
cb.add(K, N, 26, 346, "Stage Test 9 Q26", "short_answer",
       "(a) Solve $7y + \\frac{9}{2}\\left(\\frac{2y}{3} - 6\\right) \\le 400$ and represent the solutions graphically.\n(b) Miss Chan is going to buy some rulers and erasers. The number of the erasers that she buys is less than $\\frac{2}{3}$ of that of the rulers by $6$.\n(i) Suppose that Miss Chan buys at most $30$ rulers. Find the greatest possible number of erasers that she buys.\n(ii) Suppose that the price of a ruler is $\\$7$ and the price of a dozen erasers is $\\$54$. If Miss Chan has $\\$400$, find the greatest number of erasers that she can buy. (8 marks)",
       "(a) $y \\le 42.7$\n(b) (i) $14$  (ii) $22$",
       answer_page=355)
cb.add(K, N, 27, 347, "Stage Test 9 Q27", "short_answer",
       "The shipping fees of two courier companies are shown below.\n(a) Billy chooses company $A$ to deliver a package of weight $x\\text{ kg}$. Suppose that $x$ is an integer. If the shipping fee is at least $\\$580$, find the least possible value of $x$.\n(b) John chooses company $B$ to deliver a package of weight more than $25\\text{ kg}$. If the package is delivered by company $A$, the shipping fee will be at most $1.5$ times that by company $B$.\n(i) Find the maximum possible weight of John's package.\n(ii) Will the shipping fee exceed $\\$450$? Explain your answer. (8 marks)",
       "(a) $47$\n(b) (i) $52\\text{ kg}$  (ii) No",
       figure="fig_st9_27.png",
       answer_page=355)
cb.add(K, N, 28, 347, "Stage Test 9 Q28", "short_answer",
       "At the beginning of 2016, Kenny deposited a sum of money in a bank at an interest rate of $3\\%$ p.a., compounded quarterly. The interest for the 3rd quarter of 2016 was $\\$4872.27$.\n(a) Find the sum of money that Kenny deposited.\n(b) Find the interest for 2017.\n(c) At the beginning of 2018 and 2019, the interest rates increased to $3.3\\%$ p.a. and $3.6\\%$ p.a. respectively. Find the interest received from the beginning of 2016 to the beginning of 2020. (Give the answers correct to the nearest dollar if necessary.) (8 marks)",
       "(a) $\\$640\\,000$\n(b) $\\$20\\,006$\n(c) $\\$87\\,743$",
       answer_page=355)
cb.add(K, N, 29, 347, "Stage Test 9 Q29", "short_answer",
       "A solid metal right prism of base area $21\\text{ cm}^2$ and height $9\\text{ cm}$ is melted and recast into two similar solid right pyramids. The bases of the two pyramids are squares. The ratio of the base area of the smaller pyramid to the base area of the larger pyramid is $16 : 25$.\n(a) Find the volume of the smaller pyramid.\n(b) If the height of the smaller pyramid is $3\\text{ cm}$, find the total surface area of the larger pyramid. (7 marks)",
       "(a) $64\\text{ cm}^3$\n(b) $225\\text{ cm}^2$",
       answer_page=355)
cb.add(K, N, 30, 348, "Stage Test 9 Q30", "short_answer",
       "Figure (a) shows a solid plastic right circular cone of base radius $12\\text{ cm}$ and height $30\\text{ cm}$.\n(a) Find the volume of the right circular cone in terms of $\\pi$.\n(b) Wendy is going to make a bowl for her dog. The bowl is made by removing a hemisphere from the frustum of the right circular cone in Figure (a). The radius of the hemisphere is the same as the upper base radius of the frustum as shown in Figure (b). It is given that the volume of the hemisphere is $\\frac{32}{95}$ of the volume of the frustum.\n(i) Find the radius of the hemisphere removed.\n(ii) Find the volume of the bowl in terms of $\\pi$. (8 marks)",
       "(a) $1440\\pi\\text{ cm}^3$\n(b) (i) $8\\text{ cm}$  (ii) $672\\pi\\text{ cm}^3$",
       figure="fig_st9_30.png",
       answer_page=355)
cb.add(K, N, 31, 348, "Stage Test 9 Q31", "short_answer",
       "A right circular cylindrical container of base radius $8\\text{ cm}$ and height $16\\text{ cm}$ is held vertically. The container is filled with water and the depth of water is $13.5\\text{ cm}$. A metal sphere of radius $6\\text{ cm}$ is put into the container and the sphere is totally immersed in the water.\n(a) Find the volume of the overflowing water in terms of $\\pi$.\n(b) The overflowing water is collected by an inverted right circular conical cup of base radius $6\\text{ cm}$ and height $36\\text{ cm}$. The cup is held vertically.\n(i) Find the depth of water in the cup.\n(ii) Someone claims that the wet surface area of the cup is at most $300\\text{ cm}^2$. Do you agree? Explain your answer. (9 marks)",
       "(a) $128\\pi\\text{ cm}^3$\n(b) (i) $24\\text{ cm}$  (ii) No",
       answer_page=355)
cb.add(K, N, 32, 348, "Stage Test 9 Q32", "short_answer",
       "In the current financial year of a city, the progressive rates of salaries tax refer to the table. The standard rate for the current financial year is $15\\%$.\n(a) Suppose that in the current financial year of the city, the total allowance of a citizen is $\\$132\\,000$. Let $\\$y$ be the annual income of the citizen.\n(i) If the net chargeable income of the citizen is more than $\\$150\\,000$, but the citizen does not have to pay salaries tax charged at standard rate, express the salaries tax payable of the citizen in terms of $y$.\n(ii) Find the least annual income of the citizen so that the citizen has to pay salaries tax charged at standard rate.\n(b) Andy is a citizen in the city. In the current financial year, the annual income and the total allowance of Andy are $\\$1\\,800\\,000$ and $\\$132\\,000$ respectively. In order to pay salaries tax, Andy begins to invest money $12$ months before the due day of paying salaries tax. A sum of money is invested in a foundation at an interest rate of $7.8\\%$ p.a., compounded quarterly. If the amount to be received is enough to pay the salaries tax on the due day, find the least possible principal, correct to the nearest dollar. (9 marks)",
       "(a) (i) $\\$(0.17y - 35\\,940)$  (ii) $\\$1\\,797\\,000$\n(b) $\\$249\\,928$",
       figure="fig_st9_32.png",
       answer_page=355)

# ==================== 07.02 Stage Test 10 (1 - 32) ====================
N = "07.02 Stage Test 10"
K = "stage_test_10"

cb.add(K, N, 1, 349, "Stage Test 10 Q1", "single_choice",
       "In the figure, $ABCD$ is a parallelogram and $CDE$ is a straight line. If $\\angle ABC = 3x + 72^\\circ$ and $\\angle ADE = 4x - 18^\\circ$, then $x =$",
       "B",
       options=["$5^\\circ$.", "$18^\\circ$.", "$43^\\circ$.", "$90^\\circ$."],
       correct=2,
       figure="fig_st10_1.png",
       answer_page=355)
cb.add(K, N, 2, 349, "Stage Test 10 Q2", "single_choice",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $AB$ such that $AE = DE$. If $\\angle BAE = 56^\\circ$, then $\\angle BCD =$",
       "B",
       options=["$112^\\circ$.", "$118^\\circ$.", "$120^\\circ$.", "$124^\\circ$."],
       correct=2,
       figure="fig_st10_2.png",
       answer_page=355)
cb.add(K, N, 3, 349, "Stage Test 10 Q3", "single_choice",
       "In the figure, $ABCD$ is a rhombus. If $AD \\perp AE$, $AE = EC$ and $\\angle ABC = 68^\\circ$, then $\\angle AEC =$",
       "A",
       options=["$112^\\circ$.", "$124^\\circ$.", "$136^\\circ$.", "$158^\\circ$."],
       correct=1,
       figure="fig_st10_3.png",
       answer_page=355)
cb.add(K, N, 4, 349, "Stage Test 10 Q4", "single_choice",
       "In the figure, $ABCD$ is a square and $CFE$ is a straight line. If $CD = DE$ and $\\angle ADE = 28^\\circ$, then $\\angle AEC =$",
       "A",
       options=["$45^\\circ$.", "$48^\\circ$.", "$59^\\circ$.", "$60^\\circ$."],
       correct=1,
       figure="fig_st10_4.png",
       answer_page=355)
cb.add(K, N, 5, 349, "Stage Test 10 Q5", "single_choice",
       "In the figure, $ABCD$ is a rectangle. $E$ and $F$ are points lying on $CD$ and $BD$ respectively such that $AD = DF = DE$. If $\\angle AFB = 119^\\circ$, find $\\angle DFE$.",
       "D",
       options=["$32^\\circ$", "$58^\\circ$", "$61^\\circ$", "$74^\\circ$"],
       correct=4,
       figure="fig_st10_5.png",
       answer_page=355)
cb.add(K, N, 6, 349, "Stage Test 10 Q6", "single_choice",
       "In the figure, $ABCD$ is a parallelogram and $CDE$ is a straight line. If $AD = DE$ and $D$ is the mid-point of $CE$, which of the following must be true?\nI. $ABCD$ is a rhombus.\nII. $AC$ bisects $\\angle BAD$.\nIII. $\\angle CAE = 90^\\circ$",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4,
       figure="fig_st10_6.png",
       answer_page=355)
cb.add(K, N, 7, 349, "Stage Test 10 Q7", "single_choice",
       "In the figure, $ABCD$ is a parallelogram and $BEFG$ is a rectangle, where $DF : FG : GC = 1 : 2 : 1$. $AC$ cuts $EF$ and $BG$ at $X$ and $Y$ respectively. If the area of $\\triangle BCY$ is $48\\text{ cm}^2$, then the area of the quadrilateral $ADFX$ is",
       "C",
       options=["$96\\text{ cm}^2$.", "$108\\text{ cm}^2$.", "$132\\text{ cm}^2$.", "$192\\text{ cm}^2$."],
       correct=3,
       figure="fig_st10_7.png",
       answer_page=355)
cb.add(K, N, 8, 350, "Stage Test 10 Q8", "single_choice",
       "In the figure, $ABCD$ is a quadrilateral. If $E$, $F$, $G$ and $H$ are mid-points of $AB$, $BC$, $CD$ and $AD$ respectively, find the ratio of the area of $EFGH$ to the area of $ABCD$.",
       "A",
       options=["$1 : 2$", "$1 : 3$", "$1 : 4$", "$1 : 8$"],
       correct=1,
       figure="fig_st10_8.png",
       answer_page=355)
cb.add(K, N, 9, 350, "Stage Test 10 Q9", "single_choice",
       "Tony draws a card randomly from a pack of $52$ playing cards. Find the probability that a multiple of $4$ is drawn.",
       "B",
       options=["$\\frac{1}{13}$", "$\\frac{2}{13}$", "$\\frac{1}{4}$", "$\\frac{1}{26}$"],
       correct=2,
       answer_page=355)
cb.add(K, N, 10, 350, "Stage Test 10 Q10", "single_choice",
       "In a school, $25\\%$ of the students live in the New Territories, $65\\%$ of the students live in Kowloon, the rest of the students live on Hong Kong Island. If a student is randomly selected from the school, find the probability that the selected student does not live on Hong Kong Island.",
       "D",
       options=["$\\frac{1}{10}$", "$\\frac{7}{20}$", "$\\frac{3}{4}$", "$\\frac{9}{10}$"],
       correct=4,
       answer_page=355)
cb.add(K, N, 11, 350, "Stage Test 10 Q11", "single_choice",
       "The pie chart shows the distribution of the numbers of children in some families. If a family is randomly selected, find the probability that the selected family has at most $2$ children.",
       "D",
       options=["$\\frac{9}{40}$", "$\\frac{13}{20}$", "$\\frac{27}{40}$", "$\\frac{9}{10}$"],
       correct=4,
       figure="fig_st10_11.png",
       answer_page=355)
cb.add(K, N, 12, 350, "Stage Test 10 Q12", "single_choice",
       "The following table shows the favourite brands of coffee of a group of $50$ people. If a person is randomly selected from the group, find the probability that his/her favourite brand of coffee is brand $B$ or $E$.",
       "C",
       options=["$\\frac{6}{25}$", "$\\frac{7}{25}$", "$\\frac{19}{50}$", "$\\frac{29}{50}$"],
       correct=3,
       figure="fig_st10_12.png",
       answer_page=355)
cb.add(K, N, 13, 350, "Stage Test 10 Q13", "single_choice",
       "Amy, Ben, Cathy and David sit randomly around a square table. The figure below shows where Ben sits. Find the probability that Amy does not sit next to Ben.",
       "B",
       options=["$\\frac{1}{4}$", "$\\frac{1}{3}$", "$\\frac{1}{2}$", "$\\frac{2}{3}$"],
       correct=2,
       figure="fig_st10_13.png",
       answer_page=355)
cb.add(K, N, 14, 351, "Stage Test 10 Q14", "single_choice",
       "$17\\bullet\\blacklozenge$ is a 4-digit number, where $\\bullet$ and $\\blacklozenge$ are integers from $0$ to $9$ inclusive. Find the probability that the 4-digit number is divisible by $6$.",
       "C",
       options=["$\\frac{13}{100}$", "$\\frac{3}{20}$", "$\\frac{4}{25}$", "$\\frac{1}{6}$"],
       correct=3,
       answer_page=355)
cb.add(K, N, 15, 351, "Stage Test 10 Q15", "single_choice",
       "A bag contains some red balls, white balls and blue balls. The numbers of red balls, white balls and blue balls are in the ratio $1 : 2 : 5$. In a lucky draw, a ball is randomly drawn from the bag. If a red ball is drawn, $16$ tokens will be gained. Otherwise, $8$ tokens will be gained. Find the expected number of tokens gained in the lucky draw.",
       "C",
       options=["$2$", "$3$", "$9$", "$16$"],
       correct=3,
       answer_page=355)
cb.add(K, N, 16, 351, "Stage Test 10 Q16", "short_answer",
       "In the figure, $ABCD$ and $CDEF$ are parallelograms. $AD$ and $EF$ intersect at $G$. $\\angle ABC = 91^\\circ$, $\\angle DEF = 59^\\circ$, $AB = 15\\text{ cm}$ and $GF = 6\\text{ cm}$.\n(a) Find $EG$.\n(b) Find $\\angle BCF$. (5 marks)",
       "(a) $9\\text{ cm}$\n(b) $30^\\circ$",
       figure="fig_st10_16.png",
       answer_page=355)
cb.add(K, N, 17, 351, "Stage Test 10 Q17", "short_answer",
       "In the figure, $ABCD$ is a square and $\\triangle AEF$ is an isosceles triangle with $AE = FE$. $AF$ cuts $CD$ at $H$. $EF$ cuts $AC$ and $CD$ at $G$ and $I$ respectively. $\\angle AEF = 78^\\circ$ and $\\angle AHD = 64^\\circ$.\n(a) Find $\\angle GAH$.\n(b) Is $\\triangle AEG$ an isosceles triangle? Explain your answer. (6 marks)",
       "(a) $19^\\circ$\n(b) No",
       figure="fig_st10_17.png",
       answer_page=355)
cb.add(K, N, 18, 351, "Stage Test 10 Q18", "short_answer",
       "In the figure, $ABCD$ is a trapezium, where $AD // BC$ and $BC = 2AD$. The area of $\\triangle ABD$ is $12\\text{ cm}^2$ and $BD \\perp DC$.\n(a) Find the area of $\\triangle BDC$.\n(b) Find $BC$. (5 marks)",
       "(a) $24\\text{ cm}^2$\n(b) $10\\text{ cm}$",
       figure="fig_st10_18.png",
       answer_page=355)
cb.add(K, N, 19, 351, "Stage Test 10 Q19", "short_answer",
       "In the figure, $ABCD$ is a trapezium with $AD // BC$ and $AHFG$ is a rectangle. $AF$ and $GH$ intersect at $P$. $D$ is the mid-point of $CE$. $AHE$, $BPE$, $BGF$ and $APFD$ are straight lines. Prove that $ABFE$ is a parallelogram. (3 marks)",
       "Proof",
       figure="fig_st10_19.png",
       answer_page=355)
cb.add(K, N, 20, 352, "Stage Test 10 Q20", "short_answer",
       "In the figure, $E$ and $F$ are points lying on $AB$ and $CD$ respectively such that $AC // EF // BD$. $BD$ is produced to $G$. $EG$ cuts $DF$ at $H$. $AE = BE$ and $EH = GH$.\n(a) Prove that $\\triangle EFH \\cong \\triangle GDH$.\n(b) Find $DH : DC$. (6 marks)",
       "(a) Proof\n(b) $1 : 4$",
       figure="fig_st10_20.png",
       answer_page=355)
cb.add(K, N, 21, 352, "Stage Test 10 Q21", "short_answer",
       "Alan has $3$ $\\$1$ coins, $5$ $\\$2$ coins, $6$ $\\$5$ coins and $2$ $\\$10$ coins in his pocket. If a coin is randomly drawn from his pocket, find the probability of each of the following events.\n(a) The value of the coin drawn is less than $\\$2$.\n(b) The coin drawn is enough for Alan to buy a carton of milk of price $\\$4.5$. (5 marks)",
       "(a) $\\frac{3}{16}$\n(b) $\\frac{1}{2}$",
       answer_page=355)
cb.add(K, N, 22, 352, "Stage Test 10 Q22", "short_answer",
       "In the summer holiday, a youth centre holds a basketball course and a football course. The numbers of the members joining the basketball course and the football course are $364$ and $436$ respectively. It is given that the total number of the members in the youth centre is $640$ and each member joins at least one of the courses. If a member is randomly selected, find the probability of each of the following events.\n(a) The member selected joins both of the two courses.\n(b) The member selected joins the football course only. (5 marks)",
       "(a) $\\frac{1}{4}$\n(b) $\\frac{69}{160}$",
       answer_page=355)
cb.add(K, N, 23, 352, "Stage Test 10 Q23", "short_answer",
       "Two fair dice are thrown. Find the probability of each of the following events.\n(a) The sum of the two numbers thrown is not a prime number.\n(b) The product of the two numbers thrown is an even number. (6 marks)",
       "(a) $\\frac{7}{12}$\n(b) $\\frac{3}{4}$",
       answer_page=355)
cb.add(K, N, 24, 352, "Stage Test 10 Q24", "short_answer",
       "The password of a lock consists of $3$ digits. Suppose that all of the digits are $1$, $2$ or $3$. The password is set at random. Find the probability of each of the following events.\n(a) The password is an odd number.\n(b) Exactly two digits of the password are the same. (6 marks)",
       "(a) $\\frac{2}{3}$\n(b) $\\frac{2}{3}$",
       answer_page=355)
cb.add(K, N, 25, 352, "Stage Test 10 Q25", "short_answer",
       "In a cake shop, there are $25$ mango cakes and cheese cakes in total. The prices of a mango cake and a cheese cake are $\\$125$ and $\\$110$ respectively. If Julia randomly buys a cake from the cake shop, the expected price of the cake is $\\$114.8$.\n(a) Find the number of mango cakes and the number of cheese cakes.\n(b) If Julia randomly buys a cake from the cake shop, find the probability that she buys a mango cake. (5 marks)",
       "(a) Mango cakes: $8$, cheese cakes: $17$\n(b) $\\frac{8}{25}$",
       answer_page=355)
cb.add(K, N, 26, 353, "Stage Test 10 Q26", "short_answer",
       "In the figure, $ABCD$ is a rhombus. $F$ is the mid-point of $BC$. $E$ is a point lying on $FD$ such that $\\angle EAD = \\angle CDF$ and $DE : EF = 1 : 3$.\n(a) Prove that $\\triangle ADE \\sim \\triangle DFC$.\n(b) (i) Find the ratio of the area of $\\triangle ADE$ to the area of $\\triangle AEF$.\n(ii) Find the ratio of the area of $\\triangle ADE$ to the area of $\\triangle DFC$.\n(c) Find $DE : FC$. (Leave your answer in surd form.) (7 marks)",
       "(a) Proof\n(b) (i) $1 : 3$  (ii) $1 : 2$\n(c) $1 : \\sqrt{2}$",
       figure="fig_st10_26.png",
       answer_page=355)
cb.add(K, N, 27, 353, "Stage Test 10 Q27", "short_answer",
       "In the figure, $ABCD$ is a square. $AC$ and $BD$ intersect at $E$. $F$ is a point lying on $BD$ such that $FB = BC$. $M$ is the mid-point of $CE$. Suppose that $CE = 1$.\n(a) Find $\\angle FCE$.\n(b) (i) Prove that $FE : EC = (\\sqrt{2} - 1) : 1$.\n(ii) Hence, prove that $\\tan 22.5^\\circ = \\sqrt{2} - 1$.\n(c) Someone claims that $\\triangle FEC \\sim \\triangle MEB$. Do you agree? Explain your answer. (8 marks)",
       "(a) $22.5^\\circ$\n(b) Proof\n(c) No",
       figure="fig_st10_27.png",
       answer_page=355)
cb.add(K, N, 28, 353, "Stage Test 10 Q28", "short_answer",
       "The following table shows the grades of a group of $40$ S.3 students in an exam. If a student is randomly selected from the group, the probability that the student selected gets 'D' or below is $\\frac{9}{40}$.\n(a) Find the values of $x$ and $y$.\n(b) If a student is randomly selected from the group, find the probability that the student selected gets at least 'B' in the exam.\n(c) If there are $160$ S.3 students in the school, estimate the number of S.3 students that get 'D' in the exam. (9 marks)",
       "(a) $x = 3, y = 2$\n(b) $\\frac{2}{5}$\n(c) $24$",
       figure="fig_st10_28.png",
       answer_page=355)
cb.add(K, N, 29, 353, "Stage Test 10 Q29", "short_answer",
       "The chairman and the secretary of the student union are randomly selected from $2$ girls (Ada and Betty) and $2$ boys (Carson and David). A student can only take up at most one post. Denote Ada, Betty, Carson and David by A, B, C and D respectively.\n(a) List all possible outcomes in a table.\n(b) Find the probability of each of the following events.\n(i) Carson is selected to be the chairman.\n(ii) Ada does not take up any posts.\n(iii) At most $1$ girl takes up the posts. (8 marks)",
       "(a) Table (Chairman, Secretary): AB, AC, AD, BA, BC, BD, CA, CB, CD, DA, DB, DC\n(b) (i) $\\frac{1}{4}$  (ii) $\\frac{1}{2}$  (iii) $\\frac{5}{6}$",
       answer_page=355)
cb.add(K, N, 30, 354, "Stage Test 10 Q30", "short_answer",
       "A box contains $n$ red cards and $3$ white cards. If a card is randomly drawn from the box, then the probability of drawing a red card is $\\frac{2}{5}$.\n(a) Find the value of $n$.\n(b) Peter and Mary play a game. They take turns to randomly draw a card from the box with replacement. If the two cards drawn are of the same colour, then the second player who draws the card loses. Otherwise, the first player who draws the card loses. Peter draws a card first.\n(i) Find the probability that Mary wins the game.\n(ii) Mary claims that she will have a higher chance to win if the players randomly draw a card from the box without replacement. Do you agree? Explain your answer. (8 marks)",
       "(a) $2$\n(b) (i) $\\frac{12}{25}$  (ii) Yes",
       answer_page=355)
cb.add(K, N, 31, 354, "Stage Test 10 Q31", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AFD$, $AGBI$, $EFGH$, $HBJC$ and $EDJI$ are straight lines. $ED = DJ = JI$.\n(a) Prove that $\\triangle BIJ \\cong \\triangle CDJ$.\n(b) It is given that $F$ is the mid-point of $AD$.\n(i) Prove that $EF = FH$.\n(ii) Prove that $HB = BJ = JC$.\n(iii) Find $HG : GF : FE$. (9 marks)",
       "(a) Proof\n(b) (i) Proof  (ii) Proof  (iii) $1 : 1 : 2$",
       figure="fig_st10_31.png",
       answer_page=355)
cb.add(K, N, 32, 354, "Stage Test 10 Q32", "short_answer",
       "In a fast food restaurant, each customer can choose a type of meat and a side dish to make their own hamburger. The following shows the choices offered by the restaurant and their corresponding prices.\n(a) List all possible outcomes of hamburgers in a tree diagram.\n(b) If a customer randomly chooses a type of meat and a side dish to make a hamburger, find the expected price of a hamburger.\n(c) Kelly randomly chooses a type of meat and a side dish to make a hamburger.\n(i) Suppose that she dislikes beef and cheese. Find the probability that the hamburger made suits her taste.\n(ii) Suppose that she only has $\\$22$. Find the probability that she has enough money to pay for the hamburger made.\n(iii) Find the probability that the hamburger made satisfies the conditions in (c)(i) and (c)(ii). (9 marks)",
       "(a) Tree diagram (Meat, Side dish): AX, AY, AZ, BX, BY, BZ, CX, CY, CZ\n(b) $\\$23$\n(c) (i) $\\frac{4}{9}$  (ii) $\\frac{4}{9}$  (iii) $\\frac{2}{9}$",
       figure="fig_st10_32.png",
       answer_page=355)

if __name__ == "__main__":
    cb.save("3A Bonus Resources", update_manifest=False)
