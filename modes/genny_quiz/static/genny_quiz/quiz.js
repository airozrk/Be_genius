let questions = [];
let currentQuestion = 0;
let score = 0;
let answered = false;


// =========================================
// عند فتح صفحة الاختبار
// =========================================

document.addEventListener("DOMContentLoaded", () => {
    loadQuiz();
});


// =========================================
// تحميل الأسئلة
// =========================================

async function loadQuiz() {
    setGennyMood("thinking");

    try {
        const response = await fetch(window.GENNY_ROUTES.getQuiz);
        const data = await response.json();

        if (!data.success) {
            showQuizError(data.error);
            setGennyMood("sad");
            return;
        }

        questions = data.questions;

        if (!questions.length) {
            showQuizError("لا توجد أسئلة في هذا الاختبار.");
            setGennyMood("sad");
            return;
        }

        showQuestion();

    } catch (error) {
        console.error("Quiz loading error:", error);

        showQuizError(
            "تعذر تحميل الاختبار. حاول العودة وإنشاء اختبار جديد."
        );

        setGennyMood("sad");
    }
}


// =========================================
// عرض رسالة خطأ
// =========================================

function showQuizError(message) {
    const quizContainer =
        document.getElementById("quizContainer");

    quizContainer.innerHTML = `
        <div class="quiz-error">
            <div class="error-icon">⚠️</div>
            <p>${message}</p>
            <a href="${window.GENNY_ROUTES.home}" class="result-secondary-button">
                العودة للرئيسية
            </a>
        </div>
    `;
}


// =========================================
// عرض السؤال الحالي
// =========================================

function showQuestion() {
    answered = false;

    const question = questions[currentQuestion];

    const progressText =
        document.getElementById("progressText");

    progressText.textContent =
        `السؤال ${currentQuestion + 1} من ${questions.length}`;

    // إعادة Little Genny إلى الحالة العادية
    setGennyMood("thinking");

    setTimeout(() => {
        setGennyMood("idle");
    }, 900);

    const choicesHTML = question.choices.map((choice, index) => {
        return `
            <button
                class="choice-btn"
                onclick="selectAnswer(${index})"
            >
                <span class="choice-letter">
                    ${String.fromCharCode(65 + index)}
                </span>

                <span class="choice-text">
                    ${escapeHTML(choice)}
                </span>
            </button>
        `;
    }).join("");

    const quizContainer =
        document.getElementById("quizContainer");

    quizContainer.innerHTML = `
        <div class="question-card">

            <div class="question-meta">
                <span class="difficulty-badge">
                    ${escapeHTML(question.difficulty || "Unknown")}
                </span>

                <span class="type-badge">
                    ${escapeHTML(question.type || "General")}
                </span>
            </div>

            <h2 class="question-title">
                ${escapeHTML(question.question)}
            </h2>

            <div class="choices">
                ${choicesHTML}
            </div>

            <div
                id="feedback"
                class="feedback"
            ></div>

            <button
                id="nextBtn"
                class="next-btn hidden"
                onclick="nextQuestion()"
            >
                ${currentQuestion === questions.length - 1
                    ? "عرض النتيجة"
                    : "السؤال التالي"}
                →
            </button>

        </div>
    `;
}


// =========================================
// اختيار إجابة
// =========================================

async function selectAnswer(selectedAnswer) {
    if (answered) return;

    answered = true;

    const buttons =
        document.querySelectorAll(".choice-btn");

    buttons.forEach(button => {
        button.disabled = true;
    });

    const feedback =
        document.getElementById("feedback");

    try {
        const response = await fetch(window.GENNY_ROUTES.checkAnswer, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question_id: currentQuestion,
                answer: selectedAnswer
            })
        });

        const data = await response.json();

        if (!data.success) {
            feedback.innerHTML = `
                <div class="wrong-message">
                    ❌ ${escapeHTML(data.error || "حدث خطأ.")}
                </div>
            `;

            setGennyMood("sad");
            return;
        }

        if (data.correct) {
            score++;

            buttons[selectedAnswer].classList.add("correct");

            feedback.innerHTML = `
                <div class="correct-message">
                    <strong>✅ إجابة صحيحة! أحسنت!</strong>
                    <p>${escapeHTML(data.explanation)}</p>
                </div>
            `;

            // Little Genny يفرح ويقفز
            setGennyMood("happy");

        } else {
            buttons[selectedAnswer].classList.add("wrong");

            if (
                data.correct_answer >= 0 &&
                data.correct_answer < buttons.length
            ) {
                buttons[data.correct_answer].classList.add("correct");
            }

            feedback.innerHTML = `
                <div class="wrong-message">
                    <strong>❌ إجابة خاطئة!</strong>
                    <p>${escapeHTML(data.explanation)}</p>
                </div>
            `;

            // Little Genny يحزن ويهتز
            setGennyMood("sad");
        }

        document
            .getElementById("nextBtn")
            .classList.remove("hidden");

    } catch (error) {
        console.error("Answer checking error:", error);

        feedback.innerHTML = `
            <div class="wrong-message">
                تعذر التحقق من الإجابة.
            </div>
        `;

        setGennyMood("sad");
    }
}


// =========================================
// Little Genny - المشاعر والحركات
// =========================================

function setGennyMood(mood) {
    const genny = document.getElementById("gennyCharacter");
    const message = document.getElementById("gennyMessage");

    if (!genny || !message) return;

    // إزالة الحالات القديمة
    genny.classList.remove(
        "idle",
        "happy",
        "sad",
        "thinking",
        "shocked"
    );

    // إضافة الحالة الجديدة
    genny.classList.add(mood);

    // الرسائل حسب الشعور
    if (mood === "happy") {
        message.textContent = "رائع! إجابة صحيحة! 🎉";
        message.className = "genny-message happy-message";
    }

    else if (mood === "sad") {
        message.textContent =
            "لا بأس! الخطأ يساعدنا على التعلم 💪";
        message.className = "genny-message sad-message";
    }

    else if (mood === "thinking") {
        message.textContent =
            "دعني أستعد للسؤال التالي... 🤔";
        message.className = "genny-message";
    }

    else if (mood === "shocked") {
        message.textContent =
            "أوه! ماذا حدث؟ 😳";
        message.className = "genny-message sad-message";
    }

    else {
        message.textContent =
            "أنا جاهز! هيا نبدأ 🤓";
        message.className = "genny-message";
    }
}

// =========================================
// الانتقال إلى السؤال التالي
// =========================================

function nextQuestion() {
    currentQuestion++;

    if (currentQuestion >= questions.length) {
        finishQuiz();
        return;
    }

    showQuestion();
}


// =========================================
// إنهاء الاختبار
// =========================================

function finishQuiz() {
    document
        .getElementById("quizContainer")
        .classList.add("hidden");

    document
        .getElementById("resultBox")
        .classList.remove("hidden");

    const scoreText =
        document.getElementById("scoreText");

    const percentage =
        Math.round((score / questions.length) * 100);

    scoreText.textContent =
        `نتيجتك: ${score} / ${questions.length} — ${percentage}%`;

    if (percentage >= 80) {
        setGennyMood("happy");

        document.getElementById("gennyMessage").textContent =
            "ممتاز! أنت عبقري! 🏆";
    }

    else if (percentage >= 50) {
        setGennyMood("happy");

        document.getElementById("gennyMessage").textContent =
            "عمل جيد! واصل التدريب! ⭐";
    }

    else {
        setGennyMood("sad");

        document.getElementById("gennyMessage").textContent =
            "لا تستسلم، المراجعة ستجعلك أفضل! 💪";
    }
}


// =========================================
// إعادة الاختبار
// =========================================

async function restartQuiz() {
    try {
        await fetch(window.GENNY_ROUTES.clearQuiz, {
            method: "POST"
        });
    } catch (error) {
        console.error(error);
    }

    window.location.href = window.GENNY_ROUTES.home;
}


// =========================================
// حماية بسيطة من HTML داخل النصوص
// =========================================

function escapeHTML(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}
