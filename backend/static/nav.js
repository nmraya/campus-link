// Dashboard: load the logged-in user and fill in the page.
fetch("/api/me")
    .then(function (response) {
        if (!response.ok) {
            // Not logged in, so go to the login page
            window.location.href = "/login.html";
            return null;
        }
        return response.json();
    })
    .then(function (user) {
        if (user === null) {
            return;
        }

        document.getElementById("greeting").textContent = "Hi, " + user.username;
        document.getElementById("avatar").textContent = user.username.charAt(0).toUpperCase();
        document.getElementById("p-username").textContent = user.username;
        document.getElementById("p-email").textContent = user.email;
        document.getElementById("p-major").textContent = user.major || "Not added yet";
        document.getElementById("p-year").textContent = user.graduation_year || "Not added yet";

        if (!user.major || !user.graduation_year) {
            document.getElementById("profile-notice").style.display = "block";
        }
    });
