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

    const createPanel = document.getElementById("create-panel");
    const toggleCreate = document.getElementById("toggle-create");

    const createButtonText = toggleCreate
        ? toggleCreate.textContent.trim()
        : "";

    const isRoommatePage = config.endpoint === "/api/roommates";

    let editingId = null;

    // Open or close the creation form
    if(toggleCreate && createPanel){
        toggleCreate.addEventListener("click", () => {
            if(!createPanel.hidden){
                resetForm();
            }else{
                createPanel.hidden = false;
                toggleCreate.textContent = "Close form";

                createPanel.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }
        });
    }

    // Make API requests
    async function api(url, method = "GET", body = null){
        const options = {
            method: method
        };

        if(body !== null){
            options.headers = {
                "Content-Type": "application/json"
            };

            options.body = JSON.stringify(body);
        }

        const response = await fetch(url, options);
        const data = await response.json().catch(() => ({}));

        if(response.status === 401){
            content.hidden = true;
            sessionStatus.textContent =
                "Please log in through CampusLink to continue.";
        }

        if(!response.ok){
            throw new Error(
                data.error ||
                data.message ||
                `Request failed (${response.status})`
            );
        }

        return data;
    }

    // Safely create HTML elements
    function addText(parent, tag, text){
        const element = document.createElement(tag);

        element.textContent = text;
        parent.appendChild(element);

        return element;
    }

    // Reset the listing form
    function resetForm(){
        editingId = null;

        form.reset();

        heading.textContent = config.createHeading;

        save.textContent = isRoommatePage
            ? "Create profile"
            : "Create listing";

        cancel.hidden = true;

        if(createPanel && toggleCreate){
            createPanel.hidden = true;
            toggleCreate.textContent = createButtonText;
        }
    }

    // Edit an existing listing
    function editListing(item){
        editingId = item.id;

        if(createPanel && toggleCreate){
            createPanel.hidden = false;
            toggleCreate.textContent = "Close form";
        }

        for(const field of config.fields){
            form.elements.namedItem(field).value =
                item[field] ?? "";
        }
        form.dispatchEvent(new Event("listing:edit"));

        heading.textContent = isRoommatePage
            ? "Edit roommate profile"
            : "Edit listing";

        save.textContent = "Save changes";
        cancel.hidden = false;

        form.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }

    // Delete an existing listing
    async function deleteListing(item){
        const confirmation = isRoommatePage
            ? "Delete this roommate profile?"
            : "Delete this listing?";

        if(!window.confirm(confirmation)){
            return;
        }

        try{
            await api(
                `${config.endpoint}/${item.id}`,
                "DELETE",
                {}
            );

            if(editingId === item.id){
                resetForm();
            }

            status.textContent = isRoommatePage
                ? "Roommate profile deleted."
                : "Listing deleted.";

            await loadListings();
        }
        catch(error){
            status.textContent = error.message;
        }
    }

    // Display listing cards
    function renderListings(items){
        results.replaceChildren();

        if(items.length === 0){
            const empty = addText(
                results,
                "p",
                isRoommatePage
                    ? "No roommate profiles match your search."
                    : "No listings match your search."
            );

            empty.className = "empty-listings";

            return;
        }

        for(const item of items){
            const card = document.createElement("article");

            card.className = "member2-card";

            addText(card, "h3", config.title(item));

            // Display additional roommate compatibility information
            if(typeof config.renderExtra === "function"){
                config.renderExtra(card, item);
            }

            for(const line of config.details(item)){
                addText(card, "p", line);
            }

            const description = addText(
                card,
                "p",
                item.description
            );

            description.className = "member2-description";

            const isDirectory =
                config.endpoint === "/api/clubs" &&
                item.username === "CampusLink Directory";

            // Roommate profiles already display the student's username
            if(!isRoommatePage){
                const owner = addText(
                    card,
                    "p",
                    isDirectory
                        ? "Unofficial directory listing"
                        : `Posted by ${item.username}`
                );

                owner.className = "listing-owner";
            }

            const actions = document.createElement("div");

            actions.className = "member2-actions";

            // Owners can edit or delete their listings
            if(isRoommatePage && item.is_owner){
                const edit = addText(
                    actions,
                    "button",
                    "Edit"
                );

                edit.type = "button";

                edit.addEventListener("click", () => {
                    editListing(item);
                });

                const remove = addText(
                    actions,
                    "button",
                    "Delete"
                );

                remove.type = "button";

                remove.addEventListener("click", () => {
                    deleteListing(item);
                });
            }

            // Directory clubs link to their CatLife page
            else if(isDirectory){
                const link = addText(
                    actions,
                    "a",
                    "View on CatLife"
                );

                link.href =
                    "https://ucmerced.presence.io/organizations";

                try{
                    const url = new URL(item.contact);

                    if(
                        url.protocol === "https:" &&
                        url.hostname === "ucmerced.presence.io"
                    ){
                        link.href = url.href;
                    }
                }
                catch(error){
                    // Use the main CatLife directory as a fallback
                }

                link.className = "button";
                link.target = "_blank";
                link.rel = "noopener noreferrer";
            }

            // Message a roommate or listing owner
            else if(Number.isInteger(item.user_id)){
                const contact = addText(
                    actions,
                    "button",
                    isRoommatePage
                        ? "Message roommate"
                        : "Message listing owner"
                );

                contact.type = "button";
                contact.className = "listing-contact";

                contact.addEventListener("click", () => {
                    window.location.href =
                        `/messages.html?user_id=${item.user_id}`;
                });
            }

            card.appendChild(actions);
            results.appendChild(card);
        }
    }

    // Retrieve listings with search filters
    async function loadListings(){
        const params = new URLSearchParams();

        for(const [key, value] of new FormData(filters)){
            if(value !== ""){
                params.set(key, value);
            }
        }

        try{
            const items = await api(
                `${config.endpoint}?${params.toString()}`
            );

            renderListings(items);
        }
        catch(error){
            status.textContent = error.message;
        }
    }

    // Apply search filters
    filters.addEventListener("submit", event => {
        event.preventDefault();

        status.textContent = "";

        loadListings();
    });

    // Clear search filters
    document.getElementById("clear-filters")
        .addEventListener("click", () => {
            filters.reset();

            status.textContent = "";

            loadListings();
        });

    if(cancel){
    cancel.addEventListener("click", resetForm);
    }

    // Create or update a listing
    form?.addEventListener("submit", async event => {
        event.preventDefault();

        const data = Object.fromEntries(new FormData(form));

        if(config.fields.includes("rent")){
            data.rent = Number(data.rent);
        }

        const isEditing = editingId !== null;

        const url = isEditing
            ? `${config.endpoint}/${editingId}`
            : config.endpoint;

        save.disabled = true;

        try{
            await api(
                url,
                isEditing ? "PUT" : "POST",
                data
            );

            resetForm();
            filters.reset();

            if(isRoommatePage){
                status.textContent = isEditing
                    ? "Roommate profile updated."
                    : "Roommate profile created.";
            }else{
                status.textContent = isEditing
                    ? "Listing updated."
                    : "Listing created.";
            }

            await loadListings();
        }
        catch(error){
            status.textContent = error.message;
        }
        finally{
            save.disabled = false;
        }
    });

    // Initialize the page
    async function init(){
        try{
            const user = await api("/api/me");

            sessionStatus.textContent =
                `Signed in as ${user.username}`;

            content.hidden = false;

            await loadListings();
        }
        catch(error){
            status.textContent = error.message;

            sessionStatus.textContent =
                "Sign in through CampusLink to use this page.";
        }
    }

    init();
}