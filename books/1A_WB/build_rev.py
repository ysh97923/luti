"""Build Chapter 7 (Revision Test - Multiple-choice Questions) for 1A_WB."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder

BOOK_ID = "1A_WB"
BOOK_NAME = "教图 创新数学【作业簿 英文版】 1A"
PDF_PATH = os.path.join(ROOT, "workspaces", BOOK_ID, "merged_source.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", BOOK_ID, "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", BOOK_ID, "rev", "figures")
VERIFY_PREFIX = os.path.join(ROOT, "workspaces", BOOK_ID, "verify_sheets", "verify_rev")

set_source(PDF_PATH, PAGES_3X)

# All 11 vector figure crops (page_num, bbox_norm [0..1000], erase_rects)
# auto_expand=False keeps clean vector crops strictly inside visually verified boxes.
CROP_SPECS = {
    "rev_q08.png": (52, [170, 576, 612, 660], None),
    "rev_q13.png": (54, [300, 132, 700, 162], None),
    "rev_q19.png": (55, [272, 530, 712, 632], None),
    "rev_q41.png": (60, [435, 586, 568, 704], None),
    "rev_q41_A.png": (60, [174, 775, 280, 833], None),
    "rev_q41_B.png": (60, [471, 765, 557, 831], None),
    "rev_q41_C.png": (60, [174, 843, 280, 898], None),
    "rev_q41_D.png": (60, [471, 846, 578, 898], None),
    "rev_q42.png": (61, [506, 144, 724, 280], None),
    "rev_q43.png": (61, [485, 329, 744, 446], None),
    "rev_q45.png": (61, [485, 707, 736, 862], None),
}


def build_crops():
    os.makedirs(FIG_DIR, exist_ok=True)
    infos = {}
    for fname, (pno, bbox, erase) in CROP_SPECS.items():
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(
            pno,
            bbox,
            out_path,
            pad=20,
            erase_rects=erase,
            auto_expand=False,
        )
        m = info["ink_margins"]
        flag = " [EDGE_CLIP_RISK]" if min(m) < 4 else ""
        print(f"  crop {fname} (p.{pno}): size={info['crop_size']} margins={m}{flag}")
        infos[fname] = info
    return infos


def build():
    crop_infos = build_crops()

    cb = ChapterBuilder(
        ch_num=7,
        ch_title="07 Revision Test (Multiple-choice Questions)",
        ws_sub="rev",
        book_prefix=BOOK_ID,
        book_name=BOOK_NAME,
        source_pdf=PDF_PATH,
    )

    K = "rev_mc"
    N = "07.01 Revision Test (Multiple-choice Questions)"

    # (qnum, page, answer_page, level, stem, answer, options, figure, option_figures, analysis)
    questions = [
        # --- Chapter 1 (Q1-Q10) ---
        (
            1, 51, 175, "Chapter 1",
            "Which of the following statements is INCORRECT?",
            "B",
            [
                "If the sum of all digits of an even number is divisible by 9, then it must be divisible by 6.",
                "If the tens digit of an even number is an odd number, then it must not be divisible by 4.",
                "A number divisible by 9 must be divisible by 3.",
                "An even number divisible by 5 must be divisible by 10.",
            ],
            None, None,
            "Note that $12, 32, 52, 72, 92, \\ldots$ are divisible by $4$.\n"
            "Also, $16, 36, 56, 76, 96, \\ldots$ are divisible by $4$.\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            2, 51, 175, "Chapter 1",
            "How many integers lying between $1050$ and $1350$ are divisible by $8$?",
            "D",
            ["$34$", "$35$", "$36$", "$37$"],
            None, None,
            "Note that $56$ is divisible by $8$.\n"
            "So, the smallest integer divisible by $8$ is $1056$.\n"
            "Also note that $344$ is divisible by $8$.\n"
            "So, the largest integer divisible by $8$ is $1344$.\n"
            "Since $344 \\div 8 = 43$, there are $43$ integers among $1008, 1016, \\ldots, 1344$.\n"
            "Without counting $1008, 1016, \\ldots, 1048$, $43 - 6 = 37$ integers are divisible by $8$.\n"
            "$\\therefore$ The answer is D.",
        ),
        (
            3, 51, 176, "Chapter 1",
            "Which of the following is a prime number?",
            "D",
            ["$93$", "$121$", "$159$", "$167$"],
            None, None,
            "Note that $93$ is divisible by $3$, $121$ is divisible by $11$ and $159$ is divisible by $3$.\n"
            "$\\therefore$ The answer is D.",
        ),
        (
            4, 51, 176, "Chapter 1",
            "The H.C.F. of $48$ and $x$ is $16$. Which of the following CANNOT be the value of $x$?",
            "C",
            ["$32$", "$64$", "$96$", "$128$"],
            None, None,
            "The H.C.F. of $48$ and $96$ is $48$.\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            5, 52, 177, "Chapter 1",
            "How many common multiples of $12$, $15$ and $20$ lie between $500$ and $700$?",
            "B",
            ["$2$", "$3$", "$4$", "$5$"],
            None, None,
            "Note that the L.C.M. of $12$, $15$ and $20$ is $60$.\n"
            "The required common multiples are the multiples of $60$.\n"
            "The common multiples lying between $500$ and $700$ are $540$, $600$ and $660$.\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            6, 52, 177, "Chapter 1",
            "The L.C.M. of $2^3 \\times 3 \\times 5^2$ and $2^2 \\times 3^3 \\times 7$ is",
            "D",
            [
                "$2^2 \\times 3$.",
                "$2^3 \\times 3^3$.",
                "$2^2 \\times 3^3 \\times 5^2 \\times 7$.",
                "$2^3 \\times 3^3 \\times 5^2 \\times 7$.",
            ],
            None, None,
            "The L.C.M. of $2^3 \\times 3 \\times 5^2$ and $2^2 \\times 3^3 \\times 7$ is $2^3 \\times 3^3 \\times 5^2 \\times 7$.\n"
            "$\\therefore$ The answer is D.",
        ),
        (
            7, 52, 178, "Chapter 1",
            "$10 - \\{3 + [63 \\div (0.75 \\times 2.8) + 5] \\div 7\\} =$",
            "A",
            ["$2$.", "$5$.", "$6$.", "$8$."],
            None, None,
            "$10 - \\{3 + [63 \\div (0.75 \\times 2.8) + 5] \\div 7\\}$\n"
            "$= 10 - \\{3 + [63 \\div 2.1 + 5] \\div 7\\}$\n"
            "$= 10 - \\{3 + [30 + 5] \\div 7\\}$\n"
            "$= 10 - \\{3 + 35 \\div 7\\}$\n"
            "$= 10 - \\{3 + 5\\}$\n"
            "$= 10 - 8$\n"
            "$= 2$\n"
            "$\\therefore$ The answer is A.",
        ),
        (
            8, 52, 179, "Chapter 1",
            "In which of the following figures is/are exactly $\\frac{1}{3}$ of the area shaded?",
            "B",
            ["I only", "II only", "I and III only", "II and III only"],
            "rev_q08.png", None,
            "For I, half of the area is shaded.\n"
            "For II, one-third of the area is shaded.\n"
            "For III, three-eighths of the area is shaded.\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            9, 53, 180, "Chapter 1",
            "In a shopping centre, $\\frac{1}{3}$ of the shops are selling cosmetics, $\\frac{2}{5}$ of the shops are boutiques and the rest are restaurants. What fraction of the shops in the shopping centre are restaurants?",
            "B",
            ["$\\frac{1}{4}$", "$\\frac{4}{15}$", "$\\frac{5}{12}$", "$\\frac{4}{5}$"],
            None, None,
            "The fraction of the shops\n"
            "$= 1 - \\frac{1}{3} - \\frac{2}{5}$\n"
            "$= \\frac{15}{15} - \\frac{5}{15} - \\frac{6}{15}$\n"
            "$= \\frac{4}{15}$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            10, 53, 180, "Chapter 1",
            "$16\\text{ L}$ of juice is poured into some bottles with a capacity of $\\frac{3}{4}\\text{ L}$. How many bottles can be fully filled up?",
            "C",
            ["$12$", "$16$", "$21$", "$22$"],
            None, None,
            "The number of bottles\n"
            "$= 16 \\div \\frac{3}{4}$\n"
            "$= 16 \\times \\frac{4}{3}$\n"
            "$= \\frac{64}{3}$\n"
            "$= 21\\frac{1}{3}$\n"
            "$\\therefore$ The number of bottles that can be fully filled up is $21$.\n"
            "$\\therefore$ The answer is C.",
        ),
        # --- Chapter 2 (Q11-Q14) ---
        (
            11, 53, 181, "Chapter 2",
            "How many negative integers lie between $-\\frac{28}{3}$ and $-1.6$?",
            "C",
            ["$6$", "$7$", "$8$", "$9$"],
            None, None,
            "The negative integers lying between $-\\frac{28}{3}$ and $-1.6$ are $-9, -8, -7, -6, -5, -4, -3$ and $-2$.\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            12, 53, 181, "Chapter 2",
            "$P$ and $Q$ are two directed numbers and $P < Q < 0$. Which of the following is a positive number?",
            "C",
            ["$P + 2Q$", "$2P - Q$", "$P^2 - Q$", "$P^2Q$"],
            None, None,
            "Since $P$ and $Q$ are both negative numbers, $P^2$ and $-Q$ are both positive numbers.\n"
            "Therefore, $P^2 - Q$ is a positive number.\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            13, 54, 182, "Chapter 2",
            "Referring to the following number line, $\\frac{a - c}{d - b} =$",
            "A",
            ["$-1.5$.", "$-0.5$.", "$0.5$.", "$1.5$."],
            "rev_q13.png", None,
            "Note that $a = -2$ units, $b = 1$ unit, $c = 4$ units and $d = 5$ units.\n"
            "$\\frac{a - c}{d - b} = \\frac{-2 - 4}{5 - 1} = \\frac{-6}{4} = -1.5$\n"
            "$\\therefore$ The answer is A.",
        ),
        (
            14, 54, 183, "Chapter 2",
            "Let $x = -3$ and $y = 2$. Which of the following gives a value different from the others?",
            "B",
            ["$x^2 - 5y$", "$-xy - 5$", "$5x + 7y$", "$5y^2 + 7x$"],
            None, None,
            "Note that:\n"
            "$x^2 - 5y = (-3)^2 - 5(2) = -1$\n"
            "$-xy - 5 = -(-3)(2) - 5 = 1$\n"
            "$5x + 7y = 5(-3) + 7(2) = -1$\n"
            "$5y^2 + 7x = 5(2)^2 + 7(-3) = -1$\n"
            "$\\therefore$ The answer is B.",
        ),
        # --- Chapter 3 (Q15-Q20) ---
        (
            15, 54, 183, "Chapter 3",
            "$(-m^2) + (-m)^2 =$",
            "A",
            ["$0$.", "$-2m^2$.", "$2m^2$.", "$m^4$."],
            None, None,
            "$(-m^2) + (-m)^2 = -m^2 + m^2 = 0$\n"
            "$\\therefore$ The answer is A.",
        ),
        (
            16, 54, 184, "Chapter 3",
            "Tom's age is $y$. His father's age is $2$ less than $3$ times Tom's age. What is the age of Tom's father?",
            "C",
            ["$3(y + 2)$", "$\\frac{y}{3} + 2$", "$3y - 2$", "$\\frac{y - 2}{3}$"],
            None, None,
            "The age of Tom's father\n"
            "$= 3 \\times y - 2$\n"
            "$= 3y - 2$\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            17, 55, 185, "Chapter 3",
            "$k - 2(2 - k) + \\frac{k - 1}{2} =$",
            "D",
            [
                "$\\frac{-k - 5}{2}$.",
                "$\\frac{4k - 5}{2}$.",
                "$\\frac{5k - 7}{2}$.",
                "$\\frac{7k - 9}{2}$.",
            ],
            None, None,
            "$k - 2(2 - k) + \\frac{k - 1}{2}$\n"
            "$= k - 4 + 2k + \\frac{k - 1}{2}$\n"
            "$= \\frac{2k - 8 + 4k + k - 1}{2}$\n"
            "$= \\frac{7k - 9}{2}$\n"
            "$\\therefore$ The answer is D.",
        ),
        (
            18, 55, 185, "Chapter 3",
            "Consider the formula $E = \\frac{1}{2}mv^2$. If $m = 4$ and $v = 6$, $E =$",
            "B",
            ["$36$.", "$72$.", "$144$.", "$288$."],
            None, None,
            "$E = \\frac{1}{2} \\times 4 \\times 6^2 = 72$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            19, 55, 186, "Chapter 3",
            "In the figure, the 1st pattern consists of $5$ dots. For any positive integer $n$, the $(n + 1)$th pattern is formed by adding $3$ dots to the $n$th pattern. Find the number of dots in the 7th pattern.",
            "C",
            ["$17$", "$20$", "$23$", "$26$"],
            "rev_q19.png", None,
            "Note that the numbers of dots in the 1st, 2nd and 3rd pattern are $5$, $8$ and $11$.\n"
            "The number of dots in the 7th pattern\n"
            "$= 11 + 3 + 3 + 3 + 3$\n"
            "$= 23$\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            20, 55, 187, "Chapter 3",
            "The $n$th term of a sequence is $n^2 - n - 10$. The 9th term of the sequence is",
            "C",
            ["$-1$.", "$17$.", "$62$.", "$80$."],
            None, None,
            "The 9th term\n"
            "$= 9^2 - 9 - 10$\n"
            "$= 62$\n"
            "$\\therefore$ The answer is C.",
        ),
        # --- Chapter 4 (Q21-Q30) ---
        (
            21, 56, 187, "Chapter 4",
            "Which of the following is an equation with the solution $1997$?",
            "C",
            [
                "$1997 + x = 0$",
                "$x - 1997 = 1$",
                "$\\frac{x}{1997} - 1 = 0$",
                "$1997x = -1$",
            ],
            None, None,
            "Consider the equation $\\frac{x}{1997} - 1 = 0$.\n"
            "When $x = 1997$,\n"
            "$\\text{L.H.S.} = \\frac{1997}{1997} - 1 = 0 = \\text{R.H.S.}$\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            22, 56, 188, "Chapter 4",
            "Which of the following statements is correct?",
            "B",
            [
                "The solution of $3(2 + x) = 1$ is $-1$.",
                "The solution of $3x - 2 = 1$ is $1$.",
                "The solution of $5 + 4x = 1$ is $1$.",
                "The solution of $5(x - 4) = 1$ is $-1$.",
            ],
            None, None,
            "Consider the equation $3x - 2 = 1$.\n"
            "When $x = 1$,\n"
            "$\\text{L.H.S.} = 3(1) - 2 = 1 = \\text{R.H.S.}$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            23, 56, 189, "Chapter 4",
            "The equations $4x - 1 = 11$ and $x + k = 7$ have the same solution, where $k$ is a constant. $k =$",
            "B",
            ["$3$.", "$4$.", "$5$.", "$6$."],
            None, None,
            "When solving $4x - 1 = 11$,\n"
            "$4x - 1 = 11$\n"
            "$4x = 12$\n"
            "$x = 3$\n"
            "So, $x = 3$ is the solution of $x + k = 7$.\n"
            "$\\therefore 3 + k = 7$\n"
            "$k = 4$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            24, 56, 189, "Chapter 4",
            "The solution of the equation $3.8 - 3x = -x + \\frac{1}{5} + 2x$ is",
            "C",
            ["$-1.8$.", "$-0.9$.", "$0.9$.", "$1.8$."],
            None, None,
            "$3.8 - 3x = -x + \\frac{1}{5} + 2x$\n"
            "$-3x + x - 2x = \\frac{1}{5} - 3.8$\n"
            "$-4x = -3.6$\n"
            "$x = 0.9$\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            25, 56, 190, "Chapter 4",
            "The solution of the equation $5(x - 1) - 2x = 7$ is",
            "C",
            ["$2$.", "$3$.", "$4$.", "$5$."],
            None, None,
            "$5(x - 1) - 2x = 7$\n"
            "$5x - 5 - 2x = 7$\n"
            "$5x - 2x = 7 + 5$\n"
            "$3x = 12$\n"
            "$x = 4$\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            26, 57, 191, "Chapter 4",
            "The solution of the equation $\\frac{2x}{9} + \\frac{x - 1}{3} = -2$ is",
            "B",
            ["$-4$.", "$-3$.", "$3$.", "$4$."],
            None, None,
            "$\\frac{2x}{9} + \\frac{x - 1}{3} = -2$\n"
            "$\\left(\\frac{2x}{9} + \\frac{x - 1}{3}\\right) \\times 9 = -2 \\times 9$\n"
            "$2x + 3(x - 1) = -18$\n"
            "$2x + 3x - 3 = -18$\n"
            "$2x + 3x = -18 + 3$\n"
            "$5x = -15$\n"
            "$x = -3$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            27, 57, 191, "Chapter 4",
            "Sally solved the equation $2(3 + x) = 7 - (x - 5)$ as follows:\n"
            "1st line: $6 + x = 7 - x + 5$\n"
            "2nd line: $x + x = 7 + 5 - 6$\n"
            "3rd line: $2x = 6$\n"
            "4th line: $x = 6 \\div 2$\n"
            "5th line: $x = 3$\n"
            "Determine on which line Sally first made a mistake.",
            "A",
            ["1st line", "2nd line", "3rd line", "4th line"],
            None, None,
            "The 1st line should be $6 + 2x = 7 - x + 5$.\n"
            "Thus, we have $2x + x = 7 + 5 - 6$.\n"
            "$\\therefore$ Sally first made a mistake on the 1st line.\n"
            "$\\therefore$ The answer is A.",
        ),
        (
            28, 57, 192, "Chapter 4",
            "The price of a story book is $\\$k$. The price of a correction pen is $\\frac{1}{4}$ of the price of the story book. Andy spends $\\$119$ to buy three correction pens and a story book. Which of the following equations can be used to find the value of $k$?",
            "B",
            [
                "$k + 3(4k) = 119$",
                "$k + 3\\left(\\frac{k}{4}\\right) = 119$",
                "$3k + 4k = 119$",
                "$3k + \\frac{k}{4} = 119$",
            ],
            None, None,
            "The price of a correction pen is $\\$\\frac{k}{4}$.\n"
            "$\\therefore$ The equation is $k + 3\\left(\\frac{k}{4}\\right) = 119$.\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            29, 58, 193, "Chapter 4",
            "A concert has two types of student tickets costing $\\$120$ and $\\$80$ each. Karen spends $\\$1240$ to buy $12$ tickets, in which the number for the $\\$120$ tickets is $x$, the remaining are the $\\$80$ tickets. Which of the following equations can be used to find the value of $x$?",
            "D",
            [
                "$80x + 120(x - 12) = 1240$",
                "$120x + 80(x - 12) = 1240$",
                "$80x + 120(12 - x) = 1240$",
                "$120x + 80(12 - x) = 1240$",
            ],
            None, None,
            "Note that the number of $\\$80$ tickets is $(12 - x)$.\n"
            "The total price of $x$ $\\$120$ tickets is $\\$120x$.\n"
            "The total price of $(12 - x)$ $\\$80$ tickets is $\\$80(12 - x)$.\n"
            "$\\therefore$ The equation is $120x + 80(12 - x) = 1240$.\n"
            "$\\therefore$ The answer is D.",
        ),
        (
            30, 58, 194, "Chapter 4",
            "The price of $2$ tables and $7$ chairs is $\\$816$. If the price of $1$ table and the price of $5$ chairs are the same, then the price of a table is",
            "D",
            ["$\\$96$.", "$\\$120$.", "$\\$192$.", "$\\$240$."],
            None, None,
            "Let $\\$x$ be the price of a chair.\n"
            "Then the price of a table is $\\$5x$.\n"
            "$2(5x) + 7x = 816$\n"
            "$17x = 816$\n"
            "$x = 48$\n"
            "$\\therefore$ The price of a table is $\\$(5 \\times 48) = \\$240$.\n"
            "$\\therefore$ The answer is D.",
        ),
        # --- Chapter 5 (Q31-Q39) ---
        (
            31, 58, 194, "Chapter 5",
            "$\\frac{(x^4)^5}{x^2} =$",
            "D",
            ["$x^7$.", "$x^{10}$.", "$x^{14}$.", "$x^{18}$."],
            None, None,
            "$\\frac{(x^4)^5}{x^2} = \\frac{x^{4 \\times 5}}{x^2} = x^{20 - 2} = x^{18}$\n"
            "$\\therefore$ The answer is D.",
        ),
        (
            32, 58, 195, "Chapter 5",
            "$\\frac{10^{436}}{2^{435} \\cdot 5^{437}} =$",
            "B",
            ["$0.1$.", "$0.4$.", "$2$.", "$2.5$."],
            None, None,
            "$\\frac{10^{436}}{2^{435} \\cdot 5^{437}}$\n"
            "$= \\frac{(2 \\cdot 5)^{436}}{2^{435} \\cdot 5^{437}}$\n"
            "$= \\frac{2^{436} \\cdot 5^{436}}{2^{435} \\cdot 5^{437}}$\n"
            "$= \\frac{2^{436 - 435}}{5^{437 - 436}}$\n"
            "$= \\frac{2}{5}$\n"
            "$= 0.4$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            33, 59, 196, "Chapter 5",
            "Which of the following is NOT a polynomial?",
            "B",
            [
                "$5x^4 + \\frac{x^2}{2} - 1$",
                "$5x^4 - 1 + \\frac{2}{x^2}$",
                "$\\frac{2x^4}{5} - \\frac{x^2}{2} + 1$",
                "$-1 - \\frac{x^2}{2} + \\frac{2x^4}{5}$",
            ],
            None, None,
            "$\\because$ A variable appears in the denominator of $\\frac{2}{x^2}$. $\\frac{2}{x^2}$ is not a monomial.\n"
            "$\\therefore 5x^4 - 1 + \\frac{2}{x^2}$ is not a polynomial.\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            34, 59, 196, "Chapter 5",
            "Which of the following polynomials has like terms?",
            "D",
            [
                "$2a^3 + 2a$",
                "$5u - 5v$",
                "$3b^3c + 4bc^3$",
                "$7hk - 8hk$",
            ],
            None, None,
            "$7hk$ and $-8hk$ are like terms.\n"
            "$\\therefore$ The answer is D.",
        ),
        (
            35, 59, 197, "Chapter 5",
            "Find the degree of the polynomial $7x^6 - x^3 + 3x^2 - 2x + 4$.",
            "C",
            ["$4$", "$5$", "$6$", "$7$"],
            None, None,
            "The degrees of $7x^6$, $-x^3$, $3x^2$, $-2x$ and $4$ are $6$, $3$, $2$, $1$ and $0$ respectively.\n"
            "$\\therefore$ The degree of the polynomial is $6$.\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            36, 59, 198, "Chapter 5",
            "$2a^2b(a - 3b^2 + 1) =$",
            "C",
            [
                "$2a^2b - 6a^2b^2 + 1$.",
                "$2a^2b - 6a^2b^2 + a^2b$.",
                "$2a^3b - 6a^2b^3 + 2a^2b$.",
                "$2a^3b - 6a^2b^4 + 2a^2b$.",
            ],
            None, None,
            "$2a^2b(a - 3b^2 + 1)$\n"
            "$= 2a^2b(a) - 2a^2b(3b^2) + 2a^2b(1)$\n"
            "$= 2a^3b - 6a^2b^3 + 2a^2b$\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            37, 59, 198, "Chapter 5",
            "$(5x^2 + y^2)(2y - 3x) =$",
            "D",
            [
                "$-5x^2y - 3xy^2 + 2y^3$.",
                "$2x^3 + 7x^2y - 2xy^2 + 3y^3$.",
                "$-8x^3 + 7x^2y - 4xy^2 + 3y^3$.",
                "$-15x^3 + 10x^2y - 3xy^2 + 2y^3$.",
            ],
            None, None,
            "$(5x^2 + y^2)(2y - 3x)$\n"
            "$= 5x^2(2y - 3x) + y^2(2y - 3x)$\n"
            "$= 5x^2(2y) - 5x^2(3x) + y^2(2y) - y^2(3x)$\n"
            "$= 10x^2y - 15x^3 + 2y^3 - 3xy^2$\n"
            "$= -15x^3 + 10x^2y - 3xy^2 + 2y^3$\n"
            "$\\therefore$ The answer is D.",
        ),
        (
            38, 60, 199, "Chapter 5",
            "$(1 - 4x + x^2) - 3(2x^2 - x - 1) =$",
            "B",
            [
                "$-2 - 7x - 5x^2$.",
                "$4 - x - 5x^2$.",
                "$-2 - 7x - 7x^2$.",
                "$4 - x - 7x^2$.",
            ],
            None, None,
            "$(1 - 4x + x^2) - 3(2x^2 - x - 1)$\n"
            "$= 1 - 4x + x^2 - 6x^2 + 3x + 3$\n"
            "$= 4 - x - 5x^2$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            39, 60, 199, "Chapter 5",
            "$(2h - k)(h^2 - 2hk - k^2) =$",
            "B",
            [
                "$2h^3 - k^3$.",
                "$2h^3 - 5h^2k + k^3$.",
                "$2h^3 - 3h^2k - 4hk^2 - k^3$.",
                "$2h^3 - 5h^2k - 4hk^2 + k^3$.",
            ],
            None, None,
            "$(2h - k)(h^2 - 2hk - k^2)$\n"
            "$= 2h(h^2 - 2hk - k^2) - k(h^2 - 2hk - k^2)$\n"
            "$= 2h^3 - 4h^2k - 2hk^2 - h^2k + 2hk^2 + k^3$\n"
            "$= 2h^3 - 5h^2k + k^3$\n"
            "$\\therefore$ The answer is B.",
        ),
        # --- Chapter 6 (Q40-Q45) ---
        (
            40, 60, 200, "Chapter 6",
            "Which of the following solids is NOT a polyhedron?",
            "B",
            ["Cuboid", "Sphere", "Right prism", "Right pyramid"],
            None, None,
            "A sphere is not a polyhedron.\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            41, 60, 201, "Chapter 6",
            "A right pyramid is placed invertedly as shown. Its base $ABCDE$ is a regular pentagon.\n"
            "A student sketches a cross-section which is parallel to the base. Which of the following could express the plane diagram of the cross-section?",
            "B",
            ["", "", "", ""],
            "rev_q41.png",
            ["rev_q41_A.png", "rev_q41_B.png", "rev_q41_C.png", "rev_q41_D.png"],
            "Since the base of the pyramid is a regular pentagon, the required cross-section is also a pentagon.\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            42, 61, 201, "Chapter 6",
            "In the figure, the solid is made by cutting away a triangular prism from a cuboid. The volume of the solid is",
            "B",
            [
                "$2960\\text{ cm}^3$.",
                "$3680\\text{ cm}^3$.",
                "$3760\\text{ cm}^3$.",
                "$4040\\text{ cm}^3$.",
            ],
            "rev_q42.png", None,
            "The volume\n"
            "$= \\left[22 \\times 20 - \\frac{(22 - 10)(20 - 8)}{2}\\right] \\times 10\\text{ cm}^3$\n"
            "$= 368 \\times 10\\text{ cm}^3$\n"
            "$= 3680\\text{ cm}^3$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            43, 61, 202, "Chapter 6",
            "The figure shows a right prism with trapezium bases. The total surface area of the prism is",
            "B",
            [
                "$1760\\text{ cm}^2$.",
                "$1970\\text{ cm}^2$.",
                "$2390\\text{ cm}^2$.",
                "$5250\\text{ cm}^2$.",
            ],
            "rev_q43.png", None,
            "The total surface area\n"
            "$= \\left[2 \\times \\frac{(13 + 22) \\times 12}{2} + (13 + 12 + 22 + 15) \\times 25\\right]\\text{ cm}^2$\n"
            "$= (2 \\times 210 + 1550)\\text{ cm}^2$\n"
            "$= 1970\\text{ cm}^2$\n"
            "$\\therefore$ The answer is B.",
        ),
        (
            44, 61, 203, "Chapter 6",
            "The length and the width of a cuboid are $8\\text{ cm}$ and $6\\text{ cm}$ respectively. If the total surface area of the cuboid is $432\\text{ cm}^2$, the volume of the cuboid is",
            "C",
            [
                "$288\\text{ cm}^3$.",
                "$348\\text{ cm}^3$.",
                "$576\\text{ cm}^3$.",
                "$648\\text{ cm}^3$.",
            ],
            None, None,
            "The base area $= (8 \\times 6)\\text{ cm}^2 = 48\\text{ cm}^2$.\n"
            "Let $h\\text{ cm}$ be the height of the cuboid.\n"
            "$2 \\times 48 + (8 + 6 + 8 + 6)h = 432$\n"
            "$96 + 28h = 432$\n"
            "$28h = 336$\n"
            "$h = 12$\n"
            "The volume of the cuboid $= (8 \\times 6 \\times 12)\\text{ cm}^3 = 576\\text{ cm}^3$.\n"
            "$\\therefore$ The answer is C.",
        ),
        (
            45, 61, 204, "Chapter 6",
            "In the figure, the base of a rectangular tank is $20\\text{ cm}$ long and $15\\text{ cm}$ wide. The tank contains some water. When $40$ identical triangular prisms are totally immersed in the water, the water level rises to the top of the tank. Find the volume of water in the tank.",
            "D",
            [
                "$600\\text{ cm}^3$",
                "$1350\\text{ cm}^3$",
                "$1725\\text{ cm}^3$",
                "$2100\\text{ cm}^3$",
            ],
            "rev_q45.png", None,
            "The capacity of the tank\n"
            "$= (20 \\times 15 \\times 12)\\text{ cm}^3$\n"
            "$= 3600\\text{ cm}^3$\n"
            "The volume of water\n"
            "$= \\left[3600 - 40 \\times \\left(\\frac{3 \\times 5}{2} \\times 5\\right)\\right]\\text{ cm}^3$\n"
            "$= (3600 - 1500)\\text{ cm}^3$\n"
            "$= 2100\\text{ cm}^3$\n"
            "$\\therefore$ The answer is D.",
        ),
    ]

    verify_specs = []
    for qnum, page, ans_page, level, stem, ans, opts, fig, opt_figs, ana in questions:
        corr_idx = ord(ans) - ord("A") + 1
        cb.add(
            K, N, qnum, page, level, "single_choice", stem, ans,
            options=opts,
            correct=corr_idx,
            figure=fig,
            option_figures=opt_figs,
            answer_page=ans_page,
            analysis=ana,
        )
        if fig and fig in crop_infos:
            verify_specs.append({"id": f"rev_q{qnum:02d}", "stem": stem, "info": crop_infos[fig]})
        if opt_figs:
            for lbl, ofig in zip(["A", "B", "C", "D"], opt_figs):
                if ofig and ofig in crop_infos:
                    verify_specs.append({"id": f"rev_q{qnum:02d}_{lbl}", "stem": f"Option {lbl}: {stem}", "info": crop_infos[ofig]})

    cb.save("Revision Test (Multiple-choice Questions)", update_manifest=False)

    if verify_specs:
        sheets = make_verification_sheets(verify_specs, VERIFY_PREFIX)
        print(f"Verification sheets: {sheets}")


if __name__ == "__main__":
    build()
