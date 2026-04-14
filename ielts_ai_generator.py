#!/usr/bin/env python3
"""
IELTS Speaking Part 1 - AI-Powered Personalized Answer Generator
Uses OpenAI API to generate natural, personalized answers
"""

import os
from openai import OpenAI


class IELTSAIGenerator:
    """Generate personalized IELTS Speaking Part 1 answers using AI"""

    def __init__(self, api_key=None):
        """
        Initialize the IELTS AI generator

        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        """
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY environment variable or provide api_key parameter.")

        self.client = OpenAI(api_key=self.api_key)
        self.total_tokens = 0
        self.total_cost = 0

    def collect_student_info(self):
        """Collect personal information from the student - with skip option"""
        print("🎯 IELTS Speaking Part 1 - AI-Powered Answer Generator")
        print("Please answer these questions to generate YOUR personalized answers")
        print("(Press Enter to skip any question - we'll generate answers in original document style)\n")

        student_info = {}

        def get_input(prompt, field_name):
            """Get input with skip option"""
            user_input = input(prompt)
            if user_input.strip() or user_input.lower() in ['skip', '']:
                return user_input if user_input.strip() else "SKIP"
            return user_input

        print("📚 **STUDY BACKGROUND**")
        student_info["major"] = get_input("What are you studying? ", "major")
        student_info["why_major"] = get_input("Why did you choose this subject? ", "why_major")
        student_info["like_study"] = get_input("Do you like your subject? (yes/no/somewhat) ", "like_study")

        print("\n🍝 **FOOD PREFERENCES**")
        student_info["favorite_food"] = get_input("What's your absolute favorite food? ", "favorite_food")
        student_info["childhood_food"] = get_input("What did you love eating as a child? ", "childhood_food")
        student_info["food_reason"] = get_input("Why do you like your favorite food? (be specific) ", "food_reason")

        print("\n🎨 **HOBBIES & FREE TIME**")
        student_info["hobbies"] = get_input("What are your main hobbies? (separate with commas) ", "hobbies")
        student_info["childhood_hobbies"] = get_input("What did you enjoy doing as a child? ", "childhood_hobbies")
        student_info["weekend_activities"] = get_input("What do you usually do on weekends? ", "weekend_activities")

        print("\n🏠 **LIVING SITUATION**")
        student_info["housing"] = get_input("Do you live in a house or apartment? ", "housing")
        student_info["favorite_room"] = get_input("What's your favorite room? Why? ", "favorite_room")
        student_info["roommates"] = get_input("Who do you live with? ", "roommates")

        print("\n🌅 **MORNING ROUTINE**")
        student_info["wake_up"] = get_input("Do you usually wake up early or late? ", "wake_up")
        student_info["morning_routine"] = get_input("What's your typical morning routine? ", "morning_routine")
        student_info["weekend_morning"] = get_input("How are weekend mornings different? ", "weekend_morning")

        return student_info

    def generate_topic_answers(self, student_info, topic_name, questions):
        """
        Generate answers for a specific topic using AI

        Args:
            student_info: Dictionary with student's personal information
            topic_name: Name of the topic (e.g., "Food", "Hobbies")
            questions: List of question strings

        Returns:
            Dictionary with question numbers as keys and generated answers as values
        """

        # Check if student has provided personal info or skipped
        has_personal_info = self._has_personal_info_for_topic(student_info, topic_name)

        if has_personal_info:
            # Personalized answers using student's info
            system_prompt = f"""You are an expert IELTS Speaking Part 1 coach. Generate natural, personalized answers for Band 6.0-6.5 level.

REQUIREMENTS:
1. Use the student's actual information provided
2. Keep answers conversational and natural - let the length fit the content naturally
3. Use Band 6.0-6.5 vocabulary and grammar
4. Make each answer unique and personalized
5. Include personal examples and details
6. Keep language simple but natural
7. Answers should sound authentic, not memorized
8. Use appropriate connecting words (because, but, so, when, etc.)
9. Some answers may be shorter, some longer - let the content determine the length

STUDENT PROFILE:
- Name: {student_info.get('name', 'Student')}
- Major: {student_info.get('major', 'Not specified')}
- Favorite food: {student_info.get('favorite_food', 'Not specified')}
- Childhood food: {student_info.get('childhood_food', 'Not specified')}
- Hobbies: {student_info.get('hobbies', 'Not specified')}
- Childhood hobbies: {student_info.get('childhood_hobbies', 'Not specified')}
- Housing: {student_info.get('housing', 'Not specified')}
- Morning routine: {student_info.get('morning_routine', 'Not specified')}

Generate ONLY the answers, no explanations or introductions."""

            user_prompt = f"""Generate personalized IELTS Speaking Part 1 answers for these {topic_name} questions:

{self._format_questions(questions)}

Use the student's profile information above. Generate natural answers that incorporate their real experiences and preferences."""

        else:
            # Generic answers in original document style
            system_prompt = f"""You are an expert IELTS Speaking Part 1 coach. Generate natural, generic answers for Band 6.0-6.5 level.

REQUIREMENTS:
1. Create answers that mimic the style of popular IELTS sample answer documents
2. Use common, relatable examples that most students can identify with
3. Keep answers conversational and natural - let the length fit the content naturally
4. Use Band 6.0-6.5 vocabulary and grammar
5. Include typical examples and details (like hot pot, basketball, reading, etc.)
6. Keep language simple but natural
7. Answers should sound authentic, not memorized
8. Use appropriate connecting words (because, but, so, when, etc.)
9. Some answers may be shorter, some longer - let the content determine the length

STYLE REFERENCE:
Think of typical IELTS sample answer documents where answers use common examples like:
- Food: hot pot, noodles, fast food, home cooking
- Hobbies: reading, basketball, watching movies, walking
- Study: computer science, business, engineering
- Housing: apartment, house, dormitory
- Morning: wake up early, check phone, breakfast, commute

Generate ONLY the answers, no explanations or introductions."""

            user_prompt = f"""Generate natural IELTS Speaking Part 1 answers for these {topic_name} questions:

{self._format_questions(questions)}

Create answers in the style of classic IELTS sample answer documents - using common, relatable examples that work for most students."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Cost-effective model
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,  # Slight variation for naturalness
                max_tokens=1500,
            )

            generated_text = response.choices[0].message.content.strip()

            # Track usage
            self.total_tokens += response.usage.total_tokens
            cost = (response.usage.total_tokens / 1_000_000) * 0.15  # gpt-4o-mini pricing
            self.total_cost += cost

            # Parse the generated text into individual answers
            return self._parse_answers(generated_text, len(questions))

        except Exception as e:
            print(f"Error generating answers: {e}")
            return {}

    def _has_personal_info_for_topic(self, student_info, topic_name):
        """Check if student provided personal info for this topic"""
        topic_keywords = {
            "Food": ["favorite_food", "childhood_food", "food_reason"],
            "Hobbies": ["hobbies", "childhood_hobbies", "weekend_activities"],
            "Morning Time": ["wake_up", "morning_routine", "weekend_morning"],
            "Study": ["major", "why_major", "like_study"],
            "Home": ["housing", "favorite_room", "roommates"]
        }

        keywords = topic_keywords.get(topic_name, [])
        for keyword in keywords:
            value = student_info.get(keyword, "").strip()
            if value and value != "SKIP":
                return True
        return False

    def _format_questions(self, questions):
        """Format questions for the prompt"""
        return "\n".join([f"Q{i+1}. {q}" for i, q in enumerate(questions)])

    def _parse_answers(self, generated_text, num_questions):
        """
        Parse the generated text into individual answers

        Args:
            generated_text: Raw text from AI
            num_questions: Expected number of answers

        Returns:
            Dictionary with question numbers as keys
        """
        answers = {}

        # Try to split by common patterns
        # Look for patterns like "Q1." or "1." or "Question 1"
        import re

        # Split by question indicators
        split_pattern = r'(?:Q\d+\.|Question \d+\.|^\d+\.)'
        parts = re.split(split_pattern, generated_text, flags=re.MULTILINE)

        # Filter out empty parts and clean up
        clean_parts = []
        for part in parts:
            cleaned = part.strip()
            if cleaned and len(cleaned) > 20:  # Minimum length for a real answer
                clean_parts.append(cleaned)

        # If splitting didn't work well, try newlines
        if len(clean_parts) < num_questions:
            lines = generated_text.split('\n\n')
            clean_parts = [line.strip() for line in lines if line.strip() and len(line.strip()) > 20]

        # Assign to question numbers
        for i, answer in enumerate(clean_parts[:num_questions]):
            answers[f"q{i+1}"] = answer

        # If we still don't have enough, create simple split
        if len(answers) < num_questions:
            fallback_answers = generated_text.split('\n\n')
            for i in range(num_questions):
                if i < len(fallback_answers):
                    answers[f"q{i+1}"] = fallback_answers[i].strip()

        return answers

    def generate_all_topics(self, student_info):
        """Generate answers for all IELTS topics"""

        all_topics = {
            "Food": [
                "What is your favorite food?",
                "What kind of food did you like when you were young?",
                "Do you eat different foods at different times of the year?",
                "Has your favorite food changed since you were a child?"
            ],
            "Hobbies": [
                "Do you have any hobbies?",
                "Did you have any hobbies when you were a child?",
                "Do you have a hobby that you've had since childhood?",
                "Do you have the same hobbies as your family members?"
            ],
            "Morning Time": [
                "Do you like getting up early in the morning?",
                "What do you usually do in the morning?",
                "Are there any differences between what you do in the morning now and what you did in the past?"
            ],
            "Study": [
                "Do you like your subject?",
                "Why did you choose to study that subject?",
                "Do you prefer to study in the mornings or in the afternoons?"
            ],
            "Home": [
                "Do you prefer living in a house or an apartment?",
                "Please describe your favorite room in your home.",
                "Who do you live with?"
            ]
        }

        all_answers = {}

        print("🤖 **Generating AI-Powered Personalized Answers...**\n")

        for topic_name, questions in all_topics.items():
            has_personal_info = self._has_personal_info_for_topic(student_info, topic_name)
            style = "Personalized" if has_personal_info else "Original Document Style"
            print(f"Generating {topic_name} answers ({style})...")
            answers = self.generate_topic_answers(student_info, topic_name, questions)
            all_answers[topic_name] = answers
            print(f"✅ {topic_name} answers generated!\n")

        return all_answers

    def display_answers(self, all_answers, student_info):
        """Display the generated answers"""
        print("\n" + "="*70)
        print(f"🎓 AI-GENERATED IELTS ANSWERS FOR {student_info.get('name', 'STUDENT').upper()}")
        print("="*70)

        for topic, questions in all_answers.items():
            print(f"\n{'='*70}")
            print(f"📌 {topic.upper()}")
            print('='*70)

            for q_num, answer in questions.items():
                print(f"\n{q_num.upper()}: {answer}")
                print()

        print("="*70)
        print("💡 Tips for using these answers:")
        print("1. Practice saying each answer aloud several times")
        print("2. Feel free to adjust any part that doesn't sound natural to YOU")
        print("3. These are personalized based on YOUR information")
        print("4. Record yourself and check your pronunciation")
        print("5. These answers are Band 6.0-6.5 level - solid foundation!")
        print("="*70)

        # Show usage statistics
        if self.total_tokens > 0:
            print(f"\n📊 AI Usage: {self.total_tokens:,} tokens total")
            print(f"💰 Estimated cost: ${self.total_cost:.4f} (≈ ¥{self.total_cost * 7.2:.2f} CNY)")

    def save_to_file(self, all_answers, student_info, filename="my_ielts_answers.txt"):
        """Save answers to a text file"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"AI-GENERATED IELTS SPEAKING PART 1 ANSWERS\n")
            f.write(f"Student: {student_info.get('name', 'Student')}\n")
            f.write("="*70 + "\n\n")

            for topic, questions in all_answers.items():
                f.write(f"\n{topic.upper()}\n")
                f.write("="*70 + "\n")
                for q_num, answer in questions.items():
                    f.write(f"\n{q_num.upper()}: {answer}\n")

        print(f"✅ Answers saved to {filename}")


def main():
    """Main function to run the IELTS AI generator"""

    try:
        # Initialize the AI generator
        generator = IELTSAIGenerator()

        # Collect student information (with skip option)
        student_info = generator.collect_student_info()
        student_info["name"] = "Student"  # Default name

        # Generate all topic answers
        all_answers = generator.generate_all_topics(student_info)

        # Display the results
        generator.display_answers(all_answers, student_info)

        # Option to save
        save_option = input("\nWould you like to save these answers to a file? (yes/no): ")
        if save_option.lower() in ["yes", "y"]:
            filename = f"ielts_answers_{student_info['name']}.txt"
            generator.save_to_file(all_answers, student_info, filename)

    except ValueError as e:
        print(f"❌ Error: {e}")
        print("Please make sure your OpenAI API key is set in the OPENAI_API_KEY environment variable.")


if __name__ == "__main__":
    main()