# Copyright 2026 Google LLC
from typing import Optional
from google.cloud import firestore

# IMPORTANT: Hardcode project ID as a string, avoiding project number resolution on Agent Platform
FIRESTORE_PROJECT_ID = "qwiklabs-gcp-02-38edf2234fc1"

db = firestore.Client(project=FIRESTORE_PROJECT_ID)
recipes_ref = db.collection("recipes")


def search_recipes(ingredient: str = "", category: str = "") -> str:
    """Search recipes in the Firestore database by ingredient or category.

    Args:
        ingredient: Optional ingredient to search for (e.g., 'chicken', 'pasta', 'garlic').
        category: Optional recipe category (e.g., 'Italian', 'Quick Dinner').

    Returns:
        A formatted string listing the matching recipes and their ingredients/instructions.
    """
    try:
        docs = list(recipes_ref.stream())
        results = []
        for doc in docs:
            data = doc.to_dict()
            doc_id = doc.id
            title = data.get("title", "Untitled")
            category_val = data.get("category", "")
            ingredients_list = data.get("ingredients", [])
            instructions = data.get("instructions", "")
            prep_time = data.get("prep_time_minutes", 0)
            is_fav = data.get("is_favorite", False)

            # Filter logic
            if category and category.lower() not in category_val.lower():
                continue
            if ingredient and not any(ingredient.lower() in ing.lower() for ing in ingredients_list):
                continue

            fav_str = "⭐ Favorite" if is_fav else ""
            ing_str = ", ".join(ingredients_list)
            results.append(
                f"ID: {doc_id} | Title: {title} {fav_str}\n"
                f"Category: {category_val} | Prep Time: {prep_time} mins\n"
                f"Ingredients: {ing_str}\n"
                f"Instructions: {instructions}\n"
            )

        if not results:
            return f"No recipes found matching ingredient='{ingredient}' category='{category}'."

        return "Found the following recipes:\n\n" + "\n---\n".join(results)
    except Exception as e:
        return f"Error reading recipes from Firestore: {e}"


def add_recipe(
    title: str,
    ingredients: list[str],
    instructions: str,
    category: str = "General",
    prep_time_minutes: int = 20,
) -> str:
    """Add a new recipe to the Firestore database collection.

    Args:
        title: Title of the recipe.
        ingredients: List of ingredients.
        instructions: Cooking and preparation steps.
        category: Recipe category (e.g., 'Italian', 'Quick Dinner', 'Vegetarian').
        prep_time_minutes: Preparation time in minutes.

    Returns:
        A confirmation message with the generated recipe document ID.
    """
    try:
        new_doc_ref = recipes_ref.document()
        doc_data = {
            "title": title,
            "ingredients": ingredients,
            "instructions": instructions,
            "category": category,
            "prep_time_minutes": prep_time_minutes,
            "is_favorite": False,
        }
        new_doc_ref.set(doc_data)
        return (
            f"Successfully added recipe '{title}' to Firestore with ID '{new_doc_ref.id}' under category '{category}'."
        )
    except Exception as e:
        return f"Error adding recipe to Firestore: {e}"


def save_favorite_recipe(recipe_id: str) -> str:
    """Mark a recipe as a favorite in the Firestore database.

    Args:
        recipe_id: The ID of the recipe document to favorite (e.g., 'recipe_1').

    Returns:
        A confirmation message.
    """
    try:
        doc_ref = recipes_ref.document(recipe_id)
        doc = doc_ref.get()
        if not doc.exists:
            return f"Recipe with ID '{recipe_id}' was not found in Firestore."
        doc_ref.update({"is_favorite": True})
        title = doc.to_dict().get("title", recipe_id)
        return f"Recipe '{title}' (ID: {recipe_id}) has been marked as a favorite! ⭐"
    except Exception as e:
        return f"Error updating recipe favorite status in Firestore: {e}"


def generate_grocery_list(recipe_ids: list[str]) -> str:
    """Generate a consolidated grocery shopping list from specified recipe IDs in Firestore.

    Args:
        recipe_ids: A list of recipe document IDs (e.g. ['recipe_1', 'recipe_3']).

    Returns:
        A formatted string listing all needed ingredients and item counts.
    """
    try:
        all_ingredients = []
        titles = []
        for rid in recipe_ids:
            doc = recipes_ref.document(rid.strip()).get()
            if doc.exists:
                data = doc.to_dict()
                titles.append(data.get("title", rid))
                all_ingredients.extend(data.get("ingredients", []))
            else:
                titles.append(f"Unknown ID ({rid})")

        if not all_ingredients:
            return f"No ingredients found for recipe IDs: {recipe_ids}."

        unique_ingredients = sorted(list(set(all_ingredients)))
        ing_bullet_list = "\n".join(f"• {ing.title()}" for ing in unique_ingredients)

        return (
            f"🛒 Consolidated Grocery List for {', '.join(titles)}:\n\n"
            f"{ing_bullet_list}\n\n"
            f"Total unique items: {len(unique_ingredients)}"
        )
    except Exception as e:
        return f"Error generating grocery list: {e}"

