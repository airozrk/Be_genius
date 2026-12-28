import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

data = [

    # Definition
    {
        "question": "ما هو البناء الضوئي؟",
        "keywords": "تعريف، ما هو، البناء الضوئي",
        "difficulty": 0,
        "type": "Definition"
    },
    {
        "question": "ما المقصود بالطاقة الحركية؟",
        "keywords": "تعريف، ما المقصود، الطاقة الحركية",
        "difficulty": 0,
        "type": "Definition"
    },
    {
        "question": "What is photosynthesis?",
        "keywords": "what is, definition, photosynthesis",
        "difficulty": 0,
        "type": "Definition"
    },
    {
        "question": "What is kinetic energy?",
        "keywords": "what is, definition, kinetic energy",
        "difficulty": 0,
        "type": "Definition"
    },

    # Recall
    {
        "question": "اذكر حالات المادة.",
        "keywords": "اذكر، حالات، المادة",
        "difficulty": 0,
        "type": "Recall"
    },
    {
        "question": "ما اسم الكوكب الذي نعيش عليه؟",
        "keywords": "ما اسم، الكوكب، نعيش",
        "difficulty": 0,
        "type": "Recall"
    },
    {
        "question": "Name the states of matter.",
        "keywords": "name, states, matter",
        "difficulty": 0,
        "type": "Recall"
    },
    {
        "question": "What is the capital of Algeria?",
        "keywords": "what is, capital, Algeria",
        "difficulty": 0,
        "type": "Recall"
    },

    # Location
    {
        "question": "أين تحدث عملية البناء الضوئي؟",
        "keywords": "أين، تحدث، البناء الضوئي",
        "difficulty": 0,
        "type": "Location"
    },
    {
        "question": "أين يوجد القلب في جسم الإنسان؟",
        "keywords": "أين، يوجد، القلب",
        "difficulty": 0,
        "type": "Location"
    },
    {
        "question": "Where does photosynthesis occur?",
        "keywords": "where, photosynthesis, occur",
        "difficulty": 0,
        "type": "Location"
    },
    {
        "question": "Where is the heart located?",
        "keywords": "where, heart, located",
        "difficulty": 0,
        "type": "Location"
    },

    # Cause
    {
        "question": "لماذا تحتاج النباتات إلى الضوء؟",
        "keywords": "لماذا، تحتاج، النباتات، الضوء",
        "difficulty": 1,
        "type": "Cause"
    },
    {
        "question": "ما سبب حدوث الليل والنهار؟",
        "keywords": "ما سبب، الليل، النهار",
        "difficulty": 1,
        "type": "Cause"
    },
    {
        "question": "Why do plants need sunlight?",
        "keywords": "why, plants, sunlight",
        "difficulty": 1,
        "type": "Cause"
    },
    {
        "question": "What causes day and night?",
        "keywords": "what causes, day, night",
        "difficulty": 1,
        "type": "Cause"
    },

    # Comparison
    {
        "question": "ما الفرق بين الكتلة والوزن؟",
        "keywords": "الفرق، بين، الكتلة، الوزن",
        "difficulty": 1,
        "type": "Comparison"
    },
    {
        "question": "قارن بين الخلية النباتية والخلية الحيوانية.",
        "keywords": "قارن، بين، الخلية النباتية، الخلية الحيوانية",
        "difficulty": 2,
        "type": "Comparison"
    },
    {
        "question": "Compare mass and weight.",
        "keywords": "compare, mass, weight",
        "difficulty": 1,
        "type": "Comparison"
    },
    {
        "question": "Compare plant cells and animal cells.",
        "keywords": "compare, plant cells, animal cells",
        "difficulty": 2,
        "type": "Comparison"
    },

    # Application
    {
        "question": "إذا وضعت نباتًا في مكان مظلم، ماذا تتوقع أن يحدث؟",
        "keywords": "إذا، نبات، مكان مظلم، ماذا تتوقع",
        "difficulty": 1,
        "type": "Application"
    },
    {
        "question": "إذا زادت سرعة جسم ما، كيف تتغير طاقته الحركية؟",
        "keywords": "إذا، زادت السرعة، الطاقة الحركية",
        "difficulty": 2,
        "type": "Application"
    },
    {
        "question": "What would happen if a plant received no sunlight?",
        "keywords": "what would happen, plant, no sunlight",
        "difficulty": 1,
        "type": "Application"
    },
    {
        "question": "How would increasing speed affect kinetic energy?",
        "keywords": "how, increasing speed, kinetic energy",
        "difficulty": 2,
        "type": "Application"
    },

    # Analysis
    {
        "question": "حلل العلاقة بين إزالة الغابات وتغير المناخ.",
        "keywords": "حلل، العلاقة، إزالة الغابات، تغير المناخ",
        "difficulty": 2,
        "type": "Analysis"
    },
    {
        "question": "حلل أسباب ونتائج التلوث.",
        "keywords": "حلل، أسباب، نتائج، التلوث",
        "difficulty": 2,
        "type": "Analysis"
    },
    {
        "question": "Analyze the relationship between deforestation and climate change.",
        "keywords": "analyze, relationship, deforestation, climate change",
        "difficulty": 2,
        "type": "Analysis"
    },
    {
        "question": "Analyze the effects of pollution on an ecosystem.",
        "keywords": "analyze, effects, pollution, ecosystem",
        "difficulty": 2,
        "type": "Analysis"
    },

    # Sequence
    {
        "question": "رتب مراحل دورة الماء.",
        "keywords": "رتب، مراحل، دورة الماء",
        "difficulty": 2,
        "type": "Sequence"
    },
    {
        "question": "ما المرحلة التي تأتي بعد التبخر في دورة الماء؟",
        "keywords": "ما المرحلة، بعد، التبخر، دورة الماء",
        "difficulty": 1,
        "type": "Sequence"
    },
    {
        "question": "Put the stages of the water cycle in order.",
        "keywords": "put in order, stages, water cycle",
        "difficulty": 2,
        "type": "Sequence"
    },
    {
        "question": "What happens after evaporation in the water cycle?",
        "keywords": "what happens after, evaporation, water cycle",
        "difficulty": 1,
        "type": "Sequence"
    }
]


df = pd.DataFrame(data)

df.to_csv(
    os.path.join(BASE_DIR, "genny_dataset.csv"),
    index=False,
    encoding="utf-8-sig"
)

print("================================")
print("GENNY DATASET CREATED")
print("================================")
print("Examples:", len(df))
print("\nTypes:")
print(df["type"].value_counts())
print("\nDifficulty:")
print(df["difficulty"].value_counts())
print("\nSaved: genny_dataset.csv")