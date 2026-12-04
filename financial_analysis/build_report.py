"""Build the latex-v3 financial report from R results; use the bundled document runtime."""
import csv
import re
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'results_latex_v3'


def read(name):
    with (RESULTS / name).open(newline='') as stream:
        return list(csv.DictReader(stream))


def link(paragraph, text, url):
    part = paragraph.part
    rel = part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',
                        is_external=True)
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), rel)
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '24577A')
    props.append(color)
    run.append(props)
    content = OxmlElement('w:t')
    content.text = text
    run.append(content)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def main():
    row = next(r for r in read('paired_savings.csv') if r['candidate'] == 'gpt-5.6-sol')
    models = {r['model']: r for r in read('model_summary.csv')}
    before = models['claude-opus-5']
    after = models['gpt-5.6-sol']
    v = lambda key: float(row[key])
    paragraphs = [
        'GPT-5.6 Sol is the lead replacement candidate for Claude Opus 5 in Paper2Poster. '
        'No model, including Claude, meets all acceptance requirements; deployment remains '
        'conditional on improving quality and validating the complete workflow. The experiment '
        'contains 30 papers and 120 paper/model combinations. This financial comparison uses '
        'the 25 main papers, P06–P30 (100 combinations), excluding the five judge-calibration '
        'and holdout papers. Costs use the November 12, 2026 gateway snapshot, including prompt-cache '
        'read/write rates (Project records, 2026). These are historical gross API estimates, '
        'not invoice quotations or evidence of a batch discount.',

        'We reconstructed generation spend from recorded input, output and cached tokens, '
        'including initial attempts, failed work and incremental recovery usage. '
        f'Claude’s total was ${float(before["total_generation_cost_usd"]):.2f}, versus '
        f'${float(after["total_generation_cost_usd"]):.2f} for GPT. Mean cost per requested paper '
        f'was ${v("before_mean_usd"):.3f} before and ${v("after_mean_usd"):.3f} after the proposed '
        f'substitution: a gross reduction of ${v("savings_per_requested_paper_usd"):.3f} '
        f'({v("relative_cost_reduction_pct"):.1f}%). Allocating all spend across automatic workflow '
        f'successes gives ${float(before["spend_per_workflow_success_usd"]):.2f} per successfully generated Claude '
        f'poster and ${float(after["spend_per_workflow_success_usd"]):.2f} for GPT. '
        'These are not costs per poster passing every content requirement.',

        'To quantify paper-to-paper uncertainty, our R script resamples entire paper IDs with '
        'replacement 10,000 times, retaining all model results together, and takes the 2.5th and '
        '97.5th percentiles of mean paired savings (R boot documentation, n.d.). The approximate '
        f'95% interval is ${v("savings_ci_low"):.3f}–${v("savings_ci_high"):.3f} per requested paper. '
        f'For 30 similar papers, projected expected spend is ${v("projected_before_usd"):.2f} '
        f'versus ${v("projected_after_usd"):.2f}, saving ${v("projected_savings_usd"):.2f} '
        f'(95% interval ${v("expected_savings_ci_low"):.2f}–${v("expected_savings_ci_high"):.2f}). '
        'This interval is conditional on fixed prices, a similar paper mix and the '
        'recorded retry policy; it is not a prediction interval for a future invoice.',

        f'GPT produced {int(after["eventual_workflow_successes"])}/{int(after["papers_requested"])} '
        f'successfully generated posters versus {int(before["eventual_workflow_successes"])}/'
        f'{int(before["papers_requested"])} for Claude. Both have mean quality near 3 against the '
        '4.0 requirement. Judging, reference-sheet creation, local compute and staff time are '
        'excluded from these generation costs. Using the $43.46/hour technical-writer median wage '
        'only as a sensitivity proxy (U.S. Bureau of Labor Statistics, n.d.), approximately '
        f'{v("extra_review_break_even_seconds"):.0f} additional review seconds per paper would '
        'consume the estimated API saving per requested paper. No labor saving is claimed. Measure review and '
        'correction time, include recurring evaluation and implementation expenses, and verify '
        'all acceptance gates before deployment. Cornell’s team-level monthly allowance may '
        'also reduce realized cash savings relative to gross token-cost savings.'
    ]
    count = len(re.findall(r"\S+", ' '.join(paragraphs)))
    assert 300 <= count <= 500, count
    doc = Document()
    section = doc.sections[0]
    section.top_margin = section.bottom_margin = Inches(.78)
    section.left_margin = section.right_margin = Inches(.85)
    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.08
    normal.paragraph_format.space_after = Pt(9)
    for name in ('Title', 'Heading 1'):
        doc.styles[name].font.name = 'Calibri'
        doc.styles[name].font.color.rgb = RGBColor.from_string('20384A')
    title = doc.add_heading('Financial Impacts', level=0)
    title.paragraph_format.space_after = Pt(12)
    for text in paragraphs:
        p = doc.add_paragraph(text)
        p.paragraph_format.widow_control = True
    doc.add_page_break()
    doc.add_heading('References', level=1)
    p = doc.add_paragraph('Cornell Information Technologies. (n.d.). ')
    link(p, 'AI Platform: Cost.', 'https://it.cornell.edu/aiplatform')
    p.add_run(' Retrieved November 1, 2026. Exact model prices require authenticated access; '
              'the financial calculations use the project’s historical snapshot.')
    doc.add_paragraph('Project records. (2026, November 12). Cornell AI Gateway price snapshot '
                     'and poster-generation attempt logs. Repository files: '
                     'financial_analysis/prices_snapshot_v3.csv; '
                     'harness/data/latex_v3_2026-11-14_run01/runs.csv; '
                     'harness/data/latex_v3_2026-11-14_run01/recovery_attempts.csv. Source identified in the snapshot: '
                     'https://api.ai.it.cornell.edu/model/info (authenticated). '
                     'Reproducible analysis: financial_analysis/financial_impacts.R.')
    p = doc.add_paragraph('R boot documentation. (n.d.). ')
    link(p, 'Bootstrap resampling', 'https://stat.ethz.ch/R-manual/R-devel/library/boot/html/boot.html')
    p.add_run(' and ')
    link(p, 'Nonparametric bootstrap confidence intervals.',
         'https://stat.ethz.ch/R-manual/R-devel/library/boot/html/boot.ci.html')
    p.add_run(' Retrieved November 1, 2026.')
    p = doc.add_paragraph('U.S. Bureau of Labor Statistics. (n.d.). ')
    link(p, 'Technical writers. Occupational Outlook Handbook.',
         'https://www.bls.gov/ooh/media-and-communication/technical-writers.htm')
    p.add_run(' Retrieved November 1, 2026. May 2025 median wage: $43.46/hour; '
              'used as a sensitivity proxy, excluding benefits and overhead.')
    footer = section.footer.paragraphs[0]
    footer.alignment = 2
    footer.add_run('Financial impact analysis | ')
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    footer._p.append(field)
    doc.core_properties.title = 'Financial Impacts — Paper2Poster Model Selection'
    doc.core_properties.subject = 'Latex-v3 main comparison: observed API costs and paired bootstrap intervals'
    doc.core_properties.author = 'Project team'
    output = HERE / 'Financial_Impacts.docx'
    doc.save(output)
    (RESULTS / 'report_word_count.txt').write_text(f'{count} words in the financial section; references excluded.\n')
    print(f'Created {output}; body word count: {count}')


if __name__ == '__main__':
    main()
