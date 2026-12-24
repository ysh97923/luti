import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder

PDF_PATH = os.path.join(ROOT, "workspaces", "1A_WB", "merged_source.pdf")

cb = ChapterBuilder(
    ch_num=5,
    ch_title="05 Chapter 5 Polynomials",
    ws_sub="ch5",
    book_prefix="1A_WB",
    book_name="教图 创新数学【作业簿 英文版】 1A",
    source_pdf=PDF_PATH,
)

# ==================== 05.01 5.1 Simplification of Expressions in Index Notation (1 - 7) ====================
N = "05.01 5.1 Simplification of Expressions in Index Notation"
K = "s5_1"

cb.add(
    K, N, 1, 35, "Basic", "short_answer",
    "Without using a calculator, find the value of each of the following expressions.\n"
    "(a) $3^4$\n"
    r"(b) $\left(-\frac{1}{2}\right)^3$",
    "(a) $81$\n"
    r"(b) $-\frac{1}{8}$",
    answer_page=141,
    analysis={
        "a": "$3^4$\n$= 3 \\times 3 \\times 3 \\times 3$\n$= 81$",
        "b": r"$\left(-\frac{1}{2}\right)^3$" + "\n" + r"$= -\frac{1}{2} \times \left(-\frac{1}{2}\right) \times \left(-\frac{1}{2}\right)$" + "\n" + r"$= -\frac{1}{8}$",
    },
)

cb.add(
    K, N, 2, 35, "Basic", "short_answer",
    "Use index notation to represent each of the following expressions.\n"
    r"(a) $3 \times 3 \times c \times c \times c \times c \times 3$" + "\n"
    r"(b) $a \times b \times a \times a \times a \times b \times a$",
    "(a) $3^3 c^4$\n"
    "(b) $a^5 b^2$",
    answer_page=141,
    analysis={
        "a": r"$3 \times 3 \times c \times c \times c \times c \times 3$" + "\n" + r"$= (3 \times 3 \times 3)(c \times c \times c \times c)$" + "\n" + "$= 3^3 c^4$",
        "b": r"$a \times b \times a \times a \times a \times b \times a$" + "\n" + r"$= (a \times a \times a \times a \times a)(b \times b)$" + "\n" + "$= a^5 b^2$",
    },
)

cb.add(
    K, N, 3, 35, "Basic", "short_answer",
    "Simplify each of the following expressions and represent the answer in index notation.\n"
    r"(a) $5^7 \times 5^2$ (base: $5$)" + "\n"
    r"(b) $-11^3 \div 11^8$ (base: $11$)" + "\n"
    "(c) $(3^5)^3$ (base: $3$)\n"
    r"(d) $(2^4)^2 \div 2^5$ (base: $2$)",
    "(a) $5^9$\n"
    r"(b) $-\frac{1}{11^5}$" + "\n"
    "(c) $3^{15}$\n"
    "(d) $2^3$",
    answer_page=142,
    analysis={
        "a": r"$5^7 \times 5^2$" + "\n$= 5^{7 + 2}$\n$= 5^9$",
        "b": r"$-11^3 \div 11^8$" + "\n" + r"$= -\frac{1}{11^{8 - 3}}$" + "\n" + r"$= -\frac{1}{11^5}$",
        "c": "$(3^5)^3$\n" + r"$= 3^{5 \times 3}$" + "\n$= 3^{15}$",
        "d": r"$(2^4)^2 \div 2^5$" + "\n" + r"$= 2^{4 \times 2} \div 2^5$" + "\n" + r"$= 2^8 \div 2^5$" + "\n$= 2^{8 - 5}$\n$= 2^3$",
    },
)

cb.add(
    K, N, 4, 36, "Basic", "short_answer",
    "Simplify each of the following expressions.\n"
    r"(a) $x^5 \div \left(\frac{x}{5}\right)^2$" + "\n"
    r"(b) $(2s)^3 \times s^5 \div 4s^2$" + "\n"
    "(c) $(2h^3 k^2)^4$\n"
    r"(d) $\left(-\frac{3m^4}{n}\right)^2$",
    "(a) $25x^3$\n"
    "(b) $2s^6$\n"
    "(c) $16h^{12}k^8$\n"
    r"(d) $\frac{9m^8}{n^2}$",
    answer_page=143,
    analysis={
        "a": r"$x^5 \div \left(\frac{x}{5}\right)^2$" + "\n" + r"$= x^5 \div \frac{x^2}{5^2}$" + "\n" + r"$= x^5 \times \frac{25}{x^2}$" + "\n$= 25x^{5 - 2}$\n$= 25x^3$",
        "b": r"$(2s)^3 \times s^5 \div 4s^2$" + "\n" + r"$= 2^3 s^3 \times s^5 \div 4s^2$" + "\n" + r"$= (8 \div 4)s^{3 + 5 - 2}$" + "\n$= 2s^6$",
        "c": "$(2h^3 k^2)^4$\n$= 2^4 (h^3)^4 (k^2)^4$\n" + r"$= 16h^{3 \times 4} k^{2 \times 4}$" + "\n$= 16h^{12}k^8$",
        "d": r"$\left(-\frac{3m^4}{n}\right)^2$" + "\n" + r"$= \frac{3^2 (m^4)^2}{n^2}$" + "\n" + r"$= \frac{9m^{4 \times 2}}{n^2}$" + "\n" + r"$= \frac{9m^8}{n^2}$",
    },
)

cb.add(
    K, N, 5, 36, "Integrated", "short_answer",
    "Simplify each of the following expressions.\n"
    r"(a) $x^4 y^2 \div (-xy)^3$" + "\n"
    r"(b) $\left(\frac{u^2}{v^5}\right)^3 \times uv^4$" + "\n"
    r"(c) $\frac{b^{23}}{(a^4 b^5)^6}$" + "\n"
    r"(d) $p^2 \left(\frac{q^5 r}{p^4}\right)^3$",
    r"(a) $-\frac{x}{y}$" + "\n"
    r"(b) $\frac{u^7}{v^{11}}$" + "\n"
    r"(c) $\frac{1}{a^{24}b^7}$" + "\n"
    r"(d) $\frac{q^{15}r^3}{p^{10}}$",
    answer_page=144,
    analysis={
        "a": r"$x^4 y^2 \div (-xy)^3$" + "\n" + r"$= \frac{x^4 y^2}{-x^3 y^3}$" + "\n" + r"$= -\frac{x^{4 - 3}}{y^{3 - 2}}$" + "\n" + r"$= -\frac{x}{y}$",
        "b": r"$\left(\frac{u^2}{v^5}\right)^3 \times uv^4$" + "\n" + r"$= \frac{(u^2)^3}{(v^5)^3} \times uv^4$" + "\n" + r"$= \frac{u^{2 \times 3}}{v^{5 \times 3}} \times uv^4$" + "\n" + r"$= \frac{u^{6 + 1}}{v^{15 - 4}}$" + "\n" + r"$= \frac{u^7}{v^{11}}$",
        "c": r"$\frac{b^{23}}{(a^4 b^5)^6}$" + "\n" + r"$= \frac{b^{23}}{(a^4)^6 (b^5)^6}$" + "\n" + r"$= \frac{b^{23}}{a^{4 \times 6} b^{5 \times 6}}$" + "\n" + r"$= \frac{1}{a^{24} b^{30 - 23}}$" + "\n" + r"$= \frac{1}{a^{24} b^7}$",
        "d": r"$p^2 \left(\frac{q^5 r}{p^4}\right)^3$" + "\n" + r"$= p^2 \times \frac{(q^5)^3 r^3}{(p^4)^3}$" + "\n" + r"$= p^2 \times \frac{q^{5 \times 3} r^3}{p^{4 \times 3}}$" + "\n" + r"$= \frac{q^{15} r^3}{p^{12 - 2}}$" + "\n" + r"$= \frac{q^{15} r^3}{p^{10}}$",
    },
)

cb.add(
    K, N, 6, 36, "Exam Practice", "short_answer",
    r"Simplify $m^8 \left(\frac{2}{m}\right)^3$ and express the answer with positive index. (Refer to TSA 2016 9ME3 Q40)",
    "$8m^5$",
    answer_page=145,
    analysis=(
        r"$m^8 \left(\frac{2}{m}\right)^3$" + "\n"
        + r"$= m^8 \times \frac{2^3}{m^3}$" + "\n"
        + "$= 8m^{8 - 3}$\n"
        + "$= 8m^5$"
    ),
)

cb.add(
    K, N, 7, 36, "Exam Practice", "short_answer",
    r"Simplify $\frac{x^{11}y^{18}}{(xy^6)^4}$ and express your answer with positive indices. (Refer to HKDSE 2013 Paper 1 Q1)",
    r"$\frac{x^7}{y^6}$",
    answer_page=145,
    analysis=(
        r"$\frac{x^{11}y^{18}}{(xy^6)^4}$" + "\n"
        + r"$= \frac{x^{11}y^{18}}{x^4 (y^6)^4}$" + "\n"
        + r"$= \frac{x^{11}y^{18}}{x^4 y^{6 \times 4}}$" + "\n"
        + r"$= \frac{x^{11 - 4}}{y^{24 - 18}}$" + "\n"
        + r"$= \frac{x^7}{y^6}$"
    ),
)

# ==================== 05.02 5.2 Concept of Polynomials (1 - 9) ====================
N = "05.02 5.2 Concept of Polynomials"
K = "s5_2"

cb.add(
    K, N, 1, 37, "Basic", "short_answer",
    "Determine whether each of the following expressions is a monomial or not.\n"
    "(a) $-2ax$\n"
    r"(b) $\frac{5h}{k}$",
    "(a) Yes\n(b) No",
    answer_page=146,
    analysis={
        "a": "$-2ax$ is a monomial.",
        "b": r"$\frac{5h}{k}$ is not a monomial.",
    },
)

cb.add(
    K, N, 2, 37, "Basic", "short_answer",
    "Determine whether each of the following expressions is a polynomial or not.\n"
    r"(a) $1 - 2m + \frac{3}{m}$" + "\n"
    "(b) $3a^3 + 5a - 1$",
    "(a) No\n(b) Yes",
    answer_page=146,
    analysis={
        "a": r"$1 - 2m + \frac{3}{m}$ is not a polynomial.",
        "b": "$3a^3 + 5a - 1$ is a polynomial.",
    },
)

cb.add(
    K, N, 3, 37, "Basic", "short_answer",
    "Consider the polynomial $5 - 2b^4 + b^3$.\n"
    "(a) Write down the number of terms of the polynomial.\n"
    "(b) Write down the degree of the polynomial.\n"
    "(c) Write down the coefficient of the $b^4$ term of the polynomial.\n"
    "(d) Write down the constant term of the polynomial.",
    "(a) $3$\n(b) $4$\n(c) $-2$\n(d) $5$",
    answer_page=147,
    analysis={
        "a": "$3$",
        "b": "$4$",
        "c": "$-2$",
        "d": "$5$",
    },
)

cb.add(
    K, N, 4, 37, "Basic", "short_answer",
    "Consider the polynomial $2xy^n - y^2 - 7x + 3$, where $n$ is a positive integer.\n"
    "(a) Write down the coefficient of the $y^2$ term of the polynomial.\n"
    "(b) If the degree of the polynomial is $5$, write down the value of $n$.",
    "(a) $-1$\n(b) $4$",
    answer_page=147,
    analysis={
        "a": "$-1$",
        "b": "Consider the monomial $2xy^n$.\nWe have $1 + n = 5$.\nSo, we have $n = 4$.",
    },
)

cb.add(
    K, N, 5, 38, "Basic", "short_answer",
    "Arrange the terms of the polynomial $5m^2 + 2m^3 - 4$ in descending powers of $m$.",
    "$2m^3 + 5m^2 - 4$",
    answer_page=147,
    analysis="$2m^3 + 5m^2 - 4$",
)

cb.add(
    K, N, 6, 38, "Basic", "short_answer",
    "Arrange the terms of the polynomial $3xy^2 - 2x^2 y + 6y^3 - x^3$ in\n"
    "(a) ascending powers of $x$,\n"
    "(b) ascending powers of $y$.",
    "(a) $6y^3 + 3xy^2 - 2x^2 y - x^3$\n"
    "(b) $-x^3 - 2x^2 y + 3xy^2 + 6y^3$",
    answer_page=147,
    analysis={
        "a": "$6y^3 + 3xy^2 - 2x^2 y - x^3$",
        "b": "$-x^3 - 2x^2 y + 3xy^2 + 6y^3$",
    },
)

cb.add(
    K, N, 7, 38, "Basic", "short_answer",
    "Find the value of the polynomial $-5 - 2a + a^4$ when\n"
    "(a) $a = -2$,\n"
    "(b) $a = 2$.",
    "(a) $15$\n(b) $7$",
    answer_page=148,
    analysis={
        "a": "The value of the polynomial\n$= -5 - 2(-2) + (-2)^4$\n$= -5 + 4 + 16$\n$= 15$",
        "b": "The value of the polynomial\n$= -5 - 2(2) + (2)^4$\n$= -5 - 4 + 16$\n$= 7$",
    },
)

cb.add(
    K, N, 8, 38, "Basic", "short_answer",
    "Find the value of the polynomial $h^3 + 2hk^2 - 5k^3$ when $h = 3$ and $k = -1$.",
    "$38$",
    answer_page=148,
    analysis=(
        "The value of the polynomial\n"
        "$= (3)^3 + 2(3)(-1)^2 - 5(-1)^3$\n"
        "$= 27 + 6 + 5$\n"
        "$= 38$"
    ),
)

cb.add(
    K, N, 9, 38, "Integrated", "short_answer",
    r"Consider the polynomial $v^2 - \frac{u}{2} - 4u^3 v + 12v^3$." + "\n"
    "(a) Write down the constant term of the polynomial.\n"
    "(b) Write down the degree of the polynomial.\n"
    "(c) Find the coefficient of the term with the highest degree of the polynomial.\n"
    "(d) Arrange the terms of the polynomial in descending powers of $v$.\n"
    r"(e) Find the value of the polynomial when $u = -3$ and $v = \frac{1}{2}$.",
    "(a) $0$\n"
    "(b) $4$\n"
    "(c) $-4$\n"
    r"(d) $12v^3 + v^2 - 4u^3 v - \frac{u}{2}$" + "\n"
    r"(e) $\frac{229}{4}$",
    answer_page=149,
    analysis={
        "a": "$0$",
        "b": "$4$",
        "c": "Note that the degree of the term $-4u^3 v$ is the highest.\nThe coefficient of the term is $-4$.",
        "d": r"$12v^3 + v^2 - 4u^3 v - \frac{u}{2}$",
        "e": (
            "The value of the polynomial\n"
            + r"$= \left(\frac{1}{2}\right)^2 - \frac{-3}{2} - 4(-3)^3\left(\frac{1}{2}\right) + 12\left(\frac{1}{2}\right)^3$" + "\n"
            + r"$= \frac{1}{4} + \frac{3}{2} + 54 + \frac{3}{2}$" + "\n"
            + r"$= \frac{229}{4}$"
        ),
    },
)

# ==================== 05.03 5.3 Addition and Subtraction (1 - 9) ====================
N = "05.03 5.3 Addition and Subtraction"
K = "s5_3"

cb.add(
    K, N, 1, 39, "Basic", "short_answer",
    "Simplify each of the following polynomials.\n"
    "(a) $-6u^2 - 3u + 2u^2 - u^2$\n"
    "(b) $ab^2 + 4b - 6ab^2$",
    "(a) $-5u^2 - 3u$\n"
    "(b) $-5ab^2 + 4b$",
    answer_page=149,
    analysis={
        "a": "$-6u^2 - 3u + 2u^2 - u^2$\n$= -6u^2 + 2u^2 - u^2 - 3u$\n$= -5u^2 - 3u$",
        "b": "$ab^2 + 4b - 6ab^2$\n$= ab^2 - 6ab^2 + 4b$\n$= -5ab^2 + 4b$",
    },
)

cb.add(
    K, N, 2, 39, "Basic", "short_answer",
    "Simplify each of the following polynomials.\n"
    "(a) $5a - 3b - 8b - a$\n"
    "(b) $3hk + 7k^2 - 8hk + 2h^2 + 4k^2$",
    "(a) $4a - 11b$\n"
    "(b) $2h^2 - 5hk + 11k^2$",
    answer_page=150,
    analysis={
        "a": "$5a - 3b - 8b - a$\n$= 5a - a - 3b - 8b$\n$= 4a - 11b$",
        "b": "$3hk + 7k^2 - 8hk + 2h^2 + 4k^2$\n$= 2h^2 + 3hk - 8hk + 7k^2 + 4k^2$\n$= 2h^2 - 5hk + 11k^2$",
    },
)

cb.add(
    K, N, 3, 39, "Basic", "short_answer",
    "Complete each of the following operations.\n"
    r"(a) $\begin{array}{rrrr} & 6x^2 & -x & +3 \\ +) & x^2 & & -5 \\ \hline \end{array}$" + "\n"
    r"(b) $\begin{array}{rrrrr} & 5u^3 & -3u^2 v & & +2v^3 \\ -) & -u^3 & +2u^2 v & -4uv^2 & \\ \hline \end{array}$",
    "(a) $7x^2 - x - 2$\n"
    "(b) $6u^3 - 5u^2 v + 4uv^2 + 2v^3$",
    answer_page=150,
    analysis={
        "a": r"$\begin{array}{rrrr} & 6x^2 & -x & +3 \\ +) & x^2 & & -5 \\ \hline & 7x^2 & -x & -2 \end{array}$",
        "b": r"$\begin{array}{rrrrr} & 5u^3 & -3u^2 v & & +2v^3 \\ -) & -u^3 & +2u^2 v & -4uv^2 & \\ \hline & 6u^3 & -5u^2 v & +4uv^2 & +2v^3 \end{array}$",
    },
)

cb.add(
    K, N, 4, 39, "Basic", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $(4a - 7b) + (2a + 3b - 5)$\n"
    "(b) $(2 - 5m + 3m^2) - (3 - m + 2m^2)$\n"
    "(c) $(3xy - 4x) - (-2y + 5x - xy)$\n"
    "(d) $(2r^2 - 7rs - 6s^2) + (-r^2 + 3rs + 6s^2)$",
    "(a) $6a - 4b - 5$\n"
    "(b) $-1 - 4m + m^2$\n"
    "(c) $4xy - 9x + 2y$\n"
    "(d) $r^2 - 4rs$",
    answer_page=151,
    analysis={
        "a": "$(4a - 7b) + (2a + 3b - 5)$\n$= 4a - 7b + 2a + 3b - 5$\n$= 4a + 2a - 7b + 3b - 5$\n$= 6a - 4b - 5$",
        "b": "$(2 - 5m + 3m^2) - (3 - m + 2m^2)$\n$= 2 - 5m + 3m^2 - 3 + m - 2m^2$\n$= 2 - 3 - 5m + m + 3m^2 - 2m^2$\n$= -1 - 4m + m^2$",
        "c": "$(3xy - 4x) - (-2y + 5x - xy)$\n$= 3xy - 4x + 2y - 5x + xy$\n$= 3xy + xy - 4x - 5x + 2y$\n$= 4xy - 9x + 2y$",
        "d": "$(2r^2 - 7rs - 6s^2) + (-r^2 + 3rs + 6s^2)$\n$= 2r^2 - 7rs - 6s^2 - r^2 + 3rs + 6s^2$\n$= 2r^2 - r^2 - 7rs + 3rs - 6s^2 + 6s^2$\n$= r^2 - 4rs$",
    },
)

cb.add(
    K, N, 5, 40, "Basic", "short_answer",
    "Mr. Ho has $(5a + 1)$ blue balls and $(3b - 2)$ green balls. Miss Lam has $(2a + b)$ balls in total. It is given that Mr. Ho has more balls than Miss Lam. Express the difference between the number of balls that Mr. Ho has and the number of balls that Miss Lam has in terms of $a$ and $b$.",
    "$3a + 2b - 1$",
    answer_page=151,
    analysis=(
        "The difference\n"
        "$= (5a + 1) + (3b - 2) - (2a + b)$\n"
        "$= 5a + 1 + 3b - 2 - 2a - b$\n"
        "$= 5a - 2a + 3b - b + 1 - 2$\n"
        "$= 3a + 2b - 1$"
    ),
)

cb.add(
    K, N, 6, 40, "Integrated", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $k^2 - 2k - (2k^2 + 3k - 5) + 3$\n"
    "(b) $-(xy + 5y^2 - x^2) + (x^2 + 5xy - y^2)$\n"
    "(c) $3a^3 - 5ab^2 - (2ab^2 + b^3) + (a^3 - a^2 b)$\n"
    "(d) $(3x^4 - x^2 + 6x) + (-2x^3 - 3x^2 + 1) - (x^4 - x^3 + 5)$",
    "(a) $-k^2 - 5k + 8$\n"
    "(b) $2x^2 + 4xy - 6y^2$\n"
    "(c) $4a^3 - a^2 b - 7ab^2 - b^3$\n"
    "(d) $2x^4 - x^3 - 4x^2 + 6x - 4$",
    answer_page=152,
    analysis={
        "a": "$k^2 - 2k - (2k^2 + 3k - 5) + 3$\n$= k^2 - 2k - 2k^2 - 3k + 5 + 3$\n$= k^2 - 2k^2 - 2k - 3k + 5 + 3$\n$= -k^2 - 5k + 8$",
        "b": "$-(xy + 5y^2 - x^2) + (x^2 + 5xy - y^2)$\n$= -xy - 5y^2 + x^2 + x^2 + 5xy - y^2$\n$= x^2 + x^2 - xy + 5xy - 5y^2 - y^2$\n$= 2x^2 + 4xy - 6y^2$",
        "c": "$3a^3 - 5ab^2 - (2ab^2 + b^3) + (a^3 - a^2 b)$\n$= 3a^3 - 5ab^2 - 2ab^2 - b^3 + a^3 - a^2 b$\n$= 3a^3 + a^3 - a^2 b - 5ab^2 - 2ab^2 - b^3$\n$= 4a^3 - a^2 b - 7ab^2 - b^3$",
        "d": "$(3x^4 - x^2 + 6x) + (-2x^3 - 3x^2 + 1) - (x^4 - x^3 + 5)$\n$= 3x^4 - x^2 + 6x - 2x^3 - 3x^2 + 1 - x^4 + x^3 - 5$\n$= 3x^4 - x^4 - 2x^3 + x^3 - x^2 - 3x^2 + 6x + 1 - 5$\n$= 2x^4 - x^3 - 4x^2 + 6x - 4$",
    },
)

cb.add(
    K, N, 7, 40, "Integrated", "short_answer",
    "Sandy has $(5x - 1)$ stamps. The number of stamps that Tommy has is $(3x + 2)$ more than the number of stamps that Sandy has.\n"
    "(a) Express the number of stamps that Tommy has in terms of $x$.\n"
    "(b) (i) Express the total number of stamps that Sandy and Tommy have in terms of $x$.\n"
    "    (ii) If $x = 3$, find the total number of stamps that Sandy and Tommy have.",
    "(a) $8x + 1$\n"
    "(b) (i) $13x$  (ii) $39$",
    answer_page=152,
    analysis={
        "a": "The number of stamps\n$= (5x - 1) + (3x + 2)$\n$= 8x + 1$",
        "b": "(i) The total number of stamps\n$= (5x - 1) + (8x + 1)$\n$= 13x$\n(ii) The total number of stamps\n$= 13(3)$\n$= 39$",
    },
)

cb.add(
    K, N, 8, 40, "Exam Practice", "short_answer",
    "Simplify $8x + 6 - 5x - 6$. (Refer to TSA 2019 9ME1 Q26)",
    "$3x$",
    answer_page=153,
    analysis="$8x + 6 - 5x - 6$\n$= 8x - 5x + 6 - 6$\n$= 3x$",
)

cb.add(
    K, N, 9, 40, "Exam Practice", "short_answer",
    "Simplify $(2y^2 + 3y) - (5y^2 - 4y)$. (Refer to TSA 2015 9ME1 Q24)",
    "$-3y^2 + 7y$",
    answer_page=153,
    analysis="$(2y^2 + 3y) - (5y^2 - 4y)$\n$= 2y^2 + 3y - 5y^2 + 4y$\n$= 2y^2 - 5y^2 + 3y + 4y$\n$= -3y^2 + 7y$",
)

# ==================== 05.04 5.4 Multiplication (1 - 9) ====================
N = "05.04 5.4 Multiplication"
K = "s5_4"

cb.add(
    K, N, 1, 41, "Basic", "short_answer",
    "Expand each of the following expressions.\n"
    "(a) $4x(3x - 1)$\n"
    "(b) $-m^2(5 - 2m^2)$\n"
    "(c) $k(4h + 3k)$\n"
    "(d) $(b - 4c)(-bc)$",
    "(a) $12x^2 - 4x$\n"
    "(b) $-5m^2 + 2m^4$\n"
    "(c) $4hk + 3k^2$\n"
    "(d) $-b^2 c + 4bc^2$",
    answer_page=154,
    analysis={
        "a": "$4x(3x - 1)$\n$= 4x(3x) - 4x(1)$\n$= 12x^2 - 4x$",
        "b": "$-m^2(5 - 2m^2)$\n$= -m^2(5) - m^2(-2m^2)$\n$= -5m^2 + 2m^4$",
        "c": "$k(4h + 3k)$\n$= k(4h) + k(3k)$\n$= 4hk + 3k^2$",
        "d": "$(b - 4c)(-bc)$\n$= b(-bc) - 4c(-bc)$\n$= -b^2 c + 4bc^2$",
    },
)

cb.add(
    K, N, 2, 41, "Basic", "short_answer",
    "Expand each of the following expressions.\n"
    "(a) $(a^3 - 5a + 2)(2a)$\n"
    "(b) $-3u(u + 2v - 6)$",
    "(a) $2a^4 - 10a^2 + 4a$\n"
    "(b) $-3u^2 - 6uv + 18u$",
    answer_page=154,
    analysis={
        "a": "$(a^3 - 5a + 2)(2a)$\n$= a^3(2a) - 5a(2a) + 2(2a)$\n$= 2a^4 - 10a^2 + 4a$",
        "b": "$-3u(u + 2v - 6)$\n$= -3u(u) + (-3u)(2v) - (-3u)(6)$\n$= -3u^2 - 6uv + 18u$",
    },
)

cb.add(
    K, N, 3, 41, "Basic", "short_answer",
    "Expand each of the following expressions.\n"
    "(a) $(y - 3)(4y + 3)$\n"
    "(b) $(-2p + q)(2q - 7p)$",
    "(a) $4y^2 - 9y - 9$\n"
    "(b) $14p^2 - 11pq + 2q^2$",
    answer_page=155,
    analysis={
        "a": "$(y - 3)(4y + 3)$\n$= y(4y + 3) - 3(4y + 3)$\n$= y(4y) + y(3) - 3(4y) - 3(3)$\n$= 4y^2 + 3y - 12y - 9$\n$= 4y^2 - 9y - 9$",
        "b": "$(-2p + q)(2q - 7p)$\n$= -2p(2q - 7p) + q(2q - 7p)$\n$= -2p(2q) - (-2p)(7p) + q(2q) - q(7p)$\n$= -4pq + 14p^2 + 2q^2 - 7pq$\n$= 14p^2 - 11pq + 2q^2$",
    },
)

cb.add(
    K, N, 4, 41, "Basic", "short_answer",
    "Expand each of the following expressions.\n"
    "(a) $(n - 2)(n^2 - 4n + 1)$\n"
    "(b) $(4r - s)(4r + s - 3)$",
    "(a) $n^3 - 6n^2 + 9n - 2$\n"
    "(b) $16r^2 - s^2 - 12r + 3s$",
    answer_page=155,
    analysis={
        "a": "$(n - 2)(n^2 - 4n + 1)$\n$= n(n^2 - 4n + 1) - 2(n^2 - 4n + 1)$\n$= n(n^2) - n(4n) + n(1) - 2(n^2) - 2(-4n) - 2(1)$\n$= n^3 - 4n^2 + n - 2n^2 + 8n - 2$\n$= n^3 - 6n^2 + 9n - 2$",
        "b": "$(4r - s)(4r + s - 3)$\n$= 4r(4r + s - 3) - s(4r + s - 3)$\n$= 4r(4r) + 4r(s) - 4r(3) - s(4r) - s(s) - s(-3)$\n$= 16r^2 + 4rs - 12r - 4rs - s^2 + 3s$\n$= 16r^2 - s^2 - 12r + 3s$",
    },
)

cb.add(
    K, N, 5, 42, "Basic", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $5m - 3m(2 + m - 4m^2)$\n"
    "(b) $4a(b - 3a) + 5b(2a - b) + 3a^2$",
    "(a) $-m - 3m^2 + 12m^3$\n"
    "(b) $-9a^2 + 14ab - 5b^2$",
    answer_page=155,
    analysis={
        "a": "$5m - 3m(2 + m - 4m^2)$\n$= 5m - 3m(2) - 3m(m) - 3m(-4m^2)$\n$= 5m - 6m - 3m^2 + 12m^3$\n$= -m - 3m^2 + 12m^3$",
        "b": "$4a(b - 3a) + 5b(2a - b) + 3a^2$\n$= 4a(b) - 4a(3a) + 5b(2a) - 5b(b) + 3a^2$\n$= 4ab - 12a^2 + 10ab - 5b^2 + 3a^2$\n$= -9a^2 + 14ab - 5b^2$",
    },
)

cb.add(
    K, N, 6, 42, "Basic", "short_answer",
    r"The length and the width of a rectangular card are $(a + 2b)\text{ cm}$ and $2b\text{ cm}$ respectively. A square of side $b\text{ cm}$ is cut away from the card. Express the remaining area of the card in terms of $a$ and $b$ in the unit $\text{cm}^2$.",
    r"$(2ab + 3b^2)\text{ cm}^2$",
    answer_page=156,
    analysis=(
        "The remaining area\n"
        + r"$= [(a + 2b) \times 2b - b^2]\text{ cm}^2$" + "\n"
        + r"$= (2ab + 4b^2 - b^2)\text{ cm}^2$" + "\n"
        + r"$= (2ab + 3b^2)\text{ cm}^2$"
    ),
)

cb.add(
    K, N, 7, 42, "Integrated", "short_answer",
    "Simplify each of the following expressions.\n"
    "(a) $x(2x - 3y + 1) - 5y(x - 1)$\n"
    "(b) $(u - 2)(5u + 1) - 2u(1 - 4u)$\n"
    "(c) $2h(h - 3k) - (h + k)^2$\n"
    "(d) $(a - b)(a^2 + 3ab + b^2) - ab(a - 2b)$",
    "(a) $2x^2 - 8xy + x + 5y$\n"
    "(b) $13u^2 - 11u - 2$\n"
    "(c) $h^2 - 8hk - k^2$\n"
    "(d) $a^3 + a^2 b - b^3$",
    answer_page=156,
    analysis={
        "a": "$x(2x - 3y + 1) - 5y(x - 1)$\n$= 2x^2 - 3xy + x - 5xy + 5y$\n$= 2x^2 - 8xy + x + 5y$",
        "b": "$(u - 2)(5u + 1) - 2u(1 - 4u)$\n$= u(5u + 1) - 2(5u + 1) - 2u(1 - 4u)$\n$= 5u^2 + u - 10u - 2 - 2u + 8u^2$\n$= 13u^2 - 11u - 2$",
        "c": "$2h(h - 3k) - (h + k)^2$\n$= 2h(h - 3k) - (h + k)(h + k)$\n$= 2h(h - 3k) - h(h + k) - k(h + k)$\n$= 2h^2 - 6hk - h^2 - hk - hk - k^2$\n$= h^2 - 8hk - k^2$",
        "d": "$(a - b)(a^2 + 3ab + b^2) - ab(a - 2b)$\n$= a(a^2 + 3ab + b^2) - b(a^2 + 3ab + b^2) - ab(a - 2b)$\n$= a^3 + 3a^2 b + ab^2 - a^2 b - 3ab^2 - b^3 - a^2 b + 2ab^2$\n$= a^3 + a^2 b - b^3$",
    },
)

cb.add(
    K, N, 8, 42, "Exam Practice", "short_answer",
    "Expand $(4a + 3)(a - 2)$. (Refer to TSA 2019 9ME2 Q25)",
    "$4a^2 - 5a - 6$",
    answer_page=157,
    analysis=(
        "$(4a + 3)(a - 2)$\n"
        "$= 4a(a - 2) + 3(a - 2)$\n"
        "$= 4a^2 - 8a + 3a - 6$\n"
        "$= 4a^2 - 5a - 6$"
    ),
)

cb.add(
    K, N, 9, 42, "Exam Practice", "short_answer",
    "Expand $(x + y)(x^2 - xy - y^2)$. (Refer to HKDSE 2019 Paper 2 Q1)",
    "$x^3 - 2xy^2 - y^3$",
    answer_page=157,
    analysis=(
        "$(x + y)(x^2 - xy - y^2)$\n"
        "$= x(x^2 - xy - y^2) + y(x^2 - xy - y^2)$\n"
        "$= x^3 - x^2 y - xy^2 + x^2 y - xy^2 - y^3$\n"
        "$= x^3 - 2xy^2 - y^3$"
    ),
)

cb.save("教图 创新数学 1A 作业簿 · Chapter 5", update_manifest=False)
