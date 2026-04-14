#!/usr/bin/env python3
"""
IELTS Speaking Part 1 - Individual Answer Generator
Generates personalized answers for each IELTS question with vocabulary
"""

import os
from openai import OpenAI


class IELTSAnswerGenerator:
    """Generate personalized IELTS answers for individual questions"""

    def __init__(self, api_key=None):
        """Initialize the answer generator"""
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found")

        self.client = OpenAI(api_key=self.api_key)
        self.total_tokens = 0
        self.total_cost = 0

    def collect_topic_info(self, topic_name):
        """Collect information for a specific topic"""
        topic_questions = {
            "Study": [
                "What's your age?",
                "What type of school do you attend?",
                "What's your favorite subject?",
                "What's your least favorite subject?",
                "What are you studying (your major)?",
                "What university/school do you go to?",
                "Do you like your subject? Why?"
            ],
            "Food": [
                "What is your favorite food?",
                "What kind of food did you like when you were young?",
                "Can you cook? What can you cook?",
                "How often do you eat out?",
                "Do you prefer eating at home or restaurants?",
                "What's a typical meal for you?",
                "Any food you dislike? Why?"
            ],
            "Pets": [
                "What's your favorite animal? Why?",
                "Do you have any pets? What kind?",
                "Did you have pets when you were a child?",
                "Where do you prefer to keep pets, indoors or outdoors?",
                "What animals are popular in your country?"
            ],
            "Hobbies": [
                "Do you have any hobbies?",
                "Did you have any hobbies when you were a child?",
                "Do you have a hobby you've had since childhood?",
                "Do you have the same hobbies as your family members?"
            ],
            "Home": [
                "Do you live in a house or apartment?",
                "How many rooms are there?",
                "What's your favorite room? Why?",
                "Do you live alone or with others?",
                "What do you like/dislike about your home?",
                "Where is your home located?"
            ],
            "Walking": [
                "Do you walk a lot?",
                "Did you walk often when you were a child?",
                "Do you like walking in parks? Why?",
                "Where would you like to take a long walk?",
                "Where did you go for a walk lately?"
            ],
            "Morning": [
                "Do you like getting up early?",
                "What do you usually do in the morning?",
                "What did you do in the morning when you were little?",
                "Do you do different things on weekends vs weekdays?"
            ]
        }

        questions = topic_questions.get(topic_name, [])
        if not questions:
            print(f"No questions available for: {topic_name}")
            return {}

        print(f"\n{'='*60}")
        print(f"📚 {topic_name.upper()} - Information Collection")
        print('='*60)
        print("Answer these questions (or press Enter to skip):\n")

        collected_info = {"topic": topic_name}

        for i, question in enumerate(questions, 1):
            answer = input(f"{i}. {question} ").strip()
            if answer:
                key = f"q{i}"
                collected_info[key] = answer
                collected_info[f"q{i}_question"] = question

        return collected_info

    def generate_individual_answers(self, topic_info):
        """
        Generate individual IELTS answers for each question

        Args:
            topic_info: Dictionary with collected information

        Returns:
            Dictionary with individual answers and vocabulary
        """
        topic_name = topic_info.get("topic", "General")

        # Build student profile
        profile_items = []
        for key, value in topic_info.items():
            if key.startswith("q") and not key.endswith("_question"):
                q_num = key[1:]
                if f"q{q_num}_question" in topic_info:
                    question = topic_info[f"q{q_num}_question"]
                    profile_items.append(f"- {question}: {value}")

        profile_text = "\n".join(profile_items)

        system_prompt = f"""You are an expert IELTS Speaking Part 1 coach. Generate individual answers for each question.

REQUIREMENTS:
1. Use the student's actual information from their profile
2. Keep each answer conversational and natural (2-4 sentences typically)
3. Use Band 6.0-7.0 vocabulary and grammar
4. Make each answer personalized and authentic
5. Include personal examples from their profile
6. Keep language simple but natural
7. Answers should sound like a real student speaking
8. Use appropriate connecting words (because, but, so, when, etc.)

STUDENT PROFILE:
{profile_text}

OUTPUT FORMAT:
For each question, provide:
Q1: [Question text]
[Answer text]

【Key Vocabulary】
phrase/expression - 中文翻译
phrase/expression - 中文翻译

---

Q2: [Question text]
[Answer text]

【Key Vocabulary】
phrase/expression - 中文翻译

Repeat this format for all questions."""

        user_prompt = f"""Generate individual IELTS Speaking Part 1 answers for {topic_name} using the student's profile information above.

Each answer should:
- Directly address the specific question
- Use the student's real information and experiences
- Sound natural and conversational
- Include appropriate vocabulary for Band 6.0-7.0

Generate all answers now:"""

        # Add retry logic for connection issues
        max_retries = 3
        for attempt in range(max_retries):
            try:
                print("🔄 Generating individual answers...")
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000,
                    timeout=30.0
                )

                content = response.choices[0].message.content.strip()

                # Track usage
                self.total_tokens += response.usage.total_tokens
                cost = (response.usage.total_tokens / 1_000_000) * 0.15
                self.total_cost += cost

                # Parse the response into individual answers
                return self._parse_individual_answers(content, topic_info)

            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⚠️  Attempt {attempt + 1} failed: {str(e)}")
                    print(f"🔄 Retrying... ({attempt + 2}/{max_retries})")
                    import time
                    time.sleep(2)
                else:
                    print(f"❌ Error: {e}")
                    return {"error": str(e)}

    def _parse_individual_answers(self, content, topic_info):
        """Parse AI response into individual answers with vocabulary"""
        import re

        answers = {}

        # Split by question indicators (Q1:, Q2:, etc.)
        question_pattern = r'(Q\d+\.?|Question\s+\d+\.?)'
        parts = re.split(question_pattern, content, flags=re.IGNORECASE)

        current_q = None
        for i, part in enumerate(parts):
            if re.match(question_pattern, part.strip()):
                current_q = part.strip()
            elif current_q and len(part.strip()) > 20:
                # This looks like an answer
                answer_text = part.strip()

                # Look for vocabulary section
                vocab_pattern = r'【Key Vocabulary】|Key Vocabulary:'
                vocab_match = re.search(vocab_pattern, answer_text, re.IGNORECASE)

                vocabulary = []
                clean_answer = answer_text

                if vocab_match:
                    # Split answer and vocabulary
                    split_point = vocab_match.start()
                    clean_answer = answer_text[:split_point].strip()
                    vocab_section = answer_text[split_point:].strip()

                    # Extract vocabulary items
                    vocabulary = self._extract_vocabulary_items(vocab_section)

                answers[current_q] = {
                    "answer": clean_answer,
                    "vocabulary": vocabulary
                }
                current_q = None

        return answers

    def _extract_vocabulary_items(self, vocab_section):
        """Extract vocabulary items from the vocabulary section"""
        import re

        vocabulary = []

        # Remove the header
        vocab_section = re.sub(r'【Key Vocabulary】|Key Vocabulary:', '', vocab_section, flags=re.IGNORECASE)

        # Split by lines and extract items
        lines = vocab_section.split('\n')

        for line in lines:
            line = line.strip()
            if not line or line.startswith('Q'):
                continue

            # Try different patterns
            patterns = [
                r'^[\s\*\-\•]*(.+?)\s*[\-–—]\s*(.+)$',  # "english - chinese"
                r'^[\s\*\-\•]*(.+?)\s+(.+)$',             # "english chinese"
            ]

            for pattern in patterns:
                match = re.match(pattern, line)
                if match:
                    english = match.group(1).strip()
                    chinese = match.group(2).strip()

                    # Clean up formatting
                    english = re.sub(r'^[\d\.\)\s]+', '', english)
                    chinese = re.sub(r'^[\d\.\)\s]+', '', chinese)

                    if len(english) > 1 and len(chinese) > 1:
                        vocabulary.append({
                            "english": english,
                            "chinese": chinese
                        })
                        break

        return vocabulary

    def run_generator(self):
        """Main function to run the answer generator"""

        print("🎯 IELTS Speaking Part 1 - Individual Answer Generator")
        print("Generate personalized answers for each question\n")

        available_topics = ["Study", "Food", "Pets", "Hobbies", "Home", "Walking", "Morning"]

        print("Available topics:")
        for i, topic in enumerate(available_topics, 1):
            print(f"{i}. {topic}")

        print("\nOptions:")
        print("- Enter topic number (1-7)")
        print("- Type 'all' for all topics")
        print("- Type 'quit' to exit")

        all_answers = {}

        while True:
            choice = input("\n👉 Your choice: ").strip().lower()

            if choice == 'quit':
                break

            elif choice == 'all':
                for topic in available_topics:
                    print(f"\n🔄 Processing {topic}...")
                    topic_info = self.collect_topic_info(topic)
                    if len(topic_info) > 1:
                        answers = self.generate_individual_answers(topic_info)
                        all_answers[topic] = {
                            "info": topic_info,
                            "answers": answers
                        }

                self.display_all_answers(all_answers)
                break

            elif choice.isdigit() and 1 <= int(choice) <= len(available_topics):
                topic = available_topics[int(choice) - 1]
                topic_info = self.collect_topic_info(topic)

                if len(topic_info) > 1:
                    answers = self.generate_individual_answers(topic_info)
                    all_answers[topic] = {
                        "info": topic_info,
                        "answers": answers
                    }

                    self.display_topic_answers(topic, all_answers[topic])

                    continue_choice = input("\nContinue with another topic? (yes/no): ").lower()
                    if continue_choice != 'yes':
                        self.display_all_answers(all_answers)
                        break
                else:
                    print("❌ No information collected.")

            else:
                print("❌ Invalid choice.")

        # Save option
        if all_answers:
            save_choice = input("\n💾 Save answers to file? (yes/no): ").lower()
            if save_choice == 'yes':
                self.save_answers(all_answers)

        # Show statistics
        if self.total_tokens > 0:
            print(f"\n📊 AI Usage: {self.total_tokens:,} tokens")
            print(f"💰 Cost: ${self.total_cost:.4f} (≈ ¥{self.total_cost * 7.2:.2f} CNY)")

    def display_topic_answers(self, topic, topic_data):
        """Display answers for one topic"""
        print(f"\n{'='*70}")
        print(f"📚 {topic.upper()} - Your Personalized IELTS Answers")
        print('='*70)

        for q_key, answer_data in topic_data["answers"].items():
            if q_key == "error":
                print(f"❌ Error: {answer_data}")
                continue

            print(f"\n{q_key}")
            print(answer_data["answer"])

            if answer_data.get("vocabulary"):
                print("\n【Key Vocabulary】")
                for vocab_item in answer_data["vocabulary"]:
                    print(f"{vocab_item['english']} - {vocab_item['chinese']}")

    def display_all_answers(self, all_answers):
        """Display all generated answers"""
        if not all_answers:
            return

        print(f"\n{'='*70}")
        print("📚 ALL YOUR PERSONALIZED IELTS ANSWERS")
        print('='*70)

        for topic, topic_data in all_answers.items():
            print(f"\n{'='*70}")
            print(f"📌 {topic.upper()}")
            print('='*70)

            for q_key, answer_data in topic_data["answers"].items():
                if q_key == "error":
                    print(f"❌ Error: {answer_data}")
                    continue

                print(f"\n{q_key}")
                print(answer_data["answer"])

                if answer_data.get("vocabulary"):
                    print("\n【Key Vocabulary】")
                    for vocab_item in answer_data["vocabulary"]:
                        print(f"{vocab_item['english']} - {vocab_item['chinese']}")

    def save_answers(self, all_answers):
        """Save all answers to a file"""
        filename = "my_ielts_answers.txt"

        with open(filename, 'w', encoding='utf-8') as f:
            f.write("🎯 MY PERSONALIZED IELTS SPEAKING PART 1 ANSWERS\n")
            f.write("="*70 + "\n\n")

            for topic, topic_data in all_answers.items():
                f.write(f"\n{'='*70}\n")
                f.write(f"📌 {topic.upper()}\n")
                f.write('='*70 + "\n\n")

                for q_key, answer_data in topic_data["answers"].items():
                    if q_key == "error":
                        f.write(f"❌ Error: {answer_data}\n\n")
                        continue

                    f.write(f"{q_key}\n")
                    f.write(answer_data["answer"])
                    f.write("\n")

                    if answer_data.get("vocabulary"):
                        f.write("\n【Key Vocabulary】\n")
                        for vocab_item in answer_data["vocabulary"]:
                            f.write(f"{vocab_item['english']} - {vocab_item['chinese']}\n")
                    f.write("\n")

        print(f"✅ Answers saved to {filename}")


def main():
    """Main function"""
    try:
        generator = IELTSAnswerGenerator()
        generator.run_generator()

    except ValueError as e:
        print(f"❌ Error: {e}")
        print("Please set OPENAI_API_KEY environment variable")


if __name__ == "__main__":
    main()