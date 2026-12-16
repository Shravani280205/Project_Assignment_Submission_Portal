// Check that password and confirm password are the same before submitting.
document.getElementById("registerForm").addEventListener("submit", function(event) {
    var password = document.getElementById("password").value;
    var confirm = document.getElementById("confirm").value;
    var error = document.getElementById("errorText");

    if (password.length < 8) {
        error.textContent = "Password must contain at least 8 characters.";
        event.preventDefault();
    } else if (password !== confirm) {
        error.textContent = "Passwords do not match.";
        event.preventDefault();
    } else {
        error.textContent = "";
    }
});
