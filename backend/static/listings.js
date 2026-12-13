function startListings(config){
    const form = document.getElementById("listing-form");
    const filters = document.getElementById("filter-form");
    const results = document.getElementById("listing-results");
    const status = document.getElementById("status");
    const sessionStatus = document.getElementById("session-status");
    const content = document.getElementById("listing-content");
    const heading = document.getElementById("form-heading");
    const save = document.getElementById("save-listing");
    const cancel = document.getElementById("cancel-edit");
    let editingId = null;

    async function api(url, method = "GET", body = null){
        const options = {method: method};
        if (body !== null){
            options.headers = {"content-Type": "application/json"};
            options.body = JSON.stringify(body);
        }
        const response = await fetch(url, options);
        const data = await response.json().catch(() => ({}));
        if (response.status === 401){
            content.hidden = true;
            sessionStatus.textContent = "Please log in through CampusLink to continue.";
        }
        if (!response.ok){
            throw new Error(data.error || data.message || `Request failed (${response.status})`);
        }
        return data;
    }
    function addText(parent, tag, text){
        const element = document.createElement(tag);
        element.textContent = text;
        parent.appendChild(element);
        return element;
    }
    function resetForm(){
        editingId = null;
        form.reset();
        heading.textContent = config.createHeading;
        save.textContent = "Create listing";
        cancel.hidden = true;
    }
    function editListing(item){
        editingId = item.id;
        for (const field of config.fields){
            form.nextElementSibling.namedItem(field).value = item[field];
        }
        heading.textContent = "Edit listing";
        save.textContent = "Save changes";
        cancel.hidden = false;
        form.scrollIntoView({behavior: "smooth", block: "start"});
    }
    async function deleteListing(item){
        if (!window.confirm("Delete this listing?")) return;
        try{
            await api(`${config.endpoint}/${item.id}`, "DELETE", {});
            if(editingId === item.id) resetForm();
            status.textContent = "Listing deleted.";
            await loadListings();
        }catch (error){
            status.textContent = error.message;
        }
    }
    function renderListings(items){
        results.replaceChildren();
        if(items.length === 0){
            addText(results, "p", "No listings match your search.");
            return;
        }
        for (const item of items){
            const card = document.createElement("article");
            card.className = "member2-card";
            addText(card, "h3", config.title(item));
            for(const line of config.details(item)){
                addText(card, "p", line);
            }
            const description = addText(card, "p", item.description);
            description.className = "member2-description";
            addText(card, "p", `Posted by ${item.username}`);
            if (item.is_owner){
                const actions = document.createElement("div");
                actions.className = "member2-actions";

                const edit = addText(actions, "button", "Edit");
                edit.type = "button";
                edit.addEventListener("click", () => editListing(item));
                
                const remove = addText(actions, "button", "Delete");
                remove.type = "button";
                remove.addEventListener("click", () => deleteListing(item));

                card.appendChild(actions);
            }
            results.appendChild(card);
        }
    }
    async function loadListings(){
        const params = new URLSearchParams();
        for (const [key, value] of new FormData(filters)) {
            if (value !== "") params.set(key, value);
        }
        try {
            const items = await api(`${config.endpoint}?${params.toString()}`);
            renderListings(items);
        } catch (error){
            status.textContent = error.message;
        }
    }
    filters.addEventListener("submit", event => {
        event.preventDefault();
        status.textContent = "";
        loadListings();
    });
    document.getElementById("clear-filters").addEventListener("click", () => {
        filters.reset();
        status.textContent = "";
        loadListings();
    });
    cancel.addEventListener("click", resetForm);

    form.addEventListener("submit", async event => {
        event.preventDefault();
        const data = Object.fromEntries(new FormData(form));
        if (config.fields.includes("rent")){
            data.rent = Number(data.rent);
        }
        const isEditing = editingId !== null;
        const url = isEditing ? `${config.endpoint}/${editingId}` : config.endpoint;
        save.disabled = true;

        try{
            await api(url, isEditing ? "PUT" : "POST", data);
            resetForm();
            filters.reset();
            status.textContent = isEditing ? "Listening updated." : "Listening created.";
            await loadListings();
        }catch(error){
            status.textContent = error.message;
        }finally{
            save.disabled = false;
        }
    });
    async function init(){
        try{
            const user = await api("/api/me");
            sessionStatus.textContent = `Singed in as ${user.username}`;
            content.hidden = false;
            await loadListings();
        }catch(error){
            status.textContent = error.message;
            sessionStatus.textContent = "sign in through CampusLink to use this page.";
        }
    }
    init();
}