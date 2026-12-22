import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder
from crop_3x_tool import set_source, smart_crop_3x, make_verification_sheets

PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "3B", "pages_3x")
FIG_DIR = os.path.join(ROOT, "workspaces", "3B", "ch10", "figures")
VERIFY_DIR = os.path.join(ROOT, "workspaces", "3B", "verify_sheets")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(VERIFY_DIR, exist_ok=True)

set_source(PDF_PATH, PAGES_3X)

# 3x refined figure crops (normalized [x1, y1, x2, y2] in 0..1000)
CROPS = [
    # Review Quiz (p190 = 10.3)
    ("fig_rq1.png", 190, [758, 594, 892, 667]),
    ("fig_rq2.png", 190, [718, 767, 926, 840]),
    # Exercise 10.0 (p191 = 10.4)
    ("fig_ex100_1.png", 191, [118, 198, 322, 282]),
    ("fig_ex100_2.png", 191, [392, 198, 550, 282]),
    ("fig_ex100_3.png", 191, [668, 206, 822, 282]),
    ("fig_ex100_4.png", 191, [118, 322, 266, 408]),
    ("fig_ex100_5.png", 191, [396, 330, 632, 408]),
    ("fig_ex100_6.png", 191, [668, 332, 882, 408]),
    ("fig_ex100_7.png", 191, [118, 424, 322, 502]),
    ("fig_ex100_8.png", 191, [392, 428, 556, 502]),
    ("fig_ex100_9.png", 191, [668, 424, 798, 502]),
    ("fig_ex100_10.png", 191, [118, 570, 334, 642]),
    ("fig_ex100_11.png", 191, [392, 560, 588, 648]),
    ("fig_ex100_12.png", 191, [668, 562, 826, 642]),
    ("fig_ex100_13.png", 191, [726, 692, 876, 780]),
    ("fig_ex100_14.png", 191, [700, 798, 898, 898]),
    # Concept Check 1 (p193 = 10.6)
    ("fig_cc1_1.png", 193, [128, 138, 268, 198]),
    ("fig_cc1_2.png", 193, [540, 138, 680, 198]),
    ("fig_cc1_3.png", 193, [128, 256, 268, 316]),
    ("fig_cc1_4.png", 193, [540, 256, 680, 316]),
    ("fig_cc1_5.png", 193, [680, 376, 902, 448]),
    ("fig_cc1_6.png", 193, [128, 582, 302, 644]),
    ("fig_cc1_7.png", 193, [540, 578, 738, 642]),
    ("fig_cc1_8.png", 193, [128, 720, 326, 800]),
    ("fig_cc1_9.png", 193, [540, 706, 698, 782]),
    # Classwork 10.1-10.5
    ("fig_cw101.png", 194, [724, 186, 922, 276]),
    ("fig_cw102.png", 194, [724, 580, 922, 690]),
    ("fig_cw103.png", 195, [704, 170, 896, 268]),
    ("fig_cw104.png", 197, [704, 172, 898, 286]),
    ("fig_cw105.png", 199, [704, 184, 898, 268]),
    # Consolidation 1 (p199 = 10.12)
    ("fig_cons1_1.png", 199, [694, 594, 910, 694]),
    ("fig_cons1_2.png", 199, [698, 756, 896, 868]),
    # Exercise 10.1 (p200-p203 = 10.13-10.16)
    ("fig_ex101_1.png", 200, [140, 184, 344, 248]),
    ("fig_ex101_2.png", 200, [548, 178, 730, 248]),
    ("fig_ex101_3.png", 200, [140, 312, 298, 378]),
    ("fig_ex101_4.png", 200, [548, 304, 682, 374]),
    ("fig_ex101_5.png", 200, [140, 512, 360, 610]),
    ("fig_ex101_6.png", 200, [548, 516, 774, 610]),
    ("fig_ex101_7.png", 200, [136, 650, 412, 736]),
    ("fig_ex101_8.png", 200, [548, 652, 854, 742]),
    ("fig_ex101_9.png", 200, [136, 772, 376, 870]),
    ("fig_ex101_10.png", 200, [554, 772, 706, 870]),
    ("fig_ex101_11.png", 201, [116, 118, 266, 212]),
    ("fig_ex101_12.png", 201, [530, 126, 766, 212]),
    ("fig_ex101_13.png", 201, [690, 232, 908, 302]),
    ("fig_ex101_14.png", 201, [708, 320, 882, 412]),
    ("fig_ex101_15.png", 201, [720, 434, 862, 540]),
    ("fig_ex101_16.png", 201, [694, 558, 904, 648]),
    ("fig_ex101_17.png", 201, [710, 668, 878, 766]),
    ("fig_ex101_18.png", 201, [710, 782, 882, 868]),
    ("fig_ex101_19.png", 201, [692, 888, 908, 954]),
    ("fig_ex101_20.png", 202, [720, 78, 922, 154]),
    ("fig_ex101_21.png", 202, [734, 178, 906, 264]),
    ("fig_ex101_22.png", 202, [736, 290, 898, 394]),
    ("fig_ex101_23.png", 202, [710, 412, 920, 502]),
    ("fig_ex101_24.png", 202, [720, 536, 920, 622]),
    ("fig_ex101_25.png", 202, [744, 644, 896, 742]),
    ("fig_ex101_26.png", 202, [736, 766, 916, 848]),
    ("fig_ex101_27.png", 202, [740, 864, 908, 958]),
    ("fig_ex101_28.png", 203, [696, 78, 900, 158]),
    ("fig_ex101_29.png", 203, [666, 188, 918, 250]),
    ("fig_ex101_30.png", 203, [686, 298, 908, 360]),
    ("fig_ex101_31.png", 203, [696, 404, 886, 504]),
    ("fig_ex101_32.png", 203, [692, 524, 900, 610]),
    ("fig_ex101_33.png", 203, [698, 636, 900, 708]),
    ("fig_ex101_34.png", 203, [696, 756, 896, 868]),
    # Concept Check 2, Classwork 10.6 (p212 = 10.25)
    ("fig_cc2_1.png", 212, [154, 158, 392, 228]),
    ("fig_cc2_2.png", 212, [564, 158, 764, 228]),
    ("fig_cc2_3.png", 212, [154, 264, 392, 336]),
    ("fig_cc2_4.png", 212, [582, 248, 750, 336]),
    ("fig_cw106.png", 212, [718, 638, 922, 738]),
    # Classwork 10.7, Concept Check 3 (p213 = 10.26)
    ("fig_cw107.png", 213, [706, 268, 894, 394]),
    ("fig_cc3_1.png", 213, [698, 732, 888, 848]),
    # Concept Check 4, Classwork 10.8 (p214 = 10.27)
    ("fig_cc4_1.png", 214, [154, 272, 344, 392]),
    ("fig_cc4_2.png", 214, [564, 286, 764, 392]),
    ("fig_cw108.png", 214, [746, 550, 902, 668]),
    # Consolidation 2, Exercise 10.2 (p215-p218 = 10.28-10.31)
    ("fig_cons2_4.png", 215, [730, 250, 874, 354]),
    ("fig_ex102_1.png", 215, [116, 526, 394, 622]),
    ("fig_ex102_2.png", 215, [530, 524, 732, 624]),
    ("fig_ex102_3.png", 215, [142, 646, 404, 730]),
    ("fig_ex102_4.png", 215, [530, 638, 736, 728]),
    ("fig_ex102_5.png", 215, [118, 746, 356, 864]),
    ("fig_ex102_6.png", 215, [534, 748, 680, 864]),
    ("fig_ex102_7.png", 216, [140, 128, 286, 224]),
    ("fig_ex102_8.png", 216, [546, 128, 706, 218]),
    ("fig_ex102_9.png", 216, [140, 232, 306, 326]),
    ("fig_ex102_10.png", 216, [552, 232, 728, 326]),
    ("fig_ex102_11.png", 216, [136, 378, 294, 480]),
    ("fig_ex102_12.png", 216, [556, 376, 696, 480]),
    ("fig_ex102_13.png", 216, [134, 536, 362, 638]),
    ("fig_ex102_14.png", 216, [554, 540, 728, 638]),
    ("fig_ex102_15.png", 216, [138, 686, 314, 772]),
    ("fig_ex102_16.png", 216, [556, 672, 702, 772]),
    ("fig_ex102_17.png", 216, [142, 844, 314, 926]),
    ("fig_ex102_18.png", 216, [554, 830, 782, 926]),
    ("fig_ex102_22.png", 217, [714, 330, 874, 456]),
    ("fig_ex102_23.png", 217, [714, 466, 874, 586]),
    ("fig_ex102_24.png", 217, [716, 608, 886, 694]),
    ("fig_ex102_25.png", 217, [714, 710, 874, 800]),
    ("fig_ex102_26.png", 217, [696, 814, 888, 910]),
    ("fig_ex102_27.png", 218, [722, 74, 906, 174]),
    ("fig_ex102_28.png", 218, [712, 188, 910, 306]),
    ("fig_ex102_29a.png", 218, [740, 342, 906, 434]),
    ("fig_ex102_29b.png", 218, [716, 452, 942, 570]),
    ("fig_ex102_30.png", 218, [714, 616, 918, 728]),
    # Concept Check 5, Classwork 10.9 (p219 = 10.32)
    ("fig_cc5.png", 219, [458, 412, 646, 530]),
    ("fig_cw109.png", 219, [726, 682, 876, 822]),
    # Exercise 10.3 (p224-p226 = 10.37-10.39)
    ("fig_ex103_1.png", 224, [694, 152, 942, 240]),
    ("fig_ex103_2.png", 224, [720, 256, 912, 370]),
    ("fig_ex103_3.png", 224, [724, 444, 922, 530]),
    ("fig_ex103_5.png", 224, [136, 700, 356, 818]),
    ("fig_ex103_6.png", 224, [416, 704, 632, 818]),
    ("fig_ex103_7.png", 224, [142, 822, 384, 940]),
    ("fig_ex103_12.png", 225, [116, 356, 294, 460]),
    ("fig_ex103_13.png", 225, [392, 348, 520, 462]),
    ("fig_ex103_14.png", 225, [670, 348, 840, 462]),
    ("fig_ex103_16.png", 225, [712, 558, 886, 682]),
    ("fig_ex103_25.png", 226, [698, 194, 944, 336]),
    ("fig_ex103_26.png", 226, [732, 360, 908, 488]),
    # Chapter Quiz (p227-p228 = 10.40-10.41)
    ("fig_cq_a.png", 227, [688, 156, 906, 268]),
    ("fig_cq_b.png", 227, [706, 322, 884, 486]),
    ("fig_cq_8.png", 227, [716, 540, 880, 644]),
    ("fig_cq_9.png", 227, [726, 662, 868, 780]),
    ("fig_cq_11.png", 228, [706, 98, 926, 174]),
    ("fig_cq_12.png", 228, [714, 270, 932, 392]),
    ("fig_cq_13.png", 228, [718, 558, 914, 654]),
    ("fig_cq_14.png", 228, [710, 774, 934, 876]),
    # Revision Exercise 10 (p229-p234 = 10.42-10.47)
    ("fig_rev10_1.png", 229, [712, 174, 882, 276]),
    ("fig_rev10_2.png", 229, [712, 294, 882, 386]),
    ("fig_rev10_3.png", 229, [692, 404, 902, 480]),
    ("fig_rev10_4.png", 229, [712, 526, 886, 634]),
    ("fig_rev10_5.png", 229, [706, 656, 896, 756]),
    ("fig_rev10_6.png", 229, [666, 790, 920, 898]),
    ("fig_rev10_7.png", 230, [714, 74, 936, 166]),
    ("fig_rev10_8.png", 230, [734, 182, 910, 290]),
    ("fig_rev10_9.png", 230, [752, 304, 888, 394]),
    ("fig_rev10_10.png", 230, [716, 430, 928, 548]),
    ("fig_rev10_14.png", 231, [720, 74, 888, 192]),
    ("fig_rev10_15.png", 231, [706, 232, 884, 332]),
    ("fig_rev10_16.png", 231, [680, 352, 914, 466]),
    ("fig_rev10_17.png", 231, [710, 544, 902, 660]),
    ("fig_rev10_18.png", 231, [686, 682, 908, 774]),
    ("fig_rev10_19.png", 231, [700, 790, 876, 888]),
    ("fig_rev10_20.png", 232, [740, 74, 908, 170]),
    ("fig_rev10_21.png", 232, [738, 184, 914, 282]),
    ("fig_rev10_23.png", 232, [310, 444, 514, 576]),
    ("fig_rev10_24.png", 232, [308, 774, 546, 850]),
    ("fig_rev10_25.png", 233, [278, 128, 494, 298]),
    ("fig_rev10_26.png", 233, [284, 600, 492, 730]),
    ("fig_rev10_27.png", 234, [334, 158, 514, 224]),
    ("fig_rev10_28.png", 234, [224, 274, 404, 350]),
    ("fig_rev10_29.png", 234, [344, 534, 512, 616]),
    ("fig_rev10_30.png", 234, [382, 628, 518, 718]),
    ("fig_rev10_31.png", 234, [384, 772, 516, 850]),
    # Investigation Task (p236 = 10.49)
    ("fig_it_2.png", 236, [736, 358, 914, 548]),
    ("fig_it_3.png", 236, [734, 560, 914, 748]),
    # Appendix Concept Check 8-10 (p237-p239 = 10.50-10.52)
    ("fig_cc8_1.png", 237, [736, 642, 910, 760]),
    ("fig_cc8_2.png", 237, [710, 774, 902, 890]),
    ("fig_cc9_1.png", 238, [156, 594, 286, 698]),
    ("fig_cc9_2.png", 238, [430, 594, 570, 698]),
    ("fig_cc9_3.png", 238, [702, 594, 846, 698]),
    ("fig_cc10_1.png", 239, [694, 548, 908, 626]),
    ("fig_cc10_2.png", 239, [678, 642, 914, 756]),
]

if __name__ == "__main__":
    specs_with_info = []
    for fname, page, bbox in CROPS:
        out_path = os.path.join(FIG_DIR, fname)
        info = smart_crop_3x(page, bbox, out_path, pad=18)
        specs_with_info.append({"id": fname, "info": info, "stem": fname})
    make_verification_sheets(specs_with_info, os.path.join(VERIFY_DIR, "verify_ch10"))

cb = ChapterBuilder(
    10,
    "04 Chapter 10 Centres of a Triangle",
    "ch10",
    book_prefix="3B",
    book_name="教图 创新数学【教材 英文版】 3B",
    source_pdf=PDF_PATH,
)

# ==================== 10.01 Review Quiz (1 - 2) ====================
N = "10.01 Review Quiz"
K = "review_quiz"
cb.add(K, N, 1, 190, "Review Quiz 1", "single_choice",
       "In the figure, $BCD$ is a straight line and $AB = AC$. Find $x$.",
       "C",
       options=["$64^\\circ$", "$116^\\circ$", "$122^\\circ$", "$128^\\circ$"],
       correct=3,
       figure=["fig_rq1.png"])
cb.add(K, N, 2, 190, "Review Quiz 2", "single_choice",
       "According to the above figures, which of the following is true?",
       "B",
       options=[
           "$\\triangle ABC \\cong \\triangle DEF$ (RHS)",
           "$\\triangle ABC \\cong \\triangle DEF$ (SAS)",
           "$\\triangle ABC \\cong \\triangle DEF$ (ASA)",
           "$\\triangle ABC \\cong \\triangle DEF$ (ratio of 2 sides, inc. $\\angle$)",
       ],
       correct=2,
       figure=["fig_rq2.png"])

# ==================== 10.02 Exercise 10.0 (1 - 14) ====================
N = "10.02 Exercise 10.0"
K = "ex10_0"
cb.add(K, N, 1, 191, "Ex 10.0 Q1", "short_answer",
       "Find the unknown in the following figure. $BDC$ is a straight line.",
       "$50^\\circ$",
       figure=["fig_ex100_1.png"])
cb.add(K, N, 2, 191, "Ex 10.0 Q2", "short_answer",
       "Find the unknown in the following figure.",
       "$18^\\circ$",
       figure=["fig_ex100_2.png"])
cb.add(K, N, 3, 191, "Ex 10.0 Q3", "short_answer",
       "Find the unknown in the following figure. $ABC$ is a straight line.",
       "$116^\\circ$",
       figure=["fig_ex100_3.png"])
cb.add(K, N, 4, 191, "Ex 10.0 Q4", "short_answer",
       "Find the unknown in the following figure.",
       "$24^\\circ$",
       figure=["fig_ex100_4.png"])
cb.add(K, N, 5, 191, "Ex 10.0 Q5", "short_answer",
       "Find the unknown in the following figure. $ABC$ is a straight line.",
       "$50^\\circ$",
       figure=["fig_ex100_5.png"])
cb.add(K, N, 6, 191, "Ex 10.0 Q6", "short_answer",
       "Find the unknowns in the following figure. $ADB$ and $BEC$ are straight lines.",
       "$x = 25^\\circ$, $y = 100^\\circ$",
       figure=["fig_ex100_6.png"])
cb.add(K, N, 7, 191, "Ex 10.0 Q7", "short_answer",
       "Find the unknown in the following figure.",
       "$36$",
       figure=["fig_ex100_7.png"])
cb.add(K, N, 8, 191, "Ex 10.0 Q8", "short_answer",
       "Find the unknown in the following figure.",
       "$29$",
       figure=["fig_ex100_8.png"])
cb.add(K, N, 9, 191, "Ex 10.0 Q9", "short_answer",
       "Find the unknown in the following figure.",
       "$90^\\circ$",
       figure=["fig_ex100_9.png"])
cb.add(K, N, 10, 191, "Ex 10.0 Q10", "short_answer",
       "In the following figure, $BCD$ is a straight line. Prove that $\\triangle ABC \\cong \\triangle ADC$.",
       "Proof: $AB = AD$ (given), $AC = AC$ (common side), $\\angle ACB = \\angle ACD = 90^\\circ$ (given). Therefore $\\triangle ABC \\cong \\triangle ADC$ (RHS).",
       figure=["fig_ex100_10.png"])
cb.add(K, N, 11, 191, "Ex 10.0 Q11", "short_answer",
       "In the following figure, prove that $\\triangle ABC \\cong \\triangle ADC$.",
       "Proof: $\\angle BAC = \\angle DAC$ (given), $\\angle BCA = \\angle DCA$ (given), $AC = AC$ (common side). Therefore $\\triangle ABC \\cong \\triangle ADC$ (ASA).",
       figure=["fig_ex100_11.png"])
cb.add(K, N, 12, 191, "Ex 10.0 Q12", "short_answer",
       "In the following figure, prove that $\\triangle ABC \\cong \\triangle ADC$.",
       "Proof: $\\angle ABC = \\angle ADC = 90^\\circ$ (given), $\\angle ACB = \\angle ACD$ (given), $AC = AC$ (common side). Therefore $\\triangle ABC \\cong \\triangle ADC$ (AAS).",
       figure=["fig_ex100_12.png"])
cb.add(K, N, 13, 191, "Ex 10.0 Q13", "short_answer",
       "In the figure, $AB = DE$, $BC = EA$, $AB \\perp BC$ and $AE \\perp ED$.\n(a) Prove that $\\triangle ABC \\cong \\triangle DEA$.\n(b) Prove that $\\angle ACD = \\angle ADC$.",
       "(a) Proof: $AB = DE$, $BC = EA$, $\\angle ABC = \\angle DEA = 90^\\circ$, so $\\triangle ABC \\cong \\triangle DEA$ (SAS).\n(b) Proof: $AC = DA$ (corr. sides, $\\cong\\triangle$s), so $\\angle ACD = \\angle ADC$ (base $\\angle$s, isos. $\\triangle$).",
       figure=["fig_ex100_13.png"])
cb.add(K, N, 14, 191, "Ex 10.0 Q14", "short_answer",
       "In the figure, $ADC$, $AEB$ and $BFC$ are straight lines. $AE = CF$, $AD = DC$, $DE \\perp AB$ and $DF \\perp BC$.\n(a) Prove that $\\triangle ADE \\cong \\triangle CDF$.\n(b) Prove that $BE = BF$.",
       "(a) Proof: $\\angle AED = \\angle CFD = 90^\\circ$, $AD = DC$, $AE = CF$, so $\\triangle ADE \\cong \\triangle CDF$ (RHS).\n(b) Proof: $DE = DF$ and $\\angle DAE = \\angle DCF$, hence $BA = BC$ (sides opp. eq. $\\angle$s), so $BE = BA - AE = BC - CF = BF$.",
       figure=["fig_ex100_14.png"])

# ==================== 10.03 Classwork (10.1 - 10.13) ====================
N = "10.03 Classwork"
K = "classwork"
cb.add(K, N, 1, 194, "Classwork 10.1", "short_answer",
       "In the figure, $ADEC$ is a straight line. $BE = CE$. $BD$ is an altitude of $\\triangle ABC$. $BE$ is the angle bisector of $\\angle ABC$. Find $\\angle ABD$.",
       "$20^\\circ$",
       figure=["fig_cw101.png"])
cb.add(K, N, 2, 194, "Classwork 10.2", "short_answer",
       "In the figure, $ADB$, $AFE$, $BEC$ and $CFD$ are straight lines. $AE$ is a median of $\\triangle ABC$. $DE \\perp BC$.\n(a) Prove that $\\triangle BDE \\cong \\triangle CDE$.\n(b) Prove that $\\angle ADC = 2\\angle BCD$.",
       "(a) Proof: $BE = CE$ ($AE$ is a median), $\\angle DEB = \\angle DEC = 90^\\circ$, $DE = DE$ (common side), so $\\triangle BDE \\cong \\triangle CDE$ (SAS).\n(b) Proof: $\\angle DBE = \\angle BCD$ (corr. $\\angle$s, $\\cong\\triangle$s), so $\\angle ADC = \\angle DBE + \\angle BCD = 2\\angle BCD$ (ext. $\\angle$ of $\\triangle$).",
       figure=["fig_cw102.png"])
cb.add(K, N, 3, 195, "Classwork 10.3", "short_answer",
       "In the figure, $AEB$ and $DEFC$ are straight lines. $BD = BF$, $AE = BE$ and $\\angle BAC = \\angle ABC$.\n(a) Prove that $\\triangle ACE \\cong \\triangle BCE$.\n(b) Prove that $AB$ is the perpendicular bisector of $DF$.",
       "(a) Proof: $AC = BC$ (sides opp. eq. $\\angle$s), $AE = BE$, $CE = CE$, so $\\triangle ACE \\cong \\triangle BCE$ (SSS).\n(b) Proof: $\\angle AEC = \\angle BEC = 90^\\circ$, so $BE \\perp DF$. Since $BD = BF$, $\\triangle BDF$ is isosceles, hence $BE$ bisects $DF$, i.e. $AB$ is the perpendicular bisector of $DF$.",
       figure=["fig_cw103.png"])
cb.add(K, N, 4, 197, "Classwork 10.4", "short_answer",
       "In the figure, $BDC$ is a straight line. $AD$ is the angle bisector of $\\angle BAC$. $AC \\perp BC$. Find $CD$.",
       "$3\\text{ cm}$",
       figure=["fig_cw104.png"])
cb.add(K, N, 5, 199, "Classwork 10.5", "short_answer",
       "In the figure, $ADB$ and $BEC$ are straight lines. $DE$ is the perpendicular bisector of $AB$. $AC \\perp BC$. $AC = 24\\text{ cm}$ and $CE = 10\\text{ cm}$.\n(a) Find the area of $\\triangle ABC$.\n(b) Find the perimeter of $\\triangle ABC$, correct to 3 significant figures.",
       "(a) $432\\text{ cm}^2$\n(b) $103\\text{ cm}$",
       figure=["fig_cw105.png"])
cb.add(K, N, 6, 212, "Classwork 10.6", "short_answer",
       "In the figure, $AB = BC$. $I$ is the incentre of $\\triangle ABC$. Find $\\angle ABC$ and $\\angle AIC$.",
       "$\\angle ABC = 110^\\circ$, $\\angle AIC = 145^\\circ$",
       figure=["fig_cw106.png"])
cb.add(K, N, 7, 213, "Classwork 10.7", "short_answer",
       "In the figure, $ADB$, $AHE$, $BEC$ and $CHD$ are straight lines. $H$ is the orthocentre of $\\triangle ABC$. Find $\\angle ABC$.",
       "$60^\\circ$",
       figure=["fig_cw107.png"])
cb.add(K, N, 8, 214, "Classwork 10.8", "short_answer",
       "In the figure, $O$ is the centre of the circle passing through $A$, $B$ and $C$. It is given that $O$ is $5\\text{ cm}$ from $AC$ and $AC = 24\\text{ cm}$. Find the diameter of the circle.",
       "$26\\text{ cm}$",
       figure=["fig_cw108.png"])
cb.add(K, N, 9, 219, "Classwork 10.9", "short_answer",
       "In the figure, $H$ is the orthocentre of $\\triangle ABC$. Find the coordinates of $H$.",
       "$(2, 2)$",
       figure=["fig_cw109.png"])
cb.add(K, N, 10, 220, "Classwork 10.10", "short_answer",
       "The coordinates of the points $A$ and $B$ are $(-2, 2)$ and $(3, 3)$ respectively. If $P(h, -5)$ is the circumcentre of $\\triangle ABC$, find the value of $h$.",
       "$2$")
cb.add(K, N, 11, 221, "Classwork 10.11", "short_answer",
       "The coordinates of the points $A$ and $B$ are $(-3, 0)$ and $(0, 3)$ respectively. Let $C$ be a point lying on the $x$-axis such that the $y$-coordinate of the orthocentre of $\\triangle ABC$ is $4$. Find the coordinates of $C$.",
       "$(4, 0)$")
cb.add(K, N, 12, 222, "Classwork 10.12", "short_answer",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(9, 3)$ and $(4, 8)$ respectively. Find the coordinates of the orthocentre of $\\triangle OAB$.",
       "$(5, 5)$")
cb.add(K, N, 13, 223, "Classwork 10.13", "short_answer",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(0, -8)$ and $(15, 0)$ respectively. Find the coordinates of the incentre of $\\triangle OAB$.",
       "$(3, -3)$")

# ==================== 10.04 Concept Check (CC1 - CC11) ====================
N = "10.04 Concept Check"
K = "concept_check"
# CC1 (p193)
cb.add(K, N, 1, 193, "Concept Check 1 Q1", "single_choice",
       "In the following figure, what kind of special line is $PQ$?",
       "B",
       options=["Altitude", "Angle bisector", "Median", "Perpendicular bisector"],
       correct=2,
       figure=["fig_cc1_1.png"])
cb.add(K, N, 2, 193, "Concept Check 1 Q2", "single_choice",
       "In the following figure, what kind of special line is $PQ$?",
       "C",
       options=["Altitude", "Angle bisector", "Median", "Perpendicular bisector"],
       correct=3,
       figure=["fig_cc1_2.png"])
cb.add(K, N, 3, 193, "Concept Check 1 Q3", "single_choice",
       "In the following figure, what kind of special line is $PQ$?",
       "D",
       options=["Altitude", "Angle bisector", "Median", "Perpendicular bisector"],
       correct=4,
       figure=["fig_cc1_3.png"])
cb.add(K, N, 4, 193, "Concept Check 1 Q4", "single_choice",
       "In the following figure, what kind of special line is $PQ$?",
       "A",
       options=["Altitude", "Angle bisector", "Median", "Perpendicular bisector"],
       correct=1,
       figure=["fig_cc1_4.png"])
cb.add(K, N, 5, 193, "Concept Check 1 Q5", "short_answer",
       "In the figure, $BDC$ is a straight line. $AB = AC$ and $AD \\perp BC$. Determine whether each of the following is true or false.\n(a) $AD$ is the angle bisector of $\\angle BAC$.\n(b) $AD$ is the perpendicular bisector of $BC$.\n(c) $AD$ is a median of $\\triangle ABC$.\n(d) $AD$ is an altitude of $\\triangle ABC$.",
       "(a) True\n(b) True\n(c) True\n(d) True",
       figure=["fig_cc1_5.png"])
cb.add(K, N, 6, 193, "Concept Check 1 Q6", "short_answer",
       "In the following figure, draw the angle bisector of $\\angle BAC$ by using a ruler and a protractor.",
       "Construction: draw the ray from $A$ dividing $\\angle BAC$ into two equal angles.",
       figure=["fig_cc1_6.png"])
cb.add(K, N, 7, 193, "Concept Check 1 Q7", "short_answer",
       "In the following figure, draw the perpendicular bisector of $AB$ by using a ruler and a protractor.",
       "Construction: draw the line perpendicular to $AB$ passing through the mid-point of $AB$.",
       figure=["fig_cc1_7.png"])
cb.add(K, N, 8, 193, "Concept Check 1 Q8", "short_answer",
       "In the following figure, draw the median passing through $B$ by using a ruler and a protractor.",
       "Construction: join vertex $B$ to the mid-point of $AC$.",
       figure=["fig_cc1_8.png"])
cb.add(K, N, 9, 193, "Concept Check 1 Q9", "short_answer",
       "In the following figure, draw the altitude passing through $C$ by using a ruler and a protractor.",
       "Construction: produce $AB$ and draw the perpendicular from $C$ to the extension of $AB$.",
       figure=["fig_cc1_9.png"])
# CC2 (p212)
cb.add(K, N, 10, 212, "Concept Check 2 Q1", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "centroid",
       figure=["fig_cc2_1.png"])
cb.add(K, N, 11, 212, "Concept Check 2 Q2", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "circumcentre",
       figure=["fig_cc2_2.png"])
cb.add(K, N, 12, 212, "Concept Check 2 Q3", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "incentre",
       figure=["fig_cc2_3.png"])
cb.add(K, N, 13, 212, "Concept Check 2 Q4", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "orthocentre",
       figure=["fig_cc2_4.png"])
# CC3 (p213)
cb.add(K, N, 14, 213, "Concept Check 3 Q1", "short_answer",
       "In the figure, $H$ is the orthocentre of $\\triangle ABC$. Write down the size of $\\angle ABH$.",
       "$25^\\circ$",
       figure=["fig_cc3_1.png"])
# CC4 (p214)
cb.add(K, N, 15, 214, "Concept Check 4 Q1", "short_answer",
       "In the following figure, $O$ is the circumcentre of $\\triangle ABC$. Find the unknowns.",
       "$x = 4$, $y = 25^\\circ$",
       figure=["fig_cc4_1.png"])
cb.add(K, N, 16, 214, "Concept Check 4 Q2", "short_answer",
       "In the following figure, $O$ is the circumcentre of $\\triangle ABC$ and $BDC$ is a straight line. Find the unknowns.",
       "$x = 90^\\circ$, $y = 13$",
       figure=["fig_cc4_2.png"])
# CC5 (p219)
cb.add(K, N, 17, 219, "Concept Check 5 Q1", "short_answer",
       "In the figure, $H$ and $P$ are the orthocentre and circumcentre of $\\triangle ABC$ respectively. Write down the $x$-coordinate of $H$.",
       "$-2$",
       figure=["fig_cc5.png"])
cb.add(K, N, 18, 219, "Concept Check 5 Q2", "short_answer",
       "In the figure, $H$ and $P$ are the orthocentre and circumcentre of $\\triangle ABC$ respectively. Write down the $x$-coordinate of $P$.",
       "$1$",
       figure=["fig_cc5.png"])
cb.add(K, N, 19, 219, "Concept Check 5 Q3", "short_answer",
       "In the figure, $H$ and $P$ are the orthocentre and circumcentre of $\\triangle ABC$ respectively. Which side of $\\triangle ABC$ is perpendicular to $AH$?",
       "$BC$",
       figure=["fig_cc5.png"])
cb.add(K, N, 20, 219, "Concept Check 5 Q4", "short_answer",
       "In the figure, $H$ and $P$ are the orthocentre and circumcentre of $\\triangle ABC$ respectively. Find the slope of $AH$.",
       "$-1$",
       figure=["fig_cc5.png"])
cb.add(K, N, 21, 219, "Concept Check 5 Q5", "short_answer",
       "In the figure, $H$ and $P$ are the orthocentre and circumcentre of $\\triangle ABC$ respectively. Find the slope of $PM$, where $M$ is the mid-point of $AB$.",
       "$\\dfrac{1}{7}$",
       figure=["fig_cc5.png"])
# CC6 (p220)
cb.add(K, N, 22, 220, "Concept Check 6 Q1", "short_answer",
       "Consider three points $A(-2, 0)$, $B(5, 0)$ and $C(0, 6)$.\n(a) Sketch $\\triangle ABC$ in the space provided.\n(b) Does $\\triangle ABC$ have a side on a coordinate axis ($x$-axis or $y$-axis)? If it does, write down the side and the coordinate axis.\n(c) Does the orthocentre of $\\triangle ABC$ lie on a coordinate axis? If it does, write down the coordinate axis.\n(d) Mark the orthocentre of $\\triangle ABC$ on the same figure in (a). (No need to find the coordinates of the orthocentre.)",
       "(a) Sketch $\\triangle ABC$ with vertices $A(-2, 0)$, $B(5, 0)$ and $C(0, 6)$.\n(b) Yes, side $AB$ lies on the $x$-axis.\n(c) Yes, $y$-axis.\n(d) Mark the orthocentre on the $y$-axis.")
cb.add(K, N, 23, 220, "Concept Check 6 Q2", "short_answer",
       "Consider three points $A(4, 0)$, $B(4, 2)$ and $C(0, 2)$. Sketch $\\triangle ABC$ in the space provided and find the coordinates of its circumcentre.",
       "$(2, 1)$")
# CC7 (p222)
cb.add(K, N, 24, 222, "Concept Check 7 Q1", "short_answer",
       "The coordinates of the vertices of $\\triangle ABC$ are given. Describe how to find the coordinates of its circumcentre.",
       "Let $(h, k)$ be the circumcentre. Set up two equations using the perpendicular bisectors of two sides (e.g. slope of side $\\times$ slope of segment to mid-point $= -1$), then solve the simultaneous equations for $h$ and $k$.")
cb.add(K, N, 25, 222, "Concept Check 7 Q2", "short_answer",
       "The coordinates of the vertices of $\\triangle ABC$ are given. Describe how to find the coordinates of its orthocentre.",
       "Let $(h, k)$ be the orthocentre. Set up two equations using the altitudes perpendicular to two sides (slope of side $\\times$ slope of altitude $= -1$), then solve the simultaneous equations for $h$ and $k$.")
# CC8 (p237, Appendix)
cb.add(K, N, 26, 237, "Concept Check 8 Q1", "short_answer",
       "In the figure, $AEC$, $AFB$, $AGD$, $BDC$, $BGE$ and $CGF$ are straight lines. $G$ is the centroid of $\\triangle ABC$. The area of $\\triangle AEG$ is $8\\text{ cm}^2$.\n(a) Find the area of $\\triangle CEG$.\n(b) Find the area of $\\triangle ABD$.",
       "(a) $8\\text{ cm}^2$\n(b) $24\\text{ cm}^2$",
       figure=["fig_cc8_1.png"])
cb.add(K, N, 27, 237, "Concept Check 8 Q2", "short_answer",
       "In the figure, $AEC$, $AFB$, $AGD$, $BDC$, $BGE$ and $CGF$ are straight lines. $G$ is the centroid of $\\triangle ABC$. The area of $\\triangle ABC$ is $42\\text{ cm}^2$.\n(a) Find the area of $\\triangle ABD$.\n(b) Find the area of $\\triangle ABG$.",
       "(a) $21\\text{ cm}^2$\n(b) $14\\text{ cm}^2$",
       figure=["fig_cc8_2.png"])
# CC9 (p238, Appendix)
cb.add(K, N, 28, 238, "Concept Check 9 Q1", "short_answer",
       "In the following figure, find the coordinates of the centroid of $\\triangle ABC$.",
       "$(2, -4)$",
       figure=["fig_cc9_1.png"])
cb.add(K, N, 29, 238, "Concept Check 9 Q2", "short_answer",
       "In the following figure, find the coordinates of the centroid of $\\triangle ABC$.",
       "$(2, -3)$",
       figure=["fig_cc9_2.png"])
cb.add(K, N, 30, 238, "Concept Check 9 Q3", "short_answer",
       "In the following figure, find the coordinates of the centroid of $\\triangle ABC$.",
       "$(-3, 4)$",
       figure=["fig_cc9_3.png"])
cb.add(K, N, 31, 238, "Concept Check 9 Q4", "short_answer",
       "If $G(-2, 0)$ is the centroid of $\\triangle ABC$, where the coordinates of $B$ and $C$ are $(3, -2)$ and $(-11, -3)$ respectively, find the coordinates of $A$.",
       "$(2, 5)$")
# CC10 (p239, Appendix)
cb.add(K, N, 32, 239, "Concept Check 10 Q1", "short_answer",
       "In the figure, $BDC$ is a straight line. $\\angle BAD = \\angle CAD$. If the perimeter of $\\triangle ABC$ is $63\\text{ cm}$, find $BD$.",
       "$12\\text{ cm}$",
       figure=["fig_cc10_1.png"])
cb.add(K, N, 33, 239, "Concept Check 10 Q2", "short_answer",
       "In the figure, $O$ is the origin. $APB$ is a straight line. $OP$ is the angle bisector of $\\angle AOB$.\n(a) Find $AP : BP$.\n(b) Find the coordinates of $P$.",
       "(a) $2 : 3$\n(b) $(6, 6)$",
       figure=["fig_cc10_2.png"])
# CC11 (p240, Appendix)
cb.add(K, N, 34, 240, "Concept Check 11 Q1", "short_answer",
       "Find the coordinates of the incentre of $\\triangle ABC$, where $A(0, 0)$, $B(0, 12)$, $C(5, 12)$. Give the answer correct to 3 significant figures if necessary.",
       "$(2, 10)$")
cb.add(K, N, 35, 240, "Concept Check 11 Q2", "short_answer",
       "Find the coordinates of the incentre of $\\triangle ABC$, where $A(15, 0)$, $B(-6, 0)$, $C(0, 8)$. Give the answer correct to 3 significant figures if necessary.",
       "$(1.25, 3.5)$")
cb.add(K, N, 36, 240, "Concept Check 11 Q3", "short_answer",
       "Find the coordinates of the incentre of $\\triangle ABC$, where $A(6, 0)$, $B(-6, -5)$, $C(0, 8)$. Give the answer correct to 3 significant figures if necessary.",
       "$(0.391, 0.859)$")

# ==================== 10.05 Consolidation (Cons 1 - Cons 3) ====================
N = "10.05 Consolidation"
K = "consolidation"
cb.add(K, N, 1, 199, "Consolidation 1 Q1", "short_answer",
       "In the figure, $ADC$ and $BEC$ are straight lines. $AE = CE$.\n(a) Find $\\angle BAE$.\n(b) Determine whether each of the following is true or false.\n(i) $AE$ is the angle bisector of $\\angle BAC$.\n(ii) $AE$ is a median of $\\triangle ABC$.\n(iii) $DE$ is the perpendicular bisector of $BC$.\n(iv) $AB$ is an altitude of $\\triangle ABC$.",
       "(a) $40^\\circ$\n(b) (i) False  (ii) True  (iii) False  (iv) True",
       figure=["fig_cons1_1.png"])
cb.add(K, N, 2, 199, "Consolidation 1 Q2", "short_answer",
       "In the figure, $ADC$, $AFB$, $BEC$, $BGD$, $CHGF$ and $DHE$ are straight lines. $BD$ and $CF$ are two altitudes of $\\triangle ABC$. $DE$ is the perpendicular bisector of $BC$. $\\angle BCF = 30^\\circ$.\n(a) Find $\\angle CBD$.\n(b) Find $\\angle BAC$.",
       "(a) $30^\\circ$\n(b) $60^\\circ$",
       figure=["fig_cons1_2.png"])
cb.add(K, N, 3, 215, "Consolidation 2 Q1", "single_choice",
       "Determine whether the following statement is true or false: The centroid of a triangle must lie inside the triangle.",
       "True",
       options=["True", "False"],
       correct=1)
cb.add(K, N, 4, 215, "Consolidation 2 Q2", "single_choice",
       "Determine whether the following statement is true or false: If $I$ is the incentre of $\\triangle ABC$, then $AI = BI = CI$.",
       "False",
       options=["True", "False"],
       correct=2)
cb.add(K, N, 5, 215, "Consolidation 2 Q3", "single_choice",
       "Determine whether the following statement is true or false: In $\\triangle ABC$, if $AB = BC$, then the four centres of $\\triangle ABC$ and the point $B$ are collinear.",
       "True",
       options=["True", "False"],
       correct=1)
cb.add(K, N, 6, 215, "Consolidation 2 Q4", "short_answer",
       "In the figure, $AEC$, $AHD$, $BDC$ and $BHE$ are straight lines. $H$ is the orthocentre of $\\triangle ABC$.\n(a) Find $x$.\n(b) Prove that $\\triangle AEH \\sim \\triangle ADC$.\n(c) Is $BE$ the perpendicular bisector of $AC$? Explain your answer.",
       "(a) $10$\n(b) Proof: $\\angle AEH = \\angle ADC = 90^\\circ$ and $\\angle EAH = \\angle DAC$ (common angle), so $\\triangle AEH \\sim \\triangle ADC$ (AA).\n(c) No",
       figure=["fig_cons2_4.png"])
cb.add(K, N, 7, 223, "Consolidation 3 Q1", "short_answer",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(25, 0)$ and $(16, 12)$ respectively.\n(a) Is $\\triangle OAB$ a right-angled triangle? Explain your answer.\n(b) Find the coordinates of each of the following centres of $\\triangle OAB$.\n(i) Orthocentre\n(ii) Circumcentre\n(iii) Incentre",
       "(a) Yes\n(b) (i) $(16, 12)$  (ii) $(12.5, 0)$  (iii) $(15, 5)$")

# ==================== 10.06 Exercise 10.1 (1 - 34) ====================
N = "10.06 Exercise 10.1"
K = "ex10_1"
cb.add(K, N, 1, 200, "Ex 10.1 Q1", "single_choice",
       "In the following figure, what kind of special line is $PQ$?",
       "A",
       options=["Altitude", "Angle bisector", "Median", "Perpendicular bisector"],
       correct=1,
       figure=["fig_ex101_1.png"])
cb.add(K, N, 2, 200, "Ex 10.1 Q2", "single_choice",
       "In the following figure, what kind of special line is $PQ$?",
       "C",
       options=["Altitude", "Angle bisector", "Median", "Perpendicular bisector"],
       correct=3,
       figure=["fig_ex101_2.png"])
cb.add(K, N, 3, 200, "Ex 10.1 Q3", "single_choice",
       "In the following figure, what kind of special line is $PQ$?",
       "B",
       options=["Altitude", "Angle bisector", "Median", "Perpendicular bisector"],
       correct=2,
       figure=["fig_ex101_3.png"])
cb.add(K, N, 4, 200, "Ex 10.1 Q4", "single_choice",
       "In the following figure, what kind of special line is $PQ$?",
       "D",
       options=["Altitude", "Angle bisector", "Median", "Perpendicular bisector"],
       correct=4,
       figure=["fig_ex101_4.png"])
cb.add(K, N, 5, 200, "Ex 10.1 Q5", "short_answer",
       "In the figure, $BDC$ is a straight line and $AD$ is a median of $\\triangle ABC$. Find the unknown.",
       "$2$",
       figure=["fig_ex101_5.png"])
cb.add(K, N, 6, 200, "Ex 10.1 Q6", "short_answer",
       "In the figure, $BDC$ is a straight line and $AD$ is the angle bisector of $\\angle BAC$. Find the unknowns.",
       "$x = 40^\\circ$, $y = 70^\\circ$",
       figure=["fig_ex101_6.png"])
cb.add(K, N, 7, 200, "Ex 10.1 Q7", "short_answer",
       "In the figure, $BDC$ is a straight line and $AD$ is the angle bisector of $\\angle BAC$. Find the unknown.",
       "$55^\\circ$",
       figure=["fig_ex101_7.png"])
cb.add(K, N, 8, 200, "Ex 10.1 Q8", "short_answer",
       "In the figure, $BDC$ is a straight line and $AD$ is the angle bisector of $\\angle BAC$. Find the unknown.",
       "$108^\\circ$",
       figure=["fig_ex101_8.png"])
cb.add(K, N, 9, 200, "Ex 10.1 Q9", "short_answer",
       "In the figure, $BDC$ is a straight line and $AD$ is an altitude of $\\triangle ABC$. Find the unknowns.",
       "$x = 45^\\circ$, $y = 40^\\circ$",
       figure=["fig_ex101_9.png"])
cb.add(K, N, 10, 200, "Ex 10.1 Q10", "short_answer",
       "In the figure, $BDC$ is a straight line and $AC$ is an altitude of $\\triangle ABD$. Find the unknown.",
       "$30^\\circ$",
       figure=["fig_ex101_10.png"])
cb.add(K, N, 11, 201, "Ex 10.1 Q11", "short_answer",
       "In the figure, $APC$ and $BQC$ are straight lines. $PQ$ is the perpendicular bisector of $BC$. Find the unknowns.",
       "$x = 4$, $y = 5$",
       figure=["fig_ex101_11.png"])
cb.add(K, N, 12, 201, "Ex 10.1 Q12", "short_answer",
       "In the figure, $APC$ and $BQC$ are straight lines. $PQ$ is the perpendicular bisector of $BC$. Find the unknowns.",
       "$x = 50^\\circ$, $y = 60^\\circ$",
       figure=["fig_ex101_12.png"])
cb.add(K, N, 13, 201, "Ex 10.1 Q13", "short_answer",
       "In the figure, $BDEC$ is a straight line. $AD$ is an altitude of $\\triangle ABC$. $AE$ is the angle bisector of $\\angle BAC$. Find $\\angle ACB$.",
       "$20^\\circ$",
       figure=["fig_ex101_13.png"])
cb.add(K, N, 14, 201, "Ex 10.1 Q14", "short_answer",
       "In the figure, $AEC$, $AFD$, $BDC$ and $BFE$ are straight lines. $AD$ is an altitude of $\\triangle ABC$. $BE$ is the angle bisector of $\\angle ABC$.\n(a) Find $\\angle ACB$.\n(b) Find $\\angle BAD$.",
       "(a) $65^\\circ$\n(b) $40^\\circ$",
       figure=["fig_ex101_14.png"])
cb.add(K, N, 15, 201, "Ex 10.1 Q15", "short_answer",
       "In the figure, $AEB$, $AFD$, $BDC$ and $CFE$ are straight lines. $AD$ and $CE$ are two altitudes of $\\triangle ABC$. Find $\\angle CAD$.",
       "$32^\\circ$",
       figure=["fig_ex101_15.png"])
cb.add(K, N, 16, 201, "Ex 10.1 Q16", "short_answer",
       "In the figure, $ADC$ is a straight line. $BD$ is the angle bisector of $\\angle ABC$. $AB = AC$.\n(a) Find $x$.\n(b) Find $y$.",
       "(a) $23^\\circ$\n(b) $88^\\circ$",
       figure=["fig_ex101_16.png"])
cb.add(K, N, 17, 201, "Ex 10.1 Q17", "short_answer",
       "In the figure, $ANM$ and $BMC$ are straight lines. $AM$ is a median of $\\triangle ABC$. $CN$ is a median of $\\triangle ACM$. Find the ratio of the area of $\\triangle ACN$ to the area of $\\triangle ABC$.",
       "$1 : 4$",
       figure=["fig_ex101_17.png"])
cb.add(K, N, 18, 201, "Ex 10.1 Q18", "short_answer",
       "In the figure, $BDC$ is a straight line. $AD$ is the angle bisector of $\\angle BAC$. Prove that $AD = CD$.",
       "Proof: $\\angle BAC = 180^\\circ - 54^\\circ - 42^\\circ = 84^\\circ$, so $\\angle CAD = 42^\\circ = \\angle ACD$. Hence $AD = CD$ (sides opp. eq. $\\angle$s).",
       figure=["fig_ex101_18.png"])
cb.add(K, N, 19, 201, "Ex 10.1 Q19", "short_answer",
       "In the figure, $BCD$ is a straight line. $AC$ is a median of $\\triangle ABD$. Prove that $AB$ is an altitude of $\\triangle ACD$.",
       "Proof: $CD = BC = 12\\text{ cm}$, so $BD = 24\\text{ cm}$. Since $AB^2 + BD^2 = 7^2 + 24^2 = 625 = 25^2 = AD^2$, $\\angle ABD = 90^\\circ$ (converse of Pyth. theorem). Hence $AB$ is an altitude of $\\triangle ACD$.",
       figure=["fig_ex101_19.png"])
cb.add(K, N, 20, 202, "Ex 10.1 Q20", "short_answer",
       "In the figure, $AQB$ is a straight line. If $PQ$ is the perpendicular bisector of $AB$, prove that $\\angle ABP = \\angle BAP$.",
       "Proof: $AP = BP$ (property of $\\perp$ bisector), so $\\angle ABP = \\angle BAP$ (base $\\angle$s, isos. $\\triangle$).",
       figure=["fig_ex101_20.png"])
cb.add(K, N, 21, 202, "Ex 10.1 Q21", "short_answer",
       "In the figure, $\\angle BAD = \\angle BCD = 90^\\circ$. If $BD$ is the angle bisector of $\\angle ABC$, prove that $AB = CB$.",
       "Proof: In $\\triangle ABD$ and $\\triangle CBD$, $\\angle ABD = \\angle CBD$, $\\angle BAD = \\angle BCD = 90^\\circ$, $BD = BD$, so $\\triangle ABD \\cong \\triangle CBD$ (AAS). Hence $AB = CB$ (corr. sides, $\\cong\\triangle$s).",
       figure=["fig_ex101_21.png"])
cb.add(K, N, 22, 202, "Ex 10.1 Q22", "short_answer",
       "In the figure, $ADB$, $AEC$, $BFC$, $BGE$, $CHGD$ and $EHF$ are straight lines. $EF$ is the perpendicular bisector of $BC$. $CD$ is the angle bisector of $\\angle ACB$.\n(a) Find $\\angle ABE$.\n(b) Find $\\angle DGE$.",
       "(a) $20^\\circ$\n(b) $67.5^\\circ$",
       figure=["fig_ex101_22.png"])
cb.add(K, N, 23, 202, "Ex 10.1 Q23", "short_answer",
       "In the figure, $ABC$ and $AED$ are straight lines. $BE$ is the perpendicular bisector of $AD$. $AC$ is an altitude of $\\triangle ACD$.\n(a) Find $AB$.\n(b) (i) Prove that $\\triangle ABE \\sim \\triangle ADC$.\n(ii) Find $BC$.",
       "(a) $15\\text{ cm}$\n(b) (i) Proof: $\\angle AEB = \\angle ACD = 90^\\circ$ and $\\angle BAE = \\angle DAC$ (common angle), so $\\triangle ABE \\sim \\triangle ADC$ (AA).\n(ii) $4.2\\text{ cm}$",
       figure=["fig_ex101_23.png"])
cb.add(K, N, 24, 202, "Ex 10.1 Q24", "short_answer",
       "In the figure, $AEB$, $AFD$, $BDC$ and $CFE$ are straight lines. $CE$ is the angle bisector of $\\angle ACB$. $AE = AF$. Prove that $\\angle CAD = \\angle CBE$.",
       "Proof: $\\angle AEF = \\angle AFE$ (base $\\angle$s, isos. $\\triangle$), so $\\angle CAD = 180^\\circ - 2\\angle AFE$ and using $\\triangle CEB$ and $\\angle ACE = \\angle BCE$ yields $\\angle CAD = \\angle CBE$.",
       figure=["fig_ex101_24.png"])
cb.add(K, N, 25, 202, "Ex 10.1 Q25", "short_answer",
       "In the figure, $AMC$ and $BNC$ are straight lines. $MN$ is a median of $\\triangle BCM$. $BM$ is the angle bisector of $\\angle ABC$.\n(a) Prove that $BN = MN = CN$.\n(b) Prove that $BM$ is an altitude of $\\triangle ABC$.",
       "(a) Proof: $BN = CN$ ($MN$ is a median). Using the equal angles given by the bisector and marks, $MN = BN$, so $BN = MN = CN$.\n(b) Proof: Since $BN = MN = CN$, $\\angle BMC = 90^\\circ$, hence $BM \\perp AC$, so $BM$ is an altitude of $\\triangle ABC$.",
       figure=["fig_ex101_25.png"])
cb.add(K, N, 26, 202, "Ex 10.1 Q26", "short_answer",
       "In the figure, $BDC$ is a straight line. $BA = BC$. The perimeter of $\\triangle ABC$ is $40\\text{ cm}$. If $AB + BD = 18\\text{ cm}$ and $BC + AC = 28\\text{ cm}$, prove that $AD$ is a median of $\\triangle ABC$.",
       "Proof: $BA = BC$ and $2BC + AC = 40$ with $BC + AC = 28$ gives $BC = 12\\text{ cm}$ and $AC = 16\\text{ cm}$. Then $AB = 12\\text{ cm}$, so $BD = 18 - 12 = 6\\text{ cm} = \\dfrac{1}{2}BC$, i.e. $BD = CD$. Hence $AD$ is a median of $\\triangle ABC$.",
       figure=["fig_ex101_26.png"])
cb.add(K, N, 27, 202, "Ex 10.1 Q27", "short_answer",
       "In the figure, $BFC$ is a straight line. $AF$ is the angle bisector of $\\angle BAC$. $D$ and $E$ are the feet of the perpendiculars from $F$ to $AB$ and $AC$ respectively. Prove that $\\triangle ABC$ is an isosceles triangle.",
       "Proof: $FD = FE$ (property of $\\angle$ bisector). In $\\triangle BFD$ and $\\triangle CFE$, $\\angle BDF = \\angle CEF = 90^\\circ$, $FD = FE$, and given equal angles/sides give $\\angle B = \\angle C$, so $AB = AC$. Hence $\\triangle ABC$ is an isosceles triangle.",
       figure=["fig_ex101_27.png"])
cb.add(K, N, 28, 203, "Ex 10.1 Q28", "short_answer",
       "In the figure, $BDC$ is a straight line. $AD$ is the angle bisector of $\\angle BAC$. $AC \\perp BC$.\n(a) Find $BC$.\n(b) Find the area of $\\triangle ABD$.",
       "(a) $15\\text{ cm}$\n(b) $40.8\\text{ cm}^2$",
       figure=["fig_ex101_28.png"])
cb.add(K, N, 29, 203, "Ex 10.1 Q29", "short_answer",
       "In the figure, $AEC$ and $BDC$ are straight lines. $BE$ is the angle bisector of $\\angle ABC$. $DE$ is an altitude of $\\triangle BCE$. It is given that $AB = 15\\text{ cm}$, $BC = 20\\text{ cm}$ and the area of $\\triangle BCE$ is $24\\text{ cm}^2$.\n(a) Find the distance of $E$ from $AB$.\n(b) Find the distance of $A$ from $BC$.",
       "(a) $2.4\\text{ cm}$\n(b) $4.2\\text{ cm}$",
       figure=["fig_ex101_29.png"])
cb.add(K, N, 30, 203, "Ex 10.1 Q30", "short_answer",
       "In the figure, $ADC$ and $BEC$ are straight lines. $DE$ is the perpendicular bisector of $AC$. $AB \\perp BC$. $BC = 48\\text{ cm}$ and $CD = 25\\text{ cm}$.\n(a) Find $AB$.\n(b) Find the perimeter of $\\triangle ABE$.",
       "(a) $14\\text{ cm}$\n(b) $62\\text{ cm}$",
       figure=["fig_ex101_30.png"])
cb.add(K, N, 31, 203, "Ex 10.1 Q31", "short_answer",
       "In the figure, $APB$ and $AQC$ are straight lines. $PQ$ is the perpendicular bisector of $AB$. $AB = AC$, $BP = 4\\text{ cm}$ and $PQ = 3\\text{ cm}$.\n(a) Find $QC$.\n(b) Find the ratio of the area of $\\triangle APQ$ to the area of $\\triangle BCQ$.",
       "(a) $3\\text{ cm}$\n(b) $1 : 1$",
       figure=["fig_ex101_31.png"])
cb.add(K, N, 32, 203, "Ex 10.1 Q32", "short_answer",
       "In the figure, $ADC$ and $BEC$ are straight lines. $DE$ is the perpendicular bisector of $BC$. $\\angle BAC = 90^\\circ$ and $AB = BE$.\n(a) Prove that $BD$ is the angle bisector of $\\angle ABC$.\n(b) Find $\\angle ACB$.",
       "(a) Proof: In $\\triangle ABD$ and $\\triangle EBD$, $AB = BE$ (given), $\\angle BAD = \\angle BED = 90^\\circ$, $BD = BD$ (common side), so $\\triangle ABD \\cong \\triangle EBD$ (RHS). Hence $\\angle ABD = \\angle EBD$.\n(b) $30^\\circ$",
       figure=["fig_ex101_32.png"])
cb.add(K, N, 33, 203, "Ex 10.1 Q33", "short_answer",
       "In the figure, $AEB$ and $BDC$ are straight lines. $AD$ is the angle bisector of $\\angle BAC$. $DE$ is a median of $\\triangle ABD$.\n(a) Find $\\angle BAD$.\n(b) Prove that $DE$ is the perpendicular bisector of $AB$.",
       "(a) $50^\\circ$\n(b) Proof: $\\angle ABD = \\angle BAD = 50^\\circ$, so $AD = BD$ (sides opp. eq. $\\angle$s). Since $DE$ is a median of isosceles $\\triangle ABD$, $DE \\perp AB$, so $DE$ is the perpendicular bisector of $AB$.",
       figure=["fig_ex101_33.png"])
cb.add(K, N, 34, 203, "Ex 10.1 Q34", "short_answer",
       "In the figure, $AEC$ and $BED$ are straight lines. $\\angle BAC = \\angle BCD = 90^\\circ$.\n(a) Prove that $\\triangle BCE$ is an isosceles triangle.\n(b) Find $BE$.\n(c) Kelly claims that $CE$ is a median of $\\triangle BCD$. Do you agree? Explain your answer.",
       "(a) Proof: $\\triangle ABC \\cong \\triangle DCB$ (SAS or RHS), so $\\angle EBC = \\angle ECB$, hence $BE = CE$.\n(b) $12.5\\text{ cm}$\n(c) Yes",
       figure=["fig_ex101_34.png"])

# ==================== 10.07 Exercise 10.2 (1 - 30) ====================
N = "10.07 Exercise 10.2"
K = "ex10_2"
cb.add(K, N, 1, 215, "Ex 10.2 Q1", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "circumcentre",
       figure=["fig_ex102_1.png"])
cb.add(K, N, 2, 215, "Ex 10.2 Q2", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "orthocentre",
       figure=["fig_ex102_2.png"])
cb.add(K, N, 3, 215, "Ex 10.2 Q3", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "centroid",
       figure=["fig_ex102_3.png"])
cb.add(K, N, 4, 215, "Ex 10.2 Q4", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "incentre",
       figure=["fig_ex102_4.png"])
cb.add(K, N, 5, 215, "Ex 10.2 Q5", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "incentre",
       figure=["fig_ex102_5.png"])
cb.add(K, N, 6, 215, "Ex 10.2 Q6", "short_answer",
       "In the following figure, determine whether $P$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "circumcentre",
       figure=["fig_ex102_6.png"])
cb.add(K, N, 7, 216, "Ex 10.2 Q7", "short_answer",
       "In the figure, $I$ is the incentre of $\\triangle ABC$. Find the unknown.",
       "$30^\\circ$",
       figure=["fig_ex102_7.png"])
cb.add(K, N, 8, 216, "Ex 10.2 Q8", "short_answer",
       "In the figure, $I$ is the incentre of $\\triangle ABC$. Find the unknowns.",
       "$x = 40^\\circ$, $y = 120^\\circ$",
       figure=["fig_ex102_8.png"])
cb.add(K, N, 9, 216, "Ex 10.2 Q9", "short_answer",
       "In the figure, $I$ is the incentre of $\\triangle ABC$. Find the unknown.",
       "$34^\\circ$",
       figure=["fig_ex102_9.png"])
cb.add(K, N, 10, 216, "Ex 10.2 Q10", "short_answer",
       "In the figure, $I$ is the incentre of $\\triangle ABC$. Find the unknown.",
       "$125^\\circ$",
       figure=["fig_ex102_10.png"])
cb.add(K, N, 11, 216, "Ex 10.2 Q11", "short_answer",
       "In the figure, $H$ is the orthocentre of $\\triangle ABC$. $AHP$, $AQC$, $BHQ$ and $BPC$ are straight lines. Find the unknowns.",
       "$x = 40^\\circ$, $y = 25^\\circ$",
       figure=["fig_ex102_11.png"])
cb.add(K, N, 12, 216, "Ex 10.2 Q12", "short_answer",
       "In the figure, $H$ is the orthocentre of $\\triangle ABC$. $AHP$ and $BPC$ are straight lines. Find the unknowns.",
       "$x = 25^\\circ$, $y = 30^\\circ$",
       figure=["fig_ex102_12.png"])
cb.add(K, N, 13, 216, "Ex 10.2 Q13", "short_answer",
       "In the figure, $O$ is the circumcentre of $\\triangle ABC$. $BMC$ is a straight line. Find the unknowns.",
       "$x = 90^\\circ$, $y = 20^\\circ$, $z = 70^\\circ$",
       figure=["fig_ex102_13.png"])
cb.add(K, N, 14, 216, "Ex 10.2 Q14", "short_answer",
       "In the figure, $O$ is the circumcentre of $\\triangle ABC$. $AMB$ and $ANC$ are straight lines. Find the unknown.",
       "$70^\\circ$",
       figure=["fig_ex102_14.png"])
cb.add(K, N, 15, 216, "Ex 10.2 Q15", "short_answer",
       "In the figure, $O$ is the circumcentre of $\\triangle ABC$. $BMC$ is a straight line. Find the unknown.",
       "$24$",
       figure=["fig_ex102_15.png"])
cb.add(K, N, 16, 216, "Ex 10.2 Q16", "short_answer",
       "In the figure, $O$ is the circumcentre of $\\triangle ABC$. $BMC$ is a straight line. Find the unknowns.",
       "$x = 17$, $y = 20^\\circ$, $z = 40^\\circ$",
       figure=["fig_ex102_16.png"])
cb.add(K, N, 17, 216, "Ex 10.2 Q17", "short_answer",
       "In the figure, $G$ is the centroid of $\\triangle ABC$. $AGM$ and $BMC$ are straight lines. Find the unknown.",
       "$4$",
       figure=["fig_ex102_17.png"])
cb.add(K, N, 18, 216, "Ex 10.2 Q18", "short_answer",
       "In the figure, $G$ is the centroid of $\\triangle ABC$. $AGM$, $ANB$, $BMC$ and $CGN$ are straight lines. Find the unknowns.",
       "$x = 5$, $y = 4$",
       figure=["fig_ex102_18.png"])
cb.add(K, N, 19, 217, "Ex 10.2 Q19", "short_answer",
       "If the point $A$ is the orthocentre of $\\triangle ABC$, find $\\angle BAC$.",
       "$90^\\circ$")
cb.add(K, N, 20, 217, "Ex 10.2 Q20", "short_answer",
       "Consider $\\triangle ABC$, where $\\angle C = 90^\\circ$.\n(a) Which side is the hypotenuse of $\\triangle ABC$?\n(b) Let $M$ be the mid-point of the hypotenuse of $\\triangle ABC$. Determine whether $M$ is the incentre, circumcentre, centroid or orthocentre of $\\triangle ABC$.",
       "(a) $AB$\n(b) circumcentre")
cb.add(K, N, 21, 217, "Ex 10.2 Q21", "short_answer",
       "In $\\triangle ABC$, $AB = 16\\text{ cm}$, $BC = 30\\text{ cm}$ and $AC = 34\\text{ cm}$.\n(a) Is $\\triangle ABC$ a right-angled triangle? Explain your answer.\n(b) Find the radius of the circle passing through $A$, $B$ and $C$.",
       "(a) Yes\n(b) $17\\text{ cm}$")
cb.add(K, N, 22, 217, "Ex 10.2 Q22", "short_answer",
       "In the figure, $O$ is the centre of the circle passing through $A$, $B$ and $C$. It is given that the radius of the circle is $10\\text{ cm}$ and $O$ is $6\\text{ cm}$ from $AB$. Find $AB$.",
       "$16\\text{ cm}$",
       figure=["fig_ex102_22.png"])
cb.add(K, N, 23, 217, "Ex 10.2 Q23", "short_answer",
       "In the figure, $O$ is the centre of the circle passing through $A$, $B$ and $C$. It is given that $AC = 24\\text{ cm}$ and $O$ is $16\\text{ cm}$ from $AC$.\n(a) Find the radius of the circle.\n(b) If $AB = 38.4\\text{ cm}$, find the distance of $O$ from $AB$.",
       "(a) $20\\text{ cm}$\n(b) $5.6\\text{ cm}$",
       figure=["fig_ex102_23.png"])
cb.add(K, N, 24, 217, "Ex 10.2 Q24", "short_answer",
       "In the figure, $M$ is the mid-point of $QR$. $QCP$ is a straight line. If $C$ is the circumcentre of $\\triangle PQR$, prove that $PR \\perp QR$.",
       "Proof: Since $C$ is the circumcentre, $CM$ is the perpendicular bisector of $QR$, so $\\angle CMQ = 90^\\circ$. Also $C$ is the mid-point of $PQ$ (as $CP = CQ = CR$ and $QCP$ is straight). By mid-point theorem, $CM // PR$, hence $\\angle PRQ = \\angle CMQ = 90^\\circ$, i.e. $PR \\perp QR$.",
       figure=["fig_ex102_24.png"])
cb.add(K, N, 25, 217, "Ex 10.2 Q25", "short_answer",
       "In the figure, $AEC$, $AHD$, $BDC$ and $BHE$ are straight lines. $H$ is the orthocentre of $\\triangle ABC$.\n(a) Prove that $\\triangle ACD \\sim \\triangle BCE$.\n(b) How many triangles are similar to $\\triangle ACD$?",
       "(a) Proof: $\\angle ADC = \\angle BEC = 90^\\circ$ and $\\angle ACD = \\angle BCE$ (common angle), so $\\triangle ACD \\sim \\triangle BCE$ (AA).\n(b) $3$",
       figure=["fig_ex102_25.png"])
cb.add(K, N, 26, 217, "Ex 10.2 Q26", "short_answer",
       "In the figure, $M$ and $N$ are the points lying on $DE$ and $DF$ respectively such that $DM = ME = DN = NF$. $P$ is the circumcentre of $\\triangle DEF$.\n(a) Prove that $PM = PN$.\n(b) Prove that $DP$ is the angle bisector of $\\angle EDF$.",
       "(a) Proof: $PM \\perp DE$, $PN \\perp DF$, $PD = PE = PF$ (circumcentre). By RHS in $\\triangle PDM$ and $\\triangle PDN$, $PM = PN$.\n(b) Proof: From $\\triangle PDM \\cong \\triangle PDN$ (RHS), $\\angle PDM = \\angle PDN$, so $DP$ is the angle bisector of $\\angle EDF$.",
       figure=["fig_ex102_26.png"])
cb.add(K, N, 27, 218, "Ex 10.2 Q27", "short_answer",
       "In the figure, $G$ and $I$ are the centroid and the incentre of $\\triangle ABC$ respectively. $AGI$ is a straight line. Prove that $AB = AC$.",
       "Proof: Extend $AI$ to meet $BC$ at $M$. Since $G$ lies on $AM$, $AM$ is a median ($BM = CM$). Since $I$ lies on $AM$, $AM$ is the angle bisector of $\\angle BAC$. By angle bisector theorem (or congruence/symmetry), $AB = AC$.",
       figure=["fig_ex102_27.png"])
cb.add(K, N, 28, 218, "Ex 10.2 Q28", "short_answer",
       "The figure shows $\\triangle PQR$ and a circle touching the 3 sides of it. $C$ is the centre of the circle. $D$ is the foot of the perpendicular from $C$ to $QR$. Let $a$ and $p$ be the area and the perimeter of $\\triangle PQR$ respectively. Let $r$ be the radius of the circle.\n(a) Prove that $pr = 2a$.\n(b) It is given that $PQ = 70\\text{ cm}$, $QR = 75\\text{ cm}$, $PR = 65\\text{ cm}$ and $P$ is $56\\text{ cm}$ from $QR$. Find $CD$.",
       "(a) Proof: $a = \\text{area}(\\triangle CPQ) + \\text{area}(\\triangle CQR) + \\text{area}(\\triangle CPR) = \\dfrac{1}{2}PQ\\cdot r + \\dfrac{1}{2}QR\\cdot r + \\dfrac{1}{2}PR\\cdot r = \\dfrac{1}{2}pr$, so $pr = 2a$.\n(b) $20\\text{ cm}$",
       figure=["fig_ex102_28.png"])
cb.add(K, N, 29, 218, "Ex 10.2 Q29", "short_answer",
       "In Figure (a), $P$ is a point lying on the angle bisector of $\\angle XYZ$. $Q$ and $R$ are the feet of the perpendiculars from $P$ to $XY$ and $YZ$ respectively.\n(a) Prove that $QY = RY$.\n(b) If $\\angle XYZ = 90^\\circ$, what kind of quadrilateral is $PQYR$?\n(c) In Figure (b), $I$ is the incentre of $\\triangle ABC$. $T$, $U$ and $V$ are the feet of the perpendiculars from $I$ to $BC$, $AC$ and $AB$ respectively. It is given that $AB = 30\\text{ cm}$, $CU = 30\\text{ cm}$ and $BT = 20\\text{ cm}$.\n(i) Find $AV$, $AU$ and $CT$.\n(ii) Find the radius of the circle touching the 3 sides of $\\triangle ABC$.",
       "(a) Proof: $\\triangle PQY \\cong \\triangle PRY$ (AAS), so $QY = RY$.\n(b) square\n(c) (i) $AV = 10\\text{ cm}$, $AU = 10\\text{ cm}$, $CT = 30\\text{ cm}$  (ii) $10\\text{ cm}$",
       figure=["fig_ex102_29a.png", "fig_ex102_29b.png"])
cb.add(K, N, 30, 218, "Ex 10.2 Q30", "short_answer",
       "In the figure, $BPD$ and $BQRC$ are straight lines. $P$ is the circumcentre of $\\triangle ABC$. $AR$ is an altitude of $\\triangle ABC$. $PQ \\perp BC$ and $RA // CD$.\n(a) Prove that $CD // QP$.\n(b) Prove that $BP = DP$.\n(c) Someone claims that a circle passing through $A$, $B$, $C$ and $D$ can be drawn. Do you agree? Explain your answer.",
       "(a) Proof: $PQ \\perp BC$ and $AR \\perp BC$, so $QP // RA$. Since $RA // CD$, $CD // QP$.\n(b) Proof: $Q$ is the mid-point of $BC$ ($PQ$ is $\\perp$ bisector). By intercept theorem with $QP // CD$, $P$ is the mid-point of $BD$, so $BP = DP$.\n(c) Yes",
       figure=["fig_ex102_30.png"])

# ==================== 10.08 Exercise 10.3 (1 - 32) ====================
N = "10.08 Exercise 10.3"
K = "ex10_3"
cb.add(K, N, 1, 224, "Ex 10.3 Q1", "short_answer",
       "Refer to the figure. Determine whether each of the following is true or false.\n(a) The orthocentre of $\\triangle ABC$ lies on the $x$-axis.\n(b) The $x$-coordinate of the circumcentre of $\\triangle ABC$ is $-1$.",
       "(a) False\n(b) True",
       figure=["fig_ex103_1.png"])
cb.add(K, N, 2, 224, "Ex 10.3 Q2", "short_answer",
       "Refer to the figure. Suppose that $C$, $G$ and $H$ are the circumcentre, the centroid, and the orthocentre of $\\triangle PQR$ respectively. Without finding the coordinates of $C$, $G$ and $H$, answer the following questions.\n(a) The extension of $PG$ cuts $RQ$ at $M$.\n(i) Find the coordinates of $M$.\n(ii) Find the slope of $CM$.\n(b) Find the slope of $QH$.",
       "(a) (i) $(9, 7)$  (ii) $\\dfrac{1}{7}$\n(b) $-\\dfrac{7}{10}$",
       figure=["fig_ex103_2.png"])
cb.add(K, N, 3, 224, "Ex 10.3 Q3", "short_answer",
       "Refer to the figure.\n(a) Find the coordinates of the orthocentre of $\\triangle ABC$.\n(b) Find the coordinates of the circumcentre of $\\triangle ABC$.",
       "(a) $(2, 0)$\n(b) $(-2, 2)$",
       figure=["fig_ex103_3.png"])
cb.add(K, N, 4, 224, "Ex 10.3 Q4", "short_answer",
       "The coordinates of the points $A$, $B$ and $C$ are $(-3, 0)$, $(0, -3)$ and $(4, 7)$ respectively.\n(a) Prove that $AB \\perp AC$.\n(b) Find the coordinates of the orthocentre of $\\triangle ABC$.\n(c) Find the coordinates of the circumcentre of $\\triangle ABC$.",
       "(a) Proof: slope of $AB \\times$ slope of $AC = (-1)(1) = -1$, so $AB \\perp AC$.\n(b) $(-3, 0)$\n(c) $(2, 2)$")
cb.add(K, N, 5, 224, "Ex 10.3 Q5", "short_answer",
       "In the figure, $H$ is the orthocentre of $\\triangle ABC$. Find the coordinates of $H$.",
       "$(0, 3)$",
       figure=["fig_ex103_5.png"])
cb.add(K, N, 6, 224, "Ex 10.3 Q6", "short_answer",
       "In the figure, $H$ is the orthocentre of $\\triangle ABC$. Find the coordinates of $H$.",
       "$(4, 0)$",
       figure=["fig_ex103_6.png"])
cb.add(K, N, 7, 224, "Ex 10.3 Q7", "short_answer",
       "In the figure, $H$ is the orthocentre of $\\triangle ABC$. Find the coordinates of $H$.",
       "$(6, 4)$",
       figure=["fig_ex103_7.png"])
cb.add(K, N, 8, 225, "Ex 10.3 Q8", "short_answer",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(-4, 5)$ and $(5, 5)$ respectively. Find the coordinates of the orthocentre of $\\triangle OAB$.",
       "$(0, 4)$")
cb.add(K, N, 9, 225, "Ex 10.3 Q9", "short_answer",
       "The coordinates of the points $P$ and $R$ are $(-3, 0)$ and $(5, -4)$ respectively. $M$ is the mid-point of $PR$.\n(a) Find the coordinates of $M$.\n(b) If $C(3, k)$ is the circumcentre of $\\triangle PQR$, find the value of $k$.",
       "(a) $(1, -2)$\n(b) $2$")
cb.add(K, N, 10, 225, "Ex 10.3 Q10", "short_answer",
       "The coordinates of the points $P$ and $Q$ are $(-4, -2)$ and $(2, 2)$ respectively. If $C(h, -3)$ is the circumcentre of $\\triangle PQR$, find the value of $h$.",
       "$1$")
cb.add(K, N, 11, 225, "Ex 10.3 Q11", "short_answer",
       "Let $O$ be the origin. The coordinates of the points $P$ and $Q$ are $(8, 4)$ and $(8, -4)$ respectively. Find the coordinates of the circumcentre of $\\triangle OPQ$.",
       "$(5, 0)$")
cb.add(K, N, 12, 225, "Ex 10.3 Q12", "short_answer",
       "In the figure, $C$ is the circumcentre of $\\triangle PQR$. Find the coordinates of $C$.",
       "$(4, 2)$",
       figure=["fig_ex103_12.png"])
cb.add(K, N, 13, 225, "Ex 10.3 Q13", "short_answer",
       "In the figure, $C$ is the circumcentre of $\\triangle PQR$. Find the coordinates of $C$.",
       "$(2, -3)$",
       figure=["fig_ex103_13.png"])
cb.add(K, N, 14, 225, "Ex 10.3 Q14", "short_answer",
       "In the figure, $C$ is the circumcentre of $\\triangle PQR$. Find the coordinates of $C$.",
       "$(-1, -4)$",
       figure=["fig_ex103_14.png"])
cb.add(K, N, 15, 225, "Ex 10.3 Q15", "short_answer",
       "The coordinates of the points $A$, $B$ and $C$ are $(-6, 3)$, $(2, 3)$ and $(1, -4)$ respectively. Find the coordinates of the circumcentre of $\\triangle ABC$.",
       "$(-2, 0)$")
cb.add(K, N, 16, 225, "Ex 10.3 Q16", "short_answer",
       "In the figure, $P$ is a point lying on the $y$-axis, $Q$ and $R$ are points lying on the $x$-axis. $C$ is the centre of the circle passing through $P$, $Q$ and $R$. The coordinates of $C$ and $R$ are $(-1, 1)$ and $(2, 0)$ respectively. Find the coordinates of $Q$.",
       "$(-4, 0)$",
       figure=["fig_ex103_16.png"])
cb.add(K, N, 17, 225, "Ex 10.3 Q17", "short_answer",
       "The coordinates of the points $A$ and $B$ are $(0, 4)$ and $(-5, 0)$ respectively. Let $C$ be a point lying on the $x$-axis such that the $y$-coordinate of the orthocentre of $\\triangle ABC$ is $2.5$. Find the coordinates of $C$.",
       "$(2, 0)$")
cb.add(K, N, 18, 225, "Ex 10.3 Q18", "short_answer",
       "The coordinates of the points $A$ and $B$ are $(0, 8)$ and $(16, 0)$ respectively. $C$ is a point lying on the $y$-axis such that the $y$-coordinate of the circumcentre of $\\triangle ABC$ is $2$.\n(a) Find the coordinates of $C$.\n(b) Find the coordinates of the circumcentre of $\\triangle ABC$.",
       "(a) $(0, -4)$\n(b) $(5, 2)$")
cb.add(K, N, 19, 226, "Ex 10.3 Q19", "short_answer",
       "Find the coordinates of the orthocentre of $\\triangle ABC$, where $A(-2, 3)$, $B(0, 0)$, $C(8, 1)$.",
       "$(-1, 1)$")
cb.add(K, N, 20, 226, "Ex 10.3 Q20", "short_answer",
       "Find the coordinates of the orthocentre of $\\triangle ABC$, where $A(0, 6)$, $B(6, 0)$, $C(-4, -6)$.",
       "$(-1, 1)$")
cb.add(K, N, 21, 226, "Ex 10.3 Q21", "short_answer",
       "Find the coordinates of the orthocentre of $\\triangle ABC$, where $A(-1, 2)$, $B(2, -2)$, $C(-4, -4)$.",
       "$(-3, -1)$")
cb.add(K, N, 22, 226, "Ex 10.3 Q22", "short_answer",
       "Find the coordinates of the circumcentre of $\\triangle ABC$, where $A(0, 0)$, $B(1, -7)$, $C(9, -3)$.",
       "$(4, -3)$")
cb.add(K, N, 23, 226, "Ex 10.3 Q23", "short_answer",
       "Find the coordinates of the circumcentre of $\\triangle ABC$, where $A(-8, 0)$, $B(0, -4)$, $C(-5, -9)$.",
       "$(-3, -4)$")
cb.add(K, N, 24, 226, "Ex 10.3 Q24", "short_answer",
       "Find the coordinates of the circumcentre of $\\triangle ABC$, where $A(3, 4)$, $B(-15, -2)$, $C(1, -10)$.",
       "$(-5, -2)$")
cb.add(K, N, 25, 226, "Ex 10.3 Q25", "short_answer",
       "Refer to the Open Problem (p. 10.2). A rectangular coordinate system is introduced such that the coordinates of entrance $A$ are $(0, 0)$. From the grid, the coordinates of entrances $B$ and $C$ are $(18, 12)$ and $(-7, 17)$ respectively. Denote the restaurant by the point $R$.\n(a) Describe the geometric relationship between $R$ and $\\triangle ABC$.\n(b) Find the coordinates of $R$.\n(c) If $1$ unit of the coordinate system represents $50\\text{ m}$, find the distance between the restaurant and entrance $A$.",
       "(a) $R$ is the circumcentre of $\\triangle ABC$.\n(b) $(5, 12)$\n(c) $650\\text{ m}$",
       figure=["fig_ex103_25.png"])
cb.add(K, N, 26, 226, "Ex 10.3 Q26", "short_answer",
       "In the figure, $O$ is the origin. $ABC$ is an isosceles triangle where $AC = BC$. $I(r, 0)$ is the incentre of $\\triangle ABC$. $AOB$, $AQC$ and $OIC$ are straight lines, where $OI \\perp AB$ and $QI \\perp AC$.\n(a) Find $AQ$ and $CQ$.\n(b) Express $QI$ and $CI$ in terms of $r$.\n(c) By considering $\\triangle CIQ$, find the coordinates of $I$.",
       "(a) $AQ = 8$, $CQ = 9$\n(b) $QI = r$, $CI = 15 - r$\n(c) $(4.8, 0)$",
       figure=["fig_ex103_26.png"])
cb.add(K, N, 27, 226, "Ex 10.3 Q27", "short_answer",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(6, 8)$ and $(-6, 8)$ respectively.\n(a) Is $\\triangle OAB$ an isosceles triangle? Explain your answer.\n(b) Find the coordinates of the incentre of $\\triangle OAB$.",
       "(a) Yes\n(b) $(0, 5)$")
cb.add(K, N, 28, 226, "Ex 10.3 Q28", "short_answer",
       "Find the coordinates of the incentre of $\\triangle ABC$, where $A(0, 0)$, $B(0, 7)$, $C(-24, 0)$. Give the answer correct to 3 significant figures if necessary.",
       "$(-3, 3)$")
cb.add(K, N, 29, 226, "Ex 10.3 Q29", "short_answer",
       "Find the coordinates of the incentre of $\\triangle ABC$, where $A(0, 0)$, $B(8, 0)$, $C(8, 6)$. Give the answer correct to 3 significant figures if necessary.",
       "$(6, 2)$")
cb.add(K, N, 30, 226, "Ex 10.3 Q30", "short_answer",
       "Find the coordinates of the incentre of $\\triangle ABC$, where $A(0, 0)$, $B(6, 0)$, $C(0, -6)$. Give the answer correct to 3 significant figures if necessary.",
       "$(1.76, -1.76)$")
cb.add(K, N, 31, 226, "Ex 10.3 Q31", "short_answer",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(18, 24)$ and $(50, 0)$ respectively.\n(a) Prove that $OA \\perp AB$.\n(b) Find the coordinates of the incentre of $\\triangle OAB$.",
       "(a) Proof: slope of $OA \\times$ slope of $AB = \\dfrac{24}{18} \\times \\dfrac{0 - 24}{50 - 18} = \\dfrac{4}{3} \\times \\left(-\\dfrac{3}{4}\\right) = -1$, so $OA \\perp AB$.\n(b) $(20, 10)$")
cb.add(K, N, 32, 226, "Ex 10.3 Q32", "short_answer",
       "The coordinates of the points $A$, $B$ and $C$ are $(7, -3)$, $(9, 3)$ and $(-7, 11)$ respectively. It is given that $P\\left(3, \\dfrac{11}{3}\\right)$ is the centroid of $\\triangle ABC$. Denote the orthocentre and circumcentre of $\\triangle ABC$ by $Q$ and $R$ respectively.\n(a) Find the coordinates of $Q$ and $R$.\n(b) Prove that $P$, $Q$ and $R$ are collinear.\n(c) Find $QP : PR$.",
       "(a) $Q = (7, 9)$, $R = (1, 1)$\n(b) Proof: slope of $PQ = \\dfrac{9 - 11/3}{7 - 3} = \\dfrac{4}{3}$ and slope of $PR = \\dfrac{11/3 - 1}{3 - 1} = \\dfrac{4}{3}$. Since slope of $PQ =$ slope of $PR$, $P$, $Q$ and $R$ are collinear.\n(c) $2 : 1$")

# ==================== 10.09 Chapter Quiz (1 - 14) ====================
N = "10.09 Chapter Quiz"
K = "chapter_quiz"
cb.add(K, N, 1, 227, "Chapter Quiz 1", "single_choice",
       "In Figure (a), $AFC$, $AEDB$ and $BCG$ are straight lines. $AG \\perp BG$, $EF \\perp AB$, $AE = BE$ and $\\angle BCD = \\angle ACD$. Determine whether the statement is true or false: $CD$ is the angle bisector of $\\angle ACB$.",
       "True",
       options=["True", "False"],
       correct=1,
       figure=["fig_cq_a.png"])
cb.add(K, N, 2, 227, "Chapter Quiz 2", "single_choice",
       "In Figure (a), $AFC$, $AEDB$ and $BCG$ are straight lines. $AG \\perp BG$, $EF \\perp AB$, $AE = BE$ and $\\angle BCD = \\angle ACD$. Determine whether the statement is true or false: $EF$ is a median of $\\triangle ABC$.",
       "False",
       options=["True", "False"],
       correct=2,
       figure=["fig_cq_a.png"])
cb.add(K, N, 3, 227, "Chapter Quiz 3", "single_choice",
       "In Figure (a), $AFC$, $AEDB$ and $BCG$ are straight lines. $AG \\perp BG$, $EF \\perp AB$, $AE = BE$ and $\\angle BCD = \\angle ACD$. Determine whether the statement is true or false: $BG$ is an altitude of $\\triangle ABC$.",
       "False",
       options=["True", "False"],
       correct=2,
       figure=["fig_cq_a.png"])
cb.add(K, N, 4, 227, "Chapter Quiz 4", "single_choice",
       "In Figure (b), $APQ$, $ARC$, $BPR$ and $BQC$ are straight lines. $\\angle BAQ = \\angle CAQ$. Determine whether the statement is true or false: $P$ must be the incentre of $\\triangle ABC$.",
       "True",
       options=["True", "False"],
       correct=1,
       figure=["fig_cq_b.png"])
cb.add(K, N, 5, 227, "Chapter Quiz 5", "single_choice",
       "In Figure (b), $APQ$, $ARC$, $BPR$ and $BQC$ are straight lines. $\\angle BAQ = \\angle CAQ$. Determine whether the statement is true or false: $B$ must be the orthocentre of $\\triangle ABC$.",
       "True",
       options=["True", "False"],
       correct=1,
       figure=["fig_cq_b.png"])
cb.add(K, N, 6, 227, "Chapter Quiz 6", "single_choice",
       "In Figure (b), $APQ$, $ARC$, $BPR$ and $BQC$ are straight lines. $\\angle BAQ = \\angle CAQ$. Determine whether the statement is true or false: $R$ must be the circumcentre of $\\triangle ABC$.",
       "False",
       options=["True", "False"],
       correct=2,
       figure=["fig_cq_b.png"])
cb.add(K, N, 7, 227, "Chapter Quiz 7", "single_choice",
       "In Figure (b), $APQ$, $ARC$, $BPR$ and $BQC$ are straight lines. $\\angle BAQ = \\angle CAQ$. Determine whether the statement is true or false: The centroid of $\\triangle ABC$ must lie on $BR$.",
       "False",
       options=["True", "False"],
       correct=2,
       figure=["fig_cq_b.png"])
cb.add(K, N, 8, 227, "Chapter Quiz 8", "single_choice",
       "In the figure, $AFC$ and $BECD$ are straight lines. $BE = CE$, $\\angle ABF = \\angle CBF$ and $AD \\perp BD$. Which of the following is an angle bisector of $\\triangle ABC$?",
       "C",
       options=["$AD$", "$AE$", "$BF$", "$CD$"],
       correct=3,
       figure=["fig_cq_8.png"])
cb.add(K, N, 9, 227, "Chapter Quiz 9", "single_choice",
       "In the figure, $G$ must be the",
       "B",
       options=["circumcentre of $\\triangle ABC$.", "centroid of $\\triangle ABC$.", "incentre of $\\triangle ABC$.", "orthocentre of $\\triangle ABC$."],
       correct=2,
       figure=["fig_cq_9.png"])
cb.add(K, N, 10, 227, "Chapter Quiz 10", "single_choice",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(0, 18)$ and $(24, 0)$ respectively. The $x$-coordinate of the circumcentre of $\\triangle OAB$ is",
       "D",
       options=["$0$.", "$6$.", "$8$.", "$12$."],
       correct=4)
cb.add(K, N, 11, 228, "Chapter Quiz 11", "short_answer",
       "In the figure, $BDEC$ is a straight line. $AD$ is the angle bisector of $\\angle BAC$. $AE$ is an altitude of $\\triangle ABC$.\n(a) Find $\\angle CAD$.\n(b) Find $\\angle DAE$.",
       "(a) $58^\\circ$\n(b) $8^\\circ$",
       figure=["fig_cq_11.png"])
cb.add(K, N, 12, 228, "Chapter Quiz 12", "short_answer",
       "In the figure, $ADC$ and $BEC$ are straight lines. $DE$ is the perpendicular bisector of $BC$.\n(a) Find $\\angle ADB$.\n(b) Is $AC$ equal to $BC$? Explain your answer.\n(c) Prove that $BD$ is the angle bisector of $\\angle ABC$.",
       "(a) $72^\\circ$\n(b) Yes\n(c) Proof: $\\angle ABC = \\angle BAC = 72^\\circ$ (since $AC = BC$) and $\\angle DBC = \\angle DCB = 36^\\circ$ (since $DB = DC$), so $\\angle ABD = 72^\\circ - 36^\\circ = 36^\\circ = \\angle DBC$. Hence $BD$ is the angle bisector of $\\angle ABC$.",
       figure=["fig_cq_12.png"])
cb.add(K, N, 13, 228, "Chapter Quiz 13", "short_answer",
       "In the figure, $I$ is the incentre of $\\triangle ABC$. Find $\\angle ABC$.",
       "$90^\\circ$",
       figure=["fig_cq_13.png"])
cb.add(K, N, 14, 228, "Chapter Quiz 14", "short_answer",
       "In the figure, $O$ is the origin. Let $H$ be the orthocentre of $\\triangle OAB$.\n(a) Write down the $x$-coordinate of $H$.\n(b) Hence, find the coordinates of $H$.",
       "(a) $16$\n(b) $(16, 12)$",
       figure=["fig_cq_14.png"])

# ==================== 10.10 Revision Exercise 10 (1 - 38) ====================
N = "10.10 Revision Exercise 10"
K = "rev_ex10"
cb.add(K, N, 1, 229, "Rev Ex 10 Q1", "short_answer",
       "In the figure, $PLQ$ and $QMNR$ are straight lines. $LM \\perp QR$, $PN \\perp QR$ and $QM = MR = 5\\text{ cm}$. Determine whether each of the following is an angle bisector, a perpendicular bisector, a median or an altitude of $\\triangle PQR$.\n(a) $LM$\n(b) $PN$\n(c) $PM$",
       "(a) perpendicular bisector\n(b) altitude\n(c) median",
       figure=["fig_rev10_1.png"])
cb.add(K, N, 2, 229, "Rev Ex 10 Q2", "short_answer",
       "In the figure, $ADC$, $AFE$, $BEC$ and $BFD$ are straight lines. $AE$ is an altitude of $\\triangle ABC$. $BD$ is the angle bisector of $\\angle ABC$. Find $\\angle BDC$.",
       "$70^\\circ$",
       figure=["fig_rev10_2.png"])
cb.add(K, N, 3, 229, "Rev Ex 10 Q3", "short_answer",
       "In the figure, $BDEC$ is a straight line. $AD$ is an altitude of $\\triangle ABC$ and it is the perpendicular bisector of $BE$.\n(a) Find $\\angle ABC$.\n(b) Someone claims that $AB$ is an altitude of $\\triangle ABE$. Do you agree? Explain your answer.",
       "(a) $45^\\circ$\n(b) Yes",
       figure=["fig_rev10_3.png"])
cb.add(K, N, 4, 229, "Rev Ex 10 Q4", "short_answer",
       "In the figure, $ADB$ and $AEC$ are straight lines. $BE$ is the angle bisector of $\\angle ABC$. $AC \\perp BC$ and $ED \\perp AB$. $AC = 18\\text{ cm}$ and $BC = 24\\text{ cm}$.\n(a) Is $CE$ equal to $DE$? Explain your answer.\n(b) Find the area of $\\triangle ABC$.\n(c) Find the area of $\\triangle ABE$.",
       "(a) Yes\n(b) $216\\text{ cm}^2$\n(c) $120\\text{ cm}^2$",
       figure=["fig_rev10_4.png"])
cb.add(K, N, 5, 229, "Rev Ex 10 Q5", "short_answer",
       "In the figure, $ADC$ and $BEC$ are straight lines. $DE$ is the perpendicular bisector of $BC$ and $AB = BD$.\n(a) Find $\\angle ABD$.\n(b) Is $AC$ equal to $BC$? Explain your answer.",
       "(a) $40^\\circ$\n(b) Yes",
       figure=["fig_rev10_5.png"])
cb.add(K, N, 6, 229, "Rev Ex 10 Q6", "short_answer",
       "In the figure, $P$ is the centre of the circle passing through $A$, $B$ and $C$. Three lines are constructed to pass through $A$, $B$ and $C$, and perpendicular to $PA$, $PB$ and $PC$ respectively. A new triangle $DEF$ is formed.\n(a) Which centre of $\\triangle ABC$ is $P$?\n(b) Which centre of $\\triangle DEF$ is $P$?",
       "(a) circumcentre\n(b) incentre",
       figure=["fig_rev10_6.png"])
cb.add(K, N, 7, 230, "Rev Ex 10 Q7", "short_answer",
       "In the figure, $P$ is the incentre of $\\triangle ABC$. $ADB$, $AEC$, $BPE$ and $CPD$ are straight lines. Find each of the following angles.\n(a) $\\angle BAC$\n(b) $\\angle BPC$\n(c) $\\angle BEC$",
       "(a) $96^\\circ$\n(b) $138^\\circ$\n(c) $120^\\circ$",
       figure=["fig_rev10_7.png"])
cb.add(K, N, 8, 230, "Rev Ex 10 Q8", "short_answer",
       "In the figure, $F$ is the centroid of $\\triangle ABC$. $ADC$, $AFE$, $BEC$ and $BFD$ are straight lines. $AB \\perp BC$.\n(a) Find the area of $\\triangle ACE$.\n(b) Find the perimeter of $\\triangle ACE$. (Give the answer correct to 3 significant figures.)",
       "(a) $12\\text{ cm}^2$\n(b) $21.2\\text{ cm}$",
       figure=["fig_rev10_8.png"])
cb.add(K, N, 9, 230, "Rev Ex 10 Q9", "short_answer",
       "In the figure, $O$ is the circumcentre of $\\triangle ABC$. Find each of the following angles.\n(a) $\\angle BAC$\n(b) $\\angle BOC$\n(c) $\\angle OBC$",
       "(a) $65^\\circ$\n(b) $130^\\circ$\n(c) $25^\\circ$",
       figure=["fig_rev10_9.png"])
cb.add(K, N, 10, 230, "Rev Ex 10 Q10", "short_answer",
       "Refer to the figure. Determine whether each of the following is true or false.\n(a) $O$ is the orthocentre of $\\triangle OPQ$.\n(b) The $x$-coordinate and $y$-coordinate of the incentre of $\\triangle OPQ$ are the same.\n(c) The $x$-coordinate of the centroid of $\\triangle OPQ$ is $6$.\n(d) The mid-point of $OQ$ is the circumcentre of $\\triangle OPQ$.",
       "(a) True\n(b) True\n(c) False\n(d) False",
       figure=["fig_rev10_10.png"])
cb.add(K, N, 11, 230, "Rev Ex 10 Q11", "short_answer",
       "The coordinates of the points $P$ and $Q$ are $(2, -1)$ and $(-10, 5)$ respectively. If $C(-4, k)$ is the circumcentre of $\\triangle PQR$, find the value of $k$.",
       "$2$")
cb.add(K, N, 12, 230, "Rev Ex 10 Q12", "short_answer",
       "Let $O$ be the origin. The coordinates of $P$ and $Q$ are $(3, 6)$ and $(15, 0)$ respectively.\n(a) Prove that $OP \\perp PQ$.\n(b) Find the coordinates of the circumcentre of $\\triangle OPQ$.\n(c) Find the coordinates of the orthocentre of $\\triangle OPQ$.",
       "(a) Proof: slope of $OP \\times$ slope of $PQ = \\dfrac{6}{3} \\times \\dfrac{-6}{12} = 2 \\times \\left(-\\dfrac{1}{2}\\right) = -1$, so $OP \\perp PQ$.\n(b) $(7.5, 0)$\n(c) $(3, 6)$")
cb.add(K, N, 13, 230, "Rev Ex 10 Q13", "short_answer",
       "Let $O$ be the origin. The coordinates of $P$ and $Q$ are $(6, 10)$ and $(16, 0)$ respectively.\n(a) Find the coordinates of the orthocentre of $\\triangle OPQ$.\n(b) Find the coordinates of the circumcentre of $\\triangle OPQ$.",
       "(a) $(6, 6)$\n(b) $(8, 2)$")
cb.add(K, N, 14, 231, "Rev Ex 10 Q14", "short_answer",
       "In the figure, $O$ is the origin. $I$ is the incentre of $\\triangle OAB$. $P$, $Q$ and $R$ are the feet of the perpendiculars from $I$ to $OA$, $OB$ and $AB$ respectively. Let $r = OP$.\n(a) Express the coordinates of $I$ in terms of $r$.\n(b) Express $AP$ and $BQ$ in terms of $r$.\n(c) Hence, find the coordinates of $I$.",
       "(a) $(r, r)$\n(b) $AP = 9 - r$, $BQ = 12 - r$\n(c) $(3, 3)$",
       figure=["fig_rev10_14.png"])
cb.add(K, N, 15, 231, "Rev Ex 10 Q15", "short_answer",
       "In the figure, $ABC$ and $BED$ are straight lines. $BC = BE$, $AE = DC$ and $\\angle AEB = \\angle DCB$.\n(a) Prove that $\\triangle ABE \\cong \\triangle DBC$.\n(b) Is $BE$ an altitude of $\\triangle ACE$? Explain your answer.\n(c) If $CE = DE$, find $\\angle ACD$.",
       "(a) Proof: $AE = DC$, $\\angle AEB = \\angle DCB$, $BE = BC$, so by RHS/SAS congruence $\\triangle ABE \\cong \\triangle DBC$.\n(b) Yes\n(c) $60^\\circ$",
       figure=["fig_rev10_15.png"])
cb.add(K, N, 16, 231, "Rev Ex 10 Q16", "short_answer",
       "In the figure, $AEC$, $APD$, $BDC$ and $BPE$ are straight lines. $AD$ is a median of $\\triangle ABC$. $AE : EC = 2 : 1$. Let $x$ and $y$ be the areas of $\\triangle BDP$ and $\\triangle CEP$ respectively.\n(a) Prove that the area of $\\triangle BCE$ is $2x + y$.\n(b) (i) Express the area of $\\triangle APB$ in terms of $x$.\n(ii) Hence, find $AP : PD$.\n(c) (i) Find $x : y$.\n(ii) Hence, find $\\dfrac{\\text{area of }\\triangle APB}{\\text{area of }CDPE}$.",
       "(a) Proof: $\\text{area}(\\triangle CDP) = \\text{area}(\\triangle BDP) = x$, so $\\text{area}(\\triangle BCE) = x + x + y = 2x + y$.\n(b) (i) $4x$  (ii) $4 : 1$\n(c) (i) $1 : 1$  (ii) $2$",
       figure=["fig_rev10_16.png"])
cb.add(K, N, 17, 231, "Rev Ex 10 Q17", "short_answer",
       "In the figure, $ABCD$ is a parallelogram. $AEFG$, $BCG$, $BED$ and $CFD$ are straight lines. $CF = CG$.\n(a) Someone claims that $AE$ is a median of $\\triangle ABD$. Do you agree? Explain your answer.\n(b) Prove that $AE$ is the angle bisector of $\\angle BAD$.",
       "(a) Yes\n(b) Proof: $CF = CG$ implies $\\angle CFG = \\angle CGF$. Since $AD // BC$ and $AB // CD$, $\\angle DAE = \\angle CGF$ and $\\angle BAE = \\angle CFG$ (alt. / corr. $\\angle$s), so $\\angle DAE = \\angle BAE$.",
       figure=["fig_rev10_17.png"])
cb.add(K, N, 18, 231, "Rev Ex 10 Q18", "short_answer",
       "In the figure, $I$ is the incentre of $\\triangle ABC$. $ADB$, $AIE$, $BEC$ and $CID$ are straight lines. Find $\\angle ABC$.",
       "$90^\\circ$",
       figure=["fig_rev10_18.png"])
cb.add(K, N, 19, 231, "Rev Ex 10 Q19", "short_answer",
       "In the figure, $I$ is the incentre of $\\triangle ABC$. $ADB$, $AIE$, $BEC$ and $CID$ are straight lines. $\\angle BAE = \\angle ACD$.\n(a) Prove that $\\triangle ADI \\cong \\triangle CEI$.\n(b) Prove that $BD = BE$.",
       "(a) Proof: Using the incentre angle bisector relations and $\\angle BAE = \\angle ACD$, $\\angle IAD = \\angle ICE$, $\\angle AID = \\angle CIE$ (vert. opp. $\\angle$s) and $AI = CI$, so $\\triangle ADI \\cong \\triangle CEI$ (ASA).\n(b) Proof: $ID = IE$ (corr. sides, $\\cong\\triangle$s). Since $BI$ bisects $\\angle ABC$ and $BD = BE$ follows from congruent triangles $\\triangle BDI \\cong \\triangle BEI$.",
       figure=["fig_rev10_19.png"])
cb.add(K, N, 20, 232, "Rev Ex 10 Q20", "short_answer",
       "In the figure, $I$ is the incentre of $\\triangle ABC$. $BID$ is a straight line. $\\angle ABD = \\angle ACD$ and $\\angle CAD = \\angle CBD$. Prove that $AD = CD = ID$.",
       "Proof: Using $\\angle ABD = \\angle CBD = \\angle ACD = \\angle CAD$, $\\triangle ACD$ is isosceles ($AD = CD$). Also $\\angle DAI = \\angle DIA$, so $AD = ID$. Hence $AD = CD = ID$.",
       figure=["fig_rev10_20.png"])
cb.add(K, N, 21, 232, "Rev Ex 10 Q21", "short_answer",
       "In the figure, $P$ is the circumcentre of $\\triangle ABC$. Prove that $\\angle BPC = 2\\angle BAC$.",
       "Proof: Extend $AP$ to $D$. Since $PA = PB = PC$, $\\angle PAB = \\angle PBA$ and $\\angle PAC = \\angle PCA$. By ext. $\\angle$ of $\\triangle$, $\\angle BPD = 2\\angle PAB$ and $\\angle CPD = 2\\angle PAC$, so $\\angle BPC = 2(\\angle PAB + \\angle PAC) = 2\\angle BAC$.",
       figure=["fig_rev10_21.png"])
cb.add(K, N, 22, 232, "Rev Ex 10 Q22", "short_answer",
       "Let $O$ be the origin. The coordinates of $P$ and $Q$ are $(-3, 9)$ and $(21, 21)$ respectively.\n(a) Find the coordinates of the orthocentre of $\\triangle OPQ$.\n(b) Find the coordinates of the circumcentre of $\\triangle OPQ$.",
       "(a) $(3, 15)$\n(b) $(7.5, 7.5)$")
cb.add(K, N, 23, 232, "Rev Ex 10 Q23", "short_answer",
       "In the figure, $O$ is the origin. The coordinates of $P$ and $Q$ are $(8, 12)$ and $(20, 0)$ respectively. Denote the orthocentre and circumcentre of $\\triangle OPQ$ by $I$ and $J$ respectively.\n(a) Find the coordinates of $I$ and $J$.\n(b) $I$ is reflected with respect to the straight line $OQ$ to a point $R$.\n(i) Find the coordinates of $R$.\n(ii) Someone claims that the circumcircle of $\\triangle OPQ$ passes through $R$. Do you agree? Explain your answer.",
       "(a) $I = (8, 8)$, $J = (10, 2)$\n(b) (i) $(8, -8)$  (ii) Yes",
       figure=["fig_rev10_23.png"])
cb.add(K, N, 24, 232, "Rev Ex 10 Q24", "short_answer",
       "(a) Let $a$ and $p$ be the area and the perimeter of $\\triangle XYZ$ respectively. Denote the radius of the inscribed circle of $\\triangle XYZ$ by $r$. Prove that $pr = 2a$.\n(b) In the figure, $O$ is the origin. $D$ is a point lying inside $\\triangle OPQ$ such that $D$ is equidistant from the three sides of $\\triangle OPQ$.\n(i) Describe the geometric relationship between $D$ and $\\triangle OPQ$.\n(ii) Find the perimeter of $\\triangle OPQ$.\n(iii) Find the coordinates of $D$.",
       "(a) Proof: Sum the areas of the three triangles formed by the incentre and the sides of $\\triangle XYZ$ to get $a = \\dfrac{1}{2}pr$, so $pr = 2a$.\n(b) (i) $D$ is the incentre of $\\triangle OPQ$.  (ii) $48$  (iii) $(7.5, 3.5)$",
       figure=["fig_rev10_24.png"])
cb.add(K, N, 25, 233, "Rev Ex 10 Q25", "short_answer",
       "In the figure, $\\triangle OAB$ is an obtuse-angled triangle. Denote the circumcentre and the orthocentre of $\\triangle OAB$ by $P$ and $Q$ respectively (not shown in the figure). It is given that $A$, $P$ and $Q$ are collinear.\n(a) Prove that $OA = AB$.\n(b) A rectangular coordinate system is introduced so that the coordinates of $O$ and $B$ are $(0, 0)$ and $(12, 12)$ respectively while the $y$-coordinate of $A$ is $8$.\n(i) Find the coordinates of $A$.\n(ii) Find the coordinates of $P$.\n(iii) Consider the following two circles:\nCircle I: The circle of centre $A$ and radius $OA$\nCircle II: The circle passing through $O$, $A$ and $B$\nWhich circle is larger? Explain your answer.",
       "(a) Proof: Since $A$, $P$ and $Q$ are collinear, the line $APQ$ is both the perpendicular bisector and the altitude for $OB$, so it is the axis of symmetry of $\\triangle OAB$. Hence $OA = AB$.\n(b) (i) $(4, 8)$  (ii) $(12, 0)$  (iii) Circle II",
       figure=["fig_rev10_25.png"])
cb.add(K, N, 26, 233, "Rev Ex 10 Q26", "short_answer",
       "In the figure, $C$ and $H$ are the circumcentre and the orthocentre of $\\triangle OPQ$ respectively. $CM \\perp OQ$. $OC$ is produced to $R$. It is given that $RQ \\perp OQ$ and $PR \\perp OP$. $PHN$ and $OMNQ$ are straight lines.\n(a) (i) Prove that $HPRQ$ is a parallelogram.\n(ii) Find $CM : PH$.\n(iii) Denote the point of intersection of $CH$ and $PM$ by $G$. Find $PG : GM$.\n(b) A rectangular coordinate system, with $O$ as the origin, is introduced in the figure so that the coordinates of $P$, $Q$ and $R$ are $(5, 5)$, $(6, 0)$ and $(6, 4)$ respectively. Let $E$ and $F$ be the mid-points of $CH$ and $PH$ respectively.\n(i) Find the coordinates of $C$ and $H$.\n(ii) Find the coordinates of $E$ and $F$.\n(iii) Prove that $EF = EM = EN$.",
       "(a) (i) Proof: $PH \\perp OQ$ and $RQ \\perp OQ \\implies PH // RQ$. Similarly $QH \\perp OP$ and $PR \\perp OP \\implies QH // PR$. Thus $HPRQ$ is a parallelogram.  (ii) $1 : 2$  (iii) $2 : 1$\n(b) (i) $C = (3, 2)$, $H = (5, 1)$  (ii) $E = (4, 1.5)$, $F = (5, 3)$  (iii) Proof: By distance formula, $EF = EM = EN = \\dfrac{\\sqrt{13}}{2}$.",
       figure=["fig_rev10_26.png"])
cb.add(K, N, 27, 234, "Rev Ex 10 Q27", "single_choice",
       "In the figure, $AFB$ and $BDEC$ are straight lines. $FD \\perp BC$, $AE \\perp BC$ and $BD = CD$. Which of the following is a median of $\\triangle ABC$?",
       "A",
       options=["$AD$", "$AE$", "$BD$", "$FD$"],
       correct=1,
       figure=["fig_rev10_27.png"])
cb.add(K, N, 28, 234, "Rev Ex 10 Q28", "single_choice",
       "In the figure, $BDC$ is a straight line. $AD \\perp BC$. $AD$ MUST be",
       "D",
       options=["an angle bisector of $\\triangle ABC$.", "a perpendicular bisector of $\\triangle ABC$.", "a median of $\\triangle ABC$.", "an altitude of $\\triangle ABC$."],
       correct=4,
       figure=["fig_rev10_28.png"])
cb.add(K, N, 29, 234, "Rev Ex 10 Q29", "single_choice",
       "In the figure, $M$ is the mid-point of $BC$. $AM = BM$. Which of the following must be true?\nI. $AM$ is a median of $\\triangle ABC$.\nII. $AM$ is the angle bisector of $\\angle BAC$.\nIII. $x + y = 90^\\circ$",
       "B",
       options=["I and II only", "I and III only", "II and III only", "I, II and III"],
       correct=2,
       figure=["fig_rev10_29.png"])
cb.add(K, N, 30, 234, "Rev Ex 10 Q30", "single_choice",
       "In the figure, $P$ MUST be the",
       "A",
       options=["incentre of $\\triangle ABC$.", "circumcentre of $\\triangle ABC$.", "centroid of $\\triangle ABC$.", "orthocentre of $\\triangle ABC$."],
       correct=1,
       figure=["fig_rev10_30.png"])
cb.add(K, N, 31, 234, "Rev Ex 10 Q31", "single_choice",
       "In the figure, $H$ is the orthocentre of $\\triangle ABC$. If $\\angle HAC = 30^\\circ$ and $\\angle ABH = 40^\\circ$, then $\\angle BAH =$",
       "A",
       options=["$20^\\circ$.", "$30^\\circ$.", "$40^\\circ$.", "$60^\\circ$."],
       correct=1,
       figure=["fig_rev10_31.png"])
cb.add(K, N, 32, 234, "Rev Ex 10 Q32", "single_choice",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(7, 0)$ and $(5, 6)$ respectively. If $P$ is the orthocentre of $\\triangle OAB$, then the slope of $OP$ is",
       "D",
       options=["$-3$.", "$3$.", "$-\\dfrac{1}{3}$.", "$\\dfrac{1}{3}$."],
       correct=4)
cb.add(K, N, 33, 234, "Rev Ex 10 Q33", "single_choice",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(36, 0)$ and $(36, 48)$ respectively. The $y$-coordinate of the circumcentre of $\\triangle OAB$ is",
       "D",
       options=["$0$.", "$12$.", "$16$.", "$24$."],
       correct=4)
cb.add(K, N, 34, 234, "Rev Ex 10 Q34", "single_choice",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(-48, -36)$ and $(48, -36)$ respectively. The $y$-coordinate of the orthocentre of $\\triangle OAB$ is",
       "D",
       options=["$-50$.", "$-24$.", "$-20$.", "$28$."],
       correct=4)
cb.add(K, N, 35, 234, "Rev Ex 10 Q35", "single_choice",
       "The coordinates of the points $A$, $B$ and $C$ are $(0, 16)$, $(12, 0)$ and $(-12, 0)$ respectively. The $y$-coordinate of the incentre of $\\triangle ABC$ is",
       "C",
       options=["$3.5$.", "$\\dfrac{16}{3}$.", "$6$.", "$9$."],
       correct=3)
cb.add(K, N, 36, 235, "Rev Ex 10 Q36", "short_answer",
       "(a) Let $a$ and $p$ be the area and the perimeter of $\\triangle TUV$ respectively. Denote the radius of the inscribed circle of $\\triangle TUV$ by $r$. Prove that $pr = 2a$.\n(b) The coordinates of $H$ and $K$ are $(15, 20)$ and $(36, 0)$ respectively. Let $P$ be a point lying inside $\\triangle OHK$ such that the perpendicular distance from $P$ to $OH$ is equal to the perpendicular distance from $P$ to $HK$, where $O$ is the origin.\n(i) Does $HP$ bisect $\\angle KHO$? Explain your answer.\n(ii) It is given that $PO$ bisects $\\angle HOK$. Find the slope of $KP$.\n(Refer to HKDSE 2019 Paper 1 Q17)",
       "(a) Proof: Split $\\triangle TUV$ into three triangles with common vertex at the incentre; their areas sum to $a = \\dfrac{1}{2}pr$, so $pr = 2a$.\n(b) (i) Yes  (ii) $-\\dfrac{1}{3}$")
cb.add(K, N, 37, 235, "Rev Ex 10 Q37", "single_choice",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(0, 72)$ and $(40, 30)$ respectively. The $x$-coordinate of the orthocentre of $\\triangle OAB$ is\n(Refer to HKDSE 2015 Paper 2 Q42)",
       "D",
       options=["$\\dfrac{17}{4}$.", "$\\dfrac{40}{3}$.", "$16$.", "$\\dfrac{63}{2}$."],
       correct=4)
cb.add(K, N, 38, 235, "Rev Ex 10 Q38", "single_choice",
       "Let $O$ be the origin. The coordinates of the points $A$ and $B$ are $(0, 18)$ and $(24, 0)$ respectively. The $x$-coordinate of the incentre of $\\triangle OAB$ is\n(Refer to HKCEE 2006 Paper 2 Q48)",
       "B",
       options=["$0$.", "$6$.", "$8$.", "$12$."],
       correct=2)

# ==================== 10.11 Investigation Task (1 - 4) ====================
N = "10.11 Investigation Task"
K = "investigation_task"
cb.add(K, N, 1, 236, "Investigation Task 1", "short_answer",
       "The centroid of a triangle is a point where three ______ of the triangle intersect.",
       "medians")
cb.add(K, N, 2, 236, "Investigation Task 2", "short_answer",
       "In Figure 1, $\\triangle ABD$, $\\triangle ACE$ and $\\triangle BCF$ are three equilateral triangles erected **externally** on the sides of $\\triangle ABC$. $P$, $Q$ and $R$ are centroids of $\\triangle ABD$, $\\triangle ACE$ and $\\triangle BCF$ respectively.\n(a) Join $PQ$, $PR$ and $QR$. Measure their lengths, correct to the nearest $0.1\\text{ cm}$.\n(b) What kind of triangle is $\\triangle PQR$?",
       "(a) $PQ = PR = QR = 2.6\\text{ cm}$\n(b) equilateral triangle",
       figure=["fig_it_2.png"])
cb.add(K, N, 3, 236, "Investigation Task 3", "short_answer",
       "In Figure 2, $\\triangle ABD$, $\\triangle ACE$ and $\\triangle BCF$ are three equilateral triangles erected **internally** on the sides of $\\triangle ABC$. $P$, $Q$ and $R$ are centroids of $\\triangle ABD$, $\\triangle ACE$ and $\\triangle BCF$ respectively.\n(a) Join $PQ$, $PR$ and $QR$. Measure their lengths, correct to the nearest $0.1\\text{ cm}$.\n(b) What kind of triangle is $\\triangle PQR$?",
       "(a) $PQ = PR = QR = 0.8\\text{ cm}$\n(b) equilateral triangle",
       figure=["fig_it_3.png"])
cb.add(K, N, 4, 236, "Investigation Task 4", "short_answer",
       "From Q2 and Q3, the triangles formed by the centroids are ______ triangles.",
       "equilateral")

if __name__ == "__main__":
    cb.save("3B Ch10 Centres of a Triangle", update_manifest=False)
