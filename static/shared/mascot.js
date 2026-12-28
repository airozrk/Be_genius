// =========================================
// Shared mascot mood system
// Works with the .little-character skeleton (static/shared/character.css)
// Needs two elements on the page:
//   #mascotAvatar   -> gets idle / happy / sad / thinking / shocked
//   #mascotMessage  -> shows the mood's message text
//
// Each page defines its own messages before this file loads:
//   window.MASCOT_MESSAGES = { idle: "...", happy: "...", sad: "...", thinking: "..." };
// =========================================

function setMascotMood(mood, customMessage) {
    const avatar = document.getElementById("mascotAvatar");
    const message = document.getElementById("mascotMessage");

    if (!avatar) return;

    avatar.classList.remove("idle", "happy", "sad", "thinking", "shocked");
    avatar.classList.add(mood);

    if (message) {
        const messages = window.MASCOT_MESSAGES || {};
        message.textContent =
            customMessage || messages[mood] || messages.idle || "";

        message.className = "mascot-message";
        if (mood === "happy") message.classList.add("happy-message");
        if (mood === "sad") message.classList.add("sad-message");
    }
}
