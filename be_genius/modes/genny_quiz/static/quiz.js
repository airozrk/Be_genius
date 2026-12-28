let questions = [];
let currentQuestion = 0;
let score = 0;
let answered = false;


// =========================================
// On quiz page load
// =========================================

document.addEventListener("DOMContentLoaded", () => {
    loadQuiz();
});


// =========================================
// Load questions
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
            showQuizError("This quiz has no questions.");
            setGennyMood("sad");
            return;
        }

        showQuestion();

    } catch (error) {
        console.error("Quiz loading error:", error);

        showQuizError(
            "Couldn't load the quiz. Try going back and creating a new one."
        );

        setGennyMood("sad");
    }
}


// =========================================
// Show an error message
// =========================================

function showQuizError(message) {
    const quizContainer =
        document.getElementById("quizContainer");

    quizContainer.innerHTML = `
        <div class="quiz-error">
            <div class="error-icon">⚠️</div>
            <p>${message}</p>
            <a href="${window.GENNY_ROUTES.home}" class="result-secondary-button">
                Back to home
            </a>
        </div>
    `;
}


// =========================================
// Show the current question
// =========================================

function showQuestion() {
    answered = false;

    const question = questions[currentQuestion];

    const progressText =
        document.getElementById("progressText");

    progressText.textContent =
        `Question ${currentQuestion + 1} of ${questions.length}`;

    // Reset Little Genny to idle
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
                    ? "See results"
                    : "Next question"}
                →
            </button>

        </div>
    `;
}


// =========================================
// Select an answer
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
                    ❌ ${escapeHTML(data.error || "Something went wrong.")}
                </div>
            `;

            setGennyMood("sad");
            return;
        }

        const questionText = questions[currentQuestion].question;
        const sageUrl = window.GENNY_ROUTES.sageExplain
            + "?text=" + encodeURIComponent(questionText);

        if (data.correct) {
            score++;

            buttons[selectedAnswer].classList.add("correct");

            feedback.innerHTML = `
                <div class="correct-message">
                    <strong>✅ Correct! Nice work!</strong>
                    <p>${escapeHTML(data.explanation)}</p>
                </div>
            `;

            // Little Genny is happy and bounces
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
                    <strong>❌ Wrong answer!</strong>
                    <p>${escapeHTML(data.explanation)}</p>
                    <a href="${sageUrl}" class="result-secondary-button" style="display:inline-block; margin-top:10px;">
                        Ask Sage to explain this 🎓
                    </a>
                </div>
            `;

            // Little Genny is sad and shakes
            setGennyMood("sad");
        }

        document
            .getElementById("nextBtn")
            .classList.remove("hidden");

    } catch (error) {
        console.error("Answer checking error:", error);

        feedback.innerHTML = `
            <div class="wrong-message">
                Couldn't check your answer.
            </div>
        `;

        setGennyMood("sad");
    }
}


// =========================================
// Little Genny - moods and animations
// =========================================

function setGennyMood(mood) {
    const genny = document.getElementById("gennyCharacter");
    const message = document.getElementById("gennyMessage");

    if (!genny || !message) return;

    // Remove old mood states
    genny.classList.remove(
        "idle",
        "happy",
        "sad",
        "thinking",
        "shocked"
    );

    // Add the new mood state
    genny.classList.add(mood);

    // Messages per mood
    if (mood === "happy") {
        message.textContent = "Great! That's correct! 🎉";
        message.className = "genny-message happy-message";
    }

    else if (mood === "sad") {
        message.textContent =
            "No worries! Mistakes help us learn 💪";
        message.className = "genny-message sad-message";
    }

    else if (mood === "thinking") {
        message.textContent =
            "Let me get ready for the next question... 🤔";
        message.className = "genny-message";
    }

    else if (mood === "shocked") {
        message.textContent =
            "Oh! What happened? 😳";
        message.className = "genny-message sad-message";
    }

    else {
        message.textContent =
            "I'm ready! Let's start 🤓";
        message.className = "genny-message";
    }
}

// =========================================
// Go to the next question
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
// Finish the quiz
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
        `Your score: ${score} / ${questions.length} — ${percentage}%`;

    if (percentage >= 80) {
        setGennyMood("happy");

        document.getElementById("gennyMessage").textContent =
            "Excellent! You're a genius! 🏆";
    }

    else if (percentage >= 50) {
        setGennyMood("happy");

        document.getElementById("gennyMessage").textContent =
            "Good job! Keep practicing! ⭐";
    }

    else {
        setGennyMood("sad");

        document.getElementById("gennyMessage").textContent =
            "Don't give up, reviewing will make you better! 💪";
    }
}


// =========================================
// Restart the quiz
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
// Basic protection against HTML in text
// =========================================

function escapeHTML(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}
