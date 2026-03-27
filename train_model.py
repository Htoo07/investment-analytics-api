import pandas as pd
from sklearn.tree import DecisionTreeRegressor
import joblib

# 1. Create a "Synthetic" Dataset (Like Singapore or Yangon property)
# Features: [sqft, bedrooms, distance_to_city_km, age_of_building]
data = {
    'sqft': [500, 750, 1000, 1200, 1500, 2000, 2500, 3000],
    'bedrooms': [1, 2, 2, 3, 3, 4, 4, 5],
    'dist_km': [15, 10, 8, 5, 4, 2, 1, 0.5],
    'age': [20, 15, 10, 5, 2, 1, 0, 0],
    'price': [300000, 450000, 600000, 850000, 1100000, 1500000, 2100000, 2800000]
}

df = pd.DataFrame(data)

# 2. Features (X) and Target (y)
X = df[['sqft', 'bedrooms', 'dist_km', 'age']]
y = df['price']

# 3. Train the Decision Tree
model = DecisionTreeRegressor(max_depth=5)
model.fit(X, y)

# 4. Save the model to a file
joblib.dump(model, 'property_model.pkl')
print("✅ Model trained and saved as property_model.pkl")