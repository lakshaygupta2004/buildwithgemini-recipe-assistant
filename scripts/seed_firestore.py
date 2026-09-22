# Copyright 2026 Google LLC
import os
from google.cloud import firestore

# IMPORTANT: Hardcode the project ID as a string, avoiding project number resolution on Agent Platform
PROJECT_ID = "qwiklabs-gcp-02-38edf2234fc1"

db = firestore.Client(project=PROJECT_ID)

SEEDED_RECIPES = [
    {
        "id": "recipe_1",
        "title": "Classic Margherita Pizza",
        "ingredients": ["pizza dough", "tomato sauce", "fresh mozzarella", "basil leaves", "olive oil"],
        "instructions": "Stretch dough, spread sauce, top with mozzarella. Bake at 450°F for 12 mins. Garnish with basil.",
        "category": "Italian",
        "prep_time_minutes": 20,
        "is_favorite": True,
    },
    {
        "id": "recipe_2",
        "title": "Garlic Butter Chicken and Rice",
        "ingredients": ["chicken breast", "garlic", "rice", "butter", "chicken broth", "parsley"],
        "instructions": "Sear chicken in garlic butter. Cook rice in chicken broth. Combine and simmer until chicken is cooked through.",
        "category": "Quick Dinner",
        "prep_time_minutes": 25,
        "is_favorite": True,
    },
    {
        "id": "recipe_3",
        "title": "Creamy Tuscan Pasta",
        "ingredients": ["penne pasta", "heavy cream", "sun-dried tomatoes", "spinach", "garlic", "parmesan"],
        "instructions": "Boil pasta. Sauté garlic, tomatoes, and spinach. Add cream and parmesan, toss with pasta.",
        "category": "Italian",
        "prep_time_minutes": 15,
        "is_favorite": False,
    },
]

def seed_recipes():
    print(f"Seeding recipes into Firestore collection 'recipes' in project '{PROJECT_ID}'...")
    recipes_ref = db.collection("recipes")
    for recipe in SEEDED_RECIPES:
        doc_id = recipe["id"]
        doc_data = {k: v for k, v in recipe.items() if k != "id"}
        recipes_ref.document(doc_id).set(doc_data)
        print(f" - Seeded: {doc_id} -> '{recipe['title']}'")
    print("Seeding complete!")

if __name__ == "__main__":
    seed_recipes()
