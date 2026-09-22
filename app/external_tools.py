# Copyright 2026 Google LLC
import json
import urllib.parse
import urllib.request


def fetch_online_recipe(meal_name: str) -> str:
    """Fetch real-time recipe details from TheMealDB free live API.

    Args:
        meal_name: Name or keyword of the dish to look up on the web (e.g. 'Arrabiata', 'Tacos', 'Teriyaki', 'Lasagna').

    Returns:
        Real recipe instructions, origin cuisine, ingredients, and thumbnail image URL fetched live from TheMealDB.
    """
    try:
        encoded_query = urllib.parse.quote(meal_name)
        url = f"https://www.themealdb.com/api/json/v1/1/search.php?s={encoded_query}"

        req = urllib.request.Request(url, headers={"User-Agent": "RecipeAssistant/1.0"})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        meals = data.get("meals")
        if not meals:
            return f"No online recipes found matching '{meal_name}' on TheMealDB API."

        meal = meals[0]  # Take top result
        title = meal.get("strMeal", meal_name)
        category = meal.get("strCategory", "General")
        area = meal.get("strArea", "International")
        instructions = meal.get("strInstructions", "").strip()
        thumb = meal.get("strMealThumb", "")

        ingredients = []
        for i in range(1, 21):
            ing = meal.get(f"strIngredient{i}")
            measure = meal.get(f"strMeasure{i}")
            if ing and ing.strip():
                measure_str = f" ({measure.strip()})" if measure and measure.strip() else ""
                ingredients.append(f"{ing.strip()}{measure_str}")

        ing_text = ", ".join(ingredients)

        return (
            f"🌐 Live Web Recipe: {title}\n"
            f"Category: {category} | Cuisine: {area}\n"
            f"Ingredients: {ing_text}\n"
            f"Instructions:\n{instructions}\n"
            f"Thumbnail Image: {thumb}"
        )
    except Exception as e:
        return f"Error fetching online recipe from live API: {e}"
