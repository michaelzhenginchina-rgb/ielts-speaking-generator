#!/usr/bin/env python3
"""
IELTS Speaking Part 1 - Simple Personalized Food Answers
Start with one topic, expand later!
"""

def collect_food_info():
    """Collect information about food preferences"""
    print("🍝 IELTS Speaking - Food Topic")
    print("Answer these questions to generate YOUR personalized answers:\n")

    favorite_food = input("1. What's your favorite food? (e.g., hot pot, pizza, sushi) ")
    childhood_food = input("2. What did you love eating as a child? (be specific - one food) ")
    reason = input("3. Why do you like your favorite food? (e.g., it's delicious and nutritious) ")

    return {
        "favorite_food": favorite_food,
        "childhood_food": childhood_food,
        "reason": reason
    }

def clean_input(text):
    """Clean and process user input for better flow"""
    # Remove uncertainty phrases
    text = text.replace("not sure maybe", "").replace("maybe", "").replace("not sure", "")
    # Remove extra spaces and periods
    text = " ".join(text.split()).strip()
    return text

def generate_food_answers(food_info):
    """Generate personalized food answers at Band 6.0-6.5 level"""

    # Clean the inputs
    favorite_food = clean_input(food_info["favorite_food"])
    childhood_food = clean_input(food_info["childhood_food"])
    reason = clean_input(food_info["reason"])

    answers = {}

    # Question 1: Favorite food - Better template
    answers["q1"] = f"""I think my favorite food is {favorite_food}. The main reason is that it's {reason}, which I really appreciate. I also enjoy eating it with my friends or family, because we can spend time together while eating. It just makes me feel relaxed and happy."""

    # Question 2: Childhood food - Better template
    answers["q2"] = f"""When I was young, I mainly loved {childhood_food}. At that time I didn't really care about health, I just ate what tasted good. My parents always told me to eat more vegetables, but I didn't listen very well."""

    # Question 3: Seasonal eating (general answer)
    answers["q3"] = """Yes, I do. In summer I prefer something light and cool, like salads and cold drinks. But in winter I usually eat hot and spicy food because it helps me stay warm. So my eating habits really change with the seasons."""

    # Question 4: Food changes over time - Better template
    answers["q4"] = f"""Yes, it has changed a lot. When I was a child, I loved {childhood_food}, and I didn't think about nutrition at all. Now I try to eat more balanced meals because I want to stay healthy. I still enjoy {favorite_food} sometimes, but I don't eat it as often as before."""

    return answers

def display_answers(answers):
    """Display the personalized answers"""
    print("\n" + "="*60)
    print("🎓 YOUR PERSONALIZED FOOD ANSWERS")
    print("="*60 + "\n")

    print("Q1: What is your favorite food?")
    print(answers["q1"])
    print()

    print("Q2: What kind of food did you like when you were young?")
    print(answers["q2"])
    print()

    print("Q3: Do you eat different foods at different times of the year?")
    print(answers["q3"])
    print()

    print("Q4: Has your favorite food changed since you were a child?")
    print(answers["q4"])
    print()

    print("="*60)
    print("💡 Key Vocabulary:")
    print("• balanced meals - 均衡的饮食")
    print("• nutrition - 营养")
    print("• eating habits - 饮食习惯")
    print("• relaxed - 放松的")
    print("="*60)

def main():
    # Collect student's food information
    food_info = collect_food_info()

    # Generate personalized answers
    answers = generate_food_answers(food_info)

    # Display results
    display_answers(answers)

    # Save option
    save = input("\nSave to file? (yes/no): ")
    if save.lower() in ["yes", "y"]:
        with open("my_food_answers.txt", "w", encoding="utf-8") as f:
            f.write("MY PERSONALIZED IELTS FOOD ANSWERS\n")
            f.write("="*60 + "\n\n")
            f.write(f"Q1: What is your favorite food?\n{answers['q1']}\n\n")
            f.write(f"Q2: What kind of food did you like when you were young?\n{answers['q2']}\n\n")
            f.write(f"Q3: Do you eat different foods at different times of the year?\n{answers['q3']}\n\n")
            f.write(f"Q4: Has your favorite food changed since you were a child?\n{answers['q4']}\n\n")
        print("✅ Saved to 'my_food_answers.txt'")

if __name__ == "__main__":
    main()