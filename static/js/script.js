
// Copy generated text to clipboard
function copyText(elementId) {
    const element = document.getElementById(elementId);

    if (!element) {
        return;
    }

    const text = element.innerText;

    navigator.clipboard.writeText(text)
        .then(() => {
            alert("Copied successfully!");
        })
        .catch(() => {
            alert("Copy failed. Please copy manually.");
        });
}


// Set today's date automatically
document.addEventListener("DOMContentLoaded", function () {

    const dateInput = document.getElementById("transactionDate");

    if (dateInput) {
        const today = new Date();

        const localDate = new Date(
            today.getTime() - today.getTimezoneOffset() * 60000
        ).toISOString().split("T")[0];

        if (!dateInput.value) {
            dateInput.value = localDate;
        }

        dateInput.max = localDate;
    }

});
