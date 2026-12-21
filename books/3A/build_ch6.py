import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3A", "ch6", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3A", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Concept Check 1 Q1 (p321 = 6.14): cross-method fill-in-the-blank box (Steps 1, 2, 3)
    ("fig_cc1_1.png", 321, [124, 610, 612, 854]),
    # Exercise 6.3 Q1(a) (p324 = 6.17): cross-method fill-in-the-blank diagram
    ("fig_ex63_1.png", 324, [160, 462, 606, 548]),
    # Concept Check 2 Q1 (p326 = 6.19): cross-method fill-in-the-blank box (Steps 1, 2, 3, 4)
    ("fig_cc2_1.png", 326, [150, 642, 636, 916]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch6"))

cb = ChapterBuilder(
    6,
    "06 Chapter 6 More about Factorization",
    "ch6",
    book_prefix="3A",
    book_name="教图 创新数学【教材 英文版】 3A",
    source_pdf=PDF_PATH,
)

# ==================== 06.01 Review Quiz (1 - 5) ====================
N = "06.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 310, "Review Quiz 1", "single_choice",
       "$(4b + 7a)(7a - 4b) =$",
       "D",
       options=["$7a^2 - 4b^2$.", "$16b^2 - 49a^2$.", "$16b^2 + 49a^2$.", "$49a^2 - 16b^2$."],
       correct=4)
cb.add(K, N, 2, 310, "Review Quiz 2", "single_choice",
       "$(5c + 3)^2 =$",
       "B",
       options=["$25c^2 + 15c + 9$.", "$25c^2 + 30c + 9$.", "$5c^2 + 15c + 9$.", "$5c^2 + 30c + 9$."],
       correct=2)
cb.add(K, N, 3, 310, "Review Quiz 3", "multiple_choice",
       "Which of the following processes is/are factorization? (You may choose more than one answer.)",
       "B, D",
       options=[
           "$4(3m + 2n) \\to 12m + 8n$",
           "$5xz - x + 20yz - 4y \\to (x + 4y)(5z - 1)$",
           "$(a - 9b)(a + 9b) \\to a^2 - 81b^2$",
           "$9k^2 + 42k + 49 \\to (3k + 7)^2$",
       ],
       correct=[2, 4])
cb.add(K, N, 4, 311, "Review Quiz 4", "single_choice",
       "$3m^3n^2 - 5mn^2 - mn =$",
       "C",
       options=[
           "$mn(3mn - 5n - 1)$.",
           "$mn(3m^2 - 5n - 1)$.",
           "$mn(3m^2n - 5n - 1)$.",
           "$3mn(m^2n - 5n - 1)$.",
       ],
       correct=3)
cb.add(K, N, 5, 311, "Review Quiz 5", "single_choice",
       "$15pq + 8q - 20p - 6q^2 =$",
       "A",
       options=[
           "$(5p - 2q)(3q - 4)$.",
           "$(5p + 2q)(3q - 4)$.",
           "$(5p - 2q)(3q + 4)$.",
           "$(2q - 5p)(3q + 4)$.",
       ],
       correct=1)

# ==================== 06.02 Exercise 6.0 (1 - 4) ====================
N = "06.02 Exercise 6.0"
K = "ex6_0"
cb.add(K, N, 1, 311, "Ex 6.0 Q1", "short_answer",
       "Expand the following expressions.\n(a) $(2r - 9s)(9s + 2r)$\n(b) $(pq - 6)^2$\n(c) $3(x + 2y)^2$",
       "(a) $4r^2 - 81s^2$  (b) $p^2q^2 - 12pq + 36$  (c) $3x^2 + 12xy + 12y^2$")
cb.add(K, N, 2, 311, "Ex 6.0 Q2", "short_answer",
       "(a) Expand $(m - 3)(m + 2)$.\n(b) Hence, factorize $m^2 - m - 6$.",
       "(a) $m^2 - m - 6$  (b) $(m - 3)(m + 2)$")
cb.add(K, N, 3, 311, "Ex 6.0 Q3", "short_answer",
       "Factorize the following expressions.\n(a) $16y + 24x + 4$\n(b) $-8m^2 - m - 3mn$\n(c) $18a^2 - 27a^3 + 36a^2b$\n(d) $12ax + 9ay + 8bx + 6by$\n(e) $5xy + 6y - 10x^2 - 12x$\n(f) $4pq - 8p - 2 + q$",
       "(a) $4(4y + 6x + 1)$  (b) $-m(8m + 1 + 3n)$  (c) $9a^2(2 - 3a + 4b)$  (d) $(4x + 3y)(3a + 2b)$  (e) $(5x + 6)(y - 2x)$  (f) $(q - 2)(4p + 1)$")
cb.add(K, N, 4, 311, "Ex 6.0 Q4", "short_answer",
       "Factorize the following expressions.\n(a) $-6hk^2 - 3h^2k^2 - 15k$\n(b) $12a^3b - 14a^3b^2 - 8a^2b$\n(c) $5x(x - y) - 6(y - x)^2$\n(d) $8h^2 + 8hk - 12h - 12k$\n(e) $20m^3 - n^2 - 4mn + 5m^2n$\n(f) $px - 3py + qx - 3qy - 2rx + 6ry$",
       "(a) $-3k(2hk + h^2k + 5)$  (b) $2a^2b(6a - 7ab - 4)$  (c) $(x - y)(6y - x)$  (d) $4(2h - 3)(h + k)$  (e) $(4m + n)(5m^2 - n)$  (f) $(p + q - 2r)(x - 3y)$")

# ==================== 06.03 Quick Drill (1 - 2) ====================
N = "06.03 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 312, "Quick Drill 1", "short_answer",
       "Factorize $x^2 - 100$.",
       "$(x + 10)(x - 10)$")
cb.add(K, N, 2, 316, "Quick Drill 2", "short_answer",
       "Factorize $x^2 + 8x + 16$.",
       "$(x + 4)^2$")

# ==================== 06.04 Test Yourself (1 - 2) ====================
N = "06.04 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 312, "Test Yourself 1", "short_answer",
       "Factorize the following expressions.\n(a) $y^2 - 16$\n(b) $64 - v^2$",
       "(a) $(y + 4)(y - 4)$  (b) $(8 + v)(8 - v)$")
cb.add(K, N, 2, 316, "Test Yourself 2", "short_answer",
       "Factorize the following expressions.\n(a) $u^2 + 6u + 9$\n(b) $25v^2 - 10v + 1$",
       "(a) $(u + 3)^2$  (b) $(5v - 1)^2$")

# ==================== 06.05 Classwork (6.1 - 6.15) ====================
N = "06.05 Classwork"
K = "classwork"
cb.add(K, N, 1, 312, "Classwork 6.1", "short_answer",
       "Factorize $25x^2 - 81y^2$.",
       "$(5x + 9y)(5x - 9y)$")
cb.add(K, N, 2, 312, "Classwork 6.2", "short_answer",
       "Factorize the following expressions.\n(a) $7 - 7x^2$\n(b) $-12d^2 + 27c^2$",
       "(a) $7(1 + x)(1 - x)$  (b) $3(3c + 2d)(3c - 2d)$")
cb.add(K, N, 3, 313, "Classwork 6.3", "short_answer",
       "Factorize the following expressions.\n(a) $36 - (5c + 7d)^2$\n(b) $2(h + 3k)^2 - 8k^2$",
       "(a) $(6 + 5c + 7d)(6 - 5c - 7d)$  (b) $2(h + 5k)(h + k)$")
cb.add(K, N, 4, 313, "Classwork 6.4", "short_answer",
       "Factorize $x^4 - 256$.",
       "$(x^2 + 16)(x + 4)(x - 4)$")
cb.add(K, N, 5, 313, "Classwork 6.5", "short_answer",
       "(a) Factorize $16r - 32s$.\n(b) Hence, factorize $16r - 32s - rs^2 + 2s^3$.",
       "(a) $16(r - 2s)$  (b) $(r - 2s)(4 + s)(4 - s)$")
cb.add(K, N, 6, 316, "Classwork 6.6", "short_answer",
       "Factorize $36m^2 + 60mn + 25n^2$.",
       "$(6m + 5n)^2$")
cb.add(K, N, 7, 316, "Classwork 6.7", "short_answer",
       "Factorize the following expressions.\n(a) $4c^2 - 16cd + 16d^2$\n(b) $-20x^2 - 20xy - 5y^2$",
       "(a) $4(c - 2d)^2$  (b) $-5(2x + y)^2$")
cb.add(K, N, 8, 317, "Classwork 6.8", "short_answer",
       "Factorize $36 + 12(3x - 4y) + (3x - 4y)^2$.",
       "$(6 + 3x - 4y)^2$")
cb.add(K, N, 9, 317, "Classwork 6.9", "short_answer",
       "(a) Factorize $9h^2 - 30h + 25$.\n(b) Hence, factorize $9h^2 - 30h + 25 - 16k^2$.",
       "(a) $(3h - 5)^2$  (b) $(3h - 5 + 4k)(3h - 5 - 4k)$")
cb.add(K, N, 10, 322, "Classwork 6.10", "short_answer",
       "Factorize $x^2 - 9x + 14$.",
       "$(x - 2)(x - 7)$")
cb.add(K, N, 11, 322, "Classwork 6.11", "short_answer",
       "Factorize the following expressions.\n(a) $x^2 + 8x - 9$\n(b) $x^2 - x - 12$",
       "(a) $(x - 1)(x + 9)$  (b) $(x - 4)(x + 3)$")
cb.add(K, N, 12, 323, "Classwork 6.12", "short_answer",
       "Factorize the following expressions.\n(a) $-x^2 - 12x - 35$\n(b) $22x - 21 - x^2$",
       "(a) $-(x + 7)(x + 5)$  (b) $-(x - 21)(x - 1)$")
cb.add(K, N, 13, 327, "Classwork 6.13", "short_answer",
       "Factorize the following expressions.\n(a) $7x^2 + 41x - 6$\n(b) $9x^2 - 3x - 2$",
       "(a) $(7x - 1)(x + 6)$  (b) $(3x - 2)(3x + 1)$")
cb.add(K, N, 14, 327, "Classwork 6.14", "short_answer",
       "Factorize the following expressions.\n(a) $x^2 - 7xy + 6y^2$\n(b) $x^2 + 2xy - 15y^2$",
       "(a) $(x - 6y)(x - y)$  (b) $(x + 5y)(x - 3y)$")
cb.add(K, N, 15, 327, "Classwork 6.15", "short_answer",
       "Factorize $-55xy - 20y^2 - 30x^2$.",
       "$-5(3x + 4y)(2x + y)$")

# ==================== 06.06 Concept Check (1 - 2) ====================
N = "06.06 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 321, "Concept Check 1 Q1", "short_answer",
       "Complete the following to factorize $x^2 + 6x + 8$.\nObjective: Find the values of $p$ and $q$ such that $pq =$ ____ and $p + q =$ ____.",
       "$(x + 2)(x + 4)$",
       figure="fig_cc1_1.png")
cb.add(K, N, 2, 321, "Concept Check 1 Q2", "short_answer",
       "Factorize $x^2 + 11x + 10$.",
       "$(x + 1)(x + 10)$")
cb.add(K, N, 3, 326, "Concept Check 2 Q1", "short_answer",
       "Complete the following to factorize $4x^2 - 13x + 3$.",
       "$(4x - 1)(x - 3)$",
       figure="fig_cc2_1.png")
cb.add(K, N, 4, 326, "Concept Check 2 Q2", "short_answer",
       "Factorize $2x^2 + 7x + 5$.",
       "$(2x + 5)(x + 1)$")

# ==================== 06.07 Consolidation (1 - 4) ====================
N = "06.07 Consolidation"
K = "consolidation"
# Consolidation 1 (p314 = 6.7)
cb.add(K, N, 1, 314, "Consolidation 1 Q1", "short_answer",
       "Factorize $9x^2y^2 - 1$.",
       "$(3xy + 1)(3xy - 1)$")
cb.add(K, N, 2, 314, "Consolidation 1 Q2", "short_answer",
       "Factorize $-32h^2 + 18k^2$.",
       "$2(3k + 4h)(3k - 4h)$")
cb.add(K, N, 3, 314, "Consolidation 1 Q3", "short_answer",
       "Factorize $4x^2(z + 1) - 25(z + 1)$.",
       "$(z + 1)(2x + 5)(2x - 5)$")
cb.add(K, N, 4, 314, "Consolidation 1 Q4", "short_answer",
       "(a) Factorize $hk + 3k$.\n(b) Factorize $2h^2 - 18$.\n(c) Hence, factorize $2h^2 - 18 + hk + 3k$.",
       "(a) $k(h + 3)$  (b) $2(h + 3)(h - 3)$  (c) $(h + 3)(2h + k - 6)$")
# Consolidation 2 (p317 = 6.10)
cb.add(K, N, 5, 317, "Consolidation 2 Q1", "short_answer",
       "Factorize $4c^2d^2 + 36cd + 81$.",
       "$(2cd + 9)^2$")
cb.add(K, N, 6, 317, "Consolidation 2 Q2", "short_answer",
       "Factorize $-9h^2 - 25k^2 + 30hk$.",
       "$-(3h - 5k)^2$")
cb.add(K, N, 7, 317, "Consolidation 2 Q3", "short_answer",
       "Factorize $-3p^2 - 12pq - 12q^2$.",
       "$-3(p + 2q)^2$")
cb.add(K, N, 8, 317, "Consolidation 2 Q4", "short_answer",
       "Factorize $16x^2y - 40xy^2 + 25y^3$.",
       "$y(4x - 5y)^2$")
cb.add(K, N, 9, 317, "Consolidation 2 Q5", "short_answer",
       "Factorize $81 - 18(m - 2) + (m - 2)^2$.",
       "$(11 - m)^2$")
cb.add(K, N, 10, 317, "Consolidation 2 Q6", "short_answer",
       "(a) Factorize $25m^2 - 70mn + 49n^2$.\n(b) Factorize $15m - 21n$.\n(c) Hence, factorize $25m^2 - 70mn + 49n^2 + 15m - 21n$.",
       "(a) $(5m - 7n)^2$  (b) $3(5m - 7n)$  (c) $(5m - 7n)(5m - 7n + 3)$")
# Consolidation 3 (p324 = 6.17)
cb.add(K, N, 11, 324, "Consolidation 3 Q1", "short_answer",
       "Factorize $x^2 - 6x - 27$.",
       "$(x - 9)(x + 3)$")
cb.add(K, N, 12, 324, "Consolidation 3 Q2", "short_answer",
       "Factorize $-18 + a^2 + 7a$.",
       "$(a - 2)(a + 9)$")
cb.add(K, N, 13, 324, "Consolidation 3 Q3", "short_answer",
       "Factorize $-c^2 - 21c - 20$.",
       "$-(c + 1)(c + 20)$")
cb.add(K, N, 14, 324, "Consolidation 3 Q4", "short_answer",
       "(a) Factorize $m^2 - 10m + 9$.\n(b) Hence, factorize $2m^2 - 20m + 18$.",
       "(a) $(m - 9)(m - 1)$  (b) $2(m - 9)(m - 1)$")
cb.add(K, N, 15, 324, "Consolidation 3 Q5", "short_answer",
       "(a) Expand $r(r - 12)$.\n(b) Hence, factorize $r(r - 12) + 11$.",
       "(a) $r^2 - 12r$  (b) $(r - 11)(r - 1)$")
# Consolidation 4 (p328 = 6.21)
cb.add(K, N, 16, 328, "Consolidation 4 Q1", "short_answer",
       "Factorize $12h^2 - hk - k^2$.",
       "$(3h - k)(4h + k)$")
cb.add(K, N, 17, 328, "Consolidation 4 Q2", "short_answer",
       "Factorize $10u^2 + 21uv - 10v^2$.",
       "$(5u - 2v)(2u + 5v)$")
cb.add(K, N, 18, 328, "Consolidation 4 Q3", "short_answer",
       "Factorize $-17x + 15 + 2x^2$.",
       "$(2x - 15)(x - 1)$")
cb.add(K, N, 19, 328, "Consolidation 4 Q4", "short_answer",
       "Factorize $16p^2 + 68pq + 72q^2$.",
       "$4(p + 2q)(4p + 9q)$")
cb.add(K, N, 20, 328, "Consolidation 4 Q5", "short_answer",
       "Factorize $3y(y + 6) - 2(5y + 8)$.",
       "$(3y - 4)(y + 4)$")

# ==================== 06.08 Exercise 6.1 (1 - 43) ====================
N = "06.08 Exercise 6.1"
K = "ex6_1"
cb.add(K, N, 1, 314, "Ex 6.1 Q1", "short_answer",
       "Factorize the following expressions.\n(a) $x^2 - 2^2$\n(b) $11^2 - x^2$",
       "(a) $(x + 2)(x - 2)$  (b) $(11 + x)(11 - x)$")
cb.add(K, N, 2, 314, "Ex 6.1 Q2", "short_answer",
       "Determine whether each of the following expressions can be factorized by using the identity of the difference of two squares. (Yes / No)\n(a) $x^2 + 4$\n(b) $y^2 - 25$\n(c) $49p^2 - 16$\n(d) $-9 + m^2$",
       "(a) No  (b) Yes  (c) Yes  (d) Yes")
cb.add(K, N, 3, 314, "Ex 6.1 Q3", "short_answer",
       "Factorize the following expressions.\n(a) $x^2 - 25$\n(b) $x^2 - 81$",
       "(a) $(x + 5)(x - 5)$  (b) $(x + 9)(x - 9)$")
cb.add(K, N, 4, 314, "Ex 6.1 Q4", "short_answer",
       "Factorize the following expressions.\n(a) $1 - y^2$\n(b) $16 - y^2$",
       "(a) $(1 + y)(1 - y)$  (b) $(4 + y)(4 - y)$")
cb.add(K, N, 5, 314, "Ex 6.1 Q5", "short_answer",
       "Factorize $36t^2 - 25$.",
       "$(6t + 5)(6t - 5)$")
cb.add(K, N, 6, 314, "Ex 6.1 Q6", "short_answer",
       "Factorize $64 - 121h^2$.",
       "$(8 + 11h)(8 - 11h)$")
cb.add(K, N, 7, 314, "Ex 6.1 Q7", "short_answer",
       "Factorize $25a^2 - 1$.",
       "$(5a + 1)(5a - 1)$")
cb.add(K, N, 8, 314, "Ex 6.1 Q8", "short_answer",
       "Factorize $1 - 16b^2$.",
       "$(1 + 4b)(1 - 4b)$")
cb.add(K, N, 9, 314, "Ex 6.1 Q9", "short_answer",
       "Factorize $4p^2 - q^2$.",
       "$(2p + q)(2p - q)$")
cb.add(K, N, 10, 314, "Ex 6.1 Q10", "short_answer",
       "Factorize $49m^2 - 9n^2$.",
       "$(7m + 3n)(7m - 3n)$")
cb.add(K, N, 11, 314, "Ex 6.1 Q11", "short_answer",
       "Factorize $169c^2 - 144d^2$.",
       "$(13c + 12d)(13c - 12d)$")
cb.add(K, N, 12, 314, "Ex 6.1 Q12", "short_answer",
       "Factorize $121 - 16x^2y^2$.",
       "$(11 + 4xy)(11 - 4xy)$")
cb.add(K, N, 13, 314, "Ex 6.1 Q13", "short_answer",
       "Factorize $-400 + x^2$.",
       "$(x + 20)(x - 20)$")
cb.add(K, N, 14, 314, "Ex 6.1 Q14", "short_answer",
       "Factorize $-81q^2 + 16p^2$.",
       "$(4p + 9q)(4p - 9q)$")
cb.add(K, N, 15, 315, "Ex 6.1 Q15", "short_answer",
       "Factorize $2x^2 - 18$.",
       "$2(x + 3)(x - 3)$")
cb.add(K, N, 16, 315, "Ex 6.1 Q16", "short_answer",
       "Factorize $12 - 27y^2$.",
       "$3(2 + 3y)(2 - 3y)$")
cb.add(K, N, 17, 315, "Ex 6.1 Q17", "short_answer",
       "Factorize $10y^2 - 250$.",
       "$10(y + 5)(y - 5)$")
cb.add(K, N, 18, 315, "Ex 6.1 Q18", "short_answer",
       "Factorize $9m^2 - 144n^2$.",
       "$9(m + 4n)(m - 4n)$")
cb.add(K, N, 19, 315, "Ex 6.1 Q19", "short_answer",
       "Factorize $-7 + 343v^2$.",
       "$7(7v + 1)(7v - 1)$")
cb.add(K, N, 20, 315, "Ex 6.1 Q20", "short_answer",
       "Factorize $x^3 - 4x$.",
       "$x(x + 2)(x - 2)$")
cb.add(K, N, 21, 315, "Ex 6.1 Q21", "short_answer",
       "Factorize $2y^2 - 18y^4$.",
       "$2y^2(1 + 3y)(1 - 3y)$")
cb.add(K, N, 22, 315, "Ex 6.1 Q22", "short_answer",
       "Factorize $xy^2 - 16x$.",
       "$x(y + 4)(y - 4)$")
cb.add(K, N, 23, 315, "Ex 6.1 Q23", "short_answer",
       "Factorize $x - 4x^3y^2$.",
       "$x(1 + 2xy)(1 - 2xy)$")
cb.add(K, N, 24, 315, "Ex 6.1 Q24", "short_answer",
       "Factorize $48r^2s^2 - 300s^2$.",
       "$12s^2(2r + 5)(2r - 5)$")
cb.add(K, N, 25, 315, "Ex 6.1 Q25", "short_answer",
       "Factorize $48p^4q - 75p^2q^3$.",
       "$3p^2q(4p + 5q)(4p - 5q)$")
cb.add(K, N, 26, 315, "Ex 6.1 Q26", "short_answer",
       "Factorize $-98x^3y^2 + 18x^5y^4$.",
       "$2x^3y^2(3xy + 7)(3xy - 7)$")
cb.add(K, N, 27, 315, "Ex 6.1 Q27", "short_answer",
       "Factorize $v^2(8u - 1) - 4(8u - 1)$.",
       "$(8u - 1)(v + 2)(v - 2)$")
cb.add(K, N, 28, 315, "Ex 6.1 Q28", "short_answer",
       "Factorize $27a^2(3b - c) + 3(c - 3b)$.",
       "$3(3b - c)(3a - 1)(3a + 1)$")
cb.add(K, N, 29, 315, "Ex 6.1 Q29", "short_answer",
       "Factorize $(5c + d)^2 - 64$.",
       "$(5c + d + 8)(5c + d - 8)$")
cb.add(K, N, 30, 315, "Ex 6.1 Q30", "short_answer",
       "Factorize $81y^2 - (3y - 7x)^2$.",
       "$(12y - 7x)(6y + 7x)$")
cb.add(K, N, 31, 315, "Ex 6.1 Q31", "short_answer",
       "Factorize $12h^2 - 3(k - 7)^2$.",
       "$3(2h - k + 7)(2h + k - 7)$")
cb.add(K, N, 32, 315, "Ex 6.1 Q32", "short_answer",
       "Factorize $5y(4x - 1)^2 - 20y$.",
       "$5y(4x - 3)(4x + 1)$")
cb.add(K, N, 33, 315, "Ex 6.1 Q33", "short_answer",
       "Factorize $(8 - 3z)^2 - (1 - 5z)^2$.",
       "$(9 - 8z)(7 + 2z)$")
cb.add(K, N, 34, 315, "Ex 6.1 Q34", "short_answer",
       "Factorize $25r^2(2p - 3q) + 16s^2(3q - 2p)$.",
       "$(2p - 3q)(5r + 4s)(5r - 4s)$")
cb.add(K, N, 35, 315, "Ex 6.1 Q35", "short_answer",
       "Factorize $16h^4 - k^4$.",
       "$(4h^2 + k^2)(2h + k)(2h - k)$")
cb.add(K, N, 36, 315, "Ex 6.1 Q36", "short_answer",
       "Factorize $81r^4 - 625s^4$.",
       "$(9r^2 + 25s^2)(3r + 5s)(3r - 5s)$")
cb.add(K, N, 37, 315, "Ex 6.1 Q37", "short_answer",
       "(a) Factorize $4x^2 - 12x^2y$.\n(b) Hence, factorize $4x^2 - 12x^2y - y^2 + 3y^3$.",
       "(a) $4x^2(1 - 3y)$  (b) $(1 - 3y)(2x + y)(2x - y)$")
cb.add(K, N, 38, 315, "Ex 6.1 Q38", "short_answer",
       "(a) Factorize $h^2k - h^2j + 5h^2$.\n(b) Hence, factorize $h^2k - h^2j + 5h^2 - k + j - 5$.",
       "(a) $h^2(k - j + 5)$  (b) $(k - j + 5)(h + 1)(h - 1)$")
cb.add(K, N, 39, 315, "Ex 6.1 Q39", "short_answer",
       "(a) Factorize $3x^2 - 12y^2$.\n(b) Hence, factorize $3x^2 - 12y^2 - 2x + 4y$.",
       "(a) $3(x + 2y)(x - 2y)$  (b) $(x - 2y)(3x + 6y - 2)$")
cb.add(K, N, 40, 315, "Ex 6.1 Q40", "short_answer",
       "Factorize $p^2 - q^2 + 7p - 7q$.",
       "$(p - q)(p + q + 7)$")
cb.add(K, N, 41, 315, "Ex 6.1 Q41", "short_answer",
       "Factorize $9h^2 - 6h - 4k^2 + 4k$.",
       "$(3h - 2k)(3h + 2k - 2)$")
cb.add(K, N, 42, 315, "Ex 6.1 Q42", "short_answer",
       "Factorize $256u^4 - 81v^4 + 64u^2 - 36v^2$.",
       "$(4u + 3v)(4u - 3v)(16u^2 + 9v^2 + 4)$")
cb.add(K, N, 43, 315, "Ex 6.1 Q43", "short_answer",
       "(a) Factorize $x^3 - x^2y$.\n(b) Hence, factorize $x^3 - y^3$.",
       "(a) $x^2(x - y)$  (b) $(x - y)(x^2 + xy + y^2)$")

# ==================== 06.09 Exercise 6.2 (1 - 42) ====================
N = "06.09 Exercise 6.2"
K = "ex6_2"
cb.add(K, N, 1, 318, "Ex 6.2 Q1", "short_answer",
       "Factorize the following expressions.\n(a) $x^2 - 2(x)(5) + 5^2$\n(b) $h^2 + 2(h)(12) + 12^2$",
       "(a) $(x - 5)^2$  (b) $(h + 12)^2$")
cb.add(K, N, 2, 318, "Ex 6.2 Q2", "short_answer",
       "Determine whether each of the following expressions can be factorized by using the identities of the perfect square. (Yes / No)\n(a) $x^2 + 2x + 4$\n(b) $m^2 + 6mn - 9n^2$\n(c) $4y^2 + 36y + 81$\n(d) $25p^2 - 60q + 36q^2$",
       "(a) No  (b) No  (c) Yes  (d) No")
cb.add(K, N, 3, 318, "Ex 6.2 Q3", "short_answer",
       "Factorize the following expressions.\n(a) $a^2 + 14a + 49$\n(b) $r^2 - 16r + 64$",
       "(a) $(a + 7)^2$  (b) $(r - 8)^2$")
cb.add(K, N, 4, 318, "Ex 6.2 Q4", "short_answer",
       "Factorize the following expressions.\n(a) $81 - 18h + h^2$\n(b) $100 + 20x + x^2$",
       "(a) $(9 - h)^2$  (b) $(10 + x)^2$")
cb.add(K, N, 5, 318, "Ex 6.2 Q5", "short_answer",
       "Factorize $9y^2 + 6y + 1$.",
       "$(3y + 1)^2$")
cb.add(K, N, 6, 318, "Ex 6.2 Q6", "short_answer",
       "Factorize $16z^2 - 8z + 1$.",
       "$(4z - 1)^2$")
cb.add(K, N, 7, 318, "Ex 6.2 Q7", "short_answer",
       "Factorize $9c^2 + 12c + 4$.",
       "$(3c + 2)^2$")
cb.add(K, N, 8, 318, "Ex 6.2 Q8", "short_answer",
       "Factorize $25 - 40d + 16d^2$.",
       "$(5 - 4d)^2$")
cb.add(K, N, 9, 318, "Ex 6.2 Q9", "short_answer",
       "Factorize $m^2 + 4mn + 4n^2$.",
       "$(m + 2n)^2$")
cb.add(K, N, 10, 318, "Ex 6.2 Q10", "short_answer",
       "Factorize $36c^2 - 12cd + d^2$.",
       "$(6c - d)^2$")
cb.add(K, N, 11, 318, "Ex 6.2 Q11", "short_answer",
       "Factorize $64s^2 + 80st + 25t^2$.",
       "$(8s + 5t)^2$")
cb.add(K, N, 12, 318, "Ex 6.2 Q12", "short_answer",
       "Factorize $49m^2n^2 + 140mn + 100$.",
       "$(7mn + 10)^2$")
cb.add(K, N, 13, 318, "Ex 6.2 Q13", "short_answer",
       "Factorize $49f^2 + 16 - 56f$.",
       "$(7f - 4)^2$")
cb.add(K, N, 14, 318, "Ex 6.2 Q14", "short_answer",
       "Factorize $-30yz + 9y^2 + 25z^2$.",
       "$(3y - 5z)^2$")
cb.add(K, N, 15, 318, "Ex 6.2 Q15", "short_answer",
       "Factorize $3z^2 - 12z + 12$.",
       "$3(z - 2)^2$")
cb.add(K, N, 16, 318, "Ex 6.2 Q16", "short_answer",
       "Factorize $8z^2 + 24z + 18$.",
       "$2(2z + 3)^2$")
cb.add(K, N, 17, 318, "Ex 6.2 Q17", "short_answer",
       "Factorize $112p^2 - 56pq + 7q^2$.",
       "$7(4p - q)^2$")
cb.add(K, N, 18, 318, "Ex 6.2 Q18", "short_answer",
       "Factorize $32x^2 + 32xy + 8y^2$.",
       "$8(2x + y)^2$")
cb.add(K, N, 19, 318, "Ex 6.2 Q19", "short_answer",
       "Factorize $500u^2 + 5v^2 - 100uv$.",
       "$5(10u - v)^2$")
cb.add(K, N, 20, 318, "Ex 6.2 Q20", "short_answer",
       "Factorize $-16q^2 + 8q - 1$.",
       "$-(4q - 1)^2$")
cb.add(K, N, 21, 318, "Ex 6.2 Q21", "short_answer",
       "Factorize $-64x^2 + 96xy - 36y^2$.",
       "$-4(4x - 3y)^2$")
cb.add(K, N, 22, 318, "Ex 6.2 Q22", "short_answer",
       "Factorize $9mn^2 - 30mn + 25m$.",
       "$m(3n - 5)^2$")
cb.add(K, N, 23, 318, "Ex 6.2 Q23", "short_answer",
       "Factorize $2p^3 + 12p^2q + 18pq^2$.",
       "$2p(p + 3q)^2$")
cb.add(K, N, 24, 318, "Ex 6.2 Q24", "short_answer",
       "Factorize $25x^3y - 10x^2y^2 + xy^3$.",
       "$xy(5x - y)^2$")
cb.add(K, N, 25, 319, "Ex 6.2 Q25", "short_answer",
       "(a) Factorize $p^2 + 12pq + 36q^2$.\n(b) Hence, factorize $(m - 3)^2 + 12n(m - 3) + 36n^2$.",
       "(a) $(p + 6q)^2$  (b) $(m - 3 + 6n)^2$")
cb.add(K, N, 26, 319, "Ex 6.2 Q26", "short_answer",
       "Factorize $(h + k)^2 - 8(h + k) + 16$.",
       "$(h + k - 4)^2$")
cb.add(K, N, 27, 319, "Ex 6.2 Q27", "short_answer",
       "Factorize $9(2x - y)^2 + 30(2x - y) + 25$.",
       "$(6x - 3y + 5)^2$")
cb.add(K, N, 28, 319, "Ex 6.2 Q28", "short_answer",
       "Factorize $49 - 56(x - 3) + 16(x - 3)^2$.",
       "$(19 - 4x)^2$")
cb.add(K, N, 29, 319, "Ex 6.2 Q29", "short_answer",
       "Factorize $4(3x - 5)^2 + 12x(3x - 5) + 9x^2$.",
       "$(9x - 10)^2$")
cb.add(K, N, 30, 319, "Ex 6.2 Q30", "short_answer",
       "(a) Factorize $9x^2 + 48xy + 64y^2$.\n(b) Hence, factorize $9x^2 + 48xy + 64y^2 - 12x - 32y$.",
       "(a) $(3x + 8y)^2$  (b) $(3x + 8y)(3x + 8y - 4)$")
cb.add(K, N, 31, 319, "Ex 6.2 Q31", "short_answer",
       "Factorize $x^2 + 2xy + y^2 + 3x + 3y$.",
       "$(x + y)(x + y + 3)$")
cb.add(K, N, 32, 319, "Ex 6.2 Q32", "short_answer",
       "Factorize $10s - 2t - 25s^2 + 10st - t^2$.",
       "$(5s - t)(2 - 5s + t)$")
cb.add(K, N, 33, 319, "Ex 6.2 Q33", "short_answer",
       "(a) Factorize $4c^2 - 28cd + 49d^2$.\n(b) Hence, factorize $4c^2 - 28cd + 49d^2 - 100e^2$.",
       "(a) $(2c - 7d)^2$  (b) $(2c - 7d + 10e)(2c - 7d - 10e)$")
cb.add(K, N, 34, 319, "Ex 6.2 Q34", "short_answer",
       "Factorize $x^2 + 6xy + 9y^2 - 81$.",
       "$(x + 3y + 9)(x + 3y - 9)$")
cb.add(K, N, 35, 319, "Ex 6.2 Q35", "short_answer",
       "Factorize $64 - 25s^2 + 70st - 49t^2$.",
       "$(8 + 5s - 7t)(8 - 5s + 7t)$")
cb.add(K, N, 36, 319, "Ex 6.2 Q36", "short_answer",
       "Factorize $50p^2 - 120pq + 72q^2 - 8r^2$.",
       "$2(5p - 6q + 2r)(5p - 6q - 2r)$")
cb.add(K, N, 37, 319, "Ex 6.2 Q37", "short_answer",
       "Factorize $4a^2 + 169b^2 - 25c^2 - 52ab$.",
       "$(2a - 13b + 5c)(2a - 13b - 5c)$")
cb.add(K, N, 38, 319, "Ex 6.2 Q38", "short_answer",
       "Factorize $3x(27x - 24) + 16$.",
       "$(9x - 4)^2$")
cb.add(K, N, 39, 319, "Ex 6.2 Q39", "short_answer",
       "Factorize $8k^2 + 5(8hk + 10h^2)$.",
       "$2(5h + 2k)^2$")
cb.add(K, N, 40, 319, "Ex 6.2 Q40", "short_answer",
       "Factorize $16x^4 - 72x^2 + 81$.",
       "$(2x + 3)^2(2x - 3)^2$")
cb.add(K, N, 41, 319, "Ex 6.2 Q41", "short_answer",
       "Factorize $(p + 3q)^2 - 6(p + 3q)(2p - q) + 9(-2p + q)^2$.",
       "$(6q - 5p)^2$")
cb.add(K, N, 42, 319, "Ex 6.2 Q42", "short_answer",
       "Factorize $25a^2 - 20ab + 4b^2 - 9c^2 + 42c - 49$.",
       "$(5a - 2b + 3c - 7)(5a - 2b - 3c + 7)$")

# ==================== 06.10 Exercise 6.3 (1 - 32) ====================
N = "06.10 Exercise 6.3"
K = "ex6_3"
cb.add(K, N, 1, 324, "Ex 6.3 Q1", "short_answer",
       "(a) Fill in the blanks.\n(b) Hence, factorize the following expressions:\n(i) $x^2 + 27x + 26$\n(ii) $x^2 - 15x + 26$\n(iii) $x^2 + 15x + 26$",
       "(a) $+27x, +2x + 13x = +15x, -x - 26x = -27x, -2x - 13x = -15x$  (b) (i) $(x + 1)(x + 26)$  (ii) $(x - 2)(x - 13)$  (iii) $(x + 2)(x + 13)$",
       figure="fig_ex63_1.png")
cb.add(K, N, 2, 324, "Ex 6.3 Q2", "short_answer",
       "Factorize $x^2 + 6x + 5$.",
       "$(x + 1)(x + 5)$")
cb.add(K, N, 3, 324, "Ex 6.3 Q3", "short_answer",
       "Factorize $y^2 + 8y + 7$.",
       "$(y + 1)(y + 7)$")
cb.add(K, N, 4, 324, "Ex 6.3 Q4", "short_answer",
       "Factorize $f^2 + 9f + 14$.",
       "$(f + 2)(f + 7)$")
cb.add(K, N, 5, 324, "Ex 6.3 Q5", "short_answer",
       "Factorize $t^2 - 5t + 4$.",
       "$(t - 1)(t - 4)$")
cb.add(K, N, 6, 324, "Ex 6.3 Q6", "short_answer",
       "Factorize $a^2 - 7a + 10$.",
       "$(a - 2)(a - 5)$")
cb.add(K, N, 7, 324, "Ex 6.3 Q7", "short_answer",
       "Factorize $g^2 - 7g + 12$.",
       "$(g - 3)(g - 4)$")
cb.add(K, N, 8, 324, "Ex 6.3 Q8", "short_answer",
       "Factorize $p^2 + 2p - 3$.",
       "$(p - 1)(p + 3)$")
cb.add(K, N, 9, 324, "Ex 6.3 Q9", "short_answer",
       "Factorize $n^2 + 5n - 6$.",
       "$(n - 1)(n + 6)$")
cb.add(K, N, 10, 324, "Ex 6.3 Q10", "short_answer",
       "Factorize $c^2 + 6c - 16$.",
       "$(c - 2)(c + 8)$")
cb.add(K, N, 11, 324, "Ex 6.3 Q11", "short_answer",
       "Factorize $k^2 - 2k - 8$.",
       "$(k - 4)(k + 2)$")
cb.add(K, N, 12, 324, "Ex 6.3 Q12", "short_answer",
       "Factorize $m^2 - 8m - 9$.",
       "$(m - 9)(m + 1)$")
cb.add(K, N, 13, 324, "Ex 6.3 Q13", "short_answer",
       "Factorize $r^2 - 14r - 15$.",
       "$(r - 15)(r + 1)$")
cb.add(K, N, 14, 325, "Ex 6.3 Q14", "short_answer",
       "Factorize $z^2 - 11 - 10z$.",
       "$(z - 11)(z + 1)$")
cb.add(K, N, 15, 325, "Ex 6.3 Q15", "short_answer",
       "Factorize $18 + d^2 + 11d$.",
       "$(d + 2)(d + 9)$")
cb.add(K, N, 16, 325, "Ex 6.3 Q16", "short_answer",
       "Factorize $-10h + h^2 + 24$.",
       "$(h - 6)(h - 4)$")
cb.add(K, N, 17, 325, "Ex 6.3 Q17", "short_answer",
       "Factorize $-20 + j^2 + 8j$.",
       "$(j - 2)(j + 10)$")
cb.add(K, N, 18, 325, "Ex 6.3 Q18", "short_answer",
       "Factorize $-c^2 - 3c + 4$.",
       "$-(c - 1)(c + 4)$")
cb.add(K, N, 19, 325, "Ex 6.3 Q19", "short_answer",
       "Factorize $-u^2 + 11u - 10$.",
       "$-(u - 10)(u - 1)$")
cb.add(K, N, 20, 325, "Ex 6.3 Q20", "short_answer",
       "Factorize $15 - x^2 - 2x$.",
       "$-(x - 3)(x + 5)$")
cb.add(K, N, 21, 325, "Ex 6.3 Q21", "short_answer",
       "Factorize $12e - 32 - e^2$.",
       "$-(e - 8)(e - 4)$")
cb.add(K, N, 22, 325, "Ex 6.3 Q22", "short_answer",
       "(a) Factorize $m^2 - 11m - 12$.\n(b) Hence, factorize $3m^2 - 33m - 36$.",
       "(a) $(m - 12)(m + 1)$  (b) $3(m - 12)(m + 1)$")
cb.add(K, N, 23, 325, "Ex 6.3 Q23", "short_answer",
       "(a) Factorize $x^2 - x - 20$.\n(b) Hence, factorize $-4x^2 + 4x + 80$.",
       "(a) $(x - 5)(x + 4)$  (b) $-4(x - 5)(x + 4)$")
cb.add(K, N, 24, 325, "Ex 6.3 Q24", "short_answer",
       "(a) Factorize $s^2 + 10s + 21$.\n(b) Hence, factorize $s^2t + 10st + 21t$.",
       "(a) $(s + 3)(s + 7)$  (b) $t(s + 3)(s + 7)$")
cb.add(K, N, 25, 325, "Ex 6.3 Q25", "short_answer",
       "(a) Factorize $h^2 - 15h + 56$.\n(b) Hence, factorize $(k + 2)^2 - 15(k + 2) + 56$.",
       "(a) $(h - 8)(h - 7)$  (b) $(k - 6)(k - 5)$")
cb.add(K, N, 26, 325, "Ex 6.3 Q26", "short_answer",
       "(a) Factorize $r^2 + 19r + 48$.\n(b) Hence, factorize $(2u - 3)^2 + 19(2u - 3) + 48$.",
       "(a) $(r + 3)(r + 16)$  (b) $2u(2u + 13)$")
cb.add(K, N, 27, 325, "Ex 6.3 Q27", "short_answer",
       "Factorize $y^2 + 2(4y + 6)$.",
       "$(y + 2)(y + 6)$")
cb.add(K, N, 28, 325, "Ex 6.3 Q28", "short_answer",
       "Factorize $t(t - 2) - 3(3t - 8)$.",
       "$(t - 3)(t - 8)$")
cb.add(K, N, 29, 325, "Ex 6.3 Q29", "short_answer",
       "Factorize $(p + 3)(p - 1) - 4p$.",
       "$(p - 3)(p + 1)$")
cb.add(K, N, 30, 325, "Ex 6.3 Q30", "short_answer",
       "Factorize $h - (h - 6)^2$.",
       "$-(h - 4)(h - 9)$")
cb.add(K, N, 31, 325, "Ex 6.3 Q31", "short_answer",
       "(a) Factorize $p^2 + 4p - 21$.\n(b) Hence, factorize $p^2 + 4p - 21 - 5(p + 7)$.",
       "(a) $(p - 3)(p + 7)$  (b) $(p - 8)(p + 7)$")
cb.add(K, N, 32, 325, "Ex 6.3 Q32", "short_answer",
       "(a) Factorize $y^2 - 9$.\n(b) Hence, factorize $m^4 - 8m^2 - 9$.",
       "(a) $(y + 3)(y - 3)$  (b) $(m + 3)(m - 3)(m^2 + 1)$")

# ==================== 06.11 Exercise 6.4 (1 - 55) ====================
N = "06.11 Exercise 6.4"
K = "ex6_4"
cb.add(K, N, 1, 328, "Ex 6.4 Q1", "short_answer",
       "Factorize $2x^2 + 3x + 1$.",
       "$(x + 1)(2x + 1)$")
cb.add(K, N, 2, 328, "Ex 6.4 Q2", "short_answer",
       "Factorize $6y^2 - 5y + 1$.",
       "$(3y - 1)(2y - 1)$")
cb.add(K, N, 3, 328, "Ex 6.4 Q3", "short_answer",
       "Factorize $9x^2 + 10xy + y^2$.",
       "$(x + y)(9x + y)$")
cb.add(K, N, 4, 328, "Ex 6.4 Q4", "short_answer",
       "Factorize $4a^2 - 3a - 1$.",
       "$(4a + 1)(a - 1)$")
cb.add(K, N, 5, 328, "Ex 6.4 Q5", "short_answer",
       "Factorize $3b^2 - 7b + 2$.",
       "$(3b - 1)(b - 2)$")
cb.add(K, N, 6, 328, "Ex 6.4 Q6", "short_answer",
       "Factorize $7c^2 + 22c + 3$.",
       "$(7c + 1)(c + 3)$")
cb.add(K, N, 7, 328, "Ex 6.4 Q7", "short_answer",
       "Factorize $5d^2 - 6d - 8$.",
       "$(5d + 4)(d - 2)$")
cb.add(K, N, 8, 328, "Ex 6.4 Q8", "short_answer",
       "Factorize $14h^2 - 27h + 9$.",
       "$(7h - 3)(2h - 3)$")
cb.add(K, N, 9, 328, "Ex 6.4 Q9", "short_answer",
       "Factorize $8f^2 + 37f - 15$.",
       "$(f + 5)(8f - 3)$")
cb.add(K, N, 10, 328, "Ex 6.4 Q10", "short_answer",
       "Factorize $18k^2 + k - 4$.",
       "$(9k - 4)(2k + 1)$")
cb.add(K, N, 11, 328, "Ex 6.4 Q11", "short_answer",
       "Factorize $12e^2 - 5e - 28$.",
       "$(3e + 4)(4e - 7)$")
cb.add(K, N, 12, 328, "Ex 6.4 Q12", "short_answer",
       "Factorize $6g^2 + 29g + 35$.",
       "$(3g + 7)(2g + 5)$")
cb.add(K, N, 13, 328, "Ex 6.4 Q13", "short_answer",
       "Factorize $13m^2 + 16 + 34m$.",
       "$(m + 2)(13m + 8)$")
cb.add(K, N, 14, 328, "Ex 6.4 Q14", "short_answer",
       "Factorize $6 + 25r^2 - 35r$.",
       "$(5r - 1)(5r - 6)$")
cb.add(K, N, 15, 328, "Ex 6.4 Q15", "short_answer",
       "Factorize $17y - 20 + 10y^2$.",
       "$(2y + 5)(5y - 4)$")
cb.add(K, N, 16, 328, "Ex 6.4 Q16", "short_answer",
       "Factorize $x^2 - 4xy - 5y^2$.",
       "$(x - 5y)(x + y)$")
cb.add(K, N, 17, 328, "Ex 6.4 Q17", "short_answer",
       "Factorize $a^2 - 12ab + 11b^2$.",
       "$(a - 11b)(a - b)$")
cb.add(K, N, 18, 328, "Ex 6.4 Q18", "short_answer",
       "Factorize $w^2 + 3wz - 10z^2$.",
       "$(w + 5z)(w - 2z)$")
cb.add(K, N, 19, 328, "Ex 6.4 Q19", "short_answer",
       "Factorize $m^2 + 12mn + 27n^2$.",
       "$(m + 3n)(m + 9n)$")
cb.add(K, N, 20, 328, "Ex 6.4 Q20", "short_answer",
       "Factorize $h^2 - 10hk + 16k^2$.",
       "$(h - 8k)(h - 2k)$")
cb.add(K, N, 21, 328, "Ex 6.4 Q21", "short_answer",
       "Factorize $p^2 + 3pq - 28q^2$.",
       "$(p - 4q)(p + 7q)$")
cb.add(K, N, 22, 328, "Ex 6.4 Q22", "short_answer",
       "Factorize $11u^2 - 10uv - v^2$.",
       "$(11u + v)(u - v)$")
cb.add(K, N, 23, 328, "Ex 6.4 Q23", "short_answer",
       "Factorize $6e^2 + 35ef - 6f^2$.",
       "$(6e - f)(e + 6f)$")
cb.add(K, N, 24, 328, "Ex 6.4 Q24", "short_answer",
       "Factorize $9s^2 + 18st + 5t^2$.",
       "$(3s + 5t)(3s + t)$")
cb.add(K, N, 25, 328, "Ex 6.4 Q25", "short_answer",
       "Factorize $4r^2 - 23rs + 15s^2$.",
       "$(r - 5s)(4r - 3s)$")
cb.add(K, N, 26, 328, "Ex 6.4 Q26", "short_answer",
       "Factorize $6m^2 - 5mn - 21n^2$.",
       "$(2m + 3n)(3m - 7n)$")
cb.add(K, N, 27, 328, "Ex 6.4 Q27", "short_answer",
       "Factorize $3h^2 + 13hk - 56k^2$.",
       "$(3h - 8k)(h + 7k)$")
cb.add(K, N, 28, 328, "Ex 6.4 Q28", "short_answer",
       "Factorize $-5mn + m^2 - 14n^2$.",
       "$(m + 2n)(m - 7n)$")
cb.add(K, N, 29, 328, "Ex 6.4 Q29", "short_answer",
       "Factorize $45b^2 + 7a^2 + 36ab$.",
       "$(a + 3b)(7a + 15b)$")
cb.add(K, N, 30, 328, "Ex 6.4 Q30", "short_answer",
       "Factorize $25xy - 6y^2 + 44x^2$.",
       "$(11x - 2y)(4x + 3y)$")
cb.add(K, N, 31, 329, "Ex 6.4 Q31", "short_answer",
       "Factorize $-18d^2 - 19cd - c^2$.",
       "$-(c + d)(c + 18d)$")
cb.add(K, N, 32, 329, "Ex 6.4 Q32", "short_answer",
       "Factorize $45v^2 - u^2 - 4uv$.",
       "$-(u + 9v)(u - 5v)$")
cb.add(K, N, 33, 329, "Ex 6.4 Q33", "short_answer",
       "Factorize $-6h^2 - 5hk + 4k^2$.",
       "$-(2h - k)(3h + 4k)$")
cb.add(K, N, 34, 329, "Ex 6.4 Q34", "short_answer",
       "Factorize $-18y^2 - 33y - 14$.",
       "$-(3y + 2)(6y + 7)$")
cb.add(K, N, 35, 329, "Ex 6.4 Q35", "short_answer",
       "Factorize $-3 - 4m^2 + 7m$.",
       "$-(4m - 3)(m - 1)$")
cb.add(K, N, 36, 329, "Ex 6.4 Q36", "short_answer",
       "Factorize $-25r^2 + 26s^2 - 37rs$.",
       "$-(25r - 13s)(r + 2s)$")
cb.add(K, N, 37, 329, "Ex 6.4 Q37", "short_answer",
       "(a) Factorize $3a^2 + 7ab - 20b^2$.\n(b) Hence, factorize $12a^2 + 28ab - 80b^2$.",
       "(a) $(3a - 5b)(a + 4b)$  (b) $4(3a - 5b)(a + 4b)$")
cb.add(K, N, 38, 329, "Ex 6.4 Q38", "short_answer",
       "Factorize $24s^2 - 14s - 90$.",
       "$2(3s + 5)(4s - 9)$")
cb.add(K, N, 39, 329, "Ex 6.4 Q39", "short_answer",
       "Factorize $-24x^2 + 78x - 63$.",
       "$-3(2x - 3)(4x - 7)$")
cb.add(K, N, 40, 329, "Ex 6.4 Q40", "short_answer",
       "Factorize $40fg - 20g^2 + 105f^2$.",
       "$5(7f - 2g)(3f + 2g)$")
cb.add(K, N, 41, 329, "Ex 6.4 Q41", "short_answer",
       "Factorize $38pq + 72q^2 - 12p^2$.",
       "$-2(2p - 9q)(3p + 4q)$")
cb.add(K, N, 42, 329, "Ex 6.4 Q42", "short_answer",
       "Factorize $13a^2d + 31ad + 10d$.",
       "$d(13a + 5)(a + 2)$")
cb.add(K, N, 43, 329, "Ex 6.4 Q43", "short_answer",
       "Factorize $-9h + 28hk^2 - 59hk$.",
       "$h(4k - 9)(7k + 1)$")
cb.add(K, N, 44, 329, "Ex 6.4 Q44", "short_answer",
       "(a) Factorize $12m^2 - m - 63$.\n(b) Hence, factorize $12(5 - k)^2 - (5 - k) - 63$.",
       "(a) $(4m + 9)(3m - 7)$  (b) $(29 - 4k)(8 - 3k)$")
cb.add(K, N, 45, 329, "Ex 6.4 Q45", "short_answer",
       "(a) Factorize $40u^2 - 47uv + 12v^2$.\n(b) Hence, factorize $40(x + 1)^2 - 47(x + 1)(y - 2) + 12(y - 2)^2$.",
       "(a) $(8u - 3v)(5u - 4v)$  (b) $(8x - 3y + 14)(5x - 4y + 13)$")
cb.add(K, N, 46, 329, "Ex 6.4 Q46", "short_answer",
       "(a) Factorize $a^2 - 7ab - 18b^2$.\n(b) Hence, factorize $a^2 - 7ab - 18b^2 + 4a - 36b$.",
       "(a) $(a - 9b)(a + 2b)$  (b) $(a - 9b)(a + 2b + 4)$")
cb.add(K, N, 47, 329, "Ex 6.4 Q47", "short_answer",
       "(a) Factorize $45a^2 + 13ab - 2b^2$.\n(b) Hence, factorize $45a^2 + 13ab - 2b^2 - 36a + 4b$.",
       "(a) $(9a - b)(5a + 2b)$  (b) $(9a - b)(5a + 2b - 4)$")
cb.add(K, N, 48, 329, "Ex 6.4 Q48", "short_answer",
       "(a) Factorize $9x^2 + 36xy + 32y^2$.\n(b) Hence, factorize $21x + 28y - 9x^2 - 36xy - 32y^2$.",
       "(a) $(3x + 4y)(3x + 8y)$  (b) $(3x + 4y)(7 - 3x - 8y)$")
cb.add(K, N, 49, 329, "Ex 6.4 Q49", "short_answer",
       "(a) (i) Factorize $15xy^2 - 11xy + 2x$.\n(ii) Factorize $25y^2 - 4$.\n(b) Hence, factorize $15xy^2 - 11xy + 2x - 25y^2 + 4$.",
       "(a) (i) $x(5y - 2)(3y - 1)$  (ii) $(5y + 2)(5y - 2)$  (b) $(5y - 2)(3xy - x - 5y - 2)$")
cb.add(K, N, 50, 329, "Ex 6.4 Q50", "short_answer",
       "Factorize $9a^2 - 2(29a - 12)$.",
       "$(9a - 4)(a - 6)$")
cb.add(K, N, 51, 329, "Ex 6.4 Q51", "short_answer",
       "Factorize $5t(t - 1) + 2t - 14$.",
       "$(5t + 7)(t - 2)$")
cb.add(K, N, 52, 329, "Ex 6.4 Q52", "short_answer",
       "Factorize $(4c - d)^2 - c^2 - 13d^2$.",
       "$(5c - 6d)(3c + 2d)$")
cb.add(K, N, 53, 329, "Ex 6.4 Q53", "short_answer",
       "Factorize $16m(m + 2n) - 2n(35n - 2m)$.",
       "$2(2m + 7n)(4m - 5n)$")
cb.add(K, N, 54, 329, "Ex 6.4 Q54", "short_answer",
       "(a) Factorize $3a^2 - 16ab - 12b^2$.\n(b) Hence, factorize $3a^2 - 16ab - 12b^2 - (2a^2 - 13ab + 6b^2)$.",
       "(a) $(a - 6b)(3a + 2b)$  (b) $(a - 6b)(a + 3b)$")
cb.add(K, N, 55, 329, "Ex 6.4 Q55", "short_answer",
       "Factorize $2p^4 - p^2q^2 - 36q^4$.",
       "$(2p^2 - 9q^2)(p^2 + 4q^2)$")

# ==================== 06.12 Chapter Quiz (1 - 8) ====================
N = "06.12 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 330, "Chapter Quiz 1", "short_answer",
       "Determine whether the following is true or false. (True / False)\n$4x^2 + 18xy + 81y^2$ can be factorized into $(2x + 9y)^2$.",
       "False")
cb.add(K, N, 2, 330, "Chapter Quiz 2", "short_answer",
       "Determine whether the following is true or false. (True / False)\n$m - 3$ is a factor of $m^2 - 3m - 4$.",
       "False")
cb.add(K, N, 3, 330, "Chapter Quiz 3", "single_choice",
       "Which of the following CANNOT be factorized?",
       "B",
       options=["$25x^2 - 49y^2$", "$25x^2 + 49y^2$", "$5x^2 - 10xy + 5y^2$", "$5x^2 + 10xy + 5y^2$"],
       correct=2)
cb.add(K, N, 4, 330, "Chapter Quiz 4", "single_choice",
       "Which of the following have $c - d$ as a factor?\nI. $c^2 - 2cd + d^2$\nII. $c^2 - 49cd - 50d^2$\nIII. $-d^2 + c^2$",
       "B",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=2)
cb.add(K, N, 5, 330, "Chapter Quiz 5", "single_choice",
       "$9 - 5t - 26t^2 =$",
       "C",
       options=["$(2t + 1)(13t - 9)$.", "$(2t - 1)(13t + 9)$.", "$(1 - 2t)(9 + 13t)$.", "$(1 - 2t)(9 - 13t)$."],
       correct=3)
cb.add(K, N, 6, 330, "Chapter Quiz 6", "short_answer",
       "Factorize the following expressions.\n(a) $9x^2 - 9xy - 4y^2$\n(b) $1 - 400y^2$\n(c) $100x^2 - 20xy + y^2$\n(d) $25x^2 + 50xy + 16y^2$",
       "(a) $(3x - 4y)(3x + y)$  (b) $(1 + 20y)(1 - 20y)$  (c) $(10x - y)^2$  (d) $(5x + 8y)(5x + 2y)$")
cb.add(K, N, 7, 330, "Chapter Quiz 7", "short_answer",
       "Factorize the following expressions.\n(a) $154hk - 49 - 121h^2k^2$\n(b) $9(p + 1)^2 + 6(p + 1)(q + 1) + (q + 1)^2$\n(c) $-69r + 42r^2 - 90$\n(d) $81u^2 - (4u - v)^2$",
       "(a) $-(11hk - 7)^2$  (b) $(3p + q + 4)^2$  (c) $3(2r - 5)(7r + 6)$  (d) $(13u - v)(5u + v)$")
cb.add(K, N, 8, 330, "Chapter Quiz 8", "short_answer",
       "Factorize the following expressions.\n(a) $m^4 - 2m^2 + 1$\n(b) $24a^2 - 38ab + 15b^2 + 30b - 40a$",
       "(a) $(m + 1)^2(m - 1)^2$  (b) $(4a - 3b)(6a - 5b - 10)$")

# ==================== 06.13 Revision Exercise 6 (1 - 60) ====================
N = "06.13 Revision Exercise 6"
K = "rev_ex6"
cb.add(K, N, 1, 331, "Rev 6 Q1", "short_answer",
       "Factorize $25x^2 - 169y^2$.",
       "$(5x + 13y)(5x - 13y)$")
cb.add(K, N, 2, 331, "Rev 6 Q2", "short_answer",
       "Factorize $-144 + e^2f^2$.",
       "$(ef + 12)(ef - 12)$")
cb.add(K, N, 3, 331, "Rev 6 Q3", "short_answer",
       "Factorize $-44d^2 + 99c^2$.",
       "$11(3c + 2d)(3c - 2d)$")
cb.add(K, N, 4, 331, "Rev 6 Q4", "short_answer",
       "Factorize $81m^2p^2 - 16m^2$.",
       "$m^2(9p + 4)(9p - 4)$")
cb.add(K, N, 5, 331, "Rev 6 Q5", "short_answer",
       "Factorize $2hk^2 - 98h^3$.",
       "$2h(k + 7h)(k - 7h)$")
cb.add(K, N, 6, 331, "Rev 6 Q6", "short_answer",
       "Factorize $(x - 2)y^2 + 36(2 - x)$.",
       "$(x - 2)(y + 6)(y - 6)$")
cb.add(K, N, 7, 331, "Rev 6 Q7", "short_answer",
       "Factorize $49a^2 + 140ab + 100b^2$.",
       "$(7a + 10b)^2$")
cb.add(K, N, 8, 331, "Rev 6 Q8", "short_answer",
       "Factorize $36 - 132n + 121n^2$.",
       "$(6 - 11n)^2$")
cb.add(K, N, 9, 331, "Rev 6 Q9", "short_answer",
       "Factorize $125u^2v^2 + 100uv + 20$.",
       "$5(5uv + 2)^2$")
cb.add(K, N, 10, 331, "Rev 6 Q10", "short_answer",
       "Factorize $-32t^2 - 18s^2 + 48st$.",
       "$-2(3s - 4t)^2$")
cb.add(K, N, 11, 331, "Rev 6 Q11", "short_answer",
       "Factorize $12x^2y^2z - 60xyz^2 + 75z^3$.",
       "$3z(2xy - 5z)^2$")
cb.add(K, N, 12, 331, "Rev 6 Q12", "short_answer",
       "Factorize $p^2 - 2p(2q - 3) + (2q - 3)^2$.",
       "$(p - 2q + 3)^2$")
cb.add(K, N, 13, 331, "Rev 6 Q13", "short_answer",
       "Factorize $k^2 - 6k + 8$.",
       "$(k - 4)(k - 2)$")
cb.add(K, N, 14, 331, "Rev 6 Q14", "short_answer",
       "Factorize $a^2 - 8ab - 33b^2$.",
       "$(a - 11b)(a + 3b)$")
cb.add(K, N, 15, 331, "Rev 6 Q15", "short_answer",
       "Factorize $x^2y^2 + 13xy - 30$.",
       "$(xy - 2)(xy + 15)$")
cb.add(K, N, 16, 331, "Rev 6 Q16", "short_answer",
       "Factorize $r^2 + 18s^2 + 9rs$.",
       "$(r + 3s)(r + 6s)$")
cb.add(K, N, 17, 331, "Rev 6 Q17", "short_answer",
       "Factorize $-m^2 - m + 42$.",
       "$-(m - 6)(m + 7)$")
cb.add(K, N, 18, 331, "Rev 6 Q18", "short_answer",
       "Factorize $3c^2 + 30cd + 48d^2$.",
       "$3(c + 2d)(c + 8d)$")
cb.add(K, N, 19, 331, "Rev 6 Q19", "short_answer",
       "Factorize $4a^2 - 7a - 2$.",
       "$(4a + 1)(a - 2)$")
cb.add(K, N, 20, 331, "Rev 6 Q20", "short_answer",
       "Factorize $7t^2 + 29tu - 30u^2$.",
       "$(7t - 6u)(t + 5u)$")
cb.add(K, N, 21, 331, "Rev 6 Q21", "short_answer",
       "Factorize $-24yz + 16y^2 + 5z^2$.",
       "$(4y - 5z)(4y - z)$")
cb.add(K, N, 22, 331, "Rev 6 Q22", "short_answer",
       "Factorize $36p^2q^2 + 24 + 59pq$.",
       "$(9pq + 8)(4pq + 3)$")
cb.add(K, N, 23, 331, "Rev 6 Q23", "short_answer",
       "Factorize $-35m^2 - 89mn - 12n^2$.",
       "$-(7m + n)(5m + 12n)$")
cb.add(K, N, 24, 331, "Rev 6 Q24", "short_answer",
       "Factorize $54h^2 - 24hk - 64k^2$.",
       "$2(3h - 4k)(9h + 8k)$")
cb.add(K, N, 25, 331, "Rev 6 Q25", "short_answer",
       "Factorize $-50a^4 + 2a^6$.",
       "$2a^4(a + 5)(a - 5)$")
cb.add(K, N, 26, 331, "Rev 6 Q26", "short_answer",
       "Factorize $45m^2 - 5(5m - 3n)^2$.",
       "$5(8m - 3n)(3n - 2m)$")
cb.add(K, N, 27, 331, "Rev 6 Q27", "short_answer",
       "Factorize $(x^2 - 7)(y - 4z) + 2(4z - y)$.",
       "$(y - 4z)(x + 3)(x - 3)$")
cb.add(K, N, 28, 331, "Rev 6 Q28", "short_answer",
       "Factorize $16(c^2 + 3d)^2 - 104(c^2 + 3d)d + 169d^2$.",
       "$(4c^2 - d)^2$")
cb.add(K, N, 29, 332, "Rev 6 Q29", "short_answer",
       "Factorize $-3p^4q^4 + 768r^4$.",
       "$3(16r^2 + p^2q^2)(4r + pq)(4r - pq)$")
cb.add(K, N, 30, 332, "Rev 6 Q30", "short_answer",
       "Factorize $-12b^2 + 18c^2 - 15bc$.",
       "$-3(4b - 3c)(b + 2c)$")
cb.add(K, N, 31, 332, "Rev 6 Q31", "short_answer",
       "Factorize $18d^2f^2 - 53d^2fg + 20d^2g^2$.",
       "$d^2(9f - 4g)(2f - 5g)$")
cb.add(K, N, 32, 332, "Rev 6 Q32", "short_answer",
       "Factorize $(3w + 5)^2 - 26(3w + 5) + 69$.",
       "$3(w - 6)(3w + 2)$")
cb.add(K, N, 33, 332, "Rev 6 Q33", "short_answer",
       "Factorize $49x^2 - 169y^2 - 21x - 39y$.",
       "$(7x + 13y)(7x - 13y - 3)$")
cb.add(K, N, 34, 332, "Rev 6 Q34", "short_answer",
       "Factorize $75c^3 - 25c^2d - 27c + 9d$.",
       "$(3c - d)(5c + 3)(5c - 3)$")
cb.add(K, N, 35, 332, "Rev 6 Q35", "short_answer",
       "Factorize $10p - 24q - 25p^2 + 120pq - 144q^2$.",
       "$(5p - 12q)(2 - 5p + 12q)$")
cb.add(K, N, 36, 332, "Rev 6 Q36", "short_answer",
       "Factorize $18h^2 - 37hk - 20k^2 - 12h + 30k$.",
       "$(2h - 5k)(9h + 4k - 6)$")
cb.add(K, N, 37, 332, "Rev 6 Q37", "short_answer",
       "Factorize $18 - 18x^2 - 12xy - 2y^2$.",
       "$2(3 + 3x + y)(3 - 3x - y)$")
cb.add(K, N, 38, 332, "Rev 6 Q38", "short_answer",
       "Factorize $-162p^4 + 36p^2q^2 - 2q^4$.",
       "$-2(3p + q)^2(3p - q)^2$")
cb.add(K, N, 39, 332, "Rev 6 Q39", "short_answer",
       "Factorize $27r^4 + 51r^2s^2 - 28s^4$.",
       "$(3r + 2s)(3r - 2s)(3r^2 + 7s^2)$")
cb.add(K, N, 40, 332, "Rev 6 Q40", "short_answer",
       "Factorize $49m^2 - 56mn + 16n^2 - 49m^2p + 16n^2p$.",
       "$(7m - 4n)(7m - 4n - 7mp - 4np)$")
cb.add(K, N, 41, 332, "Rev 6 Q41", "short_answer",
       "Consider the expression $(a + c)(a - c) + 2(4ab - 5cd) + (4b + 5d)(4b - 5d)$.\n(a) Expand the expression.\n(b) Factorize $a^2 + 8ab + 16b^2$ and $c^2 + 10cd + 25d^2$.\n(c) Hence, factorize $(a + c)(a - c) + 2(4ab - 5cd) + (4b + 5d)(4b - 5d)$.",
       "(a) $a^2 - c^2 + 8ab - 10cd + 16b^2 - 25d^2$  (b) $a^2 + 8ab + 16b^2 = (a + 4b)^2, c^2 + 10cd + 25d^2 = (c + 5d)^2$  (c) $(a + 4b + c + 5d)(a + 4b - c - 5d)$")
cb.add(K, N, 42, 332, "Rev 6 Q42", "short_answer",
       "(a) Factorize $(c - 4)(c + 3) - 18$.\n(b) Hence, factorize $(2d^2 + 11d - 4)(2d^2 + 11d + 3) - 18$.",
       "(a) $(c - 6)(c + 5)$  (b) $(2d - 1)(d + 6)(2d + 1)(d + 5)$")
cb.add(K, N, 43, 332, "Rev 6 Q43", "short_answer",
       "(a) Factorize $9m^2 - 25m + 14$.\n(b) Hence, factorize $9(n^2 - 2n)^3 - 25(n^2 - 2n)^2 + 14(n^2 - 2n)$.",
       "(a) $(9m - 7)(m - 2)$  (b) $n(n - 2)(3n - 7)(3n + 1)(n^2 - 2n - 2)$")
cb.add(K, N, 44, 332, "Rev 6 Q44", "short_answer",
       "Factorize $36a^2x^2 - 64a^2y^2 - 45ax^2 + 80ay^2 - 16y^2 + 9x^2$.",
       "$(3x + 4y)(3x - 4y)(4a - 1)(a - 1)$")
cb.add(K, N, 45, 332, "Rev 6 Q45", "short_answer",
       "(a) Factorize $a^4 + 4a^2b^2 + 4b^4$.\n(b) Factorize $(a^4 + 4a^2b^2 + 4b^4) - 4a^2b^2$.\n(c) Prove that $a^4 + 4b^4 = (a^2 + 2b^2 + 2ab)(a^2 + 2b^2 - 2ab)$ is an identity.\n(d) Using the identity in (c), prove that $2021^4 + 4^{2021}$ is a composite number.",
       "(a) $(a^2 + 2b^2)^2$  (b) $(a^2 + 2b^2 + 2ab)(a^2 + 2b^2 - 2ab)$  (c) (Proof)  (d) (Proof)")
cb.add(K, N, 46, 333, "Rev 6 Q46", "single_choice",
       "$7a^2 - 17ab - 12b^2 =$",
       "C",
       options=["$(7a - 6b)(a + 2b)$.", "$(7a - 4b)(a + 3b)$.", "$(7a + 4b)(a - 3b)$.", "$(7a - 3b)(a + 4b)$."],
       correct=3)
cb.add(K, N, 47, 333, "Rev 6 Q47", "single_choice",
       "Which of the following does NOT have $x + 5$ as a factor?",
       "D",
       options=["$x^2 + 68x + 315$", "$x^2 + 87x + 410$", "$x^2 + 106x + 505$", "$x^2 + 148x + 576$"],
       correct=4)
cb.add(K, N, 48, 333, "Rev 6 Q48", "single_choice",
       "Factorize $(4p - q)^2 - 4(2p + 3q)^2$.",
       "C",
       options=["$4(3p + q)(p - 2q)$", "$49q^2$", "$-7q(8p + 5q)$", "$-(12p + 11q)(4p + 13q)$"],
       correct=3)
cb.add(K, N, 49, 333, "Rev 6 Q49", "single_choice",
       "Which of the following is a factor of $(x - 2y)^2 + 3x^2 - 12y^2$?",
       "C",
       options=["$x - 2y + 3$", "$x - y$", "$x + y$", "$x + 2y$"],
       correct=3)
cb.add(K, N, 50, 333, "Rev 6 Q50", "single_choice",
       "$4 - h^2 - 16k^2 + 8hk =$",
       "B",
       options=["$(2 + h - 4k)(2 - h - 4k)$.", "$(2 + h - 4k)(2 - h + 4k)$.", "$(2 + h + 4k)(2 - h - 4k)$.", "$(2 + h + 4k)(2 - h + 4k)$."],
       correct=2)
cb.add(K, N, 51, 333, "Rev 6 Q51", "single_choice",
       "Which of the following is a factor of $-(x - 2y)^2 - x^2 + 4y^2$?",
       "B",
       options=["$-4y$", "$-2x$", "$(x - 2y)^2$", "$x + 2y$"],
       correct=2)
cb.add(K, N, 52, 333, "Rev 6 Q52", "single_choice",
       "Which of the following must have $2x - y$ as a factor?\nI. $2x^2 - y^2$\nII. $2xy - y^2$\nIII. $2(x + y)^2 - 8xy$",
       "B",
       options=["I only", "II only", "I and III only", "II and III only"],
       correct=2)
cb.add(K, N, 53, 333, "Rev 6 Q53", "single_choice",
       "Which of the following CANNOT be factorized?",
       "B",
       options=["$x^2 - 25y^2$", "$x^2 + 10xy - 25y^2$", "$x^2 + 10xy + 25y^2$", "$x^2 + 24xy - 25y^2$"],
       correct=2)
cb.add(K, N, 54, 333, "Rev 6 Q54", "single_choice",
       "Which of the following does NOT have $3k - 2$ as a factor?",
       "A",
       options=["$9k^2 - 6k - 8$", "$9k^2 - 9k + 2$", "$9k^2 - 4$", "$9k^2 - 12k + 4$"],
       correct=1)
cb.add(K, N, 55, 333, "Rev 6 Q55", "single_choice",
       "It is given that $3x^2 + mx + 15 = (x + p)(3x + q)$, where $p$ and $q$ are integers. Which of the following are possible values of $m$?\nI. $-14$\nII. $12$\nIII. $46$",
       "B",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=2)
cb.add(K, N, 56, 334, "Rev 6 Q56", "short_answer",
       "Factorize\n(a) $4x^3 + 12x^2y$,\n(b) $4x^3 + 12x^2y - xy^2 - 3y^3$.\n(4 marks, Refer to HKDSE 2018 Paper 1 Q5)",
       "(a) $4x^2(x + 3y)$  (b) $(x + 3y)(2x + y)(2x - y)$")
cb.add(K, N, 57, 334, "Rev 6 Q57", "short_answer",
       "Factorize\n(a) $mn^2 - n^3 + 5n^2$,\n(b) $mn^2 - n^3 + 5n^2 - m + n - 5$.\n(4 marks, Refer to HKDSE 2015 Paper 1 Q4)",
       "(a) $n^2(m - n + 5)$  (b) $(m - n + 5)(n + 1)(n - 1)$")
cb.add(K, N, 58, 334, "Rev 6 Q58", "short_answer",
       "Refer to HKDSE 2019 Paper 1 Q4 (question text redacted in source PDF copy due to publisher copyright).\n(a) [Redacted]\n(b) [Redacted]\n(c) [Redacted]",
       "(a) $(2m + 3)(2m - 3)$  (b) $n(2m - 3)(m + 5)$  (c) $(2m - 3)(2m - mn - 5n + 3)$")
cb.add(K, N, 59, 334, "Rev 6 Q59", "single_choice",
       "$5m^2 - 2mn - 3n^2 - m + n =$\n(Refer to HKDSE 2017 Paper 2 Q1)",
       "B",
       options=["$(m - n)(5m - 3n - 1)$.", "$(m - n)(5m + 3n - 1)$.", "$(m + n)(5m - 3n - 1)$.", "$(m + n)(5m + 3n - 1)$."],
       correct=2)
cb.add(K, N, 60, 334, "Rev 6 Q60", "single_choice",
       "Which of the following is a factor of $2(h + k)^2 - h^2 + k^2$?\n(Refer to HKCEE 2001 Paper 2 Q22)",
       "D",
       options=["$h - 3k$", "$h - 2k$", "$h - k$", "$h + 3k$"],
       correct=4)

# ==================== 06.14 Investigation Task (1 - 4) ====================
N = "06.14 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 335, "Investigation Task 1", "short_answer",
       "Factorize $4x^2 + 9x + 2$ by the cross-method.",
       "$(x + 2)(4x + 1)$")
cb.add(K, N, 2, 335, "Investigation Task 2", "short_answer",
       "Factorize\n(a) $4x^2 + x$,\n(b) $8x + 2$,\n(c) $4x^2 + x + 8x + 2$.",
       "(a) $x(4x + 1)$  (b) $2(4x + 1)$  (c) $(x + 2)(4x + 1)$")
cb.add(K, N, 3, 335, "Investigation Task 3", "short_answer",
       "Factorize each of the following expressions by the AC method.\n(a) $2x^2 - 7x + 5$\n(b) $3x^2 + 4x - 4$\n(c) $6x^2 - 7x - 3$",
       "(a) $(2x - 5)(x - 1)$  (b) $(3x - 2)(x + 2)$  (c) $(2x - 3)(3x + 1)$")
cb.add(K, N, 4, 335, "Investigation Task 4", "short_answer",
       "In the AC method, we factorize the expression $ax^2 + bx + c$ by rewriting it to the form $ax^2 + mx + nx + c$ such that $m \\times n = a \\times c$ and $m + n =$ ____.",
       "$b$")

if __name__ == "__main__":
    cb.save("3A Ch6 More about Factorization", update_manifest=False)
