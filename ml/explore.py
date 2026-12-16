import pandas as pd

try:
    dataset = pd.read_csv("ml/Crop_recommendation.csv")
    print("File retrived sucessfully")
except FileNotFoundError:
    print("File not found")

print(dataset.info())
print("--------------------")
print(dataset.describe())
print("--------------------")
print(dataset.head())
print("--------------------")
print(dataset["label"].value_counts())
print("--------------------")
print(dataset.duplicated().sum())
