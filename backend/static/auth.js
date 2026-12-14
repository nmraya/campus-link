const loginForm = document.getElementById("login-form");
//document = HTML page
//getElementby(...) = finds HTML element with that ID
//we are grabbing entire form containing username, password, and the button submit
if(loginForm){
    loginForm.addEventListener("submit", function(event){
        event.preventDefault();
        const username = document.getElementById("username").value;
        const password = document.getElementById("password").value;

        fetch("/api/login",{//sends a request to Flask endpoint in our Python file
            method: "POST",//specifies method
            headers: {
                "Content-Type": "application/json"//tells Flask we're sending JSON
            },
            body: JSON.stringify({//converts JS object to JSON string
                username: username,
                password: password
            })
        })

        .then(function(response){//runs once Flask returns response
            if(response.ok){//checks if HTTP status code success (200-299)
                window.location.href = "/dashboard.html";//redirect to dashboard
            }else{
                alert("Invalid username or password");//display popup if failed login
            }
        })
    });
}

const registerForm =document.getElementById("register-form");
if(registerForm){
    registerForm.addEventListener("submit", function(event){
        event.preventDefault();
        const username = document.getElementById("username").value;
        const email = document.getElementById("email").value;
        const confirmemail = document.getElementById("confirm-email").value;
        const password = document.getElementById("password").value;

        if (email !== confirmemail){
            alert("Emails do not match");
            return;
        }

        fetch("/api/register",{
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                username: username,
                email: email,
                password: password
            })
        })

        .then(function(response){//runs once Flask returns response
            if(response.ok){//checks if HTTP status code success (200-299)
                window.location.href = "/login.html";//redirect to dashboard
            }else{
                response.json().then(function(data){//display popup if failed registration
                    alert(data.error);
                });
            }
        })



    })



}
