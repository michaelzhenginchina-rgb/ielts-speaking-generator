#!/usr/bin/env python3
"""
IELTS Speaking Part 1 - Personalized Answer Generator
Mimics the 26年第一季度口语P1 format with student's personal information
"""

import os
from openai import OpenAI


class IELSPersonalizedAnswers:
    """Generate personalized IELTS answers matching sample document format"""

    def __init__(self, api_key=None):
        """Initialize the answer generator"""
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found")

        self.client = OpenAI(api_key=self.api_key)
        self.total_tokens = 0
        self.total_cost = 0

    def collect_student_info(self, topic_name):
        """Collect personal information for a specific topic"""
        topic_questions = {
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
                "Do you prefer keeping pets indoors or outdoors?",
                "What animals are popular in your country?"
            ],
            "Hobbies": [
                "Do you have any hobbies?",
                "Did you have any hobbies when you were a child?",
                "Do you have a hobby that you've had since childhood?",
                "Do you have the same hobbies as your family members?"
            ],
            "Study": [
                "Do you like your subject?",
                "Why did you choose to study that subject?",
                "What's your favorite subject?",
                "What's your least favorite subject?",
                "Do you prefer to study in the mornings or afternoons?"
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
                "Why do people like walking in parks?",
                "Where would you like to take a long walk?",
                "Where did you go for a walk lately?"
            ],
            "Morning": [
                "Do you like getting up early in the morning?",
                "What do you usually do in the morning?",
                "What did you do in the morning when you were little?",
                "Do you spend your mornings differently on weekends vs weekdays?"
            ]
        }

        questions = topic_questions.get(topic_name, [])
        if not questions:
            print(f"No questions available for: {topic_name}")
            return {}

        print(f"\n{'='*60}")
        print(f"📚 {topic_name.upper()} - Answer Collection")
        print('='*60)
        print("Answer these questions (or press Enter to skip):")
        print("If you skip, we'll generate NEW sample answers (different from your original document)\n")

        student_info = {"topic": topic_name}

        for i, question in enumerate(questions, 1):
            answer = input(f"{i}. {question} ").strip()
            if answer:
                student_info[f"q{i}"] = answer
            else:
                student_info[f"q{i}"] = None  # Mark as skipped

        return student_info

    def generate_personalized_answers(self, student_info):
        """
        Generate personalized IELTS answers following sample document format

        Args:
            student_info: Dictionary with student's answers

        Returns:
            Dictionary with formatted answers and vocabulary
        """
        topic_name = student_info.get("topic", "General")

        # Build student profile for AI
        profile_items = []
        for key, value in student_info.items():
            if key.startswith("q") and isinstance(value, str):
                # Find the corresponding question number
                q_num = key[1:]
                profile_items.append(f"q{q_num}: {value}")

        profile_text = "\n".join(profile_items) if profile_items else "No specific information provided"

        system_prompt = f"""You are an expert IELTS Speaking Part 1 coach. Generate personalized answers that follow the exact format and difficulty level of sample IELTS answer documents.

REQUIREMENTS:
1. Use the student's actual information from their profile (if provided)
2. Keep each answer natural length - let content determine the length
3. Use Band 6.0-6.5 vocabulary and grammar (same level as IELTS sample documents)
4. Include natural connecting words (because, but, so, when, however, also, etc.)
5. Make answers sound like real IELTS sample answers - conversational but structured
6. Include specific details and examples from student's profile (if available)
7. Use a variety of sentence structures (simple + compound sentences)
8. Sound natural but not too basic or too advanced
9. Each answer should feel complete and well-developed
10. If no student info provided, create NEW sample answers (don't copy existing sample documents)

IMPORTANT: Match the exact style and difficulty of IELTS sample answer documents like "26年第一季度口语P1真题合集". Answers should be:
- Natural length based on content (some shorter, some longer)
- Include 2-3 connecting words per answer
- Use specific vocabulary (not too basic)
- Sound natural and conversational
- Include personal examples naturally when available
- If student info missing: generate NEW sample answers with DIFFERENT examples (e.g., use pizza instead of hot pot, swimming instead of basketball, etc.) - don't copy the original sample document word-for-word

STUDENT PROFILE:
{profile_text}

OUTPUT FORMAT:
Follow this exact structure for each question:

1. [Question text]

[Personalized 3-5 sentence answer using student's information]

【Key Vocabulary】
english phrase - 中文翻译
english phrase - 中文翻译
english phrase - 中文翻译

2. [Question text]

[Personalized 3-5 sentence answer]

【Key Vocabulary】
english phrase - 中文翻译
english phrase - 中文翻译

IMPORTANT: Generate individual answers for each question, not one big paragraph."""

        user_prompt = f"""Generate personalized IELTS Speaking Part 1 answers for {topic_name} following the sample document format.

Each answer should:
- Directly answer the specific question
- Use the student's real information and experiences (when available)
- If student didn't provide specific info: create NEW sample answers (use different examples than original sample documents - e.g., pizza instead of hot pot, swimming instead of basketball)
- Sound natural and conversational like IELTS sample answers
- Natural length based on content (not rigid sentence count)
- Include appropriate Band 6.0-6.5 vocabulary

Follow the exact format: Question → Answer → 【Key Vocabulary】"""

        # Add retry logic for connection issues
        max_retries = 3
        for attempt in range(max_retries):
            try:
                print("🔄 Generating personalized answers...")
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

                # Parse and format the response
                return self._parse_and_format_answers(content, student_info)

            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⚠️  Attempt {attempt + 1} failed: {str(e)}")
                    print(f"🔄 Retrying... ({attempt + 2}/{max_retries})")
                    import time
                    time.sleep(2)
                else:
                    print(f"❌ Error generating answers: {e}")
                    return {"error": str(e)}

    def _parse_and_format_answers(self, content, student_info):
        """Parse AI response and format exactly like sample document"""
        import re

        formatted_answers = {}

        # Split by question numbers (1., 2., 3., etc.)
        question_pattern = r'^(\d+)\.\s*'
        parts = re.split(question_pattern, content, flags=re.MULTILINE)

        current_q = None
        for i in range(1, len(parts), 2):
            if i + 1 < len(parts):
                q_num = parts[i]
                answer_content = parts[i + 1].strip()

                if q_num and answer_content:
                    # Split answer and vocabulary
                    vocab_pattern = r'【Key Vocabulary】|Key Vocabulary:'
                    vocab_match = re.search(vocab_pattern, answer_content, re.IGNORECASE)

                    answer_text = answer_content
                    vocabulary = []

                    if vocab_match:
                        split_point = vocab_match.start()
                        answer_text = answer_content[:split_point].strip()
                        vocab_section = answer_content[split_point:].strip()

                        # Extract vocabulary items
                        vocabulary = self._extract_vocabulary(vocab_section)

                    formatted_answers[f"q{q_num}"] = {
                        "question": self._get_question_text(student_info, q_num),
                        "answer": answer_text,
                        "vocabulary": vocabulary
                    }

        return formatted_answers

    def _get_question_text(self, student_info, q_num):
        """Get the question text from student info"""
        q_key = f"q{q_num}"
        if q_key in student_info and student_info[q_key]:
            return f"{q_num}. {self._infer_question(student_info, q_num)}"

        # Try to infer question from context
        return self._infer_question(student_info, q_num)

    def _infer_question(self, student_info, q_num):
        """Infer the question from student's answer"""
        topic = student_info.get("topic", "")

        question_templates = {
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
                "Do you prefer keeping pets indoors or outdoors?",
                "What animals are popular in your country?"
            ],
            "Hobbies": [
                "Do you have any hobbies?",
                "Did you have any hobbies when you were a child?",
                "Do you have a hobby that you've had since childhood?",
                "Do you have the same hobbies as your family members?"
            ],
            "Study": [
                "Do you like your subject?",
                "Why did you choose to study that subject?",
                "What's your favorite subject?",
                "What's your least favorite subject?",
                "Do you prefer to study in the mornings or afternoons?"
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
                "Why do people like walking in parks?",
                "Where would you like to take a long walk?",
                "Where did you go for a walk lately?"
            ],
            "Morning": [
                "Do you like getting up early in the morning?",
                "What do you usually do in the morning?",
                "What did you do in the morning when you were little?",
                "Do you spend your mornings differently on weekends vs weekdays?"
            ]
        }

        questions = question_templates.get(topic, [])
        q_index = int(q_num) - 1
        if 0 <= q_index < len(questions):
            return questions[q_index]
        return f"Question {q_num}"

    def _extract_vocabulary(self, vocab_section):
        """Extract vocabulary items with Chinese translations"""
        import re

        vocabulary = []

        # Remove the header
        vocab_section = re.sub(r'【Key Vocabulary】|Key Vocabulary:', '', vocab_section, flags=re.IGNORECASE)

        # Split by lines
        lines = vocab_section.split('\n')

        for line in lines:
            line = line.strip()
            if not line or line.startswith('Q') or line.startswith('Question'):
                continue

            # Try different patterns for "english - chinese"
            patterns = [
                r'^[\s\*\-\•]*(.+?)\s*[\-–—]\s*(.+)$',  # "english - chinese"
                r'^[\s\*\-\•]*(.+?)\s+(.+)$',             # "english chinese"
            ]

            for pattern in patterns:
                match = re.match(pattern, line)
                if match:
                    english = match.group(1).strip()
                    chinese = match.group(2).strip()

                    # Clean up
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

        print("🎯 IELTS Speaking Part 1 - Personalized Answer Generator")
        print("Generate answers following 26年第一季度口语P1 format")
        print("✅ Provide your info → personalized answers")
        print("⏭️  Skip questions → NEW sample answers (different from your original document)\n")

        available_topics = ["Food", "Pets", "Hobbies", "Study", "Home", "Walking", "Morning"]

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
                    student_info = self.collect_student_info(topic)

                    if any(student_info.get(f"q{i}") for i in range(1, 8)):
                        answers = self.generate_personalized_answers(student_info)
                        if "error" not in answers:
                            all_answers[topic] = {
                                "info": student_info,
                                "answers": answers
                            }

                self.display_all_answers(all_answers)
                break

            elif choice.isdigit() and 1 <= int(choice) <= len(available_topics):
                topic = available_topics[int(choice) - 1]
                student_info = self.collect_student_info(topic)

                if any(student_info.get(f"q{i}") for i in range(1, 8)):
                    answers = self.generate_personalized_answers(student_info)
                    if "error" not in answers:
                        all_answers[topic] = {
                            "info": student_info,
                            "answers": answers
                        }

                        self.display_topic_answers(topic, all_answers[topic])

                        continue_choice = input("\nContinue with another topic? (yes/no): ").lower()
                        if continue_choice != 'yes':
                            self.display_all_answers(all_answers)
                            break
                else:
                    print("❌ No information provided.")

            else:
                print("❌ Invalid choice.")

        # Save option
        if all_answers and "error" not in all_answers:
            save_choice = input("\n💾 Save answers to file? (yes/no): ").lower()
            if save_choice == 'yes':
                self.save_answers(all_answers)

        # Show statistics
        if self.total_tokens > 0:
            print(f"\n📊 AI Usage: {self.total_tokens:,} tokens")
            print(f"💰 Cost: ${self.total_cost:.4f} (≈ ¥{self.total_cost * 7.2:.2f} CNY)")

    def display_topic_answers(self, topic, topic_data):
        """Display answers for one topic in exact sample format"""
        print(f"\n{'='*60}")
        print(f"📚 {topic.upper()} - Your Personalized Answers")
        print('='*60)

        for q_key, answer_data in topic_data["answers"].items():
            if isinstance(answer_data, dict) and "answer" in answer_data:
                print(f"\n{answer_data['question']}")
                print()
                print(answer_data['answer'])
                print()

                if answer_data.get('vocabulary'):
                    print("【Key Vocabulary】")
                    for vocab_item in answer_data['vocabulary']:
                        print(f"{vocab_item['english']} {vocab_item['chinese']}")

    def display_all_answers(self, all_answers):
        """Display all answers in exact sample document format"""
        if not all_answers:
            return

        print(f"\n{'='*60}")
        print("📚 ALL YOUR PERSONALIZED IELTS ANSWERS")
        print("Following 26年第一季度口语P1 format")
        print('='*60)

        for topic, topic_data in all_answers.items():
            print(f"\n\n{'='*60}")
            print(f"📌 {topic.upper()}")
            print('='*60)

            for q_key, answer_data in topic_data["answers"].items():
                if isinstance(answer_data, dict) and "answer" in answer_data:
                    print(f"\n{answer_data['question']}")
                    print()
                    print(answer_data['answer'])
                    print()

                    if answer_data.get('vocabulary'):
                        print("【Key Vocabulary】")
                        for vocab_item in answer_data['vocabulary']:
                            print(f"{vocab_item['english']} {vocab_item['chinese']}")

    def save_answers(self, all_answers):
        """Save answers in exact sample document format"""
        filename = "my_personalized_ielts_answers.txt"

        with open(filename, 'w', encoding='utf-8') as f:
            f.write("🎯 MY PERSONALIZED IELTS SPEAKING PART 1 ANSWERS\n")
            f.write("Following 26年第一季度口语P1 format\n")
            f.write("="*60 + "\n\n")

            for topic, topic_data in all_answers.items():
                f.write(f"\n\n{'='*60}\n")
                f.write(f"📌 {topic.upper()}\n")
                f.write('='*60 + "\n\n")

                for q_key, answer_data in topic_data["answers"].items():
                    if isinstance(answer_data, dict) and "answer" in answer_data:
                        f.write(f"{answer_data['question']}\n")
                        f.write(f"\n{answer_data['answer']}\n")

                        if answer_data.get('vocabulary'):
                            f.write("\n【Key Vocabulary】\n")
                            for vocab_item in answer_data['vocabulary']:
                                f.write(f"{vocab_item['english']} {vocab_item['chinese']}\n")
                        f.write("\n")

        print(f"✅ Answers saved to {filename}")


def main():
    """Main function"""
    try:
        generator = IELSPersonalizedAnswers()
        generator.run_generator()

    except ValueError as e:
        print(f"❌ Error: {e}")
        print("Please set OPENAI_API_KEY environment variable")


if __name__ == "__main__":
    main()