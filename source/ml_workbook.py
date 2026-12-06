"""CI53 Machine Learning · Numericals Workbook (A4 PDF).

Every numerical type in Units 3–5: how it appears in the paper, a step recipe, a fully worked example,
examiner traps and past-paper practice with an answer key. All numbers were checked in Python.
Writes build/workbook/CI53_workbook.html; render with:  python source/ml_workbook.py --pdf
"""
import sys
from pathlib import Path
from html import escape as esc
from ml_figs import from_spec

WORK = Path(__file__).parent
ROOT = WORK.parent
OUT = ROOT / 'build' / 'workbook' / 'CI53_workbook.html'
PDF = ROOT / 'pdfs' / 'CI53_Machine_Learning_Numericals_Workbook.pdf'
ACCENT = '#1D4ED8'


def fig(kind, spec, cap=''):
    return f'<figure class="fig">{from_spec(kind, spec)}{f"<figcaption>{esc(cap)}</figcaption>" if cap else ""}</figure>'


def table(head, rows, cls=''):
    h = ''.join(f'<th>{c}</th>' for c in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def recipe(*steps):
    return '<div class="recipe"><b>RECIPE · write these steps every time</b><ol>' + ''.join(f'<li>{s}</li>' for s in steps) + '</ol></div>'


def spot(text):
    return f'<p class="spot"><b>HOW IT APPEARS</b>{text}</p>'


def steps(*rows):
    return '<div class="steps">' + ''.join(f'<div class="st"><span>{a}</span><div>{b}</div></div>' for a, b in rows) + '</div>'


def trap(*items):
    return '<div class="trap"><b>EXAMINER TRAPS</b><ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul></div>'


def tries(*items):
    return ('<div class="try"><b>TRY IT · answers in the key at the back</b><ul>'
            + ''.join(f'<li id="{i}"><i>P{i[1:]}</i>{q}</li>' for i, q in items) + '</ul></div>')


def box(text):
    return f'<p class="ans">{text}</p>'


def section(num, unit, title, marks, body):
    return (f'<section class="sec"><header><span class="n">{num:02}</span><div><p class="k">UNIT {unit} · {marks}</p>'
            f'<h2>{title}</h2></div></header>{body}</section>')


S = []

# ------------------------------------------------------------------ 1 distances
S.append(section(1, 3, 'Distance and similarity measures', 'warm-up · 2–4 marks', ''.join([
    spot('“Compute the Euclidean, Manhattan and Minkowski (p = 3) distance between x and y”, or as the first step inside every K-means, hierarchical and DBSCAN question.'),
    recipe('Write the formula with the actual coordinates substituted.', 'Compute the coordinate differences first, in a row.', 'Square / absolute / power them, add, then take the root.', 'Round to 2–3 decimals only at the end.'),
    table(['Measure', 'Formula', 'x = (1, 2), y = (4, 6)'], [
        ['Euclidean', '√Σ(xᵢ − yᵢ)²', '√(3² + 4²) = √25 = <b>5</b>'],
        ['Manhattan', 'Σ |xᵢ − yᵢ|', '3 + 4 = <b>7</b>'],
        ['Minkowski (p)', '(Σ |xᵢ − yᵢ|ᵖ)^(1/p)', 'p = 3: (27 + 64)^(1/3) = <b>4.498</b>'],
        ['Cosine similarity', 'x·y / (‖x‖ ‖y‖)', '(4 + 12)/(√5 · √52) = <b>0.992</b>'],
        ['Jaccard', '|A ∩ B| / |A ∪ B|', '{A,B,C} vs {B,C,D}: 2/4 = <b>0.5</b>']]),
    trap('Minkowski with p = 1 is Manhattan and with p = 2 is Euclidean: say so for a free mark.',
         'Cosine distance = 1 − cosine similarity; Jaccard distance = 1 − Jaccard similarity.',
         'Unscaled features: a feature measured in thousands dominates the distance. Mention scaling.'),
    tries(('t1', 'For p = (2, 10) and q = (5, 6) find Euclidean and Manhattan distance.'),
          ('t2', 'Cosine similarity between (1, 0, 1) and (1, 1, 0).'))])))

# ------------------------------------------------------------------ 2 K-means
S.append(section(2, 3, 'K-means: one iteration and until convergence', 'Dec 2025 CIE Q1a · 6 marks · asked in 9+ papers', ''.join([
    spot('“Assign the points to the nearest of the given centroids and compute the new centroids after one iteration” (CIE), or “cluster A1…A8 into 3 clusters, initial centroids A1, A4, A7” (SEE, five times).'),
    recipe('Write K and the initial centroids C1, C2, … and the distance formula.',
           'Make a <b>distance table</b>: one row per point, one column per centroid. Circle the minimum in each row.',
           'List the clusters.',
           'New centroid = mean of x’s, mean of y’s of its members (show the fraction).',
           'If asked, repeat with the new centroids. Stop when <b>no point changes cluster</b> and write “converged”.',
           'If SSE / WCSS is asked: sum of squared distances of each point to its final centroid.'),
    '<h3>Worked · Dec 2025 CIE Q1a</h3><p>Points P1(1,1), P2(1,2), P3(4,4), P4(5,4); K = 2; C1 = (1,1), C2 = (4,4).</p>',
    table(['Point', 'd² to C1 (1,1)', 'd² to C2 (4,4)', 'Cluster'], [
        ['P1 (1,1)', '0', '9 + 9 = 18', '<b>C1</b>'], ['P2 (1,2)', '0 + 1 = 1', '9 + 4 = 13', '<b>C1</b>'],
        ['P3 (4,4)', '18', '0', '<b>C2</b>'], ['P4 (5,4)', '16 + 9 = 25', '1 + 0 = 1', '<b>C2</b>']]),
    steps(('New C1', 'mean of P1, P2 = ((1+1)/2, (1+2)/2) = <b>(1, 1.5)</b>'),
          ('New C2', 'mean of P3, P4 = ((4+5)/2, (4+4)/2) = <b>(4.5, 4)</b>'),
          ('WCSS', 'each point is 0.5 from its new centroid → 0.25 each → <b>WCSS = 1</b> (with the old centroids it was 0 + 1 + 0 + 1 = 2)'),
          ('Check', 'with (1, 1.5) and (4.5, 4) the assignment does not change → converged')),
    fig('scatter', 'pts=P1:1:1:0,P2:1:2:0,P3:4:4:1,P4:5:4:1;cen=C1:1:1.5:0,C2:4.5:4:1;links=1;moved=1:1:1:1.5:0,4:4:4.5:4:1;title=Centroids move to the cluster means', 'Stars are the updated centroids; dashed arrows show the move'),
    '<h3>Worked · until convergence (1-D)</h3><p>x = {0, 2, 3, 10, 11}, initial centres 0 and 3.</p>',
    table(['Round', 'Assignment', 'New means'], [['1', '{0} and {2, 3, 10, 11}', '0 and 6.5'],
                                               ['2', 'midpoint 3.25 → {0, 2, 3} and {10, 11}', '5/3 ≈ 1.67 and 10.5'],
                                               ['3', 'midpoint 6.08 → same groups', '<b>stable → stop</b>']]),
    box('Final WCSS = (1.67² + 0.33² + 1.33²) + (0.5² + 0.5²) = 4.67 + 0.5 = <b>5.17</b>.'),
    trap('Squared distances give the same nearest centroid: skip the square roots unless actual distances are asked.',
         'A centroid is a mean and may not be a data point; a medoid is always a data point (K-medoids).',
         'Write “converged” explicitly; examiners give a mark for the stopping check.',
         'Ties: state your rule (e.g. lower-numbered cluster) and keep it.'),
    tries(('t3', 'SEE June 2026 (ISE): P1(2,3), P2(5,6), P3(8,7), P4(1,4); K = 2; C1 = (2,3), C2 = (5,6). One iteration and new centroids.'),
          ('t4', 'SEE July 2025 (CY): objects 1(1,1), 2(1.5,2), 3(3,4), 4(5,7), 5(3.5,5), 6(4.5,5), 7(3.5,4.5); K = 2, initial centroids objects 1 and 2. Show two iterations.'),
          ('t5', 'SEE July 2024 (ISE): samples (85,52), (70,36), (68,30), (79,38), (82,42), (88,47); K = 2 with samples 1 and 2 as initial centroids. Iterate to convergence.'),
          ('t6', 'July 2025 BA (Manhattan): A1(4,6), A2(2,5), A3(9,3), B1(5,8), B2(7,5), B3(6,4), C1(1,2), C2(4,9); K = 3, initial centroids A1, A2, A3. Centres after round 1 and final clusters.'))])))

# ------------------------------------------------------------------ 3 elbow & silhouette
S.append(section(3, 3, 'Elbow method and silhouette numericals', 'SEE theory + small numericals · 4–6 marks', ''.join([
    spot('“How do you choose K?”, “interpret the elbow point”, or “compute the silhouette coefficient of a point”.'),
    recipe('Elbow: tabulate WCSS for each K, write the <b>drops</b> between consecutive K, choose the K after which drops become small.',
           'Silhouette of point i: a = mean distance to its own cluster’s other points; b = smallest mean distance to another cluster.',
           's = (b − a) / max(a, b); average over points for the whole clustering.'),
    fig('curve', 'x=1,2,3,4,5;y=120,52,20,17,15;xlab=K;ylab=WCSS;mark=3;title=WCSS 120, 52, 20, 17, 15', 'Drops 68, 32, 3, 2 → elbow at K = 3'),
    table(['Point (clusters {0, 2} and {8, 10})', 'a', 'b', 's = (b − a)/max'], [
        ['0', '2', '(8 + 10)/2 = 9', '7/9 = <b>0.778</b>'], ['2', '2', '(6 + 8)/2 = 7', '5/7 = <b>0.714</b>'],
        ['8', '2', '(6 + 8)/2 = 7', '<b>0.714</b>'], ['10', '2', '(8 + 10)/2 = 9', '<b>0.778</b>']]),
    box('Mean silhouette = (0.778 + 0.714 + 0.714 + 0.778)/4 = <b>0.746</b> → well-separated clusters. WCSS with centroids 1 and 9 = 4.'),
    trap('b uses the <b>nearest other</b> cluster, not all other points.', 'A singleton cluster conventionally gets s = 0.',
         'The course elbow table (80.33, 14.67, 7, 2, 1) is read as K = 3 in the slides; justify with the drops 65.7, 7.7, 5, 1.'),
    tries(('t7', 'Within distances of point i are 1 and 3; its mean distances to the two other clusters are 5 and 8. Find s(i).'))])))

# ------------------------------------------------------------------ 4 agglomerative
S.append(section(4, 3, 'Agglomerative clustering from a distance matrix', 'Dec 2025 CIE Q2b · 6 marks · in 10+ papers', ''.join([
    spot('“Apply single / complete-linkage agglomerative clustering to the distance matrix and draw the dendrogram” or “Using AGNES cluster the points A…F”.'),
    recipe('(Points given?) Build the full pairwise distance matrix first.',
           'Find the <b>smallest</b> off-diagonal entry → merge those two; record the height.',
           'Rebuild the matrix: distance from the new cluster to every other = <b>min</b> (single), <b>max</b> (complete) or <b>mean</b> (average) of the old entries.',
           'Repeat until one cluster. Draw the dendrogram with a labelled height axis.',
           'If asked for k clusters, cut the tree between the appropriate merge heights.'),
    '<h3>Worked · five points, single linkage (July 2025 SEE Q6c)</h3>',
    table(['', 'A', 'B', 'C', 'D', 'E'], [['A', '0', '<b>2</b>', '6', '10', '9'], ['B', '2', '0', '5', '9', '8'],
                                         ['C', '6', '5', '0', '4', '5'], ['D', '10', '9', '4', '0', '3'], ['E', '9', '8', '5', '3', '0']], 'mat'),
    steps(('Merge 1', 'smallest = A–B = 2 → {A,B}. New row: AB–C = min(6,5) = 5, AB–D = min(10,9) = 9, AB–E = min(9,8) = 8.'),
          ('Merge 2', 'remaining: AB–C 5, AB–D 9, AB–E 8, C–D 4, C–E 5, <b>D–E 3</b> → {D,E} at 3. Update: C–DE = min(4,5) = 4, AB–DE = min(9,8) = 8.'),
          ('Merge 3', 'AB–C 5, <b>C–DE 4</b>, AB–DE 8 → {C,D,E} at 4. Update AB–CDE = min(5, 8) = 5.'),
          ('Merge 4', '{A,B} + {C,D,E} at <b>5</b>.')),
    fig('dendro', 'leaves=A,B,C,D,E;merges=A+B@2/D+E@3/C+DE@4/AB+CDE@5;cut=4.5;title=Single linkage', 'Cut at 4.5 → {A,B} and {C,D,E}'),
    table(['Linkage', 'Merge heights on this matrix'], [['Single (min)', '2, 3, 4, 5'], ['Complete (max)', '2, 3, 5, 10'], ['Average (mean)', '2, 3, 4.5, 7.83']]),
    trap('Complete linkage still merges the <b>smallest</b> entry; only the update rule uses max.',
         'Keep the leaf order so the dendrogram has no crossing lines (put merged leaves next to each other).',
         'A similarity matrix is the opposite: merge the <b>largest</b> similarity first.',
         'For average linkage computed from earlier averages, weight by cluster sizes.'),
    tries(('t8', 'Single and complete linkage for A(2,3), B(3,3), C(6,4), D(8,5), E(8,7) (class notes). Give merge heights.'),
          ('t9', 'Complete linkage on proximity P1–P5: P1P2 .15, P1P3 .20, P1P4 .14, P1P5 .25, P2P3 .15, P2P4 .28, P2P5 .11, P3P4 .29, P3P5 .22, P4P5 .39.'),
          ('t10', 'Single linkage on A, B, C with AB = 0.15, AC = 0.25, BC = 0.20 (SEE June 2026).'),
          ('t11', 'January 2026 SEE Q6b: complete linkage on AB 4, AC 7, AD 10, BC 6, BD 11, CD 5.'))])))

# ------------------------------------------------------------------ 5 DIANA
S.append(section(5, 3, 'DIANA: divisive (top-down) clustering', 'SEE ISE · 6–8 marks', ''.join([
    spot('“Apply divisive analysis clustering (DIANA) to the distance matrix” or “differentiate AGNES and DIANA”.'),
    recipe('Start with all points in one cluster.',
           'For each point compute its <b>average dissimilarity</b> to the others; the largest starts the <b>splinter group</b>.',
           'For every remaining point: gain = (avg distance to the rest of the main group) − (avg distance to the splinter group). Move the point with the largest positive gain; repeat until no gain is positive.',
           'Next split the cluster with the largest <b>diameter</b> (largest internal distance). Continue until singletons or the required K.'),
    table(['', 'a', 'b', 'c', 'd', 'e'], [['a', '0', '9', '3', '6', '11'], ['b', '9', '0', '7', '5', '10'], ['c', '3', '7', '0', '9', '2'],
                                         ['d', '6', '5', '9', '0', '8'], ['e', '11', '10', '2', '8', '0']], 'mat'),
    steps(('Average', 'a (9+3+6+11)/4 = 7.25, <b>b 7.75</b>, c 5.25, d 7.0, e 7.75 → b starts the splinter group (tie with e; either gives the same split).'),
          ('Gains', 'd: avg to {a,c,e} = (6+9+8)/3 = 7.67, to {b} = 5 → <b>+2.67</b> → move d. a: 6.67 − 9 < 0; c: 4.67 − 7 < 0; e: 7 − 10 < 0.'),
          ('Again', 'with splinter {b,d}: a 7 − 7.5 = −0.5, c 2.5 − 8 < 0, e 6.5 − 9 < 0 → stop.'),
          ('Split 1', '<b>{b, d} | {a, c, e}</b>. Diameters 5 and 11 → split {a,c,e} next: a has avg 7 → {a} | {c, e}. Then {b} | {d} and {c} | {e}.')),
    table(['AGNES', 'DIANA'], [['Bottom-up, merges', 'Top-down, splits'], ['Starts with n singletons', 'Starts with one cluster'],
                               ['Cheaper, more common', 'Costlier; good when few large clusters are wanted'], ['Merges cannot be undone', 'Splits cannot be undone']])])))

# ------------------------------------------------------------------ 6 DBSCAN
S.append(section(6, 3, 'DBSCAN: label core, border and noise', 'Jan 2026 SEE Q5c · Dec 2025 CIE Q3b · 5 marks', ''.join([
    spot('“Given ε = 1.5 and MinPts = 2 find the core, border and noise points”, or “compare DBSCAN with K-means”.'),
    recipe('Write the convention: “N<sub>ε</sub>(p) includes p itself; distance ≤ ε”.',
           'For every point list its ε-neighbours (compute only the distances that could be ≤ ε).',
           'Core: |N<sub>ε</sub>| ≥ MinPts. Then border: not core but has a core point inside its ε. Else noise.',
           'Clusters = groups of core points connected within ε, plus their border points.'),
    '<h3>Worked · A(1,1), B(2,1), C(1,2), D(2,2), E(3,2.5), F(6,6), G(9,9); ε = 1.5, MinPts = 4</h3>',
    table(['Point', 'Neighbours within 1.5', 'Count', 'Label'], [
        ['A', 'A, B, C, D', '4', '<b>Core</b>'], ['B', 'A, B, C, D', '4', '<b>Core</b>'], ['C', 'A, B, C, D', '4', '<b>Core</b>'],
        ['D', 'A, B, C, D, E (d = 1.12)', '5', '<b>Core</b>'], ['E', 'D, E', '2', '<b>Border</b> (near core D)'],
        ['F', 'F', '1', '<b>Noise</b>'], ['G', 'G', '1', '<b>Noise</b>']]),
    fig('scatter', 'pts=A:1:1:0,B:2:1:0,C:1:2:0,D:2:2:0,E:3:2.5:1,F:6:6:noise,G:9:9:noise;eps=1.5;core=A,B,C,D;title=Blue = core, orange = border, grey cross = noise', 'One cluster {A, B, C, D, E}; F and G are noise'),
    trap('Border points join a cluster but never expand it.', 'If the paper counts neighbours <b>excluding</b> the point, subtract 1 from every count; write which rule you used.',
         'DBSCAN needs no K; give one comparison point with K-means in every DBSCAN answer.'),
    tries(('t12', 'Jan 2026 SEE: (1,1), (2,1), (2,2), (8,8), (8,9), (25,80); ε = 1.5, MinPts = 2.'),
          ('t13', '1-D points {1, 2, 3, 4, 8, 9, 10, 20}; ε = 1, MinPts = 3.'))])))

# ------------------------------------------------------------------ 7 EM
S.append(section(7, 3, 'EM for Gaussian mixtures: one E-step and M-step', 'Jan 2026 SEE Q5b, Q6c · 5–6 marks', ''.join([
    spot('“Explain the E-step and M-step”; a numerical gives numerators π<sub>k</sub>N<sub>k</sub>(x) or asks for responsibilities with given μ, σ.'),
    recipe('E-step: for each point divide each component score by the row total → responsibilities r<sub>ik</sub> (each row sums to 1).',
           'N<sub>k</sub> = column sum of r; π<sub>k</sub> = N<sub>k</sub>/n.',
           'μ<sub>k</sub> = Σ r<sub>ik</sub>x<sub>i</sub> / N<sub>k</sub>; σ<sub>k</sub>² = Σ r<sub>ik</sub>(x<sub>i</sub> − μ<sub>k</sub>)² / N<sub>k</sub>.',
           'Repeat until the log-likelihood stops improving.'),
    table(['x', 'π₁N₁', 'π₂N₂', 'Row total', 'r₁', 'r₂'], [['0', '0.18', '0.02', '0.20', '<b>0.90</b>', '0.10'], ['4', '0.06', '0.14', '0.20', '<b>0.30</b>', '0.70']]),
    steps(('Counts', 'N₁ = 0.9 + 0.3 = 1.2; N₂ = 0.1 + 0.7 = 0.8 → π₁ = 0.6, π₂ = 0.4'),
          ('Means', 'μ₁ = (0.9×0 + 0.3×4)/1.2 = <b>1</b>; μ₂ = (0.1×0 + 0.7×4)/0.8 = <b>3.5</b>'),
          ('Variances', 'σ₁² = [0.9(0−1)² + 0.3(4−1)²]/1.2 = <b>3</b>; σ₂² = [0.1(3.5)² + 0.7(0.5)²]/0.8 = <b>1.75</b>')),
    trap('If densities are not given: N(x | μ, σ²) = exp(−(x−μ)²/2σ²)/(σ√2π); with equal π and σ the constants cancel.',
         'Responsibilities are probabilities: check every row sums to 1.'),
    tries(('t14', 'Equal priors, unit variances, μ₁ = 0, μ₂ = 2. Responsibilities for x = 0.'))])))

# ------------------------------------------------------------------ 8 Q-learning
S.append(section(8, 4, 'Q-learning update', 'Dec 2025 CIE Q2a · 3–5 marks', ''.join([
    spot('“Calculate the updated Q-value” from Q, α, γ, r and the next-state values; or a reward table + Q-table + experience tuple (s, a, r, s′).'),
    recipe('Copy α, γ, r, current Q(s,a).', 'Find max<sub>a′</sub> Q(s′, a′) from the <b>next state’s row</b> (terminal → 0).',
           'Target = r + γ·max. TD error = target − Q(s,a).', 'New Q = Q(s,a) + α × TD error. Rewrite the table with only that cell changed.'),
    '<h3>Worked · three transitions in order (α = 0.5, γ = 0.9)</h3><p>Start: Q(A,go) = 1, Q(B,finish) = 4, Q(B,wait) = 2.</p>',
    table(['Transition', 'Target', 'Update', 'New entry'], [
        ['A —go→ B, r = 1', '1 + 0.9 × max(4, 2) = 4.6', '1 + 0.5(4.6 − 1)', 'Q(A,go) = <b>2.8</b>'],
        ['B —finish→ terminal, r = 6', '6 (terminal)', '4 + 0.5(6 − 4)', 'Q(B,finish) = <b>5</b>'],
        ['A —go→ B again, r = 1', '1 + 0.9 × 5 = 5.5', '2.8 + 0.5(5.5 − 2.8)', 'Q(A,go) = <b>4.15</b>']]),
    trap('Use the <b>current</b> table: a value updated earlier in the same question changes later maxima (worked sheet: 5.08 from the original table, 5.18 after the first update).',
         'Max is over the <b>next</b> state, not the current one.', 'α = 0 → no change; γ = 0 → target = r.'),
    tries(('t15', 'Dec 2025 CIE: Q(s,a) = 1.5, α = 0.4, γ = 0.9, r = 3, max Q(s′,·) = 5.'),
          ('t16', 'α = 0.5, γ = 0.9; Q-table S1 (2,4), S2 (3,5), S3 (1,2); rewards S1 (3,6), S2 (4,5), S3 (0,2). Experience (S1, a2, 6, S2).'),
          ('t17', 'α = 0.4, γ = 0.8; Q-table S1 (1,3), S2 (4,2), S3 (0,1). Experience (S2, a1, 4, S3), then (S1, a2, 5, S2).'),
          ('t18', 'Q(s,a) = 2.0, α = 0.3, γ = 0.8, r = −1, next-state values 2 and 5.'))])))

# ------------------------------------------------------------------ 9 TD / returns / REINFORCE
S.append(section(9, 4, 'TD update, discounted return, ε-greedy and REINFORCE', 'Unit 4 short numericals · 2–5 marks', ''.join([
    table(['Quantity', 'Formula', 'Worked'], [
        ['Discounted return', 'G = r₁ + γr₂ + γ²r₃ + …', 'r = (−1, +10), γ = 0.8 → −1 + 8 = <b>7</b>; γ = 0.4 → <b>3</b>'],
        ['TD(0) update', 'V(s) ← V(s) + α[r + γV(s′) − V(s)]', 'V = 2, r = 1, γ = 0.9, V(s′) = 4, α = 0.25 → target 4.6 → <b>2.65</b>'],
        ['ε-greedy', 'P(greedy) = 1 − ε + ε/|A|; others ε/|A|', 'ε = 0.2, 4 actions → <b>0.85</b> and 0.05 each'],
        ['REINFORCE returns', 'Gₜ = rₜ + γGₜ₊₁ (backwards)', 'r = (0, 0, 1), γ = 0.9 → G = (0.81, 0.9, 1), b = 0.903'],
        ['REINFORCE update', 'π(s,a) ← π(s,a) + α(Gₜ − b), clamp, renormalise', 'π = (0.5, 0.5), α = 0.1, took R at t = 0 → R 0.4907 → <b>(0.505, 0.495)</b>']]),
    trap('Compute returns from the <b>end</b> of the episode backwards.', 'After any tabular policy change, renormalise so the row sums to 1.'),
    tries(('t19', 'One TD update: V(s) = 5, r = 2, γ = 0.9, V(s′) = 4, α = 0.5.'),
          ('t20', 'Rewards 2, 0, 4 with γ = 0.5. Find G₀.'))])))

# ------------------------------------------------------------------ 10 votes
S.append(section(10, 5, 'Voting: hard, weighted, soft and ensemble error', 'Dec 2025 CIE Q2c · Jan 2026 SEE Q9b, Q10c', ''.join([
    table(['Type', 'Rule', 'Worked'], [
        ['Hard (majority)', 'most frequent class', '60 A vs 40 B → <b>A</b>; trees (0, 1, 1) → <b>1</b>; (A, B, A, C, A) → <b>A</b>'],
        ['Weighted hard', 'sum weights per class', '1: 0.88 + 0.65 = 1.53 vs 0: 0.75 → <b>1</b>'],
        ['Soft', 'average P(class), pick max / threshold', '(0.9, 0.7, 0.6, 0.4, 0.2, 0.8, 0.5) → 0.586 → <b>X</b>'],
        ['Hard vs soft clash', '—', 'P(A) = 0.49, 0.49, 0.95: hard → B, soft 0.643 → A']]),
    steps(('Ensemble error', 'n independent voters with error ε; majority wrong if > n/2 wrong: Σ C(n,k) εᵏ(1−ε)ⁿ⁻ᵏ.'),
          ('n = 3, ε = 0.2', '3(0.2²)(0.8) + 0.2³ = 0.096 + 0.008 = <b>0.104</b>'),
          ('n = 11, ε = 0.25', 'k = 6…11 → <b>0.034</b> (much lower than 0.25)'),
          ('Bootstrap', 'P(a row is never drawn) = (1 − 1/n)ⁿ: n = 5 → 0.328; large n → <b>0.368</b> (out-of-bag)')),
    trap('Ensembles help only if each voter beats chance (ε < 0.5) and errors are not identical.',
         'More trees reduce variance, not bias.'),
    tries(('t21', '5 independent classifiers each with error 0.3. Ensemble majority error?'))])))

# ------------------------------------------------------------------ 11 AdaBoost
S.append(section(11, 5, 'AdaBoost by hand', 'Dec 2025 CIE Q3a · 5 marks', ''.join([
    spot('“Using the predictions and equal starting weights calculate the weak learner’s error and classifier weight”; sometimes “update the weights” or “two rounds”.'),
    recipe('Weights start at 1/n.', 'ε = sum of weights of <b>misclassified</b> samples.', 'α = ½ ln((1 − ε)/ε).',
           'Wrong samples × e<sup>α</sup>, correct × e<sup>−α</sup>.', 'Normalise by Z (the sum). Check: wrong samples now hold 0.5 in total.',
           'Final prediction = sign(Σ αₜhₜ(x)).'),
    '<h3>Worked · two rounds (class notes): labels y = (+1, +1, −1, −1)</h3>',
    table(['', 'Sample 1', 'Sample 2', 'Sample 3', 'Sample 4', 'ε, α'], [
        ['w (start)', '0.25', '0.25', '0.25', '0.25', ''],
        ['h₁', '+1 ✓', '+1 ✓', '+1 ✗', '−1 ✓', 'ε₁ = 0.25, α₁ = ½ ln 3 = <b>0.549</b>'],
        ['raw w × e<sup>∓α</sup>', '0.1443', '0.1443', '0.4330', '0.1443', 'Z = 0.866'],
        ['w after round 1', '1/6', '1/6', '1/2', '1/6', ''],
        ['h₂', '+1 ✓', '−1 ✗', '−1 ✓', '−1 ✓', 'ε₂ = 1/6, α₂ = ½ ln 5 = <b>0.805</b>'],
        ['w after round 2', '0.1', '0.5', '0.3', '0.1', 'Z = 0.745'],
        ['score α₁h₁ + α₂h₂', '1.354 → +1', '−0.255 → −1', '−0.255 → −1', '−1.354 → −1', '3 of 4 correct']]),
    trap('Use the half-log α of the course; some books use a full log with a different reweighting — say which one.',
         'ε is a <b>weighted</b> error, not “number wrong / n” (they coincide only with equal weights).',
         'ε = 0.5 gives α = 0; ε = 0 gives infinite α (stop).'),
    tries(('t22', 'Dec 2025 CIE: 10 samples at 0.10, learner misses samples 2, 5, 8. ε, α and normalised weights.'),
          ('t23', 'Weights (0.4, 0.3, 0.2, 0.1); only sample 3 misclassified. ε, α and new weights.'),
          ('t24', 'Learners with α = (0.42, 0.69, 0.20) predict (+1, −1, +1). Final class?'))])))

# ------------------------------------------------------------------ 12 gradient boosting
S.append(section(12, 5, 'Gradient boosting step', 'Jan 2026 SEE Q9c · 5–6 marks', ''.join([
    recipe('F₀ = mean(y) for squared loss.', 'Residuals r = y − F₀ (the negative gradient).', 'A tree fitted to r gives h(x) (given in the question).',
           'F₁ = F₀ + η·h. New residuals y − F₁; show SSE falling.'),
    table(['y', 'F₀', 'y − F₀', 'h', 'F₁ = F₀ + 0.5h', 'y − F₁'], [['2', '5', '−3', '−2', '4', '−2'], ['4', '5', '−1', '−2', '4', '0'], ['9', '5', '4', '4', '7', '2']]),
    box('SSE: 9 + 1 + 16 = 26 → 4 + 0 + 4 = <b>8</b>. MSE 8.67 → 2.67.'),
    tries(('t25', 'y = (3, 5, 10), η = 0.5, tree predicts (−2, −2, 4). F₀, residuals, F₁ and new SSE.'))])))

# ------------------------------------------------------------------ 13 confusion matrix
S.append(section(13, 5, 'Confusion matrix from a story', 'asked in nearly every SEE · 6–10 marks', ''.join([
    spot('A paragraph: “1000 patients … 45 tested positive, of which 30 had COVID … 5 negatives had COVID”. Build the matrix, then accuracy, precision, recall, specificity, F1, error rate.'),
    recipe('Decide the <b>positive</b> class (disease, spam, fraud).', 'Fill TP first (actual + and predicted +), then the other cells from the totals.',
           'Check: TP + FN = actual positives, TP + FP = predicted positives, sum = N.', 'Write each formula, substitute, compute to 3–4 decimals.',
           'Finish with one line: balanced or imbalanced? high precision or high recall? suitable for the application?'),
    table(['Actual ↓ / Predicted →', 'COVID +', 'COVID −', 'Total'], [['COVID +', 'TP = 30', 'FN = 5', '35'], ['COVID −', 'FP = 15', 'TN = 950', '965'], ['Total', '45', '955', '1000']]),
    table(['Metric', 'Formula', 'Value'], [['Accuracy', '(30 + 950)/1000', '<b>0.98</b>'], ['Precision', '30/45', '<b>0.667</b>'],
                                          ['Recall (sensitivity)', '30/35', '<b>0.857</b>'], ['Specificity', '950/965', '<b>0.984</b>'],
                                          ['F1', '2(0.667)(0.857)/(1.524)', '<b>0.75</b>'], ['Error rate', '20/1000', '0.02']]),
    box('Accuracy 98 % looks great only because 96.5 % of patients are negative: <b>imbalanced</b>. Precision 0.667 means one in three positive tests is a false alarm.'),
    trap('Recall uses <b>actual</b> positives (row); precision uses <b>predicted</b> positives (column).', 'Specificity and FPR both use actual negatives; F1 ignores TN.',
         '“Sensitivity” = recall = TPR; “Type I” = FP, “Type II” = FN.'),
    tries(('t26', '50,000 patients: TP 8500, FP 4500, TN 35,500, FN 1500. All eight metrics.'),
          ('t27', 'Flu: 10,000 tested; 1000 sick (700 positive), 9000 healthy (150 positive). Matrix, accuracy, precision, recall, F1.'),
          ('t28', '15,000 emails, 500 spam; filter flags 300, of which 150 are spam. Recall, precision, F1, accuracy.'),
          ('t29', '1500 emails (300 spam): 270 spam caught, 100 legitimate flagged. Accuracy, precision, recall, F1, specificity.'))])))

# ------------------------------------------------------------------ 14 multiclass & ROC
S.append(section(14, 5, 'Multiclass metrics and ROC / AUC', 'class notes · Nov 2024 CIE · 5–6 marks', ''.join([
    recipe('Multiclass: for each class, TP = diagonal, FP = rest of its <b>column</b>, FN = rest of its <b>row</b>.',
           'Per-class precision, recall, F1; macro = simple mean; weighted = support-weighted; micro = pooled = accuracy.',
           'ROC: sort scores high → low; lower the threshold one score at a time; each positive moves up (TPR += 1/P), each negative moves right (FPR += 1/N).',
           'AUC = area under the steps = fraction of (positive, negative) pairs ranked correctly.'),
    table(['Actual ↓ / Pred →', 'A', 'B', 'C'], [['A', '40', '5', '5'], ['B', '10', '30', '10'], ['C', '5', '10', '35']], 'mat'),
    table(['Class', 'TP', 'FP', 'FN', 'P', 'R', 'F1'], [['A', '40', '15', '10', '0.727', '0.80', '0.762'], ['B', '30', '15', '20', '0.667', '0.60', '0.632'],
                                                     ['C', '35', '15', '15', '0.70', '0.70', '0.70'], ['Macro', '', '', '', '0.698', '0.70', '0.698'],
                                                     ['Micro', '105', '45', '45', '0.70', '0.70', '0.70']]),
    fig('curve', 'x=0,0,0.5,0.5,1;y=0,0.5,0.5,1,1;xlab=FPR;ylab=TPR;diag=1;area=1;ylim=0,1;title=Scores 0.9(+) 0.8(−) 0.7(+) 0.4(−)', 'AUC = 0.75 (3 of 4 positive–negative pairs in the right order)'),
    tries(('t30', 'Labels (0,0,1,1,1,0,1,0,0,1) with scores (0.1, 0.4, 0.35, 0.8, 0.9, 0.2, 0.85, 0.05, 0.15, 0.7) — the slide example. AUC by pair counting.'))])))

# ------------------------------------------------------------------ 15 regression
S.append(section(15, 5, 'Regression metrics', 'Feb 2025 · Nov 2024 CIE · 6 marks', ''.join([
    recipe('Make a table: y, ŷ, e = y − ŷ, |e|, e², (y − ȳ)².', 'MAE = Σ|e|/n; MSE = Σe²/n; RMSE = √MSE.', 'R² = 1 − Σe²/Σ(y − ȳ)².',
           'Comment: units, size of error relative to y, R² meaning.'),
    table(['y', 'ŷ', 'e', '|e|', 'e²', '(y − ȳ)², ȳ = 4.667'], [['2', '3', '−1', '1', '1', '7.111'], ['4', '5', '−1', '1', '1', '0.444'], ['8', '6', '2', '2', '4', '11.111'], ['Σ', '', '', '4', '6', '18.667']]),
    box('MAE = 4/3 = <b>1.333</b>; MSE = 6/3 = <b>2</b>; RMSE = <b>1.414</b>; R² = 1 − 6/18.667 = <b>0.679</b>; MAPE = 33.3 %.'),
    trap('R² can be negative when the model is worse than predicting the mean.', 'RMSE ≥ MAE always; equal only when every error has the same size.'),
    tries(('t31', 'Houses: actual 250k, 300k, 400k, 500k, 600k; predicted 260k, 310k, 390k, 490k, 610k.'),
          ('t32', 'y = (2, 4, 6), ŷ = (1, 4, 8). MAE, MSE, RMSE, R².'))])))

# ------------------------------------------------------------------ 16 tuning
S.append(section(16, 5, 'Cross-validation, grid search and L1 / L2 penalties', 'Jan 2026 SEE Q10b · June 2026 · 4–6 marks', ''.join([
    table(['Quantity', 'Rule', 'Worked'], [
        ['k-fold mean', 'average of fold scores', 'A (0.80, 0.84, 0.82) = 0.820; B (0.85, 0.82, 0.86) = <b>0.843 → choose B</b>'],
        ['Grid search cost', 'combinations × folds (+ 1 refit)', '3 depths × 4 rates × 5 folds = <b>60 fits + 1</b>'],
        ['L1 cost', 'L + λΣ|w|', 'L = 8, w = (3, −4), λ = 0.2 → 8 + 1.4 = <b>9.4</b>'],
        ['L2 cost', 'L + λΣw²', '8 + 0.2 × 25 = <b>13</b>']]),
    trap('Fit scaling and feature selection inside each training fold (no leakage).', 'The test set is used once, after choosing hyperparameters.')])))

# ------------------------------------------------------------------ answers
ANS = [
    ('t1', '√(9 + 16) = 5; Manhattan 3 + 4 = 7.'),
    ('t2', '1/(√2·√2) = 0.5.'),
    ('t3', 'd²: P1 (0, 18), P2 (18, 0), P3 (52, 10), P4 (2, 20) → C1 = {P1, P4}, C2 = {P2, P3}; new C1 = (1.5, 3.5), C2 = (6.5, 6.5); SSE = 6.'),
    ('t4', 'Iteration 1: C1 = {1}, C2 = {2…7} → (1, 1) and (3.5, 4.583). Iteration 2: object 2 moves → C1 = {1, 2} (1.25, 1.5), C2 = {3…7} (3.9, 5.1). Iteration 3: no change.'),
    ('t5', 'Iteration 1: C1 = {1, 5, 6} → (85, 47); C2 = {2, 3, 4} → (72.33, 34.67). Iteration 2: no change → converged.'),
    ('t6', 'Round 1 (ties for B2 and B3 broken toward the first centre): C1 = {A1, B1, B2, B3, C2} → (5.2, 6.4); C2 = {A2, C1} → (1.5, 3.5); C3 = {A3} → (9, 3). Round 2: no change. With ties sent to C3 instead, B2 and B3 join A3 — state your rule.'),
    ('t7', 'a = 2, b = min(5, 8) = 5, s = 3/5 = 0.6.'),
    ('t8', 'Distances AB 1, CD 2.24, DE 2, CE 3.61, BC 3.16. Single: AB 1, DE 2, C–DE 2.24, AB–CDE 3.16. Complete: AB 1, DE 2, C–DE 3.61, AB–CDE 7.21.'),
    ('t9', 'P2P5 0.11, P1P4 0.14, P3–P2P5 0.22, all 0.39.'),
    ('t10', 'AB at 0.15, then C joins at min(0.25, 0.20) = 0.20.'),
    ('t11', 'AB 4, CD 5, AB–CD 11.'),
    ('t12', 'Core: first five (counts 3, 3, 3, 2, 2); border none; noise (25, 80); clusters {P1, P2, P3}, {P4, P5}.'),
    ('t13', 'Core 2, 3, 9; border 1, 4, 8, 10; noise 20; clusters {1, 2, 3, 4} and {8, 9, 10}.'),
    ('t14', 'r₁ = 1/(1 + e⁻²) = 0.881, r₂ = 0.119.'),
    ('t15', 'Target 7.5, TD error 6, new Q = 3.9.'),
    ('t16', 'max Q(S2) = 5; 4 + 0.5(6 + 4.5 − 4) = 7.25.'),
    ('t17', 'Q(S2,a1) = 4 + 0.4(4 + 0.8 − 4) = 4.32. Then Q(S1,a2) = 3 + 0.4(5 + 0.8 × 4.32 − 3) = 5.18 (5.08 if the original table is used, as in the class sheet).'),
    ('t18', 'Target 3, TD error 1, new Q = 2.3.'),
    ('t19', 'Target 5.6, error 0.6, V = 5.3.'),
    ('t20', 'G₀ = 2 + 0.5 × 0 + 0.25 × 4 = 3.'),
    ('t21', 'k = 3, 4, 5: 10(0.027)(0.49) + 5(0.0081)(0.7) + 0.00243 = 0.1323 + 0.0284 + 0.0024 = 0.163.'),
    ('t22', 'ε = 0.3, α = 0.4236; raw 0.06547 / 0.15275; Z = 0.9165; normalised 0.0714 (correct) and 0.1667 (wrong).'),
    ('t23', 'ε = 0.2, α = 0.693; raw (0.2, 0.15, 0.4, 0.05), Z = 0.8 → (0.25, 0.1875, 0.5, 0.0625).'),
    ('t24', '0.42 − 0.69 + 0.20 = −0.07 → class −1.'),
    ('t25', 'F₀ = 6; residuals (−3, −1, 4); F₁ = (5, 5, 8); new residuals (−2, 0, 2); SSE 26 → 8.'),
    ('t26', 'Accuracy 0.88, error 0.12, sensitivity = recall 0.85, specificity 0.8875, precision 0.654, F1 0.739.'),
    ('t27', 'TP 700, FN 300, FP 150, TN 8850; accuracy 0.955, precision 0.824, recall 0.70, F1 0.757.'),
    ('t28', 'TP 150, FP 150, FN 350, TN 14,350; recall 0.30, precision 0.50, F1 0.375, accuracy 0.967.'),
    ('t29', 'TP 270, FN 30, FP 100, TN 1100; accuracy 0.913, precision 0.730, recall 0.90, F1 0.806, specificity 0.917.'),
    ('t30', '5 positives × 5 negatives = 25 pairs; 24 ranked correctly (only 0.35(+) < 0.4(−)) → AUC = 0.96.'),
    ('t31', 'MAE 10,000; MSE 1×10⁸; RMSE 10,000; R² 0.9939.'),
    ('t32', 'Residuals (1, 0, −2); MAE 1; MSE 1.667; RMSE 1.291; SST 8; R² 0.375.'),
]

FORMULAS = [
    ('Unit 3', [('Euclidean', '√Σ(xᵢ − yᵢ)²'), ('Manhattan', 'Σ|xᵢ − yᵢ|'), ('Minkowski', '(Σ|xᵢ − yᵢ|ᵖ)^(1/p)'),
                ('Cosine', 'x·y / (‖x‖‖y‖)'), ('Jaccard', '|A∩B| / |A∪B|'), ('Centroid', 'μₖ = mean of members'),
                ('WCSS / SSE', 'Σₖ Σ ‖x − μₖ‖²'), ('Silhouette', '(b − a) / max(a, b)'), ('Single / complete / avg', 'min / max / mean of cross pairs'),
                ('DBSCAN core', '|N_ε(p)| ≥ MinPts (incl. p)'), ('E-step', 'rᵢₖ = πₖNₖ(xᵢ) / Σⱼ πⱼNⱼ(xᵢ)'), ('M-step', 'πₖ = Nₖ/n, μₖ = Σrᵢₖxᵢ/Nₖ')]),
    ('Unit 4', [('Return', 'G = Σ γᵏ rₜ₊ₖ₊₁'), ('TD(0)', 'V ← V + α[r + γV(s′) − V]'), ('Q-learning', 'Q ← Q + α[r + γ maxQ(s′,·) − Q]'),
                ('Terminal', 'target = r'), ('ε-greedy', 'greedy: 1 − ε + ε/|A|'), ('REINFORCE', 'π ← π + α(Gₜ − b), clamp, normalise'),
                ('Optimal policy', 'π*(s) = argmax over a of Q(s,a)')]),
    ('Unit 5', [('Weighted vote', 'argmaxᵢ Σ wⱼ [Cⱼ(x) = i]'), ('Ensemble error', 'Σ_{k>n/2} C(n,k) εᵏ(1−ε)ⁿ⁻ᵏ'), ('OOB', '(1 − 1/n)ⁿ ≈ 0.368'),
                ('AdaBoost', 'α = ½ ln((1−ε)/ε); w ← w e^(−αyh)/Z'), ('Gradient boost', 'F_m = F_{m−1} + η h_m, r = y − F'),
                ('Accuracy', '(TP + TN)/N'), ('Precision', 'TP/(TP + FP)'), ('Recall / TPR', 'TP/(TP + FN)'), ('Specificity', 'TN/(TN + FP)'),
                ('FPR', 'FP/(FP + TN)'), ('F1', '2PR/(P + R) = 2TP/(2TP + FP + FN)'), ('MCC', '(TP·TN − FP·FN)/√(…)'),
                ('MAE / MSE / RMSE', 'Σ|e|/n · Σe²/n · √MSE'), ('R²', '1 − SSE/SST'), ('L1 / L2', 'L + λΣ|w| · L + λΣw²')]),
]

CSS = '''
@page {size:A4;margin:13mm 12mm 14mm}
* {box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
body {margin:0;font:9.6pt/1.5 'DM Sans Study','DM Sans',Helvetica,Arial,sans-serif;color:#1C1917}
h1,h2,h3 {font-family:'Fraunces Study',Georgia,serif;letter-spacing:-.015em;margin:0}
b,strong {font-weight:700}
.mono,.k,.recipe>b,.trap>b,.try>b,.spot>b {font-family:'JetBrains Mono Study',ui-monospace,monospace}
.cover {border-radius:16px;padding:11mm 10mm 9mm;color:#fff;position:relative;overflow:hidden;
  background:radial-gradient(130% 140% at 100% 0%,#3B82F6 0%,#1D4ED8 40%,#0F172A 100%)}
.cover::after {content:"";position:absolute;right:-20mm;top:-22mm;width:80mm;height:80mm;border-radius:50%;border:1.4mm solid rgba(255,255,255,.13);box-shadow:0 0 0 10mm rgba(255,255,255,.05)}
.cover .kick {font:700 7.5pt 'JetBrains Mono Study',monospace;letter-spacing:.22em;opacity:.85}
.cover h1 {font-size:36pt;line-height:.95;margin:3mm 0 2mm}
.cover h1 em {display:block;font-size:18pt;font-weight:500;opacity:.92;margin-top:2mm}
.cover p {max-width:150mm;margin:0;font-size:10.4pt;opacity:.95}
.chips {display:flex;flex-wrap:wrap;gap:2.4mm;margin-top:5mm}
.chips span {background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.3);border-radius:99px;padding:1mm 3mm;font:700 7.4pt 'JetBrains Mono Study',monospace}
.how {display:grid;grid-template-columns:repeat(4,1fr);gap:2.6mm;margin:5mm 0}
.how div {border:1px solid #E7E5E4;border-radius:10px;padding:2.4mm 3mm;background:#F8FAFC;font-size:8.8pt}
.how b {display:block;font:700 7.2pt 'JetBrains Mono Study',monospace;letter-spacing:.12em;color:#1D4ED8;margin-bottom:.6mm}
.lbl {font:700 8pt 'JetBrains Mono Study',monospace;letter-spacing:.16em;color:#1D4ED8;margin:5mm 0 2mm;display:flex;gap:2mm;align-items:center}
.lbl::after {content:"";flex:1;height:1px;background:#BFDBFE}
.map td:first-child {font-weight:700;white-space:nowrap}
.toc {columns:2;column-gap:7mm;padding:0;margin:0;list-style:none}
.toc li {display:grid;grid-template-columns:8mm 1fr;padding:1mm 0;border-bottom:1px dotted #D6D3D1;break-inside:avoid}
.toc b {color:#1D4ED8;font-family:'JetBrains Mono Study',monospace}
.page {break-before:page}
.fs {display:grid;grid-template-columns:1fr;gap:3.4mm}
.fs section {border:1px solid #E7E5E4;border-radius:12px;padding:3mm 3.4mm;break-inside:avoid}
.fs h3 {font-size:12pt;color:#1D4ED8;margin-bottom:1.5mm}
.fs dl {display:grid;grid-template-columns:30mm 1fr 30mm 1fr;margin:0;gap:.8mm 2.6mm;font-size:8.8pt;align-items:baseline}
.fs dt {font-weight:700} .fs dd {margin:0;font-family:'JetBrains Mono Study',monospace;font-size:8.2pt}
.sec {break-before:page}
.sec header {display:grid;grid-template-columns:auto 1fr;gap:4mm;align-items:center;padding:3mm 4mm;border-radius:12px;color:#fff;
  background:linear-gradient(120deg,#0F172A,#1D4ED8);margin-bottom:3mm}
.sec .n {font:600 24pt/1 'Fraunces Study',serif}
.sec .k {margin:0;font-size:7.2pt;letter-spacing:.14em;opacity:.8}
.sec h2 {font-size:15pt;line-height:1.2}
h3 {font-size:11.5pt;margin:4mm 0 1.5mm;color:#0F172A;break-after:avoid}
h3 + p {break-after:avoid}
p {margin:1.4mm 0}
.spot {border-left:1.3mm solid #F59E0B;background:#FFFBEB;border-radius:0 8px 8px 0;padding:2mm 3mm;font-size:9pt}
.spot b,.recipe>b,.trap>b,.try>b {display:block;font-size:7pt;letter-spacing:.14em;margin-bottom:.8mm}
.spot b {color:#B45309}
.recipe {border:1.4px solid #1D4ED8;background:#EFF6FF;border-radius:10px;padding:2.4mm 3.4mm;margin:2.6mm 0;break-inside:avoid}
.recipe>b {color:#1D4ED8}
.recipe ol {margin:0;padding-left:5mm} .recipe li {margin:.5mm 0}
table {width:100%;border-collapse:collapse;margin:2mm 0;font-size:8.8pt;break-inside:avoid}
th {background:#DBEAFE;text-align:left;padding:1.2mm 2mm;font-weight:700}
td {border-bottom:1px solid #E7E5E4;padding:1.1mm 2mm;vertical-align:top}
table.mat {width:auto;min-width:90mm} table.mat td,table.mat th {text-align:center;min-width:12mm}
table.mat td:first-child {font-weight:700;background:#F8FAFC}
.steps {margin:2mm 0;border-radius:10px;overflow:hidden;border:1px solid #E7E5E4;break-inside:avoid}
.st {display:grid;grid-template-columns:27mm 1fr;border-bottom:1px solid #E7E5E4}
.st:last-child {border-bottom:0}
.st span {background:#F1F5F9;font:700 7.6pt 'JetBrains Mono Study',monospace;color:#1D4ED8;padding:1.6mm 2.4mm}
.st div {padding:1.4mm 2.6mm}
.ans {background:#ECFDF5;border:1px solid #A7F3D0;border-radius:8px;padding:1.8mm 3mm}
.trap {background:#FEF2F2;border:1px solid #FECACA;border-radius:10px;padding:2.2mm 3.2mm;margin:2.6mm 0;break-inside:avoid}
.trap>b {color:#B91C1C} .trap ul {margin:0;padding-left:4.5mm}
.try {background:#FAF5FF;border:1px dashed #A855F7;border-radius:10px;padding:2.2mm 3.2mm;margin:2.6mm 0;break-inside:avoid}
.try>b {color:#7E22CE} .try ul {margin:0;padding:0;list-style:none} .try li {margin:.7mm 0;display:grid;grid-template-columns:9mm 1fr}
.try li i {font:700 8pt 'JetBrains Mono Study',monospace;font-style:normal;color:#7E22CE}
.fig {margin:2mm auto;text-align:center;break-inside:avoid}
.fig .mlfig {width:118mm;height:auto}
figcaption {font:600 7pt 'JetBrains Mono Study',monospace;letter-spacing:.05em;color:#78716C;text-transform:uppercase;margin-top:.6mm}
.key {columns:2;column-gap:7mm;font-size:8.8pt}
.key p {break-inside:avoid;margin:0 0 1.6mm;padding-bottom:1.2mm;border-bottom:1px dotted #D6D3D1}
.key b {color:#7E22CE;font-family:'JetBrains Mono Study',monospace;margin-right:1.5mm}
.end {margin-top:5mm;border-radius:12px;padding:4mm 5mm;color:#fff;background:linear-gradient(120deg,#0F172A,#1D4ED8);break-inside:avoid}
.end h2 {font-size:15pt;margin-bottom:1.5mm} .end ol {margin:0;padding-left:5mm}
'''


def document():
    sys.path.insert(0, str(WORK))
    from build_practice import fonts_css
    tries_n = sum(1 for _ in ANS)
    toc = ''.join(f'<li><b>{i:02}</b><span>{t}</span></li>' for i, t in enumerate([
        'Distance and similarity measures', 'K-means iterations', 'Elbow and silhouette', 'Agglomerative clustering',
        'DIANA (divisive)', 'DBSCAN labelling', 'EM for Gaussian mixtures', 'Q-learning update', 'TD, return, ε-greedy, REINFORCE',
        'Voting and ensemble error', 'AdaBoost', 'Gradient boosting', 'Confusion matrix from a story', 'Multiclass and ROC / AUC',
        'Regression metrics', 'Cross-validation and L1 / L2'], 1))
    examap = table(['Dec 2025 CIE II part', 'Marks', 'Section'], [
        ['Q1a K-means one iteration', '6', '02'], ['Q2a Q-learning update', '3', '08'], ['Q2b Single-linkage dendrogram', '6', '04'],
        ['Q2c Forest vote 60 / 40 + bias–variance', '6', '10'], ['Q3a AdaBoost error and learner weight', '5', '11']], 'map')
    fs = ''.join(f'<section><h3>{u}</h3><dl>' + ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in items) + '</dl></section>' for u, items in FORMULAS)
    key = ''.join(f'<p><b>P{i[1:]}</b>{a}</p>' for i, a in ANS)
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>CI53 Machine Learning · Numericals Workbook</title>'
            f'<style>{fonts_css()}\n{CSS}</style></head><body>'
            '<header class="cover"><div class="kick">NUMERICALS WORKBOOK · CIE II · UNITS 3–5</div>'
            '<h1>CI53<em>Machine Learning</em></h1>'
            '<p>Every calculation that appears in CIE II and the SEE: how the question is worded, the exact steps to write, a fully worked example and past-paper practice with an answer key. Every number was checked in Python.</p>'
            f'<div class="chips"><span>16 NUMERICAL TYPES</span><span>{tries_n} PRACTICE PROBLEMS</span><span>FORMULA SHEET</span><span>ANSWER KEY</span></div></header>'
            '<div class="how"><div><b>1 · SPOT</b>Read the amber box: is this the question in front of you?</div>'
            '<div><b>2 · RECIPE</b>Learn the numbered steps. Each step is usually a mark.</div>'
            '<div><b>3 · WORKED</b>Follow the example once with a pen, then cover it and redo it.</div>'
            '<div><b>4 · TRY</b>Solve the purple problems, then check the key at the back.</div></div>'
            f'<div class="lbl">THE FIVE CALCULATIONS IN THE LAST CIE II (21 OF 30 MARKS)</div>{examap}'
            f'<div class="lbl">CONTENTS</div><ol class="toc">{toc}</ol>'
            f'<div class="page"><div class="lbl">FORMULA SHEET · ONE PAGE</div><div class="fs">{fs}</div>'
            '<div class="end"><h2>In the hall</h2><ol><li>Write the formula line first; substitute; box the answer.</li>'
            '<li>Draw it: distance table, dendrogram with heights, labelled confusion matrix.</li>'
            '<li>Finish every numerical with one sentence of interpretation.</li></ol></div></div>'
            + ''.join(S) +
            f'<section class="sec"><header><span class="n">✓</span><div><p class="k">CHECK YOUR WORK</p><h2>Answer key</h2></div></header><div class="key">{key}</div></section>'
            '</body></html>')


def render_pdf():
    from playwright.sync_api import sync_playwright
    import os
    exe = os.environ.get('CHROME_PATH')
    with sync_playwright() as p:
        b = p.chromium.launch(**({'executable_path': exe, 'args': ['--no-sandbox']} if exe else {}))
        pg = b.new_page()
        pg.goto(OUT.resolve().as_uri(), wait_until='load')
        pg.evaluate('document.fonts.ready')
        pg.emulate_media(media='print')
        foot = ('<div style="font:600 7px Helvetica,Arial,sans-serif;color:#78716c;width:100%;padding:0 12mm;display:flex;justify-content:space-between">'
                '<span>CI53 · Machine Learning · Numericals Workbook</span><span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
        pg.pdf(path=str(PDF), format='A4', print_background=True, prefer_css_page_size=True, outline=True, tagged=True,
               display_header_footer=True, header_template='<div></div>', footer_template=foot)
        b.close()
    print(f'pdf  {PDF.relative_to(ROOT)}  {PDF.stat().st_size / 1e6:.2f} MB')


if __name__ == '__main__':
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(document(), encoding='utf-8')
    print(f'html {OUT.relative_to(ROOT)}')
    if '--pdf' in sys.argv:
        render_pdf()
