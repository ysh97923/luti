import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2A", "ch5", "figures")
os.makedirs(FIG_DIR, exist_ok=True)
set_source(PDF_PATH, PAGES_3X)

cb = ChapterBuilder(
    5,
    "05 Pythagoras' Theorem",
    "ch5",
    book_prefix="2A",
    book_name="教图 创新数学【教材 英文版】 2A",
    source_pdf=PDF_PATH,
)

_orig_add = cb.add
def _add_with_page_offset(sec_key, node_name, qnum, page, *args, **kwargs):
    global_page = page + 197 if page < 100 else page
    return _orig_add(sec_key, node_name, qnum, global_page, *args, **kwargs)
cb.add = _add_with_page_offset

def fig(name, page, box):
    """Crop a 3x figure from textbook page `page` (1-based physical PDF page) and return relative path."""
    out = os.path.join(FIG_DIR, f"{name}.png")
    bbox_norm = [box[0] * 1000.0, box[1] * 1000.0, box[2] * 1000.0, box[3] * 1000.0]
    smart_crop_3x(page, bbox_norm, out)
    return f"{name}.png"

# ==================== 05.01 Quick Drill (1 - 2) ====================
N = "05.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 12, "Quick Drill 1", "short_answer",
       "In the figure, $\\triangle ABC$ is a right-angled triangle with $\\angle C = 90^\\circ$. Find the value of $c$.",
       "$5$",
       figure=fig("qd5_1", 209, (0.28, 0.685, 0.455, 0.768)))
cb.add(K, N, 2, 24, "Quick Drill 2", "short_answer",
       "Determine whether each of the following triangles is a right-angled triangle. If it is, state which angle is the right angle.\n(a) $\\triangle ABC$ with $AB = 10$, $BC = 6$, $AC = 8$\n(b) $\\triangle PQR$ with $PQ = 7$, $PR = 15$, $QR = 17$",
       "(a) Yes, $\\angle ACB$  (b) No",
       figure=fig("qd5_2", 221, (0.08, 0.34, 0.56, 0.47)))

# ==================== 05.02 Test Yourself (1 - 2) ====================
N = "05.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 12, "Test Yourself 1", "short_answer",
       "In the figure, $\\triangle XYZ$ is a right-angled triangle with $\\angle Y = 90^\\circ$. Find the value of $y$.",
       "$17$",
       figure=fig("ty5_1", 209, (0.71, 0.70, 0.89, 0.80)))
cb.add(K, N, 2, 24, "Test Yourself 2", "short_answer",
       "Determine whether each of the following triangles is a right-angled triangle. If it is, state which angle is the right angle.\n(a) $\\triangle ABC$ with $AB = 8$, $BC = 15$, $AC = 18$\n(b) $\\triangle PQR$ with $PQ = 29$, $PR = 20$, $QR = 21$",
       "(a) No  (b) Yes, $\\angle PRQ$",
       figure=fig("ty5_2", 221, (0.71, 0.34, 0.90, 0.59)))

# ==================== 05.03 Classwork (5.1 - 5.12) ====================
N = "05.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 3, "Classwork 5.1", "short_answer",
       "Find the square roots of the following numbers.\n(a) $49$\n(b) $0.16$\n(c) $\\frac{81}{16}$",
       "(a) $7, -7$  (b) $0.4, -0.4$  (c) $\\frac{9}{4}, -\\frac{9}{4}$")
cb.add(K, N, 2, 4, "Classwork 5.2", "short_answer",
       "Find the value of $\\sqrt{5^2 + 12^2}$.",
       "$13$")
cb.add(K, N, 3, 5, "Classwork 5.3", "short_answer",
       "Without using a calculator, between which two consecutive integers does $\\sqrt{93}$ lie?",
       "$9$ and $10$")
cb.add(K, N, 4, 13, "Classwork 5.4", "short_answer",
       "In the figure, $\\triangle PQR$ is a right-angled triangle with $\\angle Q = 90^\\circ$. Find the value of $r$.",
       "$24$",
       figure=fig("cw5_4", 210, (0.75, 0.16, 0.89, 0.29)))
cb.add(K, N, 5, 13, "Classwork 5.5", "short_answer",
       "In the figure, $ABCD$ is a trapezium with $\\angle B = \\angle C = 90^\\circ$. Find $AD$.",
       "$10\\text{ cm}$",
       figure=fig("cw5_5", 210, (0.74, 0.49, 0.91, 0.58)))
cb.add(K, N, 6, 14, "Classwork 5.6", "short_answer",
       "In the figure, $\\triangle ABC$ is a right-angled triangle with $\\angle A = 90^\\circ$. $D$ is a point lying on $AC$ such that $AD = 20\\text{ cm}$, $BD = 25\\text{ cm}$ and $CD = 16\\text{ cm}$.\n(a) Find $AB$.\n(b) Find $BC$.",
       "(a) $15\\text{ cm}$  (b) $39\\text{ cm}$",
       figure=fig("cw5_6", 211, (0.69, 0.33, 0.90, 0.42)))
cb.add(K, N, 7, 25, "Classwork 5.7", "short_answer",
       "In the figure, $D$ is the mid-point of $AC$. It is given that $AB = 35$, $AC = 56$ and $BD = 21$. Prove that $\\angle ADB = 90^\\circ$.",
       "Proof: $AD = 28$, $BD^2 + AD^2 = 21^2 + 28^2 = 1225 = 35^2 = AB^2$, so $\\angle ADB = 90^\\circ$ (converse of Pyth. theorem).",
       figure=fig("cw5_7", 222, (0.72, 0.18, 0.93, 0.28)))
cb.add(K, N, 8, 25, "Classwork 5.8", "short_answer",
       "In the figure, $\\angle Q = 90^\\circ$, $PQ = 15\\text{ m}$, $PS = 7\\text{ m}$, $QR = 20\\text{ m}$ and $RS = 24\\text{ m}$.\n(a) Find $PR$.\n(b) Prove that $PS$ is perpendicular to $RS$.",
       "(a) $25\\text{ m}$  (b) Proof: $PS^2 + RS^2 = 7^2 + 24^2 = 625 = 25^2 = PR^2$, so $PS \\perp RS$.",
       figure=fig("cw5_8", 222, (0.74, 0.56, 0.92, 0.69)))
cb.add(K, N, 9, 29, "Classwork 5.9", "short_answer",
       "In the figure, a ladder $PQ$ of length $10\\text{ m}$ leans against a vertical wall. If the top $P$ of the ladder is $2.4\\text{ m}$ above the ground, find the distance between the foot $Q$ of the ladder and the wall correct to 3 significant figures.",
       "$9.71\\text{ m}$",
       figure=fig("cw5_9", 226, (0.72, 0.45, 0.94, 0.56)))
cb.add(K, N, 10, 30, "Classwork 5.10", "short_answer",
       "In the figure, two flagpoles stand on the same horizontal ground. The heights of the two flagpoles are $20\\text{ m}$ and $15\\text{ m}$. If the distance between the tops of the two flagpoles is $28\\text{ m}$, find the horizontal distance between the two flagpoles correct to 3 significant figures.",
       "$27.5\\text{ m}$",
       figure=fig("cw5_10", 227, (0.70, 0.24, 0.91, 0.34)))
cb.add(K, N, 11, 31, "Classwork 5.11", "short_answer",
       "In the figure, Mary travels $80\\text{ m}$ from $P$ due north to $Q$ and then due east to $R$. Finally, she travels $90\\text{ m}$ due north to $S$. It is given that the total distance she travels is $290\\text{ m}$.\n(a) Find $QR$.\n(b) Find the distance between $P$ and $S$ correct to 3 significant figures.",
       "(a) $120\\text{ m}$  (b) $208\\text{ m}$",
       figure=fig("cw5_11", 228, (0.71, 0.19, 0.95, 0.32)))
cb.add(K, N, 12, 32, "Classwork 5.12", "short_answer",
       "In the figure, $PQR$ is a triangular lake such that $PQ = 33\\text{ m}$, $QR = 56\\text{ m}$ and $PR = 65\\text{ m}$.\n(a) Prove that $\\triangle PQR$ is a right-angled triangle.\n(b) The location of a pavilion is represented by a point $S$ on $PR$ such that $QS \\perp PR$. To cope with the large crowds, a bridge is built to connect $Q$ and $S$. Find the length of the bridge. (Give the answer correct to 3 significant figures.)",
       "(a) Proof: $PQ^2 + QR^2 = 33^2 + 56^2 = 4225 = 65^2 = PR^2$.  (b) $28.4\\text{ m}$",
       figure=fig("cw5_12", 229, (0.71, 0.17, 0.91, 0.26)))

# ==================== 05.04 Concept Check (CC1 - CC10) ====================
N = "05.04 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 4, "Concept Check 1 Q1", "short_answer",
       "Determine whether $\\sqrt{20}$ is a quadratic surd or not.", "Yes")
cb.add(K, N, 2, 4, "Concept Check 1 Q2", "short_answer",
       "Determine whether $\\sqrt{2.25}$ is a quadratic surd or not.", "No")
cb.add(K, N, 3, 4, "Concept Check 1 Q3", "short_answer",
       "Determine whether $\\sqrt{\\frac{9}{8}}$ is a quadratic surd or not.", "Yes")
cb.add(K, N, 4, 4, "Concept Check 1 Q4", "short_answer",
       "Determine whether $\\sqrt{\\frac{32}{50}}$ is a quadratic surd or not.", "No")
cb.add(K, N, 5, 6, "Concept Check 2 Q1", "short_answer",
       "Find the value of $\\sqrt{14}$. (Give the answer correct to 3 significant figures.)", "$3.74$")
cb.add(K, N, 6, 6, "Concept Check 2 Q2", "short_answer",
       "Find the value of $-\\sqrt{69}$. (Give the answer correct to 3 significant figures.)", "$-8.31$")
cb.add(K, N, 7, 6, "Concept Check 2 Q3", "short_answer",
       "Find the value of $\\sqrt{5^2 + 8^2}$. (Give the answer correct to 3 significant figures.)", "$9.43$")
cb.add(K, N, 8, 6, "Concept Check 2 Q4", "short_answer",
       "Find the value of $\\sqrt{30} - 4$. (Give the answer correct to 3 significant figures.)", "$1.48$")
cb.add(K, N, 9, 7, "Concept Check 3 Q1", "short_answer",
       "Determine whether the following is true or false: The 3rd roots of $19$ are $\\sqrt[3]{19}$ and $-\\sqrt[3]{19}$.", "False")
cb.add(K, N, 10, 7, "Concept Check 3 Q2", "short_answer",
       "Determine whether the following is true or false: The 4th root of $24$ is $\\sqrt[4]{24}$.", "False")
cb.add(K, N, 11, 7, "Concept Check 3 Q3", "short_answer",
       "Determine whether the following is true or false: The 5th root of $25$ is greater than $0$.", "True")
cb.add(K, N, 12, 7, "Concept Check 3 Q4", "short_answer",
       "Determine whether the following is true or false: The 6th root of $-64$ is less than $0$.", "False")
cb.add(K, N, 13, 7, "Concept Check 3 Q5", "short_answer",
       "Find the value of $\\sqrt[3]{27}$.", "$3$")
cb.add(K, N, 14, 7, "Concept Check 3 Q6", "short_answer",
       "Find the value of $\\sqrt[5]{-32}$.", "$-2$")
cb.add(K, N, 15, 7, "Concept Check 3 Q7", "short_answer",
       "Find the value of $\\sqrt[4]{16}$.", "$2$")
cb.add(K, N, 16, 12, "Concept Check 4 Q1", "single_choice",
       "Choose the correct relationship between the 3 sides of the given right-angled triangle $ABC$ with $\\angle B = 90^\\circ$ ($BC = a$, $AC = b$, $AB = c$).",
       "C",
       options=["A. $a^2 + b^2 = c^2$", "B. $b^2 + c^2 = a^2$", "C. $a^2 + c^2 = b^2$"],
       figure=fig("cc5_4_1", 209, (0.12, 0.39, 0.25, 0.47)))
cb.add(K, N, 17, 12, "Concept Check 4 Q2", "single_choice",
       "Choose the correct relationship between the 3 sides of the given right-angled triangle $XYZ$ with $\\angle X = 90^\\circ$ ($YZ = x$, $XZ = y$, $XY = z$).",
       "B",
       options=["A. $x^2 + y^2 = z^2$", "B. $y^2 + z^2 = x^2$", "C. $x^2 + z^2 = y^2$"],
       figure=fig("cc5_4_2", 209, (0.41, 0.39, 0.56, 0.47)))
cb.add(K, N, 18, 16, "Concept Check 5 Q1", "short_answer",
       "Refer to Figure (b) of Yuan-Dao where square $PQRS$ is formed by 4 identical right-angled triangles with sides $a$, $b$ and $c$.\n(a) Express the area of square $WXYZ$ in terms of $a$ and $b$.\n(b) By expressing the area of square $PQRS$ in terms of $a$ and $b$, prove that $a^2 + b^2 = c^2$.",
       "(a) $b^2 - 2ab + a^2$  (b) Proof: $c^2 = (b - a)^2 + 4 \\cdot \\frac{1}{2}ab = a^2 + b^2$.",
       figure=fig("cc5_5", 213, (0.71, 0.57, 0.89, 0.83)))
cb.add(K, N, 19, 16, "Concept Check 5 Q2", "short_answer",
       "Refer to Figure (b) of Yuan-Dao.\n(a) Express the area of square $ABCD$ in terms of $a$ and $b$.\n(b) By expressing the area of square $PQRS$ in terms of $a$ and $b$, prove that $a^2 + b^2 = c^2$.",
       "(a) $a^2 + 2ab + b^2$  (b) Proof: $c^2 = (a + b)^2 - 4 \\cdot \\frac{1}{2}ab = a^2 + b^2$.")
cb.add(K, N, 20, 17, "Concept Check 6 Q1", "short_answer",
       "Refer to the figures in Proof (V) (Garfield's proof).\n(a) Express the area of trapezium $ABCD$ in terms of $a$ and $b$.\n(b) By expressing the area of $\\triangle AED$ in terms of $a$ and $b$, prove that $a^2 + b^2 = c^2$.",
       "(a) $\\frac{a^2 + 2ab + b^2}{2}$  (b) Proof: $\\frac{1}{2}c^2 = \\frac{a^2 + 2ab + b^2}{2} - ab = \\frac{a^2 + b^2}{2} \\Rightarrow a^2 + b^2 = c^2$.",
       figure=fig("cc5_6", 214, (0.48, 0.10, 0.67, 0.21)))
cb.add(K, N, 21, 24, "Concept Check 7 Q1", "short_answer",
       "Referring to the figure ($XY$ is a transversal of $AB$ and $CD$), determine whether the converse of the statement must be true: If $a = c$, then $AB // CD$.",
       "Yes",
       figure=fig("cc5_7", 221, (0.44, 0.13, 0.64, 0.23)))
cb.add(K, N, 22, 24, "Concept Check 7 Q2", "short_answer",
       "Referring to the figure ($XY$ is a transversal of $AB$ and $CD$), determine whether the converse of the statement must be true: If $AB // CD$, then $b + d = 180^\\circ$.",
       "Yes")
cb.add(K, N, 23, 48, "Concept Check 8 Q1", "short_answer",
       "Determine whether $(1, 1, \\sqrt{2})$ is a Pythagorean triple.", "No")
cb.add(K, N, 24, 48, "Concept Check 8 Q2", "short_answer",
       "Determine whether $(8, 15, 17)$ is a Pythagorean triple.", "Yes")
cb.add(K, N, 25, 48, "Concept Check 8 Q3", "short_answer",
       "Determine whether $(9, 10, 15)$ is a Pythagorean triple.", "No")
cb.add(K, N, 26, 48, "Concept Check 8 Q4", "short_answer",
       "Determine whether $(20, 48, 52)$ is a Pythagorean triple.", "Yes")
cb.add(K, N, 27, 48, "Concept Check 9 Q1", "short_answer",
       "For $m = 4, n = 2$, find the corresponding values of $a = m^2 - n^2$, $b = 2mn$ and $c = m^2 + n^2$ such that $(a, b, c)$ is a Pythagorean triple.",
       "$a = 12, b = 16, c = 20$")
cb.add(K, N, 28, 48, "Concept Check 9 Q2", "short_answer",
       "For $m = 5, n = 3$, find the corresponding values of $a = m^2 - n^2$, $b = 2mn$ and $c = m^2 + n^2$ such that $(a, b, c)$ is a Pythagorean triple.",
       "$a = 16, b = 30, c = 34$")
cb.add(K, N, 29, 48, "Concept Check 9 Q3", "short_answer",
       "For $m = 9, n = 6$, find the corresponding values of $a = m^2 - n^2$, $b = 2mn$ and $c = m^2 + n^2$ such that $(a, b, c)$ is a Pythagorean triple.",
       "$a = 45, b = 108, c = 117$")
cb.add(K, N, 30, 49, "Concept Check 10 Q1", "short_answer",
       "List all primitive Pythagorean triples generated by the spreadsheet ($a = m^2 - n^2, b = 2mn, c = m^2 + n^2$) and the corresponding pairs of $m$ and $n$ for $1 \\le n < m \\le 9$.",
       "$(3,4,5)[2,1], (5,12,13)[3,2], (15,8,17)[4,1], (7,24,25)[4,3], (21,20,29)[5,2], (9,40,41)[5,4], (35,12,37)[6,1], (11,60,61)[6,5], (45,28,53)[7,2], (33,56,65)[7,4], (13,84,85)[7,6], (63,16,65)[8,1], (55,48,73)[8,3], (39,80,89)[8,5], (15,112,113)[8,7], (77,36,85)[9,2], (65,72,97)[9,4], (17,144,145)[9,8]$")
cb.add(K, N, 31, 49, "Concept Check 10 Q2", "short_answer",
       "What are the criteria for $m$ and $n$ such that $(a, b, c)$ is a primitive Pythagorean triple?",
       "$m$ and $n$ do not have common factors other than $1$ and are not both odd.")

# ==================== 05.05 Consolidation (1 - 4) ====================
N = "05.05 Consolidation"
K = "consolidation"
# Con 1 (p. 5.8 = 205)
cb.add(K, N, 1, 8, "Consolidation 1 Q1", "short_answer",
       "Without using a calculator, find the square roots of the following numbers.\n(a) $121$\n(b) $\\frac{144}{49}$\n(c) $0.36$\n(d) $0.0081$",
       "(a) $11, -11$  (b) $\\frac{12}{7}, -\\frac{12}{7}$  (c) $0.6, -0.6$  (d) $0.09, -0.09$")
cb.add(K, N, 2, 8, "Consolidation 1 Q2", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n(a) $-\\sqrt{225}$\n(b) $\\sqrt{8^2 + 15^2}$\n(c) $-\\sqrt[4]{16}$",
       "(a) $-15$  (b) $17$  (c) $-2$")
cb.add(K, N, 3, 8, "Consolidation 1 Q3", "short_answer",
       "Find the values of the following numbers. (Give the answers correct to 3 significant figures.)\n(a) $\\sqrt{104}$\n(b) $\\sqrt[3]{-334}$\n(c) $\\sqrt[8]{40}$",
       "(a) $10.2$  (b) $-6.94$  (c) $1.59$")
cb.add(K, N, 4, 8, "Consolidation 1 Q4", "short_answer",
       "Arrange $\\sqrt{124}$, $\\sqrt{150}$, $12$ and $11$ in ascending order using the symbol '$<$'.",
       "$11 < \\sqrt{124} < 12 < \\sqrt{150}$")
cb.add(K, N, 5, 8, "Consolidation 1 Q5", "short_answer",
       "The volume of a cube is $50\\text{ cm}^3$. Find the length of a side of the cube. (Give the answer correct to 3 significant figures.)",
       "$3.68\\text{ cm}$")
# Con 2 (p. 5.17 = 214)
cb.add(K, N, 6, 17, "Consolidation 2 Q1", "short_answer",
       "In the figure, $\\triangle ABC$ is a right-angled triangle with $\\angle A = 90^\\circ$. Find $BC$.",
       "$3.4\\text{ cm}$",
       figure=fig("con5_2_1", 214, (0.74, 0.50, 0.94, 0.58)))
cb.add(K, N, 7, 17, "Consolidation 2 Q2", "short_answer",
       "In the figure, $\\triangle PQR$ is a right-angled triangle with $\\angle Q = 90^\\circ$.\n(a) Find $QR$.\n(b) Find the area of $\\triangle PQR$.\n(Give the answers correct to 3 significant figures.)",
       "(a) $12.1\\text{ cm}$  (b) $42.4\\text{ cm}^2$",
       figure=fig("con5_2_2", 214, (0.75, 0.59, 0.94, 0.69)))
cb.add(K, N, 8, 17, "Consolidation 2 Q3", "short_answer",
       "In the figure, $ADC$ is a straight line. $BD \\perp AC$, $AB = 20\\text{ cm}$, $AC = 25\\text{ cm}$ and $AD = 16\\text{ cm}$.\n(a) Find $BD$ and $BC$.\n(b) Find the perimeter of $\\triangle ABC$.",
       "(a) $BD = 12\\text{ cm}, BC = 15\\text{ cm}$  (b) $60\\text{ cm}$",
       figure=fig("con5_2_3", 214, (0.74, 0.70, 0.94, 0.81)))
cb.add(K, N, 9, 17, "Consolidation 2 Q4", "short_answer",
       "In the figure, $PQRS$ is a trapezium with $\\angle R = \\angle S = 90^\\circ$.\n(a) Find $PS$.\n(b) Find the perimeter of $PQRS$.",
       "(a) $34\\text{ cm}$  (b) $148\\text{ cm}$",
       figure=fig("con5_2_4", 214, (0.74, 0.82, 0.94, 0.92)))
# Con 3 (p. 5.26 = 223)
cb.add(K, N, 10, 26, "Consolidation 3 Q1", "short_answer",
       "In the figure, $AB = 4\\text{ cm}$, $AC = 5.8\\text{ cm}$ and $BC = 4.2\\text{ cm}$.\n(a) Prove that $\\triangle ABC$ is a right-angled triangle.\n(b) Find the area of $\\triangle ABC$.",
       "(a) Proof: $4^2 + 4.2^2 = 33.64 = 5.8^2$.  (b) $8.4\\text{ cm}^2$",
       figure=fig("con5_3_1", 223, (0.31, 0.14, 0.47, 0.24)))
cb.add(K, N, 11, 26, "Consolidation 3 Q2", "short_answer",
       "In the figure, $S$ is the mid-point of $QR$. It is given that $PR = 34\\text{ cm}$, $PS = 16\\text{ cm}$ and $QR = 60\\text{ cm}$.\n(a) Prove that $PS \\perp QR$.\n(b) Hence, find $PQ$.",
       "(a) Proof: $PS^2 + RS^2 = 16^2 + 30^2 = 1156 = 34^2 = PR^2$.  (b) $34\\text{ cm}$",
       figure=fig("con5_3_2", 223, (0.23, 0.34, 0.54, 0.42)))
cb.add(K, N, 12, 26, "Consolidation 3 Q3", "short_answer",
       "In the figure, $D$ is a point lying on $AC$ such that $BD \\perp AC$. It is given that $AD = 9\\text{ cm}$, $BD = 12\\text{ cm}$ and $CD = 5\\text{ cm}$.\n(a) Find $AB$ and $BC$.\n(b) Is $\\triangle ABC$ a right-angled triangle? Explain your answer.",
       "(a) $AB = 15\\text{ cm}, BC = 13\\text{ cm}$  (b) No",
       figure=fig("con5_3_3", 223, (0.29, 0.52, 0.48, 0.62)))
cb.add(K, N, 13, 26, "Consolidation 3 Q4", "short_answer",
       "In the figure, the curves $PTQ$, $QUR$ and $PVR$ are semicircles. It is given that the lengths of the curves $PTQ$, $QUR$ and $PVR$ are $12\\pi\\text{ cm}$, $16\\pi\\text{ cm}$ and $20\\pi\\text{ cm}$ respectively.\n(a) Find $PQ$, $QR$ and $PR$.\n(b) Prove that $\\triangle PQR$ is a right-angled triangle.",
       "(a) $PQ = 24\\text{ cm}, QR = 32\\text{ cm}, PR = 40\\text{ cm}$  (b) Proof: $24^2 + 32^2 = 1600 = 40^2$.",
       figure=fig("con5_3_4", 223, (0.30, 0.74, 0.47, 0.85)))
# Con 4 (p. 5.33 = 230)
cb.add(K, N, 14, 33, "Consolidation 4 Q1", "short_answer",
       "In the figure, $PQRS$ is a square paper card. The length of diagonal $PR$ is $20\\text{ cm}$.\n(a) Find the side length of $PQRS$ in surd form.\n(b) $\\triangle PQR$ is obtained by cutting along $PR$. Find the perimeter of $\\triangle PQR$.",
       "(a) $\\sqrt{200}\\text{ cm}$  (b) $48.3\\text{ cm}$",
       figure=fig("con5_4_1", 230, (0.78, 0.16, 0.91, 0.25)))
cb.add(K, N, 15, 33, "Consolidation 4 Q2", "short_answer",
       "In the figure, city $P$ and city $R$ are due east and south of city $Q$ respectively. A boat takes $4$ hours to sail from city $P$ to city $Q$ and $5.2$ hours to sail from city $Q$ to city $R$. Suppose the boat sails at a constant speed of $80\\text{ km/h}$ in the whole journey.\n(a) Find the distance between city $P$ and city $Q$.\n(b) Find the distance between city $Q$ and city $R$.\n(c) If the boat sails from city $P$ to city $R$ directly with the same speed, find the time required by the boat in hours.",
       "(a) $320\\text{ km}$  (b) $416\\text{ km}$  (c) $6.56\\text{ hours}$",
       figure=fig("con5_4_2", 230, (0.76, 0.27, 0.95, 0.39)))
cb.add(K, N, 16, 33, "Consolidation 4 Q3", "short_answer",
       "In the figure, $ABC$ is a triangular field. It is given that $AB = 800\\text{ m}$, $BC = 890\\text{ m}$ and $AC = 390\\text{ m}$.\n(a) Prove that $\\triangle ABC$ is a right-angled triangle.\n(b) A straight path is built from a point $D$ on $AB$ to a point $E$ on $AC$. If $BD = 350\\text{ m}$ and $CE = 110\\text{ m}$, find the length of the straight path.",
       "(a) Proof: $800^2 + 390^2 = 792100 = 890^2$.  (b) $530\\text{ m}$",
       figure=fig("con5_4_3", 230, (0.70, 0.42, 0.95, 0.51)))
cb.add(K, N, 17, 33, "Consolidation 4 Q4", "short_answer",
       "Refer to the Open Problem on p. 5.2. The delivery man uses a cuboid $ABCDEFGH$ to represent the elevator. To determine whether the board can be fit into the elevator, he considers the cross-sections (indicated in orange colour) in the following three options.\n(a) Without any calculations, the delivery man determines that two of the options are not adoptable. Which two options are not adoptable? Explain your answer.\n(b) Should the delivery man adopt the remaining option? Explain your answer.",
       "(a) Option 1, option 3  (b) Yes",
       figure=fig("con5_4_4", 230, (0.14, 0.60, 0.77, 0.74)))

# ==================== 05.06 Exercise 5.1 (1 - 44) ====================
N = "05.06 Exercise 5.1"
K = "ex5_1"
cb.add(K, N, 1, 9, "Ex 5.1 Q1", "short_answer",
       "Write down the positive square roots of the following numbers.\n(a) $64$\n(b) $100$\n(c) $144$",
       "(a) $8$  (b) $10$  (c) $12$")
cb.add(K, N, 2, 9, "Ex 5.1 Q2", "short_answer",
       "Write down the negative square roots of the following numbers.\n(a) $36$\n(b) $49$\n(c) $121$",
       "(a) $-6$  (b) $-7$  (c) $-11$")
cb.add(K, N, 3, 9, "Ex 5.1 Q3", "short_answer",
       "Without using a calculator, find the cube roots of the following numbers.\n(a) $-8$\n(b) $-27$",
       "(a) $-2$  (b) $-3$")
cb.add(K, N, 4, 9, "Ex 5.1 Q4", "short_answer", "Without using a calculator, find the square roots of $196$.", "$14, -14$")
cb.add(K, N, 5, 9, "Ex 5.1 Q5", "short_answer", "Without using a calculator, find the square roots of $\\frac{100}{81}$.", "$\\frac{10}{9}, -\\frac{10}{9}$")
cb.add(K, N, 6, 9, "Ex 5.1 Q6", "short_answer", "Without using a calculator, find the square roots of $\\frac{64}{225}$.", "$\\frac{8}{15}, -\\frac{8}{15}$")
cb.add(K, N, 7, 9, "Ex 5.1 Q7", "short_answer", "Without using a calculator, find the square roots of $1.44$.", "$1.2, -1.2$")
cb.add(K, N, 8, 9, "Ex 5.1 Q8", "short_answer", "Find the square roots of $28$. (cor. to 3 sig. fig.)", "$5.29, -5.29$")
cb.add(K, N, 9, 9, "Ex 5.1 Q9", "short_answer", "Find the square roots of $222$. (cor. to 3 sig. fig.)", "$14.9, -14.9$")
cb.add(K, N, 10, 9, "Ex 5.1 Q10", "short_answer", "Find the square roots of $\\frac{200}{19}$. (cor. to 3 sig. fig.)", "$3.24, -3.24$")
cb.add(K, N, 11, 9, "Ex 5.1 Q11", "short_answer", "Find the square roots of $0.002$. (cor. to 3 sig. fig.)", "$0.0447, -0.0447$")
cb.add(K, N, 12, 9, "Ex 5.1 Q12", "short_answer", "Without using a calculator, find the value of $\\sqrt{36}$.", "$6$")
cb.add(K, N, 13, 9, "Ex 5.1 Q13", "short_answer", "Without using a calculator, find the value of $\\sqrt{2.5^2}$.", "$2.5$")
cb.add(K, N, 14, 9, "Ex 5.1 Q14", "short_answer", "Without using a calculator, find the value of $-\\sqrt{1.44}$.", "$-1.2$")
cb.add(K, N, 15, 9, "Ex 5.1 Q15", "short_answer", "Without using a calculator, find the value of $-\\sqrt{\\frac{18}{8}}$.", "$-\\frac{3}{2}$")
cb.add(K, N, 16, 9, "Ex 5.1 Q16", "short_answer", "Find the value of $\\sqrt{51}$. (cor. to 3 sig. fig.)", "$7.14$")
cb.add(K, N, 17, 9, "Ex 5.1 Q17", "short_answer", "Find the value of $-\\sqrt{288}$. (cor. to 3 sig. fig.)", "$-17.0$")
cb.add(K, N, 18, 9, "Ex 5.1 Q18", "short_answer", "Find the value of $\\sqrt{\\frac{267}{11}}$. (cor. to 3 sig. fig.)", "$4.93$")
cb.add(K, N, 19, 9, "Ex 5.1 Q19", "short_answer", "Find the value of $-\\sqrt{0.08}$. (cor. to 3 sig. fig.)", "$-0.283$")
cb.add(K, N, 20, 9, "Ex 5.1 Q20", "short_answer", "Without using a calculator, find the $n$th root of $64$ ($n = 3$).", "$4$")
cb.add(K, N, 21, 9, "Ex 5.1 Q21", "short_answer", "Without using a calculator, find the $n$th root of $-32$ ($n = 5$).", "$-2$")
cb.add(K, N, 22, 9, "Ex 5.1 Q22", "short_answer", "Without using a calculator, find the $n$th roots of $0.0081$ ($n = 4$).", "$0.3, -0.3$")
cb.add(K, N, 23, 9, "Ex 5.1 Q23", "short_answer", "Find the $n$th roots of $0.4$ ($n = 4$). (cor. to 3 sig. fig.)", "$0.795, -0.795$")
cb.add(K, N, 24, 9, "Ex 5.1 Q24", "short_answer", "Find the $n$th root of $-50$ ($n = 5$). (cor. to 3 sig. fig.)", "$-2.19$")
cb.add(K, N, 25, 9, "Ex 5.1 Q25", "short_answer", "Find the $n$th roots of $\\sqrt{\\frac{25}{111}}$ ($n = 6$). (cor. to 3 sig. fig.)", "$0.883, -0.883$")
cb.add(K, N, 26, 9, "Ex 5.1 Q26", "short_answer", "Without using a calculator, find the value of $\\sqrt[5]{243}$.", "$3$")
cb.add(K, N, 27, 9, "Ex 5.1 Q27", "short_answer", "Without using a calculator, find the value of $\\sqrt[3]{\\frac{216}{343}}$.", "$\\frac{6}{7}$")
cb.add(K, N, 28, 9, "Ex 5.1 Q28", "short_answer", "Without using a calculator, find the value of $\\sqrt[3]{-\\frac{27}{8}}$.", "$-\\frac{3}{2}$")
cb.add(K, N, 29, 10, "Ex 5.1 Q29", "short_answer", "Find the value of $\\sqrt[3]{356}$. (cor. to 3 sig. fig.)", "$7.09$")
cb.add(K, N, 30, 10, "Ex 5.1 Q30", "short_answer", "Find the value of $\\sqrt[4]{0.5432}$. (cor. to 3 sig. fig.)", "$0.858$")
cb.add(K, N, 31, 10, "Ex 5.1 Q31", "short_answer", "Find the value of $-\\sqrt[5]{\\frac{486}{17}}$. (cor. to 3 sig. fig.)", "$-1.96$")
cb.add(K, N, 32, 10, "Ex 5.1 Q32", "short_answer", "Without using a calculator, find the value of $\\sqrt{12^2 + 16^2}$.", "$20$")
cb.add(K, N, 33, 10, "Ex 5.1 Q33", "short_answer", "Without using a calculator, find the value of $\\sqrt{13^2 - 5^2}$.", "$12$")
cb.add(K, N, 34, 10, "Ex 5.1 Q34", "short_answer", "Without using a calculator, find the value of $\\sqrt{(-27)(-3)}$.", "$9$")
cb.add(K, N, 35, 10, "Ex 5.1 Q35", "short_answer", "Without using a calculator, find the value of $\\sqrt{0.49} - \\sqrt{1.69}$.", "$-0.6$")
cb.add(K, N, 36, 10, "Ex 5.1 Q36", "short_answer", "Without using a calculator, find the value of $-7 + \\sqrt[5]{32}$.", "$-5$")
cb.add(K, N, 37, 10, "Ex 5.1 Q37", "short_answer", "Without using a calculator, find the value of $\\sqrt[3]{-64} - \\sqrt[3]{-216}$.", "$2$")
cb.add(K, N, 38, 10, "Ex 5.1 Q38", "short_answer", "Without using a calculator, find the value of $\\sqrt[6]{64} \\times \\sqrt{225}$.", "$30$")
cb.add(K, N, 39, 10, "Ex 5.1 Q39", "short_answer", "Without using a calculator, find the value of $\\frac{\\sqrt{3^2 + 2^4}}{\\sqrt[5]{243}}$.", "$\\frac{5}{3}$")
cb.add(K, N, 40, 10, "Ex 5.1 Q40", "short_answer", "Without using a calculator, find the value of $\\frac{\\sqrt{25} + \\sqrt[3]{125}}{\\sqrt[4]{16}}$.", "$5$")
cb.add(K, N, 41, 10, "Ex 5.1 Q41", "short_answer",
       "Without using a calculator, between which two consecutive integers does each of the following surds lie?\n(a) $\\sqrt{87}$\n(b) $\\sqrt{200}$",
       "(a) $9$ and $10$  (b) $14$ and $15$")
cb.add(K, N, 42, 10, "Ex 5.1 Q42", "short_answer",
       "(a) Without using a calculator, find the integral part of each of the following surds.\n(i) $\\sqrt{204}$\n(ii) $\\sqrt{295}$\n(b) Arrange $19$, $15$, $\\sqrt{204}$ and $\\sqrt{295}$ in ascending order using the symbol '$<$'.",
       "(a) (i) $14$  (ii) $17$  (b) $\\sqrt{204} < 15 < \\sqrt{295} < 19$")
cb.add(K, N, 43, 10, "Ex 5.1 Q43", "short_answer",
       "In the figure, the volume of the cuboid is $384\\text{ cm}^3$. Find the value of $x$.",
       "$4$",
       figure=fig("ex5_1_43", 207, (0.29, 0.53, 0.48, 0.62)))
cb.add(K, N, 44, 10, "Ex 5.1 Q44", "short_answer",
       "In the figure, rectangle $ABDE$ is formed by rectangle $ABCF$ and square $CDEF$. It is given that the perimeter of $ABDE$ is $106\\text{ cm}$.\n(a) Find the area of $ABCF$.\n(b) Find the side length of a square with the same area as $ABDE$.",
       "(a) $198\\text{ cm}^2$  (b) $26.1\\text{ cm}$",
       figure=fig("ex5_1_44", 207, (0.30, 0.70, 0.47, 0.80)))

# ==================== 05.07 Exercise 5.2 (1 - 33) ====================
N = "05.07 Exercise 5.2"
K = "ex5_2"
cb.add(K, N, 1, 18, "Ex 5.2 Q1", "short_answer",
       "Find the values of the following expressions.\n(a) $7^2$\n(b) $14^2$\n(c) $(\\sqrt{29})^2$\n(d) $\\sqrt{16}$\n(e) $\\sqrt{5^2 + 12^2}$\n(f) $\\sqrt{37^2 - 35^2}$",
       "(a) $49$  (b) $196$  (c) $29$  (d) $4$  (e) $13$  (f) $12$")
cb.add(K, N, 2, 18, "Ex 5.2 Q2", "short_answer", "Find the unknown $a$ in the given right-angled triangle $ABC$ ($\\angle C = 90^\\circ, AC = 16, BC = 12, AB = a$).", "$20$",
       figure=fig("ex5_2_2", 215, (0.11, 0.35, 0.25, 0.47)))
cb.add(K, N, 3, 18, "Ex 5.2 Q3", "short_answer", "Find the unknown $b$ in the given right-angled triangle $DEF$ ($\\angle D = 90^\\circ, DE = 24, DF = 10, EF = b$).", "$26$",
       figure=fig("ex5_2_3", 215, (0.39, 0.35, 0.61, 0.45)))
cb.add(K, N, 4, 18, "Ex 5.2 Q4", "short_answer", "Find the unknown $c$ in the given right-angled triangle $PQR$ ($\\angle Q = 90^\\circ, PQ = 14, QR = 48, PR = c$).", "$50$",
       figure=fig("ex5_2_4", 215, (0.67, 0.35, 0.87, 0.44)))
cb.add(K, N, 5, 18, "Ex 5.2 Q5", "short_answer", "Find the unknown $d$ in the given right-angled triangle $XYZ$ ($\\angle Y = 90^\\circ, XY = 7.5, YZ = d, XZ = 12.5$).", "$10$",
       figure=fig("ex5_2_5", 215, (0.11, 0.49, 0.29, 0.58)))
cb.add(K, N, 6, 18, "Ex 5.2 Q6", "short_answer", "Find the unknown $f$ in the given right-angled triangle $ABC$ ($\\angle B = 90^\\circ, AB = 30, AC = 34, BC = f$).", "$16$",
       figure=fig("ex5_2_6", 215, (0.39, 0.49, 0.59, 0.58)))
cb.add(K, N, 7, 18, "Ex 5.2 Q7", "short_answer", "Find the unknown $g$ in the given right-angled triangle $DEF$ ($\\angle E = 90^\\circ, DE = 80, DF = 82, EF = g$).", "$18$",
       figure=fig("ex5_2_7", 215, (0.67, 0.49, 0.87, 0.57)))
cb.add(K, N, 8, 18, "Ex 5.2 Q8", "short_answer", "Find the unknown $h$ in the given right-angled triangle $PQR$ ($\\angle Q = 90^\\circ, PQ = 4, PR = 8, QR = h$).", "$6.93$",
       figure=fig("ex5_2_8", 215, (0.11, 0.60, 0.33, 0.69)))
cb.add(K, N, 9, 18, "Ex 5.2 Q9", "short_answer", "Find the unknown $k$ in the given right-angled triangle $XYZ$ ($\\angle Y = 90^\\circ, XY = k, YZ = 13, XZ = 15$).", "$7.48$",
       figure=fig("ex5_2_9", 215, (0.39, 0.60, 0.52, 0.71)))
cb.add(K, N, 10, 18, "Ex 5.2 Q10", "short_answer", "Find the unknown $m$ in the given right-angled triangle $ABC$ ($\\angle B = 90^\\circ, AB = 7, BC = 7, AC = m$).", "$9.90$",
       figure=fig("ex5_2_10", 215, (0.66, 0.60, 0.82, 0.71)))
cb.add(K, N, 11, 18, "Ex 5.2 Q11", "short_answer", "Find the unknown $x$ in the given right-angled triangle $ABC$ ($\\angle A = 90^\\circ, AB = x\\text{ cm}, AC = x\\text{ cm}, BC = \\sqrt{72}\\text{ cm}$). (Leave the answer in surd form if necessary.)", "$6$",
       figure=fig("ex5_2_11", 215, (0.11, 0.75, 0.31, 0.86)))
cb.add(K, N, 12, 18, "Ex 5.2 Q12", "short_answer", "Find the unknown $y$ in the given right-angled triangle $LMN$ ($\\angle L = 90^\\circ, LM = \\sqrt{7}\\text{ cm}, LN = \\sqrt{11}\\text{ cm}, MN = y\\text{ cm}$). (Leave the answer in surd form if necessary.)", "$\\sqrt{18}$",
       figure=fig("ex5_2_12", 215, (0.39, 0.75, 0.62, 0.86)))
cb.add(K, N, 13, 19, "Ex 5.2 Q13", "short_answer",
       "In the figure, $\\angle A = 90^\\circ$, $AB = 20\\text{ cm}$ and $AC = 21\\text{ cm}$.\n(a) Find $BC$.\n(b) Find the perimeter of $\\triangle ABC$.",
       "(a) $29\\text{ cm}$  (b) $70\\text{ cm}$",
       figure=fig("ex5_2_13", 216, (0.75, 0.06, 0.95, 0.16)))
cb.add(K, N, 14, 19, "Ex 5.2 Q14", "short_answer",
       "In the figure, $\\angle Q = 90^\\circ$, $PR = \\sqrt{45}\\text{ cm}$ and $PQ = 3\\text{ cm}$.\n(a) Find $QR$.\n(b) Find the area of $\\triangle PQR$.",
       "(a) $6\\text{ cm}$  (b) $9\\text{ cm}^2$",
       figure=fig("ex5_2_14", 216, (0.77, 0.17, 0.94, 0.27)))
cb.add(K, N, 15, 19, "Ex 5.2 Q15", "short_answer",
       "Which of the following triangles has a longer hypotenuse? Explain your answer.\n($\\triangle ABC$: $\\angle A = 90^\\circ, AB = 2\\text{ cm}, AC = 1.2\\text{ cm}$; $\\triangle XYZ$: $\\angle Y = 90^\\circ, XY = 1.6\\text{ cm}, YZ = 1.9\\text{ cm}$)",
       "$\\triangle XYZ$",
       figure=fig("ex5_2_15", 216, (0.22, 0.31, 0.61, 0.41)))
cb.add(K, N, 16, 19, "Ex 5.2 Q16", "short_answer",
       "Find the unknown $x$ in the figure. $ABCD$ is a rectangle ($AB = 6\\text{ cm}, BC = 10\\text{ cm}, AC = x\\text{ cm}$).",
       "$11.7$",
       figure=fig("ex5_2_16", 216, (0.14, 0.46, 0.32, 0.55)))
cb.add(K, N, 17, 19, "Ex 5.2 Q17", "short_answer",
       "Find the unknown $y$ in the figure. $EFGH$ is a square ($EF = 8\\text{ cm}, FH = y\\text{ cm}$).",
       "$11.3$",
       figure=fig("ex5_2_17", 216, (0.42, 0.46, 0.56, 0.55)))
cb.add(K, N, 18, 19, "Ex 5.2 Q18", "short_answer",
       "Find the unknowns $x$ and $y$ in the figure. $BDC$ is a straight line ($AD \\perp BC, AB = 10\\text{ cm}, AD = 8\\text{ cm}, BD = x\\text{ cm}, DC = 15\\text{ cm}, AC = y\\text{ cm}$).",
       "$x = 6, y = 17$",
       figure=fig("ex5_2_18", 216, (0.13, 0.61, 0.37, 0.70)))
cb.add(K, N, 19, 19, "Ex 5.2 Q19", "short_answer",
       "Find the unknowns $q$ and $r$ in the figure ($\\angle PQR = \\angle QRS = 90^\\circ, PQ = 16, PR = 34, QR = q, RS = 72, QS = r$).",
       "$q = 30, r = 78$",
       figure=fig("ex5_2_19", 216, (0.42, 0.60, 0.67, 0.70)))
cb.add(K, N, 20, 19, "Ex 5.2 Q20", "short_answer",
       "In the figure, $PQRS$ is a square. If $PR = \\sqrt{50}\\text{ cm}$, find the perimeter of $PQRS$.",
       "$20\\text{ cm}$",
       figure=fig("ex5_2_20", 216, (0.83, 0.71, 0.94, 0.80)))
cb.add(K, N, 21, 19, "Ex 5.2 Q21", "short_answer",
       "In the figure, $\\triangle ABE$ is a right-angled triangle and $BCDE$ is a square. It is given that $\\angle BAE = 90^\\circ$ and $AB = AE = \\sqrt{2}\\text{ cm}$.\n(a) Find $BE$.\n(b) Find the area of pentagon $ABCDE$.",
       "(a) $2\\text{ cm}$  (b) $5\\text{ cm}^2$",
       figure=fig("ex5_2_21", 216, (0.81, 0.82, 0.96, 0.94)))
cb.add(K, N, 22, 20, "Ex 5.2 Q22", "short_answer",
       "The figure shows a trapezium $ABCD$ with $AB = 15\\text{ cm}$, $BC = 30\\text{ cm}$ and $CD = 17\\text{ cm}$.\n(a) Find $AD$.\n(b) Find the area of $ABCD$.",
       "(a) $22\\text{ cm}$  (b) $390\\text{ cm}^2$",
       figure=fig("ex5_2_22", 217, (0.72, 0.09, 0.92, 0.19)))
cb.add(K, N, 23, 20, "Ex 5.2 Q23", "short_answer",
       "The figure shows a trapezium $ABCD$ with $AD // BC$. $E$ is a point lying on $BC$ such that $AE \\perp BC$. It is given that $AB = 35\\text{ cm}$, $AD = 17\\text{ cm}$, $AE = 21\\text{ cm}$ and $CD = 29\\text{ cm}$.\n(a) Find $BC$.\n(b) Find the area of $ABCD$.",
       "(a) $65\\text{ cm}$  (b) $861\\text{ cm}^2$",
       figure=fig("ex5_2_23", 217, (0.68, 0.20, 0.92, 0.29)))
cb.add(K, N, 24, 20, "Ex 5.2 Q24", "short_answer",
       "In the figure, $EFG$ is a straight line. $EH = 21\\text{ cm}$, $FG = 8\\text{ cm}$, $FH = 29\\text{ cm}$ and $\\angle GEH = 90^\\circ$.\n(a) Find $EF$.\n(b) Find $GH$.",
       "(a) $20\\text{ cm}$  (b) $35\\text{ cm}$",
       figure=fig("ex5_2_24", 217, (0.76, 0.31, 0.92, 0.44)))
cb.add(K, N, 25, 20, "Ex 5.2 Q25", "short_answer",
       "In the figure, $ADC$ is a straight line. $AC = 3.75\\text{ cm}$, $BC = 4.25\\text{ cm}$, $BD = 2.5\\text{ cm}$ and $\\angle BAC = 90^\\circ$.\n(a) Find $AB$.\n(b) Find $CD$.",
       "(a) $2\\text{ cm}$  (b) $2.25\\text{ cm}$",
       figure=fig("ex5_2_25", 217, (0.69, 0.46, 0.92, 0.56)))
cb.add(K, N, 26, 20, "Ex 5.2 Q26", "short_answer",
       "In the figure, $ABCED$ is a pentagon which is formed by cutting out $\\triangle CDE$ from square $ABCD$.\n(a) Find $AB$ in surd form.\n(b) Find the area of $ABCED$.",
       "(a) $\\sqrt{52}\\text{ cm}$  (b) $40\\text{ cm}^2$",
       figure=fig("ex5_2_26", 217, (0.76, 0.57, 0.92, 0.69)))
cb.add(K, N, 27, 20, "Ex 5.2 Q27", "short_answer",
       "In the figure, $\\triangle ABC$ and $\\triangle ABD$ are two right-angled triangles.\n(a) Find $AB$ and $BD$.\n(b) Find the area of quadrilateral $ADBC$.",
       "(a) $AB = 8\\text{ cm}, BD = 7.94\\text{ cm}$  (b) $19.8\\text{ cm}^2$",
       figure=fig("ex5_2_27", 217, (0.69, 0.70, 0.93, 0.82)))
cb.add(K, N, 28, 21, "Ex 5.2 Q28", "short_answer",
       "In the figure, $\\triangle ACD$ is a triangle with area $360\\text{ cm}^2$. $B$ is a point lying on $AC$ such that $DB \\perp AC$.\n(a) Find $BD$.\n(b) Find $CD$.",
       "(a) $18\\text{ cm}$  (b) $37.2\\text{ cm}$",
       figure=fig("ex5_2_28", 218, (0.71, 0.06, 0.95, 0.18)))
cb.add(K, N, 29, 21, "Ex 5.2 Q29", "short_answer",
       "In the figure, $AC : BC = 5 : 12$.\n(a) Find $AC$ and $BC$.\n(b) Find the area of $\\triangle ABC$.",
       "(a) $AC = 15\\text{ cm}, BC = 36\\text{ cm}$  (b) $270\\text{ cm}^2$",
       figure=fig("ex5_2_29", 218, (0.73, 0.19, 0.96, 0.28)))
cb.add(K, N, 30, 21, "Ex 5.2 Q30", "short_answer",
       "(a) Expand $(27 - x)^2$.\n(b) In the figure, the perimeter of $\\triangle PQR$ is $36\\text{ cm}$.\n(i) Express $QR$ in terms of $x$.\n(ii) If $\\angle PQR = 90^\\circ$, find the value of $x$.",
       "(a) $x^2 - 54x + 729$  (b) (i) $(27 - x)\\text{ cm}$  (ii) $15$",
       figure=fig("ex5_2_30", 218, (0.73, 0.29, 0.95, 0.39)))
cb.add(K, N, 31, 21, "Ex 5.2 Q31", "short_answer",
       "In the figure, $ABCD$ and $CEFG$ are two squares. $CE : BC = 1 : 2$ and $\\angle ACF = 90^\\circ$. Let $CE = x\\text{ cm}$.\n(a) Express $AC$ and $CF$ in terms of $x$. (Leave the answers in surd form.)\n(b) If $AF = \\sqrt{90}\\text{ cm}$, find the value of $x$.",
       "(a) $AC = \\sqrt{8x^2}\\text{ cm}, CF = \\sqrt{2x^2}\\text{ cm}$  (b) $3$",
       figure=fig("ex5_2_31", 218, (0.73, 0.40, 0.95, 0.54)))
cb.add(K, N, 32, 21, "Ex 5.2 Q32", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $E$ is a point lying on $BC$ such that $AE \\perp BC$ and $BE : CE = 5 : 6$.\n(a) Find $AE$.\n(b) Is $\\triangle ABC$ an isosceles triangle? Explain your answer.",
       "(a) $20\\text{ cm}$  (b) No",
       figure=fig("ex5_2_32", 218, (0.73, 0.58, 0.95, 0.67)))
cb.add(K, N, 33, 21, "Ex 5.2 Q33", "short_answer",
       "In the figure, $ABCD$, $DEFG$ and $AGHI$ are squares with sides $a$, $b$ and $c$ respectively. All the triangles are identical. Prove that $a^2 + b^2 = c^2$.",
       "Proof: Area of $ABCD$ + area of $DEFG$ = area of $AGHI$ by rearrangement of the 4 identical triangles, so $a^2 + b^2 = c^2$.",
       figure=fig("ex5_2_33", 218, (0.19, 0.72, 0.65, 0.88)))

# ==================== 05.08 Exercise 5.3 (1 - 17) ====================
N = "05.08 Exercise 5.3"
K = "ex5_3"
cb.add(K, N, 1, 27, "Ex 5.3 Q1", "short_answer",
       "Determine whether triangles with the following side lengths are right-angled triangles.\n(a) $2, 3, 4$\n(b) $6, 8, 10$\n(c) $10, 24, 26$\n(d) $25, 15, 20$",
       "(a) No  (b) Yes  (c) Yes  (d) Yes")
cb.add(K, N, 2, 27, "Ex 5.3 Q2", "short_answer", "Determine whether $\\triangle PQR$ ($PQ = 16, QR = 30, PR = 34$) is a right-angled triangle. If it is, state which angle is the right angle.", "Yes, $\\angle PQR$",
       figure=fig("ex5_3_2", 224, (0.14, 0.28, 0.25, 0.40)))
cb.add(K, N, 3, 27, "Ex 5.3 Q3", "short_answer", "Determine whether $\\triangle DEF$ ($DE = 11, EF = 7, DF = 13$) is a right-angled triangle. If it is, state which angle is the right angle.", "No",
       figure=fig("ex5_3_3", 224, (0.42, 0.28, 0.58, 0.37)))
cb.add(K, N, 4, 27, "Ex 5.3 Q4", "short_answer", "Determine whether $\\triangle ABC$ ($AB = 17, BC = 18, AC = 6$) is a right-angled triangle. If it is, state which angle is the right angle.", "No",
       figure=fig("ex5_3_4", 224, (0.69, 0.28, 0.89, 0.37)))
cb.add(K, N, 5, 27, "Ex 5.3 Q5", "short_answer", "Determine whether $\\triangle ABC$ ($AB = 6.6, AC = 11.2, BC = 13$) is a right-angled triangle. If it is, state which angle is the right angle.", "Yes, $\\angle BAC$",
       figure=fig("ex5_3_5", 224, (0.14, 0.40, 0.34, 0.50)))
cb.add(K, N, 6, 27, "Ex 5.3 Q6", "short_answer", "Determine whether $\\triangle XYZ$ ($XY = 9, XZ = 21.6, YZ = 23.4$) is a right-angled triangle. If it is, state which angle is the right angle.", "Yes, $\\angle YXZ$",
       figure=fig("ex5_3_6", 224, (0.42, 0.40, 0.61, 0.50)))
cb.add(K, N, 7, 27, "Ex 5.3 Q7", "short_answer", "Determine whether $\\triangle ABC$ ($AC = 3, BC = \\sqrt{3}, AB = \\sqrt{12}$) is a right-angled triangle. If it is, state which angle is the right angle.", "Yes, $\\angle ACB$",
       figure=fig("ex5_3_7", 224, (0.69, 0.40, 0.86, 0.51)))
cb.add(K, N, 8, 27, "Ex 5.3 Q8", "short_answer",
       "In the figure, $AB = 7.2\\text{ cm}$, $BC = 12\\text{ cm}$ and $AC = 9.6\\text{ cm}$.\n(a) Prove that $\\angle BAC = 90^\\circ$.\n(b) Find the area of $\\triangle ABC$.",
       "(a) Proof: $7.2^2 + 9.6^2 = 144 = 12^2$.  (b) $34.56\\text{ cm}^2$",
       figure=fig("ex5_3_8", 224, (0.77, 0.51, 0.95, 0.61)))
cb.add(K, N, 9, 27, "Ex 5.3 Q9", "short_answer",
       "In $\\triangle XYZ$, $XY = \\sqrt{24}\\text{ cm}$, $YZ = 5\\text{ cm}$ and $XZ = 7\\text{ cm}$.\n(a) Prove that $\\triangle XYZ$ is a right-angled triangle.\n(b) Find the area of $\\triangle XYZ$ correct to 3 significant figures.",
       "(a) Proof: $(\\sqrt{24})^2 + 5^2 = 49 = 7^2$.  (b) $12.2\\text{ cm}^2$")
cb.add(K, N, 10, 27, "Ex 5.3 Q10", "short_answer",
       "In the figure, $BC = 21$, $AB = 14.5$ and $AD = 10$. $D$ is the mid-point of $BC$. Prove that $AD$ is perpendicular to $BC$.",
       "Proof: $BD = 10.5$, $AD^2 + BD^2 = 10^2 + 10.5^2 = 210.25 = 14.5^2 = AB^2$, so $AD \\perp BC$.",
       figure=fig("ex5_3_10", 224, (0.73, 0.69, 0.95, 0.80)))
cb.add(K, N, 11, 27, "Ex 5.3 Q11", "short_answer",
       "In the figure, $M$ and $N$ are the mid-points of $AB$ and $BC$ respectively. It is given that $AB = 5.4$, $BC = 9$ and $MN = 3.6$. Prove that $\\triangle BMN$ is a right-angled triangle.",
       "Proof: $BM = 2.7, BN = 4.5$, $2.7^2 + 3.6^2 = 20.25 = 4.5^2$, so $\\triangle BMN$ is a right-angled triangle.",
       figure=fig("ex5_3_11", 224, (0.77, 0.82, 0.95, 0.93)))
cb.add(K, N, 12, 28, "Ex 5.3 Q12", "short_answer",
       "The figure shows a quadrilateral $ABCD$, where $DC \\perp BC$, $AB = 48\\text{ m}$, $BC = 40\\text{ m}$, $CD = 30\\text{ m}$ and $AD = 14\\text{ m}$.\n(a) Find $BD$.\n(b) Prove that $\\triangle ABD$ is a right-angled triangle.",
       "(a) $50\\text{ m}$  (b) Proof: $14^2 + 48^2 = 2500 = 50^2$.",
       figure=fig("ex5_3_12", 225, (0.75, 0.09, 0.92, 0.21)))
cb.add(K, N, 13, 28, "Ex 5.3 Q13", "short_answer",
       "In the figure, $\\angle WYZ = 90^\\circ$.\n(a) Find $WY$.\n(b) Is $XYZ$ a straight line? Explain your answer.",
       "(a) $33\\text{ cm}$  (b) Yes",
       figure=fig("ex5_3_13", 225, (0.69, 0.22, 0.95, 0.31)))
cb.add(K, N, 14, 28, "Ex 5.3 Q14", "short_answer",
       "In the figure, $ABCD$ is a quadrilateral with $\\angle BCD = 90^\\circ$. $E$ is the mid-point of $BD$.\n(a) Prove that $\\triangle ABE$ is a right-angled triangle.\n(b) Find the area of $ABCD$.",
       "(a) Proof: $BD = 10$, $BE = 5$, $5^2 + 12^2 = 169 = 13^2$.  (b) $84\\text{ cm}^2$",
       figure=fig("ex5_3_14", 225, (0.71, 0.33, 0.92, 0.46)))
cb.add(K, N, 15, 28, "Ex 5.3 Q15", "short_answer",
       "In the figure, $PQ : QR : PR = 8 : 17 : 15$.\n(a) Prove that $\\angle QPR = 90^\\circ$.\n(b) If the area of $\\triangle PQR$ is $960\\text{ cm}^2$, find its perimeter.",
       "(a) Proof: $8^2 + 15^2 = 289 = 17^2$.  (b) $160\\text{ cm}$",
       figure=fig("ex5_3_15", 225, (0.75, 0.47, 0.92, 0.57)))
cb.add(K, N, 16, 28, "Ex 5.3 Q16", "short_answer",
       "In the figure, $AD = 12\\text{ cm}$, $AB = 16\\text{ cm}$, $BC = 30\\text{ cm}$, $BD = 20\\text{ cm}$ and $AC = 34\\text{ cm}$.\n(a) Prove that $\\angle BAD = 90^\\circ$.\n(b) Is $AD$ parallel to $BC$? Explain your answer.",
       "(a) Proof: $12^2 + 16^2 = 400 = 20^2$.  (b) Yes",
       figure=fig("ex5_3_16", 225, (0.71, 0.57, 0.91, 0.67)))
cb.add(K, N, 17, 28, "Ex 5.3 Q17", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $E$ is the mid-point of $AB$. $F$ is a point lying on $BC$ such that $CF = 2BF$. Let $AE = x\\text{ cm}$ and $BF = y\\text{ cm}$.\n(a) Express $DE$, $EF$ and $DF$ in terms of $x$ and $y$. (Leave the answers in surd form.)\n(b) It is given that $x = y$.\n(i) Is $\\triangle DEF$ a right-angled triangle? Explain your answer.\n(ii) If the area of $ABCD$ is $30\\text{ cm}^2$, find the area of $\\triangle DEF$.",
       "(a) $DE = \\sqrt{x^2 + 9y^2}\\text{ cm}, EF = \\sqrt{x^2 + y^2}\\text{ cm}, DF = \\sqrt{4x^2 + 4y^2}\\text{ cm}$  (b) (i) Yes  (ii) $10\\text{ cm}^2$",
       figure=fig("ex5_3_17", 225, (0.71, 0.72, 0.92, 0.83)))

# ==================== 05.09 Exercise 5.4 (1 - 24) ====================
N = "05.09 Exercise 5.4"
K = "ex5_4"
cb.add(K, N, 1, 34, "Ex 5.4 Q1", "short_answer",
       "In the figure, the horizontal distance and the vertical distance of a road are $315\\text{ m}$ and $80\\text{ m}$ respectively. If the length of the road is $x\\text{ m}$, find the value of $x$.",
       "$325$",
       figure=fig("ex5_4_1", 231, (0.68, 0.21, 0.92, 0.28)))
cb.add(K, N, 2, 34, "Ex 5.4 Q2", "short_answer",
       "In the figure, a rod $AB$ of length $3.4\\text{ m}$ leans against a vertical wall $AC$, and the foot $B$ of the rod is $3\\text{ m}$ away from the wall. Find the distance between the top $A$ of the rod and the ground.",
       "$1.6\\text{ m}$",
       figure=fig("ex5_4_2", 231, (0.75, 0.30, 0.92, 0.38)))
cb.add(K, N, 3, 34, "Ex 5.4 Q3", "short_answer",
       "The figure shows a vertical flagpole $AC$ of length $2.4\\text{ m}$ fixed by a rope of length $2\\text{ m}$. One end of the rope is attached to the mid-point $D$ of $AC$ while the other end is tied to the ground at $B$. Find the distance between $B$ and $C$.",
       "$1.6\\text{ m}$",
       figure=fig("ex5_4_3", 231, (0.74, 0.40, 0.92, 0.49)))
cb.add(K, N, 4, 34, "Ex 5.4 Q4", "short_answer",
       "Ivy drives $33\\text{ km}$ due east and then $56\\text{ km}$ due north. How far is she from the starting point now?",
       "$65\\text{ km}$")
cb.add(K, N, 5, 34, "Ex 5.4 Q5", "short_answer",
       "Alice and Ben leave the cultural centre $C$. Alice walks $600\\text{ m}$ in the south-west direction to reach her home $A$ while Ben walks $860\\text{ m}$ in the south-east direction to reach his home $B$. Find the distance between their homes.",
       "$1050\\text{ m}$",
       figure=fig("ex5_4_5", 231, (0.68, 0.56, 0.92, 0.67)))
cb.add(K, N, 6, 34, "Ex 5.4 Q6", "short_answer",
       "In the figure, $A(12, 0)$ and $B(0, -5)$ are the two ends of a string on a rectangular coordinate plane. Suppose that $1$ unit on the coordinate plane represents $1\\text{ cm}$.\n(a) Find $OA$ and $OB$ in cm.\n(b) Find the length of the string.",
       "(a) $OA = 12\\text{ cm}, OB = 5\\text{ cm}$  (b) $13\\text{ cm}$",
       figure=fig("ex5_4_6", 231, (0.69, 0.68, 0.92, 0.79)))
cb.add(K, N, 7, 35, "Ex 5.4 Q7", "short_answer",
       "In the figure, the dimensions of a rectangular window frame are $80\\text{ cm} \\times 70\\text{ cm}$. Sam puts tape along the two diagonals of the window. Find the total length of the tape.",
       "$213\\text{ cm}$",
       figure=fig("ex5_4_7", 232, (0.77, 0.07, 0.91, 0.16)))
cb.add(K, N, 8, 35, "Ex 5.4 Q8", "short_answer",
       "Carmen drives $1.7\\text{ km}$ due west from her home $H$ to reach shopping mall $S$, and then drives $2.6\\text{ km}$ due south to reach restaurant $R$. Finally, she returns home directly from the restaurant. Find the total distance she drives.",
       "$7.41\\text{ km}$",
       figure=fig("ex5_4_8", 232, (0.76, 0.17, 0.95, 0.28)))
cb.add(K, N, 9, 35, "Ex 5.4 Q9", "short_answer",
       "In the figure, the area of a square paper $ABCD$ is $50\\text{ cm}^2$. John folds the paper along its diagonal $BD$ to form a triangle. Find the length of the longest side of the triangle.",
       "$10\\text{ cm}$",
       figure=fig("ex5_4_9", 232, (0.77, 0.29, 0.91, 0.39)))
cb.add(K, N, 10, 35, "Ex 5.4 Q10", "short_answer",
       "In the figure, park $P$ and temple $T$ are due north and west of bakery $B$ respectively. $P$ and $T$ are $150\\text{ m}$ apart. The distance between $B$ and $P$ is the same as that between $B$ and $T$. Find the total distance Daisy walks from $T$ to $P$ via $B$.",
       "$212\\text{ m}$",
       figure=fig("ex5_4_10", 232, (0.76, 0.40, 0.95, 0.51)))
cb.add(K, N, 11, 35, "Ex 5.4 Q11", "short_answer",
       "In the figure, the length and the width of a rectangular football pitch $PQRS$ are $100\\text{ m}$ and $60\\text{ m}$ respectively. Ken runs from $P$ to $R$ via $Q$ while Mary runs from $P$ to $R$ directly. How much farther will Ken run as compared to Mary?",
       "$43.4\\text{ m}$",
       figure=fig("ex5_4_11", 232, (0.74, 0.52, 0.94, 0.62)))
cb.add(K, N, 12, 35, "Ex 5.4 Q12", "short_answer",
       "In the figure, $LMN$ is a triangular field. It is given that $LM = 96\\text{ m}$, $MN = 146\\text{ m}$ and $LN = 110\\text{ m}$.\n(a) Prove that $\\triangle LMN$ is a right-angled triangle.\n(b) If each $\\text{m}^2$ of the field can accommodate $5$ people, how many people can the field accommodate?",
       "(a) Proof: $96^2 + 110^2 = 21316 = 146^2$.  (b) $26\\,400$",
       figure=fig("ex5_4_12", 232, (0.75, 0.64, 0.94, 0.73)))
cb.add(K, N, 13, 35, "Ex 5.4 Q13", "short_answer",
       "In the figure, the heights of the trees $AB$ and $CD$ are $19\\text{ m}$ and $24\\text{ m}$ respectively. The two trees are $36\\text{ m}$ apart. A bird flies from $A$ to $C$ directly. Find the distance the bird flies.",
       "$36.3\\text{ m}$",
       figure=fig("ex5_4_13", 232, (0.70, 0.77, 0.96, 0.88)))
cb.add(K, N, 14, 36, "Ex 5.4 Q14", "short_answer",
       "In the figure, the length of the diagonal of the screen of a tablet is $200\\text{ mm}$. The ratio of the length to the width of the screen is $4 : 3$.\n(a) Find the length and the width of the screen.\n(b) Find the area of the screen.",
       "(a) Length $= 160\\text{ mm}$, width $= 120\\text{ mm}$  (b) $19\\,200\\text{ mm}^2$",
       figure=fig("ex5_4_14", 233, (0.78, 0.07, 0.92, 0.16)))
cb.add(K, N, 15, 36, "Ex 5.4 Q15", "short_answer",
       "The figure shows a prism $ABCDEF$ with a triangular base. $AB = 10\\text{ cm}$, $AC = 12.5\\text{ cm}$, $CD = 8\\text{ cm}$ and $\\angle ABC = \\angle DFE = 90^\\circ$.\n(a) Find $BC$.\n(b) Find the volume of $ABCDEF$.",
       "(a) $7.5\\text{ cm}$  (b) $300\\text{ cm}^3$",
       figure=fig("ex5_4_15", 233, (0.76, 0.17, 0.92, 0.29)))
cb.add(K, N, 16, 36, "Ex 5.4 Q16", "short_answer",
       "Tony runs due west at a constant speed of $6\\text{ m/s}$ for $4$ minutes and then due south at a constant speed of $7\\text{ m/s}$ for $1$ minute.\n(a) Find the total distance Tony runs.\n(b) If he runs directly back to the starting point at a constant speed of $5\\text{ m/s}$, how long does he take to return to the starting point?",
       "(a) $1860\\text{ m}$  (b) $300\\text{ s}$ (or $5\\text{ minutes}$)")
cb.add(K, N, 17, 36, "Ex 5.4 Q17", "short_answer",
       "Henry walks $400\\text{ m}$ due east from $A$ to $B$ and then walks $440\\text{ m}$ due north to $C$. Finally he walks $500\\text{ m}$ due east to $D$.\n(a) Find the total distance he walks.\n(b) If he walks directly from $A$ to $D$, will the distance he walks be at least $300\\text{ m}$ less than that in (a)? Explain your answer.",
       "(a) $1340\\text{ m}$  (b) Yes",
       figure=fig("ex5_4_17", 233, (0.67, 0.42, 0.92, 0.54)))
cb.add(K, N, 18, 36, "Ex 5.4 Q18", "short_answer",
       "A tree with height $9\\text{ m}$ broke into two parts in a storm. One part was $x\\text{ m}$ from the base of the tree and it stood vertically on the horizontal ground. The other part fell down and the tip of the tree hit the ground $6\\text{ m}$ from the base. Find the value of $x$.",
       "$2.5$",
       figure=fig("ex5_4_18", 233, (0.67, 0.56, 0.92, 0.63)))
cb.add(K, N, 19, 36, "Ex 5.4 Q19", "short_answer",
       "In the figure, a ladder $AB$ of length $3\\text{ m}$ leans against a vertical wall. The foot $B$ of the ladder is $2.4\\text{ m}$ away from the wall.\n(a) Find the height of the top $A$ of the ladder from the ground.\n(b) Tom pushes the bottom of the ladder $0.5\\text{ m}$ towards the wall. He claims that the top of the ladder moves upwards by the same distance also. Do you agree? Explain your answer.",
       "(a) $1.8\\text{ m}$  (b) No",
       figure=fig("ex5_4_19", 233, (0.73, 0.65, 0.92, 0.76)))
cb.add(K, N, 20, 37, "Ex 5.4 Q20", "short_answer",
       "In the figure, a flagpole $ST$ of length $2.8\\text{ m}$ stands vertically on the horizontal ground $PTR$. $P$ and $R$ are $6.6\\text{ m}$ apart. The flagpole is supported by two strings $PS$ and $RS$. The length of $PS$ is $3.5\\text{ m}$.\n(a) Find the length of the string $RS$.\n(b) Are the strings perpendicular to each other? Explain your answer.",
       "(a) $5.3\\text{ m}$  (b) No",
       figure=fig("ex5_4_20", 234, (0.71, 0.07, 0.95, 0.17)))
cb.add(K, N, 21, 37, "Ex 5.4 Q21", "short_answer",
       "In the figure, $ABC$ is a triangular paper card with $AB = 13\\text{ cm}$, $BC = 14.4\\text{ cm}$ and $AC = 19.4\\text{ cm}$.\n(a) Determine whether $\\triangle ABC$ is a right-angled triangle.\n(b) Let $D$ be a point lying on $AC$ such that $BD \\perp AC$. $\\triangle ABD$ and $\\triangle BCD$ are formed by cutting $\\triangle ABC$ along $BD$. Find the total perimeter of the two triangles.",
       "(a) Yes  (b) $66.1\\text{ cm}$",
       figure=fig("ex5_4_21", 234, (0.74, 0.20, 0.95, 0.31)))
cb.add(K, N, 22, 37, "Ex 5.4 Q22", "short_answer",
       "In the figure, a ship sails at a constant speed of $150\\text{ km/h}$ for $56$ minutes from $Q$ due east to $R$. The distances from pier $P$ to $Q$ and $R$ are $265\\text{ km}$ and $225\\text{ km}$ respectively.\n(a) Prove that $R$ is due south of $P$.\n(b) The ship sails at the same speed for $3$ hours from $R$ due east to $S$ (not shown in the figure). Is the distance between $P$ and $S$ greater than $500\\text{ km}$? Explain your answer.",
       "(a) Proof: $QR = 140\\text{ km}$, $140^2 + 225^2 = 70225 = 265^2$, so $\\angle PRQ = 90^\\circ$.  (b) Yes",
       figure=fig("ex5_4_22", 234, (0.74, 0.34, 0.95, 0.49)))
cb.add(K, N, 23, 37, "Ex 5.4 Q23", "short_answer",
       "In the figure, $A(-3, 1)$, $B(9, 1)$, $C(4, 4)$ and $D(0, 4)$ are the vertices of the layout of a construction site on a rectangular coordinate plane. Suppose that $1$ unit on the coordinate plane represents $1\\text{ m}$.\n(a) What type of quadrilateral is $ABCD$?\n(b) Find the perimeter of the construction site.",
       "(a) Trapezium  (b) $26.1\\text{ m}$",
       figure=fig("ex5_4_23", 234, (0.69, 0.54, 0.95, 0.65)))
cb.add(K, N, 24, 37, "Ex 5.4 Q24", "short_answer",
       "In the figure, two buildings $A$ and $B$ are $100\\text{ m}$ and $150\\text{ m}$ away from the straight road $CD$ respectively. A shop $S$ is located on $CD$ such that the distance between $A$ and $S$ is the same as that between $B$ and $S$.\n(a) Find the distance between $C$ and $S$.\n(b) Is $AS$ perpendicular to $BS$? Explain your answer.\n(c) If a straight road is built to connect $A$ and $B$, find the shortest distance from $S$ to $AB$.",
       "(a) $150\\text{ m}$  (b) Yes  (c) $127\\text{ m}$",
       figure=fig("ex5_4_24", 234, (0.70, 0.67, 0.95, 0.80)))

# ==================== 05.10 Chapter Quiz (1 - 13) ====================
N = "05.10 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 38, "Chapter Quiz Q1", "short_answer", "Determine whether the following is true or false: $\\sqrt{4^2 + 5^2 + 8}$ is a surd.", "False")
cb.add(K, N, 2, 38, "Chapter Quiz Q2", "short_answer", "Determine whether the following is true or false: $\\sqrt{150}$ is greater than $12$.", "True")
cb.add(K, N, 3, 38, "Chapter Quiz Q3", "short_answer", "Determine whether the following is true or false: $-4$ and $4$ are the 5th roots of $1024$.", "False")
cb.add(K, N, 4, 38, "Chapter Quiz Q4", "short_answer", "Determine whether the following is true or false: The triangle with sides $7\\text{ cm}$, $15\\text{ cm}$ and $18\\text{ cm}$ is a right-angled triangle.", "False")
cb.add(K, N, 5, 38, "Chapter Quiz Q5", "single_choice",
       "If $\\sqrt{x} = 3$, then $\\sqrt[3]{x^2 - 17} =$", "B",
       options=["A. $-2$.", "B. $4$.", "C. $8$.", "D. $64$."])
cb.add(K, N, 6, 38, "Chapter Quiz Q6", "single_choice",
       "$ABC$ is a triangle with $AB = 4.2\\text{ cm}$, $BC = 5.8\\text{ cm}$ and $AC = 4\\text{ cm}$. Which of the following is true?", "C",
       options=["A. $\\triangle ABC$ is not a right-angled triangle.", "B. $\\angle B = 90^\\circ$.", "C. $\\angle A = 90^\\circ$.", "D. $\\angle C = 90^\\circ$."])
cb.add(K, N, 7, 38, "Chapter Quiz Q7", "single_choice",
       "Which of the following is/are NOT the possible lengths of the sides of a right-angled triangle?\nI. $1\\text{ cm}, 2\\text{ cm}, \\sqrt{5}\\text{ cm}$\nII. $2\\text{ cm}, \\sqrt{3}\\text{ cm}, 5\\text{ cm}$\nIII. $\\sqrt{2}\\text{ cm}, \\sqrt{2}\\text{ cm}, 4\\text{ cm}$",
       "D",
       options=["A. II only", "B. III only", "C. I and II only", "D. II and III only"])
cb.add(K, N, 8, 38, "Chapter Quiz Q8", "single_choice",
       "In the figure, the area of trapezium $ABCD$ is ($AB = 9.1\\text{ cm}, CD = 16.9\\text{ cm}, AD = 17.8\\text{ cm}, \\angle B = \\angle C = 90^\\circ$)",
       "A",
       options=["A. $208\\text{ cm}^2$.", "B. $231.4\\text{ cm}^2$.", "C. $416\\text{ cm}^2$.", "D. $462.8\\text{ cm}^2$."],
       figure=fig("cq5_8", 235, (0.71, 0.75, 0.92, 0.87)))
cb.add(K, N, 9, 39, "Chapter Quiz Q9", "short_answer",
       "Arrange $18$, $13$, $\\sqrt{190}$, $\\sqrt{120}$ in descending order using the symbol '$>$'.",
       "$18 > \\sqrt{190} > 13 > \\sqrt{120}$")
cb.add(K, N, 10, 39, "Chapter Quiz Q10", "short_answer",
       "The volume of a cube is $512\\text{ cm}^3$. Joyce uses $12$ sticks to make a model of the cube as shown in the figure. Find the total length of the sticks.",
       "$96\\text{ cm}$",
       figure=fig("cq5_10", 236, (0.79, 0.19, 0.94, 0.30)))
cb.add(K, N, 11, 39, "Chapter Quiz Q11", "short_answer",
       "At point $A$, a man walks $24\\text{ m}$ due north to point $B$ and then walks $45\\text{ m}$ due east to point $C$. Finally, he walks directly back to point $A$. If the total time taken is $80$ seconds, find his average speed in m/s.",
       "$1.5\\text{ m/s}$")
cb.add(K, N, 12, 39, "Chapter Quiz Q12", "short_answer",
       "In the figure, $\\angle PQR = \\angle QRS = \\angle RST = 90^\\circ$ ($PQ = 3\\text{ cm}, QR = 6\\text{ cm}, RS = 4\\text{ cm}, ST = 8\\text{ cm}$).\n(a) Find $PR$ and $RT$ in surd form.\n(b) Someone claims that the total length of $PR$ and $RT$ equals the length of $PT$. Do you agree? Explain your answer.",
       "(a) $PR = \\sqrt{45}\\text{ cm}, RT = \\sqrt{80}\\text{ cm}$  (b) Yes",
       figure=fig("cq5_12", 236, (0.71, 0.50, 0.95, 0.61)))
cb.add(K, N, 13, 39, "Chapter Quiz Q13", "short_answer",
       "In the figure, $AC \\perp BC$, $AB = 51\\text{ cm}$, $BC = 24\\text{ cm}$, $CD = 35\\text{ cm}$ and $AD = \\sqrt{800}\\text{ cm}$.\n(a) Find $AC$.\n(b) (i) Find $\\angle ADC$.\n(ii) Find the area of $\\triangle ADC$ correct to the nearest $\\text{cm}^2$.",
       "(a) $45\\text{ cm}$  (b) (i) $90^\\circ$  (ii) $495\\text{ cm}^2$",
       figure=fig("cq5_13", 236, (0.75, 0.68, 0.93, 0.83)))

# ==================== 05.11 Revision Exercise 5 (1 - 52) ====================
N = "05.11 Revision Exercise 5"
K = "revision_exercise"
cb.add(K, N, 1, 40, "Rev Ex 5 Q1", "short_answer",
       "Without using a calculator, find the square roots of the following numbers.\n(a) $144$\n(b) $1.69$\n(c) $\\frac{289}{196}$\n(d) $\\sqrt{256}$",
       "(a) $12, -12$  (b) $1.3, -1.3$  (c) $\\frac{17}{14}, -\\frac{17}{14}$  (d) $4, -4$")
cb.add(K, N, 2, 40, "Rev Ex 5 Q2", "short_answer",
       "Without using a calculator, find the $n$th roots of the following numbers.\n(a) $1000$ ($n = 3$)\n(b) $-1024$ ($n = 5$)\n(c) $729$ ($n = 6$)",
       "(a) $10$  (b) $-4$  (c) $3, -3$")
cb.add(K, N, 3, 40, "Rev Ex 5 Q3", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n(a) $-\\sqrt{0.09}$\n(b) $\\sqrt{10^2 - 6^2}$\n(c) $\\sqrt{(-7) \\times (-63)}$\n(d) $-\\sqrt[3]{\\frac{8}{343}}$\n(e) $\\sqrt[6]{17^2 - 15^2}$\n(f) $\\sqrt[5]{-243} \\times \\sqrt[4]{16}$",
       "(a) $-0.3$  (b) $8$  (c) $21$  (d) $-\\frac{2}{7}$  (e) $2$  (f) $-6$")
cb.add(K, N, 4, 40, "Rev Ex 5 Q4", "short_answer",
       "Without using a calculator, between which two consecutive integers does each of the following surds lie?\n(a) $\\sqrt{77}$\n(b) $\\sqrt{129}$\n(c) $\\sqrt{270}$",
       "(a) $8$ and $9$  (b) $11$ and $12$  (c) $16$ and $17$")
cb.add(K, N, 5, 40, "Rev Ex 5 Q5", "short_answer",
       "If the area of a square is $70\\text{ cm}^2$, find the side length of the square.",
       "$8.37\\text{ cm}$")
cb.add(K, N, 6, 40, "Rev Ex 5 Q6", "short_answer",
       "Find the unknowns in the following figures.\n(a) $\\triangle ABC$ ($\\angle A = 90^\\circ, AB = 7.6, AC = 5.7, BC = d$)\n(b) $\\triangle XYZ$ ($\\angle Z = 90^\\circ, XY = 7, YZ = \\sqrt{33}, XZ = e$)\n(c) $\\triangle PQR$ ($\\angle P = 90^\\circ, PQ = f, PR = 10, QR = \\sqrt{5}f$)",
       "(a) $9.5$  (b) $4$  (c) $5$",
       figure=fig("rev5_6", 237, (0.11, 0.61, 0.89, 0.72)))
cb.add(K, N, 7, 40, "Rev Ex 5 Q7", "short_answer",
       "Find the unknowns in the following figures.\n(a) $AB = 7.2, BC = x, AC = 9, CD = 12, AD = y$ ($\\angle B = \\angle ACD = 90^\\circ$)\n(b) $AB = 30, BC = 12.5, AC = x, AD = 9.1, CD = y$ ($\\angle B = \\angle D = 90^\\circ$)\n(c) $BCD$ is a straight line, $AB = 10, BC = \\sqrt{75}, CD = 2, AC = x, AD = y$ ($\\angle ACB = 90^\\circ$)",
       "(a) $x = 5.4, y = 15$  (b) $x = 32.5, y = 31.2$  (c) $x = 5, y = 5.39$",
       figure=fig("rev5_7", 237, (0.11, 0.75, 0.86, 0.87)))
cb.add(K, N, 8, 41, "Rev Ex 5 Q8", "short_answer",
       "In the figure, $PS // QR$, $\\angle PSQ = 90^\\circ$, $PQ = 20\\text{ cm}$, $PS = 14\\text{ cm}$ and $QR = 16\\text{ cm}$.\n(a) Find $\\angle RQS$.\n(b) Find $QS$ and $RS$ in surd form.",
       "(a) $90^\\circ$  (b) $QS = \\sqrt{204}\\text{ cm}, RS = \\sqrt{460}\\text{ cm}$",
       figure=fig("rev5_8", 238, (0.76, 0.06, 0.95, 0.16)))
cb.add(K, N, 9, 41, "Rev Ex 5 Q9", "short_answer",
       "The figure shows a rectangle $ABCD$ with $AB = 3\\text{ cm}$ and $AC = 7.8\\text{ cm}$. Find $AB : BC$.",
       "$5 : 12$",
       figure=fig("rev5_9", 238, (0.75, 0.17, 0.95, 0.25)))
cb.add(K, N, 10, 41, "Rev Ex 5 Q10", "short_answer",
       "In the figure, $RST$, $RWU$ and $SWPV$ are straight lines. The areas of squares $PQRS$ and $STUV$ are $25\\text{ cm}^2$ and $225\\text{ cm}^2$ respectively. Find $RU$.",
       "$25\\text{ cm}$",
       figure=fig("rev5_10", 238, (0.77, 0.26, 0.95, 0.36)))
cb.add(K, N, 11, 41, "Rev Ex 5 Q11", "short_answer",
       "Determine whether each of the following triangles is a right-angled triangle. If it is, state which angle is the right angle.\n(a) $\\triangle ABC$ ($AB = 2, BC = 2.7, AC = 3.45$)\n(b) $\\triangle PQR$ ($PQ = \\sqrt{26}, PR = \\sqrt{23}, QR = 7$)\n(c) $\\triangle STU$ ($ST = \\sqrt{1 + x^2}, TU = 1, SU = x$)",
       "(a) No  (b) Yes, $\\angle QPR$  (c) Yes, $\\angle SUT$",
       figure=fig("rev5_11", 238, (0.14, 0.43, 0.86, 0.54)))
cb.add(K, N, 12, 41, "Rev Ex 5 Q12", "short_answer",
       "In the figure, $D$ is a point lying on $AC$ such that $BD \\perp AC$. $AB = 12\\text{ cm}$, $AD = 6\\text{ cm}$ and $CD = 18\\text{ cm}$.\n(a) Find $BD$ and $BC$ in surd form.\n(b) Prove that $AB$ is perpendicular to $BC$.",
       "(a) $BD = \\sqrt{108}\\text{ cm}, BC = \\sqrt{432}\\text{ cm}$  (b) Proof: $12^2 + 432 = 576 = 24^2 = AC^2$, so $AB \\perp BC$.",
       figure=fig("rev5_12", 238, (0.74, 0.54, 0.95, 0.65)))
cb.add(K, N, 13, 41, "Rev Ex 5 Q13", "short_answer",
       "In $\\triangle ABC$, $AB = 4.2x\\text{ cm}$, $BC = 14.4x\\text{ cm}$ and $AC = 15x\\text{ cm}$, where $x > 0$.\n(a) Prove that $\\angle ABC = 90^\\circ$.\n(b) If the area of $\\triangle ABC$ is $756\\text{ cm}^2$, find the value of $x$.",
       "(a) Proof: $(4.2x)^2 + (14.4x)^2 = 225x^2 = (15x)^2$.  (b) $5$")
cb.add(K, N, 14, 41, "Rev Ex 5 Q14", "short_answer",
       "In $\\triangle PQR$, $PQ = 19.5\\text{ cm}$, $QR = 7.5\\text{ cm}$ and $PR = 18\\text{ cm}$.\n(a) Is $\\triangle PQR$ a right-angled triangle? If it is, state which angle is the right angle.\n(b) If $PR$ decreases by $3\\text{ cm}$, $QR$ increases by $3\\text{ cm}$ and $PQ$ remains unchanged, is $\\triangle PQR$ a right-angled triangle? Explain your answer.",
       "(a) Yes, $\\angle PRQ$  (b) No")
cb.add(K, N, 15, 41, "Rev Ex 5 Q15", "short_answer",
       "In the figure, the end of a ramp touches the ground $4.2\\text{ m}$ from the bottom of a step. If the height of the step is $30\\text{ cm}$, find the length of the ramp.",
       "$421\\text{ cm}$ (or $4.21\\text{ m}$)",
       figure=fig("rev5_15", 238, (0.71, 0.85, 0.95, 0.93)))
cb.add(K, N, 16, 42, "Rev Ex 5 Q16", "short_answer",
       "A car drives from $P$ due north to $Q$ for $30$ minutes and due east to $R$ for $2$ hours. If the car drives at a constant speed of $75\\text{ km/h}$ for the whole journey, find the distance between $P$ and $R$.",
       "$155\\text{ km}$",
       figure=fig("rev5_16", 239, (0.73, 0.06, 0.92, 0.15)))
cb.add(K, N, 17, 42, "Rev Ex 5 Q17", "short_answer",
       "Ken is flying a kite. The kite is attached to a string of length $24\\text{ m}$. One end of the string is held $1.5\\text{ m}$ above the ground. The horizontal distance between Ken and the kite is $18\\text{ m}$. Find the height of the kite above the ground.",
       "$17.4\\text{ m}$",
       figure=fig("rev5_17", 239, (0.72, 0.17, 0.92, 0.28)))
cb.add(K, N, 18, 42, "Rev Ex 5 Q18", "short_answer",
       "In the figure, $ABCD$ is a rectangular path. The path $AD$ is blocked. Initially, Sally walks from $A$ to $D$ via $B$ and $C$. Later, a shortcut $AC$ is built. She can walk from $A$ directly to $C$ and then to $D$. Find the distance Sally saves by taking the shortcut.",
       "$30\\text{ m}$",
       figure=fig("rev5_18", 239, (0.75, 0.30, 0.91, 0.39)))
cb.add(K, N, 19, 42, "Rev Ex 5 Q19", "short_answer",
       "The figure shows a triangular park $LMN$ where $LM = 138\\text{ m}$, $MN = 230\\text{ m}$ and $LN = 184\\text{ m}$.\n(a) Prove that $\\triangle LMN$ is a right-angled triangle.\n(b) The cost of laying new turf on the park is $\\$50/\\text{m}^2$. Is a funding of $\\$650\\,000$ sufficient to cover the cost? Explain your answer.",
       "(a) Proof: $138^2 + 184^2 = 52900 = 230^2$.  (b) Yes",
       figure=fig("rev5_19", 239, (0.69, 0.41, 0.92, 0.50)))
cb.add(K, N, 20, 42, "Rev Ex 5 Q20", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n(a) $\\sqrt{16^3}$\n(b) $\\sqrt[6]{9^3}$\n(c) $\\sqrt{\\sqrt{81}}$\n(d) $\\sqrt{\\sqrt[4]{25^2} - 1}$",
       "(a) $64$  (b) $3$  (c) $3$  (d) $2$")
cb.add(K, N, 21, 42, "Rev Ex 5 Q21", "short_answer",
       "(a) Without using a calculator, find the smallest integer that is larger than $\\sqrt{307}$.\n(b) If $3m - 1 < \\sqrt{307} < 3m$, where $m$ is an integer, find the value of $m$.",
       "(a) $18$  (b) $6$")
cb.add(K, N, 22, 42, "Rev Ex 5 Q22", "short_answer",
       "Someone claims that the integral parts of $\\sqrt{163}$ and $\\sqrt{185}$ are the same. Do you agree? Explain your answer.",
       "No")
cb.add(K, N, 23, 42, "Rev Ex 5 Q23", "short_answer",
       "A bottle has $2\\text{ L}$ of water. The water is poured into a cube shaped vessel without a lid. The vessel is fully filled with water without overflowing. If the bottle has $272\\text{ mL}$ of water left, find the total area of the wet surface of the vessel.",
       "$720\\text{ cm}^2$")
cb.add(K, N, 24, 42, "Rev Ex 5 Q24", "short_answer",
       "In the figure, the dimensions of the main entrance of John's home are $2.4\\text{ m} \\times 1.4\\text{ m}$. John bought a piece of circular board with radius $1.4\\text{ m}$. Can it pass through the entrance? Explain your answer.",
       "No",
       figure=fig("rev5_24", 239, (0.78, 0.82, 0.92, 0.94)))
cb.add(K, N, 25, 43, "Rev Ex 5 Q25", "short_answer",
       "In the figure, $AB = BC = CD = AE = 1\\text{ cm}$. Find $DE$.",
       "$2\\text{ cm}$",
       figure=fig("rev5_25", 240, (0.78, 0.06, 0.95, 0.18)))
cb.add(K, N, 26, 43, "Rev Ex 5 Q26", "short_answer",
       "The figure shows a right triangular prism $ABCDEF$. It is given that the perimeter of $\\triangle ABC$ is $18\\text{ cm}$.\n(a) Prove that $\\triangle ABC$ is a right-angled triangle.\n(b) Find the volume of the prism.\n(c) Find the total surface area of the prism.",
       "(a) Proof: $AB = 4.5, AC = 6, BC = 7.5$, $4.5^2 + 6^2 = 56.25 = 7.5^2$.  (b) $81\\text{ cm}^3$  (c) $135\\text{ cm}^2$",
       figure=fig("rev5_26", 240, (0.71, 0.19, 0.95, 0.29)))
cb.add(K, N, 27, 43, "Rev Ex 5 Q27", "short_answer",
       "In the figure, $C$ and $D$ are points lying on $BE$ such that $CD = DE = 5\\text{ cm}$. $AB = 31.2\\text{ cm}$, $AC = 13\\text{ cm}$ and $AD = 12\\text{ cm}$.\n(a) Find $\\angle ADB$ and $BE$.\n(b) Is $\\triangle ABE$ a right-angled triangle? Explain your answer.",
       "(a) $\\angle ADB = 90^\\circ, BE = 33.8\\text{ cm}$  (b) Yes",
       figure=fig("rev5_27", 240, (0.74, 0.31, 0.95, 0.41)))
cb.add(K, N, 28, 43, "Rev Ex 5 Q28", "short_answer",
       "In the figure, $\\triangle PQR$ is a right-angled triangle of area $216\\text{ cm}^2$. $S$ is a point lying on $QR$ such that $PS \\perp QR$. It is given that $PQ : PR = 3 : 4$.\n(a) Find $PQ$ and $PR$.\n(b) Find $PS$.\n(c) Find the area of $\\triangle PRS$.",
       "(a) $PQ = 18\\text{ cm}, PR = 24\\text{ cm}$  (b) $14.4\\text{ cm}$  (c) $138.24\\text{ cm}^2$",
       figure=fig("rev5_28", 240, (0.73, 0.42, 0.95, 0.51)))
cb.add(K, N, 29, 43, "Rev Ex 5 Q29", "short_answer",
       "In the figure, $ACE$ and $BCD$ are straight lines. $AB = BC$, $CD = DE$, $AC = \\sqrt{72}\\text{ cm}$, $CE = \\sqrt{200}\\text{ cm}$, $BC : CD = 3 : 5$ and $\\angle BAC = 45^\\circ$.\n(a) Find $BC$ and $CD$.\n(b) Find $\\angle CDE$.\n(c) Find $\\angle CED$.",
       "(a) $BC = 6\\text{ cm}, CD = 10\\text{ cm}$  (b) $90^\\circ$  (c) $45^\\circ$",
       figure=fig("rev5_29", 240, (0.70, 0.53, 0.95, 0.63)))
cb.add(K, N, 30, 43, "Rev Ex 5 Q30", "short_answer",
       "Peter runs $500\\text{ m}$ from $A$ due north to $B$ and then due east to $C$ at a constant speed of $5\\text{ m/s}$ for $4$ minutes. Sue runs $800\\text{ m}$ from $A$ due south to $D$ and then due west to $E$ at a constant speed of $4\\text{ m/s}$ for $375$ seconds.\n(a) Find $AE + AC$.\n(b) When they stop running, is the distance between them the same as the answer in (a)? Explain your answer.",
       "(a) $3000\\text{ m}$  (b) No",
       figure=fig("rev5_30", 240, (0.72, 0.64, 0.95, 0.77)))
cb.add(K, N, 31, 43, "Rev Ex 5 Q31", "short_answer",
       "The figure shows a vertical pendulum $OA$. When it swings from point $A$ to point $B$, the horizontal and the vertical distances between the lowest position and the highest position are $16\\text{ cm}$ and $9.6\\text{ cm}$ respectively. Find the length of $OA$.",
       "$\\frac{272}{15}\\text{ cm}$",
       figure=fig("rev5_31", 240, (0.74, 0.79, 0.95, 0.92)))
cb.add(K, N, 32, 44, "Rev Ex 5 Q32", "short_answer",
       "In the figure, an extension ladder $PQ$ leans against a vertical wall. The top $P$ of the ladder is $1.2\\text{ m}$ above the ground. If the ladder is extended $0.7\\text{ m}$ further without moving the foot of the ladder, then it will now lean $1\\text{ m}$ further up the wall. Find the horizontal distance between $Q$ and the wall correct to the nearest $0.1\\text{ m}$.",
       "$1.7\\text{ m}$",
       figure=fig("rev5_32", 241, (0.70, 0.06, 0.92, 0.18)))
cb.add(K, N, 33, 44, "Rev Ex 5 Q33", "short_answer",
       "In the figure, a hawk is at the top $A$ of a tree $AB$ with height $16\\text{ m}$. A snake is at point $C$ which is $32\\text{ m}$ away from $B$. The snake moves towards $B$ and the hawk flies directly to a point $D$ on $BC$ at the same time. The hawk catches the snake at $D$. If their speeds are the same, find $BD$.",
       "$12\\text{ m}$",
       figure=fig("rev5_33", 241, (0.67, 0.20, 0.92, 0.30)))
cb.add(K, N, 34, 44, "Rev Ex 5 Q34", "short_answer",
       "The figure shows four stations $P$, $Q$, $R$ and $S$ in a high speed rail network.\n(a) Prove that $PQ$ is perpendicular to $PS$.\n(b) Two more stations $U$ and $V$ are built on $QS$ such that $PU$ and $RV$ are the shortest distances from $P$ and $R$ to $QS$ respectively.\n(i) Find $PU$ and $RV$.\n(ii) Find $UV$.",
       "(a) Proof: $QS = 50\\text{ km}$, $14^2 + 48^2 = 2500 = 50^2$.  (b) (i) $PU = 13.44\\text{ km}, RV = 24\\text{ km}$  (ii) $28.08\\text{ km}$",
       figure=fig("rev5_34", 241, (0.67, 0.31, 0.92, 0.44)))
cb.add(K, N, 35, 44, "Rev Ex 5 Q35", "short_answer",
       "In the figure, $ABCD$ is a square paper card with side length $8\\text{ cm}$. The paper card is folded along $EH$ such that $CD$ becomes $GF$ where $F$ is a point lying on $AB$. Let $AE = x\\text{ cm}$.\n(a) Express $EF$ in terms of $x$.\n(b) It is given that $F$ is the mid-point of $AB$.\n(i) Considering $\\triangle AEF$, find $x$.\n(ii) If $EH = \\sqrt{80}\\text{ cm}$, find $GH$.",
       "(a) $(8 - x)\\text{ cm}$  (b) (i) $3$  (ii) $1\\text{ cm}$",
       figure=fig("rev5_35", 241, (0.74, 0.46, 0.92, 0.60)))
cb.add(K, N, 36, 44, "Rev Ex 5 Q36", "short_answer",
       "In the figure, $ADE$ and $BEC$ are straight lines and $AE \\perp BC$.\n(a) Considering $\\triangle ABE$ and $\\triangle BDE$, prove that $AB^2 - BD^2 = AE^2 - DE^2$.\n(b) Hence, prove that $AB^2 - BD^2 = AC^2 - CD^2$.\n(c) If $AB = 5\\text{ cm}$, $BD = \\sqrt{17}\\text{ cm}$ and $AC = \\sqrt{13}\\text{ cm}$, find $CD$ in surd form.",
       "(a) Proof by Pyth. theorem.  (b) Proof by Pyth. theorem.  (c) $\\sqrt{5}\\text{ cm}$",
       figure=fig("rev5_36", 241, (0.69, 0.68, 0.92, 0.78)))
cb.add(K, N, 37, 44, "Rev Ex 5 Q37", "short_answer",
       "In the figure, $D$ is a point lying on $AB$ such that $CD \\perp AB$ and $\\angle ACB = 90^\\circ$. Prove that $\\frac{1}{a^2} + \\frac{1}{b^2} = \\frac{1}{h^2}$.",
       "Proof: Area of $\\triangle ABC = \\frac{1}{2}ab = \\frac{1}{2}ch \\Rightarrow c^2 = \\frac{a^2b^2}{h^2}$. Since $a^2 + b^2 = c^2$, dividing by $a^2b^2$ gives $\\frac{1}{a^2} + \\frac{1}{b^2} = \\frac{1}{h^2}$.",
       figure=fig("rev5_37", 241, (0.72, 0.79, 0.92, 0.89)))
cb.add(K, N, 38, 45, "Rev Ex 5 Q38", "single_choice",
       "Calculate $\\sqrt{16} - \\sqrt[3]{-64} + \\sqrt[4]{256}$.", "B",
       options=["A. $4$", "B. $12$", "C. $24$", "D. $72$"])
cb.add(K, N, 39, 45, "Rev Ex 5 Q39", "single_choice",
       "Which of the following numbers is closest to $\\sqrt{200}$?", "A",
       options=["A. $14$", "B. $15$", "C. $16$", "D. $200$"])
cb.add(K, N, 40, 45, "Rev Ex 5 Q40", "single_choice",
       "Which of the following must be true?\nI. There is only one 5th root of $-24$.\nII. If $x^4 = 7$, then $x = \\sqrt[4]{7}$.\nIII. $\\sqrt[4]{625} = -5$ or $5$", "A",
       options=["A. I only", "B. II only", "C. II and III only", "D. I, II and III"])
cb.add(K, N, 41, 45, "Rev Ex 5 Q41", "single_choice",
       "If the area of each face of a cube is $64\\text{ cm}^2$, find the volume of the cube.", "C",
       options=["A. $64\\text{ cm}^3$", "B. $384\\text{ cm}^3$", "C. $512\\text{ cm}^3$", "D. $4096\\text{ cm}^3$"])
cb.add(K, N, 42, 45, "Rev Ex 5 Q42", "single_choice",
       "In the figure, if $15AB = 8BC$, find $AB$. ($\\angle B = 90^\\circ, AC = 6.8\\text{ cm}$)", "C",
       options=["A. $1.5\\text{ cm}$", "B. $2.3\\text{ cm}$", "C. $3.2\\text{ cm}$", "D. $6\\text{ cm}$"],
       figure=fig("rev5_42", 242, (0.29, 0.59, 0.46, 0.70)))
cb.add(K, N, 43, 45, "Rev Ex 5 Q43", "single_choice",
       "In the figure, the side lengths of squares $A$ and $B$ are $48\\text{ cm}$ and $55\\text{ cm}$ respectively. Find the area of square $C$.", "D",
       options=["A. $73\\text{ cm}^2$", "B. $1320\\text{ cm}^2$", "C. $2640\\text{ cm}^2$", "D. $5329\\text{ cm}^2$"],
       figure=fig("rev5_43", 242, (0.29, 0.72, 0.51, 0.87)))
cb.add(K, N, 44, 45, "Rev Ex 5 Q44", "single_choice",
       "Which of the following are the possible lengths of the sides of a right-angled triangle?\nI. $7.8\\text{ mm}, 10.4\\text{ mm}, 13\\text{ mm}$\nII. $3\\text{ m}, 3\\text{ m}, \\sqrt{18}\\text{ m}$\nIII. $15\\text{ cm}, 7\\text{ cm}, 18\\text{ cm}$", "A",
       options=["A. I and II only", "B. I and III only", "C. II and III only", "D. I, II and III"])
cb.add(K, N, 45, 45, "Rev Ex 5 Q45", "single_choice",
       "In the figure, $D$ is a point lying on $BC$ such that $AD \\perp BC$. Find $AB$ correct to the nearest cm.", "B",
       options=["A. $13\\text{ cm}$", "B. $14\\text{ cm}$", "C. $15\\text{ cm}$", "D. $16\\text{ cm}$"],
       figure=fig("rev5_45", 242, (0.74, 0.29, 0.95, 0.39)))
cb.add(K, N, 46, 45, "Rev Ex 5 Q46", "single_choice",
       "Cars $A$ and $B$ leave car park $P$ at the same time. Car $A$ travels in the north-west direction at a constant speed of $65\\text{ km/h}$. Car $B$ travels in the south-west direction at a constant speed of $72\\text{ km/h}$. Find the distance between cars $A$ and $B$ after $3$ hours.", "D",
       options=["A. $21\\text{ km}$", "B. $92.9\\text{ km}$", "C. $97\\text{ km}$", "D. $291\\text{ km}$"])
cb.add(K, N, 47, 45, "Rev Ex 5 Q47", "single_choice",
       "In the figure, find the height of $\\triangle PQR$ by considering $QR$ as the base.", "C",
       options=["A. $1.1\\text{ cm}$", "B. $1.68\\text{ cm}$", "C. $3.36\\text{ cm}$", "D. $3.5\\text{ cm}$"],
       figure=fig("rev5_47", 242, (0.72, 0.63, 0.93, 0.75)))
cb.add(K, N, 48, 46, "Rev Ex 5 Q48", "short_answer",
       "In the figure, $ABCD$ is a trapezium with $\\angle ABC = 90^\\circ$ and $AD // BC$. $E$ is a point lying on $AB$ such that $\\angle CED = 90^\\circ$. It is given that $AB = 56\\text{ cm}$, $AD = 15\\text{ cm}$, $BC = 48\\text{ cm}$ and $CE = 52\\text{ cm}$.\n(a) Find the length of $AE$.\n(b) Find the area of $\\triangle CDE$.\n(c) Is there a point $F$ lying on $CD$ such that the distance between $E$ and $F$ is less than $31\\text{ cm}$? Explain your answer.",
       "(a) $36\\text{ cm}$  (b) $1014\\text{ cm}^2$  (c) No",
       figure=fig("rev5_48", 243, (0.76, 0.09, 0.92, 0.24)))
cb.add(K, N, 49, 46, "Rev Ex 5 Q49", "short_answer",
       "In the figure, $ABCD$ is a rectangle. $E$ and $F$ are points lying on $BC$ and $CD$ respectively such that $\\angle BAE = \\angle CBF$. $AE$ and $BF$ intersect at $G$.\n(a) Is $\\triangle BEG$ a right-angled triangle? Explain your answer.\n(b) If $CD = 34\\text{ cm}$ and $AG = 30\\text{ cm}$, find $BG$.",
       "(a) Yes  (b) $16\\text{ cm}$",
       figure=fig("rev5_49", 243, (0.74, 0.26, 0.92, 0.37)))
cb.add(K, N, 50, 46, "Rev Ex 5 Q50", "single_choice",
       "In the figure, the volume of the solid right triangular prism is (Refer to HKDSE 2018 Paper 2 Q15)", "C",
       options=["A. $1680\\text{ cm}^3$.", "B. $1848\\text{ cm}^3$.", "C. $2520\\text{ cm}^3$.", "D. $2625\\text{ cm}^3$."],
       figure=fig("rev5_50", 243, (0.74, 0.38, 0.93, 0.50)))
cb.add(K, N, 51, 46, "Rev Ex 5 Q51", "single_choice",
       "In the figure, $BA \\perp AD$ and $ACD$ is a straight line. It is given that $AB = 15\\text{ cm}$ and $CD = 12\\text{ cm}$. If the area of $\\triangle BCD$ is greater than the area of $\\triangle ABC$ by $30\\text{ cm}^2$, then the perimeter of $\\triangle BCD$ is (Refer to HKDSE 2017 Paper 2 Q14)", "A",
       options=["A. $54\\text{ cm}$.", "B. $60\\text{ cm}$.", "C. $77\\text{ cm}$.", "D. $90\\text{ cm}$."],
       figure=fig("rev5_51", 243, (0.72, 0.53, 0.92, 0.65)))
cb.add(K, N, 52, 46, "Rev Ex 5 Q52", "single_choice",
       "In the figure, the length of the line segment joining $A$ and $H$ is (Refer to HKDSE 2017 Paper 2 Q19)", "D",
       options=["A. $6$.", "B. $7$.", "C. $8$.", "D. $10$."],
       figure=fig("rev5_52", 243, (0.67, 0.68, 0.92, 0.82)))

# ==================== 05.12 Investigation Task (1 - 2) ====================
N = "05.12 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 47, "Investigation Task Q1", "short_answer",
       "Consider $\\sqrt{5} = \\sqrt{2^2 + 1^2}$. Construct a right-angled triangle $ABO$ with legs $2$ units and $1$ unit. By considering $\\triangle ABO$, find the length of $OA$.",
       "$\\sqrt{5}\\text{ units}$",
       figure=fig("inv5_1", 244, (0.29, 0.25, 0.73, 0.36)))
cb.add(K, N, 2, 47, "Investigation Task Q2", "short_answer",
       "Draw an arc with centre $O$ and radius $OA$ with a pair of compasses to cut the number line at $C$. Using the result obtained in Q1, find the length of $OC$.",
       "$\\sqrt{5}\\text{ units}$")

cb.save("2A Chapter 5")
