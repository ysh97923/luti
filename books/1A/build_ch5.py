import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_3x_tool import smart_crop_3x, make_verification_sheets
from weixue_builder import ChapterBuilder, text_to_pt

FIG_DIR = r"D:\work\agent\录题\workspaces\1A\ch5\figures"
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

CROP_SPECS = [
    ("ch5_cc5_07", 232, [150, 772, 652, 932], "cc5_5_tbl.png", "Concept Check 5 #7-10 polynomial table", [[150, 769, 430, 774]]),
    ("ch5_ex5_2_10", 237, [108, 818, 882, 972], "ex5_2_q10.png", "Ex 5.2 Q10 polynomial table"),
    ("ch5_ex5_2_12", 238, [138, 170, 864, 300], "ex5_2_q12.png", "Ex 5.2 Q12 polynomial table"),
    ("ch5_ex5_3_07a", 245, [134, 594, 286, 638], "ex5_3_q07a.png", "Ex 5.3 Q7(a) column addition", [[110, 594, 134, 620]]),
    ("ch5_ex5_3_07b", 245, [530, 594, 748, 638], "ex5_3_q07b.png", "Ex 5.3 Q7(b) column subtraction", [[514, 594, 540, 614]]),
    ("ch5_ex5_3_08a", 245, [135, 666, 362, 712], "ex5_3_q08a.png", "Ex 5.3 Q8(a) column addition", [[110, 666, 134, 686]]),
    ("ch5_ex5_3_08b", 245, [532, 666, 748, 712], "ex5_3_q08b.png", "Ex 5.3 Q8(b) column subtraction", [[514, 666, 540, 684]]),
    ("ch5_ex5_3_19a", 246, [158, 692, 452, 740], "ex5_3_q19a.png", "Ex 5.3 Q19(a) column addition", [[154, 690, 174, 714]]),
    ("ch5_ex5_3_19b", 246, [556, 692, 855, 740], "ex5_3_q19b.png", "Ex 5.3 Q19(b) column subtraction", [[550, 690, 575, 714]]),
    ("ch5_ex5_3_20a", 246, [158, 768, 476, 812], "ex5_3_q20a.png", "Ex 5.3 Q20(a) column addition", [[154, 765, 174, 790]]),
    ("ch5_ex5_3_20b", 246, [556, 768, 858, 812], "ex5_3_q20b.png", "Ex 5.3 Q20(b) column subtraction", [[550, 765, 575, 790]]),
    ("ch5_rev5_11", 258, [142, 780, 902, 896], "rev5_q11.png", "Rev Ex 5 Q11 polynomial table", [[880, 778, 905, 790]]),
    ("ch5_rev5_44", 261, [694, 94, 916, 208], "rev5_q44.png", "Rev Ex 5 Q44 rectangle PQRS STUV"),
    ("ch5_inv5_03_tiles", 263, [90, 392, 902, 538], "inv5_q3_tiles.png", "Investigation Task plane figures P, Q, R and (x+y)^2"),
    ("ch5_inv5_03", 263, [646, 542, 938, 756], "inv5_q3.png", "Investigation Task Q3 (x+2y)(x+3y) rectangle"),
]

crop_results = []
tight_warnings = []
for spec in CROP_SPECS:
    qid, pg, box, fname, desc = spec[:5]
    er = spec[5] if len(spec) > 5 else None
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=22, color_thresh=18, erase_rects=er)
    crop_results.append({"id": qid, "stem": desc, "info": info})
    if min(info["ink_margins"]) < 4:
        tight_warnings.append((qid, fname, pg, box, info["ink_margins"]))

sheets = make_verification_sheets(
    crop_results,
    r"D:\work\agent\录题\workspaces\1A\verify_sheets\verify_ch5",
    per_sheet=8,
)
print(f"Generated {len(crop_results)} Ch5 crops and {len(sheets)} sheets.")
if tight_warnings:
    print("EDGE_CLIP_RISK:", tight_warnings)
else:
    print("ZERO EDGE_CLIP_RISK in Ch5!")


def attach_subq_figures(item: dict, sq_figs: dict):
    """Attach a per-subquestion image block inside item_list[idx]['text'] (1-indexed sort) and update _meta."""
    fig_list = list(item["_meta"]["figure"]) if isinstance(item["_meta"]["figure"], list) else (
        [item["_meta"]["figure"]] if item["_meta"]["figure"] else []
    )
    for il in item["exercise"]["item_list"]:
        fn = sq_figs.get(il["sort"])
        if fn:
            img_blocks = text_to_pt("", f"{item['id']}_sq{il['sort']}_fig", figure=fn, fig_url_prefix=cb.fig_url_prefix)
            il["text"].extend(img_blocks)
            if fn not in fig_list:
                fig_list.append(fn)
    item["_meta"]["figure"] = fig_list if len(fig_list) > 1 else (fig_list[0] if fig_list else None)
    if "HAS_FIGURE" not in item["_meta"]["flags"]:
        item["_meta"]["flags"].append("HAS_FIGURE")


cb = ChapterBuilder(5, "05 Chapter 5 Polynomials", "ch5", "1A")

# ==================== 05.01 Quick Drill (1 - 5) ====================
N = "05.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 218, "Quick Drill", "short_answer",
       "[Quick Drill 1] Simplify each of the following expressions and represent the answer in index notation.\n(a) $2^3 \\times 2^7$\n(b) $a^2 \\times a^{11}$",
       "(a) $2^{10}$\n(b) $a^{13}$")
cb.add(K, N, 2, 220, "Quick Drill", "short_answer",
       "[Quick Drill 2] Simplify each of the following expressions and represent the answer in index notation.\n(a) (i) $3^5 \\div 3^2$  (ii) $7^3 \\div 7^8$\n(b) (i) $\\frac{x^5}{x}$  (ii) $\\frac{a^4}{a^7}$",
       "(a) (i) $3^3$  (ii) $\\frac{1}{7^5}$\n(b) (i) $x^4$  (ii) $\\frac{1}{a^3}$")
cb.add(K, N, 3, 222, "Quick Drill", "short_answer",
       "[Quick Drill 3] Simplify each of the following expressions and represent the answer in index notation.\n(a) $(3^5)^4$ (base $= 3$)\n(b) $(a^3)^6$",
       "(a) $3^{20}$\n(b) $a^{18}$")
cb.add(K, N, 4, 224, "Quick Drill", "short_answer",
       "[Quick Drill 4] Simplify each of the following expressions.\n(a) $(3x)^3$\n(b) $\\left(\\frac{m}{2}\\right)^4$",
       "(a) $27x^3$\n(b) $\\frac{m^4}{16}$")
cb.add(K, N, 5, 241, "Quick Drill", "short_answer",
       "[Quick Drill 5] Simplify each of the following expressions.\n(a) $(4a + 7b) + (2a - 9b)$\n(b) $(3x^2 - 6x) - (5x^2 - 8x)$",
       "(a) $6a - 2b$\n(b) $-2x^2 + 2x$")

# ==================== 05.02 Test Yourself (1 - 5) ====================
N = "05.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 218, "Test Yourself", "short_answer",
       "[Test Yourself 1] Simplify each of the following expressions and represent the answer in index notation.\n(a) $3^4 \\times 3^8$\n(b) $k^6 \\times k^7$",
       "(a) $3^{12}$\n(b) $k^{13}$")
cb.add(K, N, 2, 220, "Test Yourself", "short_answer",
       "[Test Yourself 2] Simplify each of the following expressions and represent the answer in index notation.\n(a) (i) $\\frac{5^6}{5^8}$  (ii) $\\frac{2^9}{2^2}$\n(b) (i) $k \\div k^3$  (ii) $m^{10} \\div m^5$",
       "(a) (i) $\\frac{1}{5^2}$  (ii) $2^7$\n(b) (i) $\\frac{1}{k^2}$  (ii) $m^5$")
cb.add(K, N, 3, 222, "Test Yourself", "short_answer",
       "[Test Yourself 3] Simplify each of the following expressions and represent the answer in index notation.\n(a) $(2^6)^3$ (base $= 2$)\n(b) $(n^2)^5$",
       "(a) $2^{18}$\n(b) $n^{10}$")
cb.add(K, N, 4, 224, "Test Yourself", "short_answer",
       "[Test Yourself 4] Simplify each of the following expressions.\n(a) $(2t)^4$\n(b) $\\left(\\frac{d}{5}\\right)^2$",
       "(a) $16t^4$\n(b) $\\frac{d^2}{25}$")
cb.add(K, N, 5, 241, "Test Yourself", "short_answer",
       "[Test Yourself 5] Simplify each of the following expressions.\n(a) $(2c - 5hk) - (c - 2hk)$\n(b) $(1 - 5m^2) + (3m^2 + 5)$",
       "(a) $c - 3hk$\n(b) $6 - 2m^2$")

# ==================== 05.03 Classwork (5.1 - 5.19) ====================
N = "05.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 218, "Classwork", "short_answer",
       "[Classwork 5.1] Simplify each of the following expressions.\n(a) $7y^8 \\times 6y$\n(b) $(-8k^3)(-7k^9)$",
       "(a) $42y^9$\n(b) $56k^{12}$", title_num="#5.1")
cb.add(K, N, 2, 220, "Classwork", "short_answer",
       "[Classwork 5.2] Simplify each of the following expressions.\n(a) $\\frac{18h}{6h^7}$\n(b) $-3v^8 \\div (27v^3)$",
       "(a) $\\frac{3}{h^6}$\n(b) $-\\frac{v^5}{9}$", title_num="#5.2")
cb.add(K, N, 3, 221, "Classwork", "short_answer",
       "[Classwork 5.3] Simplify each of the following expressions.\n(a) $-16x^5 y \\div (-12x^8 y^5)$\n(b) $\\frac{-28s^4}{r^3 s^9} \\times \\frac{1}{7r}$",
       "(a) $\\frac{4}{3x^3 y^4}$\n(b) $-\\frac{4}{r^4 s^5}$", title_num="#5.3")
cb.add(K, N, 4, 223, "Classwork", "short_answer",
       "[Classwork 5.4] Simplify each of the following expressions.\n(a) $(m^5)^2 \\times 2m^3$\n(b) $(k^7 \\div k)^4$",
       "(a) $2m^{13}$\n(b) $k^{24}$", title_num="#5.4")
cb.add(K, N, 5, 225, "Classwork", "short_answer",
       "[Classwork 5.5] Simplify each of the following expressions.\n(a) $(10s^5)^3$\n(b) $\\left(-\\frac{m^3}{n}\\right)^3$",
       "(a) $1000s^{15}$\n(b) $-\\frac{m^9}{n^3}$", title_num="#5.5")
cb.add(K, N, 6, 226, "Classwork", "short_answer",
       "[Classwork 5.6] Simplify each of the following expressions.\n(a) $\\frac{(m^3 n)^5}{-m^6 n^7}$\n(b) $\\left(\\frac{u}{v^3}\\right)^6 \\times u^2 v^8$",
       "(a) $-\\frac{m^9}{n^2}$\n(b) $\\frac{u^8}{v^{10}}$", title_num="#5.6")
cb.add(K, N, 7, 234, "Classwork", "short_answer",
       "[Classwork 5.7] Consider the polynomial $2m - 3m^4 + 7m^2 + 2$.\n(a) Write down the degree of the polynomial.\n(b) Arrange the terms of the polynomial in ascending powers of $m$.\n(c) Arrange the terms of the polynomial in descending powers of $m$.",
       "(a) $4$\n(b) $2 + 2m + 7m^2 - 3m^4$\n(c) $-3m^4 + 7m^2 + 2m + 2$", title_num="#5.7")
cb.add(K, N, 8, 236, "Classwork", "short_answer",
       "[Classwork 5.8] Find the value of the polynomial $10 - 2r + rs + 7s^3$ when $r = -3$ and $s = -1$.",
       "$12$", title_num="#5.8")
cb.add(K, N, 9, 241, "Classwork", "short_answer",
       "[Classwork 5.9] Simplify each of the following polynomials.\n(a) $-4p^2 + 6p - p^2 + 2p^2$\n(b) $5a - 2ab^2 + 3a + ab^2$",
       "(a) $-3p^2 + 6p$\n(b) $-ab^2 + 8a$", title_num="#5.9")
cb.add(K, N, 10, 242, "Classwork", "short_answer",
       "[Classwork 5.10] Simplify each of the following expressions.\n(a) $(-3a^2 + 7a - 1) + (-2 + 5a^2)$\n(b) $(3b^2 + 4) - (7 - 6b - 2b^2)$",
       "(a) $2a^2 + 7a - 3$\n(b) $5b^2 + 6b - 3$", title_num="#5.10")
cb.add(K, N, 11, 243, "Classwork", "short_answer",
       "[Classwork 5.11] Simplify each of the following expressions.\n(a) $(2x^3 - x^2 - 8) + (-4x^3 + 5x - 1)$\n(b) $(2y^3 - 4y + 4) - (1 - 2y^2 - y^3)$",
       "(a) $-2x^3 - x^2 + 5x - 9$\n(b) $3y^3 + 2y^2 - 4y + 3$", title_num="#5.11")
cb.add(K, N, 12, 243, "Classwork", "short_answer",
       "[Classwork 5.12] Simplify each of the following expressions.\n(a) $(3a^3 - 2ab^2) + (-b^3 + 8a^2 b + ab^2 - 4a^3)$\n(b) $(4m^2 - 7mn - 8) - (1 - n^2 + mn + 3m^2)$",
       "(a) $-a^3 + 8a^2 b - ab^2 - b^3$\n(b) $m^2 - 8mn + n^2 - 9$", title_num="#5.12")
cb.add(K, N, 13, 244, "Classwork", "short_answer",
       "[Classwork 5.13] Simplify $(-a^3 + 8a^2 b - 2b^3) - (4a^3 - ab^2) + (5b^3 + a^2 b)$.",
       "$-5a^3 + 9a^2 b + ab^2 + 3b^3$", title_num="#5.13")
cb.add(K, N, 14, 248, "Classwork", "short_answer",
       "[Classwork 5.14] Expand each of the following expressions.\n(a) $-2a(a^2 - 4)$\n(b) $(h + 3k) \\times 5k$",
       "(a) $-2a^3 + 8a$\n(b) $5hk + 15k^2$", title_num="#5.14")
cb.add(K, N, 15, 249, "Classwork", "short_answer",
       "[Classwork 5.15] Expand each of the following expressions.\n(a) $(k^2 - 5k + 2) \\times 3k$\n(b) $-uv(2u + v - 3)$",
       "(a) $3k^3 - 15k^2 + 6k$\n(b) $-2u^2 v - uv^2 + 3uv$", title_num="#5.15")
cb.add(K, N, 16, 249, "Classwork", "short_answer",
       "[Classwork 5.16] Simplify each of the following expressions.\n(a) $7h^2 - 6h(5 - 2h)$\n(b) $(6v^2 - 5uv) - 3v(u + 2v)$",
       "(a) $19h^2 - 30h$\n(b) $-8uv$", title_num="#5.16")
cb.add(K, N, 17, 250, "Classwork", "short_answer",
       "[Classwork 5.17] Expand each of the following expressions.\n(a) $(m - 3)(2m + 5)$\n(b) $(4a - b)(3a - b)$",
       "(a) $2m^2 - m - 15$\n(b) $12a^2 - 7ab + b^2$", title_num="#5.17")
cb.add(K, N, 18, 251, "Classwork", "short_answer",
       "[Classwork 5.18] Expand each of the following expressions.\n(a) $(1 - 5g)(3 - g - 2g^2)$\n(b) $(5m + 2n - 6)(-5m + 2n)$",
       "(a) $3 - 16g + 3g^2 + 10g^3$\n(b) $-25m^2 + 4n^2 + 30m - 12n$", title_num="#5.18")
cb.add(K, N, 19, 251, "Classwork", "short_answer",
       "[Classwork 5.19] Simplify each of the following expressions.\n(a) $-3t^2 - (t - 5)^2$\n(b) $-4h(2h + x) + (x - 2h)(3x - 5h)$",
       "(a) $-4t^2 + 10t - 25$\n(b) $2h^2 - 15hx + 3x^2$", title_num="#5.19")

# ==================== 05.04 Concept Check (1 - 52) ====================
N = "05.04 Concept Check"
K = "concept_check"
# CC1 (p.216, #1-8)
cc1 = [
    (1, "Use index notation to represent $2 \\times 2 \\times 2 \\times 2$.", "$2^4$"),
    (2, "Use index notation to represent $3 \\times 3 \\times 3 \\times 3 \\times 7 \\times 7 \\times 7$.", "$3^4 \\times 7^3$"),
    (3, "Use index notation to represent $h \\times h \\times h$.", "$h^3$"),
    (4, "Use index notation to represent $x \\cdot x \\cdot x \\cdot x \\cdot x \\cdot y \\cdot y \\cdot y \\cdot y$.", "$x^5 y^4$"),
    (5, "Use index notation to represent $-5 \\times y \\times y \\times (y \\times 5 \\times y \\times 5y)$.", "$-5^3 y^5$"),
    (6, "Use index notation to represent $u \\times uv \\times (v \\times u) \\times uv \\times v \\times v^2$.", "$u^4 v^6$"),
    (7, "Evaluate $3^4$ without using a calculator.", "$81$"),
    (8, "Evaluate $(-2)^3 \\times 5^2$ without using a calculator.", "$-200$"),
]
for i, st, an in cc1:
    cb.add(K, N, i, 216, "Concept Check", "short_answer", f"[CC1 #{i}] {st}", an)

# CC2 (p.217, #1-4)
cc2 = [
    (9, 1, "Determine whether the following is true or false:\n$u^4 \\times u^2 = u^{4+2} = u^6$", "True", 1),
    (10, 2, "Determine whether the following is true or false:\n$x^5 \\times x^2 = x^{5 \\times 2} = x^{10}$", "False", 2),
    (11, 3, "Determine whether the following is true or false:\n$3^2 \\times 3^5 = 3^7$", "True", 1),
    (12, 4, "Determine whether the following is true or false:\n$5^3 \\times 2^4 = 10^7$", "False", 2),
]
for qn, orig, st, an, corr in cc2:
    cb.add(K, N, qn, 217, "Concept Check", "single_choice", f"[CC2 #{orig}] {st}", an, options=["True", "False"], correct=corr)

# CC3 (p.218, #1-2)
cb.add(K, N, 13, 218, "Concept Check", "single_choice", "[CC3 #1] $a^2 \\times a^3 \\times a^5 =$", "A",
       options=["$a^{10}$.", "$a^{11}$.", "$a^{25}$.", "$a^{30}$."], correct=1)
cb.add(K, N, 14, 218, "Concept Check", "single_choice", "[CC3 #2] $k^3 \\times 2k \\times k^4 =$", "A",
       options=["$2k^8$.", "$8k^8$.", "$2k^{12}$.", "$16k^{12}$."], correct=1)

# CC4 (p.231, #1-10)
cc4_yn = [
    (15, 1, "Determine whether $4x$ is a monomial or not.", "Yes"),
    (16, 2, "Determine whether $4xy$ is a monomial or not.", "Yes"),
    (17, 3, "Determine whether $7x^y z$ is a monomial or not.", "No"),
    (18, 4, "Determine whether $x^3 y^{10}$ is a monomial or not.", "Yes"),
    (19, 5, "Determine whether $\\frac{xy^5}{7}$ is a monomial or not.", "Yes"),
    (20, 6, "Determine whether $\\frac{8}{3x}$ is a monomial or not.", "No"),
]
for qn, orig, st, an in cc4_yn:
    cb.add(K, N, qn, 231, "Concept Check", "single_choice", f"[CC4 #{orig}] {st}", an, options=["Yes", "No"], correct=1 if an == "Yes" else 2)
cc4_coeff = [
    (21, 7, "Write down the coefficient of the monomial $-7x^5 y$.", "$-7$"),
    (22, 8, "Write down the coefficient of the monomial $xyz$.", "$1$"),
    (23, 9, "Write down the coefficient of the monomial $\\frac{xy^3}{5}$.", "$\\frac{1}{5}$"),
    (24, 10, "Write down the coefficient of the monomial $\\frac{3x^2}{4}$.", "$\\frac{3}{4}$"),
]
for qn, orig, st, an in cc4_coeff:
    cb.add(K, N, qn, 231, "Concept Check", "short_answer", f"[CC4 #{orig}] {st}", an)

# CC5 (p.232, #1-10)
cc5_poly = [
    (25, 1, "Determine whether the algebraic expression $2x^3 + 3^x - 5$ is a polynomial or not.", "No"),
    (26, 2, "Determine whether the algebraic expression $-x^4 + 4xy$ is a polynomial or not.", "Yes"),
    (27, 3, "Determine whether the algebraic expression $-\\frac{x}{2}$ is a polynomial or not.", "Yes"),
    (28, 4, "Determine whether the algebraic expression $\\frac{1}{x^2 - x - 2}$ is a polynomial or not.", "No"),
]
for qn, orig, st, an in cc5_poly:
    cb.add(K, N, qn, 232, "Concept Check", "single_choice", f"[CC5 #{orig}] {st}", an, options=["Yes", "No"], correct=1 if an == "Yes" else 2)
cb.add(K, N, 29, 232, "Concept Check", "short_answer", "[CC5 #5] Determine whether the polynomial $-x^2 - 3xy$ is a monomial, binomial or trinomial.", "Binomial")
cb.add(K, N, 30, 232, "Concept Check", "short_answer", "[CC5 #6] Determine whether the polynomial $5 - x + x^3$ is a monomial, binomial or trinomial.", "Trinomial")
cc5_tbl = [
    (31, 7, "$x^3 + 3x^2 - x + 4$", "$1, 3, -1, 4$"),
    (32, 8, "$-2x - x^2 - 3x^3$", "$-3, -1, -2, 0$"),
    (33, 9, "$-x - x^3 + 3$", "$-1, 0, -1, 3$"),
    (34, 10, "$-5 - \\frac{x}{4} + x^2 + x^3$", "$1, 1, -\\frac{1}{4}, -5$"),
]
for qn, orig, poly, an in cc5_tbl:
    cb.add(K, N, qn, 232, "Concept Check", "short_answer",
           f"[CC5 #{orig}] Referring to the table, for the polynomial {poly}, write down the coefficient of $x^3$ term, the coefficient of $x^2$ term, the coefficient of $x$ term and the constant term in order.",
           an, figure="cc5_5_tbl.png")

# CC6 (p.233, #1-6)
cb.add(K, N, 35, 233, "Concept Check", "single_choice", "[CC6 #1] The degree of the monomial $-4k^3$ is", "C",
       options=["$-4$.", "$0$.", "$3$.", "$4$."], correct=3)
cb.add(K, N, 36, 233, "Concept Check", "single_choice", "[CC6 #2] The degree of the monomial $3x^4 y^2$ is", "C",
       options=["$3$.", "$4$.", "$6$.", "$8$."], correct=3)
cc6_deg = [
    (37, 3, "Write down the degree of the polynomial $5 - x$.", "$1$"),
    (38, 4, "Write down the degree of the polynomial $4x^3 + 5x^6$.", "$6$"),
    (39, 5, "Write down the degree of the polynomial $3x^2 y + 4y^3$.", "$3$"),
    (40, 6, "Write down the degree of the polynomial $-4 + x^2 - x^3 y$.", "$4$"),
]
for qn, orig, st, an in cc6_deg:
    cb.add(K, N, qn, 233, "Concept Check", "short_answer", f"[CC6 #{orig}] {st}", an)

# CC7 (p.235, #1-3)
cb.add(K, N, 41, 235, "Concept Check", "single_choice", "[CC7 #1] When $k = -4$, $-7k + 8 =$", "D",
       options=["$-36$.", "$-20$.", "$19$.", "$36$."], correct=4)
cb.add(K, N, 42, 235, "Concept Check", "single_choice", "[CC7 #2] When $x = -2$, $x^2 - 2x =$", "D",
       options=["$-2$.", "$0$.", "$4$.", "$8$."], correct=4)
cb.add(K, N, 43, 235, "Concept Check", "single_choice", "[CC7 #3] When $h = 3$, $-h^3 + 2h + 1 =$", "B",
       options=["$-34$.", "$-20$.", "$-16$.", "$-2$."], correct=2)

# CC8 (p.240, #1-7)
cc8_like = [
    (44, 1, "Determine whether the given terms $3x, -5x$ are like terms or unlike terms.", "Like terms"),
    (45, 2, "Determine whether the given terms $-10m, -10$ are like terms or unlike terms.", "Unlike terms"),
    (46, 3, "Determine whether the given terms $2ab, 7ab, -ab$ are like terms or unlike terms.", "Like terms"),
    (47, 4, "Determine whether the given terms $5pq, 10p$ are like terms or unlike terms.", "Unlike terms"),
    (48, 5, "Determine whether the given terms $4a^2, 3a, 12$ are like terms or unlike terms.", "Unlike terms"),
    (49, 6, "Determine whether the given terms $2h^3 k, 2hk^3$ are like terms or unlike terms.", "Unlike terms"),
]
for qn, orig, st, an in cc8_like:
    cb.add(K, N, qn, 240, "Concept Check", "single_choice", f"[CC8 #{orig}] {st}", an,
           options=["Like terms", "Unlike terms"], correct=1 if an == "Like terms" else 2)
cb.add(K, N, 50, 240, "Concept Check", "short_answer",
       "[CC8 #7] Suppose that $m$ and $n$ are positive integral constants. If $7p^m q^4$ and $-4p^3 q^n$ are like terms, write down the values of $m$ and $n$.",
       "$m = 3, n = 4$")

# CC9 (p.248, #1-2)
cb.add(K, N, 51, 248, "Concept Check", "single_choice", "[CC9 #1] $4(5a - 1) =$", "C",
       options=["$9a - 5$.", "$20a - 1$.", "$20a - 4$.", "$20a - 5$."], correct=3)
cb.add(K, N, 52, 248, "Concept Check", "single_choice", "[CC9 #2] $-3(x - 3y) =$", "C",
       options=["$-3x + 6y$.", "$-3x - 6y$.", "$-3x + 9y$.", "$-3x - 9y$."], correct=3)

# ==================== 05.05 Discussion Corner (1 - 3) ====================
N = "05.05 Discussion Corner"
K = "discussion_corner"
cb.add(K, N, 1, 226, "Discussion Corner", "short_answer",
       "[DC1 #1] Determine whether each of the following is an odd number or an even number, where $k$ is a positive integer.\n(a) $2k$\n(b) $2k + 1$",
       "(a) Even number\n(b) Odd number")
cb.add(K, N, 2, 226, "Discussion Corner", "short_answer",
       "[DC1 #2] Find the value of each of the following expressions, where $k$ is a positive integer.\n(a) $(-1)^2$\n(b) $(-1)^{2k}$\n(c) $(-1)^{2k + 1}$",
       "(a) $1$\n(b) $1$\n(c) $-1$")
cb.add(K, N, 3, 226, "Discussion Corner", "short_answer",
       "[DC1 #3] Suppose that $n$ is a positive integer and $a$ is a positive number. Determine the sign of $(-a)^n$ under various conditions. Hence, simplify $(-a)^n$ under those conditions.",
       "When $n$ is an even number, $(-a)^n$ is positive, so $(-a)^n = a^n$.\nWhen $n$ is an odd number, $(-a)^n$ is negative, so $(-a)^n = -a^n$.")

# ==================== 05.06 Consolidation (1 - 26) ====================
N = "05.06 Consolidation"
K = "consolidation"
# C1 (p.221, #1-4)
cb.add(K, N, 1, 221, "Consolidation", "short_answer",
       "[C1 #1] Simplify each of the following expressions.\n(a) $x^6 \\times x^{10}$\n(b) $8u(u^7)$\n(c) $7k^6 \\cdot (-5k^4)$\n(d) $s^2 \\cdot (-5s^5) \\cdot (-2s)$",
       "(a) $x^{16}$\n(b) $8u^8$\n(c) $-35k^{10}$\n(d) $10s^8$")
cb.add(K, N, 2, 221, "Consolidation", "short_answer",
       "[C1 #2] Simplify each of the following expressions.\n(a) $\\frac{h^8}{h^{15}}$\n(b) $m^9 \\div (-3m^3)$\n(c) $\\frac{-5r^8}{10r^3}$\n(d) $-6a^4 \\times \\left(-\\frac{4}{a^6}\\right)$",
       "(a) $\\frac{1}{h^7}$\n(b) $-\\frac{m^6}{3}$\n(c) $-\\frac{r^5}{2}$\n(d) $\\frac{24}{a^2}$")
cb.add(K, N, 3, 221, "Consolidation", "short_answer",
       "[C1 #3] (a) Simplify $r^3 \\times r^4$.\n(b) Simplify $\\frac{r^{15}}{r^3 \\times r^4}$.",
       "(a) $r^7$\n(b) $r^8$")
cb.add(K, N, 4, 221, "Consolidation", "short_answer",
       "[C1 #4] Suppose that $a^m = 32$ and $a^n = 4$, where $m$ and $n$ are positive integers.\n(a) Find the value of $a^{m + n}$.\n(b) Find the value of $a^{m - n}$.",
       "(a) $128$\n(b) $8$")

# C2 (p.227, #1-7)
cb.add(K, N, 5, 227, "Consolidation", "short_answer",
       "[C2 #1] Simplify each of the following expressions.\n(a) $b^4(b^2)^3$\n(b) $-\\frac{4n^9}{(n^2)^2}$\n(c) $(-v^4 \\cdot v)^4$\n(d) $(-c^5)^2 \\div (c^3)^6$",
       "(a) $b^{10}$\n(b) $-4n^5$\n(c) $v^{20}$\n(d) $\\frac{1}{c^8}$")
cb.add(K, N, 6, 227, "Consolidation", "short_answer",
       "[C2 #2] Simplify each of the following expressions.\n(a) $m(mn)^5$\n(b) $(3a)^4 \\div a^7$\n(c) $\\left(\\frac{h}{k}\\right)^5 \\div h^3$\n(d) $x^8 \\left(-\\frac{2}{x}\\right)^3$",
       "(a) $m^6 n^5$\n(b) $\\frac{81}{a^3}$\n(c) $\\frac{h^2}{k^5}$\n(d) $-8x^5$")
cb.add(K, N, 7, 227, "Consolidation", "short_answer",
       "[C2 #3] Simplify each of the following expressions.\n(a) $(p^3 q)^2$\n(b) $\\left(\\frac{d^3}{2}\\right)^4$\n(c) $\\frac{(uv^2)^2}{u^3}$\n(d) $\\left(\\frac{g^3}{r}\\right)^5 \\times g^2$",
       "(a) $p^6 q^2$\n(b) $\\frac{d^{12}}{16}$\n(c) $\\frac{v^4}{u}$\n(d) $\\frac{g^{17}}{r^5}$")
cb.add(K, N, 8, 227, "Consolidation", "short_answer",
       "[C2 #4] Simplify each of the following expressions.\n(a) $\\left(\\frac{b^4}{bc}\\right)^2$\n(b) $(-k^2 x \\cdot k^2)^3$\n(c) $st\\left(\\frac{s^3}{t^5}\\right)^4$\n(d) $\\frac{y^{12} z^7}{(y^2 z^3)^5}$",
       "(a) $\\frac{b^6}{c^2}$\n(b) $-k^{12} x^3$\n(c) $\\frac{s^{13}}{t^{19}}$\n(d) $\\frac{y^2}{z^8}$")
cb.add(K, N, 9, 227, "Consolidation", "short_answer",
       "[C2 #5] Simplify each of the following expressions.\n(a) (i) $x^8 \\div x^2 \\times x^3$\n(ii) $x^8 \\div (x^2 \\times x^3)$\n(b) Suppose $x > 1$. Are the results of (a)(i) and (a)(ii) equal?",
       "(a) (i) $x^9$  (ii) $x^3$\n(b) No")
cb.add(K, N, 10, 227, "Consolidation", "short_answer",
       "[C2 #6] Suppose that $x^k = 8$, where $x > 0$ and $k$ is a positive integer.\n(a) Find the value of $(x^k)^2$.\n(b) Find the value of $x^{2k}$.",
       "(a) $64$\n(b) $64$")
cb.add(K, N, 11, 227, "Consolidation", "short_answer",
       "[C2 #7] It is given that $n$ is a positive integer.\n(a) Simplify $(-x^3 y)^n$, where $n$ is an odd number.\n(b) Simplify $(-x^3 y)^n$, where $n$ is an even number.",
       "(a) $-x^{3n} y^n$\n(b) $x^{3n} y^n$")

# C3 (p.236, #1-4)
cb.add(K, N, 12, 236, "Consolidation", "short_answer",
       "[C3 #1] Determine whether each of the following statements is true or false.\n(a) $5u^2$ is a monomial.\n(b) The degree of the monomial $5u^2$ is $5$.\n(c) $k^{2x} + 3k^x - 4$ is a polynomial.\n(d) A polynomial consisting of three terms is called a binomial.",
       "(a) True\n(b) False\n(c) False\n(d) False")
cb.add(K, N, 13, 236, "Consolidation", "short_answer",
       "[C3 #2] Consider the polynomial $2x^4 + x^3 - 9 + 2x^5$.\n(a) How many terms does the polynomial have?\n(b) (i) What is the coefficient of the $x^3$ term of the polynomial?  (ii) What is the coefficient of the $x^2$ term of the polynomial?\n(c) What is the constant term of the polynomial?\n(d) What is the degree of the polynomial?\n(e) Arrange the terms of the polynomial in ascending powers of $x$.",
       "(a) $4$\n(b) (i) $1$  (ii) $0$\n(c) $-9$\n(d) $5$\n(e) $-9 + x^3 + 2x^4 + 2x^5$")
cb.add(K, N, 14, 236, "Consolidation", "short_answer",
       "[C3 #3] Consider the polynomial $3x^2 - 6x + 1 - 9x^4$.\n(a) Arrange the terms of the polynomial in descending powers of $x$.\n(b) Find the value of the polynomial when $x = 0$.",
       "(a) $-9x^4 + 3x^2 - 6x + 1$\n(b) $1$")
cb.add(K, N, 15, 236, "Consolidation", "short_answer",
       "[C3 #4] Consider the polynomial $3ab^2 + 6a^2 b^3 - 2b^4$.\n(a) What is the degree of the polynomial?\n(b) Find the value of the polynomial when $a = 1$ and $b = -1$.",
       "(a) $5$\n(b) $-5$")

# C4 (p.244, #1-6)
cb.add(K, N, 16, 244, "Consolidation", "short_answer",
       "[C4 #1] Determine whether each of the following polynomials has like terms or not.\n(a) $3r + 5s$\n(b) $4a + 4b + 4$\n(c) $5u - 4 - 3u$\n(d) $2x + 6z + 5 - 3y$\n(e) $-5 + 7b^2 - 4b + 3$\n(f) $-3mn + 2mn^2 + mn^2$",
       "(a) No\n(b) No\n(c) Yes\n(d) No\n(e) Yes\n(f) Yes")
cb.add(K, N, 17, 244, "Consolidation", "short_answer",
       "[C4 #2] Simplify each of the following polynomials.\n(a) $4h + 7k - 2k - 6h$\n(b) $10 - 3uv - 5 + 2uv$\n(c) $2x^2 + 3 - 2 - 5x^2$\n(d) $5k - 2k^2 - 7k^2 + k$",
       "(a) $-2h + 5k$\n(b) $5 - uv$\n(c) $-3x^2 + 1$\n(d) $6k - 9k^2$")
cb.add(K, N, 18, 244, "Consolidation", "short_answer",
       "[C4 #3] Simplify each of the following expressions.\n(a) $(5m + 3) + (m - 2)$\n(b) $(4p + 9q) - (5r - 2q)$\n(c) $(2a^2 + 3) + (1 - 4a - 3a^2)$\n(d) $(3s^2 - 5s - 4) - (7s^2 + s + 2)$",
       "(a) $6m + 1$\n(b) $4p + 11q - 5r$\n(c) $-a^2 - 4a + 4$\n(d) $-4s^2 - 6s - 6$")
cb.add(K, N, 19, 244, "Consolidation", "short_answer",
       "[C4 #4] Karen has $(2x - 1)$ pencils. Ben has $(3x + 2)$ pencils.\n(a) Express the total number of pencils that Karen and Ben have in terms of $x$.\n(b) If $x = 3$, find the total number of pencils that Karen and Ben have.",
       "(a) $5x + 1$\n(b) $16$")
cb.add(K, N, 20, 244, "Consolidation", "short_answer",
       "[C4 #5] Simplify each of the following expressions.\n(a) $(a^2 - 3ab - 3b^2) + (2a^2 + ab - 4b^2)$\n(b) $(r^3 - 3rs^2 - 2s^3) - (-s^3 + r^2 s - 2r^3)$",
       "(a) $3a^2 - 2ab - 7b^2$\n(b) $3r^3 - r^2 s - 3rs^2 - s^3$")
cb.add(K, N, 21, 244, "Consolidation", "short_answer",
       "[C4 #6] Simplify each of the following expressions.\n(a) $(4x - 3) + (2x - 5y) - (4y - 5)$\n(b) $(6a^2 b - 5b - 3) - (-2a^2 b + 7) + (4 - 5b)$",
       "(a) $6x - 9y + 2$\n(b) $8a^2 b - 10b - 6$")

# C5 (p.252, #1-5)
cb.add(K, N, 22, 252, "Consolidation", "short_answer",
       "[C5 #1] Expand each of the following expressions.\n(a) $(4 + x) \\cdot x$\n(b) $(2d - 3)(-5d)$\n(c) $-5y \\cdot (y^2 - 4)$\n(d) $-p^2(5 - p^2)$\n(e) $-4b \\cdot (3b - 2c)$\n(f) $(5w - 3z) \\times (-wz)$",
       "(a) $4x + x^2$\n(b) $-10d^2 + 15d$\n(c) $-5y^3 + 20y$\n(d) $-5p^2 + p^4$\n(e) $-12b^2 + 8bc$\n(f) $-5w^2 z + 3wz^2$")
cb.add(K, N, 23, 252, "Consolidation", "short_answer",
       "[C5 #2] Expand each of the following expressions.\n(a) $-4h(1 + 3h - h^2)$\n(b) $(3k^3 + k^2 - 5) \\cdot 2k$\n(c) $(a^2 - b + 4) \\times ab$",
       "(a) $-4h - 12h^2 + 4h^3$\n(b) $6k^4 + 2k^3 - 10k$\n(c) $a^3 b - ab^2 + 4ab$")
cb.add(K, N, 24, 252, "Consolidation", "short_answer",
       "[C5 #3] Expand each of the following expressions.\n(a) $(5p - 1)(3 + p)$\n(b) $(4h + 1)(2k - 3)$\n(c) $(m - 2n)(m + 5)$\n(d) $(b - 7c)(3b + c)$",
       "(a) $5p^2 + 14p - 3$\n(b) $8hk - 12h + 2k - 3$\n(c) $m^2 - 2mn + 5m - 10n$\n(d) $3b^2 - 20bc - 7c^2$")
cb.add(K, N, 25, 252, "Consolidation", "short_answer",
       "[C5 #4] Expand each of the following expressions.\n(a) $(v^2 + 3v + 5)(v - 2)$\n(b) $(q - 5r)(3q - r + 4)$",
       "(a) $v^3 + v^2 - v - 10$\n(b) $3q^2 - 16qr + 5r^2 + 4q - 20r$")
cb.add(K, N, 26, 252, "Consolidation", "short_answer",
       "[C5 #5] Simplify each of the following expressions.\n(a) $3(a^2 - 2) + (a^2 + 1)$\n(b) $(h - 3k) - 2(k - h)$\n(c) $2g(3g + 1) - (g^2 + 3g)$\n(d) $(5rs - 2r) + (3r + s - 1)(5r)$",
       "(a) $4a^2 - 5$\n(b) $3h - 5k$\n(c) $5g^2 - g$\n(d) $15r^2 + 10rs - 7r$")

# ==================== 05.07 Exercise 5.1 (1 - 34) ====================
N = "05.07 Exercise 5.1"
K = "ex5_1"
ex51 = [
    (1, 228, "Warm-up", "Use index notation to represent each of the following expressions.\n(a) $h \\times h \\times h \\times h \\times h$\n(b) $n \\times n \\times n \\times n \\times n \\times n$\n(c) $3 \\times 3 \\times a \\times a \\times a \\times a$\n(d) $7 \\times 7 \\times 7 \\times 7 \\times x \\times x \\times x$", "(a) $h^5$\n(b) $n^6$\n(c) $3^2 a^4$\n(d) $7^4 x^3$"),
    (2, 228, "Warm-up", "Determine whether each of the following must be true.\n(a) $x^2(x^3) = x^6$\n(b) $m^{12} \\div m^4 = m^8$\n(c) $(k^2)^4 = k^8$\n(d) $(uv)^5 = u^5 + v^5$", "(a) No\n(b) Yes\n(c) Yes\n(d) No"),
    (3, 228, "Level 1", "Simplify each of the following expressions and represent the answer in index notation.\n(a) $2^5 \\times 2^2$ (base $= 2$)\n(b) $7^3 \\cdot 7$ (base $= 7$)\n(c) $5^2 \\cdot 5^6$ (base $= 5$)", "(a) $2^7$\n(b) $7^4$\n(c) $5^8$"),
    (4, 228, "Level 1", "Simplify each of the following expressions.\n(a) $m^3 \\times m^4$\n(b) $k(k^9)$\n(c) $s^8 \\cdot s^5$", "(a) $m^7$\n(b) $k^{10}$\n(c) $s^{13}$"),
    (5, 228, "Level 1", "Simplify each of the following expressions.\n(a) $8u(u^7)$\n(b) $3t^7 \\cdot 2t^7$\n(c) $y^3 \\times 3 \\times 10y^{10}$", "(a) $8u^8$\n(b) $6t^{14}$\n(c) $30y^{13}$"),
    (6, 228, "Level 1", "Simplify each of the following expressions.\n(a) $-4a^3 \\times 8a^4$\n(b) $5h^5 \\cdot (-2h)$\n(c) $-6b^6 \\cdot (-3) \\cdot b^4$", "(a) $-32a^7$\n(b) $-10h^6$\n(c) $18b^{10}$"),
    (7, 228, "Level 1", "Simplify each of the following expressions and represent the answer in index notation.\n(a) $5^8 \\div 5^3$ (base $= 5$)\n(b) $3^2 \\div 3^9$ (base $= 3$)\n(c) $\\frac{11^7}{11}$ (base $= 11$)\n(d) $\\frac{2^3}{2^7}$ (base $= 2$)", "(a) $5^5$\n(b) $\\frac{1}{3^7}$\n(c) $11^6$\n(d) $\\frac{1}{2^4}$"),
    (8, 228, "Level 1", "Simplify each of the following expressions.\n(a) $a^2 \\div a^{10}$\n(b) $u^9 \\div u$\n(c) $\\frac{c}{c^8}$\n(d) $\\frac{m^{11}}{m^7}$", "(a) $\\frac{1}{a^8}$\n(b) $u^8$\n(c) $\\frac{1}{c^7}$\n(d) $m^4$"),
    (9, 228, "Level 1", "Simplify each of the following expressions.\n(a) $5h \\div h^3$\n(b) $x^{11} \\div (-18x^5)$\n(c) $\\frac{-10b^4}{2b^{13}}$\n(d) $\\frac{5g^7}{15g^2}$", "(a) $\\frac{5}{h^2}$\n(b) $-\\frac{x^6}{18}$\n(c) $-\\frac{5}{b^9}$\n(d) $\\frac{g^5}{3}$"),
    (10, 228, "Level 1", "Simplify each of the following expressions.\n(a) $-3y^{12} \\div (3y)$\n(b) $2k^4 \\div (12k^9)$\n(c) $\\frac{-5n^7}{-35n^3}$\n(d) $\\frac{7s^7}{-28s^{14}}$", "(a) $-y^{11}$\n(b) $\\frac{1}{6k^5}$\n(c) $\\frac{n^4}{7}$\n(d) $-\\frac{1}{4s^7}$"),
    (11, 228, "Level 1", "Simplify each of the following expressions and represent the answer in index notation.\n(a) $(5^6)^2$ (base $= 5$)\n(b) $(2^3)^3$ (base $= 2$)\n(c) $(3^2)^5$ (base $= 3$)\n(d) $-(7^2)^4$ (base $= 7$)", "(a) $5^{12}$\n(b) $2^9$\n(c) $3^{10}$\n(d) $-7^8$"),
    (12, 228, "Level 1", "Simplify each of the following expressions.\n(a) $(a^2)^5$\n(b) $(b^6)^4$\n(c) $-(c^4)^3$\n(d) $-(u^5)^2$", "(a) $a^{10}$\n(b) $b^{24}$\n(c) $-c^{12}$\n(d) $-u^{10}$"),
    (13, 229, "Level 1", "Simplify each of the following expressions.\n(a) $(hk)^5$\n(b) $(4a)^3$\n(c) $(3x)^4$", "(a) $h^5 k^5$\n(b) $64a^3$\n(c) $81x^4$"),
    (14, 229, "Level 1", "Simplify each of the following expressions.\n(a) $\\left(\\frac{v}{u}\\right)^3$\n(b) $\\left(\\frac{c}{3}\\right)^4$\n(c) $\\left(\\frac{2}{n}\\right)^5$", "(a) $\\frac{v^3}{u^3}$\n(b) $\\frac{c^4}{81}$\n(c) $\\frac{32}{n^5}$"),
    (15, 229, "Level 1", "Simplify each of the following expressions.\n(a) $c^3 c^7 \\times c^4$\n(b) $\\frac{2p^{13} \\times p^2}{p^9}$\n(c) $-8w^8 \\div w^3 \\times 7w^7$", "(a) $c^{14}$\n(b) $2p^6$\n(c) $-56w^{12}$"),
    (16, 229, "Level 1", "Simplify each of the following expressions.\n(a) $\\frac{a^{17}}{a^3 \\times a^{10}}$\n(b) $9v^{11} \\div (-v^7 \\times 3v^8)$\n(c) $2m^7 \\div (8m^{11} \\div m^9)$", "(a) $a^4$\n(b) $-\\frac{3}{v^4}$\n(c) $\\frac{m^5}{4}$"),
    (17, 229, "Level 1", "Simplify each of the following expressions.\n(a) $b^7(b^3)^2$\n(b) $2m^{16} \\div (m^2)^5$\n(c) $\\frac{12(x^8)^3}{4x^5}$", "(a) $b^{13}$\n(b) $2m^6$\n(c) $3x^{19}$"),
    (18, 229, "Level 1", "Simplify each of the following expressions.\n(a) $(c^2 \\times c)^5$\n(b) $(n^6 \\div n^2)^3$\n(c) $2(u^2 u^3)^4$", "(a) $c^{15}$\n(b) $n^{12}$\n(c) $2u^{20}$"),
    (19, 229, "Level 1", "Simplify each of the following expressions.\n(a) $(mn)^3 \\div m^2$\n(b) $-b^3(2b)^5$\n(c) $y^5 \\times (-3y)^4$", "(a) $mn^3$\n(b) $-32b^8$\n(c) $81y^9$"),
    (20, 229, "Level 1", "Simplify each of the following expressions.\n(a) $\\left(\\frac{p}{r}\\right)^7 \\div p^4$\n(b) $\\left(\\frac{2}{s}\\right)^4 \\times s^9$\n(c) $-x^4 \\cdot \\left(\\frac{x}{3}\\right)^3$", "(a) $\\frac{p^3}{r^7}$\n(b) $16s^5$\n(c) $-\\frac{x^7}{27}$"),
    (21, 229, "Level 1", "Simplify each of the following expressions.\n(a) $(k^2 x)^5$\n(b) $(3m^4)^3$\n(c) $(a^2 b^3)^6$\n(d) $(-2y^2)^4$", "(a) $k^{10} x^5$\n(b) $27m^{12}$\n(c) $a^{12} b^{18}$\n(d) $16y^8$"),
    (22, 229, "Level 1", "Simplify each of the following expressions.\n(a) $\\left(\\frac{s}{r^5}\\right)^4$\n(b) $\\left(\\frac{h^4}{10}\\right)^2$\n(c) $\\left(-\\frac{u^5}{v^2}\\right)^3$\n(d) $\\left(\\frac{2c^4}{n^6}\\right)^5$", "(a) $\\frac{s^4}{r^{20}}$\n(b) $\\frac{h^8}{100}$\n(c) $-\\frac{u^{15}}{v^6}$\n(d) $\\frac{32c^{20}}{n^{30}}$"),
    (23, 229, "Level 1", "A pocket calculator has limited digits. It cannot find the values of large numbers such as $2^{2020}$ and $2^{2017}$.\n(a) Without using a calculator, find the value of $\\frac{2^{2020}}{2^{2017}}$.\n(b) What is the value of $\\frac{5^{4096}}{5^{4098}}$?", "(a) $8$\n(b) $\\frac{1}{25}$"),
    (24, 229, "Level 1", "It is given that $4^3 = 64$.\n(a) Express $64^5$ as a power of $4$.\n(b) Without using a calculator, find the value of $\\frac{64^5}{4^{13}}$.", "(a) $4^{15}$\n(b) $16$"),
    (25, 230, "Level 2", "Simplify each of the following expressions.\n(a) $-a^7 b^5 \\div (a^9 b)$\n(b) $\\frac{3h^{11}}{k^7} \\times \\frac{k^{10}}{3h^{15}}$", "(a) $-\\frac{b^4}{a^2}$\n(b) $\\frac{k^3}{h^4}$"),
    (26, 230, "Level 2", "Simplify each of the following expressions.\n(a) $\\frac{15m^{15} n^2}{5m^4 n^9}$\n(b) $g^5 \\times \\frac{3s}{g^3} \\div (-6s^6)$", "(a) $\\frac{3m^{11}}{n^7}$\n(b) $-\\frac{g^2}{2s^5}$"),
    (27, 230, "Level 2", "Simplify each of the following expressions.\n(a) $pq^5 \\times \\frac{q}{p^5}$\n(b) $\\frac{6c^8}{d^{13}} \\div (2c^3 d)$", "(a) $\\frac{q^6}{p^4}$\n(b) $\\frac{3c^5}{d^{14}}$"),
    (28, 230, "Level 2", "Simplify each of the following expressions.\n(a) $(h^2 k^5)^3 \\times h^2 k$\n(b) $-xy^7 \\div (x^5 y^3)^2$", "(a) $h^8 k^{16}$\n(b) $-\\frac{y}{x^9}$"),
    (29, 230, "Level 2", "Simplify each of the following expressions.\n(a) $-a^3 b^5 \\cdot \\left(\\frac{a}{b^3}\\right)^4$\n(b) $\\left(\\frac{m^7}{n^2}\\right)^3 \\div (m^9 n^5)$", "(a) $-\\frac{a^7}{b^7}$\n(b) $\\frac{m^{12}}{n^{11}}$"),
    (30, 230, "Level 2", "Simplify each of the following expressions.\n(a) $(uv^4)^2 \\div (v^3)^4$\n(b) $(rs)^3 \\left(-\\frac{2r^2}{s}\\right)^2$", "(a) $\\frac{u^2}{v^4}$\n(b) $4r^7 s$"),
    (31, 230, "Challenging", "Simplify each of the following expressions.\n(a) $-\\frac{9}{(u^2)^3} \\left(-\\frac{3v^5}{u^4 v^{10}}\\right)$\n(b) $(4s^4 t)(-5t^5) \\div (8s^7 t^2)$", "(a) $\\frac{27}{u^{10} v^5}$\n(b) $-\\frac{5t^4}{2s^3}$"),
    (32, 230, "Challenging", "Simplify each of the following expressions.\n(a) $\\frac{(4c^3 w^2)^2}{(2cw)^3}$\n(b) $\\left(\\frac{3m^6}{n^7}\\right)^3 \\div \\left(-\\frac{m^2}{n^3}\\right)^5$", "(a) $2c^3 w$\n(b) $-\\frac{27m^8}{n^6}$"),
    (33, 230, "Challenging", "Simplify each of the following expressions.\n(a) $[h(k^4)^3]^2$\n(b) $\\frac{(ab^2 c)^3}{c^7}$", "(a) $h^2 k^{24}$\n(b) $\\frac{a^3 b^6}{c^4}$"),
    (34, 230, "Challenging", "Simplify each of the following expressions.\n(a) $\\left[\\frac{(-m^3)^2}{n}\\right]^5$\n(b) $\\left(qs \\times \\frac{-2s^4}{r^2}\\right)^3$", "(a) $\\frac{m^{30}}{n^5}$\n(b) $-\\frac{8q^3 s^{15}}{r^6}$"),
]
for qn, pg, lv, st, an in ex51:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 05.08 Exercise 5.2 (1 - 27) ====================
N = "05.08 Exercise 5.2"
K = "ex5_2"
ex52 = [
    (1, 237, "Warm-up", "Determine whether each of the following polynomials is arranged in ascending powers or descending powers of the variable.\n(a) $x^2 - x + 5$\n(b) $-2 + 5x + 3x^3$", "(a) Descending powers\n(b) Ascending powers", None),
    (2, 237, "Warm-up", "Determine whether each of the following polynomials is arranged in ascending powers or descending powers of the variable.\n(a) $-1 - 4y + 2y^2$\n(b) $y^3 - 3y^2 + 5$", "(a) Ascending powers\n(b) Descending powers", None),
    (3, 237, "Warm-up", "Find the value of each of the following polynomials with the given value(s) of the variable(s).\n(a) $3x + 1, x = 2$\n(b) $5 - 4y, y = 3$", "(a) $7$\n(b) $-7$", None),
    (4, 237, "Warm-up", "Find the value of each of the following polynomials with the given value(s) of the variable(s).\n(a) $m - 7n, m = 0$ and $n = 2$\n(b) $2h + k - 1, h = -2$ and $k = 3$", "(a) $-14$\n(b) $-2$", None),
    (5, 237, "Level 1", "Determine whether each of the following expressions is a monomial or not.\n(a) $1$\n(b) $-5m$\n(c) $2^k$\n(d) $-3b^3$\n(e) $-8x^y$\n(f) $p^2 q$\n(g) $\\frac{5r}{s}$\n(h) $\\frac{1}{7}ac$", "(a) Yes\n(b) Yes\n(c) No\n(d) Yes\n(e) No\n(f) Yes\n(g) No\n(h) Yes", None),
    (6, 237, "Level 1", "Determine whether each of the following expressions is a polynomial or not.\n(a) $-10$\n(b) $3abc$\n(c) $2^h - 5k$\n(d) $u^2 - 4uv + 3v^2$\n(e) $\\frac{5}{x + 1}$\n(f) $\\frac{m^2}{2} - \\frac{5m}{4} + 3$\n(g) $\\frac{r^2}{5s^2} + \\frac{3s}{r} - 2$\n(h) $-\\frac{x}{x + 2y - 3}$", "(a) Yes\n(b) Yes\n(c) No\n(d) Yes\n(e) No\n(f) Yes\n(g) No\n(h) No", None),
    (7, 237, "Level 1", "Write down the coefficient of each of the following monomials.\n(a) $x$\n(b) $-5mn$\n(c) $-pq^2$\n(d) $\\frac{1}{4}abc$", "(a) $1$\n(b) $-5$\n(c) $-1$\n(d) $\\frac{1}{4}$", None),
    (8, 237, "Level 1", "Write down the degree of each of the following monomials.\n(a) $-3$\n(b) $2y$\n(c) $9h^3 k$\n(d) $-4r^2 s^3$", "(a) $0$\n(b) $1$\n(c) $4$\n(d) $5$", None),
    (9, 237, "Level 1", "Consider the monomial $6x^2 y^n$, where $n$ is a positive integral constant.\n(a) What is the coefficient of the monomial?\n(b) If the degree of the monomial is $5$, find the value of $n$.", "(a) $6$\n(b) $3$", None),
    (10, 237, "Level 1", "Complete the following table (give the number of terms, coefficients of $x^3$, $x^2$, $x$ terms, constant term and degree in order).\n(a) $x^3 + 2x^2 - x - 7$\n(b) $3x^2 - 2x^3 + 5$\n(c) $3 + 4x^5$\n(d) $-x^2 - \\frac{x}{2} + 4x^4$", "(a) $4, 1, 2, -1, -7, 3$\n(b) $3, -2, 3, 0, 5, 3$\n(c) $2, 0, 0, 0, 3, 5$\n(d) $3, 0, -1, -\\frac{1}{2}, 0, 4$", "ex5_2_q10.png"),
    (11, 238, "Level 1", "Consider the polynomial $2x^n - x - 6$, where $n$ is a positive integral constant.\n(a) What is the constant term of the polynomial?\n(b) If the degree of the polynomial is $3$, find the value of $n$.", "(a) $-6$\n(b) $3$", None),
    (12, 238, "Level 1", "Complete the following table (give the constant term, degree and term(s) with the highest degree in order).\n(a) $6x^3 + xy - 4y^2$\n(b) $-2x^3 - x^2 y^2 + \\frac{1}{4}$\n(c) $7 + x - 2y + 3xy$\n(d) $-2x^2 y^3 - 5xy^2 + x^4 y$", "(a) $0, 3, 6x^3$\n(b) $\\frac{1}{4}, 4, -x^2 y^2$\n(c) $7, 2, 3xy$\n(d) $0, 5, -2x^2 y^3, x^4 y$", "ex5_2_q12.png"),
    (13, 238, "Level 1", "Arrange the terms of each of the following polynomials in ascending powers of the variable.\n(a) $x - 3x^3 + 5x^2 + 5$\n(b) $8a^2 - 5 + 3a - 2a^4$\n(c) $3b^2 - 4 + b^5$\n(d) $h^6 - 2h^4 + 2h^5 - 6h^2$", "(a) $5 + x + 5x^2 - 3x^3$\n(b) $-5 + 3a + 8a^2 - 2a^4$\n(c) $-4 + 3b^2 + b^5$\n(d) $-6h^2 - 2h^4 + 2h^5 + h^6$", None),
    (14, 238, "Level 1", "Arrange the terms of each of the following polynomials in descending powers of the variable.\n(a) $2u^2 - 3 + 5u^4 - 5u$\n(b) $3m^2 - 8 - 2m^4$\n(c) $p^5 - 1 - 3p^4 - p^2$\n(d) $3k^3 - 2k^6 - k^5 + 7k$", "(a) $5u^4 + 2u^2 - 5u - 3$\n(b) $-2m^4 + 3m^2 - 8$\n(c) $p^5 - 3p^4 - p^2 - 1$\n(d) $-2k^6 - k^5 + 3k^3 + 7k$", None),
    (15, 238, "Level 1", "Find the value of each of the following polynomials with the given value of the variable.\n(a) $3x^2 + 1, x = -1$\n(b) $b^2 - 4b - 3, b = 2$\n(c) $s^3 - 2s - 4, s = 3$\n(d) $-1 + 6z^2 - 4z^3, z = -2$", "(a) $4$\n(b) $-7$\n(c) $17$\n(d) $55$", None),
    (16, 238, "Level 1", "Find the value of each of the following polynomials with the given values of the variables.\n(a) $c^2 + d - 1, c = 2$ and $d = -5$\n(b) $hk + 2h + 7, h = 1$ and $k = -4$\n(c) $st - 5s + 2t, s = -1$ and $t = 6$\n(d) $3u^2 - 2uv - v^2, u = 0$ and $v = -3$", "(a) $-2$\n(b) $5$\n(c) $11$\n(d) $-9$", None),
    (17, 238, "Level 1", "Find the value of the polynomial $x^3 - 4x + 3$ with each of the following values of $x$.\n(a) $x = 2$\n(b) $x = -2$\n(c) $x = -4$", "(a) $3$\n(b) $3$\n(c) $-45$", None),
    (18, 238, "Level 1", "Find the value of the polynomial $a^2 - ab + b^2$ with each of the following values of $a$ and $b$.\n(a) $a = 5$ and $b = 0$\n(b) $a = 1$ and $b = -4$\n(c) $a = -2$ and $b = -1$", "(a) $25$\n(b) $21$\n(c) $3$", None),
    (19, 238, "Level 1", "Consider the polynomial $3k^2 - k^3 - 1 + 2k$.\n(a) What is the coefficient of the $k^3$ term of the polynomial?\n(b) What is the degree of the polynomial?\n(c) Arrange the terms of the polynomial in ascending powers of $k$.\n(d) Find the value of the polynomial when $k = 2$.", "(a) $-1$\n(b) $3$\n(c) $-1 + 2k + 3k^2 - k^3$\n(d) $7$", None),
    (20, 238, "Level 1", "In a shop, the price of each T-shirt is $\\$p$. The corresponding daily income in selling the T-shirts is $\\$(100p - p^2)$.\n(a) Suppose that $p = 60$. Find the corresponding daily income in selling the T-shirts.\n(b) Suppose that $p = 50$. Find the corresponding daily income in selling the T-shirts.", "(a) $\\$2400$\n(b) $\\$2500$", None),
    (21, 239, "Level 2", "Arrange the terms of each of the following polynomials in ascending powers of $x$.\n(a) $3ax^2 + 5ax - 2 + 4a^2 x^4$\n(b) $x^3 + 6a^2 x - 8k^3 - 12ax^2$", "(a) $-2 + 5ax + 3ax^2 + 4a^2 x^4$\n(b) $-8k^3 + 6a^2 x - 12ax^2 + x^3$", None),
    (22, 239, "Level 2", "Arrange the terms of each of the following polynomials in descending powers of $y$.\n(a) $-xy^3 + 4x^2 y + 5y^2 - 2xy^4$\n(b) $3x^2 + xy^3 - 2y + 5x^2 y^4$", "(a) $-2xy^4 - xy^3 + 5y^2 + 4x^2 y$\n(b) $5x^2 y^4 + xy^3 - 2y + 3x^2$", None),
    (23, 239, "Level 2", "Find the value of each of the following polynomials with the given value of the variable.\n(a) $m^4 - 3m^3 + 2m - 1, m = -2$\n(b) $3k^2 + 4k - 1, k = -\\frac{1}{3}$", "(a) $35$\n(b) $-2$", None),
    (24, 239, "Level 2", "Find the value of each of the following polynomials with the given values of the variables.\n(a) $a^3 + 4a^2 b - ab^2 + 3b^3, a = 2$ and $b = -2$\n(b) $x^4 - 5x^2 y + 6y^2, x = -1$ and $y = -\\frac{1}{2}$", "(a) $-56$\n(b) $5$", None),
    (25, 239, "Level 2", "Consider the polynomial $\\frac{2}{3}m^3 - \\frac{1}{3}m^4 - 3 + \\frac{5}{3}m$.\n(a) What is the coefficient of the term of the polynomial with the highest degree?\n(b) Arrange the terms of the polynomial in descending powers of $m$.\n(c) Find the value of the polynomial when $m = -2$.", "(a) $-\\frac{1}{3}$\n(b) $-\\frac{1}{3}m^4 + \\frac{2}{3}m^3 + \\frac{5}{3}m - 3$\n(c) $-17$", None),
    (26, 239, "Level 2", "Consider the polynomial $8x^4 - 3x - 6x^k + 1$, where $k$ is a positive integral constant.\n(a) What is the constant term of the polynomial?\n(b) Suppose that the degree of the polynomial is $4$. Write down the greatest possible value of $k$ such that no any terms in the polynomial have the same degree.\n(c) According to the value of $k$ in (b), find the value of the polynomial when $x = -\\frac{1}{2}$.", "(a) $1$\n(b) $3$\n(c) $\\frac{15}{4}$", None),
    (27, 239, "Challenging", "Consider the polynomial $5p^2 q^4 - 2p^3 q^n - 3p^4 q$, where $n$ is a positive integral constant.\n(a) What is the constant term of the polynomial?\n(b) If the degree of the polynomial is $6$, write down all possible values of $n$.\n(c) Suppose that the degree of the polynomial is $8$. (i) Write down the value of $n$. (ii) Arrange the terms of the polynomial in ascending powers of $q$. (iii) Find the value of the polynomial when $p = -2$ and $q = -1$.", "(a) $0$\n(b) $1, 2, 3$\n(c) (i) $5$  (ii) $-3p^4 q + 5p^2 q^4 - 2p^3 q^5$  (iii) $52$", None),
]
for qn, pg, lv, st, an, fig in ex52:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 05.09 Exercise 5.3 (1 - 32) ====================
N = "05.09 Exercise 5.3"
K = "ex5_3"
ex53 = [
    (1, 245, "Warm-up", "Simplify each of the following polynomials.\n(a) $k + 3k$\n(b) $-2a - 7a$\n(c) $3m - m - 8m$", "(a) $4k$\n(b) $-9a$\n(c) $-6m$", None),
    (2, 245, "Warm-up", "Simplify each of the following polynomials.\n(a) $8 + 3d - 6d$\n(b) $-u + 4 + 7u - 2u$\n(c) $x - 2x + 5 + 3$", "(a) $8 - 3d$\n(b) $4u - 4$\n(c) $-x + 8$", None),
    (3, 245, "Level 1", "Determine whether each of the following polynomials has like terms or not.\n(a) $3k - k$\n(b) $-2b^3 - 3b^2$\n(c) $p^2 - 4p^2 + 2p^2$\n(d) $-5ux - 3vx$\n(e) $6mn^2 - 5mn^2$\n(f) $-7ac^2 - 2a^2 c$", "(a) Yes\n(b) No\n(c) Yes\n(d) No\n(e) Yes\n(f) No", None),
    (4, 245, "Level 1", "Determine whether each of the following polynomials has two pairs of like terms or not.\n(a) $3a + 4 - 5 + 7a$\n(b) $5b - 6bc + 10bc - 8c$\n(c) $4m^2 + 2m - 9m^2 - 3m$\n(d) $hk^2 + 2hk - 5h^2 k - 6hk^2$", "(a) Yes\n(b) No\n(c) Yes\n(d) No", None),
    (5, 245, "Level 1", "Simplify each of the following polynomials.\n(a) $2x^2 - 3x^2 + 5$\n(b) $-5p^3 + 2 - p^3 + 4p^3$\n(c) $a^2 + 2a - 7a + 4a^2$\n(d) $2s^3 + 4s - 1 + s - 6s^3$", "(a) $-x^2 + 5$\n(b) $-2p^3 + 2$\n(c) $5a^2 - 5a$\n(d) $-4s^3 + 5s - 1$", None),
    (6, 245, "Level 1", "Simplify each of the following polynomials.\n(a) $5bc - 9 + 4bc$\n(b) $2uv - 4uv - 3 + 9uv$\n(c) $-2n^2 - 9mn + 6mn + 5n^2$\n(d) $-x^2 y + 9x - x^2 y - 4x - 2y$", "(a) $9bc - 9$\n(b) $7uv - 3$\n(c) $3n^2 - 3mn$\n(d) $-2x^2 y + 5x - 2y$", None),
    (7, 245, "Level 1", "Complete each of the following operations.\n(a) $(6u + 2v) + (u - 8v)$\n(b) $(5m - 7n - 1) - (3m + 4)$", "(a) $7u - 6v$\n(b) $2m - 7n - 5$", {1: "ex5_3_q07a.png", 2: "ex5_3_q07b.png"}),
    (8, 245, "Level 1", "Complete each of the following operations.\n(a) $(3a - 2b - 8) + (7b + 5)$\n(b) $(9p - 2q) - (4p - 2q + 3r)$", "(a) $3a + 5b - 3$\n(b) $5p - 3r$", {1: "ex5_3_q08a.png", 2: "ex5_3_q08b.png"}),
    (9, 245, "Level 1", "Simplify each of the following expressions.\n(a) $(5b - 4) + (4b - 7)$\n(b) $(2c + 5x) - (c - 2x)$\n(c) $(3h - k) + (2h + 3k)$\n(d) $(-5r + 4s) - (3r - s)$", "(a) $9b - 11$\n(b) $c + 7x$\n(c) $5h + 2k$\n(d) $-8r + 5s$", None),
    (10, 245, "Level 1", "Simplify each of the following expressions.\n(a) $(2x^2 + 1) + (x^2 - 3)$\n(b) $(7m^2 - 4m) - (3m^2 + m)$\n(c) $(5x - x^2) + (-2x + 9x^2)$\n(d) $(-8 - 5u^2) - (7 - 2u^2)$", "(a) $3x^2 - 2$\n(b) $4m^2 - 5m$\n(c) $3x + 8x^2$\n(d) $-15 - 3u^2$", None),
    (11, 246, "Level 1", "Simplify each of the following expressions.\n(a) $(2a^2 - 5) + (3 - a^2)$\n(b) $(5b^2 - b + 2) + (10 - 3b)$\n(c) $(-3x + 2x^2) + (-5x^2 - 5x - 2)$\n(d) $(y^2 - 8y - 6) + (2 - 4y - 7y^2)$", "(a) $a^2 - 2$\n(b) $5b^2 - 4b + 12$\n(c) $-3x^2 - 8x - 2$\n(d) $-6y^2 - 12y - 4$", None),
    (12, 246, "Level 1", "Simplify each of the following expressions.\n(a) $(h^2 + 5) - (h^2 + 3h + 1)$\n(b) $(-4k^2 + 1) - (2k - 3k^2)$\n(c) $(u^2 - 5u + 8) - (3u^2 - 5)$\n(d) $(-6 - 4v^2) - (5v^2 + 2v - 3)$", "(a) $-3h + 4$\n(b) $-k^2 - 2k + 1$\n(c) $-2u^2 - 5u + 13$\n(d) $-9v^2 - 2v - 3$", None),
    (13, 246, "Level 1", "Simplify each of the following expressions.\n(a) $(a - 7b) + (4b - 3a)$\n(b) $(2uv + 3) - (7 - 2uv)$\n(c) $(5mn - 2n) + (2n - 3mn)$\n(d) $(2s^2 + 3st) - (8st - 3s^2)$", "(a) $-2a - 3b$\n(b) $4uv - 4$\n(c) $2mn$\n(d) $5s^2 - 5st$", None),
    (14, 246, "Level 1", "Simplify each of the following expressions.\n(a) $(2m^2 + 7) - (5m - 2) + 4m^2$\n(b) $(5p^2 + 2p) + (3p - 4) - (p^2 + 3)$\n(c) $(a - 2b) + (3 - b) - (a - 2)$\n(d) $(x^2 - y) - (2y + 7) + (3x^2 - 1)$", "(a) $6m^2 - 5m + 9$\n(b) $4p^2 + 5p - 7$\n(c) $-3b + 5$\n(d) $4x^2 - 3y - 8$", None),
    (15, 246, "Level 1", "Mary has $(3x - 1)$ pens. Peter has $(2x + 7)$ pens.\n(a) Express the total number of pens that Mary and Peter have in terms of $x$.\n(b) If $x = 4$, find the total number of pens that Mary and Peter have.", "(a) $5x + 6$\n(b) $26$", None),
    (16, 246, "Level 1", "$ABC$ is an isosceles triangle, where $AB = AC = (h + 5k)\\text{ cm}$ and $BC = (2h + k)\\text{ cm}$.\n(a) Express the perimeter of $\\triangle ABC$ in terms of $h$ and $k$.\n(b) If $h = 7$ and $k = 1$, find the perimeter of $\\triangle ABC$.", "(a) $(4h + 11k)\\text{ cm}$\n(b) $39\\text{ cm}$", None),
    (17, 246, "Level 2", "Simplify each of the following polynomials.\n(a) $2a^3 + 5a - 6 - a^3 - 2a$\n(b) $2p^2 - p^3 + 2p + 3p^2 - 4p^3 - 5$\n(c) $4h^4 - 7h + 3h^3 - 4h^4 - 1 + 2h$\n(d) $-6 + 5m^2 + 3m - m^4 - 3 - 2m + 7m^2$", "(a) $a^3 + 3a - 6$\n(b) $-5p^3 + 5p^2 + 2p - 5$\n(c) $3h^3 - 5h - 1$\n(d) $-m^4 + 12m^2 + m - 9$", None),
    (18, 246, "Level 2", "Simplify each of the following polynomials.\n(a) $-2bx + 7cx + 4x - 8cx - 3x$\n(b) $3uv + 4uw + vw - 2uv - 5vw$\n(c) $-3y^2 - 2xy - 3x^2 + 5xy + y^2$\n(d) $5t^2 - 3st + 4s^2 + 2t^2 - 9st + s^2$", "(a) $-2bx - cx + x$\n(b) $uv + 4uw - 4vw$\n(c) $-3x^2 + 3xy - 2y^2$\n(d) $5s^2 - 12st + 7t^2$", None),
    (19, 246, "Level 2", "Complete each of the following operations.\n(a) $(x^3 - 3x^2 - 6x + 4) + (2x^3 + 2x^2 - 7)$\n(b) $(9a^3 + 2) - (-a^3 + 2a^2 - 3a - 5)$", "(a) $3x^3 - x^2 - 6x - 3$\n(b) $10a^3 - 2a^2 + 3a + 7$", {1: "ex5_3_q19a.png", 2: "ex5_3_q19b.png"}),
    (20, 246, "Level 2", "Complete each of the following operations.\n(a) $(-4h^3 - 5h^2 k + hk^2 - 2k^3) + (4h^2 k + 5hk^2 - 4k^3)$\n(b) $(-8u^2 + 2u - 4v) - (-3u^2 - 5v^2 + 3v)$", "(a) $-4h^3 - h^2 k + 6hk^2 - 6k^3$\n(b) $-5u^2 + 5v^2 + 2u - 7v$", {1: "ex5_3_q20a.png", 2: "ex5_3_q20b.png"}),
    (21, 247, "Level 2", "Simplify each of the following expressions.\n(a) $(-2a^3 + a^2 + 8a - 6) + (5a^3 - 3a)$\n(b) $(5m^3 - 2m^2 - 3) + (3m^3 + m^2 - m - 1)$\n(c) $(1 - 7b^2 - 3b^3) + (-b^3 + 5b^2 + b)$\n(d) $(5x^3 - 2x^2 - x - 7) + (1 - 2x^2 + 3x^3)$", "(a) $3a^3 + a^2 + 5a - 6$\n(b) $8m^3 - m^2 - m - 4$\n(c) $-4b^3 - 2b^2 + b + 1$\n(d) $8x^3 - 4x^2 - x - 6$", None),
    (22, 247, "Level 2", "Simplify each of the following expressions.\n(a) $(6h^3 - h + 9) - (h^3 - 4h + 1)$\n(b) $(-3u^3 + u^2 - 3u - 3) - (u^3 - u^2 + 3u)$\n(c) $(3k^3 - 4k) - (1 + 8k - 7k^2 - 2k^3)$\n(d) $(-5y^3 - 4y^2 - 2) - (3 + 7y - 2y^3)$", "(a) $5h^3 + 3h + 8$\n(b) $-4u^3 + 2u^2 - 6u - 3$\n(c) $5k^3 + 7k^2 - 12k - 1$\n(d) $-3y^3 - 4y^2 - 7y - 5$", None),
    (23, 247, "Level 2", "Simplify each of the following expressions.\n(a) $(2uv + 3u - 7v) + (-v + 3uv - u)$\n(b) $(2s^2 + 3s - 5t) - (8t - 3s^2)$", "(a) $5uv + 2u - 8v$\n(b) $5s^2 + 3s - 13t$", None),
    (24, 247, "Level 2", "Simplify each of the following expressions.\n(a) $(3a^2 - ab + b^2) + (b^2 - 2ab + 5a^2)$\n(b) $(h^2 - 4k^2 + 7hk) - (3h^2 - 2hk + 4k^2)$", "(a) $8a^2 - 3ab + 2b^2$\n(b) $-2h^2 + 9hk - 8k^2$", None),
    (25, 247, "Level 2", "Simplify each of the following expressions.\n(a) $(6k^2 x - 4kx^2 + 3k) + (-2k^2 x - 8kx^2 + 7x)$\n(b) $(2c^3 - 5bc^2 - 4b^2 c + b^3) + (-4b^3 + 5b^2 c - 2c^3)$", "(a) $4k^2 x - 12kx^2 + 7x + 3k$\n(b) $-3b^3 + b^2 c - 5bc^2$", None),
    (26, 247, "Level 2", "Simplify each of the following expressions.\n(a) $(6p^3 + 5p^2 s - 5ps^2 - 9s^3) - (4s^3 - 3ps^2 - p^2 s)$\n(b) $(-3t^2 - 11n^2 t + 5n^4) - (3n^4 - 3n^2 t + t^2)$", "(a) $6p^3 + 6p^2 s - 2ps^2 - 13s^3$\n(b) $2n^4 - 8n^2 t - 4t^2$", None),
    (27, 247, "Level 2", "Simplify each of the following expressions.\n(a) $(5a^2 - 3a) + (2b^2 - 4a + 7b) - (6a^2 - 3b^2 - b)$\n(b) $(u^2 - 16) - (9v^2 - 25) - (4u^2 - 4uv + v^2)$", "(a) $-a^2 + 5b^2 - 7a + 8b$\n(b) $-3u^2 + 4uv - 10v^2 + 9$", None),
    (28, 247, "Level 2", "Simplify each of the following expressions.\n(a) $(x^2 - 3xy + 2y^2) - (y^2 - 4z^2) + (9z^2 - 16x^2 + 6xy)$\n(b) $(3pq - 5p^2 q^2 + 2) - (2p^2 q^2 - 7pq - 2) - (-3pq - 5)$", "(a) $-15x^2 + 3xy + y^2 + 13z^2$\n(b) $-7p^2 q^2 + 13pq + 9$", None),
    (29, 247, "Challenging", "Simplify each of the following expressions.\n(a) $\\left(5m^3 - 2m^2 - \\frac{5}{2}\\right) + \\left(3m^3 + m^2 - m - \\frac{1}{2}\\right)$\n(b) $\\left(-u^3 + \\frac{2}{3}u^2 v - 3uv^2 - v^3\\right) - \\left(u^3 - \\frac{1}{3}u^2 v + 3uv^2\\right)$", "(a) $8m^3 - m^2 - m - 3$\n(b) $-2u^3 + u^2 v - 6uv^2 - v^3$", None),
    (30, 247, "Challenging", "Simplify each of the following expressions.\n(a) $-3x^4 - [x^2 - 7x + 3 - (2x + x^2 - x^4)] + 5x^2$\n(b) $(p^2 - 2p + 3q) - [(3p^2 - 5q^2) - (4p + q - q^2)]$", "(a) $-4x^4 + 5x^2 + 9x - 3$\n(b) $-2p^2 + 4q^2 + 2p + 4q$", None),
    (31, 247, "Challenging", "Simplify each of the following expressions and arrange the terms in descending powers of the variable.\n(a) $(4n - 5n^2) - (2 - 2n^2 + 5n^3) + (-2n^3 + 7)$\n(b) $3t^4 + 7t + (10 - 2t - 3t^3 + 5t^4) - (8t^3 - 3)$", "(a) $-7n^3 - 3n^2 + 4n + 5$\n(b) $8t^4 - 11t^3 + 5t + 13$", None),
    (32, 247, "Challenging", "Simplify each of the following expressions and arrange the terms in ascending powers of the variable.\n(a) $-(9k^3 - 2k^2 + 4) - (5k - 3k^3) + (4k^2 - k + 1)$\n(b) $-5 + 6x^3 - (3x - 4x^4 + x^3) + (2x^2 - 4x - 1)$", "(a) $-3 - 6k + 6k^2 - 6k^3$\n(b) $-6 - 7x + 2x^2 + 5x^3 + 4x^4$", None),
]
for qn, pg, lv, st, an, fig in ex53:
    if isinstance(fig, dict):
        cb.add(K, N, qn, pg, lv, "short_answer", st, an)
        attach_subq_figures(cb.items[-1], fig)
    else:
        cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

# ==================== 05.10 Exercise 5.4 (1 - 36) ====================
N = "05.10 Exercise 5.4"
K = "ex5_4"
ex54 = [
    (1, 253, "Warm-up", "Expand each of the following expressions.\n(a) $3(x + 2)$\n(b) $-2 \\times (a + 5b)$\n(c) $(2r + s) \\times 7$\n(d) $(3 + 2k) \\cdot (-5)$", "(a) $3x + 6$\n(b) $-2a - 10b$\n(c) $14r + 7s$\n(d) $-15 - 10k$"),
    (2, 253, "Warm-up", "Expand each of the following expressions.\n(a) $6(m - 4)$\n(b) $(1 - 2k)(-3)$\n(c) $(-5c - d) \\times 4$\n(d) $(-5u + 3v) \\times (-9)$", "(a) $6m - 24$\n(b) $-3 + 6k$\n(c) $-20c - 4d$\n(d) $45u - 27v$"),
    (3, 253, "Level 1", "Expand each of the following expressions.\n(a) $m(m + 3)$\n(b) $(7f - 2) \\times f$\n(c) $-b(2b^2 + 9)$", "(a) $m^2 + 3m$\n(b) $7f^2 - 2f$\n(c) $-2b^3 - 9b$"),
    (4, 253, "Level 1", "Expand each of the following expressions.\n(a) $(5d + 2) \\cdot 6d$\n(b) $2s^2(6 - 5s)$\n(c) $(u^2 + 4)(-u^2)$", "(a) $30d^2 + 12d$\n(b) $12s^2 - 10s^3$\n(c) $-u^4 - 4u^2$"),
    (5, 253, "Level 1", "Expand each of the following expressions.\n(a) $a \\times (2a + c)$\n(b) $(3h - g) \\cdot 5g$\n(c) $-9n(2n + 5t)$", "(a) $2a^2 + ac$\n(b) $15gh - 5g^2$\n(c) $-18n^2 - 45nt$"),
    (6, 253, "Level 1", "Expand each of the following expressions.\n(a) $pq(6p + 7q)$\n(b) $-rw \\cdot (w - 5r)$\n(c) $(3h - k) \\times (-2k^2)$", "(a) $6p^2 q + 7pq^2$\n(b) $-rw^2 + 5r^2 w$\n(c) $-6hk^2 + 2k^3$"),
    (7, 253, "Level 1", "Expand each of the following expressions.\n(a) $(c^2 - 3c + 4) \\times 3c$\n(b) $-2t(3t^2 + 2t - 7)$\n(c) $(-2r^3 - 5r + 2)(4r)$", "(a) $3c^3 - 9c^2 + 12c$\n(b) $-6t^3 - 4t^2 + 14t$\n(c) $-8r^4 - 20r^2 + 8r$"),
    (8, 253, "Level 1", "Expand each of the following expressions.\n(a) $5a(a + 2b - 7)$\n(b) $-x \\cdot (3x - y + 2xy)$\n(c) $2b \\times (s^2 - 7b + 4)$", "(a) $5a^2 + 10ab - 35a$\n(b) $-3x^2 + xy - 2x^2 y$\n(c) $2bs^2 - 14b^2 + 8b$"),
    (9, 253, "Level 1", "Simplify each of the following expressions.\n(a) $x + 4x(1 + 2x)$\n(b) $2u(u - 7) - 5u^2$", "(a) $5x + 8x^2$\n(b) $-3u^2 - 14u$"),
    (10, 253, "Level 1", "Simplify each of the following expressions.\n(a) $3y^2 + 2y(3 - y)$\n(b) $8p - 3p(4 - 2p)$", "(a) $y^2 + 6y$\n(b) $6p^2 - 4p$"),
    (11, 253, "Level 1", "Simplify each of the following expressions.\n(a) $3m(2m + 5) + (9 - 4m)$\n(b) $(-4a^2 + a) - 5a(3 - 2a)$", "(a) $6m^2 + 11m + 9$\n(b) $6a^2 - 14a$"),
    (12, 253, "Level 1", "Simplify each of the following expressions.\n(a) $4(2q - 3p) + (2p + q)$\n(b) $(k - 5h) - 3(7k - h)$", "(a) $9q - 10p$\n(b) $-20k - 2h$"),
    (13, 253, "Level 1", "Simplify each of the following expressions.\n(a) $(3s - 4) + 5s(3 - 2r)$\n(b) $2b(c - 4b) - (b^2 + 5bc)$", "(a) $18s - 4 - 10rs$\n(b) $-3bc - 9b^2$"),
    (14, 253, "Level 1", "Simplify each of the following expressions.\n(a) $2x(y - x) + (4xy - x^2)$\n(b) $3x(2x + y) - 4y(y - 3x)$", "(a) $-3x^2 + 6xy$\n(b) $6x^2 + 15xy - 4y^2$"),
    (15, 254, "Level 1", "Expand each of the following expressions.\n(a) $(a - 4)(a + 3)$\n(b) $(4 + m)(5 + 2m)$", "(a) $a^2 - a - 12$\n(b) $20 + 13m + 2m^2$"),
    (16, 254, "Level 1", "Expand each of the following expressions.\n(a) $(3b + 8)(2b - 3)$\n(b) $(5 - s)(3s + 7)$", "(a) $6b^2 + 7b - 24$\n(b) $35 + 8s - 3s^2$"),
    (17, 254, "Level 1", "Expand each of the following expressions.\n(a) $(d - 5e)(d - 2e)$\n(b) $(h - k)(2h - k)$", "(a) $d^2 - 7de + 10e^2$\n(b) $2h^2 - 3hk + k^2$"),
    (18, 254, "Level 1", "Expand each of the following expressions.\n(a) $(2y + x)(5y + 3x)$\n(b) $(-4p + 7q)(p + 3q)$", "(a) $10y^2 + 11xy + 3x^2$\n(b) $-4p^2 - 5pq + 21q^2$"),
    (19, 254, "Level 1", "Expand each of the following expressions.\n(a) $(3r - 2)(2 + 3r)$\n(b) $(b - 10a)(10a + b)$", "(a) $9r^2 - 4$\n(b) $b^2 - 100a^2$"),
    (20, 254, "Level 1", "Expand each of the following expressions.\n(a) $(-n + 8)(-3n - 1)$\n(b) $(-t - z)(t - 2z)$", "(a) $3n^2 - 23n - 8$\n(b) $-t^2 + tz + 2z^2$"),
    (21, 254, "Level 1", "In a tuck shop, the price of each pack of biscuit was $\\$k$ yesterday and $(600 - 10k)$ packs of biscuit were sold, where $k < 60$.\n(a) Express the corresponding income in selling the biscuit yesterday in terms of $k$.\n(b) Suppose that the cost of each pack of biscuit is $\\$25$ and $k > 25$. Express the corresponding profit in selling the biscuit yesterday in terms of $k$.", "(a) $\\$k(600 - 10k)$\n(b) $\\$(-10k^2 + 850k - 15\\,000)$"),
    (22, 254, "Level 1", "The length and width of a large rectangle are $(x + 2)\\text{ cm}$ and $y\\text{ cm}$ respectively. Matthew cuts a small rectangle of length $x\\text{ cm}$ and width $(y - 2)\\text{ cm}$ from the large rectangle.\n(a) Express the area of the remaining part in terms of $x$ and $y$.\n(b) If $x = 12$ and $y = 10$, find the area of the remaining part.", "(a) $(2x + 2y)\\text{ cm}^2$\n(b) $44\\text{ cm}^2$"),
    (23, 254, "Level 2", "Expand each of the following expressions.\n(a) $-2u^3 \\times (-4u^4 - 3u)$\n(b) $(-4a^3 + 5a - 2) \\cdot (-3a^2)$", "(a) $8u^7 + 6u^4$\n(b) $12a^5 - 15a^3 + 6a^2$"),
    (24, 254, "Level 2", "Expand each of the following expressions.\n(a) $(-3bc + 2c^2)(-5b^3 c)$\n(b) $3h^2 k(-2hk^2 - 5k^2 + 2h)$", "(a) $15b^4 c^2 - 10b^3 c^3$\n(b) $-6h^3 k^3 - 15h^2 k^3 + 6h^3 k$"),
    (25, 254, "Level 2", "Expand each of the following expressions.\n(a) $(-6r^2 + 1)(3r^2 - 2)$\n(b) $(8m^3 + 1)(m - 3)$", "(a) $-18r^4 + 15r^2 - 2$\n(b) $8m^4 - 24m^3 + m - 3$"),
    (26, 254, "Level 2", "Expand each of the following expressions.\n(a) $(2dg - 3g)(4g + 9d)$\n(b) $(uv - 5)(3 - 2u^2 v^2)$", "(a) $8dg^2 + 18d^2 g - 12g^2 - 27dg$\n(b) $-2u^3 v^3 + 10u^2 v^2 + 3uv - 15$"),
    (27, 254, "Level 2", "(a) Expand $(s - 5)(4s - 7)$.\n(b) Hence, expand $2s^2(s - 5)(4s - 7)$.", "(a) $4s^2 - 27s + 35$\n(b) $8s^4 - 54s^3 + 70s^2$"),
    (28, 255, "Level 2", "Expand each of the following expressions.\n(a) $(n + 2)(n^2 + 3n + 1)$\n(b) $(4p^2 + 2p - 3)(p - 7)$", "(a) $n^3 + 5n^2 + 7n + 2$\n(b) $4p^3 - 26p^2 - 17p + 21$"),
    (29, 255, "Level 2", "Expand each of the following expressions.\n(a) $(3q + 7t - 5)(2q + 1)$\n(b) $(3x + y)(x - 5y + 1)$", "(a) $6q^2 + 14qt - 7q + 7t - 5$\n(b) $3x^2 - 14xy - 5y^2 + 3x + y$"),
    (30, 255, "Level 2", "(a) Expand $(2a - b)(5a + 3b)$.\n(b) Hence, expand $(a + 2b)(2a - b)(5a + 3b)$.", "(a) $10a^2 + ab - 3b^2$\n(b) $10a^3 + 21a^2 b - ab^2 - 6b^3$"),
    (31, 255, "Level 2", "Simplify each of the following expressions.\n(a) $(5a + 1) - (3a + 1)^2$\n(b) $-m^2(3 - m + 2m^2) + 4(3 - m)^2$", "(a) $-9a^2 - a$\n(b) $-2m^4 + m^3 + m^2 - 24m + 36$"),
    (32, 255, "Level 2", "Simplify each of the following expressions.\n(a) $5(3x^3 + x^2 + 2x - 4) - 3x(x^2 + 1)$\n(b) $(n^2 - 3n)(2n - 1) + 5n(2n^2 + 3)$", "(a) $12x^3 + 5x^2 + 7x - 20$\n(b) $12n^3 - 7n^2 + 18n$"),
    (33, 255, "Level 2", "Simplify each of the following expressions.\n(a) $(s - y)(s + 2y) + 3y(2s + y)$\n(b) $(3h - 4k)^2 - (2k + h)(h - 2k)$", "(a) $s^2 + 7sy + y^2$\n(b) $8h^2 - 24hk + 20k^2$"),
    (34, 255, "Level 2", "Simplify each of the following expressions.\n(a) $4(5 - uv) - (uv - 3)(uv - 2)$\n(b) $3(2c^3 - b^3) + (4b^2 - bc + 3c^2)(-2b)$", "(a) $-u^2 v^2 + uv + 14$\n(b) $-11b^3 + 2b^2 c - 6bc^2 + 6c^3$"),
    (35, 255, "Challenging", "Simplify $(a - 3)[(a^3 + a^2 - 2) - 2a(a^2 + 1)]$ and arrange the terms in descending powers of $a$.", "$-a^4 + 4a^3 - 5a^2 + 4a + 6$"),
    (36, 255, "Challenging", "Simplify $[(h^2 k^2 + 2)(hk - 5) - 4hk](hk + 3)$ and arrange the terms in descending powers of $k$.", "$h^4 k^4 - 2h^3 k^3 - 17h^2 k^2 - 16hk - 30$"),
]
for qn, pg, lv, st, an in ex54:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an)

# ==================== 05.11 Chapter Quiz (1 - 11) ====================
N = "05.11 Chapter Quiz"
K = "ch5_quiz"
cb.add(K, N, 1, 256, "True-or-false", "single_choice", "$m^3 \\times m^4$ is equal to $m^{12}$.", "False", ["True", "False"], 2)
cb.add(K, N, 2, 256, "True-or-false", "single_choice", "The coefficient of the $s^3$ term of the polynomial $4s^4 - s^3 + 7$ is $1$.", "False", ["True", "False"], 2)
cb.add(K, N, 3, 256, "Multiple-choice", "single_choice", "$\\frac{(a^2 b)^3}{a^4 b^5} =$", "C", ["$\\frac{a}{b^2}$.", "$\\frac{a}{b^4}$.", "$\\frac{a^2}{b^2}$.", "$\\frac{a^2}{b^4}$."], 3)
cb.add(K, N, 4, 256, "Multiple-choice", "single_choice", "Which of the following algebraic expressions is a polynomial?", "B", ["$3^{2x} - 5$", "$2x^5 + 3$", "$\\frac{5}{x^3} - 7x + 2$", "$\\frac{3x^2}{x + 5} - 7$"], 2)
cb.add(K, N, 5, 256, "Multiple-choice", "single_choice", "The degree of the polynomial $-2hk^4 + h^2 k - 6h^4 + 8$ is", "C", ["$-2$.", "$4$.", "$5$.", "$8$."], 3)
cb.add(K, N, 6, 256, "Multiple-choice", "single_choice", "Which of the following polynomials is in descending powers of $x$?", "B", ["$7 - 6x - 5x^2 + 3x^4$", "$2x^3 - 8x^2 + x - 5$", "$-2x^2 - 4 - 6x^3$", "$x^2 + 3 - 6x^4 - 9x$"], 2)
cb.add(K, N, 7, 257, "Conventional", "short_answer", "Simplify $\\left(\\frac{a^3}{b^4}\\right)^5 \\times a^6 b^7$. (4 marks)", "$\\frac{a^{21}}{b^{13}}$")
cb.add(K, N, 8, 257, "Conventional", "short_answer", "Simplify each of the following expressions. (5 marks)\n(a) $(3x^2 + 2x) - (5x^2 - x)$\n(b) $(4k^3 - 7hk) - 7k(2h + k^2)$", "(a) $-2x^2 + 3x$\n(b) $-3k^3 - 21hk$")
cb.add(K, N, 9, 257, "Conventional", "short_answer", "Expand each of the following expressions. (5 marks)\n(a) $-p^2(2p^2 + 5p - 4)$\n(b) $(3a + b)(2a - 5b)$", "(a) $-2p^4 - 5p^3 + 4p^2$\n(b) $6a^2 - 13ab - 5b^2$")
cb.add(K, N, 10, 257, "Conventional", "short_answer", "Simplify each of the following expressions. (6 marks)\n(a) $-4m^2(2m^2 - m + 2) - 3m^3$\n(b) $(5r - 7s)^2 + s(3r - s)$", "(a) $-8m^4 + m^3 - 8m^2$\n(b) $25r^2 - 67rs + 48s^2$")
cb.add(K, N, 11, 257, "Conventional", "short_answer", "The price of a magazine is $\\$(3n - 2)$. Mary buys $(n + 1)$ magazines.\n(a) Express the total price that Mary should pay in terms of $n$.\n(b) Suppose that $n = 6$. Find the total price that Mary should pay. (5 marks)", "(a) $\\$(3n^2 + n - 2)$\n(b) $\\$112$")

# ==================== 05.12 Revision Exercise 5 (1 - 62) ====================
N = "05.12 Revision Exercise 5"
K = "rev5"
rev5_open = [
    (1, 258, "Level 1", "Simplify each of the following expressions.\n(a) $a^7 \\times 2a^2$\n(b) $p(-5p^{11})$\n(c) $3m^5 \\times m^4 \\div \\frac{1}{m^6}$", "(a) $2a^9$\n(b) $-5p^{12}$\n(c) $3m^{15}$", None),
    (2, 258, "Level 1", "Simplify each of the following expressions.\n(a) $\\frac{4n^5}{2n^{13}}$\n(b) $-10c^9 \\div (30c)$\n(c) $8r^{12} \\div \\frac{r^6}{2r^8}$", "(a) $\\frac{2}{n^8}$\n(b) $-\\frac{c^8}{3}$\n(c) $16r^{14}$", None),
    (3, 258, "Level 1", "Simplify each of the following expressions.\n(a) $(-d^3)^3$\n(b) $2w^3(w^5)^2$\n(c) $(t^2)^4 \\div (t^3)^7$", "(a) $-d^9$\n(b) $2w^{13}$\n(c) $\\frac{1}{t^{13}}$", None),
    (4, 258, "Level 1", "Simplify each of the following expressions.\n(a) $\\left(\\frac{z^{12}}{z^5}\\right)^2$\n(b) $(-g \\cdot g^4)^5$\n(c) $\\left(-\\frac{s^3}{s^4} \\times s^5\\right)^6$", "(a) $z^{14}$\n(b) $-g^{25}$\n(c) $s^{24}$", None),
    (5, 258, "Level 1", "Simplify each of the following expressions.\n(a) $(-2e)^5$\n(b) $(-xy^2)^4 \\div y^5$\n(c) $5b(b^2 hk)^3$", "(a) $-32e^5$\n(b) $x^4 y^3$\n(c) $5b^7 h^3 k^3$", None),
    (6, 258, "Level 1", "Simplify each of the following expressions.\n(a) $\\left(\\frac{3}{u}\\right)^4$\n(b) $\\left(\\frac{10q^5}{j^4}\\right)^2$\n(c) $-2v \\div \\left(-\\frac{v^7}{4}\\right)^3$", "(a) $\\frac{81}{u^4}$\n(b) $\\frac{100q^{10}}{j^8}$\n(c) $\\frac{128}{v^{20}}$", None),
    (7, 258, "Level 1", "Find the value of each of the following expressions without using a calculator.\n(a) $\\frac{7^{19}}{7^{18}}$\n(b) $(5^{11})^2 \\times \\frac{1}{5^{24}}$", "(a) $7$\n(b) $\\frac{1}{25}$", None),
    (8, 258, "Level 1", "Find the value of each of the following expressions without using a calculator.\n(a) $(-3)^8 \\div 3^{13} \\times 3^7$\n(b) $\\frac{1}{2^{99}} \\times \\frac{1}{2^{11}} \\times 2^{108}$", "(a) $9$\n(b) $\\frac{1}{4}$", None),
    (9, 258, "Level 1", "Determine whether each of the following expressions is a monomial or not. If it is, state its coefficient.\n(a) $-\\frac{1}{4}y^{2x}$\n(b) $\\frac{2x^4}{y + 1}$\n(c) $-\\frac{xy^4}{2}$", "(a) No\n(b) No\n(c) Yes, $-\\frac{1}{2}$", None),
    (10, 258, "Level 1", "Determine whether each of the following expressions is a binomial or not. If it is, state its degree.\n(a) $2ab^3 - 3ab^2$\n(b) $\\frac{a^3}{3b} + \\frac{b^3}{3a}$\n(c) $5 - 3 \\times a^4 \\times b^2$", "(a) Yes, $4$\n(b) No\n(c) Yes, $6$", None),
    (11, 258, "Level 1", "Complete the following table (give the number of terms, degree, coefficient of $x^2$ term and constant term in order).\n(a) $-4 + x + 3x^3$\n(b) $-x^4 + 2x^3 - x^2 + 5$\n(c) $3y^2 + 4xy - x^2 y + 1$\n(d) $x^2 - 5x^3 y^2$", "(a) $3, 3, 0, -4$\n(b) $4, 4, -1, 5$\n(c) $4, 3, 0, 1$\n(d) $2, 5, 1, 0$", "rev5_q11.png"),
    (12, 258, "Level 1", "Find the value of each of the following polynomials with the given value(s) of the variable(s).\n(a) $2k^2 - 3k + 1, k = -2$\n(b) $4a^2 + ax - 3x^2, a = -1$ and $x = 2$", "(a) $15$\n(b) $-10$", None),
    (13, 259, "Level 1", "Simplify each of the following polynomials.\n(a) $5r^2 + 8r - 4 + 3r - 2$\n(b) $-2m^2 + 1 - 3m - m + 7m^2$", "(a) $5r^2 + 11r - 6$\n(b) $5m^2 - 4m + 1$", None),
    (14, 259, "Level 1", "Simplify each of the following polynomials.\n(a) $3ab - 5b - ab + 2b$\n(b) $2u^2 - 3uv + v^2 - 5v^2 - 10uv$", "(a) $2ab - 3b$\n(b) $2u^2 - 13uv - 4v^2$", None),
    (15, 259, "Level 1", "Simplify each of the following expressions.\n(a) $(s^2 - 9s + 2) + (8 - 3s^2)$\n(b) $(-4 + 3c - 2c^2) - (-3c^2 + 5c - 1)$", "(a) $-2s^2 - 9s + 10$\n(b) $c^2 - 2c - 3$", None),
    (16, 259, "Level 1", "Simplify each of the following expressions.\n(a) $(xy - 6x) + (3y - 5xy + 2x)$\n(b) $(-5k^2 + 2hk) - (2h^2 + hk + k^2)$", "(a) $-4xy - 4x + 3y$\n(b) $-2h^2 + hk - 6k^2$", None),
    (17, 259, "Level 1", "Simplify each of the following expressions and arrange the terms in descending powers of $x$.\n(a) $(-3x^2 - 5x + 1) + (4 - x + 2x^2)$\n(b) $(2k^2 - 3kx - x^2) - (3x^2 - kx + 4k^2)$", "(a) $-x^2 - 6x + 5$\n(b) $-2k^2 - 2kx - 4x^2$", None),
    (18, 259, "Level 1", "Simplify each of the following expressions and arrange the terms in ascending powers of $y$.\n(a) $(3 - 5y + 4y^2) - (5y^2 - 8y)$\n(b) $(b^2 - by + 3y^2) + (8y^2 - by - 4b^2)$", "(a) $3 + 3y - y^2$\n(b) $-3b^2 - 2by + 11y^2$", None),
    (19, 259, "Level 1", "Expand each of the following expressions.\n(a) $-3x(5 - x^2)$\n(b) $(2u^2 - 5u + 1) \\times 4u$", "(a) $-15x + 3x^3$\n(b) $8u^3 - 20u^2 + 4u$", None),
    (20, 259, "Level 1", "Expand each of the following expressions.\n(a) $2b \\cdot (-b + 3a^2)$\n(b) $(-h + 3k + 2)(-5h^2)$", "(a) $-2b^2 + 6a^2 b$\n(b) $5h^3 - 15h^2 k - 10h^2$", None),
    (21, 259, "Level 1", "Expand each of the following expressions.\n(a) $(p - 3)(4p + 1)$\n(b) $(5 - y)(2y - 3)$", "(a) $4p^2 - 11p - 3$\n(b) $-2y^2 + 13y - 15$", None),
    (22, 259, "Level 1", "Expand each of the following expressions.\n(a) $(2m + 7n)(n - 6m)$\n(b) $(-2c + d)(c - 3)$", "(a) $-12m^2 - 40mn + 7n^2$\n(b) $-2c^2 + cd + 6c - 3d$", None),
    (23, 259, "Level 1", "Simplify each of the following expressions.\n(a) $-h^2 + 2h(3 - h) + 1$\n(b) $(2 + 3a^2) - 2a(5 + a)$", "(a) $-3h^2 + 6h + 1$\n(b) $a^2 - 10a + 2$", None),
    (24, 259, "Level 1", "Simplify each of the following expressions.\n(a) $(3r - s)(r + s) + 2r^2$\n(b) $(x - y)^2 - 3xy$", "(a) $5r^2 + 2rs - s^2$\n(b) $x^2 - 5xy + y^2$", None),
    (25, 259, "Level 2", "Simplify each of the following expressions.\n(a) $-\\frac{5c^8}{s^2} \\times (-2c^3 s^9)$\n(b) $-m^8 \\div \\frac{m^3 n^9}{5n}$", "(a) $10c^{11} s^7$\n(b) $-\\frac{5m^5}{n^8}$", None),
    (26, 259, "Level 2", "Simplify each of the following expressions.\n(a) $(-u^2)^3 v^4 \\div [7u^4(v^5)^2]$\n(b) $6k^3 \\times \\frac{2x^7}{(k^5)^2} \\div \\frac{k^4}{(x^3)^6}$", "(a) $-\\frac{u^2}{7v^6}$\n(b) $\\frac{12x^{25}}{k^{11}}$", None),
    (27, 259, "Level 2", "Simplify each of the following expressions.\n(a) $\\frac{w^{23}}{(h^4 w^5)^6}$\n(b) $(-2p^3 r)^5 \\times \\frac{1}{12r} \\times (-p^2 r^3)^4$", "(a) $\\frac{1}{h^{24} w^7}$\n(b) $-\\frac{8p^{23} r^{16}}{3}$", None),
    (28, 259, "Level 2", "Simplify each of the following expressions.\n(a) $\\left(\\frac{a}{b^3}\\right)^4 \\times (a^5 b)^3$\n(b) $(d^2 y^3)^6 \\div \\left(-\\frac{y}{d^3}\\right)^4$", "(a) $\\frac{a^{19}}{b^9}$\n(b) $d^{24} y^{14}$", None),
    (29, 260, "Level 2", "Find the value of each of the following polynomials with the given value(s) of the variable(s).\n(a) $\\frac{1}{3}m^3 + 2m - 2, m = -3$\n(b) $12u^4 - 3u^2 v + \\frac{1}{4}v^2, u = \\frac{1}{2}$ and $v = -6$", "(a) $-17$\n(b) $\\frac{57}{4}$", None),
    (30, 260, "Level 2", "Consider the polynomial $5x^3 y^2 - 2x^5 y + 3x^2 y^5$.\n(a) Arrange the terms of the polynomial in descending powers of $x$.\n(b) Write down the coefficient of the term with the highest degree.\n(c) Find the value of the polynomial when $x = -2$ and $y = 1$.", "(a) $-2x^5 y + 5x^3 y^2 + 3x^2 y^5$\n(b) $3$\n(c) $36$", None),
    (31, 260, "Level 2", "Simplify each of the following expressions.\n(a) $(-3x^3 - x + 8) - (5 - 3x^2 + 4x^3)$\n(b) $-(q^3 + 3q^2 r - r^3) + \\left(\\frac{1}{4}r^3 + 5qr^2 - q^2 r\\right)$", "(a) $-7x^3 + 3x^2 - x + 3$\n(b) $-q^3 - 4q^2 r + 5qr^2 + \\frac{5}{4}r^3$", None),
    (32, 260, "Level 2", "Simplify each of the following expressions.\n(a) $(6 - z^3) - (z + 5z^2) + (4z^3 + 5z)$\n(b) $a(2a - 5b) + 4b(a - 3b) - (4a^2 + ab - b^2)$", "(a) $3z^3 - 5z^2 + 4z + 6$\n(b) $-2a^2 - 2ab - 11b^2$", None),
    (33, 260, "Level 2", "Simplify each of the following expressions.\n(a) $3s(s^2 - 4s + 2) + 5(6 - s + 2s^2)$\n(b) $3g^2 k^3 - 2gk^2(-4g^2 - 5gk + 9k^2)$", "(a) $3s^3 - 2s^2 + s + 30$\n(b) $8g^3 k^2 + 13g^2 k^3 - 18gk^4$", None),
    (34, 260, "Level 2", "Simplify each of the following expressions.\n(a) $-2c(1 - c^2 + 3c^3) + c^3(4c - 5)$\n(b) $-2u^2 v(3u - 5v + 1) - 3v(-6u^2 v + u^2 + 2)$", "(a) $-2c^4 - 3c^3 - 2c$\n(b) $-6u^3 v + 28u^2 v^2 - 5u^2 v - 6v$", None),
    (35, 260, "Level 2", "Expand each of the following expressions.\n(a) $-\\left(5 - \\frac{3}{2}a\\right)^2$\n(b) $-2(5mn + 3)(4 - 7mn)$", "(a) $-25 + 15a - \\frac{9}{4}a^2$\n(b) $70m^2 n^2 + 2mn - 24$", None),
    (36, 260, "Level 2", "Expand each of the following expressions.\n(a) $(2t + 3)(t^2 - 3t - 8)$\n(b) $(-3p + 5q)(2p^2 + pq - q^2)$", "(a) $2t^3 - 3t^2 - 25t - 24$\n(b) $-6p^3 + 7p^2 q + 8pq^2 - 5q^3$", None),
    (37, 260, "Level 2", "Simplify each of the following expressions.\n(a) $(v^2 - 3)(2 - v) - v^2$\n(b) $3x(1 - 2h) + (-h + 6)(2x - 7)$", "(a) $-v^3 + v^2 + 3v - 6$\n(b) $-8hx + 7h + 15x - 42$", None),
    (38, 260, "Level 2", "Simplify each of the following expressions.\n(a) $\\left(\\frac{m}{4} + 1\\right)(3m - 4) + m$\n(b) $3s\\left(s + \\frac{u}{2}\\right) - (4s - 5u)\\left(\\frac{s}{2} - u\\right)$", "(a) $\\frac{3}{4}m^2 + 3m - 4$\n(b) $s^2 + 8su - 5u^2$", None),
    (39, 260, "Level 2", "Simplify each of the following expressions.\n(a) $(b + 1)^2 - (b - 3)(b + 3)$\n(b) $[(k - 2y)(k - y) + 3ky](3k + y)$", "(a) $2b + 10$\n(b) $3k^3 + k^2 y + 6ky^2 + 2y^3$", None),
    (40, 260, "Level 2", "Simplify each of the following expressions.\n(a) $(1 - 2d)(d^2 - 3d + 2) - 5d^2$\n(b) $(6n - p)(-n^2 - 5np + 4p^2) - 3np(p - 2n)$", "(a) $-2d^3 + 2d^2 - 7d + 2$\n(b) $-6n^3 - 23n^2 p + 26np^2 - 4p^3$", None),
    (41, 260, "Challenging", "Simplify $(-6x^3 y)^4 \\left(\\frac{y^5}{3x}\\right)^2 \\div (-4x^7)^3$.", "$-\\frac{9y^{14}}{4x^{11}}$", None),
    (42, 260, "Challenging", "Consider the polynomial $-2a^2 b^4 - 4a^4 b + 5a^n b^3$, where $n$ is a positive integral constant.\n(a) Arrange the terms of the polynomial in ascending powers of $b$.\n(b) If the degree of the polynomial is $6$, write down all possible values of $n$.\n(c) Suppose that the degree of the polynomial is $8$. (i) Write down the value of $n$. (ii) Arrange the terms of the polynomial in descending powers of $a$. (iii) Write down the coefficient of the term with the lowest degree. (iv) Find the value of the polynomial when $a = -1$ and $b = 2$.", "(a) $-4a^4 b + 5a^n b^3 - 2a^2 b^4$\n(b) $1, 2, 3$\n(c) (i) $5$  (ii) $5a^5 b^3 - 4a^4 b - 2a^2 b^4$  (iii) $-4$  (iv) $-80$", None),
    (43, 261, "Challenging", "Simplify $(x - 2y)^2(x - y) + 3xy(x + y)$ and arrange the terms in descending powers of $x$.", "$x^3 - 2x^2 y + 11xy^2 - 4y^3$", None),
    (44, 261, "Challenging", "In the figure, $PQRS$ is a rectangle. The length and the width of $PQRS$ are $5k\\text{ cm}$ and $3k\\text{ cm}$ respectively. $STUV$ is a smaller rectangle, where $PT = RV = 2\\text{ cm}$.\n(a) Express the area of the shaded region in terms of $k$.\n(b) Suppose that the area of the shaded region is $60\\text{ cm}^2$. Find the area of $PQRS$.", "(a) $(16k - 4)\\text{ cm}^2$\n(b) $240\\text{ cm}^2$", "rev5_q44.png"),
]
for qn, pg, lv, st, an, fig in rev5_open:
    cb.add(K, N, qn, pg, lv, "short_answer", st, an, figure=fig)

rev5_mc = [
    (45, 261, "Multiple-choice", "$3a^5 \\times (-5a^2) =$", "C", ["$-2a^7$.", "$-2a^{10}$.", "$-15a^7$.", "$-15a^{10}$."], 3),
    (46, 261, "Multiple-choice", "$(-5x^3 y)^2 \\div (-3x^3) =$", "D", ["$-\\frac{10x^2 y^2}{3}$.", "$\\frac{25x^2 y^2}{3}$.", "$\\frac{10x^3 y^2}{3}$.", "$-\\frac{25x^3 y^2}{3}$."], 4),
    (47, 261, "Multiple-choice", "Which of the following algebraic expressions is a polynomial?", "C", ["$3y^2 + 5^{2y} + 1$", "$\\frac{1}{y^2} + 5y - 3$", "$3y^5 - 21$", "$2y - \\frac{3}{y^3 + 5}$"], 3),
    (48, 261, "Multiple-choice", "The constant term of the polynomial $2x^3 - 6x^2 + 7x - 5$ is", "A", ["$-5$.", "$2$.", "$3$.", "$5$."], 1),
    (49, 261, "Multiple-choice", "The degree of the polynomial $x^2 - xy^4 + y^3 - 6$ is", "A", ["$5$.", "$4$.", "$3$.", "$2$."], 1),
    (50, 261, "Multiple-choice", "Which of the following polynomials is in ascending powers of $x$?", "D", ["$4x^2 + 3x^3 - 2 + 5x$", "$3x^3 + 4x^2 + 5x - 2$", "$5x + 4x^2 + 3x^3 - 2$", "$-2 + 5x + 4x^2 + 3x^3$"], 4),
    (51, 261, "Multiple-choice", "Which of the following polynomials has two like terms?", "D", ["$-3x - 3y$", "$2x + 2x^2 + 2x^3$", "$5xy^2 + 5x + 5$", "$4xy + 4yx$"], 4),
    (52, 261, "Multiple-choice", "$9m^4 - 4m^4 - m^2 =$", "B", ["$5m^2$.", "$5m^4 - m^2$.", "$5 - m^2$.", "$m^4 - m^2$."], 2),
    (53, 261, "Multiple-choice", "$(2a^2 b - 3ab^2) - (2ab^2 - a^2 b) =$", "A", ["$3a^2 b - 5ab^2$.", "$5a^2 b - 6ab^2$.", "$a^2 b - ab^2$.", "$-a^3 b^3$."], 1),
    (54, 261, "Multiple-choice", "$(3x - 2)(-2x) =$", "D", ["$x - 2$.", "$-6x^2 - 2$.", "$-x^2$.", "$4x - 6x^2$."], 4),
]
for qn, pg, lv, st, an, opts, corr in rev5_mc:
    cb.add(K, N, qn, pg, lv, "single_choice", st, an, options=opts, correct=corr)

rev5_dse = [
    (55, 262, "Exam Practice", "short_answer", "Simplify $m^{17}\\left(\\frac{n^3}{m^4}\\right)^3$. (3 marks, Refer to HKCEE 2010 Paper 1 Q1)", "$m^5 n^9$"),
    (56, 262, "Exam Practice", "short_answer", "Expand $(x - 1)(x^2 + x - 1)$. (3 marks, Refer to HKDSE 2019 Paper 2 Q1)", "$x^3 - 2x + 1$"),
    (57, 262, "Exam Practice", "short_answer", "Simplify $(a + a + a)(b + b + b + b)$. (3 marks, Refer to HKCEE 2007 Paper 2 Q3)", "$12ab$"),
    (58, 262, "Exam Practice", "short_answer", "Simplify $(3h^2 - 5hk + 4k^2) - 3(h^2 + hk - 2k^2)$. (3 marks, Refer to HKCEE 2008 Paper 2 Q4)", "$-8hk + 10k^2$"),
]
for qn, pg, lv, qt, st, an in rev5_dse:
    cb.add(K, N, qn, pg, lv, qt, st, an)

rev5_dse_mc = [
    (59, 262, "Exam Practice", "$\\frac{(2a^2)^6}{4a^4} =$ (Refer to HKDSE 2012 Paper 2 Q1)", "D", ["$3a^2$.", "$3a^4$.", "$16a^3$.", "$16a^8$."], 4),
    (60, 262, "Exam Practice", "$10^{123} \\times \\left(\\frac{-1}{10}\\right)^{124} =$ (Refer to HKCEE 2011 Paper 2 Q1)", "D", ["$-0.1$.", "$-10$.", "$0$.", "$0.1$."], 4),
    (61, 262, "Exam Practice", "$r^4(r + 5r) =$ (Refer to HKDSE Practice Paper Paper 2 Q1)", "A", ["$6r^5$.", "$5r^6$.", "$6r^6$.", "$5r^8$."], 1),
    (62, 262, "Exam Practice", "$(3x - y)(3x + y - 4) =$ (Refer to HKCEE 2011 Paper 2 Q3)", "C", ["$3x^2 + y^2 - 12x + 4y$.", "$3x^2 + y^2 + 12x - 4y$.", "$9x^2 - y^2 - 12x + 4y$.", "$9x^2 - y^2 + 12x - 4y$."], 3),
]
for qn, pg, lv, st, an, opts, corr in rev5_dse_mc:
    cb.add(K, N, qn, pg, lv, "single_choice", st, an, options=opts, correct=corr)

# ==================== 05.13 Investigation Task (1 - 4) ====================
N = "05.13 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 263, "Investigation Task", "short_answer",
       "[Investigation Task #1] Expand the following expressions.\n(a) $(x + y)^2$\n(b) $(x + 2y)(x + 3y)$",
       "(a) $x^2 + 2xy + y^2$\n(b) $x^2 + 5xy + 6y^2$")
cb.add(K, N, 2, 263, "Investigation Task", "short_answer",
       "[Investigation Task #2] What is the degree of the polynomials obtained in Q1?", "$2$")
cb.add(K, N, 3, 263, "Investigation Task", "short_answer",
       "[Investigation Task #3] Make use of the three kinds of plane figures $P, Q$ and $R$ to build a rectangle representing $(x + 2y)(x + 3y)$ as shown in the figure on the right, and answer the following questions.\n"
       "(a) Find the number of pieces of $Q$'s in the rectangle.\n"
       "(b) Identify the term in the expansion of $(x + 2y)(x + 3y)$ of which the coefficient is the same as the number in (a).",
       "(a) $5$\n(b) $5xy$", figure=["inv5_q3_tiles.png", "inv5_q3.png"])
cb.add(K, N, 4, 263, "Investigation Task", "short_answer",
       "[Investigation Task #4] Suppose that $A, B, C$ and $D$ are positive numbers. After expanding the expression $(Ax + By)(Cx + Dy)$, we can verify the coefficients of the $x^2$ term, the $xy$ term and the $y^2$ term by using the three kinds of plane figures $P, Q$ and $R$ above.\n"
       "(a) Of which term is the coefficient equal to the number of pieces of $R$'s?\n"
       "(b) Of which term is the coefficient equal to the number of pieces of $P$'s?",
       "(a) The $y^2$ term\n(b) The $x^2$ term", figure="inv5_q3_tiles.png")

cb.save("教图 创新数学 1A · Chapter 5 (Polynomials)", update_manifest=False)
