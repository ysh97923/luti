import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

BOOK_ID = "1A_WB"
BOOK_NAME = "教图 创新数学【作业簿 英文版】 1A"
WS_DIR = os.path.join(REPO_ROOT, "workspaces", BOOK_ID)
PDF_PATH = os.path.join(WS_DIR, "merged_source.pdf")
PAGES_3X = os.path.join(WS_DIR, "pages_3x")
FIG_DIR = os.path.join(WS_DIR, "ch2", "figures")
VERIFY_DIR = os.path.join(WS_DIR, "verify_sheets")

set_source(PDF_PATH, PAGES_3X)

os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Each tuple: (qid, page_num, [x1, y1, x2, y2], filename, desc, pad)
CROP_SPECS = [
    ("ch2_s2_1_02", 13, [302, 628, 698, 658], "s2_1_q02.png", "2.1 Q2 number line A, -2, B, 1, C, D", 20),
    ("ch2_s2_1_03", 13, [302, 843, 698, 875], "s2_1_q03.png", "2.1 Q3 number line -3, 0", 20),
    ("ch2_s2_1_03_sol", 93, [140, 243, 550, 272], "s2_1_q03_sol.png", "2.1 Q3 solution marked number line -3, -2.5, -1, 0, +0.5", 20),
    ("ch2_s2_1_08", 14, [302, 824, 698, 855], "s2_1_q08.png", "2.1 Q8 number line A, -2, B, C, 3", 20),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = smart_crop_3x(
        pg,
        box,
        os.path.join(FIG_DIR, fname),
        pad=pad,
        color_thresh=18,
        auto_expand=False,
    )
    m = info["ink_margins"]
    flag = " [EDGE_CLIP_RISK]" if min(m) < 4 else ""
    print(f"Cropped {fname} (p.{pg}) -> {info['crop_size']} margins={m}{flag}")
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    os.path.join(VERIFY_DIR, "verify_ch2"),
    per_sheet=8,
)
print("Generated Ch2 verification sheets:", sheets)

cb = ChapterBuilder(
    ch_num=2,
    ch_title="02 Chapter 2 Directed Numbers",
    ws_sub="ch2",
    book_prefix=BOOK_ID,
    book_name=BOOK_NAME,
    source_pdf=PDF_PATH,
)

# ==================== 02.01 2.1 Introduction to Directed Numbers (Q1 - Q8) ====================
N = "02.01 2.1 Introduction to Directed Numbers"
K = "s2_1"

cb.add(
    K, N, 1, 13, "Basic", "short_answer",
    "Consider the integers $+2, +7, -3, +4, -2, -5$ and $+1$.\n"
    "(a) Write down all positive numbers.\n"
    "(b) Write down all negative numbers.\n"
    "(c) Write down a pair of opposite numbers.",
    "(a) $+2, +7, +4, +1$\n"
    "(b) $-3, -2, -5$\n"
    "(c) $+2, -2$",
    answer_page=92,
    analysis={
        "a": "$+2, +7, +4$ and $+1$ are positive numbers.",
        "b": "$-3, -2$ and $-5$ are negative numbers.",
        "c": "$+2$ and $-2$ are opposite numbers.",
    },
)

cb.add(
    K, N, 2, 13, "Basic", "short_answer",
    "Consider the following number line.\n"
    "(a) Write down the letter(s) representing positive numbers.\n"
    "(b) Write down the letter(s) representing negative numbers.\n"
    "(c) Write down the letters representing a pair of opposite numbers.",
    "(a) $C, D$\n"
    "(b) $A, B$\n"
    "(c) $A, D$",
    figure="s2_1_q02.png",
    answer_page=92,
    analysis={
        "a": "$\\because 1$ division represents $1$ unit.\n"
             "$\\therefore C$ and $D$ are positive numbers.",
        "b": "$\\because 1$ division represents $1$ unit.\n"
             "$\\therefore A$ and $B$ are negative numbers.",
        "c": "$\\because A = -4$ and $D = 4$.\n"
             "$\\therefore A$ and $D$ are opposite numbers.",
    },
)

cb.add(
    K, N, 3, 13, "Basic", "short_answer",
    "Mark the numbers $-1$, $-2.5$ and $+0.5$ on the number line below.",
    "Each division represents $0.5$ unit. Mark $-2.5$ at $1$ division to the right of $-3$, $-1$ at $2$ divisions to the left of $0$, and $+0.5$ at $1$ division to the right of $0$.",
    figure="s2_1_q03.png",
    answer_page=93,
    analysis="Note that $1$ division represents $0.5$ unit.\n"
             "Mark $-2.5$ at $1$ division to the right of $-3$, $-1$ at $2$ divisions to the left of $0$, and $+0.5$ at $1$ division to the right of $0$ as shown below.",
    analysis_figure="s2_1_q03_sol.png",
)

cb.add(
    K, N, 4, 14, "Basic", "short_answer",
    "By comparing each of the following pairs of numbers, fill in the blanks with the symbol ‘$>$’ or ‘$<$’.\n"
    "(a) $+3 \\;\\square\\; -5$\n"
    "(b) $-\\frac{4}{9} \\;\\square\\; -\\frac{4}{5}$\n"
    "(c) $-2.3 \\;\\square\\; 0$\n"
    "(d) $-7.2 \\;\\square\\; -5.8$",
    "(a) $>$\n"
    "(b) $>$\n"
    "(c) $<$\n"
    "(d) $<$",
    answer_page=93,
    analysis={
        "a": "$+3 > -5$",
        "b": "$-\\frac{4}{9} > -\\frac{4}{5}$",
        "c": "$-2.3 < 0$",
        "d": "$-7.2 < -5.8$",
    },
)

cb.add(
    K, N, 5, 14, "Basic", "short_answer",
    "(a) Arrange $+5, -2, +3.5, -9$ and $-0.2$ in ascending order using the symbol ‘$<$’.\n"
    "(b) Arrange $-1, +1\\frac{3}{5}, -1\\frac{2}{5}, -1\\frac{2}{9}$ and $+1\\frac{3}{8}$ in descending order using the symbol ‘$>$’.",
    "(a) $-9 < -2 < -0.2 < +3.5 < +5$\n"
    "(b) $+1\\frac{3}{5} > +1\\frac{3}{8} > -1 > -1\\frac{2}{9} > -1\\frac{2}{5}$",
    answer_page=93,
    analysis={
        "a": "$-9 < -2 < -0.2 < +3.5 < +5$",
        "b": "$+1\\frac{3}{5} > +1\\frac{3}{8} > -1 > -1\\frac{2}{9} > -1\\frac{2}{5}$",
    },
)

cb.add(
    K, N, 6, 14, "Integrated Questions", "short_answer",
    "$+1\\text{ cm}$ represents an increase of $1\\text{ cm}$ in the water level of a reservoir. The monthly changes in the water level of the reservoir in the last four months were $+0.8\\text{ cm}, -1.5\\text{ cm}, -1.2\\text{ cm}$ and $+1.6\\text{ cm}$ respectively.\n"
    "(a) Arrange the monthly changes in the water level in ascending order using the symbol ‘$<$’.\n"
    "(b) What is the greatest monthly decrease in the water level?",
    "(a) $-1.5\\text{ cm} < -1.2\\text{ cm} < +0.8\\text{ cm} < +1.6\\text{ cm}$\n"
    "(b) $1.5\\text{ cm}$",
    answer_page=94,
    analysis={
        "a": "$-1.5\\text{ cm} < -1.2\\text{ cm} < +0.8\\text{ cm} < +1.6\\text{ cm}$",
        "b": "The greatest monthly decrease in the water level is $1.5\\text{ cm}$.",
    },
)

cb.add(
    K, N, 7, 14, "Exam Practice", "short_answer",
    "Directed numbers are used to represent the remaining stored value and the overdraft on an Octopus card. For example, $-10$ dollars represents that the overdraft is $10$ dollars. Use a directed number to represent each of the following situations.\n"
    "(a) The overdraft on Jane’s Octopus card is $5$ dollars.\n"
    "(b) The remaining stored value on Matthew’s Octopus card is $24$ dollars.",
    "(a) $-5$ dollars\n"
    "(b) $+24$ dollars",
    answer_page=94,
    analysis={
        "a": "$-5$ dollars represents that the overdraft on Jane’s Octopus card is $5$ dollars.",
        "b": "$+24$ dollars represents that the remaining stored value on Matthew’s Octopus card is $24$ dollars.",
    },
)

cb.add(
    K, N, 8, 14, "Exam Practice", "short_answer",
    "Write down the numbers represented by $A$, $B$ and $C$ on the number line below.",
    "$A = -4$, $B = -1$, $C = 2$",
    figure="s2_1_q08.png",
    answer_page=94,
    analysis="$\\because 1$ division represents $1$ unit.\n"
             "$\\therefore A = -4$, $B = -1$ and $C = 2$.",
)

# ==================== 02.02 2.2 Addition and Subtraction (Q1 - Q9) ====================
N = "02.02 2.2 Addition and Subtraction"
K = "s2_2"

cb.add(
    K, N, 1, 15, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $-2 + (+7)$\n"
    "(b) $(-8) + (-5)$\n"
    "(c) $(+3.2) + (-5.7)$\n"
    "(d) $-6.8 + (-2.5)$",
    "(a) $5$\n"
    "(b) $-13$\n"
    "(c) $-2.5$\n"
    "(d) $-9.3$",
    answer_page=95,
    analysis={
        "a": "$-2 + (+7)$\n$= -2 + 7$\n$= +(7 - 2)$\n$= 5$",
        "b": "$(-8) + (-5)$\n$= -8 - 5$\n$= -(8 + 5)$\n$= -13$",
        "c": "$(+3.2) + (-5.7)$\n$= 3.2 - 5.7$\n$= -(5.7 - 3.2)$\n$= -2.5$",
        "d": "$-6.8 + (-2.5)$\n$= -6.8 - 2.5$\n$= -(6.8 + 2.5)$\n$= -9.3$",
    },
)

cb.add(
    K, N, 2, 15, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $-5 + (-8) + (+9)$\n"
    "(b) $+4 + (-3) + (-8)$",
    "(a) $-4$\n"
    "(b) $-7$",
    answer_page=96,
    analysis={
        "a": "$-5 + (-8) + (+9)$\n$= -5 - 8 + 9$\n$= -(5 + 8) + 9$\n$= -13 + 9$\n$= -(13 - 9)$\n$= -4$",
        "b": "$+4 + (-3) + (-8)$\n$= 4 - 3 - 8$\n$= +(4 - 3) - 8$\n$= 1 - 8$\n$= -(8 - 1)$\n$= -7$",
    },
)

cb.add(
    K, N, 3, 15, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $(+9) - (+7)$\n"
    "(b) $-5 - (-6)$\n"
    "(c) $+6.5 - (-1.5)$\n"
    "(d) $(-8.1) - (+5.1)$",
    "(a) $2$\n"
    "(b) $1$\n"
    "(c) $8$\n"
    "(d) $-13.2$",
    answer_page=96,
    analysis={
        "a": "$(+9) - (+7)$\n$= 9 - 7$\n$= +(9 - 7)$\n$= 2$",
        "b": "$-5 - (-6)$\n$= -5 + 6$\n$= +(6 - 5)$\n$= 1$",
        "c": "$+6.5 - (-1.5)$\n$= +6.5 + 1.5$\n$= +(6.5 + 1.5)$\n$= 8$",
        "d": "$(-8.1) - (+5.1)$\n$= -8.1 - 5.1$\n$= -(8.1 + 5.1)$\n$= -13.2$",
    },
)

cb.add(
    K, N, 4, 15, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $-11 - (+4) - (-3)$\n"
    "(b) $+3 - (+7) - (-6)$",
    "(a) $-12$\n"
    "(b) $2$",
    answer_page=97,
    analysis={
        "a": "$-11 - (+4) - (-3)$\n$= -11 - 4 + 3$\n$= -(11 + 4) + 3$\n$= -15 + 3$\n$= -(15 - 3)$\n$= -12$",
        "b": "$+3 - (+7) - (-6)$\n$= +3 - 7 + 6$\n$= -(7 - 3) + 6$\n$= -4 + 6$\n$= +(6 - 4)$\n$= 2$",
    },
)

cb.add(
    K, N, 5, 16, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $10 - 17 + 4$\n"
    "(b) $-17 + 11 + 8$\n"
    "(c) $-2.4 + 9.3 + 8.5$\n"
    "(d) $-6.3 - 12.4 + 5.1$",
    "(a) $-3$\n"
    "(b) $2$\n"
    "(c) $15.4$\n"
    "(d) $-13.6$",
    answer_page=97,
    analysis={
        "a": "$10 - 17 + 4$\n$= -7 + 4$\n$= -3$",
        "b": "$-17 + 11 + 8$\n$= -6 + 8$\n$= 2$",
        "c": "$-2.4 + 9.3 + 8.5$\n$= 6.9 + 8.5$\n$= 15.4$",
        "d": "$-6.3 - 12.4 + 5.1$\n$= -18.7 + 5.1$\n$= -13.6$",
    },
)

cb.add(
    K, N, 6, 16, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $(+14) - (+6) + (-5)$\n"
    "(b) $-19 + (-8) - (-3)$\n"
    "(c) $-10.8 - (-15.7) + (-8.4)$\n"
    "(d) $(+1.7) + (-19.6) - (-2.5)$",
    "(a) $3$\n"
    "(b) $-24$\n"
    "(c) $-3.5$\n"
    "(d) $-15.4$",
    answer_page=98,
    analysis={
        "a": "$(+14) - (+6) + (-5)$\n$= 14 - 6 - 5$\n$= 8 - 5$\n$= 3$",
        "b": "$-19 + (-8) - (-3)$\n$= -19 - 8 + 3$\n$= -27 + 3$\n$= -24$",
        "c": "$-10.8 - (-15.7) + (-8.4)$\n$= -10.8 + 15.7 - 8.4$\n$= 4.9 - 8.4$\n$= -3.5$",
        "d": "$(+1.7) + (-19.6) - (-2.5)$\n$= 1.7 - 19.6 + 2.5$\n$= -17.9 + 2.5$\n$= -15.4$",
    },
)

cb.add(
    K, N, 7, 16, "Integrated Questions", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $(+5) + \\left(-7\\frac{1}{4}\\right)$\n"
    "(b) $-5\\frac{1}{3} - \\left(-6\\frac{2}{3}\\right)$\n"
    "(c) $-7.4 - [(-9.1) + (-3.2)]$\n"
    "(d) $13.6 - [8.3 - (-11.5)] + 15.4$",
    "(a) $-2\\frac{1}{4}$\n"
    "(b) $1\\frac{1}{3}$\n"
    "(c) $4.9$\n"
    "(d) $9.2$",
    answer_page=99,
    analysis={
        "a": "$(+5) + \\left(-7\\frac{1}{4}\\right)$\n$= 5 - 7\\frac{1}{4}$\n$= -2\\frac{1}{4}$",
        "b": "$-5\\frac{1}{3} - \\left(-6\\frac{2}{3}\\right)$\n$= -5\\frac{1}{3} + 6\\frac{2}{3}$\n$= 1\\frac{1}{3}$",
        "c": "$-7.4 - [(-9.1) + (-3.2)]$\n$= -7.4 - [-9.1 - 3.2]$\n$= -7.4 - [-12.3]$\n$= -7.4 + 12.3$\n$= 4.9$",
        "d": "$13.6 - [8.3 - (-11.5)] + 15.4$\n$= 13.6 - [8.3 + 11.5] + 15.4$\n$= 13.6 - 19.8 + 15.4$\n$= -6.2 + 15.4$\n$= 9.2$",
    },
)

cb.add(
    K, N, 8, 16, "Integrated Questions", "short_answer",
    "The price of a stock increased by \\$1.15 on Monday, then decreased by \\$0.4, \\$0.85, \\$0.25 and \\$0.35 on Tuesday to Friday respectively. Find the change in the price of the stock in this week.",
    "-\\$0.7 (Decreased by \\$0.7)",
    answer_page=100,
    analysis="Change in the price of the stock in this week\n"
             "$= \\$[(+1.15) + (-0.4) + (-0.85) + (-0.25) + (-0.35)]$\n"
             "$= \\$[1.15 - 0.4 - 0.85 - 0.25 - 0.35]$\n"
             "$= \\$[0.75 - 0.85 - 0.25 - 0.35]$\n"
             "$= \\$[-0.1 - 0.25 - 0.35]$\n"
             "$= \\$[-0.35 - 0.35]$\n"
             "$= -\\$0.7$\n"
             "$\\therefore$ The price of the stock decreased by \\$0.7 in this week.",
)

cb.add(
    K, N, 9, 16, "Exam Practice", "short_answer",
    "Calculate $7 - (-3) + 3$.",
    "$13$",
    answer_page=100,
    analysis="$7 - (-3) + 3$\n$= 7 + 3 + 3$\n$= 10 + 3$\n$= 13$",
)

# ==================== 02.03 2.3 Multiplication and Division (Q1 - Q8) ====================
N = "02.03 2.3 Multiplication and Division"
K = "s2_3"

cb.add(
    K, N, 1, 17, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $(-5) \\times (+18)$\n"
    "(b) $-48 \\div (-16)$\n"
    "(c) $+6.8 \\times (+3.5)$\n"
    "(d) $(+24.5) \\div (-2.8)$",
    "(a) $-90$\n"
    "(b) $3$\n"
    "(c) $23.8$\n"
    "(d) $-8.75$",
    answer_page=101,
    analysis={
        "a": "$(-5) \\times (+18)$\n$= -(5 \\times 18)$\n$= -90$",
        "b": "$-48 \\div (-16)$\n$= +(48 \\div 16)$\n$= 3$",
        "c": "$+6.8 \\times (+3.5)$\n$= +(6.8 \\times 3.5)$\n$= 23.8$",
        "d": "$(+24.5) \\div (-2.8)$\n$= -(24.5 \\div 2.8)$\n$= -8.75$",
    },
)

cb.add(
    K, N, 2, 17, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $+\\frac{3}{5} \\times (-35)$\n"
    "(b) $\\left(-\\frac{4}{7}\\right) \\div (+2)$\n"
    "(c) $(-8) \\times \\left(-\\frac{5}{12}\\right)$\n"
    "(d) $+30 \\div \\left(+\\frac{5}{8}\\right)$",
    "(a) $-21$\n"
    "(b) $-\\frac{2}{7}$\n"
    "(c) $\\frac{10}{3}$\n"
    "(d) $48$",
    answer_page=101,
    analysis={
        "a": "$+\\frac{3}{5} \\times (-35)$\n$= -\\left(\\frac{3}{5} \\times 35\\right)$\n$= -21$",
        "b": "$\\left(-\\frac{4}{7}\\right) \\div (+2)$\n$= -\\left(\\frac{4}{7} \\div 2\\right)$\n$= -\\left(\\frac{4}{7} \\times \\frac{1}{2}\\right)$\n$= -\\frac{2}{7}$",
        "c": "$(-8) \\times \\left(-\\frac{5}{12}\\right)$\n$= +\\left(8 \\times \\frac{5}{12}\\right)$\n$= \\frac{10}{3}$",
        "d": "$+30 \\div \\left(+\\frac{5}{8}\\right)$\n$= +\\left(30 \\div \\frac{5}{8}\\right)$\n$= +\\left(30 \\times \\frac{8}{5}\\right)$\n$= 48$",
    },
)

cb.add(
    K, N, 3, 17, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $(+6)(-4)(-2)$\n"
    "(b) $(-88) \\div (-2) \\div (-11)$",
    "(a) $48$\n"
    "(b) $-4$",
    answer_page=102,
    analysis={
        "a": "$(+6)(-4)(-2)$\n$= +(6 \\times 4 \\times 2)$\n$= +(24 \\times 2)$\n$= 48$",
        "b": "$(-88) \\div (-2) \\div (-11)$\n$= -(88 \\div 2 \\div 11)$\n$= -(44 \\div 11)$\n$= -4$",
    },
)

cb.add(
    K, N, 4, 18, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $-13 + (-120) \\div 4$\n"
    "(b) $(-21) \\times 4 \\div 3 - (-28)$",
    "(a) $-43$\n"
    "(b) $0$",
    answer_page=103,
    analysis={
        "a": "$-13 + (-120) \\div 4$\n$= -13 + [-(120 \\div 4)]$\n$= -13 - 30$\n$= -43$",
        "b": "$(-21) \\times 4 \\div 3 - (-28)$\n$= -(21 \\times 4 \\div 3) - (-28)$\n$= -28 + 28$\n$= 0$",
    },
)

cb.add(
    K, N, 5, 18, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $\\frac{(-20)}{(-3) + (+7)}$\n"
    "(b) $(-3) \\times (+7) - \\frac{(-12)}{(-2)}$",
    "(a) $-5$\n"
    "(b) $-27$",
    answer_page=103,
    analysis={
        "a": "$\\frac{(-20)}{(-3) + (+7)}$\n$= \\frac{-20}{-3 + 7}$\n$= \\frac{-20}{+4}$\n$= -\\left(\\frac{20}{4}\\right)$\n$= -5$",
        "b": "$(-3) \\times (+7) - \\frac{(-12)}{(-2)}$\n$= -(3 \\times 7) - \\left[+\\left(\\frac{12}{2}\\right)\\right]$\n$= -21 - 6$\n$= -27$",
    },
)

cb.add(
    K, N, 6, 18, "Integrated Questions", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $-28.5 \\div \\left(+1\\frac{9}{10}\\right) + 11$\n"
    "(b) $-\\frac{3}{8} - (-4.8) \\times \\frac{5}{36}$\n"
    "(c) $-2 - [10 + (-6.6)] \\times (-7.5)$\n"
    "(d) $3\\frac{5}{6} \\div \\{7 - (-4) \\times [2.3 + (-7.5)]\\}$",
    "(a) $-4$\n"
    "(b) $\\frac{7}{24}$\n"
    "(c) $23.5$\n"
    "(d) $-\\frac{5}{18}$",
    answer_page=104,
    analysis={
        "a": "$-28.5 \\div \\left(+1\\frac{9}{10}\\right) + 11$\n"
             "$= -\\left(28.5 \\div \\frac{19}{10}\\right) + 11$\n"
             "$= -\\left(\\frac{285}{10} \\times \\frac{10}{19}\\right) + 11$\n"
             "$= -15 + 11$\n"
             "$= -4$",
        "b": "$-\\frac{3}{8} - (-4.8) \\times \\frac{5}{36}$\n"
             "$= -\\frac{3}{8} - \\left[-\\left(4.8 \\times \\frac{5}{36}\\right)\\right]$\n"
             "$= -\\frac{3}{8} - \\left[-\\left(\\frac{48}{10} \\times \\frac{5}{36}\\right)\\right]$\n"
             "$= -\\frac{3}{8} + \\frac{2}{3}$\n"
             "$= \\frac{7}{24}$",
        "c": "$-2 - [10 + (-6.6)] \\times (-7.5)$\n"
             "$= -2 - [10 - 6.6] \\times (-7.5)$\n"
             "$= -2 - 3.4 \\times (-7.5)$\n"
             "$= -2 - [-(3.4 \\times 7.5)]$\n"
             "$= -2 + 25.5$\n"
             "$= 23.5$",
        "d": "$3\\frac{5}{6} \\div \\{7 - (-4) \\times [2.3 + (-7.5)]\\}$\n"
             "$= 3\\frac{5}{6} \\div \\{7 - (-4) \\times [2.3 - 7.5]\\}$\n"
             "$= 3\\frac{5}{6} \\div \\{7 - (-4) \\times (-5.2)\\}$\n"
             "$= 3\\frac{5}{6} \\div \\{7 - [+(4 \\times 5.2)]\\}$\n"
             "$= 3\\frac{5}{6} \\div (7 - 20.8)$\n"
             "$= 3\\frac{5}{6} \\div (-13.8)$\n"
             "$= -\\left(\\frac{23}{6} \\div \\frac{138}{10}\\right)$\n"
             "$= -\\left(\\frac{23}{6} \\times \\frac{10}{138}\\right)$\n"
             "$= -\\frac{5}{18}$",
    },
)

cb.add(
    K, N, 7, 18, "Integrated Questions", "short_answer",
    "In a laboratory, a solid is cooled down steadily. The original temperature of the solid is $26^\\circ\\text{C}$. The temperature of the solid decreases by $5^\\circ\\text{C}$ in each minute.\n"
    "(a) Find the temperature of the solid after $7$ minutes.\n"
    "(b) Find the time required for cooling the solid from $26^\\circ\\text{C}$ to $-44^\\circ\\text{C}$.",
    "(a) $-9^\\circ\\text{C}$\n"
    "(b) $14$ minutes",
    answer_page=105,
    analysis={
        "a": "Temperature of the solid after $7$ minutes\n"
             "$= [(+26) + (-5) \\times 7]^\\circ\\text{C}$\n"
             "$= \\{26 + [-(5 \\times 7)]\\}^\\circ\\text{C}$\n"
             "$= (26 - 35)^\\circ\\text{C}$\n"
             "$= -9^\\circ\\text{C}$",
        "b": "Time required for cooling the solid from $26^\\circ\\text{C}$ to $-44^\\circ\\text{C}$\n"
             "$= \\{[26 - (-44)] \\div 5\\}$ minutes\n"
             "$= \\{[26 + 44] \\div 5\\}$ minutes\n"
             "$= (70 \\div 5)$ minutes\n"
             "$= 14$ minutes",
    },
)

cb.add(
    K, N, 8, 18, "Exam Practice", "short_answer",
    "(a) Calculate $-(-2)(-7)$.\n"
    "(b) Calculate $-2 - (-7)$.",
    "(a) $-14$\n"
    "(b) $5$",
    answer_page=106,
    analysis={
        "a": "$-(-2)(-7)$\n$= -(2 \\times 7)$\n$= -14$",
        "b": "$-2 - (-7)$\n$= -2 + 7$\n$= 5$",
    },
)

cb.save("教图 创新数学 1A 作业簿 · Chapter 2", update_manifest=False)
