# What the evidence shows so far (Assam pilot, v0.2 draft)

This note collects the main results in one place so a reader does not need to open every table. It reports indicators and their limits. **It does not say any seat was gerrymandered.** Each item says whether the number is *counted* (from the Commission's papers or the census) or an *estimate* (our model, with a margin). Method details are in `docs/METHODS.md`; every file is described in `data/DATA_DICTIONARY.md`.

Please tell us where this is wrong. See "Questions for reviewers" at the end.

## 1. Seat sizes against the Commission's own rule (counted)
The 2023 order used the 2001 census. The Commission measured each seat against the average for its own district, and allowed 10% either way.
- 98 of 126 seats are within 10% of their district's average; 28 are beyond it, and 13 are beyond 15%.
- The largest gaps: Bajali (Barpeta district) 25.6% below, Dalgaon (Darrang) 22.6% above, Gauripur (Dhubri) 21.6% above, Bilasipara (Dhubri) 20.5% below, Mandia (Barpeta) 18.2% above.
- What it means: a seat well off its district's average gives its voters more or less weight than neighbours in the same district. Whether the reasons were valid (for example, keeping units whole) is for the Commission's papers to show, and the papers for each seat list the units placed in it (`data/commission_paper6_units_2001.csv`).

## 2. Where the seats moved (counted)
Eighteen districts changed their number of seats. Kokrajhar gained two; Kamrup Metropolitan, Lakhimpur, Dhemaji, Tinsukia, Golaghat, Baksa, Udalguri and West Karbi Anglong gained one each. Barpeta lost two; South Salmara, Darrang, Nagaon, Dibrugarh, Sibsagar, Jorhat, Hailakandi and Karimganj lost one each. The total stays 126.
- A what-if from our tables: if every seat used one state-wide average instead of the Commission's density-band averages, four seats would sit in different districts. Dhubri, Morigaon, Nagaon and Karimganj would each keep one more seat than they have; Lakhimpur and Tinsukia (among others) would have one fewer. This is a comparison with a rule the Commission did not use, not a claim about what it should have done. The band rule is stated in its papers.
- Counted census change, 2001 to 2011 (`data/COUNTED_districts_religion_2001_2011.csv`), in those six districts: in Dhubri, Morigaon, Nagaon and Karimganj together, Muslim share 57.4% to 62.0%; in Lakhimpur and Tinsukia together, 9.0% to 10.2%. Dhubri and Morigaon kept their seat counts in the actual 2023 order (5 and 3), Nagaon and Karimganj lost one each, and Lakhimpur and Tinsukia gained one each.
- Reading it: the allocation follows the Commission's density bands and 2001 population, and the Commission's rule never mentions religion. The census change after 2001 is context for the what-if, not evidence of intent. It is a pattern to examine.

## 3. Reserved seats (counted)
Scheduled Caste seats rose from 8 to 9 and Scheduled Tribe seats from 16 to 19. The SC Lok Sabha seat moved from Karimganj to Silchar. Seat-level SC and ST shares are in `data/assam_seats_2023.csv`.

## 4. Before and after, by Lok Sabha seat (estimates)
We laid the 2001 census mix over the old seat outlines (1976 order, DataMeet outlines) and the new ones. The old outlines are rough, so this is done for Lok Sabha seats only, not assembly seats. Muslim share, estimate:
- Barpeta 53.8% to 43.2%; Nowgong to Nagaon 45.0% to 52.5%; Dhubri 70.3% to 73.3%; Kokrajhar 22.0% to 26.0%; Mangaldoi to Darrang-Udalguri 32.6% to 30.6%; Karimganj 53.4% to 54.3%.
- How sure are these? We moved the old outlines by up to 5 km and re-ran the numbers (`data/TEST_old_outline_shift.csv`). Barpeta (-10.6 points) and Nowgong to Nagaon (+7.5) are larger than the largest shift effect we saw for those seats (4.5 and 3.8), so they stand as estimates. Dhubri (+3.0), Kokrajhar (+4.0), Mangaldoi to Darrang-Udalguri (-2.0) and Karimganj (+0.9) are within what a shifted map alone could produce, so we do not read them as changes.
- The Barpeta/Nagaon pair moved the most. Assamese speakers show a matching shift (Barpeta 51% to 66%; Nowgong to Nagaon 58% to 71%).
- Limits: margins of several points, and the old outlines can sit off the real lines. The tables are in `data/EST_lok_sabha_1976_vs_2023_religion.csv` and `..._language.csv`.

## 5. Shape and spread inside districts (measured and estimated)
- Compactness: the median seat fills 67% of its convex outline; the least compact are mostly river-side seats on the Brahmaputra (Gauripur, Goalpara East, Mankachar). Rivers explain many of these.
- Spread: for each district we compare how many seats a group is a majority in with what an even spread would give. In Dhubri, Muslims are about 68% of the district (estimate) and a majority in 4 of its 5 seats; in Barpeta about 70% and 4 of 6. Real settlement is never even, so this points at where to look.

## 6. 2011 mix on the same ground (estimates)
The 2011 census mix laid over the same 2001 ground, so we can see change in mix. Median seat: Muslim share up 2.7 points. Largest Lok Sabha shifts: Nagaon +4.9, Kokrajhar +4.1, Barpeta +4.0, Dhubri +3.9. Six seats cross 50% Muslim (Abhayapuri, Bhowanipur-Sorbhog, Barkhetri, Barhampur, Hojai, Katigorah). Hindi speakers rise in Upper Assam (Dibrugarh +6.5 points).
- Limits: about 39% of village people sit in sub-districts whose 2011 match is weak (units split or redrawn), so local swings are smoothed toward the district's. Not a 2011 headcount.

## What this evidence cannot show
- **Intent.** Nothing here shows why a line was drawn.
- **Votes.** We have no election results by seat, so we cannot test whether lines helped or hurt any party or group.
- **Old assembly seats.** The pre-2023 outlines are too loose for seat-by-seat comparison; the Commission's own old maps would fix this.
- **Caste beyond SC and ST.** The census does not count it.
- **Hill districts and Guwahati.** The village map barely covers them, so seat estimates there use district or block rows and carry wider margins.
- **Mother tongue is not ethnicity or religion.** The census groups some varieties under larger languages and the grouping changed between 2001 and 2011.

## Questions for reviewers
1. Is the framing fair: counted numbers first, estimates labelled, no verdict?
2. Does anything in sections 1 to 3 contradict the Commission's papers as you read them?
3. Are the estimate margins believable to you, especially for 2011 and the old outlines?
4. What would you want shown that is not here (for example, a particular district or community)?
5. Which wording would a general reader misread?

Open an issue on the repository, or write to the contact listed there. Every number can be traced: source files are in `data/source_data/`, and `scripts/validate.py` checks the totals against the Commission's published figures.
