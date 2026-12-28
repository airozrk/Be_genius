// =========================================
// توليد الاختبار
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
        alert("يرجى إدخال نص الدرس أولًا.");
        return;
    }

    // كود Premium التجريبي
    const isPremium = premiumCode === "genny_vip_53";

    generateBtn.disabled = true;
    generateBtn.classList.add("loading");
    generateBtn.innerHTML = `
        <span>جاري إنشاء الأسئلة...</span>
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
                premium: isPremium
            })
        });

        const data = await response.json();

        if (!data.success) {
            alert(data.error || "حدث خطأ أثناء إنشاء الأسئلة.");
            return;
        }

        // الانتقال إلى صفحة الاختبار فقط
        window.location.href = data.redirect;

    } catch (error) {
        console.error("Generation error:", error);

        alert(
            "تعذر الاتصال بالخادم. "
            + "تأكد أن Flask يعمل."
        );

    } finally {
        generateBtn.disabled = false;
        generateBtn.classList.remove("loading");

        generateBtn.innerHTML = `
            <span>توليد الأسئلة</span>
            <span>✨</span>
        `;
    }
}


// =========================================
// اختيار خطة Premium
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
        message.textContent = "أنت تستخدم الخطة المجانية حاليًا.";
        message.className = "activation-info";
    }

    if (plan === "premium") {
        message.textContent =
            "للتجربة، أدخل كود Premium في الأسفل.";
        message.className = "activation-info";
    }

    if (plan === "pro") {
        message.textContent =
            "خطة Pro ستكون متاحة بعد إضافة نظام الدفع.";
        message.className = "activation-info";
    }

    if (plan === "lifetime") {
        message.textContent =
            "خطة Lifetime ستكون متاحة بعد إضافة نظام الدفع.";
        message.className = "activation-info";
    }
}


// =========================================
// تفعيل Premium بالكود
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
            "✅ تم تفعيل Premium تجريبيًا بنجاح!";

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
            "❌ الكود غير صحيح.";

        message.className = "activation-error";
    }
}
