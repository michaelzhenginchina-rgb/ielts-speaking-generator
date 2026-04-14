#!/usr/bin/env python3
"""
IELTS Speaking Part 1 - Personalized Answer Generator with UI
Beautiful Streamlit interface for collecting detailed information and generating answers
"""

import streamlit as st
import os
from openai import OpenAI
import re


class IELTSUIGenerator:
    """Handle IELTS answer generation with beautiful UI"""

    def __init__(self, api_key):
        self.api_key = api_key
        self.client = OpenAI(api_key=api_key)
        self.total_tokens = 0
        self.total_cost = 0

    def collect_study_info(self):
        """Collect detailed study information"""
        st.subheader("📚 Academic Background")

        col1, col2 = st.columns(2)

        with col1:
            school = st.text_input("School/University Name")
            grade_level = st.selectbox("Grade Level",
                ["High School", "Undergraduate", "Postgraduate", "Other"])
            major = st.text_input("Major/Area of Study")

        with col2:
            favorite_subject = st.text_input("Favorite Subject")
            favorite_reason = st.text_area("Why is it your favorite?", height=80)
            least_favorite = st.text_input("Least Favorite Subject")
            least_reason = st.text_area("Why do you dislike it?", height=80)

        st.subheader("📖 Study Preferences")
        col3, col4 = st.columns(2)

        with col3:
            likes_subject = st.selectbox("Do you like your major?",
                ["Yes, I love it", "It's okay", "No, not really", "Mixed feelings"])
            study_time = st.selectbox("When do you prefer to study?",
                ["Morning", "Afternoon", "Evening", "Late night", "Depends"])

        with col4:
            study_style = st.selectbox("How do you prefer to study?",
                ["Alone in quiet place", "With friends/group", "Library", "Cafe", "At home"])
            study_motivation = st.text_area("What motivates you to study?", height=80)

        return {
            "school": school,
            "grade_level": grade_level,
            "major": major,
            "favorite_subject": favorite_subject,
            "favorite_reason": favorite_reason,
            "least_favorite": least_favorite,
            "least_reason": least_reason,
            "likes_subject": likes_subject,
            "study_time": study_time,
            "study_style": study_style,
            "study_motivation": study_motivation
        }

    def collect_food_info(self):
        """Collect detailed food information"""
        st.subheader("🍝 Food Preferences")

        col1, col2 = st.columns(2)

        with col1:
            favorite_food = st.text_input("What is your absolute favorite food?")
            food_reason = st.text_area("Why do you love it?", height=80)
            childhood_food = st.text_input("What did you love eating as a child?")
            childhood_reason = st.text_area("Why did you like it?", height=80)

        with col2:
            cooking_ability = st.selectbox("Can you cook?",
                ["Yes, I'm good at cooking", "Yes, basic cooking", "A little bit", "No, not at all"])
            can_cook = st.text_area("What can you cook?", height=80)
            eat_out_frequency = st.selectbox("How often do you eat out?",
                ["Almost every day", "Several times a week", "Once a week", "Occasionally", "Rarely"])
            preference = st.selectbox("Do you prefer eating at home or restaurants?",
                ["Restaurants", "At home", "Both equally", "Depends on the situation"])

        st.subheader("😋 Eating Habits")
        col3, col4 = st.columns(2)

        with col3:
            typical_meal = st.text_input("What's a typical meal for you?")
            food_dislike = st.text_input("Any food you dislike?")

        with col4:
            dislike_reason = st.text_area("Why do you dislike it?", height=80)
            food_opinion = st.text_area("What's your opinion about healthy eating?", height=80)

        return {
            "favorite_food": favorite_food,
            "food_reason": food_reason,
            "childhood_food": childhood_food,
            "childhood_reason": childhood_reason,
            "cooking_ability": cooking_ability,
            "can_cook": can_cook,
            "eat_out_frequency": eat_out_frequency,
            "preference": preference,
            "typical_meal": typical_meal,
            "food_dislike": food_dislike,
            "dislike_reason": dislike_reason,
            "food_opinion": food_opinion
        }

    def collect_pets_info(self):
        """Collect detailed pets information"""
        st.subheader("🐕 Pet Experience")

        col1, col2 = st.columns(2)

        with col1:
            favorite_animal = st.text_input("What's your favorite animal? Why?")
            has_pets = st.selectbox("Do you have any pets currently?",
                ["Yes", "No", "Used to have pets"])
            pet_type = st.text_input("What kind of pets? (dog, cat, fish, etc.)")
            pet_name = st.text_input("Pet's name (if any)")

        with col2:
            childhood_pets = st.selectbox("Did you have pets when you were a child?",
                ["Yes, I had pets", "No, but I wanted to", "No, not really interested"])
            childhood_pet_type = st.text_input("What kind of pets did you have?")
            pet_preference = st.selectbox("Do you prefer keeping pets indoors or outdoors?",
                ["Indoors only", "Outdoors only", "Both", "Depends on the pet"])

        st.subheader("🏠 Pet Care & Opinions")
        col3, col4 = st.columns(2)

        with col3:
            popular_pets = st.text_input("What animals are most popular in your country?")
            pet_reasoning = st.text_area("Why do you think people keep pets?", height=80)

        with col4:
            pet_opinion = st.text_area("What's your opinion about having pets?", height=80)
            future_pets = st.selectbox("Would you like to have pets in the future?",
                ["Yes, definitely", "Maybe someday", "No, not really interested"])

        return {
            "favorite_animal": favorite_animal,
            "has_pets": has_pets,
            "pet_type": pet_type,
            "pet_name": pet_name,
            "childhood_pets": childhood_pets,
            "childhood_pet_type": childhood_pet_type,
            "pet_preference": pet_preference,
            "popular_pets": popular_pets,
            "pet_reasoning": pet_reasoning,
            "pet_opinion": pet_opinion,
            "future_pets": future_pets
        }

    def collect_hobbies_info(self):
        """Collect detailed hobbies information"""
        st.subheader("🎨 Current Hobbies")

        col1, col2 = st.columns(2)

        with col1:
            current_hobbies = st.text_area("What are your main hobbies? (List them all)", height=80)
            hobby_frequency = st.selectbox("How much time do you spend on hobbies?",
                ["Almost every day", "Several times a week", "Once a week", "Occasionally", "Rarely"])

        with col2:
            hobby_location = st.selectbox("Where do you usually do your hobbies?",
                ["At home", "Outdoors", "Special facilities (gym, studio, etc.)", "Various places"])
            hobby_companions = st.selectbox("Do you prefer hobbies alone or with others?",
                ["Alone", "With friends/family", "Both, depends on the hobby"])

        st.subheader("👶 Childhood Hobbies")
        col3, col4 = st.columns(2)

        with col3:
            childhood_hobbies = st.text_area("What hobbies did you have as a child?", height=80)
            childhood_memory = st.text_area("Any memorable childhood hobby experience?", height=80)

        with col4:
            hobby_changes = st.text_area("How have your hobbies changed since childhood?", height=80)
            family_hobbies = st.selectbox("Do you have the same hobbies as your family?",
                ["Yes, we share hobbies", "Some are the same", "No, different hobbies"])

        st.subheader("🚀 Future & Dream Hobbies")
        dream_hobby = st.text_input("Is there a hobby you'd love to try in the future?")
        hobby_goal = st.text_area("What hobby-related goals do you have?", height=80)

        return {
            "current_hobbies": current_hobbies,
            "hobby_frequency": hobby_frequency,
            "hobby_location": hobby_location,
            "hobby_companions": hobby_companions,
            "childhood_hobbies": childhood_hobbies,
            "childhood_memory": childhood_memory,
            "hobby_changes": hobby_changes,
            "family_hobbies": family_hobbies,
            "dream_hobby": dream_hobby,
            "hobby_goal": hobby_goal
        }

    def collect_home_info(self):
        """Collect detailed home information"""
        st.subheader("🏠 Living Situation")

        col1, col2 = st.columns(2)

        with col1:
            housing_type = st.selectbox("Do you live in a house or apartment?",
                ["Apartment", "House", "Dormitory", "Other"])
            rooms_count = st.text_input("How many rooms are there?")
            location = st.text_input("Where is your home located? (City area, countryside, etc.)")

        with col2:
            living_situation = st.selectbox("Who do you live with?",
                ["Alone", "Family", "Roommates", "Partner", "Other"])
            time_lived = st.text_input("How long have you lived there?")

        st.subheader("🛏️ Your Favorite Space")
        col3, col4 = st.columns(2)

        with col3:
            favorite_room = st.text_input("What's your favorite room? Why?")
            room_activities = st.text_area("What do you do in this room?", height=80)

        with col4:
            room_feeling = st.text_area("How does this room make you feel?", height=80)
            room_decor = st.text_area("How have you decorated it?", height=80)

        st.subheader("💭 Home Opinions")
        col5, col6 = st.columns(2)

        with col5:
            home_likes = st.text_area("What do you like most about your home?", height=80)
            home_improvements = st.text_area("What would you like to improve about your home?", height=80)

        with col6:
            future_home = st.text_input("Describe your dream home?")
            home_importance = st.text_area("How important is having a nice home to you?", height=80)

        return {
            "housing_type": housing_type,
            "rooms_count": rooms_count,
            "location": location,
            "living_situation": living_situation,
            "time_lived": time_lived,
            "favorite_room": favorite_room,
            "room_activities": room_activities,
            "room_feeling": room_feeling,
            "room_decor": room_decor,
            "home_likes": home_likes,
            "home_improvements": home_improvements,
            "future_home": future_home,
            "home_importance": home_importance
        }

    def generate_answers_from_info(self, topic, detailed_info):
        """Generate IELTS answers from detailed information"""

        # Format the detailed information for the AI
        info_text = f"""DETAILED STUDENT INFORMATION FOR {topic.upper()}:

"""
        for key, value in detailed_info.items():
            if value and value != "":
                info_text += f"{key.replace('_', ' ').title()}: {value}\n"

        system_prompt = f"""You are an expert IELTS Speaking Part 1 coach. Generate personalized answers that follow the exact format and difficulty level of sample IELTS answer documents like "26年第一季度口语P1真题合集".

REQUIREMENTS:
1. Use the student's detailed information to create natural, personalized answers
2. Each answer should be 3-5 sentences typically (natural length based on content)
3. Use Band 6.0-6.5 vocabulary and grammar (same as IELTS sample documents)
4. Include natural connecting words (because, but, so, when, however, also, therefore, etc.)
5. Make answers sound like real IELTS sample answers - conversational but structured
6. Include specific details and examples from the student's information
7. Use a variety of sentence structures (simple + compound sentences)
8. Sound natural but not too basic or too advanced
9. Each answer should feel complete and well-developed
10. Keep the same style and difficulty as the original IELTS sample documents

{info_text}

OUTPUT FORMAT:
Follow this exact structure for each question:

1. [Question text]

[Personalized 3-5 sentence answer using detailed student information]

【Key Vocabulary】
phrase - 中文翻译
phrase - 中文翻译
phrase - 中文翻译

IMPORTANT: Generate individual answers for each IELTS question, not one big paragraph."""

        # Get the questions for this topic
        topic_questions = self._get_topic_questions(topic)

        user_prompt = f"""Generate personalized IELTS Speaking Part 1 answers for {topic} using the student's detailed information above.

Questions to answer:
{self._format_questions(topic_questions)}

Each answer should:
- Directly answer the specific question
- Use the detailed information provided by the student
- Include specific examples and details from their responses
- Sound natural and conversational like IELTS sample answers
- Be 3-5 sentences typically (natural length)
- Include appropriate Band 6.0-6.5 vocabulary

Follow the exact format: Question → Answer → 【Key Vocabulary】"""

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

                content = response.choices[0].message.content.strip()

                # Track usage
                self.total_tokens += response.usage.total_tokens
                self.total_cost += (response.usage.total_tokens / 1_000_000) * 0.15

                return self._parse_answers(content)

        except Exception as e:
            st.error(f"❌ Error generating answers: {e}")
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
        """Parse AI response into individual answers"""
        answers = {}

        # Split by question numbers
        question_pattern = r'^(\d+)\.\s*'
        parts = re.split(question_pattern, content, flags=re.MULTILINE)

        current_q = None
        for i in range(1, len(parts), 2):
            if i + 1 < len(parts):
                q_num = parts[i].strip()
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
                        vocabulary = self._extract_vocabulary(vocab_section)

                    answers[q_num] = {
                        "question": q_num,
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
            if not line or line.startswith('Q'):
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
    """Main Streamlit app"""
    st.set_page_config(page_title="IELTS Speaking Generator", page_icon="🎯")

    st.title("🎯 IELTS Speaking Part 1 - Personalized Answer Generator")
    st.markdown("**Generate personalized answers using your detailed information**")

    # API Key - try environment variable first, fallback to manual input
    api_key = os.environ.get('OPENAI_API_KEY')

    if not api_key:
        api_key = st.text_input("Enter your OpenAI API Key:", type="password")
        if not api_key:
            st.warning("⚠️ Please enter your OpenAI API Key to continue")
            return
    else:
        st.success("✅ OpenAI API Key loaded from environment")

    # Initialize generator
    try:
        generator = IELTSUIGenerator(api_key)
    except Exception as e:
        st.error(f"❌ Error: {e}")
        return

    # Topic selection
    st.subheader("📚 Choose Your Topic")
    topic = st.selectbox(
        "Select a topic to generate answers:",
        ["Study", "Food", "Pets", "Hobbies", "Home"]
    )

    # Collect detailed information based on topic
    st.header(f"📝 {topic} - Detailed Information Collection")
    st.markdown("*The more information you provide, the more personalized your answers will be!*")

    detailed_info = {}

    if topic == "Study":
        detailed_info = generator.collect_study_info()
    elif topic == "Food":
        detailed_info = generator.collect_food_info()
    elif topic == "Pets":
        detailed_info = generator.collect_pets_info()
    elif topic == "Hobbies":
        detailed_info = generator.collect_hobbies_info()
    elif topic == "Home":
        detailed_info = generator.collect_home_info()

    # Generate answers button
    st.header("🚀 Generate Your Personalized Answers")
    st.markdown("*Click the button below to generate your IELTS answers*")

    if st.button("✨ Generate My Answers", type="primary"):
        # Generate answers
        answers = generator.generate_answers_from_info(topic, detailed_info)

        if answers:
            # Display answers
            st.header(f"📚 Your Personalized {topic} Answers")
            st.markdown("*Following the exact format of IELTS sample documents*")

            for q_num, answer_data in answers.items():
                st.subheader(f"Question {q_num}")
                st.write(answer_data["answer"])

                if answer_data.get("vocabulary"):
                    st.markdown("**【Key Vocabulary】**")
                    for vocab_item in answer_data["vocabulary"]:
                        st.markdown(f"• **{vocab_item['english']}** - {vocab_item['chinese']}")

                st.markdown("---")

            # Usage statistics
            if generator.total_tokens > 0:
                st.info(f"📊 AI Usage: {generator.total_tokens:,} tokens | Cost: ${generator.total_cost:.4f} (≈ ¥{generator.total_cost * 7.2:.2f} CNY)")

            # Download button
            st.download_button(
                data=f"Generated answers for {topic} using the IELTS Speaking Generator",
                file_name=f"my_ielts_{topic.lower()}_answers.txt",
                mime="text/plain",
                key="download"
            )

            st.success("✅ Your personalized answers have been generated!")


if __name__ == "__main__":
    main()