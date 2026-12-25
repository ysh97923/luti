# -*- coding: utf-8 -*-
"""Prepare visual_repair_targets.json and render crisp 0-1000 coordinate grid pages for AI visual bbox reading."""
import collections
import concurrent.futures
import json
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
WS = ROOT / "workspaces" / "2B_TR"
GRID_DIR = WS / "grid_pages"
OUT_JSON = WS / "verify_sheets" / "visual_repair_targets.json"

# All 232 visually-identified defective vec_ crops + 17 missing figure candidates
DEFECTS = {
    # wb (1)
    "wb_wb_06_21": "TEXT_CONTAMINATION: bottom has stem/options/TSA line",
    # prep_ws (4)
    "prep_ws_prep_ws_22_01": "TEXT_CONTAMINATION: top-left clipped 'table.'",
    "prep_ws_prep_ws_23_01": "TEXT_CONTAMINATION: choice sentence leaked below table",
    "prep_ws_prep_ws_23_02": "TEXT_CONTAMINATION: choice sentence leaked below table",
    "prep_ws_prep_ws_23_03": "TEXT_CONTAMINATION: choice sentence leaked below table",
    # exam (1)
    "exam_exam_02_10": "TEXT_CONTAMINATION: (a)/(b) prose leaked between histogram and grid",
    # dse_ws (9)
    "dse_ws_dse_ws_03_02": "TEXT_CONTAMINATION: top-left formula '∠BED = 44°, then ∠CBE ='",
    "dse_ws_dse_ws_03_03": "TEXT_CONTAMINATION: top-left formula 'BF = 40 cm, then DF ='",
    "dse_ws_dse_ws_03_07": "DUPLICATE: verify Q7 diagram on p.38",
    "dse_ws_dse_ws_03_08": "DUPLICATE: verify Q8 diagram on p.38-40",
    "dse_ws_dse_ws_03_13": "CLIPPED: bottom of figure cut off",
    "dse_ws_dse_ws_04_10": "TEXT_CONTAMINATION: top-right stray 'AC'",
    "dse_ws_dse_ws_04_13": "TEXT_CONTAMINATION: top-left stray 'AD/AC ='",
    "dse_ws_dse_ws_06_02": "CLIPPED: only two top arcs visible, bottom cut off",
    "dse_ws_dse_ws_06_05": "CLIPPED: left y-axis label clipped",
    # bridging_ex (6)
    "bridging_ex_bridging_ex_04_13": "CLIPPED+DUPLICATE: 3D solid cut off",
    "bridging_ex_bridging_ex_04_14": "CLIPPED+DUPLICATE: 3D solid cut off",
    "bridging_ex_bridging_ex_10_08": "CLIPPED: top title sliced in half",
    "bridging_ex_bridging_ex_10_13": "CLIPPED: top title sliced in half",
    "bridging_ex_bridging_ex_10_19": "CLIPPED: top title sliced in half",
    "bridging_ex_bridging_ex_10_21": "TEXT_CONTAMINATION: (a) instruction + clipped top text",
    # test_paper (9)
    "test_paper_test_paper_02_09": "TEXT_CONTAMINATION: top edge 'AD : DB = 4 : 1.'",
    "test_paper_test_paper_05_02": "TEXT_CONTAMINATION: bottom 'I. OA ⊥ OD'",
    "test_paper_test_paper_11_04": "CLIPPED: bottom x-axis labels 20..50 sliced",
    "test_paper_test_paper_21_04": "TEXT_CONTAMINATION: top-left clipped text fragment",
    "test_paper_test_paper_28_05": "TEXT_CONTAMINATION: top-left clipped '∠ACD = 30°'",
    "test_paper_test_paper_31_01": "CLIPPED: part (b) diagram cut off at bottom",
    "test_paper_test_paper_33_01": "TEXT_CONTAMINATION: (a)/(b) prose between table and grid",
    "test_paper_test_paper_34_01": "TEXT_CONTAMINATION: prose between tables and grid",
    "test_paper_test_paper_35_01": "CLIPPED: top of y-axis label clipped",
    # qb p01-08 (14)
    "qb_qb_03_58": "CLIPPED: top vertex A and bottom side cut off",
    "qb_qb_04_22": "CLIPPED: only partial diagonal segment shown",
    "qb_qb_06_62": "TEXT_CONTAMINATION: stem text leaked at top",
    "qb_qb_17_38": "TEXT_CONTAMINATION: 'AC = 1/2 AB.' leaked at top-left",
    "qb_qb_19_02": "CLIPPED: left edge cuts radical of √13",
    "qb_qb_19_04": "CLIPPED: right edge cuts 2√1...",
    "qb_qb_19_10": "CLIPPED: right edge cuts letter after 3√5",
    "qb_qb_20_01": "TEXT_CONTAMINATION: sin/cos equations leaked at bottom-left",
    "qb_qb_20_02": "TEXT_CONTAMINATION: tan equations leaked at bottom-left",
    "qb_qb_20_05": "CLIPPED: (a) label cropped off on left",
    "qb_qb_20_06": "CLIPPED: (a) label cropped off on left",
    "qb_qb_20_08": "CLIPPED: (a) label cropped off on left",
    "qb_qb_20_10": "CLIPPED: (a) label cropped off on left",
    "qb_qb_20_15": "CLIPPED: bottom side-length label cut off",
    # qb p09-16 (12)
    "qb_qb_20_20": "CLIPPED: right label 10√... cut off",
    "qb_qb_20_21": "CLIPPED: right label 2√1... cut off",
    "qb_qb_20_36": "SUBITEM_LEAK: stray '11' in top-left",
    "qb_qb_20_37": "SUBITEM_LEAK: stray '9' in top-left",
    "qb_qb_24_51": "CLIPPED: top of picture/frame cut off",
    "qb_qb_24_56": "CLIPPED: top apex of triangle cut off",
    "qb_qb_25_02": "CLIPPED: left vertex B and θ cut off",
    "qb_qb_25_04": "TEXT_CONTAMINATION: stray √57 in bottom-left",
    "qb_qb_25_59": "TEXT_CONTAMINATION: stray 'AB/CD =' top-left",
    "qb_qb_25_60": "TEXT_CONTAMINATION: stray 'AD/AB =' top-left",
    "qb_qb_25_61": "TEXT_CONTAMINATION: stem fragment across top",
    "qb_qb_26_55": "CLIPPED: left and bottom of shaded circle cut off",
    # qb p17-24 (35)
    "qb_qb_27_65": "CLIPPED: sector/circle cut off left and bottom",
    "qb_qb_27_83": "CLIPPED: concentric rings cut off top/left/bottom",
    "qb_qb_27_84": "CLIPPED: concentric rings cut off top/left/bottom",
    "qb_qb_27_90": "TEXT_CONTAMINATION: stem text leaked at top",
    "qb_qb_29_41": "CLIPPED: left and right sides of sector cut off",
    "qb_qb_29_42": "TEXT_CONTAMINATION+CLIPPED: stem text at top, right edge clipped",
    "qb_qb_29_43": "TEXT_CONTAMINATION: stem text leaked at top",
    "qb_qb_31_05": "TEXT_CONTAMINATION: 'Construct a histogram...' between table and grid",
    "qb_qb_31_06": "TEXT_CONTAMINATION: 'Construct a histogram...' between table and grid",
    "qb_qb_31_10": "TEXT_CONTAMINATION: 'Complete the following table.' between histogram and table",
    "qb_qb_32_07": "TEXT_CONTAMINATION: 'Construct a frequency polygon...' between table and grid",
    "qb_qb_32_08": "TEXT_CONTAMINATION: 'Construct a frequency polygon...' between table and grid",
    "qb_qb_32_09": "TEXT_CONTAMINATION+CLIPPED: prose between table and grid + top sliver",
    "qb_qb_32_10": "TEXT_CONTAMINATION: 'Construct a frequency polygon...' between table and grid",
    "qb_qb_32_25": "TEXT_CONTAMINATION: 'Complete the following table.' between graph and table",
    "qb_qb_32_26": "TEXT_CONTAMINATION: 'Complete the following table.' between graph and table",
    "qb_qb_32_27": "TEXT_CONTAMINATION+CLIPPED: prose between stem-and-leaf and grid + title clipped",
    "qb_qb_32_32": "CLIPPED: bottom x-axis title cut off",
    "qb_qb_32_34": "TEXT_CONTAMINATION: 'Complete the following table.' between graph and table",
    "qb_qb_33_09": "TEXT_CONTAMINATION: 'Construct a cumulative...' between table and grid",
    "qb_qb_33_10": "TEXT_CONTAMINATION: 'Construct a cumulative...' between table and grid",
    "qb_qb_33_11": "TEXT_CONTAMINATION: 'Construct a cumulative...' between table and grid",
    "qb_qb_33_12": "TEXT_CONTAMINATION: 'Construct a cumulative...' between table and grid",
    "qb_qb_33_23": "CLIPPED: x-axis title sliced at bottom",
    "qb_qb_33_33": "TEXT_CONTAMINATION: prose between histogram and grid",
    "qb_qb_33_34": "TEXT_CONTAMINATION: prose between histogram and grid",
    "qb_qb_33_35": "TEXT_CONTAMINATION: prose between polygon and grid",
    "qb_qb_33_36": "TEXT_CONTAMINATION: prose between polygon and grid",
    "qb_qb_34_21": "CLIPPED: top chart title sliced",
    "qb_qb_34_22": "CLIPPED: top chart title sliced",
    "qb_qb_34_29": "TEXT_CONTAMINATION: prose between bar chart and grid",
    "qb_qb_35_02": "TEXT_CONTAMINATION: clipped 'mobile phone.' top-left",
    "qb_qb_35_09": "CLIPPED: top chart title sliced",
    "qb_qb_35_10": "CLIPPED: top chart title sliced",
    "qb_qb_35_23": "CLIPPED: bottom x-axis title sliced",
    # lesson_ws (50)
    "lesson_ws_lesson_ws_01_04": "SUBITEM_LEAK: vertical blue margin lines + excessive whitespace",
    "lesson_ws_lesson_ws_10_01": "TEXT_CONTAMINATION: blue bar and stem above polygons",
    "lesson_ws_lesson_ws_11_01": "TEXT_CONTAMINATION: stem leaked left of tiny polygon",
    "lesson_ws_lesson_ws_12_02": "TEXT_CONTAMINATION: stem above diagram",
    "lesson_ws_lesson_ws_12_03": "TEXT_CONTAMINATION: stem + next section Goal/Self Check box",
    "lesson_ws_lesson_ws_12_05": "TEXT_CONTAMINATION+CLIPPED: stem + Goal box, diagram clipped",
    "lesson_ws_lesson_ws_12_06": "TEXT_CONTAMINATION: stem above segment/point",
    "lesson_ws_lesson_ws_19_10": "SUBITEM_LEAK: blue horizontal rule at top",
    "lesson_ws_lesson_ws_19_21": "SUBITEM_LEAK: faint blue horizontal rule at top",
    "lesson_ws_lesson_ws_19_25": "SUBITEM_LEAK: blue horizontal rule at top",
    "lesson_ws_lesson_ws_20_18": "SUBITEM_LEAK: vertical margin lines + excessive whitespace",
    "lesson_ws_lesson_ws_21_01": "TEXT_CONTAMINATION: full stem and (a)/(b) leaked",
    "lesson_ws_lesson_ws_21_02": "CLIPPED: chart title cut off at top",
    "lesson_ws_lesson_ws_21_03": "TEXT_CONTAMINATION: stem leaked above chart",
    "lesson_ws_lesson_ws_22_01": "TEXT_CONTAMINATION: blue rule and stem above table",
    "lesson_ws_lesson_ws_22_02": "TEXT_CONTAMINATION: stem above table and grid",
    "lesson_ws_lesson_ws_22_03": "TEXT_CONTAMINATION: stem above chart",
    "lesson_ws_lesson_ws_22_06": "CLIPPED: chart title sliced at top",
    "lesson_ws_lesson_ws_23_01": "TEXT_CONTAMINATION: stem above and choice sentence below table",
    "lesson_ws_lesson_ws_23_02": "TEXT_CONTAMINATION: choice sentence below table",
    "lesson_ws_lesson_ws_23_03": "TEXT_CONTAMINATION: choice sentence and next section below table",
    "lesson_ws_lesson_ws_23_04": "CLIPPED: partial table fragment",
    "lesson_ws_lesson_ws_23_05": "CLIPPED: middle table fragment without header",
    "lesson_ws_lesson_ws_23_06": "CLIPPED: bottom table fragment without header",
    "lesson_ws_lesson_ws_25_13": "CLIPPED: triangle heavily cut off top/left/bottom",
    "lesson_ws_lesson_ws_26_01": "SUBITEM_LEAK: vertical blue margin lines with tiny figure",
    "lesson_ws_lesson_ws_31_01": "TEXT_CONTAMINATION: includes Q1 stem + neighbor Q2",
    "lesson_ws_lesson_ws_31_03": "TEXT_CONTAMINATION: blue rule and stem above triangle",
    "lesson_ws_lesson_ws_31_13": "SUBITEM_LEAK: writing lines and neighbor Q14 triangle at bottom",
    "lesson_ws_lesson_ws_32_01": "SUBITEM_LEAK: writing lines and neighbor Q2 triangle at bottom",
    "lesson_ws_lesson_ws_34_01": "TEXT_CONTAMINATION: blue rule and stem above polygon",
    "lesson_ws_lesson_ws_35_02": "TEXT_CONTAMINATION: stem above diagram",
    "lesson_ws_lesson_ws_35_03": "TEXT_CONTAMINATION: stem + Goal/Self Check box",
    "lesson_ws_lesson_ws_35_05": "TEXT_CONTAMINATION+CLIPPED: stem + Goal box, diagram clipped",
    "lesson_ws_lesson_ws_35_06": "TEXT_CONTAMINATION+CLIPPED: stem above segment, segment clipped",
    "lesson_ws_lesson_ws_41_07": "SUBITEM_LEAK: blue horizontal rule at top",
    "lesson_ws_lesson_ws_42_07": "SUBITEM_LEAK: blue horizontal rule at top",
    "lesson_ws_lesson_ws_42_09": "SUBITEM_LEAK: blue horizontal rule at top",
    "lesson_ws_lesson_ws_42_11": "SUBITEM_LEAK: blue horizontal rule at top",
    "lesson_ws_lesson_ws_42_18": "SUBITEM_LEAK: blue horizontal rule at top",
    "lesson_ws_lesson_ws_43_08": "SUBITEM_LEAK: vertical blue margin line on right",
    "lesson_ws_lesson_ws_43_22": "SUBITEM_LEAK: vertical blue margin line on right",
    "lesson_ws_lesson_ws_44_03": "TEXT_CONTAMINATION: stem above chart",
    "lesson_ws_lesson_ws_44_05": "CLIPPED: chart title sliced at top",
    "lesson_ws_lesson_ws_45_01": "TEXT_CONTAMINATION: blue rule and stem above tables",
    "lesson_ws_lesson_ws_45_02": "TEXT_CONTAMINATION: stem above table and grid",
    "lesson_ws_lesson_ws_45_03": "TEXT_CONTAMINATION: stem above table and grid",
    "lesson_ws_lesson_ws_46_01": "TEXT_CONTAMINATION: stem above and choice sentence below table",
    "lesson_ws_lesson_ws_46_02": "TEXT_CONTAMINATION: choice sentence below table",
    "lesson_ws_lesson_ws_46_03": "TEXT_CONTAMINATION: choice sentence below table",
    # further_practice (91)
    "further_practice_further_practice_01_12": "CLIPPED: bottom half of triangle cut off",
    "further_practice_further_practice_02_19": "CLIPPED: bottom-right vertex cut off",
    "further_practice_further_practice_03_04": "CLIPPED: bottom labels B, E cut off",
    "further_practice_further_practice_03_08": "CLIPPED: figure cut off on all sides",
    "further_practice_further_practice_07_07": "TEXT_CONTAMINATION: stem leaked above table",
    "further_practice_further_practice_08_12": "CLIPPED: bottom half of triangle cut off",
    "further_practice_further_practice_08_15": "CLIPPED: almost entire triangle cut off",
    "further_practice_further_practice_08_21": "CLIPPED: bottom portion of triangle cut off",
    "further_practice_further_practice_08_26": "CLIPPED: bottom vertex cut off",
    "further_practice_further_practice_09_01": "TEXT_CONTAMINATION+CLIPPED: stem on left, bottom labels cut off",
    "further_practice_further_practice_09_03": "CLIPPED: bottom half of triangle cut off",
    "further_practice_further_practice_09_05": "CLIPPED: bottom half of figure cut off",
    "further_practice_further_practice_09_08": "CLIPPED: bottom portion cut off",
    "further_practice_further_practice_09_09": "CLIPPED: bottom half of triangle cut off",
    "further_practice_further_practice_12_01": "TEXT_CONTAMINATION: clipped stem above segment/box",
    "further_practice_further_practice_18_19": "TEXT_CONTAMINATION: stray 'f' on far left",
    "further_practice_further_practice_18_20": "TEXT_CONTAMINATION: clipped stem on left",
    "further_practice_further_practice_18_21": "CLIPPED: bottom half cut off, top label B clipped",
    "further_practice_further_practice_19_01": "SUBITEM_LEAK: includes neighbor Q2 checkbox and sector",
    "further_practice_further_practice_19_03": "SUBITEM_LEAK: includes two sectors and checkbox",
    "further_practice_further_practice_19_05": "TEXT_CONTAMINATION: clipped stem above circle",
    "further_practice_further_practice_19_13": "CLIPPED: bottom edge and right-angle markers cut off",
    "further_practice_further_practice_19_23": "CLIPPED: bottom arc of circle cut off",
    "further_practice_further_practice_19_24": "TEXT_CONTAMINATION: clipped stem on left",
    "further_practice_further_practice_19_26": "CLIPPED: bottom edge of circle cut off",
    "further_practice_further_practice_19_29": "CLIPPED: bottom arc of outer sector cut off",
    "further_practice_further_practice_19_34": "CLIPPED: bottom vertex cut off",
    "further_practice_further_practice_20_01": "TEXT_CONTAMINATION+CLIPPED: stem on left, cylinder clipped at bottom",
    "further_practice_further_practice_20_02": "CLIPPED: bottom half of cylinder cut off",
    "further_practice_further_practice_20_04": "CLIPPED: bottom half of horizontal cylinder cut off",
    "further_practice_further_practice_20_06": "CLIPPED: bottom half of cylinder cut off",
    "further_practice_further_practice_20_10": "CLIPPED: bottom edge of horizontal cylinder cut off",
    "further_practice_further_practice_20_12": "CLIPPED: bottom half of slanted cylinder cut off",
    "further_practice_further_practice_20_13": "CLIPPED: bottom edge of cylinder cut off",
    "further_practice_further_practice_20_18": "TEXT_CONTAMINATION+CLIPPED: stem above, container clipped at bottom",
    "further_practice_further_practice_21_03": "TEXT_CONTAMINATION: clipped stem above table",
    "further_practice_further_practice_21_04": "CLIPPED: chart title cut off at top",
    "further_practice_further_practice_21_05": "CLIPPED: chart title cut off at top",
    "further_practice_further_practice_22_01": "TEXT_CONTAMINATION: stem above tables",
    "further_practice_further_practice_22_03": "TEXT_CONTAMINATION: clipped stem above table",
    "further_practice_further_practice_22_09": "TEXT_CONTAMINATION: clipped stem above chart",
    "further_practice_further_practice_23_02": "CLIPPED: caption clipped on right",
    "further_practice_further_practice_23_04": "CLIPPED: chart title cut off at top",
    "further_practice_further_practice_23_05": "CLIPPED: chart title cut off at top",
    "further_practice_further_practice_24_11": "CLIPPED: bottom vertex cut off",
    "further_practice_further_practice_25_13": "CLIPPED: bottom half of triangle cut off",
    "further_practice_further_practice_25_16": "CLIPPED: bottom half of figure cut off",
    "further_practice_further_practice_26_02": "TEXT_CONTAMINATION: stem text on left",
    "further_practice_further_practice_26_11": "TEXT_CONTAMINATION: stray 'on AE' top-left",
    "further_practice_further_practice_26_12": "TEXT_CONTAMINATION: full stem and (a)-(c) on left",
    "further_practice_further_practice_31_07": "CLIPPED: bottom half of figure cut off",
    "further_practice_further_practice_31_08": "CLIPPED: bottom half of both triangles cut off",
    "further_practice_further_practice_31_11": "CLIPPED: bottom half of figure cut off",
    "further_practice_further_practice_31_19": "MISPLACED: duplicate crop of 31_02",
    "further_practice_further_practice_31_21": "CLIPPED: bottom half of triangle cut off",
    "further_practice_further_practice_31_24": "CLIPPED: bottom portion cut off",
    "further_practice_further_practice_33_22": "CLIPPED: almost entire figure cut off",
    "further_practice_further_practice_33_26": "TEXT_CONTAMINATION: clipped stem above diagram",
    "further_practice_further_practice_34_01": "TEXT_CONTAMINATION: clipped stem above pentagon",
    "further_practice_further_practice_34_02": "CLIPPED: bottom half of polygon cut off",
    "further_practice_further_practice_34_03": "CLIPPED: bottom half of polygon cut off",
    "further_practice_further_practice_34_04": "CLIPPED: almost entire polygon cut off",
    "further_practice_further_practice_34_21": "CLIPPED: bottom half of polygon cut off",
    "further_practice_further_practice_34_23": "CLIPPED: bottom half of polygon cut off",
    "further_practice_further_practice_34_25": "TEXT_CONTAMINATION+CLIPPED: stem on left, bottom cut off",
    "further_practice_further_practice_36_09": "CLIPPED: bottom portion of sector cut off",
    "further_practice_further_practice_36_24": "CLIPPED: bottom labels cut off",
    "further_practice_further_practice_36_25": "CLIPPED: bottom labels cut off",
    "further_practice_further_practice_36_27": "TEXT_CONTAMINATION: clipped stem above square",
    "further_practice_further_practice_37_07": "CLIPPED: bottom half of composite circles cut off",
    "further_practice_further_practice_37_08": "CLIPPED: bottom half of shaded figure cut off",
    "further_practice_further_practice_37_09": "CLIPPED: bottom arc of outer circle cut off",
    "further_practice_further_practice_37_10": "CLIPPED: bottom half of figure cut off",
    "further_practice_further_practice_37_14": "CLIPPED: bottom half of sector cut off",
    "further_practice_further_practice_37_19": "TEXT_CONTAMINATION+CLIPPED: stem on left, bottom clipped",
    "further_practice_further_practice_37_20": "CLIPPED: bottom labels sliced",
    "further_practice_further_practice_37_29": "CLIPPED: bottom portion of circle cut off",
    "further_practice_further_practice_37_31": "TEXT_CONTAMINATION: clipped stem on left",
    "further_practice_further_practice_38_12": "CLIPPED: bottom half of 3D solid cut off",
    "further_practice_further_practice_38_19": "TEXT_CONTAMINATION: clipped stem on left of pipe",
    "further_practice_further_practice_38_22": "TEXT_CONTAMINATION: full stem text on left",
    "further_practice_further_practice_38_27": "CLIPPED: bottom half of both cylinders cut off",
    "further_practice_further_practice_39_02": "CLIPPED: chart title cut off at top",
    "further_practice_further_practice_39_04": "CLIPPED: chart title cut off at top",
    "further_practice_further_practice_39_07": "CLIPPED: chart title sliced at top",
    "further_practice_further_practice_40_01": "TEXT_CONTAMINATION: clipped stem above tables",
    "further_practice_further_practice_41_01": "TEXT_CONTAMINATION: clipped stem above bar chart",
    "further_practice_further_practice_41_07": "TEXT_CONTAMINATION: clipped sentence at bottom below pie charts",
    "further_practice_further_practice_41_09": "TEXT_CONTAMINATION: stem leaked above table",
    # Missing figure candidates (17)
    "qb_qb_06_09": "MISSING: check if diagram/options have figures on p.184",
    "qb_qb_17_09": "MISSING: check construction diagram on p.547",
    "qb_qb_17_34": "MISSING: check construction diagram on p.559",
    "further_practice_further_practice_01_10": "MISSING: In the figure, ADC is a straight line...",
    "further_practice_further_practice_09_04": "MISSING: In the figure, ∠ABC = ∠CAD...",
    "further_practice_further_practice_10_03": "MISSING: Find y in the figure.",
    "further_practice_further_practice_13_33": "MISSING: check if diagram exists (may be sketch-yourself)",
    "further_practice_further_practice_19_02": "MISSING: shaded region sector Q2 on p.384",
    "further_practice_further_practice_19_04": "MISSING: shaded region sector Q4 on p.384",
    "further_practice_further_practice_20_03": "MISSING: cylinder Q3 on p.419",
    "further_practice_further_practice_27_01": "MISSING: In the figure, ABC and DCI...",
    "further_practice_further_practice_33_01": "MISSING: Find t in the figure.",
    "further_practice_further_practice_33_12": "MISSING: In the figure, AFH and EFG...",
    "further_practice_further_practice_33_15": "MISSING: Find k in the figure.",
    "further_practice_further_practice_34_13": "MISSING: pentagon ABCDE on p.669",
    "dse_ws_dse_ws_03_12": "MISSING: equilateral triangles ABC & DEF on p.44",
    "bridging_ex_bridging_ex_09_04": "MISSING: Refer to the figure Q4 on p.192",
}


def draw_grid_page(args):
    src_png, out_png = args
    if out_png.exists() and out_png.stat().st_size > 10000:
        return True
    im = Image.open(src_png).convert("RGB")
    w, h = im.size
    draw = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("arial.ttf", max(14, int(w * 0.015)))
    except Exception:
        font = ImageFont.load_default()

    # Minor grid every 10 (faint cyan) and major grid every 50 (blue)
    for g in range(10, 1000, 10):
        x = int(round(g * w / 1000.0))
        y = int(round(g * h / 1000.0))
        if g % 50 == 0:
            col = (59, 130, 246)
            lw = 2 if g % 100 == 0 else 1
            draw.line([(x, 0), (x, h)], fill=col, width=lw)
            draw.line([(0, y), (w, y)], fill=col, width=lw)
            lbl = str(g)
            # Label top, bottom, left, right
            draw.rectangle([x - 16, 2, x + 20, 22], fill=(255, 255, 255))
            draw.text((x - 14, 3), lbl, fill=(220, 38, 38), font=font)
            draw.rectangle([x - 16, h - 24, x + 20, h - 2], fill=(255, 255, 255))
            draw.text((x - 14, h - 22), lbl, fill=(220, 38, 38), font=font)
            draw.rectangle([2, y - 10, 38, y + 10], fill=(255, 255, 255))
            draw.text((4, y - 9), lbl, fill=(220, 38, 38), font=font)
            draw.rectangle([w - 40, y - 10, w - 2, y + 10], fill=(255, 255, 255))
            draw.text((w - 38, y - 9), lbl, fill=(220, 38, 38), font=font)
        else:
            col = (210, 232, 248)
            draw.line([(x, 0), (x, h)], fill=col, width=1)
            draw.line([(0, y), (w, y)], fill=col, width=1)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png, "PNG", optimize=True)
    return True


def main():
    full = json.loads((WS / "full_book_items.json").read_text(encoding="utf-8"))
    by_id = {it["id"]: it for it in full["items"]}

    targets = []
    unique_pages = set()
    for qid, reason in DEFECTS.items():
        it = by_id.get(qid)
        if not it:
            print(f"[WARN] Missing qid in full_book: {qid}")
            continue
        m = it["_meta"]
        mk = m["page_base"].strip("/").split("/")[2]
        pno = int(m["page"])
        qd = m.get("question_doc") or {}
        targets.append({
            "qid": qid,
            "mod": mk,
            "page": pno,
            "doc_start": int(qd.get("start_page", pno)),
            "doc_end": int(qd.get("end_page", pno)),
            "qnum": int(m["qnum"]),
            "section": m["section_name"],
            "reason": reason,
            "grid_png": f"workspaces/2B_TR/grid_pages/{mk}_p{pno:04d}.png",
        })
        unique_pages.add((mk, pno))
        # For duplicates/misplaced, also render pno+1 in case Q is on next page
        if "DUPLICATE" in reason or "MISPLACED" in reason:
            if pno + 1 <= int(qd.get("end_page", pno)):
                unique_pages.add((mk, pno + 1))

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(targets, ensure_ascii=False, indent=2), encoding="utf-8")

    jobs = []
    for mk, pno in sorted(unique_pages):
        src = WS / mk / "pages_3x" / f"p{pno:03d}.png"
        if not src.exists():
            src = WS / mk / "pages_3x" / f"p{pno:04d}.png"
        if not src.exists():
            print(f"[WARN] Source page missing: {mk} p.{pno}")
            continue
        out = GRID_DIR / f"{mk}_p{pno:04d}.png"
        jobs.append((src, out))

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(draw_grid_page, jobs))

    by_mod = collections.Counter(t["mod"] for t in targets)
    print(f"Prepared {len(targets)} visual repair targets across {len(jobs)} unique 0-1000 grid pages.")
    print("Targets by mod:", dict(by_mod))


if __name__ == "__main__":
    main()
