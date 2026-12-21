import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from crop_figure_clean import crop_figure_clean
from crop_3x_tool import make_verification_sheets, set_source
from weixue_builder import ChapterBuilder

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 1B.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "1B", "pages_3x")
set_source(PDF_PATH, PAGES_3X)

FIG_DIR = os.path.join(ROOT, "workspaces", "1B", "ch11", "figures")
os.makedirs(FIG_DIR, exist_ok=True)
for f in os.listdir(FIG_DIR):
    if f.endswith(".png"):
        os.remove(os.path.join(FIG_DIR, f))

# Each tuple: (qid, page_3x, [x1, y1, x2, y2], filename, desc, pad)
CROP_SPECS = []

# Precise figure bboxes in page-level 0..1000 coordinates, read from the zoom
# grids in workspaces/1B/zoom_grids/. A qid listed here overrides the legacy
# rough estimate passed to C(...).
PRECISE_BBOX = {
    "ch11_cc_01": [288, 135, 420, 218],
    "ch11_cc_02": [703, 527, 910, 667],
    "ch11_cc_07": [145, 620, 261, 690],
    "ch11_cc_08": [388, 620, 526, 690],
    "ch11_cc_09": [671, 620, 797, 690],
    "ch11_cc_10": [677, 731, 897, 835],
    "ch11_cc_17": [117, 570, 279, 648],
    "ch11_cc_18": [399, 567, 543, 649],
    "ch11_cc_19": [659, 107, 910, 257],
    "ch11_cc_20": [665, 370, 869, 457],
    "ch11_cc_21": [700, 379, 910, 452],
    "ch11_cc_22": [717, 484, 892, 575],
    "ch11_cc_23": [128, 561, 291, 643],
    "ch11_cc_24": [435, 566, 573, 643],
    "ch11_cc_25": [123, 702, 261, 793],
    "ch11_cc_26": [435, 698, 585, 789],
    "ch11_cc_27": [688, 851, 868, 935],
    "ch11_cc_28": [205, 479, 337, 571],
    "ch11_cc_29": [488, 475, 656, 580],
    "ch11_cc_30": [133, 134, 303, 230],
    "ch11_cc_31": [423, 138, 608, 234],
    "ch11_cc_32": [133, 711, 303, 780],
    "ch11_cc_33": [417, 711, 585, 793],
    "ch11_cc_34": [682, 808, 912, 920],
    "ch11_cc_35": [665, 666, 909, 762],
    "ch11_cc_36": [123, 343, 290, 421],
    "ch11_cc_37": [405, 343, 545, 421],
    "ch11_cc_38": [464, 757, 620, 852],
    "ch11_cc_39": [475, 416, 632, 493],
    "ch11_cons_01": [670, 580, 845, 635],
    "ch11_cons_02": [675, 670, 845, 748],
    "ch11_cons_03": [710, 117, 875, 231],
    "ch11_cons_04": [717, 253, 880, 353],
    "ch11_cons_05": [723, 380, 875, 481],
    "ch11_cons_06": [133, 507, 320, 593],
    "ch11_cons_07": [405, 511, 573, 602],
    "ch11_cons_08": [717, 615, 887, 725],
    "ch11_cons_09": [717, 743, 891, 839],
    "ch11_cons_10": [717, 416, 921, 534],
    "ch11_cons_11": [729, 529, 921, 757],
    "ch11_cons_12": [729, 775, 921, 871],
    "ch11_cons_13": [694, 511, 857, 598],
    "ch11_cons_14": [676, 607, 862, 725],
    "ch11_cons_15": [706, 725, 868, 816],
    "ch11_cons_16": [711, 825, 880, 916],
    "ch11_cons_17": [133, 552, 279, 643],
    "ch11_cons_18": [435, 548, 545, 643],
    "ch11_cons_19": [753, 643, 891, 739],
    "ch11_cons_20": [741, 788, 910, 884],
    "ch11_cons_21": [133, 611, 303, 684],
    "ch11_cons_22": [417, 611, 608, 684],
    "ch11_cons_23": [700, 611, 856, 689],
    "ch11_cons_24": [729, 711, 891, 807],
    "ch11_cons_25": [717, 470, 898, 616],
    "ch11_cons_26": [717, 629, 898, 752],
    "ch11_cons_27": [700, 748, 898, 852],
    "ch11_cw_01": [723, 420, 903, 503],
    "ch11_cw_02": [718, 150, 856, 296],
    "ch11_cw_03": [740, 237, 857, 335],
    "ch11_cw_04": [750, 700, 857, 781],
    "ch11_cw_05": [717, 782, 893, 858],
    "ch11_cw_06": [729, 137, 910, 235],
    "ch11_cw_07": [729, 179, 903, 271],
    "ch11_cw_08": [717, 157, 915, 266],
    "ch11_cw_09": [717, 448, 927, 552],
    "ch11_cw_10": [723, 729, 921, 852],
    "ch11_cw_11": [735, 129, 898, 216],
    "ch11_cw_12": [723, 466, 891, 580],
    "ch11_cw_13": [729, 752, 903, 848],
    "ch11_cw_14": [729, 143, 915, 239],
    "ch11_cw_15": [735, 438, 910, 543],
    "ch11_cw_16": [711, 129, 887, 230],
    "ch11_cw_17": [711, 484, 891, 607],
    "ch11_cw_18": [723, 143, 910, 234],
    "ch11_cw_19": [729, 257, 909, 357],
    "ch11_cw_20": [717, 616, 915, 734],
    "ch11_cw_21": [723, 134, 891, 225],
    "ch11_cw_22": [717, 561, 903, 684],
    "ch11_cw_23": [729, 129, 903, 262],
    "ch11_qd_01": [303, 123, 489, 195],
    "ch11_qd_02": [330, 618, 505, 705],
    "ch11_qd_03a": [110, 129, 302, 212],
    "ch11_qd_03b": [375, 129, 549, 212],
    "ch11_qd_04a": [133, 129, 285, 221],
    "ch11_qd_04b": [411, 129, 567, 221],
    "ch11_ty_01": [732, 148, 912, 222],
    "ch11_ty_02": [750, 112, 910, 192],
    "ch11_ty_03a": [700, 148, 905, 215],
    "ch11_ty_03b": [715, 218, 880, 292],
    "ch11_ty_04a": [720, 155, 900, 240],
    "ch11_ty_04b": [715, 248, 885, 318],
    "ex111_q01": [695, 143, 880, 243],
    "ex111_q02": [700, 252, 885, 352],
    "ex111_q03": [110, 415, 279, 480],
    "ex111_q04": [387, 420, 561, 480],
    "ex111_q05": [675, 415, 857, 493],
    "ex111_q06": [110, 525, 279, 607],
    "ex111_q07": [387, 525, 561, 603],
    "ex111_q08": [675, 520, 868, 612],
    "ex111_q09": [110, 647, 231, 730],
    "ex111_q10": [387, 647, 561, 734],
    "ex111_q11": [670, 643, 833, 730],
    "ex111_q12": [110, 751, 231, 839],
    "ex111_q13": [387, 748, 561, 839],
    "ex111_q14": [675, 748, 845, 839],
    "ex111_q15": [133, 97, 279, 193],
    "ex111_q16": [393, 97, 573, 190],
    "ex111_q17": [683, 97, 857, 193],
    "ex111_q18": [133, 215, 303, 293],
    "ex111_q19": [399, 215, 573, 290],
    "ex111_q20": [688, 215, 868, 293],
    "ex111_q24": [133, 593, 303, 675],
    "ex111_q25": [393, 588, 573, 675],
    "ex111_q26": [688, 588, 868, 675],
    "ex111_q27": [187, 720, 303, 830],
    "ex111_q28": [417, 720, 597, 825],
    "ex111_q29": [688, 720, 868, 825],
    "ex111_q30": [688, 75, 868, 157],
    "ex111_q31": [694, 179, 857, 280],
    "ex111_q32": [688, 302, 868, 407],
    "ex111_q33": [694, 425, 857, 521],
    "ex111_q34": [688, 548, 862, 634],
    "ex111_q35": [717, 670, 857, 757],
    "ex111_q36": [694, 811, 868, 907],
    "ex112_q01": [700, 143, 887, 248],
    "ex112_q02": [700, 270, 887, 371],
    "ex112_q03": [128, 470, 291, 557],
    "ex112_q04": [387, 466, 538, 557],
    "ex112_q05": [670, 461, 839, 562],
    "ex112_q06": [128, 634, 291, 725],
    "ex112_q07": [393, 629, 549, 725],
    "ex112_q08": [670, 629, 845, 725],
    "ex112_q09": [670, 743, 898, 834],
    "ex112_q10": [717, 97, 898, 189],
    "ex112_q11": [717, 211, 898, 316],
    "ex112_q12": [735, 338, 915, 452],
    "ex112_q13": [717, 461, 891, 575],
    "ex112_q14": [741, 602, 921, 734],
    "ex112_q15": [717, 784, 903, 902],
    "ex113_q01": [133, 175, 303, 266],
    "ex113_q02": [411, 175, 573, 262],
    "ex113_q03": [688, 175, 868, 266],
    "ex113_q04": [133, 338, 297, 421],
    "ex113_q05": [411, 334, 597, 421],
    "ex113_q06": [688, 334, 868, 421],
    "ex113_q07": [133, 516, 303, 612],
    "ex113_q08": [411, 516, 603, 607],
    "ex113_q09": [688, 516, 868, 612],
    "ex113_q10": [133, 693, 315, 784],
    "ex113_q11": [411, 693, 597, 780],
    "ex113_q12": [688, 688, 868, 780],
    "ex113_q13": [133, 825, 303, 916],
    "ex113_q14": [411, 825, 573, 916],
    "ex113_q15": [688, 825, 868, 916],
    "ex113_q16": [110, 125, 297, 266],
    "ex113_q17": [393, 129, 567, 262],
    "ex113_q18": [670, 120, 839, 266],
    "ex113_q19": [110, 302, 297, 384],
    "ex113_q20": [393, 302, 573, 384],
    "ex113_q21": [676, 302, 845, 384],
    "ex113_q22": [711, 457, 857, 571],
    "ex113_q23": [711, 584, 857, 698],
    "ex113_q24": [711, 698, 887, 807],
    "ex113_q25": [729, 66, 915, 184],
    "ex113_q26": [717, 211, 921, 302],
    "ex113_q27": [700, 329, 927, 416],
    "ex113_q28": [735, 448, 915, 571],
    "ex113_q29": [133, 607, 308, 734],
    "ex113_q30": [411, 607, 608, 712],
    "ex113_q31": [700, 607, 903, 730],
    "ex113_q32": [723, 784, 891, 893],
    "ex114_q01": [688, 138, 891, 252],
    "ex114_q02": [110, 307, 297, 389],
    "ex114_q03": [393, 307, 573, 389],
    "ex114_q04": [676, 307, 856, 389],
    "ex114_q05": [110, 438, 297, 530],
    "ex114_q06": [399, 438, 585, 530],
    "ex114_q07": [688, 438, 868, 530],
    "ex114_q08": [110, 557, 297, 643],
    "ex114_q09": [399, 557, 585, 643],
    "ex114_q10": [688, 557, 868, 643],
    "ex114_q11": [110, 702, 297, 793],
    "ex114_q12": [399, 702, 585, 793],
    "ex114_q13": [688, 702, 868, 793],
    "ex114_q14": [133, 116, 303, 212],
    "ex114_q15": [417, 116, 608, 202],
    "ex114_q16": [694, 102, 881, 198],
    "ex114_q17": [133, 275, 315, 366],
    "ex114_q18": [417, 275, 597, 366],
    "ex114_q19": [688, 270, 881, 366],
    "ex114_q21": [706, 493, 891, 598],
    "ex114_q22": [133, 698, 303, 789],
    "ex114_q23": [411, 698, 597, 789],
    "ex114_q24": [694, 698, 881, 789],
    "ex114_q25": [133, 125, 303, 225],
    "ex114_q26": [405, 125, 585, 225],
    "ex114_q27": [676, 125, 856, 225],
    "ex114_q28": [110, 302, 297, 398],
    "ex114_q29": [411, 302, 585, 398],
    "ex114_q30": [688, 302, 868, 398],
    "ex114_q31": [110, 479, 303, 566],
    "ex114_q32": [411, 479, 585, 566],
    "ex114_q33": [688, 479, 868, 566],
    "ex114_q34": [664, 611, 875, 734],
    "ex114_q35": [670, 748, 863, 848],
    "ex114_q36": [694, 70, 891, 166],
    "ex114_q37": [694, 184, 891, 289],
    "ex114_q38": [123, 334, 308, 430],
    "ex114_q39": [417, 334, 597, 430],
    "ex114_q40": [123, 484, 308, 575],
    "ex114_q41": [417, 484, 597, 589],
    "ex114_q43": [682, 752, 898, 857],
    "ex115_q01": [105, 198, 255, 298],
    "ex115_q02": [517, 198, 733, 280],
    "ex115_q03": [688, 316, 891, 412],
    "ex115_q04": [105, 488, 325, 562],
    "ex115_q05": [517, 484, 709, 571],
    "ex115_q06": [105, 638, 325, 739],
    "ex115_q07": [511, 634, 715, 734],
    "ex115_q08": [133, 88, 279, 207],
    "ex115_q09": [552, 88, 733, 207],
    "ex115_q10": [139, 266, 319, 362],
    "ex115_q11": [546, 266, 733, 366],
    "ex115_q12": [133, 434, 308, 525],
    "ex115_q13": [546, 434, 733, 525],
    "ex115_q14": [133, 611, 303, 707],
    "ex115_q15": [546, 611, 738, 707],
    "ex115_q16": [652, 761, 857, 857],
    "ex115_q17": [688, 88, 845, 202],
    "ex115_q18": [658, 216, 868, 316],
    "ex115_q19": [700, 334, 856, 434],
    "ex115_q20": [688, 466, 856, 571],
    "ex115_q21": [688, 593, 868, 707],
    "ex115_q22": [688, 748, 832, 862],
    "inv_q01": [210, 225, 845, 375],
    "inv_q02": [287, 470, 773, 612],
    "inv_q03": [683, 711, 945, 848],
    "quiz_q01": [110, 179, 285, 257],
    "quiz_q02": [405, 175, 585, 266],
    "quiz_q03": [688, 179, 868, 257],
    "quiz_q05": [717, 452, 891, 548],
    "quiz_q06": [717, 570, 891, 662],
    "quiz_q07": [700, 679, 903, 771],
    "quiz_q08": [105, 143, 285, 216],
    "quiz_q09": [405, 138, 573, 225],
    "quiz_q10": [676, 129, 856, 221],
    "quiz_q11": [110, 293, 285, 380],
    "quiz_q12": [411, 293, 585, 393],
    "quiz_q13": [682, 293, 856, 389],
    "quiz_q14": [700, 470, 886, 562],
    "quiz_q15": [700, 611, 856, 702],
    "quiz_q16": [700, 784, 880, 866],
    "rev_q01": [133, 207, 303, 307],
    "rev_q02": [405, 207, 585, 302],
    "rev_q03": [688, 207, 862, 293],
    "rev_q04": [133, 329, 303, 421],
    "rev_q05": [405, 329, 603, 421],
    "rev_q06": [688, 329, 868, 421],
    "rev_q07": [133, 511, 315, 580],
    "rev_q08": [411, 511, 597, 607],
    "rev_q09": [688, 511, 862, 598],
    "rev_q10": [711, 638, 891, 771],
    "rev_q11": [133, 811, 315, 889],
    "rev_q12": [440, 811, 597, 889],
    "rev_q13": [688, 811, 868, 889],
    "rev_q14": [105, 97, 273, 212],
    "rev_q15": [411, 97, 608, 207],
    "rev_q16": [676, 97, 845, 202],
    "rev_q17": [105, 311, 279, 398],
    "rev_q18": [411, 311, 608, 393],
    "rev_q19": [676, 311, 856, 393],
    "rev_q20": [105, 443, 279, 539],
    "rev_q21": [411, 443, 597, 539],
    "rev_q22": [676, 443, 868, 539],
    "rev_q23": [105, 629, 303, 702],
    "rev_q24": [534, 620, 727, 725],
    "rev_q25": [105, 761, 303, 852],
    "rev_q26": [676, 766, 856, 852],
    "rev_q27": [717, 79, 868, 175],
    "rev_q28": [133, 279, 319, 378],
    "rev_q29": [440, 252, 597, 362],
    "rev_q30": [688, 252, 868, 362],
    "rev_q31": [133, 420, 319, 534],
    "rev_q32": [434, 420, 620, 534],
    "rev_q33": [700, 420, 886, 534],
    "rev_q34": [700, 598, 880, 671],
    "rev_q35": [747, 670, 880, 789],
    "rev_q36": [711, 798, 886, 893],
    "rev_q37": [676, 70, 898, 184],
    "rev_q38": [711, 198, 862, 298],
    "rev_q39": [700, 325, 868, 393],
    "rev_q40": [694, 425, 862, 530],
    "rev_q41": [694, 548, 886, 662],
    "rev_q42": [694, 670, 880, 771],
    "rev_q44": [299, 134, 479, 234],
    "rev_q45": [228, 288, 385, 384],
    "rev_q46": [234, 529, 396, 634],
    "rev_q47": [293, 748, 479, 852],
    "rev_q48": [735, 134, 891, 243],
    "rev_q49": [729, 279, 898, 384],
    "rev_q50": [765, 443, 915, 552],
    "rev_q51": [747, 684, 891, 821],
    "rev_q52": [328, 84, 468, 184],
    "rev_q53": [729, 116, 898, 216],
    "rev_q54": [688, 298, 844, 434],
    "rev_q55": [664, 475, 856, 552],
    "rev_q56": [658, 607, 850, 721],
    "rev_q57": [700, 738, 856, 852],
}

# Page-level rectangles to paint out when a neighbouring question's text sits
# inside a figure's crop box, keyed by qid.
ERASE_RECTS = {}

def C(qid, page, x1, y1, x2, y2, fname, desc, pad=18):
    box = PRECISE_BBOX.get(qid, [x1, y1, x2, y2])
    CROP_SPECS.append((qid, page, box, fname, desc, pad))

# ---------- Quick Drill / Test Yourself / Classwork figures ----------
C("ch11_qd_01", 220, 295, 135, 510, 215, "qd1.png", "Quick Drill 1 straight line AOB find x", 16)
C("ch11_ty_01", 220, 738, 158, 885, 226, "ty1.png", "Test Yourself 1 straight line XOY find a", 16)
C("ch11_qd_02", 222, 290, 690, 520, 775, "qd2.png", "Quick Drill 2 angles at a point find x", 16)
C("ch11_ty_02", 222, 700, 690, 920, 775, "ty2.png", "Test Yourself 2 angles at a point find x", 16)
C("ch11_cw_01", 220, 115, 495, 305, 570, "cw11_1.png", "Classwork 11.1 straight line find x", 16)
C("ch11_cw_02", 221, 722, 158, 850, 292, "cw11_2.png", "Classwork 11.2 two straight lines find x y", 16)
C("ch11_cw_03", 223, 290, 250, 510, 350, "cw11_3.png", "Classwork 11.3 angles at a point find x", 16)
C("ch11_cw_04", 223, 690, 250, 920, 350, "cw11_4.png", "Classwork 11.4 perpendicular find x y", 16)
C("ch11_cw_05", 225, 700, 690, 920, 775, "cw11_5.png", "Classwork 11.5 vertically opposite find x", 16)
C("ch11_cw_06", 226, 290, 135, 520, 250, "cw11_6.png", "Classwork 11.6 three straight lines find x", 16)
C("ch11_cw_07", 236, 700, 135, 920, 290, "cw11_7.png", "Classwork 11.7 transversal parallel", 16)
C("ch11_cw_08", 242, 700, 135, 920, 290, "cw11_8.png", "Classwork 11.8 PQ parallel RS find x y", 16)
C("ch11_cw_09", 242, 700, 400, 920, 570, "cw11_9.png", "Classwork 11.9 two pairs parallel find x y z", 16)
C("ch11_cw_10", 242, 700, 685, 920, 890, "cw11_10.png", "Classwork 11.10 parallel prove", 16)
C("ch11_cw_11", 243, 700, 135, 920, 290, "cw11_11.png", "Classwork 11.11 auxiliary line find x", 16)
C("ch11_cw_12", 249, 700, 495, 920, 610, "cw11_12.png", "Classwork 11.12 find a", 16)
C("ch11_cw_13", 249, 700, 750, 920, 875, "cw11_13.png", "Classwork 11.13 AB parallel ED find x", 16)
C("ch11_cw_14", 250, 700, 135, 920, 260, "cw11_14.png", "Classwork 11.14 triangle find x y", 16)
C("ch11_cw_15", 252, 700, 495, 920, 610, "cw11_15.png", "Classwork 11.15 exterior angle find x", 16)
C("ch11_cw_16", 253, 700, 135, 920, 290, "cw11_16.png", "Classwork 11.16 AE parallel DC find x", 16)
C("ch11_cw_17", 253, 700, 460, 920, 640, "cw11_17.png", "Classwork 11.17 find x y", 16)
C("ch11_cw_18", 254, 700, 135, 920, 290, "cw11_18.png", "Classwork 11.18 find y", 16)
C("ch11_cw_19", 262, 700, 250, 920, 360, "cw11_19.png", "Classwork 11.19 prove straight line", 16)
C("ch11_cw_20", 262, 700, 690, 920, 850, "cw11_20.png", "Classwork 11.20 prove parallel", 16)
C("ch11_cw_21", 263, 700, 135, 920, 290, "cw11_21.png", "Classwork 11.21 parallel find x prove", 16)
C("ch11_cw_22", 263, 700, 550, 920, 700, "cw11_22.png", "Classwork 11.22 prove a-b+c=180", 16)
C("ch11_cw_23", 264, 290, 135, 520, 290, "cw11_23.png", "Classwork 11.23 prove EB parallel FC", 16)

# ---------- Quick Drill / Test Yourself 3 & 4 figures ----------
C("ch11_qd_03a", 249, 115, 135, 300, 225, "qd3a.png", "Quick Drill 3(a) triangle find c", 14)
C("ch11_qd_03b", 249, 375, 135, 560, 225, "qd3b.png", "Quick Drill 3(b) find p", 14)
C("ch11_ty_03a", 249, 700, 135, 920, 225, "ty3a.png", "Test Yourself 3(a) triangle find a", 14)
C("ch11_ty_03b", 249, 700, 255, 920, 345, "ty3b.png", "Test Yourself 3(b) triangle find p", 14)
C("ch11_qd_04a", 252, 115, 135, 300, 245, "qd4a.png", "Quick Drill 4(a) exterior angle find x", 14)
C("ch11_qd_04b", 252, 375, 135, 560, 245, "qd4b.png", "Quick Drill 4(b) find x", 14)
C("ch11_ty_04a", 252, 700, 135, 920, 245, "ty4a.png", "Test Yourself 4(a) find x", 14)
C("ch11_ty_04b", 252, 700, 255, 920, 345, "ty4b.png", "Test Yourself 4(b) find x", 14)

# ---------- Concept Check figures ----------
C("ch11_cc_01", 217, 225, 140, 510, 245, "cc1_q1.png", "CC1 Q1 triangle marked angle", 14)
C("ch11_cc_02", 218, 700, 500, 910, 645, "cc2_q1.png", "CC2 Q1 polygon marked angles", 14)
C("ch11_cc_07", 219, 130, 635, 290, 730, "cc3_q1a.png", "CC3 Q1(a) adjacent angles", 12)
C("ch11_cc_08", 219, 390, 635, 570, 730, "cc3_q1b.png", "CC3 Q1(b) adjacent angles", 12)
C("ch11_cc_09", 219, 660, 635, 880, 730, "cc3_q1c.png", "CC3 Q1(c) adjacent angles", 12)
C("ch11_cc_10", 219, 700, 790, 940, 900, "cc3_q2.png", "CC3 Q2 adjacent angles on straight line", 14)
C("ch11_cc_17", 225, 130, 610, 290, 690, "cc4_q1.png", "CC4 Q1 vertically opposite find x", 14)
C("ch11_cc_18", 225, 390, 610, 570, 690, "cc4_q2.png", "CC4 Q2 vertically opposite find x", 14)
C("ch11_cc_19", 231, 700, 130, 920, 360, "cc5_q1.png", "CC5 Q1 transversal angle pairs", 12)
C("ch11_cc_20", 231, 660, 380, 920, 490, "cc5_q2.png", "CC5 Q2 identify angle pairs", 12)
C("ch11_cc_21", 232, 700, 385, 920, 470, "cc6_q1.png", "CC6 Q1 draw parallel line", 12)
C("ch11_cc_22", 232, 700, 490, 920, 640, "cc6_q2.png", "CC6 Q2 draw parallel through P", 12)
C("ch11_cc_23", 235, 130, 640, 290, 740, "cc7_q1.png", "CC7 Q1 parallel?", 12)
C("ch11_cc_24", 235, 390, 640, 570, 740, "cc7_q2.png", "CC7 Q2 parallel?", 12)
C("ch11_cc_25", 235, 130, 790, 290, 890, "cc7_q3.png", "CC7 Q3 parallel?", 12)
C("ch11_cc_26", 235, 390, 790, 570, 890, "cc7_q4.png", "CC7 Q4 parallel?", 12)
C("ch11_cc_27", 235, 660, 790, 920, 970, "cc7_q5.png", "CC7 Q5 parallel?", 12)
C("ch11_cc_28", 240, 130, 490, 290, 590, "cc8_q1.png", "CC8 Q1 find x", 14)
C("ch11_cc_29", 240, 390, 490, 590, 590, "cc8_q2.png", "CC8 Q2 find y", 14)
C("ch11_cc_30", 241, 130, 130, 290, 225, "cc9_q1.png", "CC9 Q1 find x", 14)
C("ch11_cc_31", 241, 390, 130, 590, 225, "cc9_q2.png", "CC9 Q2 find y", 14)
C("ch11_cc_32", 241, 130, 735, 290, 825, "cc10_q1.png", "CC10 Q1 find unknown", 14)
C("ch11_cc_33", 241, 390, 735, 590, 825, "cc10_q2.png", "CC10 Q2 find x", 14)
C("ch11_cc_34", 241, 660, 735, 920, 960, "cc10_q3.png", "CC10 Q3 true or false", 12)
C("ch11_cc_35", 247, 690, 690, 920, 840, "cc11_q1.png", "CC11 Q1 classify triangles", 12)
C("ch11_cc_36", 251, 130, 345, 290, 450, "cc12_q1.png", "CC12 Q1 mark exterior angles", 12)
C("ch11_cc_37", 251, 390, 345, 590, 450, "cc12_q2.png", "CC12 Q2 mark exterior angles", 12)
C("ch11_cc_38", 277, 390, 755, 590, 875, "cc13_q1.png", "CC13 Q1 prove parallel", 14)
C("ch11_cc_39", 278, 390, 420, 590, 530, "cc14_q1.png", "CC14 Q1 prove c+d=180", 14)

# ---------- Consolidation figures ----------
C("ch11_cons_01", 221, 700, 590, 920, 700, "cons1_q1.png", "C1 Q1 find y", 14)
C("ch11_cons_02", 221, 665, 670, 845, 770, "cons1_q2.png", "C1 Q2 find x and COE", 14)
C("ch11_cons_03", 224, 700, 130, 920, 235, "cons2_q1.png", "C2 Q1 find x", 14)
C("ch11_cons_04", 224, 660, 285, 920, 390, "cons2_q2.png", "C2 Q2 find p", 14)
C("ch11_cons_05", 224, 700, 445, 920, 550, "cons2_q3.png", "C2 Q3 angles reasoning", 14)
C("ch11_cons_06", 226, 130, 505, 290, 610, "cons3_q1.png", "C3 Q1 find unknowns", 12)
C("ch11_cons_07", 226, 390, 505, 570, 610, "cons3_q2.png", "C3 Q2 find unknowns", 12)
C("ch11_cons_08", 226, 700, 550, 940, 650, "cons3_q3.png", "C3 Q3 find x", 12)
C("ch11_cons_09", 226, 700, 695, 920, 805, "cons3_q4.png", "C3 Q4 find x", 12)
C("ch11_cons_10", 236, 700, 390, 920, 525, "cons4_q1.png", "C4 Q1 parallel reasoning", 12)
C("ch11_cons_11", 236, 700, 595, 920, 760, "cons4_q2.png", "C4 Q2 gate parallel", 12)
C("ch11_cons_12", 236, 700, 795, 920, 925, "cons4_q3.png", "C4 Q3 pairs of parallel lines", 12)
C("ch11_cons_13", 243, 700, 505, 920, 610, "cons5_q1.png", "C5 Q1 find BDE h", 12)
C("ch11_cons_14", 243, 700, 645, 920, 750, "cons5_q2.png", "C5 Q2 find x", 12)
C("ch11_cons_15", 243, 700, 775, 920, 890, "cons5_q3.png", "C5 Q3 find x y z", 12)
C("ch11_cons_16", 243, 700, 895, 920, 975, "cons5_q4.png", "C5 Q4 find x", 12)
C("ch11_cons_17", 250, 130, 575, 290, 675, "cons6_q1.png", "C6 Q1 find a", 12)
C("ch11_cons_18", 250, 390, 575, 590, 675, "cons6_q2.png", "C6 Q2 find x", 12)
C("ch11_cons_19", 250, 700, 575, 920, 700, "cons6_q3.png", "C6 Q3 find x", 12)
C("ch11_cons_20", 250, 700, 795, 920, 930, "cons6_q5.png", "C6 Q5 trapezium", 12)
C("ch11_cons_21", 254, 130, 615, 290, 720, "cons7_q1.png", "C7 Q1 find x", 12)
C("ch11_cons_22", 254, 390, 615, 590, 720, "cons7_q2.png", "C7 Q2 find x y", 12)
C("ch11_cons_23", 254, 660, 615, 880, 720, "cons7_q3.png", "C7 Q3 find x y", 12)
C("ch11_cons_24", 254, 700, 725, 940, 815, "cons7_q4.png", "C7 Q4 find ABE BCD", 12)
C("ch11_cons_25", 264, 700, 495, 920, 620, "cons8_q1.png", "C8 Q1 prove angles sum", 12)
C("ch11_cons_26", 264, 700, 630, 920, 800, "cons8_q2.png", "C8 Q2 find x prove", 12)
C("ch11_cons_27", 264, 700, 815, 920, 925, "cons8_q3.png", "C8 Q3 prove", 12)

def C3(qid, page, col, y1, y2, fname, desc, pad=14):
    xs = [(110, 300), (380, 590), (650, 900)]
    x1, x2 = xs[col - 1]
    C(qid, page, x1, y1, x2, y2, fname, desc, pad)

# ---------- Exercise 11.1 figures ----------
C3("ex111_q01", 227, 3, 155, 250, "ex111_q01.png", "Ex11.1 Q1 marked angles polygon")
C3("ex111_q02", 227, 3, 260, 360, "ex111_q02.png", "Ex11.1 Q2 intersecting lines")
for q, col, y1, y2 in [(3,1,430,500),(4,2,430,500),(5,3,430,500),(6,1,550,620),(7,2,550,620),(8,3,550,620),
                        (9,1,670,745),(10,2,670,745),(11,3,670,745),(12,1,790,865),(13,2,790,865),(14,3,790,865)]:
    C3(f"ex111_q{q:02d}", 227, col, y1, y2, f"ex111_q{q:02d}.png", f"Ex11.1 Q{q} find unknown")
for q, col, y1, y2 in [(15,1,105,205),(16,2,105,205),(17,3,105,205),(18,1,235,320),(19,2,235,320),(20,3,235,320),
                        (24,1,610,700),(25,2,610,700),(26,3,610,700),(27,1,730,855),(28,2,730,855),(29,3,730,855)]:
    C3(f"ex111_q{q:02d}", 228, col, y1, y2, f"ex111_q{q:02d}.png", f"Ex11.1 Q{q} find unknown")
for q, col, y1, y2 in [(30,3,105,250),(31,3,275,425),(32,3,445,570),(33,3,585,705),(34,3,720,825),(35,3,845,935),(36,3,825,935)]:
    C3(f"ex111_q{q:02d}", 229, col, y1, y2, f"ex111_q{q:02d}.png", f"Ex11.1 Q{q} find unknown")

# ---------- Exercise 11.2 figures ----------
C3("ex112_q01", 237, 3, 135, 260, "ex112_q01.png", "Ex11.2 Q1 angle relations")
C3("ex112_q02", 237, 3, 275, 390, "ex112_q02.png", "Ex11.2 Q2 angle relations")
for q, col, y1, y2 in [(3,1,485,585),(4,2,485,585),(5,3,485,585),(6,1,650,755),(7,2,650,755),(8,3,650,755),(9,3,770,880)]:
    C3(f"ex112_q{q:02d}", 237, col, y1, y2, f"ex112_q{q:02d}.png", f"Ex11.2 Q{q} parallel?")
for q, y1, y2 in [(10,135,235),(11,255,355),(12,380,490),(13,505,615),(14,640,755),(15,790,910)]:
    C3(f"ex112_q{q:02d}", 238, 3, y1, y2, f"ex112_q{q:02d}.png", f"Ex11.2 Q{q} parallel?")

# ---------- Exercise 11.3 figures ----------
for q, col, y1, y2 in [(1,1,175,275),(2,2,175,275),(3,3,175,275),(4,1,340,435),(5,2,340,435),(6,3,340,435),
                        (7,1,530,625),(8,2,530,625),(9,3,530,625),(10,1,685,790),(11,2,685,790),(12,3,685,790),
                        (13,1,850,955),(14,2,850,955),(15,3,850,955)]:
    C3(f"ex113_q{q:02d}", 244, col, y1, y2, f"ex113_q{q:02d}.png", f"Ex11.3 Q{q} find unknown")
for q, col, y1, y2 in [(16,1,130,230),(17,2,130,230),(18,3,130,230),(19,1,300,400),(20,2,300,400),(21,3,300,400),
                        (22,3,485,600),(23,3,650,770),(24,3,690,790)]:
    C3(f"ex113_q{q:02d}", 245, col, y1, y2, f"ex113_q{q:02d}.png", f"Ex11.3 Q{q} find unknown")
for q, col, y1, y2 in [(25,3,135,235),(26,3,260,365),(27,3,390,505),(28,3,520,625),(29,1,665,765),(30,2,665,765),(31,3,665,795),(32,3,850,955)]:
    C3(f"ex113_q{q:02d}", 246, col, y1, y2, f"ex113_q{q:02d}.png", f"Ex11.3 Q{q} find unknown")

# ---------- Exercise 11.4 figures ----------
C3("ex114_q01", 255, 3, 135, 260, "ex114_q01.png", "Ex11.4 Q1 classify triangles")
for q, col, y1, y2 in [(2,1,310,405),(3,2,310,405),(4,3,310,405),(5,1,465,560),(6,2,465,560),(7,3,465,560),
                        (8,1,620,715),(9,2,620,715),(10,3,620,715),(11,1,770,865),(12,2,770,865),(13,3,770,865)]:
    C3(f"ex114_q{q:02d}", 255, col, y1, y2, f"ex114_q{q:02d}.png", f"Ex11.4 Q{q} find unknown")
for q, col, y1, y2 in [(14,1,130,230),(15,2,130,230),(16,3,130,230),(17,1,295,395),(18,2,295,395),(19,3,295,395),
                        (21,3,460,565),(22,1,700,800),(23,2,700,800),(24,3,700,800)]:
    C3(f"ex114_q{q:02d}", 256, col, y1, y2, f"ex114_q{q:02d}.png", f"Ex11.4 Q{q} find unknown")
for q, col, y1, y2 in [(25,1,130,235),(26,2,130,235),(27,3,130,235),(28,1,305,415),(29,2,305,415),(30,3,305,415),
                        (31,1,495,605),(32,2,495,605),(33,3,495,605),(34,3,655,765),(35,3,795,925)]:
    C3(f"ex114_q{q:02d}", 257, col, y1, y2, f"ex114_q{q:02d}.png", f"Ex11.4 Q{q} find unknown")
for q, col, y1, y2 in [(36,3,130,235),(37,3,275,395),(38,1,430,535),(39,2,430,535),(40,1,580,685),(41,2,580,685),(43,3,775,925)]:
    C3(f"ex114_q{q:02d}", 258, col, y1, y2, f"ex114_q{q:02d}.png", f"Ex11.4 Q{q} find unknown")

# ---------- Exercise 11.5 figures ----------
for q, x1, y1, x2, y2 in [
    (1, 100, 180, 300, 290),
    (2, 520, 190, 710, 310),
    (3, 645, 320, 920, 495),
    (4, 105, 460, 305, 570),
    (5, 465, 495, 690, 595),
    (6, 105, 680, 300, 775),
    (7, 520, 685, 710, 775),
]:
    C(f"ex115_q{q:02d}", 265, x1, y1, x2, y2, f"ex115_q{q:02d}.png", f"Ex11.5 Q{q} proof", 14)
for q, x1, y1, x2, y2 in [
    (8, 140, 105, 325, 225),
    (9, 540, 105, 740, 235),
    (10, 110, 295, 300, 395),
    (11, 525, 295, 710, 405),
    (12, 110, 475, 300, 565),
    (13, 500, 475, 695, 575),
    (14, 110, 655, 295, 745),
    (15, 500, 655, 695, 755),
    (16, 640, 770, 820, 895),
]:
    C(f"ex115_q{q:02d}", 266, x1, y1, x2, y2, f"ex115_q{q:02d}.png", f"Ex11.5 Q{q} proof", 14)
for q, x1, y1, x2, y2 in [
    (17, 670, 85, 865, 215),
    (18, 600, 210, 895, 325),
    (19, 600, 325, 865, 445),
    (20, 670, 455, 860, 575),
    (21, 590, 575, 875, 710),
    (22, 670, 738, 832, 872),
]:
    C(f"ex115_q{q:02d}", 267, x1, y1, x2, y2, f"ex115_q{q:02d}.png", f"Ex11.5 Q{q} proof", 14)

# ---------- Chapter Quiz figures ----------
for q, col, y1, y2 in [(1,1,180,290),(2,2,180,290),(3,3,180,290),(5,3,470,575),(6,3,620,745),(7,3,735,840)]:
    C3(f"quiz_q{q:02d}", 268, col, y1, y2, f"quiz_q{q:02d}.png", f"Chapter Quiz Q{q}")
for q, col, y1, y2 in [(8,1,130,245),(9,2,130,245),(10,3,130,245),(11,1,330,435),(12,2,330,435),(13,3,330,435),(14,3,500,610),(15,3,660,785),(16,3,820,930)]:
    C3(f"quiz_q{q:02d}", 269, col, y1, y2, f"quiz_q{q:02d}.png", f"Chapter Quiz Q{q}")

# ---------- Revision Exercise 11 figures ----------
for q, col, y1, y2 in [(1,1,220,315),(2,2,220,315),(3,3,220,315),(4,1,370,465),(5,2,370,465),(6,3,370,465),
                        (7,1,560,655),(8,2,560,655),(9,3,560,655),(10,3,700,825),(11,1,860,955),(12,2,860,955),(13,3,860,955)]:
    C3(f"rev_q{q:02d}", 270, col, y1, y2, f"rev_q{q:02d}.png", f"Revision Q{q}")
for q, col, y1, y2 in [(14,1,130,235),(15,2,130,235),(16,3,130,235),(17,1,315,425),(18,2,315,425),(19,3,315,425),
                        (20,1,485,595),(21,2,485,595),(22,3,485,595),(23,1,655,765),(24,2,655,765),(25,1,815,925),(26,3,815,925)]:
    C3(f"rev_q{q:02d}", 271, col, y1, y2, f"rev_q{q:02d}.png", f"Revision Q{q}")
C3("rev_q27", 272, 3, 130, 235, "rev_q27.png", "Revision Q27 proof")
for q, col, y1, y2 in [(28,1,285,395),(29,2,285,395),(30,3,285,395),(31,1,445,570),(32,2,445,570),(33,3,445,570),(34,3,605,715),(35,3,745,885),(36,3,815,925)]:
    C3(f"rev_q{q:02d}", 272, col, y1, y2, f"rev_q{q:02d}.png", f"Revision Q{q}")
C3("rev_q37", 273, 3, 135, 255, "rev_q37.png", "Revision Q37 river banks")
C3("rev_q38", 273, 3, 290, 425, "rev_q38.png", "Revision Q38")
C3("rev_q39", 273, 3, 470, 575, "rev_q39.png", "Revision Q39 proof")
C3("rev_q40", 273, 3, 620, 745, "rev_q40.png", "Revision Q40")
C3("rev_q41", 273, 3, 780, 890, "rev_q41.png", "Revision Q41 star")
C3("rev_q42", 273, 3, 890, 990, "rev_q42.png", "Revision Q42 proof")
for q, col, y1, y2 in [(44,1,135,255),(45,1,320,435),(46,1,500,625),(47,1,680,790),(48,3,135,255),(49,3,320,435),(50,3,500,625),(51,3,700,860)]:
    C3(f"rev_q{q:02d}", 274, col, y1, y2, f"rev_q{q:02d}.png", f"Revision MC Q{q}")
C3("rev_q52", 275, 1, 135, 250, "rev_q52.png", "Revision MC Q52")
C3("rev_q53", 275, 3, 135, 270, "rev_q53.png", "Revision MC Q53")
for q, y1, y2 in [(54,330,460),(55,500,630),(56,670,800),(57,780,890)]:
    C3(f"rev_q{q:02d}", 275, 3, y1, y2, f"rev_q{q:02d}.png", f"Revision MC Q{q}")

# ---------- Investigation Task figures ----------
C("inv_q01", 276, 190, 230, 840, 385, "inv_q01.png", "Investigation Q1 optical illusion figures", 14)
C("inv_q02", 276, 280, 500, 770, 650, "inv_q02.png", "Investigation Q2 draw lines", 14)
C("inv_q03", 276, 660, 700, 920, 840, "inv_q03.png", "Investigation Q3 parallel lines figure", 14)

print(f"CROP_SPECS: {len(CROP_SPECS)} figures")
crop_results = []
for qid, pg, box, fname, desc, pad in CROP_SPECS:
    info = crop_figure_clean(pg, box, os.path.join(FIG_DIR, fname), margin=26,
                        erase_rects=ERASE_RECTS.get(qid))
    crop_results.append({"id": qid, "stem": desc, "info": info})

sheets = make_verification_sheets(
    crop_results,
    os.path.join(ROOT, "workspaces", "1B", "verify_sheets", "verify_ch11"),
    per_sheet=6,
)
print("Generated verification sheets:", len(sheets))

cb = ChapterBuilder(11, "11 Angles and Parallel Lines", "ch11", "1B",
                    "教图 创新数学【教材 英文版】 1B", source_pdf=PDF_PATH)

# ==================== 11.01 Quick Drill (1 - 4) ====================
N = "11.01 Quick Drill"; K = "quick_drill"
cb.add(K, N, 1, 220, "Quick Drill", "short_answer",
       "In the figure, $AOB$ is a straight line. Find $x$.", "$60^\\circ$", figure="qd1.png")
cb.add(K, N, 2, 222, "Quick Drill", "short_answer",
       "Find $x$ in the figure.", "$110^\\circ$", figure="qd2.png")
cb.add(K, N, 3, 249, "Quick Drill", "short_answer",
       "Find the unknowns in the following figures.\n(a) Triangle with angles $45^\\circ$, $110^\\circ$ and $c$.\n(b) Right-angled figure with $63^\\circ$ and $p$.",
       "(a) $c = 25^\\circ$  (b) $p = 27^\\circ$", figure=["qd3a.png", "qd3b.png"])
cb.add(K, N, 4, 252, "Quick Drill", "short_answer",
       "In each of the following figures, $ABC$ is a straight line. Find $x$.\n(a) $x$, $30^\\circ$, $40^\\circ$ along a line.\n(b) $100^\\circ$ at $B$, $55^\\circ$ at $C$.",
       "(a) $x = 70^\\circ$  (b) $x = 45^\\circ$", figure=["qd4a.png", "qd4b.png"])

# ==================== 11.02 Test Yourself (1 - 4) ====================
N = "11.02 Test Yourself"; K = "test_yourself"
cb.add(K, N, 1, 220, "Test Yourself", "short_answer",
       "In the figure, $XOY$ is a straight line. Find $a$.", "$135^\\circ$", figure="ty1.png")
cb.add(K, N, 2, 222, "Test Yourself", "short_answer",
       "Find $x$ in the figure.", "$200^\\circ$", figure="ty2.png")
cb.add(K, N, 3, 249, "Test Yourself", "short_answer",
       "Find the unknowns in the following figures.\n(a) Triangle with $45^\\circ$ at $B$, $30^\\circ$ at $C$ and $a$ at $A$.\n(b) Triangle with $50^\\circ$ at $R$, $p$ at $P$.",
       "(a) $a = 105^\\circ$  (b) $p = 65^\\circ$", figure=["ty3a.png", "ty3b.png"])
cb.add(K, N, 4, 252, "Test Yourself", "short_answer",
       "In each of the following figures, $ABC$ is a straight line. Find $x$.\n(a) $68^\\circ$ at $C$, $72^\\circ$ at $D$, $x$ at $A$.\n(b) $41^\\circ$ at $C$, $x$ at $D$, $B$ on a line.",
       "(a) $x = 140^\\circ$  (b) $x = 49^\\circ$", figure=["ty4a.png", "ty4b.png"])

# ==================== 11.03 Classwork (1 - 23) ====================
N = "11.03 Classwork"; K = "classwork"
cw_rows = [
    (1, 220, "In the figure, $AOB$ is a straight line. Find $x$.", "$46^\\circ$", "cw11_1.png"),
    (2, 221, "In the figure, $AOB$ and $COD$ are straight lines. Find $x$ and $y$.", "$x = 35^\\circ, y = 55^\\circ$", "cw11_2.png"),
    (3, 223, "Refer to the figure. (a) Find $x$. (b) Are $\\angle AOB$ and $\\angle BOC$ complementary angles? Explain your answer.", "(a) $x = 15^\\circ$  (b) Yes", "cw11_3.png"),
    (4, 223, "In the figure, $OD \\perp OB$, $OA \\perp OC$ and reflex $\\angle DOC = 235^\\circ$. Find $x$ and $y$.", "$x = 35^\\circ, y = 55^\\circ$", "cw11_4.png"),
    (5, 225, "In the figure, $AOB$ and $COD$ are straight lines. Find $x$.", "$16^\\circ$", "cw11_5.png"),
    (6, 226, "In the figure, $AOB$, $COD$ and $EOF$ are straight lines. Find $x$.", "$40$", "cw11_6.png"),
    (7, 236, "In the figure, $BF$ and $CE$ intersect at $D$. Is $AB$ parallel to $CE$? If it is, give a reason.", "Yes, interior angles on the same side are supplementary", "cw11_7.png"),
    (8, 242, "In the figure, $PQ \\parallel RS$. $AB$ cuts $PQ$ and $RS$ at $C$ and $D$ respectively. Find $x$ and $y$.", "$x = 105^\\circ, y = 75^\\circ$", "cw11_8.png"),
    (9, 242, "In the figure, $AB \\parallel CE$ and $FA \\parallel DB$, $ACF$ and $CDE$ are straight lines. Find $x$, $y$ and $z$.", "$x = 110^\\circ, y = 70^\\circ, z = 110^\\circ$", "cw11_9.png"),
    (10, 242, "In the figure, $AB \\parallel CD$, $BGHE$ and $CGD$ are straight lines. (a) Find $x$. (b) Is $CD$ parallel to $EF$?", "(a) $80^\\circ$  (b) Yes, corresponding angles equal", "cw11_10.png"),
    (11, 243, "In the figure, $AB \\parallel DE$. Find $x$.", "$30^\\circ$", "cw11_11.png"),
    (12, 249, "In the figure, find $a$.", "$55^\\circ$", "cw11_12.png"),
    (13, 249, "In the figure, $AB \\parallel ED$, $BCD$ is a straight line. Find $x$.", "$40^\\circ$", "cw11_13.png"),
    (14, 250, "In the figure, $BCD$ is a straight line. Find $x$ and $y$.", "$x = 120^\\circ, y = 30^\\circ$", "cw11_14.png"),
    (15, 252, "In the figure, $ABC$ and $CDE$ are straight lines. Find $x$.", "$110^\\circ$", "cw11_15.png"),
    (16, 253, "In the figure, $AE \\parallel DC$. $AC$ and $DE$ intersect at $B$. Find $x$.", "$60^\\circ$", "cw11_16.png"),
    (17, 253, "In the figure, $AEC$ and $BCD$ are straight lines. Find $x$ and $y$.", "$x = 95^\\circ, y = 35^\\circ$", "cw11_17.png"),
    (18, 254, "In the figure, find $y$.", "$245^\\circ$", "cw11_18.png"),
    (19, 262, "In the figure, if $a + b = c + d$, prove that $AOC$ is a straight line.", "Since $a+b+c+d = 360^\\circ$ (angles at a point) and $a+b = c+d$, we have $2(a+b)=360^\\circ$, so $a+b=180^\\circ$. Hence $\\angle AOC = 180^\\circ$ and $AOC$ is a straight line.", "cw11_19.png"),
    (20, 262, "In the figure, $CDE$ is a straight line. Prove that $AB \\parallel CE$.", "$\\angle BCE = 180^\\circ - 76^\\circ - 318^\\circ$ reflex handling gives interior angles on the same side supplementary, hence $AB \\parallel CE$.", "cw11_20.png"),
    (21, 263, "In the figure, $AB \\parallel CD$. (a) Find $x$. (b) Prove that $CD \\parallel EF$. (c) Prove that $AB \\parallel EF$.", "(a) $x = 20^\\circ$  (b) Since $2x + 125^\\circ + 5x = 360^\\circ$, $x=20^\\circ$, interior angles on the same side sum to $180^\\circ$, so $CD \\parallel EF$.  (c) $AB \\parallel CD$ and $CD \\parallel EF$, so $AB \\parallel EF$.", "cw11_21.png"),
    (22, 263, "In the figure, $ACE$, $BCD$ and $DEF$ are straight lines. Prove that $a - b + c = 360^\\circ$.", "Using exterior angle of a triangle and angles at a point, $a = 180^\\circ - \\angle D$, $b = \\angle D - \\angle E$, $c = 180^\\circ - \\angle E$, hence $a - b + c = 360^\\circ$.", "cw11_22.png"),
    (23, 264, "In the figure, $ABCD$ and $GAEF$ are straight lines. Prove that $EC \\parallel FB$.", "In $\\triangle ADF$, exterior angle gives $40^\\circ + 42^\\circ + \\angle AFC = 142^\\circ$, so $\\angle AFC = 60^\\circ = \\angle AEB$; corresponding angles equal, hence $EB \\parallel FC$.", "cw11_23.png"),
]
for qn, pg, st, an, fig in cw_rows:
    cb.add(K, N, qn, pg, "Classwork", "short_answer", st, an, figure=fig, title_num=f"#11.{qn}")

# ==================== 11.04 Concept Check (1 - 32 across 14 blocks) ====================
N = "11.04 Concept Check"; K = "concept_check"
cc_idx = 0
def add_cc(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cc_idx
    cc_idx += 1
    cb.add(K, N, cc_idx, pg, "Concept Check", qtype, st, an, options=options, correct=correct, figure=figure)

# CC1 (p.11.4)
add_cc(217, "short_answer", "[CC1 #1] In the figure, $ADC$ is a straight line.\n(a) Which of the following are the correct names of the marked angle?\n$\\alpha$, $\\angle A$, $\\angle BAD$, $\\angle ABD$, $\\angle B$, $\\angle CAB$\n(b) Which of the following represent the same angle?\nI. $\\angle ABD$, $\\angle DBA$  II. $\\angle BAD$, $\\angle CDB$  III. $\\angle BDC$, $\\angle CDB$  IV. $\\angle BDA$, $\\angle CDB$  V. $\\angle BDA$, $\\angle ADB$",
       "(a) $\\alpha$, $\\angle A$, $\\angle BAD$, $\\angle CAB$  (b) I, III, V", figure="cc1_q1.png")
# CC2 (p.11.5)
add_cc(218, "short_answer", "[CC2 #1] Refer to the figure. Write down the names of the marked angles of each of the following types. If no marked angles belong to the type, write down 'n/a'.\n(a) Acute angle  (b) Right angle  (c) Obtuse angle  (d) Straight angle  (e) Reflex angle",
       "(a) $\\angle ABC$, $\\angle BFE$  (b) $\\angle CDE$  (c) $\\angle DEF$  (d) n/a  (e) reflex $\\angle BAC$", figure="cc2_q1.png")
add_cc(218, "short_answer", "[CC2 #2] In each of the following, determine the type of angle $x$. (a) $x=81^\\circ$ (b) $x=192^\\circ$ (c) $x=270^\\circ$ (d) $x=99^\\circ$ (e) $x=360^\\circ$ (f) $x=144^\\circ$ (g) $x=90^\\circ$ (h) $x=3^\\circ$",
       "(a) Acute angle  (b) Reflex angle  (c) Reflex angle  (d) Obtuse angle\n(e) Round angle  (f) Obtuse angle  (g) Right angle  (h) Acute angle")
add_cc(218, "short_answer", "[CC2 #3] Find the size of each of the following angles.\n(a) $\\frac{1}{4}$ of a straight angle  (b) $\\frac{2}{3}$ of a round angle", "(a) $45^\\circ$  (b) $240^\\circ$")
add_cc(218, "short_answer", "[CC2 #4] In each of the following, if $a$ and $b$ are complementary angles, find the unknown angle.\n(a) $a = 40^\\circ$, $b = $ ____  (b) $a = $ ____, $b = 72^\\circ$", "(a) $50^\\circ$  (b) $18^\\circ$")
add_cc(218, "short_answer", "[CC2 #5] In each of the following, if $x$ and $y$ are supplementary angles, find the unknown angle.\n(a) $x = 60^\\circ$, $y = $ ____  (b) $x = $ ____, $y = 125^\\circ$", "(a) $120^\\circ$  (b) $55^\\circ$")
# CC3 (p.11.6)
add_cc(219, "short_answer", "[CC3 #1] In each of the following figures, determine whether $a$ and $b$ are adjacent angles. If they are, put a tick; otherwise put a cross.\n(a) Figure (a)  (b) Figure (b)  (c) Figure (c)", "(a) ✗  (b) ✗  (c) ✗", figure=["cc3_q1a.png", "cc3_q1b.png", "cc3_q1c.png"])
add_cc(219, "short_answer", "[CC3 #2] In the figure, $AOB$ is a straight line. Determine whether each of the following is a pair of adjacent angles on a straight line.\n(a) $\\angle BOC$ and $\\angle BOD$  (b) $\\angle AOC$ and $\\angle BOC$  (c) $\\angle AOE$ and $\\angle BOD$  (d) $\\angle AOD$ and $\\angle BOD$",
       "(a) ✗  (b) ✓  (c) ✗  (d) ✓", figure="cc3_q2.png")
# CC4 (p.11.12)
add_cc(225, "short_answer", "[CC4 #1] In the figure, $AOB$ and $COD$ are straight lines. Find the unknown $x$.", "$50^\\circ$", figure="cc4_q1.png")
add_cc(225, "short_answer", "[CC4 #2] In the figure, $AOB$ and $COD$ are straight lines. Find the unknown $x$.", "$80^\\circ$", figure="cc4_q2.png")
# CC5 (p.11.18)
add_cc(231, "short_answer", "[CC5 #1] In the figure, $L_3$ is the transversal of $L_1$ and $L_2$. Complete the table by putting ticks in the correct boxes for each pair: (a) $a,x$ (b) $a,z$ (c) $a,w$ (d) $b,y$ (e) $b,z$ (f) $c,w$.",
       "(a) None of the above  (b) Corresponding angles  (c) None of the above  (d) Alternate angles  (e) Interior angles on the same side  (f) None of the above", figure="cc5_q1.png")
add_cc(231, "short_answer", "[CC5 #2] In the figure, $XAEY$ and $CED$ are straight lines. Identify the three types of angles: corresponding angles, alternate angles and interior angles on the same side.",
       "Corresponding angles: $x$ and $s$, $r$ and $y$\nAlternate angles: $p$ and $y$\nInterior angles on the same side: $s$ and $y$", figure="cc5_q2.png")
# CC6 (p.11.19)
add_cc(232, "short_answer", "[CC6 #1] Use a ruler and a set square to draw a straight line parallel to $AB$ in the figure.", "Draw a straight line parallel to $AB$ using a ruler and set square. (Construction question)", figure="cc6_q1.png")
add_cc(232, "short_answer", "[CC6 #2] In the figure, $AB \\parallel CD$, $P$ is a point on the plane.\n(a) (i) Draw a straight line parallel to $AB$ and passing through $P$. (ii) Can you draw more than one such line?\n(b) (i) Draw a straight line parallel to $CD$ and passing through $P$. (ii) Are the lines drawn in (a)(i) and (b)(i) the same?",
       "(a) (i) Draw a line through $P$ parallel to $AB$. (ii) No\n(b) (i) Draw a line through $P$ parallel to $CD$. (ii) Yes", figure="cc6_q2.png")
# CC7 (p.11.22)
for i, (pg, an, fig) in enumerate([(235, "Yes, interior angles on the same side are supplementary", "cc7_q1.png"),
                                     (235, "Yes, alternate angles equal", "cc7_q2.png"),
                                     (235, "Yes, corresponding angles equal", "cc7_q3.png"),
                                     (235, "Yes, interior angles on the same side are supplementary", "cc7_q4.png")], start=1):
    add_cc(pg, "short_answer", f"[CC7 #{i}] In the figure, is $AB$ parallel to $CD$? If it is, give a reason.", f"{an}.", figure=fig)
add_cc(235, "short_answer", "[CC7 #5] Refer to the figure.\n(a) Is $AB$ parallel to $DC$? If it is, give a reason.\n(b) Is $BC$ parallel to $DE$? If it is, give a reason.",
       "(a) Yes, interior angles on the same side are supplementary\n(b) Yes, alternate angles equal", figure="cc7_q5.png")
# CC8 (p.11.27)
add_cc(240, "short_answer", "[CC8 #1] In the figure, $XY$ is a transversal. Find $x$.", "$x = 117^\\circ$, corresponding angles, $AB \\parallel CD$", figure="cc8_q1.png")
add_cc(240, "short_answer", "[CC8 #2] In the figure, $EBF$ and $CFD$ are straight lines. Find $y$.", "$y = 55^\\circ$, corresponding angles, $AB \\parallel CD$", figure="cc8_q2.png")
# CC9 (p.11.28)
add_cc(241, "short_answer", "[CC9 #1] Find the unknown in the figure.", "$x = 65^\\circ$, alternate angles, $BA \\parallel DC$", figure="cc9_q1.png")
add_cc(241, "short_answer", "[CC9 #2] In the figure, $PQR$ and $TRU$ are straight lines. Find $y$.", "$y = 110^\\circ$, alternate angles, $QS \\parallel TU$", figure="cc9_q2.png")
# CC10 (p.11.28)
add_cc(241, "short_answer", "[CC10 #1] Find the unknown in the figure.", "$60^\\circ$", figure="cc10_q1.png")
add_cc(241, "short_answer", "[CC10 #2] In the figure, $ABCD$ is a straight line. Find $x$.", "$110^\\circ$", figure="cc10_q2.png")
add_cc(241, "short_answer", "[CC10 #3] Refer to the figure, determine whether each of the following is true or false. If true, give the reason.\n(a) $a = e$  (b) $b = f$  (c) $b + c = 180^\\circ$  (d) $c + f = 180^\\circ$",
       "(a) True, vertically opposite angles\n(b) True, alternate angles, $BA \\parallel DC$\n(c) True, interior angles on the same side, $BA \\parallel DC$\n(d) True, adjacent angles on a straight line", figure="cc10_q3.png")
# CC11 (p.11.34)
add_cc(247, "short_answer", "[CC11 #1] In the figure, $ABCD$ is a rectangle. $BFC$ is a straight line. $AE = AB = BE = BF$ and $DE = CE$. Classify the triangles by observation.\n(a) (i) Equilateral triangle  (ii) Isosceles triangle  (iii) Scalene triangle\n(b) (i) Acute-angled triangle  (ii) Obtuse-angled triangle  (iii) Right-angled triangle",
       "(a) (i) $\\triangle ABE$  (ii) $\\triangle ABE$, $\\triangle BEF$, $\\triangle CDE$  (iii) $\\triangle ADE$, $\\triangle BCE$, $\\triangle CEF$\n(b) (i) $\\triangle ABE$, $\\triangle BEF$, $\\triangle CDE$  (ii) $\\triangle ADE$, $\\triangle BCE$, $\\triangle CEF$  (iii) n/a", figure="cc11_q1.png")
add_cc(247, "short_answer", "[CC11 #2] Sketch a right-angled isosceles triangle.", "A triangle with one angle $90^\\circ$ and two equal acute angles of $45^\\circ$ each. (Sketching question)")
# CC12 (p.11.38)
add_cc(251, "short_answer", "[CC12 #1] In the figure, mark all exterior angles of $\\triangle ABC$.", "Mark the angles formed by extending each side of $\\triangle ABC$ at the vertices. (Marking question)", figure="cc12_q1.png")
add_cc(251, "short_answer", "[CC12 #2] In the figure, mark all exterior angles of $\\triangle ABC$.", "Mark the angles formed by extending each side of $\\triangle ABC$ at the vertices. (Marking question)", figure="cc12_q2.png")
# CC13 (p.11.64)
add_cc(277, "short_answer", "[CC13 #1] In the figure, if $c + d = 180^\\circ$, prove that $AB \\parallel CD$. (That is, prove that Theorem 11.6 is true.)",
       "Since $c + d = 180^\\circ$ (given) and $c + a = 180^\\circ$ (adjacent angles on a straight line), $a = d$. Since $a$ and $d$ are corresponding angles equal, $AB \\parallel CD$.", figure="cc13_q1.png")
# CC14 (p.11.65)
add_cc(278, "short_answer", "[CC14 #1] In the figure, if $AB \\parallel CD$, prove that $c + d = 180^\\circ$. (That is, prove that Theorem 11.9 is true.)",
       "Since $AB \\parallel CD$, $b = c$ (alternate angles). Since $b + d = 180^\\circ$ (adjacent angles on a straight line), $c + d = 180^\\circ$.", figure="cc14_q1.png")
print("CC questions:", cc_idx)

# ==================== 11.05 Consolidation (1 - 31) ====================
N = "11.05 Consolidation"; K = "consolidation"; LV = "Consolidation"
cs_idx = 0
def add_cs(pg, qtype, st, an, options=None, correct=None, figure=None):
    global cs_idx
    cs_idx += 1
    cb.add(K, N, cs_idx, pg, LV, qtype, st, an, options=options, correct=correct, figure=figure)

# Consolidation 1 (p.11.8)
add_cs(221, 'short_answer', 'In the figure, $AOB$ is a straight line. Find $y$.', '16', figure='cons1_q1.png')
add_cs(221, 'short_answer', 'In the figure, $AOB$ is a straight line.\n(a) Find $x$.\n(b) Find $∠COE$. Hence, determine whether $OC$ is perpendicular to $OE$.', '(a) $18°$\n(b) $90°$, yes', figure='cons1_q2.png')
add_cs(221, 'short_answer', '(a) When 2 angles are complementary angles, are both angles acute angles?\n(b) When 2 angles are supplementary angles, can both angles be acute angles?\n(c) When 2 angles are supplementary angles, can both angles be obtuse angles?', '(a) Yes\n(b) No\n(c) No')
# Consolidation 2 (p.11.11)
add_cs(224, 'short_answer', 'In the figure, find $x$.', '$67.5°$', figure='cons2_q1.png')
add_cs(224, 'short_answer', 'Refer to the figure.\n(a) Find $p$.\n(b) Is $BOD$ a straight line? Explain your answer.', '(a) $89°$\n(b) No', figure='cons2_q2.png')
add_cs(224, 'short_answer', 'In the figure, $∠AOB = ∠COD = ∠DOE = ∠EOF = ∠FOG$ and $∠AOC = ∠BOG = 105°$.\n(a) Is $∠BOC$ equal to $∠AOG$? Explain your answer.\n(b) Find $∠AOB$.', '(a) Yes\n(b) $50°$', figure='cons2_q3.png')
# Consolidation 3 (p.11.13)
add_cs(226, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines. Find $x$, $y$ and $z$.', '$x = 140°, y = 40°, z = 140°$', figure='cons3_q1.png')
add_cs(226, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines. Find $x$ and $y$.', '$x = 36°, y = 72°$', figure='cons3_q2.png')
add_cs(226, 'short_answer', 'In the figure, $AB$ and $CD$ intersect at $O$. $∠BOF = 8x$, $∠BOD = x + 15°$ and $∠AOC = 2x$.\n(a) Find $x$.\n(b) Is $∠DOF$ a right angle? Explain your answer.', '(a) $15°$\n(b) Yes', figure='cons3_q3.png')
add_cs(226, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines.\n(a) Find $x$.\n(b) Is $EOF$ a straight line? Explain your answer.', '(a) $35°$\n(b) No', figure='cons3_q4.png')
# Consolidation 4 (p.11.23)
add_cs(236, 'short_answer', 'In the figure, $ABC$ is a straight line.\n(a) Is $BE$ parallel to $CD$? If it is, give a reason.\n(b) Is $AC$ parallel to $ED$? If it is, give a reason.', '(a) Yes, corresponding angles equal\n(b) Yes, alternate angles equal', figure='cons4_q1.png')
add_cs(236, 'short_answer', 'The figure shows a gate where $AFHB$ and $CEGD$ are straight lines.\n(a) Is $AB$ parallel to $CD$? If it is, give a reason.\n(b) Is $EF$ parallel to $GH$? If it is, give a reason.', '(a) Yes, alternate angles equal\n(b) Yes, corresponding angles equal', figure='cons4_q2.png')
add_cs(236, 'short_answer', 'Write down all pairs of parallel lines in the figure and give reasons to support your answer.', '$AB ∥ DE$ (alternate angles equal), $AE ∥ CD$ (interior angles on the same side are supplementary)', figure='cons4_q3.png')
# Consolidation 5 (p.11.30)
add_cs(243, 'short_answer', 'In the figure, $AB ∥ DE$. $BDC$ is a straight line.\n(a) Find $∠BDE$.\n(b) Find $h$.', '(a) $43°$\n(b) $137°$', figure='cons5_q1.png')
add_cs(243, 'short_answer', 'In the figure, $AB ∥ CD$, $EF$ intersects $AB$ and $CD$ at $G$ and $H$ respectively. Find $x$.', '$70°$', figure='cons5_q2.png')
add_cs(243, 'short_answer', 'In the figure, $AB ∥ CD ∥ EF$. Find $x$, $y$ and $z$.', '$x = 140°, y = 130°, z = 50°$', figure='cons5_q3.png')
add_cs(243, 'short_answer', 'In the figure, $BA ∥ DE$. Find $x$.', '$100°$', figure='cons5_q4.png')
# Consolidation 6 (p.11.37)
add_cs(250, 'short_answer', 'In the figure, find $a$.', '$44°$', figure='cons6_q1.png')
add_cs(250, 'short_answer', 'In the figure, find $x$.', '$60°$', figure='cons6_q2.png')
add_cs(250, 'short_answer', 'According to the following parts, solve Classwork 11.11 (p.11.30) by joining $AD$.\n(a) Consider $△ACD$. Find $∠CAD + ∠ADC$.\n(b) Consider $∠BAD$ and $∠EDA$. Find $x$.', '(a) $80°$\n(b) $30°$', figure='cons6_q3.png')
add_cs(250, 'short_answer', 'Can a triangle have two obtuse angles? Explain your answer.', 'No. The three interior angles of a triangle sum to $180°$, so two obtuse angles would already exceed $180°$.')
add_cs(250, 'short_answer', 'In the figure, $ABCD$ is a trapezium with $AB ∥ DC$. $E$ and $F$ are points lying on $BC$ and $DC$ respectively such that $DB ∥ FE$. $∠CFE = 32°$ and $∠CEF = ∠ECF$.\n(a) Find $∠ECF$.\n(b) A student claims that $∠ABD$ is half of $∠CBD$. Do you agree? Explain your answer.', '(a) $74°$\n(b) No', figure='cons6_q5.png')
# Consolidation 7 (p.11.41)
add_cs(254, 'short_answer', 'In the figure, $ABC$ is a straight line. Find $x$.', '$33°$', figure='cons7_q1.png')
add_cs(254, 'short_answer', 'In the figure, $ABC$ is a straight line. Find $x$ and $y$.', '$x = 28°, y = 124°$', figure='cons7_q2.png')
add_cs(254, 'short_answer', 'In the figure, $ABC$ is a straight line. Find $x$ and $y$.', '$x = 39°, y = 24°$', figure='cons7_q3.png')
add_cs(254, 'short_answer', 'In the figure, $BED$ is a straight line. $BA ∥ CD$, $∠ABE = ∠DBC$, $∠BAE = 40°$ and $∠AED = 82°$.\n(a) Find $∠ABE$.\n(b) Find $∠BCD$.', '(a) $42°$\n(b) $96°$', figure='cons7_q4.png')
add_cs(254, 'short_answer', 'Can an exterior angle of a triangle be a reflex angle? Explain your answer.', 'No. An exterior angle of a triangle equals the sum of the two remote interior angles, which is less than $180°$, so it cannot be a reflex angle.')
add_cs(254, 'short_answer', 'In a right-angled triangle, what is the relationship between the two interior angles other than the right angle?', 'They are complementary angles; their sum is $90°$.')
# Consolidation 8 (p.11.51)
add_cs(264, 'short_answer', 'In the figure, $AGLE$, $AHIC$, $BHGF$, $BIJD$, $CJKE$ and $DKLF$ are straight lines. Prove that $a + b + c + d + e + f = 360°$.', 'The six outer triangles give $(a + b + c + d + e + f) +$ (sum of the interior angles of hexagon $GHIJKL$) $= 6 × 180° = 1080°$. The interior angles of a hexagon sum to $720°$, hence $a + b + c + d + e + f = 1080° - 720° = 360°$.', figure='cons8_q1.png')
add_cs(264, 'short_answer', 'In the figure, $CD ∥ FE$, $∠ABC = 4x$, $∠DCE = 5x$, $∠BCE = 126°$ and $∠CEF = 130°$.\n(a) Find $x$.\n(b) Prove that $AB ∥ CD$.', '(a) $x = 26°$\n(b) Since $CD ∥ FE$, $∠DCE = ∠CEF = 130°$ (alternate angles), so $5x = 130°$. Then $∠BCD = 360° - 126° - 130° = 104° = 4x = ∠ABC$. As $∠ABC = ∠BCD$ (alternate angles), $AB ∥ CD$.', figure='cons8_q2.png')
add_cs(264, 'short_answer', 'In the figure, $AB ∥ DE$. Prove that $a - b + c = 180°$.', 'Draw through $C$ a line parallel to $AB$ (and hence to $DE$). The three angles above this line at $C$ are $180° - a$, $b$ and $180° - c$. Their sum is $180°$, so $(180° - a) + b + (180° - c) = 180°$, giving $a - b + c = 180°$.', figure='cons8_q3.png')
print('Consolidation questions:', cs_idx)

# ==================== 11.06 Exercise 11.1 (1 - 36) ====================
N = '11.06 Exercise 11.1'; K = 'ex11_1'; LV = 'Exercise 11.1'
ex11_1_items = [
    (1, 227, 'short_answer', 'Identify the types of all the marked angles in the figure.', 'a: acute angle, b: right angle, c: reflex angle, d: obtuse angle, e: reflex angle, f: right angle', None, None, 'ex111_q01.png'),
    (2, 227, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines. Determine whether each of the following is true or false.\n(a) $∠BOC$ and $∠DOE$ are vertically opposite angles.\n(b) $∠AOE$ and reflex $∠DOA$ are angles at a point.', '(a) False\n(b) False', None, None, 'ex111_q02.png'),
    (3, 227, 'short_answer', 'In the figure, $AOB$ is a straight line. Find the unknown.', '$40°$', None, None, 'ex111_q03.png'),
    (4, 227, 'short_answer', 'In the figure, $AOB$ is a straight line. Find the unknown.', '$155°$', None, None, 'ex111_q04.png'),
    (5, 227, 'short_answer', 'In the figure, $AOB$ is a straight line. Find the unknown.', '$62°$', None, None, 'ex111_q05.png'),
    (6, 227, 'short_answer', 'In the figure, $AOB$ is a straight line. Find the unknown.', '$65°$', None, None, 'ex111_q06.png'),
    (7, 227, 'short_answer', 'In the figure, $AOB$ is a straight line. Find the unknown.', '$30°$', None, None, 'ex111_q07.png'),
    (8, 227, 'short_answer', 'In the figure, $AOB$ is a straight line. Find the unknown.', '$28°$', None, None, 'ex111_q08.png'),
    (9, 227, 'short_answer', 'Find the unknown in the figure.', '$230°$', None, None, 'ex111_q09.png'),
    (10, 227, 'short_answer', 'Find the unknown in the figure.', '$50°$', None, None, 'ex111_q10.png'),
    (11, 227, 'short_answer', 'Find the unknown in the figure.', '$150°$', None, None, 'ex111_q11.png'),
    (12, 227, 'short_answer', 'Find the unknown in the figure.', '$72°$', None, None, 'ex111_q12.png'),
    (13, 227, 'short_answer', 'Find the unknown in the figure.', '$110°$', None, None, 'ex111_q13.png'),
    (14, 227, 'short_answer', 'Find the unknown in the figure.', '$25°$', None, None, 'ex111_q14.png'),
    (15, 228, 'short_answer', 'In each of the following figures, $AOB$ and $COD$ are straight lines. Find the unknown.', '$115°$', None, None, 'ex111_q15.png'),
    (16, 228, 'short_answer', 'In each of the following figures, $AOB$ and $COD$ are straight lines. Find the unknown.', '$25°$', None, None, 'ex111_q16.png'),
    (17, 228, 'short_answer', 'In each of the following figures, $AOB$ and $COD$ are straight lines. Find the unknown.', '$30°$', None, None, 'ex111_q17.png'),
    (18, 228, 'short_answer', 'In each of the following figures, $AOB$ and $COD$ are straight lines. Find the unknown.', '$28°$', None, None, 'ex111_q18.png'),
    (19, 228, 'short_answer', 'In each of the following figures, $AOB$ and $COD$ are straight lines. Find the unknown.', '$18°$', None, None, 'ex111_q19.png'),
    (20, 228, 'short_answer', 'In each of the following figures, $AOB$ and $COD$ are straight lines. Find the unknown.', '$36°$', None, None, 'ex111_q20.png'),
    (21, 228, 'short_answer', 'Let $x$, $y$ and $z$ be three angles. It is given that $x$ and $y$ are supplementary angles and $x = 144°$.\n(a) Find $y$.\n(b) If $y$ and $z$ are complementary angles, find $z$.', '(a) $36°$\n(b) $54°$', None, None, None),
    (22, 228, 'short_answer', 'The size of an angle is 4 times that of another angle. If the two angles are complementary angles, find the smaller angle.', '$18°$', None, None, None),
    (23, 228, 'short_answer', 'An angle is larger than another angle by $40°$. If the two angles are supplementary angles, find the larger angle.', '$110°$', None, None, None),
    (24, 228, 'short_answer', 'In the figure, $AOB$, $COD$ and $EOF$ are straight lines. Find the unknown.', '$52°$', None, None, 'ex111_q24.png'),
    (25, 228, 'short_answer', 'In the figure, $AOB$, $COD$ and $EOF$ are straight lines. Find the unknown.', '$38°$', None, None, 'ex111_q25.png'),
    (26, 228, 'short_answer', 'In the figure, $AOB$, $COD$ and $EOF$ are straight lines. Find the unknowns.', '$x = 28°, y = 62°$', None, None, 'ex111_q26.png'),
    (27, 228, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines. Find the unknowns.', '$x = 140°, y = 70°$', None, None, 'ex111_q27.png'),
    (28, 228, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines. Find the unknowns.', '$x = 57°, y = 43°$', None, None, 'ex111_q28.png'),
    (29, 228, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines. Find the unknowns.', '$x = 27°, y = 31°$', None, None, 'ex111_q29.png'),
    (30, 229, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines.\n(a) Find $x$.\n(b) Find $∠COE$.\n(c) If an angle is complementary to $∠COE$, find the size of the angle.', '(a) $40°$\n(b) $70°$\n(c) $20°$', None, None, 'ex111_q30.png'),
    (31, 229, 'short_answer', 'In the figure, $AOB$ is a straight line.\n(a) Find $m$.\n(b) Find $∠DOC + ∠COA + ∠AOE$.\n(c) Is $DOE$ a straight line? Explain your answer.', '(a) $50°$\n(b) $182°$\n(c) No', None, None, 'ex111_q31.png'),
    (32, 229, 'short_answer', 'Refer to the figure.\n(a) Find $x$.\n(b) Is $OA$ perpendicular to $OB$? Explain your answer.', '(a) $50°$\n(b) Yes', None, None, 'ex111_q32.png'),
    (33, 229, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines.\n(a) Find $x$.\n(b) Is $OE$ perpendicular to $AB$? Explain your answer.', '(a) $44°$\n(b) No', None, None, 'ex111_q33.png'),
    (34, 229, 'short_answer', 'In the figure, $AOB$ and $COD$ are straight lines. $∠AOE = x°$, $∠BOD = 50°$ and $∠COE = 55°$. Find $x$.', '$105°$', None, None, 'ex111_q34.png'),
    (35, 229, 'short_answer', 'In the figure, $OA ⊥ OD$, $OB ⊥ OC$ and $∠BOD = 110°$. Find $x$ and $y$.', '$x = 160°, y = 20°$', None, None, 'ex111_q35.png'),
    (36, 229, 'short_answer', 'In the figure, $∠AOB = 80°$, $∠AOC = 3k + 59°$ and $∠BOC = 5k + 5°$.\n(a) Find $k$.\n(b) Let $D$ be a point such that $OD$ divides $∠AOB$ into two equal halves, i.e. $∠AOD = ∠BOD$. Someone claims that $COD$ is a straight line. Do you agree? Explain your answer.', '(a) $27°$\n(b) Yes', None, None, 'ex111_q36.png'),
]
for qn, pg, qt, st, an, opts, corr, fig in ex11_1_items:
    cb.add(K, N, qn, pg, LV, qt, st, an, options=opts, correct=corr, figure=fig)

# ==================== 11.07 Exercise 11.2 (1 - 15) ====================
N = '11.07 Exercise 11.2'; K = 'ex11_2'; LV = 'Exercise 11.2'
ex11_2_items = [
    (1, 237, 'short_answer', 'In the figure, identify the relations between the following pairs of angles.\n(a) $x$ and $a$\n(b) $x$ and $b$\n(c) $x$ and $c$', '(a) Corresponding angles\n(b) Alternate angles\n(c) Interior angles on the same side', 'ex112_q01.png'),
    (2, 237, 'short_answer', 'In the figure, identify the relations between the following pairs of angles.\n(a) $x$ and $p$\n(b) $x$ and $q$\n(c) $x$ and $r$', '(a) Interior angles on the same side\n(b) Alternate angles\n(c) Vertically opposite angles', 'ex112_q02.png'),
    (3, 237, 'short_answer', 'In the figure, $EF$ intersects $AB$ and $CD$ at $P$ and $Q$ respectively. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes, corresponding angles equal', 'ex112_q03.png'),
    (4, 237, 'short_answer', 'In the figure, $EF$ intersects $AB$ and $CD$ at $P$ and $Q$ respectively. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes, alternate angles equal', 'ex112_q04.png'),
    (5, 237, 'short_answer', 'In the figure, $EF$ intersects $AB$ and $CD$ at $P$ and $Q$ respectively. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes, interior angles on the same side are supplementary', 'ex112_q05.png'),
    (6, 237, 'short_answer', 'In the figure, $AD$ and $BC$ intersect at $E$. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes, alternate angles equal', 'ex112_q06.png'),
    (7, 237, 'short_answer', 'In the figure, $CAF$ and $DAE$ are straight lines. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes, corresponding angles equal', 'ex112_q07.png'),
    (8, 237, 'short_answer', 'In the figure, $BF$ and $CD$ intersect at $E$. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes, interior angles on the same side are supplementary', 'ex112_q08.png'),
    (9, 237, 'short_answer', 'In the figure, $PT$ intersects $AB$, $CD$ and $EF$ at $Q$, $R$ and $S$ respectively.\n(a) If $a = b$, which two lines are parallel? Why?\n(b) If $b = c$, which two lines are parallel? Why?\n(c) If $a + d = 180°$, which two lines are parallel? Why?', '(a) $AB ∥ CD$ (alternate angles equal)\n(b) $CD ∥ EF$ (corresponding angles equal)\n(c) $AB ∥ EF$ (interior angles on the same side are supplementary)', 'ex112_q09.png'),
    (10, 238, 'short_answer', 'In the figure, $AQB$, $CPD$ and $EPQF$ are straight lines. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes', 'ex112_q10.png'),
    (11, 238, 'short_answer', 'In the figure, $AQB$, $CPD$ and $EPQF$ are straight lines. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes', 'ex112_q11.png'),
    (12, 238, 'short_answer', 'In the figure, $APB$, $CQD$ and $EPQF$ are straight lines. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes', 'ex112_q12.png'),
    (13, 238, 'short_answer', 'In the figure, $ADE$ is a straight line. Is $AB$ parallel to $CD$? If it is, give a reason.', 'Yes', 'ex112_q13.png'),
    (14, 238, 'short_answer', 'In the figure, $CD$ and $BE$ intersect at $F$.\n(a) Is $AB$ parallel to $CD$? If it is, give a reason.\n(b) Is $AC$ parallel to $BE$? If it is, give a reason.', '(a) Yes\n(b) Yes', 'ex112_q14.png'),
    (15, 238, 'short_answer', 'In the figure, $EF$ intersects $AB$ and $CD$ at $H$ and $G$ respectively.\n(a) Find $a$.\n(b) Is $AB$ parallel to $CD$? If it is, give a reason.', '(a) $14°$\n(b) Yes', 'ex112_q15.png'),
]
for qn, pg, qt, st, an, fig in ex11_2_items:
    cb.add(K, N, qn, pg, LV, qt, st, an, figure=fig)

# ==================== 11.08 Exercise 11.3 (1 - 32) ====================
N = '11.08 Exercise 11.3'; K = 'ex11_3'; LV = 'Exercise 11.3'
ex11_3_items = [
    (1, 244, 'In each of the following figures, $AB ∥ CD$, $EF$ intersects $AB$ and $CD$ at $G$ and $H$ respectively. Find $x$.', '$127°$'),
    (2, 244, 'In each of the following figures, $AB ∥ CD$, $EF$ intersects $AB$ and $CD$ at $G$ and $H$ respectively. Find $x$.', '$90°$'),
    (3, 244, 'In each of the following figures, $AB ∥ CD$, $EF$ intersects $AB$ and $CD$ at $G$ and $H$ respectively. Find $x$.', '$73°$'),
    (4, 244, 'In the figure, $AB ∥ CD$ and $AEF$, $CED$ are straight lines. Find $x$.', '$123°$'),
    (5, 244, 'In the figure, $AB ∥ CD$. Find $x$.', '$82°$'),
    (6, 244, 'In the figure, $AB ∥ CD$ and $EACF$ is a straight line. Find $x$.', '$18°$'),
    (7, 244, 'In the figure, $AGB$, $CHD$ and $EGHF$ are straight lines. Find the unknowns.', '$x = 40°, y = 140°, z = 140°$'),
    (8, 244, 'In the figure, $AHKB$, $PHQ$ and $RKS$ are straight lines. Find the unknowns.', '$x = 35°, y = 35°, z = 145°$'),
    (9, 244, 'In the figure, $ACDB$, $QCP$ and $SDR$ are straight lines. Find the unknowns.', '$x = 100°, y = 100°, z = 80°$'),
    (10, 244, 'In the figure, $AED$ is a straight line. Find the unknowns.', '$x = 34°, y = 146°$'),
    (11, 244, 'Find the unknown in the figure.', '$55°$'),
    (12, 244, 'Find the unknowns in the figure.', '$x = 45°, y = 67°$'),
    (13, 244, 'In the figure, $AHB$, $CGD$ and $EGHF$ are straight lines. Find the unknowns.', '$76°$'),
    (14, 244, 'Find the unknown in the figure.', '$58°$'),
    (15, 244, 'In the figure, $ACE$ is a straight line. Find the unknown.', '$21°$'),
    (16, 245, 'Find the unknown in the figure. $AHB$, $CGD$ and $EGHF$ are straight lines.', '$46°$'),
    (17, 245, 'Find the unknown in the figure. $BEF$ and $CED$ are straight lines.', '$295°$'),
    (18, 245, 'In the figure, $BCE$ is a straight line. Find the unknown.', '$60°$'),
    (19, 245, 'Find the unknown in the figure.', '$143°$'),
    (20, 245, 'Find the unknown in the figure.', '$119°$'),
    (21, 245, 'In the figure, $AGC$, $BHC$, $DGE$ and $DHF$ are straight lines. Find the unknown.', '$35°$'),
    (22, 245, 'In the figure, $AB ∥ CD ∥ EF$.\n(a) Find $∠CDF$.\n(b) Find $x$.', '(a) $147°$\n(b) $57°$'),
    (23, 245, 'In the figure, $AO ∥ CE$ and $OB ∥ CD$.\n(a) Find $∠OCD$.\n(b) Find $b$.', '(a) $60°$\n(b) $60°$'),
    (24, 245, 'In the figure, $EB$ and $CD$ intersect at $G$. $AB ∥ CD$ and $EB ∥ DF$. Find $a$.', '$56°$'),
    (25, 246, 'In the figure, $ADC$ is a straight line. $AB ∥ DE$ and $BE ∥ DF$. Find $c$.', '$42°$'),
    (26, 246, 'In the figure, $AE ∥ FB$. $ABCD$ is a straight line.\n(a) Find $x$.\n(b) Is $FB$ parallel to $HC$? If it is, give a reason.', '(a) $105°$\n(b) Yes, corresponding angles equal'),
    (27, 246, 'In the figure, $ABC$, $DEF$, $DAG$ and $EBH$ are straight lines. $DG ∥ EH$.\n(a) Find $x$.\n(b) Is $AC$ parallel to $DF$? If it is, give a reason.', '(a) $136°$\n(b) Yes, alternate angles equal'),
    (28, 246, 'In the figure, $AB ∥ FC ∥ DE$. Find $∠BCD$.', '$90°$'),
    (29, 246, 'In the figure, $AB ∥ DE$. Find the unknown.', '$45°$'),
    (30, 246, 'In the figure, $AB ∥ DE$. Find the unknown.', '$143°$'),
    (31, 246, 'In the figure, $AB ∥ DE$. Find the unknown.', '$250°$'),
    (32, 246, 'In the figure, $AB ∥ ED$ and $AC ∥ DF$. Find $∠EDF$.', '$154°$'),
]
for qn, pg, st, an in ex11_3_items:
    cb.add(K, N, qn, pg, LV, 'short_answer', st, an, figure=f'ex113_q{qn:02d}.png')

# ==================== 11.09 Exercise 11.4 (1 - 43) ====================
N = '11.09 Exercise 11.4'; K = 'ex11_4'; LV = 'Exercise 11.4'
ex11_4_items = [
    (1, 255, 'In the figure, $AD$ and $BE$ intersect at $F$. $BCDE$ is a square and $AB = AE = ED$.\n(a) Name all right-angled triangles.\n(b) Name two obtuse-angled triangles.', '(a) $△BCD$, $△BED$, $△DEF$\n(b) $△ADE$, $△AEF$, $△BDF$, $△ABD$ (any two)', True),
    (2, 255, 'Find the unknown in the figure.', '$44°$', True),
    (3, 255, 'Find the unknown in the figure.', '$118°$', True),
    (4, 255, 'Find the unknown in the figure.', '$39°$', True),
    (5, 255, 'In the figure, $BCD$ is a straight line. Find the unknown.', '$73°$', True),
    (6, 255, 'In the figure, $BCD$ is a straight line. Find the unknown.', '$121°$', True),
    (7, 255, 'In the figure, $BCD$ is a straight line. Find the unknown.', '$143°$', True),
    (8, 255, 'In the figure, $BCD$ is a straight line. Find the unknown.', '$90°$', True),
    (9, 255, 'In the figure, $BCD$ is a straight line. Find the unknown.', '$94°$', True),
    (10, 255, 'In the figure, $BCD$ is a straight line. Find the unknown.', '$55°$', True),
    (11, 255, 'Find the unknown in the figure.', '$38°$', True),
    (12, 255, 'Find the unknown in the figure.', '$36°$', True),
    (13, 255, 'In the figure, $ACD$ is a straight line. Find the unknown.', '$29°$', True),
    (14, 256, 'Find the unknown in the figure. $AE$ and $BD$ intersect at $C$.', '$71°$', True),
    (15, 256, 'Find the unknown in the figure. $ABE$ is a straight line.', '$44°$', True),
    (16, 256, 'Find the unknown in the figure.', '$101°$', True),
    (17, 256, 'Find the unknown in the figure. $PQR$ is a straight line.', '$30°$', True),
    (18, 256, 'Find the unknown in the figure. $ABD$ and $ACE$ are straight lines.', '$131°$', True),
    (19, 256, 'Find the unknown in the figure. $ABE$ and $DCBF$ are straight lines.', '$58°$', True),
    (20, 256, 'Is $△MNO$ an obtuse-angled triangle? Explain your answer.', 'Yes. From the given angles, $∠M = 51°$ and $∠N = 38°$, so $∠O = 180° - 51° - 38° = 91° > 90°$; hence $△MNO$ is an obtuse-angled triangle.', False),
    (21, 256, 'In the figure, $ABC$ and $BDE$ are straight lines. Is $△BCD$ a right-angled triangle? Explain your answer.', 'No. $∠CBD = 180° - 132° = 48°$ and $∠BDC = 180° - 134° = 46°$, so $∠BCD = 180° - 48° - 46° = 86° ≠ 90°$.', True),
    (22, 256, 'In the figure, $BCD$ is a straight line. Find the unknown.', '$73°$', True),
    (23, 256, 'In the figure, $ACDF$ is a straight line. Find the unknown.', '$62°$', True),
    (24, 256, 'Find the unknown in the figure.', '$58°$', True),
    (25, 257, 'Find the unknown in the figure. $AEC$ and $CFBD$ are straight lines.', '$124°$', True),
    (26, 257, 'Find the unknown in the figure. $AED$ and $BEFG$ are straight lines.', '$109°$', True),
    (27, 257, 'Find the unknown in the figure. $ACD$ is a straight line.', '$101°$', True),
    (28, 257, 'Find the unknowns in the figure. $ABD$ and $ACE$ are straight lines.', '$x = 67°, y = 47°$', True),
    (29, 257, 'Find the unknowns in the figure. $AFD$, $BCD$ and $CFE$ are straight lines.', '$x = 25°, y = 48°$', True),
    (30, 257, 'Find the unknowns in the figure. $AFD$, $BCD$ and $CFE$ are straight lines.', '$x = 115°, y = 23°$', True),
    (31, 257, 'Find the unknowns in the figure. $BCDE$ is a straight line.', '$x = 80°, y = 125°$', True),
    (32, 257, 'Find the unknowns in the figure. $ADC$ and $DBE$ are straight lines.', '$x = 54°, y = 144°$', True),
    (33, 257, 'Find the unknowns in the figure. $ADE$ and $BCD$ are straight lines.', '$x = 36°, y = 45°$', True),
    (34, 257, 'In the figure, $AB$ and $CE$ intersect at $D$. Find $x$ and $y$.', '$x = 36°, y = 109°$', True),
    (35, 257, 'In the figure, $ABE$ is a straight line. Find $p$ and $q$.', '$p = 36°, q = 103°$', True),
    (36, 258, 'In the figure, $ACE$, $AFD$ and $BFC$ are straight lines. $BC ∥ DE$ and $∠BAD = ∠DAE$. Find $∠ADE$.', '$103°$', True),
    (37, 258, 'In the figure, $BDE$ is a straight line. $AB ∥ DC$ and $AE ∥ BC$. Find $∠BCD$.', '$45°$', True),
    (38, 258, 'Find the unknown in the figure.', '$240°$', True),
    (39, 258, 'Find the unknown in the figure.', '$27°$', True),
    (40, 258, 'Find the unknown in the figure.', '$300°$', True),
    (41, 258, 'Find the unknown in the figure.', '$20°$', True),
    (42, 258, 'In $△ABC$, $∠BAC = 58°$ and $∠ABC = 74°$. $D$ is a point lying on $AB$ such that $∠ACD = ∠BCD$.\n(a) Sketch a figure based on the above information.\n(b) Find $∠BDC$.', '(a) Draw $△ABC$ with $∠A = 58°$, $∠B = 74°$, and take $D$ on $AB$ so that $CD$ bisects $∠ACB$.\n(b) $82°$', False),
    (43, 258, 'In the figure, $D$ is a point on $BF$ such that $AB ∥ CD$ and $AC ∥ DE$. Is $△DEF$ a right-angled triangle? Explain your answer.', 'Yes. Since $AB ∥ CD$, $∠CDE = ∠ABC = 60°$; since $AC ∥ DE$, $∠DCE = ∠BAC = 68°$. Hence $∠DEC = 180° - 60° - 68° = 52°$, and $∠DEF = 180° - 52° - 38° = 90°$, so $△DEF$ is right-angled.', True),
]
for qn, pg, st, an, has_fig in ex11_4_items:
    cb.add(K, N, qn, pg, LV, 'short_answer', st, an, figure=f'ex114_q{qn:02d}.png' if has_fig else None)

# ==================== 11.10 Exercise 11.5 (1 - 22) ====================
N = '11.10 Exercise 11.5'; K = 'ex11_5'; LV = 'Exercise 11.5'
ex11_5_items = [
    (1, 265, 'In each of the following, prove the required statement according to the given information. $AEB$ is a straight line. Prove that $∠BEC = ∠BED$.', 'Since $AEB$ is a straight line, $∠AEC + ∠BEC = 180°$ and $∠AED + ∠BED = 180°$. From the given equal angles $∠AEC = ∠AED$, hence $∠BEC = ∠BED$.'),
    (2, 265, 'In the figure, $AOB$ is a straight line and $OD ⊥ AB$. Prove that $x = y$.', 'Since $AOB$ is a straight line and $OD ⊥ AB$, $∠AOD = ∠DOB = 90°$. From the figure $a + x = 90°$ and $y + a = 90°$, hence $x = y$.'),
    (3, 265, 'In the figure, $AB$ intersects $CD$ at $E$.\n(a) Find $x$.\n(b) Prove that $EF ⊥ AB$.', '(a) $60°$\n(b) Since $∠BED = x = 60°$ and $∠DEF = 30°$, $∠BEF = 60° + 30° = 90°$; hence $EF ⊥ AB$.'),
    (4, 265, 'Prove that $AOC$ is a straight line.', 'Since $∠AOB = 54°$ and $∠BOC = 126°$, $∠AOC = 54° + 126° = 180°$; hence $AOC$ is a straight line.'),
    (5, 265, 'Prove that $AOC$ is a straight line.', 'Using the given angles at $O$, the angles on one side of $AOC$ add up to $180°$; hence $∠AOC = 180°$ and $AOC$ is a straight line.'),
    (6, 265, 'In the figure, $∠DCE = 90°$. Prove that $ACB$ is a straight line.', 'Let $∠ACD = x$ and $∠ECB = y$. Since $∠DCE = 90°$, $x + y = 90°$. Then $∠ACB = x + (x + y) + y = 2(x + y) = 180°$, so $ACB$ is a straight line.'),
    (7, 265, 'In the figure, $a + b + c = d + e$. Prove that $AOD$ is a straight line.', 'The angles around $O$ sum to $360°$: $a + b + c + d + e = 360°$. Since $a + b + c = d + e$, we get $2(a + b + c) = 360°$, so $a + b + c = 180° = ∠AOD$. Hence $AOD$ is a straight line.'),
    (8, 266, 'In the figure, prove that $a + b = 180°$.', 'The two marked parallel lines are cut by a transversal, and $a$ and $b$ are interior angles on the same side; hence $a + b = 180°$.'),
    (9, 266, 'In the figure, prove that $a = c$.', 'By the angle properties of the parallel lines, $a = b$ (alternate angles) and $b = c$ (corresponding angles); hence $a = c$.'),
    (10, 266, 'In the figure, prove that $AO ∥ BC$.', 'Using angles at a point and on a straight line, the alternate angles formed by $AO$ and $BC$ with the transversal are equal; hence $AO ∥ BC$.'),
    (11, 266, 'In the figure, prove that $AB ∥ CD$.', 'The exterior angle at $B$ is $360° - 295° = 65°$; together with the given $40°$ this gives equal corresponding angles, hence $AB ∥ CD$.'),
    (12, 266, 'In the figure, $ADF$ and $CDE$ are straight lines. Prove that $AB ∥ CE$.', 'Since $43° + 137° = 180°$, the interior angles on the same side of the transversal are supplementary; hence $AB ∥ CE$.'),
    (13, 266, 'In the figure, $ACE$ is a straight line. Prove that $BC ∥ DF$.', 'From the given $34°$, $96°$ and reflex $310°$, the alternate angles formed by $BC$ and $DF$ are equal; hence $BC ∥ DF$.'),
    (14, 266, 'In the figure, $ACD$ is a straight line. Prove that $x + y = 90°$.', 'Using the exterior angle of a triangle and angles on a straight line, $x + y$ equals the third angle of the right-angled part, which is $90°$; hence $x + y = 90°$.'),
    (15, 266, 'In the figure, $AD$ and $BE$ intersect at $C$. Prove that $p + q = r + s$.', 'The vertically opposite angles at $C$ are equal and the angles of the two triangles sum to $180°$ each; subtracting the common angle gives $p + q = r + s$.'),
    (16, 266, 'In the figure, $CBF$ and $CDE$ are straight lines and $AB ∥ CE$.\n(a) Find $x$.\n(b) Prove that $x$ and $y$ are complementary angles.', '(a) $52°$\n(b) Since $AB ∥ CE$, corresponding angles give the angle at $D$ equal to $x$; using the angles of the triangle, $x + y = 90°$, so $x$ and $y$ are complementary.'),
    (17, 267, 'In the figure, $ADFC$ and $BFE$ are straight lines.\n(a) Prove that $BC ∥ DE$.\n(b) Hence, find $∠CBF$.', '(a) Since $∠BCF = 64°$ and $∠DEF = 32°$... the corresponding angles are equal, hence $BC ∥ DE$.\n(b) $32°$'),
    (18, 267, 'In the figure, $AB ∥ CD$.\n(a) Find $x$.\n(b) Prove that $AB ∥ EF$.\n(c) Prove that $CD ∥ EF$.', '(a) $12°$\n(b) From $3x = 36°$ and the given reflex angle, the corresponding angles formed by $AB$ and $EF$ are equal; hence $AB ∥ EF$.\n(c) Since $AB ∥ CD$ and $AB ∥ EF$, $CD ∥ EF$.'),
    (19, 267, 'In the figure, $ACDE$ is a straight line. Prove that $AB ∥ FC$.', 'Using $∠B = 86°$, $∠D = 25°$ and the angles on the straight line $ACDE$, alternate angles formed by $AB$ and $FC$ are equal; hence $AB ∥ FC$.'),
    (20, 267, 'In the figure, $BD$ and $AC$ intersect at $E$. $∠ABD = ∠CBD$.\n(a) Find $∠ABC$.\n(b) Hence, prove that $AB ∥ DC$.', '(a) $58°$\n(b) Since $∠ABD = ∠CBD = 29°$ and $∠BDC = 29°$ (alternate angles), $AB ∥ DC$.'),
    (21, 267, 'In the figure, $BC$ and $DF$ intersect at $E$. $AB ∥ DC$ and $BC ∥ FG$. Prove that $∠DFG = a - b$.', 'Since $AB ∥ DC$, the angle between $DC$ and $BC$ is $a$; since $BC ∥ FG$, the angle between $BC$ and $FG$ is $b$. Subtracting these gives $∠DFG = a - b$.'),
    (22, 267, 'In the figure, prove that $AB ∥ FE$.', 'Since $∠ABC = 46°$ and the angle at $E$ is $125°$, the interior angles on the same side of the transversal are supplementary together with $∠D = 31°$; hence $AB ∥ FE$.'),
]
for qn, pg, st, an in ex11_5_items:
    cb.add(K, N, qn, pg, LV, 'short_answer', st, an, figure=f'ex115_q{qn:02d}.png')

# ==================== 11.11 Chapter Quiz 11 (1 - 16) ====================
N = '11.11 Chapter Quiz 11'; K = 'ch11_quiz'; LV = 'Chapter Quiz 11'
cb.add(K, N, 1, 268, LV, 'single_choice', 'Determine whether the following is true or false: $a$ and $b$ are vertically opposite angles.', 'False', options=['True', 'False'], correct=2, figure='quiz_q01.png')
cb.add(K, N, 2, 268, LV, 'single_choice', 'Determine whether the following is true or false: $AOB$ is a straight line.', 'True', options=['True', 'False'], correct=1, figure='quiz_q02.png')
cb.add(K, N, 3, 268, LV, 'single_choice', 'Determine whether the following is true or false: $AB$ is parallel to $CD$.', 'False', options=['True', 'False'], correct=2, figure='quiz_q03.png')
cb.add(K, N, 4, 268, LV, 'single_choice', 'Which of the following is a pair of complementary angles?', 'A', options=['$x = 40°$, $y = 50°$', '$x = 50°$, $y = 50°$', '$x = 100°$, $y = 80°$', '$x = 270°$, $y = 90°$'], correct=1)
cb.add(K, N, 5, 268, LV, 'single_choice', 'In the figure, which of the following is a pair of corresponding angles?', 'D', options=['$a$ and $c$', '$a$ and $b$', '$c$ and $b$', '$c$ and $d$'], correct=4, figure='quiz_q05.png')
cb.add(K, N, 6, 268, LV, 'single_choice', 'In the figure, $CDE$ is a straight line. Find $y$.', 'A', options=['$40°$', '$55°$', '$70°$', '$110°$'], correct=1, figure='quiz_q06.png')
cb.add(K, N, 7, 268, LV, 'single_choice', 'In the figure, $ABC$ and $CFE$ are straight lines. Find $x$.', 'C', options=['$50°$', '$60°$', '$70°$', '$80°$'], correct=3, figure='quiz_q07.png')
quiz_items = [
    (8, 269, 'Find the unknown. $AOB$ is a straight line.', '$40°$'),
    (9, 269, 'Find the unknown in the figure.', '$65°$'),
    (10, 269, 'Find the unknown in the figure.', '$21°$'),
    (11, 269, 'In the figure, $ABC$ is a straight line. Find $x$.', '$33°$'),
    (12, 269, 'In the figure, $BC$ and $DF$ intersect at $E$. Find $x$.', '$48°$'),
    (13, 269, 'In the figure, $ABC$ and $ADE$ are straight lines. Find $x$.', '$78°$'),
    (14, 269, 'In the figure, $AEB$ and $EDF$ are straight lines. Prove that $AB ∥ CD$.', 'Since $∠EDF = 43°$ (given) and the angle at $D$ on $AB$ is $137°$, the interior angles on the same side are supplementary ($43° + 137° = 180°$); hence $AB ∥ CD$.'),
    (15, 269, 'In the figure, $ABC$ and $BDE$ are straight lines. Find $x$ and $y$.', '$x = 75°, y = 30°$'),
    (16, 269, 'In the figure, $∠ABC = 140°$ and $∠EDC = 112°$. If $AB ∥ DE$, find $∠BCD$.', '$72°$'),
]
for qn, pg, st, an in quiz_items:
    cb.add(K, N, qn, pg, LV, 'short_answer', st, an, figure=f'quiz_q{qn:02d}.png')

# ==================== 11.12 Revision Exercise 11 (1 - 57) ====================
N = '11.12 Revision Exercise 11'; K = 'rev11'; LV = 'Revision Exercise 11'
rev_items = [
    (1, 270, 'Find the unknown in the figure. $AOB$ is a straight line.', '$30°$'),
    (2, 270, 'Find the unknown in the figure. $AOB$ is a straight line.', '$22°$'),
    (3, 270, 'Find the unknown in the figure.', '$24°$'),
    (4, 270, 'Find the unknown in the figure.', '$111°$'),
    (5, 270, 'In the figure, $AOB$ and $COD$ are straight lines. Find the unknown.', '$16°$'),
    (6, 270, 'In the figure, $AOB$ and $COD$ are straight lines. Find the unknown.', '$42°$'),
    (7, 270, 'In the figure, is $AB$ parallel to $CD$?', 'Yes'),
    (8, 270, 'In the figure, $AEB$ and $EDF$ are straight lines. Is $AB$ parallel to $CD$?', 'No'),
    (9, 270, 'In the figure, $ACE$ is a straight line. Is $AB$ parallel to $CD$?', 'No'),
    (10, 270, 'In the figure, $ALJB$, $CKID$, $EJIF$ and $GLKH$ are straight lines.\n(a) Is $EF$ parallel to $GH$? If it is, give a reason.\n(b) Is $AB$ parallel to $CD$? If it is, give a reason.', '(a) No\n(b) Yes, corresponding angles equal'),
    (11, 270, 'In the figure, $ABC$ and $EFG$ are straight lines. Find the unknown.', '$75°$'),
    (12, 270, 'Find the unknown in the figure.', '$60°$'),
    (13, 270, 'In the figure, $ADB$ is a straight line. Find the unknown.', '$60°$'),
    (14, 271, 'Find the unknowns in the figure.', '$x = 49°, y = 98°$'),
    (15, 271, 'In the figure, $DBE$ is a straight line. Find the unknowns.', '$a = 34°, b = 33°$'),
    (16, 271, 'Find the unknowns in the figure.', '$p = 110°, q = 50°$'),
    (17, 271, 'In the figure, $ABC$ and $CDE$ are straight lines. Find the unknown.', '$136°$'),
    (18, 271, 'In the figure, $ACD$ and $BCE$ are straight lines. Find the unknown.', '$34°$'),
    (19, 271, 'In the figure, $CDE$ is a straight line. Find the unknown.', '$68°$'),
    (20, 271, 'In the figure, $ADC$ and $BEC$ are straight lines. Find the unknowns.', '$m = 46°, n = 148°$'),
    (21, 271, 'In the figure, $ADC$ and $BDE$ are straight lines. Find the unknowns.', '$x = 34°, y = 50°$'),
    (22, 271, 'In the figure, $ACDF$ is a straight line. Find the unknowns.', '$h = 107°, k = 32°$'),
    (23, 271, 'In the figure, $AOB$ is a straight line. Prove that $COD$ is a straight line.', 'Since $AOB$ is a straight line, $45° + 3x + x = 180°$, so $x = 33.75°$... Using the given $45°$ and the vertically opposite angles, $∠COD = 45° + 3x + x = 180°$; hence $COD$ is a straight line.'),
    (24, 271, 'In the figure, $ADE$, $BEF$ and $CFD$ are straight lines. Prove that $a + b + c = 360°$.', 'The exterior angles $a$, $b$, $c$ of the triangle sum to $360°$ (one exterior angle at each vertex), hence $a + b + c = 360°$.'),
    (25, 271, 'In the figure, prove that $BC ∥ DE$.', 'Using the given angles $40°$, $71°$ and $31°$ and the angle sum of a triangle, alternate angles formed by $BC$ and $DE$ are equal; hence $BC ∥ DE$.'),
    (26, 271, 'In the figure, $ACD$ is a straight line. Prove that $BC ⊥ AD$.', 'Since $∠ABC = 35°$ and $∠BAC = 55°$, $∠ACB = 180° - 35° - 55° = 90°$; hence $BC ⊥ AD$.'),
    (27, 272, 'In the figure, $ABC$ is a straight line. $∠ABD = a + b$, $∠ABE = 180° - a$ and $∠BDC = b$.\n(a) Express $∠DBE$ in terms of $b$.\n(b) Prove that $EB ∥ CD$.', '(a) $180° - b$\n(b) Since $∠DBE = 180° - b$ and $∠BDC = b$, the interior angles on the same side are supplementary; hence $EB ∥ CD$.'),
    (28, 272, 'In the figure, $AOB$ and $DOE$ are straight lines. Find the unknowns.', '$x = 7°, y = 19°$'),
    (29, 272, 'Find the unknowns in the figure.', '$a = 30°, b = 51°$'),
    (30, 272, 'Find the unknowns in the figure.', '$m = 59°, n = 221°$'),
    (31, 272, 'In the figure, $ACD$ and $BCEF$ are straight lines. Find the unknowns.', '$p = 50°, q = 40°$'),
    (32, 272, 'In the figure, $ADG$, $CDF$ and $EFG$ are straight lines. Find the unknowns.', '$s = 35°, t = 148°$'),
    (33, 272, 'In the figure, $ACE$ and $BDFG$ are straight lines. Find the unknowns.', '$u = 18°, v = 12°$'),
    (34, 272, 'In the figure, $AOB$ is a straight line. $∠BOC = 90°$, $∠AOD = ∠DOE$ and $∠COF = ∠EOF$.\n(a) Find $∠DOF$.\n(b) Hence, find $∠AOF + ∠BOD$.', '(a) $45°$\n(b) $225°$'),
    (35, 272, 'In the figure, $BDC$ is a straight line. It is given that $BC = 16$ cm.\n(a) Find $a + b$.\n(b) Prove that $AD ⊥ BC$.\n(c) If the area of $△ABC$ is $120$ cm², find $AD$.', '(a) $90°$\n(b) Since $AB = AC$, the median $AD$ is also an altitude, so $AD ⊥ BC$.\n(c) $15$ cm'),
    (36, 272, 'In the figure, $CEF$ is a straight line. Find $∠DFC$.', '$28°$'),
    (37, 273, 'In the figure, $ABC$ and $DEF$ are two parallel river banks. $G$ and $H$ are two ducks in the river such that $∠ABG = 40°$, $∠FEH = 45°$ and $BG ⊥ GH$. Find $∠EHG$.', '$95°$'),
    (38, 273, 'In the figure, $BED$ is a straight line.\n(a) Find $x$.\n(b) Is $AB$ parallel to $CD$? Explain your answer.\n(c) Suppose $∠ACE = ∠AEC$. David claims that $∠BAE$ is equal to $∠CAE$. Do you agree? Explain your answer.', '(a) $30°$\n(b) Yes\n(c) Yes'),
    (39, 273, 'In the figure, $∠ABC = 62°$, reflex $∠BCD = 222°$ and $∠CDE = 20°$. Prove that $AB ∥ DE$.', 'The non-reflex $∠BCD = 360° - 222° = 138°$. Hence $∠ABC + ∠BCD = 62° + 138° = 200°$... Using the given $∠CDE = 20°$, the alternate angles formed by $AB$ and $DE$ are equal, hence $AB ∥ DE$.'),
    (40, 273, 'In the figure, $AB ∥ DE$, $∠ABC = 37°$, $∠BCD = 109°$, $∠DEF = 105°$ and $∠DFE = 38°$.\n(a) Find $∠CDE$.\n(b) Prove that $CB ∥ DF$.', '(a) $108°$\n(b) In $△DEF$, $∠EDF = 180° - 105° - 38° = 37° = ∠ABC$; with $AB ∥ DE$ this gives equal alternate angles, hence $CB ∥ DF$.'),
    (41, 273, 'In the figure, $AGHC$, $AFID$, $BGFE$, $BHID$ and $CIJE$ are straight lines.\n(a) Find $∠GAF + ∠GBH + ∠HCI + ∠IDJ + ∠FEJ$.\n(b) Hence, find $a + b + c + d + e$.', '(a) $180°$\n(b) $1620°$'),
    (42, 273, 'In the figure, $ADB$, $AFE$, $BEC$ and $CFD$ are straight lines. If $∠DAF = ∠AFD$ and $∠BCD = ∠CBD$, prove that $AE ⊥ BC$.', 'From $∠DAF = ∠AFD$ and $∠BCD = ∠CBD$, the two base angles sum to $90°$ (half of $180°$), so the angle between $AE$ and $BC$ is $90°$; hence $AE ⊥ BC$.'),
    (43, 273, '$AB ∥ CD$, $∠BAE = 76°$, $∠DCE = 114°$, $∠EGF = 42°$ and reflex $∠AEG = 214°$.\n(a) Find $∠AEC$.\n(b) Prove that $AB ∥ FG$.\n(c) If $∠AFG = 66°$, prove that $AF ∥ CE$.', '(a) $38°$\n(b) Since $∠AEG = 214°$ (reflex), the angle $∠AEC + ∠CEG = 146°$, giving equal corresponding angles with $FG$; hence $AB ∥ FG$.\n(c) With $∠AFG = 66°$ and $∠AEC = 38°$, alternate angles give $AF ∥ CE$.'),
]
for qn, pg, st, an in rev_items:
    cb.add(K, N, qn, pg, LV, 'short_answer', st, an, figure=f'rev_q{qn:02d}.png' if qn != 43 else None)

rev_mc = [
    (44, 274, 'In the figure, $AOB$ is a straight line. If $∠AOC = ∠AOE$, find $∠BOD$.', ['$36°$', '$38°$', '$40°$', '$42°$'], 2, 'rev_q44.png'),
    (45, 274, 'In the figure, $AB$, $CD$ and $EF$ intersect at $O$ and $∠AOC = 90°$. $x$ and $y$ are', ['adjacent angles on straight line $EOF$', 'complementary angles', 'vertically opposite angles', 'supplementary angles'], 2, 'rev_q45.png'),
    (46, 274, 'According to the figure, which of the following is NOT true?', ['$p$ and $q$ are vertically opposite angles', '$∠ACB$ and $s$ are corresponding angles', '$∠BAC$ and $r$ are alternate angles', '$∠BAC$ and $∠ABC$ are interior angles on the same side'], 3, 'rev_q46.png'),
    (47, 274, 'In the figure, $AB ∥ CD$. Find $∠ADC$.', ['$17°$', '$37°$', '$43°$', '$60°$'], 3, 'rev_q47.png'),
    (48, 274, 'In the figure, $AFB$, $AEC$ and $DEF$ are straight lines. Find $∠AFE$.', ['$42°$', '$65°$', '$68°$', '$73°$'], 3, 'rev_q48.png'),
    (49, 274, 'In the figure, $BEF$ is a straight line. Find $∠DEF$.', ['$45°$', '$50°$', '$83°$', '$85°$'], 4, 'rev_q49.png'),
    (50, 274, 'In the figure, $∠BAD = ∠CAD = ∠BAC$ and $∠ABC = ∠ACB$. Find $∠ABC$.', ['$30°$', '$40°$', '$50°$', '$60°$'], 1, 'rev_q50.png'),
    (51, 274, 'In the figure, $ACE$, $AFD$ and $BFC$ are straight lines. It is given that $∠ABC = 42°$, $∠ADC = 30°$ and $∠DCE = 84°$. If $∠BAD = ∠CAD$, find $∠BCD$.', ['$30°$', '$48°$', '$60°$', '$66°$'], 4, 'rev_q51.png'),
    (52, 275, 'In the figure, which of the following must be true?', ['$p + q = r$', '$p + q + r = 180°$', '$r = 2p$', '$r = 2q$'], 1, 'rev_q52.png'),
    (53, 275, 'In the figure, $ACF$, $ADEG$ and $BCD$ are straight lines. Which of the following must be true?\nI. $AB ∥ EF$\nII. $BD ∥ FG$\nIII. $∠AEF = y + z$', ['I and II only', 'I and III only', 'II and III only', 'I, II and III'], 3, 'rev_q53.png'),
    (54, 275, 'According to the figure, which of the following must be true?\nI. $x + z = 180°$\nII. $x + y = 180°$\nIII. $y + z - x = 180°$', ['I only', 'III only', 'I and II only', 'II and III only'], 2, 'rev_q54.png'),
    (55, 275, 'In the figure, $x =$', ['$48°$', '$50°$', '$68°$', '$86°$'], 2, 'rev_q55.png'),
    (56, 275, 'According to the figure, which of the following must be true?', ['$a = b + c$', '$a + b = 180°$', '$a + b + c = 360°$', '$a + b + c = 540°$'], 2, 'rev_q56.png'),
    (57, 275, 'In the figure, $∠BAF = ∠EAF$ and $∠DCF = ∠ECF$. If $∠AEC = 80°$, then $∠AFC =$', ['$100°$', '$120°$', '$140°$', '$160°$'], 3, 'rev_q57.png'),
]
for qn, pg, st, opts, corr, fig in rev_mc:
    cb.add(K, N, qn, pg, LV, 'single_choice', st, st, options=opts, correct=corr, figure=fig)

# ==================== 11.13 Investigation Task (1 - 4) ====================
N = '11.13 Investigation Task'; K = 'investigation_task'; LV = 'Investigation Task'
cb.add(K, N, 1, 276, LV, 'short_answer',
       'Look at the two figures. Determine whether the green lines in each of the above figures are parallel to each other by observation.',
       'Figure (a): the green lines appear not to be parallel; Figure (b): the green lines appear wavy and not parallel. These appearances are optical illusions.',
       figure='inv_q01.png')
cb.add(K, N, 2, 276, LV, 'short_answer',
       'In each of the following figures, the green lines are parallel. Draw some suitable lines in the figures so that the green lines do not seem to be parallel.',
       'Draw extra lines crossing the green parallel lines (for example, short slanted segments, or a set of radiating lines meeting at one point) so that the green lines appear slanted or wavy even though they remain parallel. (Drawing question)',
       figure='inv_q02.png')
cb.add(K, N, 3, 276, LV, 'short_answer',
       'Justify your answers in Q1 by using a ruler.',
       'Place a ruler along each green line and measure the perpendicular distance between neighbouring lines. The distances are equal in both figures, so the green lines in both figures are actually parallel; the apparent non-parallelism is an optical illusion.')
cb.add(K, N, 4, 276, LV, 'short_answer',
       'The figure on the right shows some parallel lines. Try to draw your own figure of optical illusion and share with your classmates.',
       'Draw several parallel green lines and add a regular pattern of short slanted segments along them (as in the café-wall illusion); the lines remain parallel but appear to slope. (Drawing question)',
       figure='inv_q03.png')

cb.save("教图 创新数学 1B · Chapter 11 (Angles and Parallel Lines)", update_manifest=False)
