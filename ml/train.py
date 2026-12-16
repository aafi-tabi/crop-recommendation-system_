import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report,accuracy_score,recall_score,precision_score,confusion_matrix
import joblib

dataset = pd.read_csv("ml/Crop_recommendation.csv")

features = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

X = dataset[features]
Y = dataset["label"]

X_train,X_test,Y_train,Y_test = train_test_split(X,Y, test_size=0.2, stratify=Y,random_state=42)

print(X_train.shape)
print(X_test.shape)
print(Y_train.shape)
print(Y_test.shape)

tree = DecisionTreeClassifier(random_state=42)
randomForest =  RandomForestClassifier(random_state=42)

tree_scores = cross_val_score(tree, X_train,Y_train, cv=5)
randomForest_scores = cross_val_score(randomForest, X_train,Y_train, cv=5)

print(f"Decision Tree Scores: {tree_scores.mean():.4f}, std: {tree_scores.std():.4f}")
print(f"Random Forest Scores: {randomForest_scores.mean():.4f}, std: {randomForest_scores.std():.4f}")
print("------------------")

best_model = None
if(tree_scores.mean() > randomForest_scores.mean()):
    best_model = tree
    print("Decision Tree")
else:
    best_model = randomForest
    print("Random Forest")
print("------------------")

best_model.fit(X_train,Y_train)
Y_pred = best_model.predict(X_test)

print(f"Accuracy: {accuracy_score(Y_test,Y_pred)}")
print(f"Precision Score: {precision_score(Y_test,Y_pred, average='macro')}")
print(f"Recall: {recall_score(Y_test,Y_pred, average='macro')}")
print("------------------")

print(classification_report(Y_test,Y_pred))
print("------------------")

labels = sorted(Y.unique())
confusionMatrix = confusion_matrix(Y_test,Y_pred, labels=labels)
print(confusionMatrix)

joblib.dump(best_model,"ml/model.joblib")
print("model has been stored")