let currentUser = null;
let selectedUser = null;
let users = [];

const inbox = document.getElementById("inbox");
const userList = document.getElementById("user-list");
const userSearch = document.getElementById("user-search");
const messageList = document.getElementById("message-list");
const messageForm = document.getElementById("message-form");
const messageInput = document.getElementById("message-input");
const chatTitle = document.getElementById("chat-title");


// Retrieve information from the backend
async function getData(url){
    const response = await fetch(url);

    if(response.status === 401){
        window.location.href = "/login.html";
        throw new Error("Unauthorized");
    }

    if(!response.ok){
        throw new Error("Request failed");
    }

    return response.json();
}


// Retrieve available users
async function loadUsers(){
    users = await getData("/api/messages/users");
    displayUsers();
}


// Display and filter available users
function displayUsers(){
    userList.replaceChildren();

    const search = userSearch.value.toLowerCase();

    users.forEach(function(user){
        if(!user.username.toLowerCase().includes(search)){
            return;
        }

        const button = document.createElement("button");

        button.className = "conversation-item";
        button.textContent = user.username;

        button.addEventListener("click", function(){
            openConversation(user.id, user.username);
        });

        userList.appendChild(button);
    });
}


userSearch.addEventListener("input", displayUsers);


// Retrieve existing conversations
async function loadInbox(){
    const conversations = await getData("/api/messages/inbox");

    inbox.replaceChildren();

    if(conversations.length === 0){
        inbox.textContent = "No conversations yet.";
        return;
    }

    conversations.forEach(function(conversation){
        const button = document.createElement("button");

        button.className = "conversation-item";

        button.textContent =
            conversation.username + ": " +
            conversation.last_message;

        if(conversation.unread_count > 0){
            button.textContent +=
                " (" + conversation.unread_count + " unread)";

            button.style.fontWeight = "bold";
        }

        button.addEventListener("click", function(){
            openConversation(
                conversation.user_id,
                conversation.username
            );
        });

        inbox.appendChild(button);
    });
}


// Open a conversation
async function openConversation(userId, username){
    selectedUser = userId;

    chatTitle.textContent = username;
    messageForm.hidden = false;

    messageList.replaceChildren();

    try{
        await loadMessages(true);
        await loadInbox();
    }
    catch(error){
        console.error(error);
    }
}


// Retrieve messages in the selected conversation
async function loadMessages(forceScroll = false){
    if(selectedUser === null){
        return;
    }

    const conversationId = selectedUser;

    const messages = await getData(
        "/api/messages/" + conversationId
    );

    if(selectedUser !== conversationId){
        return;
    }

    const nearBottom =
        messageList.scrollHeight -
        messageList.scrollTop -
        messageList.clientHeight < 60;

    messageList.replaceChildren();

    messages.forEach(function(message){
        const bubble = document.createElement("div");

        bubble.className = "message";

        if(message.sender_id === currentUser.id){
            bubble.classList.add("sent");
        }
        else{
            bubble.classList.add("received");
        }

        bubble.textContent = message.content;

        messageList.appendChild(bubble);
    });

    if(forceScroll || nearBottom){
        messageList.scrollTop = messageList.scrollHeight;
    }
}


// Send a message
messageForm.addEventListener("submit", async function(event){
    event.preventDefault();

    const content = messageInput.value.trim();

    if(!content || selectedUser === null){
        return;
    }

    const sendButton = messageForm.querySelector("button");
    sendButton.disabled = true;

    try{
        const response = await fetch("/api/messages", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                receiver_id: selectedUser,
                content: content
            })
        });

        if(response.ok){
            messageInput.value = "";

            await loadMessages(true);
            await loadInbox();
        }
        else{
            const data = await response.json();
            alert(data.error);
        }
    }
    catch(error){
        alert("Unable to send message.");
    }
    finally{
        sendButton.disabled = false;
    }
});


// Initialize messaging page
async function initialize(){
    try{
        currentUser = await getData("/api/me");

        await loadUsers();
        await loadInbox();

        const params = new URLSearchParams(
            window.location.search
        );

        const recipientId = Number(params.get("user_id"));

        const recipient = users.find(function(user){
            return user.id === recipientId;
        });

        if(recipient){
            await openConversation(
                recipient.id,
                recipient.username
            );
        }

        // Automatically refresh every five seconds
        setInterval(async function(){
            try{
                await loadMessages();
                await loadInbox();
            }
            catch(error){
                console.error(error);
            }
        }, 5000);
    }
    catch(error){
        console.error(error);
    }
}

initialize();