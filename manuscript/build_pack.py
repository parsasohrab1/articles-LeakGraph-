"""Build the LeakGraph manuscript pack from the measured JSON files."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "results" / "figures"
OUT = Path(__file__).resolve().parent
AUTHOR = "Mohammad Parsa Sohrabi"
AFFIL = "Petro Pala Toos, Tehran, Iran"
EMAIL = "oil.ms.sohrabi@gmail.com"
TITLE = (
    "Pressure-Residual Alarms on the BattLeDIM L-Town Simulation, and the "
    "Coverage Cost of Recalibrating a Graph Localiser"
)


def doc():
    document = Document()
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    return document


def add(document, text):
    document.add_paragraph(text)


def heading(document, text, level=1):
    document.add_heading(text, level=level)


def save(document, name):
    path = OUT / name
    document.save(path)
    return path


def manuscript():
    d = doc()
    add(d, TITLE)
    add(d, AUTHOR)
    add(d, AFFIL)
    add(d, f"Corresponding author: {EMAIL}")
    add(d, "Prepared for the Journal of Water Resources Planning and Management as a research paper.")
    add(d, "L-Town numbers come from data/hourly_scores.csv, data/leaks.csv, and research/results.json. Wilson intervals and diameter strata are research/scientific_layer.py. The graph study is a separate linearised synthetic grid stored under the synthetic key of results.json. It is not a localisation result on L-Town.")

    heading(d, "Abstract")
    add(
        d,
        "BattLeDIM L-Town is an EPANET simulation with 33 labeled leaks, not a field network. "
        "Each hour is scored by the largest sensor-wise pressure change against the same "
        "five-minute slot on the previous 14 days, scaled by the 2018 leak-free median absolute "
        "deviation. A predeclared rule alerts above a score of 3. A split-conformal rule alerts "
        "above the 0.90 quantile of 2,401 leak-free 2018 hours, which is 5.697. In 2019 every "
        "one of the 8,760 hours falls inside the published start-to-end interval of at least one "
        "leak, and 6,694 hours (76.4 percent) meet an emergence window. Hour-level precision is "
        "then 0.800 for the simple rule and 0.835 for the conformal rule, only 0.036 and 0.071 "
        "above that 0.764 base rate. Wilson 95 percent intervals for the 2019 false-alarm rate "
        "are 0.621–0.663 (simple) and 0.239–0.277 (conformal). The conformal rule's 2018 "
        "false-alarm rate is 0.100 (0.088–0.112), so the 0.10 certificate holds on the "
        "calibration hours and does not hold on the next year. Event detection looks stronger "
        "than it is: the simple rule hits all 19 leaks that start in 2019 inside 24 hours, with "
        "median delay zero, because the threshold is loose. The conformal rule hits 18 of 19, "
        "with median delay 0.79 hours overall and 5.67 hours on incipient leaks. On a separate "
        "synthetic 8 by 8 grid, graph localisation top-1 rises from 0.37 to 0.83 as sensors go "
        "from 4 to 12, against 0.05 to 0.17 for the sensor with the largest head drop. Tripling "
        "demand noise drops conformal coverage to 0.48–0.58. Recalibration restores coverage "
        "near 0.90 and inflates the mean set to between 9.7 and 23.6 nodes out of 64.",
    )
    heading(d, "Keywords")
    add(d, "water distribution; leak detection; BattLeDIM; conformal threshold; false-alarm rate; graph localisation; simulation")

    heading(d, "1. Introduction")
    add(
        d,
        "A leak alarm on a water network is easy to overstate. If the score is a pressure "
        "residual and the year under study already contains many overlapping leaks, a high "
        "precision can be the base rate. If the score is also on for most leak-free hours, "
        "a hit within a day of each leak start is what a noisy rule produces, not evidence "
        "that the leak was found. The first question of this paper is what the 2019 hour-level "
        "rates on the BattLeDIM L-Town simulation actually exceed, once the prevalence of "
        "labeled emergence hours is subtracted, and whether a false-alarm certificate fit in "
        "2018 still describes 2019.",
    )
    add(
        d,
        "The second question is kept on a different network so that it is not mistaken for an "
        "L-Town localisation. On a linearised synthetic grid, a posterior over leak nodes can "
        "be wrapped in a split-conformal set. The question is how top-1 skill scales with the "
        "number of sensors, and what happens to coverage and set size when demand noise is "
        "three times the value used to fit the threshold. An earlier note reported the L-Town "
        "rates without the base-rate comparison and without this separation, and it was declined "
        "for insufficient novelty. The contribution here is the measurement of how little "
        "hour-level precision adds, the year-to-year failure of the false-alarm certificate, "
        "and the set-size cost of restoring coverage on the synthetic graph.",
    )

    heading(d, "2. Data")
    heading(d, "2.1 L-Town", 2)
    add(
        d,
        "L-Town is the EPANET network published with the BattLeDIM benchmark (Vrachimis and "
        "colleagues, Zenodo, doi:10.5281/zenodo.4017659, CC-BY-4.0). Pressures are simulated "
        "SCADA at 33 sensors and a five-minute step. They are not field measurements. The "
        "configuration lists 33 leaks, 14 starting in 2018 and 19 starting in 2019, each with "
        "a pipe identifier, a start, an end, a peak time, a diameter, and a type (abrupt or "
        "incipient). Several leaks are coded through 31 December 2019. After the 14-day "
        "baseline burn-in, the hourly file has 17,184 hours, of which 8,760 fall in 2019 and "
        "2,401 are 2018 hours outside every emergence window.",
    )
    heading(d, "2.2 Synthetic grid", 2)
    add(
        d,
        "The graph experiment is an 8 by 8 linearised grid with a reservoir node removed from "
        "the unknown, leaving 64 candidate nodes. It is not L-Town, it has no EPANET run, and "
        "its leaks are drawn inside the linear model that the localiser assumes. Sensor counts "
        "are 4, 8, and 12. A same-condition block uses the noise level used at calibration. "
        "A shift block multiplies unmodelled demand noise by three. A third block recomputes "
        "the conformal threshold on 100 shifted samples. The baseline picks the sensor node "
        "with the largest head drop. It does not search the graph.",
    )

    heading(d, "3. Methods")
    heading(d, "3.1 L-Town score", 2)
    add(
        d,
        "At each five-minute sample the residual is pressure minus the median of that clock "
        "slot over the previous 14 days, not including the current sample. Hours with all "
        "twelve samples finite are kept. The hourly score is the maximum, over the 33 sensors, "
        "of the absolute hourly-mean residual divided by a sensor scale. The scale is 1.4826 "
        "times the median absolute deviation of that sensor's 2018 hourly means outside "
        "emergence windows. The simple rule alerts when the score exceeds 3, a threshold "
        "fixed before the 2019 counts were used as a claim. The conformal rule alerts when "
        "the score exceeds the split-conformal 0.90 quantile of the 2,401 calibration hours. "
        "That quantile is 5.697. Alerts use a strict exceedance.",
    )
    add(
        d,
        "An emergence window runs from the published start to the published peak and is at "
        "least 24 hours. Abrupt leaks peak at the start, so their window is the 24-hour floor. "
        "Incipient leaks can have a peak weeks after the start, so their window is long. "
        "Hour-level precision, recall, and false-alarm rate use this window as the positive "
        "class. They are not the fraction of leaks found. Event detection asks whether any "
        "alert falls inside the window, and, separately, inside the first 24 hours, and it "
        "records the delay from the start to the first alert. Wilson 95 percent intervals "
        "use the published true-positive, false-positive, and false-negative counts. "
        "Diameter strata split the 19 leaks that start in 2019 at their median diameter, "
        "0.0141 m. With nine or ten leaks in a stratum, a rate of 8/9 or 9/10 is a description, "
        "not a precise effect.",
    )
    heading(d, "3.2 Synthetic localiser", 2)
    add(
        d,
        "The localiser uses the linear map from a nodal leak to the head drop at the sensors. "
        "Sensor noise and demand noise give a covariance. The posterior over nodes is the "
        "profile likelihood of a non-negative leak flow with a Gaussian prior, evaluated in "
        "closed form. The conformal score is one minus the posterior probability of the true "
        "node. Coverage is the fraction of trials whose true node remains in the set. Set size "
        "is the number of nodes kept. Top-1 is the fraction of trials in which the posterior "
        "mode is the true node. Top-3 allows the true node to be among the three largest "
        "posterior masses. These quantities are read from the stored synthetic block. They "
        "are not re-simulated in this manuscript build.",
    )

    heading(d, "4. Results")
    heading(d, "4.1 What 2019 is", 2)
    add(
        d,
        "Every one of the 8,760 hours in 2019 lies inside the published lifetime of at least "
        "one leak. The network is not a year of rare events if lifetime means start to end. "
        "The emergence window, which is the positive class actually scored, covers 6,694 hours, "
        "a base rate of 0.764. There are 2,066 hours outside every emergence window. Those "
        "are the only hours that can count as false alarms. Figure 1 shows the hour-level rates "
        "with that base rate drawn across the precision bars.",
    )
    heading(d, "4.2 Hour-level rates", 2)
    add(
        d,
        "The simple rule on 2019 hours has 5,305 true positives, 1,327 false positives, "
        "1,389 false negatives, and 739 true negatives. Precision is 0.800 (Wilson 0.790–0.809), "
        "recall is 0.793 (0.783–0.802), and the false-alarm rate is 0.642 (0.621–0.663). "
        "Precision exceeds the 0.764 onset base rate by 0.036. The conformal rule has 2,692 "
        "true positives, 532 false positives, 4,002 false negatives, and 1,534 true negatives. "
        "Precision is 0.835 (0.822–0.847), recall is 0.402 (0.390–0.414), and the false-alarm "
        "rate is 0.258 (0.239–0.277). Precision exceeds the base rate by 0.071. Both rules "
        "are more precise than a coin flip only in the weak sense that they beat a class that "
        "already covers three quarters of the year. Figure 3 shows the two gaps.",
    )
    add(
        d,
        "On the 2,401 calibration hours the conformal false-alarm rate is 0.100 (Wilson "
        "0.088–0.112), which covers the nominal 0.10. The simple rule's calibration "
        "false-alarm rate is 0.365. The certificate that was fit in 2018 therefore describes "
        "2018 and misses 2019 by about fifteen points, and the interval on the 2019 rate "
        "does not reach 0.10. Figure 2 shows the 2019 false-alarm rates with those intervals "
        "and the nominal 0.10 line.",
    )
    heading(d, "4.3 Events are not hours", 2)
    add(
        d,
        "The simple rule detects all 19 leaks that start in 2019 inside the emergence window "
        "and inside 24 hours. The median delay is 0.0 hours for abrupt leaks, incipient leaks, "
        "leaks below the median diameter, and leaks at or above it. A delay of zero with a "
        "false-alarm rate of 0.64 means the score is already over 3 in the first hour, which "
        "is what a low threshold does, including in hours that are not emergences. The "
        "conformal rule detects 18 of 19 leaks (0.947). The miss is one abrupt leak in the "
        "half with diameter at or above 0.0141 m (8 of 9 abrupt; 9 of 10 in that diameter half; "
        "10 of 10 incipient; 9 of 9 in the smaller half). Median delay is 0.38 hours on abrupt "
        "leaks and 5.67 hours on incipient leaks. That difference is a description of 19 leaks "
        "on a simulation in which emergences overlap. It is not a field estimate of time to "
        "detect. Figure 4 places event detection next to hour-level recall so the two are "
        "not read as the same skill.",
    )
    heading(d, "4.4 Synthetic graph, separately", 2)
    add(
        d,
        "Under the noise used at calibration, top-1 is 0.370, 0.675, and 0.828 at 4, 8, and "
        "12 sensors. Top-3 is 0.649, 0.888, and 0.941. Mean hop error is 1.413, 0.565, and "
        "0.324. The largest-drop sensor baseline reaches only 0.052, 0.113, and 0.173, with "
        "hop error 3.637, 2.639, and 2.372. Conformal coverage is 0.885, 0.921, and 0.913, "
        "with mean set size 5.75, 2.43, and 1.40 nodes. More sensors both localize better and "
        "shrink the set, in this matched-noise case. Figure 5 shows top-1.",
    )
    add(
        d,
        "With demand noise tripled and the old threshold left in place, top-1 falls to 0.203, "
        "0.362, and 0.493. Coverage falls to 0.475, 0.517, and 0.576. Recalibrating the "
        "threshold on 100 shifted trials returns coverage to 0.917, 0.898, and 0.912 and "
        "does not return the point skill: top-1 stays at the shifted values. The mean set "
        "size becomes 23.6, 12.4, and 9.7 nodes out of 64. The certificate can be restored. "
        "The set that restores it is a large fraction of the grid when few sensors are present, "
        "and it is still about ten nodes at 12 sensors. Figure 6 shows shifted coverage and "
        "the recalibrated set size. None of these trials is an L-Town pipe.",
    )
    for name, caption in (
        ("fig01_hour_rates.png", "Figure 1. 2019 hour-level precision, recall, and false-alarm rate on simulated L-Town. The dashed line is the 0.764 emergence base rate."),
        ("fig02_far_wilson.png", "Figure 2. 2019 false-alarm rate with Wilson 95 percent intervals. The dashed line is the nominal 0.10."),
        ("fig03_precision_gap.png", "Figure 3. Precision minus the emergence base rate."),
        ("fig04_event_vs_hour.png", "Figure 4. Fraction of 2019 leak starts detected within 24 hours, next to hour-level recall."),
        ("fig05_synthetic_top1.png", "Figure 5. Synthetic 8×8 grid: top-1 of the graph posterior and of the largest-drop sensor."),
        ("fig06_synthetic_shift.png", "Figure 6. Synthetic grid under tripled demand noise: conformal coverage before recalibration, and mean set size after it."),
    ):
        d.add_picture(str(FIG / name), width=Inches(6.2))
        add(d, caption)

    heading(d, "5. Discussion")
    add(
        d,
        "The L-Town result is a statement about evaluation, not a new detector. A residual "
        "score with a fixed threshold and a residual score with a conformal threshold both "
        "produce precision that a reader can mistake for skill. After the emergence base rate "
        "is subtracted, the remaining precision is a few points. The conformal rule does cut "
        "the false-alarm rate from 0.64 to 0.26, and it pays with recall of 0.40 instead of "
        "0.79. That trade is real on this simulation. It is not a 0.10 false-alarm guarantee "
        "for the next year. The guarantee held on the hours that built the quantile and failed "
        "on 2019, which is the definition of a certificate that does not travel across the "
        "benchmark's own year boundary.",
    )
    add(
        d,
        "Event-level detection is the wrong headline. Nineteen leaks, a threshold that alarms "
        "on most non-emergence hours, and a median delay of zero do not show that leaks were "
        "localized or even that they were distinguished from the background. The one conformal "
        "miss and the longer incipient delay are worth recording because they stop a claim of "
        "perfect detection. They are not large enough, on 19 simulated events with overlapping "
        "windows, to support a diameter law.",
    )
    add(
        d,
        "The synthetic grid is where a graph method can be discussed without pretending it "
        "ran on L-Town. Skill scales with sensors, and it beats the sensor with the largest "
        "drop, under the noise the model expects. When demand noise is larger than that, "
        "coverage falls below 0.60 at every sensor count tested. Putting the threshold back "
        "on shifted data repairs coverage and leaves a set that, at four sensors, contains "
        "more than a third of the nodes. A set of that size is a shortlist, not a dig "
        "location. The paper therefore does not claim a field localisation method, and it "
        "does not claim that the L-Town residual score localises a pipe.",
    )
    add(
        d,
        "L-Town's leak list, with many leaks left open until the end of 2019, makes the "
        "lifetime occupancy 1.0 and the emergence occupancy 0.76. A benchmark year structured "
        "that way cannot measure the false-alarm behavior of a quiet network. The 2,066 "
        "non-emergence hours are the entire false-alarm sample. The synthetic grid has the "
        "opposite limit: the localiser is tested inside the linear model it assumes, so the "
        "same-condition coverage is not evidence about model error, only about noise and "
        "about a shift in the noise scale.",
    )

    heading(d, "6. Conclusions")
    add(
        d,
        "On simulated L-Town, 2019 hour-level precision of 0.800 and 0.835 sits 0.036 and "
        "0.071 above the emergence base rate. A conformal false-alarm rate of 0.10 in the "
        "2018 calibration hours becomes 0.26 in 2019, with a Wilson interval that excludes "
        "0.10. Detecting 19 of 19 or 18 of 19 leak starts is not the same as hour-level skill. "
        "On a separate synthetic grid, graph localisation improves as sensors are added and "
        "loses its coverage when demand noise is tripled; recalibration returns the coverage "
        "and enlarges the set. The residual score is not a localisation method, and the graph "
        "set is not an L-Town result.",
    )
    heading(d, "Data and code")
    add(
        d,
        "BattLeDIM L-Town pressures and the leak configuration are the Zenodo record "
        "doi:10.5281/zenodo.4017659. research/run_study.py writes research/results.json. "
        "research/scientific_layer.py writes results/scientific_layer.json and the six figures.",
    )
    heading(d, "Declarations")
    add(d, f"Author: {AUTHOR}, {AFFIL}, {EMAIL}. Sole author.")
    add(d, "Funding: none. Competing interests: none. The author is willing to review papers in this subject.")
    add(d, "An earlier manuscript (ESWA-D-26-47625) was declined by Expert Systems with Applications for insufficient novelty. This version is a benchmark measurement and a separate synthetic graph limit, not a claim of a new field detector.")
    return save(d, "LeakGraph-JWRPM-REALDATA-manuscript.docx")


def side_files():
    abstract = doc()
    add(abstract, "Abstract")
    add(
        abstract,
        "On the BattLeDIM L-Town EPANET simulation, every 2019 hour lies inside some published "
        "leak lifetime, and 76.4 percent of hours meet an emergence window. A pressure-residual "
        "score with a threshold of 3 has precision 0.800, recall 0.793, and false-alarm rate "
        "0.642. The split-conformal 0.90 threshold fit on 2,401 leak-free 2018 hours (score 5.697) "
        "has precision 0.835, recall 0.402, and false-alarm rate 0.258 (Wilson 0.239–0.277). "
        "Precision exceeds the emergence base rate by only 0.036 and 0.071. The 2018 conformal "
        "false-alarm rate is 0.100, so the certificate does not survive the next year. The simple "
        "rule detects all 19 leaks that start in 2019 with median delay zero because the threshold "
        "is loose. On a separate synthetic 8×8 grid, localisation top-1 rises from 0.37 to 0.83 "
        "with 4 to 12 sensors. Tripled demand noise drops coverage to about 0.5, and recalibration "
        "restores it by expanding the mean set to 9.7–23.6 of 64 nodes. L-Town is not a field "
        "network, and the graph study is not an L-Town localisation.",
    )
    save(abstract, "LeakGraph-abstract.docx")

    highlights = doc()
    add(highlights, "Highlights")
    for line in (
        "L-Town is an EPANET simulation. Every 2019 hour overlaps a published leak lifetime.",
        "Hour-level precision beats the 0.764 emergence base rate by only 0.036 and 0.071.",
        "A 2018 conformal false-alarm rate of 0.10 becomes 0.26 in 2019.",
        "Detecting 19 of 19 leak starts is not hour-level skill when the threshold is loose.",
        "On a synthetic grid, more sensors raise top-1 from 0.37 to 0.83 under matched noise.",
        "Recalibration after a noise shift restores coverage and inflates the candidate set.",
    ):
        add(highlights, line)
    save(highlights, "LeakGraph-highlights.docx")

    keywords = doc()
    add(keywords, "Keywords")
    add(keywords, "water distribution; leak detection; BattLeDIM; conformal threshold; false-alarm rate; graph localisation; simulation")
    save(keywords, "LeakGraph-keywords.docx")

    cover = doc()
    add(cover, "Cover letter")
    add(cover, "6 December 2026")
    add(cover, "Editor, Journal of Water Resources Planning and Management")
    add(cover, AUTHOR)
    add(cover, AFFIL)
    add(cover, EMAIL)
    add(cover, f"Manuscript: {TITLE}")
    add(
        cover,
        "Please consider this research paper. It measures two claims that are easy to over-read "
        "in leak-detection benchmarks. On simulated L-Town, hour-level precision looks acceptable "
        "until it is set against a year in which 76 percent of hours already sit in a labeled "
        "emergence window. A conformal false-alarm target of 0.10 holds on the 2018 hours used "
        "to set the threshold and fails in 2019. Event detection of 18 or 19 leaks is reported "
        "beside hour-level recall so the two are not confused. A graph localiser is evaluated "
        "only on a synthetic grid, where sensor count helps under matched noise and a demand-noise "
        "shift is repaired only by a much larger candidate set. An earlier manuscript was declined "
        "by Expert Systems with Applications (ESWA-D-26-47625) for insufficient novelty. This "
        "version does not propose a new field detector. It reports the base-rate gap, the "
        "year-to-year certificate failure, and the set-size cost on the synthetic graph. "
        "L-Town is identified throughout as a simulation.",
    )
    add(cover, "I am willing to review papers on water-network monitoring. There are no competing interests and no funding to declare.")
    add(cover, AUTHOR)
    save(cover, "LeakGraph-cover-letter.docx")

    declaration = doc()
    add(declaration, "Declaration")
    add(declaration, f"The manuscript has one author, {AUTHOR}, {AFFIL}.")
    add(declaration, "Funding: none. Competing interests: none.")
    add(declaration, "The L-Town series are a published hydraulic simulation. No human or animal subjects are involved. No field network is claimed.")
    save(declaration, "LeakGraph-declaration.docx")


if __name__ == "__main__":
    print(manuscript())
    side_files()
