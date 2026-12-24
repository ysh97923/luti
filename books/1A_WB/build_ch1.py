import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))

from weixue_builder import ChapterBuilder

BOOK_ID = "1A_WB"
BOOK_NAME = "教图 创新数学【作业簿 英文版】 1A"
PDF_PATH = os.path.join(REPO_ROOT, "workspaces", BOOK_ID, "merged_source.pdf")

cb = ChapterBuilder(
    ch_num=1,
    ch_title="01 Chapter 1 Basic Computation",
    ws_sub="ch1",
    book_prefix=BOOK_ID,
    book_name=BOOK_NAME,
    source_pdf=PDF_PATH,
)

# ==================== 01.01 1.1 Divisibility (Q1 - Q9) ====================
N = "01.01 1.1 Divisibility"
K = "s1_1"

cb.add(
    K, N, 1, 1, "Basic", "short_answer",
    "Consider the numbers $102, 104, 106, 108, 110, 112, 114, 116, 118$ and $120$.\n"
    "(a) Which numbers are divisible by $4$?\n"
    "(b) Which numbers are divisible by $8$?\n"
    "(c) Among the numbers divisible by $8$, are all of them divisible by $2$?\n"
    "(d) Among the numbers divisible by $2$, are all of them divisible by $4$?",
    "(a) $104, 108, 112, 116, 120$\n"
    "(b) $104, 112, 120$\n"
    "(c) Yes\n"
    "(d) No",
    answer_page=66,
    analysis={
        "a": "$\\because 4, 8, 12, 16$ and $20$ are divisible by $4$.\n"
             "$\\therefore 104, 108, 112, 116$ and $120$ are divisible by $4$.",
        "b": "Note that all the numbers divisible by $8$ must be divisible by $4$.\n"
             "Consider the numbers in (a).\n"
             "$\\because 104 \\div 8 = 13$, $108 \\div 8 = 13\\dots 4$, $112 \\div 8 = 14$,\n"
             "$116 \\div 8 = 14\\dots 4$, $120 \\div 8 = 15$\n"
             "$\\therefore 104, 112$ and $120$ are divisible by $8$.",
        "c": "Yes. All of them are divisible by $2$.",
        "d": "No. Not all of them are divisible by $4$.",
    },
)

cb.add(
    K, N, 2, 1, "Basic", "short_answer",
    "Determine whether each of the following sentences is true.\n"
    "(a) A number divisible by $10$ must be divisible by $5$.\n"
    "(b) A number divisible by $8$ must be divisible by $4$.\n"
    "(c) A number divisible by $3$ must be divisible by $6$.\n"
    "(d) A number divisible by $3$ must be divisible by $2$.",
    "(a) True\n"
    "(b) True\n"
    "(c) False\n"
    "(d) False",
    answer_page=67,
    analysis={
        "a": "True.\nA number divisible by $10$ must be divisible by $5$.",
        "b": "True.\nA number divisible by $8$ must be divisible by $4$.",
        "c": "False.\nOdd numbers that are divisible by $3$ are not divisible by $6$.",
        "d": "False.\nOdd numbers that are divisible by $3$ are not divisible by $2$.",
    },
)

cb.add(
    K, N, 3, 2, "Basic", "short_answer",
    "Determine whether the following numbers are divisible by $4$.\n"
    "(a) $6713$\n"
    "(b) $90\\ 990$",
    "(a) No\n"
    "(b) No",
    answer_page=67,
    analysis={
        "a": "$\\because 13$ is not divisible by $4$.\n"
             "$\\therefore 6713$ is not divisible by $4$.",
        "b": "$\\because 90 \\div 4 = 22\\dots 2$\n"
             "$\\therefore 90$ is not divisible by $4$.\n"
             "$\\therefore 90\\ 990$ is not divisible by $4$.",
    },
)

cb.add(
    K, N, 4, 2, "Basic", "short_answer",
    "Determine whether the following numbers are divisible by $6$.\n"
    "(a) $4104$\n"
    "(b) $8811$",
    "(a) Yes\n"
    "(b) No",
    answer_page=67,
    analysis={
        "a": "$\\because 4104$ is divisible by $2$,\n"
             "and $4 + 1 + 0 + 4 = 9$, which is divisible by $3$.\n"
             "$\\therefore 4104$ is divisible by $6$.",
        "b": "$\\because 8811$ is not divisible by $2$.\n"
             "$\\therefore 8811$ is not divisible by $6$.",
    },
)

cb.add(
    K, N, 5, 2, "Basic", "short_answer",
    "Determine whether the following numbers are divisible by $8$.\n"
    "(a) $7240$\n"
    "(b) $33\\ 388$",
    "(a) Yes\n"
    "(b) No",
    answer_page=68,
    analysis={
        "a": "$\\because 240 \\div 8 = 30$\n"
             "$\\therefore 240$ is divisible by $8$.\n"
             "$\\therefore 7240$ is divisible by $8$.",
        "b": "$\\because 388 \\div 8 = 48\\dots 4$\n"
             "$\\therefore 388$ is not divisible by $8$.\n"
             "$\\therefore 33\\ 388$ is not divisible by $8$.",
    },
)

cb.add(
    K, N, 6, 2, "Basic", "short_answer",
    "Determine whether the following numbers are divisible by $9$.\n"
    "(a) $4005$\n"
    "(b) $28\\ 035$",
    "(a) Yes\n"
    "(b) Yes",
    answer_page=68,
    analysis={
        "a": "$4 + 0 + 0 + 5 = 9$, which is divisible by $9$.\n"
             "$\\therefore 4005$ is divisible by $9$.",
        "b": "$2 + 8 + 0 + 3 + 5 = 18$, which is divisible by $9$.\n"
             "$\\therefore 28\\ 035$ is divisible by $9$.",
    },
)

cb.add(
    K, N, 7, 2, "Integrated Questions", "short_answer",
    "1♥58 is a four-digit number.\n"
    "(a) Is 1♥58 divisible by $4$?\n"
    "(b) If 1♥58 is divisible by $9$, find the value of ♥.",
    "(a) No\n"
    "(b) $4$",
    answer_page=68,
    analysis={
        "a": "$\\because 58 \\div 4 = 14\\dots 2$\n"
             "$\\therefore 58$ is not divisible by $4$.\n"
             "$\\therefore$ 1♥58 is not divisible by $4$.",
        "b": "$\\because$ 1♥58 is divisible by $9$.\n"
             "$\\therefore$ 1 + ♥ + 5 + 8 = ♥ + 14 must be divisible by $9$.\n"
             "$\\therefore$ The value of ♥ is $4$.",
    },
)

cb.add(
    K, N, 8, 2, "Integrated Questions", "short_answer",
    "30 ♠♠5 is a five-digit number.\n"
    "(a) Is 30 ♠♠5 divisible by $2, 4, 6$ and $8$?\n"
    "(b) If 30 ♠♠5 is divisible by $3$, find the smallest possible value of ♠.",
    "(a) No\n"
    "(b) $2$",
    answer_page=69,
    analysis={
        "a": "$\\because$ 30 ♠♠5 is not an even number.\n"
             "$\\therefore$ 30 ♠♠5 is not divisible by $2, 4, 6$ and $8$.",
        "b": "$\\because$ 30 ♠♠5 is divisible by $3$.\n"
             "$\\therefore$ 3 + 0 + ♠ + ♠ + 5 = ♠ × 2 + 8 must be divisible by $3$.\n"
             "$\\therefore$ The possible values of ♠ are $2, 5$ and $8$.\n"
             "$\\therefore$ The smallest possible value of ♠ is $2$.",
    },
)

cb.add(
    K, N, 9, 2, "Integrated Questions", "short_answer",
    "Consider four digits $2, 3, 5$ and $8$.\n"
    "(a) Form all three-digit numbers which are divisible by $3$.\n"
    "(b) Form all four-digit numbers which are divisible by $6$.",
    "(a) $258, 285, 528, 582, 825, 852$\n"
    "(b) $2358, 2538, 3258, 3528, 5238, 5328, 3582, 3852, 5382, 5832, 8352, 8532$",
    answer_page=69,
    analysis={
        "a": "Note that neither $2 + 3 + 5 = 10$, $2 + 3 + 8 = 13$ nor $3 + 5 + 8 = 16$ is divisible by $3$.\n"
             "Only $2 + 5 + 8 = 15$ is divisible by $3$.\n"
             "$\\therefore$ The three digits must be $2, 5$ and $8$.\n"
             "$\\therefore$ The required numbers are $258, 285, 528, 582, 825$ and $852$.",
        "b": "The required numbers must be divisible by both $2$ and $3$.\n"
             "$\\because 2 + 3 + 5 + 8 = 18$, which is divisible by $3$.\n"
             "$\\therefore$ All four-digit numbers formed by $2, 3, 5$ and $8$ are divisible by $3$.\n"
             "$\\because$ The required numbers are divisible by $2$.\n"
             "$\\therefore$ The last digits of the required numbers should be $2$ or $8$.\n"
             "$\\therefore$ The required numbers are $2358, 2538, 3258, 3528, 5238, 5328, 3582, 3852, 5382, 5832, 8352$ and $8532$.",
    },
)

# ==================== 01.02 1.2 Prime Factorization (Q1 - Q8) ====================
N = "01.02 1.2 Prime Factorization"
K = "s1_2"

cb.add(
    K, N, 1, 3, "Basic", "short_answer",
    "(a) Find the 7th multiple of $13$.\n"
    "(b) Find the 15th multiple of $8$.",
    "(a) $91$\n"
    "(b) $120$",
    answer_page=70,
    analysis={
        "a": "$13 \\times 7 = 91$\n"
             "$\\therefore$ The 7th multiple of $13$ is $91$.",
        "b": "$8 \\times 15 = 120$\n"
             "$\\therefore$ The 15th multiple of $8$ is $120$.",
    },
)

cb.add(
    K, N, 2, 3, "Basic", "short_answer",
    "The 5th multiple of a number is $120$. Find the number.",
    "$24$",
    answer_page=70,
    analysis="$120 \\div 5 = 24$\n$\\therefore$ The required number is $24$.",
)

cb.add(
    K, N, 3, 3, "Basic", "short_answer",
    "Find all factors of each of the following numbers.\n"
    "(a) $20$\n"
    "(b) $315$",
    "(a) $1, 2, 4, 5, 10, 20$\n"
    "(b) $1, 3, 5, 7, 9, 15, 21, 35, 45, 63, 105, 315$",
    answer_page=70,
    analysis={
        "a": "$20 = 1 \\times 20 = 2 \\times 10 = 4 \\times 5$\n"
             "$\\therefore$ The factors of $20$ are $1, 2, 4, 5, 10$ and $20$.",
        "b": "$315 = 1 \\times 315 = 3 \\times 105 = 5 \\times 63 = 7 \\times 45 = 9 \\times 35 = 15 \\times 21$\n"
             "$\\therefore$ The factors of $315$ are $1, 3, 5, 7, 9, 15, 21, 35, 45, 63, 105$ and $315$.",
    },
)

cb.add(
    K, N, 4, 3, "Basic", "short_answer",
    "Find the value of each of the following expressions.\n"
    "(a) $5^2$\n"
    "(b) $2^4$",
    "(a) $25$\n"
    "(b) $16$",
    answer_page=71,
    analysis={
        "a": "$5^2 = 5 \\times 5 = 25$",
        "b": "$2^4 = 2 \\times 2 \\times 2 \\times 2 = 16$",
    },
)

cb.add(
    K, N, 5, 4, "Basic", "short_answer",
    "Use index notation to represent each of the following expressions.\n"
    "(a) $3 \\times 3 \\times 3 \\times 3$\n"
    "(b) $2 \\times 2 \\times 2 \\times 2 \\times 2$\n"
    "(c) $2 \\times 2 \\times 5 \\times 5 \\times 5 \\times 5$\n"
    "(d) $7 \\times 3 \\times 7 \\times 7 \\times 3 \\times 3 \\times 3 \\times 3$",
    "(a) $3^4$\n"
    "(b) $2^5$\n"
    "(c) $2^2 \\times 5^4$\n"
    "(d) $7^3 \\times 3^5$",
    answer_page=71,
    analysis={
        "a": "$3 \\times 3 \\times 3 \\times 3 = 3^4$",
        "b": "$2 \\times 2 \\times 2 \\times 2 \\times 2 = 2^5$",
        "c": "$2 \\times 2 \\times 5 \\times 5 \\times 5 \\times 5 = 2^2 \\times 5^4$",
        "d": "$7 \\times 3 \\times 7 \\times 7 \\times 3 \\times 3 \\times 3 \\times 3 = 7^3 \\times 3^5$",
    },
)

cb.add(
    K, N, 6, 4, "Basic", "short_answer",
    "Determine whether each of the following is a prime number.\n"
    "(a) $131$\n"
    "(b) $954$",
    "(a) Yes\n"
    "(b) No",
    answer_page=72,
    analysis={
        "a": "$\\because$ The last digit of $131$ is not an even number.\n"
             "$\\therefore 2$ is not a factor of $131$.\n"
             "$\\because 1 + 3 + 1 = 5$, which is not divisible by $3$.\n"
             "$\\therefore 3$ is not a factor of $131$.\n"
             "$\\because$ The last digit of $131$ is not $0$ or $5$.\n"
             "$\\therefore 5$ is not a factor of $131$.\n"
             "$\\because 131 \\div 7 = 18\\dots 5$\n"
             "$\\therefore 7$ is not a factor of $131$.\n"
             "$\\because 131 \\div 11 = 11\\dots 10$\n"
             "$\\therefore 11$ is not a factor of $131$.\n"
             "Since $13^2 = 169 > 131$, the process stops.\n"
             "$\\therefore 131$ is a prime number.",
        "b": "$\\because$ The last digit of $954$ is an even number.\n"
             "$\\therefore 2$ is a factor of $954$.\n"
             "$\\therefore 954$ is not a prime number.",
    },
)

cb.add(
    K, N, 7, 4, "Basic", "short_answer",
    "Express each of the following numbers as a product of prime factors. (Give your answers in index notation.)\n"
    "(a) $88$\n"
    "(b) $180$",
    "(a) $2^3 \\times 11$\n"
    "(b) $2^2 \\times 3^2 \\times 5$",
    answer_page=72,
    analysis={
        "a": "By short division:\n"
             "$88 \\div 2 = 44$\n"
             "$44 \\div 2 = 22$\n"
             "$22 \\div 2 = 11$\n"
             "$\\therefore 88 = 2^3 \\times 11$",
        "b": "By short division:\n"
             "$180 \\div 2 = 90$\n"
             "$90 \\div 2 = 45$\n"
             "$45 \\div 3 = 15$\n"
             "$15 \\div 3 = 5$\n"
             "$\\therefore 180 = 2^2 \\times 3^2 \\times 5$",
    },
)

cb.add(
    K, N, 8, 4, "Integrated Questions", "short_answer",
    "Consider the following natural numbers:\n"
    "$20, 45, 68, 91, 97, 115, 128, 167, 171$\n"
    "A student wants to find all prime numbers among the above natural numbers according to the sieve of Eratosthenes.\n"
    "(a) Which of the above natural numbers are multiples of $2$?\n"
    "(b) Apart from multiples of $2$, which of the above natural numbers are multiples of $3$?\n"
    "(c) Apart from multiples of $2$ and multiples of $3$, which of the above natural numbers are composite numbers?\n"
    "(d) Which of the above natural numbers are prime numbers?",
    "(a) $20, 68, 128$\n"
    "(b) $45, 171$\n"
    "(c) $91, 115$\n"
    "(d) $97, 167$",
    answer_page=73,
    analysis={
        "a": "$\\because$ The last digits of $20, 68$ and $128$ are even numbers, and the last digits of $45, 91, 97, 115, 167$ and $171$ are not even numbers.\n"
             "$\\therefore 20, 68, 128$ are multiples of $2$.",
        "b": "$\\because 4 + 5 = 9$ and $1 + 7 + 1 = 9$, which are multiples of $3$, while $9 + 1 = 10$, $9 + 7 = 16$, $1 + 1 + 5 = 7$ and $1 + 6 + 7 = 14$ are not multiples of $3$.\n"
             "$\\therefore 45$ and $171$ are multiples of $3$.",
        "c": "$\\because$ The last digit of $115$ is $5$, and the last digits of $91, 97, 167$ are not $0$ or $5$.\n"
             "$\\therefore 115$ is a multiple of $5$.\n"
             "$\\because 91 \\div 7 = 13$, $97 \\div 7 = 13\\dots 6$, $167 \\div 7 = 23\\dots 6$\n"
             "$\\therefore 91$ is a multiple of $7$.\n"
             "Since $11^2 = 121 > 97$, $97$ is prime.\n"
             "$167 \\div 11 = 15\\dots 2$, and since $13^2 = 169 > 167$, $167$ is prime.\n"
             "$\\therefore 91$ and $115$ are composite numbers.",
        "d": "$97$ and $167$ are prime numbers.",
    },
)

# ==================== 01.03 1.3 H.C.F. and L.C.M. (Q1 - Q9) ====================
N = "01.03 1.3 H.C.F. and L.C.M."
K = "s1_3"

cb.add(
    K, N, 1, 5, "Basic", "short_answer",
    "Find the H.C.F. of the following numbers.\n"
    "(a) $2 \\times 3 \\times 5$ and $2 \\times 5 \\times 7$\n"
    "(b) $2^3 \\times 5 \\times 7$ and $2^2 \\times 5^3 \\times 11$",
    "(a) $10$\n"
    "(b) $20$",
    answer_page=74,
    analysis={
        "a": "Common prime factors with lowest powers: $2$ and $5$.\n"
             "$\\therefore \\text{H.C.F.} = 2 \\times 5 = 10$",
        "b": "Common prime factors with lowest powers: $2^2$ and $5$.\n"
             "$\\therefore \\text{H.C.F.} = 2^2 \\times 5 = 20$",
    },
)

cb.add(
    K, N, 2, 5, "Basic", "short_answer",
    "Find the L.C.M. of the following numbers.\n"
    "(a) $3 \\times 5 \\times 11$ and $2 \\times 3 \\times 5$\n"
    "(b) $2 \\times 3^3 \\times 5$ and $2^2 \\times 3 \\times 5$",
    "(a) $330$\n"
    "(b) $540$",
    answer_page=74,
    analysis={
        "a": "All prime factors with highest powers: $2, 3, 5, 11$.\n"
             "$\\therefore \\text{L.C.M.} = 2 \\times 3 \\times 5 \\times 11 = 330$",
        "b": "All prime factors with highest powers: $2^2, 3^3, 5$.\n"
             "$\\therefore \\text{L.C.M.} = 2^2 \\times 3^3 \\times 5 = 540$",
    },
)

cb.add(
    K, N, 3, 5, "Basic", "short_answer",
    "Find the H.C.F. and L.C.M. of $12$ and $28$ by short division.",
    "$\\text{H.C.F.} = 4$, $\\text{L.C.M.} = 84$",
    answer_page=75,
    analysis="By short division:\n"
             "Divide $12, 28$ by $2 \\rightarrow 6, 14$\n"
             "Divide $6, 14$ by $2 \\rightarrow 3, 7$\n"
             "$\\therefore \\text{H.C.F.} = 2 \\times 2 = 4$\n"
             "$\\therefore \\text{L.C.M.} = 2 \\times 2 \\times 3 \\times 7 = 84$",
)

cb.add(
    K, N, 4, 5, "Basic", "short_answer",
    "Find the H.C.F. and L.C.M. of $25, 60$ and $90$ by short division.",
    "$\\text{H.C.F.} = 5$, $\\text{L.C.M.} = 900$",
    answer_page=75,
    analysis="By short division for H.C.F.:\n"
             "Divide $25, 60, 90$ by $5 \\rightarrow 5, 12, 18$ (no further common factor of all three)\n"
             "$\\therefore \\text{H.C.F.} = 5$\n"
             "Continue short division for L.C.M.:\n"
             "Divide $5, 12, 18$ by $2 \\rightarrow 5, 6, 9$\n"
             "Divide $5, 6, 9$ by $3 \\rightarrow 5, 2, 3$\n"
             "$\\therefore \\text{L.C.M.} = 5 \\times 2 \\times 3 \\times 5 \\times 2 \\times 3 = 900$",
)

cb.add(
    K, N, 5, 6, "Basic", "short_answer",
    "Find the H.C.F. and L.C.M. of $48$ and $54$ by prime factorization.",
    "$\\text{H.C.F.} = 6$, $\\text{L.C.M.} = 432$",
    answer_page=75,
    analysis="$48 = 2^4 \\times 3$\n"
             "$54 = 2 \\times 3^3$\n"
             "$\\therefore \\text{H.C.F.} = 2 \\times 3 = 6$\n"
             "$\\therefore \\text{L.C.M.} = 2^4 \\times 3^3 = 432$",
)

cb.add(
    K, N, 6, 6, "Basic", "short_answer",
    "Find the H.C.F. and L.C.M. of $18, 24$ and $32$ by prime factorization.",
    "$\\text{H.C.F.} = 2$, $\\text{L.C.M.} = 288$",
    answer_page=75,
    analysis="$18 = 2 \\times 3^2$\n"
             "$24 = 2^3 \\times 3$\n"
             "$32 = 2^5$\n"
             "$\\therefore \\text{H.C.F.} = 2$\n"
             "$\\therefore \\text{L.C.M.} = 2^5 \\times 3^2 = 288$",
)

cb.add(
    K, N, 7, 6, "Integrated Questions", "short_answer",
    "The H.C.F. of ♥ and $63$ is $7$. If ♥ is smaller than $63$, find all possible values of ♥.",
    "$7, 14, 28, 35, 49, 56$",
    answer_page=76,
    analysis="Note that $63 = 3^2 \\times 7$.\n"
             "$\\because$ The H.C.F. of ♥ and $63$ is $7$.\n"
             "$\\therefore 7$ is a factor of ♥ while $3$ is not.\n"
             "$\\therefore$ The possible values of ♥ are $7$, $14$ ($= 2 \\times 7$), $28$ ($= 2^2 \\times 7$), $35$ ($= 5 \\times 7$), $49$ ($= 7^2$) and $56$ ($= 2^3 \\times 7$).",
)

cb.add(
    K, N, 8, 6, "Integrated Questions", "short_answer",
    "The L.C.M. of ♠ and $18$ is $72$. Find all possible values of ♠.",
    "$8, 24, 72$",
    answer_page=76,
    analysis="$\\because$ The L.C.M. of ♠ and $18$ is $72$, where $18 = 2 \\times 3^2$ and $72 = 2^3 \\times 3^2$.\n"
             "$\\therefore 2^3$ must be a factor of ♠, and $3$ and $3^2$ may be factors of ♠.\n"
             "$\\therefore$ The possible values of ♠ are $8$ ($= 2^3$), $24$ ($= 2^3 \\times 3$) and $72$ ($= 2^3 \\times 3^2$).",
)

cb.add(
    K, N, 9, 6, "Integrated Questions", "short_answer",
    "Peter, Paul and Mary start at the same time in the same direction to run around a stadium. Peter completes a round in $90$ seconds, Paul in $120$ seconds and Mary in $160$ seconds. If they start at the same position, after how many rounds will each of them complete when they meet again?",
    "Peter: $16$, Paul: $12$, Mary: $9$",
    answer_page=76,
    analysis="By prime factorization:\n"
             "$90 = 2 \\times 3^2 \\times 5$\n"
             "$120 = 2^3 \\times 3 \\times 5$\n"
             "$160 = 2^5 \\times 5$\n"
             "$\\therefore \\text{L.C.M.} = 2^5 \\times 3^2 \\times 5 = 1440$\n"
             "$\\therefore$ They will meet again after $1440$ seconds.\n"
             "$\\therefore$ Peter will complete $(1440 \\div 90) = 16$ rounds,\n"
             "Paul will complete $(1440 \\div 120) = 12$ rounds,\n"
             "Mary will complete $(1440 \\div 160) = 9$ rounds.",
)

# ==================== 01.04 1.4 Arithmetic Operations of Whole Numbers (Q1 - Q7) ====================
N = "01.04 1.4 Arithmetic Operations of Whole Numbers"
K = "s1_4"

cb.add(
    K, N, 1, 7, "Basic", "short_answer",
    "Write down the arithmetic expression of each of the following and calculate the result.\n"
    "(a) Add $12$ to $33$.\n"
    "(b) Subtract $16$ from $42$.\n"
    "(c) Multiply $5$ by $18$.",
    "(a) $33 + 12$, $45$\n"
    "(b) $42 - 16$, $26$\n"
    "(c) $5 \\times 18$, $90$",
    answer_page=77,
    analysis={
        "a": "$33 + 12 = 45$",
        "b": "$42 - 16 = 26$",
        "c": "$5 \\times 18 = 90$",
    },
)

cb.add(
    K, N, 2, 7, "Basic", "short_answer",
    "Write down the arithmetic expression of each of the following and calculate the result.\n"
    "(a) Subtract the product of $3$ and $7$ from $50$.\n"
    "(b) Divide $68$ by the difference of $25$ and $8$.",
    "(a) $50 - 3 \\times 7$, $29$\n"
    "(b) $68 \\div (25 - 8)$, $4$",
    answer_page=77,
    analysis={
        "a": "$50 - 3 \\times 7$\n$= 50 - 21$\n$= 29$",
        "b": "$68 \\div (25 - 8)$\n$= 68 \\div 17$\n$= 4$",
    },
)

cb.add(
    K, N, 3, 7, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $11 \\times 5 - 23$\n"
    "(b) $28 + 72 \\div 9$\n"
    "(c) $12 \\times 7 \\div 4 + 3$\n"
    "(d) $39 - 5 \\times 12 + 23$",
    "(a) $32$\n"
    "(b) $36$\n"
    "(c) $24$\n"
    "(d) $2$",
    answer_page=78,
    analysis={
        "a": "$11 \\times 5 - 23$\n$= 55 - 23$\n$= 32$",
        "b": "$28 + 72 \\div 9$\n$= 28 + 8$\n$= 36$",
        "c": "$12 \\times 7 \\div 4 + 3$\n$= 84 \\div 4 + 3$\n$= 21 + 3$\n$= 24$",
        "d": "$39 - 5 \\times 12 + 23$\n$= 39 - 60 + 23$\n$= 39 + 23 - 60$\n$= 62 - 60$\n$= 2$",
    },
)

cb.add(
    K, N, 4, 8, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $8 \\times (29 - 15)$\n"
    "(b) $(6 + 20 \\div 4) \\times 3$\n"
    "(c) $28 - (23 + 53) \\div 19$\n"
    "(d) $(175 - 55) \\div (12 \\times 2)$",
    "(a) $112$\n"
    "(b) $33$\n"
    "(c) $24$\n"
    "(d) $5$",
    answer_page=79,
    analysis={
        "a": "$8 \\times (29 - 15)$\n$= 8 \\times 14$\n$= 112$",
        "b": "$(6 + 20 \\div 4) \\times 3$\n$= (6 + 5) \\times 3$\n$= 11 \\times 3$\n$= 33$",
        "c": "$28 - (23 + 53) \\div 19$\n$= 28 - 76 \\div 19$\n$= 28 - 4$\n$= 24$",
        "d": "$(175 - 55) \\div (12 \\times 2)$\n$= 120 \\div 24$\n$= 5$",
    },
)

cb.add(
    K, N, 5, 8, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $125 - [2 + 5 \\times (3 + 15)]$\n"
    "(b) $[24 + 20 \\times (7 + 11)] \\div 32$\n"
    "(c) $650 \\div [(13 + 27) \\div 8] \\times (17 - 13)$\n"
    "(d) $6 \\times \\{5 + 2 \\times [6 \\times (4 + 7) - 1]\\}$",
    "(a) $33$\n"
    "(b) $12$\n"
    "(c) $520$\n"
    "(d) $810$",
    answer_page=79,
    analysis={
        "a": "$125 - [2 + 5 \\times (3 + 15)]$\n$= 125 - [2 + 5 \\times 18]$\n$= 125 - [2 + 90]$\n$= 125 - 92$\n$= 33$",
        "b": "$[24 + 20 \\times (7 + 11)] \\div 32$\n$= [24 + 20 \\times 18] \\div 32$\n$= [24 + 360] \\div 32$\n$= 384 \\div 32$\n$= 12$",
        "c": "$650 \\div [(13 + 27) \\div 8] \\times (17 - 13)$\n$= 650 \\div [40 \\div 8] \\times 4$\n$= 650 \\div 5 \\times 4$\n$= 130 \\times 4$\n$= 520$",
        "d": "$6 \\times \\{5 + 2 \\times [6 \\times (4 + 7) - 1]\\}$\n"
             "$= 6 \\times \\{5 + 2 \\times [6 \\times 11 - 1]\\}$\n"
             "$= 6 \\times \\{5 + 2 \\times [66 - 1]\\}$\n"
             "$= 6 \\times \\{5 + 2 \\times 65\\}$\n"
             "$= 6 \\times \\{5 + 130\\}$\n"
             "$= 6 \\times 135$\n"
             "$= 810$",
    },
)

cb.add(
    K, N, 6, 8, "Integrated Questions", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $36 - 20 \\div 75 \\times 45$\n"
    "(b) $11 \\times (5 - 13 + 24)$\n"
    "(c) $65 - [199 - (9 + 32) \\times 4] \\div 5$\n"
    "(d) $400 \\div \\{[455 - (21 + 34) \\times 6] \\div 5\\}$",
    "(a) $24$\n"
    "(b) $176$\n"
    "(c) $58$\n"
    "(d) $16$",
    answer_page=80,
    analysis={
        "a": "$36 - 20 \\div 75 \\times 45$\n$= 36 - 20 \\times 45 \\div 75$\n$= 36 - 900 \\div 75$\n$= 36 - 12$\n$= 24$",
        "b": "$11 \\times (5 - 13 + 24)$\n$= 11 \\times (5 + 24 - 13)$\n$= 11 \\times (29 - 13)$\n$= 11 \\times 16$\n$= 176$",
        "c": "$65 - [199 - (9 + 32) \\times 4] \\div 5$\n$= 65 - [199 - 41 \\times 4] \\div 5$\n$= 65 - [199 - 164] \\div 5$\n$= 65 - 35 \\div 5$\n$= 65 - 7$\n$= 58$",
        "d": "$400 \\div \\{[455 - (21 + 34) \\times 6] \\div 5\\}$\n"
             "$= 400 \\div \\{[455 - 55 \\times 6] \\div 5\\}$\n"
             "$= 400 \\div \\{[455 - 330] \\div 5\\}$\n"
             "$= 400 \\div \\{125 \\div 5\\}$\n"
             "$= 400 \\div 25$\n"
             "$= 16$",
    },
)

cb.add(
    K, N, 7, 8, "Integrated Questions", "short_answer",
    "Susan makes $20$ toys for sale. After selling $12$ toys, Susan makes more toys to double the number of remaining toys. When selling further $12$ toys, Susan makes more toys to double the number of remaining toys. Find the number of toys that can further be sold.",
    "$8$",
    answer_page=81,
    analysis="Number of toys that can further be sold\n"
             "$= \\{[(20 - 12) \\times 2] - 12\\} \\times 2$\n"
             "$= \\{[8 \\times 2] - 12\\} \\times 2$\n"
             "$= \\{16 - 12\\} \\times 2$\n"
             "$= 4 \\times 2$\n"
             "$= 8$",
)

# ==================== 01.05 1.5 Fractions (Q1 - Q10) ====================
N = "01.05 1.5 Fractions"
K = "s1_5"

cb.add(
    K, N, 1, 9, "Basic", "short_answer",
    "Convert the following improper fractions into mixed numbers.\n"
    "(a) $\\frac{13}{6}$\n"
    "(b) $\\frac{40}{7}$",
    "(a) $2\\frac{1}{6}$\n"
    "(b) $5\\frac{5}{7}$",
    answer_page=81,
    analysis={
        "a": "By long division: $13 \\div 6 = 2$ with remainder $1$ (since $6 \\times 2 = 12$ and $13 - 12 = 1$).\n"
             "$\\therefore \\frac{13}{6} = 2\\frac{1}{6}$",
        "b": "By long division: $40 \\div 7 = 5$ with remainder $5$ (since $7 \\times 5 = 35$ and $40 - 35 = 5$).\n"
             "$\\therefore \\frac{40}{7} = 5\\frac{5}{7}$",
    },
)

cb.add(
    K, N, 2, 9, "Basic", "short_answer",
    "Convert the following mixed numbers into improper fractions.\n"
    "(a) $3\\frac{1}{8}$\n"
    "(b) $4\\frac{8}{9}$",
    "(a) $\\frac{25}{8}$\n"
    "(b) $\\frac{44}{9}$",
    answer_page=82,
    analysis={
        "a": "$3\\frac{1}{8} = \\frac{3 \\times 8 + 1}{8} = \\frac{25}{8}$",
        "b": "$4\\frac{8}{9} = \\frac{4 \\times 9 + 8}{9} = \\frac{44}{9}$",
    },
)

cb.add(
    K, N, 3, 9, "Basic", "short_answer",
    "Arrange the fractions $\\frac{4}{5}$, $\\frac{7}{10}$ and $\\frac{18}{25}$ in ascending order using the symbol ‘$<$’.",
    "$\\frac{7}{10} < \\frac{18}{25} < \\frac{4}{5}$",
    answer_page=82,
    analysis="$\\frac{4}{5} = \\frac{4 \\times 10}{5 \\times 10} = \\frac{40}{50}$\n"
             "$\\frac{7}{10} = \\frac{7 \\times 5}{10 \\times 5} = \\frac{35}{50}$\n"
             "$\\frac{18}{25} = \\frac{18 \\times 2}{25 \\times 2} = \\frac{36}{50}$\n"
             "$\\because \\frac{35}{50} < \\frac{36}{50} < \\frac{40}{50}$\n"
             "$\\therefore \\frac{7}{10} < \\frac{18}{25} < \\frac{4}{5}$",
)

cb.add(
    K, N, 4, 9, "Basic", "short_answer",
    "Arrange the fractions $\\frac{7}{9}$, $\\frac{13}{15}$, $\\frac{5}{6}$ and $\\frac{3}{4}$ in descending order using the symbol ‘$>$’.",
    "$\\frac{13}{15} > \\frac{5}{6} > \\frac{7}{9} > \\frac{3}{4}$",
    answer_page=83,
    analysis="$\\frac{7}{9} = \\frac{7 \\times 20}{9 \\times 20} = \\frac{140}{180}$\n"
             "$\\frac{13}{15} = \\frac{13 \\times 12}{15 \\times 12} = \\frac{156}{180}$\n"
             "$\\frac{5}{6} = \\frac{5 \\times 30}{6 \\times 30} = \\frac{150}{180}$\n"
             "$\\frac{3}{4} = \\frac{3 \\times 45}{4 \\times 45} = \\frac{135}{180}$\n"
             "$\\because \\frac{156}{180} > \\frac{150}{180} > \\frac{140}{180} > \\frac{135}{180}$\n"
             "$\\therefore \\frac{13}{15} > \\frac{5}{6} > \\frac{7}{9} > \\frac{3}{4}$",
)

cb.add(
    K, N, 5, 9, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $\\frac{3}{8} + \\frac{5}{12}$\n"
    "(b) $\\frac{3}{4} - \\frac{2}{9}$",
    "(a) $\\frac{19}{24}$\n"
    "(b) $\\frac{19}{36}$",
    answer_page=83,
    analysis={
        "a": "$\\frac{3}{8} + \\frac{5}{12}$\n$= \\frac{9}{24} + \\frac{10}{24}$\n$= \\frac{9 + 10}{24}$\n$= \\frac{19}{24}$",
        "b": "$\\frac{3}{4} - \\frac{2}{9}$\n$= \\frac{27}{36} - \\frac{8}{36}$\n$= \\frac{27 - 8}{36}$\n$= \\frac{19}{36}$",
    },
)

cb.add(
    K, N, 6, 10, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $1\\frac{11}{18} + 3\\frac{2}{3} - 2\\frac{4}{9}$\n"
    "(b) $3\\frac{2}{9} - \\left(\\frac{3}{7} + \\frac{5}{21}\\right)$",
    "(a) $2\\frac{5}{6}$\n"
    "(b) $2\\frac{5}{9}$",
    answer_page=84,
    analysis={
        "a": "$1\\frac{11}{18} + 3\\frac{2}{3} - 2\\frac{4}{9}$\n"
             "$= 1\\frac{11}{18} + 3\\frac{12}{18} - 2\\frac{8}{18}$\n"
             "$= 1 + 3 - 2 + \\frac{11 + 12 - 8}{18}$\n"
             "$= 2\\frac{15}{18}$\n"
             "$= 2\\frac{5}{6}$",
        "b": "$3\\frac{2}{9} - \\left(\\frac{3}{7} + \\frac{5}{21}\\right)$\n"
             "$= 3\\frac{14}{63} - \\left(\\frac{27}{63} + \\frac{15}{63}\\right)$\n"
             "$= 2\\frac{77}{63} - \\frac{42}{63}$\n"
             "$= 2 + \\frac{77 - 42}{63}$\n"
             "$= 2\\frac{35}{63}$\n"
             "$= 2\\frac{5}{9}$",
    },
)

cb.add(
    K, N, 7, 10, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $1\\frac{2}{5} \\times \\frac{9}{14}$\n"
    "(b) $2\\frac{7}{10} \\div 4\\frac{1}{2}$",
    "(a) $\\frac{9}{10}$\n"
    "(b) $\\frac{3}{5}$",
    answer_page=85,
    analysis={
        "a": "$1\\frac{2}{5} \\times \\frac{9}{14}$\n$= \\frac{7}{5} \\times \\frac{9}{14}$\n$= \\frac{1}{5} \\times \\frac{9}{2}$\n$= \\frac{9}{10}$",
        "b": "$2\\frac{7}{10} \\div 4\\frac{1}{2}$\n$= \\frac{27}{10} \\div \\frac{9}{2}$\n$= \\frac{27}{10} \\times \\frac{2}{9}$\n$= \\frac{3}{5} \\times \\frac{1}{1}$\n$= \\frac{3}{5}$",
    },
)

cb.add(
    K, N, 8, 10, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $3\\frac{1}{12} - 1\\frac{7}{9} \\div 1\\frac{1}{3}$\n"
    "(b) $3\\frac{3}{5} \\times 2\\frac{1}{12} + 1\\frac{5}{6}$",
    "(a) $1\\frac{3}{4}$\n"
    "(b) $9\\frac{1}{3}$",
    answer_page=85,
    analysis={
        "a": "$3\\frac{1}{12} - 1\\frac{7}{9} \\div 1\\frac{1}{3}$\n"
             "$= \\frac{37}{12} - \\frac{16}{9} \\div \\frac{4}{3}$\n"
             "$= \\frac{37}{12} - \\frac{16}{9} \\times \\frac{3}{4}$\n"
             "$= \\frac{37}{12} - \\frac{4}{3}$\n"
             "$= \\frac{37}{12} - \\frac{16}{12}$\n"
             "$= \\frac{21}{12}$\n"
             "$= 1\\frac{3}{4}$",
        "b": "$3\\frac{3}{5} \\times 2\\frac{1}{12} + 1\\frac{5}{6}$\n"
             "$= \\frac{18}{5} \\times \\frac{25}{12} + \\frac{11}{6}$\n"
             "$= \\frac{15}{2} + \\frac{11}{6}$\n"
             "$= \\frac{45}{6} + \\frac{11}{6}$\n"
             "$= \\frac{56}{6}$\n"
             "$= 9\\frac{1}{3}$",
    },
)

cb.add(
    K, N, 9, 10, "Integrated Questions", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $\\left(2\\frac{8}{11} - 1\\frac{1}{2}\\right) \\times 4\\frac{8}{9}$\n"
    "(b) $3\\frac{1}{7} \\div \\left[\\left(7\\frac{2}{3} + 2\\frac{3}{5}\\right) \\times 1\\frac{4}{21}\\right]$",
    "(a) $6$\n"
    "(b) $\\frac{9}{35}$",
    answer_page=86,
    analysis={
        "a": "$\\left(2\\frac{8}{11} - 1\\frac{1}{2}\\right) \\times 4\\frac{8}{9}$\n"
             "$= \\left(\\frac{30}{11} - \\frac{3}{2}\\right) \\times \\frac{44}{9}$\n"
             "$= \\left(\\frac{60}{22} - \\frac{33}{22}\\right) \\times \\frac{44}{9}$\n"
             "$= \\frac{27}{22} \\times \\frac{44}{9}$\n"
             "$= 6$",
        "b": "$3\\frac{1}{7} \\div \\left[\\left(7\\frac{2}{3} + 2\\frac{3}{5}\\right) \\times 1\\frac{4}{21}\\right]$\n"
             "$= \\frac{22}{7} \\div \\left[\\left(\\frac{23}{3} + \\frac{13}{5}\\right) \\times \\frac{25}{21}\\right]$\n"
             "$= \\frac{22}{7} \\div \\left[\\left(\\frac{115}{15} + \\frac{39}{15}\\right) \\times \\frac{25}{21}\\right]$\n"
             "$= \\frac{22}{7} \\div \\left[\\frac{154}{15} \\times \\frac{25}{21}\\right]$\n"
             "$= \\frac{22}{7} \\div \\frac{110}{9}$\n"
             "$= \\frac{22}{7} \\times \\frac{9}{110}$\n"
             "$= \\frac{9}{35}$",
    },
)

cb.add(
    K, N, 10, 10, "Integrated Questions", "short_answer",
    "There is $5\\text{ L}$ of water in a tank. Leon pours $1\\frac{1}{4}\\text{ L}$ of water into the tank without overflow. After that, Leon uses $\\frac{3}{5}$ of water in the tank. Find the volume of water remaining in the tank.",
    "$2\\frac{1}{2}\\text{ L}$",
    answer_page=87,
    analysis="Volume of water remaining in the tank\n"
             "$= \\left(5 + 1\\frac{1}{4}\\right) \\times \\left(1 - \\frac{3}{5}\\right)\\text{ L}$\n"
             "$= \\left(\\frac{20}{4} + \\frac{5}{4}\\right) \\times \\left(\\frac{5}{5} - \\frac{3}{5}\\right)\\text{ L}$\n"
             "$= \\frac{25}{4} \\times \\frac{2}{5}\\text{ L}$\n"
             "$= 2\\frac{1}{2}\\text{ L}$",
)

# ==================== 01.06 1.6 Decimals (Q1 - Q9) ====================
N = "01.06 1.6 Decimals"
K = "s1_6"

cb.add(
    K, N, 1, 11, "Basic", "short_answer",
    "Convert the following decimals into fractions.\n"
    "(a) $0.85$\n"
    "(b) $1.64$",
    "(a) $\\frac{17}{20}$\n"
    "(b) $1\\frac{16}{25}$",
    answer_page=87,
    analysis={
        "a": "$0.85 = \\frac{85}{100} = \\frac{17}{20}$",
        "b": "$1.64 = 1\\frac{64}{100} = 1\\frac{16}{25}$",
    },
)

cb.add(
    K, N, 2, 11, "Basic", "short_answer",
    "Convert the following fractions into decimals.\n"
    "(a) $\\frac{4}{5}$\n"
    "(b) $\\frac{13}{8}$",
    "(a) $0.8$\n"
    "(b) $1.625$",
    answer_page=88,
    analysis={
        "a": "$\\frac{4}{5} = 0.8$",
        "b": "$\\frac{13}{8} = 1.625$",
    },
)

cb.add(
    K, N, 3, 11, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $17.3 + 13.2$\n"
    "(b) $3.1 - (9.45 - 7.96)$",
    "(a) $30.5$\n"
    "(b) $1.61$",
    answer_page=88,
    analysis={
        "a": "$17.3 + 13.2 = 30.5$",
        "b": "$3.1 - (9.45 - 7.96)$\n$= 3.1 - 1.49$\n$= 1.61$",
    },
)

cb.add(
    K, N, 4, 11, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $5.8 \\times 2.65$\n"
    "(b) $17.55 \\div 4.5$",
    "(a) $15.37$\n"
    "(b) $3.9$",
    answer_page=89,
    analysis={
        "a": "$5.8 \\times 2.65 = 15.37$",
        "b": "$17.55 \\div 4.5$\n$= (17.55 \\times 10) \\div (4.5 \\times 10)$\n$= 175.5 \\div 45$\n$= 3.9$",
    },
)

cb.add(
    K, N, 5, 12, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $3.68 - 11.2 \\div 3.5$\n"
    "(b) $(1.07 + 7.29) \\times 0.075$",
    "(a) $0.48$\n"
    "(b) $0.627$",
    answer_page=89,
    analysis={
        "a": "$3.68 - 11.2 \\div 3.5$\n$= 3.68 - 112 \\div 35$\n$= 3.68 - 3.2$\n$= 0.48$",
        "b": "$(1.07 + 7.29) \\times 0.075$\n$= 8.36 \\times 0.075$\n$= 0.627$",
    },
)

cb.add(
    K, N, 6, 12, "Basic", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $10.08 - 8 \\times 2.85 + 14.24$\n"
    "(b) $2.6 \\div 3.25 \\times 7 - 2.93$",
    "(a) $1.52$\n"
    "(b) $2.67$",
    answer_page=89,
    analysis={
        "a": "$10.08 - 8 \\times 2.85 + 14.24$\n$= 10.08 - 22.8 + 14.24$\n$= 10.08 + 14.24 - 22.8$\n$= 24.32 - 22.8$\n$= 1.52$",
        "b": "$2.6 \\div 3.25 \\times 7 - 2.93$\n$= 260 \\div 325 \\times 7 - 2.93$\n$= 0.8 \\times 7 - 2.93$\n$= 5.6 - 2.93$\n$= 2.67$",
    },
)

cb.add(
    K, N, 7, 12, "Integrated Questions", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $24.8 \\times 4\\frac{3}{8} - 12.7$\n"
    "(b) $\\left(3\\frac{2}{7} \\div 9.2 + \\frac{1}{2}\\right) \\times \\frac{5}{6}$",
    "(a) $95.8$\n"
    "(b) $\\frac{5}{7}$",
    answer_page=90,
    analysis={
        "a": "$24.8 \\times 4\\frac{3}{8} - 12.7$\n"
             "$= \\frac{248}{10} \\times \\frac{35}{8} - 12.7$\n"
             "$= \\frac{217}{2} - 12.7$\n"
             "$= 108.5 - 12.7$\n"
             "$= 95.8$",
        "b": "$\\left(3\\frac{2}{7} \\div 9.2 + \\frac{1}{2}\\right) \\times \\frac{5}{6}$\n"
             "$= \\left(\\frac{23}{7} \\div \\frac{92}{10} + \\frac{1}{2}\\right) \\times \\frac{5}{6}$\n"
             "$= \\left(\\frac{23}{7} \\times \\frac{10}{92} + \\frac{1}{2}\\right) \\times \\frac{5}{6}$\n"
             "$= \\left(\\frac{5}{14} + \\frac{7}{14}\\right) \\times \\frac{5}{6}$\n"
             "$= \\frac{12}{14} \\times \\frac{5}{6}$\n"
             "$= \\frac{5}{7}$",
    },
)

cb.add(
    K, N, 8, 12, "Integrated Questions", "short_answer",
    "Calculate the following expressions.\n"
    "(a) $1.65 \\times \\left(3 - 5\\frac{2}{11} \\div 3.8\\right)$\n"
    "(b) $\\left[3\\frac{3}{5} + 1.8 \\times \\left(3.75 - 1\\frac{1}{6}\\right)\\right] \\div 7\\frac{1}{3}$",
    "(a) $2.7$\n"
    "(b) $1\\frac{1}{8}$",
    answer_page=91,
    analysis={
        "a": "$1.65 \\times \\left(3 - 5\\frac{2}{11} \\div 3.8\\right)$\n"
             "$= 1.65 \\times \\left(3 - \\frac{57}{11} \\div \\frac{38}{10}\\right)$\n"
             "$= 1.65 \\times \\left(3 - \\frac{57}{11} \\times \\frac{10}{38}\\right)$\n"
             "$= 1.65 \\times \\left(\\frac{33}{11} - \\frac{15}{11}\\right)$\n"
             "$= \\frac{165}{100} \\times \\frac{18}{11}$\n"
             "$= \\frac{27}{10}$\n"
             "$= 2.7$",
        "b": "$\\left[3\\frac{3}{5} + 1.8 \\times \\left(3.75 - 1\\frac{1}{6}\\right)\\right] \\div 7\\frac{1}{3}$\n"
             "$= \\left[\\frac{18}{5} + 1.8 \\times \\left(\\frac{375}{100} - \\frac{7}{6}\\right)\\right] \\div \\frac{22}{3}$\n"
             "$= \\left[\\frac{18}{5} + 1.8 \\times \\left(\\frac{45}{12} - \\frac{14}{12}\\right)\\right] \\div \\frac{22}{3}$\n"
             "$= \\left[\\frac{18}{5} + \\frac{18}{10} \\times \\frac{31}{12}\\right] \\div \\frac{22}{3}$\n"
             "$= \\left[\\frac{72}{20} + \\frac{93}{20}\\right] \\div \\frac{22}{3}$\n"
             "$= \\frac{165}{20} \\times \\frac{3}{22}$\n"
             "$= \\frac{9}{8}$\n"
             "$= 1\\frac{1}{8}$",
    },
)

cb.add(
    K, N, 9, 12, "Integrated Questions", "short_answer",
    "Karen cuts a square of side length $7.6\\text{ cm}$ from a piece of rectangular paper of length $15.6\\text{ cm}$ and width $8.8\\text{ cm}$. Find the remaining area of the piece of paper.",
    "$79.52\\text{ cm}^2$",
    answer_page=91,
    analysis="Remaining area of the piece of paper\n"
             "$= (15.6 \\times 8.8 - 7.6 \\times 7.6)\\text{ cm}^2$\n"
             "$= (137.28 - 57.76)\\text{ cm}^2$\n"
             "$= 79.52\\text{ cm}^2$",
)

cb.save("教图 创新数学 1A 作业簿 · Chapter 1", update_manifest=False)
