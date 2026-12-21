import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "2A", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "2A", "ch6", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "2A", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Review Quiz (p254-p255)
    ("fig_rq1a.png", 254, [735, 240, 920, 303]),
    ("fig_rq2.png", 254, [735, 700, 920, 775]),
    ("fig_rq3.png", 255, [710, 340, 885, 470]),
    ("fig_rq4.png", 255, [710, 785, 885, 892]),
    # Exercise 6.0 (p256)
    ("fig_ex60_1.png", 256, [135, 190, 295, 288]),
    ("fig_ex60_2.png", 256, [415, 190, 590, 288]),
    ("fig_ex60_3.png", 256, [690, 190, 875, 288]),
    ("fig_ex60_4.png", 256, [740, 300, 950, 385]),
    ("fig_ex60_5.png", 256, [790, 428, 950, 518]),
    ("fig_ex60_6.png", 256, [790, 535, 950, 638]),
    ("fig_ex60_7.png", 256, [750, 650, 950, 760]),
    ("fig_ex60_8.png", 256, [755, 775, 955, 865]),
    # Concept Check 1 (p259)
    ("fig_cc1_1.png", 259, [120, 155, 452, 200]),
    ("fig_cc1_2.png", 259, [528, 150, 835, 200]),
    ("fig_cc1_3.png", 259, [120, 218, 412, 302]),
    ("fig_cc1_4.png", 259, [528, 220, 825, 275]),
    ("fig_cc1_5.png", 259, [120, 322, 455, 368]),
    ("fig_cc1_6.png", 259, [528, 322, 820, 412]),
    # Classwork 6.1 - 6.3 (p260-p261)
    ("fig_cw6_1.png", 260, [745, 155, 912, 345]),
    ("fig_cw6_2.png", 260, [750, 565, 915, 785]),
    ("fig_cw6_3.png", 261, [695, 165, 905, 278]),
    # Consolidation 1 (p262)
    ("fig_con1_1.png", 262, [250, 158, 540, 282]),
    ("fig_con1_2.png", 262, [255, 340, 540, 428]),
    ("fig_con1_3.png", 262, [205, 465, 595, 552]),
    ("fig_con1_4.png", 262, [265, 588, 535, 668]),
    ("fig_con1_5.png", 262, [295, 692, 500, 776]),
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
    "06 Congruent Triangles",
    "ch6",
    book_prefix="2A",
    book_name="教图 创新数学【教材 英文版】 2A",
    source_pdf=PDF_PATH,
)

# ==================== 06.01 Review Quiz (1 - 4) ====================
N = "06.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 254, "Review Quiz 1", "short_answer",
       "Find the unknowns in the following figures.\n(a) $AOB$ is a straight line.\n(b) Angles around point $O$ are $65^\\circ$, $123^\\circ$, $y$, $94^\\circ$, $y$.",
       "(a) $36^\\circ$  (b) $39^\\circ$",
       figure="fig_rq1a.png")
cb.add(K, N, 2, 254, "Review Quiz 2", "short_answer",
       "In the figure, $ABCD$ is a straight line. Is $EB$ parallel to $FC$? Explain your answer.",
       "Yes",
       figure="fig_rq2.png")
cb.add(K, N, 3, 255, "Review Quiz 3", "short_answer",
       "In the figure, $AB // CD$. $EH$ cuts $AB$ and $CD$ at $F$ and $G$ respectively. Find $a$ and $b$.",
       "$a = 130^\\circ, b = 50^\\circ$",
       figure="fig_rq3.png")
cb.add(K, N, 4, 255, "Review Quiz 4", "short_answer",
       "In the figure, $QRS$ is a straight line. Find $y$.",
       "$62^\\circ$",
       figure="fig_rq4.png")

# ==================== 06.02 Exercise 6.0 (1 - 8) ====================
N = "06.02 Exercise 6.0"
K = "ex6_0"
cb.add(K, N, 1, 256, "Ex 6.0 Q1", "short_answer",
       "Find the unknown $a$ in the figure. $AOB$ and $COD$ are straight lines.",
       "$51^\\circ$", figure="fig_ex60_1.png")
cb.add(K, N, 2, 256, "Ex 6.0 Q2", "short_answer",
       "Find the unknowns $b$ and $c$ in the figure. $AOB$ is a straight line.",
       "$b = 53^\\circ, c = 71^\\circ$", figure="fig_ex60_2.png")
cb.add(K, N, 3, 256, "Ex 6.0 Q3", "short_answer",
       "Find the unknown $d$ in the figure. $ACD$ is a straight line.",
       "$33^\\circ$", figure="fig_ex60_3.png")
cb.add(K, N, 4, 256, "Ex 6.0 Q4", "short_answer",
       "In the figure, $PT$ cuts $AB$, $CD$ and $EF$ at $Q$, $R$ and $S$ respectively.\n(a) Is $AB$ parallel to $CD$? Explain your answer.\n(b) Is $CD$ parallel to $EF$? Explain your answer.",
       "(a) Yes  (b) Yes", figure="fig_ex60_4.png")
cb.add(K, N, 5, 256, "Ex 6.0 Q5", "short_answer",
       "In the figure, $AB$ and $CE$ intersect at $D$. Find $x$ and $y$.",
       "$x = 30^\\circ, y = 32^\\circ$", figure="fig_ex60_5.png")
cb.add(K, N, 6, 256, "Ex 6.0 Q6", "short_answer",
       "In the figure, $AB // CD$, $CB // DE$ and $BD$ bisects $\\angle CDE$. Find $\\angle CBD$.",
       "$64^\\circ$", figure="fig_ex60_6.png")
cb.add(K, N, 7, 256, "Ex 6.0 Q7", "short_answer",
       "In the figure, $AEB$ is a straight line.\n(a) Find $\\angle FEG$.\n(b) If $\\angle CBD = \\angle FEG$, find $\\angle ABD$.",
       "(a) $98^\\circ$  (b) $109^\\circ$", figure="fig_ex60_7.png")
cb.add(K, N, 8, 256, "Ex 6.0 Q8", "short_answer",
       "In the figure, $ABCDE$ is a straight line. $BF$ and $CH$ intersect at $G$. $\\angle AHC = 55^\\circ$, $\\angle BCG = 85^\\circ$, $\\angle BFD = 45^\\circ$ and $\\angle EDF = 85^\\circ$.\n(a) Find $\\angle DBF$ and $\\angle CGF$.\n(b) Is $CH$ parallel to $DF$? Explain your answer.\n(c) Is $AH$ parallel to $BF$? Explain your answer.",
       "(a) $\\angle DBF = 40^\\circ, \\angle CGF = 125^\\circ$  (b) No  (c) Yes", figure="fig_ex60_8.png")

# ==================== 06.03 Classwork (6.1 - 6.17) ====================
N = "06.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 260, "Classwork 6.1", "short_answer",
       "In the figure, $\\triangle ABC \\cong \\triangle PQR$. Find $x$ and $y$.",
       "$x = 18, y = 75^\\circ$", figure="fig_cw6_1.png")
cb.add(K, N, 2, 260, "Classwork 6.2", "short_answer",
       "In the figure, $\\triangle ABC \\cong \\triangle XZY$. Find $a$, $b$ and $c$.",
       "$a = 15, b = 51^\\circ, c = 43^\\circ$", figure="fig_cw6_2.png")
cb.add(K, N, 3, 261, "Classwork 6.3", "short_answer",
       "In the figure, $S$ is a point lying on $PR$ such that $QS \\perp PR$. It is given that $\\triangle PQS \\cong \\triangle RQS$ and $\\angle PQR = 84^\\circ$.\n(a) Find $\\angle QPR$.\n(b) Find $RS$.",
       "(a) $48^\\circ$  (b) $18$", figure="fig_cw6_3.png")
cb.add(K, N, 4, 268, "Classwork 6.4", "short_answer",
       "In the figure, prove that $\\triangle LMN \\cong \\triangle XYZ$.",
       "Proof: $LM = XY = 9$, $MN = YZ = 7$, $NL = ZX = 5$ (given), $\\therefore \\triangle LMN \\cong \\triangle XYZ$ ($SSS$).")
cb.add(K, N, 5, 268, "Classwork 6.5", "short_answer",
       "In the figure, prove that $\\triangle ABC \\cong \\triangle DCB$.",
       "Proof: $AB = DC = 6$, $AC = DB = 10$ (given), $BC = CB$ (common side), $\\therefore \\triangle ABC \\cong \\triangle DCB$ ($SSS$).")
cb.add(K, N, 6, 270, "Classwork 6.6", "short_answer",
       "In the figure, prove that $\\triangle EFG \\cong \\triangle TSR$.",
       "Proof: $EG = TR = 6$, $\\angle EGF = \\angle TRS = 36^\\circ$, $GF = RS = 7$ (given), $\\therefore \\triangle EFG \\cong \\triangle TSR$ ($SAS$).")
cb.add(K, N, 7, 271, "Classwork 6.7", "short_answer",
       "In the figure, $CD = EF$. Prove that $\\triangle CDF \\cong \\triangle EFD$.",
       "Proof: $CD = EF$ (given), $\\angle CDF = \\angle EFD = 138^\\circ$ (given), $DF = FD$ (common side), $\\therefore \\triangle CDF \\cong \\triangle EFD$ ($SAS$).")
cb.add(K, N, 8, 274, "Classwork 6.8", "short_answer",
       "(a) In the figure, prove that $\\triangle EFG \\cong \\triangle STR$.\n(b) In the figure, prove that $\\triangle LMN \\cong \\triangle QRP$.",
       "(a) Proof by $AAS$ ($\\angle EFG = \\angle STR = 35^\\circ$, $\\angle EGF = \\angle SRT = 24^\\circ$, $EG = SR = 17$).  (b) Proof by $ASA$ ($\\angle MLN = \\angle RQP$, $LN = QP$, $\\angle MNL = \\angle RPQ$).")
cb.add(K, N, 9, 275, "Classwork 6.9", "short_answer",
       "In the figure, $PTQ$, $PUS$, $QSR$ and $RUT$ are straight lines. $QS = QT$ and $\\angle PSQ = \\angle RTQ$. Prove that $\\triangle PQS \\cong \\triangle RQT$.",
       "Proof: $\\angle PSQ = \\angle RTQ$ (given), $QS = QT$ (given), $\\angle PQS = \\angle RQT$ (common $\\angle$), $\\therefore \\triangle PQS \\cong \\triangle RQT$ ($ASA$).")
cb.add(K, N, 10, 277, "Classwork 6.10", "short_answer",
       "In the figure, prove that $\\triangle EFG \\cong \\triangle MNL$.",
       "Proof: $\\angle FEG = \\angle NML = 90^\\circ$, $FG = NL = 19$, $EF = MN = 8$ (given), $\\therefore \\triangle EFG \\cong \\triangle MNL$ ($RHS$).")
cb.add(K, N, 11, 277, "Classwork 6.11", "short_answer",
       "In the figure, $R$ is the mid-point of $QS$. $QP // ST$, $PR = TR$ and $\\angle PQR = 90^\\circ$. Prove that $\\triangle PQR \\cong \\triangle TSR$.",
       "Proof: $\\angle TSR = \\angle PQR = 90^\\circ$ ($int. \\angle s, QP // ST$ or $alt. \\angle s$), $PR = TR$ (given), $QR = SR$ (given), $\\therefore \\triangle PQR \\cong \\triangle TSR$ ($RHS$).")
cb.add(K, N, 12, 283, "Classwork 6.12", "short_answer",
       "In the figure, $\\angle PQR = \\angle PSR$ and $\\angle PRQ = \\angle PRS$.\n(a) Prove that $\\triangle PQR \\cong \\triangle PSR$.\n(b) Prove that $PQ = PS$.",
       "(a) Proof by $AAS$ ($\\angle PQR = \\angle PSR$, $\\angle PRQ = \\angle PRS$, $PR = PR$).  (b) $PQ = PS$ ($corr. sides, \\cong \\triangle s$).")
cb.add(K, N, 13, 284, "Classwork 6.13", "short_answer",
       "In the figure, $ABDE$ is a straight line. $BC // EF$, $BC = EF$ and $AD = BE$.\n(a) Prove that $\\triangle ABC \\cong \\triangle DEF$.\n(b) Prove that $AC // DF$.",
       "(a) Proof by $SAS$ ($AB = DE$, $\\angle ABC = \\angle DEF$, $BC = EF$).  (b) $\\angle BAC = \\angle EDF$ ($corr. \\angle s, \\cong \\triangle s$), $\\therefore AC // DF$ ($corr. \\angle s equal$).")
cb.add(K, N, 14, 284, "Classwork 6.14", "short_answer",
       "In the figure, $PQT$, $POS$, $QOR$ and $RST$ are straight lines. $OP = OR$ and $OQ = OS$.\n(a) Prove that $\\angle OPQ = \\angle ORS$.\n(b) Prove that $\\triangle PST \\cong \\triangle RQT$.",
       "(a) $\\triangle OPQ \\cong \\triangle ORS$ ($SAS$), $\\therefore \\angle OPQ = \\angle ORS$ ($corr. \\angle s, \\cong \\triangle s$).  (b) Proof by $AAS$ ($\\angle SPT = \\angle SRT$, $\\angle PTS = \\angle RTQ$, $PS = RQ$).")
cb.add(K, N, 15, 289, "Classwork 6.15", "short_answer",
       "In the figure, $ABCDE \\cong MNOPQ$. Find $a$, $b$ and $c$.",
       "$a = 40^\\circ, b = 56^\\circ, c = 7$")
cb.add(K, N, 16, 290, "Classwork 6.16", "short_answer",
       "In the figure, $AB // FG$. $AEF$ and $BED$ are straight lines. If $ABDC \\cong BAFG$, find $\\angle AEB$.",
       "$64^\\circ$")
cb.add(K, N, 17, 292, "Classwork 6.17", "short_answer",
       "In the figure, $ABCD$ and $WXYZ$ are two quadrilaterals. Someone claims that $ABCD$ and $WXYZ$ are congruent quadrilaterals. Do you agree? Explain your answer.",
       "No")

# ==================== 06.04 Concept Check (1 - 20) ====================
N = "06.04 Concept Check"
K = "concept_check"
cb.add(K, N, 1, 259, "Concept Check 1 Q1", "short_answer",
       "Write down the triangle which is congruent to $\\triangle ABC$ with correct order of corresponding vertices by observation.",
       "$\\triangle DFE$", figure="fig_cc1_1.png")
cb.add(K, N, 2, 259, "Concept Check 1 Q2", "short_answer",
       "Write down the triangle which is congruent to $\\triangle ABC$ with correct order of corresponding vertices by observation.",
       "$\\triangle QPR$", figure="fig_cc1_2.png")
cb.add(K, N, 3, 259, "Concept Check 1 Q3", "short_answer",
       "Write down the triangle which is congruent to $\\triangle ABC$ with correct order of corresponding vertices by observation.",
       "$\\triangle YZX$", figure="fig_cc1_3.png")
cb.add(K, N, 4, 259, "Concept Check 1 Q4", "short_answer",
       "Write down the triangle which is congruent to $\\triangle ABC$ with correct order of corresponding vertices by observation.",
       "$\\triangle LKJ$", figure="fig_cc1_4.png")
cb.add(K, N, 5, 259, "Concept Check 1 Q5", "short_answer",
       "Write down the triangle which is congruent to $\\triangle ABC$ with correct order of corresponding vertices by observation.",
       "$\\triangle NMO$", figure="fig_cc1_5.png")
cb.add(K, N, 6, 259, "Concept Check 1 Q6", "short_answer",
       "Write down the triangle which is congruent to $\\triangle ABC$ with correct order of corresponding vertices by observation.",
       "$\\triangle RST$", figure="fig_cc1_6.png")
cb.add(K, N, 7, 259, "Concept Check 1 Q7", "short_answer",
       "It is given that $\\triangle ABC \\cong \\triangle PQR$.\n(a) Write down the corresponding side of $PR$.\n(b) Write down the corresponding angle of $\\angle CAB$.",
       "(a) $AC$  (b) $\\angle RPQ$")
cb.add(K, N, 8, 259, "Concept Check 1 Q8", "short_answer",
       "It is given that $\\triangle XYZ \\cong \\triangle MON$.\n(a) Write down the corresponding side of $ZY$.\n(b) Write down the corresponding angle of $\\angle OMN$.",
       "(a) $NO$  (b) $\\angle YXZ$")
cb.add(K, N, 9, 268, "Concept Check 2 Q1", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle ABC \\cong \\triangle DEF$ ($SSS$)")
cb.add(K, N, 10, 268, "Concept Check 2 Q2", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle DEF \\cong \\triangle YZX$ ($SSS$)")
cb.add(K, N, 11, 270, "Concept Check 3 Q1", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle ABC \\cong \\triangle XYZ$ ($SAS$)")
cb.add(K, N, 12, 270, "Concept Check 3 Q2", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle ABC \\cong \\triangle ZYX$ ($SAS$)")
cb.add(K, N, 13, 274, "Concept Check 4 Q1", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle PQR \\cong \\triangle XYZ$ ($ASA$)")
cb.add(K, N, 14, 274, "Concept Check 4 Q2", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle ABC \\cong \\triangle YXZ$ ($ASA$)")
cb.add(K, N, 15, 274, "Concept Check 4 Q3", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle ABC \\cong \\triangle ZXY$ ($AAS$)")
cb.add(K, N, 16, 274, "Concept Check 4 Q4", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle ABC \\cong \\triangle QRP$ ($AAS$)")
cb.add(K, N, 17, 276, "Concept Check 5 Q1", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle ABC \\cong \\triangle ZYX$ ($RHS$)")
cb.add(K, N, 18, 276, "Concept Check 5 Q2", "short_answer",
       "Name a pair of congruent triangles and give the reason.",
       "$\\triangle PQR \\cong \\triangle ZYX$ ($RHS$)")
cb.add(K, N, 19, 289, "Concept Check 6 Q1", "short_answer",
       "In the figure, $OPQRST \\cong UVWXYZ$.\n(a) Write down the corresponding angles of: (i) $\\angle S$  (ii) $\\angle U$  (iii) $\\angle PQR$.\n(b) Write down the corresponding sides of: (i) $OP$  (ii) $SR$  (iii) $UZ$.",
       "(a) (i) $\\angle Y$  (ii) $\\angle O$  (iii) $\\angle VWX$  (b) (i) $UV$  (ii) $YX$  (iii) $OT$")
cb.add(K, N, 20, 289, "Concept Check 6 Q2", "short_answer",
       "It is given that the two quadrilaterals $ABCD$ and $PQRS$ in the figure are congruent.\n(a) Complete: $\\angle A = \\angle \\_$, $\\angle B = \\angle \\_$, $\\angle C = \\angle \\_$, $\\angle D = \\angle \\_$.\n(b) Complete: $ABCD \\cong \\_$.",
       "(a) $\\angle A = \\angle R, \\angle B = \\angle Q, \\angle C = \\angle P, \\angle D = \\angle S$  (b) $ABCD \\cong RQPS$")

# ==================== 06.05 Discussion Corner (1 - 4) ====================
N = "06.05 Discussion Corner"
K = "discussion_corner"
cb.add(K, N, 1, 293, "Discussion Corner 1 Q1", "short_answer",
       "The figure shows two hexagons $ABCDEF$ and $PQRSTU$ with 6 pairs of equal sides and 6 pairs of equal angles. Write down the 6 pairs of equal sides in the two hexagons.",
       "$AB = PQ, BC = PU, CD = RS, DE = ST, EF = TU, FA = QR$")
cb.add(K, N, 2, 293, "Discussion Corner 1 Q2", "short_answer",
       "Write down the 6 pairs of equal angles in the two hexagons.",
       "$\\angle BAF = \\angle QPU$, reflex $\\angle ABC =$ reflex $\\angle PQR$, $\\angle BCD = \\angle QRS$, $\\angle CDE = \\angle RST$, $\\angle DEF = \\angle STU$, $\\angle AFE = \\angle PUT$")
cb.add(K, N, 3, 293, "Discussion Corner 1 Q3", "short_answer",
       "Can you identify the corresponding vertices of $A$, $B$, $C$, $D$, $E$ and $F$ in hexagon $PQRSTU$?",
       "No")
cb.add(K, N, 4, 293, "Discussion Corner 1 Q4", "short_answer",
       "Are hexagons $ABCDEF$ and $PQRSTU$ congruent?",
       "No")

# ==================== 06.06 Consolidation (1 - 24) ====================
N = "06.06 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 262, "Consolidation 1 Q1", "short_answer",
       "The following figure shows a pair of congruent triangles, write down the pair of congruent triangles using the symbol '$\\cong$'.",
       "$\\triangle ABC \\cong \\triangle YZX$", figure="fig_con1_1.png")
cb.add(K, N, 2, 262, "Consolidation 1 Q2", "short_answer",
       "In the figure, $AE$ and $BD$ intersect at $C$. It is given that $\\triangle ABC \\cong \\triangle EDC$. Find $BD$.",
       "$26\\text{ cm}$", figure="fig_con1_2.png")
cb.add(K, N, 3, 262, "Consolidation 1 Q3", "short_answer",
       "In the figure, $\\triangle ABC \\cong \\triangle RST$. Find $\\angle SRT$.",
       "$96^\\circ$", figure="fig_con1_3.png")
cb.add(K, N, 4, 262, "Consolidation 1 Q4", "short_answer",
       "In the figure, $\\triangle ABC \\cong \\triangle DCB$. Find $x$ and $y$.",
       "$x = 7, y = 5$", figure="fig_con1_4.png")
cb.add(K, N, 5, 262, "Consolidation 1 Q5", "short_answer",
       "In the figure, $ACD$ is a straight line. It is given that $\\triangle ABC \\cong \\triangle EAD$.\n(a) Is $AE$ parallel to $BC$? Explain your answer.\n(b) Find $\\angle BAE$.",
       "(a) No  (b) $140^\\circ$", figure="fig_con1_5.png")
cb.add(K, N, 6, 279, "Consolidation 2 Q1", "short_answer",
       "Determine whether the pair of triangles must be congruent or not. If they must be, name the pair of congruent triangles and give the reason.",
       "Yes, $\\triangle ABC \\cong \\triangle EFD$ ($SAS$)")
cb.add(K, N, 7, 279, "Consolidation 2 Q2", "short_answer",
       "Determine whether the pair of triangles must be congruent or not. If they must be, name the pair of congruent triangles and give the reason.",
       "No")
cb.add(K, N, 8, 279, "Consolidation 2 Q3", "short_answer",
       "Determine whether the pair of triangles must be congruent or not. If they must be, name the pair of congruent triangles and give the reason.",
       "No")
cb.add(K, N, 9, 279, "Consolidation 2 Q4", "short_answer",
       "Determine whether the pair of triangles must be congruent or not. If they must be, name the pair of congruent triangles and give the reason.",
       "Yes, $\\triangle HIJ \\cong \\triangle VUW$ ($ASA$)")
cb.add(K, N, 10, 279, "Consolidation 2 Q5", "short_answer",
       "In the figure, prove that $\\triangle ABC \\cong \\triangle PQR$.",
       "Proof by $SAS$ ($AB = PQ = 7$, $\\angle ABC = \\angle PQR$, $BC = QR = 9$).")
cb.add(K, N, 11, 279, "Consolidation 2 Q6", "short_answer",
       "In the figure, prove that $\\triangle ABC \\cong \\triangle PQR$.",
       "Proof by $AAS$ ($\\angle BAC = \\angle QPR$, $\\angle ABC = \\angle PQR$, $BC = QR$).")
cb.add(K, N, 12, 279, "Consolidation 2 Q7", "short_answer",
       "In the figure, $ABC$, $AFE$, $BDE$ and $CDF$ are straight lines. $AB = AF$ and $BC = FE$. Prove that $\\triangle ABE \\cong \\triangle AFC$.",
       "Proof by $SAS$ ($AB = AF$, $\\angle BAE = \\angle FAC$, $AE = AC$).")
cb.add(K, N, 13, 279, "Consolidation 2 Q8", "short_answer",
       "In the figure, $B$ is the mid-point of $AC$ and $DE$. $AD // EC$ and $\\angle ECB = 90^\\circ$. Mike and Amy both agree that $\\triangle DAB \\cong \\triangle ECB$, but they give different proofs. Who is correct? Explain your answer.",
       "Mike")
cb.add(K, N, 14, 285, "Consolidation 3 Q1", "short_answer",
       "In the figure, $PQ = PS$, $PQ \\perp QR$ and $PS \\perp SR$.\n(a) Prove that $\\triangle PQR \\cong \\triangle PSR$.\n(b) Prove that $PR$ bisects $\\angle QPS$.",
       "(a) Proof by $RHS$.  (b) $\\angle QPR = \\angle SPR$ ($corr. \\angle s, \\cong \\triangle s$).")
cb.add(K, N, 15, 285, "Consolidation 3 Q2", "short_answer",
       "In the figure, $AB // DC$ and $AB = CD$.\n(a) Prove that $\\triangle ABD \\cong \\triangle CDB$.\n(b) Prove that $DA // CB$.",
       "(a) Proof by $SAS$.  (b) $\\angle ADB = \\angle CBD$ ($corr. \\angle s, \\cong \\triangle s$), $\\therefore DA // CB$ ($alt. \\angle s equal$).")
cb.add(K, N, 16, 285, "Consolidation 3 Q3", "short_answer",
       "In the figure, $O$ is the centre of the circle. $A$ and $B$ are two points lying on the circle. $M$ is a point lying on $AB$ such that $\\angle AOM = \\angle BOM$.\n(a) Prove that $\\triangle AOM \\cong \\triangle BOM$.\n(b) Find $\\angle AMO$.",
       "(a) Proof by $SAS$.  (b) $90^\\circ$")
cb.add(K, N, 17, 285, "Consolidation 3 Q4", "short_answer",
       "In the figure, $CDBE$ is a straight line. $BE = CD$ and $AB // DF$.\n(a) Find $\\angle DEF$.\n(b) Prove that $\\triangle ABC \\cong \\triangle FDE$.",
       "(a) $78^\\circ$  (b) Proof by $ASA$.")
cb.add(K, N, 18, 285, "Consolidation 3 Q5", "short_answer",
       "In the figure, $AGC$, $BHCI$, $DGF$, $DIE$ and $EHF$ are straight lines. $AC // FE$, $DF // IB$, $AC = EF$ and $BC = DF$.\n(a) Prove that $\\angle ACB = \\angle EFD$.\n(b) Prove that $\\triangle ABC \\cong \\triangle EDF$.\n(c) Prove that $AB // DE$.",
       "(a) Alternate angles.  (b) Proof by $SAS$.  (c) $\\angle BAC = \\angle DEF$ ($corr. \\angle s, \\cong \\triangle s$).")
cb.add(K, N, 19, 285, "Consolidation 3 Q6", "short_answer",
       "Refer to the Open Problem (p. 6.2). In the figure, $AEC$, $BFD$, $AC'P$, $AHB$, $A'E'C'$ and $EGA'F$ are straight lines. $AE = CE$ and $A'H \\perp AB$.\n(a) (i) Is $\\angle AGE$ equal to $\\angle A'GE'$? Explain your answer.\n(ii) Consider $\\angle AGE'$. Is $AGE'$ a straight line? Explain your answer.\n(b) (i) Prove that $\\triangle AC'E' \\cong \\triangle AA'E'$.\n(ii) Prove that $\\triangle AA'E' \\cong \\triangle AA'H$.\n(c) Prove that $\\angle A'AH = \\angle A'AE' = \\angle C'AE'$.",
       "(a) (i) Yes  (ii) Yes  (b) (i) $SAS$  (ii) $RHS$  (c) Corresponding angles of congruent triangles.")
cb.add(K, N, 20, 293, "Consolidation 4 Q1", "short_answer",
       "Determine whether the pair of hexagons are congruent by observation.", "No")
cb.add(K, N, 21, 293, "Consolidation 4 Q2", "short_answer",
       "Determine whether the pair of parallelograms are congruent by observation.", "Yes")
cb.add(K, N, 22, 293, "Consolidation 4 Q3", "short_answer",
       "Determine whether the pair of rectangles are congruent by observation.", "Yes")
cb.add(K, N, 23, 293, "Consolidation 4 Q4", "short_answer",
       "It is given that $ABCD \\cong PQRS$.\n(a) Write down the corresponding sides of $RQ$ and $DA$.\n(b) Write down the corresponding angles of $\\angle BCD$ and $\\angle SPQ$.",
       "(a) Corresponding side of $RQ$: $CB$; Corresponding side of $DA$: $SP$  (b) Corresponding angle of $\\angle BCD$: $\\angle QRS$; Corresponding angle of $\\angle SPQ$: $\\angle DAB$")
cb.add(K, N, 24, 293, "Consolidation 4 Q5", "short_answer",
       "In the figure, $ABCDH \\cong EFGHD$.\n(a) Find $x$.\n(b) Find $\\angle FGH$ and $\\angle CDE$.",
       "(a) $2$  (b) $\\angle FGH = 108^\\circ, \\angle CDE = 138^\\circ$")

# ==================== 06.07 Exercise 6.1 (1 - 28) ====================
N = "06.07 Exercise 6.1"
K = "ex6_1"
ex61_data = [
    (1, 263, "Write down the pair of congruent triangles using the symbol '$\\cong$' by observation.", "$\\triangle ABC \\cong \\triangle DEF$"),
    (2, 263, "Write down the pair of congruent triangles using the symbol '$\\cong$' by observation.", "$\\triangle ABC \\cong \\triangle YZX$"),
    (3, 263, "It is given that $\\triangle ABC \\cong \\triangle DEF$.\n(a) Write down the corresponding sides of $CA$ and $FE$.\n(b) Write down the corresponding angles of $\\angle ACB$ and $\\angle EDF$.", "(a) Corresponding side of $CA$: $FD$; Corresponding side of $FE$: $CB$  (b) Corresponding angle of $\\angle ACB$: $\\angle DFE$; Corresponding angle of $\\angle EDF$: $\\angle BAC$"),
    (4, 263, "It is given that $\\triangle YZX \\cong \\triangle MLN$. Someone claims that $\\angle XYZ$ and $\\angle NLM$ is a pair of corresponding angles. Do you agree? Explain your answer.", "No"),
    (5, 263, "Write down the pair of congruent triangles using the symbol '$\\cong$'.", "$\\triangle ABC \\cong \\triangle DEF$"),
    (6, 263, "Write down the pair of congruent triangles using the symbol '$\\cong$'.", "$\\triangle ABC \\cong \\triangle PRQ$"),
    (7, 263, "$\\triangle IJK \\cong \\triangle STR$. Find the unknowns $x$ and $y$.", "$x = 79^\\circ, y = 17$"),
    (8, 263, "$\\triangle PQR \\cong \\triangle UVW$. Find the unknowns $c$ and $d$.", "$c = 14, d = 45^\\circ$"),
    (9, 263, "$\\triangle ABC \\cong \\triangle EFG$. Find the unknowns $a$ and $b$.", "$a = 13, b = 10$"),
    (10, 263, "$\\triangle XYZ \\cong \\triangle LMN$. Find the unknowns $p$ and $q$.", "$p = 60^\\circ, q = 47^\\circ$"),
    (11, 264, "$\\triangle CDE \\cong \\triangle FGH$. Find the unknowns $m$, $n$ and $p$.", "$m = 64^\\circ, n = 70^\\circ, p = 10$"),
    (12, 264, "$\\triangle RST \\cong \\triangle XYZ$. Find the unknowns $a$, $b$ and $c$.", "$a = 44^\\circ, b = 6, c = 8$"),
    (13, 264, "$\\triangle EFG \\cong \\triangle PQR$. Find the unknowns $r$, $s$ and $t$.", "$r = 12, s = 8, t = 5$"),
    (14, 264, "$\\triangle JKL \\cong \\triangle UVW$. Find the unknowns $x$, $y$ and $z$.", "$x = 45^\\circ, y = 38^\\circ, z = 97^\\circ$"),
    (15, 264, "It is given that $\\triangle ABC \\cong \\triangle XYZ$. If $AB = 5\\text{ cm}$, $BC = 7\\text{ cm}$ and $AC = 10\\text{ cm}$, find (a) $XZ$, (b) $YZ$, (c) $XY$.", "(a) $10\\text{ cm}$  (b) $7\\text{ cm}$  (c) $5\\text{ cm}$"),
    (16, 264, "It is given that $\\triangle PQR \\cong \\triangle STU$. If $\\angle QPR = 37^\\circ$ and $\\angle PRQ = 84^\\circ$, find (a) $\\angle SUT$, (b) $\\angle TSU$, (c) $\\angle STU$.", "(a) $84^\\circ$  (b) $37^\\circ$  (c) $59^\\circ$"),
    (17, 264, "Write down a pair of congruent triangles using the symbol '$\\cong$'.", "$\\triangle ABC \\cong \\triangle EDC$"),
    (18, 264, "Write down a pair of congruent triangles using the symbol '$\\cong$'.", "$\\triangle XWZ \\cong \\triangle YWZ$"),
    (19, 264, "Write down a pair of congruent triangles using the symbol '$\\cong$'.", "$\\triangle PQS \\cong \\triangle RSQ$"),
    (20, 264, "It is given that $\\triangle EFG \\cong \\triangle IJK$. If $GE = 18\\text{ cm}$, $IJ = 13\\text{ cm}$ and $\\angle JKI = 55^\\circ$, find (a) $\\angle FGE$, (b) $EF$, (c) $KI$.", "(a) $55^\\circ$  (b) $13\\text{ cm}$  (c) $18\\text{ cm}$"),
    (21, 264, "It is given that $\\triangle STR \\cong \\triangle MKL$. If $RS = 7\\text{ cm}$, $\\angle RTS = 24^\\circ$ and $\\angle KLM = 63^\\circ$, find (a) $LM$, (b) $\\angle LKM$, (c) $\\angle TRS$, (d) $\\angle RST$.", "(a) $7\\text{ cm}$  (b) $24^\\circ$  (c) $63^\\circ$  (d) $93^\\circ$"),
    (22, 264, "In the figure, $ACE$ and $BCD$ are straight lines. It is given that $\\triangle ABC \\cong \\triangle EDC$.\n(a) Find $\\angle CDE$.\n(b) Is $AB$ parallel to $DE$? Explain your answer.", "(a) $60^\\circ$  (b) Yes"),
    (23, 265, "In the figure, $\\triangle ABC \\cong \\triangle ADC$.\n(a) Find $BC$.\n(b) Find the perimeter of $ABCD$.", "(a) $16\\text{ cm}$  (b) $56\\text{ cm}$"),
    (24, 265, "In the figure, $\\triangle RST \\cong \\triangle XYZ$.\n(a) Find $\\angle SRT$ and $\\angle RST$.\n(b) If the area of $\\triangle RST$ is $210\\text{ cm}^2$, find $ST$.", "(a) $\\angle SRT = 65^\\circ, \\angle RST = 90^\\circ$  (b) $30\\text{ cm}$"),
    (25, 265, "In the figure, $BDE$ is a straight line. It is given that $\\triangle ABE \\cong \\triangle BDC$.\n(a) Find $\\angle CDE$.\n(b) Find $DE$.", "(a) $143^\\circ$  (b) $5\\text{ cm}$"),
    (26, 265, "In the figure, $PURS$ is a straight line and $\\triangle PQR \\cong \\triangle STU$.\n(a) Find $RS$.\n(b) Find $\\angle SUT$.", "(a) $7\\text{ cm}$  (b) $33^\\circ$"),
    (27, 265, "In the figure, $ABC$, $AFD$, $BFE$ and $CDE$ are straight lines. It is given that $\\triangle ACD \\cong \\triangle ECB$.\n(a) Find $AB$.\n(b) Find $\\angle ADC$ and $\\angle DFE$.", "(a) $6\\text{ cm}$  (b) $\\angle ADC = 58^\\circ, \\angle DFE = 26^\\circ$"),
    (28, 265, "In the figure, $\\triangle ABC \\cong \\triangle DEB$.\n(a) Find $\\angle BDE$.\n(b) It is given that $\\angle ABD = 74^\\circ$ and $\\angle BED = 48^\\circ$. (i) Find $\\angle DBE$. (ii) Prove that $BC$ bisects $\\angle DBE$.", "(a) $80^\\circ$  (b) (i) $52^\\circ$  (ii) Proof"),
]
for qn, pg, stem, ans in ex61_data:
    cb.add(K, N, qn, pg, f"Ex 6.1 Q{qn}", "short_answer", stem, ans)

# ==================== 06.08 Exercise 6.2 (1 - 27) ====================
N = "06.08 Exercise 6.2"
K = "ex6_2"
ex62_data = [
    (1, 280, "Name the pair of congruent triangles and give the reason.", "$\\triangle ABC \\cong \\triangle PQR$ ($SAS$)"),
    (2, 280, "Name the pair of congruent triangles and give the reason.", "$\\triangle CDE \\cong \\triangle STR$ ($AAS$)"),
    (3, 280, "Determine whether the pair of triangles must be congruent or not. If they must be, name the pair and give the reason.", "No"),
    (4, 280, "Determine whether the pair of triangles must be congruent or not. If they must be, name the pair and give the reason.", "Yes, $\\triangle PQR \\cong \\triangle XYZ$ ($ASA$)"),
    (5, 280, "Determine whether the pair of triangles must be congruent or not. If they must be, name the pair and give the reason.", "Yes, $\\triangle LMN \\cong \\triangle KJI$ ($RHS$)"),
    (6, 280, "Determine whether the pair of triangles must be congruent or not. If they must be, name the pair and give the reason.", "No"),
    (7, 280, "Name a pair of congruent triangles and give the reason.", "$\\triangle ABC \\cong \\triangle GHI$ ($RHS$)"),
    (8, 280, "Name a pair of congruent triangles and give the reason.", "$\\triangle LMN \\cong \\triangle STU$ ($SAS$)"),
    (9, 280, "Name a pair of congruent triangles and give the reason.", "$\\triangle PQR \\cong \\triangle FED$ ($ASA$)"),
    (10, 280, "Name a pair of congruent triangles and give the reason.", "$\\triangle RST \\cong \\triangle LNM$ ($AAS$)"),
    (11, 281, "Prove that $\\triangle PQR \\cong \\triangle SUT$.", "Proof by $SSS$."),
    (12, 281, "Prove that $\\triangle ABC \\cong \\triangle IGH$.", "Proof by $SSS$."),
    (13, 281, "Prove that $\\triangle ABC \\cong \\triangle QRP$.", "Proof by $SAS$."),
    (14, 281, "Prove that $\\triangle RST \\cong \\triangle NLM$.", "Proof by $SAS$."),
    (15, 281, "Prove that $\\triangle DEF \\cong \\triangle ZYX$.", "Proof by $ASA$."),
    (16, 281, "Prove that $\\triangle JKL \\cong \\triangle FED$.", "Proof by $AAS$."),
    (17, 281, "Prove that $\\triangle FGH \\cong \\triangle NML$.", "Proof by $RHS$."),
    (18, 281, "Prove that $\\triangle XYZ \\cong \\triangle TRS$.", "Proof by $RHS$."),
    (19, 281, "In the figure, prove that $\\triangle FEH \\cong \\triangle HGF$.", "Proof by $SSS$ ($FH$ common side)."),
    (20, 281, "In the figure, $PN$ and $QM$ intersect at $O$. Prove that $\\triangle OPQ \\cong \\triangle OMN$.", "Proof by $SAS$ ($\\angle POQ = \\angle MON$, vert. opp. $\\angle s$)."),
    (21, 282, "In the figure, $AC$ and $DE$ intersect at $B$. $AB = CB$ and $\\angle ADB = \\angle CEB$. Prove that $\\triangle ABD \\cong \\triangle CBE$.", "Proof by $AAS$."),
    (22, 282, "In the figure, $QRST$ is a straight line. $QP // UT$, $SQ = RT$ and $PS = UR$. Prove that $\\triangle PQS \\cong \\triangle UTR$.", "Proof by $RHS$."),
    (23, 282, "In the figure, prove that $\\triangle ABC \\cong \\triangle ADC$.", "Proof by $AAS$."),
    (24, 282, "In the figure, $FGHI$ is a straight line. Prove that $\\triangle EFH \\cong \\triangle JIG$.", "Proof by $ASA$."),
    (25, 282, "In the figure, $AFE$, $BCE$ and $DCF$ are straight lines and $BE = EF$.\n(a) Find $\\angle DFE$.\n(b) Prove that $\\triangle ABE \\cong \\triangle DEF$.", "(a) $36^\\circ$  (b) Proof by $ASA$."),
    (26, 282, "In the figure, $BPQC$ is a straight line. $BP = CQ$, $\\angle ABQ = \\angle ACP$ and $\\angle BAP = \\angle CAQ$.\n(a) Prove that $BQ = CP$.\n(b) Prove that $\\angle BAQ = \\angle CAP$.\n(c) Prove that $\\triangle ABQ \\cong \\triangle ACP$.", "(a) Proof: $BQ = BP + PQ = CQ + PQ = CP$.  (b) Proof: $\\angle BAQ = \\angle BAP + \\angle PAQ = \\angle CAQ + \\angle PAQ = \\angle CAP$.  (c) Proof by $ASA$."),
    (27, 282, "In the figure, $O$ is the mid-point of $AC$ and $BD$.\n(a) Prove that $\\triangle AOD \\cong \\triangle COB$.\n(b) Prove that $\\triangle ABD \\cong \\triangle CDB$.", "(a) Proof by $SAS$.  (b) Proof by $SSS$ or $SAS$."),
]
for qn, pg, stem, ans in ex62_data:
    cb.add(K, N, qn, pg, f"Ex 6.2 Q{qn}", "short_answer", stem, ans)

# ==================== 06.09 Exercise 6.3 (1 - 13) ====================
N = "06.09 Exercise 6.3"
K = "ex6_3"
ex63_data = [
    (1, 286, "In the figure, prove that $\\triangle ABD \\cong \\triangle CDB$.", "Proof by $SAS$."),
    (2, 286, "In the figure, prove that $\\triangle PQR \\cong \\triangle PSR$.", "Proof by $ASA$."),
    (3, 286, "In the figure, $AB = AC$. $M$ is a point lying on $BC$ such that $AM \\perp BC$.\n(a) Prove that $\\triangle ABM \\cong \\triangle ACM$.\n(b) If $\\angle BAM = 50^\\circ$, find $\\angle ACM$.", "(a) Proof by $RHS$.  (b) $40^\\circ$"),
    (4, 286, "In the figure, $QRS$ is a straight line. $PQ = ST$, $\\angle PQS = \\angle STR$ and $\\angle QPS = \\angle TSR$.\n(a) Prove that $\\triangle PQS \\cong \\triangle STR$.\n(b) Find $QR$.", "(a) Proof by $ASA$.  (b) $2$"),
    (5, 286, "In the figure, $IK = JK$. $M$ and $N$ are points lying on $IK$ and $JK$ respectively such that $KM = KN$.\n(a) Prove that $\\triangle IKN \\cong \\triangle JKM$.\n(b) Prove that $IN = JM$.", "(a) Proof by $SAS$.  (b) $IN = JM$ ($corr. sides, \\cong \\triangle s$)."),
    (6, 286, "In the figure, $ABCD$ is a straight line. $CG = DE$, $AB = CD$ and $\\angle ACG = \\angle BDE$.\n(a) Prove that $\\triangle ACG \\cong \\triangle BDE$.\n(b) Prove that $\\angle CAG = \\angle DBE$.", "(a) Proof by $SAS$.  (b) $corr. \\angle s, \\cong \\triangle s$."),
    (7, 286, "In the figure, $SU$ and $RT$ intersect at $V$.\n(a) Find $\\angle RTS$ and $\\angle SUT$.\n(b) Prove that $\\triangle RST \\cong \\triangle UTS$.", "(a) $\\angle RTS = 20^\\circ, \\angle SUT = 54^\\circ$  (b) Proof by $ASA$."),
    (8, 287, "In the figure, $BCDE$ is a straight line. $AB // EF$, $AB = FE$ and $BD = EC$.\n(a) Prove that $\\triangle ABC \\cong \\triangle FED$.\n(b) Prove that $AC // DF$.", "(a) Proof by $SAS$.  (b) $alt. \\angle s equal$."),
    (9, 287, "In the figure, $AEC$ is a straight line. $AB = AD$ and $BC = DC$.\n(a) Prove that $\\angle ACB = \\angle ACD$.\n(b) Prove that $\\triangle CBE \\cong \\triangle CDE$.", "(a) $\\triangle ABC \\cong \\triangle ADC$ ($SSS$).  (b) Proof by $SAS$."),
    (10, 287, "In the figure, $AED$, $AFC$ and $BEF$ are straight lines. $AB // CD$, $AC \\perp CD$, $AB = CA$ and $AD = BF$.\n(a) Prove that $\\triangle ABF \\cong \\triangle CAD$.\n(b) Let $\\angle EAF = \\theta$. (i) Express $\\angle AFE$ in terms of $\\theta$. (ii) Is $\\triangle AEF$ a right-angled triangle? Explain your answer.", "(a) Proof by $SAS$.  (b) (i) $90^\\circ - \\theta$  (ii) Yes"),
    (11, 287, "In the figure, $PQT$ is a triangle. $R$ and $S$ are two points lying on $QT$ such that $\\angle PQR = \\angle PSR$ and $\\angle RPQ = \\angle RPS$.\n(a) Prove that $\\triangle PQR \\cong \\triangle PSR$.\n(b) Prove that $\\triangle PRT$ is a right-angled triangle.\n(c) If $PQ = 15\\text{ cm}$, $QR = 9\\text{ cm}$ and $ST = 7\\text{ cm}$, find the perimeter of $\\triangle PST$.", "(a) Proof by $AAS$.  (b) Proof: $\\angle PRQ = \\angle PRS = 90^\\circ$ ($adj. \\angle s\\text{ on st. line}$).  (c) $42\\text{ cm}$"),
    (12, 287, "In the figure, $M$ is the mid-point of $KL$ and $\\angle JKM = \\angle JLM$. Prove that $\\angle KJM = \\angle LJM$.", "Proof by $SAS$ / $RHS$."),
    (13, 287, "In the figure, $ABC$ and $DEF$ are straight lines. $AF // CD$, $AB = AF$, $\\angle BAE = \\angle FAE$ and $\\angle BCE = \\angle DCE$.\n(a) Prove that $\\angle CBE = \\angle CDE$.\n(b) Prove that $AF + CD = AC$.", "(a) Proof using congruent triangles.  (b) Proof using corresponding sides of congruent triangles."),
]
for qn, pg, stem, ans in ex63_data:
    cb.add(K, N, qn, pg, f"Ex 6.3 Q{qn}", "short_answer", stem, ans)

# ==================== 06.10 Exercise 6.4 (1 - 15) ====================
N = "06.10 Exercise 6.4"
K = "ex6_4"
ex64_data = [
    (1, 294, "Determine whether the pair of triangles are congruent by observation.", "Yes"),
    (2, 294, "Determine whether the pair of trapeziums are congruent by observation.", "Yes"),
    (3, 294, "Determine whether the pair of L-shaped figures are congruent by observation.", "No"),
    (4, 294, "In the figure, $ABCDEF \\cong PQRSTU$.\n(a) Write down the corresponding sides of: (i) $BC$  (ii) $FA$  (iii) $UT$.\n(b) Write down the corresponding angles of: (i) $\\angle BCD$  (ii) $\\angle PUT$  (iii) $\\angle RST$.", "(a) (i) $QR$  (ii) $UP$  (iii) $FE$  (b) (i) $\\angle QRS$  (ii) $\\angle AFE$  (iii) $\\angle CDE$"),
    (5, 294, "In the figure, $LMNOPQ \\cong UVWXYZ$.\n(a) Write down the corresponding sides of: (i) $PQ$  (ii) $WX$  (iii) $UZ$.\n(b) Write down the corresponding angles of: (i) $\\angle WXY$  (ii) Reflex $\\angle MNO$  (iii) Reflex $\\angle YZU$.", "(a) (i) $YZ$  (ii) $NO$  (iii) $NO$  (b) (i) $\\angle NOP$  (ii) Reflex $\\angle VWX$  (iii) Reflex $\\angle PQL$"),
    (6, 294, "It is given that $ABCD \\cong PQRS$.\n(a) Write down the corresponding sides of $DC$ and $PS$.\n(b) Write down the corresponding angles of $\\angle DCB$ and $\\angle PSR$.", "(a) Corresponding side of $DC$: $SR$; Corresponding side of $PS$: $AD$  (b) Corresponding angle of $\\angle DCB$: $\\angle SRQ$; Corresponding angle of $\\angle PSR$: $\\angle ADC$"),
    (7, 294, "Write down the pair of congruent polygons using the symbol '$\\cong$'.", "$ABCD \\cong SRQP$"),
    (8, 294, "Write down the pair of congruent polygons using the symbol '$\\cong$'.", "$ABCDE \\cong QRSTP$"),
    (9, 294, "$ABCDE \\cong MNOPQ$. Find the unknowns $a$, $b$ and $c$.", "$a = 103^\\circ, b = 121^\\circ, c = 5$"),
    (10, 294, "$ABCDEF \\cong UVWXYZ$. Find the unknowns $a$, $b$, $c$, $d$ and $e$.", "$a = 66^\\circ, b = 64^\\circ, c = 68^\\circ, d = 7, e = 8$"),
    (11, 295, "In the figure, $GF // CE$. $BCH$ and $CGD$ are straight lines. If $ABCD \\cong FGCE$, find $\\angle DGF$.", "$64^\\circ$"),
    (12, 295, "In the figure, $ABCF \\cong EDCF$.\n(a) Find $x$, $y$ and $z$.\n(b) Find $CF$.", "(a) $x = 12, y = 11, z = 7$  (b) $15$"),
    (13, 295, "In the figure, $PQRS$ and $WXYZ$ are two trapeziums. Someone claims that $PQRS$ and $WXYZ$ are congruent trapeziums. Do you agree? Explain your answer.", "No"),
    (14, 295, "In the figure, $ABCD \\cong EFGD$. $AB$ and $EF$ intersect at $H$. $CB // DA$, $\\angle ADG = 60^\\circ$, $\\angle BCD = 70^\\circ$ and $\\angle EDH = 25^\\circ$.\n(a) Find $\\angle ADH$.\n(b) Prove that $\\triangle ADH \\cong \\triangle EDH$.\n(c) Prove that $BH = FH$.", "(a) $25^\\circ$  (b) Proof  (c) Proof"),
    (15, 295, "In the figure, quadrilateral $ABCD$ is rotated clockwise about $A$ through $46^\\circ$ to $AEFG$. $EBF$ is a straight line. $M$ is the mid-point of $BE$.\n(a) Prove that $\\triangle ABM \\cong \\triangle AEM$.\n(b) Find $\\angle CBE$.", "(a) Proof  (b) $134^\\circ$"),
]
for qn, pg, stem, ans in ex64_data:
    cb.add(K, N, qn, pg, f"Ex 6.4 Q{qn}", "short_answer", stem, ans)

# ==================== 06.11 Chapter Quiz (1 - 12) ====================
N = "06.11 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 296, "Chapter Quiz Q1", "short_answer",
       "Determine whether true or false: If $\\triangle ABC \\cong \\triangle PQR$, then $\\angle CAB = \\angle RPQ$.", "True")
cb.add(K, N, 2, 296, "Chapter Quiz Q2", "short_answer",
       "Determine whether true or false: '$ASS$' is a condition for a pair of congruent triangles.", "False")
cb.add(K, N, 3, 296, "Chapter Quiz Q3", "short_answer",
       "Determine whether true or false: If two plane figures are congruent, they have the same perimeter and area.", "True")
cb.add(K, N, 4, 296, "Chapter Quiz Q4", "short_answer",
       "Determine whether true or false: If two plane figures have the same perimeter and area, they are congruent figures.", "False")
cb.add(K, N, 5, 296, "Chapter Quiz Q5", "single_choice",
       "Which of the following triangles is congruent to $\\triangle ABC$?",
       "D",
       options=["A. $\\triangle PQR$ ($48^\\circ, 44^\\circ$)", "B. $\\triangle PQR$ ($48^\\circ, 44^\\circ$)", "C. $\\triangle PQR$ ($44^\\circ, 88^\\circ$)", "D. $\\triangle RQP$ ($88^\\circ, 44^\\circ$)"],
       correct=4)
cb.add(K, N, 6, 296, "Chapter Quiz Q6", "single_choice",
       "In the figure, $PSQ$ and $PTR$ are straight lines and $\\angle PQT = \\angle PRS$. Which of the following does NOT ensure that $\\triangle PQT \\cong \\triangle PRS$?",
       "C",
       options=["A. $PS = PT$", "B. $QT = RS$", "C. $\\angle PSR = \\angle PTQ$", "D. $PQ = PR$"],
       correct=3)
cb.add(K, N, 7, 296, "Chapter Quiz Q7", "single_choice",
       "In the figure, $BDEC$ is a straight line. $BE = CD$, $\\angle ABC = \\angle ACB$ and $\\angle BAE = \\angle CAD$. Which of the following must be true?\nI. $\\triangle ABE \\cong \\triangle ACD$\nII. $\\triangle ABD \\cong \\triangle ACE$\nIII. $AB = BE$",
       "A",
       options=["A. I and II only", "B. I and III only", "C. II and III only", "D. I, II and III"],
       correct=1)
cb.add(K, N, 8, 297, "Chapter Quiz Q8", "single_choice",
       "In the figure, $ABCDE \\cong PQRST$. Find $x$ and $y$.",
       "C",
       options=["A. $x = 4, y = 104^\\circ$", "B. $x = 4, y = 124^\\circ$", "C. $x = 5, y = 104^\\circ$", "D. $x = 5, y = 124^\\circ$"],
       correct=3)
cb.add(K, N, 9, 297, "Chapter Quiz Q9", "short_answer",
       "In the figure, $AB = AD$, $\\angle BAE = \\angle DAC$ and $\\angle ACB = \\angle AED$. Prove that $\\triangle ABC \\cong \\triangle ADE$.",
       "Proof by $AAS$.")
cb.add(K, N, 10, 297, "Chapter Quiz Q10", "short_answer",
       "In the figure, $AFCE$ is a straight line. $CE = CF$ and $\\triangle ABC \\cong \\triangle DEF$.\n(a) Find $\\angle BCE$.\n(b) Express $AF$ in terms of $x$ and $y$.",
       "(a) $130^\\circ$  (b) $y - \\frac{x}{2}$")
cb.add(K, N, 11, 297, "Chapter Quiz Q11", "short_answer",
       "In the figure, $ABC$, $AFD$, $BFE$ and $CDE$ are straight lines. $EB \\perp AC$, $AB = EB$ and $AF = EC$.\n(a) Prove that $\\triangle ABF \\cong \\triangle EBC$.\n(b) Prove that $AD^2 + CD^2 = AC^2$.",
       "(a) Proof by $RHS$.  (b) $\\angle ADC = 90^\\circ$, then by Pythagoras' theorem.")
cb.add(K, N, 12, 297, "Chapter Quiz Q12", "short_answer",
       "In the figure, $ABDC \\cong FGDE$. $CDI$ is a straight line. $AB // CDI // GH$, $\\angle BDC = 58^\\circ$, $\\angle FGH = 26^\\circ$ and $BD = 5\\text{ cm}$.\n(a) Write down a pair of parallel lines in $FGDE$.\n(b) Find $\\angle BDG$.\n(c) Find $BG$ in surd form.",
       "(a) $GF // DE$  (b) $90^\\circ$  (c) $\\sqrt{50}\\text{ cm}$ (or $5\\sqrt{2}\\text{ cm}$)")

# ==================== 06.12 Revision Exercise 6 (1 - 44) ====================
N = "06.12 Revision Exercise 6"
K = "rev6"
rev6_data = [
    (1, 298, "$\\triangle ABC \\cong \\triangle DEF$. Find the unknowns $x$, $y$ and $z$.", "$x = 60^\\circ, y = 13, z = 15$"),
    (2, 298, "$\\triangle PQR \\cong \\triangle XYZ$. Find the unknowns $a$, $b$ and $c$.", "$a = 66^\\circ, b = 60^\\circ, c = 54^\\circ$"),
    (3, 298, "$\\triangle IJK \\cong \\triangle UVW$. Find the unknowns $s$ and $t$.", "$s = 62^\\circ, t = 46^\\circ$"),
    (4, 298, "$\\triangle LMN \\cong \\triangle RST$. Find the unknowns $p$ and $q$.", "$p = 20, q = 25$"),
    (5, 298, "It is given that $\\triangle ABC \\cong \\triangle XYZ$. If $AB = 30\\text{ cm}$, $XZ = 15\\text{ cm}$, $\\angle BAC = 60^\\circ$ and $\\angle XYZ = 30^\\circ$, find (a) $XY$, (b) $AC$, (c) $\\angle ABC$, (d) $\\angle XZY$.", "(a) $30\\text{ cm}$  (b) $15\\text{ cm}$  (c) $30^\\circ$  (d) $90^\\circ$"),
    (6, 298, "Name a pair of congruent triangles and give the reason.", "$\\triangle ABC \\cong \\triangle GIH$ ($SAS$)"),
    (7, 298, "Name a pair of congruent triangles and give the reason.", "$\\triangle STU \\cong \\triangle ZXY$ ($AAS$)"),
    (8, 298, "Prove that $\\triangle FGH \\cong \\triangle JKL$.", "Proof by $SSS$."),
    (9, 298, "Prove that $\\triangle PQR \\cong \\triangle STU$.", "Proof by $ASA$."),
    (10, 298, "In the figure, $AEC$ and $BCD$ are straight lines. $AC \\perp BD$, $AB = DE$ and $BC = EC$. Prove that $\\triangle ABC \\cong \\triangle DEC$.", "Proof by $RHS$."),
    (11, 299, "In the figure, $AB = DC$, $\\angle ABE = \\angle DCE$ and $\\angle BAE = \\angle CDE$.\n(a) Prove that $\\triangle ABE \\cong \\triangle DCE$.\n(b) Is $\\triangle BCE$ an isosceles triangle? Explain your answer.", "(a) Proof by $ASA$.  (b) Yes"),
    (12, 299, "In the figure, $BDC$ is a straight line. $AB = BD$ and $BC = DE$.\n(a) Prove that $\\triangle ABC \\cong \\triangle BDE$.\n(b) Find $\\angle ACB$.", "(a) Proof by $SAS$.  (b) $28^\\circ$"),
    (13, 299, "In the figure, $ABC$ and $CDE$ are straight lines. $BD \\perp CE$, $CD = ED$ and $\\angle ACE = \\angle ECF$.\n(a) Prove that $\\triangle BCD \\cong \\triangle BED$.\n(b) Prove that $\\angle ABE = \\angle ACF$.", "(a) Proof by $SAS$.  (b) Proof by $corr. \\angle s, \\cong \\triangle s$."),
    (14, 299, "In the figure, $AMD$ and $ANB$ are straight lines. $AM = AN = DM = BN$ and $BC = DC$.\n(a) Prove that $\\triangle ACB \\cong \\triangle ACD$.\n(b) Prove that $\\triangle BCN \\cong \\triangle DCM$.", "(a) Proof by $SSS$.  (b) Proof by $SAS$."),
    (15, 299, "$ABCDE \\cong RSTUV$. Find $a$, $b$, $p$ and $q$.", "$a = 90^\\circ, b = 69^\\circ, p = 8, q = 10$"),
    (16, 299, "$ABCDEF \\cong UVWXYZ$. Find $p$, $q$ and $r$.", "$p = 5, q = 243^\\circ, r = 65^\\circ$"),
    (17, 299, "In the figure, $ABCDE \\cong MNOPQ$. $AE // BC$ and $MQ // NO$.\n(a) Find $\\angle NMQ$.\n(b) Find $\\angle CDE$.", "(a) $102^\\circ$  (b) $90^\\circ$"),
    (18, 299, "In the figure, $BCD$ is a straight line. $ABCF \\cong EDCF$ and $\\angle AEF = \\angle EAF$.\n(a) Find $\\angle AFE$.\n(b) Is $AE$ parallel to $BD$? Explain your answer.", "(a) $90^\\circ$  (b) Yes"),
    (19, 300, "In the figure, $C$ and $E$ are points lying on $BD$ and $FD$ respectively such that $AC \\perp BD$ and $AE \\perp FD$. $AC = AE$ and $\\angle BAD = \\angle FAD$.\n(a) Prove that $\\triangle ACD \\cong \\triangle AED$.\n(b) Prove that $BC = FE$.", "(a) Proof by $RHS$.  (b) Proof by $corr. sides, \\cong \\triangle s$."),
    (20, 300, "In the figure, $PQ = ST$, $PU = SR$, $QR = TU$ and $\\angle QPU = \\angle TSR$.\n(a) Prove that $QU = TR$.\n(b) Prove that $QR // UT$.", "(a) Proof by $SAS$.  (b) Proof by $alt. \\angle s equal$."),
    (21, 300, "In the figure, $PTUR$ is a straight line. $PQ = RS$, $QT \\perp PR$ and $SU \\perp PR$. It is given that the area of $\\triangle PQR$ and the area of $\\triangle RSP$ are the same.\n(a) Prove that $PU = RT$.\n(b) Find $\\angle PQR + \\angle QPS$.", "(a) Proof by $RHS$.  (b) $180^\\circ$"),
    (22, 300, "In the figure, $ABCD \\cong DEFA$.\n(a) Prove that $\\triangle ABF \\cong \\triangle DEC$.\n(b) If $BCEF$ is a square with side $13\\text{ cm}$, while $AF = 5\\text{ cm}$ and $DE = 12\\text{ cm}$, find the area of $ABCDEF$.", "(a) Proof by $SSS$.  (b) $229\\text{ cm}^2$"),
    (23, 300, "In the figure, $ABCDE \\cong DGHAF$ and $BC // AD // HG$.\n(a) Prove that $\\triangle AFD \\cong \\triangle DEA$.\n(b) If $\\angle AFD = 104^\\circ$, $\\angle DGH = 96^\\circ$ and $\\angle AHG = 115^\\circ$, find $\\angle CDF + \\angle EDG$.", "(a) Proof by $SAS$.  (b) $73^\\circ$"),
    (24, 300, "The figure shows two quadrilaterals $ABCD$ and $PQRS$.\n(a) Prove that $\\triangle ABC \\cong \\triangle PQR$.\n(b) Prove that $\\triangle ACD \\cong \\triangle RPS$.\n(c) Someone claims that $ABCD$ and $PQRS$ are congruent. Do you agree? Explain your answer.", "(a) Proof by $ASA$.  (b) Proof by $AAS$.  (c) No"),
    (25, 300, "In the figure, $PQR$, $PVT$, $QVS$, $QWU$, $RWT$ and $STU$ are straight lines. $PR // SU$, $PQ = UT$ and $QR = TS$.\n(a) Prove that $\\triangle PQT \\cong \\triangle UTQ$.\n(b) Prove that $\\triangle QRT \\cong \\triangle TSQ$.\n(c) Someone claims that $\\triangle PQV$ and $\\triangle UTW$ are congruent. Do you agree? Explain your answer.", "(a) Proof by $SAS$.  (b) Proof by $SAS$.  (c) Yes"),
    (26, 301, "In the figure, $PQRS$ is a square. $PTQ$, $PVU$, $QUR$ and $SVT$ are straight lines and $PU = ST$.\n(a) Prove that $\\triangle PQU \\cong \\triangle SPT$.\n(b) Is $PU$ perpendicular to $ST$? Explain your answer.\n(c) If $VT = 16\\text{ cm}$ and $QU = 34\\text{ cm}$, find the area of $\\triangle PTV$.", "(a) Proof by $RHS$.  (b) Yes  (c) $240\\text{ cm}^2$"),
    (27, 301, "In the figure, $ABCD$ is a rectangular paper card with $CD = 12\\text{ cm}$. $E$ is a point lying on $AD$ such that $DE = 6\\text{ cm}$. $F$ is a point lying on $BC$.\n(a) Prove that $\\triangle AC'G \\cong \\triangle D'EG$.\n(b) Prove that $AE = C'D'$.\n(c) Hence, find $AD$.", "(a) Proof by $AAS$.  (b) Proof by $corr. sides, \\cong \\triangle s$.  (c) $18\\text{ cm}$"),
    (28, 301, "In the figure, $ACF$, $AED$, $BDF$ and $BEC$ are straight lines. $AD \\perp BF$, $BC \\perp AF$, $AD = BD$ and $\\angle ABC = \\angle FBC$.\n(a) Prove that $\\triangle ABC \\cong \\triangle FBC$.\n(b) Prove that $\\triangle ADF \\cong \\triangle BDE$.\n(c) Hence, prove that $BE = 2AC$.", "(a) Proof by $ASA$.  (b) Proof by $ASA$.  (c) Proof: $BE = AF = 2AC$."),
    (29, 301, "In the figure, $ABCD$ is a square. $CB$ is produced to $G$ such that $BG = DF$. $E$ and $F$ are points lying on $BC$ and $CD$ respectively such that $\\angle EAF = 45^\\circ$.\n(a) Prove that $\\triangle ADF \\cong \\triangle ABG$.\n(b) Considering $\\triangle AEF$ and $\\triangle AEG$, prove that $BE + DF = EF$.", "(a) Proof by $SAS$.  (b) Proof by $SAS$."),
    (30, 301, "In the figure, $S$ is a point lying on $QR$ such that $\\angle QPS = \\angle QSP$ and $PQ = RS$. $T$ is the mid-point of $QS$. Prove that $PR = 2PT$.", "Proof"),
    (31, 301, "In the figure, quadrilateral $ABCD$ is reflected with respect to $BC$ and then rotated anticlockwise about $B$ through $x$ to $EBGF$.\n(a) Prove that $\\triangle ABH \\cong \\triangle EBL$.\n(b) Prove that $DI = FK$.\n(c) Prove that $\\triangle FGK \\cong \\triangle DCI$.\n(d) If $\\angle BCD = 126^\\circ$, $\\angle EFG = 53^\\circ$ and $\\angle IJK = 52^\\circ$, find $x$.", "(a) Proof by $AAS$.  (b) Proof by $corr. sides, \\cong \\triangle s$.  (c) Proof by $AAS$.  (d) $54^\\circ$"),
]
for qn, pg, stem, ans in rev6_data:
    cb.add(K, N, qn, pg, f"Rev Ex 6 Q{qn}", "short_answer", stem, ans)

# MC Questions 32 - 41
rev6_mc = [
    (32, 302, "In the figure, $\\triangle PQR \\cong \\triangle RSP$. Which of the following may NOT be true?", "C", ["A. $\\angle QPR = \\angle SRP$", "B. $\\angle RSP = \\angle PQR$", "C. $PR = PS$", "D. $RS = PQ$"], 3),
    (33, 302, "If $\\triangle ABC \\cong \\triangle PQR$, $\\triangle PQR \\cong \\triangle XYZ$, $\\angle ABC = 43^\\circ$ and $\\angle XZY = 69^\\circ$, find $\\angle QPR$.", "B", ["A. $43^\\circ$", "B. $68^\\circ$", "C. $69^\\circ$", "D. $90^\\circ$"], 2),
    (34, 302, "In the figure, $ACD$, $AFE$ and $BCF$ are straight lines. If $\\triangle ABF \\cong \\triangle DAE$, find $\\angle BAD$.", "A", ["A. $24^\\circ$", "B. $28^\\circ$", "C. $30^\\circ$", "D. $54^\\circ$"], 1),
    (35, 302, "Which of the following pairs of triangles must be congruent?", "D", ["A. $\\triangle PQR$ and $\\triangle XYZ$", "B. $\\triangle ABC$ and $\\triangle LMN$", "C. $\\triangle RST$ and $\\triangle CDE$", "D. $\\triangle FGH$ and $\\triangle UST$"], 4),
    (36, 302, "In the figure, $BA // CD$. Which of the following conditions ensures $\\triangle ABC \\cong \\triangle CDA$?", "B", ["A. $AB = AD$", "B. $AB = CD$", "C. $BC = AD$", "D. $BC = CD$"], 2),
    (37, 302, "In the figure, $PUS$, $QRS$ and $RUT$ are straight lines. $\\angle PQS = \\angle RST = 90^\\circ$, $\\angle QPS = \\angle SRT$ and $PQ = RS$. Which of the following must be true?\nI. $\\triangle PQS \\cong \\triangle RST$\nII. $\\triangle PQS \\cong \\triangle SUT$\nIII. $\\triangle PTU \\cong \\triangle RTS$", "A", ["A. I only", "B. II only", "C. I and III only", "D. II and III only"], 1),
    (38, 302, "In the figure, $BCDE$ is a rectangle with area $288\\text{ cm}^2$. If $\\angle BAE = \\angle FAE$, find $EF$.", "B", ["A. $15\\text{ cm}$", "B. $16\\text{ cm}$", "C. $18\\text{ cm}$", "D. $20\\text{ cm}$"], 2),
    (39, 302, "In the figure, $PQR$ is a right-angled triangle. $S$ and $T$ are points lying on $PR$ and $QR$ respectively such that $TS \\perp PR$, $PS = RS$ and $QT = ST$. Which of the following must be true?\nI. $PT = RT$\nII. $PQ = RS$\nIII. $\\angle PTS = 60^\\circ$", "D", ["A. I and II only", "B. I and III only", "C. II and III only", "D. I, II and III"], 4),
    (40, 303, "In the figure, $EFGH \\cong WXYZ$. Find $x$.", "B", ["A. $24^\\circ$", "B. $25^\\circ$", "C. $78^\\circ$", "D. $80^\\circ$"], 2),
    (41, 303, "Which of the following pentagons is NOT congruent to $ABCDE$?", "C", ["A. $PQRST$", "B. $PQRST$", "C. $PQRST$", "D. $PQRST$"], 3),
]
for qn, pg, stem, ans, opts, corr in rev6_mc:
    cb.add(K, N, qn, pg, f"Rev Ex 6 Q{qn}", "single_choice", stem, ans, options=opts, correct=corr)

cb.add(K, N, 42, 303, "Rev Ex 6 Q42", "short_answer",
       "In the figure, $BC = DE$, $AB // DE$, $\\angle ABC = 44^\\circ$ and $\\angle BCD = 112^\\circ$.\n(a) Find $\\angle CDE$.\n(b) Prove that $\\triangle BCD \\cong \\triangle EDC$.",
       "(a) $112^\\circ$  (b) Proof by $SAS$.")
cb.add(K, N, 43, 303, "Rev Ex 6 Q43", "short_answer",
       "In the figure, $AEF$ is a triangle. $B$ and $D$ are points lying on $AE$ such that $AB = ED$, $\\angle ADF = \\angle EBF$ and $\\angle AFD = \\angle EFB$. $C$ is the mid-point of $BD$.\n(a) Prove that $\\triangle ADF \\cong \\triangle EBF$.\n(b) Suppose that $AB = 12\\text{ cm}$, $BD = 16\\text{ cm}$ and $BF = 17\\text{ cm}$. (i) Find $CF$. (ii) Is $\\angle AFD$ a right angle? Explain your answer.",
       "(a) Proof by $ASA$.  (b) (i) $15\\text{ cm}$  (ii) No")
cb.add(K, N, 44, 303, "Rev Ex 6 Q44", "single_choice",
       "In the figure, $ABCD$ is a rectangle. $AD$ is produced to $E$ such that $\\angle DCE = 28^\\circ$. $F$ is a point lying on $BC$ such that $BF = DE$. If $\\angle CAE = 36^\\circ$, then $\\angle AFE =$",
       "C", options=["A. $62^\\circ$", "B. $80^\\circ$", "C. $82^\\circ$", "D. $118^\\circ$"], correct=3)

# ==================== 06.13 Investigation Task (1 - 3) ====================
N = "06.13 Investigation Task"
K = "inv6"
cb.add(K, N, 1, 304, "Investigation Task Q1", "short_answer",
       "SSSSA (4 sides and 1 angle are equal respectively). Complete the proof that $BCDE$ and $FGHI$ are congruent.",
       "$\\triangle FGH, SAS; FH, corr. sides, \\cong \\triangle s; \\triangle FIH, SSS$")
cb.add(K, N, 2, 304, "Investigation Task Q2", "short_answer",
       "SASAS (3 sides and 2 angles are equal respectively). Complete the proof that $BCDE$ and $FGHI$ are congruent.",
       "$\\triangle FHI, SAS; FH, corr. sides, \\cong \\triangle s; \\angle HFI, corr. \\angle s, \\cong \\triangle s; \\angle GFH; \\triangle FGH, SAS$")
cb.add(K, N, 3, 304, "Investigation Task Q3", "short_answer",
       "From the above, what two conditions can be used to prove the congruence of quadrilaterals?",
       "SSSSA, SASAS")

cb.save("2A Chapter 6")
