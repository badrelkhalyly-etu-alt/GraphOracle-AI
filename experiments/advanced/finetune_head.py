"""Fine-tuning helper for B5 (finetuned variant). Grouped 5-fold OOF on development data, then one model on all
development data to score E5. Plain PyTorch loop (no PEFT: the development set has 803 oracles)."""
import numpy as np


def _train(model_id, texts, y, seed, epochs=3, lr=2e-5, bs=16):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    torch.manual_seed(seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    from model_registry import rev
    tok = AutoTokenizer.from_pretrained(model_id, revision=rev(model_id))
    m = AutoModelForSequenceClassification.from_pretrained(model_id, revision=rev(model_id), num_labels=2).to(dev)
    opt = torch.optim.AdamW(m.parameters(), lr=lr)
    w = torch.tensor([len(y) / (2 * max(1, (y == 0).sum())), len(y) / (2 * max(1, (y == 1).sum()))], dtype=torch.float).to(dev)
    lossf = torch.nn.CrossEntropyLoss(weight=w)
    rng = np.random.default_rng(seed)
    m.train()
    for _ in range(epochs):
        o = rng.permutation(len(y))
        for s in range(0, len(o), bs):
            b = o[s:s + bs]
            enc = tok([texts[k] for k in b], padding=True, truncation=True, max_length=512, return_tensors="pt").to(dev)
            loss = lossf(m(**enc).logits, torch.tensor(y[b]).to(dev))
            opt.zero_grad(); loss.backward(); opt.step()
    m.eval()
    return tok, m, dev


def _predict(tok, m, dev, texts, bs=32):
    import torch
    out = []
    with torch.no_grad():
        for s in range(0, len(texts), bs):
            enc = tok(texts[s:s + bs], padding=True, truncation=True, max_length=512, return_tensors="pt").to(dev)
            out.append(torch.softmax(m(**enc).logits, -1)[:, 1].cpu().numpy())
    return np.concatenate(out)


def finetune_predict(model_id, dev_texts, y, groups, e5_texts, seed):
    from sklearn.model_selection import GroupKFold
    oof = np.zeros(len(y))
    for tr, te in GroupKFold(5).split(dev_texts, y, groups):
        tok, m, d = _train(model_id, [dev_texts[k] for k in tr], y[tr], seed)
        oof[te] = _predict(tok, m, d, [dev_texts[k] for k in te])
    tok, m, d = _train(model_id, dev_texts, y, seed)
    from model_registry import rev
    return oof, _predict(tok, m, d, e5_texts), getattr(m.config, "_commit_hash", None) or rev(model_id)
