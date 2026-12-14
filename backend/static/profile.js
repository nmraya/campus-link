fetch("/api/me",//need to retrieve user's existing info and automatically fill form
//uses GET as default fetch() function
)

.then(function(response){
    if(response.ok){
        return response.json()//returns Python endpoint which includes
        //user username, email, major, grad year, etc
        //1. JS sends request, 
        //2.Flask backend retrieves logged in user's ID and finds their info in db
        //3.Flask sends HTTP response
        //4. JS receives that response 
    }
    else{
        window.location.href = "/login.html"
        return null;
    }
    //receives HTTP response and see if request succeeded, JSON body -> JS object
})

.then(function(user){//user comes from data obtained from previous HHTP response
                    //can call it anything
    //Receives JS object, fills HTML form using user existing info
    if(user === null){
        return;
    }
    const major = user.major ?? "";
    const graduation_year = user.graduation_year ?? "";
    document.getElementById("username").value = user.username;
    document.getElementById("major").value = major;
    document.getElementById("graduation_year").value = graduation_year;


})

const profileChangeForm = document.getElementById("profile-change-form")
profileChangeForm.addEventListener("submit", function(event){
    event.preventDefault();
    const username = document.getElementById("username").value;
    const major = document.getElementById("major").value;
    let graduation_year = document.getElementById("graduation_year").value;

    if(graduation_year !==""){
        graduation_year = Number(graduation_year);
    }

    const profileData = {
        username: username,
        major:major
    };

    if(graduation_year !==""){
        profileData.graduation_year = graduation_year;
    }

    fetch("/api/me",{
        method: "PATCH",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(profileData)



    })

    .then(function(response){
        if(response.ok){
            window.location.href = "/dashboard.html";
        }
        else{
            response.json().then(function(data){
                alert(data.error || data.message || "Unable to update profile.");
            })
        }
    })



})

document.getElementById("logout-btn").addEventListener("click", async () =>{
     try {
        const response = await fetch("/api/logout", {
            method: "POST"
        });

        if (response.ok) {
            window.location.replace("/login.html");
        } else {
            alert("Unable to log out.");
        }
    } catch (error) {
        alert("Something went wrong. Please try again.");
    }
});

const passwordForm = document.getElementById("password-change-form");
passwordForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const status = document.getElementById("password-status");
    const current_password = document.getElementById("current_password").value;
    const new_password = document.getElementById("new_password").value;

    if (new_password !== document.getElementById("confirm_password").value) {
        status.textContent = "New passwords do not match.";
        return;
    }

    try {
        const response = await fetch("/api/me/password", {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ current_password, new_password })
        });
        const data = await response.json();
        status.textContent = data.message || data.error || "Unable to change password.";
        if (response.ok) {
            passwordForm.reset();
        }
    } catch (error) {
        status.textContent = "Something went wrong. Please try again.";
    }
});
