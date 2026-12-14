const $ = id => document.getElementById(id);
const form = $("group-form");
const filters = $("filter-form");
let editingId = null;

async function api(url, method = "GET", body = null) {
    const options = { method };
    if (body !== null) {
        options.headers = { "Content-Type": "application/json" };
        options.body = JSON.stringify(body);
    }
    const response = await fetch(url, options);
    const data = await response.json().catch(() => ({}));
    if (response.status === 401) {
        $("listing-content").hidden = true;
        $("session-status").textContent = "Please log in through CampusLink to continue.";
    }
    if (!response.ok) throw new Error(data.error || "Please log in to continue.");
    return data;
}

// textContent keeps user input from being run as HTML
function add(parent, tag, text) {
    const element = document.createElement(tag);
    element.textContent = text;
    parent.appendChild(element);
    return element;
}

function addButton(parent, text, onClick) {
    const button = add(parent, "button", text);
    button.type = "button";
    button.addEventListener("click", onClick);
}

function resetForm() {
    editingId = null;
    form.reset();
    $("form-heading").textContent = "Create a study group";
    $("save-group").textContent = "Create group";
    $("cancel-edit").hidden = true;
}

function editGroup(group) {
    editingId = group.id;
    for (const field of ["course", "title", "meeting_time", "location", "description"]) {
        form.elements.namedItem(field).value = group[field];
    }
    $("form-heading").textContent = "Edit study group";
    $("save-group").textContent = "Save changes";
    $("cancel-edit").hidden = false;
    form.scrollIntoView({ behavior: "smooth" });
}

async function act(url, method, message) {
    try {
        await api(url, method, {});
        $("status").textContent = message;
    } catch (error) {
        $("status").textContent = error.message;
    }
    await loadGroups();
}

function render(groups) {
    const results = $("listing-results");
    results.replaceChildren();
    if (groups.length === 0) add(results, "p", "No study groups found.");
    for (const group of groups) {
        const card = add(results, "article", "");
        card.className = "member2-card";
        add(card, "h3", `${group.course}: ${group.title}`);
        add(card, "p", `When: ${group.meeting_time}`);
        add(card, "p", `Where: ${group.location}`);
        add(card, "p", group.description).className = "member2-description";
        add(card, "p", `Members (${group.members.length}): ${group.members.join(", ")}`);
        add(card, "p", `Created by ${group.username}`);
        const actions = add(card, "div", "");
        actions.className = "member2-actions";
        const url = `/api/study-groups/${group.id}`;
        if (group.is_owner) {
            addButton(actions, "Edit", () => editGroup(group));
            addButton(actions, "Delete", () => {
                if (!window.confirm("Delete this study group?")) return;
                if (editingId === group.id) resetForm();
                act(url, "DELETE", "Study group deleted.");
            });
        } else if (group.is_member) {
            addButton(actions, "Leave", () => act(`${url}/membership`, "DELETE", "You left the group."));
        } else {
            addButton(actions, "Join", () => act(`${url}/membership`, "POST", "You joined the group."));
        }

        // Only members (other than the owner) can message the organizer
        if (group.is_member && !group.is_owner) {
            addButton(actions, "Message organizer", () => {
            window.location.href = `/messages.html?user_id=${group.user_id}`;
            });
        }
    }
}

async function loadGroups() {
    try {
        const params = new URLSearchParams(new FormData(filters));
        render(await api(`/api/study-groups?${params}`));
    } catch (error) {
        $("status").textContent = error.message;
    }
}

filters.addEventListener("submit", event => {
    event.preventDefault();
    $("status").textContent = "";
    loadGroups();
});
$("clear-filters").addEventListener("click", () => {
    filters.reset();
    loadGroups();
});
$("cancel-edit").addEventListener("click", resetForm);

form.addEventListener("submit", async event => {
    event.preventDefault();
    const editing = editingId !== null;
    const url = editing ? `/api/study-groups/${editingId}` : "/api/study-groups";
    $("save-group").disabled = true;
    try {
        await api(url, editing ? "PUT" : "POST", Object.fromEntries(new FormData(form)));
        resetForm();
        filters.reset();
        $("status").textContent = editing ? "Group updated." : "Group created.";
        await loadGroups();
    } catch (error) {
        $("status").textContent = error.message;
    } finally {
        $("save-group").disabled = false;
    }
});

api("/api/me").then(user => {
    $("session-status").textContent = `Signed in as ${user.username}`;
    $("listing-content").hidden = false;
    return loadGroups();
}).catch(error => {
    $("status").textContent = error.message;
    $("session-status").textContent = "Sign in through CampusLink to use this page.";
});
