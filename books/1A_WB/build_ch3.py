import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

from crop_3x_tool import make_verification_sheets, set_source, smart_crop_3x
from weixue_builder import ChapterBuilder

BOOK_ID = "1A_WB"
BOOK_NAME = "教图 创新数学【作业簿 英文版】 1A"
WS_ROOT = os.path.join(REPO_ROOT, "workspaces", BOOK_ID)
PDF_PATH = os.path.join(WS_ROOT, "merged_source.pdf")
PAGES_3X = os.path.join(WS_ROOT, "pages_3x")
FIG_DIR = os.path.join(WS_ROOT, "ch3", "figures")
VERIFY_DIR = os.path.join(WS_ROOT, "verify_sheets")

set_source(PDF_PATH, PAGES_3X)

os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Crop all figures/tables for Chapter 3 at true 3x resolution
# Tuple: (qid, page, [x1, y1, x2, y2], out_name, desc, pad)
CROP_SPECS = [
    ("ch3_s3_3_09", 24, [602, 548, 850, 668], "ch3_3_3_q09.png", "3.3 Q9 polygon with sides b, h, h, k, k, k cm", 20),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=pad, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})
    margins = info.get("ink_margins", (0, 0, 0, 0))
    print(f"[crop] {fname} p.{pg} size={info['crop_size']} margins={margins}")

os.makedirs(VERIFY_DIR, exist_ok=True)
for f in os.listdir(VERIFY_DIR):
    if f.startswith("verify_ch3_") and f.endswith(".png"):
        os.remove(os.path.join(VERIFY_DIR, f))

sheets = make_verification_sheets(crop_results, os.path.join(VERIFY_DIR, "verify_ch3"), per_sheet=8)
print("Generated Ch3 verification sheets:", sheets)

cb = ChapterBuilder(
    ch_num=3,
    ch_title="03 Chapter 3 Algebraic Expressions",
    ws_sub="ch3",
    book_prefix=BOOK_ID,
    book_name=BOOK_NAME,
    source_pdf=PDF_PATH,
)

# ==================== 03.01 3.1 Introduction to Algebra (1 - 8) ====================
N = "03.01 3.1 Introduction to Algebra"
K = "s3_1"

cb.add(
    K, N, 1, 19, "Basic", "short_answer",
    "Represent the following sentences by algebraic expressions.\n"
    "(a) Add $5$ to the product of $k$ and $x$.\n"
    "(b) Divide $80$ by the sum of $N$ and $4$.\n"
    "(c) Subtract $v$ from $u$, then multiply the difference by $3$.",
    "(a) $kx + 5$\n"
    "(b) $\\frac{80}{N + 4}$\n"
    "(c) $3(u - v)$",
    answer_page=107,
    analysis={
        "a": "The required result\n$= k \\times x + 5$\n$= kx + 5$",
        "b": "The required result\n$= 80 \\div (N + 4)$\n$= \\frac{80}{N + 4}$",
        "c": "The required result\n$= (u - v) \\times 3$\n$= 3(u - v)$",
    },
)

cb.add(
    K, N, 2, 19, "Basic", "short_answer",
    "Represent the following sentences by algebraic expressions.\n"
    "(a) Subtract $27$ from $n$ to the power $3$.\n"
    "(b) Multiply the square of $x$ by the quotient when $y$ is divided by $2$.",
    "(a) $n^3 - 27$\n"
    "(b) $\\frac{x^2 y}{2}$",
    answer_page=107,
    analysis={
        "a": "The required result\n$= n^3 - 27$",
        "b": "The required result\n$= x^2 \\times (y \\div 2)$\n$= \\frac{x^2 y}{2}$",
    },
)

cb.add(
    K, N, 3, 19, "Basic", "short_answer",
    "Express the following algebraic expressions in sentences.\n"
    "(a) $\\frac{a + 3}{b}$\n"
    "(b) $m - 8n$",
    "(a) Divide the sum of $a$ and $3$ by $b$.\n"
    "(b) Subtract the product of $8$ and $n$ from $m$.",
    answer_page=108,
    analysis={
        "a": "Divide the sum of $a$ and $3$ by $b$.",
        "b": "Subtract the product of $8$ and $n$ from $m$.",
    },
)

cb.add(
    K, N, 4, 20, "Basic", "short_answer",
    "Use the basic algebraic conventions to rewrite the following expressions.\n"
    "(a) $b \\times 1 + c \\times (-3) \\times a$\n"
    "(b) $(3 \\times h + k) \\div 5$\n"
    "(c) $2 \\times (-u) + u \\times u$\n"
    "(d) $8 \\div [s \\times (-9)] \\times r$",
    "(a) $b - 3ac$\n"
    "(b) $\\frac{3h + k}{5}$\n"
    "(c) $-2u + u^2$\n"
    "(d) $-\\frac{8r}{9s}$",
    answer_page=108,
    analysis={
        "a": "The required result\n$= b \\times 1 + c \\times (-3) \\times a$\n$= b + (-3ac)$\n$= b - 3ac$",
        "b": "The required result\n$= (3 \\times h + k) \\div 5$\n$= (3h + k) \\div 5$\n$= \\frac{3h + k}{5}$",
        "c": "The required result\n$= 2 \\times (-u) + u \\times u$\n$= -2u + u^2$",
        "d": "The required result\n$= 8 \\div [s \\times (-9)] \\times r$\n$= 8 \\div (-9s) \\times r$\n$= -\\frac{8r}{9s}$",
    },
)

cb.add(
    K, N, 5, 20, "Basic", "short_answer",
    "The total price of a dozen pens is $\\$k$.\n"
    "(a) Express the price of a pen in terms of $k$.\n"
    "(b) Express the price of two dozen pens in terms of $k$.",
    "(a) $\\$\\frac{k}{12}$\n"
    "(b) $\\$2k$",
    answer_page=109,
    analysis={
        "a": "Price of a pen\n$= \\$k \\div 12$\n$= \\$\\frac{k}{12}$",
        "b": "Price of two dozen pens\n$= \\$k \\times 2$\n$= \\$2k$",
    },
)

cb.add(
    K, N, 6, 20, "Basic", "short_answer",
    "In a test, the time allowed to complete the whole paper is $t$ minutes. Joyce spends one-third of the time allowed to answer all multiple-choice questions. Express the time that Joyce spends on answering all multiple-choice questions in terms of $t$.",
    "$\\frac{t}{3}$ minutes",
    answer_page=109,
    analysis="Time that Joyce spends on answering all multiple-choice questions\n"
             "$= \\left(t \\times \\frac{1}{3}\\right)$ minutes\n"
             "$= \\frac{t}{3}$ minutes",
)

cb.add(
    K, N, 7, 20, "Basic", "short_answer",
    "The weights of a dining table and a chair are $a\\text{ kg}$ and $b\\text{ kg}$ respectively. Express the total weight of $1$ dining table and $4$ chairs in terms of $a$ and $b$.",
    "$(a + 4b)\\text{ kg}$",
    answer_page=110,
    analysis="Total weight of $1$ dining table and $4$ chairs\n"
             "$= (a \\times 1 + b \\times 4)\\text{ kg}$\n"
             "$= (a + 4b)\\text{ kg}$",
)

cb.add(
    K, N, 8, 20, "Exam Practice", "short_answer",
    "The price of a pack of potato chips is $\\$x$ and the price of a pack of chocolate is $\\$y$. Cherry pays $\\$100$ to buy $2$ packs of potato chips and $3$ packs of chocolate. Express the change in terms of $x$ and $y$.",
    "$\\$(100 - 2x - 3y)$",
    answer_page=110,
    analysis="Change\n"
             "$= \\$(100 - x \\times 2 - y \\times 3)$\n"
             "$= \\$(100 - 2x - 3y)$",
)

# ==================== 03.02 3.2 Simplification of Algebraic Expressions (1 - 9) ====================
N = "03.02 3.2 Simplification of Algebraic Expressions"
K = "s3_2"

cb.add(
    K, N, 1, 21, "Basic", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $-2x + 9x$\n"
    "(b) $5n - 4 - 8n$\n"
    "(c) $6a + 5 - a + 2a$\n"
    "(d) $-4 + 3b - 5b - 1$",
    "(a) $7x$\n"
    "(b) $-3n - 4$\n"
    "(c) $7a + 5$\n"
    "(d) $-2b - 5$",
    answer_page=110,
    analysis={
        "a": "$-2x + 9x$\n$= (-2 + 9)x$\n$= 7x$",
        "b": "$5n - 4 - 8n$\n$= 5n - 8n - 4$\n$= (5 - 8)n - 4$\n$= -3n - 4$",
        "c": "$6a + 5 - a + 2a$\n$= 6a - a + 2a + 5$\n$= (6 - 1 + 2)a + 5$\n$= 7a + 5$",
        "d": "$-4 + 3b - 5b - 1$\n$= 3b - 5b - 4 - 1$\n$= (3 - 5)b - 4 - 1$\n$= -2b - 5$",
    },
)

cb.add(
    K, N, 2, 21, "Basic", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $3k \\times (-2) + 7 \\times k$\n"
    "(b) $12m \\div 3 - 2 \\times 5m$",
    "(a) $k$\n"
    "(b) $-6m$",
    answer_page=111,
    analysis={
        "a": "$3k \\times (-2) + 7 \\times k$\n$= -6k + 7k$\n$= k$",
        "b": "$12m \\div 3 - 2 \\times 5m$\n$= \\frac{12m}{3} - 10m$\n$= 4m - 10m$\n$= -6m$",
    },
)

cb.add(
    K, N, 3, 21, "Basic", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $2(u + 3) - 1$\n"
    "(b) $9s - (4 + 5s)$\n"
    "(c) $-2 + 3(-2t - 7)$\n"
    "(d) $(r - 2) \\times (-4) + 7r$",
    "(a) $2u + 5$\n"
    "(b) $4s - 4$\n"
    "(c) $-6t - 23$\n"
    "(d) $3r + 8$",
    answer_page=112,
    analysis={
        "a": "$2(u + 3) - 1$\n$= 2(u) + 2(3) - 1$\n$= 2u + 6 - 1$\n$= 2u + 5$",
        "b": "$9s - (4 + 5s)$\n$= 9s - 4 - 5s$\n$= 9s - 5s - 4$\n$= 4s - 4$",
        "c": "$-2 + 3(-2t - 7)$\n$= -2 + 3(-2t) - 3(7)$\n$= -2 - 6t - 21$\n$= -6t - 2 - 21$\n$= -6t - 23$",
        "d": "$(r - 2) \\times (-4) + 7r$\n$= -4(r - 2) + 7r$\n$= -4r - (-4)(2) + 7r$\n$= -4r + 8 + 7r$\n$= -4r + 7r + 8$\n$= 3r + 8$",
    },
)

cb.add(
    K, N, 4, 21, "Basic", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $3 - 5(1 - 6c) + c$\n"
    "(b) $7(-2h + 3) - (h + 5)$",
    "(a) $31c - 2$\n"
    "(b) $-15h + 16$",
    answer_page=112,
    analysis={
        "a": "$3 - 5(1 - 6c) + c$\n$= 3 - 5(1) - (-5)(6c) + c$\n$= 3 - 5 + 30c + c$\n$= 30c + c + 3 - 5$\n$= 31c - 2$",
        "b": "$7(-2h + 3) - (h + 5)$\n$= 7(-2h) + 7(3) - h - 5$\n$= -14h + 21 - h - 5$\n$= -14h - h + 21 - 5$\n$= -15h + 16$",
    },
)

cb.add(
    K, N, 5, 22, "Basic", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $\\frac{3y}{5} + \\frac{y}{10}$\n"
    "(b) $\\frac{8s}{21} - \\frac{3s}{14}$\n"
    "(c) $\\frac{2m - 5}{12} + \\frac{m}{4}$\n"
    "(d) $\\frac{5a + 1}{6} - \\frac{5 - 2a}{9}$",
    "(a) $\\frac{7y}{10}$\n"
    "(b) $\\frac{s}{6}$\n"
    "(c) $\\frac{5m - 5}{12}$\n"
    "(d) $\\frac{19a - 7}{18}$",
    answer_page=113,
    analysis={
        "a": "$\\frac{3y}{5} + \\frac{y}{10}$\n$= \\frac{6y}{10} + \\frac{y}{10}$\n$= \\frac{6y + y}{10}$\n$= \\frac{7y}{10}$",
        "b": "$\\frac{8s}{21} - \\frac{3s}{14}$\n$= \\frac{16s}{42} - \\frac{9s}{42}$\n$= \\frac{16s - 9s}{42}$\n$= \\frac{7s}{42}$\n$= \\frac{s}{6}$",
        "c": "$\\frac{2m - 5}{12} + \\frac{m}{4}$\n$= \\frac{2m - 5}{12} + \\frac{3m}{12}$\n$= \\frac{2m - 5 + 3m}{12}$\n$= \\frac{5m - 5}{12}$",
        "d": "$\\frac{5a + 1}{6} - \\frac{5 - 2a}{9}$\n$= \\frac{3(5a + 1)}{18} - \\frac{2(5 - 2a)}{18}$\n$= \\frac{3(5a + 1) - 2(5 - 2a)}{18}$\n$= \\frac{15a + 3 - 10 + 4a}{18}$\n$= \\frac{19a - 7}{18}$",
    },
)

cb.add(
    K, N, 6, 22, "Basic", "short_answer",
    "Jason has $N$ books. The number of books that Sandy has is $3$ times the number of books that Jason has. Express the total number of books that Jason and Sandy have in terms of $N$.",
    "$4N$",
    answer_page=114,
    analysis="Total number of books\n"
             "$= N + N \\times 3$\n"
             "$= N + 3N$\n"
             "$= 4N$",
)

cb.add(
    K, N, 7, 22, "Basic", "short_answer",
    "The volume of a carton of juice is $x\\text{ mL}$. Peter and Susan drink $\\frac{2x}{5}\\text{ mL}$ and $\\frac{x}{4}\\text{ mL}$ of juice respectively. Express the remaining volume of juice in terms of $x$.",
    "$\\frac{7x}{20}\\text{ mL}$",
    answer_page=114,
    analysis="Remaining volume of juice\n"
             "$= \\left(x - \\frac{2x}{5} - \\frac{x}{4}\\right)\\text{ mL}$\n"
             "$= \\left(\\frac{20x}{20} - \\frac{8x}{20} - \\frac{5x}{20}\\right)\\text{ mL}$\n"
             "$= \\frac{7x}{20}\\text{ mL}$",
)

cb.add(
    K, N, 8, 22, "Integrated Questions", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $(-k + 2)(-3) - 4(2k - 1) + 5k$\n"
    "(b) $(7 - 2x) \\div 3 - \\frac{3x - 1}{4}$",
    "(a) $-2$\n"
    "(b) $\\frac{-17x + 31}{12}$",
    answer_page=115,
    analysis={
        "a": "$(-k + 2)(-3) - 4(2k - 1) + 5k$\n$= -3(-k + 2) - 4(2k - 1) + 5k$\n$= -3(-k) + (-3)(2) - 4(2k) - (-4)(1) + 5k$\n$= 3k - 6 - 8k + 4 + 5k$\n$= 3k - 8k + 5k - 6 + 4$\n$= -2$",
        "b": "$(7 - 2x) \\div 3 - \\frac{3x - 1}{4}$\n$= \\frac{7 - 2x}{3} - \\frac{3x - 1}{4}$\n$= \\frac{4(7 - 2x)}{12} - \\frac{3(3x - 1)}{12}$\n$= \\frac{4(7 - 2x) - 3(3x - 1)}{12}$\n$= \\frac{28 - 8x - 9x + 3}{12}$\n$= \\frac{-17x + 31}{12}$",
    },
)

cb.add(
    K, N, 9, 22, "Integrated Questions", "short_answer",
    "Andy has $k$ marbles. The numbers of marbles that Billy has is $2$ less than $5$ times the number of marbles that Andy has. Express the number of marbles that Billy should give Andy such that they have the same number of marbles in terms of $k$.",
    "$2k - 1$",
    answer_page=115,
    analysis="Number of marbles that Billy has\n"
             "$= k \\times 5 - 2$\n"
             "$= 5k - 2$\n"
             "Number of marbles that Billy should give Andy\n"
             "$= (5k - 2 - k) \\div 2$\n"
             "$= \\frac{5k - 2 - k}{2}$\n"
             "$= \\frac{4k - 2}{2}$\n"
             "$= \\frac{4k}{2} - \\frac{2}{2}$\n"
             "$= 2k - 1$",
)

# ==================== 03.03 3.3 Formulas and Method of Substitution (1 - 10) ====================
N = "03.03 3.3 Formulas and Method of Substitution"
K = "s3_3"

cb.add(
    K, N, 1, 23, "Basic", "short_answer",
    "Determine whether each of the following is a formula.\n"
    "(a) $y = a + 3b$\n"
    "(b) $4mn$\n"
    "(c) $x = 1$\n"
    "(d) $V = \\frac{1}{3}Ah$",
    "(a) Yes\n"
    "(b) No\n"
    "(c) No\n"
    "(d) Yes",
    answer_page=116,
    analysis={
        "a": "$y = a + 3b$ is a formula.",
        "b": "$4mn$ is not a formula.",
        "c": "$x = 1$ is not a formula.",
        "d": "$V = \\frac{1}{3}Ah$ is a formula.",
    },
)

cb.add(
    K, N, 2, 23, "Basic", "single_choice",
    "The side length of a regular pentagon is $k\\text{ cm}$. Which of the following is the formula for the perimeter $P\\text{ cm}$ of the regular pentagon? (Circle the answer.)",
    "$P = 5k$",
    options=["$5k$", "$P = 5k$", "$\\frac{k}{5}$", "$P = \\frac{k}{5}$"],
    correct=2,
    answer_page=116,
    analysis="The required formula is $P = 5k$.",
)

cb.add(
    K, N, 3, 23, "Basic", "short_answer",
    "Consider the formula $m = 2p + 1$. Find the value of $m$ in each of the following cases.\n"
    "(a) $p = 3$\n"
    "(b) $p = -0.5$",
    "(a) $7$\n"
    "(b) $0$",
    answer_page=117,
    analysis={
        "a": "$m = 2(3) + 1 = 7$",
        "b": "$m = 2(-0.5) + 1 = 0$",
    },
)

cb.add(
    K, N, 4, 23, "Basic", "short_answer",
    "When $s = 6$, find the value of $R$ in each of the following formulas.\n"
    "(a) $R = 5 - 2s$\n"
    "(b) $R = \\frac{s^2}{4}$",
    "(a) $-7$\n"
    "(b) $9$",
    answer_page=117,
    analysis={
        "a": "$R = 5 - 2(6) = -7$",
        "b": "$R = \\frac{6^2}{4} = \\frac{36}{4} = 9$",
    },
)

cb.add(
    K, N, 5, 23, "Basic", "short_answer",
    "Consider the formula $y = \\frac{2x - 3}{5}$. Find the value of $y$ when $x = 9$.",
    "$3$",
    answer_page=117,
    analysis="$y = \\frac{2(9) - 3}{5}$\n$= \\frac{15}{5}$\n$= 3$",
)

cb.add(
    K, N, 6, 24, "Basic", "short_answer",
    "Consider the formula $A = \\frac{2n^2 - n + 5}{n}$. Find the value of $A$ when $n = -2$.",
    "$-7.5$",
    answer_page=118,
    analysis="$A = \\frac{2(-2)^2 - (-2) + 5}{-2}$\n$= \\frac{2(4) + 2 + 5}{-2}$\n$= \\frac{15}{-2}$\n$= -7.5$",
)

cb.add(
    K, N, 7, 24, "Basic", "short_answer",
    "Consider the formula $s = \\frac{a}{2r}(1 - r^2)$. Find the value of $s$ when $a = 12$ and $r = -3$.",
    "$16$",
    answer_page=118,
    analysis="$s = \\frac{12}{2(-3)}[1 - (-3)^2]$\n$= \\frac{12}{-6}(1 - 9)$\n$= -2(-8)$\n$= 16$",
)

cb.add(
    K, N, 8, 24, "Basic", "short_answer",
    "In a toy factory, the average cost ($\\$C$) of the production of a doll is given by the formula $C = 14.8 + 1.2x + \\frac{2400}{n}$, where $\\$x$ is the hourly salary of workers and $n$ is the number of toys produced in a day. If the hourly salary of workers is $\\$48$ and $800$ dolls are produced in a day, find the average cost of the production of a doll.",
    "$\\$75.4$",
    answer_page=118,
    analysis="When $x = 48$ and $n = 800$,\n"
             "$C = 14.8 + 1.2(48) + \\frac{2400}{800}$\n"
             "$= 14.8 + 57.6 + 3$\n"
             "$= 75.4$\n"
             "$\\therefore$ The average cost of the production of a doll is $\\$75.4$.",
)

cb.add(
    K, N, 9, 24, "Basic", "short_answer",
    "The figure shows a polygon.\n"
    "(a) Write down a formula for the perimeter $P\\text{ cm}$ of the polygon.\n"
    "(b) If $b = 14$, $h = 5$ and $k = 7$, find the perimeter of the polygon.",
    "(a) $P = b + 2h + 3k$\n"
    "(b) $45\\text{ cm}$",
    figure="ch3_3_3_q09.png",
    answer_page=119,
    analysis={
        "a": "The required formula is $P = b + 2h + 3k$.",
        "b": "When $b = 14$, $h = 5$ and $k = 7$,\n"
             "$P = 14 + 2(5) + 3(7)$\n"
             "$= 45$\n"
             "$\\therefore$ The perimeter of the polygon is $45\\text{ cm}$.",
    },
)

cb.add(
    K, N, 10, 24, "Exam Practice", "short_answer",
    "Consider the formula $y = \\frac{h + 3k}{x^2}$. If $h = 7$, $k = 19$ and $x = 4$, find the value of $y$.",
    "$4$",
    answer_page=119,
    analysis="$y = \\frac{7 + 3(19)}{4^2}$\n$= \\frac{64}{16}$\n$= 4$",
)

# ==================== 03.04 3.4 Sequences (1 - 9) ====================
N = "03.04 3.4 Sequences"
K = "s3_4"

cb.add(
    K, N, 1, 25, "Basic", "short_answer",
    "Guess the value of $x$ in each of the following sequences.\n"
    "(a) $25, 27, 29, 31, x, \\dots$\n"
    "(b) $-12, -10, -8, -6, x, \\dots$",
    "(a) $33$\n"
    "(b) $-4$",
    answer_page=120,
    analysis={
        "a": "Each term is larger than the previous term by $2$.\n$\\therefore x = 31 + 2 = 33$",
        "b": "Each term is larger than the previous term by $2$.\n$\\therefore x = -6 + 2 = -4$",
    },
)

cb.add(
    K, N, 2, 25, "Basic", "short_answer",
    "Guess the value of $x$ in each of the following sequences and give an explanation.\n"
    "(a) $3, 6, 12, 24, x, \\dots$\n"
    "(b) $512, 128, 32, 8, x, \\dots$",
    "(a) $48$\n"
    "(b) $2$",
    answer_page=120,
    analysis={
        "a": "Each term is $2$ times the previous term.\n$\\therefore x = 24 \\times 2 = 48$",
        "b": "Each term is $\\frac{1}{4}$ of the previous term.\n$\\therefore x = 8 \\times \\frac{1}{4} = 2$",
    },
)

cb.add(
    K, N, 3, 25, "Basic", "short_answer",
    "Find the 11th term of the sequence of each of the following sequences.\n"
    "(a) Sequence of odd numbers\n"
    "(b) Sequence of square numbers",
    "(a) $21$\n"
    "(b) $121$",
    answer_page=120,
    analysis={
        "a": "The 11th term $= 2(11) - 1 = 21$",
        "b": "The 11th term $= 11^2 = 121$",
    },
)

cb.add(
    K, N, 4, 25, "Basic", "short_answer",
    "Find the 8th term of the sequence of each of the following sequences.\n"
    "(a) Sequence of even numbers\n"
    "(b) Sequence of triangular numbers",
    "(a) $16$\n"
    "(b) $36$",
    answer_page=121,
    analysis={
        "a": "The 8th term $= 2(8) = 16$",
        "b": "The 8th term $= \\frac{8(8 + 1)}{2} = 36$",
    },
)

cb.add(
    K, N, 5, 26, "Basic", "short_answer",
    "In each of the following, $T_n$ is the general term of the sequence. Find the 7th term of each of the following sequences.\n"
    "(a) $T_n = 3n - 1$\n"
    "(b) $T_n = \\frac{5 - 2n}{6}$",
    "(a) $20$\n"
    "(b) $-\\frac{3}{2}$",
    answer_page=121,
    analysis={
        "a": "$T_7 = 3(7) - 1 = 20$",
        "b": "$T_7 = \\frac{5 - 2(7)}{6} = -\\frac{3}{2}$",
    },
)

cb.add(
    K, N, 6, 26, "Basic", "short_answer",
    "In each of the following, $T_n$ is the general term of the sequence. Find the 9th term of each of the following sequences.\n"
    "(a) $T_n = (n - 1)(2n + 7)$\n"
    "(b) $T_n = 5 + \\frac{2n^2}{3}$",
    "(a) $200$\n"
    "(b) $59$",
    answer_page=121,
    analysis={
        "a": "$T_9 = (9 - 1)[2(9) + 7]$\n$= (8)(25)$\n$= 200$",
        "b": "$T_9 = 5 + \\frac{2(9)^2}{3}$\n$= 5 + \\frac{162}{3}$\n$= 59$",
    },
)

cb.add(
    K, N, 7, 26, "Integrated Questions", "short_answer",
    "Suppose that $T_n = \\frac{5}{2}(3 - 4n)$ is the general term of a sequence.\n"
    "(a) Find the 12th term of the sequence.\n"
    "(b) Is $-82.5$ a term of the sequence? Explain your answer.",
    "(a) $-112.5$\n"
    "(b) Yes",
    answer_page=122,
    analysis={
        "a": "$T_{12} = \\frac{5}{2}[3 - 4(12)]$\n$= \\frac{5}{2}(-45)$\n$= -112.5$",
        "b": "Let $T_k = -82.5$, where $k$ is a positive integer.\n"
             "$\\frac{5}{2}(3 - 4k) = -82.5$\n"
             "$3 - 4k = -33$\n"
             "$-4k = -36$\n"
             "$k = 9$\n"
             "$\\therefore -82.5$ is a term of the sequence.",
    },
)

cb.add(
    K, N, 8, 26, "Exam Practice", "short_answer",
    "Consider the sequence of square numbers:\n$1, 4, 9, 16, 25, 36, x, \\dots$\nFind the value of $x$.",
    "$49$",
    answer_page=122,
    analysis="$x$ is the 7th term of the sequence.\n$\\therefore x = 49$",
)

cb.add(
    K, N, 9, 26, "Exam Practice", "short_answer",
    "The $n$th term of a sequence is $\\frac{1}{3n + 2}$. Find the value of the 6th term of the sequence.",
    "$\\frac{1}{20}$",
    answer_page=123,
    analysis="The 6th term of the sequence\n$= \\frac{1}{3(6) + 2}$\n$= \\frac{1}{20}$",
)

cb.save("教图 创新数学 1A 作业簿 · Chapter 3", update_manifest=False)
