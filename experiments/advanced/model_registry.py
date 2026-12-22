"""Pinned model identifiers and revisions (Hugging Face commit hashes read from the Hub API on 2026-12-22).
Every notebook and competitor script loads models through these revisions; RUN_INFO.json records them."""
REVISIONS = {
    "microsoft/unixcoder-base": "5604afdc964f6c53782a6813140ade5216b99006",
    "microsoft/codebert-base": "3b0952feddeffad0063f274080e3c23d75e7eb39",
    "Salesforce/codet5p-110m-embedding": "d9f3a534af4252f04b10cd9f78e05037542d10f6",
    "cross-encoder/nli-deberta-v3-base": "6c749ce3425cd33b46d187e45b92bbf96ee12ec7",
    "cross-encoder/nli-deberta-v3-small": "fa2804872c3b4bd748f38c0185cc85775361e735",
    "Qwen/Qwen2.5-Coder-7B-Instruct": "c03e6d358207e414f1eca0bb1891e29f1db0e242",
    "Qwen/Qwen2.5-Coder-1.5B-Instruct": "2e1fd397ee46e1388853d2af2c993145b0f1098a",
    "deepseek-ai/deepseek-coder-6.7b-instruct": "e5d64addd26a6a1db0f9b863abf6ee3141936807",
    "ibm-granite/granite-8b-code-instruct-4k": "b996987fb31d62d4cb4a19adad1f06ee8a3d6109",
}
LICENCES = {"microsoft/unixcoder-base": "Apache-2.0", "microsoft/codebert-base": "MIT (repository)",
            "cross-encoder/nli-deberta-v3-base": "Apache-2.0", "Qwen/Qwen2.5-Coder-7B-Instruct": "Apache-2.0",
            "deepseek-ai/deepseek-coder-6.7b-instruct": "DeepSeek Model License",
            "ibm-granite/granite-8b-code-instruct-4k": "Apache-2.0"}


def rev(model_id):
    return REVISIONS[model_id]
