
const roommateForm = document.getElementById("listing-form");

const listingType =
    roommateForm.elements.namedItem("listing_type");

const locationInput =
    roommateForm.elements.namedItem("location");

const arrangementInput =
    roommateForm.elements.namedItem("housing_arrangement");

const locationPreference =
    document.getElementById("location-preference");


// Dynamically update housing fields
function updateHousingFields(){

    const seekingRoommate =
        listingType.value === "Seeking a roommate";

    // Only show location preferences when seeking housing
    document.getElementById("location-preference-field").hidden =
        seekingRoommate;

    const showLocation =
        seekingRoommate ||
        locationPreference.value === "specific";

    document.getElementById("location-field").hidden =
        !showLocation;

    locationInput.required = showLocation;
    locationInput.disabled = !showLocation;

    // Update location label
    document.getElementById("location-label").textContent =
        seekingRoommate
            ? "Housing location"
            : "Preferred location";

    // Update monthly cost label
    document.getElementById("rent-label").textContent =
        seekingRoommate
            ? "Monthly rent per person ($)"
            : "Monthly budget ($)";

    // Update move-in date label
    document.getElementById("move-in-label").textContent =
        seekingRoommate
            ? "Available move-in date"
            : "Preferred move-in date";

    // Update housing arrangement label
    document.getElementById("arrangement-label").textContent =
        seekingRoommate
            ? "Current household arrangement"
            : "Preferred housing arrangement";

    // No preference is only applicable when seeking housing
    const noPreference = Array.from(arrangementInput.options)
        .find(option => option.value === "No preference");

    noPreference.disabled = seekingRoommate;

    if(
        seekingRoommate &&
        arrangementInput.value === "No preference"
    ){
        arrangementInput.value = "Not specified";
    }
}


// Update fields when housing situation changes
listingType.addEventListener(
    "change",
    updateHousingFields
);


// Update fields when location preference changes
locationPreference.addEventListener(
    "change",
    updateHousingFields
);


// Restore default fields when the form is reset
roommateForm.addEventListener("reset", () => {
    setTimeout(updateHousingFields, 0);
});


// Restore the correct fields when editing a profile
roommateForm.addEventListener("listing:edit", () => {

    locationPreference.value = locationInput.value.trim()
        ? "specific"
        : "flexible";

    updateHousingFields();
});


// Initialize housing fields
updateHousingFields();


startListings({
    endpoint: "/api/roommates",

    createHeading: "Create a roommate profile",

    fields: [
        "title",
        "description",
        "interests",
        "sleep_schedule",
        "cleanliness",
        "noise_preference",
        "guest_preference",
        "listing_type",
        "housing_arrangement",
        "location",
        "rent",
        "move_in_date"
    ],

    title: item => item.title,

    details: item => [

        item.listing_type,

        item.listing_type === "Seeking a roommate"
            ? `Housing location: ${item.location || "Not specified"}`
            : `Preferred location: ${item.location || "Flexible"}`,

        item.listing_type === "Seeking a roommate"
            ? `Monthly rent per person: $${item.rent.toLocaleString("en-US")}`
            : `Monthly budget: $${item.rent.toLocaleString("en-US")}`,

        item.listing_type === "Seeking a roommate"
            ? `Household arrangement: ${item.housing_arrangement || "Not specified"}`
            : `Preferred arrangement: ${item.housing_arrangement || "Not specified"}`
    ],

    renderExtra: (card, item) => {

        function add(parent, tag, text, className){
            const element = document.createElement(tag);

            element.textContent = text;

            if(className){
                element.className = className;
            }

            parent.appendChild(element);

            return element;
        }

        // Student information
        const student = document.createElement("div");
        student.className = "roommate-student";

        add(student, "strong", item.username);

        const academicInfo = [
            item.major,
            item.graduation_year
                ? `Class of ${item.graduation_year}`
                : null
        ].filter(Boolean).join(" · ");

        if(academicInfo){
            add(student, "p", academicInfo, "roommate-academic");
        }

        card.appendChild(student);

        // Compatibility score
        if(item.is_owner){
            add(
                card,
                "div",
                "Your roommate profile",
                "roommate-own-profile"
            );
        }
        else if(Number.isFinite(item.compatibility)){
            const match = document.createElement("div");
            match.className = "roommate-match";

            add(
                match,
                "strong",
                `${item.compatibility}% compatibility`
            );

            const track = document.createElement("div");
            track.className = "roommate-match-track";

            const fill = document.createElement("div");
            fill.className = "roommate-match-fill";

            fill.style.width =
                `${Math.max(0, Math.min(100, item.compatibility))}%`;

            track.appendChild(fill);
            match.appendChild(track);
            card.appendChild(match);
        }
        else{
            add(
                card,
                "p",
                "Compatibility score unavailable.",
                "roommate-academic"
            );
        }

        // Interest tags
        add(card, "h4", "Interests");

        const tags = document.createElement("div");
        tags.className = "roommate-tags";

        const interests = (item.interests || "")
            .split(",")
            .map(interest => interest.trim())
            .filter(Boolean);

        const shared = new Set(
            (item.shared_interests || [])
                .map(interest => interest.toLowerCase())
        );

        for(const interest of interests){
            const isShared = shared.has(
                interest.toLowerCase()
            );

            add(
                tags,
                "span",
                isShared ? `✓ ${interest}` : interest,
                isShared
                    ? "roommate-tag shared-interest"
                    : "roommate-tag"
            );
        }

        if(interests.length === 0){
            add(tags, "span", "Not specified");
        }

        card.appendChild(tags);

        // Shared interests
        if(shared.size > 0){
            add(
                card,
                "p",
                `${shared.size} shared interest${shared.size === 1 ? "" : "s"}`,
                "roommate-shared-count"
            );
        }

        // Lifestyle preferences
        add(card, "h4", "Lifestyle");

        const lifestyle = document.createElement("div");
        lifestyle.className = "roommate-lifestyle";

        const preferences = [
            ["Sleep schedule", item.sleep_schedule],
            ["Cleanliness", item.cleanliness],
            ["Noise preference", item.noise_preference],
            ["Guests", item.guest_preference]
        ];

        for(const [label, value] of preferences){
            const preference = document.createElement("div");

            preference.className = "roommate-preference";

            add(preference, "small", label);
            add(preference, "strong", value || "Not specified");

            lifestyle.appendChild(preference);
        }

        card.appendChild(lifestyle);

        // Display the appropriate move-in date
        if(item.move_in_date){

            const moveInLabel =
                item.listing_type === "Seeking a roommate"
                    ? "Available move-in date"
                    : "Preferred move-in date";

            add(
                card,
                "p",
                `${moveInLabel}: ${item.move_in_date}`
            );
        }
    }
});
