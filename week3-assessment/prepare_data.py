from datasets import load_dataset
from sklearn.model_selection import train_test_split

SEED = 42

# Yelp reviews: real customer feedback, 0 = negative, 1 = positive
data = load_dataset("fancyzhx/yelp_polarity", split="train")
df = data.shuffle(seed=SEED).select(range(3000)).to_pandas()

# 2000 train, 500 validation, 500 test, with the same class balance in each
train, temp = train_test_split(df, test_size=1000, stratify=df["label"], random_state=SEED)
val, test = train_test_split(temp, test_size=500, stratify=temp["label"], random_state=SEED)

for name, part in [("train", train), ("val", val), ("test", test)]:
    part.to_csv(f"{name}.csv", index=False)
    print(name, len(part), part["label"].value_counts().to_dict())