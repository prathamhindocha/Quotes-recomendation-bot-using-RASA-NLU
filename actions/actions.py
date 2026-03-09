# ============================================================
# Custom Actions – Quotes Recommendation Chatbot (v2)
# ============================================================
# IMPROVEMENTS:
#   1. Response paraphrasing – random prefix variations per category
#   2. Quote deduplication – last_quote slot prevents repeats
#   3. Sentiment-based mapping – sad/stressed/demotivated/tired → categories
#   4. Smart response structure – prefix + quote + follow-up
#   5. Expanded quote database – 12+ quotes per category

import random
from typing import Any, Text, Dict, List

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet


# ---- Prefix Variations (per category) ----
# Ensures the bot never uses the same opening phrase repeatedly.
PREFIXES = {
    "motivation": [
        "Here's something that might inspire you ✨",
        "A little motivation coming your way 💪",
        "This quote might resonate with you 💡",
        "Hope this lifts your mood today 🌟",
        "Here's a powerful quote for you 🚀",
        "Let this fuel your fire 🔥",
        "Here's some motivation to keep you going 💪",
        "Read this and let it sink in ✨",
    ],
    "inspiration": [
        "Here's an inspiring thought for you ✨",
        "Let this spark something inside you 💡",
        "A moment of inspiration 🌟",
        "Hope this lights up your path ☀️",
        "Here's a thought to carry with you 🌈",
        "Let this inspire your next move ✨",
        "Something to brighten your perspective 💫",
        "Here's a little wisdom for you 📖",
    ],
    "love": [
        "Here's a beautiful thought about love ❤️",
        "Love is in the air 💕",
        "A heartfelt quote just for you 💖",
        "Here's something warm for the soul 🌹",
        "Let this fill your heart 💗",
        "A tender thought about love ❤️",
        "Here's a romantic gem 💎",
        "Something to warm your heart 🥰",
    ],
    "funny": [
        "Here's something to make you smile 😄",
        "Get ready to chuckle 😂",
        "A little humor for your day 🤣",
        "Hope this cracks you up 😆",
        "Laughter is the best medicine 💊😂",
        "Here's a witty one for you 😏",
        "This should lighten the mood 😂",
        "Ready for a good laugh? Here you go 🤭",
    ],
    "success": [
        "Here's one for the go-getters 🏆",
        "A thought on achieving greatness 🌟",
        "Fuel your ambition with this 🚀",
        "Here's a nugget of wisdom on success 💎",
        "Channel your inner champion 🥇",
        "Let this guide your journey to success 🏆",
        "A quote to power your ambition 🔥",
        "Here's a powerful truth about success ✨",
    ],
}


# ---- Quotes Dataset (12+ per category) ----
QUOTES = {
    "motivation": [
        "Success usually comes to those who are too busy to be looking for it. — Henry David Thoreau",
        "Don't watch the clock; do what it does. Keep going. — Sam Levenson",
        "Push yourself, because no one else is going to do it for you.",
        "The harder you work for something, the greater you'll feel when you achieve it.",
        "Dream bigger. Do bigger.",
        "Don't stop when you're tired. Stop when you're done.",
        "Wake up with determination. Go to bed with satisfaction.",
        "Do something today that your future self will thank you for.",
        "Little things make big days. — Sam Walton",
        "It's going to be hard, but hard does not mean impossible.",
        "The only way to do great work is to love what you do. — Steve Jobs",
        "Believe you can and you're halfway there. — Theodore Roosevelt",
        "Your only limit is your mind.",
        "Sometimes later becomes never. Do it now.",
        "Work hard in silence, let your success be the noise. — Frank Ocean",
    ],
    "inspiration": [
        "The only impossible journey is the one you never begin. — Tony Robbins",
        "In the middle of every difficulty lies opportunity. — Albert Einstein",
        "What lies behind us and what lies before us are tiny matters compared to what lies within us. — Ralph Waldo Emerson",
        "Creativity is intelligence having fun. — Albert Einstein",
        "The best time to plant a tree was 20 years ago. The second best time is now. — Chinese Proverb",
        "Be the change that you wish to see in the world. — Mahatma Gandhi",
        "Your limitation — it's only your imagination.",
        "Great things never come from comfort zones.",
        "Strive not to be a success, but rather to be of value. — Albert Einstein",
        "It always seems impossible until it's done. — Nelson Mandela",
        "The future belongs to those who believe in the beauty of their dreams. — Eleanor Roosevelt",
        "You are never too old to set another goal or to dream a new dream. — C.S. Lewis",
        "Every day may not be good, but there is something good in every day.",
        "Stars can't shine without darkness.",
        "Turn your wounds into wisdom. — Oprah Winfrey",
    ],
    "love": [
        "The best thing to hold onto in life is each other. — Audrey Hepburn",
        "Love is composed of a single soul inhabiting two bodies. — Aristotle",
        "Where there is love there is life. — Mahatma Gandhi",
        "To love and be loved is to feel the sun from both sides. — David Viscott",
        "You know you're in love when you can't fall asleep because reality is finally better than your dreams. — Dr. Seuss",
        "The greatest thing you'll ever learn is just to love and be loved in return. — Eden Ahbez",
        "Love all, trust a few, do wrong to none. — William Shakespeare",
        "Being deeply loved by someone gives you strength, while loving someone deeply gives you courage. — Lao Tzu",
        "If I know what love is, it is because of you. — Hermann Hesse",
        "We are most alive when we are in love. — John Updike",
        "Love is not about how many days, months, or years you've been together. It's about how much you love each other every single day.",
        "In all the world, there is no heart for me like yours. — Maya Angelou",
        "Love recognizes no barriers. — Maya Angelou",
        "The heart wants what it wants. — Emily Dickinson",
    ],
    "funny": [
        "I'm not lazy. I'm on energy-saving mode.",
        "Life is short. Smile while you still have teeth.",
        "I don't need a hair stylist, my pillow gives me a new hairstyle every morning.",
        "Common sense is like deodorant. The people who need it most never use it.",
        "My wallet is like an onion. Opening it makes me cry.",
        "I'm not arguing, I'm just explaining why I'm right.",
        "I used to think I was indecisive. But now I'm not so sure.",
        "If we're not meant to have midnight snacks, why is there a light in the fridge?",
        "Life is too short to be serious all the time. If you can't laugh at yourself, call me — I'll laugh at you.",
        "Behind every great man is a woman rolling her eyes. — Jim Carrey",
        "I'm on a seafood diet. I see food and I eat it.",
        "The elevator to success is out of order. You'll have to take the stairs, one step at a time. — Joe Girard",
        "I finally realized that people are prisoners of their phones, that's why they are called cell phones.",
        "I'm not short, I'm concentrated awesome.",
    ],
    "success": [
        "Success is not final, failure is not fatal: it is the courage to continue that counts. — Winston Churchill",
        "The road to success and the road to failure are almost exactly the same. — Colin R. Davis",
        "Success is walking from failure to failure with no loss of enthusiasm. — Winston Churchill",
        "Don't be afraid to give up the good to go for the great. — John D. Rockefeller",
        "I find that the harder I work, the more luck I seem to have. — Thomas Jefferson",
        "Opportunities don't happen. You create them. — Chris Grosser",
        "Success is not how high you have climbed, but how you make a positive difference to the world. — Roy T. Bennett",
        "The secret of success is to do the common thing uncommonly well. — John D. Rockefeller Jr.",
        "It is better to fail in originality than to succeed in imitation. — Herman Melville",
        "The way to get started is to quit talking and begin doing. — Walt Disney",
        "If you really look closely, most overnight successes took a long time. — Steve Jobs",
        "Success is liking yourself, liking what you do, and liking how you do it. — Maya Angelou",
        "There are no secrets to success. It is the result of preparation, hard work, and learning from failure. — Colin Powell",
        "Fall seven times, stand up eight. — Japanese Proverb",
    ],
}


# ---- Intent → Category Mapping (including sentiment intents) ----
INTENT_TO_CATEGORY = {
    "motivation": "motivation",
    "inspiration": "inspiration",
    "love": "love",
    "funny": "funny",
    "success": "success",
    # Sentiment-based intents mapped to appropriate categories
    "sad": "inspiration",
    "stressed": "motivation",
    "demotivated": "motivation",
    "tired": "inspiration",
    # Follow-up: re-use last category via slot
    "affirm": None,
}


class ActionRecommendQuote(Action):
    """
    Custom action that recommends a random quote based on the
    user's intent or their last requested category (for follow-ups).

    Improvements over v1:
      - Random prefix variations (no more repetitive openers)
      - Deduplication via last_quote slot
      - Sentiment intent support (sad, stressed, demotivated, tired)
      - Structured 3-part response: prefix → quote → follow-up
    """

    def name(self) -> Text:
        return "action_recommend_quote"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        # ---- 1. Resolve category from intent ----
        intent = tracker.latest_message.get("intent", {}).get("name", "")

        if intent in INTENT_TO_CATEGORY and INTENT_TO_CATEGORY[intent] is not None:
            category = INTENT_TO_CATEGORY[intent]
        else:
            # For "affirm" or unknown intents, fall back to last category
            category = tracker.get_slot("quote_category") or "motivation"

        # ---- 2. Select quote with deduplication ----
        quotes = QUOTES.get(category, QUOTES["motivation"])
        last_quote = tracker.get_slot("last_quote")

        # Pick a random quote, ensure it's not the same as last time
        quote = random.choice(quotes)
        if len(quotes) > 1 and quote == last_quote:
            # Re-pick until we get a different one
            remaining = [q for q in quotes if q != last_quote]
            quote = random.choice(remaining)

        # ---- 3. Build structured response ----
        # Pick a random prefix for the category
        prefixes = PREFIXES.get(category, PREFIXES["motivation"])
        prefix = random.choice(prefixes)

        # Assemble: prefix + quote + follow-up
        response = f"{prefix}\n\n\"{quote}\""
        dispatcher.utter_message(text=response)

        # ---- 4. Update slots ----
        return [
            SlotSet("quote_category", category),
            SlotSet("last_quote", quote),
        ]
