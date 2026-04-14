#!/usr/bin/env python3
"""
IELTS Speaking Part 1 - Simple Personalized Answer Generator
Very simple UI - just write anything about the topic, get personalized answers
"""

import streamlit as st
import os
from openai import OpenAI
import re

# Manually load .env file if it exists
env_file = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_file):
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()


class SimpleIELTSGenerator:
    """Handle simple IELTS answer generation"""

    def __init__(self, api_key):
        self.api_key = api_key
        self.client = OpenAI(api_key=api_key)
        self.total_tokens = 0
        self.total_cost = 0

    def generate_simple_answers(self, topic, user_text):
        """Generate IELTS answers from freeform user input"""

        system_prompt = f"""You are an expert IELTS Speaking Part 1 coach. Generate natural IELTS-style sample answers based on the student's information about {topic}.

REQUIREMENTS:
1. Use the information the student provided (they may write in English, Chinese, or both)
2. Generate 3-5 natural sample answers/paragraphs that could be used in IELTS Speaking Part 1
3. Use Band 6.0-6.5 vocabulary and grammar (same as IELTS sample documents)
4. Include natural connecting words (because, but, so, when, however, also, therefore, etc.)
5. Make answers sound conversational but structured
6. Include specific details and examples from what the student wrote
7. Use a variety of sentence structures
8. Sound natural but not too basic
9. Each answer should feel complete and well-developed
10. Keep the same style as IELTS sample answer documents

STUDENT INFORMATION ABOUT {topic.upper()}:
{user_text}

OUTPUT FORMAT:
Generate 3-5 natural IELTS-style sample answers/paragraphs based on their information.

For each answer:

[Sample Answer]

Natural 3-5 sentence answer incorporating the student's information.

【Key Vocabulary】
phrase - 中文翻译
phrase - 中文翻译
phrase - 中文翻译

---

Generate different answers that the student could use for various IELTS questions about {topic}."""

        # Get the questions for this topic
        topic_questions = self._get_topic_questions(topic)

        user_prompt = f"""Generate natural IELTS Speaking Part 1 sample answers for {topic} using the student's information above.

The student may have written in English, Chinese, or both - understand their content and create natural IELTS-style answers.

Generate 3-5 sample answers that:
- Incorporate the student's real information and experiences
- Sound natural and conversational like IELTS sample answers
- Are 3-5 sentences typically (natural length)
- Use appropriate Band 6.0-6.5 vocabulary
- Could be used to answer various IELTS questions about {topic}

Each answer should follow the format: Answer → 【Key Vocabulary】"""

        try:
            with st.spinner("🔄 Generating your personalized answers..."):
                response = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2500,
                    timeout=30.0
                )

                # Debug: Check response structure
                if not response or not response.choices:
                    st.error("❌ No response from API")
                    return None

                content = response.choices[0].message.content
                if not content:
                    st.error("❌ API returned empty content")
                    return None

                content = content.strip()

                # Track usage
                self.total_tokens += response.usage.total_tokens
                self.total_cost += (response.usage.total_tokens / 1_000_000) * 0.15

                return self._parse_answers(content)

        except Exception as e:
            import traceback
            st.error(f"❌ Error generating answers: {e}")
            st.code(traceback.format_exc())
            return None

    def _get_topic_questions(self, topic):
        """Get the questions for each topic"""
        questions = {
            "Study": [
                ("Do you like your subject?", "q1"),
                ("Why did you choose this subject?", "q2"),
                ("What's your favorite subject?", "q3"),
                ("What's your least favorite subject?", "q4"),
                ("Do you prefer to study in the mornings or afternoons?", "q5")
            ],
            "Food": [
                ("What is your favorite food?", "q1"),
                ("What kind of food did you like when you were young?", "q2"),
                ("Can you cook? What can you cook?", "q3"),
                ("How often do you eat out?", "q4"),
                ("Do you prefer eating at home or restaurants?", "q5"),
                ("Any food you dislike? Why?", "q6")
            ],
            "Pets": [
                ("What's your favorite animal? Why?", "q1"),
                ("Do you have any pets? What kind?", "q2"),
                ("Did you have pets when you were a child?", "q3"),
                ("Do you prefer keeping pets indoors or outdoors?", "q4"),
                ("What animals are popular in your country?", "q5")
            ],
            "Hobbies": [
                ("Do you have any hobbies?", "q1"),
                ("Did you have any hobbies when you were a child?", "q2"),
                ("Do you have a hobby that you've had since childhood?", "q3"),
                ("Do you have the same hobbies as your family members?", "q4")
            ],
            "Home": [
                ("Do you live in a house or apartment?", "q1"),
                ("Please describe the room you like most", "q2"),
                ("Who do you live with?", "q3"),
                ("Do you like your neighborhood?", "q4")
            ]
        }

        return questions.get(topic, [])

    def _format_questions(self, questions):
        """Format questions for the prompt"""
        return "\n".join([f"{i+1}. {q[0]}" for i, q in enumerate(questions)])

    def _parse_answers(self, content):
        """Parse AI response into individual sample answers"""
        answers = {}

        if not content:
            return answers

        # Split by sample answer markers or numbered lists
        patterns = [
            r'^(Sample Answer\s*\d*|Answer\s*\d*|\d+\.)\s*',
            r'^-{3,}\s*$',
            r'^={3,}\s*$'
        ]

        # Try different splitting patterns
        parts = re.split('|'.join(patterns), content, flags=re.MULTILINE)

        answer_num = 1
        for part in parts:
            if not part:
                continue
            part = part.strip()
            if len(part) > 50:  # Only keep substantial content
                # Split answer and vocabulary
                vocab_pattern = r'【Key Vocabulary】|Key Vocabulary:'
                vocab_match = re.search(vocab_pattern, part, re.IGNORECASE)

                answer_text = part
                vocabulary = []

                if vocab_match:
                    split_point = vocab_match.start()
                    answer_text = part[:split_point].strip()
                    vocab_section = part[split_point:].strip()
                    vocabulary = self._extract_vocabulary(vocab_section)

                answers[f"answer_{answer_num}"] = {
                    "answer": answer_text,
                    "vocabulary": vocabulary
                }
                answer_num += 1

        # If no splits found, treat entire content as one answer
        if not answers and len(content.strip()) > 50:
            vocab_match = re.search(vocab_pattern, content, re.IGNORECASE)
            answer_text = content
            vocabulary = []

            if vocab_match:
                split_point = vocab_match.start()
                answer_text = content[:split_point].strip()
                vocab_section = content[split_point:].strip()
                vocabulary = self._extract_vocabulary(vocab_section)

            answers["answer_1"] = {
                "answer": answer_text,
                "vocabulary": vocabulary
            }

        return answers

    def _extract_vocabulary(self, vocab_section):
        """Extract vocabulary items with Chinese translations"""
        import re

        vocabulary = []
        vocab_section = re.sub(r'【Key Vocabulary】|Key Vocabulary:', '', vocab_section, flags=re.IGNORECASE)

        lines = vocab_section.split('\n')
        for line in lines:
            line = line.strip()
            if not line or line.startswith('Q') or line.startswith('Question'):
                continue

            patterns = [
                r'^[\s\*\-\•]*(.+?)\s*[\-–—]\s*(.+)$',
                r'^[\s\*\-\•]*(.+?)\s+(.+)$',
            ]

            for pattern in patterns:
                match = re.match(pattern, line)
                if match:
                    english = match.group(1).strip()
                    chinese = match.group(2).strip()

                    english = re.sub(r'^[\d\.\)\s]+', '', english)
                    chinese = re.sub(r'^[\d\.\)\s]+', '', chinese)

                    if len(english) > 1 and len(chinese) > 1:
                        vocabulary.append({"english": english, "chinese": chinese})
                    break

        return vocabulary


def main():
    """Main Streamlit app - Super Simple Version"""

    st.set_page_config(page_title="IELTS Speaking Generator", page_icon="🎯")

    st.title("🎯 IELTS Speaking Part 1 - Simple Answer Generator")
    st.markdown("**Write anything about the topic → Get personalized IELTS answers**")

    # Auto-load API key from environment
    api_key = os.environ.get('OPENAI_API_KEY')

    if not api_key:
        st.error("❌ OpenAI API Key not found in environment")
        st.info("Please set OPENAI_API_KEY environment variable first")
        return

    st.success("✅ OpenAI API Key loaded from environment")

    # Simple topic selection
    st.subheader("📚 Choose Your Topic")
    topic = st.selectbox(
        "Select a topic:",
        ["Study", "Food", "Pets", "Hobbies", "Home"]
    )

    # Simple freeform input area
    st.header(f"📝 Write Anything About {topic}")
    st.markdown(f"*Write anything about {topic.lower()} - in English, Chinese, or both!*")
    st.markdown("*可以是英文、中文，或者中英混着写 - 随便写什么都可以*")

    user_text = st.text_area(
        label="Your thoughts about this topic (关于这个话题的想法):",
        height=200,
        placeholder=f"Example for {topic.lower()} / 例子:\n\n• I study computer science at Tsinghua University (我在清华大学学计算机)\n• My favorite subject is AI because it's fascinating (我最喜欢AI因为很有趣)\n• I don't really like math but it's required (不太喜欢数学但是必修课)\n• Write anything that helps generate your IELTS answers!\n• 随便写什么都可以，帮助我们生成雅思答案！"
    )

    # Generate button
    st.header("🚀 Generate Your Personalized Answers")
    st.markdown("*Click the button below to generate your IELTS answers*")

    if st.button("✨ Generate My Answers", type="primary"):
        if not user_text.strip():
            st.warning("⚠️ Please write something about this topic first! 请先写一些关于这个话题的内容")
            return

        # Initialize generator
        generator = SimpleIELTSGenerator(api_key)

        # Generate answers
        answers = generator.generate_simple_answers(topic, user_text.strip())

        if answers:
            # Display answers
            st.header(f"📚 Your Personalized {topic} Sample Answers")
            st.markdown("*IELTS风格样例答案 - Natural IELTS-style answers*")

            answer_num = 1
            for answer_key, answer_data in answers.items():
                st.subheader(f"📝 Sample Answer {answer_num}")
                st.write(answer_data["answer"])

                if answer_data.get("vocabulary"):
                    st.markdown("**【Key Vocabulary】**")
                    for vocab_item in answer_data["vocabulary"]:
                        st.markdown(f"• **{vocab_item['english']}** - {vocab_item['chinese']}")

                st.markdown("---")
                answer_num += 1

            # Usage statistics
            if generator.total_tokens > 0:
                st.info(f"📊 AI Usage: {generator.total_tokens:,} tokens | Cost: ${generator.total_cost:.4f}")

            # Success message
            st.success("✅ Your personalized answers have been generated! Great for IELTS practice!")


if __name__ == "__main__":
    main()