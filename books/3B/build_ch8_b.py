import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3B", "ch8", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3B", "verify_sheets")
OUT_JSON = os.path.join(ROOT, "workspaces", "3B", "ch8", "part_b_items.json")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Classwork 8.21 (p78 = 8.43)
    ("fig_cw8b_21.png", 78, [724, 534, 922, 616]),
    # Consolidation 5 (p79 = 8.44)
    ("fig_c8b_5_3.png", 79, [722, 294, 914, 392]),
    ("fig_c8b_5_4.png", 79, [118, 418, 658, 974]),
    # Exercise 8.5 (p80 = 8.45)
    ("fig_ex85_11a.png", 80, [170, 686, 342, 756]),
    ("fig_ex85_11b.png", 80, [438, 672, 578, 768]),
    ("fig_ex85_11c.png", 80, [694, 668, 818, 758]),
    ("fig_ex85_12a.png", 80, [168, 822, 306, 926]),
    ("fig_ex85_12b.png", 80, [432, 814, 542, 940]),
    ("fig_ex85_12c.png", 80, [692, 814, 834, 938]),
    # Exercise 8.5 (p81 = 8.46)
    ("fig_ex85_13a.png", 81, [146, 94, 274, 232]),
    ("fig_ex85_13b.png", 81, [408, 96, 594, 196]),
    ("fig_ex85_13c.png", 81, [670, 94, 756, 214]),
    ("fig_ex85_14.png", 81, [760, 240, 920, 366]),
    ("fig_ex85_15.png", 81, [760, 384, 920, 486]),
    # Exercise 8.5 (p82 = 8.47)
    ("fig_ex85_21.png", 82, [138, 146, 368, 240]),
    ("fig_ex85_22.png", 82, [550, 138, 756, 248]),
    ("fig_ex85_23.png", 82, [138, 288, 376, 380]),
    ("fig_ex85_24.png", 82, [550, 286, 744, 386]),
    ("fig_ex85_25.png", 82, [732, 396, 942, 524]),
    ("fig_ex85_26.png", 82, [798, 536, 944, 654]),
    ("fig_ex85_27.png", 82, [778, 666, 940, 794]),
    ("fig_ex85_28.png", 82, [768, 804, 942, 938]),
    # Quick Drill 3 (p83 = 8.48)
    ("fig_qd8b_3.png", 83, [472, 740, 636, 802]),
    # Exercise 8.6 (p85 = 8.50)
    ("fig_ex86_1a.png", 85, [142, 232, 412, 342]),
    ("fig_ex86_1b.png", 85, [522, 210, 656, 352]),
    # Chapter Quiz (p100 = 8.65, p101 = 8.66)
    ("fig_quiz8_7.png", 100, [756, 542, 944, 670]),
    ("fig_quiz8_11.png", 101, [690, 98, 916, 250]),
    ("fig_quiz8_12.png", 101, [748, 306, 924, 404]),
    # Revision Exercise 8 (p102 = 8.67)
    ("fig_rev8_1.png", 102, [748, 174, 944, 250]),
    ("fig_rev8_3.png", 102, [746, 400, 942, 550]),
    ("fig_rev8_4.png", 102, [732, 568, 944, 682]),
    ("fig_rev8_5.png", 102, [728, 688, 942, 830]),
    ("fig_rev8_6.png", 102, [718, 844, 946, 980]),
    # Revision Exercise 8 (p103 = 8.68)
    ("fig_rev8_8.png", 103, [788, 144, 920, 254]),
    ("fig_rev8_9.png", 103, [742, 266, 918, 382]),
    ("fig_rev8_10.png", 103, [714, 396, 922, 506]),
    ("fig_rev8_11.png", 103, [754, 544, 912, 660]),
    # Revision Exercise 8 (p104 = 8.69)
    ("fig_rev8_16a.png", 104, [170, 174, 298, 254]),
    ("fig_rev8_16b.png", 104, [418, 174, 524, 260]),
    ("fig_rev8_17.png", 104, [792, 272, 944, 358]),
    # Revision Exercise 8 (p105 = 8.70)
    ("fig_rev8_26.png", 105, [238, 138, 540, 218]),
    ("fig_rev8_27.png", 105, [684, 272, 918, 378]),
    ("fig_rev8_28.png", 105, [708, 394, 922, 538]),
    ("fig_rev8_29.png", 105, [706, 550, 914, 700]),
    ("fig_rev8_30.png", 105, [742, 710, 914, 840]),
    ("fig_rev8_31.png", 105, [748, 858, 920, 930]),
    # Revision Exercise 8 (p106 = 8.71)
    ("fig_rev8_32.png", 106, [724, 72, 942, 174]),
    ("fig_rev8_40.png", 106, [714, 792, 942, 904]),
    # Revision Exercise 8 (p107 = 8.72)
    ("fig_rev8_42.png", 107, [206, 330, 404, 434]),
    ("fig_rev8_43.png", 107, [176, 594, 434, 722]),
    ("fig_rev8_46.png", 107, [670, 262, 814, 348]),
    # Revision Exercise 8 (p108 = 8.73)
    ("fig_rev8_51.png", 108, [718, 102, 946, 218]),
    ("fig_rev8_52.png", 108, [732, 262, 942, 392]),
    ("fig_rev8_53.png", 108, [770, 406, 942, 586]),
    ("fig_rev8_54.png", 108, [698, 592, 946, 694]),
    ("fig_rev8_55.png", 108, [770, 736, 942, 822]),
    # Revision Exercise 8 (p109 = 8.74)
    ("fig_rev8_56.png", 109, [768, 98, 924, 162]),
    # Investigation Task (p110 = 8.75)
    ("fig_it8_1.png", 110, [752, 342, 886, 444]),
    ("fig_it8_3.png", 110, [736, 612, 912, 754]),
    ("fig_it8_6.png", 110, [440, 780, 734, 882]),
]

cb = ChapterBuilder(
    8,
    "02 Chapter 8 Trigonometry (2)",
    "ch8",
    book_prefix="3B",
    book_name="教图 创新数学【教材 英文版】 3B",
    source_pdf=PDF_PATH,
)

# ==================== 08.03 Quick Drill (Q3) ====================
N = "08.03 Quick Drill"
K = "quick_drill"
cb.add(
    K, N, 3, 83, "Quick Drill 3", "short_answer",
    r"Given that $\sin \theta = \frac{5}{13}$, find the values of $\cos \theta$ and $\tan \theta$ without finding $\theta$. (Construct $\triangle ABC$ with $\angle C = 90^\circ$, $AB = 13$ and $AC = 5$ as shown in the figure.)",
    r"$\cos \theta = \frac{12}{13}, \tan \theta = \frac{5}{12}$",
    figure="fig_qd8b_3.png",
    answer_page=111,
)

# ==================== 08.04 Test Yourself (Q3) ====================
N = "08.04 Test Yourself"
K = "test_yourself"
cb.add(
    K, N, 3, 83, "Test Yourself 3", "short_answer",
    r"Given that $\sin \theta = \frac{4}{5}$, find the values of $\cos \theta$ and $\tan \theta$ without finding $\theta$.",
    r"$\cos \theta = \frac{3}{5}, \tan \theta = \frac{4}{3}$",
    answer_page=111,
)

# ==================== 08.05 Classwork (8.19 - 8.31) ====================
N = "08.05 Classwork"
K = "classwork"
cb.add(
    K, N, 19, 77, "Classwork 8.19", "short_answer",
    "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
    r"(a) $6 \cos 60^\circ \times 2 \tan 30^\circ$" "\n"
    r"(b) $\cos^2 30^\circ - \sin^2 45^\circ$",
    r"(a) $2\sqrt{3}$ (or $\frac{6}{\sqrt{3}}$)  (b) $\frac{1}{4}$",
    title_num="8.19", answer_page=111,
)
cb.add(
    K, N, 20, 78, "Classwork 8.20", "short_answer",
    r"Without using a calculator, find the acute angle $\theta$ in each of the following." "\n"
    r"(a) $\sqrt{3} \tan \theta + 1 = 2$" "\n"
    r"(b) $2 \cos \theta = \tan 45^\circ$",
    r"(a) $30^\circ$  (b) $60^\circ$",
    title_num="8.20", answer_page=111,
)
cb.add(
    K, N, 21, 78, "Classwork 8.21", "short_answer",
    r"In the figure, $ADC$ is a straight line. $BD \perp AC$ and $BC = 4\text{ cm}$. Find $AB$. (Leave the answer in surd form.)",
    r"$2\sqrt{2}\text{ cm}$ (or $\frac{4}{\sqrt{2}}\text{ cm}$)",
    figure="fig_cw8b_21.png", title_num="8.21", answer_page=111,
)
cb.add(
    K, N, 22, 84, "Classwork 8.22", "short_answer",
    r"Given that $\tan \theta = 0.225$, find the value of $7 \sin \theta - \cos \theta$ without finding $\theta$. (Give the answer in fraction form.)",
    r"$\frac{23}{41}$",
    title_num="8.22", answer_page=111,
)
cb.add(
    K, N, 23, 87, "Classwork 8.23", "short_answer",
    "Simplify the following expressions.\n"
    r"(a) $3 \tan \theta + \frac{\sin \theta}{\cos \theta}$" "\n"
    r"(b) $5 \sin \theta - 2 \cos \theta \tan \theta$",
    r"(a) $4 \tan \theta$  (b) $3 \sin \theta$",
    title_num="8.23", answer_page=111,
)
cb.add(
    K, N, 24, 88, "Classwork 8.24", "short_answer",
    "Simplify the following expressions.\n"
    r"(a) $-6 \cos^2 \theta - 6 \sin^2 \theta$" "\n"
    r"(b) $\frac{5 - 5 \cos^2 \theta}{\cos^2 \theta}$",
    r"(a) $-6$  (b) $5 \tan^2 \theta$",
    title_num="8.24", answer_page=111,
)
cb.add(
    K, N, 25, 88, "Classwork 8.25", "short_answer",
    r"Simplify $\frac{1}{\cos^2 \theta} - \frac{\tan^2 \theta}{\sin \theta}$.",
    r"$\frac{1}{1 + \sin \theta}$",
    title_num="8.25", answer_page=111,
)
cb.add(
    K, N, 26, 89, "Classwork 8.26", "short_answer",
    r"(a) Express $\sin^2 \theta + 3 \cos^2 \theta$ in terms of $\sin^2 \theta$ only." "\n"
    r"(b) Given that $\sin \theta = 0.7$, find the value of $\sin^2 \theta + 3 \cos^2 \theta$ without finding $\theta$.",
    r"(a) $3 - 2 \sin^2 \theta$  (b) $2.02$",
    title_num="8.26", answer_page=111,
)
cb.add(
    K, N, 27, 89, "Classwork 8.27", "short_answer",
    r"Given that $\tan \theta = 5$, find the value of $\frac{2 \cos \theta + \sin \theta}{2 \sin \theta + \cos \theta}$ without finding $\theta$.",
    r"$\frac{7}{11}$",
    title_num="8.27", answer_page=111,
)
cb.add(
    K, N, 28, 90, "Classwork 8.28", "short_answer",
    "Prove the following trigonometric identities.\n"
    r"(a) $\cos \theta - \frac{\sin \theta}{\tan \theta} \equiv 0$" "\n"
    r"(b) $1 + \frac{1}{\tan^2 \theta} \equiv \frac{1}{\sin^2 \theta}$",
    r"(a) L.H.S. $= \cos \theta - \sin \theta \cdot \frac{\cos \theta}{\sin \theta} = \cos \theta - \cos \theta = 0 =$ R.H.S.  "
    r"(b) L.H.S. $= 1 + \frac{\cos^2 \theta}{\sin^2 \theta} = \frac{\sin^2 \theta + \cos^2 \theta}{\sin^2 \theta} = \frac{1}{\sin^2 \theta} =$ R.H.S.",
    title_num="8.28",
)
cb.add(
    K, N, 29, 95, "Classwork 8.29", "short_answer",
    r"Without using a calculator, find $\theta$ in each of the following." "\n"
    r"(a) $\sin \theta = \cos 70^\circ$" "\n"
    r"(b) $\tan \theta \tan 56^\circ = 1$",
    r"(a) $20^\circ$  (b) $34^\circ$",
    title_num="8.29", answer_page=111,
)
cb.add(
    K, N, 30, 96, "Classwork 8.30", "short_answer",
    "Simplify the following expressions.\n"
    r"(a) $\cos(90^\circ - \theta) - \sin \theta$" "\n"
    r"(b) $2 \sin \theta \tan(90^\circ - \theta)$",
    r"(a) $0$  (b) $2 \cos \theta$",
    title_num="8.30", answer_page=111,
)
cb.add(
    K, N, 31, 96, "Classwork 8.31", "short_answer",
    r"Prove that $\frac{1 - \cos^2(90^\circ - \theta)}{\tan^2(90^\circ - \theta)} \equiv (1 - \cos \theta)(1 + \cos \theta)$.",
    r"L.H.S. $= \frac{1 - \sin^2 \theta}{\frac{1}{\tan^2 \theta}} = \cos^2 \theta \cdot \frac{\sin^2 \theta}{\cos^2 \theta} = \sin^2 \theta = 1 - \cos^2 \theta = (1 - \cos \theta)(1 + \cos \theta) =$ R.H.S.",
    title_num="8.31",
)

# ==================== 08.06 Concept Check (CC6: 19-22, CC7: 23-26) ====================
N = "08.06 Concept Check"
K = "concept_check"
cb.add(K, N, 19, 77, "CC6 Q1", "short_answer",
       r"Without using a calculator, find the value of $5 \tan 45^\circ$. (Leave the answer in surd form if necessary.)",
       r"$5$", title_num="CC6 #1", answer_page=111)
cb.add(K, N, 20, 77, "CC6 Q2", "short_answer",
       r"Without using a calculator, find the value of $\frac{1}{\sin 30^\circ}$. (Leave the answer in surd form if necessary.)",
       r"$2$", title_num="CC6 #2", answer_page=111)
cb.add(K, N, 21, 77, "CC6 Q3", "short_answer",
       r"Without using a calculator, find the value of $1 - \cos 60^\circ$. (Leave the answer in surd form if necessary.)",
       r"$\frac{1}{2}$", title_num="CC6 #3", answer_page=111)
cb.add(K, N, 22, 77, "CC6 Q4", "short_answer",
       r"Without using a calculator, find the value of $2 \tan 60^\circ$. (Leave the answer in surd form if necessary.)",
       r"$2\sqrt{3}$", title_num="CC6 #4", answer_page=111)

cb.add(K, N, 23, 87, "CC7 Q1", "single_choice",
       r"Determine whether the following is true or false: $\tan 23^\circ = \frac{\sin 23^\circ}{\cos 23^\circ}$",
       "True", options=["True", "False"], correct=1, title_num="CC7 #1", answer_page=111)
cb.add(K, N, 24, 87, "CC7 Q2", "single_choice",
       r"Determine whether the following is true or false: $\sin 31^\circ + \cos 31^\circ = 1$",
       "False", options=["True", "False"], correct=2, title_num="CC7 #2", answer_page=111)
cb.add(K, N, 25, 87, "CC7 Q3", "single_choice",
       r"Determine whether the following is true or false: $\sin^2 64^\circ + \cos^2 64^\circ = \tan^2 64^\circ$",
       "False", options=["True", "False"], correct=2, title_num="CC7 #3", answer_page=111)
cb.add(K, N, 26, 87, "CC7 Q4", "single_choice",
       r"Determine whether the following is true or false: $1 - \cos^2 78^\circ = \sin^2 78^\circ$",
       "True", options=["True", "False"], correct=1, title_num="CC7 #4", answer_page=111)

# ==================== 08.07 Consolidation (Cons5: 16-19, Cons6: 20-22, Cons7: 23-25, Cons8: 26-31) ====================
N = "08.07 Consolidation"
K = "consolidation"
cb.add(
    K, N, 16, 79, "Cons5 Q1", "short_answer",
    "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
    r"(a) $6 \cos^2 45^\circ$" "\n"
    r"(b) $\sin 60^\circ \cos 60^\circ \tan 30^\circ$" "\n"
    r"(c) $\frac{\tan 60^\circ}{\tan^2 45^\circ - \sin^2 45^\circ}$" "\n"
    r"(d) $\frac{1 - \sin^2 30^\circ}{\tan 30^\circ \cos 30^\circ}$",
    r"(a) $3$  (b) $\frac{1}{4}$  (c) $2\sqrt{3}$  (d) $\frac{3}{2}$",
    title_num="Cons5 #1", answer_page=111,
)
cb.add(
    K, N, 17, 79, "Cons5 Q2", "short_answer",
    r"Without using a calculator, find the acute angle $\theta$ in each of the following." "\n"
    r"(a) $3 \tan \theta + 2 = 5$" "\n"
    r"(b) $\sqrt{3} - 2 \cos \theta = 0$",
    r"(a) $45^\circ$  (b) $30^\circ$",
    title_num="Cons5 #2", answer_page=111,
)
cb.add(
    K, N, 18, 79, "Cons5 Q3", "short_answer",
    r"In the figure, $AB \perp BC$. $AC = 14\text{ cm}$ and $BC = 7\sqrt{3}\text{ cm}$. Find $\theta$.",
    r"$60^\circ$",
    figure="fig_c8b_5_3.png", title_num="Cons5 #3", answer_page=111,
)
cb.add(
    K, N, 19, 79, "Cons5 Q4", "short_answer",
    r"According to the following dialogue, what is the exact value of $\tan 22.5^\circ$?",
    r"$\sqrt{2} - 1$",
    figure="fig_c8b_5_4.png", title_num="Cons5 #4", answer_page=111,
)

cb.add(
    K, N, 20, 84, "Cons6 Q1", "short_answer",
    r"Given that $\sin \theta = \frac{\sqrt{15}}{8}$, find the values of $\cos \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
    r"$\cos \theta = \frac{7}{8}, \tan \theta = \frac{\sqrt{15}}{7}$",
    title_num="Cons6 #1", answer_page=112,
)
cb.add(
    K, N, 21, 84, "Cons6 Q2", "short_answer",
    r"Given that $\cos \theta = 0.6$, find the value of $\tan \theta - \sin \theta$ without finding $\theta$.",
    r"$\frac{8}{15}$",
    title_num="Cons6 #2", answer_page=112,
)
cb.add(
    K, N, 22, 84, "Cons6 Q3", "short_answer",
    r"Let $\theta$ be an acute angle. If $\tan \theta = k$, express $\sin \theta$ in terms of $k$. (Leave the answer in surd form.)",
    r"$\frac{k}{\sqrt{k^2 + 1}}$",
    title_num="Cons6 #3", answer_page=112,
)

cb.add(
    K, N, 23, 91, "Cons7 Q1", "short_answer",
    "Simplify the following expressions.\n"
    r"(a) $\frac{\cos \theta}{\sin \theta} + \frac{6}{\tan \theta}$" "\n"
    r"(b) $5 - 2 \sin^2 \theta - 2 \cos^2 \theta$",
    r"(a) $\frac{7}{\tan \theta}$  (b) $3$",
    title_num="Cons7 #1", answer_page=112,
)
cb.add(
    K, N, 24, 91, "Cons7 Q2", "short_answer",
    r"Given that $\cos \theta = 0.4$, find the value of $5 \sin^2 \theta - 3$ without finding $\theta$.",
    r"$1.2$",
    title_num="Cons7 #2", answer_page=112,
)
cb.add(
    K, N, 25, 91, "Cons7 Q3", "short_answer",
    r"Determine whether $1 - 2 \cos^2 x = 2 \sin^2 x - 1$ is an identity.",
    "Yes",
    title_num="Cons7 #3", answer_page=112,
)

cb.add(
    K, N, 26, 97, "Cons8 Q1", "short_answer",
    "Determine whether each of the following is true or false.\n"
    r"(a) $\cos 7^\circ = \frac{1}{\sin 83^\circ}$" "\n"
    r"(b) $\sin 69^\circ - \cos 21^\circ = 0$" "\n"
    r"(c) $\tan 48^\circ = \frac{1}{\tan 52^\circ}$",
    "(a) False  (b) True  (c) False",
    title_num="Cons8 #1", answer_page=112,
)
cb.add(
    K, N, 27, 97, "Cons8 Q2", "short_answer",
    r"Without using a calculator, find $\theta$ in each of the following." "\n"
    r"(a) $\cos \theta - \sin 38^\circ = 0$" "\n"
    r"(b) $\tan(\theta + 10^\circ) = \frac{1}{\tan 47^\circ}$",
    r"(a) $52^\circ$  (b) $33^\circ$",
    title_num="Cons8 #2", answer_page=112,
)
cb.add(
    K, N, 28, 97, "Cons8 Q3", "short_answer",
    "Simplify the following expressions.\n"
    r"(a) $\cos(90^\circ - \theta) \tan(90^\circ - \theta)$" "\n"
    r"(b) $\sin \theta \cos(90^\circ - \theta) + \sin(90^\circ - \theta) \cos \theta$",
    r"(a) $\cos \theta$  (b) $1$",
    title_num="Cons8 #3", answer_page=112,
)
cb.add(
    K, N, 29, 97, "Cons8 Q4", "short_answer",
    r"Let $x$ and $y$ be acute angles. If $x + y = 90^\circ$, express $\frac{\sin x \cos y}{\cos x + \sin y}$ in terms of $x$ only.",
    r"$\frac{1}{2} \sin x \tan x$ (or $\frac{\sin^2 x}{2 \cos x}$)",
    title_num="Cons8 #4", answer_page=112,
)
cb.add(
    K, N, 30, 97, "Cons8 Q5", "short_answer",
    r"Given that $\cos(90^\circ - \theta) = \frac{\sqrt{17}}{9}$, find the value of $\tan \theta$ without finding $\theta$. (Leave the answer in surd form.)",
    r"$\frac{\sqrt{17}}{8}$",
    title_num="Cons8 #5", answer_page=112,
)
cb.add(
    K, N, 31, 97, "Cons8 Q6", "short_answer",
    r"Determine whether $1 - \cos x \sin(90^\circ - x) = \cos^2(90^\circ - x)$ is an identity.",
    "Yes",
    title_num="Cons8 #6", answer_page=112,
)

# ==================== 08.12 Exercise 8.5 (1 - 28) ====================
N = "08.12 Exercise 8.5"
K = "ex8_5"
cb.add(K, N, 1, 80, "Ex 8.5 Q1", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $10 \cos 60^\circ$" "\n"
       r"(b) $4 \sin 45^\circ$",
       r"(a) $5$  (b) $2\sqrt{2}$", answer_page=112)
cb.add(K, N, 2, 80, "Ex 8.5 Q2", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $9 \tan 30^\circ$" "\n"
       r"(b) $2 + 3 \tan 45^\circ$",
       r"(a) $3\sqrt{3}$ (or $\frac{9}{\sqrt{3}}$)  (b) $5$", answer_page=112)
cb.add(K, N, 3, 80, "Ex 8.5 Q3", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\frac{8}{\sin 30^\circ}$" "\n"
       r"(b) $\frac{6}{\cos 45^\circ}$",
       r"(a) $16$  (b) $6\sqrt{2}$ (or $\frac{12}{\sqrt{2}}$)", answer_page=112)
cb.add(K, N, 4, 80, "Ex 8.5 Q4", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\tan^2 60^\circ$" "\n"
       r"(b) $1 - \cos^2 45^\circ$",
       r"(a) $3$  (b) $\frac{1}{2}$", answer_page=112)
cb.add(K, N, 5, 80, "Ex 8.5 Q5", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $7 \cos 60^\circ \times 2 \tan 45^\circ$" "\n"
       r"(b) $\sin^2 45^\circ - \tan^2 30^\circ$",
       r"(a) $7$  (b) $\frac{1}{6}$", answer_page=112)
cb.add(K, N, 6, 80, "Ex 8.5 Q6", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\cos^2 60^\circ + \sin^2 60^\circ$" "\n"
       r"(b) $\tan 60^\circ \times \frac{2}{\sin^2 30^\circ}$",
       r"(a) $1$  (b) $8\sqrt{3}$", answer_page=112)
cb.add(K, N, 7, 80, "Ex 8.5 Q7", "short_answer",
       r"Without using a calculator, find the acute angle $\theta$ in each of the following." "\n"
       r"(a) $\tan \theta - 1 = 0$" "\n"
       r"(b) $2 \cos \theta = \sqrt{3}$",
       r"(a) $45^\circ$  (b) $30^\circ$", answer_page=113)
cb.add(K, N, 8, 80, "Ex 8.5 Q8", "short_answer",
       r"Without using a calculator, find the acute angle $\theta$ in each of the following." "\n"
       r"(a) $8 \sin \theta = 4$" "\n"
       r"(b) $\sqrt{3} \tan \theta - 2 = 1$",
       r"(a) $30^\circ$  (b) $60^\circ$", answer_page=113)
cb.add(K, N, 9, 80, "Ex 8.5 Q9", "short_answer",
       r"Without using a calculator, find the acute angle $\theta$ in each of the following." "\n"
       r"(a) $\cos \theta = \sqrt{3} \sin 30^\circ$" "\n"
       r"(b) $\frac{\tan \theta}{2} = \cos 30^\circ$",
       r"(a) $30^\circ$  (b) $60^\circ$", answer_page=113)
cb.add(K, N, 10, 80, "Ex 8.5 Q10", "short_answer",
       r"Without using a calculator, find the acute angle $\theta$ in each of the following." "\n"
       r"(a) $\tan \theta - 2 \cos 60^\circ = 0$" "\n"
       r"(b) $\sqrt{2} \sin \theta + \tan 45^\circ = 2$",
       r"(a) $45^\circ$  (b) $45^\circ$", answer_page=113)
cb.add(K, N, 11, 80, "Ex 8.5 Q11", "short_answer",
       "Without using a calculator, find the unknown in each of the following figures. (Leave the answers in surd form if necessary.)\n"
       "(a) Figure (a)\n"
       "(b) Figure (b)\n"
       "(c) Figure (c)",
       r"(a) $6\sqrt{3}$  (b) $5$  (c) $9\sqrt{3}$",
       figure=["fig_ex85_11a.png", "fig_ex85_11b.png", "fig_ex85_11c.png"], answer_page=113)
cb.add(K, N, 12, 80, "Ex 8.5 Q12", "short_answer",
       "Without using a calculator, find the unknown in each of the following figures. (Leave the answers in surd form if necessary.)\n"
       "(a) Figure (a)\n"
       "(b) Figure (b)\n"
       "(c) Figure (c)",
       r"(a) $5\sqrt{2}$ (or $\sqrt{50}$)  (b) $14$  (c) $15\sqrt{3}$",
       figure=["fig_ex85_12a.png", "fig_ex85_12b.png", "fig_ex85_12c.png"], answer_page=113)
cb.add(K, N, 13, 81, "Ex 8.5 Q13", "short_answer",
       "Without using a calculator, find the unknown in each of the following figures.\n"
       "(a) Figure (a)\n"
       "(b) Figure (b)\n"
       "(c) Figure (c)",
       r"(a) $30^\circ$  (b) $60^\circ$  (c) $45^\circ$",
       figure=["fig_ex85_13a.png", "fig_ex85_13b.png", "fig_ex85_13c.png"], answer_page=113)
cb.add(K, N, 14, 81, "Ex 8.5 Q14", "short_answer",
       r"In the figure, $O$ is the centre of the circle. $P(a, b)$ is a point lying on the circle. Suppose that $OP = 8$ units. Find $a$ and $b$. (Leave the answers in surd form if necessary.)",
       r"$a = 4, b = 4\sqrt{3}$",
       figure="fig_ex85_14.png", answer_page=113)
cb.add(K, N, 15, 81, "Ex 8.5 Q15", "short_answer",
       r"In the figure, $ABCD$ is a trapezium, where $AD \parallel BC$ and $AB \perp BC$. Find $\angle ADC$.",
       r"$120^\circ$",
       figure="fig_ex85_15.png", answer_page=113)
cb.add(K, N, 16, 81, "Ex 8.5 Q16", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\sin 30^\circ + \cos 30^\circ \tan 30^\circ$" "\n"
       r"(b) $\tan 45^\circ - \sin 30^\circ \cos 60^\circ$",
       r"(a) $1$  (b) $\frac{3}{4}$", answer_page=113)
cb.add(K, N, 17, 81, "Ex 8.5 Q17", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\cos 30^\circ \tan 60^\circ \sin 30^\circ$" "\n"
       r"(b) $\frac{\tan 60^\circ \tan 45^\circ}{\sin 60^\circ}$",
       r"(a) $\frac{3}{4}$  (b) $2$", answer_page=113)
cb.add(K, N, 18, 81, "Ex 8.5 Q18", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\frac{1 - \sin^2 30^\circ}{1 - \cos 60^\circ}$" "\n"
       r"(b) $\tan 60^\circ \left(1 - \frac{\tan^2 30^\circ}{\sin 30^\circ}\right)$",
       r"(a) $\frac{3}{2}$  (b) $\frac{\sqrt{3}}{3}$", answer_page=113)
cb.add(K, N, 19, 81, "Ex 8.5 Q19", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\sin 30^\circ (\tan 60^\circ - \cos 30^\circ)$" "\n"
       r"(b) $\cos 45^\circ (\sin 60^\circ + 2 \tan 60^\circ)$",
       r"(a) $\frac{\sqrt{3}}{4}$  (b) $\frac{5\sqrt{6}}{4}$", answer_page=113)
cb.add(K, N, 20, 81, "Ex 8.5 Q20", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\sin 45^\circ \cos 60^\circ + \cos 45^\circ \sin 60^\circ$" "\n"
       r"(b) $\frac{\tan 30^\circ + \cos 30^\circ}{\sin 30^\circ}$",
       r"(a) $\frac{\sqrt{2}}{4} + \frac{\sqrt{6}}{4}$  (b) $\frac{5\sqrt{3}}{3}$", answer_page=113)
cb.add(K, N, 21, 82, "Ex 8.5 Q21", "short_answer",
       r"Without using a calculator, find the unknown in the figure, where $ADC$ is a straight line. (Leave the answer in surd form if necessary.)",
       r"$6\sqrt{3}$", figure="fig_ex85_21.png", answer_page=113)
cb.add(K, N, 22, 82, "Ex 8.5 Q22", "short_answer",
       "Without using a calculator, find the unknown in the figure. (Leave the answer in surd form if necessary.)",
       r"$4\sqrt{2}$", figure="fig_ex85_22.png", answer_page=113)
cb.add(K, N, 23, 82, "Ex 8.5 Q23", "short_answer",
       r"Without using a calculator, find the unknown in the figure, where $BDC$ is a straight line. (Leave the answer in surd form if necessary.)",
       r"$30^\circ$", figure="fig_ex85_23.png", answer_page=113)
cb.add(K, N, 24, 82, "Ex 8.5 Q24", "short_answer",
       r"Without using a calculator, find the unknown in the figure, where $BCD$ is a straight line. (Leave the answer in surd form if necessary.)",
       r"$15^\circ$", figure="fig_ex85_24.png", answer_page=113)
cb.add(K, N, 25, 82, "Ex 8.5 Q25", "short_answer",
       r"In the figure, the rectangular block $ABCD$ leans against the wall. Find $AE$. (Leave the answer in surd form.)",
       r"$10\sqrt{3}\text{ cm}$", figure="fig_ex85_25.png", answer_page=113)
cb.add(K, N, 26, 82, "Ex 8.5 Q26", "short_answer",
       r"The size of each interior angle of a regular octagon is $135^\circ$. Suppose that the side length of a regular octagon $ABCDEFGH$ is $6\text{ cm}$. Find the length of $AD$. (Leave the answer in surd form.)",
       r"$(6\sqrt{2} + 6)\text{ cm}$", figure="fig_ex85_26.png", answer_page=113)
cb.add(K, N, 27, 82, "Ex 8.5 Q27", "short_answer",
       r"In the figure, the vertices of a regular $12$-sided polygon lie on the circle of radius $10\text{ cm}$. Find the area of the $12$-sided polygon.",
       r"$300\text{ cm}^2$", figure="fig_ex85_27.png", answer_page=113)
cb.add(K, N, 28, 82, "Ex 8.5 Q28", "short_answer",
       r"In the figure, $O$ is the centre of the circle and $AOPB$ is a diameter of the circle. $R$ and $Q$ are two points lying on the circle such that $RO \perp AB$ and $QP \perp AB$. $OA = 12\text{ cm}$ and $PQ = 6\text{ cm}$. Find the area of the shaded region. (Leave the answer in surd form and express the answer in terms of $\pi$.)",
       r"$(24\pi + 18\sqrt{3})\text{ cm}^2$", figure="fig_ex85_28.png", answer_page=113)

# ==================== 08.13 Exercise 8.6 (1 - 14) ====================
N = "08.13 Exercise 8.6"
K = "ex8_6"
cb.add(K, N, 1, 85, "Ex 8.6 Q1", "short_answer",
       "Fill in the blanks.\n"
       r"(a) $\cos \theta = \frac{45}{53}$" "\n"
       r"(b) $\tan \theta = 1.875$",
       r"(a) $AB: 53, AC: 28$  (b) $AB: 17, BC: 8$",
       figure=["fig_ex86_1a.png", "fig_ex86_1b.png"], answer_page=113)
cb.add(K, N, 2, 85, "Ex 8.6 Q2", "short_answer",
       r"Given that $\sin \theta = \frac{9}{41}$, find the values of $\cos \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\cos \theta = \frac{40}{41}, \tan \theta = \frac{9}{40}$", answer_page=113)
cb.add(K, N, 3, 85, "Ex 8.6 Q3", "short_answer",
       r"Given that $\sin \theta = \frac{\sqrt{13}}{7}$, find the values of $\cos \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\cos \theta = \frac{6}{7}, \tan \theta = \frac{\sqrt{13}}{6}$", answer_page=113)
cb.add(K, N, 4, 85, "Ex 8.6 Q4", "short_answer",
       r"Given that $\sin \theta = 0.96$, find the values of $\cos \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\cos \theta = \frac{7}{25}, \tan \theta = \frac{24}{7}$", answer_page=113)
cb.add(K, N, 5, 85, "Ex 8.6 Q5", "short_answer",
       r"Given that $\cos \theta = \frac{35}{37}$, find the values of $\sin \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\sin \theta = \frac{12}{37}, \tan \theta = \frac{12}{35}$", answer_page=113)
cb.add(K, N, 6, 85, "Ex 8.6 Q6", "short_answer",
       r"Given that $\cos \theta = \frac{2}{3}$, find the values of $\sin \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\sin \theta = \frac{\sqrt{5}}{3}, \tan \theta = \frac{\sqrt{5}}{2}$", answer_page=113)
cb.add(K, N, 7, 85, "Ex 8.6 Q7", "short_answer",
       r"Given that $\cos \theta = 0.625$, find the values of $\sin \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\sin \theta = \frac{\sqrt{39}}{8}, \tan \theta = \frac{\sqrt{39}}{5}$", answer_page=113)
cb.add(K, N, 8, 85, "Ex 8.6 Q8", "short_answer",
       r"Given that $\tan \theta = \frac{15}{8}$, find the values of $\sin \theta$ and $\cos \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\sin \theta = \frac{15}{17}, \cos \theta = \frac{8}{17}$", answer_page=113)
cb.add(K, N, 9, 85, "Ex 8.6 Q9", "short_answer",
       r"Given that $\tan \theta = 2\sqrt{2}$, find the values of $\sin \theta$ and $\cos \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\sin \theta = \frac{2\sqrt{2}}{3}, \cos \theta = \frac{1}{3}$", answer_page=113)
cb.add(K, N, 10, 85, "Ex 8.6 Q10", "short_answer",
       r"Given that $\tan \theta = 1.05$, find the values of $\sin \theta$ and $\cos \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\sin \theta = \frac{21}{29}, \cos \theta = \frac{20}{29}$", answer_page=113)
cb.add(K, N, 11, 85, "Ex 8.6 Q11", "short_answer",
       r"Given that $\cos \theta = \frac{1}{4}$, find the value of $\sin \theta \tan \theta$ without finding $\theta$.",
       r"$\frac{15}{4}$", answer_page=113)
cb.add(K, N, 12, 85, "Ex 8.6 Q12", "short_answer",
       r"Given that $\tan \theta = 2.4$, find the value of $\sin \theta + \cos \theta$ without finding $\theta$.",
       r"$\frac{17}{13}$", answer_page=113)
cb.add(K, N, 13, 85, "Ex 8.6 Q13", "short_answer",
       r"Given that $\sin \theta = \frac{7}{13}$, find the value of $\frac{\cos \theta}{\tan \theta}$ without finding $\theta$.",
       r"$\frac{120}{91}$", answer_page=113)
cb.add(K, N, 14, 85, "Ex 8.6 Q14", "short_answer",
       r"Given that $\cos \theta = \frac{3\sqrt{2}}{5}$, find the value of $\frac{\sin \theta}{\tan^2 \theta}$ without finding $\theta$. (Leave the answer in surd form.)",
       r"$\frac{18\sqrt{7}}{35}$", answer_page=113)

# ==================== 08.14 Exercise 8.7 (1 - 23) ====================
N = "08.14 Exercise 8.7"
K = "ex8_7"
cb.add(K, N, 1, 92, "Ex 8.7 Q1", "short_answer",
       "Determine whether each of the following is an identity.\n"
       r"(a) $\sin \theta = \tan \theta \cos \theta$" "\n"
       r"(b) $\frac{1}{\tan \theta} = \frac{\sin \theta}{\cos \theta}$",
       "(a) Yes  (b) No", answer_page=113)
cb.add(K, N, 2, 92, "Ex 8.7 Q2", "short_answer",
       "Determine whether each of the following is an identity.\n"
       r"(a) $2 \sin^2 \theta + 2 \cos^2 \theta = 2$" "\n"
       r"(b) $\sin^2 \theta - 1 = \cos^2 \theta$",
       "(a) Yes  (b) No", answer_page=113)
cb.add(K, N, 3, 92, "Ex 8.7 Q3", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $3 \cos \theta \tan \theta$" "\n"
       r"(b) $5 \sin \theta - 4 \tan \theta \cos \theta$",
       r"(a) $3 \sin \theta$  (b) $\sin \theta$", answer_page=113)
cb.add(K, N, 4, 92, "Ex 8.7 Q4", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\tan \theta + \frac{2 \sin \theta}{\cos \theta}$" "\n"
       r"(b) $\frac{3}{\tan \theta} - \frac{\cos \theta}{\sin \theta}$",
       r"(a) $3 \tan \theta$  (b) $\frac{2}{\tan \theta}$", answer_page=113)
cb.add(K, N, 5, 92, "Ex 8.7 Q5", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $7 \cos^2 \theta + 7 \sin^2 \theta$" "\n"
       r"(b) $5 - 5 \cos^2 \theta$",
       r"(a) $7$  (b) $5 \sin^2 \theta$", answer_page=113)
cb.add(K, N, 6, 92, "Ex 8.7 Q6", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $3 - \sin^2 \theta - \cos^2 \theta$" "\n"
       r"(b) $4 \sin^2 \theta - 4$",
       r"(a) $2$  (b) $-4 \cos^2 \theta$", answer_page=113)
cb.add(K, N, 7, 92, "Ex 8.7 Q7", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{2 - 2 \sin^2 \theta}{\cos \theta}$" "\n"
       r"(b) $\frac{1 - \cos^2 \theta}{\sin^2 \theta - 1}$",
       r"(a) $2 \cos \theta$  (b) $-\tan^2 \theta$", answer_page=113)
cb.add(K, N, 8, 92, "Ex 8.7 Q8", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $1 - \sin \theta \cos \theta \tan \theta$" "\n"
       r"(b) $\cos^2 \theta (1 + \tan^2 \theta)$",
       r"(a) $\cos^2 \theta$  (b) $1$", answer_page=113)
cb.add(K, N, 9, 92, "Ex 8.7 Q9", "short_answer",
       r"Express $(1 - \sin \theta)(1 + \sin \theta)$ in terms of $\cos \theta$ only.",
       r"$\cos^2 \theta$", answer_page=113)
cb.add(K, N, 10, 92, "Ex 8.7 Q10", "short_answer",
       r"Express $\frac{\sin \theta + 2 \cos \theta}{3 \cos \theta}$ in terms of $\tan \theta$ only.",
       r"$\frac{\tan \theta + 2}{3}$", answer_page=113)
cb.add(K, N, 11, 92, "Ex 8.7 Q11", "short_answer",
       r"(a) Express $5 \sin^2 \theta + 3 \cos^2 \theta$ in terms of $\sin^2 \theta$ only." "\n"
       r"(b) Given that $\sin \theta = 0.4$, find the value of $5 \sin^2 \theta + 3 \cos^2 \theta$ without finding $\theta$.",
       r"(a) $2 \sin^2 \theta + 3$  (b) $3.32$", answer_page=113)
cb.add(K, N, 12, 92, "Ex 8.7 Q12", "short_answer",
       r"(a) Express $1 - 4 \sin^2 \theta$ in terms of $\cos^2 \theta$ only." "\n"
       r"(b) Given that $\cos \theta = 0.8$, find the value of $1 - 4 \sin^2 \theta$ without finding $\theta$.",
       r"(a) $4 \cos^2 \theta - 3$  (b) $-0.44$", answer_page=113)
cb.add(K, N, 13, 92, "Ex 8.7 Q13", "short_answer",
       "Prove the following identities.\n"
       r"(a) $\frac{1}{\tan \theta \cos \theta} \equiv \frac{1}{\sin \theta}$" "\n"
       r"(b) $5 \sin^2 \theta - 3 \equiv 2 - 5 \cos^2 \theta$",
       r"(a) L.H.S. $= \frac{1}{\frac{\sin \theta}{\cos \theta} \cos \theta} = \frac{1}{\sin \theta} =$ R.H.S.  "
       r"(b) L.H.S. $= 5(1 - \cos^2 \theta) - 3 = 2 - 5 \cos^2 \theta =$ R.H.S.")
cb.add(K, N, 14, 92, "Ex 8.7 Q14", "short_answer",
       "Prove the following identities.\n"
       r"(a) $\frac{1 - \cos^2 \theta}{\tan^2 \theta} \equiv \cos^2 \theta$" "\n"
       r"(b) $\frac{1 - \cos^2 \theta}{1 - \sin^2 \theta} \equiv \tan^2 \theta$",
       r"(a) L.H.S. $= \frac{\sin^2 \theta}{\sin^2 \theta / \cos^2 \theta} = \cos^2 \theta =$ R.H.S.  "
       r"(b) L.H.S. $= \frac{\sin^2 \theta}{\cos^2 \theta} = \tan^2 \theta =$ R.H.S.")
cb.add(K, N, 15, 93, "Ex 8.7 Q15", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\left(\frac{1}{\sin \theta} - \sin \theta\right)\left(\frac{1}{\cos \theta} - \cos \theta\right)$" "\n"
       r"(b) $\frac{1}{\cos \theta (1 + \tan^2 \theta)}$",
       r"(a) $\sin \theta \cos \theta$  (b) $\cos \theta$", answer_page=113)
cb.add(K, N, 16, 93, "Ex 8.7 Q16", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{1 + \sin \theta}{\cos \theta} + \frac{\cos \theta}{1 + \sin \theta}$" "\n"
       r"(b) $\frac{\sin \theta}{1 - \cos \theta} - \frac{1}{\tan \theta}$",
       r"(a) $\frac{2}{\cos \theta}$  (b) $\frac{1}{\sin \theta}$", answer_page=113)
cb.add(K, N, 17, 93, "Ex 8.7 Q17", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{(1 - \cos \theta)(1 + \cos \theta)}{\sin \theta}$" "\n"
       r"(b) $\sin^2 \theta \left(1 + \frac{\cos \theta}{1 - \cos \theta}\right)$",
       r"(a) $\sin \theta$  (b) $1 + \cos \theta$", answer_page=113)
cb.add(K, N, 18, 93, "Ex 8.7 Q18", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{1 - (\cos \theta - \sin \theta)^2}{\tan \theta}$" "\n"
       r"(b) $\frac{\tan \theta}{\cos \theta} - \frac{1}{\cos^2 \theta}$",
       r"(a) $2 \cos^2 \theta$  (b) $-\frac{1}{\sin \theta + 1}$", answer_page=113)
cb.add(K, N, 19, 93, "Ex 8.7 Q19", "short_answer",
       r"Given that $\tan \theta = 0.8$, find the value of $\frac{5 \cos \theta - \sin \theta}{2 \sin \theta + \cos \theta}$ without finding $\theta$.",
       r"$\frac{21}{13}$", answer_page=113)
cb.add(K, N, 20, 93, "Ex 8.7 Q20", "short_answer",
       r"Given that $\sin \theta = \frac{1}{4}$, find the value of $\frac{\tan \theta}{\tan \theta + \cos \theta}$ without finding $\theta$.",
       r"$\frac{4}{19}$", answer_page=113)
cb.add(K, N, 21, 93, "Ex 8.7 Q21", "short_answer",
       r"Prove the identity: $\frac{1}{1 - \sin^2 \theta} - 1 \equiv \tan^2 \theta$",
       r"L.H.S. $= \frac{1}{\cos^2 \theta} - 1 = \frac{1 - \cos^2 \theta}{\cos^2 \theta} = \frac{\sin^2 \theta}{\cos^2 \theta} = \tan^2 \theta =$ R.H.S.")
cb.add(K, N, 22, 93, "Ex 8.7 Q22", "short_answer",
       r"Prove the identity: $\cos^2 \theta \left(\frac{1}{1 - \sin \theta} - \frac{1}{1 + \sin \theta}\right) \equiv 2 \sin \theta$",
       r"L.H.S. $= \cos^2 \theta \cdot \frac{(1 + \sin \theta) - (1 - \sin \theta)}{1 - \sin^2 \theta} = \cos^2 \theta \cdot \frac{2 \sin \theta}{\cos^2 \theta} = 2 \sin \theta =$ R.H.S.")
cb.add(K, N, 23, 93, "Ex 8.7 Q23", "short_answer",
       r"Prove the identity: $\frac{\cos^4 \theta - \sin^4 \theta}{\cos \theta + \sin \theta} \equiv \cos \theta - \sin \theta$",
       r"L.H.S. $= \frac{(\cos^2 \theta + \sin^2 \theta)(\cos^2 \theta - \sin^2 \theta)}{\cos \theta + \sin \theta} = \frac{1 \cdot (\cos \theta + \sin \theta)(\cos \theta - \sin \theta)}{\cos \theta + \sin \theta} = \cos \theta - \sin \theta =$ R.H.S.")

# ==================== 08.15 Exercise 8.8 (1 - 26) ====================
N = "08.15 Exercise 8.8"
K = "ex8_8"
cb.add(K, N, 1, 98, "Ex 8.8 Q1", "short_answer",
       "Fill in the blanks.\n"
       r"(a) $\sin 57^\circ = \cos(\ \ \ \ )$" "\n"
       r"(b) $\cos 8^\circ = \sin(\ \ \ \ )$" "\n"
       r"(c) $\tan 63^\circ = \frac{1}{\tan(\ \ \ \ )}$",
       r"(a) $33^\circ$  (b) $82^\circ$  (c) $27^\circ$", answer_page=113)
cb.add(K, N, 2, 98, "Ex 8.8 Q2", "short_answer",
       "Fill in the blanks.\n"
       r"(a) $\frac{\sin 38^\circ}{\cos(\ \ \ \ )} = 1$" "\n"
       r"(b) $\sin(\ \ \ \ ) - \cos 11^\circ = 0$" "\n"
       r"(c) $\frac{1}{\tan 49^\circ} = \tan(\ \ \ \ )$",
       r"(a) $52^\circ$  (b) $79^\circ$  (c) $41^\circ$", answer_page=113)
cb.add(K, N, 3, 98, "Ex 8.8 Q3", "short_answer",
       r"Without using a calculator, find $\theta$ in each of the following." "\n"
       r"(a) $\tan(90^\circ - \theta) = \frac{1}{\tan 76^\circ}$" "\n"
       r"(b) $\sin 23^\circ = \cos(90^\circ - \theta)$",
       r"(a) $76^\circ$  (b) $23^\circ$", answer_page=113)
cb.add(K, N, 4, 98, "Ex 8.8 Q4", "short_answer",
       r"Without using a calculator, find $\theta$ in each of the following." "\n"
       r"(a) $\cos \theta = \sin 54^\circ$" "\n"
       r"(b) $\frac{1}{\tan \theta} = \tan 13^\circ$",
       r"(a) $36^\circ$  (b) $77^\circ$", answer_page=113)
cb.add(K, N, 5, 98, "Ex 8.8 Q5", "short_answer",
       r"Without using a calculator, find $\theta$ in each of the following." "\n"
       r"(a) $\tan 33^\circ \tan(90^\circ - \theta) = 1$" "\n"
       r"(b) $\sin \theta - \cos 61^\circ = 0$",
       r"(a) $33^\circ$  (b) $29^\circ$", answer_page=113)
cb.add(K, N, 6, 98, "Ex 8.8 Q6", "short_answer",
       r"Without using a calculator, find $\theta$ in each of the following." "\n"
       r"(a) $\frac{\sin(90^\circ - \theta)}{\cos 29^\circ} = 1$" "\n"
       r"(b) $\tan \theta = \frac{\cos 83^\circ}{\sin 83^\circ}$",
       r"(a) $29^\circ$  (b) $7^\circ$", answer_page=113)
cb.add(K, N, 7, 98, "Ex 8.8 Q7", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n"
       r"(a) $\sin 27^\circ - \cos 63^\circ$" "\n"
       r"(b) $\frac{\cos 42^\circ}{\sin 48^\circ}$",
       r"(a) $0$  (b) $1$", answer_page=113)
cb.add(K, N, 8, 98, "Ex 8.8 Q8", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n"
       r"(a) $5 \tan 17^\circ \tan 73^\circ$" "\n"
       r"(b) $2 \tan 56^\circ - \frac{2}{\tan 34^\circ}$",
       r"(a) $5$  (b) $0$", answer_page=113)
cb.add(K, N, 9, 98, "Ex 8.8 Q9", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n"
       r"(a) $\frac{\sin 64^\circ \tan 26^\circ}{\cos 64^\circ}$" "\n"
       r"(b) $\sin^2 16^\circ + \sin^2 74^\circ$",
       r"(a) $1$  (b) $1$", answer_page=113)
cb.add(K, N, 10, 98, "Ex 8.8 Q10", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n"
       r"(a) $\cos 43^\circ \tan 43^\circ - \cos 47^\circ$" "\n"
       r"(b) $\sin 20^\circ \cos 70^\circ + \sin 70^\circ \cos 20^\circ$",
       r"(a) $0$  (b) $1$", answer_page=113)
cb.add(K, N, 11, 98, "Ex 8.8 Q11", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $3 \sin \theta + \cos(90^\circ - \theta)$" "\n"
       r"(b) $\frac{\cos \theta}{\tan(90^\circ - \theta)}$",
       r"(a) $4 \sin \theta$  (b) $\sin \theta$", answer_page=113)
cb.add(K, N, 12, 98, "Ex 8.8 Q12", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{\sin(90^\circ - \theta)}{\cos(90^\circ - \theta)}$" "\n"
       r"(b) $5 \sin(90^\circ - \theta) - 2 \sin \theta \tan(90^\circ - \theta)$",
       r"(a) $\frac{1}{\tan \theta}$  (b) $3 \cos \theta$", answer_page=113)
cb.add(K, N, 13, 98, "Ex 8.8 Q13", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\sin^2(90^\circ - \theta) + \sin^2 \theta$" "\n"
       r"(b) $4 - 4 \cos^2(90^\circ - \theta)$",
       r"(a) $1$  (b) $4 \cos^2 \theta$", answer_page=113)
cb.add(K, N, 14, 99, "Ex 8.8 Q14", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{1 - \sin^2(90^\circ - \theta)}{\sin^2(90^\circ - \theta)}$" "\n"
       r"(b) $\sin \theta \cos(90^\circ - \theta) \tan^2(90^\circ - \theta)$",
       r"(a) $\tan^2 \theta$  (b) $\cos^2 \theta$", answer_page=113)
cb.add(K, N, 15, 99, "Ex 8.8 Q15", "short_answer",
       r"Given that $\cos(90^\circ - \theta) = \frac{8}{17}$, find the values of $\cos \theta$ and $\tan \theta$ without finding $\theta$.",
       r"$\cos \theta = \frac{15}{17}, \tan \theta = \frac{8}{15}$", answer_page=113)
cb.add(K, N, 16, 99, "Ex 8.8 Q16", "short_answer",
       r"Given that $\sin \theta = \frac{\sqrt{39}}{8}$, find the values of $\sin(90^\circ - \theta)$ and $\tan(90^\circ - \theta)$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\sin(90^\circ - \theta) = \frac{5}{8}, \tan(90^\circ - \theta) = \frac{5}{\sqrt{39}}$", answer_page=113)
cb.add(K, N, 17, 99, "Ex 8.8 Q17", "short_answer",
       "Prove the following identities.\n"
       r"(a) $\frac{\tan(90^\circ - \theta)}{\cos \theta} \equiv \frac{1}{\sin \theta}$" "\n"
       r"(b) $1 - \frac{\sin(90^\circ - \theta)}{\tan(90^\circ - \theta) \sin \theta} \equiv 0$",
       r"(a) L.H.S. $= \frac{\cos \theta / \sin \theta}{\cos \theta} = \frac{1}{\sin \theta} =$ R.H.S.  "
       r"(b) L.H.S. $= 1 - \frac{\cos \theta}{(\cos \theta / \sin \theta) \sin \theta} = 1 - 1 = 0 =$ R.H.S.")
cb.add(K, N, 18, 99, "Ex 8.8 Q18", "short_answer",
       "Prove the following identities.\n"
       r"(a) $\cos^2(90^\circ - \theta) + \sin^2(90^\circ - \theta) \equiv 1$" "\n"
       r"(b) $\frac{1 - \cos^2(90^\circ - \theta)}{\sin^2 \theta} \equiv \tan^2(90^\circ - \theta)$",
       r"(a) L.H.S. $= \sin^2 \theta + \cos^2 \theta = 1 =$ R.H.S.  "
       r"(b) L.H.S. $= \frac{1 - \sin^2 \theta}{\sin^2 \theta} = \frac{\cos^2 \theta}{\sin^2 \theta} = \frac{1}{\tan^2 \theta} = \tan^2(90^\circ - \theta) =$ R.H.S.")
cb.add(K, N, 19, 99, "Ex 8.8 Q19", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n"
       r"(a) $\frac{1}{\tan 34^\circ} - \frac{\cos 34^\circ \tan 56^\circ}{\sin 56^\circ}$" "\n"
       r"(b) $\sin^2 19^\circ (\tan^2 71^\circ + 1)$",
       r"(a) $0$  (b) $1$", answer_page=113)
cb.add(K, N, 20, 99, "Ex 8.8 Q20", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n"
       r"(a) $\cos 23^\circ \tan 67^\circ - \frac{\cos 67^\circ}{\tan^2 23^\circ}$" "\n"
       r"(b) $\sin 22^\circ \sin 68^\circ \left(\frac{1}{\tan 22^\circ} + \frac{1}{\tan 68^\circ}\right)$",
       r"(a) $0$  (b) $1$", answer_page=113)
cb.add(K, N, 21, 99, "Ex 8.8 Q21", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\sin(90^\circ - \theta) \cos(90^\circ - \theta) \tan(90^\circ - \theta)$" "\n"
       r"(b) $\tan^2(90^\circ - \theta) \times \frac{\cos^2(90^\circ - \theta)}{1 - \cos^2(90^\circ - \theta)}$",
       r"(a) $\cos^2 \theta$  (b) $1$", answer_page=113)
cb.add(K, N, 22, 99, "Ex 8.8 Q22", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{\tan(90^\circ - \theta)}{\cos \theta}\left[\frac{1}{\cos(90^\circ - \theta)} - \sin \theta\right]$" "\n"
       r"(b) $\frac{\cos \theta \cos(90^\circ - \theta)}{\tan(90^\circ - \theta)} - \frac{1 - \cos^2 \theta}{\sin(90^\circ - \theta) + 1}$",
       r"(a) $\frac{1}{\tan^2 \theta}$  (b) $\cos \theta - \cos^2 \theta$", answer_page=113)
cb.add(K, N, 23, 99, "Ex 8.8 Q23", "short_answer",
       r"Given that $\sin(90^\circ - \theta) = 0.96$, find the value of $5 \sin \theta \tan \theta$ without finding $\theta$.",
       r"$\frac{49}{120}$", answer_page=113)
cb.add(K, N, 24, 99, "Ex 8.8 Q24", "short_answer",
       r"Given that $\tan \theta = \frac{1}{2}$, find the value of $\frac{3 \sin \theta - \sin(90^\circ - \theta)}{2 \cos(90^\circ - \theta) + \cos \theta}$ without finding $\theta$.",
       r"$\frac{1}{4}$", answer_page=113)
cb.add(K, N, 25, 99, "Ex 8.8 Q25", "short_answer",
       r"Prove the identity: $\frac{(\sin \theta - 1)(\sin \theta + 1)}{[\sin(90^\circ - \theta) - 1][\sin(90^\circ - \theta) + 1]} \equiv \tan^2(90^\circ - \theta)$",
       r"L.H.S. $= \frac{\sin^2 \theta - 1}{\cos^2 \theta - 1} = \frac{-\cos^2 \theta}{-\sin^2 \theta} = \frac{1}{\tan^2 \theta} = \tan^2(90^\circ - \theta) =$ R.H.S.")
cb.add(K, N, 26, 99, "Ex 8.8 Q26", "short_answer",
       r"Prove the identity: $\frac{\tan(90^\circ - \theta) - \tan \theta}{\tan(90^\circ - \theta) + \tan \theta} \equiv 2 \cos^2 \theta - 1$",
       r"L.H.S. $= \frac{\frac{\cos \theta}{\sin \theta} - \frac{\sin \theta}{\cos \theta}}{\frac{\cos \theta}{\sin \theta} + \frac{\sin \theta}{\cos \theta}} = \frac{\cos^2 \theta - \sin^2 \theta}{\cos^2 \theta + \sin^2 \theta} = \cos^2 \theta - (1 - \cos^2 \theta) = 2 \cos^2 \theta - 1 =$ R.H.S.")

# ==================== 08.16 Chapter Quiz (1 - 14) ====================
N = "08.16 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 100, "Chapter Quiz Q1", "single_choice",
       r"Determine whether the following is true or false: If the angle of inclination of a road is $12.5^\circ$, then the gradient of the road is $\tan 12.5^\circ$.",
       "True", options=["True", "False"], correct=1, answer_page=113)
cb.add(K, N, 2, 100, "Chapter Quiz Q2", "single_choice",
       r"Determine whether the following is true or false: If the angle of elevation of $P$ from $Q$ is $26^\circ$, then the angle of depression of $Q$ from $P$ is $64^\circ$.",
       "False", options=["True", "False"], correct=2, answer_page=113)
cb.add(K, N, 3, 100, "Chapter Quiz Q3", "single_choice",
       r"Determine whether the following is true or false: If the compass bearing of $H$ from $K$ is $\text{N}58^\circ\text{E}$, then the true bearing of $H$ from $K$ is $058^\circ$.",
       "True", options=["True", "False"], correct=1, answer_page=113)
cb.add(K, N, 4, 100, "Chapter Quiz Q4", "single_choice",
       r"Determine whether the following is true or false: $1 - \sin \theta = \cos \theta$ is an identity.",
       "False", options=["True", "False"], correct=2, answer_page=113)
cb.add(K, N, 5, 100, "Chapter Quiz Q5", "single_choice",
       r"Determine whether the following is true or false: $\sin \theta \tan \theta = \frac{1 - \cos^2 \theta}{\cos \theta}$ is an identity.",
       "True", options=["True", "False"], correct=1, answer_page=113)
cb.add(K, N, 6, 100, "Chapter Quiz Q6", "single_choice",
       r"Determine whether the following is true or false: If $x + y = 90^\circ$, then $\tan x \tan y = 1$.",
       "True", options=["True", "False"], correct=1, answer_page=113)
cb.add(K, N, 7, 100, "Chapter Quiz Q7", "single_choice",
       r"In the figure, $AB$ and $CD$ are two buildings. The angle of elevation of $D$ from $B$ is $25^\circ$ and the angle of depression of $C$ from $B$ is $35^\circ$. If $AB = 40\text{ m}$, then $BD =$",
       "D",
       options=[
           r"$\frac{40 \tan 35^\circ}{\sin 25^\circ}\text{ m}$.",
           r"$\frac{40}{\tan 35^\circ \sin 25^\circ}\text{ m}$.",
           r"$\frac{40 \tan 35^\circ}{\cos 25^\circ}\text{ m}$.",
           r"$\frac{40}{\tan 35^\circ \cos 25^\circ}\text{ m}$.",
       ],
       correct=4, figure="fig_quiz8_7.png", answer_page=113)
cb.add(K, N, 8, 100, "Chapter Quiz Q8", "single_choice",
       r"If the true bearings of $R$ and $Q$ from the same point $T$ are $180^\circ$ and $300^\circ$ respectively, which of the following CANNOT be the compass bearing of $R$ from $Q$?",
       "D",
       options=[r"$\text{S}10^\circ\text{E}$", r"$\text{S}30^\circ\text{E}$", r"$\text{S}50^\circ\text{E}$", r"$\text{S}70^\circ\text{E}$"],
       correct=4, answer_page=113)
cb.add(K, N, 9, 100, "Chapter Quiz Q9", "single_choice",
       r"If $\sin \theta = \frac{x}{y}$, then $\tan(90^\circ - \theta) =$",
       "D",
       options=[r"$\frac{y}{x}$.", r"$\frac{\sqrt{x^2 + y^2}}{x}$.", r"$\frac{\sqrt{x^2 - y^2}}{x}$.", r"$\frac{\sqrt{y^2 - x^2}}{x}$."],
       correct=4, answer_page=113)
cb.add(K, N, 10, 100, "Chapter Quiz Q10", "single_choice",
       r"If $0^\circ < \theta < 90^\circ$, which of the following must be true?",
       "B",
       options=[r"$\tan \theta > 1$", r"$\sin \theta < 1$", r"$\tan \theta < \cos \theta$", r"$\sin \theta > \cos \theta$"],
       correct=2, answer_page=113)
cb.add(K, N, 11, 101, "Chapter Quiz Q11", "short_answer",
       r"In the figure, the scale of the contour map is $1 : 30\ 000$. $AB$ and $BC$ are two routes of cable cars. Both routes are measured as $2\text{ cm}$ on the map." "\n"
       r"(a) (i) Write down the vertical distance between $A$ and $B$, and the vertical distance between $B$ and $C$. (ii) Which route is steeper?" "\n"
       r"(b) Find the gradient of the steeper route in the form $1 : n$.",
       r"(a) (i) $AB$: $150\text{ m}$, $BC$: $100\text{ m}$  (ii) $AB$  (b) $1 : 4$",
       figure="fig_quiz8_11.png", answer_page=113)
cb.add(K, N, 12, 101, "Chapter Quiz Q12", "short_answer",
       r"In the figure, $D$ is the mid-point of $AB$. $AB \perp BC$ and $\angle BAC = 58^\circ$." "\n"
       r"(a) Let $AD = BD = x$. Express $BC$ in terms of $x$." "\n"
       r"(b) Find $\angle BCD$, correct to the nearest $0.01^\circ$." "\n"
       r"(c) Is $CD$ the angle bisector of $\angle ACB$? Explain your answer.",
       r"(a) $2x \tan 58^\circ$  (b) $17.35^\circ$  (c) No",
       figure="fig_quiz8_12.png", answer_page=113)
cb.add(K, N, 13, 101, "Chapter Quiz Q13", "short_answer",
       r"Given that $\cos \theta = \frac{3}{5}$, find the value of $\frac{\sin(90^\circ - \theta) + \tan \theta}{\sin \theta - \tan(90^\circ - \theta)}$ without finding $\theta$.",
       r"$\frac{116}{3}$", answer_page=114)
cb.add(K, N, 14, 101, "Chapter Quiz Q14", "short_answer",
       r"(a) Simplify $\frac{\sin(90^\circ - \theta) \sin \theta}{\tan \theta}$." "\n"
       r"(b) Prove that $\frac{\sin(90^\circ - \theta) \sin \theta}{\tan \theta} \times \left[1 + \frac{1}{\tan^2(90^\circ - \theta)}\right] \equiv 1$.",
       r"(a) $\cos^2 \theta$  (b) L.H.S. $= \cos^2 \theta (1 + \tan^2 \theta) = \cos^2 \theta \left(1 + \frac{\sin^2 \theta}{\cos^2 \theta}\right) = \cos^2 \theta + \sin^2 \theta = 1 =$ R.H.S.",
       answer_page=114)

# ==================== 08.17 Revision Exercise 8 (1 - 59) ====================
N = "08.17 Revision Exercise 8"
K = "rev8"
cb.add(K, N, 1, 102, "Rev 8 Q1", "short_answer",
       r"In the figure, $HK$ is an inclined road. Its horizontal distance and vertical distance are $157\text{ m}$ and $26\text{ m}$ respectively." "\n"
       r"(a) Find the gradient of $HK$ in the form $1 : n$, where $n$ is correct to the nearest integer." "\n"
       r"(b) Find the angle of inclination of $HK$, correct to the nearest $0.1^\circ$.",
       r"(a) $1 : 6$  (b) $9.4^\circ$", figure="fig_rev8_1.png", answer_page=114)
cb.add(K, N, 2, 102, "Rev 8 Q2", "short_answer",
       r"The angle of inclination of a straight path $PQ$ is $8.4^\circ$. If the vertical distance between $P$ and $Q$ is $18\text{ m}$, find (Give the answers correct to the nearest m.)" "\n"
       r"(a) the horizontal distance between $P$ and $Q$," "\n"
       r"(b) the actual length of $PQ$.",
       r"(a) $122\text{ m}$  (b) $123\text{ m}$", answer_page=114)
cb.add(K, N, 3, 102, "Rev 8 Q3", "short_answer",
       r"In the figure, $AB$ and $BC$ are two straight roads. $AB$ and $BC$ are measured as $2.4\text{ cm}$ and $1.2\text{ cm}$ respectively. A student claims that the gradients of $AB$ and $BC$ are the same. Do you agree? Explain your answer.",
       "Yes", figure="fig_rev8_3.png", answer_page=114)
cb.add(K, N, 4, 102, "Rev 8 Q4", "short_answer",
       r"In the figure, two lamps $P$ and $Q$ hanging from the ceiling are $7\text{ m}$ and $4\text{ m}$ respectively above the horizontal ground. The angle of elevation of $P$ from $Q$ is $16^\circ$. Find the horizontal distance between the two lamps, correct to $3$ significant figures.",
       r"$10.5\text{ m}$", figure="fig_rev8_4.png", answer_page=114)
cb.add(K, N, 5, 102, "Rev 8 Q5", "short_answer",
       r"In the figure, $AB$ and $CD$ are two buildings which are $20\text{ m}$ apart. The angle of elevation of $C$ from $B$ is $42^\circ$, while the angle of depression of $C$ from $A$ is $50^\circ$. (Give the answers correct to the nearest m.)" "\n"
       r"(a) Find $CD$." "\n"
       r"(b) Find $AB$.",
       r"(a) $18\text{ m}$  (b) $42\text{ m}$", figure="fig_rev8_5.png", answer_page=114)
cb.add(K, N, 6, 102, "Rev 8 Q6", "short_answer",
       r"In the figure, the height of the building $CD$ is $70\text{ m}$. $A$, $B$ and $C$ lie on a horizontal line, where $AB = 14\text{ m}$. The angle of elevation of $D$ from $A$ is $53^\circ$." "\n"
       r"(a) Find $BC$, correct to the nearest $0.01\text{ m}$." "\n"
       r"(b) Find $\angle ADB$, correct to the nearest $0.1^\circ$.",
       r"(a) $38.75\text{ m}$  (b) $8.0^\circ$", figure="fig_rev8_6.png", answer_page=114)
cb.add(K, N, 7, 103, "Rev 8 Q7", "short_answer",
       r"The true bearing of $P$ from $Q$ is $107^\circ$. Find the compass bearing of $Q$ from $P$.",
       r"$\text{N}73^\circ\text{W}$", answer_page=114)
cb.add(K, N, 8, 103, "Rev 8 Q8", "short_answer",
       r"In the figure, $OH$ and $HK$ are two perpendicular straight roads. Find the true bearing of $K$ from $O$, correct to the nearest degree.",
       r"$129^\circ$", figure="fig_rev8_8.png", answer_page=114)
cb.add(K, N, 9, 103, "Rev 8 Q9", "short_answer",
       r"Henry walks $72\text{ m}$ from his home $H$ to a park $P$. He then walks $185\text{ m}$ from $P$ to $T$ as shown in the figure. The compass bearings of $H$ and $T$ from $P$ are $\text{S}18^\circ\text{W}$ and $\text{N}72^\circ\text{W}$ respectively. (Give the answers correct to the nearest $0.1^\circ$.)" "\n"
       r"(a) Find $\angle PHT$." "\n"
       r"(b) Find the true bearing of $T$ from $H$.",
       r"(a) $68.7^\circ$  (b) $309.3^\circ$", figure="fig_rev8_9.png", answer_page=114)
cb.add(K, N, 10, 103, "Rev 8 Q10", "short_answer",
       r"Ann walks $200\text{ m}$ from $A$ to $B$ in the direction $\text{N}40^\circ\text{W}$. She then walks $210\text{ m}$ to $C$ and $290\text{ m}$ back to $A$." "\n"
       r"(a) Prove that $\triangle ABC$ is a right-angled triangle." "\n"
       r"(b) Find the true bearing of $A$ from $C$, correct to the nearest $0.1^\circ$.",
       r"(a) $AB^2 + BC^2 = 200^2 + 210^2 = 84\ 100 = 290^2 = AC^2$. By the converse of Pythagoras' theorem, $\triangle ABC$ is a right-angled triangle with $\angle ABC = 90^\circ$.  (b) $093.6^\circ$",
       figure="fig_rev8_10.png", answer_page=114)
cb.add(K, N, 11, 103, "Rev 8 Q11", "short_answer",
       r"In the figure, $O$ is the centre of the circle with radius $12\text{ cm}$. $ABCDE$ is a regular pentagon. (Give the answers correct to the nearest $0.1\text{ cm}$.)" "\n"
       r"(a) Find the distance between $O$ and $CD$." "\n"
       r"(b) Find $CD$.",
       r"(a) $9.7\text{ cm}$  (b) $14.1\text{ cm}$", figure="fig_rev8_11.png", answer_page=114)
cb.add(K, N, 12, 103, "Rev 8 Q12", "short_answer",
       r"$ABCD$ is a rectangle. $AC$ and $BD$ intersect at $O$. $AC = BD = 14\text{ cm}$ and $\angle AOD = 124^\circ$." "\n"
       r"(a) Find $AD$, correct to the nearest $0.01\text{ cm}$." "\n"
       r"(b) Find the area of $ABCD$, correct to the nearest $0.01\text{ cm}^2$.",
       r"(a) $12.36\text{ cm}$  (b) $81.25\text{ cm}^2$", answer_page=114)
cb.add(K, N, 13, 103, "Rev 8 Q13", "short_answer",
       "Determine whether the value of each of the following is a rational number or an irrational number.\n"
       r"(a) $\sin 60^\circ$" "\n"
       r"(b) $2 \tan 45^\circ$" "\n"
       r"(c) $3 \cos 60^\circ$" "\n"
       r"(d) $\sin^2 30^\circ + \cos^2 30^\circ$",
       "(a) Irrational number  (b) Rational number  (c) Rational number  (d) Rational number", answer_page=114)
cb.add(K, N, 14, 103, "Rev 8 Q14", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n"
       r"(a) $\frac{\cos 30^\circ}{\tan 60^\circ}$" "\n"
       r"(b) $\cos^2 45^\circ - \sin^2 45^\circ \tan^2 45^\circ$",
       r"(a) $\frac{1}{2}$  (b) $0$", answer_page=114)
cb.add(K, N, 15, 104, "Rev 8 Q15", "short_answer",
       r"Without using a calculator, find the acute angle $\theta$ in each of the following." "\n"
       r"(a) $\sqrt{2} \cos \theta + 1 = 2$" "\n"
       r"(b) $2 \tan \theta \sin 60^\circ = 1$",
       r"(a) $45^\circ$  (b) $30^\circ$", answer_page=114)
cb.add(K, N, 16, 104, "Rev 8 Q16", "short_answer",
       "Without using a calculator, find the unknown in each of the following figures.\n"
       "(a) Figure (a)\n"
       "(b) Figure (b)",
       r"(a) $12$  (b) $30^\circ$",
       figure=["fig_rev8_16a.png", "fig_rev8_16b.png"], answer_page=114)
cb.add(K, N, 17, 104, "Rev 8 Q17", "short_answer",
       r"In the figure, $ABCD$ is a trapezium, where $AD \parallel BC$. Find the height of the trapezium.",
       r"$9$", figure="fig_rev8_17.png", answer_page=114)
cb.add(K, N, 18, 104, "Rev 8 Q18", "short_answer",
       r"Given that $\tan \theta = \frac{35}{12}$, find the values of $\sin \theta$ and $\cos \theta$ without finding $\theta$.",
       r"$\sin \theta = \frac{35}{37}, \cos \theta = \frac{12}{37}$", answer_page=114)
cb.add(K, N, 19, 104, "Rev 8 Q19", "short_answer",
       r"Given that $\cos \theta = \frac{6}{\sqrt{55}}$, find the values of $\sin \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form.)",
       r"$\sin \theta = \sqrt{\frac{19}{55}}, \tan \theta = \frac{\sqrt{19}}{6}$", answer_page=114)
cb.add(K, N, 20, 104, "Rev 8 Q20", "short_answer",
       r"Without using a calculator, find $\theta$ in each of the following." "\n"
       r"(a) $\sin \theta - \cos 16^\circ = 0$" "\n"
       r"(b) $\sin 55^\circ \tan \theta = \cos 55^\circ$",
       r"(a) $74^\circ$  (b) $35^\circ$", answer_page=114)
cb.add(K, N, 21, 104, "Rev 8 Q21", "short_answer",
       "Without using a calculator, find the values of the following expressions.\n"
       r"(a) $\cos 23^\circ \tan 23^\circ - \cos 67^\circ$" "\n"
       r"(b) $5 \sin^2 42^\circ + 5 \sin^2 48^\circ$",
       r"(a) $0$  (b) $5$", answer_page=114)
cb.add(K, N, 22, 104, "Rev 8 Q22", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{\sin \theta}{\cos \theta} + \frac{3}{\tan(90^\circ - \theta)}$" "\n"
       r"(b) $\frac{\sin \theta}{\cos 60^\circ \tan \theta} - \sin(90^\circ - \theta)$" "\n"
       r"(c) $3 \tan^2 30^\circ - \cos^2 \theta$" "\n"
       r"(d) $2 \cos^2(90^\circ - \theta) - 4 \sin^2 45^\circ$",
       r"(a) $4 \tan \theta$  (b) $\cos \theta$  (c) $\sin^2 \theta$  (d) $-2 \cos^2 \theta$", answer_page=114)
cb.add(K, N, 23, 104, "Rev 8 Q23", "short_answer",
       r"(a) Express $7 \sin^2 x + 2 \cos^2 x$ in terms of $\cos^2 x$ only." "\n"
       r"(b) Given that $\cos x = 0.9$, find the value of $7 \sin^2 x + 2 \cos^2 x$ without finding $x$.",
       r"(a) $7 - 5 \cos^2 x$  (b) $2.95$", answer_page=114)
cb.add(K, N, 24, 104, "Rev 8 Q24", "short_answer",
       r"Given that $\cos(90^\circ - \theta) = \frac{4}{\sqrt{65}}$, find the values of $\cos \theta$ and $\tan \theta$ without finding $\theta$. (Leave the answers in surd form if necessary.)",
       r"$\cos \theta = \frac{7}{\sqrt{65}}, \tan \theta = \frac{4}{7}$", answer_page=114)
cb.add(K, N, 25, 104, "Rev 8 Q25", "short_answer",
       "Prove the following identities.\n"
       r"(a) $1 - \cos^2 \theta \equiv \tan^2 \theta \sin^2(90^\circ - \theta)$" "\n"
       r"(b) $\tan(90^\circ - \theta) \cos \theta + \sin \theta \equiv \frac{1}{\sin \theta}$",
       r"(a) R.H.S. $= \frac{\sin^2 \theta}{\cos^2 \theta} \cdot \cos^2 \theta = \sin^2 \theta = 1 - \cos^2 \theta =$ L.H.S.  "
       r"(b) L.H.S. $= \frac{\cos \theta}{\sin \theta} \cdot \cos \theta + \sin \theta = \frac{\cos^2 \theta + \sin^2 \theta}{\sin \theta} = \frac{1}{\sin \theta} =$ R.H.S.")
cb.add(K, N, 26, 105, "Rev 8 Q26", "short_answer",
       r"In the figure, $AD$ is the horizontal ground. $C$ is the peak of a hill. Peter climbs the hill from $A$ to $C$ via $B$, and finally reaches $D$." "\n"
       r"(a) Find the height of the hill." "\n"
       r"(b) Find the gradient of $BC$, correct to $3$ significant figures.",
       r"(a) $300\text{ m}$  (b) $0.307$", figure="fig_rev8_26.png", answer_page=114)
cb.add(K, N, 27, 105, "Rev 8 Q27", "short_answer",
       r"In the figure, $PQ$ and $QR$ are two straight paths along a hill. A cable is built to connect $P$ and $R$." "\n"
       r"(a) Find the least possible length of the cable, correct to the nearest m." "\n"
       r"(b) If the cable is *taut*, find the angle of inclination of the cable, correct to the nearest $0.1^\circ$.",
       r"(a) $2381\text{ m}$  (b) $24.4^\circ$", figure="fig_rev8_27.png", answer_page=114)
cb.add(K, N, 28, 105, "Rev 8 Q28", "short_answer",
       r"In the figure, $AB$ and $CD$ are two buildings. The angle of elevation of $C$ from $B$ is $19^\circ$, while the angle of depression of $C$ from $A$ is $38^\circ$. If the height of the building $AB$ is $80\text{ m}$, find $BD$, correct to the nearest m.",
       r"$71\text{ m}$", figure="fig_rev8_28.png", answer_page=114)
cb.add(K, N, 29, 105, "Rev 8 Q29", "short_answer",
       r"In the figure, Andy and Ben start cycling at the same point $P$ at the same time. Andy cycles due south and Ben cycles in the direction $100^\circ$. At a certain time, Andy and Ben arrive at $A$ and $B$ respectively. Suppose that Andy's speed : Ben's speed $= 2 : 3$. Find the compass bearing of $A$ from $B$, correct to the nearest $0.1^\circ$.",
       r"$\text{S}63.4^\circ\text{W}$", figure="fig_rev8_29.png", answer_page=114)
cb.add(K, N, 30, 105, "Rev 8 Q30", "short_answer",
       r"In the figure, a ship is at $B$ which is due south of a port $P$. The ship sails in the direction $\text{N}42^\circ\text{W}$ at a constant speed of $24\text{ km/h}$ for $2$ hours to $C$. The bearing of $C$ from $P$ is $\text{N}68^\circ\text{W}$. Find the shortest distance between the port and the ship, correct to the nearest $0.1\text{ km}$.",
       r"$15.2\text{ km}$", figure="fig_rev8_30.png", answer_page=114)
cb.add(K, N, 31, 105, "Rev 8 Q31", "short_answer",
       r"In the figure, $AB$ is a diameter of the semicircle $ABCD$. If $AB = 10\text{ cm}$ and $CD = 6\text{ cm}$, find the area of the shaded region, correct to $3$ significant figures.",
       r"$35.2\text{ cm}^2$", figure="fig_rev8_31.png", answer_page=114)
cb.add(K, N, 32, 106, "Rev 8 Q32", "short_answer",
       r"In the figure, $BCD$ is a straight line. Find $BC$. (Leave the answer in surd form.)",
       r"$15(\sqrt{3} - 1)\text{ cm}$", figure="fig_rev8_32.png", answer_page=114)
cb.add(K, N, 33, 106, "Rev 8 Q33", "short_answer",
       r"Find the area of a regular hexagon of side length $6\text{ cm}$. (Leave the answer in surd form.)",
       r"$54\sqrt{3}\text{ cm}^2$", answer_page=114)
cb.add(K, N, 34, 106, "Rev 8 Q34", "short_answer",
       r"Without using a calculator, find the acute angle $\theta$ in each of the following." "\n"
       r"(a) $\tan(90^\circ - \theta) \sin^2 45^\circ - \cos 30^\circ = 0$" "\n"
       r"(b) $\frac{5 \sin \theta - 2 \cos \theta}{4 \sin(90^\circ - \theta)} = \sin^2 60^\circ$",
       r"(a) $30^\circ$  (b) $45^\circ$", answer_page=114)
cb.add(K, N, 35, 106, "Rev 8 Q35", "short_answer",
       "Without using a calculator, find the values of the following expressions. (Leave the answers in surd form if necessary.)\n"
       r"(a) $\tan^2 17^\circ - \frac{1}{\sin^2 73^\circ}$" "\n"
       r"(b) $\frac{\sin^2 24^\circ}{\tan 60^\circ} + 2 \tan^2 30^\circ \cos 30^\circ \sin^2 66^\circ$",
       r"(a) $-1$  (b) $\frac{1}{\sqrt{3}}$", answer_page=114)
cb.add(K, N, 36, 106, "Rev 8 Q36", "short_answer",
       r"Without using a calculator, find the value of the following expression." "\n"
       r"$\sin^2 3^\circ + \sin^2 7^\circ + \sin^2 11^\circ + \dots + \sin^2 83^\circ + \sin^2 87^\circ$",
       r"$11$", answer_page=114)
cb.add(K, N, 37, 106, "Rev 8 Q37", "short_answer",
       "Simplify the following expressions.\n"
       r"(a) $\frac{\cos \theta}{\sin^2 60^\circ} - \frac{\sin(90^\circ - \theta)}{\tan 45^\circ}$" "\n"
       r"(b) $\frac{\cos 60^\circ}{1 + \cos(90^\circ - \theta)} - \frac{\sin 30^\circ}{1 - \cos(90^\circ - \theta)}$",
       r"(a) $\frac{\cos \theta}{3}$  (b) $-\frac{\sin \theta}{\cos^2 \theta}$ (or $-\frac{\tan \theta}{\cos \theta}$)", answer_page=114)
cb.add(K, N, 38, 106, "Rev 8 Q38", "short_answer",
       "Prove the following identities.\n"
       r"(a) $\tan(90^\circ - \theta) + \frac{\cos(90^\circ - \theta)}{1 + \sin(90^\circ - \theta)} \equiv \frac{1}{\sin \theta}$" "\n"
       r"(b) $\frac{\sin \theta \cos \theta - \sin(90^\circ - \theta)}{1 - \sin \theta - \sin^2(90^\circ - \theta)} \equiv \tan(90^\circ - \theta)$",
       r"(a) L.H.S. $= \frac{\cos \theta}{\sin \theta} + \frac{\sin \theta}{1 + \cos \theta} = \frac{\cos \theta + \cos^2 \theta + \sin^2 \theta}{\sin \theta (1 + \cos \theta)} = \frac{1 + \cos \theta}{\sin \theta (1 + \cos \theta)} = \frac{1}{\sin \theta} =$ R.H.S.  "
       r"(b) L.H.S. $= \frac{\cos \theta (\sin \theta - 1)}{\sin^2 \theta - \sin \theta} = \frac{\cos \theta (\sin \theta - 1)}{\sin \theta (\sin \theta - 1)} = \frac{\cos \theta}{\sin \theta} = \tan(90^\circ - \theta) =$ R.H.S.")
cb.add(K, N, 39, 106, "Rev 8 Q39", "short_answer",
       r"The bearings of $A$, $B$ and $C$ from the same point $O$ are $040^\circ$, $320^\circ$ and $110^\circ$ respectively. Suppose that $OA = OB = OC = 10$. Find the perpendicular distance from $C$ to $AB$, correct to $3$ significant figures.",
       r"$11.1$", answer_page=114)
cb.add(K, N, 40, 106, "Rev 8 Q40", "short_answer",
       r"In the figure, $AB \perp BC$, $\angle BAC = 60^\circ$ and $\angle ACB = 30^\circ$. Let $D$ be a point on $AB$ such that $CD$ is the angle bisector of $\angle ACB$. Let $E$ be a point on $AC$ such that $DE \perp AC$." "\n"
       r"(a) Prove that $\triangle ECD \cong \triangle BCD$." "\n"
       r"(b) For simplicity, let us choose $AB = 1$, $AC = 2$ and $BC = \sqrt{3}$. (i) Find $AE$ and $DE$. (ii) Hence, find $\tan 15^\circ$. (Leave the answers in surd form.)",
       r"(a) In $\triangle ECD$ and $\triangle BCD$, $\angle CED = \angle CBD = 90^\circ$, $\angle ECD = \angle BCD = 15^\circ$, $CD = CD$ (common side). $\therefore \triangle ECD \cong \triangle BCD$ (AAS).  "
       r"(b) (i) $AE = 2 - \sqrt{3}, DE = \sqrt{3}(2 - \sqrt{3})$  (ii) $2 - \sqrt{3}$",
       figure="fig_rev8_40.png", answer_page=114)
cb.add(K, N, 41, 107, "Rev 8 Q41", "single_choice",
       r"The gradients of two straight roads $PQ$ and $RS$ are $1 : 5$ and $1 : 10$ respectively. If the angle of inclination of $PQ$ is $\theta$, then the angle of inclination of $RS$ is",
       "C",
       options=[r"equal to $2\theta$.", r"greater than $\theta$ but less than $2\theta$.", r"greater than $0.5\theta$ but less than $\theta$.", r"equal to $0.5\theta$."],
       correct=3, answer_page=114)
cb.add(K, N, 42, 107, "Rev 8 Q42", "single_choice",
       r"In the figure, the scale of the contour map is $1 : n$. $AB$ is measured as $2\text{ cm}$ on the map. If the angle of inclination of $AB$ is $11.3^\circ$, find the value of $n$, correct to the nearest $100$.",
       "B",
       options=[r"$12\ 500$", r"$25\ 000$", r"$50\ 000$", r"$100\ 000$"],
       correct=2, figure="fig_rev8_42.png", answer_page=114)
cb.add(K, N, 43, 107, "Rev 8 Q43", "single_choice",
       r"In the figure, the boy is $6\text{ m}$ away from a building. His eye level $E$ is $1.42\text{ m}$ above the horizontal ground. The angle of elevation of the roof $R$ of the building from $E$ is $55^\circ$. Find the angle of depression of the boy's feet $F$ from $R$, correct to the nearest degree.",
       "D",
       options=[r"$50^\circ$", r"$53^\circ$", r"$57^\circ$", r"$59^\circ$"],
       correct=4, figure="fig_rev8_43.png", answer_page=114)
cb.add(K, N, 44, 107, "Rev 8 Q44", "single_choice",
       r"If the bearings of $P$ and $Q$ from the same point $R$ are $\text{N}80^\circ\text{E}$ and $\text{N}30^\circ\text{W}$ respectively, which of the following may be the bearing of $P$ from $Q$?",
       "D",
       options=[r"$\text{N}80^\circ\text{E}$", r"$\text{N}30^\circ\text{E}$", r"$\text{S}30^\circ\text{E}$", r"$\text{S}80^\circ\text{E}$"],
       correct=4, answer_page=114)
cb.add(K, N, 45, 107, "Rev 8 Q45", "single_choice",
       r"The bearing of $B$ from $A$ is $123^\circ$, while the bearing of $C$ from $B$ is $213^\circ$. If $AC = 222\text{ m}$ and $AB = 210\text{ m}$, then $BC =$",
       "B",
       options=[r"$12\text{ m}$.", r"$72\text{ m}$.", r"$198\text{ m}$.", r"$306\text{ m}$."],
       correct=2, answer_page=114)
cb.add(K, N, 46, 107, "Rev 8 Q46", "single_choice",
       r"In the figure, $ABCD$ is a square. $M$ is the mid-point of $AB$. $AP : PD = 4 : 1$. Find $\angle CPM$, correct to the nearest $0.01^\circ$.",
       "B",
       options=[r"$67.62^\circ$", r"$69.30^\circ$", r"$70.35^\circ$", r"$72.03^\circ$"],
       correct=2, figure="fig_rev8_46.png", answer_page=114)
cb.add(K, N, 47, 107, "Rev 8 Q47", "single_choice",
       r"If $x$ is an acute angle and $\cos x = k$, then $\tan x =$",
       "D",
       options=[r"$\frac{1}{\sqrt{1 + k^2}}$.", r"$\frac{1}{\sqrt{1 - k^2}}$.", r"$\frac{\sqrt{1 + k^2}}{k}$.", r"$\frac{\sqrt{1 - k^2}}{k}$."],
       correct=4, answer_page=114)
cb.add(K, N, 48, 107, "Rev 8 Q48", "single_choice",
       r"If $0^\circ < \theta < 45^\circ$, which of the following must be true?" "\n"
       r"I. $\sin^2 \theta < \cos^2 \theta$" "\n"
       r"II. $\sin^2 \theta < \tan^2 \theta$" "\n"
       r"III. $\cos^2 \theta < \tan^2 \theta$",
       "C",
       options=["I only", "III only", "I and II only", "II and III only"],
       correct=3, answer_page=114)
cb.add(K, N, 49, 107, "Rev 8 Q49", "single_choice",
       r"Let $x$ be an acute angle. If $\sqrt{3} \tan x = 2 \sin x$, then $x =$",
       "A",
       options=[r"$30^\circ$.", r"$45^\circ$.", r"$60^\circ$.", r"$75^\circ$."],
       correct=1, answer_page=114)
cb.add(K, N, 50, 107, "Rev 8 Q50", "single_choice",
       r"$\cos^2 15^\circ + \cos^2 30^\circ + \cos^2 45^\circ + \cos^2 60^\circ + \cos^2 75^\circ =$",
       "A",
       options=[r"$2.5$.", r"$2.75$.", r"$3.25$.", r"$4.5$."],
       correct=1, answer_page=114)
cb.add(K, N, 51, 108, "Rev 8 Q51", "short_answer",
       r"In the figure, $A$, $B$ and $C$ are three bus stops on the horizontal ground. $A$ is $400\text{ m}$ due north of $B$ and $C$ is due east of $B$. The distance between $A$ and $C$ is $850\text{ m}$. Find the true bearing of $A$ from $C$, correct to the nearest degree. (Refer to HKCEE 2008 Paper 1 Q4)",
       r"$298^\circ$", figure="fig_rev8_51.png", answer_page=114)
cb.add(K, N, 52, 108, "Rev 8 Q52", "single_choice",
       r"In the figure, the bearing of $P$ from $O$ is $\text{N}34^\circ\text{W}$ and the bearing of $Q$ from $O$ is $\text{S}82^\circ\text{W}$. If $P$ and $Q$ are equidistant from $O$, the bearing of $Q$ from $P$ is (Refer to HKDSE 2013 Paper 2 Q20)",
       "D",
       options=[r"$\text{N}21^\circ\text{E}$.", r"$\text{N}24^\circ\text{E}$.", r"$\text{S}21^\circ\text{W}$.", r"$\text{S}24^\circ\text{W}$."],
       correct=4, figure="fig_rev8_52.png", answer_page=114)
cb.add(K, N, 53, 108, "Rev 8 Q53", "single_choice",
       r"In the figure, $AB$ and $CD$ are the heights of two buildings on the horizontal ground. $AB = 35\text{ m}$ and $AC = 16\text{ m}$. If the angle of elevation of $B$ from $D$ is $13^\circ$, find the angle of depression of $A$ from $D$, correct to the nearest degree. (Refer to HKCEE 2002 Paper 2 Q24)",
       "B",
       options=[r"$59^\circ$", r"$63^\circ$", r"$65^\circ$", r"$77^\circ$"],
       correct=2, figure="fig_rev8_53.png", answer_page=114)
cb.add(K, N, 54, 108, "Rev 8 Q54", "single_choice",
       r"In the figure, $ABCD$ is a rectangle. If $E$ is a point lying on $AB$ such that $\angle ADE = 19^\circ$, find $\angle BEC$, correct to the nearest degree. (Refer to HKDSE 2017 Paper 2 Q22)",
       "D",
       options=[r"$59^\circ$", r"$68^\circ$", r"$73^\circ$", r"$77^\circ$"],
       correct=4, figure="fig_rev8_54.png", answer_page=114)
cb.add(K, N, 55, 108, "Rev 8 Q55", "single_choice",
       r"In the figure, the diameter of the semicircle $ABC$ is $10\text{ cm}$. If $AC = 7\text{ cm}$, find the area of the shaded region, correct to the nearest $0.1\text{ cm}^2$. (Refer to HKDSE 2013 Paper 2 Q16)",
       "B",
       options=[r"$3.6\text{ cm}^2$", r"$6.9\text{ cm}^2$", r"$7.1\text{ cm}^2$", r"$14.2\text{ cm}^2$"],
       correct=2, figure="fig_rev8_55.png", answer_page=114)
cb.add(K, N, 56, 109, "Rev 8 Q56", "single_choice",
       r"In the figure, $\sin \theta - \cos \theta =$ (Refer to HKCEE 2011 Paper 2 Q21)",
       "A",
       options=[r"$\frac{7}{13}$.", r"$-\frac{7}{13}$.", r"$\frac{12}{5}$.", r"$-\frac{5}{12}$."],
       correct=1, figure="fig_rev8_56.png", answer_page=114)
cb.add(K, N, 57, 109, "Rev 8 Q57", "single_choice",
       r"If $x$ and $y$ are acute angles such that $x + y = 90^\circ$, which of the following must be true? (Refer to HKCEE 2007 Paper 2 Q20)" "\n"
       r"I. $\sin x \sin y = \cos x \cos y$" "\n"
       r"II. $\sin^2 x - \cos^2 y = 0$" "\n"
       r"III. $\tan(90^\circ - x) \tan(90^\circ - y) = 1$",
       "D",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=4, answer_page=114)
cb.add(K, N, 58, 109, "Rev 8 Q58", "single_choice",
       r"If $x$ is an acute angle, then $\frac{\cos x}{1 - \cos(90^\circ - x)} - \frac{\sin(90^\circ - x)}{\tan 45^\circ + \sin x} =$ (Refer to HKDSE 2015 Paper 2 Q19)",
       "D",
       options=[r"$\frac{2}{\cos x}$.", r"$2 \sin x$.", r"$\frac{2}{\tan x}$.", r"$2 \tan x$."],
       correct=4, answer_page=114)
cb.add(K, N, 59, 109, "Rev 8 Q59", "single_choice",
       r"$\sin^2 3^\circ + \sin^2 6^\circ + \sin^2 9^\circ + \dots + \sin^2 84^\circ + \sin^2 87^\circ =$ (Refer to HKCEE 2010 Paper 2 Q46)",
       "B",
       options=[r"$14$.", r"$14.5$.", r"$15$.", r"$15.5$."],
       correct=2, answer_page=114)

# ==================== 08.18 Investigation Task (1 - 6) ====================
N = "08.18 Investigation Task"
K = "inv_task"
cb.add(K, N, 1, 110, "Investigation Task Q1", "short_answer",
       "Prepare a piece of square paper $ABCD$. Fold $BC$ up to $AD$, unfold to get crease $EF$. Fold $C$ up to $EF$ such that $C$ meets $EF$ at $H$, unfold to get crease $BG$.\n"
       r"(a) Find $BE : BH$." "\n"
       r"(b) Find $\angle EBH$ and $\angle CBH$.",
       r"(a) $1 : 2$  (b) $\angle EBH = 60^\circ, \angle CBH = 30^\circ$",
       figure="fig_it8_1.png", answer_page=114)
cb.add(K, N, 2, 110, "Investigation Task Q2", "short_answer",
       r"As $\triangle BCG \cong \triangle BHG$, $\angle CBG = \angle\text{______}$. Thus, $\angle CBG = \text{______}$.",
       r"$HBG, 15^\circ$",
       figure="fig_it8_1.png", answer_page=114)
cb.add(K, N, 3, 110, "Investigation Task Q3", "short_answer",
       r"Fold $A$ up to $C$ to get diagonal crease $BD$. Fold $D$ up to $BD$ such that $DG \parallel BC$ to get crease $GJ$, with $GI \perp BD$. Let $DI = 1$. Consider $\triangle DGI$. Find $GI$ and $DG$. (Express the answers in surd form if necessary.)",
       r"$GI = 1, DG = \sqrt{2}$",
       figure="fig_it8_3.png", answer_page=114)
cb.add(K, N, 4, 110, "Investigation Task Q4", "short_answer",
       r"Consider $\triangle BGI$. Find (Express the answers in surd form if necessary.)" "\n"
       r"(a) $\angle GBI$," "\n"
       r"(b) $BI$ and $BG$.",
       r"(a) $30^\circ$  (b) $BI = \sqrt{3}, BG = 2$",
       figure="fig_it8_3.png", answer_page=114)
cb.add(K, N, 5, 110, "Investigation Task Q5", "short_answer",
       r"Consider $\triangle BCD$. Find $BC$ and $CG$. (Express the answers in surd form if necessary.)",
       r"$BC = \frac{\sqrt{6} + \sqrt{2}}{2}, CG = \frac{\sqrt{6} - \sqrt{2}}{2}$",
       figure="fig_it8_3.png", answer_page=114)
cb.add(K, N, 6, 110, "Investigation Task Q6", "short_answer",
       r"Consider $\triangle BCG$." "\n"
       "(a) Refer to the figure. Fill in the blanks.\n"
       r"(b) Write down the values of (i) $\sin 15^\circ$, $\cos 15^\circ$ and $\tan 15^\circ$; (ii) $\sin 75^\circ$, $\cos 75^\circ$ and $\tan 75^\circ$. (Express the answers in surd form if necessary.)",
       r"(a) $\angle GBC = 15^\circ, \angle BGC = 75^\circ, BG = 2, BC = \frac{\sqrt{6}+\sqrt{2}}{2}, CG = \frac{\sqrt{6}-\sqrt{2}}{2}$  "
       r"(b) (i) $\sin 15^\circ = \frac{\sqrt{6} - \sqrt{2}}{4}, \cos 15^\circ = \frac{\sqrt{6} + \sqrt{2}}{4}, \tan 15^\circ = \frac{\sqrt{3} - 1}{\sqrt{3} + 1}$ (or $2 - \sqrt{3}$)  "
       r"(ii) $\sin 75^\circ = \frac{\sqrt{6} + \sqrt{2}}{4}, \cos 75^\circ = \frac{\sqrt{6} - \sqrt{2}}{4}, \tan 75^\circ = \frac{\sqrt{3} + 1}{\sqrt{3} - 1}$ (or $2 + \sqrt{3}$)",
       figure="fig_it8_6.png", answer_page=114)


def audit_part_b(items):
    sec_stats = {}
    missing_figs = []
    stubs = []
    bad_markers = []
    empty_sq = []
    cue_no_fig = []
    stub_re = re.compile(r"\[[^\]]+#\d+\s*-\s*\d+\]")
    bad_re = re.compile(r"\?\s*\(check|TODO|TBD|FIXME", re.IGNORECASE)
    cue_re = re.compile(r"\b(in the figure|as shown|refer to the figure|following figure)\b", re.IGNORECASE)

    for it in items:
        lid = it.get("id") or it.get("local_id") or ""
        node = it.get("node_name") or it.get("section") or lid.rsplit("_", 1)[0]
        st = sec_stats.setdefault(node, {"items": 0, "subq": 0, "figs": set()})
        st["items"] += 1
        ilist = it.get("item_list") or []
        st["subq"] += len(ilist)
        if not ilist:
            empty_sq.append(lid)
        raw_json = json.dumps(it, ensure_ascii=False)
        if stub_re.search(raw_json):
            stubs.append(lid)
        if bad_re.search(raw_json):
            bad_markers.append(lid)
        has_fig = False
        for blk in (it.get("content") or []):
            for ch in (blk.get("children") or []):
                if ch.get("_type") == "image" and ch.get("_local_file"):
                    has_fig = True
                    fn = ch["_local_file"]
                    st["figs"].add(fn)
                    if not os.path.exists(os.path.join(FIG_DIR, fn)):
                        missing_figs.append((lid, fn))
        for sq in ilist:
            for blk in (sq.get("text") or []):
                for ch in (blk.get("children") or []):
                    if ch.get("_type") == "image" and ch.get("_local_file"):
                        has_fig = True
                        fn = ch["_local_file"]
                        st["figs"].add(fn)
                        if not os.path.exists(os.path.join(FIG_DIR, fn)):
                            missing_figs.append((lid, fn))
            plain = sq.get("plain_text") or ""
            if cue_re.search(plain) and not has_fig:
                cue_no_fig.append((lid, plain[:80]))

    print("\n=== PART B AUDIT ===")
    total_i, total_s = 0, 0
    all_figs = set()
    for k, v in sec_stats.items():
        total_i += v["items"]
        total_s += v["subq"]
        all_figs.update(v["figs"])
        print(f"  {k:28s}: {v['items']:3d} items, {v['subq']:3d} subq, {len(v['figs']):2d} figs")
    print(f"TOTAL: {total_i} items, {total_s} subq, {len(all_figs)} unique figs")
    print(f"missing_figs={len(missing_figs)} {missing_figs}")
    print(f"stubs={len(stubs)} {stubs}")
    print(f"bad_markers={len(bad_markers)} {bad_markers}")
    print(f"empty_sq={len(empty_sq)} {empty_sq}")
    print(f"cue_no_fig={len(cue_no_fig)} {cue_no_fig}")


if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch8b"))

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cb.items, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(cb.items)} items -> {OUT_JSON}")
    audit_part_b(cb.items)
