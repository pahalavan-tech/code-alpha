// Language Translation Tool - Frontend Logic
// Handles user interactions, sends translation requests to Flask,
// and updates the UI with the translated text or error messages.

// Select DOM elements
const sourceLangSelect = document.getElementById("sourceLang");
const targetLangSelect = document.getElementById("targetLang");
const sourceTextInput = document.getElementById("sourceText");
const translatedOutput = document.getElementById("translatedText");
const charCountDisplay = document.getElementById("charCount");

const translateBtn = document.getElementById("translateBtn");
const copyBtn = document.getElementById("copyBtn");
const clearBtn = document.getElementById("clearBtn");
const swapBtn = document.getElementById("swapBtn");

const loadingMessage = document.getElementById("loadingMessage");
const errorMessage = document.getElementById("errorMessage");
const statusMessage = document.getElementById("statusMessage");

// Track whether the output box currently holds a real translation
let currentTranslation = "";
const DEFAULT_PLACEHOLDER = "Your translation will appear here...";

// Update the character counter whenever the user types
function updateCharCount() {
    const length = sourceTextInput.value.length;
    charCountDisplay.textContent = `${length} / 500`;
}

// Hide all feedback banners before showing a new one
function hideFeedback() {
    loadingMessage.classList.add("hidden");
    errorMessage.classList.add("hidden");
    statusMessage.classList.add("hidden");
    errorMessage.textContent = "";
    statusMessage.textContent = "";
}

function showError(message) {
    hideFeedback();
    errorMessage.textContent = message;
    errorMessage.classList.remove("hidden");
}

function showStatus(message) {
    hideFeedback();
    statusMessage.textContent = message;
    statusMessage.classList.remove("hidden");
}

function setLoading(isLoading) {
    if (isLoading) {
        hideFeedback();
        loadingMessage.classList.remove("hidden");
        translateBtn.disabled = true;
    } else {
        loadingMessage.classList.add("hidden");
        translateBtn.disabled = false;
    }
}

// Display the translated result in the output section
function setOutputText(text) {
    currentTranslation = text;
    if (text) {
        translatedOutput.textContent = text;
        translatedOutput.classList.remove("placeholder");
    } else {
        translatedOutput.textContent = DEFAULT_PLACEHOLDER;
        translatedOutput.classList.add("placeholder");
    }
}

// Call the Flask /translate endpoint
async function handleTranslate() {
    const text = sourceTextInput.value.trim();
    const sourceLang = sourceLangSelect.value;
    const targetLang = targetLangSelect.value;

    // Prevent translation if input is empty
    if (!text) {
        showError("Please enter some text before clicking Translate.");
        sourceTextInput.focus();
        return;
    }

    // Prevent translation when both dropdowns match
    if (sourceLang === targetLang) {
        showError("Source and target languages cannot be the same.");
        return;
    }

    setLoading(true);

    try {
        const response = await fetch("/translate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                text: text,
                source_lang: sourceLang,
                target_lang: targetLang,
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            showError(data.error || "Translation failed. Please try again.");
            return;
        }

        setOutputText(data.translated_text);
    } catch (error) {
        showError("Could not reach the server. Make sure the Flask app is running.");
    } finally {
        setLoading(false);
    }
}

// Swap the selected source and target languages (and text if already translated)
function handleSwapLanguages() {
    const tempLang = sourceLangSelect.value;
    sourceLangSelect.value = targetLangSelect.value;
    targetLangSelect.value = tempLang;

    // If a translation exists, move it into the input box so the user can reverse-translate
    if (currentTranslation) {
        const previousSource = sourceTextInput.value;
        sourceTextInput.value = currentTranslation.slice(0, 500);
        updateCharCount();
        setOutputText(previousSource.trim());
    }

    hideFeedback();
}

// Copy the translated text to the user's clipboard
async function handleCopyTranslation() {
    if (!currentTranslation) {
        showError("There is no translated text to copy yet.");
        return;
    }

    try {
        await navigator.clipboard.writeText(currentTranslation);
        showStatus("Translation copied to clipboard!");
    } catch (error) {
        // Fallback method for older browsers or non-HTTPS contexts
        const tempInput = document.createElement("textarea");
        tempInput.value = currentTranslation;
        document.body.appendChild(tempInput);
        tempInput.select();
        document.execCommand("copy");
        document.body.removeChild(tempInput);
        showStatus("Translation copied to clipboard!");
    }
}

// Clear input text, output text, and feedback messages
function handleClear() {
    sourceTextInput.value = "";
    updateCharCount();
    setOutputText("");
    hideFeedback();
    sourceTextInput.focus();
}

// Attach event listeners
sourceTextInput.addEventListener("input", updateCharCount);
translateBtn.addEventListener("click", handleTranslate);
swapBtn.addEventListener("click", handleSwapLanguages);
copyBtn.addEventListener("click", handleCopyTranslation);
clearBtn.addEventListener("click", handleClear);

// Initialize counter on page load
updateCharCount();
