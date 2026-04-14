#!/usr/bin/env python3
"""
IELTS Speaking - Personalized Vocabulary Builder (语料积累)
Collects student information and generates personalized paragraphs for vocabulary building
"""

import os
from openai import OpenAI


class IELTSVocabularyBuilder:
    """Build personalized vocabulary materials using AI"""

    def __init__(self, api_key=None):
        """Initialize the vocabulary builder"""
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key not found")

        self.client = OpenAI(api_key=self.api_key)
        self.total_tokens = 0
        self.total_cost = 0

    def collect_topic_info(self, topic_name):
        """
        Collect information for a specific topic

        Args:
            topic_name: Name of the topic (e.g., "Study", "Food")

        Returns:
            Dictionary with collected information
        """

        topic_questions = {
            "Study": [
                "What's your age?",
                "What type of school do you attend? (high school, university, college)",
                "What's your favorite subject?",
                "What's your least favorite subject?",
                "What are you studying? (your major)",
                "What university/school do you go to?",
                "Do you like your school? Why?"
            ],
            "Food": [
                "What's your favorite food?",
                "What's your least favorite food?",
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
                "Do you prefer indoor or outdoor pets?",
                "What's the most popular pet in your country?",
                "Do you want to have a pet in the future?"
            ],
            "Hobbies": [
                "What are your main hobbies?",
                "How much time do you spend on hobbies each week?",
                "Do you prefer indoor or outdoor activities?",
                "Did you have different hobbies as a child?",
                "Do you share hobbies with friends/family?",
                "What hobby would you like to try in the future?"
            ],
            "Home": [
                "Do you live in a house or apartment?",
                "How many rooms are there?",
                "What's your favorite room? Why?",
                "Do you live alone or with others?",
                "What do you like/dislike about your home?",
                "Where is your home located?"
            ],
            "Technology": [
                "How do you use technology in your studies?",
                "Do you prefer laptops or tablets? Why?",
                "How many hours do you spend online daily?",
                "What apps do you use most?",
                "Do you think technology helps or hurts your studies?",
                "What's your favorite piece of technology?"
            ]
        }

        questions = topic_questions.get(topic_name, [])

        if not questions:
            print(f"No questions available for topic: {topic_name}")
            return {}

        print(f"\n{'='*60}")
        print(f"📚 {topic_name.upper()} - Information Collection")
        print('='*60)
        print("Please answer these questions (or press Enter to skip):\n")

        collected_info = {"topic": topic_name}

        for i, question in enumerate(questions, 1):
            answer = input(f"{i}. {question} ").strip()
            if answer:
                # Extract key topic from question for storage
                key_words = question.lower().replace("?", "").replace("your ", "").replace("do you ", "")
                key_word = key_words.split()[0] if key_words.split() else f"q{i}"
                collected_info[key_word] = answer

        return collected_info

    def generate_vocabulary_paragraph(self, topic_info):
        """
        Generate a personalized vocabulary paragraph with keywords

        Args:
            topic_info: Dictionary with collected topic information

        Returns:
            Dictionary with paragraph and keywords
        """

        topic_name = topic_info.get("topic", "General")

        # Create detailed profile for AI
        profile_text = "\n".join([f"- {key}: {value}" for key, value in topic_info.items() if key != "topic"])

        system_prompt = f"""You are an expert IELTS vocabulary builder. Create natural, personalized paragraphs that help students accumulate useful vocabulary and expressions (语料积累).

REQUIREMENTS:
1. Generate a natural paragraph (150-250 words) using the student's real information
2. Use Band 6.0-7.0 vocabulary and natural expressions
3. Make it sound like a student talking about their real experience
4. Include useful collocations, phrases, and idioms naturally
5. Keep the flow natural - don't force vocabulary
6. Write in a conversational, authentic style
7. Focus on expressions that students can actually use in IELTS speaking
8. Make it personalized and memorable

STUDENT PROFILE:
{profile_text}

OUTPUT FORMAT:
First, generate the vocabulary paragraph.
Then, extract 8-12 key vocabulary words and phrases from the paragraph.
Format as shown:

【Key Vocabulary】
english phrase/expression - 中文翻译
english phrase/expression - 中文翻译

Include vocabulary that:
- Appears in the paragraph naturally
- Is useful for IELTS speaking
- Represents Band 6.0-7.0 level
- Includes collocations, phrases, and useful expressions"""

        user_prompt = f"""Create a personalized vocabulary paragraph about {topic_name} using the student's information above.

The paragraph should:
- Flow naturally and sound authentic
- Use the student's real details and experiences
- Include useful IELTS vocabulary and expressions naturally
- Be suitable for vocabulary building and learning
- Sound like a student speaking naturally

After the paragraph, extract the key vocabulary and phrases with Chinese translations.

Generate both the paragraph and vocabulary list now:"""

        # Add retry logic for connection issues
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.8,  # More creative for natural paragraphs
                    max_tokens=1200,
                    timeout=30.0  # Add timeout to prevent hanging
                )

                content = response.choices[0].message.content.strip()

                # Track usage
                self.total_tokens += response.usage.total_tokens
                cost = (response.usage.total_tokens / 1_000_000) * 0.15
                self.total_cost += cost

                # Parse the response to separate paragraph and vocabulary
                return self._parse_content_with_vocabulary(content)

            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⚠️  Attempt {attempt + 1} failed: {str(e)}")
                    print(f"🔄 Retrying... ({attempt + 2}/{max_retries})")
                    import time
                    time.sleep(2)  # Wait 2 seconds before retrying
                else:
                    # Final attempt failed, handle the error
                    error_msg = str(e)
                    print(f"❌ Error generating paragraph: {error_msg}")

                    # Provide helpful error messages
                    if "Connection" in error_msg or "timeout" in error_msg.lower():
                        print("💡 This appears to be a connection issue.")
                        print("   Please check your internet connection and try again.")
                    elif "API" in error_msg:
                        print("💡 There might be an issue with your API key.")
                        print("   Please verify your OpenAI API key is correct.")
                    else:
                        print(f"💡 Unexpected error: {error_msg}")

                    return {
                        "paragraph": f"Error generating vocabulary paragraph: {error_msg}",
                        "vocabulary": []
                    }

            # Provide helpful error messages
            if "Connection" in error_msg or "timeout" in error_msg.lower():
                print("💡 This appears to be a connection issue.")
                print("   Please check your internet connection and try again.")
            elif "API" in error_msg:
                print("💡 There might be an issue with your API key.")
                print("   Please verify your OpenAI API key is correct.")
            else:
                print(f"💡 Unexpected error: {error_msg}")

            return {
                "paragraph": f"Error generating vocabulary paragraph: {error_msg}",
                "vocabulary": []
            }

    def _parse_content_with_vocabulary(self, content):
        """
        Parse AI response to extract paragraph and vocabulary list

        Args:
            content: Raw response from AI

        Returns:
            Dictionary with paragraph and vocabulary list
        """
        # Look for vocabulary section
        import re

        # Try to find the vocabulary section
        vocab_pattern = r'【Key Vocabulary】|Key Vocabulary:|Vocabulary:'
        vocab_match = re.search(vocab_pattern, content, re.IGNORECASE)

        if vocab_match:
            # Split content into paragraph and vocabulary
            split_point = vocab_match.start()
            paragraph = content[:split_point].strip()
            vocab_section = content[split_point:].strip()

            # Extract vocabulary items
            vocabulary = self._extract_vocabulary_items(vocab_section)

            # Remove common intro phrases from paragraph
            paragraph = re.sub(r'^(Here is your paragraph:|Your paragraph:|Paragraph:)\s*', '', paragraph, flags=re.IGNORECASE)
            paragraph = paragraph.strip()

        else:
            # No vocabulary section found, treat entire content as paragraph
            paragraph = content
            vocabulary = []

        return {
            "paragraph": paragraph,
            "vocabulary": vocabulary
        }

    def _extract_vocabulary_items(self, vocab_section):
        """
        Extract vocabulary items from the vocabulary section

        Args:
            vocab_section: Text containing vocabulary list

        Returns:
            List of dictionaries with english and chinese
        """
        import re

        vocabulary = []

        # Remove the header
        vocab_section = re.sub(r'【Key Vocabulary】|Key Vocabulary:|Vocabulary:', '', vocab_section, flags=re.IGNORECASE)

        # Split by lines and extract items
        lines = vocab_section.split('\n')

        for line in lines:
            line = line.strip()

            # Look for patterns like:
            # "english phrase - chinese"
            # "english phrase - 中文"
            # "• english phrase chinese"
            # "- english phrase chinese"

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

                    # Clean up common formatting issues
                    english = re.sub(r'^[\d\.\)\s]+', '', english)  # Remove leading numbers/bullets
                    chinese = re.sub(r'^[\d\.\)\s]+', '', chinese)

                    # Only add if both parts exist and seem reasonable
                    if len(english) > 1 and len(chinese) > 1:
                        vocabulary.append({
                            "english": english,
                            "chinese": chinese
                        })
                        break

        return vocabulary

    def run_vocabulary_builder(self):
        """Main function to run the vocabulary builder"""

        print("🎯 IELTS Speaking - Personalized Vocabulary Builder")
        print("Build your own vocabulary materials (语料积累) using AI\n")

        available_topics = ["Study", "Food", "Pets", "Hobbies", "Home", "Technology"]

        print("Available topics:")
        for i, topic in enumerate(available_topics, 1):
            print(f"{i}. {topic}")

        print("\nYou can:")
        print("- Enter a topic number to work on that topic")
        print("- Type 'all' to work on all topics")
        print("- Type 'quit' to exit")

        all_paragraphs = {}

        while True:
            choice = input("\n👉 Your choice: ").strip().lower()

            if choice == 'quit':
                break

            elif choice == 'all':
                for topic in available_topics:
                    print(f"\n🔄 Processing {topic}...")
                    topic_info = self.collect_topic_info(topic)
                    if len(topic_info) > 1:  # Has actual info beyond topic name
                        content = self.generate_vocabulary_paragraph(topic_info)
                        all_paragraphs[topic] = {
                            "info": topic_info,
                            "content": content
                        }
                        print(f"✅ {topic} vocabulary paragraph generated!")

                self.display_all_paragraphs(all_paragraphs)
                break

            elif choice.isdigit() and 1 <= int(choice) <= len(available_topics):
                topic = available_topics[int(choice) - 1]
                topic_info = self.collect_topic_info(topic)

                if len(topic_info) > 1:  # Has actual info beyond topic name
                    content = self.generate_vocabulary_paragraph(topic_info)
                    all_paragraphs[topic] = {
                        "info": topic_info,
                        "content": content
                    }
                    self.display_paragraph(topic, topic_info, content)

                    # Continue or save
                    continue_choice = input("\nContinue with another topic? (yes/no): ").lower()
                    if continue_choice != 'yes':
                        self.display_all_paragraphs(all_paragraphs)
                        break
                else:
                    print("❌ No information collected. Please try again.")

            else:
                print("❌ Invalid choice. Please try again.")

        # Save option
        if all_paragraphs:
            save_choice = input("\n💾 Save paragraphs to file? (yes/no): ").lower()
            if save_choice == 'yes':
                self.save_paragraphs(all_paragraphs)

    def display_paragraph(self, topic, topic_info, content):
        """Display a single vocabulary paragraph with keywords"""
        print(f"\n{'='*70}")
        print(f"📚 {topic.upper()} - Your Personalized Vocabulary Paragraph")
        print('='*70)

        print(f"\n📝 Your Information:")
        for key, value in topic_info.items():
            if key != "topic":
                print(f"  • {key}: {value}")

        print(f"\n🎯 Your Personalized Vocabulary Paragraph:")
        print(f"─{'='*68}─")
        print(f"{content['paragraph']}")
        print(f"─{'='*68}─")

        # Display vocabulary if available
        if content.get('vocabulary'):
            print(f"\n【Key Vocabulary】")
            for vocab_item in content['vocabulary']:
                print(f"{vocab_item['english']} - {vocab_item['chinese']}")

    def display_all_paragraphs(self, all_paragraphs):
        """Display all generated paragraphs with vocabulary"""
        if not all_paragraphs:
            return

        print(f"\n{'='*70}")
        print("📚 ALL YOUR PERSONALIZED VOCABULARY MATERIALS")
        print('='*70)

        for topic, topic_data in all_paragraphs.items():
            print(f"\n{'─'*70}")
            print(f"📌 {topic.upper()}")
            print(f"{'─'*70}")

            content = topic_data["content"]

            print(f"\n🎯 Vocabulary Paragraph:")
            print(content["paragraph"])

            # Display vocabulary if available
            if content.get('vocabulary'):
                print(f"\n【Key Vocabulary】")
                for vocab_item in content['vocabulary']:
                    print(f"{vocab_item['english']} - {vocab_item['chinese']}")

        # Usage statistics
        if self.total_tokens > 0:
            print(f"\n{'='*70}")
            print(f"📊 AI Usage: {self.total_tokens:,} tokens total")
            print(f"💰 Estimated cost: ${self.total_cost:.4f} (≈ ¥{self.total_cost * 7.2:.2f} CNY)")
            print('='*70)

    def save_paragraphs(self, all_paragraphs):
        """Save all paragraphs to a file with vocabulary"""
        filename = "my_ielts_vocabulary_materials.txt"

        with open(filename, 'w', encoding='utf-8') as f:
            f.write("🎯 MY PERSONALIZED IELTS VOCABULARY MATERIALS (语料积累)\n")
            f.write("="*70 + "\n\n")

            for topic, topic_data in all_paragraphs.items():
                f.write(f"\n{'='*70}\n")
                f.write(f"📌 {topic.upper()}\n")
                f.write('='*70 + "\n\n")

                content = topic_data["content"]

                f.write("📝 My Information:\n")
                for key, value in topic_data["info"].items():
                    if key != "topic":
                        f.write(f"  • {key}: {value}\n")

                f.write(f"\n🎯 My Personalized Vocabulary Paragraph:\n")
                f.write(f"─{'='*68}─\n")
                f.write(content["paragraph"])
                f.write(f"\n─{'='*68}─\n")

                # Save vocabulary if available
                if content.get('vocabulary'):
                    f.write(f"\n【Key Vocabulary】\n")
                    for vocab_item in content['vocabulary']:
                        f.write(f"{vocab_item['english']} - {vocab_item['chinese']}\n")

                f.write("\n")

        print(f"✅ Vocabulary materials saved to {filename}")


def main():
    """Main function"""
    try:
        builder = IELTSVocabularyBuilder()
        builder.run_vocabulary_builder()

    except ValueError as e:
        print(f"❌ Error: {e}")
        print("Please set OPENAI_API_KEY environment variable")


if __name__ == "__main__":
    main()