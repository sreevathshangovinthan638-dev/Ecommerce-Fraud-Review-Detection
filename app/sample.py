import random, csv

r = random.Random(81)
with open("transactions.csv", "w", newline="") as out:
    w = csv.writer(out)
    w.writerow(["amount", "attempts", "distance", "account_days", "label"])
    for _ in range(1000):
        amount = round(r.expovariate(0.002), 2)
        attempts = r.randrange(1, 12)
        km = r.randrange(900)
        age = r.randrange(400)
        w.writerow(
            [
                amount,
                attempts,
                km,
                age,
                int(
                    (attempts > 7 and km > 500 or age < 25 and amount > 300)
                    ^ (r.random() < 0.05)
                ),
            ]
        )
with open("reviews.csv", "w", newline="") as out:
    w = csv.writer(out)
    w.writerow(["text", "label"])
    for i in range(600):
        suspicious = r.random() < 0.4
        tone = r.choice(["good", "broken", "poor", "great", "average", "amazing"])
        product = r.choice(["camera", "charger", "screen", "cable", "speaker"])
        phrase = r.choice(
            ["buy now", "limited offer", "free gift", "click for bonus"]
            if suspicious
            else ["after a week", "during travel", "at work", "in my room"]
        )
        w.writerow(
            [
                f"{tone} {product} {phrase} {r.randrange(20)}",
                int(suspicious ^ (r.random() < 0.1)),
            ]
        )
