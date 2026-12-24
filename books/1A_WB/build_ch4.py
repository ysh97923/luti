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
FIG_DIR = os.path.join(WS_ROOT, "ch4", "figures")
VERIFY_DIR = os.path.join(WS_ROOT, "verify_sheets")

set_source(PDF_PATH, PAGES_3X)

os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Crop all figures/tables for Chapter 4 at true 3x resolution
# Tuple: (qid, page, [x1, y1, x2, y2], out_name, desc, pad)
CROP_SPECS = [
    ("ch4_s4_4_03", 33, [680, 592, 886, 678], "ch4_4_4_q03.png", "4.4 Q3 triangle with sides (2x+1) cm, 22 cm, (3x-7) cm", 20),
]

crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = smart_crop_3x(pg, box, os.path.join(FIG_DIR, fname), pad=pad, color_thresh=18)
    crop_results.append({"id": qid, "stem": desc, "info": info})
    margins = info.get("ink_margins", (0, 0, 0, 0))
    print(f"[crop] {fname} p.{pg} size={info['crop_size']} margins={margins}")

os.makedirs(VERIFY_DIR, exist_ok=True)
for f in os.listdir(VERIFY_DIR):
    if f.startswith("verify_ch4_") and f.endswith(".png"):
        os.remove(os.path.join(VERIFY_DIR, f))

sheets = make_verification_sheets(crop_results, os.path.join(VERIFY_DIR, "verify_ch4"), per_sheet=8)
print("Generated Ch4 verification sheets:", sheets)

cb = ChapterBuilder(
    ch_num=4,
    ch_title="04 Chapter 4 Linear Equations in One Unknown",
    ws_sub="ch4",
    book_prefix=BOOK_ID,
    book_name=BOOK_NAME,
    source_pdf=PDF_PATH,
)

# ==================== 04.01 4.1 Basic Methods for Solving Equations (1 - 6) ====================
N = "04.01 4.1 Basic Methods for Solving Equations"
K = "s4_1"

cb.add(
    K, N, 1, 27, "Basic", "short_answer",
    "Consider the equation $7x + 1 = 4(x - 2)$.\n"
    "(a) Is $x = 0$ the solution of the equation?\n"
    "(b) Is $x = -3$ the solution of the equation?",
    "(a) No\n"
    "(b) Yes",
    answer_page=124,
    analysis={
        "a": "When $x = 0$,\n"
             "$\\text{L.H.S.} = 7(0) + 1 = 1$\n"
             "$\\text{R.H.S.} = 4(0 - 2) = -8$\n"
             "$\\because \\text{L.H.S.} \\neq \\text{R.H.S.}$\n"
             "$\\therefore x = 0$ is not the solution of the equation.",
        "b": "When $x = -3$,\n"
             "$\\text{L.H.S.} = 7(-3) + 1 = -20$\n"
             "$\\text{R.H.S.} = 4(-3 - 2) = -20$\n"
             "$\\because \\text{L.H.S.} = \\text{R.H.S.}$\n"
             "$\\therefore x = -3$ is the solution of the equation.",
    },
)

cb.add(
    K, N, 2, 27, "Basic", "short_answer",
    "Solve the following equations.\n"
    "(a) $h + 9 = 2$\n"
    "(b) $\\frac{s}{3} = -5$\n"
    "(c) $-2a + 1 = 13$\n"
    "(d) $3 - \\frac{5k}{4} = -7$",
    "(a) $-7$\n"
    "(b) $-15$\n"
    "(c) $-6$\n"
    "(d) $8$",
    answer_page=124,
    analysis={
        "a": "$h + 9 = 2$\n$h = 2 - 9$\n$h = -7$",
        "b": "$\\frac{s}{3} = -5$\n$s = -5 \\times 3$\n$s = -15$",
        "c": "$-2a + 1 = 13$\n$-2a = 13 - 1$\n$-2a = 12$\n$a = \\frac{12}{-2}$\n$a = -6$",
        "d": "$3 - \\frac{5k}{4} = -7$\n$-\\frac{5k}{4} = -7 - 3$\n$-\\frac{5k}{4} = -10$\n$k = -10 \\times \\left(-\\frac{4}{5}\\right)$\n$k = 8$",
    },
)

cb.add(
    K, N, 3, 28, "Basic", "short_answer",
    "Solve the following equations.\n"
    "(a) $\\frac{1}{9}(m + 4) = -2$\n"
    "(b) $10 = 2(5 - 3b)$",
    "(a) $-22$\n"
    "(b) $0$",
    answer_page=125,
    analysis={
        "a": "$\\frac{1}{9}(m + 4) = -2$\n$m + 4 = -2 \\times 9$\n$m + 4 = -18$\n$m = -18 - 4$\n$m = -22$",
        "b": "$10 = 2(5 - 3b)$\n$\\frac{10}{2} = 5 - 3b$\n$5 = 5 - 3b$\n$5 - 5 = -3b$\n$0 = -3b$\n$b = 0$",
    },
)

cb.add(
    K, N, 4, 28, "Basic", "short_answer",
    "Solve the following equations.\n"
    "(a) $4.6 - 1.5s = 8.5$\n"
    "(b) $\\frac{n}{2} + \\frac{1}{6} = \\frac{5}{3}$",
    "(a) $-2.6$\n"
    "(b) $3$",
    answer_page=126,
    analysis={
        "a": "$4.6 - 1.5s = 8.5$\n$-1.5s = 8.5 - 4.6$\n$-1.5s = 3.9$\n$s = \\frac{3.9}{-1.5}$\n$s = -2.6$",
        "b": "$\\frac{n}{2} + \\frac{1}{6} = \\frac{5}{3}$\n$\\frac{n}{2} = \\frac{5}{3} - \\frac{1}{6}$\n$\\frac{n}{2} = \\frac{3}{2}$\n$n = \\frac{3}{2} \\times 2$\n$n = 3$",
    },
)

cb.add(
    K, N, 5, 28, "Integrated Questions", "short_answer",
    "Solve the following equations.\n"
    "(a) $\\frac{4}{5}(1 - 2p) = 12$\n"
    "(b) $\\frac{4r + 1}{-3} = 9$\n"
    "(c) $2(1 + 3u) + 4 = -10$\n"
    "(d) $2 = 11 - \\frac{3 - 5y}{7}$",
    "(a) $-7$\n"
    "(b) $-7$\n"
    "(c) $-\\frac{8}{3}$\n"
    "(d) $-12$",
    answer_page=127,
    analysis={
        "a": "$\\frac{4}{5}(1 - 2p) = 12$\n$1 - 2p = 12 \\times \\frac{5}{4}$\n$1 - 2p = 15$\n$-2p = 15 - 1$\n$-2p = 14$\n$p = \\frac{14}{-2}$\n$p = -7$",
        "b": "$\\frac{4r + 1}{-3} = 9$\n$4r + 1 = 9 \\times (-3)$\n$4r + 1 = -27$\n$4r = -27 - 1$\n$4r = -28$\n$r = \\frac{-28}{4}$\n$r = -7$",
        "c": "$2(1 + 3u) + 4 = -10$\n$2(1 + 3u) = -10 - 4$\n$2(1 + 3u) = -14$\n$1 + 3u = \\frac{-14}{2}$\n$1 + 3u = -7$\n$3u = -7 - 1$\n$3u = -8$\n$u = -\\frac{8}{3}$",
        "d": "$2 = 11 - \\frac{3 - 5y}{7}$\n$2 - 11 = -\\frac{3 - 5y}{7}$\n$-9 = -\\frac{3 - 5y}{7}$\n$-9 \\times (-7) = 3 - 5y$\n$63 = 3 - 5y$\n$63 - 3 = -5y$\n$60 = -5y$\n$y = \\frac{60}{-5}$\n$y = -12$",
    },
)

cb.add(
    K, N, 6, 28, "Exam Practice", "short_answer",
    "Solve the equation $\\frac{3x - 1}{2} = 7$.",
    "$5$",
    answer_page=128,
    analysis="$\\frac{3x - 1}{2} = 7$\n"
             "$3x - 1 = 7 \\times 2$\n"
             "$3x - 1 = 14$\n"
             "$3x = 14 + 1$\n"
             "$3x = 15$\n"
             "$x = \\frac{15}{3}$\n"
             "$x = 5$",
)

# ==================== 04.02 4.2 Equations with Terms of the Same Unknown and Brackets (1 - 6) ====================
N = "04.02 4.2 Equations with Terms of the Same Unknown and Brackets"
K = "s4_2"

cb.add(
    K, N, 1, 29, "Basic", "short_answer",
    "Simplify the following expressions.\n"
    "(a) $-2a + 5a$\n"
    "(b) $3(b + 5) - b$\n"
    "(c) $m - 3m + 7m$\n"
    "(d) $2x - 5(4 - x)$",
    "(a) $3a$\n"
    "(b) $2b + 15$\n"
    "(c) $5m$\n"
    "(d) $7x - 20$",
    answer_page=128,
    analysis={
        "a": "$-2a + 5a = 3a$",
        "b": "$3(b + 5) - b$\n$= 3(b) + 3(5) - b$\n$= 3b + 15 - b$\n$= 2b + 15$",
        "c": "$m - 3m + 7m = 5m$",
        "d": "$2x - 5(4 - x)$\n$= 2x - 5(4) - 5(-x)$\n$= 2x - 20 + 5x$\n$= 7x - 20$",
    },
)

cb.add(
    K, N, 2, 29, "Basic", "short_answer",
    "Simplify the following expressions.\n"
    "(a) $1 - 5u + 2 + 3u$\n"
    "(b) $7 + 4(3 - 2s) + 9s$\n"
    "(c) $-6y - 5 + 2y - y$\n"
    "(d) $2(1 - 4k) - (k + 3)$",
    "(a) $-2u + 3$\n"
    "(b) $s + 19$\n"
    "(c) $-5y - 5$\n"
    "(d) $-9k - 1$",
    answer_page=129,
    analysis={
        "a": "$1 - 5u + 2 + 3u = -2u + 3$",
        "b": "$7 + 4(3 - 2s) + 9s$\n$= 7 + 4(3) - 4(2s) + 9s$\n$= 7 + 12 - 8s + 9s$\n$= s + 19$",
        "c": "$-6y - 5 + 2y - y = -5y - 5$",
        "d": "$2(1 - 4k) - (k + 3)$\n$= 2(1) - 2(4k) - k - 3$\n$= 2 - 8k - k - 3$\n$= -9k - 1$",
    },
)

cb.add(
    K, N, 3, 30, "Basic", "short_answer",
    "Solve the following equations.\n"
    "(a) $-5m = 7 + 2m$\n"
    "(b) $5u + 0.5 = 15.2 + 8u$",
    "(a) $-1$\n"
    "(b) $-4.9$",
    answer_page=129,
    analysis={
        "a": "$-5m = 7 + 2m$\n$-5m - 2m = 7$\n$-7m = 7$\n$m = \\frac{7}{-7}$\n$m = -1$",
        "b": "$5u + 0.5 = 15.2 + 8u$\n$5u - 8u = 15.2 - 0.5$\n$-3u = 14.7$\n$u = \\frac{14.7}{-3}$\n$u = -4.9$",
    },
)

cb.add(
    K, N, 4, 30, "Basic", "short_answer",
    "Solve the following equations.\n"
    "(a) $-3(1 - 2a) = 7 + a$\n"
    "(b) $3(1 - 2k) = \\frac{1}{5}(10k + 7)$",
    "(a) $2$\n"
    "(b) $\\frac{1}{5}$",
    answer_page=130,
    analysis={
        "a": "$-3(1 - 2a) = 7 + a$\n$-3 + 6a = 7 + a$\n$6a - a = 7 + 3$\n$5a = 10$\n$a = \\frac{10}{5}$\n$a = 2$",
        "b": "$3(1 - 2k) = \\frac{1}{5}(10k + 7)$\n$3 - 6k = 2k + \\frac{7}{5}$\n$-6k - 2k = \\frac{7}{5} - 3$\n$-8k = -\\frac{8}{5}$\n$k = -\\frac{8}{5} \\times \\left(-\\frac{1}{8}\\right)$\n$k = \\frac{1}{5}$",
    },
)

cb.add(
    K, N, 5, 30, "Integrated Questions", "short_answer",
    "Solve the following equations.\n"
    "(a) $23y - 4(5 + 6y) = -13$\n"
    "(b) $4(b + 1) = -5(1 - b)$\n"
    "(c) $3(s - 0.7) = 5.7 - 0.6(1 - s)$\n"
    "(d) $3[d - (1 - 2d)] + 8 = -4$",
    "(a) $-7$\n"
    "(b) $9$\n"
    "(c) $3$\n"
    "(d) $-1$",
    answer_page=131,
    analysis={
        "a": "$23y - 4(5 + 6y) = -13$\n$23y - 20 - 24y = -13$\n$23y - 24y = -13 + 20$\n$-y = 7$\n$y = -7$",
        "b": "$4(b + 1) = -5(1 - b)$\n$4b + 4 = -5 + 5b$\n$4b - 5b = -5 - 4$\n$-b = -9$\n$b = 9$",
        "c": "$3(s - 0.7) = 5.7 - 0.6(1 - s)$\n$3s - 2.1 = 5.7 - 0.6 + 0.6s$\n$3s - 0.6s = 5.7 - 0.6 + 2.1$\n$2.4s = 7.2$\n$s = \\frac{7.2}{2.4}$\n$s = 3$",
        "d": "$3[d - (1 - 2d)] + 8 = -4$\n$3(d - 1 + 2d) = -4 - 8$\n$3(3d - 1) = -12$\n$3d - 1 = \\frac{-12}{3}$\n$3d - 1 = -4$\n$3d = -3$\n$d = \\frac{-3}{3}$\n$d = -1$",
    },
)

cb.add(
    K, N, 6, 30, "Exam Practice", "short_answer",
    "Solve the equation $4(2x - 3) + 7(1 - x) = 8$.",
    "$13$",
    answer_page=131,
    analysis="$4(2x - 3) + 7(1 - x) = 8$\n"
             "$8x - 12 + 7 - 7x = 8$\n"
             "$8x - 7x = 8 + 12 - 7$\n"
             "$x = 13$",
)

# ==================== 04.03 4.3 Equations with Fractions (1 - 6) ====================
N = "04.03 4.3 Equations with Fractions"
K = "s4_3"

cb.add(
    K, N, 1, 31, "Basic", "short_answer",
    "Solve the following equations.\n"
    "(a) $\\frac{5k}{6} - \\frac{k}{2} = 4$\n"
    "(b) $\\frac{u}{5} - 6 = -\\frac{u}{10}$",
    "(a) $12$\n"
    "(b) $20$",
    answer_page=132,
    analysis={
        "a": "$\\frac{5k}{6} - \\frac{k}{2} = 4$\n$\\left(\\frac{5k}{6} - \\frac{k}{2}\\right) \\times 6 = 4 \\times 6$\n$5k - 3k = 24$\n$2k = 24$\n$k = \\frac{24}{2}$\n$k = 12$",
        "b": "$\\frac{u}{5} - 6 = -\\frac{u}{10}$\n$\\left(\\frac{u}{5} - 6\\right) \\times 10 = -\\frac{u}{10} \\times 10$\n$2u - 60 = -u$\n$2u + u = 60$\n$3u = 60$\n$u = \\frac{60}{3}$\n$u = 20$",
    },
)

cb.add(
    K, N, 2, 31, "Basic", "short_answer",
    "Solve the following equations.\n"
    "(a) $\\frac{a}{2} + \\frac{a + 3}{5} = 2$\n"
    "(b) $\\frac{2b - 1}{6} - \\frac{b}{10} = 1$",
    "(a) $2$\n"
    "(b) $5$",
    answer_page=133,
    analysis={
        "a": "$\\frac{a}{2} + \\frac{a + 3}{5} = 2$\n$\\left(\\frac{a}{2} + \\frac{a + 3}{5}\\right) \\times 10 = 2 \\times 10$\n$5a + 2(a + 3) = 20$\n$5a + 2a + 6 = 20$\n$5a + 2a = 20 - 6$\n$7a = 14$\n$a = \\frac{14}{7}$\n$a = 2$",
        "b": "$\\frac{2b - 1}{6} - \\frac{b}{10} = 1$\n$\\left(\\frac{2b - 1}{6} - \\frac{b}{10}\\right) \\times 30 = 1 \\times 30$\n$5(2b - 1) - 3b = 30$\n$10b - 5 - 3b = 30$\n$10b - 3b = 30 + 5$\n$7b = 35$\n$b = \\frac{35}{7}$\n$b = 5$",
    },
)

cb.add(
    K, N, 3, 31, "Basic", "short_answer",
    "Solve the following equations.\n"
    "(a) $\\frac{3x + 2}{5} = \\frac{2x}{3}$\n"
    "(b) $\\frac{1 - 5m}{8} = \\frac{5 - 3m}{7}$",
    "(a) $6$\n"
    "(b) $-3$",
    answer_page=133,
    analysis={
        "a": "$\\frac{3x + 2}{5} = \\frac{2x}{3}$\n$3(3x + 2) = 5(2x)$\n$9x + 6 = 10x$\n$9x - 10x = -6$\n$-x = -6$\n$x = 6$",
        "b": "$\\frac{1 - 5m}{8} = \\frac{5 - 3m}{7}$\n$7(1 - 5m) = 8(5 - 3m)$\n$7 - 35m = 40 - 24m$\n$-35m + 24m = 40 - 7$\n$-11m = 33$\n$m = \\frac{33}{-11}$\n$m = -3$",
    },
)

cb.add(
    K, N, 4, 32, "Integrated Questions", "short_answer",
    "Solve the following equations.\n"
    "(a) $\\frac{7a}{9} - 8 = \\frac{5a}{7}$\n"
    "(b) $\\frac{v + 9}{7} + \\frac{v - 7}{3} = -2$",
    "(a) $126$\n"
    "(b) $-2$",
    answer_page=134,
    analysis={
        "a": "$\\frac{7a}{9} - 8 = \\frac{5a}{7}$\n$\\left(\\frac{7a}{9} - 8\\right) \\times 63 = \\frac{5a}{7} \\times 63$\n$49a - 504 = 45a$\n$49a - 45a = 504$\n$4a = 504$\n$a = \\frac{504}{4}$\n$a = 126$",
        "b": "$\\frac{v + 9}{7} + \\frac{v - 7}{3} = -2$\n$\\left(\\frac{v + 9}{7} + \\frac{v - 7}{3}\\right) \\times 21 = -2 \\times 21$\n$3(v + 9) + 7(v - 7) = -42$\n$3v + 27 + 7v - 49 = -42$\n$3v + 7v = -42 - 27 + 49$\n$10v = -20$\n$v = \\frac{-20}{10}$\n$v = -2$",
    },
)

cb.add(
    K, N, 5, 32, "Integrated Questions", "short_answer",
    "Solve the following equations.\n"
    "(a) $\\frac{2u + 5}{9} = -\\frac{1 - u}{8}$\n"
    "(b) $\\frac{2k + 31}{5} - 4k = -1$\n"
    "(c) $\\frac{2q - 5}{3} - \\frac{35}{6} = \\frac{3 - 2q}{10}$\n"
    "(d) $p - \\frac{5(3 + p)}{9} = \\frac{7p}{12}$",
    "(a) $-7$\n"
    "(b) $2$\n"
    "(c) $9$\n"
    "(d) $-12$",
    answer_page=135,
    analysis={
        "a": "$\\frac{2u + 5}{9} = -\\frac{1 - u}{8}$\n$8(2u + 5) = -9(1 - u)$\n$16u + 40 = -9 + 9u$\n$16u - 9u = -9 - 40$\n$7u = -49$\n$u = \\frac{-49}{7}$\n$u = -7$",
        "b": "$\\frac{2k + 31}{5} - 4k = -1$\n$\\left(\\frac{2k + 31}{5} - 4k\\right) \\times 5 = -1 \\times 5$\n$2k + 31 - 20k = -5$\n$2k - 20k = -5 - 31$\n$-18k = -36$\n$k = \\frac{-36}{-18}$\n$k = 2$",
        "c": "$\\frac{2q - 5}{3} - \\frac{35}{6} = \\frac{3 - 2q}{10}$\n$\\left(\\frac{2q - 5}{3} - \\frac{35}{6}\\right) \\times 30 = \\frac{3 - 2q}{10} \\times 30$\n$10(2q - 5) - 175 = 3(3 - 2q)$\n$20q - 50 - 175 = 9 - 6q$\n$20q + 6q = 9 + 50 + 175$\n$26q = 234$\n$q = \\frac{234}{26}$\n$q = 9$",
        "d": "$p - \\frac{5(3 + p)}{9} = \\frac{7p}{12}$\n$\\left[p - \\frac{5(3 + p)}{9}\\right] \\times 36 = \\frac{7p}{12} \\times 36$\n$36p - 20(3 + p) = 21p$\n$36p - 60 - 20p = 21p$\n$36p - 20p - 21p = 60$\n$-5p = 60$\n$p = \\frac{60}{-5}$\n$p = -12$",
    },
)

cb.add(
    K, N, 6, 32, "Exam Practice", "short_answer",
    "Solve the equation $x = \\frac{5x - 6}{3}$.",
    "$3$",
    answer_page=136,
    analysis="$x = \\frac{5x - 6}{3}$\n"
             "$3x = 5x - 6$\n"
             "$3x - 5x = -6$\n"
             "$-2x = -6$\n"
             "$x = 3$",
)

# ==================== 04.04 4.4 Applications of Equations (1 - 9) ====================
N = "04.04 4.4 Applications of Equations"
K = "s4_4"

cb.add(
    K, N, 1, 33, "Basic", "short_answer",
    "The sum of two consecutive even numbers is $66$. Let $N$ be the smaller number. Set up an equation in $N$. (You do not need to solve the equation.)",
    "$N + (N + 2) = 66$",
    answer_page=136,
    analysis="The larger number is $N + 2$.\n"
             "$\\therefore$ The equation is $N + (N + 2) = 66$.",
)

cb.add(
    K, N, 2, 33, "Basic", "short_answer",
    "The price of a gift is half of the price of a doll. The total price of the gift and the doll is $\\$129$. Let $\\$p$ be the price of the doll. Set up an equation in $p$. (You do not need to solve the equation.)",
    "$\\frac{p}{2} + p = 129$",
    answer_page=137,
    analysis="The price of the gift is $\\$\\frac{p}{2}$.\n"
             "$\\therefore$ The equation is $\\frac{p}{2} + p = 129$.",
)

cb.add(
    K, N, 3, 33, "Basic", "short_answer",
    "In the figure, the perimeter of the triangle is $76\\text{ cm}$. Find the value of $x$.",
    "$12$",
    figure="ch4_4_4_q03.png",
    answer_page=137,
    analysis="$(2x + 1) + (3x - 7) + 22 = 76$\n"
             "$2x + 1 + 3x - 7 + 22 = 76$\n"
             "$2x + 3x = 76 - 1 + 7 - 22$\n"
             "$5x = 60$\n"
             "$x = \\frac{60}{5}$\n"
             "$x = 12$",
)

cb.add(
    K, N, 4, 33, "Basic", "short_answer",
    "This year, Betty's age is three-sevenths of her father's age. Betty's age will be $19$ next year. Find her father's age this year.",
    "$42$",
    answer_page=137,
    analysis="Let $x$ be her father's age this year.\n"
             "Then Betty's age this year is $\\frac{3x}{7}$.\n"
             "$\\frac{3x}{7} + 1 = 19$\n"
             "$\\frac{3x}{7} = 19 - 1$\n"
             "$\\frac{3x}{7} = 18$\n"
             "$x = 18 \\times \\frac{7}{3}$\n"
             "$x = 42$\n"
             "$\\therefore$ Her father's age this year is $42$.",
)

cb.add(
    K, N, 5, 34, "Basic", "short_answer",
    "A farmer has $100$ chickens and cows in total. If these animals have $234$ legs in total, find the number of chickens that the farmer has.",
    "$83$",
    answer_page=138,
    analysis="Let $N$ be the number of chickens.\n"
             "Then the number of cows is $(100 - N)$.\n"
             "$2N + 4(100 - N) = 234$\n"
             "$2N + 400 - 4N = 234$\n"
             "$2N - 4N = 234 - 400$\n"
             "$-2N = -166$\n"
             "$N = \\frac{-166}{-2}$\n"
             "$N = 83$\n"
             "$\\therefore$ The number of chickens is $83$.",
)

cb.add(
    K, N, 6, 34, "Basic", "short_answer",
    "A piece of wire with a length of $2.6\\text{ m}$ is cut into two parts and bent into two different squares. The side length of the larger square is $5\\text{ cm}$ longer than the smaller square. Find the side length of the smaller square.",
    "$30\\text{ cm}$",
    answer_page=138,
    analysis="Let $x\\text{ cm}$ be the side length of the smaller square.\n"
             "Then the side length of the larger square is $(x + 5)\\text{ cm}$.\n"
             "$4x + 4(x + 5) = 2.6 \\times 100$\n"
             "$4x + 4x + 20 = 260$\n"
             "$4x + 4x = 260 - 20$\n"
             "$8x = 240$\n"
             "$x = \\frac{240}{8}$\n"
             "$x = 30$\n"
             "$\\therefore$ The side length of the smaller square is $30\\text{ cm}$.",
)

cb.add(
    K, N, 7, 34, "Basic", "short_answer",
    "$\\$1000$ is shared among Annie, Betty and Cherry. Annie gets $\\$120$ more than Betty. Betty gets three-fifths as much as Cherry. What is the amount that Annie gets?",
    "$\\$360$",
    answer_page=139,
    analysis="Let $\\$x$ be the amount that Cherry gets.\n"
             "Then the amount that Betty gets is $\\$\\frac{3}{5}x$ and the amount that Annie gets is $\\$\\left(\\frac{3}{5}x + 120\\right)$.\n"
             "$\\left(\\frac{3}{5}x + 120\\right) + \\frac{3}{5}x + x = 1000$\n"
             "$\\frac{3}{5}x + 120 + \\frac{3}{5}x + x = 1000$\n"
             "$\\frac{3}{5}x + \\frac{3}{5}x + x = 1000 - 120$\n"
             "$\\frac{11x}{5} = 880$\n"
             "$x = 880 \\times \\frac{5}{11}$\n"
             "$x = 400$\n"
             "$\\therefore$ The amount that Annie gets is $\\$\\left(\\frac{3}{5} \\times 400 + 120\\right) = \\$360$.",
)

cb.add(
    K, N, 8, 34, "Basic", "short_answer",
    "Peter and Sam drink one-third and one-fourth of a carton of orange juice respectively. The remaining volume of the carton of orange juice is $375\\text{ mL}$. Find the original volume of the carton of orange juice.",
    "$900\\text{ mL}$",
    answer_page=139,
    analysis="Let $V\\text{ mL}$ be the original volume of the carton of orange juice.\n"
             "Then the volumes of juice that Peter and Sam drink are $\\frac{1}{3}V\\text{ mL}$ and $\\frac{1}{4}V\\text{ mL}$ respectively.\n"
             "$V - \\frac{1}{3}V - \\frac{1}{4}V = 375$\n"
             "$\\frac{5}{12}V = 375$\n"
             "$V = 375 \\times \\frac{12}{5}$\n"
             "$V = 900$\n"
             "$\\therefore$ The original volume of the carton of orange juice is $900\\text{ mL}$.",
)

cb.add(
    K, N, 9, 34, "Exam Practice", "short_answer",
    "The number of pencils owned by Amy is $5$ times that owned by Bobby. If Amy gives $16$ of her pencils to Bobby, they will have the same number of pencils. Find the total number of pencils owned by Amy and Bobby.",
    "$48$",
    answer_page=140,
    analysis="Let $N$ be the number of pencils owned by Bobby.\n"
             "Then the number of pencils owned by Amy is $5N$.\n"
             "$5N - 16 = N + 16$\n"
             "$5N - N = 16 + 16$\n"
             "$4N = 32$\n"
             "$N = \\frac{32}{4}$\n"
             "$N = 8$\n"
             "$\\therefore$ The total number of pencils owned by Amy and Bobby is $5(8) + 8 = 48$.",
)

cb.save("教图 创新数学 1A 作业簿 · Chapter 4", update_manifest=False)
