# Reconstruction after ephemeral workspace loss

The original local cloud checkout was lost after the experiment and independent full same-code replay completed. The original source and plan were retained in exact git-show output and independently recorded digests. The files are recovered from that text, not newly preregistered or tuned to match observed results.

- Pinned upstream base: 9929470a7f0d18a3eb11a462065125112b5bfb1c.
- Original local pre-score plan commit (no longer available locally after loss): 9668cd38444393c61a0fda61db368350a69a9956.
- Original implementation commit (retained short identifier, no longer available locally): 8f8859e49.
- Recovered plan commit: 28aade19b7aac14ddd708d4c7d7d93e1cac439aa.
- Recovered implementation commit: 556b9109dc16ec6d46f7e558e3d7ed0a56b5b716.
- The recovered plan has Git blob f66a2178baab0752284d974c429ccbdd178e0510, matching the original recorded blob prefix f66a2178b.
- plan.md SHA-256: 41e40c4a5cfdbd6d557e07e6c3003675f154bd21e1ea471175dff862d031460d.
- run.py SHA-256: 2631ba05a0695fed536b06e53f67f1b5017436e4c1fba8fe24c3cc02d09529bd.
- upstream.sha256 SHA-256: f54bc23577ee0c7c18f0580e3ad32245a4b34bbfda63d086466eaf830c293e23.

The five pinned dependency hashes pass. The recovered source was replayed through its normal CLI. Both returned CSV SHA-256s exactly match the original recorded hashes:

- worlds.csv: 3b7b0957014064d7d03abf48f98ad6e58c1c02dd8b6301be2010dc0680aa595f.
- summary.csv: 9400400cecc65ddac9f8b78e99a08ecacc97d040bc87a1b0d6d89446d44ef19a.

The original independent reviewer (separate Dot native agent) performed source/pre-score review, independently regenerated first-world data and independently recounted all aggregate/invariant statistics using stdin code. It also ran the entire frozen computation once, producing identical original CSVs in memory before loss. The retained independent verification algorithm was then transcribed as recovery_independent_check.py, executed against recovered outputs, and gave the same 935/1,650/314,400 comparisons without mismatch. It is not the lost original author's separate aggregate checker, which was not recovered. recovery-rerun.log and recovery-independent-check.log record the new replay and check. README.md was written anew from the verified results. The recovered provenance is explicit: the original commit IDs are records of prior activity, not claims that those commits survived.
