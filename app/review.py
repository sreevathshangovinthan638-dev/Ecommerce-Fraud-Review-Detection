import re


def signals(text, corpus):
    clean = " ".join(text.casefold().split())
    words = re.findall(r"\w+", clean)
    score = 0
    for i, word in enumerate(words):
        val = int(word in {"great", "amazing", "good", "excellent"}) - int(
            word in {"poor", "bad", "broken", "terrible"}
        )
        score += -val if i and words[i - 1] in {"not", "never"} else val
    return dict(
        duplicate=clean in {" ".join(t.casefold().split()) for t in corpus},
        repeated=bool(re.search(r"\b(\w+)\s+\1\b|!{3}", clean)),
        sentiment="positive" if score > 0 else "negative" if score < 0 else "neutral",
    )


def trust(events):
    grouped = events.groupby("product").risk.agg(["mean", "size"])
    grouped["trust"] = (100 * (1 - grouped["mean"])).round(1)
    return grouped[["trust", "size"]]
