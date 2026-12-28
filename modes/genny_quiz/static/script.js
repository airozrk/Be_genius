// =========================================
// Generate the quiz
// =========================================

async function generateQuiz() {
    const lessonElement = document.getElementById("lesson");
    const generateBtn = document.getElementById("generateBtn");
    const premiumCodeElement = document.getElementById("premiumCode");

    const lesson = lessonElement.value.trim();
    const premiumCode = premiumCodeElement
        ? premiumCodeElement.value.trim()
        : "";

    if (!lesson) {
        alert("Please enter your lesson text first.");
        return;
    }

    // Trial Premium code
    const isPremium = premiumCode === "genny_vip_53";

    generateBtn.disabled = true;
    generateBtn.classList.add("loading");
    generateBtn.innerHTML = `
        <span>Generating questions...</span>
        <span class="loading-spinner">⏳</span>
    `;

    try {
        const response = await fetch(window.GENNY_ROUTES.generate, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                lesson: lesson,
                premium: isPremium,
                focus_types: window.GENNY_FOCUS_TYPES || []
            })
        });

        const data = await response.json();

        if (!data.success) {
            alert(data.error || "Something went wrong while generating the questions.");
            return;
        }

        // Go to the quiz page
        window.location.href = data.redirect;

    } catch (error) {
        console.error("Generation error:", error);

        alert(
            "Couldn't reach the server. "
            + "Make sure Flask is running."
        );

    } finally {
        generateBtn.disabled = false;
        generateBtn.classList.remove("loading");

        generateBtn.innerHTML = `
            <span>Generate quiz</span>
            <span>✨</span>
        `;
    }
}


// =========================================
// Select a Premium plan
// =========================================

function selectPlan(plan) {
    const activationBox = document.querySelector(
        ".premium-activation-box"
    );

    if (activationBox) {
        activationBox.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    }

    const message = document.getElementById("activationMessage");

    if (!message) return;

    if (plan === "free") {
        message.textContent = "You're currently on the Free plan.";
        message.className = "activation-info";
    }

    if (plan === "premium") {
        message.textContent =
            "To try it out, enter your Premium code below.";
        message.className = "activation-info";
    }

    if (plan === "pro") {
        message.textContent =
            "The Pro plan will be available once payments are added.";
        message.className = "activation-info";
    }

    if (plan === "lifetime") {
        message.textContent =
            "The Lifetime plan will be available once payments are added.";
        message.className = "activation-info";
    }
}


// =========================================
// Activate Premium with a code
// =========================================

function activatePremium() {
    const activationCodeElement =
        document.getElementById("activationCode");

    const premiumCodeElement =
        document.getElementById("premiumCode");

    const message =
        document.getElementById("activationMessage");

    if (!activationCodeElement || !message) return;

    const code = activationCodeElement.value.trim();

    if (code === "genny_vip_53") {
        message.textContent =
            "✅ Premium activated for this trial!";

        message.className = "activation-success";

        if (premiumCodeElement) {
            premiumCodeElement.value = code;
        }

        const currentPlan =
            document.getElementById("currentPlan");

        if (currentPlan) {
            currentPlan.textContent = "Premium";
            currentPlan.classList.add("premium-active");
        }

    } else {
        message.textContent =
            "❌ Invalid code.";

        message.className = "activation-error";
    }
}
