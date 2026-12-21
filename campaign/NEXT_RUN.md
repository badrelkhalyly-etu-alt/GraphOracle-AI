# Next run

1. On Colab (GPU) or with `*.hf.co` allowed: run notebook 11 (B5, B6, B7) and notebook 10 (E6, 306 classes); export with
   `scripts/export_colab_results.py`, import with `scripts/import_colab_results.py`.
2. `make reproduce-final` — the harness adds competitor rows; `make_final_figures.py` adds their curves.
3. Replace the RQ5 subsection (`paper/acc_6b_competitors.tex`) by the measured comparison; if E6 is executed, add it to RQ4 with
   the 36/19 overlap split. No other result may change.
4. After authorisation: publish the repository, tag a release, run `scripts/set_colab_links.py OWNER REPO TAG`, open every link.
