"""Requirement–assertion consistency (RAC) features from a pretrained NLI cross-encoder.

For each oracle, the Javadoc of the focal method is split into sentences (premises, at most 20) and the assertion is
verbalised into a hypothesis that includes its expected value. A DeBERTa-v3 NLI model (pinned revision) scores every
(premise, hypothesis) pair. Label-free; computed identically for every population and cached per instance id.

Features (10): max/mean entailment, max/mean contradiction over sentences; entailment and contradiction of the
@return clause; contrastive margin = max entailment(h) − max entailment(¬h) where ¬h is the negated hypothesis;
contradiction margin = max contradiction(h) − max contradiction(¬h); documentation present; number of premises.
"""
import json
import re
from pathlib import Path

import numpy as np

NLI_MODEL = "cross-encoder/nli-deberta-v3-base"
NLI_REV = "6c749ce3425cd33b46d187e45b92bbf96ee12ec7"
KEYS = ["n_ent_max", "n_ent_mean", "n_con_max", "n_con_mean", "n_ret_ent", "n_ret_con", "n_contrast_ent",
        "n_contrast_con", "n_has_doc", "n_premises"]


def _clean(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|\{@\w+\s*([^}]*)\}", r"\1", s or "")).strip()


def premises(req):
    req = req or ""
    ret = " ".join(m.group(1) for m in re.finditer(r"@return\s+(.*?)(?=@\w+|$)", req, re.S))
    body = re.split(r"\n\s*@", req)[0]
    sents = [_clean(x) for x in re.split(r"(?<=[.!?])\s+|\n\s*\n", body)]
    sents = [s for s in sents if len(s) > 12][:20]
    return sents, _clean(ret)


def hypotheses(i):
    k, e, a = i.get("assert_kind", ""), _clean(i.get("expected") or ""), _clean(i.get("actual") or "")
    a = a or e
    if k == "assertEquals":
        return f"{a} returns {e}.", f"{a} does not return {e}."
    if k == "assertTrue":
        return f"{a} is true.", f"{a} is false."
    if k == "assertFalse":
        return f"{a} is false.", f"{a} is true."
    if k == "assertNull":
        return f"{a} returns null.", f"{a} does not return null."
    if k == "assertNotNull":
        return f"{a} does not return null.", f"{a} returns null."
    if k == "assertNotEquals":
        return f"{a} does not return {e}.", f"{a} returns {e}."
    t = _clean(i.get("assert_text", ""))
    return t, "It is not the case that " + t


class RAC:
    def __init__(self, cache: Path, device="cpu", batch_size=32):
        self.cache = Path(cache)
        self.store = json.loads(self.cache.read_text()) if self.cache.exists() else {}
        self.device, self.bs, self._ce = device, batch_size, None

    def _model(self):
        if self._ce is None:
            from sentence_transformers import CrossEncoder
            self._ce = CrossEncoder(NLI_MODEL, revision=NLI_REV, device=self.device)
            lab = [s.lower() for s in self._ce.model.config.id2label.values()]
            self.ic, self.ie = lab.index("contradiction"), lab.index("entailment")
        return self._ce

    def features(self, insts, save_every=50):
        todo = [i for i in insts if i["instance_id"] not in self.store]
        for n, i in enumerate(todo):
            sents, ret = premises(i.get("requirement"))
            h, nh = hypotheses(i)
            prem = sents or ["No documentation is available."]
            pairs = [(p, h) for p in prem] + [(p, nh) for p in prem] + ([(ret, h)] if ret else [])
            ce = self._model()
            pr = ce.predict(pairs, apply_softmax=True, batch_size=self.bs)
            m = len(prem)
            ent, con = pr[:m, self.ie], pr[:m, self.ic]
            ent_n, con_n = pr[m:2 * m, self.ie], pr[m:2 * m, self.ic]
            r = pr[2 * m] if ret else None
            self.store[i["instance_id"]] = [float(ent.max()), float(ent.mean()), float(con.max()), float(con.mean()),
                                            float(r[self.ie]) if ret else 0.0, float(r[self.ic]) if ret else 0.0,
                                            float(ent.max() - ent_n.max()), float(con.max() - con_n.max()),
                                            float(bool(sents)), float(len(sents))]
            if (n + 1) % save_every == 0:
                self.cache.write_text(json.dumps(self.store))
        if todo:
            self.cache.write_text(json.dumps(self.store))
        return np.array([self.store[i["instance_id"]] for i in insts], float)
