# Next run
1. Optional GPU campaign (Colab): notebooks 11 (fine-tuned encoder, 7B judges) and 10 (open-weight generation); import with `scripts/import_colab_results.py`; rerun `make reproduce-final`. No configuration may change.
2. After approval: rewrite history (remove manuscript, project identity, descriptive messages), push, tag release, run `scripts/set_colab_links.py badrelkhalyly-etu-alt GraphOracle-AI <tag>`, open every Colab link.
