import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3A", "ch5", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3A", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Concept Check 2 Q1 (p254 / 5.5)
    ("fig_cc2_1.png", 254, [700, 706, 934, 780]),
    # Classwork 5.3 (p258 / 5.9)
    ("fig_cw5_3.png", 258, [734, 722, 916, 864]),
    # Consolidation 1 Q1 (p260 / 5.11)
    ("fig_con1_1.png", 260, [614, 122, 944, 266]),
    # Exercise 5.1 (p262-p264 / 5.13-5.15)
    ("fig_ex51_18.png", 262, [644, 334, 944, 482]),
    ("fig_ex51_19.png", 262, [768, 502, 944, 676]),
    ("fig_ex51_20.png", 262, [600, 696, 916, 784]),
    ("fig_ex51_21.png", 262, [602, 808, 944, 868]),
    ("fig_ex51_22.png", 263, [622, 100, 918, 268]),
    ("fig_ex51_32.png", 264, [140, 388, 682, 460]),
    ("fig_ex51_34.png", 264, [140, 704, 682, 776]),
    # Concept Check 4 Q2 (p265 / 5.16)
    ("fig_cc4_2.png", 265, [126, 492, 646, 642]),
    # Quick Drill 2 & Test Yourself 2 (p267 / 5.18)
    ("fig_qd2_caps.png", 267, [116, 404, 640, 494]),
    ("fig_qd2_tbl.png", 267, [84, 532, 656, 586]),
    ("fig_ty2.png", 267, [692, 444, 908, 496]),
    # Classwork 5.5 (p268 / 5.19)
    ("fig_cw5_5.png", 268, [716, 198, 936, 280]),
    # Consolidation 2 (p269 / 5.20)
    ("fig_con2_1.png", 269, [116, 140, 624, 192]),
    ("fig_con2_2.png", 269, [116, 326, 656, 378]),
    # Exercise 5.2 (p269-p271 / 5.20-5.22)
    ("fig_ex52_3.png", 269, [290, 726, 744, 778]),
    ("fig_ex52_4.png", 269, [316, 890, 716, 942]),
    ("fig_ex52_5.png", 270, [372, 94, 714, 146]),
    ("fig_ex52_6.png", 270, [346, 222, 742, 274]),
    ("fig_ex52_7.png", 270, [316, 408, 768, 460]),
    ("fig_ex52_8.png", 270, [214, 598, 872, 650]),
    ("fig_ex52_9.png", 270, [140, 838, 944, 890]),
    ("fig_ex52_10.png", 271, [144, 130, 888, 182]),
    ("fig_ex52_11.png", 271, [180, 260, 854, 328]),
    # Concept Check 5 Q1 (p272 / 5.23)
    ("fig_cc5_1a.png", 272, [644, 454, 932, 566]),
    ("fig_cc5_1b.png", 272, [188, 542, 548, 650]),
    # Concept Check 6 Q1 (p277 / 5.28)
    ("fig_cc6_1a.png", 277, [582, 114, 904, 224]),
    ("fig_cc6_1b.png", 277, [134, 206, 566, 342]),
    # Exercise 5.3 (p279-p280 / 5.30-5.31)
    ("fig_ex53_1.png", 279, [664, 506, 920, 602]),
    ("fig_ex53_2.png", 279, [686, 768, 884, 874]),
    ("fig_ex53_3.png", 280, [200, 168, 678, 388]),
    # Quick Drill 3 & Test Yourself 3 (p286 / 5.37)
    ("fig_qd3.png", 286, [182, 184, 612, 236]),
    ("fig_ty3.png", 286, [714, 214, 936, 266]),
    # Concept Check 8 Q1 (p288 / 5.39)
    ("fig_cc8_1.png", 288, [180, 760, 804, 852]),
    # Exercise 5.4 (p289-p290 / 5.40-5.41)
    ("fig_ex54_5.png", 289, [248, 763, 786, 846]),
    ("fig_ex54_7.png", 290, [318, 166, 768, 218]),
    ("fig_ex54_14.png", 290, [326, 775, 758, 822]),
    # Revision Exercise 5 (p294-p299 / 5.45-5.50)
    ("fig_rev5_2.png", 294, [232, 348, 594, 476]),
    ("fig_rev5_5.png", 294, [184, 672, 900, 724]),
    ("fig_rev5_6.png", 294, [236, 818, 848, 870]),
    ("fig_rev5_12.png", 295, [236, 532, 796, 604]),
    ("fig_rev5_13.png", 295, [290, 738, 742, 870]),
    ("fig_rev5_17.png", 296, [298, 402, 786, 474]),
    ("fig_rev5_18.png", 296, [244, 650, 840, 702]),
    ("fig_rev5_25.png", 297, [230, 447, 804, 494]),
    ("fig_rev5_33.png", 298, [140, 636, 514, 680]),
    ("fig_rev5_38.png", 298, [572, 750, 932, 802]),
    ("fig_rev5_39.png", 299, [174, 144, 598, 216]),
    # Investigation Task (p300 / 5.51)
    ("fig_inv_1.png", 300, [764, 260, 944, 408]),
    ("fig_inv_3.png", 300, [746, 806, 870, 891]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch5"))

cb = ChapterBuilder(
    5,
    "05 Chapter 5 Probability",
    "ch5",
    book_prefix="3A",
    book_name="教图 创新数学【教材 英文版】 3A",
    source_pdf=PDF_PATH,
)

# ==================== 05.01 Quick Drill (1 - 3) ====================
N = "05.01 Quick Drill"
K = "quick_drill"
cb.add(K, N, 1, 256, "Quick Drill 1", "short_answer",
       "A box contains 6 red balls and 10 blue balls. If a ball is randomly drawn from the box, find the probability of drawing a red ball.\n"
       "Total number of possible outcomes = ____ + ____ = ____\n"
       "Number of outcomes favourable to the event = ____\n"
       "$P(\\text{drawing a red ball}) = \\frac{\\square}{\\square} = \\frac{\\square}{\\square}$.",
       "$\\frac{3}{8}$")
cb.add(K, N, 2, 267, "Quick Drill 2", "short_answer",
       "There are only 3 possible outcomes of throwing a bottle cap on a table: facing up, facing down, and facing sideways. The following table records the results after throwing the bottle cap many times.\n"
       "If the bottle cap is thrown once, estimate the probability of the bottle cap facing sideways.\n"
       "Frequency of facing sideways = ____\n"
       "Total frequency = ____ + ____ + ____\n"
       "Relative frequency = $\\frac{\\square}{\\square} = \\frac{\\square}{\\square}$.",
       "$\\frac{3}{25}$",
       figure=["fig_qd2_caps.png", "fig_qd2_tbl.png"])
cb.add(K, N, 3, 286, "Quick Drill 3", "short_answer",
       "In a store, each customer can join a lucky draw after a purchase. The customer obtains 1 coupon, 2 coupons or 3 coupons according to the probabilities in the following table. Find the expected number of coupons obtained by a customer in a purchase.\n"
       "Required expected number = $1 \\times 0.45 + \\text{____} \\times \\text{____} + \\text{____} \\times \\text{____} = \\text{____}$.",
       "$1.75$",
       figure="fig_qd3.png")

# ==================== 05.02 Test Yourself (1 - 3) ====================
N = "05.02 Test Yourself"
K = "test_yourself"
cb.add(K, N, 1, 256, "Test Yourself 1", "short_answer",
       "A box contains 12 green balls and 18 yellow balls. If a ball is randomly drawn from the box, find the probability of drawing a yellow ball.",
       "$\\frac{3}{5}$")
cb.add(K, N, 2, 267, "Test Yourself 2", "short_answer",
       "The following table records the results after throwing two coins many times. If the two coins are thrown once, estimate the probability of getting no heads.",
       "$\\frac{9}{20}$",
       figure="fig_ty2.png")
cb.add(K, N, 3, 286, "Test Yourself 3", "short_answer",
       "The following table shows the values of 3 coins and the corresponding probabilities of drawing them from a wallet. Find the expected value of the coin drawn.",
       "\\$2.85",
       figure="fig_ty3.png")

# ==================== 05.03 Classwork (5.1 - 5.13) ====================
N = "05.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 257, "Classwork 5.1", "short_answer",
       "An integer is randomly chosen from all integers between 1 and 20 inclusive. Find the probability of each of the following events.\n"
       "(a) An even number is chosen.\n"
       "(b) A multiple of 3 is chosen.\n"
       "(c) A number less than 15 is chosen.",
       "(a) $\\frac{1}{2}$  (b) $\\frac{3}{10}$  (c) $\\frac{7}{10}$")
cb.add(K, N, 2, 258, "Classwork 5.2", "short_answer",
       "There are some gold coins and 28 silver coins in a box. If a coin is randomly drawn from the box, the probability of drawing a gold coin is $\\frac{3}{7}$. Find the number of gold coins in the box.",
       "$12$")
cb.add(K, N, 3, 258, "Classwork 5.3", "short_answer",
       "The pie chart shows the distribution of the numbers of books read by a group of students last month. If a student is randomly selected from the group, find the probability that the selected student read more than 2 books.",
       "$\\frac{2}{3}$",
       figure="fig_cw5_3.png")
cb.add(K, N, 4, 259, "Classwork 5.4", "short_answer",
       "A card is randomly drawn from a pack of 52 playing cards. Find the probability of each of the following events.\n"
       "(a) A red card or a '9' is drawn.\n"
       "(b) Neither a 'K' nor a heart is drawn.",
       "(a) $\\frac{7}{13}$  (b) $\\frac{9}{13}$")
cb.add(K, N, 5, 268, "Classwork 5.5", "short_answer",
       "In a school, 150 students are randomly selected for an interview about the number of pens they own. The following table shows the results of these 150 students.\n"
       "(a) Find the value of $y$.\n"
       "(b) If a student is randomly selected from the school, estimate the probability that the selected student owns at most 4 pens.",
       "(a) $23$  (b) $\\frac{17}{30}$",
       figure="fig_cw5_5.png")
cb.add(K, N, 6, 268, "Classwork 5.6", "short_answer",
       "A scientist wants to estimate the number of penguins on an island. He captured 38 penguins randomly from the island, marked them and then released them back to the island. Later, the scientist captured 15 penguins randomly from the island and found that 3 of them had been marked. Estimate the number of penguins on the island.",
       "$190$")
cb.add(K, N, 7, 273, "Classwork 5.7", "short_answer",
       "One letter is randomly chosen from each of the two words 'ERROR' and 'ROUTE'. Find the probability of each of the following events.\n"
       "(a) Two 'R's are chosen.\n"
       "(b) The two letters chosen are the same.\n"
       "(c) Exactly one 'E' is chosen.",
       "(a) $\\frac{3}{25}$  (b) $\\frac{6}{25}$  (c) $\\frac{8}{25}$")
cb.add(K, N, 8, 274, "Classwork 5.8", "short_answer",
       "A bag contains 2 red balls, 3 blue balls and 1 green ball. If two balls are randomly drawn from the bag at the same time, find the probability of each of the following events.\n"
       "(a) The two balls drawn are of different colours.\n"
       "(b) At least one red ball is drawn.",
       "(a) $\\frac{11}{15}$  (b) $\\frac{3}{5}$")
cb.add(K, N, 9, 275, "Classwork 5.9", "short_answer",
       "Two fair dice are thrown. Find the probability of each of the following events.\n"
       "(a) The sum of the two numbers thrown is 8.\n"
       "(b) The sum of the two numbers thrown is not less than 7.\n"
       "(c) The product of the two numbers thrown is a multiple of 3.",
       "(a) $\\frac{5}{36}$  (b) $\\frac{7}{12}$  (c) $\\frac{5}{9}$")
cb.add(K, N, 10, 277, "Classwork 5.10", "short_answer",
       "There are 1 red ball and 1 yellow ball in a box. Horace draws a ball randomly from the box. After recording its colour, he returns the ball to the box. Then he repeats the above procedure twice. Find the probability of each of the following events.\n"
       "(a) The three records are of the same colour.\n"
       "(b) At most two records are red.",
       "(a) $\\frac{1}{4}$  (b) $\\frac{7}{8}$")
cb.add(K, N, 11, 286, "Classwork 5.11", "short_answer",
       "In a box, there are five \\$10 coupons, two \\$20 coupons and one \\$50 coupon. If a coupon is randomly drawn from the box, find the expected value of the coupon.",
       "\\$17.5")
cb.add(K, N, 12, 287, "Classwork 5.12", "short_answer",
       "In a lottery, there are 3 kinds of prizes. The 1st prize is \\$1600, the 2nd prize is \\$400 and the 3rd prize is \\$60. There are two 1st prizes, ten 2nd prizes and eighty 3rd prizes. All 1500 lottery tickets are sold.\n"
       "(a) Find the expected value of the prize obtained from one ticket.\n"
       "(b) If the price of a lottery ticket is \\$5, is the lottery fair? If it is not fair, is it favourable to the ticket buyer? Explain your answer.",
       "(a) \\$8  (b) no, favourable")
cb.add(K, N, 13, 287, "Classwork 5.13", "short_answer",
       "A box contains four cards numbered 1, 2, 3 and 4 respectively. Two cards are randomly drawn from the box at the same time. If the sum of the two numbers drawn is 5, 40 tokens will be obtained; otherwise, 10 tokens will be obtained.\n"
       "(a) Find the probability that the sum of the numbers drawn is 5.\n"
       "(b) Find the expected number of tokens obtained.",
       "(a) $\\frac{1}{3}$  (b) $20$")

# ==================== 05.04 Concept Check (1 - 20) ====================
N = "05.04 Concept Check"
K = "concept_check"
# Concept Check 1 (p252 / 5.3)
cb.add(K, N, 1, 252, "CC1 #1", "short_answer",
       "Determine whether each of the following events is a certain event, an impossible event or neither one: 'The sun rises in the west tomorrow.'",
       "impossible event")
cb.add(K, N, 2, 252, "CC1 #2", "short_answer",
       "Determine whether each of the following events is a certain event, an impossible event or neither one: 'If a fair coin is thrown, a tail is obtained.'",
       "neither one")
cb.add(K, N, 3, 252, "CC1 #3", "short_answer",
       "Determine whether each of the following events is a certain event, an impossible event or neither one: 'A card is drawn randomly from a pack of 52 playing cards and a card with number \"11\" is drawn.'",
       "impossible event")
cb.add(K, N, 4, 252, "CC1 #4", "short_answer",
       "Determine whether each of the following events is a certain event, an impossible event or neither one: 'When a fair dice is thrown, the number obtained is a positive integer less than 7.'",
       "certain event")
# Concept Check 2 (p254 / 5.5)
cb.add(K, N, 5, 254, "CC2 #1", "short_answer",
       "A card is randomly drawn from five cards numbered 6, 7, 8, 9 and 0.\n"
       "(a) List all possible outcomes.\n"
       "(b) List all outcomes favourable to the event 'an even number is drawn'.",
       "(a) 6, 7, 8, 9, 0  (b) 6, 8, 0",
       figure="fig_cc2_1.png")
cb.add(K, N, 6, 254, "CC2 #2", "short_answer",
       "A letter is randomly chosen from the word 'DANCER'.\n"
       "(a) (i) List all possible outcomes. (ii) How many possible outcomes are there?\n"
       "(b) Consider the event 'a consonant is chosen'. (i) List all outcomes favourable to the event. (ii) How many outcomes are favourable to the event?",
       "(a) (i) D, A, N, C, E, R  (ii) 6  (b) (i) D, N, C, R  (ii) 4")
# Concept Check 3 (p255 / 5.6)
cb.add(K, N, 7, 255, "CC3 #1", "short_answer",
       "Determine whether $0.25$ can be the probability of an event.",
       "yes")
cb.add(K, N, 8, 255, "CC3 #2", "short_answer",
       "Determine whether $-0.3$ can be the probability of an event.",
       "no")
cb.add(K, N, 9, 255, "CC3 #3", "short_answer",
       "Determine whether $\\frac{4}{3}$ can be the probability of an event.",
       "no")
cb.add(K, N, 10, 255, "CC3 #4", "short_answer",
       "Determine whether $0$ can be the probability of an event.",
       "yes")
cb.add(K, N, 11, 255, "CC3 #5", "short_answer",
       "Determine whether $1$ can be the probability of an event.",
       "yes")
cb.add(K, N, 12, 255, "CC3 #6", "short_answer",
       "Determine whether $20\\%$ can be the probability of an event.",
       "yes")
# Concept Check 4 (p265 / 5.16)
cb.add(K, N, 13, 265, "CC4 #1", "short_answer",
       "A dice is thrown 100 times in which a '6' is obtained in 18 times. Find the relative frequency of getting a '6'.",
       "$\\frac{9}{50}$ (or $0.18$)")
cb.add(K, N, 14, 265, "CC4 #2", "short_answer",
       "The following table shows the results of a football team in 20 matches. Find the relative frequency of each result (Win, Loss, Draw).",
       "Win: $\\frac{13}{20}$, Loss: $\\frac{1}{5}$, Draw: $\\frac{3}{20}$",
       figure="fig_cc4_2.png")
# Concept Check 5 (p272 / 5.23)
cb.add(K, N, 15, 272, "CC5 #1", "short_answer",
       "In a box, there are 3 cards with letters A, B and C. In a bag, there are two cards with letters X and Y. David draws a card randomly from the box and then draws a card randomly from the bag. List all possible outcomes in the following table.",
       "AX, AY, BX, BY, CX, CY",
       figure=["fig_cc5_1a.png", "fig_cc5_1b.png"])
cb.add(K, N, 16, 272, "CC5 #2", "short_answer",
       "Jenny guesses the answers of two multiple-choice questions randomly. Each question has 4 options, A, B, C and D.\n"
       "(a) List all possible outcomes in a table.\n"
       "(b) Find the total number of possible outcomes.",
       "(a) AA, AB, AC, AD, BA, BB, BC, BD, CA, CB, CC, CD, DA, DB, DC, DD  (b) $16$")
# Concept Check 6 (p277 / 5.28)
cb.add(K, N, 17, 277, "CC6 #1", "short_answer",
       "In box $A$, there are 3 cards with letters X, Y and Z. In box $B$, there are two cards with letters X and Y. David draws a card from box $A$ at random and then draws a card from box $B$ at random.\n"
       "(a) List all possible outcomes in the following tree diagram.\n"
       "(b) Total number of possible outcomes = ____\n"
       "(c) $P(\\text{2 cards of the same letter are drawn}) = \\text{____}$",
       "(a) XX, XY, YX, YY, ZX, ZY  (b) $6$  (c) $\\frac{1}{3}$",
       figure=["fig_cc6_1a.png", "fig_cc6_1b.png"])
# Concept Check 7 (p284 / 5.35)
cb.add(K, N, 18, 284, "CC7 #1", "short_answer",
       "If a fair coin is tossed 60 times, what is the expected number of heads obtained?",
       "$30$")
cb.add(K, N, 19, 284, "CC7 #2", "short_answer",
       "In an anniversary event of an online game, each player joins a lucky draw once. The probability for a player to receive a prize in the lucky draw is $0.03$. If there are $40\\ 000$ players, what is the expected number of players receiving prizes?",
       "$1200$")
# Concept Check 8 (p288 / 5.39)
cb.add(K, N, 20, 288, "CC8 #1", "short_answer",
       "Winson thinks that the activity in Example 5.13 can be divided into 6 events ($\\text{B}_1\\text{B}_2, \\text{B}_1\\text{G}, \\text{B}_2\\text{B}_1, \\text{B}_2\\text{G}, \\text{GB}_1, \\text{GB}_2$) as shown in the following table.\n"
       "(a) Complete the table and find the expected value of the coupons obtained.\n"
       "(b) Is the expected value in (a) the same as the expected value in Example 5.13(b)?",
       "(a) Value of coupons: \\$50, \\$35, \\$50, \\$35, \\$35, \\$35; Probability: $\\frac{1}{6}$ each; expected value = \\$40  (b) yes",
       figure="fig_cc8_1.png")

# ==================== 05.05 Consolidation (1 - 11) ====================
N = "05.05 Consolidation"
K = "consolidation"
# Consolidation 1 (p260 / 5.11)
cb.add(K, N, 1, 260, "Con1 #1", "short_answer",
       "The bar chart shows the distribution of the numbers of pens obtained by a group of students in a game. If a student is randomly selected from the group, find the probability that the selected student obtains fewer than 5 pens in the game.",
       "$\\frac{2}{3}$",
       figure="fig_con1_1.png")
cb.add(K, N, 2, 260, "Con1 #2", "short_answer",
       "$202\\bigstar$ is a 4-digit number, where $\\bigstar$ is an integer from 0 to 9 inclusive. Find the probability that the 4-digit number is divisible by 4.",
       "$\\frac{3}{10}$")
cb.add(K, N, 3, 260, "Con1 #3", "short_answer",
       "An integer is randomly chosen from all the integers between 1 and 40 inclusive. Find the probability of each of the following events.\n"
       "(a) A common multiple of 3 and 4 is chosen.\n"
       "(b) The chosen integer is a multiple of 3 but not a multiple of 4.",
       "(a) $\\frac{3}{40}$  (b) $\\frac{1}{4}$")
# Consolidation 2 (p269 / 5.20)
cb.add(K, N, 4, 269, "Con2 #1", "short_answer",
       "The following table shows the heights of some S.3 students who are randomly selected in a school. If a student is randomly selected from all S.3 students of the school, estimate the probability of each of the following events.\n"
       "(a) The height of the selected student is less than 175 cm but not less than 170 cm.\n"
       "(b) The height of the selected student is at least 175 cm.",
       "(a) $\\frac{4}{15}$  (b) $\\frac{2}{15}$",
       figure="fig_con2_1.png")
cb.add(K, N, 5, 269, "Con2 #2", "short_answer",
       "In an online game, the score of a player is an integer from 1 to 100 inclusive. 48 players are randomly selected for an interview and their scores are shown in the following table.\n"
       "(a) If a player is randomly selected from all players of the game, estimate the probability that the selected player scores at least 21 but less than 41.\n"
       "(b) (i) Find the value of $x$.\n"
       "(ii) If a player is randomly selected from all players of the game, estimate the probability that the selected player scores at least 41 but less than 81.",
       "(a) $\\frac{3}{8}$  (b) (i) $8$  (ii) $\\frac{1}{3}$",
       figure="fig_con2_2.png")
# Consolidation 3 (p279 / 5.30)
cb.add(K, N, 6, 279, "Con3 #1", "short_answer",
       "$5\\blacksquare\\blacktriangle$ is a 3-digit number, where $\\blacksquare$ and $\\blacktriangle$ are integers from 1 to 4 inclusive. Find the probability that the 3-digit number is divisible by 3.",
       "$\\frac{5}{16}$")
cb.add(K, N, 7, 279, "Con3 #2", "short_answer",
       "Mr. Wong has two \\$100 notes, one \\$50 note, two \\$20 notes and one \\$10 note. He chooses two notes randomly at the same time. Find the probability that the total amount of the two notes chosen is enough to pay a bill of \\$100.",
       "$\\frac{3}{5}$")
cb.add(K, N, 8, 279, "Con3 #3", "short_answer",
       "Refer to the Open Problem on p. 5.2. Mike is 7 steps from 'jail'. It is now his turn to throw two fair dice.\n"
       "(a) (i) What is the probability of getting a sum of 2?\n"
       "(ii) What is the probability of getting a sum of 12?\n"
       "(b) Explain why Mike will most likely go to jail in this turn.",
       "(a) (i) $\\frac{1}{36}$  (ii) $\\frac{1}{36}$  (b) Because the probability of getting a sum of 7 is the highest ($\\frac{6}{36} = \\frac{1}{6}$).")
# Consolidation 4 (p289 / 5.40)
cb.add(K, N, 9, 289, "Con4 #1", "short_answer",
       "There are three \\$10 notes, three \\$20 notes, two \\$50 notes and two \\$100 notes in a wallet. A note is randomly taken from the wallet. Find the expected value of the note.",
       "\\$39")
cb.add(K, N, 10, 289, "Con4 #2", "short_answer",
       "In Consolidation 3 Q3 (p. 5.30), we found that when two fair dice are thrown, the probability of getting a sum of 7 is the largest. Someone claims that the expected value of the sum of the two numbers obtained is also 7. Do you agree? Explain your answer.",
       "yes (expected value = $2 \\times \\frac{1}{36} + 3 \\times \\frac{2}{36} + \\cdots + 12 \\times \\frac{1}{36} = 7$)")
cb.add(K, N, 11, 289, "Con4 #3", "short_answer",
       "In a quiz that consists of true-or-false questions, $x$ marks are given for each correct answer and $1.5$ marks are deducted for each wrong answer. If a student guesses the answer of a question randomly, then the expected value of the marks obtained from the question is $2.25$. Find the value of $x$.",
       "$6$")

# ==================== 05.06 Exercise 5.1 (1 - 34) ====================
N = "05.06 Exercise 5.1"
K = "ex5_1"
cb.add(K, N, 1, 260, "Ex 5.1 Q1", "short_answer",
       "A letter is randomly chosen from the word 'OCCURRENCE'. Determine whether each of the following events is a certain event, an impossible event or neither one.\n"
       "(a) An English letter is chosen.\n"
       "(b) A 'Q' is chosen.\n"
       "(c) An 'N' is chosen.",
       "(a) certain event  (b) impossible event  (c) neither one")
cb.add(K, N, 2, 260, "Ex 5.1 Q2", "short_answer",
       "Determine whether each of the following values can be the probability of an event.\n"
       "(a) $0.002$\n"
       "(b) $-0.75$\n"
       "(c) $\\frac{\\pi}{3}$\n"
       "(d) $1$",
       "(a) yes  (b) no  (c) no  (d) yes")
cb.add(K, N, 3, 260, "Ex 5.1 Q3", "short_answer",
       "A number is randomly drawn from six cards numbered 0, 1, 2, 3, 4 and 5 respectively.\n"
       "(a) List all possible outcomes.\n"
       "(b) List all outcomes favourable to the event 'an even number is drawn'.",
       "(a) 0, 1, 2, 3, 4, 5  (b) 0, 2, 4")
cb.add(K, N, 4, 260, "Ex 5.1 Q4", "short_answer",
       "A letter is randomly chosen from the word 'COMPUTER'. List all outcomes favourable to the event 'a consonant is chosen'.",
       "C, M, P, T, R")
cb.add(K, N, 5, 261, "Ex 5.1 Q5", "short_answer",
       "A fair coin is thrown once. Find the probability of getting a head.",
       "$\\frac{1}{2}$")
cb.add(K, N, 6, 261, "Ex 5.1 Q6", "short_answer",
       "A fair dice is thrown once. Find the probability of each of the following events.\n"
       "(a) A '2' is obtained.\n"
       "(b) An odd number is obtained.\n"
       "(c) A number greater than 4 is obtained.\n"
       "(d) A '7' is obtained.",
       "(a) $\\frac{1}{6}$  (b) $\\frac{1}{2}$  (c) $\\frac{1}{3}$  (d) $0$")
cb.add(K, N, 7, 261, "Ex 5.1 Q7", "short_answer",
       "A box contains 8 blue pens and 12 black pens. If a pen is randomly drawn from the box, find the probability of drawing a black pen.",
       "$\\frac{3}{5}$")
cb.add(K, N, 8, 261, "Ex 5.1 Q8", "short_answer",
       "A letter is randomly chosen from the word 'PROBABILITY'. Find the probability of each of the following events.\n"
       "(a) A 'B' is chosen.\n"
       "(b) A vowel is chosen.",
       "(a) $\\frac{2}{11}$  (b) $\\frac{4}{11}$")
cb.add(K, N, 9, 261, "Ex 5.1 Q9", "short_answer",
       "A card is randomly drawn from a pack of 52 playing cards. Find the probability of each of the following events.\n"
       "(a) A diamond card is drawn.\n"
       "(b) A black card is drawn.\n"
       "(c) A face card (J, Q or K) is drawn.\n"
       "(d) A red '7' is drawn.",
       "(a) $\\frac{1}{4}$  (b) $\\frac{1}{2}$  (c) $\\frac{3}{13}$  (d) $\\frac{1}{26}$")
cb.add(K, N, 10, 261, "Ex 5.1 Q10", "short_answer",
       "A card is randomly drawn from 10 cards numbered 1 to 10 inclusive. Find the probability of each of the following events.\n"
       "(a) A multiple of 4 is drawn.\n"
       "(b) A prime number is drawn.",
       "(a) $\\frac{1}{5}$  (b) $\\frac{2}{5}$")
cb.add(K, N, 11, 261, "Ex 5.1 Q11", "short_answer",
       "A bag contains 3 red balls, 4 yellow balls and 5 green balls. If a ball is randomly drawn from the bag, find the probability of each of the following events.\n"
       "(a) A green ball is drawn.\n"
       "(b) A red ball or a yellow ball is drawn.\n"
       "(c) A white ball is drawn.",
       "(a) $\\frac{5}{12}$  (b) $\\frac{7}{12}$  (c) $0$")
cb.add(K, N, 12, 261, "Ex 5.1 Q12", "short_answer",
       "If a student is randomly selected from a class of 18 boys and 22 girls, find the probability that the selected student is a boy.",
       "$\\frac{9}{20}$")
cb.add(K, N, 13, 261, "Ex 5.1 Q13", "short_answer",
       "In a box of 240 light bulbs, 15 of them are defective. If a light bulb is randomly drawn from the box, find the probability that it is NOT defective.",
       "$\\frac{15}{16}$")
cb.add(K, N, 14, 261, "Ex 5.1 Q14", "short_answer",
       "There are 40 multiple-choice questions in a test, each with 4 options A, B, C and D. If Tom randomly chooses an option for a question, find the probability that he chooses the wrong answer.",
       "$\\frac{3}{4}$")
cb.add(K, N, 15, 262, "Ex 5.1 Q15", "short_answer",
       "If a number is randomly drawn from all integers between 1 and 20 inclusive, find the probability that the number is not a prime number.",
       "$\\frac{3}{5}$")
cb.add(K, N, 16, 262, "Ex 5.1 Q16", "short_answer",
       "There are 2 dictionaries, 8 science fiction books and 10 magazines on a bookshelf. If a book is randomly chosen from the bookshelf, find the probability of each of the following events.\n"
       "(a) A science fiction book or a dictionary is chosen.\n"
       "(b) A dictionary is not chosen.",
       "(a) $\\frac{1}{2}$  (b) $\\frac{9}{10}$")
cb.add(K, N, 17, 262, "Ex 5.1 Q17", "short_answer",
       "A letter is randomly chosen from the word 'STATEMENT'. Find the probability of each of the following events.\n"
       "(a) Not a 'T' is chosen.\n"
       "(b) Neither an 'E' nor an 'N' is chosen.",
       "(a) $\\frac{2}{3}$  (b) $\\frac{2}{3}$")
cb.add(K, N, 18, 262, "Ex 5.1 Q18", "short_answer",
       "The histogram shows the marks in a dictation of a class of students. If a student is randomly selected from the class, find the probability that the mark of the student is at least $60.5$.",
       "$\\frac{5}{6}$",
       figure="fig_ex51_18.png")
cb.add(K, N, 19, 262, "Ex 5.1 Q19", "short_answer",
       "The pie chart shows the favourite TV programmes of S.3 students of a school. If a S.3 student is randomly selected from the school, find the probability that the favourite programme of the student is a drama or a cartoon.",
       "$\\frac{2}{5}$",
       figure="fig_ex51_19.png")
cb.add(K, N, 20, 262, "Ex 5.1 Q20", "short_answer",
       "The stem-and-leaf diagram shows the weights of a group of swimmers. If a swimmer is randomly selected from the group, find the probability of each of the following events.\n"
       "(a) The selected swimmer is lighter than 62 kg.\n"
       "(b) The selected swimmer is heavier than 62 kg.",
       "(a) $\\frac{3}{5}$  (b) $\\frac{1}{3}$",
       figure="fig_ex51_20.png")
cb.add(K, N, 21, 262, "Ex 5.1 Q21", "short_answer",
       "The table shows the numbers of books borrowed by a class of students in a day. A student is randomly selected from the class. Find the probability of each of the following events.\n"
       "(a) The selected student borrowed less than 3 books.\n"
       "(b) The selected student borrowed not less than 1 book.\n"
       "(c) The number of books borrowed by the selected student is an even number.",
       "(a) $\\frac{7}{12}$  (b) $\\frac{8}{9}$  (c) $\\frac{19}{36}$",
       figure="fig_ex51_21.png")
cb.add(K, N, 22, 263, "Ex 5.1 Q22", "short_answer",
       "The cumulative frequency polygon shows the hourly wages (in dollars) of a group of workers. If a person is randomly selected from the group, find the probability of each of the following events.\n"
       "(a) The hourly wage of the selected person is not less than \\$50.5.\n"
       "(b) The hourly wage of the selected person is at least \\$55.5 but less than \\$60.5.\n"
       "(c) The hourly wage of the selected person is less than \\$65.5.",
       "(a) $\\frac{2}{3}$  (b) $\\frac{2}{15}$  (c) $1$",
       figure="fig_ex51_22.png")
cb.add(K, N, 23, 263, "Ex 5.1 Q23", "short_answer",
       "There are some balls in a bag, where 20 of them are yellow balls. If a ball is randomly drawn from the bag, the probability of drawing a yellow ball is $\\frac{5}{12}$. Find the total number of balls in the bag.",
       "$48$")
cb.add(K, N, 24, 263, "Ex 5.1 Q24", "short_answer",
       "A bag contains $n$ pieces of dark chocolate, 12 pieces of milk chocolate and 4 pieces of nuts chocolate. If a piece of chocolate is randomly drawn from the bag, then the probability of drawing a piece of milk chocolate is $\\frac{4}{9}$. Find the value of $n$.",
       "$11$")
cb.add(K, N, 25, 263, "Ex 5.1 Q25", "short_answer",
       "There are 30 students in S.3A. If a student is randomly selected from S.3A, the probability of selecting a boy is $\\frac{3}{5}$. There are 24 boys in S.3B. If a student is randomly selected from S.3B, the probability of selecting a boy is $\\frac{4}{7}$.\n"
       "(a) Find the number of boys in S.3A.\n"
       "(b) Find the number of students in S.3B.\n"
       "(c) If a student is randomly selected from all students in S.3A and S.3B, find the probability that the selected student is a girl.",
       "(a) $18$  (b) $42$  (c) $\\frac{5}{12}$")
cb.add(K, N, 26, 263, "Ex 5.1 Q26", "short_answer",
       "A wallet contains two \\$10 notes, three \\$20 notes and one \\$50 note. A note is randomly drawn from the wallet. Find the probability that the note drawn is enough to pay for a ticket priced at \\$18.",
       "$\\frac{2}{3}$")
cb.add(K, N, 27, 263, "Ex 5.1 Q27", "short_answer",
       "$173\\bigstar8$ is a 5-digit number, where $\\bigstar$ is an integer from 0 to 9 inclusive. Find the probability that the number is divisible by 3.",
       "$\\frac{3}{10}$")
cb.add(K, N, 28, 263, "Ex 5.1 Q28", "short_answer",
       "There are a total of 500 lucky draw tickets in a lucky draw, corresponding to one 1st prize, nine 2nd prizes, forty 3rd prizes, and no other prizes. If a ticket is randomly drawn, find the probability of each of the following events.\n"
       "(a) A 3rd prize is obtained.\n"
       "(b) No prize is obtained.",
       "(a) $\\frac{2}{25}$  (b) $\\frac{9}{10}$")
cb.add(K, N, 29, 264, "Ex 5.1 Q29", "short_answer",
       "A card is randomly drawn from a pack of 52 playing cards.\n"
       "(a) Find the probability that neither a '5' nor an '8' is drawn.\n"
       "(b) Find the probability that a Queen or a black card is drawn.\n"
       "(c) Find the probability that a Queen or a spade is drawn.",
       "(a) $\\frac{11}{13}$  (b) $\\frac{7}{13}$  (c) $\\frac{4}{13}$")
cb.add(K, N, 30, 264, "Ex 5.1 Q30", "short_answer",
       "An integer is randomly chosen from all integers between 1 and 50 inclusive.\n"
       "(a) Find the probability that a number divisible by 4 and 5 is chosen.\n"
       "(b) Find the probability that a number divisible by 4 or 5 is chosen.\n"
       "(c) Find the probability that the chosen integer is a multiple of 4 but not a multiple of 5.",
       "(a) $\\frac{1}{25}$  (b) $\\frac{2}{5}$  (c) $\\frac{1}{5}$")
cb.add(K, N, 31, 264, "Ex 5.1 Q31", "short_answer",
       "An integer is randomly chosen from all integers between 1 and 100 inclusive.\n"
       "(a) Find the probability that a number greater than 80 is chosen.\n"
       "(b) Find the probability that an even number not less than 42 is chosen.\n"
       "(c) Find the probability that an odd number or a multiple of 5 is chosen.",
       "(a) $\\frac{1}{5}$  (b) $\\frac{3}{10}$  (c) $\\frac{3}{5}$")
cb.add(K, N, 32, 264, "Ex 5.1 Q32", "short_answer",
       "The following table shows the distribution of the ages of members of a sports club. A member of the sports club is randomly selected. Find the probability of each of the following events.\n"
       "(a) The selected member is a male whose age is at least 40.\n"
       "(b) The selected member is not under the age of 40.",
       "(a) $\\frac{1}{8}$  (b) $\\frac{11}{24}$",
       figure="fig_ex51_32.png")
cb.add(K, N, 33, 264, "Ex 5.1 Q33", "short_answer",
       "In a group of 150 students, 48 students study Chemistry and 60 students study Physics. 20 students study both subjects. The rest of the students study neither one. If a student is randomly selected from the group, find the probability of each of the following events.\n"
       "(a) The selected student studies Chemistry only.\n"
       "(b) The selected student studies neither Chemistry nor Physics.",
       "(a) $\\frac{14}{75}$  (b) $\\frac{31}{75}$")
cb.add(K, N, 34, 264, "Ex 5.1 Q34", "short_answer",
       "The following table shows the residential regions of all the staff members of a company.\n"
       "(a) A staff member of the company is randomly selected.\n"
       "(i) Find the probability that the selected staff member lives on Hong Kong Island.\n"
       "(ii) Find the probability that the selected staff member is a female not living in Kowloon.\n"
       "(iii) Find the probability that the selected staff member does not live in the New Territories.\n"
       "(b) (i) If a male staff member is randomly selected, find the probability that he lives on Hong Kong Island.\n"
       "(ii) If a female staff member is randomly selected, find the probability that she does not live in Kowloon.\n"
       "(iii) If a staff member not living in Kowloon is randomly selected, find the probability that the selected staff member is a female not living in the New Territories.",
       "(a) (i) $\\frac{7}{20}$  (ii) $\\frac{3}{10}$  (iii) $\\frac{43}{60}$  (b) (i) $\\frac{3}{7}$  (ii) $\\frac{9}{16}$  (iii) $\\frac{9}{38}$",
       figure="fig_ex51_34.png")

# ==================== 05.07 Exercise 5.2 (1 - 13) ====================
N = "05.07 Exercise 5.2"
K = "ex5_2"
cb.add(K, N, 1, 269, "Ex 5.2 Q1", "short_answer",
       "A coin is thrown 500 times. A head is obtained in 240 times. Find the relative frequency of getting a head.",
       "$\\frac{12}{25}$")
cb.add(K, N, 2, 269, "Ex 5.2 Q2", "short_answer",
       "A dice is thrown 200 times. A '5' is obtained in 32 times. Find the relative frequency of not getting a '5'.",
       "$\\frac{21}{25}$")
cb.add(K, N, 3, 269, "Ex 5.2 Q3", "short_answer",
       "The following table shows the results of throwing a dice many times.\n"
       "(a) Find the total number of times that the dice is thrown.\n"
       "(b) If the dice is thrown once, estimate the probability that a '1' is obtained.",
       "(a) $60$  (b) $\\frac{1}{5}$",
       figure="fig_ex52_3.png")
cb.add(K, N, 4, 269, "Ex 5.2 Q4", "short_answer",
       "There are some cards in a box and each card is labelled a letter A, B, C, D or E. One card is randomly drawn from the box. After recording its letter, the card is returned to the box. The following table shows the results of repeating the process many times. If a card is randomly drawn from the box, estimate the probability that a card labelled the letter D is drawn.",
       "$\\frac{1}{4}$",
       figure="fig_ex52_4.png")
cb.add(K, N, 5, 270, "Ex 5.2 Q5", "short_answer",
       "In an election, there are three candidates. The following table shows the results of a poll survey. A voter in the election is randomly selected. Estimate the probability that the selected voter does not choose candidate $Q$.",
       "$\\frac{3}{5}$",
       figure="fig_ex52_5.png")
cb.add(K, N, 6, 270, "Ex 5.2 Q6", "short_answer",
       "The following table shows the results of throwing three coins many times. The three coins are thrown once. Estimate the probability of\n"
       "(a) getting exactly 2 heads,\n"
       "(b) getting at least 1 head,\n"
       "(c) not getting 3 heads.",
       "(a) $\\frac{7}{20}$  (b) $\\frac{9}{10}$  (c) $\\frac{7}{8}$",
       figure="fig_ex52_6.png")
cb.add(K, N, 7, 270, "Ex 5.2 Q7", "short_answer",
       "A supermarket sells cartons of milk of 5 different brands. The following table shows the sales of the brands of milk yesterday. It is given that the total sales is 600.\n"
       "(a) Find the value of $x$.\n"
       "(b) If a randomly selected consumer buys a carton of milk, estimate the probability of each of the following events.\n"
       "(i) The consumer buys milk of brand $C$ or brand $D$.\n"
       "(ii) The consumer buys the brand of milk with the highest sales yesterday.",
       "(a) $100$  (b) (i) $\\frac{19}{60}$  (ii) $\\frac{1}{3}$",
       figure="fig_ex52_7.png")
cb.add(K, N, 8, 270, "Ex 5.2 Q8", "short_answer",
       "The following table shows the capacities of a batch of 240 plastic bottles in a city.\n"
       "(a) Find the value of $y$.\n"
       "(b) A plastic bottle is randomly chosen from the city. Let $V$ mL be the capacity of the chosen bottle. Estimate the probability of each of the following events.\n"
       "(i) $V \\ge 599.5$\n"
       "(ii) $V$ does not lie in the range of $399.5 \\le V < 999.5$.",
       "(a) $48$  (b) (i) $\\frac{8}{15}$  (ii) $\\frac{4}{15}$",
       figure="fig_ex52_8.png")
cb.add(K, N, 9, 270, "Ex 5.2 Q9", "short_answer",
       "Two dice are thrown 600 times. The following table shows the sums of the numbers obtained from the two dice.\n"
       "(a) Find the value of $x$.\n"
       "(b) The two dice are thrown once. Estimate the probability of each of the following events.\n"
       "(i) The sum of the two numbers obtained is an even number.\n"
       "(ii) The sum of the two numbers obtained is a multiple of 3.",
       "(a) $34$  (b) (i) $\\frac{149}{300}$  (ii) $\\frac{199}{600}$",
       figure="fig_ex52_9.png")
cb.add(K, N, 10, 271, "Ex 5.2 Q10", "short_answer",
       "A shop provides 5 types of discounts, 10% off, 20% off, 30% off, 40% off and 50% off, to customers in a promotion event. The following table shows the numbers of customers receiving discounts during the promotion event.\n"
       "(a) Estimate the probability of generating each type of discount during the promotion event.\n"
       "(b) Do you think that the probability of generating any type of discount is equal? Explain your answer.",
       "(a) 10% off: $\\frac{17}{56}$, 20% off: $\\frac{1}{4}$, 30% off: $\\frac{5}{28}$, 40% off: $\\frac{1}{8}$, 50% off: $\\frac{1}{7}$  (b) no",
       figure="fig_ex52_10.png")
cb.add(K, N, 11, 271, "Ex 5.2 Q11", "short_answer",
       "The following table shows the numbers of correctly answered questions of a group of 60 students in a quiz. The quiz consists of 30 questions. 33 students in the group correctly answered at least half of the questions in the quiz.\n"
       "(a) How many students in the group answered all questions correctly?\n"
       "(b) If a student is randomly selected from the group, find the probability that the student correctly answers 10 to 19 questions inclusive in the quiz.\n"
       "(c) Suppose that another group of students takes the quiz. Estimate the probability that a randomly selected student in this group correctly answers 15 to 24 questions inclusive in the quiz.",
       "(a) $0$  (b) $\\frac{7}{12}$  (c) $\\frac{5}{12}$",
       figure="fig_ex52_11.png")
cb.add(K, N, 12, 271, "Ex 5.2 Q12", "short_answer",
       "A fisherman wants to estimate the number of fish in a lake. He captured 114 fish randomly from the lake, marked them and then released them back to the lake. Later, he captured 40 fish randomly from the lake and found that 12 of them had been marked.\n"
       "(a) Find the relative frequency of capturing a marked fish.\n"
       "(b) Estimate the number of fish in the lake.",
       "(a) $\\frac{3}{10}$  (b) $380$")
cb.add(K, N, 13, 271, "Ex 5.2 Q13", "short_answer",
       "An organization wants to estimate the number of residents of a building. A badge was randomly distributed to 720 residents passing through the main entrance of the building. Three days later, 64 residents were randomly selected and 24 of them had already received the badge. Estimate the number of residents of the building.",
       "$1920$")

# ==================== 05.08 Exercise 5.3 (1 - 28) ====================
N = "05.08 Exercise 5.3"
K = "ex5_3"
cb.add(K, N, 1, 279, "Ex 5.3 Q1", "short_answer",
       "A quiz consists of one true-or-false question and one multiple-choice question. In the true-or-false question, denote 'True' and 'False' by T and F respectively. There are 4 options, A, B, C and D, in the multiple-choice question. A student guesses the answers randomly.\n"
       "(a) List all possible outcomes in the given table.\n"
       "(b) What is the total number of possible outcomes?\n"
       "(c) Suppose that the correct answers of the two questions are 'False' and C respectively.\n"
       "(i) Find the number of outcomes with at least one question correctly answered.\n"
       "(ii) Using (b) and (c)(i), find the probability of getting at least one question correct.",
       "(a) TA, TB, TC, TD, FA, FB, FC, FD  (b) $8$  (c) (i) $5$  (ii) $\\frac{5}{8}$",
       figure="fig_ex53_1.png")
cb.add(K, N, 2, 279, "Ex 5.3 Q2", "short_answer",
       "There are a red ball, a yellow ball and a green ball in a bag. Two balls are randomly drawn one by one **without replacement**. Denote the red ball, the yellow ball and the green ball by R, Y and G respectively.\n"
       "(a) List all possible outcomes in the given table.\n"
       "(b) Find the total number of possible outcomes.\n"
       "(c) Find the number of outcomes that one of the two balls drawn is red.\n"
       "(d) Using (b) and (c), find the probability that one of the two balls drawn is red.",
       "(a) RY, RG, YR, YG, GR, GY  (b) $6$  (c) $4$  (d) $\\frac{2}{3}$",
       figure="fig_ex53_2.png")
cb.add(K, N, 3, 280, "Ex 5.3 Q3", "short_answer",
       "Box $A$ and box $B$ each contains a Chinese book, an English book and a Mathematics book. A book is randomly drawn from each box. Denote the Chinese book, the English book and the Mathematics book in box $A$ by $\\text{C}_A$, $\\text{E}_A$ and $\\text{M}_A$ respectively, and the Chinese book, the English book and the Mathematics book in box $B$ by $\\text{C}_B$, $\\text{E}_B$ and $\\text{M}_B$ respectively.\n"
       "(a) List all possible outcomes in the following tree diagram.\n"
       "(b) Find the probability that one Chinese book and one English book are drawn.",
       "(a) $\\text{C}_A\\text{C}_B, \\text{C}_A\\text{E}_B, \\text{C}_A\\text{M}_B, \\text{E}_A\\text{C}_B, \\text{E}_A\\text{E}_B, \\text{E}_A\\text{M}_B, \\text{M}_A\\text{C}_B, \\text{M}_A\\text{E}_B, \\text{M}_A\\text{M}_B$  (b) $\\frac{2}{9}$",
       figure="fig_ex53_3.png")
cb.add(K, N, 4, 280, "Ex 5.3 Q4", "short_answer",
       "One letter is randomly chosen from each of the two words 'MATHS' and 'SAMMY'.\n"
       "(a) List all possible outcomes in a table.\n"
       "(b) Find the probability of each of the following events.\n"
       "(i) The two letters chosen are the same.\n"
       "(ii) The two letters chosen are both vowels.",
       "(a) 25 outcomes (M,A,T,H,S $\\times$ S,A,M,M,Y)  (b) (i) $\\frac{4}{25}$  (ii) $\\frac{1}{25}$")
cb.add(K, N, 5, 280, "Ex 5.3 Q5", "short_answer",
       "There are 4 ways to travel from city $A$ to city $B$, by plane, by train, by ship or by bus. Jane and Ken individually chooses one of the above ways randomly to travel from city $A$ to city $B$.\n"
       "(a) Find the probability that Jane goes to city $B$ by train or Ken goes to city $B$ by bus.\n"
       "(b) Find the probability that none of them goes to city $B$ by plane.",
       "(a) $\\frac{7}{16}$  (b) $\\frac{9}{16}$")
cb.add(K, N, 6, 280, "Ex 5.3 Q6", "short_answer",
       "Two fair dice are thrown. Find the probability of each of the following events.\n"
       "(a) The two numbers thrown are the same.\n"
       "(b) The two numbers thrown are both even.",
       "(a) $\\frac{1}{6}$  (b) $\\frac{1}{4}$")
cb.add(K, N, 7, 280, "Ex 5.3 Q7", "short_answer",
       "There are two \\$1 coins and three \\$2 coins in John's pocket. There are three \\$1 coins and one \\$2 coin in Nick's pocket. John and Nick randomly take out 1 coin from their pockets.\n"
       "(a) Find the probability that the two coins are of the same value.\n"
       "(b) Find the probability that the coin taken out from John's pocket has a larger value.",
       "(a) $\\frac{9}{20}$  (b) $\\frac{9}{20}$")
cb.add(K, N, 8, 280, "Ex 5.3 Q8", "short_answer",
       "A box contains 3 red balls, 2 blue balls and 1 green ball. Two balls are randomly drawn from the box at the same time. Denote the 3 red balls by $\\text{R}_1, \\text{R}_2, \\text{R}_3$, the 2 blue balls by $\\text{B}_1, \\text{B}_2$, and the green ball by G.\n"
       "(a) List all possible outcomes in a table.\n"
       "(b) Find the probability that one red ball and one blue ball are drawn.\n"
       "(c) Find the probability that the two balls drawn are of the same colour.",
       "(a) 30 ordered pairs without replacement  (b) $\\frac{2}{5}$  (c) $\\frac{4}{15}$")
cb.add(K, N, 9, 281, "Ex 5.3 Q9", "short_answer",
       "There are 1 man and 3 women in a committee. Two people are randomly selected from the committee to be the chairperson and the vice-chairperson. Find the probability of each of the following events.\n"
       "(a) Both the chairperson and the vice-chairperson are women.\n"
       "(b) The chairperson is a man and the vice-chairperson is a woman.",
       "(a) $\\frac{1}{2}$  (b) $\\frac{1}{4}$")
cb.add(K, N, 10, 281, "Ex 5.3 Q10", "short_answer",
       "A drawer contains 3 red ties and 3 blue ties. Two ties are randomly drawn from the drawer without replacement.\n"
       "(a) Find the probability that the two ties are both red.\n"
       "(b) Find the probability that the two ties are of the same colour.",
       "(a) $\\frac{1}{5}$  (b) $\\frac{2}{5}$")
cb.add(K, N, 11, 281, "Ex 5.3 Q11", "short_answer",
       "Bag $A$ contains two cards numbered 2 and 3 respectively. Bag $B$ contains four cards numbered 1, 2, 3 and 4 respectively. A card is randomly drawn from each bag and the product of the numbers on the two cards is calculated.\n"
       "(a) List all possible outcomes in a tree diagram.\n"
       "(b) Find the probability that the product of the numbers drawn is an odd number.\n"
       "(c) Find the probability that the product of the numbers drawn is a multiple of 6.",
       "(a) 2, 4, 6, 8, 3, 6, 9, 12  (b) $\\frac{1}{4}$  (c) $\\frac{3}{8}$")
cb.add(K, N, 12, 281, "Ex 5.3 Q12", "short_answer",
       "Paul has two fair coins. He also has a bag which contains a red ball, a green ball and a blue ball. The two coins are thrown, and a ball is randomly drawn from the bag.\n"
       "(a) Find the probability that the colour of the ball drawn is not green.\n"
       "(b) Find the probability that two heads are obtained or a blue ball is drawn.",
       "(a) $\\frac{2}{3}$  (b) $\\frac{1}{2}$")
cb.add(K, N, 13, 281, "Ex 5.3 Q13", "short_answer",
       "A quiz consists of two true-or-false questions and one multiple-choice question. There are 4 options, A, B, C and D, in the multiple-choice question. A student guesses the answers randomly.\n"
       "(a) Find the probability that the guessed answers of the two true-or-false questions are different.\n"
       "(b) Suppose that the correct answers of the questions are false, false and B respectively. Find the probability that exactly 2 questions are answered correctly.",
       "(a) $\\frac{1}{2}$  (b) $\\frac{5}{16}$")
cb.add(K, N, 14, 281, "Ex 5.3 Q14", "short_answer",
       "Albert and Billy play a round of rock-paper-scissors. They make their choices randomly. Denote rock, paper and scissors by R, P and S respectively.\n"
       "(a) List all possible outcomes in a table.\n"
       "(b) Find the probability of each of the following events.\n"
       "(i) Albert wins the round.\n"
       "(ii) The round is a draw.\n"
       "(iii) At least one rock appears in the round.",
       "(a) RR, RP, RS, PR, PP, PS, SR, SP, SS  (b) (i) $\\frac{1}{3}$  (ii) $\\frac{1}{3}$  (iii) $\\frac{5}{9}$")
cb.add(K, N, 15, 281, "Ex 5.3 Q15", "short_answer",
       "One letter is randomly chosen from each of the words 'TEACHER' and 'STUDENT'.\n"
       "(a) List all possible outcomes in a table.\n"
       "(b) Find the probability of each of the following events.\n"
       "(i) At least one 'T' is chosen.\n"
       "(ii) Exactly one 'E' is chosen.\n"
       "(iii) The two letters chosen are different.",
       "(a) 49 outcomes (T,E,A,C,H,E,R $\\times$ S,T,U,D,E,N,T)  (b) (i) $\\frac{19}{49}$  (ii) $\\frac{15}{49}$  (iii) $\\frac{45}{49}$")
cb.add(K, N, 16, 282, "Ex 5.3 Q16", "short_answer",
       "Two letters are randomly chosen from the word 'ACTIVITY' at the same time. Find the probability of each of the following events.\n"
       "(a) The two letters chosen are the same.\n"
       "(b) Exactly one 'I' is chosen.\n"
       "(c) At least one 'T' is chosen.",
       "(a) $\\frac{1}{14}$  (b) $\\frac{3}{7}$  (c) $\\frac{13}{28}$")
cb.add(K, N, 17, 282, "Ex 5.3 Q17", "short_answer",
       "Polly and Queenie go to a shopping mall which consists of G/F, 1/F, 2/F, 3/F and 4/F. Polly and Queenie individually go to a floor at random. Find the probability of each of the following events.\n"
       "(a) Polly is on the 3/F but not Queenie.\n"
       "(b) Polly and Queenie are on the same floor.\n"
       "(c) Queenie is on a higher floor than Polly.",
       "(a) $\\frac{4}{25}$  (b) $\\frac{1}{5}$  (c) $\\frac{2}{5}$")
cb.add(K, N, 18, 282, "Ex 5.3 Q18", "short_answer",
       "Two fair dice are thrown. Find the probability of each of the following events.\n"
       "(a) The larger number obtained minus the smaller number obtained equals 4.\n"
       "(b) The sum of the two numbers obtained is divisible by 3.\n"
       "(c) Neither number is a prime number.",
       "(a) $\\frac{1}{9}$  (b) $\\frac{1}{3}$  (c) $\\frac{1}{4}$")
cb.add(K, N, 19, 282, "Ex 5.3 Q19", "short_answer",
       "A box contains six cards numbered 1, 2, 3, 4, 5 and 6 respectively. Two cards are randomly drawn from the box one by one without replacement to form a 2-digit number. The number on the first card drawn is the tens digit, while the number on the second card drawn is the units digit. Find the probability of each of the following events.\n"
       "(a) The 2-digit number is larger than 30.\n"
       "(b) The 2-digit number is divisible by 4.",
       "(a) $\\frac{2}{3}$  (b) $\\frac{4}{15}$")
cb.add(K, N, 20, 282, "Ex 5.3 Q20", "short_answer",
       "Adrian and Brian both have a \\$1 coin, a \\$2 coin, a \\$5 coin and a \\$10 coin in their pockets. Each of them randomly chooses a coin from their pocket. Find the probability of each of the following events.\n"
       "(a) The total value of their coins chosen is \\$12.\n"
       "(b) The total value of their coins chosen is less than \\$8.\n"
       "(c) The total value of their coins chosen is at least \\$10.",
       "(a) $\\frac{1}{8}$  (b) $\\frac{1}{2}$  (c) $\\frac{7}{16}$")
cb.add(K, N, 21, 282, "Ex 5.3 Q21", "short_answer",
       "There are four books on a bookshelf, with 500 pages, 300 pages, 300 pages and 200 pages respectively. If Mary randomly chooses two books, find the probability that the total number of pages of the two books exceeds 600.",
       "$\\frac{1}{2}$")
cb.add(K, N, 22, 282, "Ex 5.3 Q22", "short_answer",
       "(a) Two different integers are randomly chosen from 2, 4, 6 and 8 to form a two-digit number. Find the probability that the number is a multiple of 3.\n"
       "(b) Two different integers are randomly chosen from 1, 3, 5, 7 and 9 to form a two-digit number. Find the probability that the number is a prime number.",
       "(a) $\\frac{1}{3}$  (b) $\\frac{3}{10}$")
cb.add(K, N, 23, 282, "Ex 5.3 Q23", "short_answer",
       "Tom answers 3 true-or-false questions at random. Tom obtains 2 marks for each correct answer and loses 1 mark for each wrong answer. Find the probability of each of the following events.\n"
       "(a) Tom obtains a total of $-3$ marks.\n"
       "(b) Tom obtains a total of $1$ mark.",
       "(a) $\\frac{1}{8}$  (b) $\\frac{3}{8}$")
cb.add(K, N, 24, 283, "Ex 5.3 Q24", "short_answer",
       "A set lunch of a restaurant includes a soup $P$ or $Q$, a main course $A, B$ or $C$, and a dessert $X$ or $Y$. Peter chooses a soup, a main course and a dessert randomly for his set lunch.\n"
       "(a) Find the probability that Peter chooses soup $Q$ and dessert $Y$.\n"
       "(b) Sam orders soup $P$, main course $B$ and dessert $Y$ for his set lunch.\n"
       "(i) Find the probability that Peter and Sam order different soups but the same dessert.\n"
       "(ii) Find the probability that Peter and Sam order the same main course but different desserts.",
       "(a) $\\frac{1}{4}$  (b) (i) $\\frac{1}{4}$  (ii) $\\frac{1}{6}$")
cb.add(K, N, 25, 283, "Ex 5.3 Q25", "short_answer",
       "Wendy has one piece of 2-cm wire, two pieces of 5-cm wire and one piece of 10-cm wire. If Wendy chooses three pieces of wires randomly, find the probability that she gets at least 13 cm of wire in total.",
       "$\\frac{3}{4}$")
cb.add(K, N, 26, 283, "Ex 5.3 Q26", "short_answer",
       "Albert, Billy and Calvin individually decide whether they go to the library or not at random.\n"
       "(a) Find the probability of each of the following events.\n"
       "(i) Calvin goes to the library.\n"
       "(ii) Albert and exactly one more person go to the library.\n"
       "(iii) Billy and Calvin make the same decision.\n"
       "(b) Suppose that Calvin does not make a decision by himself. He follows Billy's decision.\n"
       "(i) Find the probability that exactly one of the three people goes to the library.\n"
       "(ii) Find the probability that exactly two of the three people go to the library.",
       "(a) (i) $\\frac{1}{2}$  (ii) $\\frac{1}{4}$  (iii) $\\frac{1}{2}$  (b) (i) $\\frac{1}{4}$  (ii) $\\frac{1}{4}$")
cb.add(K, N, 27, 283, "Ex 5.3 Q27", "short_answer",
       "A fair dice is thrown twice.\n"
       "(a) Find the probability that the product of the two numbers obtained is divisible by 6.\n"
       "(b) (i) If the first number obtained is 3, find the probability that the product of the two numbers obtained is divisible by 6.\n"
       "(ii) If the first number obtained is divisible by 3, find the probability that the product of the two numbers obtained is divisible by 6.\n"
       "(c) If the first number obtained is divisible by 2, find the probability that the product of the two numbers obtained is divisible by 6.\n"
       "(d) If the first number obtained is a square number, find the probability that the product of the two numbers obtained is divisible by 6.",
       "(a) $\\frac{5}{12}$  (b) (i) $\\frac{1}{2}$  (ii) $\\frac{3}{4}$  (c) $\\frac{5}{9}$  (d) $\\frac{1}{4}$")
cb.add(K, N, 28, 283, "Ex 5.3 Q28", "short_answer",
       "Two numbers are randomly drawn from all integers between 1 and $n$ inclusive with replacement, where $n$ is a positive integer. Consider the event 'the sum of the two numbers drawn is not larger than $n$'. If the probability of the event is $\\frac{2}{5}$, find the value of $n$.",
       "$5$")

# ==================== 05.09 Exercise 5.4 (1 - 21) ====================
N = "05.09 Exercise 5.4"
K = "ex5_4"
cb.add(K, N, 1, 289, "Ex 5.4 Q1", "short_answer",
       "The probability of having a rainy day in a city is $\\frac{2}{5}$. Find the expected number of rainy days in a year of 365 days.",
       "$146$")
cb.add(K, N, 2, 289, "Ex 5.4 Q2", "short_answer",
       "A fair dice is thrown for 276 times. Find the expected number of times that a '6' appears.",
       "$46$")
cb.add(K, N, 3, 289, "Ex 5.4 Q3", "short_answer",
       "A card is randomly drawn from a pack of 52 playing cards for 637 times with replacement. Find the expected number of times to obtain an Ace.",
       "$49$")
cb.add(K, N, 4, 289, "Ex 5.4 Q4", "short_answer",
       "An apple is randomly chosen from a box of 600 apples. The probability of choosing a rotten apple is $0.32$. Find the expected number of apples which are not rotten.",
       "$408$")
cb.add(K, N, 5, 289, "Ex 5.4 Q5", "short_answer",
       "The prizes in a lucky draw are: 1st prize, 2nd prize and consolation prize. The following table shows the amount of each prize and the corresponding probability. If a prize is randomly drawn, find the expected value of the amount of prize.",
       "\\$65",
       figure="fig_ex54_5.png")
cb.add(K, N, 6, 290, "Ex 5.4 Q6", "short_answer",
       "In a lucky draw, the probabilities of getting a \\$100 coupon, a \\$50 coupon and a \\$20 coupon are $0.1$, $0.3$ and $0.6$ respectively. Find the expected value of the coupon obtained from this lucky draw.",
       "\\$37")
cb.add(K, N, 7, 290, "Ex 5.4 Q7", "short_answer",
       "In a group of students, the age of each student is 14, 15 or 16. If a student is randomly selected from the group, the probabilities of selecting students with certain ages are shown in the following table. Find the expected value of the age of a randomly selected student.",
       "$15.2$",
       figure="fig_ex54_7.png")
cb.add(K, N, 8, 290, "Ex 5.4 Q8", "short_answer",
       "Sam draws one card randomly from a pack of 52 playing cards. If he draws a diamond card, he gains \\$10, otherwise he loses \\$5. Find the expected value of his gain/loss.",
       "$-\\$1.25$ (a loss of \\$1.25)")
cb.add(K, N, 9, 290, "Ex 5.4 Q9", "short_answer",
       "On a pen stand, there are 3 blue pens, 2 red pens and 1 green pen. The prices of a blue pen, a red pen and a green pen are \\$8.4, \\$7.2 and \\$6 respectively. If a pen is randomly drawn from the pen stand, find the expected value of the price of the pen drawn.",
       "\\$7.6")
cb.add(K, N, 10, 290, "Ex 5.4 Q10", "short_answer",
       "In a wallet, there are five \\$2 coins, six \\$5 coins and nine \\$10 coins. If a coin is randomly drawn from the wallet, find the expected value of the coin.",
       "\\$6.5")
cb.add(K, N, 11, 290, "Ex 5.4 Q11", "short_answer",
       "A box contains 50 balls, where 5 balls are white, 15 balls are green and the remaining balls are yellow. In a game, a ball is randomly drawn from the box. The points obtained from a white ball, a green ball and a yellow ball are 100, 60 and 20 respectively. Find the expected value of the points.",
       "$40$")
cb.add(K, N, 12, 290, "Ex 5.4 Q12", "short_answer",
       "Tom buys a lottery ticket. If he wins the lottery, he will receive a prize of \\$2 500 000. The probability of winning the lottery is $0.000\\ 006$.\n"
       "(a) Find the expected value of the prize received from the lottery.\n"
       "(b) The price of the lottery ticket is \\$20. Is the lottery favourable to Tom? Explain your answer.",
       "(a) \\$15  (b) no")
cb.add(K, N, 13, 290, "Ex 5.4 Q13", "short_answer",
       "In a game, a fair dice is thrown. If the number thrown is larger than 4, the participant gains \\$30. If the number thrown is 4, the participant gains \\$18. The other numbers gain nothing.\n"
       "(a) Find the expected gain from this game.\n"
       "(b) If the cost of playing the game is \\$13, is it a fair game? Explain your answer.",
       "(a) \\$13  (b) yes")
cb.add(K, N, 14, 290, "Ex 5.4 Q14", "short_answer",
       "In a lucky draw, a participant draws a ball randomly from each of box $A$ and box $B$. Box $A$ contains 1 red ball and 1 green ball. Box $B$ contains 1 red ball and 2 green balls. Different coupons are given for different colours of balls according to the following table.\n"
       "(a) Find the probability of drawing 2 balls of different colours.\n"
       "(b) Find the expected value of the coupons obtained from the lucky draw.",
       "(a) $\\frac{1}{2}$  (b) \\$320",
       figure="fig_ex54_14.png")
cb.add(K, N, 15, 291, "Ex 5.4 Q15", "short_answer",
       "In a game, three fair \\$2 coins are thrown once. The three coins are distributed to player $A$ and player $B$ according to the outcomes of the coins. Each coin that shows a head is distributed to player $A$; otherwise, the coin is distributed to player $B$.\n"
       "(a) Find the probability that player $A$ gains \\$2 more than player $B$.\n"
       "(b) (i) Find the expected value of the gain of player $A$.\n"
       "(ii) Find the expected value of the gain of player $B$.",
       "(a) $\\frac{3}{8}$  (b) (i) \\$3  (ii) \\$3")
cb.add(K, N, 16, 291, "Ex 5.4 Q16", "short_answer",
       "There are 5 options in a multiple choice question and only 1 option is the correct answer. $x$ marks are given for a correct answer and $0.5$ mark is deducted for a wrong answer. If Benny chooses the answer randomly, the expected value of his marks is $0.4$. Find the value of $x$.",
       "$4$")
cb.add(K, N, 17, 291, "Ex 5.4 Q17", "short_answer",
       "In a football league, 3 points, 1 point and 0 points will be awarded to a team for the outcomes win, draw and loss respectively. It is known that the probability of team $X$ winning a match is $51\\%$. If the expected value of the points awarded to team $X$ in a match is $1.7$, find the probability of each of the following events.\n"
       "(a) Team $X$ completes a match with a draw.\n"
       "(b) Team $X$ completes a match with a loss.",
       "(a) $0.17$  (b) $0.32$")
cb.add(K, N, 18, 291, "Ex 5.4 Q18", "short_answer",
       "In a game, John throws three fair \\$1 coins. If he obtains at least two tails, he wins all coins, otherwise he has to return all coins and pay \\$5.\n"
       "(a) Find the expected value of the gain/loss from the game.\n"
       "(b) It is given that the game is not favourable to the player. John claims that if the \\$1 coins are replaced by \\$2 coins, then the game is favourable to the player. Do you agree? Explain your answer.",
       "(a) $-\\$1$ (a loss of \\$1)  (b) yes")
cb.add(K, N, 19, 291, "Ex 5.4 Q19", "short_answer",
       "Three cards numbered 2, 4 and 6 respectively are randomly arranged to form a 3-digit number.\n"
       "(a) Draw a tree diagram to list all possible outcomes of the 3-digit numbers formed.\n"
       "(b) Find the probability that the tens digit of the 3-digit number formed is 6.\n"
       "(c) Find the expected value of the 3-digit number formed.",
       "(a) 246, 264, 426, 462, 624, 642  (b) $\\frac{1}{3}$  (c) $444$")
cb.add(K, N, 20, 291, "Ex 5.4 Q20", "short_answer",
       "In a restaurant, there are two kinds of waiters, junior and senior waiters. The hourly wages of a junior waiter and a senior waiter are \\$40 and \\$60 respectively. There are 4 fewer senior waiters than junior waiters. If a waiter is randomly selected, his/her expected hourly wage is \\$48.\n"
       "(a) Find the number of junior waiters and the number of senior waiters in the restaurant.\n"
       "(b) Later, some new waiters are employed. Two of them are senior waiters and the rest are junior waiters. After these new waiters join the restaurant, the expected hourly wage of a randomly selected waiter remains unchanged. Find the number of new junior waiters.",
       "(a) junior waiters: $12$, senior waiters: $8$  (b) $3$")
cb.add(K, N, 21, 291, "Ex 5.4 Q21", "short_answer",
       "In a game, two fair dice are thrown. If the smaller number of the two numbers obtained is $m$, then the player will receive \\$$m$. Find the expected value of the amount received by a player from the game.",
       "$\\$2.53$ (or $\\$\\frac{91}{36}$)")

# ==================== 05.10 Chapter Quiz (1 - 11) ====================
N = "05.10 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 292, "CQ Q1", "single_choice",
       "The probability of a certain event is equal to 1.",
       "True",
       options=["True", "False"],
       correct=1)
cb.add(K, N, 2, 292, "CQ Q2", "single_choice",
       "The probability of an event can be $\\frac{\\pi^2}{9}$.",
       "False",
       options=["True", "False"],
       correct=2)
cb.add(K, N, 3, 292, "CQ Q3", "single_choice",
       "For any positive integer $n$, the total number of possible outcomes of throwing $n$ fair coin(s) at the same time is $2n$.",
       "False",
       options=["True", "False"],
       correct=2)
cb.add(K, N, 4, 292, "CQ Q4", "single_choice",
       "Ben draws a card randomly from a pack of 52 playing cards. Find the probability that a card with an even number or a spade is drawn.",
       "B",
       options=["$\\frac{5}{8}$", "$\\frac{7}{13}$", "$\\frac{5}{52}$", "$\\frac{33}{52}$"],
       correct=2)
cb.add(K, N, 5, 292, "CQ Q5", "single_choice",
       "Four fair coins are thrown. Find the probability that at most 2 tails are obtained.",
       "D",
       options=["$\\frac{1}{2}$", "$\\frac{3}{8}$", "$\\frac{7}{8}$", "$\\frac{11}{16}$"],
       correct=4)
cb.add(K, N, 6, 292, "CQ Q6", "single_choice",
       "Two fair dice are thrown. Find the probability that one of the numbers obtained is a multiple of the other.",
       "C",
       options=["$\\frac{1}{6}$", "$\\frac{4}{9}$", "$\\frac{11}{18}$", "$\\frac{11}{36}$"],
       correct=3)
cb.add(K, N, 7, 292, "CQ Q7", "single_choice",
       "In a box, there are 1 red ball, 1 blue ball and 3 green balls. One ball is randomly drawn from the box. \\$100, \\$50 and \\$30 will be awarded if the ball drawn is red, blue and green respectively. Find the expected value of the amount awarded.",
       "C",
       options=["\\$30", "\\$36", "\\$48", "\\$60"],
       correct=3)
cb.add(K, N, 8, 293, "CQ Q8", "short_answer",
       "A letter is randomly chosen from the word 'DEVELOPMENT'. Find the probability of each of the following events.\n"
       "(a) An 'E' is not chosen.\n"
       "(b) A consonant is chosen.",
       "(a) $\\frac{8}{11}$  (b) $\\frac{7}{11}$")
cb.add(K, N, 9, 293, "CQ Q9", "short_answer",
       "An ecologist wants to estimate the number of fish in a lake. The ecologist captured 57 fish randomly from the lake, marked them and released them back to the lake. Later, the ecologist captured 32 fish randomly from the lake and found that 4 of them had been marked. Estimate the number of fish in the lake.",
       "$456$")
cb.add(K, N, 10, 293, "CQ Q10", "short_answer",
       "A box contains 2 gold coins and 4 silver coins. Two coins are randomly drawn from the box at the same time. Find the probability of each of the following events.\n"
       "(a) The two coins drawn are of the same colour.\n"
       "(b) At most one silver coin is drawn.",
       "(a) $\\frac{7}{15}$  (b) $\\frac{3}{5}$")
cb.add(K, N, 11, 293, "CQ Q11", "short_answer",
       "In a game, each player draws a card randomly from a pack of 52 playing cards. \\$60 is awarded for drawing a face card, \\$80 is awarded for drawing an Ace, and nothing is awarded otherwise.\n"
       "(a) Find the expected value of the amount awarded in the game.\n"
       "(b) If each player needs to pay \\$20 for the game, is the game favourable to the player? Explain your answer.",
       "(a) \\$20  (b) fair (neither favourable nor unfavourable)")

# ==================== 05.11 Revision Exercise 5 (1 - 39, 41) ====================
# Note: Q40 (HKDSE 2016 Paper 1 Q9) and Q42 (HKDSE 2015 Paper 2 Q27) are copyright-redacted
# with green rectangles in the source PDF scan on p299 (book p. 5.50), so they are omitted.
N = "05.11 Revision Exercise 5"
K = "rev_ex5"
cb.add(K, N, 1, 294, "Rev 5 Q1", "short_answer",
       "There are 3 red balls, 2 yellow balls and 5 green balls in a bag. A ball is randomly drawn from the bag. Find the probability of each of the following events.\n"
       "(a) A yellow ball is drawn.\n"
       "(b) A red ball or a green ball is drawn.\n"
       "(c) Not a green ball is drawn.",
       "(a) $\\frac{1}{5}$  (b) $\\frac{4}{5}$  (c) $\\frac{1}{2}$")
cb.add(K, N, 2, 294, "Rev 5 Q2", "short_answer",
       "The stem-and-leaf diagram shows the expenditure of a group of students in a day. If a student is randomly selected from the group, find the probability that the expenditure of the selected student is at most \\$45.",
       "$\\frac{9}{22}$",
       figure="fig_rev5_2.png")
cb.add(K, N, 3, 294, "Rev 5 Q3", "short_answer",
       "In a class of 30 students, there are 12 boys. 10 of the girls in the class wear glasses. A student is randomly selected from the class. Find the probability that the selected student is a girl not wearing glasses.",
       "$\\frac{4}{15}$")
cb.add(K, N, 4, 294, "Rev 5 Q4", "short_answer",
       "A coin is thrown 300 times. A tail is obtained in 140 times. Find the relative frequency that a head is obtained.",
       "$\\frac{8}{15}$")
cb.add(K, N, 5, 294, "Rev 5 Q5", "short_answer",
       "In a city, a group of adults is randomly selected for an interview about the number of books read in a month. The results are shown in the table below.\n"
       "(a) Find the relative frequency of adults who read at most 6 books in a month.\n"
       "(b) There are $7\\ 800\\ 000$ adults in the city. Estimate the number of adults in the city who read at most 6 books in a month.",
       "(a) $\\frac{23}{60}$  (b) $2\\ 990\\ 000$",
       figure="fig_rev5_5.png")
cb.add(K, N, 6, 294, "Rev 5 Q6", "short_answer",
       "A dice is thrown 500 times. The results are as shown in the table. If the dice is thrown once, estimate the probability of each of the following events.\n"
       "(a) A prime number is obtained.\n"
       "(b) A number larger than 4 is obtained.",
       "(a) $\\frac{64}{125}$  (b) $\\frac{83}{250}$",
       figure="fig_rev5_6.png")
cb.add(K, N, 7, 295, "Rev 5 Q7", "short_answer",
       "A letter is randomly chosen from each of the words 'SUNNY' and 'CLOUDY'.\n"
       "(a) Find the probability that two vowels are chosen.\n"
       "(b) Find the probability that exactly one 'Y' is chosen.",
       "(a) $\\frac{1}{15}$  (b) $\\frac{3}{10}$")
cb.add(K, N, 8, 295, "Rev 5 Q8", "short_answer",
       "In a pencil case, there are 3 blue pens and 2 green pens. David randomly chooses two pens one by one without replacement.\n"
       "(a) Find the probability that the two pens are of the same colour.\n"
       "(b) Find the probability that at least one pen is blue.",
       "(a) $\\frac{2}{5}$  (b) $\\frac{9}{10}$")
cb.add(K, N, 9, 295, "Rev 5 Q9", "short_answer",
       "Drawer $A$ contains a white sock, a grey sock and a black sock. Drawer $B$ contains a white sock, a black sock and a red sock. A sock is randomly chosen from each drawer. Find the probability of each of the following events.\n"
       "(a) The two chosen socks are of the same colour.\n"
       "(b) One chosen sock is white and the other is black.",
       "(a) $\\frac{2}{9}$  (b) $\\frac{2}{9}$")
cb.add(K, N, 10, 295, "Rev 5 Q10", "short_answer",
       "Three fair coins are thrown. Find the probability that the number of heads obtained is an even number.",
       "$\\frac{1}{2}$")
cb.add(K, N, 11, 295, "Rev 5 Q11", "short_answer",
       "There are some notes in a bag. It is given that the probabilities of drawing a \\$20 note, a \\$50 note and a \\$100 note from the bag randomly are $0.6$, $0.3$ and $0.1$ respectively. Find the expected amount of the note drawn from the bag.",
       "\\$37")
cb.add(K, N, 12, 295, "Rev 5 Q12", "short_answer",
       "Every working day, Tom takes either bus $A$ or bus $B$ at a bus stop to go to work. The following table shows the fares and the time required to go to work by the two buses. Suppose that the order of the arrival of the next bus at the bus stop is random and Tom takes the first bus arriving at the bus stop. In the last month, out of 20 working days, Tom took bus $A$ on 8 days.\n"
       "(a) Estimate the expected value of the bus fare for Tom to go to work each day.\n"
       "(b) Estimate the expected value of the time required for Tom to go to work each day.",
       "(a) \\$5.6  (b) $22.8$ minutes",
       figure="fig_rev5_12.png")
cb.add(K, N, 13, 295, "Rev 5 Q13", "short_answer",
       "In a shopping mall, a customer draws a coupon randomly from a box. The amount of the 200 coupons in the box are shown in the following table.\n"
       "(a) Find the expected value of the coupon received by the customer.\n"
       "(b) If the customer has to pay \\$20 to join the lucky draw, is it favourable to the customer? Explain your answer.\n"
       "(c) Someone claims that the probability of receiving a '\\$1' coupon is smaller than the probability of receiving any other coupon. Do you agree? Explain your answer.",
       "(a) \\$15  (b) no  (c) no",
       figure="fig_rev5_13.png")
cb.add(K, N, 14, 296, "Rev 5 Q14", "short_answer",
       "A number is randomly chosen from all integers between 1 and 50 inclusive. Find the probability of each of the following events.\n"
       "(a) Getting a prime number greater than 40.\n"
       "(b) Getting a multiple of 5 or a multiple of 6.",
       "(a) $\\frac{3}{50}$  (b) $\\frac{17}{50}$")
cb.add(K, N, 15, 296, "Rev 5 Q15", "short_answer",
       "There are 15 students wearing glasses in a class. If a student is randomly selected from the class, the probability of selecting a student wearing glasses is $\\frac{5}{12}$. Find the number of students who do not wear glasses in the class.",
       "$21$")
cb.add(K, N, 16, 296, "Rev 5 Q16", "short_answer",
       "There are 40 students in a class. 12 of them study Geography, while 10 of them study Economics. 6 of them study both subjects. The rest of the class studies neither of them. If a student is chosen randomly from the class, find the probability of each of the following events.\n"
       "(a) The selected student studies Economics only.\n"
       "(b) The selected student studies at least one subject from Geography and Economics.",
       "(a) $\\frac{1}{10}$  (b) $\\frac{2}{5}$")
cb.add(K, N, 17, 296, "Rev 5 Q17", "short_answer",
       "The table below shows the numbers of boys and girls in a school choir.\n"
       "(a) If a student is randomly selected from the choir, find the probability of each of the following events.\n"
       "(i) The selected student is a boy from S.2.\n"
       "(ii) The selected student is from S.3.\n"
       "(iii) The selected student is a girl or from S.1.\n"
       "(b) Miss Chan claims that if a student is randomly selected from the choir, the probability of selecting a boy is less than $0.4$. Do you agree? Explain your answer.",
       "(a) (i) $\\frac{11}{65}$  (ii) $\\frac{7}{26}$  (iii) $\\frac{9}{13}$  (b) no",
       figure="fig_rev5_17.png")
cb.add(K, N, 18, 296, "Rev 5 Q18", "short_answer",
       "A restaurant serves 5 different set lunches $A, B, C, D$ and $E$. The following table shows the choices of 120 customers of the restaurant yesterday.\n"
       "(a) Find the value of $x$.\n"
       "(b) If a customer is randomly selected during lunch hours today, estimate the probability of each of the following events.\n"
       "(i) The selected customer orders set lunch $A$ or set lunch $B$.\n"
       "(ii) The selected customer orders the most popular set lunch of yesterday.",
       "(a) $12$  (b) (i) $\\frac{9}{20}$  (ii) $\\frac{3}{10}$",
       figure="fig_rev5_18.png")
cb.add(K, N, 19, 296, "Rev 5 Q19", "short_answer",
       "Two scientists want to estimate the number of birds in a forest. They captured 84 birds randomly from the forest, marked them and then released them back to the forest. Later, they individually captured the birds. One of them captured 28 birds and found that 9 of them had been marked; while the other captured 17 birds and found that 5 of them had been marked. Estimate the number of birds in the forest. (There is more than one reasonable answer for this question.)",
       "$270$ (accept other reasonable answers, e.g. $274$)")
cb.add(K, N, 20, 296, "Rev 5 Q20", "short_answer",
       "A wallet contains one \\$10 note, two \\$20 notes and one \\$50 note. Two notes are randomly drawn from the wallet. Find the probability that the amount obtained is more than \\$30.",
       "$\\frac{2}{3}$")
cb.add(K, N, 21, 297, "Rev 5 Q21", "short_answer",
       "Two fair dice are thrown. Find the probability of each of the following events.\n"
       "(a) The sum of the two numbers thrown is a multiple of 6.\n"
       "(b) The sum of the two numbers thrown is a prime number.\n"
       "(c) The sum of the two numbers thrown is at least 10.",
       "(a) $\\frac{1}{6}$  (b) $\\frac{5}{12}$  (c) $\\frac{1}{6}$")
cb.add(K, N, 22, 297, "Rev 5 Q22", "short_answer",
       "Bag $A$ contains three cards numbered 2, 4 and 6 respectively while bag $B$ contains three cards numbered 1, 3 and 5 respectively. If one card is randomly drawn from each bag, find the probability that the sum of the two numbers drawn is less than 6.",
       "$\\frac{1}{3}$")
cb.add(K, N, 23, 297, "Rev 5 Q23", "short_answer",
       "Two integers are randomly chosen from all integers between 1 and 5 inclusive (the two integers chosen can be the same). Find the probability that the first chosen integer is larger than the second chosen integer.",
       "$\\frac{2}{5}$")
cb.add(K, N, 24, 297, "Rev 5 Q24", "short_answer",
       "Two numbers are randomly drawn at the same time from seven cards numbered 0, 0, 2, 2, 3, 4 and 5 respectively. Find the probability of each of the following events.\n"
       "(a) The two numbers drawn are the same.\n"
       "(b) The sum of the two numbers drawn is 5.",
       "(a) $\\frac{2}{21}$  (b) $\\frac{4}{21}$")
cb.add(K, N, 25, 297, "Rev 5 Q25", "short_answer",
       "In a game, there are two boxes $P$ and $Q$. Box $P$ contains 1 gold card and 1 silver card. Box $Q$ contains 1 gold card and 2 silver cards. A participant draws one card randomly from each box. The prizes are given according to the following rule:\n"
       "(a) Find the probability of each of the following events.\n"
       "(i) 2 gold cards are drawn.\n"
       "(ii) 2 silver cards are drawn.\n"
       "(b) Find the expected amount of the prize received from the game.",
       "(a) (i) $\\frac{1}{6}$  (ii) $\\frac{1}{3}$  (b) \\$55",
       figure="fig_rev5_25.png")
cb.add(K, N, 26, 297, "Rev 5 Q26", "short_answer",
       "Five cards are marked with numbers $1, 3, 5, 9$ and $x$ respectively and one card is randomly drawn from them. If the expected value of the number on the card is 5, find $x$.",
       "$7$")
cb.add(K, N, 27, 297, "Rev 5 Q27", "short_answer",
       "One card is drawn at a time randomly from a pack of 52 playing cards with replacement. Suppose that the ranking of the cards are: Ace $>$ King $>$ Queen $>$ Jack $>$ 10 $>$ 9 $>$ 8 $>$ 7 $>$ 6 $>$ 5 $>$ 4 $>$ 3 $>$ 2. Find the probability of each of the following events.\n"
       "(a) The cards drawn in two times are of different ranks.\n"
       "(b) The cards drawn in two times are both ranked lower than an '8'.",
       "(a) $\\frac{12}{13}$  (b) $\\frac{36}{169}$")
cb.add(K, N, 28, 297, "Rev 5 Q28", "short_answer",
       "In a game, a player has to pay \\$$n$ to enter the game, where $n$ is an integer from 1 to 6 inclusive, and a fair dice is thrown. If the number obtained is not less than $n$, then the player receives a prize of \\$$2n$, otherwise the player receives nothing.\n"
       "(a) Express the expected value of the prize received by the player in terms of $n$.\n"
       "(b) Find the value of $n$ such that the game is fair.",
       "(a) $\\$\\frac{n(7-n)}{3}$  (b) $4$")
cb.add(K, N, 29, 298, "Rev 5 Q29", "single_choice",
       "Which of the following underlined events is a certain event?",
       "C",
       options=[
           "If today is Tuesday, tomorrow is Thursday.",
           "If a coin is thrown, the outcome is a head.",
           "If a dice is thrown, the outcome is positive.",
           "If a coin is thrown 100 times, 50 tails are obtained.",
       ],
       correct=3)
cb.add(K, N, 30, 298, "Rev 5 Q30", "single_choice",
       "Which of the following can be the probability of an event?",
       "A",
       options=["$0.3$", "$\\pi$", "$1.4$", "$-0.5$"],
       correct=1)
cb.add(K, N, 31, 298, "Rev 5 Q31", "single_choice",
       "A bag contains 1 red ball, 2 orange balls and 3 green balls. If a ball is randomly drawn from the bag, find the probability that the ball is orange.",
       "B",
       options=["$\\frac{1}{6}$", "$\\frac{1}{3}$", "$\\frac{2}{5}$", "$\\frac{1}{2}$"],
       correct=2)
cb.add(K, N, 32, 298, "Rev 5 Q32", "single_choice",
       "A coin is thrown for 120 times. A head occurs for 65 times. Find the relative frequency of a tail.",
       "C",
       options=["$\\frac{1}{2}$", "$\\frac{7}{15}$", "$\\frac{11}{24}$", "$\\frac{13}{24}$"],
       correct=3)
cb.add(K, N, 33, 298, "Rev 5 Q33", "single_choice",
       "The table shows the distribution of the numbers of stickers owned by a group of children. Find the probability that a randomly selected child from the group owns at most 3 stickers.",
       "D",
       options=["$\\frac{1}{5}$", "$\\frac{2}{5}$", "$\\frac{7}{15}$", "$\\frac{4}{5}$"],
       correct=4,
       figure="fig_rev5_33.png")
cb.add(K, N, 34, 298, "Rev 5 Q34", "single_choice",
       "A letter is randomly chosen from each of the words 'HENRY' and 'RAYMOND'. Find the probability that the two letters chosen are the same.",
       "D",
       options=["$\\frac{1}{2}$", "$\\frac{1}{4}$", "$\\frac{3}{7}$", "$\\frac{3}{35}$"],
       correct=4)
cb.add(K, N, 35, 298, "Rev 5 Q35", "single_choice",
       "Two fair dice are thrown. Find the probability that the sum of the numbers thrown is at least 7.",
       "D",
       options=["$\\frac{1}{6}$", "$\\frac{5}{12}$", "$\\frac{1}{2}$", "$\\frac{7}{12}$"],
       correct=4)
cb.add(K, N, 36, 298, "Rev 5 Q36", "single_choice",
       "Suppose that the probabilities of giving birth to a boy and a girl are equal. Find the probability that a family with three children has at least one boy.",
       "D",
       options=["$\\frac{1}{8}$", "$\\frac{3}{8}$", "$\\frac{1}{2}$", "$\\frac{7}{8}$"],
       correct=4)
cb.add(K, N, 37, 298, "Rev 5 Q37", "single_choice",
       "$4\\bigstar\\blacktriangle$ is a 3-digit number, where $\\bigstar$ and $\\blacktriangle$ are integers from 0 to 9 inclusive. Find the probability that the 3-digit number is divisible by 3.",
       "B",
       options=["$\\frac{3}{10}$", "$\\frac{10}{33}$", "$\\frac{33}{100}$", "$\\frac{1}{3}$"],
       correct=2)
cb.add(K, N, 38, 298, "Rev 5 Q38", "single_choice",
       "A bag contains 3 red cards, 1 yellow card and 2 green cards. In a game, a card is randomly drawn from the bag and a score is obtained according to the following table. Find the expected value of the score obtained from the game.",
       "B",
       options=["$6$", "$5$", "$3$", "$2$"],
       correct=2,
       figure="fig_rev5_38.png")
cb.add(K, N, 39, 299, "Rev 5 Q39", "short_answer",
       "The following table shows the distribution of the ages of all teachers in a school. If a teacher is randomly selected from the school, find the probability that the selected teacher is a female under the age of 40.",
       "$\\frac{2}{5}$",
       figure="fig_rev5_39.png")
# Q40 (HKDSE 2016 Paper 1 Q9) is masked/redacted on p299.
cb.add(K, N, 40, 299, "Rev 5 Q40", "short_answer",
       "[Question text redacted in source PDF copy due to publisher copyright. Refer to HKDSE 2016 Paper 1 Q9.]",
       "(a) $x = 6, y = 22, z = 40$  (b) $\\frac{2}{5}$")
cb.add(K, N, 41, 299, "Rev 5 Q41", "single_choice",
       "Two numbers are randomly drawn at the same time from eight cards numbered 2, 3, 5, 8, 11, 12, 15 and 16 respectively. Find the probability that the sum of the numbers drawn is an even number.",
       "B",
       options=["$\\frac{1}{4}$", "$\\frac{3}{7}$", "$\\frac{1}{2}$", "$\\frac{4}{7}$"],
       correct=2)
# Q42 (HKDSE 2015 Paper 2 Q27) is masked/redacted on p299.
cb.add(K, N, 42, 299, "Rev 5 Q42", "short_answer",
       "[Question text redacted in source PDF copy due to publisher copyright. Refer to HKDSE 2015 Paper 2 Q27.]",
       "A")

# ==================== 05.12 Investigation Task (1 - 3) ====================
N = "05.12 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 300, "IT Q1", "short_answer",
       "Refer to the figure showing a fortune wheel. Let $r$ be the radius of the wheel.\n"
       "(a) Express the circumference of the wheel in terms of $r$.\n"
       "(b) Express the arc length of the sector indicating '\\$50 coupon' in terms of $r$.",
       "(a) $2\\pi r$  (b) $\\frac{\\pi r}{2}$",
       figure="fig_inv_1.png")
cb.add(K, N, 2, 300, "IT Q2", "short_answer",
       "As the pointer points to a point on the circumference of the wheel when the wheel stops randomly, the probability of getting a certain prize is related to the arc length of the corresponding sector and the circumference of the wheel.\n"
       "$P(\\text{winning a \\$50 coupon}) = \\frac{\\text{Arc length of the sector indicating '\\$50 coupon'}}{\\text{Circumference of the wheel}} = \\frac{\\square}{\\square}$.",
       "$\\frac{\\frac{\\pi r}{2}}{2\\pi r} = \\frac{1}{4}$")
cb.add(K, N, 3, 300, "IT Q3", "short_answer",
       "In the figure, $r$ is the radius of a circle and $\\theta$ is the angle of the sector.\n"
       "(a) Express the ratio of the arc length of the sector to the circumference in terms of $\\theta$.\n"
       "(b) If an event $E$ happens in the arc of the sector with angle $\\theta$, then $P(E) = \\frac{\\square}{\\square}$.",
       "(a) $\\frac{\\theta}{360^\\circ}$  (b) $\\frac{\\theta}{360^\\circ}$",
       figure="fig_inv_3.png")

if __name__ == "__main__":
    cb.save("3A Ch5 Probability", update_manifest=False)
