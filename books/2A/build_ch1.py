import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2A.pdf")

cb = ChapterBuilder(
    1,
    "01 Factorization, Algebraic Fractions and Change of Subject",
    "ch1",
    book_prefix="2A",
    book_name="教图 创新数学【教材 英文版】 2A",
    source_pdf=PDF_PATH,
)

# ==================== 01.01 Quick Drill (1) ====================
N = "01.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 24, "Quick Drill 1", "short_answer",
       "Make $m$ the subject of each of the following formulas.\n(a) $2p + \\frac{m}{3} = q$\n(b) $7g = 6n - 5m$",
       "(a) $3(q - 2p)$  (b) $\\frac{6n - 7g}{5}$")

# ==================== 01.02 Test Yourself (1) ====================
N = "01.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 24, "Test Yourself 1", "short_answer",
       "Make $y$ the subject of each of the following formulas.\n(a) $\\frac{y}{7} - z = -2x$\n(b) $2z = 3x - 10y$",
       "(a) $y = 7(z - 2x)$  (b) $y = \\frac{3x - 2z}{10}$")

# ==================== 01.03 Classwork (1.1 - 1.24) ====================
N = "01.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 5, "Classwork 1.1", "short_answer",
       "Factorize the following expressions.\n(a) $15x - 9$\n(b) $7b + 14bd$\n(c) $-4y - 7y^3$",
       "(a) $3(5x - 3)$  (b) $7b(1 + 2d)$  (c) $-y(4 + 7y^2)$")
cb.add(K, N, 2, 6, "Classwork 1.2", "short_answer",
       "Factorize the following expressions.\n(a) $4y^2 - 6y^3$\n(b) $-10fg^2 - 15g$",
       "(a) $2y^2(2 - 3y)$  (b) $-5g(2fg + 3)$")
cb.add(K, N, 3, 6, "Classwork 1.3", "short_answer",
       "Factorize the following expressions.\n(a) $-3 - 6t^4 - 12t$\n(b) $12pq^4r^2 - 20p^2r^3 + 4p^2q^5r$",
       "(a) $-3(1 + 2t^4 + 4t)$  (b) $4pr(3q^4r - 5pr^2 + pq^5)$")
cb.add(K, N, 4, 7, "Classwork 1.4", "short_answer",
       "Factorize the following expressions.\n(a) $p(2h - 3k) + 2(2h - 3k)$\n(b) $3m(x - 2y) - 5mn(x - 2y)$",
       "(a) $(2h - 3k)(p + 2)$  (b) $m(x - 2y)(3 - 5n)$")
cb.add(K, N, 5, 7, "Classwork 1.5", "short_answer",
       "Factorize the following expressions.\n(a) $m^3(n - 2p) + 5(2p - n)$\n(b) $3a^2(b - c) - 6a(c - b)^2$",
       "(a) $(n - 2p)(m^3 - 5)$  (b) $3a(b - c)(a - 2b + 2c)$")
cb.add(K, N, 6, 10, "Classwork 1.6", "short_answer",
       "Factorize $mn + 3n + 7mp + 21p$.",
       "$(m + 3)(n + 7p)$")
cb.add(K, N, 7, 11, "Classwork 1.7", "short_answer",
       "Factorize the following expressions.\n(a) $6pr + 4qr - 3p - 2q$\n(b) $7h - 42hk + 6k - 1$",
       "(a) $(3p + 2q)(2r - 1)$  (b) $(1 - 6k)(7h - 1)$")
cb.add(K, N, 8, 11, "Classwork 1.8", "short_answer",
       "Factorize $5a^3 - 20a^2b + a^2c - 4abc$.",
       "$a(a - 4b)(5a + c)$")
cb.add(K, N, 9, 11, "Classwork 1.9", "short_answer",
       "Factorize $16y - x^2 + 8xy - 2x$.",
       "$(x + 2)(8y - x)$")
cb.add(K, N, 10, 12, "Classwork 1.10", "short_answer",
       "Factorize $10xy - 6y^2 - 2y + 5xz - 3yz - z$.",
       "$(5x - 3y - 1)(2y + z)$")
cb.add(K, N, 11, 12, "Classwork 1.11", "short_answer",
       "(a) Factorize $2ab - a - 6b^2 + 3b$.\n(b) Hence, factorize $-2x(2x - 1) + x + 6(2x - 1)^2 - 3(2x - 1)$.",
       "(a) $(2b - 1)(a - 3b)$  (b) $-(4x - 3)(3 - 5x)$ (or $(4x - 3)(5x - 3)$)")
cb.add(K, N, 12, 15, "Classwork 1.12", "short_answer",
       "Simplify the following algebraic fractions.\n(a) $\\frac{12x - 40x^2}{8x^2}$\n(b) $\\frac{30wy - 10wx}{2w(x - 3y)}$",
       "(a) $\\frac{3 - 10x}{2x}$  (b) $-5$")
cb.add(K, N, 13, 15, "Classwork 1.13", "short_answer",
       "Simplify the following algebraic fractions.\n(a) $\\frac{3ax - bx - 9ay + 3by}{x - 3y}$\n(b) $\\frac{9p - 3q}{(q - 3p)^2}$",
       "(a) $3a - b$  (b) $\\frac{3}{3p - q}$")
cb.add(K, N, 14, 16, "Classwork 1.14", "short_answer",
       "Simplify the following expressions.\n(a) $\\frac{3x}{2y + 8} \\times \\frac{y + 4}{6x^3}$\n(b) $\\frac{4q}{5p - 2q} \\div \\frac{8p}{4q - 10p}$",
       "(a) $\\frac{1}{4x^2}$  (b) $-\\frac{q}{p}$")
cb.add(K, N, 15, 20, "Classwork 1.15", "short_answer",
       "Simplify the following expressions.\n(a) $\\frac{3}{4c} - \\frac{2}{3c}$\n(b) $\\frac{3}{4y} + 1$\n(c) $-\\frac{5}{2x} - 3$",
       "(a) $\\frac{1}{12c}$  (b) $\\frac{3 + 4y}{4y}$  (c) $\\frac{-5 - 6x}{2x}$")
cb.add(K, N, 16, 20, "Classwork 1.16", "short_answer",
       "Simplify $\\frac{4}{4 - y} - \\frac{8}{y - 4}$.",
       "$\\frac{12}{4 - y}$")
cb.add(K, N, 17, 21, "Classwork 1.17", "short_answer",
       "Simplify $\\frac{8}{3m - n} - \\frac{9}{2(n - 3m)}$.",
       "$\\frac{25}{2(3m - n)}$")
cb.add(K, N, 18, 21, "Classwork 1.18", "short_answer",
       "Simplify the following expressions.\n(a) $\\frac{5}{r + 7} + \\frac{2}{3r}$\n(b) $\\frac{4}{5 - y} - \\frac{1}{y + 6}$",
       "(a) $\\frac{17r + 14}{3r(r + 7)}$  (b) $\\frac{5y + 19}{(5 - y)(y + 6)}$")
cb.add(K, N, 19, 24, "Classwork 1.19", "short_answer",
       "Make $x$ the subject of the formula $y = 5(2x + 7)$.",
       "$x = \\frac{y - 35}{10}$")
cb.add(K, N, 20, 25, "Classwork 1.20", "short_answer",
       "Make $A$ the subject of the formula $Ax = Ab - 2b$.",
       "$A = \\frac{2b}{b - x}$")
cb.add(K, N, 21, 25, "Classwork 1.21", "short_answer",
       "Make $k$ the subject of each of the following formulas.\n(a) $\\frac{5k}{2k - 1} = -h$\n(b) $\\frac{3h + 1}{h} = \\frac{2k - 1}{k}$",
       "(a) $k = \\frac{h}{5 + 2h}$  (b) $k = -\\frac{h}{h + 1}$")
cb.add(K, N, 22, 26, "Classwork 1.22", "short_answer",
       "Make $x$ the subject of the formula $\\frac{1}{y} + \\frac{3}{x} = z$.",
       "$x = \\frac{3y}{yz - 1}$")
cb.add(K, N, 23, 27, "Classwork 1.23", "short_answer",
       "Water is leaking out of a bottle. After leaking for $t$ seconds, the volume of water remained is $V\\text{ cm}^3$, which can be found by the formula $V = 800 - \\frac{20t}{3}$.\n(a) Make $t$ the subject of the formula.\n(b) How long does it take to empty the bottle?",
       "(a) $t = \\frac{3(800 - V)}{20}$ (or $t = \\frac{2400 - 3V}{20}$)  (b) $120\\text{ seconds}$")
cb.add(K, N, 24, 27, "Classwork 1.24", "short_answer",
       "Consider the formula $2(3a - 4) = a - 5b$.\n(a) Make $a$ the subject of the formula.\n(b) If the value of $b$ is decreased by $2$, find the change in the value of $a$.",
       "(a) $a = \\frac{8 - 5b}{5}$  (b) $+2$")

# ==================== 01.04 Concept Check (1 - 9) ====================
N = "01.04 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 4, "Concept Check 1 Q1", "short_answer",
       "Determine whether each of the following processes is factorization or expansion.\n(a) $2x + 2y \\to 2(x + y)$\n(b) $p(q^2 - r) \\to pq^2 - pr$\n(c) $x^2 - 9 \\to (x + 3)(x - 3)$\n(d) $m^2 + 4m + 4 \\to (m + 2)^2$",
       "(a) Factorization  (b) Expansion  (c) Factorization  (d) Factorization")
cb.add(K, N, 2, 4, "Concept Check 1 Q2", "short_answer",
       "When $(x + 2)(x - 4)$ is expanded, the result is $x^2 - 2x - 8$. What is the result when $x^2 - 2x - 8$ is factorized?",
       "$(x + 2)(x - 4)$")
cb.add(K, N, 3, 5, "Concept Check 2 Q1", "short_answer",
       "Factorize the expression $ab - 2bc$.",
       "$b(a - 2c)$")
cb.add(K, N, 4, 5, "Concept Check 2 Q2", "short_answer",
       "Factorize the expression $3x + 3y$.",
       "$3(x + y)$")
cb.add(K, N, 5, 5, "Concept Check 2 Q3", "short_answer",
       "Factorize the expression $3mn + 2mp$.",
       "$m(3n + 2p)$")
cb.add(K, N, 6, 14, "Concept Check 3 Q1", "short_answer",
       "Determine whether $\\frac{a^3}{6}$ is an algebraic fraction.",
       "No")
cb.add(K, N, 7, 14, "Concept Check 3 Q2", "short_answer",
       "Determine whether $\\frac{5}{b^2}$ is an algebraic fraction.",
       "Yes")
cb.add(K, N, 8, 14, "Concept Check 3 Q3", "short_answer",
       "Determine whether $\\frac{4mn^2}{17}$ is an algebraic fraction.",
       "No")
cb.add(K, N, 9, 14, "Concept Check 3 Q4", "short_answer",
       "Determine whether $\\frac{8h}{2k - 7}$ is an algebraic fraction.",
       "Yes")
cb.add(K, N, 10, 14, "Concept Check 4 Q1", "short_answer",
       "Simplify the algebraic fraction $\\frac{mn^5}{m^3n^2}$.",
       "$\\frac{n^3}{m^2}$")
cb.add(K, N, 11, 14, "Concept Check 4 Q2", "short_answer",
       "Simplify the algebraic fraction $\\frac{9a^2b}{3a^3b}$.",
       "$\\frac{3}{a}$")
cb.add(K, N, 12, 14, "Concept Check 4 Q3", "short_answer",
       "Simplify the algebraic fraction $\\frac{18c^4d^2}{24c^3d}$.",
       "$\\frac{3cd}{4}$")
cb.add(K, N, 13, 16, "Concept Check 5 Q1", "short_answer",
       "Simplify $\\frac{10c^2}{9d} \\times \\frac{27}{16c}$.",
       "$\\frac{15c}{8d}$")
cb.add(K, N, 14, 16, "Concept Check 5 Q2", "short_answer",
       "Simplify $\\frac{18r}{5r^3s^2} \\div \\frac{36s}{4rs^5}$.",
       "$\\frac{2s^2}{5r}$")
cb.add(K, N, 15, 19, "Concept Check 6 Q1", "short_answer",
       "Simplify $\\frac{5n}{9m} + \\frac{2n}{9m}$.",
       "$\\frac{7n}{9m}$")
cb.add(K, N, 16, 19, "Concept Check 6 Q2", "short_answer",
       "Simplify $\\frac{13}{6p} - \\frac{7}{6p}$.",
       "$\\frac{1}{p}$")
cb.add(K, N, 17, 19, "Concept Check 6 Q3", "short_answer",
       "Simplify $\\frac{9x}{x + 2} + \\frac{x}{x + 2}$.",
       "$\\frac{10x}{x + 2}$")
cb.add(K, N, 18, 19, "Concept Check 6 Q4", "short_answer",
       "Simplify $\\frac{2}{2k - 3} - \\frac{8}{2k - 3}$.",
       "$-\\frac{6}{2k - 3}$ (or $\\frac{6}{3 - 2k}$)")
cb.add(K, N, 19, 20, "Concept Check 7 Q1", "short_answer",
       "Simplify $\\frac{2}{3p} - \\frac{1}{4q}$.",
       "$\\frac{8q - 3p}{12pq}$")
cb.add(K, N, 20, 23, "Concept Check 8 Q1", "short_answer",
       "Determine whether the letter in brackets is the subject of the formula: $E = mc^2 \\quad [E]$.",
       "Yes")
cb.add(K, N, 21, 23, "Concept Check 8 Q2", "short_answer",
       "Determine whether the letter in brackets is the subject of the formula: $x = y - 3x \\quad [x]$.",
       "No")
cb.add(K, N, 22, 23, "Concept Check 8 Q3", "short_answer",
       "Determine whether the letter in brackets is the subject of the formula: $\\frac{1}{u} = \\frac{1}{v} + \\frac{1}{f} \\quad [u]$.",
       "No")
cb.add(K, N, 23, 23, "Concept Check 8 Q4", "short_answer",
       "Determine whether the letter in brackets is the subject of the formula: $-k = \\frac{h + 2}{r} \\quad [k]$.",
       "No")
cb.add(K, N, 24, 23, "Concept Check 9 Q1", "short_answer",
       "Consider the formula $p = 4q - 3$.\n(a) Find the value of $p$ if $q = 6$.\n(b) Find the value of $q$ if $p = 5$.",
       "(a) $21$  (b) $2$")
cb.add(K, N, 25, 23, "Concept Check 9 Q2", "short_answer",
       "Consider the formula $n = 5 + \\frac{B}{m}$.\n(a) Find the value of $n$ if $B = 16$ and $m = -4$.\n(b) Find the value of $m$ if $B = 18$ and $n = 11$.",
       "(a) $1$  (b) $3$")

# ==================== 01.05 Consolidation (1 - 5) ====================
N = "01.05 Consolidation"
K = "consolidation"
for idx, (q, a) in enumerate([
    ("$4cd - 6c$", "$2c(2d - 3)$"),
    ("$12u^3 + 3u$", "$3u(4u^2 + 1)$"),
    ("$3x^4 - 2x^2 + 2x^3$", "$x^2(3x^2 - 2 + 2x)$"),
    ("$-27p - 18q - 9r$", "$-9(3p + 2q + r)$"),
    ("$2xy + 6y^2 + 4y$", "$2y(x + 3y + 2)$"),
    ("$5m(x + 1) - m^2(1 + x)$", "$m(x + 1)(5 - m)$"),
    ("$2x(z - 3)^2 + y(3 - z)$", "$(3 - z)(6x - 2xz + y)$"),
    ("$(3y + 7z)x - 6xy$", "$x(7z - 3y)$"),
], start=1):
    cb.add(K, N, idx, 8, f"Consolidation 1 Q{idx}", "short_answer", f"Factorize {q}.", a)
cb.add(K, N, 9, 8, "Consolidation 1 Q9", "short_answer",
       "(a) Factorize $t^2 - 2st$.\n(b) Hence, factorize $(x + 3y)^2 - 2(x - 2y)(x + 3y)$.",
       "(a) $t(t - 2s)$  (b) $(x + 3y)(7y - x)$")

for idx, (q, a) in enumerate([
    ("$y^3 - 5y - 35 + 7y^2$", "$(y^2 - 5)(y + 7)$"),
    ("$-2a^2b^2 + 2a^3b - 6b^2 + 6ab$", "$-2b(b - a)(a^2 + 3)$ (or $2b(a - b)(a^2 + 3)$)"),
    ("$m^3 + 6n - 2m^2n - 3m$", "$(m^2 - 3)(m - 2n)$"),
    ("$pz - qz - px + qx - py + qy$", "$(p - q)(z - x - y)$"),
], start=1):
    cb.add(K, N, 9 + idx, 12, f"Consolidation 2 Q{idx}", "short_answer", f"Factorize {q}.", a)

for idx, (q, a) in enumerate([
    ("$\\frac{42p}{6p^3}$", "$\\frac{7}{p^2}$"),
    ("$\\frac{-x^2 - 4x}{3x + 12}$", "$-\\frac{x}{3}$"),
    ("$\\frac{8ab - 12a + 2b^2 - 3b}{a(4a + b)}$", "$\\frac{2b - 3}{a}$"),
    ("$\\frac{8h^2}{k^3} \\times \\frac{k^2}{2hk}$", "$\\frac{4h}{k^2}$"),
    ("$\\frac{3 - 5a}{a} \\times \\frac{5a}{6 - 10a}$", "$\\frac{5}{2}$"),
    ("$x(x - y) \\div \\frac{y^2 - xy}{x}$", "$-\\frac{x^2}{y}$"),
], start=1):
    cb.add(K, N, 13 + idx, 17, f"Consolidation 3 Q{idx}", "short_answer", f"Simplify {q}.", a)

for idx, (q, a) in enumerate([
    ("$\\frac{11}{8r} - \\frac{7}{8r}$", "$\\frac{1}{2r}$"),
    ("$\\frac{6}{m + 4n} - \\frac{3}{4n + m}$", "$\\frac{3}{m + 4n}$"),
    ("$\\frac{4b}{5a} + \\frac{a}{2b}$", "$\\frac{8b^2 + 5a^2}{10ab}$"),
    ("$\\frac{1}{2(p - 1)} - \\frac{1}{3(1 - p)}$", "$\\frac{5}{6(p - 1)}$"),
    ("$2 - \\frac{3y}{y + 2}$", "$\\frac{4 - y}{y + 2}$"),
    ("$\\frac{2}{(x - 2)^2} - \\frac{1}{x - 2}$", "$\\frac{4 - x}{(x - 2)^2}$"),
], start=1):
    cb.add(K, N, 19 + idx, 21, f"Consolidation 4 Q{idx}", "short_answer", f"Simplify {q}.", a)

for idx, (q, v, a) in enumerate([
    ("$R = \\frac{3s}{4t}$", "s", "$s = \\frac{4Rt}{3}$"),
    ("$a = b(c + x)$", "x", "$x = \\frac{a}{b} - c$ (or $x = \\frac{a - bc}{b}$)"),
    ("$y = \\frac{5 - 2x}{x - 2}$", "x", "$x = \\frac{5 + 2y}{y + 2}$"),
    ("$1 - \\frac{e}{f} = g$", "f", "$f = \\frac{e}{1 - g}$"),
    ("$p = 2 - \\frac{3q}{q + 2}$", "q", "$q = \\frac{4 - 2p}{p + 1}$"),
    ("$h = \\frac{k}{m} - \\frac{2k}{p}$", "k", "$k = \\frac{hmp}{p - 2m}$"),
], start=1):
    cb.add(K, N, 25 + idx, 28, f"Consolidation 5 Q{idx}", "short_answer", f"Make ${v}$ the subject of the formula {q}.", a)

# ==================== 01.06 Exercise 1.1 (1 - 55) ====================
N = "01.06 Exercise 1.1"
K = "ex1_1"
cb.add(K, N, 1, 8, "Exercise 1.1 Q1", "short_answer",
       "Determine whether each of the following processes is factorization or expansion.\n"
       "(a) $3x - 6 \\to 3(x - 2)$\n(b) $2x(x - 1) \\to 2x^2 - 2x$\n(c) $p^2x - px^2 \\to px(p - x)$\n"
       "(d) $2^2x(2 - x) \\to 2^3x - 2^2x^2$\n(e) $(x - 2y)(x + 3y) \\to x^2 + xy - 6y^2$\n(f) $x^2 - 10x + 25 \\to (x - 5)^2$",
       "(a) Factorization  (b) Expansion  (c) Factorization  (d) Expansion  (e) Expansion  (f) Factorization")
cb.add(K, N, 2, 8, "Exercise 1.1 Q2", "short_answer",
       "Fill in the blanks: $5x + 5y = 5(\\,\\underline{\\quad} + \\underline{\\quad}\\,)$.", "$x, y$")
cb.add(K, N, 3, 8, "Exercise 1.1 Q3", "short_answer",
       "Fill in the blanks: $2b - bc = \\underline{\\quad}\\,(2 - \\underline{\\quad}\\,)$.", "$b, c$")
ex1_1_items = [
    (4, 8, "$pq - 6pr$", "$p(q - 6r)$"),
    (5, 8, "$2a + 6$", "$2(a + 3)$"),
    (6, 8, "$-7a + 14b$", "$7(2b - a)$"),
    (7, 8, "$12 - 4y$", "$4(3 - y)$"),
    (8, 8, "$16h + 24k$", "$8(2h + 3k)$"),
    (9, 8, "$6cd + 9c$", "$3c(2d + 3)$"),
    (10, 8, "$10mn - 2m$", "$2m(5n - 1)$"),
    (11, 8, "$12st - 16tu$", "$4t(3s - 4u)$"),
    (12, 8, "$7a - a^2$", "$a(7 - a)$"),
    (13, 8, "$5r + 8r^3$", "$r(5 + 8r^2)$"),
    (14, 8, "$2x^2 - 10x$", "$2x(x - 5)$"),
    (15, 8, "$9k^2 + 18k$", "$9k(k + 2)$"),
    (16, 8, "$-3x - 6$", "$-3(x + 2)$"),
    (17, 8, "$-4n^2 - 9n^3$", "$-n^2(4 + 9n)$"),
    (18, 8, "$2xy - 2bxy$", "$2xy(1 - b)$"),
    (19, 8, "$2m^2n - 6mn^2$", "$2mn(m - 3n)$"),
    (20, 8, "$20m^2 - 15m^3$", "$5m^2(4 - 3m)$"),
    (21, 8, "$4x^4y + 8x^2$", "$4x^2(x^2y + 2)$"),
    (22, 9, "$-8hk - 16k^2$", "$-8k(h + 2k)$"),
    (23, 9, "$-21p^4 - 7p^3$", "$-7p^3(3p + 1)$"),
    (24, 9, "$4a + 2b - 8c$", "$2(2a + b - 4c)$"),
    (25, 9, "$pqr + pqs + qst$", "$q(pr + ps + st)$"),
    (26, 9, "$2x^2 - 3xy + 5x$", "$x(2x - 3y + 5)$"),
    (27, 9, "$-6g - 9h - 3$", "$-3(2g + 3h + 1)$"),
    (28, 9, "$(h - k)p + (h - k)q$", "$(h - k)(p + q)$"),
    (29, 9, "$x(m + 2) - 4(m + 2)$", "$(m + 2)(x - 4)$"),
    (30, 9, "$3y(5x + 1) + 6(5x + 1)$", "$3(5x + 1)(y + 2)$"),
    (31, 9, "$c^3(7 - 3d) - 5c^2(7 - 3d)$", "$c^2(7 - 3d)(c - 5)$"),
    (32, 9, "$2m^3 + 4m^2n - 10mn^3$", "$2m(m^2 + 2mn - 5n^3)$"),
    (33, 9, "$-2p^2q^3 - 7pq^2 - 14p^3q^2$", "$-pq^2(2pq + 7 + 14p^2)$"),
    (34, 9, "$36k^5 + 18k^4 + 12k^3$", "$6k^3(6k^2 + 3k + 2)$"),
    (35, 9, "$6x^4y - 12x^2y^2 + 3xy^3$", "$3xy(2x^3 - 4xy + y^2)$"),
    (36, 9, "$5(3 - x) + 2p(x - 3)$", "$(x - 3)(2p - 5)$"),
    (37, 9, "$a(b - 2) + 3(2 - b)$", "$(b - 2)(a - 3)$"),
    (38, 9, "$4x(2x + y) - 2y(y + 2x)$", "$2(2x + y)(2x - y)$"),
    (39, 9, "$12pq(p + 4q) - 8pq^2(4q + p)$", "$4pq(p + 4q)(3 - 2q)$"),
    (40, 9, "$24b^2(b - a) + 6b(a - b)$", "$6b(b - a)(4b - 1)$"),
    (41, 9, "$5a^4b(3b - a) - 10a^3bc(a - 3b)$", "$5a^3b(3b - a)(a + 2c)$"),
    (42, 9, "$5h(a - 7b) + k^2(7b - a)^2$", "$(a - 7b)(5h + ak^2 - 7bk^2)$"),
    (43, 9, "$6(5c - 2d) - 9(2d - 5c)^2$", "$3(5c - 2d)(2 - 15c + 6d)$"),
    (44, 9, "$8p(q - 3p)^2 + 12q^3(3p - q)$", "$4(3p - q)(6p^2 - 2pq + 3q^3)$"),
    (45, 9, "$10xyz(x - 4yz)^2 + 5z^2(4yz - x)^2$", "$5z(x - 4yz)^2(2xy + z)$"),
    (46, 9, "$12x(y - x)^3 + 4(x - y)^2$", "$4(y - x)^2(3xy - 3x^2 + 1)$"),
    (47, 9, "$2(h + 4k)(h - 2k) - k(4k + h)$", "$(h + 4k)(2h - 5k)$"),
]
for num, pg, expr, ans in ex1_1_items:
    cb.add(K, N, num, pg, f"Exercise 1.1 Q{num}", "short_answer", f"Factorize {expr}.", ans)
cb.add(K, N, 48, 9, "Exercise 1.1 Q48", "short_answer",
       "It is given that $x + y = 9$ and $xy = 18$. Find the value of $2xy^2 + 2x^2y$.", "$324$")
for num, expr, ans in [
    (49, "$5a(a + 1) - 2a - 2$", "$(a + 1)(5a - 2)$"),
    (50, "$3x - 9 + (x - 3)^2$", "$x(x - 3)$"),
    (51, "$3m(m^2 + 4) + 12m$", "$3m(m^2 + 8)$"),
    (52, "$4a^2b - 6a(ab + 1)$", "$-2a(ab + 3)$"),
    (53, "$2a(3b + 2bc) + 4b^2$", "$2b(3a + 2ac + 2b)$"),
    (54, "$9pq^3 - 2p(15q^2 - 3q)$", "$3pq(3q^2 - 10q + 2)$"),
]:
    cb.add(K, N, num, 9, f"Exercise 1.1 Q{num}", "short_answer", f"Factorize {expr}.", ans)
cb.add(K, N, 55, 9, "Exercise 1.1 Q55", "short_answer",
       "It is given that $5a - 3a^2 = 1$. Find the value of $9a^2 - 15a + 2$.", "$-1$")

# ==================== 01.07 Exercise 1.2 (1 - 30) ====================
N = "01.07 Exercise 1.2"
K = "ex1_2"
ex1_2_items = [
    (1, "$ac - ad + bc - bd$", "$(c - d)(a + b)$"),
    (2, "$4h + 4k + ht + kt$", "$(h + k)(4 + t)$"),
    (3, "$xy - 3x + y - 3$", "$(y - 3)(x + 1)$"),
    (4, "$mx - 2my + 3nx - 6ny$", "$(x - 2y)(m + 3n)$"),
    (5, "$ac - ab + bc - b^2$", "$(c - b)(a + b)$"),
    (6, "$a^2 + ac + 7bc + 7ab$", "$(a + c)(a + 7b)$"),
    (7, "$ax - ay - bx + by$", "$(x - y)(a - b)$"),
    (8, "$s + t - 8sr - 8tr$", "$(s + t)(1 - 8r)$"),
    (9, "$3mn + 9m - 2n - 6$", "$(n + 3)(3m - 2)$"),
    (10, "$22x - 55 - 2x^2 + 5x$", "$(2x - 5)(11 - x)$"),
    (11, "$6pq - 4pr + 2rs - 3qs$", "$(3q - 2r)(2p - s)$"),
    (12, "$2x^2 - 4x - 2y + xy$", "$(x - 2)(2x + y)$"),
    (13, "$x^3z - x^2z + 3xy - 3y$", "$(x - 1)(x^2z + 3y)$"),
    (14, "$10p^3 + 15p^2q - 2p - 3q$", "$(2p + 3q)(5p^2 - 1)$"),
    (15, "$3a^2b - 2ab^2 + 10bc - 15ac$", "$(3a - 2b)(ab - 5c)$"),
    (16, "$mn^3 - 2n^3r - 16r^2 + 8mr$", "$(m - 2r)(n^3 + 8r)$"),
    (17, "$8h^2 + 24k - 84hk^2 - 28h^3k$", "$4(h^2 + 3k)(2 - 7hk)$"),
    (18, "$-12a^2 - 24a - 15ab - 30b$", "$-3(a + 2)(4a + 5b)$"),
    (19, "$7xyz - 14yz + 7x^2z - 14xz$", "$7z(x - 2)(x + y)$"),
    (20, "$3mn^3p - 3mn^4 + 4m^2n^3 - 4m^2n^2p$", "$mn^2(p - n)(3n - 4m)$"),
    (21, "$tu + 9v + 9u + tv$", "$(u + v)(t + 9)$"),
    (22, "$u^3 - 2v^3 + 2u^2v^2 - uv$", "$(u^2 - v)(u + 2v^2)$"),
    (23, "$6st - 4s - 3t + 8s^2$", "$(2s - 1)(3t + 4s)$"),
    (24, "$-10qr^2 - 20p^2 - 40pr - 5pqr$", "$-5(qr + 4p)(2r + p)$"),
    (25, "$ax - 4ay + 5az + 3x - 12y + 15z$", "$(x - 4y + 5z)(a + 3)$"),
    (26, "$-ab - 3b + 4ac + 12c - a^2 - 3a$", "$(a + 3)(4c - a - b)$"),
    (27, "$5a^2b^2c + 2ab^2c^2 - abc^3 - 20ab - 8bc + 4c^2$", "$(5ab + 2bc - c^2)(abc - 4)$"),
    (28, "$10xy - 15xz - 2y^2 + 2yz + 3yz - 3z^2$", "$(5x - y + z)(2y - 3z)$"),
]
for num, expr, ans in ex1_2_items:
    cb.add(K, N, num, 13, f"Exercise 1.2 Q{num}", "short_answer", f"Factorize {expr}.", ans)
cb.add(K, N, 29, 13, "Exercise 1.2 Q29", "short_answer",
       "(a) Factorize $6mp - 5n - 15np + 2m$.\n(b) Hence, factorize $6(x + 2y)(x - 1) - 5(y + 1) - 15(y + 1)(x - 1) + 2x + 4y$.",
       "(a) $(2m - 5n)(3p + 1)$  (b) $(2x - y - 5)(3x - 2)$")
cb.add(K, N, 30, 13, "Exercise 1.2 Q30", "short_answer",
       "(a) Factorize $a^2b + ab^2 + 2abc + a^2c + b^2c$.\n(b) Hence, factorize $x^2(x - 1) + x(x - 1)^2 + 2x(x - 1)y + x^2y + (x - 1)^2y$.",
       "(a) $(a + b)(ab + ac + bc)$  (b) $(2x - 1)(x^2 - x + 2xy - y)$")

# ==================== 01.08 Exercise 1.3 (1 - 38) ====================
N = "01.08 Exercise 1.3"
K = "ex1_3"
ex1_3_items = [
    (1, 17, "$\\frac{15b}{6b}$", "$\\frac{5}{2}$"),
    (2, 17, "$\\frac{70c}{20d}$", "$\\frac{7c}{2d}$"),
    (3, 17, "$\\frac{21g^2}{49g^4}$", "$\\frac{3}{7g^2}$"),
    (4, 17, "$\\frac{45h^3j^2}{25h^2}$", "$\\frac{9hj^2}{5}$"),
    (5, 17, "$\\frac{2k^2m^6}{50k^5m^2}$", "$\\frac{m^4}{25k^3}$"),
    (6, 17, "$\\frac{5q}{10 - 35q}$", "$\\frac{q}{2 - 7q}$"),
    (7, 17, "$\\frac{8r - 12rs}{24r}$", "$\\frac{2 - 3s}{6}$"),
    (8, 17, "$\\frac{15t^3}{3t^2 + 9t}$", "$\\frac{5t^2}{t + 3}$"),
    (9, 17, "$\\frac{7v - 21u}{5v - 15u}$", "$\\frac{7}{5}$"),
    (10, 17, "$\\frac{8 - 8y}{y^2 - y}$", "$-\\frac{8}{y}$"),
    (11, 17, "$\\frac{6wx - 3}{8 - 16wx}$", "$-\\frac{3}{8}$"),
    (12, 17, "$\\frac{-6 - 6z}{8z^2(z + 1)}$", "$-\\frac{3}{4z^2}$"),
    (13, 17, "$\\frac{2a^3b - 2a^2b}{5b(1 - a)}$", "$-\\frac{2a^2}{5}$"),
    (14, 17, "$\\frac{8x^2}{y^3} \\times \\frac{y}{6x^3}$", "$\\frac{4}{3xy^2}$"),
    (15, 17, "$\\frac{33c^3}{18d} \\times \\frac{24}{11c}$", "$\\frac{4c^2}{d}$"),
    (16, 17, "$\\frac{12a^2}{25b} \\div \\frac{18a^2}{30b}$", "$\\frac{4}{5}$"),
    (17, 17, "$-\\frac{2g}{8gh^4} \\times \\frac{3g^2h^5}{24h^3}$", "$-\\frac{g^2}{32h^2}$"),
    (18, 18, "$\\frac{12r^4}{10rs^3} \\div \\frac{36rs^2}{4s^5}$", "$\\frac{2r^2}{15}$"),
    (19, 18, "$\\frac{m}{3n^2} \\div \\frac{n}{9m}$", "$\\frac{3m^2}{n^3}$"),
    (20, 18, "$\\frac{u + 3}{2u} \\times \\frac{6u}{3 + u}$", "$3$"),
    (21, 18, "$\\frac{12y^2}{5x - 5y} \\times \\frac{x - y}{8y}$", "$\\frac{3y}{10}$"),
    (22, 18, "$\\frac{7q + 9}{2q} \\div \\frac{63 + 49q}{7q}$", "$\\frac{1}{2}$"),
    (23, 18, "$\\frac{7a - 2}{7a^2} \\div \\frac{2 - 7a}{21a^2}$", "$-3$"),
    (24, 18, "$\\frac{8x - 3y}{4xy} \\div \\frac{6y - 16x}{2x}$", "$-\\frac{1}{4y}$"),
    (25, 18, "$\\frac{8b}{3c^2(7b - 1)} \\div \\frac{12b^3}{2c - 14bc}$", "$-\\frac{4}{9b^2c}$"),
    (26, 18, "$\\frac{ac + ad + bc + bd}{a + b}$", "$c + d$"),
    (27, 18, "$\\frac{a^2 + ac + ab + bc}{2a + 2b}$", "$\\frac{a + c}{2}$"),
    (28, 18, "$\\frac{xy - 3x + y - 3}{3 - y}$", "$-x - 1$"),
    (29, 18, "$\\frac{12m - 8n}{(3m - 2n)^2}$", "$\\frac{4}{3m - 2n}$"),
    (30, 18, "$\\frac{(h - 4)^2}{12k - 3hk}$", "$\\frac{4 - h}{3k}$"),
    (31, 18, "$\\frac{(2p + 6q)^2}{15q + 5p}$", "$\\frac{4(p + 3q)}{5}$"),
    (32, 18, "$\\frac{6m^3}{n} \\times \\frac{n^2}{4m^2} \\div \\frac{n^2}{3}$", "$\\frac{9m}{2n}$"),
    (33, 18, "$\\frac{r + 2}{3 - q} \\times \\frac{q - 3}{(r + 2)^2}$", "$-\\frac{1}{r + 2}$"),
    (34, 18, "$\\frac{3x - 21}{6 - 3y} \\times \\frac{8x - 4xy}{7 - x}$", "$-4x$"),
    (35, 18, "$\\frac{(t - u)^2}{6u^2} \\div \\frac{(u - t)^2}{3u}$", "$\\frac{1}{2u}$"),
    (36, 18, "$\\frac{5x + 15y}{2x - 6y} \\div \\frac{3(x + 3y)^2}{(x - 3y)^2}$", "$\\frac{5(x - 3y)}{6(x + 3y)}$"),
    (37, 18, "$\\frac{5pq - 25q^2}{4p + 2q} \\times \\frac{6q + 12p}{9p(5q - p)}$", "$-\\frac{5q}{3p}$"),
    (38, 18, "$\\frac{21 - 3a}{a + 6} \\div \\frac{a - 7}{6a^3} \\times \\frac{2a^2 + 12a}{3a}$", "$-12a^3$"),
]
for num, pg, expr, ans in ex1_3_items:
    cb.add(K, N, num, pg, f"Exercise 1.3 Q{num}", "short_answer", f"Simplify {expr}.", ans)

# ==================== 01.09 Exercise 1.4 (1 - 32) ====================
N = "01.09 Exercise 1.4"
K = "ex1_4"
ex1_4_items = [
    (1, "$\\frac{1}{k} + \\frac{4}{7k}$", "$\\frac{11}{7k}$"),
    (2, "$\\frac{5}{6y} - \\frac{1}{3y}$", "$\\frac{1}{2y}$"),
    (3, "$\\frac{3b}{4c} + \\frac{1}{6c}$", "$\\frac{9b + 2}{12c}$"),
    (4, "$\\frac{9e}{4d} - \\frac{7e}{3d}$", "$-\\frac{e}{12d}$"),
    (5, "$\\frac{2}{g} + \\frac{g}{2}$", "$\\frac{4 + g^2}{2g}$"),
    (6, "$\\frac{2}{5p} - \\frac{5}{2q}$", "$\\frac{4q - 25p}{10pq}$"),
    (7, "$\\frac{13}{2k} - 1$", "$\\frac{13 - 2k}{2k}$"),
    (8, "$-\\frac{7}{4j} - 2$", "$\\frac{-7 - 8j}{4j}$"),
    (9, "$\\frac{2}{9h^2} + \\frac{1}{6h^2}$", "$\\frac{7}{18h^2}$"),
    (10, "$\\frac{4t}{s^2} - \\frac{7}{s}$", "$\\frac{4t - 7s}{s^2}$"),
    (11, "$\\frac{1}{2x} - \\frac{3}{4x} + \\frac{5}{6x}$", "$\\frac{7}{12x}$"),
    (12, "$1 - \\frac{3}{6u} + \\frac{5}{2u}$", "$\\frac{u + 2}{u}$"),
    (13, "$\\frac{3}{p - q} - \\frac{4}{q - p}$", "$\\frac{7}{p - q}$"),
    (14, "$\\frac{-5}{a - 5} - \\frac{a}{5 - a}$", "$1$"),
    (15, "$\\frac{2x}{x + 2} + \\frac{4}{x + 2}$", "$2$"),
    (16, "$\\frac{2c}{(2c + 1)^2} + \\frac{3c}{(2c + 1)^2}$", "$\\frac{5c}{(2c + 1)^2}$"),
    (17, "$\\frac{3}{r + 3} + \\frac{1}{3(r + 3)}$", "$\\frac{10}{3(r + 3)}$"),
    (18, "$\\frac{5u}{4(7 - 2v)} - \\frac{3u}{7 - 2v}$", "$\\frac{7u}{4(2v - 7)}$"),
    (19, "$\\frac{5}{3(7s - 6t)} - \\frac{7}{6t - 7s}$", "$\\frac{26}{3(7s - 6t)}$"),
    (20, "$\\frac{1}{3(a - b)} + \\frac{1}{4(b - a)}$", "$\\frac{1}{12(a - b)}$"),
    (21, "$\\frac{p}{3p + q} - \\frac{q}{6p + 2q}$", "$\\frac{2p - q}{2(3p + q)}$"),
    (22, "$\\frac{12x}{4x + 7} - \\frac{21}{-4x - 7}$", "$3$"),
    (23, "$\\frac{5c}{2c - 2d} + \\frac{4c}{3c - 3d}$", "$\\frac{23c}{6(c - d)}$"),
    (24, "$\\frac{3}{2a} - \\frac{2}{2a + b}$", "$\\frac{2a + 3b}{2a(2a + b)}$"),
    (25, "$\\frac{2c}{c + 2} + \\frac{2c}{2c - 3}$", "$\\frac{6c^2 - 2c}{(c + 2)(2c - 3)}$"),
    (26, "$\\frac{6}{2x - 7} - \\frac{5}{4 - 3x}$", "$\\frac{59 - 28x}{(2x - 7)(4 - 3x)}$"),
    (27, "$\\frac{5x - 8y}{5x + 8y} - 1$", "$-\\frac{16y}{5x + 8y}$"),
    (28, "$\\frac{4}{(m - 4)^2} - \\frac{m}{(4 - m)^2}$", "$\\frac{1}{4 - m}$"),
    (29, "$\\frac{3x}{x + 3} + \\frac{x}{(x + 3)^2}$", "$\\frac{3x^2 + 10x}{(x + 3)^2}$"),
    (30, "$\\frac{-k}{(3k - 4)^2} - \\frac{2}{4 - 3k}$", "$\\frac{5k - 8}{(3k - 4)^2}$"),
    (31, "$\\frac{x}{2x - y} + \\frac{5y}{6(y - 2x)} - \\frac{7x}{12y}$", "$\\frac{19xy - 10y^2 - 14x^2}{12y(2x - y)}$"),
    (32, "$\\frac{5x}{8x - 12y} + \\frac{4x^3}{3y^2(2x - 3y)} \\div \\frac{16x^3 - 24x^2y}{9y^3}$", "$\\frac{10x^2 - 9xy}{4(2x - 3y)^2}$"),
]
for num, expr, ans in ex1_4_items:
    cb.add(K, N, num, 22, f"Exercise 1.4 Q{num}", "short_answer", f"Simplify {expr}.", ans)

# ==================== 01.10 Exercise 1.5 (1 - 48) ====================
N = "01.10 Exercise 1.5"
K = "ex1_5"
cb.add(K, N, 1, 28, "Exercise 1.5 Q1", "short_answer",
       "Find the value of $t$ in $t = \\frac{3sr}{2}$ when $s = 12$ and $r = 5$.", "$90$")
cb.add(K, N, 2, 28, "Exercise 1.5 Q2", "short_answer",
       "Find the value of $K$ in $K = \\frac{x}{2p - q}$ when $x = 70$, $p = 3$ and $q = -4$.", "$7$")
ex1_5_items = [
    (3, 28, "$v = \\frac{d}{t}$", "d", "$d = vt$"),
    (4, 28, "$F = ma$", "a", "$a = \\frac{F}{m}$"),
    (5, 28, "$y = x - 7$", "x", "$x = y + 7$"),
    (6, 28, "$m + n = p$", "n", "$n = p - m$"),
    (7, 28, "$A = \\frac{bh}{2}$", "h", "$h = \\frac{2A}{b}$"),
    (8, 28, "$\\frac{I}{P} = \\frac{rT}{100}$", "T", "$T = \\frac{100I}{Pr}$"),
    (9, 28, "$3x + 2y = 0$", "x", "$x = -\\frac{2y}{3}$"),
    (10, 28, "$h = 8 - k$", "k", "$k = 8 - h$"),
    (11, 28, "$x - 3y - 8 = 0$", "y", "$y = \\frac{x - 8}{3}$"),
    (12, 28, "$y = mx + c$", "x", "$x = \\frac{y - c}{m}$"),
    (13, 28, "$z = y + \\frac{1}{x}$", "x", "$x = \\frac{1}{z - y}$"),
    (14, 28, "$z = 2x - 3y + 2z$", "y", "$y = \\frac{2x + z}{3}$"),
    (15, 28, "$4(3x - 7) = 5y$", "x", "$x = \\frac{5y + 28}{12}$"),
    (16, 28, "$c + 2 = 5(2d + 4)$", "d", "$d = \\frac{c - 18}{10}$"),
    (17, 29, "$L = k(9 - n)$", "n", "$n = 9 - \\frac{L}{k}$ (or $n = \\frac{9k - L}{k}$)"),
    (18, 29, "$A = \\frac{(3 + 2b)h}{2}$", "b", "$b = \\frac{2A - 3h}{2h}$"),
    (19, 29, "$\\frac{g}{2} = \\frac{h - 1}{3}$", "h", "$h = \\frac{3g}{2} + 1$"),
    (20, 29, "$T = a + (n - 1)d$", "n", "$n = \\frac{T - a}{d} + 1$"),
    (21, 29, "$s = ap - aq$", "a", "$a = \\frac{s}{p - q}$"),
    (22, 29, "$dh = 2h - 3d$", "h", "$h = \\frac{3d}{2 - d}$"),
    (23, 29, "$ch - \\frac{c}{b} = bh$", "h", "$h = \\frac{c}{b(c - b)}$"),
    (24, 29, "$P = 2ab + 3bc + ac$", "b", "$b = \\frac{P - ac}{2a + 3c}$"),
    (25, 29, "$\\frac{c}{x} + 3 = \\frac{d}{x}$", "x", "$x = \\frac{d - c}{3}$"),
    (26, 29, "$2(a + 3c) = cd$", "c", "$c = \\frac{2a}{d - 6}$"),
    (27, 29, "$p - q = 4(r - q)$", "q", "$q = \\frac{4r - p}{3}$"),
    (28, 29, "$xy = k(y - 2) - x$", "y", "$y = \\frac{2k + x}{k - x}$"),
]
for num, pg, eq, v, ans in ex1_5_items:
    cb.add(K, N, num, pg, f"Exercise 1.5 Q{num}", "short_answer", f"Make ${v}$ the subject of the formula {eq}.", ans)
cb.add(K, N, 29, 29, "Exercise 1.5 Q29", "short_answer",
       "Consider the formula $D = b^2 - 4ac$.\n(a) Express $a$ in terms of $b$, $c$ and $D$.\n(b) If $b = 7$, $c = 3$ and $D = 13$, find the value of $a$.",
       "(a) $a = \\frac{b^2 - D}{4c}$  (b) $3$")
cb.add(K, N, 30, 29, "Exercise 1.5 Q30", "short_answer",
       "The cost $\\$C$ of making $n$ badges is given by the formula $C = 25 + 2n$.\n(a) Make $n$ the subject of the formula.\n(b) Tony has $\\$47$. How many badges can he make?",
       "(a) $n = \\frac{C - 25}{2}$  (b) $11$")
cb.add(K, N, 31, 29, "Exercise 1.5 Q31", "short_answer",
       "Temperatures in degree Celsius ($c\\,^\\circ\\text{C}$) can be converted into temperatures in degree Fahrenheit ($f\\,^\\circ\\text{F}$) by the formula $f = \\frac{9}{5}c + 32$.\n(a) Make $c$ the subject of the formula.\n(b) If the temperature of a glass of water is $68^\\circ\\text{F}$, find its temperature in degree Celsius.",
       "(a) $c = \\frac{5(f - 32)}{9}$  (b) $20^\\circ\\text{C}$")
for num, pg, eq, v, ans in [
    (32, 29, "$\\frac{5c - 3d + 8}{d} = 4$", "d", "$d = \\frac{5c + 8}{7}$"),
    (33, 29, "$25t = 5(s + 8t - 6)$", "t", "$t = \\frac{6 - s}{3}$"),
    (34, 29, "$3(p + 2q) = p(p - q)$", "q", "$q = \\frac{p^2 - 3p}{6 + p}$"),
    (35, 29, "$M = \\frac{c}{c + 2d}$", "c", "$c = \\frac{2Md}{1 - M}$"),
    (36, 30, "$y = \\frac{a - 2}{a + 1}$", "a", "$a = \\frac{y + 2}{1 - y}$"),
    (37, 30, "$a = \\frac{b + s}{s} - 3$", "s", "$s = \\frac{b}{a + 2}$"),
    (38, 30, "$\\frac{a}{a + 2} = \\frac{b}{4b - 5}$", "a", "$a = \\frac{2b}{3b - 5}$"),
    (39, 30, "$\\frac{m + 2}{a} = \\frac{7 - 3m}{b}$", "m", "$m = \\frac{7a - 2b}{b + 3a}$"),
    (40, 30, "$z = \\frac{4}{x} + \\frac{5a}{2x}$", "x", "$x = \\frac{8 + 5a}{2z}$"),
    (41, 30, "$\\frac{z}{x} = \\frac{3}{y} - \\frac{5}{z}$", "y", "$y = \\frac{3xz}{z^2 + 5x}$"),
    (42, 30, "$\\frac{2}{x} + 3y = \\frac{5}{z}$", "x", "$x = \\frac{2z}{5 - 3yz}$"),
    (43, 30, "$\\frac{x}{2m} + \\frac{x}{n} = 3$", "x", "$x = \\frac{6mn}{n + 2m}$"),
    (44, 30, "$s = 2 - \\frac{t - 1}{t + 1}$", "t", "$t = \\frac{3 - s}{s - 1}$"),
    (45, 30, "$4 - \\frac{f}{e} = \\frac{7e - 2f}{5e}$", "e", "$e = \\frac{3f}{13}$"),
]:
    cb.add(K, N, num, pg, f"Exercise 1.5 Q{num}", "short_answer", f"Make ${v}$ the subject of the formula {eq}.", ans)
cb.add(K, N, 46, 30, "Exercise 1.5 Q46", "short_answer",
       "Consider the formula $2x + 3y = \\frac{6(4y - 5)}{7}$.\n(a) Make $y$ the subject of the formula.\n(b) If the value of $x$ is decreased by $3$, find the change in the value of $y$.",
       "(a) $y = \\frac{14x + 30}{3}$  (b) $-14$")
cb.add(K, N, 47, 30, "Exercise 1.5 Q47", "short_answer",
       "Suppose it takes $x$ hours and $y$ hours for Ann and Ben to make a cabinet respectively. If they work together, they can finish the same type of cabinet in $z$ hours. The relationship between $x$, $y$ and $z$ can be represented by the formula $\\frac{1}{z} = \\frac{1}{x} + \\frac{1}{y}$.\n(a) Express $x$ in terms of $y$ and $z$.\n(b) If Ben makes a cabinet in $4$ hours while Ann and Ben together make a cabinet in $3$ hours, how long does Ann take to make a cabinet alone?",
       "(a) $x = \\frac{yz}{y - z}$  (b) $12\\text{ hours}$")
cb.add(K, N, 48, 30, "Exercise 1.5 Q48", "short_answer",
       "In a test, all of the $25$ questions are multiple-choice questions. $4$ marks will be given for a correct answer. $2$ marks will be deducted for a wrong answer or an unanswered question. Let $C$ be the number of correct answers obtained by a candidate and $T$ marks be the result obtained by the candidate.\n"
       "(a) (i) Write down a formula to express $T$ in terms of $C$. (ii) Make $C$ the subject of the formula in (a)(i).\n"
       "(b) (i) Peter obtained $64$ marks in the test. How many questions did he answer correctly? (ii) Mary obtained more than $0$ marks. Find the minimum number of questions that she answered correctly.\n"
       "(c) Is it possible that a candidate obtained $80$ marks in the test? Explain your answer.",
       "(a) (i) $T = 4C - 2(25 - C)$ (or $T = 6C - 50$)  (ii) $C = \\frac{T + 50}{6}$  (b) (i) $19$  (ii) $9$  (c) No")

# ==================== 01.11 Chapter Quiz (1 - 9) ====================
N = "01.11 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 31, "Chapter Quiz Q1", "short_answer",
       "Determine whether the statement is true or false: $6x - 4xy$ can be factorized to $2x(3 - 2y)$.", "True")
cb.add(K, N, 2, 31, "Chapter Quiz Q2", "short_answer",
       "Determine whether the statement is true or false: $m$ is the subject of the formula $m = \\frac{n + 2}{m + n}$.", "False")
cb.add(K, N, 3, 31, "Chapter Quiz Q3", "single_choice",
       "Which of the following expressions have $y - z$ as a factor?\nI. $x(y - z) - y + z$\nII. $x(y - z) + 7(z - y)^2$\nIII. $y^2 - 2y + yz - 2z$",
       "A", options=["I and II only", "I and III only", "II and III only", "I, II and III"])
cb.add(K, N, 4, 31, "Chapter Quiz Q4", "single_choice",
       "$\\frac{c}{a - 3} + \\frac{2c}{3 - a} =$",
       "B", options=["$\\frac{c}{a - 3}$", "$\\frac{c}{3 - a}$", "$\\frac{3c}{a - 3}$", "$\\frac{3c}{3 - a}$"])
cb.add(K, N, 5, 31, "Chapter Quiz Q5", "single_choice",
       "If $h = 1 + \\frac{1}{k + 1}$, then $k =$",
       "B", options=["$\\frac{h - 2}{h - 1}$", "$\\frac{h - 2}{1 - h}$", "$\\frac{h + 2}{1 - h}$", "$\\frac{h + 2}{h + 1}$"])
cb.add(K, N, 6, 31, "Chapter Quiz Q6", "short_answer",
       "Factorize the following expressions.\n(a) $16a^4 - 8a^3 + 20a^2$\n(b) $-2c^2d^2 - 8cd - 5c^4d - 20c^3$",
       "(a) $4a^2(4a^2 - 2a + 5)$  (b) $-c(cd + 4)(2d + 5c^2)$")
cb.add(K, N, 7, 31, "Chapter Quiz Q7", "short_answer",
       "Simplify the following expressions.\n(a) $\\frac{20j^4k^4}{k^2} \\div \\frac{12j^2}{k}$\n(b) $\\frac{2y}{3x + 5} - \\frac{3y}{5 - 2x}$",
       "(a) $\\frac{5j^2k^3}{3}$  (b) $\\frac{5y + 13xy}{(3x + 5)(2x - 5)}$")
cb.add(K, N, 8, 31, "Chapter Quiz Q8", "short_answer",
       "In each of the following, make the letter in brackets the subject of the formula.\n(a) $d = b(c + 1) + 1 \\quad [c]$\n(b) $\\frac{1}{2m} = \\frac{1}{g} - \\frac{4}{3n} \\quad [g]$",
       "(a) $c = \\frac{d - 1}{b} - 1$  (b) $g = \\frac{6mn}{8m + 3n}$")
cb.add(K, N, 9, 31, "Chapter Quiz Q9", "short_answer",
       "Consider the formula $a = \\frac{3 - bc}{b - 5c}$.\n(a) Make $b$ the subject of the formula.\n(b) If $a = 3$ and $c = -7$, find the value of $b$.",
       "(a) $b = \\frac{3 + 5ac}{a + c}$  (b) $25.5$")

# ==================== 01.12 Revision Exercise 1 (1 - 74) ====================
N = "01.12 Revision Exercise 1"
K = "rev1"
for num, expr, ans in [
    (1, "$a^2 - 5a^2b$", "$a^2(1 - 5b)$"),
    (2, "$20st + 10st^3$", "$10st(2 + t^2)$"),
    (3, "$24b^2 + 16b^3 - 8b$", "$8b(3b + 2b^2 - 1)$"),
    (4, "$-6p^3q^2 - 14p^2q - 10p^4q^3$", "$-2p^2q(3pq + 7 + 5p^2q^2)$"),
    (5, "$6k(h - 3) - g(3 - h)$", "$(h - 3)(6k + g)$"),
    (6, "$12x(2y + 1) + 15x^2(2y + 1)$", "$3x(2y + 1)(4 + 5x)$"),
    (7, "$7p + 7q - py - qy$", "$(p + q)(7 - y)$"),
    (8, "$x - 3 - 4xy + 12y$", "$(x - 3)(1 - 4y)$"),
    (9, "$20u^3 - 12u^2v + 15uv - 9v^2$", "$(5u - 3v)(4u^2 + 3v)$"),
    (10, "$pqx + 2y - pqy - 2x$", "$(x - y)(pq - 2)$"),
    (11, "$-9m - 2m^2 + 9 + 2m^3$", "$(m - 1)(2m^2 - 9)$"),
    (12, "$6a^2b + 14a^2 + 28 + 12b$", "$2(3b + 7)(a^2 + 2)$"),
]:
    cb.add(K, N, num, 32, f"Revision Exercise 1 Q{num}", "short_answer", f"Factorize {expr}.", ans)
for num, expr, ans in [
    (13, "$\\frac{16hk^3}{8hk}$", "$2k^2$"),
    (14, "$\\frac{6(2 - 3x)}{9xy - 6y}$", "$-\\frac{2}{y}$"),
    (15, "$\\frac{24mn}{3m^2n + 6m^2n^2}$", "$\\frac{8}{m(1 + 2n)}$"),
    (16, "$\\frac{15p^2w^2 + 5p^2w}{4pw^2(3w + 1)}$", "$\\frac{5p}{4w}$"),
    (17, "$\\frac{14x^2}{6y^6} \\times \\frac{2y^3}{21x^3}$", "$\\frac{2}{9xy^3}$"),
    (18, "$\\frac{c^4}{3b + 9} \\times \\frac{b + 3}{2c^2}$", "$\\frac{c^2}{6}$"),
    (19, "$\\frac{m - n}{mn + n^2} \\div \\frac{n - m}{m^2 + mn}$", "$-\\frac{m}{n}$"),
    (20, "$\\frac{w + 3}{wt - 4w} \\div \\frac{3 + w}{16 - 4t}$", "$-\\frac{4}{w}$"),
    (21, "$\\frac{7}{5r} - \\frac{3}{4s}$", "$\\frac{28s - 15r}{20rs}$"),
    (22, "$\\frac{d}{6f} + \\frac{2}{3f}$", "$\\frac{d + 4}{6f}$"),
    (23, "$3 - \\frac{2m + 1}{m}$", "$\\frac{m - 1}{m}$"),
    (24, "$\\frac{2}{a - b} - \\frac{3}{b - a}$", "$\\frac{5}{a - b}$"),
    (25, "$\\frac{5x}{2x + 3} + \\frac{2x}{3(2x + 3)}$", "$\\frac{17x}{3(2x + 3)}$"),
    (26, "$\\frac{-2k}{k - 4} - \\frac{8}{4 - k}$", "$-2$"),
]:
    cb.add(K, N, num, 32, f"Revision Exercise 1 Q{num}", "short_answer", f"Simplify {expr}.", ans)
for num, eq, v, ans in [
    (27, "$a = 1 - \\frac{b}{3}$", "b", "$b = 3(1 - a)$ (or $b = 3 - 3a$)"),
    (28, "$P = \\frac{2R}{Q + 3}$", "Q", "$Q = \\frac{2R - 3P}{P}$"),
    (29, "$\\frac{h}{k} - 3 = g$", "k", "$k = \\frac{h}{g + 3}$"),
    (30, "$2(2p + r) = 4r + 3q$", "r", "$r = \\frac{4p - 3q}{2}$"),
    (31, "$7u = 2(3s - t + 2u)$", "u", "$u = \\frac{6s - 2t}{3}$"),
    (32, "$x(4 + y) = y(4 - x)$", "x", "$x = \\frac{2y}{2 + y}$"),
]:
    cb.add(K, N, num, 33, f"Revision Exercise 1 Q{num}", "short_answer", f"Make ${v}$ the subject of the formula {eq}.", ans)
cb.add(K, N, 33, 33, "Revision Exercise 1 Q33", "short_answer",
       "The area $A\\text{ cm}^2$ of a sector can be calculated by the formula $A = \\pi r^2 \\times \\frac{\\theta}{360^\\circ}$, where $r\\text{ cm}$ is the radius and $\\theta$ is the angle of the sector.\n(a) Make $\\theta$ the subject of the formula.\n(b) If the area and the radius of the sector are $30\\pi\\text{ cm}^2$ and $12\\text{ cm}$ respectively, find the angle of the sector.",
       "(a) $\\theta = \\frac{360^\\circ A}{\\pi r^2}$  (b) $75^\\circ$", figure="fig_rev1_q33.png")
for num, expr, ans in [
    (34, "$36pq(6r - 5) - 48p^2q(5 - 6r)$", "$12pq(6r - 5)(3 + 4p)$"),
    (35, "$15a^3(2a + 7b) + 9a^2(-2a - 7b)^2$", "$3a^2(2a + 7b)(11a + 21b)$"),
    (36, "$4d(c + d) - (d + c)(3c - 2d)$", "$3(c + d)(2d - c)$"),
    (37, "$h^2k + h(2h + 3k + 6)$", "$h(k + 2)(h + 3)$"),
    (38, "$a^2b^3 - 2ab^3c + 3a^2bc - 6abc^2$", "$ab(a - 2c)(b^2 + 3c)$"),
    (39, "$p^3q + pq^2 + p^2 - 2q^2 - 2p^2q + q$", "$(p^2 + q)(pq - 2q + 1)$"),
]:
    cb.add(K, N, num, 33, f"Revision Exercise 1 Q{num}", "short_answer", f"Factorize {expr}.", ans)
for num, expr, ans in [
    (40, "$\\frac{2x - 3y}{6ax - 6by + 4bx - 9ay}$", "$\\frac{1}{3a + 2b}$"),
    (41, "$\\frac{xy - z^2 + xz - yz}{(x - z)(x + y)}$", "$\\frac{y + z}{x + y}$"),
    (42, "$\\frac{2st - 4s}{t(2 - t)^2} \\div \\frac{4s(t + 2)}{t^3 - 2t^2}$", "$\\frac{t}{2(t + 2)}$"),
    (43, "$\\frac{m^2n}{6m + 3n} \\times \\frac{4m + 2n}{m - n} \\div \\frac{mn^2}{n - m}$", "$-\\frac{2m}{3n}$"),
    (44, "$\\frac{3h}{3h - k} - \\frac{2h}{7k - 21h}$", "$\\frac{23h}{7(3h - k)}$"),
    (45, "$\\frac{2k}{5h + k} + \\frac{10k}{h - 5k}$", "$\\frac{52hk}{(5h + k)(h - 5k)}$"),
    (46, "$\\frac{2y}{(y - 7)^2} - \\frac{14}{(7 - y)^2}$", "$\\frac{2}{y - 7}$"),
    (47, "$\\frac{5a + 9b}{(2b + 7a)^2} - \\frac{4}{7a + 2b}$", "$\\frac{b - 23a}{(7a + 2b)^2}$"),
    (48, "$\\frac{x}{2x - y} + \\frac{5y}{y - 2x} - 1$", "$\\frac{-x - 4y}{2x - y}$"),
    (49, "$\\frac{1}{2x} + \\frac{2x - 1}{6x - 4} \\div \\frac{x}{3x - 2}$", "$1$"),
]:
    cb.add(K, N, num, 33, f"Revision Exercise 1 Q{num}", "short_answer", f"Simplify {expr}.", ans)
for num, eq, v, ans in [
    (50, "$(b + 3)y = \\frac{bx + b}{c}$", "b", "$b = \\frac{3cy}{x + 1 - cy}$"),
    (51, "$\\frac{d - 4}{c - 4} = \\frac{b - d}{a - c}$", "c", "$c = \\frac{4a - 4b - ad + 4d}{4 - b}$"),
    (52, "$r + \\frac{q}{2p} = \\frac{2q}{p}$", "p", "$p = \\frac{3q}{2r}$"),
    (53, "$\\frac{1}{xyz} + \\frac{1}{z} = \\frac{1}{y}$", "x", "$x = \\frac{1}{z - y}$"),
]:
    cb.add(K, N, num, 34, f"Revision Exercise 1 Q{num}", "short_answer", f"Make ${v}$ the subject of the formula {eq}.", ans)
cb.add(K, N, 54, 34, "Revision Exercise 1 Q54", "short_answer",
       "It is given that $\\frac{1}{a} = h + k$ and $\\frac{1}{b} = h - k$. Express $a - b$ in terms of $h$ and $k$.",
       "$\\frac{2k}{(h + k)(k - h)}$")
cb.add(K, N, 55, 34, "Revision Exercise 1 Q55", "short_answer",
       "(a) Factorize $abc^2 - b^3c - a^3c + a^2b^2$.\n(b) Hence, factorize $(x - 2)(x + 2)x^2 - (x + 2)^3x - (x - 2)^3x + (x - 2)^2(x + 2)^2$.",
       "(a) $(ac - b^2)(bc - a^2)$  (b) $-4(3x + 2)(3x - 2)$")
cb.add(K, N, 56, 34, "Revision Exercise 1 Q56", "short_answer",
       "Consider the formula $\\frac{4}{a} = \\frac{7 + 2b}{1 + ab}$.\n(a) Make $a$ the subject of the formula.\n(b) Suppose $b < 3$. Someone claims that if the value of $b$ increases, then the value of $a$ will also increase. Do you agree? Explain your answer.",
       "(a) $a = \\frac{4}{7 - 2b}$  (b) Yes")
cb.add(K, N, 57, 34, "Revision Exercise 1 Q57", "short_answer",
       "The total time $t\\text{ s}$ taken for a ship to travel upstream with a speed of $u\\text{ m/s}$ and downstream with a speed of $v\\text{ m/s}$ once, between $2$ piers, is given by the formula $t = \\frac{d}{u} + \\frac{d}{v}$, where $d\\text{ m}$ is the distance between the piers.\n"
       "(a) (i) Make $u$ the subject of the formula. (ii) Make $v$ the subject of the formula.\n"
       "(b) The distance between the $2$ piers is $3\\text{ km}$. If the ship travels from one pier to another and back in $30$ minutes, and it travels upstream at $2\\text{ m/s}$, find its downstream speed.",
       "(a) (i) $u = \\frac{vd}{vt - d}$  (ii) $v = \\frac{ud}{ut - d}$  (b) $10\\text{ m/s}$", figure="fig_rev1_q57.png")
cb.add(K, N, 58, 34, "Revision Exercise 1 Q58", "short_answer",
       "The figure shows a hologram projector which consists of $4$ identical isosceles trapeziums. The upper base, the lower base and the height of each of the trapeziums are $a\\text{ cm}$, $b\\text{ cm}$ and $h\\text{ cm}$ respectively. Let $S\\text{ cm}^2$ be the total surface area of the hologram projector.\n"
       "(a) Express $S$ in terms of $a$, $b$ and $h$.\n(b) Make $b$ the subject of the formula in (a).\n(c) Helen makes a hologram projector for her mobile phone. The total surface area of the hologram projector is $49\\text{ cm}^2$. If the upper base and the height of each of the trapeziums are $1\\text{ cm}$ and $3.5\\text{ cm}$ respectively, find the lower base.",
       "(a) $S = 2h(a + b)$  (b) $b = \\frac{S}{2h} - a$  (c) $6\\text{ cm}$", figure="fig_rev1_q58.png")
cb.add(K, N, 59, 34, "Revision Exercise 1 Q59", "short_answer",
       "(a) Expand $(2p + 3q)^2$.\n(b) Hence, factorize $4p^2x - 8p^2y - 18q^2y + 9q^2x + 12pqx - 24pqy$.",
       "(a) $4p^2 + 12pq + 9q^2$  (b) $(x - 2y)(2p + 3q)^2$")
cb.add(K, N, 60, 35, "Revision Exercise 1 Q60", "short_answer",
       "The production cost $\\$C$ of each toy robot is given by the formula $C = \\frac{200}{n} + 25$, where $n$ is the number of toy robots produced. The selling price of each toy robot is $\\$S$, where $S > 25$. Suppose all produced toy robots are sold and a total profit $\\$P$ is made.\n"
       "(a) Express $P$ in terms of $n$ and $S$.\n(b) Make $n$ the subject of the formula in (a).\n"
       "(c) Suppose the selling price of each toy robot is $\\$82$. (i) Is it possible to make a total profit of $\\$2650$ by producing less than $55$ toy robots? Explain your answer. (ii) If the total profit is $\\$2650$, find the percentage profit. (Give the answer correct to $3$ significant figures.)",
       "(a) $P = \\left(S - \\frac{200}{n} - 25\\right)n$ (or $P = Sn - 200 - 25n$)  (b) $n = \\frac{P + 200}{S - 25}$  (c) (i) Yes  (ii) $183\\%$")
cb.add(K, N, 61, 35, "Revision Exercise 1 Q61", "single_choice",
       "Factorize $6x^3yz^3 - 12x^2yz$.", "C",
       options=["$6xyz(xz^2 - 2)$", "$x^2yz(xz^2 - 2)$", "$6x^2yz(xz^2 - 2)$", "$12x^3yz^3(xz^2 - 2)$"])
cb.add(K, N, 62, 35, "Revision Exercise 1 Q62", "single_choice",
       "Which of the following expressions does NOT have $3a - 2$ as a factor?", "B",
       options=["$9a^2 - 6a$", "$5(2a + 3) - 2(4 - a) + 1$", "$7(1 - a) - 5(2a - 1) - a$", "$(2 - 3a)^2 - b(2 - 3a)$"])
cb.add(K, N, 63, 35, "Revision Exercise 1 Q63", "single_choice",
       "Factorize $3xy - 6xz - 6y^2 + 12yz$.", "D",
       options=["$2(x - 2y)(y + 2z)$", "$2(x - 2y)(y - 2z)$", "$3(x - 2y)(y + 2z)$", "$3(x - 2y)(y - 2z)$"])
cb.add(K, N, 64, 35, "Revision Exercise 1 Q64", "single_choice",
       "Factorize $p^2 - pq - qr + pr - p + q$.", "C",
       options=["$(q - p)(p + r - 1)$", "$(q - p)(p - r - 1)$", "$(p - q)(p + r - 1)$", "$(p - q)(p - r - 1)$"])
cb.add(K, N, 65, 35, "Revision Exercise 1 Q65", "single_choice",
       "Simplify $\\frac{(2x - 4y)^2}{(4y - 8x)^2}$.", "A",
       options=["$\\frac{(x - 2y)^2}{4(2x - y)^2}$", "$\\frac{(x - 2y)^2}{2(2x - y)^2}$", "$\\frac{1}{4}$", "$\\frac{1}{2}$"])
cb.add(K, N, 66, 35, "Revision Exercise 1 Q66", "single_choice",
       "$\\frac{9q^2}{4p} \\div \\frac{3p^2q}{8p^2q^3} =$", "C",
       options=["$\\frac{6}{p}$", "$\\frac{27}{32p}$", "$\\frac{6q^4}{p}$", "$\\frac{6q^5}{p}$"])
cb.add(K, N, 67, 36, "Revision Exercise 1 Q67", "single_choice",
       "Simplify $\\frac{6a - b}{3a} + \\frac{a - 4b}{2b}$.", "B",
       options=["$\\frac{7a - 5b}{6ab}$", "$\\frac{3a^2 - 2b^2}{6ab}$", "$\\frac{3a^2 + 2b^2}{6ab}$", "$\\frac{18a^2 - ab + 8b^2}{6ab}$"])
cb.add(K, N, 68, 36, "Revision Exercise 1 Q68", "single_choice",
       "If $h = \\frac{(a + 1)k}{a - 1}$, then $a =$", "D",
       options=["$-\\frac{h + k}{h - k}$", "$-\\frac{h - k}{h + k}$", "$\\frac{h - k}{h + k}$", "$\\frac{h + k}{h - k}$"])
cb.add(K, N, 69, 36, "Revision Exercise 1 Q69", "single_choice",
       "If $x = z + 3$ and $(1 - z)y = z - 4$, then $x =$", "D",
       options=["$\\frac{y + 7}{y + 1}$", "$\\frac{4y - 1}{y + 1}$", "$\\frac{4y + 1}{y - 1}$", "$\\frac{4y + 7}{y + 1}$"])
cb.add(K, N, 70, 36, "Revision Exercise 1 Q70", "single_choice",
       "If $x = \\frac{1}{\\frac{2}{y} + \\frac{3}{z}}$, then $y =$", "D",
       options=["$\\frac{6x}{z}$", "$5x - z$", "$\\frac{3xz}{z - 2x}$", "$\\frac{2xz}{z - 3x}$"])
cb.add(K, N, 71, 36, "Revision Exercise 1 Q71", "short_answer",
       "Make $x$ the subject of the formula $c\\left(\\frac{x}{9} + 2\\right) = d\\left(\\frac{x}{9} - 2\\right)$.",
       "$x = \\frac{18c + 18d}{d - c}$")
cb.add(K, N, 72, 36, "Revision Exercise 1 Q72", "short_answer",
       "[Content masked in source PDF — Refer to HKDSE 2019 Paper 2 Q5]", "A")
cb.add(K, N, 73, 36, "Revision Exercise 1 Q73", "single_choice",
       "$\\frac{1}{5x - 2} - \\frac{1}{5x + 2} =$", "A",
       options=["$\\frac{4}{25x^2 - 4}$", "$\\frac{4}{4 - 25x^2}$", "$\\frac{10x}{25x^2 - 4}$", "$\\frac{10x}{4 - 25x^2}$"])
cb.add(K, N, 74, 36, "Revision Exercise 1 Q74", "single_choice",
       "If $\\frac{b}{y} = \\frac{a}{1 + y}$, then $y =$", "C",
       options=["$\\frac{a}{a + b}$", "$\\frac{a}{a - b}$", "$\\frac{b}{a - b}$", "$\\frac{b}{a + b}$"])

# ==================== 01.13 Investigation Task (1 - 5) ====================
N = "01.13 Investigation Task"
K = "inv1"
cb.add(K, N, 1, 37, "Investigation Task Q1", "short_answer",
       "Suppose that an ant crawls from point $A$ to point $B$, where $A$ and $B$ are $1\\text{ km}$ apart. In the 1st hour, it crawls $\\frac{1}{2}\\text{ km}$. In the 2nd hour, it crawls $\\frac{1}{3}$ of $\\frac{1}{2}\\text{ km}$. In the 3rd hour, it crawls $\\frac{1}{4}$ of $\\frac{1}{3}\\text{ km}$ and so on.\nComplete the table to show the distance (in km) the ant crawls in each hour: 3rd hour, $(n - 1)$th hour, $n$th hour.",
       "3rd hour: $\\frac{1}{3} \\times \\frac{1}{4}$, $(n - 1)$th hour: $\\frac{1}{n - 1} \\times \\frac{1}{n}$, $n$th hour: $\\frac{1}{n} \\times \\frac{1}{n + 1}$",
       figure="fig_inv1_ant.png")
cb.add(K, N, 2, 37, "Investigation Task Q2", "short_answer",
       "Complete the expression $(*)$ which represents the total distance (in km) the ant crawls in the first $n$ hours:\n$\\frac{1}{2} + \\frac{1}{2} \\times \\frac{1}{3} + \\underline{\\quad} + \\cdots + \\underline{\\quad} + \\underline{\\quad} \\quad (*)$",
       "$\\frac{1}{3} \\times \\frac{1}{4}, \\; \\frac{1}{n - 1} \\times \\frac{1}{n}, \\; \\frac{1}{n} \\times \\frac{1}{n + 1}$")
cb.add(K, N, 3, 37, "Investigation Task Q3", "short_answer",
       "Simplify $\\frac{1}{n} - \\frac{1}{n + 1}$.", "$\\frac{1}{n(n + 1)}$")
cb.add(K, N, 4, 37, "Investigation Task Q4", "short_answer",
       "Hence, simplify the expression $(*)$.", "$\\frac{n}{n + 1}$")
cb.add(K, N, 5, 37, "Investigation Task Q5", "short_answer",
       "Determine whether the ant can reach point $B$ eventually. Explain your answer.", "No")

cb.save("2A Chapter 1")
